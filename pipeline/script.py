"""Script writing: turn a topic idea into a scene-by-scene Hindi script + metadata."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from .llm import ask_structured
from .research import TopicIdea

# Hindi TTS reads roughly 2.3 words per second at +8% speed.
WORDS_PER_SECOND = 2.3


class Scene(BaseModel):
    narration: str = Field(description="What the voice says in this scene, in Devanagari Hindi")
    caption_en: str = Field(description="Natural English translation of the narration (for English captions)")
    visual_query: str = Field(description="2-4 English keywords to search stock footage, e.g. 'mount everest snow aerial'")


class VideoScript(BaseModel):
    kind: Literal["short", "long"]
    title: str = Field(description="YouTube title: Hindi with key English words, under 70 characters, curiosity-driven, no clickbait lies")
    hook: str = Field(description="The first sentence (also the first scene's opening line)")
    scenes: list[Scene]
    description: str = Field(description="YouTube description in Hindi+English, 3-6 lines, with a short summary and a call to subscribe")
    tags: list[str] = Field(description="10-15 search tags, mix of Hindi and English")
    hashtags: list[str] = Field(description="5-8 hashtags without spaces, each starting with #")
    instagram_caption: str = Field(description="Instagram caption in Hindi, 2-4 short lines with a question to drive comments")
    thumbnail_text: str = Field(description="2-5 word punchy Hindi thumbnail text")
    sources: list[str] = Field(description="Where these facts are documented (e.g. 'NASA', 'Britannica: Everest'), for your own review")


SYSTEM = """You write scripts for a top faceless Hindi short-video channel.
Your scripts hold attention: the first line opens a curiosity gap, every sentence gives a reason to keep watching,
and the ending loops back or gives a satisfying payoff plus a short call to action.
Write narration in natural spoken {style_desc}, the way a friendly storyteller talks, never bookish.
Accuracy is non-negotiable: include only facts that are well documented. If a popular "fact" is a myth, either skip it
or present it as a myth. Never invent numbers, quotes or dates."""

STYLE = {
    "hindi": "Hindi written in Devanagari script",
    "hinglish": "Hinglish: conversational Hindi with common English words, all written in Devanagari script",
}


def write_script(cfg: dict, idea: TopicIdea, kind: Literal["short", "long"]) -> VideoScript:
    ch = cfg["channel"]
    if kind == "short":
        seconds = cfg["videos"]["short"]["target_seconds"]
        words = int(seconds * WORDS_PER_SECOND)
        scenes = "6-9 scenes, each 1-2 short sentences (one visual per 5-7 seconds)"
        extra = "End with a one-line CTA like 'ऐसे ही facts के लिए follow करो'. No intro, no greetings: start straight with the hook."
    else:
        seconds = cfg["videos"]["long"]["target_minutes"] * 60
        words = int(seconds * WORDS_PER_SECOND)
        scenes = "25-40 scenes, each 2-3 sentences (one visual per 10-15 seconds)"
        extra = (
            "Structure: hook (15s) -> what the viewer will learn -> 3-5 sections that each end on a mini cliffhanger -> "
            "strong conclusion -> ask viewers to comment and subscribe. Mention once, mid-video, to subscribe."
        )

    prompt = f"""Channel: {ch['name']} ({ch['niche']})
Audience: {ch['audience']}
Video type: {"YouTube Short / Instagram Reel (vertical)" if kind == "short" else "long-form YouTube video (horizontal)"}

Topic: {idea.topic}
Format: {idea.format}
Angle: {idea.angle}
Why now: {idea.why_now}

Write about {words} words of narration in total (about {seconds} seconds spoken), split into {scenes}.
{extra}
visual_query must describe footage that plausibly exists on a stock site (Pexels): concrete, visual, in English.
Set kind to "{kind}"."""
    system = SYSTEM.format(style_desc=STYLE.get(ch.get("style", "hindi"), STYLE["hindi"]))
    return ask_structured(system, prompt, VideoScript, model=cfg["llm"]["model"], max_tokens=16000)
