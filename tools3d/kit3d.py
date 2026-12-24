"""3D cartoon kit for Blender: materials, people, the Claude robot, a frog, places and party things."""
import bpy, bmesh, math, random
from mathutils import Vector

sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians
def X(x): return (x - .5) * 9.0
def clamp(v, a=0., b=1.): return max(a, min(b, v))
def ease(v): v = clamp(v); return v * v * (3 - 2 * v)
def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------ materials and meshes
MATS, MESH = {}, {}
def linear(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c] + [1]
def mat(hexc, rough=.55, emit=0., metal=0.):
    key = (hexc, rough, emit, metal)
    if key not in MATS:
        m = bpy.data.materials.new(str(key)); m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = linear(hexc); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
        if emit: b.inputs["Emission Color"].default_value = linear(hexc); b.inputs["Emission Strength"].default_value = emit
        MATS[key] = m
    return MATS[key]
def base_mesh(kind):
    if kind in MESH: return MESH[kind]
    bm = bmesh.new()
    if kind in ("ball", "half"):
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=20, radius=1)
        if kind == "half": bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context="VERTS")
    elif kind == "box": bmesh.ops.create_cube(bm, size=1)
    else:
        n, r2 = {"cyl": (32, 1), "cone": (32, 0), "mount": (7, 0), "taper": (32, .68)}[kind]
        bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=1, radius2=r2, depth=1)
    me = bpy.data.meshes.new(kind); bm.to_mesh(me); bm.free()
    if kind not in ("box", "mount"):
        for p in me.polygons: p.use_smooth = len(p.vertices) <= 4
    me.materials.append(mat("#ffffff")); me.use_fake_user = True
    MESH[kind] = me; return me
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def add(kind, loc, scale, color, parent=None, rot=(0, 0, 0), bevel=0., **mk):
    me = base_mesh(kind); sc = tuple(scale) if hasattr(scale, "__len__") else (scale,) * 3
    if bevel:                                   # real size, so the round edge is even
        me = me.copy(); me.use_fake_user = False
        for v in me.vertices: v.co = Vector((v.co.x * sc[0], v.co.y * sc[1], v.co.z * sc[2]))
        for p in me.polygons: p.use_smooth = True
        sc = (1, 1, 1)
    o = link(bpy.data.objects.new(kind, me), parent); o.location = loc; o.scale = sc; o.rotation_euler = rot
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = mat(color, **mk)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 4; b.harden_normals = True
    return o
def empty(loc=(0, 0, 0), parent=None):
    o = link(bpy.data.objects.new("e", None), parent); o.location = loc; return o
def text3d(txt, loc, size, color, parent=None):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = .02
    try: cu.font = bpy.data.fonts.load("C:/Windows/Fonts/ariblk.ttf", check_existing=True)
    except Exception: pass
    o = link(bpy.data.objects.new("t", cu), parent); o.location = loc; o.rotation_euler = (pi / 2, 0, 0); cu.materials.append(mat(color, emit=.3)); return o
