# The boar, in the broad Vanilla WoW style, on Quaternius's Ultimate Animated Animals bull (KayKit has no quadruped
# rig, and the pack has no pig: the bull's deep chest, sloping back, cloven hooves and Attack_Headbutt fit a boar best).
# Its armature and all thirteen clips kept; the body made deeper and humped at the shoulders, the legs and tail made
# thinner, the neck dropped so the head is carried low; the bull's head (horns, muzzle, eyes) cut away and a boar's
# built in its place: a big wedge of a head running down to a long snout with a flat pink disc of a nose, small eyes
# under a heavy brow, pointed ears, a great pair of tusks curving up and back from the lower jaw and a small pair in
# front of them. Then what sells a WoW boar at phone distance: a tall black crest of flat spikes from the crown over the
# hump to the middle of the back, spikes down the sides of the neck, a black fringe under the belly, black tufts over
# the hooves and a tufted tail. The body subdivided once and decimated back (smooth, not faceted), painted through masks
# baked in Cycles (part, belly, back, spots, occlusion) with the palettes in numpy: pale grey with darker mottling
# (the old world's mottled boars), and variants on the same masks.
#
#   pip install bpy pillow   (Python 3.11; Blender 5.0 as a module, Cycles on the CPU)
#   python scripts/blender/boar.py <Bull.gltf> <out dir>
#
# Writes <out>/boar.glb, boar.blend, boar_texture.png (mottled grey) and the palettes boar-variant-a_texture.png
# (black, the crag boars') and boar-variant-b_texture.png (tawny, the goretusks').
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)
V = lambda *a: Vector(a)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
scene = bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
rig = bpy.data.objects['AnimalArmature']; rig.name = 'Boar_Rig'
body = next(o for o in bpy.data.objects if o.type == 'MESH'); body.name = 'Boar_Body'
for a in bpy.data.actions: a.use_fake_user = True

removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
orig = body.copy(); orig.data = body.data.copy(); orig.name = 'Bull_original'
removed.objects.link(orig); removed.hide_render = removed.hide_viewport = True

# ---- 1. Posture: the neck dropped (the head carried low, level with the hump's foot), made the rest ----------------
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
def turn(name, deg):
    pb = rig.pose.bones[name]; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
# The body let down 0.5 onto its legs (the feet's IK targets stay on the ground, so the legs bend: a lower, crouched
# stance, as the old world's boars), then the neck dropped.
rig.pose.bones['Body'].location = rig.pose.bones['Body'].bone.matrix_local.inverted().to_3x3() @ V(0, 0, -0.5)
bpy.context.view_layer.update()
for n, d in (('Neck1', 20), ('Neck2', 12), ('Neck3', 6)): turn(n, d)
dg = bpy.context.evaluated_depsgraph_get()
posed = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
body.modifiers.clear(); old = body.data; body.data = posed; bpy.data.meshes.remove(old)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
B = {b.name: b for b in rig.data.bones}
def head(n): return B[n].head_local.copy()
def tail(n): return B[n].tail_local.copy()

me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
def dom(v):
    best = max(v.groups, key=lambda g: g.weight, default=None)
    return gname[best.group] if best else ''
def bulk(bones, k):
    for v in me.vertices:
        b = dom(v)
        if b not in bones: continue
        h, t = head(b), tail(b); d = t - h
        u = max(0.0, min(1.0, (v.co - h).dot(d) / d.length_squared)); c = h + d * u
        v.co = c + (v.co - c) * k

# ---- 2. Reshape: deeper body, the hump, thinner legs and tail; the bull's head cut away -----------------------------
TRUNK = {'Body', 'Back', 'Torso', 'Torso2', 'Torso3', 'Neck1', 'Neck2'}
for v in me.vertices:
    b = dom(v); co = v.co
    if co.y > 0.3 and co.z > 2.4 and not ('Leg' in b) and not b.startswith(('Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7')):
        co.z -= min(co.y - 0.3, 2.2) * 0.3 * (co.z - 2.4)  # the back sloping to the rump
    if b in TRUNK or b.startswith(('FrontShoulder', 'BackShoulder')):
        if co.z < 2.4: co.z -= (2.4 - co.z) * 0.42  # a deeper belly and chest (the legs look shorter under it)
        hump = math.exp(-((co.y + 1.5) / 0.9) ** 2)
        if co.z > 2.7: co.z += (co.z - 2.7) * 0.45 * hump  # the hump over the shoulders
