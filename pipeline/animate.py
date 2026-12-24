"""Render an animated episode: voice per scene -> animation frames (headless Chrome)
-> sound design (ambience, whooshes, thunder, heartbeat) -> captions -> final 1080x1920 MP4."""
from __future__ import annotations

import json
import random
import subprocess
from pathlib import Path

from .captions import build_ass
from .common import ROOT, log, run
from .series import Episode
from .voice import Word, synthesize

FPS = 30
GAP = 0.12        # tiny pause between scenes keeps it fast
END_HOLD = 3.4    # end card with Follow / Like / Share
ENGINE = ROOT / "animation" / "engine.html"
SPOOKY = {"haveli", "room", "forest"}


# ---------------------------------------------------------------- frames
def _frames(ep: Episode, scenes: list[float], total: float, out: Path, handle: str = "") -> None:
    from concurrent.futures import ThreadPoolExecutor
    n = int(total * FPS)
    k = 3   # three browsers side by side, each drawing its own stretch of frames
    cuts = [n * q // k for q in range(k + 1)]
    segs = [out.parent / f"seg_{q}.mp4" for q in range(k)]
    with ThreadPoolExecutor(k) as pool:
        for f in [pool.submit(_segment, ep, scenes, handle, cuts[q], cuts[q + 1], segs[q], out.parent) for q in range(k)]:
            f.result()
    (out.parent / "segs.txt").write_text("\n".join(f"file '{x.name}'" for x in segs), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "segs.txt", "-c", "copy", out.name], cwd=out.parent)


