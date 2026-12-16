# The felhound, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals wolf (KayKit has
# no quadruped rig): the wolf's armature and all twelve clips kept, its mesh set aside, and a new body grown round the
# bones from soft blobs (metaballs, as the worg's: scripts/blender/worg.py), with hard parts built on.
# A felhound is a demon's hunting hound, part dog, part lizard, and what sells it at phone distance is: two long whip
# tentacles rising from the shoulders and arching forward over the head, banded black and bone, each ending in a red
# star-shaped sucker; a low, wide, eyeless head that is mostly jaw, a full row of long teeth; two great bone horns
# sweeping out from behind the jaw and forward along the head; a back armoured in black-and-bone banded plates with a
# fringe of dark quills; a lean, low body in orange-red scaly hide netted with dark cracks; cream tufts at the ankles
# over black claws; a long thin spined tail. Smooth-shaded, skinned with bone-heat weights, painted on baked masks.
# (Reference brief: mobs/felhound/reference-brief.md on the models branch.)
#
#   python scripts/blender/felhound.py <Wolf.gltf> <out dir>
# writes <out>/felhound.glb, felhound.blend, felhound_texture.png and felhound-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(66)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['AnimalArmature']
wolf = bpy.data.objects['Wolf']
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- 1. Posture: the head carried low and forward, the tail straight out behind (baked into the rest) --------------
POSE = {'Neck1': -12, 'Neck2': -6, 'Head': 12, 'Tail1': -14, 'Tail2': 6, 'Tail3': 4}
for n, deg in POSE.items():
    pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(deg), 0, 0)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = wolf
for m in list(wolf.modifiers):
    if m.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
gone = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(gone)
for c in wolf.users_collection: c.objects.unlink(wolf)
gone.objects.link(wolf); gone.hide_viewport = gone.hide_render = True

B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
H, HT = B['Head']
HF = (HT - H).normalized()

# ---- 2. The body: metaballs round the bones --------------------------------------------------------------------------
def family(name, res=0.04):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5, squash=1.0):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, 1, 1, squash)
def along(d): return Vector((0, 1, 0)).rotation_difference(d)
V = Vector
X = V((1, 0, 0)); Y = V((0, 1, 0)); Z = V((0, 0, 1))
mb, mbo = family('FelBody')
# Trunk: lean and low, a deep narrow chest under the withers, a tucked waist, strong hips.
blob(mb, V((0, -0.84, 1.44)), 0.48, 1.02, 1.25, 1.15)  # (deep and heavy, so the legs read short, as a lizard's)
blob(mb, V((0, -0.98, 1.86)), 0.33, 1.15, 1.2, 0.9)
blob(mb, V((0, -0.36, 1.5)), 0.41, 0.98, 1.25, 1.05)
blob(mb, V((0, 0.14, 1.66)), 0.31, 0.95, 1.2, 0.95)
blob(mb, V((0, 0.58, 1.66)), 0.34, 1.05, 1.05, 1.0)
blob(mb, V((0, -1.36, 1.8)), 0.34, 1.05, 1.2, 1.0)   # the neck, thick and short
blob(mb, V((0, -1.62, 1.9)), 0.3, 1.15, 1.0, 0.95)
# Legs: strong forearms, lean shanks, the hocks far back.
for s in (1, -1):
    blob(mb, V((0.3 * s, -0.9, 1.3)), 0.34, 0.88, 1.1, 1.3)  # the shoulder
    tube(mb, V((0.32 * s, -0.86, 1.1)), V((0.33 * s, -0.9, 0.42)), 0.25, 0.14, 7)
    blob(mb, V((0.33 * s, -0.95, 0.24)), 0.145)
    blob(mb, V((0.33 * s, -1.06, 0.08)), 0.15, 1.05, 1.5, 0.5)
    blob(mb, V((0.3 * s, 0.56, 1.38)), 0.34, 0.85, 1.15, 1.2)  # the haunch
    tube(mb, V((0.33 * s, 0.45, 1.28)), V((0.34 * s, 1.16, 0.86)), 0.28, 0.16, 7)
    tube(mb, V((0.34 * s, 1.2, 0.8)), V((0.34 * s, 1.0, 0.24)), 0.14, 0.12, 5)
    blob(mb, V((0.34 * s, 0.9, 0.08)), 0.15, 1.05, 1.5, 0.5)
