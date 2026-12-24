"""Turns an episode JSON into 3D cartoon frames with Blender (EEVEE). Run tools3d/voices.py first.
blender -b --factory-startup -P tools3d/scene3d.py -- episode.json work_dir [--still 0.6] [--scenes 0,3,5] [--size 720] [--samples 12]"""
import bpy, json, os, sys, time
from pathlib import Path
from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit3d import *

args = sys.argv[sys.argv.index("--") + 1:]
def opt(n, d=None): return args[args.index(n) + 1] if n in args else d
EP = json.load(open(args[0], encoding="utf-8")); WORK = Path(args[1]).resolve()
TL = json.load(open(WORK / "timeline.json")); FPS = TL["fps"]
STILL = opt("--still"); ONLY = [int(x) for x in opt("--scenes", "").split(",") if x]
W = int(opt("--size", 720)); H = W * 16 // 9
OUT = WORK / ("stills" if STILL else "frames"); OUT.mkdir(exist_ok=True)

S = bpy.context.scene
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: S.render.engine = e; break
    except TypeError: pass
S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, H, 100
for k, v in (("taa_render_samples", int(opt("--samples", 12))), ("use_raytracing", False), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
    if hasattr(S.eevee, k): setattr(S.eevee, k, v)
S.view_settings.view_transform = "Standard"
S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 93; S.render.use_persistent_data = True
KINDS = {"robot": Bot, "frog": Frog}
CAST = {c["id"]: c for c in EP["cast"]}

def build(sc):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for col in (bpy.data.lights, bpy.data.curves, bpy.data.cameras):
        for b in list(col): col.remove(b)
    for m in list(bpy.data.meshes):
        if m.users == 0: bpy.data.meshes.remove(m)
    ups, ex = [], []; clouds = PLACES[sc["setting"]](sc["time"])
    if clouds:
        x0 = [c.location.x for c in clouds]
        def drift(t, p):
            for i, c in enumerate(clouds): c.location.x = x0[i] - t * (.5 + .1 * i)
        ups.append(drift)
    for pr in sc["props"]:
        k = pr["type"]; ups.append(banner3d(X(pr["x"]), EP.get("banner_text") or "Happy Birthday!") if k == "banner" else THINGS[k](X(pr["x"])))
        if k not in ("banner", "airplane", "door", "wall_clock"): ex.append((X(pr["x"]), {"sofa": 1.15, "cake_small": .3}.get(k, .55)))
    if sc["weather"] != "none": ups.append(bits(110, "snow", 1))
    if "confetti" in sc["effects"]: ups.append(bits(130, "confetti", 2))
    if "sparkles" in sc["effects"]: ups.append(bits(45, "sparkles", 3))
    if "fireworks" in sc["effects"]: ups.append(fireworks3d())
    people = [(c, KINDS.get(CAST[c["id"]]["kind"], Person)(CAST[c["id"]]["look"])) for c in sc["characters"]]
    cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = 50
    cam = link(bpy.data.objects.new("cam", cd)); S.camera = cam
    return [u for u in ups if u], people, ex, cam

def frame(sc, B, dt, dur, mouth):
    ups, people, ex, cam = B; fx = sc["effects"]; kinds = [q["type"] for q in sc["props"]]
    if "slowmo" in fx: dt *= .55
    p = dt / dur
    if "freeze" in fx and p > .5: p = .5; dt = dur * .5; mouth = .8
    for u in ups: u(dt, p)
    ext = list(ex)
    for n, (c, o) in enumerate(people):
        x = X(c["x"]); go = c.get("to_x") is not None; mv = go and p < .88
        yaw = {"left": -38, "right": 38}.get(c["facing"], 0)
        if go: yaw = 68 if X(c["to_x"]) > x else -68; x = lerp(x, X(c["to_x"]), clamp(p / .88))
        o.pose(c, x, yaw, dt, p, mouth if sc["speaker"] == c["id"] else 0, mv, n * 1.7); ext.append((x, .5))
    lo = min([x - r for x, r in ext], default=-1.6); hi = max([x + r for x, r in ext], default=1.6)
    cx = (lo + hi) / 2; dist = max(4.3, (hi - lo + .35) / .405); tz, cz, ox, e, m = 1.12, 1.55, 0, ease(p), sc["camera"]
    tz = max(1.05, .2 * dist)
    if "banner" in kinds: dist = max(dist, 8.2); tz = 1.75; cz = 1.8; cx = lerp(cx, 0, .6)
    if "wall_clock" in kinds: dist = max(dist, 7.2); tz = 1.45
    if sc["setting"] == "sky": cx, dist, tz, cz = 0, 9, 2.1, 2.1
    if "fireworks" in fx: dist = lerp(5.6, 9.4, e); tz = lerp(1.2, 2.5, e); cz = lerp(1.5, 2., e)
    elif m == "crash_zoom": dist *= lerp(1.35, 1, ease(p / .18)) * lerp(1, .95, p)
    elif m == "zoom_in": dist *= lerp(1.08, .92, e)
    elif m == "zoom_out": dist *= lerp(.92, 1.15, e)
    elif m == "orbit": ox = lerp(-1.3, 1.3, e)
    elif m in ("dolly", "pan"): ox = lerp(-.6, .5, e)
    elif m == "crane_down": cz += lerp(1.3, 0, e)
    elif m == "crane_up": cz += lerp(0, 1.1, e); dist *= lerp(1, 1.15, e)
    else: dist *= lerp(1.04, .98, e)
    sh = .05 * max(0, 1 - dt / .7) if "shake" in fx else 0
    cam.location = (cx + ox + sh * sin(dt * 70), -dist, cz + sh * cos(dt * 83)); cam.rotation_euler = (Vector((cx, 0, tz)) - cam.location).to_track_quat("-Z", "Y").to_euler()

PREV = [None]
def same(path):
    """True when the picture hardly differs from the previous one."""
    import numpy as np
    im = bpy.data.images.load(str(path)); a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    a = a[::29]; r = PREV[0] is not None and float(np.abs(a - PREV[0]).mean()) < 6e-5; PREV[0] = a; return r
t0 = time.time(); done = idx = 0
for i, sc in enumerate(EP["scenes"]):
    dur = TL["durs"][i]; n = round(dur * FPS)
    if not ONLY or i in ONLY:
        PREV[0] = None
        ks = [int(n * float(STILL))] if STILL else [k for k in range(n) if not (OUT / f"f{idx + k:05d}.jpg").exists()]     # resumes after a stop
        if ks: B = build(sc)
        for k in ks:
            frame(sc, B, k / FPS, dur, TL["mouth"][i][k] if k < len(TL["mouth"][i]) else 0)
            dst = OUT / (f"s{i:02d}.jpg" if STILL else f"f{idx + k:05d}.jpg"); tmp = WORK / "_now.jpg"
            S.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); data = tmp.read_bytes()
            if not STILL and (len(data) < 25000 or same(tmp) and not ("freeze" in sc["effects"] and k >= n // 2)):      # graphics driver gave up: same or empty picture
                print("GPU LOST at", idx + k, flush=True); os._exit(3)
            os.replace(tmp, dst); done += 1
        if ks: print(f"SCENE {i} ok, {done} frames, {(time.time() - t0) / done:.2f} s/frame", flush=True)
    idx += n
print("ALL DONE", done, flush=True)
