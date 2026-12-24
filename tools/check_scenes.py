"""Prove that everything a line names is on screen. usage: check_scenes.py episode.json out_folder
For each scene: every must_show tag, prop and character must be inside the picture (below the title, above the bottom edge)
at the middle of the scene. Also writes large contact sheets to look at with your own eyes (being in frame is not being recognisable)."""
import json, subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
from pathlib import Path
from playwright.sync_api import sync_playwright
ep = json.load(open(sys.argv[1], encoding="utf-8")); out = Path(sys.argv[2]); tmp = out / "check_tmp"; tmp.mkdir(parents=True, exist_ok=True)
SKIP = {"sinking", "capsize", "light_off", "ship_sinking", "green_water", "liner_sink"}; n = len(ep["scenes"]); D = 4.0; bad = 0
JS = """k => { let best = 0; for (const e of document.querySelectorAll(`[data-k="${k}"]`)) { const r = e.getBoundingClientRect(); if (r.width * r.height < 1) continue;
  const w = Math.min(r.right, 1080) - Math.max(r.left, 0), h = Math.min(r.bottom, 1700) - Math.max(r.top, 330); best = Math.max(best, w > 0 && h > 0 ? Math.max(w * h / (r.width * r.height), w * h / 370000) : 0); } return best; }"""
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome"); pg = b.new_page(viewport={"width": 1080, "height": 1920}); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(Path("animation/engine.html").resolve().as_uri())
    pg.evaluate(f"window.EP = {json.dumps(ep)}; window.SCENES = {json.dumps([D * (i + 1) for i in range(n)])}; window.HANDLE = '{'@geschichtenauski' if ep.get('language') == 'de' else '@ekkissasuno'}'")
    for i, s in enumerate(ep["scenes"]):
        want = [*s.get("must_show", []), *[q["type"] for q in s["props"]], *[c["id"] for c in s["characters"]]]
        pg.evaluate(f"render({D * i + D * .55})")
        low = {k: round(v, 2) for k in dict.fromkeys(want) if k not in SKIP and (v := pg.evaluate(JS, k)) < .6}
        if low: bad += 1; print("NOT VISIBLE scene", i + 1, low, "|", s["narration"])
        pg.screenshot(path=str(tmp / f"s{i:02d}.jpg"), type="jpeg", quality=85)
        if errs: sys.exit(f"ERROR scene {i + 1}: {errs[0]}")
    b.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "s%02d.jpg"), "-vf", "scale=324:-1,tile=5x2:padding=6", str(out / "check_%d.jpg")], check=True)
print(f"{n - bad}/{n} scenes show everything they name")