bulk(('FrontLowerLeg.L', 'FrontLowerLeg.R', 'BackLowerLeg.L', 'BackLowerLeg.R'), 0.78)
bulk(('FrontUpperLeg.L', 'FrontUpperLeg.R', 'BackUpperLeg.L', 'BackUpperLeg.R'), 0.9)
bulk(tuple(f'Tail{i}' for i in range(1, 8)), 0.55)
for v in me.vertices:
    if dom(v) in ('Tail1', 'Tail2'): v.co.z -= 0.3  # (the tail set low on the rump, no knob)
mats = {i: m.name for i, m in enumerate(me.materials)}
cut = {v.index for v in me.vertices if dom(v) in ('Head',)}
bm = bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if mats[f.material_index] in ('Horns', 'Eye_Black', 'Eye_White', 'Muzzle')
                           or all(v.index in cut for v in f.verts)], context='FACES')
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)  # (the pack's faces come apart, each its own flat island)
bm.to_mesh(me); bm.free()

# Smooth, not faceted: subdivided once (the hooves' edges creased), then decimated back to a mob's budget.
hoof = {i for i, n in mats.items() if n == 'Hooves'}
cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
he = {tuple(sorted(e)) for p in me.polygons if p.material_index in hoof for e in p.edge_keys}
for e in me.edges: cr.data[e.index].value = 1.0 if tuple(sorted(e.vertices)) in he else 0.0
bpy.context.view_layer.objects.active = body
bpy.ops.mesh.customdata_custom_splitnormals_clear()  # (the import's split normals: garbage once subdivided)
sub = body.modifiers.new('Subdivision', 'SUBSURF'); sub.levels = sub.render_levels = 1
bpy.ops.object.modifier_apply(modifier=sub.name)
dec = body.modifiers.new('Decimate', 'DECIMATE'); dec.ratio = 0.42
bpy.ops.object.modifier_apply(modifier=dec.name)
me = body.data
mats = {i: m.name for i, m in enumerate(me.materials)}

# ---- 3. Parts: verts with weights and a mask (part, gradient, back) each --------------------------------------------
SKIN, LEG, HOOF, MANE, TUSK, NOSE, NOSTRIL, EAR, EYE, MOUTH, TOOTH, EYEW, SNOUT = range(13)
class Part:
    def __init__(self, name): self.name, self.verts, self.faces, self.w, self.m = name, [], [], [], []
    def add(self, verts, faces, w, m):
        b = len(self.verts); self.verts += [Vector(p) for p in verts]; self.faces += [tuple(b + i for i in f) for f in faces]
        self.w += w if isinstance(w, list) else [w] * len(verts)
        self.m += m if isinstance(m, list) else [m] * len(verts)
    def build(self, mat):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        ob = bpy.data.objects.new(self.name, m); scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.w):
            for b, x in w.items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([vi], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(m); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(m); bm.free()
        m.materials.append(mat)
        at = m.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
        for p in m.polygons:
            # One part per face (the commonest of its corners): a part id blended across a face would paint the ids
            # between in stripes.
            ids = [self.m[m.loops[li].vertex_index][0] for li in p.loop_indices]
            pf = max(set(ids), key=ids.count)
            for li in p.loop_indices:
                pid, g, dz = self.m[m.loops[li].vertex_index]
                at.data[li].color = (pf / 15, g, dz, 1)
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        return ob

def loft(part, rings, w, m, cap0=True, cap1=True):
    n = len(rings[0]); verts = [p for r in rings for p in r]
    ws = [w[i] if isinstance(w, list) else w for i in range(len(rings)) for _ in range(n)]
    ms = [m[i] if isinstance(m, list) else m for i in range(len(rings)) for _ in range(n)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    if cap0: faces.append(tuple(reversed(range(n))))
    if cap1: faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    part.add(verts, faces, ws, ms)
def frame(d):
    d = d.normalized(); a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); return d, a, d.cross(a)
def horn(part, pts, radii, w, pid, sides=6):
    rings, ms = [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d, a, b = frame(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        r = max(r, 0.004)
        rings.append([p + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * r for k in range(sides)])
        ms.append((pid, i / (len(pts) - 1), 0))
    loft(part, rings, w, ms)
def ball(part, c, r, w, m, rings=5, sides=8):
    r = V(r, r, r) if isinstance(r, (int, float)) else r
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings):
        th = math.pi * i / rings
        verts += [c + V(r.x * math.sin(th) * math.cos(2 * math.pi * k / sides), r.y * math.sin(th) * math.sin(2 * math.pi * k / sides), r.z * math.cos(th)) for k in range(sides)]
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces = []
    for k in range(sides):
        faces += [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))]
        faces += [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]
    part.add(verts, faces, w, m)
