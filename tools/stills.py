"""Render one still per scene (at 60% of each 4 s scene) into a contact sheet, without voice. usage: stills.py episode.json out.jpg"""
import json, sys, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
ep = json.load(open(sys.argv[1], encoding="utf-8")); out = Path(sys.argv[2])
n = len(ep["scenes"]); D = 4.0; scenes = [D * (i + 1) for i in range(n)]
tmp = out.parent / "stills_tmp"; tmp.mkdir(exist_ok=True)
with sync_playwright() as p:
    try: b = p.chromium.launch(channel="chrome")
    except Exception: b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto((Path("animation/engine.html").resolve()).as_uri())
    pg.evaluate(f"window.EP = {json.dumps(ep)}; window.SCENES = {json.dumps(scenes)}; window.HANDLE = '@geschichtenauski';")
    for i in range(n):
        pg.evaluate(f"render({D * i + D * float(sys.argv[3] if len(sys.argv) > 3 else 0.6)})")
        pg.screenshot(path=str(tmp / f"s{i:02d}.jpg"), type="jpeg", quality=80)
        if errs: print("ERROR scene", i, errs[0]); break
    b.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "s%02d.jpg"), "-vf", "scale=216:-1,tile=10x3", "-frames:v", "1", str(out)], check=True)
print("ok", n)
