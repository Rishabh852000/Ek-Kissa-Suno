"""Render the animated test scene: HTML/SVG animation -> frames (headless Chrome)
+ Hindi voice + word-highlight captions + wind/heartbeat sound effects.

  python animation/make_test.py
"""
from __future__ import annotations

try:
    import truststore

    truststore.inject_into_ssl()
except ImportError:
    pass

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright  # noqa: E402

from pipeline.captions import build_ass  # noqa: E402
from pipeline.common import load_config, log, run, setup_logging  # noqa: E402
from pipeline.voice import Word, synthesize  # noqa: E402

FPS = 30
GAP = 0.35
END_HOLD = 1.6  # extra seconds at the end for the "Part 2" card

NARRATION = [
    "1996, माउंट एवरेस्ट। एक भयानक तूफ़ान में, एक आदमी को मरा हुआ समझकर छोड़ दिया गया।",
    "बेक वेदर्स पूरी रात बर्फ़ में पड़े रहे। उनके हाथ पत्थर की तरह जम चुके थे।",
    "लेकिन अगले दिन, अचानक उनकी आँखें खुलीं... और वो उठ खड़े हुए।",
    "जमे हुए हाथों के साथ, वो अकेले चलकर कैंप तक पहुँचे। उन्हें देखकर सब दंग रह गए। आगे क्या हुआ, भाग 2 में।",
]


def frames_to_video(html: Path, scenes: list[float], total: float, out: Path) -> None:
    n = int(total * FPS)
    ff = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(out)],
        stdin=subprocess.PIPE,
    )
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")  # use installed Chrome locally
        except Exception:
            browser = p.chromium.launch()  # CI: `playwright install chromium`
        page = browser.new_page(viewport={"width": 1080, "height": 1920})
        page.goto(html.as_uri())
        page.evaluate(f"window.SCENES = {json.dumps(scenes)}")
        for i in range(n):
            page.evaluate(f"render({i / FPS})")
            ff.stdin.write(page.screenshot(type="jpeg", quality=92))
            if i % 150 == 0:
                log.info("frame %d/%d", i, n)
        browser.close()
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError("ffmpeg frame encoding failed")


def main() -> None:
    setup_logging()
    cfg = load_config()
    work = ROOT / "output" / "anim_test"
    work.mkdir(parents=True, exist_ok=True)

    # 1) voice per scene -> scene timings
    t, scenes, scene_words, wavs, spans = 0.0, [], [], [], []
    for i, text in enumerate(NARRATION):
        a = synthesize(cfg, text, work / f"v{i}.mp3")
        dur = a.duration + GAP + (END_HOLD if i == len(NARRATION) - 1 else 0)
        wav = work / f"v{i}.wav"
        run(["ffmpeg", "-y", "-v", "error", "-i", a.path, "-af", f"apad=whole_dur={dur:.3f}", "-t", f"{dur:.3f}",
             "-ar", "48000", "-ac", "2", wav])
        wavs.append(f"file '{wav.name}'")
        scene_words.append([Word(w.text, w.start + t, w.end + t) for w in a.words])
        spans.append((t, t + a.duration, ""))
        t += dur
        scenes.append(round(t, 3))
        log.info("scene %d: %.2fs", i, dur)
    total = t
    (work / "a.txt").write_text("\n".join(wavs), encoding="utf-8")
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "a.txt", "-c", "pcm_s16le", "voice.wav"], cwd=work)

    # 2) animation frames
    frames_to_video(ROOT / "animation" / (sys.argv[1] if len(sys.argv) > 1 else "everest_v2.html"), scenes, total, work / "anim.mp4")

    # 3) captions (word highlight + pop)
    cc = cfg["captions"]
    build_ass(work / "captions.ass", 1080, 1920, "hindi", scene_words, spans, cc["font"], cc["highlight_color"], 3)

    # 4) sound design: wind (strong in the storm, softer at dawn) + heartbeat while he's frozen
    t1, t2, t3 = scenes[0], scenes[1], scenes[2]
    wind = (f"anoisesrc=c=brown:a=0.9:d={total:.2f}:r=48000,lowpass=f=700,highpass=f=80,"
            f"volume='if(lt(t,{t2}),0.55+0.25*sin(t*1.3),0.18+0.05*sin(t*0.9))':eval=frame,"
            f"afade=t=in:d=0.6,afade=t=out:st={total - 1.2:.2f}:d=1.2,aformat=channel_layouts=stereo[wind]")
    hb_len = (t2 + (t3 - t2) * 0.4) - t1
    heart = (f"aevalsrc='0.9*sin(2*PI*52*t)*exp(-22*mod(t,0.9))+0.6*sin(2*PI*48*t)*exp(-22*mod(t+0.68,0.9))':"
             f"d={hb_len:.2f}:s=48000,afade=t=out:st={hb_len - 1:.2f}:d=1,adelay={int(t1 * 1000)}:all=1,"
             f"apad=whole_dur={total:.2f},aformat=channel_layouts=stereo[heart]")
    graph = (f"[0:v]ass=captions.ass:shaping=complex[v];{wind};{heart};"
             f"[wind]volume=0.35[w];[heart]volume=0.8[h];"
             f"[1:a][w][h]amix=inputs=3:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]")
    run(["ffmpeg", "-y", "-v", "error", "-i", "anim.mp4", "-i", "voice.wav", "-filter_complex", graph,
         "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", "-movflags", "+faststart",
         "everest_test.mp4"], cwd=work)
    log.info("done: %s (%.1fs)", work / "everest_test.mp4", total)


if __name__ == "__main__":
    main()
