"""Human-proportioned 3D character for Blender: one smooth body, own skinning, two-bone IK. Forward +X, left +Y, up Z, metres."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
V = Vector
def lerp(a, b, k): return a + (b - a) * k
def linear(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c] + [1]
MATS = {}
def mat(hexc, rough=.5, metal=0., emit=0., coat=0., bump=0., bscale=40., sss=0., vary=0., trans=0.):
    key = (hexc, rough, metal, emit, coat, bump, bscale, sss, vary, trans)
    if key in MATS: return MATS[key]
    m = bpy.data.materials.new(hexc); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); I = b.inputs
    I["Base Color"].default_value = linear(hexc); I["Roughness"].default_value = rough; I["Metallic"].default_value = metal
    if emit: I["Emission Color"].default_value = linear(hexc); I["Emission Strength"].default_value = emit
    if coat: I["Coat Weight"].default_value = coat; I["Coat Roughness"].default_value = .04
    if sss: I["Subsurface Weight"].default_value = sss; I["Subsurface Radius"].default_value = (.02, .008, .004); I["Subsurface Scale"].default_value = .6
    if bump or vary:
        tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = bscale; no.inputs["Detail"].default_value = 6; nt.links.new(tc.outputs["Object"], no.inputs["Vector"])
        if bump: bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02; nt.links.new(no.outputs[0], bp.inputs["Height"]); nt.links.new(bp.outputs[0], I["Normal"])
        if vary:
            r = nt.nodes.new("ShaderNodeValToRGB"); c = linear(hexc); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .7
            r.color_ramp.elements[0].color = [v * (1 - vary) for v in c[:3]] + [1]; r.color_ramp.elements[1].color = [min(1, v * (1 + vary)) for v in c[:3]] + [1]; nt.links.new(no.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], I["Base Color"])
    MATS[key] = m; return m
def link(o, parent=None):
    bpy.context.scene.collection.objects.link(o)
    if parent: o.parent = parent
    return o
def empty(loc=(0, 0, 0), parent=None): o = link(bpy.data.objects.new("e", None), parent); o.location = loc; return o
def obj(bm, m, parent=None, smooth=True, name="o"):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m)
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return link(bpy.data.objects.new(name, me), parent)
def ell(bm, c, r, rot=None, seg=20):
    M = Matrix.Translation(V(c)) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*(r if hasattr(r, "__len__") else (r,) * 3), 1)); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg * 2 // 3, radius=1, matrix=M)
def cap(bm, p, q, r1, r2, seg=18, balls=True):
    p, q = V(p), V(q); d = q - p; M = Matrix.Translation((p + q) / 2) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r1, radius2=r2, depth=d.length, matrix=M)
    if balls: ell(bm, p, r1, seg=seg); ell(bm, q, r2, seg=seg)
def box(bm, c, s, rot=None): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(V(c)) @ (rot.to_matrix().to_4x4() if rot else Matrix()) @ Matrix.Diagonal((*s, 1)))
def tube(p, q, r, m, parent=None, r2=None): bm = bmesh.new(); cap(bm, p, q, r, r if r2 is None else r2, 14); return obj(bm, m, parent)
def ball(c, r, m, parent=None, rot=None): bm = bmesh.new(); ell(bm, c, r, rot, 28); return obj(bm, m, parent)
def cube(c, s, m, parent=None, bevel=0., rot=None):
    bm = bmesh.new(); box(bm, c, s, rot); o = obj(bm, m, parent, bevel > 0)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3; b.harden_normals = True
    return o
def melt(bm, voxel, m, smooth=8, name="melt"):
    """Fuses overlapping shapes into one smooth surface and returns a plain mesh object."""
    o = obj(bm, m, name=name); r = o.modifiers.new("r", "REMESH"); r.mode = "VOXEL"; r.voxel_size = voxel; s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = smooth
    bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    me.materials.clear(); me.materials.append(m); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return o

J = {"pelvis": (0, 0, .95), "waist": (0, 0, 1.08), "neck": (0, 0, 1.49), "head": (.02, 0, 1.55), "top": (.02, 0, 1.77)}
for n, s in (("L", 1), ("R", -1)): J.update({"sho" + n: (0, s * .185, 1.43), "elb" + n: (-.01, s * .235, 1.155), "wri" + n: (.02, s * .26, .905), "tip" + n: (.03, s * .265, .74), "hip" + n: (0, s * .095, .92), "kne" + n: (.012, s * .1, .5), "ank" + n: (-.015, s * .1, .09), "toe" + n: (.16, s * .11, .03)})
J = {k: V(v) for k, v in J.items()}
BONES = [("pelvis", "pelvis", "waist", .15), ("chest", "waist", "neck", .17), ("neck", "neck", "head", .06)]
for n in "LR": BONES += [("uarm" + n, "sho" + n, "elb" + n, .055), ("farm" + n, "elb" + n, "wri" + n, .045), ("hand" + n, "wri" + n, "tip" + n, .05), ("thigh" + n, "hip" + n, "kne" + n, .085), ("shin" + n, "kne" + n, "ank" + n, .06), ("foot" + n, "ank" + n, "toe" + n, .06)]
def ik(a, target, l1, l2, hint):
    """Middle joint for a two-bone chain; keeps the lengths."""
    d = target - a; L = min(max(d.length, abs(l1 - l2) + .02), (l1 + l2) * .999); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); w = (hint - u * hint.dot(u)); w = w.normalized() if w.length > 1e-4 else V((0, 0, 1))
    return a + u * x + w * h, a + u * L

class Human:
    def __init__(s, skin="#c98d66", shirt="#d8452e", pants="#2b3a57", hair="#1a1310", helmet="#f1f3f5"):
        S = mat(skin, .48, sss=.12, bump=.04, bscale=260); s.parts = []
        bm = bmesh.new(); ell(bm, (0, 0, 1.28), (.112, .165, .2)); ell(bm, (.02, 0, 1.34), (.105, .15, .11)); ell(bm, (.005, 0, 1.06), (.105, .148, .17)); cap(bm, (-.01, .15, 1.42), (-.01, -.15, 1.42), .062, .062); cap(bm, (0, 0, 1.4), (0, 0, 1.48), .085, .066)
        for n in "LR": a, b = J["sho" + n], J["elb" + n]; cap(bm, a, a.lerp(b, .66), .072, .07)
        s.skin_part(melt(bm, .013, mat(shirt, .85, bump=.35, bscale=9)))
        bm = bmesh.new(); ell(bm, (-.012, 0, .945), (.118, .16, .115))
        for n in "LR": h, k, a = J["hip" + n], J["kne" + n], J["ank" + n]; ell(bm, h + V((-.045, 0, .0)), (.09, .085, .1)); cap(bm, h, k, .088, .062); cap(bm, k, a + V((0, 0, .02)), .062, .05); ell(bm, k.lerp(a, .3) + V((-.018, 0, 0)), (.058, .056, .1))
        s.skin_part(melt(bm, .013, mat(pants, .9, bump=.4, bscale=12, vary=.18)))
        bm = bmesh.new(); cap(bm, (-.012, 0, 1.44), J["head"] + V((-.008, 0, .03)), .056, .052)
        for n, y in (("L", 1), ("R", -1)):
            a, e, w = J["sho" + n], J["elb" + n], J["wri" + n]; cap(bm, a.lerp(e, .5), e, .046, .041); cap(bm, e, w, .043, .028); ell(bm, e.lerp(w, .25), (.045, .043, .08)); ell(bm, w + V((.008, 0, -.055)), (.036, .019, .05))
            for i in range(4): b = w + V((.034 - i * .019, y * .002, -.092)); c = b + V((.004, -y * .016, -.034)); cap(bm, b, c, .0095, .009, 10); cap(bm, c, c + V((.002, -y * .024, -.014)), .009, .0075, 10)
            b = w + V((.03, -y * .004, -.035)); cap(bm, b, b + V((.028, -y * .016, -.03)), .012, .009, 10)
        s.skin_part(melt(bm, .0062, S, 5))
        for n, y in (("L", 1), ("R", -1)):
            a = J["ank" + n]; bm = bmesh.new(); ell(bm, a + V((.015, 0, -.03)), (.07, .043, .05)); ell(bm, a + V((.1, y * .004, -.045)), (.085, .046, .036)); cap(bm, a + V((0, 0, .03)), a, .05, .05); s.skin_part(melt(bm, .008, mat("#e9ecef", .6)), "foot" + n)
            bm = bmesh.new(); ell(bm, a + V((.01, 0, -.075)), (.075, .046, .02)); ell(bm, a + V((.1, y * .004, -.075)), (.088, .05, .018)); s.skin_part(melt(bm, .008, mat("#22262b", .7)), "foot" + n)
        bm = bmesh.new(); ell(bm, (-.17, 0, 1.27), (.085, .135, .19)); ell(bm, (-.225, 0, 1.2), (.05, .105, .1)); s.skin_part(melt(bm, .012, mat("#20242c", .75, bump=.2, bscale=30)), "chest")
        for y in (1, -1): bm = bmesh.new(); P = [(-.12, y * .1, 1.42), (-.03, y * .105, 1.495), (.07, y * .11, 1.44), (.115, y * .115, 1.3), (.06, y * .15, 1.13), (-.1, y * .13, 1.1)]; [cap(bm, P[i], P[i + 1], .014, .014, 10) for i in range(5)]; s.skin_part(obj(bm, mat("#20242c", .75)), "chest")
        s.head = empty(); s.face(S, hair, helmet)
    def skin_part(s, o, only=None):
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); W = np.zeros((len(v), len(BONES)))
        for i, (n, a, b, r) in enumerate(BONES):
            if only: W[:, i] = n == only; continue
            a, b = np.array(J[a]), np.array(J[b]); d = b - a; t = np.clip(((v - a) @ d) / (d @ d), 0, 1); W[:, i] = 1 / (np.linalg.norm(v - a - t[:, None] * d, axis=1) / r + .05) ** 7
            if n[-1] in "LR" and n != "pelvis": W[:, i] *= (v[:, 1] * (1 if n[-1] == "L" else -1) > -.03)
        side = np.clip((np.abs(v[:, 1]) - .15) / .06, 0, 1)
        if not only: W[:, 1] *= np.where(v[:, 2] < 1.45, 1 - side, 1)
        s.parts.append((me, v, (W / W.sum(1, keepdims=True)).astype(np.float32)))
    def face(s, S, hair, helmet):
        """Head in local coordinates, origin at the head joint."""
        h = s.head; bm = bmesh.new(); ell(bm, (-.012, 0, .125), (.098, .076, .1)); ell(bm, (.028, 0, .066), (.061, .062, .084)); ell(bm, (.03, 0, .035), (.052, .046, .05)); ell(bm, (.05, 0, .012), (.032, .034, .026)); cap(bm, (-.02, .048, .035), (.045, .022, .008), .022, .02, 12); cap(bm, (-.02, -.048, .035), (.045, -.022, .008), .022, .02, 12)
        cap(bm, (.074, .03, .126), (.074, -.03, .126), .011, .011, 12); cap(bm, (.086, 0, .115), (.106, 0, .073), .0085, .0125, 12); ell(bm, (.093, .011, .069), (.011, .009, .008), seg=12); ell(bm, (.093, -.011, .069), (.011, .009, .008), seg=12)
        for y in (1, -1): ell(bm, (.05, y * .036, .068), (.032, .028, .03)); ell(bm, (-.012, y * .077, .095), (.018, .009, .031), Quaternion((0, 0, 1), y * .35), 14)
        ell(bm, (.08, 0, .035), (.016, .024, .017), seg=14); o = melt(bm, .0036, S, 11); o.parent = h
        lip = mat("#a85a4c", .4, sss=.1); s.upper = ball((.0925, 0, .044), (.0055, .0205, .0036), lip, h); s.lower = ball((.091, 0, .0365), (.0062, .0175, .0046), lip, h); s.mouth = ball((.09, 0, .04), (.0065, .017, .001), mat("#3a1214", .6), h)
        s.lids = []
        for y in (1, -1):
            e = empty((.0685, y * .031, .1), h); ball((0, 0, 0), .0145, mat("#d9d2ca", .15), e); ball((.0082, 0, 0), (.0068, .0082, .0082), mat("#4a2c17", .08), e); ball((.0128, 0, 0), (.0028, .0038, .0038), mat("#050505", .05), e)
            L = empty((0, 0, 0), e); bm = bmesh.new(); ell(bm, (0, 0, 0), .0162, seg=24); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < .0025], context="VERTS"); obj(bm, S, L); s.lids.append(L)
            bm = bmesh.new(); ell(bm, (0, 0, 0), .0158, seg=24); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z > -.0052], context="VERTS"); obj(bm, S, e)
            bm = bmesh.new(); P = [(.0835, y * .015, .13), (.0815, y * .03, .1345), (.071, y * .046, .1295)]; cap(bm, P[0], P[1], .0032, .0036, 10); cap(bm, P[1], P[2], .0036, .0016, 10); obj(bm, mat(hair, .9), h)
        bm = bmesh.new(); ell(bm, (-.024, 0, .125), (.097, .081, .1)); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.x > .03 or q.co.z < .055 + max(0, q.co.x) * 1.5], context="VERTS"); o = obj(bm, mat(hair, .8, bump=.8, bscale=120), h); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .006
        bm = bmesh.new(); ell(bm, (-.012, 0, .138), (.135, .102, .115), Quaternion((0, 1, 0), .1), 40); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.z < .142 - q.co.x * .12], context="VERTS"); o = obj(bm, mat(helmet, .25, coat=.6), h); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .02
        D = mat("#15181c", .5); bm = bmesh.new(); ell(bm, (0, 0, .102), (.106, .081, .13), seg=60); bmesh.ops.delete(bm, geom=[q for q in bm.verts if q.co.x < .035 or abs(q.co.z - .102) > .0215 - .1 * max(0, .012 - abs(q.co.y)) * (q.co.z < .102)], context="VERTS"); o = obj(bm, mat("#e07a1c", .06, metal=.85, coat=1.), h); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness = .003
        for y in (1, -1): tube((.036, y * .077, .108), (-.02, y * .08, .112), .0028, D, h)
        for y in (-2, -1, 0, 1, 2): bm = bmesh.new(); P = [V((-.012 + .1385 * math.cos(a), y * .03 * (1 - .25 * abs(math.cos(a))), .138 + .1175 * math.sin(a) * (1 - .035 * y * y) - .014 * math.cos(a))) for a in np.linspace(.55, 2.5, 12)]; [cap(bm, P[i], P[i + 1], .0065, .0065, 8) for i in range(11)]; obj(bm, D, h)
        for y in (1, -1): tube((.03, y * .083, .14), (.012, y * .066, .02), .0035, D, h); tube((-.05, y * .083, .14), (.012, y * .066, .02), .0035, D, h); tube((.012, y * .066, .02), (.035, 0, -.018), .0035, D, h)
    def pose(s, p):
        """p: pos, rot (pelvis), torso, head (relative turns), hand/foot targets, elbow/knee hints; targets in world when p['world'] has the name."""
        R = p["rot"].to_matrix(); O = p["pos"]; C = R @ p["torso"].to_matrix(); q = {"pelvis": O, "waist": O + R @ (J["waist"] - J["pelvis"])}
        Lm = lambda k: q["waist"] + C @ (J[k] - J["waist"]); q["neck"] = Lm("neck"); H = C @ p["head"].to_matrix(); q["head"] = q["neck"] + C.lerp(H, .5) @ (J["head"] - J["neck"]); rot = {"pelvis": R, "chest": C, "neck": C.lerp(H, .5)}
        for n in "LR":
            for a, b, c, d, F, t, hint, names in (("sho", "elb", "wri", "tip", C, "hand", "elbow", ("uarm", "farm", "hand")), ("hip", "kne", "ank", "toe", R, "foot", "knee", ("thigh", "shin", "foot"))):
                A = Lm(a + n) if a == "sho" else O + R @ (J[a + n] - J["pelvis"]); T = p[t + n] if t + n in p.get("world", ()) else A + F @ p[t + n]
                M, E = ik(A, T, (J[b + n] - J[a + n]).length, (J[c + n] - J[b + n]).length, F @ p[hint + n]); q[a + n], q[b + n], q[c + n] = A, M, E
                for nm, s0, s1, d1 in ((names[0], a, b, M - A), (names[1], b, c, E - M)): rest = F @ (J[s1 + n] - J[s0 + n]); rot[nm + n] = rest.rotation_difference(d1).to_matrix() @ F
                k = p.get(names[2] + "dir" + n); rot[names[2] + n] = (R @ k.to_matrix() if t == "foot" else C @ k.to_matrix()) if k else (rot[names[1] + n] if t == "hand" else R.lerp(rot[names[1] + n], .6))
        A = np.array([rot[b[0]] for b in BONES], np.float32); T = np.array([q[b[1]] - rot[b[0]] @ J[b[1]] for b in BONES], np.float32)
        for me, v, W in s.parts: me.vertices.foreach_set("co", np.einsum("vb,bvj->vj", W, np.einsum("bij,vj->bvi", A, v) + T[:, None]).astype(np.float32).ravel()); me.update()
        s.head.matrix_world = Matrix.Translation(q["head"]) @ H.to_4x4()
        for L in s.lids: L.rotation_euler.y = p.get("blink", 0) * 1.15 - .16 * p.get("open", 0)
        o = p.get("open", 0); s.mouth.scale = (1, 1 - .2 * o, 1 + 11 * o); s.mouth.location.z = -.006 * o; s.lower.location.z = -.013 * o
def mix(a, b, k):
    o = {}
    for n in a:
        x, y = a[n], b.get(n, a[n]); o[n] = x if n == "world" else x.slerp(y, k) if isinstance(x, Quaternion) else lerp(x, y, k)
    return o
