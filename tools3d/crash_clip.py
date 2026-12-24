"""10-second cinematic test clip: a boy on a bicycle is clipped by a car, falls on the grass and sits up. No blood.
blender --gpu-backend opengl -b --factory-startup -P tools3d/crash_clip.py -- out_dir [--at 1.2,3.4] [--size 720] [--samples 24]"""
import bpy, bmesh, math, os, random, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
from human3d import *
args = sys.argv[sys.argv.index("--") + 1:]
def opt(n, d=None): return args[args.index(n) + 1] if n in args else d
WORK = Path(args[0]).resolve(); FR = WORK / "frames"; FR.mkdir(parents=True, exist_ok=True); FPS, N, HIT = 24, 240, 4.9
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def Q(axis, deg): return Quaternion({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], rad(deg))
S = bpy.context.scene; random.seed(5); rng = np.random.default_rng(5)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ------------------------------------------------------------ surroundings
def quads(P, m, name="q"):
    """P: (n, 4, 3) array of quads as one mesh."""
    n = len(P); me = bpy.data.meshes.new(name); me.vertices.add(n * 4); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(n * 4); me.loops.foreach_set("vertex_index", np.arange(n * 4, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, n * 4, 4, dtype=np.int32)); me.update(calc_edges=True)
    for x in (m if isinstance(m, list) else [m]): me.materials.append(x)
    if isinstance(m, list): me.polygons.foreach_set("material_index", rng.integers(0, len(m), n).astype(np.int32))
    return me
