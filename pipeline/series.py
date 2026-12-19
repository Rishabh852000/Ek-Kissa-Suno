"""Three rotating story series with memory.

Day 1 true story, day 2 horror, day 3 trending news, then repeat. Each series runs
as a multi-part story; the AI gets a summary of earlier parts so the next part continues
the same story with the same characters.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field
from pydantic.json_schema import SkipJsonSchema

from .common import DATA, log
from .llm import ask_structured, research_with_search

SERIES_FILE = DATA / "series.json"
SeriesType = Literal["true_story", "magic", "trending", "horror"]

# ---------------------------------------------------------------- episode format (what the AI writes)
Color = Literal["red", "orange", "yellow", "green", "teal", "blue", "navy", "purple", "pink", "brown", "black", "white", "grey", "maroon"]
Setting = Literal["mountain_snow", "city", "village", "haveli", "room", "forest", "office", "palace", "magic_forest"]
Action = Literal["stand", "walk", "run", "talk", "point", "shock", "scared", "fall", "lie", "sleep", "sit", "get_up", "kneel", "cry",
                 "look_back", "cast_spell", "appear", "float", "approach", "vanish"]
Expression = Literal["neutral", "happy", "sad", "scared", "shocked", "angry", "determined", "sleeping"]
Effect = Literal["shake", "lightning", "flicker", "heartbeat", "red_flash", "darkness", "sparkles", "magic_burst"]
PropType = Literal["tree", "dead_tree", "car", "lamp_post", "tent", "rock", "campfire", "candle", "magic_lamp", "treasure", "phone_viral", "tv_news", "trophy", "rocket"]


class Look(BaseModel):
    gender: Literal["male", "female"]
    age: Literal["child", "young", "adult", "old"]
    skin: Literal["light", "medium", "dark"]
    hair: Literal["short", "long", "bun", "bald", "cap", "beanie", "turban", "crown"]
    outfit: Color
    pants: Color
    mustache: bool
    beard: bool
    glasses: bool


class CastMember(BaseModel):
    id: str = Field(description="short lowercase latin id, e.g. 'ravi'")
    name: str = Field(description="name as said in the story, in Devanagari")
    kind: Literal["person", "robot", "ghost", "genie"]
    look: Look


class SceneChar(BaseModel):
    id: str = Field(description="cast id")
    x: float = Field(description="horizontal position 0 (left) .. 1 (right)")
    action: Action
    to_x: Optional[float] = Field(description="for walk/run/approach: where they move to (0..1); else null")
    facing: Literal["left", "right", "auto"]
    expression: Expression


class Prop(BaseModel):
    type: PropType
    x: float


class Bubble(BaseModel):
    by: str = Field(description="cast id of the speaker")
    text: str = Field(description="max 4 words, Devanagari")


class SceneSpec(BaseModel):
    narration: str = Field(description="ONE short spoken sentence, 8-14 words, Devanagari")
    caption_en: str
    setting: Setting
    time: Literal["day", "dusk", "night"]
    weather: Literal["none", "rain", "snow", "blizzard", "fog"]
    camera: Literal["wide", "medium", "close", "zoom_in", "zoom_out", "crash_zoom", "pan", "dolly", "follow",
                    "crane_up", "crane_down", "orbit"]
    focus: str = Field(description="cast id the camera focuses on")
    characters: list[SceneChar] = Field(description="1-3 characters visible in this scene")
    props: list[Prop]
    effects: list[Effect]
    card: Optional[str] = Field(description="optional time-jump card like 'अगली रात...' or a year; else null")
    bubble: Optional[Bubble]
    headline: Optional[str] = Field(description="trending series only: short factual headline banner; else null")
    speaker: str = Field("narrator", description="'narrator', or the cast id when the narration is that character speaking in first person")
    mood: Literal["normal", "excited", "happy", "suspense", "whisper", "sad", "angry", "shout", "scary", "wonder"] = Field(
        "normal", description="how the line is spoken: sets the voice's speed, pitch and loudness")


class Episode(BaseModel):
    series_type: SeriesType
    story_title: str = Field(description="short story name shown on screen, Devanagari, max 18 characters")
    part: int
    total_parts: int = Field(description="planned number of parts: magic = exactly 5; true_story = 1-5, as many as the real story needs; trending 1-2")
    is_fiction: bool
    cast: list[CastMember]
    scenes: list[SceneSpec]
    youtube_title: str = Field(description="see PACKAGING rules")
    description: str = Field(description="2-3 short Hindi lines teasing the story (no spoilers of the twist) + question for comments")
    tags: list[str] = Field(description="10-15 search tags, Hindi + Hinglish + English")
    hashtags: list[str] = Field(description="see PACKAGING rules")
    instagram_caption: str = Field(description="see PACKAGING rules")
    cover_scene: int = Field(description="0-based index of the most dramatic, visually striking scene: used as the cover image")
    cover_text: str = Field(description="2-4 word Devanagari cover hook, huge text on the thumbnail, e.g. 'वो ज़िंदा था!'")
    research_brief: SkipJsonSchema[str] = ""   # filled by code (trending), not by the model
    story_so_far: str = Field(description="English summary of everything that happened up to the end of THIS part (for writing the next part)")
    next_part_plan: str = Field(description="English: what happens in the next part (empty if final part)")
    sources: list[str] = Field(description="true_story/trending: where the facts are documented; horror: empty")


# ---------------------------------------------------------------- memory
def load_state() -> dict:
    if SERIES_FILE.exists():
        return json.loads(SERIES_FILE.read_text(encoding="utf-8"))
    return {"episode_count": 0, "active": {}, "finished": {"true_story": [], "horror": [], "trending": []}}


def save_state(state: dict) -> None:
    DATA.mkdir(exist_ok=True)
    SERIES_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def todays_type(cfg: dict, state: dict) -> SeriesType:
    rot = cfg["series"]["rotation"]
    return rot[state["episode_count"] % len(rot)]


def record_episode(state: dict, ep: Episode, links: dict) -> None:
    state["episode_count"] += 1
    if ep.part >= ep.total_parts:
        state["active"].pop(ep.series_type, None)
        state["finished"].setdefault(ep.series_type, []).append(ep.story_title)
    else:
        state["active"][ep.series_type] = {
            "story_title": ep.story_title, "part": ep.part, "total_parts": ep.total_parts, "is_fiction": ep.is_fiction,
            "cast": [c.model_dump() for c in ep.cast], "story_so_far": ep.story_so_far, "next_part_plan": ep.next_part_plan,
            "sources": ep.sources, "research_brief": ep.research_brief, "updated": datetime.now(timezone.utc).isoformat(),
        }
    state.setdefault("log", []).append({"date": datetime.now(timezone.utc).isoformat(), "type": ep.series_type,
                                         "title": ep.story_title, "part": ep.part, "links": links})
    state["log"] = state["log"][-200:]


# ---------------------------------------------------------------- writing an episode
KIT = """ANIMATION KIT (you can only use these building blocks):
- settings: mountain_snow, city, village, haveli (old haunted mansion, outside), room (old bedroom interior with window, bed, door, portrait), forest, office,
  palace (fairy-tale castle outside), magic_forest (glowing mushrooms, fireflies)