def lamp(kind, loc, energy, color=(1, 1, 1), size=2., parent=None):
    d = bpy.data.lights.new("l", kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    if kind == "SUN": d.angle = .15
    if kind == "POINT": d.shadow_soft_size = .3
    o = link(bpy.data.objects.new("l", d), parent); o.location = loc
    if kind != "POINT": o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def world(color, strength):
    s = bpy.context.scene; w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = linear(color); b.inputs[1].default_value = strength

# ------------------------------------------------------------ people
SKIN = {"light": "#f6cfae", "medium": "#f0b88c", "dark": "#8d5a3b"}
COL = {"red": "#e63946", "orange": "#ff8a3d", "yellow": "#ffd23f", "green": "#43b649", "teal": "#2a9d8f", "blue": "#3a86ff", "navy": "#2f55c8",
       "purple": "#8e44ec", "pink": "#ff5fa2", "brown": "#8b5a34", "black": "#2b2d3a", "white": "#f4f4f8", "grey": "#9aa0aa", "maroon": "#8c1c3a"}
class Person:
    """Chibi person, about 1.95 high, facing the camera (-Y)."""
    def __init__(s, look):
        s.root = empty(); s.hip = empty((0, 0, .55), s.root); s.spine = empty((0, 0, 0), s.hip)
        sk, top, leg, fem = SKIN[look["skin"]], COL[look["outfit"]], COL[look["pants"]], look["gender"] == "female"
        if fem: add("taper", (0, 0, .2), (.37, .3, .62), top, s.spine, rough=.7)
        else: add("ball", (0, 0, .25), (.27, .22, .37), top, s.spine, rough=.7); add("cyl", (0, 0, .53), (.13, .12, .07), "#e8e8f0", s.spine)
        add("cyl", (0, 0, .58), (.09, .09, .14), sk, s.spine)
        h = s.head = empty((0, 0, .66), s.spine); add("ball", (0, 0, .36), (.43, .39, .41), sk, h, rough=.5)
        for e in (-1, 1): add("ball", (e * .42, 0, .32), (.07, .06, .1), sk, h)
        hair = "#2a1a14" if fem else "#1b1716"
        add("half", (0, .05, .42), (.465, .43, .42), hair, h, rot=(rad(-16), 0, 0), rough=.35)
        if look["hair"] == "cap": add("half", (0, 0, .47), (.48, .46, .36), top, h); add("cyl", (0, -.42, .5), (.3, .26, .04), top, h)
        elif fem:
            add("ball", (0, .2, .16), (.45, .25, .56), hair, h, rough=.35)
            for e in (-1, 1):
                add("ball", (e * .37, .02, .1), (.12, .17, .42), hair, h, rough=.35); add("ball", (e * .19, -.29, .64), (.24, .1, .13), hair, h, rot=(0, e * rad(28), 0), rough=.35)
            add("ball", (.33, -.2, .68), .06, "#ffd23f", h, emit=.3)
        else:
            for i, e in enumerate((-.24, -.08, .08, .24)): add("cone", (e, -.24, .74 + .03 * (i % 2)), (.13, .11, .28), hair, h, rot=(rad(40), rad(e * 90), 0), rough=.35)
        s.eyes, s.brows, s.pup, s.smile = [], [], [], []
        for e in (-1, 1):
            g = empty((e * .155, -.345, .36), h); s.eyes.append(g); add("ball", (0, 0, 0), (.1, .05, .125), "#ffffff", g, rough=.2)
            p = empty((0, 0, 0), g); s.pup.append(p); add("ball", (0, -.035, -.005), (.062, .028, .082), "#3b2314", p, rough=.1); add("ball", (.02, -.062, .03), (.02, .01, .024), "#ffffff", p, emit=1.)
            if fem: add("box", (e * .06, -.03, .115), (.1, .03, .022), "#1a1010", g, rot=(0, e * rad(8), 0))
            s.brows.append(add("box", (e * .155, -.375, .55), (.15, .035, .032), hair, h)); add("ball", (e * .27, -.29, .2), (.075, .03, .045), "#ff8f8f", h)
        add("ball", (0, -.4, .27), (.035, .035, .03), sk, h); s.mouth = add("ball", (0, -.355, .15), (.09, .03, .03), "#7a1f2b", h)
        for i in range(19): a = (i - 9) / 9; s.smile.append(add("ball", (a * .1, -.375 + abs(a) * .022, .15), .0135, "#5a1820", h))
        s.arm, s.fore, s.leg, s.shin = [], [], [], []
        for e in (-1, 1):
            a = empty((e * .28, 0, .44), s.spine); s.arm.append(a); add("ball", (0, 0, 0), .095, top, a, rough=.7); add("cyl", (0, 0, -.13), (.08, .08, .26), top, a, rough=.7)
            f = empty((0, 0, -.26), a); s.fore.append(f); add("ball", (0, 0, 0), .08, top, f, rough=.7); add("cyl", (0, 0, -.1), (.068, .068, .2), sk if fem else top, f, rough=.7); add("ball", (0, 0, -.24), .09, sk, f)
            l = empty((e * .13, 0, 0), s.hip); s.leg.append(l); add("cyl", (0, 0, -.13), (.105, .105, .28), leg, l, rough=.8)
            k = empty((0, 0, -.26), l); s.shin.append(k); add("ball", (0, 0, 0), .105, leg, k, rough=.8); add("cyl", (0, 0, -.1), (.095, .095, .2), leg, k, rough=.8); add("ball", (0, -.06, -.23), (.12, .19, .075), "#e63946" if not fem else "#ffd1e3", k)
    def pose(s, c, x, yaw, t, p, mouth, moving, seed):
        a, ex, q, br = c["action"], c["expression"], t * 2 * pi, sin(t * 2.6 + seed)
        z = lean = hx = hz = 0; hipz = .55 + br * .008; aL, aR, f, legs, kn = [4, 9], [4, 9], [12, 12], [0, 0], [0, 0]      # arms: forward and sideways angle
        if moving or a in ("run", "walk"):
            sp = 2.4; w = sin(q * sp); amp = 52; legs = [w * amp, -w * amp]; kn = [max(0, -cos(q * sp)) * 70, max(0, cos(q * sp)) * 70]; aL = [-w * amp, 12]; aR = [w * amp, 12]; f = [70, 70]; z = abs(cos(q * sp)) * .09; lean = 12
        elif a == "talk": aR = [38 + 14 * sin(t * 5), 18]; f = [30, 62 + 20 * sin(t * 6.3)]; aL = [16 + 10 * sin(t * 4.1), 12]; hx = 4 * sin(t * 4.4); hz = 5 * sin(t * 2.7); z = mouth * .02
        elif a == "point": aR = [lerp(5, 82, ease(p / .25)), 14]; f = [14, 6]; lean = 5
        elif a == "shock":
            k = ease(p / .15); z = .22 * max(0, sin(min(1, p / .22) * pi)); lean = -7 * k; hx = -5; aL = aR = [lerp(5, 118, k), 22]; f = [100 * k] * 2
            if ex == "happy": aL = aR = [lerp(5, 160, k), 26]; f = [12, 12]; z += abs(sin(t * 7)) * .1
        elif a == "sit":
            hipz = .28; legs = [88, 80]; kn = [12, 6]; aL = aR = [48, 8]; f = [32 + 6 * sin(t * 13), 32 - 6 * sin(t * 13)]
            if ex in ("sad", "angry"): aL = aR = [40, 14]; f = [92, 92]; hx = 14 if ex == "sad" else 5
        elif a == "kneel": hipz = .4; legs = [72, -8]; kn = [75, 82]; aL = aR = [62, -8]; f = [55, 55]; hx = -6
        elif a == "get_up": k = ease(p / .4); hipz = lerp(.28, .55, k); legs = [88 * (1 - k)] * 2; aL = aR = [40 * (1 - k) + 5, 14]
        elif a == "hug": aL = aR = [78, -14]; f = [30, 30]; z = abs(sin(t * 4)) * .03; hz = 6 * sin(t * 2)
        elif ex == "happy": aL, aR = [8 + 6 * sin(t * 5), 16], [8 + 6 * sin(t * 5 + 1), 16]; z = abs(sin(t * 4.6)) * .04; hz = 5 * sin(t * 2.3)
        elif ex == "sad": hx = 12
        elif ex == "angry": aL = aR = [38, 4]; f = [98, 98]
        s.root.location = (x, 0, z); s.root.rotation_euler = (0, 0, rad(yaw)); s.hip.location.z = hipz
        s.spine.rotation_euler = (rad(lean), 0, rad(br)); s.head.rotation_euler = (rad(hx), rad(hz), rad(-yaw * .35))
        for i, (ar, e) in enumerate(((aL, -1), (aR, 1))):
            s.arm[i].rotation_euler = (rad(-ar[0]), rad(-e * ar[1]), 0); s.fore[i].rotation_euler.x = rad(-f[i]); s.leg[i].rotation_euler.x = rad(-legs[i]); s.shin[i].rotation_euler.x = rad(kn[i])
        blink = (t + seed) % 2.9 < .13; wide = 1.3 if ex in ("shocked", "scared") else .8 if ex in ("angry", "determined") else 1
        for g in s.eyes: g.scale = (wide ** .5, 1, .08 if blink else wide)
        for g in s.pup: g.scale = (.72, 1, .72) if ex in ("shocked", "scared") else (1, 1, 1); g.location.x = .02 * sin(t * .9 + seed)
        tilt = {"angry": 22, "determined": 12, "sad": -20, "scared": -18}.get(ex, 0); up = {"shocked": .09, "happy": .035, "scared": .05, "angry": -.045}.get(ex, 0)
        for i, b in enumerate(s.brows): b.rotation_euler.y = rad((1, -1)[i] * tilt); b.location.z = .55 + up
        op = mouth if mouth > .16 else (.75 if ex == "shocked" else 0)
        s.mouth.hide_render = op == 0; s.mouth.scale = (.11 - .035 * op + (.03 if ex == "happy" else 0), .035, .02 + .075 * op)
        curve = {"happy": 1.35, "sad": -1.2, "angry": -.9, "scared": -.7}.get(ex, .35)
        for i, d in enumerate(s.smile): u = (i - 9) / 9; d.hide_render = op > 0; d.location.z = .145 + (u * u - .4) * .06 * curve

class Bot:
    """Claude: a small glowing orange robot that hovers."""
    def __init__(s, look):
        s.root = empty(); o = "#ff7a1f"; h = s.head = empty((0, 0, .5), s.root)
        add("box", (0, 0, .28), (.46, .36, .42), o, s.root, bevel=.13, rough=.3, emit=.25); add("ball", (0, -.18, .3), .075, "#fff0b0", s.root, emit=5.)
        add("box", (0, 0, .28), (.68, .52, .54), o, h, bevel=.18, rough=.3, emit=.25); add("box", (0, -.235, .28), (.53, .1, .36), "#20130f", h, bevel=.045, rough=.15)
        s.eyes = [add("ball", (e * .125, -.29, .31), (.055, .02, .08), "#ffd27a", h, emit=1.4) for e in (-1, 1)]; s.mouth = add("ball", (0, -.29, .18), (.06, .02, .014), "#ffd27a", h, emit=1.4)
        add("cyl", (0, 0, .64), (.018, .018, .2), "#5a4a44", h); add("ball", (0, 0, .76), .06, "#ffd23f", h, emit=1.5); s.arm = []
        for e in (-1, 1):
            add("cyl", (e * .36, 0, .28), (.1, .1, .07), "#ffb066", h, rot=(0, pi / 2, 0)); a = empty((e * .25, 0, .36), s.root); s.arm.append(a)
            add("cyl", (0, 0, -.12), (.055, .055, .2), "#d85f12", a); add("ball", (0, 0, -.25), .085, o, a, emit=.25)
        s.flame = add("cone", (0, 0, -.04), (.11, .11, .24), "#ffc02a", s.root, rot=(pi, 0, 0), emit=1.5); lamp("POINT", (0, -.7, .5), 22, (1, .5, .18), parent=s.root)
    def pose(s, c, x, yaw, t, p, mouth, moving, seed):
        a, k, z = c["action"], 1, .34 + .06 * sin(t * 3)
        if a == "appear": k = clamp(p / .3); z += .5 * sin(k * pi); k = max(.001, k * (1 + .35 * sin(k * pi)))
        if a == "run" or moving: z += .13 * abs(sin(t * 8))
        s.root.location = (x, 0, z); s.root.scale = (k, k, k); s.root.rotation_euler = (rad(10 if moving else 0), rad(4 * sin(t * 2)), rad(yaw))
        talk = a == "talk"; s.head.rotation_euler = (0, rad((7 if talk else 3) * sin(t * 2.4)), rad(-yaw * .3)); up = 110 if a in ("run", "appear") else 0
        for i, r in enumerate(s.arm): e = (-1, 1)[i]; r.rotation_euler = (rad(-(45 + 25 * sin(t * 6 + i * 2) if talk else 12)), rad(-e * (20 + up + (12 * sin(t * 11) if up else 0))), 0)
        for e in s.eyes: e.scale.z = .008 if (t + 1) % 3.3 < .13 else .08
        s.mouth.scale = (.06, .02, .014 + .05 * mouth); s.flame.scale.z = .2 + .07 * sin(t * 31)

class Frog:
    def __init__(s, look):
        r = s.root = empty(); g = "#4fc046"; add("ball", (0, 0, .28), (.36, .32, .27), g, r, rough=.25); add("ball", (0, -.12, .22), (.27, .23, .19), "#d8f5a8", r)
        for e in (-1, 1):
            add("ball", (e * .17, -.1, .53), .125, g, r, rough=.25); add("ball", (e * .17, -.18, .55), .085, "#ffffff", r, rough=.1); add("ball", (e * .17, -.255, .55), .042, "#111111", r, rough=.1)
            add("ball", (e * .33, .05, .13), (.15, .24, .12), g, r); add("ball", (e * .22, -.27, .04), (.11, .15, .04), g, r)
        s.mouth = add("ball", (0, -.29, .3), (.17, .06, .02), "#6b1f2a", r)
    def pose(s, c, x, yaw, t, p, mouth, moving, seed):
        s.root.location = (x, -.15, abs(sin(t * 5)) * .22); s.root.rotation_euler = (0, 0, rad(yaw * .6)); s.mouth.scale.z = .02 + .06 * abs(sin(t * 9))

# ------------------------------------------------------------ places
def room(tm):
    n, d = tm == "night", tm == "dusk"
    add("box", (0, -3, -.05), (16, 20, .1), "#b98252", rough=.4)
    for i in range(24): add("box", (-6 + i * .52, -3, .001), (.014, 20, .004), "#94633a")
    add("box", (0, 2.55, 4.4), (16, .1, 9), "#7f9ad6" if n else "#8fb8e8", rough=.9); add("box", (0, 2.47, .14), (16, .1, .28), "#ffffff")
    for i in range(39): add("ball", (-6 + (i % 13) + (i // 13 % 2) * .5, 2.5, 1.2 + (i // 13) * 1.3), (.05, .02, .05), "#c5dcf7")
    add("cyl", (0, .3, .012), (2.5, 1.35, .02), "#ff9fb8", rough=1.); add("cyl", (0, .3, .02), (2.1, 1.05, .02), "#ffe3ea", rough=1.)
    wx = 1.15; add("box", (wx, 2.47, 2.55), (1.35, .1, 1.5), "#ffffff"); add("box", (wx, 2.41, 2.55), (1.17, .04, 1.32), "#10183c" if n else "#ff9a6b" if d else "#a6dcff", emit=.7)
    if n: add("ball", (wx + .28, 2.38, 2.85), (.15, .02, .15), "#fff3c4", emit=3.)
    add("box", (wx, 2.38, 2.55), (.05, .04, 1.32), "#ffffff"); add("box", (wx, 2.38, 2.55), (1.17, .04, .05), "#ffffff")
    for e in (-1, 1): add("box", (wx + e * .78, 2.36, 2.5), (.34, .1, 1.8), "#ff7096", bevel=.045, rough=.9)
    add("box", (-1.25, 2.47, 2.6), (.85, .06, .65), "#ffd23f"); add("box", (-1.25, 2.43, 2.6), (.7, .04, .5), "#8fe0c0"); add("mount", (-1.25, 2.4, 2.53), (.25, .02, .3), "#3a9d6e")
    add("cyl", (-2.25, 2, .22), (.24, .24, .44), "#e07a5f")
    for i in range(7): add("ball", (-2.25 + .2 * cos(i * .9), 2 + .1 * sin(i), .75 + .11 * i), (.17, .1, .26), "#3fae5a", rot=(0, rad(40 * cos(i * .9)), 0))
    if n: world("#33408a", .6); lamp("AREA", (-2.6, -3.5, 4), 260, (.75, .8, 1), 3); lamp("AREA", (3, -4, 2.6), 110, (1, .85, .75), 3); lamp("POINT", (2.2, .8, 2.4), 90, (1, .72, .42))
    elif d: world("#a07ab0", .55); lamp("AREA", (-2.6, -3.8, 4), 330, (1, .74, .55), 3); lamp("AREA", (3, -2, 3), 90, (.8, .7, 1), 3)
    else: world("#cfe2ff", .6); lamp("AREA", (-2.6, -3.8, 4.2), 340, (1, .95, .87), 3); lamp("AREA", (3.2, -2.5, 3), 120, (.85, .92, 1), 3)
def tree(x, y, k):
    add("cyl", (x, y, .2 * k), (.09 * k, .09 * k, .4 * k), "#7a5234")
    for i in range(3):
        a, b = (.62 - i * .15) * k, (.42 - i * .1) * k; add("cone", (x, y, (.65 + i * .42) * k), (a, a, .72 * k), "#2f8f5b"); add("cone", (x, y, (.8 + i * .42) * k), (b, b, .48 * k), "#ffffff")
def mountain(tm):
    d = tm == "dusk"; add("box", (0, 8, -.05), (60, 40, .1), "#ffffff", rough=.8); random.seed(4)
    for x, y, h, r in ((-4.2, 13, 6.4, 4.2), (.6, 16, 8.6, 5), (5, 13.5, 6.8, 4.4), (-9, 17, 8, 5), (10, 17, 8, 5)):
        add("mount", (x, y, h / 2 - .1), (r, r, h), "#7a6aa8" if d else "#7d8fc4", rot=(0, 0, x), rough=.9); add("mount", (x, y - .06, h * .8 - .1), (r * .42, r * .42, h * .42), "#ffffff", rot=(0, 0, x))
    for x, y, k in ((-2.3, 3.4, 1.5), (2.2, 3.8, 1.7), (-3.4, 6, 1.8), (3.6, 6.5, 2), (-.6, 7, 1.4), (1.1, 7.5, 1.5)): tree(x, y, k)
    for i in range(7): add("ball", (random.uniform(-4, 4), random.uniform(1.5, 5), -.1), (random.uniform(.6, 1.2), .6, .3), "#ffffff")
    add("box", (-1.7, 5, .5), (1.2, 1, 1), "#c98a55"); add("box", (-1.7, 4.48, .42), (.28, .04, .5), "#6b3f22"); add("box", (-1.32, 4.48, .6), (.24, .04, .24), "#ffe08a", emit=2.)
    for e in (-1, 1): add("box", (-1.7 + e * .38, 5, 1.24), (1., 1.3, .12), "#ffffff", rot=(0, e * rad(38), 0))
    if d: world("#e8a8a0", .6); lamp("SUN", (-4, -6, 5), 1.5, (1, .8, .66)); lamp("AREA", (3, -5, 3), 260, (1, .9, .9), 3)
    else: world("#8fd0ff", .6); lamp("SUN", (-4, -6, 7), 1.7, (1, .97, .9)); lamp("AREA", (3, -5, 3), 260, (1, .95, .9), 3)
def village(tm):
    n = tm == "night"; add("box", (0, 8, -.05), (60, 40, .1), "#3f7d4e" if n else "#6ec25c", rough=.9); add("box", (0, 0, .004), (60, 2.2, .02), "#8d7c6a" if n else "#e3c58f", rough=1.)
    for i, (x, y) in enumerate(((-4.6, 5), (-1.9, 5.6), (1.2, 5.4), (4, 5), (7, 5.8), (-7.4, 5.8))):
        add("box", (x, y, .9), (2, 1.6, 1.8), ("#ffd6a5", "#ffadad", "#bde0fe", "#fdffb6", "#d0bfff", "#caffbf")[i]); add("box", (x, y - .82, .5), (.45, .05, 1), "#8a5630")
        for e in (-1, 1): add("box", (x + e * .62, y - .82, 1.1), (.4, .05, .4), "#ffe08a", emit=2.5 if n else .3); add("box", (x + e * .6, y, 2.2), (1.55, 1.9, .12), "#d1495b", rot=(0, e * rad(36), 0))
    for x, y in ((-3.3, 3.6), (2.7, 3.7), (5.6, 4)): add("cyl", (x, y, .4), (.1, .1, .8), "#7a5234"); add("ball", (x, y, 1.3), (.6, .55, .68), "#3fa34d")
    if n: world("#141c4a", .6); lamp("AREA", (-2.6, -4, 4), 330, (1, .8, .66), 3); lamp("AREA", (3, -2, 4), 130, (.6, .7, 1), 3)
    else: world("#9ad8ff", .85); lamp("SUN", (-3, -7, 6), 2.2, (1, .96, .88)); lamp("AREA", (4, -5, 3), 420, (1, .95, .9), 3)
def cloud(x, y, z, k):
    e = empty((x, y, z))
    for dx, dz, r in ((-.7, 0, .5), (0, .18, .72), (.75, 0, .55), (.2, -.12, .6), (-.3, -.12, .55)): add("ball", (dx * k, 0, dz * k), r * k, "#ffffff", e, rough=1.)
    return e
def sky(tm):
    world("#6fc3ff", .95); lamp("SUN", (-4, -6, 7), 2.8, (1, .96, .88))
    for x, z in ((-6, -1), (-2.5, -1.3), (1, -1.1), (4.6, -1.2)): add("mount", (x, 7, z - .4), (3, 3, 4), "#7d8fc4", rot=(0, 0, x)); add("mount", (x, 6.9, z + .75), (1.32, 1.32, 1.75), "#ffffff", rot=(0, 0, x))
    return [cloud(*q) for q in ((-1.8, 2.5, 3.6, .7), (1.7, 3, 1.1, .8), (.3, 4, 4.6, .9), (-2, -.6, .4, .5), (4.5, 2, 3, .8), (6.5, 3, 1.6, .8))]
PLACES = {"room": room, "mountain_snow": mountain, "village": village, "sky": sky}

# ------------------------------------------------------------ things (each returns an update(t, p) or None)
SWEET = ("#ffd23f", "#4dabf7", "#69db7c", "#e63946", "#b36bff")
def cake3d(x, mode, k=1., y=-.1):
    r = empty((x, y, 0)); r.scale = (k, k, k); z = .59; upd = []
    add("cyl", (0, 0, .56), (.62, .5, .06), "#ffffff", r); add("cyl", (0, 0, .28), (.07, .07, .56), "#c9a27a", r); add("cyl", (0, 0, .02), (.32, .32, .04), "#c9a27a", r); add("cyl", (0, 0, z + .02), (.52, .46, .03), "#d9e2ec", r, metal=.4, rough=.25)
    add("cyl", (0, 0, z + .17), (.44, .4, .28), "#ff8fb8", r, rough=.4); add("cyl", (0, 0, z + .32), (.455, .415, .05), "#fff6fa", r, rough=.3); add("cyl", (0, 0, z + .45), (.29, .27, .22), "#fff1c9", r, rough=.4); add("cyl", (0, 0, z + .57), (.305, .285, .045), "#ff8fb8", r, rough=.3)
    for i in range(14): a = i * 2 * pi / 14; add("ball", (.44 * cos(a), .4 * sin(a), z + .3 - .05 * (i % 2)), (.06, .05, .075), "#fff6fa", r); add("ball", (.43 * cos(a + .2), .39 * sin(a + .2), z + .1), .026, SWEET[i % 5], r)
    for i in range(5):
        a = i * 2 * pi / 5 + .3; cx, cy = .18 * cos(a), .16 * sin(a); add("cyl", (cx, cy, z + .69), (.022, .022, .2), SWEET[i], r)
        if mode == "lit": upd.append(add("ball", (cx, cy, z + .84), (.03, .03, .06), "#ffa51a", r, emit=2.))
        if mode == "blown": upd.append(add("ball", (cx, cy, z + .9), .05, "#e8ecf2", r, rough=1.))
    if mode == "cut":
        add("box", (.12, -.33, z + .19), (.2, .22, .31), "#8a4b2c", r); add("cyl", (.45, -.42, z + .02), (.17, .15, .02), "#ffffff", r); add("box", (.45, -.42, z + .13), (.17, .17, .2), "#ff8fb8", r, bevel=.02); add("box", (.45, -.51, z + .12), (.15, .01, .12), "#8a4b2c", r)
        add("box", (-.2, -.5, z + .32), (.05, .02, .45), "#dfe6ee", r, rot=(0, rad(-25), 0), metal=.6, rough=.2); add("box", (-.33, -.5, z + .6), (.06, .05, .2), "#e63946", r, rot=(0, rad(-25), 0))
    if mode == "lit": lamp("POINT", (0, -.3, z + 1.), 14, (1, .65, .3), parent=r)
    def u(t, p):
        for i, o in enumerate(upd):
            if mode == "lit": o.scale.z = .06 * (1 + .25 * sin(t * 19 + i * 2))
            else: f = (t * .6 + i * .23) % 1; o.location.z = z + .82 + f * .6; o.scale = [.02 + f * .05] * 3; o.hide_render = f > .85
    return u
def gift3d(x):
    r = empty((x, -.05, 0)); add("box", (0, 0, .36), (.82, .74, .72), "#7b2ff7", r, bevel=.03, rough=.35); add("box", (0, 0, .76), (.9, .82, .16), "#9b5cff", r, bevel=.03, rough=.35)
    add("box", (0, 0, .42), (.15, .86, .86), "#ffd23f", r, rough=.3); add("box", (0, 0, .42), (.94, .15, .86), "#ffd23f", r, rough=.3); add("ball", (0, 0, .92), .07, "#ffb800", r)
    for e in (-1, 1): add("ball", (e * .17, 0, .97), (.18, .07, .12), "#ffd23f", r, rot=(0, -e * rad(25), 0), rough=.3)
    def u(t, p): r.rotation_euler.y = rad(3 * sin(t * 9)) if (t % 1.6) < .7 else 0
    return u
def banner3d(x, txt):
    r = empty((x, 2.1, 2.75)); add("box", (0, 0, 0), (3.5, .04, .5), "#ffffff", r, emit=.1); add("box", (0, .03, 0), (3.62, .04, .62), "#ff5fa2", r); text3d(txt, (0, -.04, 0), .225, "#e63946", r)
    for i in range(11): a = (i - 5) / 5; add("cone", (a * 1.8, -.05, .72 - .16 * (1 - a * a)), (.14, .015, .3), SWEET[i % 5], r, rot=(pi, 0, 0))
    bl = []
    for i in range(8):
        e = -1 if i < 4 else 1; o = empty((e * (1.5 + .24 * (i % 2)), -.2 * (i % 2), -.75 + .4 * (i % 4)), r); c = ("#e63946", "#ffd23f", "#4dabf7", "#ff5fa2")[(i + (e > 0)) % 4]; bl.append(o)
        add("ball", (0, 0, 0), (.23, .23, .28), c, o, rough=.15); add("cone", (0, 0, -.3), (.05, .05, .07), c, o); add("cyl", (0, 0, -.75), (.006, .006, .9), "#eeeeee", o)
    def u(t, p):
        for i, o in enumerate(bl): o.rotation_euler.y = rad(5 * sin(t * 1.6 + i))
    return u
def laptop3d(x):
    r = empty((x + .15, .1, 0)); add("box", (0, 0, .5), (1.25, .7, .06), "#c98a55", r)
    for a in (-1, 1):
        for b in (-1, 1): add("cyl", (a * .55, b * .28, .24), (.035, .035, .48), "#8b5a34", r)
    q = empty((-.05, 0, .54), r); q.rotation_euler.z = rad(-30); add("box", (0, 0, .015), (.62, .42, .03), "#aab4c0", q); add("box", (0, .2, .24), (.62, .03, .44), "#59636f", q, rot=(rad(-12), 0, 0)); add("box", (0, .178, .24), (.55, .012, .37), "#4dabf7", q, rot=(rad(-12), 0, 0), emit=2.5)
    add("cyl", (.45, -.1, .6), (.055, .055, .14), "#e63946", r); lamp("POINT", (-.4, -.2, .9), 16, (.45, .7, 1), parent=r)
def phone3d(x):
    r = empty((x + .1, -.1, 0)); add("cyl", (0, 0, .62), (.36, .32, .05), "#ffffff", r); add("cyl", (0, 0, .3), (.05, .05, .6), "#c9a27a", r); q = empty((0, 0, .98), r); q.rotation_euler = (rad(-8), 0, rad(-22))
    add("box", (0, 0, 0), (.38, .05, .68), "#1d1d26", q, bevel=.02); add("box", (0, -.027, 0), (.32, .01, .58), "#45d06c", q, emit=1.6); add("ball", (0, -.035, .08), (.09, .01, .09), "#ffffff", q, emit=1.); add("ball", (0, -.035, -.16), (.06, .01, .06), "#e63946", q, emit=1.)
    def u(t, p): q.rotation_euler.y = rad(5 * sin(t * 45)) if (t % 1.1) < .6 else 0
    return u
def clock3d(x):
    r = empty((x + .55, 2.3, 2.35)); add("cyl", (0, 0, 0), (.6, .6, .1), "#e63946", r, rot=(pi / 2, 0, 0)); add("cyl", (0, -.05, 0), (.52, .52, .06), "#ffffff", r, rot=(pi / 2, 0, 0), emit=.35); add("ball", (0, -.13, 0), .04, "#25252d", r)
    for i in range(12): a = i * pi / 6; add("ball", (.43 * sin(a), -.1, .43 * cos(a)), .028, "#25252d", r)
    h = empty((0, -.11, 0), r); add("box", (0, 0, .13), (.05, .02, .3), "#25252d", h); m = empty((0, -.13, 0), r); add("box", (0, 0, .18), (.032, .02, .42), "#e63946", m)
    def u(t, p): k = ease(p / .55); m.rotation_euler.y = rad(-90 * (1 - k)); h.rotation_euler.y = rad(-8 * (1 - k)); r.rotation_euler.y = rad(4 * sin(t * 40)) if .55 < p < .85 else 0
    return u
def sofa3d(x):
    r = empty((x, -.75, 0)); add("box", (0, 0, .42), (2.3, .4, .78), "#2a9d8f", r, bevel=.14, rough=.9)
    for e in (-1, 1): add("box", (e * 1.18, .05, .36), (.34, .62, .72), "#23857a", r, bevel=.14, rough=.9)
def door3d(x):
    r = empty((x, .85, 0)); add("box", (0, .1, 1.25), (2.2, .16, 2.5), "#ffd6a5", r); add("box", (0, 0, .95), (1., .08, 1.9), "#8a5630", r); add("ball", (.38, -.08, .95), .05, "#ffd23f", r, metal=.8, rough=.2)
    for z in (.5, 1.35): add("box", (0, -.05, z), (.7, .03, .6), "#a86f42", r)
    add("box", (.72, -.01, 1.15), (.15, .05, .24), "#ffffff", r); b = add("ball", (.72, -.05, 1.15), .045, "#e63946", r, emit=2.)
    def u(t, p): b.scale = [.045 * (1 + .5 * abs(sin(t * 12)))] * 3
    return u
def plane3d(x):
    r = empty((0, 0, 2.3)); add("ball", (0, 0, 0), (1.15, .3, .32), "#ffffff", r, rough=.25); add("ball", (.85, -.03, .1), (.18, .24, .12), "#4dabf7", r, rough=.1)
    for e in (-1, 1): add("box", (-.05, e * .6, -.06), (.5, 1.1, .06), "#e63946", r, rot=(0, 0, rad(e * 14)))
    add("box", (-1., 0, .35), (.34, .06, .6), "#e63946", r, rot=(0, rad(-22), 0)); add("box", (-.98, 0, .1), (.3, .9, .05), "#e63946", r)
    for i in range(5): add("ball", (-.5 + i * .24, -.27, .08), (.06, .03, .07), "#27408b", r)
    g = empty((-.05, 0, -1.05), r); add("box", (0, 0, 0), (.5, .46, .44), "#7b2ff7", g); add("box", (0, 0, 0), (.1, .5, .47), "#ffd23f", g); add("box", (0, 0, 0), (.54, .1, .47), "#ffd23f", g); add("cyl", (0, 0, .5), (.012, .012, .6), "#5a4a44", g)
    pr = empty((1.17, 0, 0), r); add("box", (0, 0, 0), (.03, .07, .75), "#25252d", pr); add("ball", (0, 0, 0), .07, "#ffd23f", pr)
    def u(t, p): r.location = (lerp(-1.4, 1., p), 0, 2.2 + .15 * sin(t * 2)); r.rotation_euler = (rad(6 * sin(t * 1.7)), rad(-4 + 4 * sin(t * 2)), 0); pr.rotation_euler.x = t * 23; g.rotation_euler.y = rad(9 * sin(t * 2.6))
    return u
THINGS = {"cake": lambda x: cake3d(x, "lit"), "cake_blown": lambda x: cake3d(x, "blown"), "cake_cut": lambda x: cake3d(x, "cut"), "cake_small": lambda x: cake3d(x, "lit", .8, -.2),
          "gift_box": gift3d, "laptop": laptop3d, "phone": phone3d, "wall_clock": clock3d, "sofa": sofa3d, "door": door3d, "airplane": plane3d}

# ------------------------------------------------------------ flying bits
def bits(n, kind, seed):
    random.seed(seed); L = []
    for i in range(n):
        x, y, z0, v, w = random.uniform(-2.6, 2.6), random.uniform(-1.8, 2), random.uniform(0, 5), random.uniform(.8, 1.7), random.uniform(2, 7)
        if kind == "snow": o = add("ball", (x, y, z0), random.uniform(.018, .04), "#ffffff", emit=.6); v *= .5
        elif kind == "sparkles": o = add("ball", (x, y, z0), random.uniform(.015, .035), random.choice(("#ffe98a", "#ff9ff3", "#8fe3ff")), emit=7.); v *= -.3
        else: o = add("box", (x, y, z0), (.085, .05, .008), random.choice(SWEET + ("#ff5fa2",)), emit=.35)
        L.append((o, x, z0, v, w))
    def u(t, p):
        for o, x, z0, v, w in L:
            o.location.z = (z0 - v * t) % 5; o.location.x = x + .16 * sin(t * w * .5 + z0)
            if kind == "confetti": o.rotation_euler = (t * w, t * w * .7, z0)
    return u
def fireworks3d():
    random.seed(9); G = []
    for i in range(6):
        c = random.choice(SWEET + ("#ff5fa2",)); G.append((random.uniform(-2.8, 2.8), random.uniform(4.2, 7), i * .31, [(add("ball", (0, 9, 0), .06, c, emit=1.6), random.uniform(0, 2 * pi), random.uniform(.55, 1)) for _ in range(30)]))
    def u(t, p):
        for x, z, off, L in G:
            f = (t * .55 + off) % 1; r = 1.6 * (1 - (1 - f) ** 3)
            for o, a, q in L: o.location = (x + cos(a) * r * q, 9, z + sin(a) * r * q - f * f * .6); o.scale = [.08 * (1 - f) + .001] * 3
    return u
