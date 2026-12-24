"""Voices, sound effects, timeline and mouth movement for the 3D renderer.
usage: PYTHONPATH=. python tools3d/voices.py episode.json work_dir"""
import json, sys, wave
from pathlib import Path
import numpy as np
import yaml
from pipeline.series import Episode
from pipeline import animate as A

ep = Episode.model_validate(json.load(open(sys.argv[1], encoding="utf-8")))
work = Path(sys.argv[2]); work.mkdir(parents=True, exist_ok=True)
cfg = yaml.safe_load(open("config.yaml", encoding="utf-8"))
vc = {**cfg, "voice": {**cfg["voice"], "edge_rate": cfg["series"].get("voice_rate", "+15%")}}
FPS = 24
t, starts, durs, wavs, mouths = 0.0, [], [], [], []
for i, sc in enumerate(ep.scenes):
    a = A.synthesize(vc, sc.narration, work / f"v{i:02d}.mp3", **A.voice_for(cfg, ep, sc))
    d = a.duration + A.GAP + (A.END_HOLD + 2.0 if i == len(ep.scenes) - 1 else 0.15)
    d = round(d * FPS) / FPS
    f = work / f"v{i:02d}.wav"
    A.run(["ffmpeg", "-y", "-v", "error", "-i", a.path, "-af", f"apad=whole_dur={d:.4f}", "-t", f"{d:.4f}", "-ar", "48000", "-ac", "2", f])
    with wave.open(str(f)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float).reshape(-1, 2).mean(1)
    n = 48000 // FPS
    e = np.array([np.sqrt((x[k * n:(k + 1) * n] ** 2).mean()) if len(x[k * n:(k + 1) * n]) else 0 for k in range(round(d * FPS))])
    mouths.append([round(float(v), 2) for v in np.clip(e / (np.percentile(e, 92) + 1), 0, 1)])
    wavs.append(f"file '{f.name}'"); starts.append(t); durs.append(d); t += d
(work / "a.txt").write_text("\n".join(wavs), encoding="utf-8")
A.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", "a.txt", "-c", "pcm_s16le", "voice.wav"], cwd=work)
A._sound(ep, starts, durs, t, work)
json.dump({"fps": FPS, "starts": starts, "durs": durs, "total": t, "mouth": mouths}, open(work / "timeline.json", "w"))
print("scenes", len(durs), "total", round(t, 1), "s, frames", round(t * FPS))