def place(me, loc=(0, 0, 0), rz=0., k=1.): o = link(bpy.data.objects.new(me.name, me)); o.location = loc; o.rotation_euler.z = rz; o.scale = (k,) * 3; return o
def setting():
    cube((0, 0, -.06), (260, 7, .1), mat("#3d3f43", .85, bump=.5, bscale=55, vary=.22)); W = mat("#e6e6e0", .7, vary=.08, bscale=30)
    for i in range(-20, 22): cube((i * 6, 0, -.008), (3, .13, .006), W)
    for y in (-3.3, 3.3): cube((0, y, -.008), (260, .11, .006), W)
    for y in (-1, 1): cube((0, y * 3.6, -.01), (260, .2, .16), mat("#a9a69e", .85, bump=.3, bscale=25, vary=.1), bevel=.02)
    cube((0, 5, 0), (260, 2.6, .12), mat("#b9b2a5", .85, bump=.3, bscale=18, vary=.1)); cube((0, -23.7, -.04), (260, 40, .1), mat("#4f6f2c", .95, vary=.35, bscale=1.2)); cube((0, 66, -.06), (400, 120, .1), mat("#5d7d36", .95, vary=.3, bscale=.7))
    # grass blades near the cameras
    n = 110000; x = rng.uniform(-26, 16, n); y = -3.72 - 9 * rng.random(n) ** 1.5; a = rng.uniform(0, pi, n); h = rng.uniform(.05, .13, n); w = .006; dx, dy = np.cos(a) * w, np.sin(a) * w; lx, ly = rng.normal(0, .03, n), rng.normal(0, .03, n); z = np.full(n, .005)
    P = np.stack([np.stack([x - dx, y - dy, z], 1), np.stack([x + dx, y + dy, z], 1), np.stack([x + dx * .3 + lx, y + dy * .3 + ly, h], 1), np.stack([x - dx * .3 + lx, y - dy * .3 + ly, h], 1)], 1); place(quads(P, [mat("#5f8a2e", .7), mat("#7ba23c", .7), mat("#476f24", .7)], "grass"))
    # leafy trees, three shapes used many times
    trees = []
    for t in range(3):
        n = 9000; B = [(0, 0, 4.2, 1.7)] + [(random.uniform(-1.3, 1.3), random.uniform(-1.3, 1.3), random.uniform(3.2, 5.4), random.uniform(.9, 1.3)) for _ in range(8)]; b = np.array(B)[rng.integers(0, 9, n)]; d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; c = b[:, :3] + d * (b[:, 3] * rng.uniform(.75, 1.03, n))[:, None]
        u = rng.normal(size=(n, 3)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, d); v /= np.linalg.norm(v, axis=1)[:, None] + 1e-6; s = rng.uniform(.07, .13, n)[:, None]; trees.append(quads(np.stack([c - u * s, c - v * s * .6, c + u * s, c + v * s * .6], 1), [mat("#4f7f2a", .6), mat("#6d9a35", .6), mat("#3a6622", .6)], "leaves"))
    bark = mat("#5b4433", .95, bump=.9, bscale=14)
    for i in range(15):
        for y in (7.2, -12.5 - 3 * (i % 2)):
            x = -48 + i * 7.5 + random.uniform(-1, 1); k = random.uniform(.85, 1.25); place(trees[i % 3], (x, y, 0), random.uniform(0, 6), k); tube((x, y, 0), (x, y, 3.6 * k), .17 * k, bark, r2=.09 * k)
    # houses across the road
    glass, white, roof = mat("#27343f", .08, metal=.4), mat("#f2efe8", .6), mat("#8c4634", .8, bump=.6, bscale=9, vary=.2)
    for i, c in enumerate(("#e8d9b8", "#d9a78a", "#cfd8d2", "#e6c98f", "#c9b7a6", "#e4ddd0", "#d6b08c", "#cdd3da", "#ead7b0")):
        x = -52 + i * 13; w, h = random.uniform(8.5, 10.5), random.uniform(5.4, 6.8); y = 14; cube((x, y, h / 2), (w, 8, h), mat(c, .9, bump=.2, bscale=20, vary=.05)); bm = bmesh.new(); a = [bm.verts.new((x + sx * (w / 2 + .5), y + sy, sz)) for sx in (-1, 1) for sy, sz in ((-4.6, h - .1), (0, h + 2.7), (4.6, h - .1))]
        for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (0, 2, 5, 3)): bm.faces.new([a[j] for j in f])
        obj(bm, roof, smooth=False)
        for fl in (1.6, 4.3):
            for j in range(4):
                wx = x - w / 2 + w * (j + .5) / 4
                if fl < 2 and j == 1: cube((wx, 9.97, 1.1), (1.05, .12, 2.2), mat("#5a3b28", .6)); continue
                cube((wx, 9.98, fl), (1.25, .1, 1.45), white); cube((wx, 9.93, fl), (1.05, .06, 1.25), glass); cube((wx, 9.9, fl), (.05, .05, 1.25), white)
    for i in range(6): x = -45 + i * 18; P = mat("#30363b", .5, metal=.5); tube((x, 4.1, 0), (x, 4.1, 5), .055, P); tube((x, 4.1, 5), (x, 3, 5.2), .04, P); ball((x, 2.9, 5.15), (.28, .12, .06), P)
    for x, y, r, h in ((-70, 120, 60, 26), (10, 140, 80, 34), (90, 120, 60, 24)): ball((x, y, -4), (r, 30, h), mat("#5f7f63", 1., vary=.2, bscale=.06))
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); sk = nt.nodes.new("ShaderNodeTexSky"); kinds = [e.identifier for e in sk.bl_rna.properties["sky_type"].enum_items]
    for k in ("MULTIPLE_SCATTERING", "SINGLE_SCATTERING", "NISHITA"):
        if k in kinds: sk.sky_type = k; break
    sk.sun_disc = False; sk.sun_elevation = rad(24); sk.sun_rotation = rad(205); nt.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(opt("--sky", .125))
    l = bpy.data.lights.new("sun", "SUN"); l.energy = 5.4; l.angle = .012; l.color = (1, .8, .58); o = link(bpy.data.objects.new("sun", l)); o.rotation_euler = V((.55, .72, -.5)).to_track_quat("-Z", "Y").to_euler()

