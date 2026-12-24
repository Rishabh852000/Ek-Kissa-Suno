"""Soft music-box 'Happy Birthday' (public-domain tune) mixed under a finished video.
usage: python tools/birthday_melody.py run_dir out.mp4 start_scene[,start_scene...]  (needs v00.wav.. in run_dir)"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
run, out, starts = Path(sys.argv[1]), sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
SR = 48000
N = {"G4": 392.0, "A4": 440.0, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.25, "F5": 698.46, "G5": 783.99}
song = [("G4", .75), ("G4", .25), ("A4", 1), ("G4", 1), ("C5", 1), ("B4", 2), ("G4", .75), ("G4", .25), ("A4", 1), ("G4", 1), ("D5", 1), ("C5", 2),
        ("G4", .75), ("G4", .25), ("G5", 1), ("E5", 1), ("C5", 1), ("B4", 1), ("A4", 2), ("F5", .75), ("F5", .25), ("E5", 1), ("C5", 1), ("D5", 1), ("C5", 3)]
BEAT = 0.52
total = sum(b for _, b in song) * BEAT + 2.0
buf = np.zeros(int(total * SR)); t0 = 0.0
for note, b in song:
    f = N[note]; n = int(2.0 * SR); tt = np.arange(n) / SR
    tone = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(4 * np.pi * f * tt) * np.exp(-tt * 4) + 0.2 * np.sin(8 * np.pi * f * tt) * np.exp(-tt * 8)) * np.exp(-tt * 2.2)
    i = int(t0 * SR); buf[i:i + n] += tone[:len(buf) - i]; t0 += b * BEAT
buf = buf / np.abs(buf).max() * 0.8
with wave.open("melody.wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((buf * 32767).astype(np.int16).tobytes())
wavs = sorted(run.glob("v[0-9][0-9].wav")); durs = []
for f in wavs:
    with wave.open(str(f)) as w: durs.append(w.getnframes() / w.getframerate())
T = sum(durs); cues = [sum(durs[:s]) for s in starts]
parts = "".join(f"[1:a]adelay={int(c * 1000)}|{int(c * 1000)},volume=0.32[m{i}];" for i, c in enumerate(cues))
mix = f"{parts}[0:a]" + "".join(f"[m{i}]" for i in range(len(cues))) + f"amix=inputs={len(cues) + 1}:duration=first:normalize=0,alimiter=limit=0.95[a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(run / "final_short.mp4"), "-i", "melody.wav", "-filter_complex", mix, "-map", "0:v", "-map", "[a]",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{T:.3f}", "-movflags", "+faststart", out], check=True)
print("melody at", [round(c, 1) for c in cues], "of", round(T, 1), "->", out)