def _segment(ep, scenes, handle, first: int, last: int, out: Path, folder: Path) -> None:
    from playwright.sync_api import sync_playwright

    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE,
    )
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(ENGINE.as_uri())
        page.evaluate(f"window.EP = {ep.model_dump_json()}; window.SCENES = {json.dumps(scenes)}; window.HANDLE = {json.dumps(handle)};")
        # cover: the most dramatic scene + big hook text. Saved as cover.jpg and used as frame 0,
        # so Instagram/YouTube pick it as the default cover (1 frame = invisible to viewers).
        ci = min(max(ep.cover_scene, 0), len(scenes) - 1)
        a0 = scenes[ci - 1] if ci else 0.0
        page.evaluate(f"window.COVER = {json.dumps(ep.cover_text)}; render({a0 + (scenes[ci] - a0) * 0.6})")
        cover = page.screenshot(type="jpeg", quality=95)
        if first == 0:
            (folder / "cover.jpg").write_bytes(cover)
        page.evaluate("window.COVER = null")
        for i in range(first, last):
            if i == 0:
                ff.stdin.write(cover)
                continue
            page.evaluate(f"render({i / FPS})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            if errors:
                raise RuntimeError(f"animation error at frame {i}: {errors[0]}")
            if i % 300 == 0:
                log.info("frames %d (%d-%d)", i, first, last)
        browser.close()
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg frame encoding failed")


# ---------------------------------------------------------------- sound design
AMBIENCE = {
    "wind_strong": "anoisesrc=c=brown:a=0.9:r=48000:d={d},lowpass=f=700,highpass=f=80,volume='0.65+0.25*sin(t*1.3)':eval=frame",
    "wind": "anoisesrc=c=brown:a=0.9:r=48000:d={d},lowpass=f=600,highpass=f=80,volume='0.3+0.1*sin(t*1.1)':eval=frame",
    "rain": "anoisesrc=c=pink:a=0.6:r=48000:d={d},highpass=f=800,lowpass=f=7000,volume=0.4",
    "drone": "aevalsrc='(0.25*sin(2*PI*55*t)+0.2*sin(2*PI*58.3*t)+0.06*sin(2*PI*220.4*t))*(0.7+0.3*sin(t*0.8))':s=48000:d={d}",
    "city": "anoisesrc=c=brown:a=0.5:r=48000:d={d},lowpass=f=450,volume=0.3",
    "room": "anoisesrc=c=pink:a=0.1:r=48000:d={d},lowpass=f=1500,volume=0.15",
    "magic": "aevalsrc='0.10*sin(2*PI*523.25*t)*(0.5+0.5*sin(2*PI*0.5*t))+0.08*sin(2*PI*659.25*t)*(0.5+0.5*sin(2*PI*0.37*t+1))+0.07*sin(2*PI*783.99*t)*(0.5+0.5*sin(2*PI*0.29*t+2))':s=48000:d={d}",
}
AMBIENCE["sea"] = "anoisesrc=c=brown:a=0.9:r=48000:d={d},lowpass=f=900,highpass=f=90,volume='0.45+0.3*sin(t*0.9)':eval=frame"
AMBIENCE["underwater"] = "anoisesrc=c=brown:a=0.8:r=48000:d={d},lowpass=f=240,volume='0.7+0.2*sin(t*0.7)':eval=frame"
EVENTS = {
    "whoosh": "anoisesrc=c=white:a=0.6:r=48000:d=0.45,highpass=f=1200,lowpass=f=6000,afade=t=in:d=0.3,afade=t=out:st=0.3:d=0.15,volume=0.22",
    "thunder": "anoisesrc=c=brown:a=1:r=48000:d=2.4,lowpass=f=260,afade=t=in:d=0.05,afade=t=out:st=0.2:d=2.2,volume=1.6",
    "boom": "aevalsrc='0.9*sin(2*PI*(70-35*t)*t)*exp(-3.2*t)':s=48000:d=1.6,lowpass=f=300",
    "riser": "anoisesrc=c=white:a=0.5:r=48000:d=1.0,highpass=f=600,afade=t=in:d=0.95,volume=0.35",
    "chime": "aevalsrc='0.35*sin(2*PI*(1400+900*t)*t)*exp(-4*t)+0.2*sin(2*PI*2100*t)*exp(-6*t)':s=48000:d=1.2",
    "heartbeat": "aevalsrc='0.9*sin(2*PI*52*t)*exp(-22*mod(t,0.87))+0.6*sin(2*PI*48*t)*exp(-22*mod(t+0.65,0.87))':s=48000:d={d}",
}


def _ambience_kind(sc) -> str:
    if sc.weather == "blizzard":
        return "wind_strong"
    if sc.weather == "snow" or sc.setting == "mountain_snow":
        return "wind"
    if sc.weather == "rain":
        return "rain"
    if sc.setting in ("sea", "beach"):
        return "sea"
    if sc.setting in ("deep", "air_room", "murky"):
        return "underwater"
    if sc.setting in ("palace", "magic_forest"):
        return "magic"
    if sc.setting in SPOOKY or sc.weather == "fog":
        return "drone"
    if sc.setting == "city":
        return "city"
    return "room"


def _sound(ep: Episode, starts: list[float], durs: list[float], total: float, work: Path) -> Path:
    # ambience bed, scene by scene
    files = []
    for i, (sc, d) in enumerate(zip(ep.scenes, durs)):
        f = work / f"amb_{i:02d}.wav"
        src = AMBIENCE[_ambience_kind(sc)].format(d=f"{d:.3f}")
        run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", src, "-af", f"afade=t=in:d=0.08,afade=t=out:st={max(d - .08, 0):.3f}:d=0.08",
             "-ac", "2", "-ar", "48000", f])
        files.append(f"file '{f.name}'")
    (work / "amb.txt").write_text("\n".join(files), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "amb.txt", "-c", "pcm_s16le", "amb.wav"], cwd=work)

    # one-shot events
    events: list[tuple[str, float, float]] = []  # (kind, at, duration)
    for i, (sc, a, d) in enumerate(zip(ep.scenes, starts, durs)):
        if i > 0:
            events.append(("whoosh", max(a - 0.3, 0), 0))
        if i == 0 or sc.camera == "crash_zoom" or "shake" in sc.effects:      # cinematic impact hits
            events.append(("boom", a + (0.05 if sc.camera != "crash_zoom" else d * 0.08), 0))
        if i == len(ep.scenes) - 1:                                            # build-up into the cliffhanger card
            events.append(("riser", max(a + d - 2.6, 0), 0))
        if "lightning" in sc.effects:
            events += [("thunder", a + d * 0.12 + 0.25, 0), ("thunder", a + d * 0.55 + 0.25, 0)]
        if "magic_burst" in sc.effects or any(c.action == "cast_spell" for c in sc.characters):
            events.append(("chime", a + d * 0.2, 0))
        if "heartbeat" in sc.effects or "red_flash" in sc.effects:
            events.append(("heartbeat", a, d))
    inputs, chains = ["-i", "amb.wav"], []
    for k, (kind, at, d) in enumerate(events):
        inputs += ["-f", "lavfi", "-i", EVENTS[kind].format(d=f"{d:.3f}")]
        chains.append(f"[{k + 1}:a]aformat=channel_layouts=stereo,adelay={int(at * 1000)}:all=1[e{k}]")
    mix_in = "[0:a]" + "".join(f"[e{k}]" for k in range(len(events)))
    graph = ";".join(chains + [f"{mix_in}amix=inputs={len(events) + 1}:duration=first:normalize=0[out]"])
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", graph, "-map", "[out]", "-t", f"{total:.3f}",
         "-ar", "48000", "-ac", "2", "sfx.wav"], cwd=work)
    return work / "sfx.wav"


# ---------------------------------------------------------------- voice acting
# mood -> (rate change in %, pitch in Hz, volume in %) on top of the base voice rate
MOODS = {"normal": (0, 0, 0), "excited": (8, 6, 10), "happy": (4, 5, 5), "wonder": (-3, 3, 0), "suspense": (-6, -4, -6),
         "whisper": (-7, -3, -25), "sad": (-8, -7, -8), "angry": (4, -5, 15), "shout": (6, 4, 20), "scary": (-7, -9, -4)}