def blade(part, root, d, flat, L, W, T, w, pid, bend=V(0, 1, 0), bendk=0.25):
    """A thick flat spike of mane: broad across `flat`, thin across the other way, widest low, curling along `bend`."""
    d = d.normalized(); flat = (flat - d * flat.dot(d)).normalized(); n = d.cross(flat)
    rings, ms = [], []
    for s, p in ((0.0, 1.0), (0.5, 0.72), (1.0, 0.0)):
        c = root + (d + bend * bendk * s) .normalized() * L * s
        hw, th = max(W / 2 * p, 0.006), max(T / 2 * p, 0.005)
        rings.append([c - flat * hw, c + n * th, c + flat * hw, c - n * th]); ms.append((pid, s, 1))
    loft(part, rings, w, ms)
def leaf(part, root, d, side, L, W, t, w, pid):
    d, _, _ = frame(d); side = (side - d * side.dot(d)).normalized(); n = d.cross(side)
    rings, ms = [], []
    for s, p in ((0, 0.8), (0.35, 1.0), (0.7, 0.6), (1.0, 0.0)):
        c = root + d * L * s - n * (0.1 * L * s * s)
        hw, th = max(W / 2 * p, 0.005), max(t / 2 * (1 - 0.6 * s), 0.004)
        rings.append([c - side * hw, c + n * th, c + side * hw, c - n * th]); ms.append((pid, s, 0))
    loft(part, rings, w, ms)

mat = bpy.data.materials.new('boar'); mat.use_nodes = True

# ---- 4. The head: a loft in the head's own frame (forward and a little down, up, out to the left) -------------------
H0 = head('Head')
FWD = V(0, -1, -0.32).normalized(); SIDE = V(1, 0, 0); UP = SIDE.cross(FWD).normalized() * -1
if UP.z < 0: UP = -UP
HK = 1.32
ORG = H0 + V(0, 0.55, -0.3)
def hp(s, x, z): return ORG + (FWD * s + SIDE * x + UP * z) * HK
NS = 16
MZ = -0.14  # the mouth line, below the head's axis
SK = [  # s along, half width, height above the axis, depth below it (the jowls deep, the snout narrow and flat beneath)
    (-0.95, 0.5, 0.6, 0.55), (-0.5, 0.84, 1.02, 0.9), (-0.15, 0.88, 0.96, 0.92), (0.25, 0.74, 0.8, 0.8), (0.55, 0.52, 0.56, 0.5),
    (0.85, 0.4, 0.43, 0.4), (1.3, 0.35, 0.37, 0.4), (1.72, 0.32, 0.34, 0.4)]
def ring_pt(s, w, top, bot, th):
    c, sn = math.cos(th), math.sin(th)
    x = w * math.copysign(abs(c) ** 0.75, c)
    z = (top if sn > 0 else bot) * math.copysign(abs(sn) ** 0.85, sn)
    return x, z
def skull(s):
    for a, b in zip(SK, SK[1:]):
        if a[0] <= s <= b[0]:
            f = (s - a[0]) / (b[0] - a[0]); return tuple(a[i] + (b[i] - a[i]) * f for i in (1, 2, 3))
    return SK[-1][1:] if s > 0 else SK[0][1:]
def flat(s):  # how far the underside is cut flat at the mouth line (none at the jowls, all along the snout)
    return max(0.0, min(1.0, (s - 0.3) / 0.25))
def upper_pt(s, th):
    w, top, bot = skull(s); x, z = ring_pt(s, w, top, bot, th)
    f = flat(s)
    if z < MZ and f > 0:
        z = z + (MZ - 0.02 * math.sin(th) - z) * f; x *= 1 - 0.08 * f * (-math.sin(th))
    return x, z
hd = Part('Boar_Head')
WH = {'Head': 1.0}
SNOUT0 = 0.75
rings, ws, ms = [], [], []
SS = sorted({round(x, 3) for x in list(np.arange(-0.95, 1.72, 0.14)) + [1.72]})
for s in SS:
    w, top, bot = skull(s)
    r = []; mm = []
    for k in range(NS):
        th = 2 * math.pi * k / NS
        x, z = upper_pt(s, th)
        r.append(hp(s, x, z))
        if flat(s) > 0.5 and z < MZ + 0.03 and s > 0.6: mm.append((MOUTH, 0, 0))  # the palate, seen when the jaw drops
        elif s > SNOUT0: mm.append((SNOUT, min(1.0, (s - SNOUT0) / 0.97), 0))
        else: mm.append((SKIN, 0, max(0.0, math.sin(th))))
    rings.append(r); ws.append({'Head': 0.3, 'Neck3': 0.7} if s < -0.7 else {'Head': 0.6, 'Neck3': 0.4} if s < -0.3 else WH); ms.append(mm)