# The tail: long and thin, straight out behind and tapering to a point.
tb = [B[f'Tail{i}'][0] for i in range(1, 9)] + [B['Tail8'][1]]
for i in range(len(tb) - 1):
    t0, t1 = i / (len(tb) - 1), (i + 1) / (len(tb) - 1)
    tube(mb, tb[i], tb[i + 1], 0.19 * (1 - 0.72 * t0), 0.19 * (1 - 0.72 * t1), 3)
# Head: low, wide and flat, mostly jaw; no eyes; heavy brows over where the eyes would be.
up = HF.cross(X).normalized()
if up.z < 0: up = -up
HS = 1.78  # (Steve 2026-12-16: the head bigger, as the references': nearly a third of the body)
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HS
HQ = along(HF)
blob(mb, hp(0.02, 0, 0.03), 0.22 * HS, 1.3, 1.15, 0.82)
for s in (1, -1):
    blob(mb, hp(0.06, 0.17 * s, -0.05), 0.14 * HS, 1.0, 1.3, 0.95)  # the jaw muscles
    blob(mb, hp(0.2, 0.1 * s, 0.1), 0.075 * HS, 1.1, 1.6, 0.7, rot=HQ)  # the brows
blob(mb, hp(0.38, 0, -0.01), 0.15 * HS, 1.22, 2.25, 0.62, rot=HQ)  # the upper jaw, broad and flat
jb, jbo = family('FelJaw', 0.03)
JAW_OPEN = math.radians(16)
hinge = hp(0.03, 0, -0.12)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.34 * HS - up * 0.01, 0.13 * HS, 1.12, 2.2, 0.55, rot=along(jd))
mi, mio = family('FelMouth', 0.03)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF
blob(mi, hinge + md * 0.3 * HS + up * 0.01, 0.1 * HS, 0.95, 1.95, 0.5, rot=along(md))
# The back's armour: a row of plates over the spine from the withers to the hips, like a lizard's banded back.
pb_, pbo = family('FelPlates', 0.03)
PLATES = []
for k in range(12):
    y = -1.32 + k * 0.17
    zt = {True: 0.0}.get(False, 0)
    z = 2.03 - 0.05 * abs(k - 3) / 3 if k < 4 else 1.98 - 0.02 * (k - 4)
    if k >= 8: z = 1.98 - 0.03 * (k - 8)
    w = 1.25 - 0.04 * abs(k - 4)
    blob(pb_, V((0, y, z + 0.06)), 0.22, w * 1.35, 0.42, 0.45)
    PLATES.append((y, z))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'felhound_body'); jaw = to_mesh(jbo, 'felhound_jaw'); mouth = to_mesh(mio, 'felhound_mouth'); plates = to_mesh(pbo, 'felhound_plates')
for o in (mbo, jbo, mio, pbo): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.03, 0.05)
tidy(jaw, 0.022, 0.11)
tidy(mouth, 0.025, 0.1)
tidy(plates, 0.025, 0.11)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth), 'plates', tris(plates))

# ---- 3. Skin: bone-heat weights on the body and plates (IK and pole targets kept out); jaw and mouth ride the head ----
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK', 'Ear'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); plates.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups or not plates.vertex_groups: raise SystemExit('bone heat failed')
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig
for o in (jaw, mouth): rigid(o, 'Head')
for o in (body, plates):
    for x in bpy.data.objects: x.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}

# ---- 4. The parts: horns, teeth, tentacles and their star suckers, quills, claws, tufts -----------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
jbm = bmesh.new(); jbm.from_mesh(jaw.data); jbvh = BVHTree.FromBMesh(jbm)
pbm = bmesh.new(); pbm.from_mesh(plates.data); pbm.verts.ensure_lookup_table(); pbm.faces.ensure_lookup_table(); pbvh = BVHTree.FromBMesh(pbm)
def face_weights(fi, hit, obj=body, bmx=bm0):
    f = bmx.faces[fi]; acc = {}; gn = {g.index: g.name for g in obj.vertex_groups}
    for v in f.verts:
        d = max(1e-4, (v.co - hit).length)
        for g in obj.data.vertices[v.index].groups: acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return [(gn[g], w / tot) for g, w in best]
def cast(o, d, tree=None):
    hit, n, fi, _ = (tree or bvh).ray_cast(o, d.normalized())
    return (hit, n, fi) if hit is not None else None

