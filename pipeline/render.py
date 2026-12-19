"""Assemble the final video with FFmpeg: footage per scene + voice + music + captions,
plus a thumbnail for long videos."""
from __future__ import annotations

import random
import shutil
from pathlib import Path

from .captions import build_ass
from .common import ROOT, log, run
from .footage import find_clip
from .script import VideoScript
from .voice import SceneAudio, Word, synthesize

GAP = 0.25  # silence between scenes (seconds)
FPS = 30
BG_COLOURS = ["0x1b1b3a", "0x2d1e2f", "0x0f3d3e", "0x3a2e1b", "0x1e2a3a"]
FONTS_DIR = ROOT / "assets" / "fonts"


def _subs_filter(ass_name: str) -> str:
    # Run ffmpeg with cwd = work dir so the path needs no escaping (Windows-safe).
    # shaping=complex (HarfBuzz) is required for correct Hindi: without it "दिल" renders as "दलि".
    f = f"ass={ass_name}:shaping=complex"
    if FONTS_DIR.exists() and any(p.suffix.lower() in (".ttf", ".otf") for p in FONTS_DIR.iterdir()):
        f += f":fontsdir='{FONTS_DIR.as_posix().replace(':', chr(92) + ':')}'"
    return f


def _segment(clip: Path | None, dur: float, w: int, h: int, out: Path, colour: str) -> None:
    vf = f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={FPS},format=yuv420p"
    if clip:
        # Slow push-in keeps stock footage feeling dynamic.
        vf += f",zoompan=z='min(1+0.0012*on,1.12)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={w}x{h}:fps={FPS}"
        src = ["-stream_loop", "-1", "-i", clip]
    else:
        src = ["-f", "lavfi", "-i", f"color=c={colour}:s={w}x{h}:r={FPS}"]
    run(["ffmpeg", "-y", "-v", "error", *src, "-t", f"{dur:.3f}", "-vf", vf, "-an",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", str(FPS), out])


def render(cfg: dict, script: VideoScript, work: Path) -> dict:
    vcfg = cfg["videos"][script.kind]
    w, h = vcfg["width"], vcfg["height"]
    portrait = h > w
    work.mkdir(parents=True, exist_ok=True)
    clips_dir = work / "clips"
    clips_dir.mkdir(exist_ok=True)

    # 1) voice per scene
    audios: list[SceneAudio] = []
    for i, sc in enumerate(script.scenes):
        a = synthesize(cfg, sc.narration, work / f"voice_{i:02d}.mp3")
        audios.append(a)
        log.info("scene %02d voice %.1fs", i, a.duration)

    # 2) footage + video segments, and an aligned audio track
    used: set[int] = set()
    concat_v, concat_a = [], []
    all_words: list[list[Word]] = []
    spans: list[tuple[float, float, str]] = []
    t = 0.0
    for i, (sc, a) in enumerate(zip(script.scenes, audios)):
        dur = a.duration + GAP
        clip = find_clip(sc.visual_query, portrait, h, used, clips_dir, dur)
        seg = work / f"seg_{i:02d}.mp4"
        _segment(clip, dur, w, h, seg, BG_COLOURS[i % len(BG_COLOURS)])
        wav = work / f"voice_{i:02d}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", a.path, "-af", f"apad=whole_dur={dur:.3f}", "-t", f"{dur:.3f}",
             "-ar", "48000", "-ac", "2", wav])
        concat_v.append(f"file '{seg.name}'")
        concat_a.append(f"file '{wav.name}'")
        all_words.append([Word(x.text, x.start + t, x.end + t) for x in a.words])
        spans.append((t, t + a.duration, sc.caption_en))
        t += dur
    (work / "v.txt").write_text("\n".join(concat_v), encoding="utf-8")
    (work / "a.txt").write_text("\n".join(concat_a), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "v.txt", "-c", "copy", "video.mp4"], cwd=work)
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "a.txt", "-c", "pcm_s16le", "voice.wav"], cwd=work)

    # 3) captions
    cc = cfg["captions"]
    ass = build_ass(work / "captions.ass", w, h, cc["mode"], all_words, spans, cc["font"], cc["highlight_color"],
                    cc.get("words_per_line", 3))

    # 4) final mix: video + captions + voice + optional background music
    music_dir = ROOT / cfg["footage"].get("music_dir", "assets/music")
    tracks = sorted(music_dir.glob("*.mp3")) if music_dir.exists() else []
    inputs = ["-i", "video.mp4", "-i", "voice.wav"]
    vchain = f"[0:v]{_subs_filter(ass.name)}[v]" if ass else "[0:v]null[v]"
    if tracks:
        inputs += ["-stream_loop", "-1", "-i", random.choice(tracks)]
        vol = cfg["footage"].get("music_volume", 0.1)
        achain = (f"[2:a]volume={vol},afade=t=out:st={max(t - 2, 0):.2f}:d=2[m];"
                  f"[1:a][m]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    else:
        achain = "[1:a]loudnorm=I=-14:TP=-1.5[a]"
    final = work / f"final_{script.kind}.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", f"{vchain};{achain}", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{t:.3f}", "-movflags", "+faststart", final.name], cwd=work)
    log.info("rendered %s (%.1fs)", final, t)

    result = {"video": final, "duration": t, "thumbnail": None}
    if script.kind == "long":
        result["thumbnail"] = make_thumbnail(cfg, script, work)
    return result


def make_thumbnail(cfg: dict, script: VideoScript, work: Path) -> Path:
    """1280x720 thumbnail: a frame from the video, darkened, with big text (rendered by libass,
    which shapes Devanagari correctly)."""
    font = cfg["captions"]["font"]
    text = script.thumbnail_text.replace("{", "(").replace("}", ")")
    ass = work / "thumb.ass"
    ass.write_text(f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,{font},118,&H0000E5FF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,9,6,5,60,60,40,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:10.00,T,,0,0,0,,{text}
""", encoding="utf-8")
    out = work / "thumbnail.jpg"
    run(["ffmpeg", "-y", "-v", "error", "-ss", "1", "-i", "seg_00.mp4", "-frames:v", "1",
         "-vf", f"scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,eq=brightness=-0.12:saturation=1.3,"
                f"{_subs_filter('thumb.ass')}",
         "-q:v", "2", out.name], cwd=work)
    return out


def cleanup(work: Path) -> None:
    """Delete intermediate files, keep the final videos, thumbnail and script."""
    for p in work.iterdir():
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif not (p.name.startswith("final_") or p.name in {"thumbnail.jpg", "script_short.json", "script_long.json"}):
            p.unlink(missing_ok=True)