n0 = len(hd.verts)
loft(hd, rings, ws, (SKIN, 0, 0), cap0=True, cap1=False)
for i, mm in enumerate(ms):
    for k in range(NS): hd.m[n0 + i * NS + k] = mm[k]
# The nose: an oval pink disc on the end of the snout, two dark nostrils in it.
s1 = SK[-1][0]
disc = []
for ds, f in ((0.0, 1.0), (0.03, 1.06), (0.08, 1.0)):
    disc.append([hp(s1 + ds, *ring_pt(0, 0.3 * f, 0.31 * f, 0.26 * f, 2 * math.pi * k / NS)) + UP * 0.02 for k in range(NS)])
loft(hd, disc, WH, (NOSE, 0.5, 0), cap0=False, cap1=True)
for sx in (1, -1):
    ball(hd, hp(s1 + 0.09, sx * 0.11, 0.02), V(0.06, 0.035, 0.075), WH, (NOSTRIL, 0, 0), rings=4, sides=6)
# The lower jaw, hanging open: a scoop with gums on top, hinged under the jowls.
HINGE = hp(0.3, 0, MZ)
JAW_OPEN = Matrix.Rotation(math.radians(20), 3, SIDE)  # (the front swung down)
def jaw(p): return HINGE + JAW_OPEN @ (p - HINGE)
JW = [(0.3, 0.6, 0.4), (0.6, 0.42, 0.36), (0.95, 0.33, 0.3), (1.25, 0.29, 0.25), (1.48, 0.25, 0.19), (1.6, 0.17, 0.1)]
jrings, jms = [], []
for s, w, d in JW:
    r = []; mm = []
    for k in range(NS):
        th = 2 * math.pi * k / NS; c, sn = math.cos(th), math.sin(th)
        x = w * math.copysign(abs(c) ** 0.7, c)
        z = 0.03 * sn if sn > 0 else d * sn
        r.append(jaw(hp(s, x, MZ - 0.01 + z))); mm.append((MOUTH, 0, 0) if sn > 0.3 else (SNOUT, 0.25, 0) if s > SNOUT0 else (SKIN, 0.3, 0))
    jrings.append(r); jms.append(mm)
n0 = len(hd.verts)
loft(hd, jrings, WH, (SKIN, 0, 0))
for i, mm in enumerate(jms):
    for k in range(NS): hd.m[n0 + i * NS + k] = mm[k]
# Teeth: a row down each side of the upper lip, and up from the lower.
for sx in (1, -1):
    for s in (0.75, 0.95, 1.15, 1.35):
        w = skull(s)[0] * 0.84
        b = hp(s, sx * w, MZ + 0.02); horn(hd, [b, b - UP * 0.12], [0.035, 0.0], WH, TOOTH, sides=4)
    for s in (0.7, 0.9, 1.1, 1.35):
        w = next(j[1] for j in JW if j[0] >= s) * 0.82
        b = jaw(hp(s, sx * w, MZ - 0.01)); horn(hd, [b, b + JAW_OPEN @ UP * 0.1], [0.032, 0.0], WH, TOOTH, sides=4)
# Tusks: the great pair from the sides of the lower jaw, past the lip, curving out, up and back; a small pair from the upper lip.
for sx in (1, -1):
    b0 = hp(1.15, sx * 0.3, MZ - 0.08)
    j0 = jaw(b0)  # (rooted in the dropped jaw, sweeping up past the lip towards the eye)
    pts = [j0, j0 + SIDE * sx * 0.12 + UP * 0.36 + FWD * 0.04, j0 + SIDE * sx * 0.24 + UP * 0.74 - FWD * 0.08, j0 + SIDE * sx * 0.28 + UP * 1.0 - FWD * 0.3]
    horn(hd, pts, [0.14, 0.12, 0.08, 0.0], WH, TUSK, sides=8)
    b = hp(1.5, sx * 0.3, MZ + 0.04)
    horn(hd, [b, b + SIDE * sx * 0.08 + UP * 0.1 + FWD * 0.04, b + SIDE * sx * 0.12 + UP * 0.26 - FWD * 0.04], [0.055, 0.04, 0.0], WH, TUSK, sides=6)
# Eyes, set high and back above the jowls: pale, a dark pupil, under a heavy scowling brow.
for sx in (1, -1):
    s = 0.22; w, top, bot = skull(s)
    x, z = ring_pt(s, w, top, bot, math.radians(42)); e = hp(s, sx * x * 0.97, z)
    out = (SIDE * sx * x + UP * z).normalized()
    ball(hd, e, 0.1, WH, (EYEW, 0, 0), rings=5, sides=8)
    ball(hd, e + out * 0.075 + FWD * 0.03, 0.05, WH, (EYE, 0, 0), rings=4, sides=6)
    brow = []
    for ss, r, lift in ((-0.08, 0.07, 0.06), (0.15, 0.1, 0.1), (0.38, 0.09, 0.03), (0.6, 0.05, -0.04)):
        w2, top2, bot2 = skull(ss); x2, z2 = ring_pt(ss, w2, top2, bot2, math.radians(52))
        c = hp(ss, sx * x2 * 0.98, z2 + lift)
        brow.append([c + SIDE * sx * r * math.cos(a) + UP * r * 0.7 * math.sin(a) for a in [2 * math.pi * k / 6 for k in range(6)]])
    loft(hd, brow, WH, (SKIN, 0, 1.0))