- time: day | dusk | night. weather: none | rain | snow | blizzard | fog
- camera: wide (establishing), medium (slow push-in), close (face), zoom_in (slow dramatic push), zoom_out (reveal: from a face
  out to the whole scene), crash_zoom (sudden fast zoom onto the focus: shocks, twists), pan, dolly (sideways tracking with
  strong parallax), follow (moving character), crane_up (camera rises away: endings, loneliness, scale), crane_down (descends
  onto the subject: arrivals, openings), orbit (swings around the focus with a tilt: tension, big decisions)
  Use at least 6 different camera moves per episode and never the same move twice in a row. Scene 1 should usually be
  crash_zoom, crane_down or zoom_out for a strong opening.
- actions (people): stand, walk, run (use to_x), talk (mouth + gestures), point, shock (jump, arms up), scared (trembling crouch),
  fall (collapses), lie, sleep, sit, get_up, kneel, cry, look_back
- cast_spell (person raises a hand, glitter swirls from it)
- cast kinds: person, robot (metal humanoid robot; uses all person actions), ghost (white faceless spirit), genie (friendly blue genie with a turban). person hair 'crown' = king/queen/prince/princess
- actions (ghost/genie only): appear (fades in), float, approach (use to_x), vanish
- expressions: neutral, happy, sad, scared, shocked, angry, determined, sleeping
- effects: shake, lightning, flicker (lights going off/on), heartbeat (red pulse), red_flash, darkness, sparkles (floating glitter), magic_burst (glowing ring + glitter at the focus character)
- props: tree, dead_tree, car, lamp_post, tent, rock, campfire, candle, magic_lamp (glowing genie lamp), treasure (glowing chest),
  phone_viral (big phone playing a video with hearts and view count: anything going viral online), tv_news (TV with BREAKING NEWS),
  trophy (wins, records, awards), rocket (space launches, ISRO)