# ------------------------------------------------------------ bicycle and car
def torus(bm, r, k, wide=1., T=72, n=12):
    V_ = [[bm.verts.new(((r + k * cos(b)) * cos(a), k * wide * sin(b), (r + k * cos(b)) * sin(a))) for b in np.linspace(0, 2 * pi, n, False)] for a in np.linspace(0, 2 * pi, T, False)]
    for i in range(T):
        for j in range(n): bm.faces.new((V_[i][j], V_[i][(j + 1) % n], V_[(i + 1) % T][(j + 1) % n], V_[(i + 1) % T][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
def wheel(parent, c, r):
    w = empty(c, parent); bm = bmesh.new(); torus(bm, r, .017); obj(bm, mat("#17181a", .85), w); bm = bmesh.new(); torus(bm, r - .022, .008, 1.4)
    for i in range(24): a = 2 * pi * i / 24; cap(bm, (0, .025 * (-1) ** i, 0), (cos(a) * (r - .02), 0, sin(a) * (r - .02)), .0014, .0014, 5, False)
    cap(bm, (0, -.045, 0), (0, .045, 0), .02, .02, 12); obj(bm, mat("#c9ced4", .25, metal=1.), w); return w
class Bike:
    BB = V((-.02, 0, .285)); BAR = V((.45, 0, 1.0)); SAD = V((-.21, 0, .93))
    def __init__(s):
        r = s.root = empty(); F = mat("#0d8f86", .25, metal=.3, coat=.8); D = mat("#1a1c1f", .6); C = mat("#c9ced4", .25, metal=1.); RA, FA = V((-.45, 0, .34)), V((.59, 0, .34)); HT, HB, ST = V((.4, 0, .84)), V((.435, 0, .7)), V((-.17, 0, .78))
        s.w = [wheel(r, RA, .323), wheel(r, FA, .323)]
        for a, b, k in ((HT, HB, .023), (ST, HT + V((.005, 0, -.03)), .018), (s.BB, HB, .022), (s.BB, ST, .018)): tube(a, b, k, F, r)
        for y in (.055, -.055): tube(ST + V((0, 0, -.04)), RA + V((0, y, 0)), .009, F, r); tube(s.BB, RA + V((0, y, 0)), .011, F, r); tube(HB + V((.005, y * .9, -.02)), FA + V((0, y, 0)), .013, F, r)
        tube(HB + V((.005, .05, -.02)), HB + V((.005, -.05, -.02)), .014, F, r); tube(ST, s.SAD + V((0, 0, -.03)), .014, C, r); tube(HT, V((.385, 0, .97)), .014, D, r); tube(V((.385, 0, .97)), V((.45, 0, 1.0)), .016, D, r); tube((.45, .29, 1.0), (.45, -.29, 1.0), .012, D, r)
        for y in (1, -1): tube((.45, y * .19, 1.), (.45, y * .29, 1.), .017, mat("#0e0f10", .9), r); tube((.47, y * .17, .995), (.5, y * .26, .975), .006, C, r)
        bm = bmesh.new(); ell(bm, s.SAD + V((-.06, 0, 0)), (.1, .075, .032)); ell(bm, s.SAD + V((.07, 0, .004)), (.11, .028, .024)); melt(bm, .008, D).parent = r
        ball((.5, 0, .93), (.03, .035, .035), mat("#fff3d0", .2, emit=3.), r); ball((-.27, 0, .78), (.014, .022, .03), mat("#ff2a1a", .2, emit=2.5), r)
        s.cr = empty(s.BB, r); bm = bmesh.new(); cap(bm, (0, -.045, 0), (0, -.05, 0), .09, .09, 36, False); obj(bm, mat("#6d7379", .35, metal=1.), s.cr, False); s.ped = []
        for k in (1, -1): tube((0, k * .06, 0), (k * .17, k * .075, 0), .011, D, s.cr); q = empty((k * .17, k * .115, 0), s.cr); s.ped.append(q); cube((0, 0, 0), (.095, .085, .022), D, q)
    def set(s, M, ang, crank):
        s.root.matrix_world = M; s.cr.rotation_euler.y = crank
        for w in s.w: w.rotation_euler.y = ang
        for q in s.ped: q.rotation_euler.y = -crank
    def pedal(s, M, crank, k): return M @ (s.BB + V((k * .17 * cos(crank), k * .115, -k * .17 * sin(crank))))
def loft(st, ring, m, parent, sub=2, close=True):
    """st: list of stations, ring(station) -> closed list of points."""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in ring(q)] for q in st]
    for a, b in zip(R, R[1:]):
        for i in range(len(a)): j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    if close: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = obj(bm, m, parent)
    if sub: x = o.modifiers.new("s", "SUBSURF"); x.levels = x.render_levels = sub
    return o
class Car:
    def __init__(s):
        r = s.root = empty(); P = mat("#b3131b", .28, metal=.45, coat=1.); D = mat("#0f1113", .7); G = mat("#0b1116", .04, metal=.35); C = mat("#c4c9cf", .2, metal=1.); X = (1.32, -1.3)
        T = [(-2.12, .7, .42, .8), (-2.08, .82, .3, .93), (-1.8, .88, .25, .99), (-1.3, .9, .22, .98), (-.6, .9, .2, .95), (.2, .9, .2, .94), (.9, .9, .21, .93), (1.35, .89, .23, .89), (1.8, .86, .26, .82), (2.06, .78, .32, .73), (2.13, .64, .42, .64)]
        def ring(q):
            x, w, b, h = q; H = [(0, b), (.55 * w, b), (.93 * w, b + .03), (w, b + .16), (1.01 * w, lerp(b, h, .55)), (.97 * w, lerp(b, h, .84)), (.86 * w, h - .01), (.5 * w, h + .015), (0, h + .025)]; return [V((x, y, z)) for y, z in H] + [V((x, -y, z)) for y, z in H[-2:0:-1]]
        body = loft(T, ring, P, r)
        for x in X:
            for y in (1, -1):
                bm = bmesh.new(); cap(bm, (x, y * .6, .33), (x, y * 1.2, .33), .385, .385, 40, False); c = obj(bm, D); c.hide_render = c.hide_viewport = True; c.parent = r; b = body.modifiers.new("cut", "BOOLEAN"); b.object = c; b.operation = "DIFFERENCE"; b.solver = "EXACT"
                bm = bmesh.new(); cap(bm, (x, y * .6, .33), (x, y * .66, .33), .39, .39, 30, False); obj(bm, D, r)
        cube((0, 0, .34), (3.5, 1.2, .3), D, r)
        K = [(-1.72, .72, .97), (-1.35, .66, 1.3), (-.95, .62, 1.43), (-.3, .61, 1.475), (.2, .615, 1.44), (.6, .64, 1.22), (1.08, .7, .93)]
        def cab(q, e=0.): x, w, z = q; return [V((x, .84, .86)), V((x, lerp(.84, w, .5) + .02, lerp(.86, z, .5))), V((x, w + e, z - .03 + e)), V((x, w * .8, z + e)), V((x, 0, z + .02 + e)), V((x, -w * .8, z + e)), V((x, -w - e, z - .03 + e)), V((x, -lerp(.84, w, .5) - .02, lerp(.86, z, .5))), V((x, -.84, .86))]
        loft(K, cab, G, r)
        def top(q): x, w, z = q; w -= .015; return [V((x, w, z - .05)), V((x, w * .85, z + .012)), V((x, 0, z + .034)), V((x, -w * .85, z + .012)), V((x, -w, z - .05)), V((x, 0, z - .03))]
        loft([(-1.3, .655, 1.335), (-.95, .635, 1.445), (-.3, .625, 1.49), (.18, .63, 1.455), (.3, .635, 1.4)], top, P, r)
        for y in (1, -1):
            for a, b, k in (((.98, .8 * y, .95), (.27, .6 * y, 1.41), .03), ((-1.72, .76 * y, .98), (-1.0, .6 * y, 1.415), .045), ((-.28, .835 * y, .93), (-.36, .62 * y, 1.44), .03), ((.27, .6 * y, 1.41), (-.3, .605 * y, 1.455), .025), ((-.3, .605 * y, 1.455), (-1.0, .6 * y, 1.415), .025)): tube(a, b, k, P, r)
            m = ball((.78, y * .98, 1.0), (.075, .115, .075), P, r); tube((.78, y * .8, .95), (.78, y * .95, .98), .02, D, r)
            ball((1.93, y * .62, .665), (.17, .2, .065), mat("#fff6df", .1, emit=5.), r, Q("z", y * -28)); ball((-2.035, y * .66, .8), (.07, .17, .075), mat("#d01212", .2, emit=1.), r, Q("z", y * 22)); s.hz = getattr(s, "hz", []); s.hz.append(ball((-2.06, y * .67, .9), (.05, .12, .022), mat("#ff8a10", .2, emit=9.), r, Q("z", y * 22)))
            cube((-.1, y * .912, .78), (.16, .015, .03), C, r, .005); cube((.12, y * .905, .6), (2.1, .02, .035), D, r)
            for x in (.62, -.32, -1.02): cube((x, y * .897, .66), (.012, .03, .46), D, r)
        cube((2.09, 0, .45), (.09, .95, .15), D, r, .03); cube((2.1, 0, .6), (.07, .6, .05), D, r, .015); cube((2.15, 0, .46), (.02, .46, .1), mat("#f3f3f0", .5), r); cube((-2.13, 0, .62), (.03, .46, .1), mat("#f3f3f0", .5), r)
        s.w = []
        for x in X:
            for y in (1, -1):
                w = empty((x, y * .79, .33), r); s.w.append(w); bm = bmesh.new(); cap(bm, (0, -.1, 0), (0, .1, 0), .325, .325, 44, False); o = obj(bm, mat("#141517", .9), w); b = o.modifiers.new("b", "BEVEL"); b.width = .03; b.segments = 3
                bm = bmesh.new(); cap(bm, (0, y * .06, 0), (0, y * .104, 0), .215, .215, 40, False); obj(bm, mat("#2a2d31", .5, metal=.8), w)
                for i in range(10): a = i * pi / 5; tube((cos(a) * .03, y * .108, sin(a) * .03), (cos(a) * .205, y * .108, sin(a) * .205), .017, C, w)
                ball((0, y * .112, 0), (.045, .02, .045), C, w)
        s.brake = [ball((-2.05, y * .66, .8), (.075, .165, .07), mat("#ff1408", .2, emit=9.), r, Q("z", y * 22)) for y in (1, -1)]
    def set(s, x, y, yaw, dist, brake, t, pitch=0.):
        s.root.location = (x, y, 0); s.root.rotation_euler = (0, pitch, yaw)
        for w in s.w: w.rotation_euler.y = dist / .325
        for b in s.brake: b.hide_render = not brake
        for h in s.hz: h.hide_render = not (t > 7.3 and (t % .8) < .45)

# ------------------------------------------------------------ story
def warp(t):   # slow motion around the hit
    if t < HIT - .1: return t
    a = HIT - .1; return a + (t - a) * .34 if t < 6.7 else a + (6.7 - a) * .34 + (t - 6.7)
UP = V((0, 0, 1))
def ride(bike, M, crank, look=0.):
    p = dict(pos=M @ V((-.2, 0, 1.03)), rot=M.to_quaternion() @ Q("y", 22), torso=Q("y", 20), head=Q("y", -30) @ Q("z", look), world=("handL", "handR", "footL", "footR"), blink=0., open=0.)
    for n, k in (("L", 1), ("R", -1)):
        p["hand" + n] = M @ (Bike.BAR + V((-.055, k * .245, .045))); p["elbow" + n] = V((-.3, k * .8, -.5)); p["knee" + n] = V((1, k * .06, .1)); a = crank * 1.; q = bike.pedal(M, a, k); p["foot" + n] = q + M.to_3x3() @ V((-.085, 0, .105)); p["footdir" + n] = Q("y", 8 + 10 * sin(a + (0 if k > 0 else pi))); p["handdir" + n] = Q("y", -104)
    return p
def loose(pos, rot, torso, head, hands, feet, knees=((1, .2, .2), (1, -.2, .2)), elbows=((-.4, .6, 0), (-.4, -.6, 0)), blink=0., open_=0.):
    p = dict(pos=V(pos), rot=rot, torso=torso, head=head, world=(), blink=blink, open=open_)
    for i, n in enumerate("LR"): p["hand" + n] = V(hands[i]); p["foot" + n] = V(feet[i]); p["elbow" + n] = V(elbows[i]); p["knee" + n] = V(knees[i]); p["footdir" + n] = Q("y", 25); p["handdir" + n] = Q("y", -25)
    return p
def local(p, man):   # world targets -> relative ones, so the pose can blend into a fall
    R = p["rot"].to_matrix(); C = R @ p["torso"].to_matrix(); o = dict(p); w = p["pos"] + R @ (J["waist"] - J["pelvis"])
    for n in "LR": o["hand" + n] = C.inverted() @ (p["hand" + n] - (w + C @ (J["sho" + n] - J["waist"]))); o["foot" + n] = R.inverted() @ (p["foot" + n] - (p["pos"] + R @ (J["hip" + n] - J["pelvis"])))
    o["world"] = (); return o
RY = -2.72
def animate(t, man, bike, car):
    w = warp(t); u = w - HIT; ang = 5.5 * w / .34; crank = 5.6 * min(w, HIT); x = 5.5 * u
    # car
    if u < 0: sw = ease((u + .75) / .75); car.set(-1.6 + 13 * u, -.95 - .78 * sw, -.09 * sin(sw * pi), 13 * u, False, t)
    else: k = min(u, 1.44); d = 13 * k - 4.51 * k * k; car.set(-1.6 + d, lerp(-1.73, -1.0, ease(u / 1.3)), .1 * sin(clamp(u / 1.3) * pi), d, True, t, .022 * (1 - ease((u - 1.3) / .3)) if u < 1.6 else 0)
    # bicycle
    sway = .035 * sin(crank)
    if u < 0: M = Matrix.Translation((x, RY + .02 * sin(w * 2), 0)) @ Matrix.Rotation(sway * (1 - ease((u + .3) / .3)), 4, "X"); bike.set(M, ang, crank)
    else:
        k = min(u, 1.5); f = ease(u / .6); M = Matrix.Translation((4.6 * k - 1.35 * k * k, RY - .75 * ease(u / 1.1), .14 * max(0, sin(clamp(u / .6) * pi)) + .05 * f)) @ Matrix.Rotation(-1.15 * ease(u / 1.1), 4, "Z") @ Matrix.Rotation(rad(83) * f, 4, "X"); bike.set(M, 5.5 * HIT / .34 + 26 * (1 - math.exp(-u * .55)), crank)
    # boy
    if u < 0: p = ride(bike, M, crank, 38 * ease((u + .55) / .25)); p["blink"] = 1. if t % 2.3 < .12 else 0.; p["open"] = .9 * ease((u + .45) / .3); man.pose(p); return p["pos"], M
    M0 = Matrix.Translation((0, RY, 0)); a = local(ride(bike, M0, 5.6 * HIT, 38), man); a["open"] = .9; q0 = a["rot"]
    land = .62; T = clamp(u / land); pos = V((5.5 * min(u, land), RY - 2.4 * min(u, land), 1.03 + 1.65 * min(u, land) - 4.9 * min(u, land) ** 2)); s2 = clamp((u - land) / .85); g = 1 - (1 - s2) ** 2; pos += V((1.75 * g, -.75 * g, 0)); pos.z = max(pos.z, .19 + .1 * abs(sin(s2 * pi * 1.5)) * (1 - s2))
    # turns once around its length while flying and rolling
    roll = lerp(0, 95, ease(T)) + 445 * g; air = loose(pos, Q("z", -10 * T + 35 * g) @ Q("x", roll) @ Q("y", lerp(22, 78, ease(T)) + 12 * g), Q("y", 25), Q("y", 5), ((.34, .22, .12), (.3, -.3, -.05)), ((.32, .1, -.55), (.12, -.14, -.68)), open_=.8 * (1 - s2), blink=clamp(u / .4))
    p = mix(a, air, ease(u / .27)); p["pos"] = pos; p["world"] = ()
    down = loose((pos.x, pos.y, .17), Q("z", 205) @ Q("y", -90), Q("y", 4), Q("z", 12), ((.1, .3, -.38), (.12, -.36, -.3)), ((.1, .08, -.78), (.35, -.1, -.6)), blink=1.)
    sit = loose((pos.x, pos.y, .13), Q("z", 205) @ Q("y", -14), Q("y", 26), Q("y", 6) @ Q("z", 26), ((-.14, .17, -.45), (.05, .075, .33)), ((.63, .1, -.18), (.5, -.1, -.15)), knees=((.3, .3, 1), (.2, -.2, 1)), elbows=((-1, .4, 0), (.35, -1, .1)))
    if s2 >= .75: p = mix(p, down, ease((u - land - .64) / .3))
    k = ease((t - 7.95) / 1.15)
    if k > 0:
        sit["blink"] = 1. if 8.95 < t < 9.05 or 9.4 < t < 9.5 else 0.; sit["head"] = Q("y", 6 + 4 * sin(t * 5) * (t > 9)) @ Q("z", 24 - 20 * cos((t - 8.6) * 2.2)); p = mix(down, sit, k); p["blink"] = sit["blink"] if k > .5 else 1 - k * 2; p["pos"] = V((pos.x, pos.y, lerp(.17, .13, k)))
    man.pose(p); return p["pos"], M
def camera(cam, t, P, M):
    cd = cam.data; c = M.translation if t < HIT else P; w = warp(t)
    if t < 2.5: k = t / 2.5; loc = V((c.x + lerp(-.5, 1.75, ease(k)), RY - lerp(3.5, 2.75, k), lerp(.75, 1.25, k))); tgt = V((c.x + .08, RY, lerp(.82, 1.05, k))); cd.lens = lerp(33, 40, k)
    elif t < 4.35: k = (t - 2.5) / 1.85; loc = V((c.x + lerp(4.6, 3.7, k), RY - .75, 1.12)); tgt = V((c.x, RY + .12, 1.08)); cd.lens = lerp(56, 62, k)
    elif t < 6.75: k = (t - 4.35) / 2.4; f = c.x if t < HIT else P.x; loc = V((max(.6, f * .8 + 1.0), -8.0, lerp(.62, .8, k))); tgt = V((max(f, -2.2) + (.2 if t < HIT else .2 - .45 * ease((t - HIT) / 1.2)), lerp(RY, P.y, .5), 1.2 - .3 * k)); cd.lens = lerp(45, 40, k)
    else: k = (t - 6.75) / 3.25; loc = V((lerp(3.2, 3.55, ease(k)), lerp(-7.7, -7.2, ease(k)), lerp(.45, .62, ease(k)))); tgt = V((lerp(P.x, 5.35, .3) - .22 * ease((t - 7) / 1.2), lerp(P.y, -4.9, .3), lerp(.62, .72, ease(k)))); cd.lens = lerp(36, 47, ease(k))
    sh = .035 * math.exp(-max(0, t - HIT) * 3) if t > HIT else .004; loc += V((sin(t * 61) * sh, cos(t * 47) * sh, sin(t * 53 + 1) * sh)); cam.location = loc; cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    cd.dof.use_dof = True; cd.dof.focus_distance = (V((P.x, P.y, .9 if t < 6.7 else .5)) - loc).length; cd.dof.aperture_fstop = 1.6 if 2.5 <= t < 4.35 else 2.8

# ------------------------------------------------------------ render
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: S.render.engine = e; break
    except TypeError: pass
W = int(opt("--size", 720)); S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = W, W * 16 // 9, 100
for k, v in (("taa_render_samples", int(opt("--samples", 24))), ("use_raytracing", "--rt" in args), ("shadow_ray_count", 1), ("shadow_step_count", 6)):
    if hasattr(S.eevee, k): setattr(S.eevee, k, v)
S.view_settings.view_transform = "AgX"
try: S.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
S.view_settings.exposure = float(opt("--exp", 0)); S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94; S.render.use_persistent_data = True
t0 = time.time(); setting(); man, bike, car = Human(), Bike(), Car(); cd = bpy.data.cameras.new("cam"); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.clip_end = 600; cam = link(bpy.data.objects.new("cam", cd)); S.camera = cam
print("built in", round(time.time() - t0, 1), "s", flush=True); at = opt("--at"); t0 = time.time(); done = 0; prev = None
for i, t in enumerate([float(x) for x in at.split(",")] if at else [k / FPS for k in range(N)]):
    dst = WORK / f"test_{i:02d}.jpg" if at else FR / f"f{i:05d}.jpg"
    if not at and dst.exists(): continue
    P, M = animate(t, man, bike, car); camera(cam, t, P, M)
    if "--face" in args: h = man.head.matrix_world; cam.location = h @ V((.75, -.28 if i % 2 else -.02, .1)); cam.rotation_euler = (h @ V((0, 0, .08)) - cam.location).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = 70; cam.data.dof.use_dof = False
    tmp = WORK / "_now.jpg"; S.render.filepath = str(tmp); bpy.ops.render.render(write_still=True); d = tmp.read_bytes()
    if not at and (len(d) < 25000 or d == prev): print("GPU LOST at", i, flush=True); os._exit(3)
    prev = d; os.replace(tmp, dst); done += 1; print(f"SHOT {t:.2f} {(time.time() - t0) / done:.2f} s/frame", flush=True)
print("ALL DONE", done, flush=True)