# Ears: big and pointed, set back on the skull, cocked up and out.
for sx in (1, -1):
    w, top, bot = skull(-0.25); x, z = ring_pt(-0.25, w, top, bot, math.radians(66))
    root = hp(-0.25, sx * x * 0.9, z * 0.9)
    leaf(hd, root, UP * 1.0 + SIDE * sx * 0.75 - FWD * 0.4, FWD, 0.92, 0.52, 0.11, WH, EAR)
hd_ob = hd.build(mat)

# ---- 5. Mane, fringe and tufts --------------------------------------------------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me)
hm = hd_ob.data
off = len(bm0.verts)
for v in hm.vertices: bm0.verts.new(v.co)
bm0.verts.ensure_lookup_table()
for p in hm.polygons:
    try: bm0.faces.new([bm0.verts[off + i] for i in p.vertices])
    except ValueError: pass
bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
wlist = []
for v in me.vertices: wlist.append({gname[g.group]: g.weight for g in v.groups})
for v in hm.vertices: wlist.append(dict(hd.w[v.index]))
kd = KDTree(len(wlist))
for i, v in enumerate(bm0.verts): kd.insert(v.co, i)
kd.balance()
def weights_at(p):
    acc = {}
    for co, i, d in kd.find_n(p, 3):
        for g, w in wlist[i].items(): acc[g] = acc.get(g, 0) + w / max(d, 1e-3)
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; t = sum(w for _, w in best)
    return {g: w / t for g, w in best}
def hit(o, d):
    h, n, fi, _ = bvh.ray_cast(o, d)
    return (h, n) if h is not None else (None, None)

fur = Part('Boar_Fur')
BACK, UPW = V(0, 1, 0), V(0, 0, 1)
# The crest: down the middle and two rows each side, from the crown to the middle of the back, tallest over the hump.
crown = hp(0.1, 0, 0.7)
for i in range(32):
    y = crown.y + 0.05 + i * 0.12
    if y > 1.1: break
    peak = math.exp(-((y + 1.5) / 1.1) ** 2)
    for row, (x, k) in enumerate(((0, 1.0), (0.22, 0.78), (-0.22, 0.78), (0.42, 0.5), (-0.42, 0.5))):
        if row > 2 and (y > -0.9 or i % 2): continue
        h, n = hit(V(x + R.uniform(-0.03, 0.03), y + R.uniform(-0.04, 0.04), 9), V(0, 0, -1))
        if h is None: continue
        L = (0.55 + 1.05 * peak) * k * R.uniform(0.85, 1.12) * (1 - max(0, y - 0.2) * 0.5)
        d = UPW * 1.0 + BACK * 0.5 + V(x * 1.6, 0, 0)
        blade(fur, h - n * 0.04, d, BACK, L, 0.3 * k + 0.06, 0.08, weights_at(h), MANE, bend=BACK, bendk=0.35)
# The ruff: black spikes round the back of the jaw and cheeks, swept back over the neck.
for k in range(16):
    th = math.radians(-160 + k * 340 / 15)
    if math.sin(th) > 0.8: continue  # (the crest covers the top)
    for ss, ll in ((-0.15, 0.42), (-0.45, 0.6)):
        w, top, bot = skull(ss); x, z = ring_pt(ss, w, top, bot, th)
        root = hp(ss, x, z); out = (SIDE * x + UP * z).normalized()
        blade(fur, root - out * 0.05, -FWD * 1.0 + out * 0.3 - UP * 0.15, out.cross(FWD), ll * R.uniform(0.85, 1.15), 0.2, 0.06,
              {'Head': 0.6, 'Neck3': 0.4} if ss > -0.3 else {'Head': 0.4, 'Neck3': 0.6}, MANE, bend=-FWD, bendk=0.2)
# The fringe under the belly and chest.
for y in np.arange(-2.0, 1.0, 0.24):
    for x in (-0.3, 0.3):
        h, n = hit(V(x, y, -2), V(0, 0, 1))
        if h is None or h.z > 2.6: continue
        blade(fur, h + V(0, 0, 0.04), -UPW + BACK * 0.35 + V(x * 0.8, 0, 0), BACK, R.uniform(0.32, 0.48), 0.14, 0.06, weights_at(h), MANE, bend=BACK, bendk=0.1)
