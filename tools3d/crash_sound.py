"""Synthesised sound for crash_clip.py. usage: python tools3d/crash_sound.py out.wav"""
import sys, wave
import numpy as np
SR, T = 48000, 10.0; n = int(SR * T); t = np.arange(n) / SR; rng = np.random.default_rng(3); H = 4.9
def noise(lo, hi, m=n):
    f = np.fft.rfft(rng.normal(size=m)); q = np.fft.rfftfreq(m, 1 / SR); f *= 1 / (1 + (lo / np.maximum(q, 1)) ** 4) / (1 + (q / hi) ** 4); x = np.fft.irfft(f, m); return x / np.abs(x).max()
def put(o, x, at, g=1.): i = int(at * SR); m = min(len(x), n - i); o[i:i + m] += x[:m] * g
def ramp(a, b): return np.clip((t - a) / (b - a), 0, 1)
o = noise(200, 1200) * .035 + noise(60, 300) * .04
for k in range(26):                                                       # birds
    m = int(.09 * SR); s = np.arange(m) / SR; f = rng.uniform(3200, 4800); at = rng.choice([rng.uniform(0, 4.2), rng.uniform(7.4, 9.8)]); put(o, np.sin(2 * np.pi * (f + 900 * np.sin(s * 70)) * s) * np.hanning(m), at, .025)
o += noise(700, 3500) * .035 * (1 - ramp(4.8, 4.95))                       # tyres on the road
for at in np.arange(0, 4.85, .062): m = int(.012 * SR); put(o, noise(2500, 9000, m) * np.exp(-np.arange(m) / 90), at, .05)   # chain
near = np.where(t < H, 1 / (1 + ((H - t) * 13 / 5) ** 2), np.exp(-(t - H) * .9)); ph = np.cumsum(62 + 26 * near) / SR       # engine comes closer
o += (sum(np.sin(2 * np.pi * ph * h) / h for h in (1, 2, 3, 4.02)) * .16 + noise(90, 900) * .4) * near * (1 - ramp(6.9, 7.3))
horn = (np.sign(np.sin(2 * np.pi * 415 * t)) + np.sign(np.sin(2 * np.pi * 522 * t))) * .5; o += np.convolve(horn, np.ones(12) / 12, "same") * .11 * ((t > 4.0) & (t < 4.75))
sk = (np.sin(2 * np.pi * np.cumsum(1150 + 160 * np.sin(t * 31) - 90 * (t - H)) / SR) * .5 + noise(900, 2600)) * ramp(4.72, 4.85) * (1 - ramp(6.2, 7.0)); o += sk * .16
m = int(1.4 * SR); s = np.arange(m) / SR; o *= 1 - .45 * ((t > H + .1) & (t < 6.6))                                             # dip for slow motion
put(o, np.sin(2 * np.pi * (48 + 60 * np.exp(-s * 18)) * s) * np.exp(-s * 5), H, .95); put(o, noise(150, 3000, m) * np.exp(-s * 16), H, .75)
put(o, sum(np.sin(2 * np.pi * f * s) * np.exp(-s * d) for f, d in ((830, 7), (1370, 9), (2210, 12), (3140, 15))), H + .02, .13)
put(o, sum(np.sin(2 * np.pi * f * s) * np.exp(-s * d) for f, d in ((640, 9), (1190, 12), (2650, 16))), 6.25, .12); put(o, noise(80, 900, m) * np.exp(-s * 14), 6.72, .5); put(o, noise(400, 4000, m) * np.exp(-s * 4), 6.8, .12)
o += np.sin(2 * np.pi * 41 * t) * .16 * ramp(4.9, 5.3) * (1 - ramp(6.3, 6.8))
k = int(60 / 64 * SR)                                                     # wheel still ticking
at = 7.0
while at < 9.6: m2 = int(.01 * SR); put(o, noise(2500, 8000, m2) * np.exp(-np.arange(m2) / 80), at, .06); at += .07 + (at - 7) * .07
for at in (7.35, 8.15, 8.95): m3 = int(.75 * SR); put(o, noise(300, 1800, m3) * np.hanning(m3), at, .07)     # breathing
for f, g in ((220, .05), (277.2, .035), (329.6, .04)): o += np.sin(2 * np.pi * f * t) * g * ramp(7.6, 9) * (1 - ramp(9.4, 10))
o = np.tanh(o * 1.25); o *= ramp(0, .15) * (1 - ramp(9.7, 10)); o /= np.abs(o).max() / .9
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype(np.int16).tobytes())
