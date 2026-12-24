"""Joins 3D frames, voices and sounds; adds the scene cards and the end text.
usage: python tools3d/assemble.py episode.json work_dir   -> work_dir/final_short.mp4"""
import json, subprocess, sys
from pathlib import Path
ep = json.load(open(sys.argv[1], encoding="utf-8")); work = Path(sys.argv[2])
tl = json.load(open(work / "timeline.json")); FPS = tl["fps"]
have = {f.name for f in (work / "frames").glob("f*.jpg")}
missing = [k for k in range(round(tl["total"] * FPS)) if f"f{k:05d}.jpg" not in have]
if missing: sys.exit(f"{len(missing)} frames missing, first {missing[0]}")

def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
pop = r"{\fscx20\fscy20\t(0,180,\fscx112\fscy112)\t(180,300,\fscx100\fscy100)}"
def emoji(s): return s.replace("❤️", r"{\fnSegoe UI Emoji\c&H4030E8&}❤{\r}").replace("😇", r"{\fnSegoe UI Emoji}😇{\r}")
lines = []
for i, sc in enumerate(ep["scenes"]):
    a, b = tl["starts"][i], tl["starts"][i] + tl["durs"][i]
    if sc.get("card"):
        s = a + (tl["durs"][i] * .5 if "freeze" in sc["effects"] else .4); lines.append(f"Dialogue: 0,{ts(s)},{ts(b)},Card,,0,0,0,,{pop}{emoji(sc['card'])}")
if ep.get("end_text"):
    lines.append(f"Dialogue: 0,{ts(tl['starts'][-1] + 1.2)},{ts(tl['total'])},End,,0,0,0,,{{\\fad(500,0)}}{emoji(ep['end_text'])}")
(work / "cards.ass").write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Card,Nirmala UI,112,&H0023D2FF,&H0023D2FF,&H00201428,&H80000000,-1,0,0,0,100,100,0,-4,1,9,4,8,60,60,330,1
Style: End,Nirmala UI,104,&H00FFFFFF,&H00FFFFFF,&H00A25FFF,&H80000000,-1,0,0,0,100,100,0,0,1,9,4,8,80,80,360,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(lines) + "\n", encoding="utf-8")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(FPS), "-i", "frames/f%05d.jpg", "-i", "voice.wav", "-i", "sfx.wav", "-filter_complex",
    f"[0:v]scale=1080:1920:flags=lanczos,ass=cards.ass,fade=t=out:st={tl['total'] - .6:.2f}:d=0.6,format=yuv420p[v];[2:a]volume=0.35[s];[1:a][s]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]",
    "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-r", "24", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-t", f"{tl['total']:.3f}", "-movflags", "+faststart", "final_short.mp4"], cwd=work, check=True)
print("ok", round(tl["total"], 1), "s,", len(lines), "texts")