# Tufts over the hooves and at the elbows.
for leg in ('IKFrontLeg.L', 'IKFrontLeg.R', 'IKBackLeg.L', 'IKBackLeg.R'):
    c = head(leg) + V(0, 0, 0.12)
    for k in range(5):
        a = 2 * math.pi * k / 5; d = V(math.cos(a), math.sin(a), 0)
        h, n = hit(c + d * 1.5, -d)
        if h is None: continue
        blade(fur, h - n * 0.03, n * 0.35 - UPW + BACK * 0.15, d.cross(UPW), R.uniform(0.32, 0.42), 0.13, 0.05, weights_at(h), MANE, bend=-UPW, bendk=0.1)
for sx in ('L', 'R'):
    c = tail(f'FrontUpperLeg.{sx}') + V(0, 0, 0.2)
    h, n = hit(c + V(0, 1.5, 0), V(0, -1, 0))
    if h is not None:
        for k in range(3):
            blade(fur, h - n * 0.02 + V(0, 0, 0.15 * (k - 1)), BACK + V(0, 0, -0.5), UPW, 0.4, 0.14, 0.05, weights_at(h), MANE)
# The tail's tuft.
te = tail('Tail6')
for k in range(7):
    a = 2 * math.pi * k / 7
    d = V(math.cos(a) * 0.45, 0.2 + math.sin(a) * 0.45, -1)
    blade(fur, te, d, V(-math.sin(a), math.cos(a), 0), R.uniform(0.42, 0.55), 0.13, 0.05, {'Tail6': 0.5, 'Tail7': 0.5}, MANE)
fur_ob = fur.build(mat)

# ---- 6. The body's mask: hooves dark; legs darkening to the hoof; belly pale; the back (for the darker saddle) ------
me = body.data
at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
bone_of = [dom(v) for v in me.vertices]
for p in me.polygons:
    name = mats.get(p.material_index, '')
    for li in p.loop_indices:
        vi = me.loops[li].vertex_index; v = me.vertices[vi]; n = v.normal
        if name == 'Hooves': at.data[li].color = (HOOF / 15, 0, 0, 1); continue
        leg = 'Leg' in bone_of[vi] or bone_of[vi].startswith(('FF', 'IK'))
        if leg and v.co.z < 1.6:
            at.data[li].color = (LEG / 15, max(0.0, min(1.0, (1.6 - v.co.z) / 1.3)), 0, 1); continue
        belly = max(0.75 if name == 'Main_Light' else 0.0, min(1.0, max(0.0, (-n.z - 0.3) / 0.5)))
        at.data[li].color = (SKIN / 15, belly, max(0.0, min(1.0, (n.z - 0.1) / 0.7)), 1)
me.materials.clear(); me.materials.append(mat)
for p in me.polygons: p.material_index = 0

parts = [body, hd_ob, fur_ob]
for o in parts:
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(50))
body.modifiers.new('Armature', 'ARMATURE').object = rig if not any(m.type == 'ARMATURE' for m in body.modifiers) else None

