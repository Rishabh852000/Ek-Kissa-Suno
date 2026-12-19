"""Trend research: collect signals from free sources, then let Claude pick
the topic most likely to go viral for this channel."""
from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from typing import Literal

import feedparser
import requests
from pydantic import BaseModel, Field

from .common import log, recent_titles
from .llm import ask_structured

UA = {"User-Agent": "autoreels-trend-research/1.0"}
TIMEOUT = 20


# ---------------------------------------------------------------- sources
def google_trends(geo: str) -> list[str]:
    feed = feedparser.parse(f"https://trends.google.com/trending/rss?geo={geo}")
    out = []
    for e in feed.entries[:25]:
        traffic = e.get("ht_approx_traffic", "")
        news = e.get("ht_news_item_title", "")
        out.append(f"{e.title} ({traffic} searches){' - ' + news if news else ''}")
    return out


def trends_with_news(geo: str, limit: int = 20) -> list[dict]:
    """Google Trends daily RSS with every attached news item (title, source, snippet)."""
    import xml.etree.ElementTree as ET
    r = requests.get(f"https://trends.google.com/trending/rss?geo={geo}", headers=UA, timeout=TIMEOUT)
    r.raise_for_status()
    ns = {"ht": "https://trends.google.com/trending/rss"}
    out = []
    for it in list(ET.fromstring(r.content).iter("item"))[:limit]:
        news = [{"title": n.findtext("ht:news_item_title", default="", namespaces=ns),
                 "source": n.findtext("ht:news_item_source", default="", namespaces=ns),
                 "snippet": n.findtext("ht:news_item_snippet", default="", namespaces=ns)}
                for n in it.findall("ht:news_item", ns)]
        out.append({"geo": geo, "title": it.findtext("title", default=""), "traffic": it.findtext("ht:approx_traffic", default="", namespaces=ns),
                    "date": it.findtext("pubDate", default=""), "news": news})
    return out


def google_news(query: str, n: int = 15) -> list[str]:
    """Latest Google News headlines for a query from the India and US editions: 'headline - outlet (date)'."""
    import xml.etree.ElementTree as ET
    out = []
    for gl in ("IN", "US"):
        r = requests.get("https://news.google.com/rss/search", params={"q": query + " when:3d", "hl": f"en-{gl}", "gl": gl, "ceid": f"{gl}:en"},
                         headers=UA, timeout=TIMEOUT)
        r.raise_for_status()
        for it in list(ET.fromstring(r.content).iter("item"))[:n]:
            line = f"{it.findtext('title', default='')} ({it.findtext('pubDate', default='')[:16]})"
            if line not in out:
                out.append(line)
    return out[:n]


def wikipedia_most_viewed() -> list[str]:
    day = datetime.now(timezone.utc) - timedelta(days=1)
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{day:%Y/%m/%d}"
    r = requests.get(url, headers=UA, timeout=TIMEOUT)
    r.raise_for_status()
    skip = ("Main_Page", "Special:", "Wikipedia:", "Portal:", "File:", "-")
    arts = r.json()["items"][0]["articles"]
    return [f"{a['article'].replace('_', ' ')} ({a['views']:,} views)" for a in arts if not a["article"].startswith(skip)][:30]


def wikipedia_on_this_day() -> list[str]:
    now = datetime.now(timezone.utc)
    url = f"https://api.wikimedia.org/feed/v1/wikipedia/en/onthisday/selected/{now:%m}/{now:%d}"
    r = requests.get(url, headers=UA, timeout=TIMEOUT)
    r.raise_for_status()
    return [f"{e.get('year')}: {e.get('text')}" for e in r.json().get("selected", [])[:15]]


def reddit_top(subs: list[str]) -> list[str]:
    out = []
    for sub in subs:
        try:
            r = requests.get(f"https://www.reddit.com/r/{sub}/top.json?t=day&limit=8", headers=UA, timeout=TIMEOUT)
            r.raise_for_status()
            for c in r.json()["data"]["children"]:
                d = c["data"]
                out.append(f"r/{sub}: {d['title']} ({d['score']} upvotes)")
        except Exception as e:  # Reddit often blocks cloud IPs; that's fine.
            log.warning("reddit r/%s skipped: %s", sub, e)
    return out