- When speaker is a character, that character MUST be in the scene's characters (talking or reacting); the camera moves in on them.
- Keep small props (lamp, chest, candle) at least 0.1 away from any character's x so nobody stands on them.
- Show the subject of the story: if it is about a robot, use a robot; viral video -> phone_viral; launch -> rocket.
- character x positions: 0 = left .. 1 = right; keep people 0.15 apart. A character with no matching action just stands.
- bubble: tiny speech bubble (max 4 words). card: big time-jump card ("अगली सुबह...", "1996"). headline: news banner (trending only)."""

RULES = {
    "true_story": """TRUE STORY series: a real, well-documented story (history, survival, crime solved, science, sport, India or world).
Every fact must be documented (list sources). You may simplify, but never invent names, numbers, quotes or events.
Pick stories with drama and a twist. YOU decide total_parts (1 to 5) from how much real story there is: a short incident = 1-2 parts, a big saga with many turns = 4-5. Never pad with filler to stretch it. Not about private individuals or minors; no graphic violence.""",
    "magic": """MAGIC series: a brand-new ORIGINAL Indian-flavoured magical story (जादुई कहानी) every time: wishes, a magic lamp
or genie, enchanted forests, kings and clever village kids, talking animals, enchanted princes, a lesson in kindness or cleverness.
Invent fresh characters and a fresh plot each time (never retell Aladdin, Alibaba, Panchatantra, Disney or any existing story;
no "genie in a lamp grants three wishes" set-up - if a genie appears, give it a new origin and a new twist).
Every magic story is EXACTLY 5 parts (total_parts = 5), about one minute each. Plan a 5-act arc: 1 the magic begins, 2 the quest/adventure, 3 the problem/villain, 4 the darkest moment, 5 the clever solution and happy ending. Each part ends on a cliffhanger except part 5, which ends the story with a twist and a satisfying, feel-good ending. Family-friendly, wonder and humour.
TONE: a FAIRY TALE (परी कथा), bright and enchanting like a bedtime story: fairies (परियाँ), kind spirits, magic gardens,
flying carpets, wise animals, golden birds, moonlit palaces. NO black magic: no tantrik, witchcraft rituals, काला जादू, voodoo,
human sacrifice, evil curses on families, possession or scary ghosts. Villains may be greedy or tricky, never gruesome.
Prefer day/dusk scenes, sparkles and magic_burst over darkness, red_flash or heartbeat.
Set is_fiction = true.""",
    "horror": """HORROR series: an ORIGINAL fictional Indian horror story (haveli, village, highway, hostel, old house...).
Build dread and end every part on a cliffhanger. Spooky, not gory. No real people, places named as real crime scenes, or religion-mocking.
Set is_fiction = true and say "काल्पनिक कहानी" in the description.""",
    "trending": """TRENDING NEWS series: an animated explainer of the real news story in the VERIFIED NEWS BRIEF below.