HIDE, CLAW, TOOTH, HORN, GUM, TENT, STAR, QUILL, PLATE, TUFT = range(10)
NPART = 11.0
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def _ring(self, p, side, n, w, th, sides, weights, pid, g):
        ring = []
        for a in range(sides):
            ang = a * 2 * math.pi / sides
            ring.append(len(self.verts)); self.verts.append(p + side * math.cos(ang) * w + n * math.sin(ang) * th)
            self.wts.append(weights); self.pid.append(pid); self.g.append(g)
        return ring
    def _skin(self, idx, tip, sides):
        for a, b in zip(idx, idx[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        for i in range(sides): self.faces.append((idx[-1][i], idx[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(idx[0])))
    def spike(self, base, direction, length, width, thick, side, pid, weights, bend=Vector((0, 0, -1)), bendk=0.0, g0=0.0, g1=1.0, sides=7, rings=None):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized()
        n = direction.cross(side).normalized()
        rings = rings or [(0.0, 1.0), (0.3, 0.88), (0.6, 0.62), (0.85, 0.32)]
        idx = []; p = base.copy(); last_t = 0.0
        for t, w in rings:
            dd = (direction + bend * bendk * t * t).normalized(); p = p + dd * (length * (t - last_t)); last_t = t
            idx.append(self._ring(p, side, n, width * w, thick * w, sides, weights, pid, g0 + (g1 - g0) * t))
        dd = (direction + bend * bendk).normalized()
        tip = len(self.verts); self.verts.append(p + dd * length * (1 - last_t))
        self.wts.append(weights); self.pid.append(pid); self.g.append(g1)
        self._skin(idx, tip, sides)
    def path(self, pts, radii, pid, weights, gvals, sides=8):
        """A tube along a polyline, capped at both ends (a tentacle)."""
        idx = []; prev_side = None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            side = prev_side if prev_side is not None else (X if abs(d.dot(X)) < 0.9 else Y)
            side = (side - d * side.dot(d)).normalized(); prev_side = side
            n = d.cross(side).normalized()
            w = weights(i) if callable(weights) else weights
            idx.append(self._ring(p, side, n, radii[i], radii[i], sides, w, pid, gvals[i]))
        tip = len(self.verts); self.verts.append(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 0.6)
        w = weights(len(pts) - 1) if callable(weights) else weights
        self.wts.append(w); self.pid.append(pid); self.g.append(gvals[-1])
        self._skin(idx, tip, sides)
    def ball(self, c, r, pid, weights, sq=(1, 1, 1), seg=12, ring=8, g=0.5):
        st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self.verts.append(c + Vector((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])))
                self.wts.append(weights); self.pid.append(pid); self.g.append(g)
        top = len(self.verts); self.verts.append(c + Vector((0, 0, r * sq[2]))); bot = top + 1; self.verts.append(c - Vector((0, 0, r * sq[2])))
        for _ in range(2): self.wts.append(weights); self.pid.append(pid); self.g.append(g)
        for i in range(ring - 2):
            for j in range(seg):
                a = st + i * seg + j; b = st + i * seg + (j + 1) % seg
                self.faces.append((a, b, b + seg, a + seg))
        for j in range(seg):
            self.faces.append((top, st + (j + 1) % seg, st + j))
            l = st + (ring - 2) * seg; self.faces.append((bot, l + j, l + (j + 1) % seg))
    def build(self):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        m.validate(); o = bpy.data.objects.new(self.name, m); scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, w in ws:
                vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([vi], w, 'REPLACE')
        a = m.attributes.new('pid', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.pid])
        a = m.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.g])
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o.parent = rig
        bmx = bmesh.new(); bmx.from_mesh(m); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(m); bmx.free()
        for p in m.polygons: p.use_smooth = True
        return o

HEADW = [('Head', 1.0)]
bits = Part('felhound_bits')
LONGRING = [(0.0, 1.0), (0.15, 0.97), (0.3, 0.9), (0.45, 0.8), (0.6, 0.66), (0.75, 0.5), (0.88, 0.32)]
# Horns: two great bone horns from behind the jaw, sweeping out and then forward along the sides of the head.
for s in (1, -1):
    root = hp(-0.04, 0.19 * s, -0.02)
    bits.spike(root, X * s * 0.5 + HF * 0.7 + up * 0.05, 1.9, 0.17, 0.145, HF, HORN, HEADW,
               bend=HF * 0.4 - X * s * 0.65 + up * 0.6, bendk=1.0, sides=9, rings=LONGRING)