def youtube_trending(geo: str) -> list[str]:
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not key:
        return []
    r = requests.get(
        "https://www.googleapis.com/youtube/v3/videos",
        params={"part": "snippet,statistics", "chart": "mostPopular", "regionCode": geo, "maxResults": 25, "key": key},
        timeout=TIMEOUT,
    )
    r.raise_for_status()
    return [
        f"{v['snippet']['title']} ({int(v['statistics'].get('viewCount', 0)):,} views)" for v in r.json().get("items", [])
    ]


def collect_signals(cfg: dict) -> dict[str, list[str]]:
    rc = cfg["research"]
    sources = {
        "Google Trends (today)": lambda: google_trends(rc["geo"]),
        "YouTube trending": lambda: youtube_trending(rc["geo"]),
        "Wikipedia most viewed (yesterday)": wikipedia_most_viewed,
        "On this day in history": wikipedia_on_this_day,
        "Reddit top today": lambda: reddit_top(rc.get("subreddits", [])),
    }
    signals = {}
    for name, fn in sources.items():
        try:
            items = fn()
            if items:
                signals[name] = items
            log.info("research: %-34s %d items", name, len(items))
        except Exception as e:
            log.warning("research: %s failed: %s", name, e)
    return signals


# ---------------------------------------------------------------- picking
class TopicIdea(BaseModel):
    topic: str = Field(description="Short topic name in English, e.g. 'Why Mount Everest grows every year'")
    format: Literal["fact", "motivation", "story", "explainer"]
    angle: str = Field(description="The specific hook/angle that makes it click-worthy")
    why_now: str = Field(description="Which trend signal (if any) makes this timely")
    viral_score: int = Field(description="1-100 estimated viral potential for this audience")
    long_video_potential: bool = Field(description="True if there is enough depth for a 6-8 min video")


class TopicPlan(BaseModel):
    ideas: list[TopicIdea]


def pick_topics(cfg: dict) -> list[TopicIdea]:
    ch, rc = cfg["channel"], cfg["research"]
    signals = collect_signals(cfg)
    avoid = recent_titles(rc["avoid_repeats_days"])
    sig_text = "\n\n".join(f"## {k}\n" + "\n".join(f"- {i}" for i in v) for k, v in signals.items()) or "(no live signals)"

    system = (
        "You are the head of content strategy for a faceless short-video channel. "
        "You know what makes Shorts and Reels go viral: a curiosity gap in the first 2 seconds, "
        "surprising but TRUE information, emotion, and relevance to the audience's daily life."
    )
    prompt = f"""Channel niche: {ch['niche']}
Audience: {ch['audience']}
Today: {datetime.now(timezone.utc):%A %d %B %Y}

Live trend signals:
{sig_text}

Topics already made recently (do NOT repeat or closely paraphrase):
{chr(10).join('- ' + t for t in avoid) or '(none)'}

Propose {rc['ideas_per_run']} video ideas for this channel, ranked best first.
Rules:
- Prefer ideas that ride a live trend signal when it fits the niche; otherwise use evergreen ideas
  with proven viral appeal for this audience (India-relevant facts, psychology, history, science, success stories).
- Only propose facts that are well documented and verifiable. No rumours, no medical/financial advice,
  no politics, religion-baiting, tragedies involving private people, or content about minors.
- For "story" ideas, use real well-documented stories (famous people, history) told in our own words,
  never a copy of someone's Reddit post.
"""
    plan = ask_structured(system, prompt, TopicPlan, model=cfg["llm"]["model"])
    ideas = sorted(plan.ideas, key=lambda i: i.viral_score, reverse=True)
    for i in ideas:
        log.info("idea %3d  [%s] %s", i.viral_score, i.format, i.topic)
    return ideas