Use ONLY facts from that brief (you may add widely known background, e.g. what ISRO is). Phrase claims as "रिपोर्ट्स के मुताबिक"
where the brief does. Never invent numbers, quotes, dates, motives or "secret" angles, and never exaggerate danger or fear
("सबका पासवर्ड ख़तरे में" style fear-bait is forbidden). The story must be news from the last few days, not an old topic.
Usually total_parts = 1 (a complete explainer); use 2 only for a big story with genuinely more to tell.
Use the headline field on the first scene (short and factual). sources = the outlets in the brief.
Vague big numbers ("लाखों लोग", "पूरी दुनिया") are allowed only if a headline says so.""",
}


def write_episode(cfg: dict, series_type: SeriesType, state: dict, signals_text: str = "") -> Episode:
    ch, sc = cfg["channel"], cfg["series"]
    active = state["active"].get(series_type)
    done = state["finished"].get(series_type, [])[-30:]
    if active:
        task = f"""Write PART {active['part'] + 1} of {active['total_parts']} of the ongoing story "{active['story_title']}".
Story so far: {active['story_so_far']}
Planned next: {active['next_part_plan']}
Reuse EXACTLY this cast (same ids, names and looks), adding new members only if the story needs them:
{json.dumps(active['cast'], ensure_ascii=False)}
Scene 1 is a 1-line fast recap starting with "पिछले भाग में..."; then continue the story."""
    else:
        task = f"""Start a NEW story (part 1). {"total_parts MUST be 5." if series_type == "magic" else "Choose total_parts."} Do not repeat these earlier stories: {done or 'none'}."""
    brief = ""
    if series_type == "trending":
        brief = (active or {}).get("research_brief", "") or news_brief(cfg, signals_text)
        if not brief:
            raise RuntimeError("trending: could not build a verified news brief today; refusing to write news without facts")
        signals_text = "VERIFIED NEWS BRIEF (use ONLY these facts):\n" + brief
    final_rule = "If this is the final part, give a satisfying ending." if active and active['part'] + 1 >= active['total_parts'] else \
        "End on a strong cliffhanger that makes people follow for the next part."

    system = f"""You are the head writer and director of a viral Hindi animated story channel ("{ch['name']}") for {ch['audience']}.
Your episodes are FAST: a hook in the first 2 seconds, something visibly happening in every scene, no slow description.
Narration is spoken {ch.get('style', 'hinglish')} Hindi in Devanagari, like a gripping storyteller, short punchy sentences."""
    prompt = f"""{RULES[series_type]}

{task}

FORMAT: about {sc['target_seconds']} seconds total: {sc['scenes_min']}-{sc['scenes_max']} scenes, each with ONE short narration sentence
(8-14 words, ~{sc['target_words']} words in total). Every scene must SHOW what the narration says using the kit: change camera or
setting often, use actions and expressions, a bubble now and then, effects for tension. Never more than 3 characters in a scene.
VISUAL VARIETY: use at least 3 different settings (and change time of day) across the episode; never more than 4 scenes in a row
in the same setting. Characters who share a scene stand close together (x values within 0.35 of each other) so they stay big on screen.
{final_rule}

STORYTELLER VOICE (very important): this is NOT a news bulletin. Narrate like a gripping desi storyteller talking to a friend,
full of feeling and rhythm:
- Use spoken interjections and reactions: "अरे!", "हाय राम!", "अरे बाप रे!", "ओहो!", "उफ़्फ़...", "बस फिर क्या था...",
  "और तभी... धड़ाम!", "सोचो ज़रा!", "पता है फिर क्या हुआ?". Only 2-3 per episode, where they feel natural; never "अबे" or slang,
  never two in a row. Correct, simple, warm Hindi (like a dadi-nani story), no made-up words.
- Rhythm: mix very short punchy lines ("सन्नाटा।") with flowing ones; use "..." for dramatic pauses and "!" for punch.
- Talk to the viewer sometimes ("आप ही बताओ...", "यक़ीन नहीं होगा...").
- At least 3 scenes are a CHARACTER speaking their own line in first person, full of emotion (set speaker = that cast id),
  e.g. "हाय! मेरा घर... सब ख़त्म हो गया!" or "डरो मत, मैं तुम्हारी मदद करूँगी!". In true_story these are only simple
  emotional reactions true to the facts, never invented facts or quotes presented as real statements.