# Teeth: a full row of long teeth along both jaws, the front ones longest, jutting over the lips.
for s in (1, -1):
    for k in range(8):
        f = 0.66 - k * 0.075; L = (0.12 - k * 0.006 + (0.04 if k == 0 else 0)) * HS / 1.38
        h = cast(hp(f, 0.12 * s * (1 - 0.25 * (k == 0)), -0.6), up)
        if h: bits.spike(h[0] + up * 0.035, -up + HF * 0.15 + X * s * 0.15, L, 0.033, 0.03, HF, TOOTH, HEADW, sides=6)
        jdn = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ -up)
        h2 = cast(hinge + jd * ((f - 0.02) * HS * 0.95) + X * 0.11 * s * (1 - 0.25 * (k == 0)) - jdn * 0.6, jdn, jbvh)
        if h2: bits.spike(h2[0] + jdn * 0.035, -jdn + jd * 0.1 + X * s * 0.15, L * 0.9, 0.031, 0.028, jd, TOOTH, HEADW, sides=6)
# The tentacles: from the top of the shoulders, rising and arching forward over the head; banded; a star sucker at the end.
def bez(p0, p1, p2, p3, t): u = 1 - t; return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3
TENTW = lambda i: [('Torso3', 1.0)] if i < 4 else [('Torso3', 0.6), ('Neck1', 0.4)]
for s in (1, -1):
    p0 = V((0.16 * s, -0.8, 2.1)); p1 = V((0.22 * s, -0.5, 3.0)); p2 = V((0.42 * s, -1.3, 3.7)); p3 = V((0.52 * s, -2.15, 3.2))
    N = 18
    pts = [bez(p0, p1, p2, p3, i / (N - 1)) for i in range(N)]
    radii = [0.115 - 0.055 * (i / (N - 1)) for i in range(N)]
    bands = [1.0 if (i // 2) % 2 else 0.0 for i in range(N)]
    bits.path(pts, radii, TENT, TENTW, bands, sides=8)
    # The star: five thick red points round the tip, splayed open, facing forward and down.
    tip = pts[-1]; d = (pts[-1] - pts[-2]).normalized()
    a = (X if abs(d.dot(X)) < 0.9 else Y); a = (a - d * a.dot(d)).normalized(); b = d.cross(a)
    bits.ball(tip + d * 0.02, 0.09, STAR, TENTW(N), seg=10, ring=6, g=1.0)
    for k in range(7):
        ang = k * 2 * math.pi / 7 + 0.3
        r = a * math.cos(ang) + b * math.sin(ang)
        bits.spike(tip + r * 0.05, r + d * 0.55, 0.34, 0.065, 0.034, d, STAR, TENTW(N), bend=d, bendk=0.6, g0=1.0, g1=0.0, sides=6)
# Quills: a fringe of dark quills down each side of the back plates, swept back, and a short crest over the withers.
for k, (y, z) in enumerate(PLATES):
    for s in (1, -1):
        o = V((0.6 * s, y, z + 0.05))
        h = cast(o, V((-s, 0, -0.15)), pbvh)
        if not h: continue
        hit, n, fi = h
        L = 0.55 - 0.025 * abs(k - 3)
        bits.spike(hit - V((0.02 * s, 0, 0)), V((0.8 * s, 0.6, 0.45)), L, 0.06, 0.04, Y, QUILL, face_weights(fi, hit, plates, pbm), bend=V((0, 0, -1)), bendk=0.6, sides=5)
        h2 = cast(V((0.6 * s, y + 0.08, z + 0.16)), V((-s, 0, -0.5)), pbvh)
        if h2: bits.spike(h2[0], V((0.45 * s, 0.75, 0.8)), L * 0.85, 0.055, 0.038, Y, QUILL, face_weights(h2[2], h2[0], plates, pbm), bend=V((0, 0, -1)), bendk=0.3, sides=5)
for k in range(10):
    y = -1.3 + k * 0.17
    h = cast(V((0, y, 2.6)), -Z, pbvh)
    if h: bits.spike(h[0] - Z * 0.02, V((0, 0.7, 0.85)), 0.42 - 0.02 * k, 0.06, 0.045, X, QUILL, face_weights(h[2], h[0], plates, pbm), sides=6)
# Tail spines: small dark spines down the top of the tail.
for i in range(2, 8):
    a_, b_ = B[f'Tail{i}']
    h = cast(a_ + Z * 0.5, -Z)
    if h: bits.spike(h[0] - Z * 0.01, V((0, 0.9, 0.6)), 0.14 - 0.012 * i, 0.03, 0.022, X, QUILL, face_weights(h[2], h[0]), sides=6)
# Ankle tufts: cream fur flaring over each foot; three long black claws in front.
for (y, s, cx, fy) in ((-1.06, 1, 0.33, -1), (-1.06, -1, -0.33, -1), (0.9, 1, 0.34, 1), (0.9, -1, -0.34, 1)):
    h = cast(V((cx, y + 1.5 * (-1 if y < 0 else 1) * -1, 0.3)), V((0, 1 if y < 0 else -1, 0)))
    for k in range(7):
        ang = k * 2 * math.pi / 7 + 0.3
        o = V((cx + math.cos(ang) * 0.4, y + math.sin(ang) * 0.4, 0.32))
        hh = cast(o, V((cx, y, 0.3)) - o)
        if not hh: continue
        dirn = (hh[0] - V((cx, y, 0.32))); dirn.z = 0; dirn = dirn.normalized() + V((0, 0, -0.9))
        bits.spike(hh[0], dirn, 0.2, 0.08, 0.055, Z.cross(dirn) if Z.cross(dirn).length > 0.1 else X, TUFT, face_weights(hh[2], hh[0]), sides=6)
    for k in range(3):
        x = cx + (k - 1) * 0.08
        hc = cast(V((x, y - 1.5, 0.08)), Y)
        if not hc: continue
        bits.spike(hc[0] + Y * 0.03, V((0, -1, -0.35)), 0.19 - abs(k - 1) * 0.03, 0.034, 0.03, X, CLAW, face_weights(hc[2], hc[0]), bendk=0.9, sides=6)
bo = bits.build()
print('PARTS tris', tris(bo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/felhound_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = belly (paler underside), B = grad (horn/claw/tooth root-to-tip, tentacle bands); pos: rest position.
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def mask_obj(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            a.data[li].color = fn(p, o.data.vertices[o.data.loops[li].vertex_index], li)
def body_mask(p, v, li):
    co = v.co; nrm = v.normal
    belly = ss(-0.2, -0.75, nrm.z) * ss(1.15, 1.5, co.z) if co.y < 0.9 else 0.0
    return (HIDE / NPART, belly, 0, 1)
mask_obj(body, body_mask)
mask_obj(plates, lambda p, v, li: (PLATE / NPART, 0, 0, 1))
jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ up
mask_obj(jaw, lambda p, v, li: ((GUM if p.normal.dot(jup) > 0.6 else HIDE) / NPART, 0 if p.normal.dot(jup) > -0.3 else 0.8, 0, 1))
mask_obj(mouth, lambda p, v, li: (GUM / NPART, 0, 0, 1))
pa = bo.data.attributes['pid'].data; ga = bo.data.attributes['grad'].data
mask_obj(bo, lambda p, v, li: (pa[v.index].value / NPART, 0, ga[v.index].value, 1))
parts = [body, plates, jaw, mouth, bo]
mat = bpy.data.materials.new('felhound'); mat.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 4
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
imgs = {k: bake_img(k) for k in ('mask', 'pos', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = which; L(a.outputs['Color'], em.inputs[0])
    elif which == 'pos':
        tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY_ADD'
        mp.inputs[1].default_value = (1 / 8, 1 / 8, 1 / 8); mp.inputs[2].default_value = (0.5, 0.5, 0.25)
        L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], em.inputs[0])
    elif which == 'detail':
        # R: the cracks netting the hide (distance to a Voronoi cell's edge); G: soft mottling; B: facing up.
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 10.0
        L(tc.outputs['Object'], vo.inputs['Vector']); L(vo.outputs['Distance'], comb.inputs[0])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3
        L(tc.outputs['Object'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[1])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'pos', 'detail'):
    graph(mat, which)
    bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, P_, D, AO = px('mask'), px('pos'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); belly = M[..., 1:2]; grad = M[..., 2:3]
pos = (P_[..., :3] - np.array([0.5, 0.5, 0.25], np.float32)) * 8
crack = D[..., 0:1]; mott = D[..., 1:2]; top = D[..., 2:3]
ao = (0.4 + 0.6 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # Classic's felhound: orange-red scaly hide netted with dark crimson cracks, a paler belly; the back's plates banded
    # black and bone; bone horns, black at the root; the tentacles banded black and bone, the stars red.
    'felhound': dict(hide=rgb(220, 104, 42), hide_lt=rgb(248, 158, 78), crack=rgb(110, 30, 16), belly=rgb(244, 168, 104),
                     plate=rgb(34, 28, 30), band=rgb(222, 204, 166), star=rgb(196, 36, 40), star_lt=rgb(250, 120, 110), tuft=rgb(236, 222, 190)),
    # Variant a, a voidhound: the hide dusky violet, the stars and cracks fel green.
    'felhound-variant-a': dict(hide=rgb(104, 62, 128), hide_lt=rgb(150, 104, 180), crack=rgb(52, 140, 40), belly=rgb(150, 120, 170),
                               plate=rgb(30, 26, 36), band=rgb(200, 196, 214), star=rgb(90, 200, 60), star_lt=rgb(190, 255, 140), tuft=rgb(214, 208, 226)),
    # Variant b, a manahound: the hide deep blue-teal, the stars violet.
    'felhound-variant-b': dict(hide=rgb(44, 100, 130), hide_lt=rgb(90, 160, 190), crack=rgb(20, 36, 60), belly=rgb(120, 170, 190),
                               plate=rgb(24, 26, 34), band=rgb(210, 214, 222), star=rgb(150, 60, 200), star_lt=rgb(220, 150, 255), tuft=rgb(220, 226, 232)),
}
COMMON = dict(horn=rgb(236, 222, 186), horn_d=rgb(54, 40, 34), claw=rgb(40, 32, 30), claw_lt=rgb(120, 104, 96), tooth=rgb(248, 240, 214),
              gum=rgb(110, 26, 30), quill=rgb(40, 30, 32), quill_lt=rgb(150, 70, 50))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    hide = mix(P['hide'], P['hide_lt'], np.clip(up_ * 0.6 + (mott - 0.5) * 0.8, 0, 1) * 0.55)
    hide = mix(hide, P['belly'], np.clip(belly * 1.3, 0, 1))
    cr = 1 - np.clip(crack / 0.04, 0, 1)  # (dark lines where the cells meet: the hide's cracks)
    hide = mix(hide, P['crack'], cr * 0.85)
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(HIDE), hide, col)
    # The plates: thin bone bands across the black, one per plate and a fine one between, a bone edge along the top.
    ph = (pos[..., 1:2] + 1.32) / 0.17
    fr = np.abs(((ph * 2) % 1.0) - 0.5) * 2
    band = (fr > 0.62).astype(np.float32)
    plate = mix(P['plate'], P['band'], band * 0.92)
    plate = mix(plate, P['band'] * 0.9, np.clip(up_ - 0.55, 0, 1) * 1.5 * (1 - band))
    col = np.where(sel(PLATE), plate, col)
    col = np.where(sel(HORN), mix(P['horn_d'], P['horn'], np.clip(grad * 2.2 - 0.15, 0, 1) ** 0.8), col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_lt'], np.clip(up_, 0, 1) * 0.5), col)
    col = np.where(sel(TOOTH), mix(P['tooth'] * 0.78, P['tooth'], np.clip(grad * 1.5, 0, 1)), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(TENT), mix(P['plate'], P['band'], np.clip(grad, 0, 1)), col)
    col = np.where(sel(STAR), mix(P['star'], P['star_lt'], np.clip(1 - grad, 0, 1) * 0.6), col)
    col = np.where(sel(QUILL), mix(P['quill'], P['quill_lt'], np.clip(up_, 0, 1) * 0.4), col)
    col = np.where(sel(TUFT), mix(P['tuft'] * 0.8, P['tuft'], np.clip(up_ + 0.5, 0, 1)), col)
    shade = np.where(sel(HIDE) | sel(GUM) | sel(PLATE), ao, 0.6 + 0.4 * ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(160, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/felhound_texture.png'); it.image.name = 'felhound_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    if 'mask' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/felhound.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/felhound.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/felhound.glb')
