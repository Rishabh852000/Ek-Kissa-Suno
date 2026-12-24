"""Attractive TikTok thumbnail (1080x1920; text kept inside the 3:4 profile-grid crop).
usage: python tools/thumbnail.py episode.json out.jpg
Episode keys used (optional): "thumb": {"lines": ["SIE FIEL 3 KM", "AUS DEM HIMMEL"], "badge": "WAHRE GESCHICHTE",
  "face_scene": 7, "face_id": "juliane", "face_expression": "scared", "bg_scene": 6}
Falls back to cover_scene / cover_text / the first cast member."""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ep = json.load(open(sys.argv[1], encoding="utf-8")); out = Path(sys.argv[2])
th = ep.get("thumb", {}); n = len(ep["scenes"]); D = 4.0
lines = th.get("lines") or [ep.get("cover_text", ep["story_title"]).upper()]
badge = th.get("badge") or {"de": "WAHRE GESCHICHTE", "en": "TRUE STORY", "hi": "सच्ची कहानी"}.get(ep.get("language", "de"))
if ep.get("series_type") == "magic" and not th.get("badge"): badge = {"de": "MÄRCHEN", "en": "FAIRY TALE", "hi": "जादुई कहानी"}.get(ep.get("language", "de"))
bg_i = th.get("bg_scene", ep.get("cover_scene", 0))
face_id = th.get("face_id") or ep["cast"][0]["id"]
face_i = th.get("face_scene")
if face_i is None:   # first scene where the hero appears alone
    face_i = next((i for i, s in enumerate(ep["scenes"]) if [c["id"] for c in s["characters"]] == [face_id]), 0)

def shot(pg, scene_list, i, p=0.6):
    e = dict(ep); e["scenes"] = scene_list
    pg.evaluate(f"window.EP = {json.dumps(e)}; window.SCENES = {json.dumps([D * (k + 1) for k in range(len(scene_list))])}; window.THUMB = true; window.COVER = '';")
    pg.evaluate(f"render({D * i + D * p})")
    return base64.b64encode(pg.screenshot(type="jpeg", quality=92)).decode()

with sync_playwright() as p:
    try: b = p.chromium.launch(channel="chrome")
    except Exception: b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.goto(Path("animation/engine.html").resolve().as_uri())
    bg = shot(pg, ep["scenes"], bg_i)
    fs = dict(ep["scenes"][face_i]); ch = [dict(c) for c in fs["characters"] if c["id"] == face_id] or [dict(fs["characters"][0])]
    ch[0].update(x=0.5, to_x=None, facing="auto", action="stand")
    if th.get("face_expression"): ch[0]["expression"] = th["face_expression"]
    fs.update(characters=ch, camera="close", focus=ch[0]["id"], bubble=None, effects=[], props=[], card=None, view=None)
    face = shot(pg, [fs, fs], 0, 0.9)
    L = len(lines); size = [min(140, int(1240 / max(len(l), 1))) for l in lines]
    html = f"""<html><body style="margin:0;background:#0b1026;width:1080px;height:1920px;overflow:hidden;font-family:'Arial Black','Segoe UI Black',Impact,sans-serif">
<div style="position:absolute;left:-40px;right:-40px;top:{th.get("bg_shift", 380)}px;height:2000px;background:url(data:image/jpeg;base64,{bg}) center top/cover;-webkit-mask-image:linear-gradient(180deg,{"#000 0" if th.get("bg_shift", 380) <= 0 else "transparent 0"},#000 220px);filter:saturate(1.35) contrast(1.1) brightness(.95)"></div>
<div style="position:absolute;inset:0;background:radial-gradient(ellipse at 50% 55%,rgba(0,0,0,0) 35%,rgba(0,0,0,.5) 100%)"></div>
<div style="position:absolute;left:0;right:0;top:0;height:1010px;background:linear-gradient(180deg,rgba(0,0,0,.45),rgba(0,0,0,.6) 40%,rgba(0,0,0,0))"></div>
<div style="position:absolute;top:300px;left:0;right:0;text-align:center">
 <span style="display:inline-block;background:#e63946;color:#fff;font-size:54px;font-weight:900;padding:14px 34px;border-radius:14px;letter-spacing:2px;box-shadow:0 8px 0 #8b1d26;transform:rotate(-2deg)">● {badge}</span></div>
<div style="position:absolute;top:430px;left:30px;right:30px;text-align:center;line-height:1.02">
 {''.join(f'<div style="white-space:nowrap;font-size:{s}px;font-weight:900;color:{"#ffd23f" if k % 2 == 0 else "#ffffff"};-webkit-text-stroke:{max(10, s // 10)}px #000;paint-order:stroke fill;text-shadow:0 10px 0 #000,0 0 40px rgba(0,0,0,.6);transform:rotate(-2deg)">{l}</div>' for k, (l, s) in enumerate(zip(lines, size)))}</div>
<div style="position:absolute;left:610px;top:1110px;width:390px;height:390px;border-radius:50%;border:16px solid #ffd23f;box-shadow:0 0 0 10px #000,0 20px 50px rgba(0,0,0,.7);overflow:hidden;
 background:url(data:image/jpeg;base64,{face}) 50% {th.get("face_pos", 38 if ep.get("style", "human") == "human" else 53)}%/200% auto;"></div>
<svg style="display:{"block" if th.get("arrow", True) else "none"};position:absolute;left:330px;top:1180px" width="300" height="220" viewBox="0 0 300 220">
 <path d="M20 200 Q60 60 230 90" stroke="#000" stroke-width="34" fill="none" stroke-linecap="round"/><path d="M20 200 Q60 60 230 90" stroke="#e63946" stroke-width="20" fill="none" stroke-linecap="round"/>
 <path d="M200 40 L270 95 L195 140Z" fill="#e63946" stroke="#000" stroke-width="8" stroke-linejoin="round"/></svg>
<div style="position:absolute;left:0;right:0;top:1545px;text-align:center"><span style="background:rgba(0,0,0,.7);color:#fff;font-size:48px;font-weight:900;padding:10px 30px;border-radius:40px;border:4px solid #ffd23f">{ep['story_title']}</span></div>
</body></html>"""
    pg.set_content(html); pg.wait_for_timeout(300)
    pg.screenshot(path=str(out), type="jpeg", quality=93)
    b.close()
print("ok", out)