- Set mood on every scene to match the line (suspense, whisper, excited, sad, shout, scary, wonder, happy, angry, normal) and vary it:
  never the same mood more than 2 scenes in a row. Build the energy up toward the cliffhanger.

HOOK: scene 1 must stop the scroll in under 2 seconds: start mid-action or with a shocking fact/question
(e.g. "1996 में एवरेस्ट पर एक आदमी मरा हुआ मान लिया गया... फिर वो खुद चलकर लौटा।"). Never start with "आज हम..." or greetings.

PACKAGING (for maximum reach in India; videos go out on alternate days at {cfg['series'].get('post_time_ist', '7 PM')} IST,
so the next part of this story comes out in {len(cfg['series']['rotation'])} days):
- youtube_title: under 60 characters, Hindi (Devanagari) with a curiosity gap, ends with "| Part N" (English word Part), max 1 emoji.
  Do not reveal the twist. Example: "मरा हुआ आदमी बर्फ़ से उठकर चल पड़ा 😱 | Part 1"
- instagram_caption: line 1 = a hook under 90 characters; line 2-3 = teaser; then a question that invites comments
  (e.g. "आप उसकी जगह होते तो क्या करते? 👇"); then when the next part comes ("Part 2 परसों शाम 7 बजे"); no hashtags inside.
- hashtags: 6-8 total: #shorts and #reels, 2 broad Hindi ones (#hindi #hindikahani or #hindinews), 2-3 topic-specific ones
  (person/place/event, Latin letters, no spaces). No banned/spammy tags like #viral #fyp #foryou.
- cover_scene and cover_text: the single most dramatic moment and a 2-4 word hook that makes people tap.
- Facts in packaging follow the same rules as the story: true stories and news must stay accurate; never clickbait with false claims.

{KIT}

{signals_text if series_type == 'trending' else ''}

Set series_type="{series_type}", part={(active['part'] + 1) if active else 1}."""
    ep = ask_structured(system, prompt, Episode, model=cfg["llm"]["model"], max_tokens=16000)
    # length guard: ~60 s. Too many words -> one rewrite with shorter narration
    words = sum(len(s.narration.split()) for s in ep.scenes)
    limit = int(sc["target_words"] * 1.1)
    if words > limit:
        log.info("episode has %d words (limit %d): asking for a shorter version", words, limit)
        fix = (prompt + f"\n\nYOUR PREVIOUS DRAFT WAS TOO LONG ({words} words). HARD LIMIT: {sc['target_words']} words of narration in total, "
               f"max 12 words per scene. Return the same episode (same story, scenes, cast, packaging) with shorter narration:\n"
               + ep.model_dump_json())
        shorter = ask_structured(system, fix, Episode, model=cfg["llm"]["model"], max_tokens=16000)
        if sum(len(s.narration.split()) for s in shorter.scenes) < words:
            ep = shorter
    ep.research_brief = brief
    if active:                                   # keep the plan made in part 1
        ep.part, ep.total_parts = active["part"] + 1, active["total_parts"]
    else:
        ep.part = 1
        ep.total_parts = 5 if series_type == "magic" else max(1, min(5, ep.total_parts))
    log.info("episode: [%s] %s - part %d/%d, %d scenes", ep.series_type, ep.story_title, ep.part, ep.total_parts, len(ep.scenes))
    return ep


def news_brief(cfg: dict, signals_text: str) -> str:
    """Step 1 for the trending series: Gemini + Google Search picks ONE fresh Indian trending story and returns checked facts."""
    prompt = f"""Today is {datetime.now(timezone.utc):%d %B %Y}. Using Google Search, pick ONE news story that is trending in India
right now (reported in the last 72 hours). These live trend signals are hints:
{signals_text or '(none)'}

