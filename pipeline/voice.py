"""Text-to-speech with word timings (used for synced captions).

edge  : Microsoft Edge neural voices, free, good Hindi (hi-IN-MadhurNeural / hi-IN-SwaraNeural)
eleven: ElevenLabs multilingual, paid, more natural
"""
from __future__ import annotations

import asyncio
import time
import base64
from dataclasses import dataclass
from pathlib import Path

import edge_tts
import requests

from .common import env, log, media_duration


@dataclass
class Word:
    text: str
    start: float  # seconds, relative to this scene's audio
    end: float


@dataclass
class SceneAudio:
    path: Path
    duration: float
    words: list[Word]


async def _edge(text: str, voice: str, rate: str, out: Path, pitch: str = "+0Hz", volume: str = "+0%") -> list[Word]:
    comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary")
    words: list[Word] = []
    with open(out, "wb") as f:
        async for chunk in comm.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                s = chunk["offset"] / 1e7
                words.append(Word(chunk["text"], s, s + chunk["duration"] / 1e7))
    return words


def _eleven(text: str, voice_id: str, model: str, out: Path) -> list[Word]:
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps",
        headers={"xi-api-key": env("ELEVENLABS_API_KEY")},
        json={"text": text, "model_id": model},
        timeout=120,
    )
    r.raise_for_status()
    data = r.json()
    out.write_bytes(base64.b64decode(data["audio_base64"]))
    al = data["alignment"]
    words, cur, start, end = [], "", None, 0.0
    for ch, s, e in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                words.append(Word(cur, start, end))
            cur, start = "", None
        else:
            cur += ch
            start = s if start is None else start
            end = e
    if cur:
        words.append(Word(cur, start, end))
    return words


# words the Hindi voice mispronounces: spoken form -> written form (captions keep the written form)
PRONOUNCE = {"हँसी": "हसी", "हँसियाँ": "हसियाँ", "हँसियों": "हसियों", "हँसना": "हसना", "हँसमुख": "हसमुख", "हँसते": "हसते",
             "हँसने": "हसने", "हँसा": "हसा", "हँसी।": "हसी।"}


def _spoken(text: str) -> str:
    for written, spoken in PRONOUNCE.items():
        text = text.replace(written, spoken)
    return text


def _written(words: list[Word], original: str) -> list[Word]:
    back = {v: k for k, v in PRONOUNCE.items()}
    for w in words:
        for spoken, written in back.items():
            if spoken in w.text:
                w.text = w.text.replace(spoken, written)
    return words


def synthesize(cfg: dict, text: str, out: Path, voice: str | None = None, rate: str | None = None,
               pitch: str = "+0Hz", volume: str = "+0%") -> SceneAudio:
    """voice/rate/pitch/volume override the config (edge only): used for moods and character voices."""
    vc = cfg["voice"]
    for attempt in range(5):
        try:
            if vc["provider"] == "elevenlabs":
                words = _eleven(text, vc["elevenlabs_voice_id"], vc["elevenlabs_model"], out)
            else:
                words = _written(asyncio.run(asyncio.wait_for(_edge(_spoken(text), voice or vc["edge_voice"], rate or vc.get("edge_rate", "+0%"), out, pitch, volume), timeout=45)), text)
            return SceneAudio(out, media_duration(out), words)
        except Exception as e:
            log.warning("TTS attempt %d failed: %r", attempt + 1, e)
            if attempt == 4:
                raise
            time.sleep(3 * (attempt + 1))
    raise RuntimeError("unreachable")