# ---- 7. UVs over every part, and the masks baked ---------------------------------------------------------------------
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 16
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
mimg, simg, aoimg = bake_img('masks'), bake_img('spots'), bake_img('ao')
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
attr = N('ShaderNodeAttribute'); attr.attribute_name = 'mask'
em = N('ShaderNodeEmission'); L(attr.outputs['Color'], em.inputs[0])
outn = N('ShaderNodeOutputMaterial'); L(em.outputs[0], outn.inputs['Surface'])
tex = N('ShaderNodeTexImage'); tex.image = mimg; nt.nodes.active = tex
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 8
bpy.ops.object.bake(type='EMIT')
# The mottling: soft round blotches (a Voronoi's distance to the nearest point, thresholded), in the object's space.
tc = N('ShaderNodeTexCoord'); vor = N('ShaderNodeTexVoronoi'); vor.feature = 'F1'; vor.inputs['Scale'].default_value = 2.4
vor.inputs['Randomness'].default_value = 1.0
L(tc.outputs['Object'], vor.inputs['Vector'])
ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 2.5; L(tc.outputs['Object'], ns.inputs['Vector'])
mx = N('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; L(ns.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = 0.25; L(vor.outputs['Distance'], mx.inputs[2])
L(mx.outputs[0], em.inputs[0]); tex.image = simg; scene.cycles.samples = 4
bpy.ops.object.bake(type='EMIT')
tex.image = aoimg; scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
# The plagued boar's marks: world position and normal baked too (plaguekit.py), the ribs and sores laid on in numpy.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plaguekit as PK
POS = PK.bake_vec(bpy, (mat,), bake_img('pos'), 'Position')
NRM = PK.bake_vec(bpy, (mat,), bake_img('nrm'), 'Normal')
rig.data.pose_position = 'POSE'
M = np.array(mimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
SP = np.array(simg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., 0]
AO = np.array(aoimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., 0]
def box(x, r=4):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)

# ---- 8. The palettes --------------------------------------------------------------------------------------------------
def rgb(*c): return np.array(c, dtype=np.float32) / 255
PALETTES = {
    # The old world's mottled boars: pale grey-white, darker grey blotches, a greyer back, a black crest and tufts.
    'boar': dict(snout=rgb(190, 160, 158), skin=rgb(200, 192, 180), skin_d=rgb(140, 132, 124), belly=rgb(226, 220, 206), spot=rgb(118, 110, 102),
                 leg_d=rgb(96, 90, 86), mane=rgb(26, 28, 36), mane_t=rgb(62, 68, 86), spots=1.0),
    # The crag boars': blue-black all over, the crest black.
    'boar-variant-a': dict(snout=rgb(120, 96, 110), skin=rgb(58, 62, 78), skin_d=rgb(34, 36, 48), belly=rgb(88, 90, 104), spot=rgb(40, 42, 54),
                           leg_d=rgb(22, 22, 28), mane=rgb(16, 16, 22), mane_t=rgb(70, 74, 92), spots=0.3),
    # The goretusks': tawny orange, a darker back, a crest dark plum.
    'boar-variant-b': dict(snout=rgb(196, 130, 110), skin=rgb(214, 150, 70), skin_d=rgb(164, 96, 44), belly=rgb(240, 206, 140), spot=rgb(150, 86, 40),
                           leg_d=rgb(90, 52, 30), mane=rgb(46, 28, 36), mane_t=rgb(120, 72, 80), spots=0.5),
    # The plagued boar (the Plaguelands' Plagued Swine, Hamhide, Varah): pale corpse grey-violet, a black crest, dark
    # hollows round the eyes, the ribs bare through rotted hide down each flank, a few sores (the marks: plaguekit.py).
    'boar-plagued': dict(snout=rgb(196, 150, 160), skin=rgb(168, 160, 178), skin_d=rgb(104, 96, 120), belly=rgb(198, 192, 200), spot=rgb(126, 112, 134),
                         leg_d=rgb(70, 62, 78), mane=rgb(22, 24, 34), mane_t=rgb(66, 76, 98), spots=0.6, ear=rgb(196, 150, 166),
                         plague=dict(rim=rgb(70, 40, 58), raw=rgb(116, 50, 64), pus=rgb(206, 200, 124), pit=rgb(110, 76, 60),
                                     wound=rgb(64, 34, 46), bone=rgb(226, 216, 196), socket=rgb(36, 30, 44))),
}
COMMON = dict(hoof=rgb(26, 24, 26), tusk=rgb(244, 236, 212), tusk_d=rgb(170, 150, 118), nose=rgb(226, 150, 160), nose_d=rgb(176, 104, 118),
              nostril=rgb(60, 24, 32), ear=rgb(230, 156, 164), eye=rgb(20, 12, 10), mouth=rgb(150, 52, 64), eyew=rgb(220, 206, 170), tooth=rgb(240, 232, 210))
rng = np.random.default_rng(3)
def blotch(cells, amt):
    g = rng.random((cells + 1, cells + 1)).astype(np.float32)
    yi = np.linspace(0, cells, RES); y0 = np.floor(yi).astype(int).clip(0, cells - 1); fy = yi - y0; fy = fy * fy * (3 - 2 * fy)
    a = g[y0][:, y0]; b = g[y0][:, y0 + 1]; c = g[y0 + 1][:, y0]; d = g[y0 + 1][:, y0 + 1]
    n = (a * (1 - fy[None]) + b * fy[None]) * (1 - fy[:, None]) + (c * (1 - fy[None]) + d * fy[None]) * fy[:, None]
    return 1 + (n - 0.5) * 2 * amt
BL = blotch(14, 0.05)[..., None]
pid = np.rint(M[..., 0] * 15).astype(int); g = np.clip(M[..., 1:2], 0, 1); dz = np.clip(M[..., 2:3], 0, 1)
ao = (0.45 + 0.55 * np.clip(AO, 0, 1))[..., None]
spot = np.clip((0.34 - SP) / 0.08, 0, 1)[..., None]
def mix(a, b, t): return a * (1 - t) + b * t
def paint(P):
    P = {**COMMON, **P}
    col = np.zeros((RES, RES, 3), np.float32)
    skin = mix(P['skin'], P['skin_d'], np.clip(dz * 1.3 - 0.35, 0, 1) * 0.8)
    skin = mix(skin, P['spot'], spot * (1 - g) * P['spots'] * 0.85)
    skin = mix(skin, P['belly'], g ** 0.8) * BL
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN), skin, col)
    col = np.where(sel(LEG), mix(mix(P['skin'], P['spot'], spot * P['spots'] * 0.6), P['leg_d'], np.clip(g * 1.3, 0, 1) ** 1.5) * BL, col)
    col = np.where(sel(HOOF), P['hoof'] * np.ones_like(col), col)
    col = np.where(sel(MANE), mix(P['mane'], P['mane_t'], np.clip(g * 1.6 - 0.6, 0, 1)) * BL, col)
    col = np.where(sel(TUSK), mix(P['tusk_d'], P['tusk'], np.clip(g * 2.2, 0, 1)), col)
    col = np.where(sel(NOSE), mix(P['nose'], P['nose_d'], 0.3) * np.ones_like(col), col)
    col = np.where(sel(NOSTRIL), P['nostril'] * np.ones_like(col), col)
    col = np.where(sel(EAR), mix(P['skin_d'], P['ear'], 0.6) * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(TOOTH), P['tooth'] * np.ones_like(col), col)
    col = np.where(sel(EYEW), P['eyew'] * np.ones_like(col), col)
    col = np.where(sel(SNOUT), mix(mix(P['skin'], P['spot'], spot * P['spots'] * 0.5), P['snout'], np.clip(g, 0, 1) ** 1.4 * 0.75) * BL, col)
    return np.clip(col * ao, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
# Where the marks go: four ribs down each flank behind the shoulder, sores over the hide (none on the face), hollows
# round the eyes.
hide = np.isin(pid, (SKIN, LEG)) & (POS[..., 2] > -1.9)  # (the atlas's gaps: the position bake leaves them at -2)
FA = np.array((0, -1, 0), np.float32)
hz = POS[hide & (pid == SKIN)]; fp = hz @ FA; zlo, zhi = np.percentile(hz[:, 2], (1, 99)); fa, fb = np.percentile(fp, (1, 99)); BL_ = fb - fa
eyes = POS[(pid == EYE) & (POS[..., 2] > -1.9)]
EYES = [eyes[eyes[:, 0] * sd > 0].mean(axis=0) for sd in (1, -1)]
MARKS = PK.sores(POS, hide, 10, 0.06 * BL_, 0.09 * BL_, seed=4, keep_out=lambda p: min(np.linalg.norm(p - e) for e in EYES) < 0.25 * BL_)
zm = 0.15 * (zlo + 0.68 * (zhi - zlo))
RIB, BONE = PK.gashes(POS, NRM, hide & (pid == SKIN), FA, fa + 0.42 * BL_ + zm, fa + 0.64 * BL_ + zm,
                      zlo + 0.5 * (zhi - zlo), zlo + 0.86 * (zhi - zlo), 4, 0.036 * BL_, slant=0.15, seed=6)
BONE = np.clip(BONE * 1.6, 0, 1)  # (the ribs show broader than a claw-rake's bar)
SOCK = np.zeros(POS.shape[:2], np.float32)
for e in EYES: SOCK = np.maximum(SOCK, np.clip((0.12 * BL_ - np.linalg.norm(POS - e, axis=-1)) / (0.06 * BL_), 0, 1))
SOCK *= np.isin(pid, (SKIN, SNOUT))
print('PLAGUE boar length', BL_, 'height', zlo, zhi, 'f', fa, fb, 'eyes', EYES)
for k, P in PALETTES.items():
    col = paint(P)
    if 'plague' in P:
        Q = P['plague']; col = mix(col, Q['socket'] * ao, SOCK[..., None] * 0.85)
        col = PK.overlay(col, ao, MARKS, RIB, BONE, Q)
    save(col, f'{OUT}/{k}_texture.png')

nt.nodes.clear()
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/boar_texture.png'); it.image.colorspace_settings.name = 'sRGB'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts: o.data.color_attributes.remove(o.data.color_attributes['mask'])

# ---- 9. Export --------------------------------------------------------------------------------------------------------
rig.animation_data.action = bpy.data.actions['Idle']
if bpy.data.actions['Idle'].slots: rig.animation_data.action_slot = bpy.data.actions['Idle'].slots[0]
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/boar.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/boar.glb', export_format='GLB', use_selection=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_image_format='AUTO')
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print('BOAR triangles', tris, {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts}, 'bones', len(rig.data.bones), 'clips', sorted(a.name for a in bpy.data.actions))