Choose a story that suits a family audience and a 60-second animated explainer: science, space, technology, sports achievements,
records, discoveries, weather/nature events, big launches, economy, viral positive stories, celebrities' public achievements.
SKIP: deaths or crimes involving private people, minors, sexual content, communal/religious conflict, elections and party politics,
ongoing court cases, medical advice, war casualties, and anything you cannot confirm from at least two reputable outlets.

Reply in English, plain text, exactly these sections:
HEADLINE: one factual line
DATE: when it happened
WHAT HAPPENED: 6-10 bullet facts, each ending with (outlet, date)
KEY NUMBERS: bullets, only numbers stated by outlets
NOT CONFIRMED: claims that are rumours or disputed (do not use them)
WHY TRENDING: one line
BACKGROUND: 2-3 bullets of well-known context"""
    text, sources = research_with_search(prompt, cfg["llm"]["model"])
    if not text or "HEADLINE" not in text:
        log.info("news brief: Google Search grounding not available (free tier); using Google Trends + Google News headlines")
        return headlines_brief(cfg)
    if sources:
        text += "\nSOURCES: " + "; ".join(sources[:8])
    log.info("news brief: %s", text.splitlines()[0][:150])
    return text


class PickTrend(BaseModel):
    index: int = Field(description="index of the chosen trend in the list, or -1 if none is suitable")
    search_query: str = Field(description="short English Google News query for this story, e.g. 'ISRO Gaganyaan test'")
    reason: str


def headlines_brief(cfg: dict) -> str:
    """Free path: Gemini picks one safe trend; the brief is the real headlines about it (outlet + date)."""
    from .research import google_news, trends_with_news
    items = []
    for geo in cfg["research"].get("news_geos", [cfg["research"]["geo"]]):
        try:
            items += trends_with_news(geo, limit=12)
        except Exception as e:
            log.warning("news brief: Google Trends %s failed: %s", geo, e)
    if not items:
        return ""
    listing = "\n".join(f"[{i}] ({it['geo']}) {it['title']} ({it['traffic']} searches) - " + " | ".join(f"{n['title']} ({n['source']})" for n in it["news"][:3])
                         for i, it in enumerate(items))
    pick = ask_structured(
        "You pick news stories for a Hindi animated explainer Short (audience: India, 16-35, family-safe).",
        f"""Today's Google Trends (country code in brackets: IN India, US, GB, AU, CA) with attached headlines:
{listing}

Pick the ONE story that makes the most interesting 60-second animated explainer for Indian viewers and that is a clear, factual
news event. It may come from ANY country: a world story (space, science, tech, a record, a wild event, a famous global name)
is as good as an Indian one if Indian viewers would find it amazing; skip purely local stories that need foreign context
(local US sports teams, local politics, TV shows only known abroad). Prefer science, space, tech, sports achievements, records, nature/weather events, launches, economy, positive viral stories,
public achievements of famous people. SKIP: gossip and 'spotted' celebrity items, TV episode recaps, film reviews, deaths or crimes of
private people, minors, sexual content, communal/religious conflict, elections/party politics, court cases, war casualties.
If nothing qualifies, index = -1.""",
        PickTrend, model=cfg["llm"]["model"], max_tokens=2000)
    if pick.index < 0 or pick.index >= len(items):
        log.warning("news brief: no suitable trend today")
        return ""
    it = items[pick.index]
    try:
        heads = google_news(pick.search_query)
    except Exception as e:
        log.warning("news brief: Google News failed: %s", e)
        heads = []
    lines = [f"- {n['title']} ({n['source']}){': ' + n['snippet'] if n['snippet'] else ''}" for n in it["news"]] + [f"- {h}" for h in heads]
    if len(lines) < 3:
        log.warning("news brief: too few headlines for '%s'", it["title"])
        return ""
    log.info("news brief: picked '%s' (%s) - %s", it["title"], pick.search_query, pick.reason[:100])
    return (f"TOPIC: {it['title']} (Google Trends {it['geo']}, {it['traffic']} searches, {it['date']})\n"
            "REPORTED HEADLINES (the ONLY source of facts; each line = one outlet's headline, with date):\n" + "\n".join(lines[:20]) +
            "\nRULE: if headlines disagree or a detail is not in them, leave it out.")