def voice_for(cfg: dict, ep: Episode, sc) -> dict:
    """Edge voice settings for one scene: the narrator, or a character's own voice, coloured by the scene's mood."""
    lang = getattr(ep, "language", "hi")
    lv = cfg["voice"].get("languages", {}).get(lang, {})
    base = int(str(lv.get("rate", cfg["series"].get("voice_rate", "+15%"))).strip("%+") or 0)
    rate, pitch, vol = MOODS.get(getattr(sc, "mood", "normal"), (0, 0, 0))
    voice = lv.get("male", cfg["voice"]["edge_voice"])
    who = next((c for c in ep.cast if c.id == getattr(sc, "speaker", "narrator")), None)
    if who is not None:
        if who.kind == "genie":
            pitch -= 14; rate -= 4
        elif who.kind == "ghost":
            pitch -= 18; rate -= 10
        elif who.kind == "robot":
            pitch += 22 if who.look.age == "child" else -8; rate += 4 if who.look.age == "child" else -6
        elif who.kind == "dragon":
            pitch -= 24 if who.look.age != "child" else -20; rate -= 8
        elif who.kind == "frog":
            pitch += 26; rate += 6
        else:
            if who.look.gender == "female":
                voice = lv.get("female", cfg["voice"].get("edge_voice_female", "hi-IN-SwaraNeural"))
            pitch += {"child": 22, "young": 6, "adult": 0, "old": -10}[who.look.age]
            if who.kind == "fairy": pitch += 10
            if who.kind == "wizard": pitch -= 8
            rate += {"child": 4, "young": 2, "adult": 0, "old": -10}[who.look.age]
    r = base + rate
    return {"voice": voice, "rate": f"{r:+d}%", "pitch": f"{pitch:+d}Hz", "volume": f"{vol:+d}%"}


# ---------------------------------------------------------------- main
def render_episode(cfg: dict, ep: Episode, work: Path) -> dict:
    work.mkdir(parents=True, exist_ok=True)
    vcfg = {**cfg["voice"], "edge_rate": cfg["series"].get("voice_rate", "+15%")}
    vcfg_all = {**cfg, "voice": vcfg}

    # 1) voice per scene -> timeline
    t, scenes, starts, durs, scene_words, wavs, spans = 0.0, [], [], [], [], [], []
    for i, sc in enumerate(ep.scenes):
        a = synthesize(vcfg_all, sc.narration, work / f"v{i:02d}.mp3", **voice_for(cfg, ep, sc))
        d = a.duration + GAP + (END_HOLD if i == len(ep.scenes) - 1 else 0)
        wav = work / f"v{i:02d}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", a.path, "-af", f"apad=whole_dur={d:.3f}", "-t", f"{d:.3f}", "-ar", "48000", "-ac", "2", wav])
        wavs.append(f"file '{wav.name}'")
        scene_words.append([Word(w.text, w.start + t, w.end + t) for w in a.words])
        spans.append((t, t + a.duration, sc.caption_en))
        starts.append(t)
        durs.append(d)
        t += d
        scenes.append(round(t, 3))
    total = t
    log.info("episode timeline: %d scenes, %.1fs", len(scenes), total)
    (work / "a.txt").write_text("\n".join(wavs), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "a.txt", "-c", "pcm_s16le", "voice.wav"], cwd=work)

    # 2) animation
    wm = cfg.get("watermark", {})
    _frames(ep, scenes, total, work / "anim.mp4", wm.get(getattr(ep, "language", "hi"), ""))

    # 3) sound + captions
    _sound(ep, starts, durs, total, work)
    cc = cfg["captions"]
    ass = build_ass(work / "captions.ass", 1080, 1920, cc["mode"], scene_words if ep.captions else [[] for _ in scene_words], spans if ep.captions else [], cc["font"], cc["highlight_color"],
                    cc.get("words_per_line", 3), bottom_frac=0.2)  # below the characters, above the app buttons

    # 4) final mix (+ optional music from assets/music/<series_type>/ or assets/music/)
    mdir = ROOT / cfg["footage"].get("music_dir", "assets/music")
    tracks = sorted((mdir / ep.series_type).glob("*.mp3")) if (mdir / ep.series_type).exists() else []
    tracks = tracks or (sorted(mdir.glob("*.mp3")) if mdir.exists() else [])
    inputs = ["-i", "anim.mp4", "-i", "voice.wav", "-i", "sfx.wav"]
    vchain = f"[0:v]ass={ass.name}:shaping=complex[v]" if ass else "[0:v]null[v]"
    sfx_vol = cfg["series"].get("sfx_volume", 0.35)
    if tracks:
        inputs += ["-stream_loop", "-1", "-i", random.choice(tracks)]
        achain = (f"[2:a]volume={sfx_vol}[s];[3:a]volume={cfg['footage'].get('music_volume', 0.1)},afade=t=out:st={total - 2:.2f}:d=2[m];"
                  f"[1:a][s][m]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    else:
        achain = f"[2:a]volume={sfx_vol}[s];[1:a][s]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]"
    out = work / "final_short.mp4"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", f"{vchain};{achain}", "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart", out.name], cwd=work)
    log.info("rendered %s (%.1fs)", out, total)
    return {"video": out, "duration": total, "thumbnail": work / "cover.jpg"}
