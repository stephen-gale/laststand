# The bear, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals wolf (KayKit has
# no quadruped rig, and no pack we hold has a bear): the wolf's armature and all twelve clips kept, its mesh set aside
# and a new body grown round the bones from soft blobs (metaballs, so the forms run smoothly into one another): the
# great hump over the shoulders, a deep chest and belly hanging low, thick pillar legs on broad paws, the head carried
# low and forward with a short broad muzzle, small round ears, fluffed cheeks and a stub of a tail. Dressed with what
# sells a WoW bear at phone distance: a snarling half-open mouth (red gums, long fangs), long pale claws, glossy black
# eyes, and shaggy fringes lying down the cheeks, the hump, the backs of the forelegs and the belly.
# Skinned with bone-heat weights, smooth-shaded, and painted on baked masks: brown with frosted tips over the hump,
# darker legs, a tan muzzle (variants: a black bear and a white bear on the same layout).
#
#   python scripts/blender/bear.py <Wolf.gltf> <out dir>
# writes <out>/bear.glb, bear.blend, bear_texture.png and bear-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(21)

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

# ---- 1. Posture: the head carried low and forward, under the hump (baked into the rest, so every clip keeps it) ----
POSE = {'Neck1': -30, 'Neck2': -16, 'Neck3': -6, 'Head': 42, 'Torso3': 3}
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
# The wolf's own mesh goes into a hidden collection (kept, not used).
gone = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(gone)
for c in wolf.users_collection: c.objects.unlink(wolf)
gone.objects.link(wolf); gone.hide_viewport = gone.hide_render = True

B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
H, HT = B['Head']  # the head bone, after the posture
HF = (HT - H).normalized()  # along the head (forward and a little down)

# ---- 2. The body: metaballs round the bones --------------------------------------------------------------------------
def family(name):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.045; mb.render_resolution = 0.045; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz  # (a lone blob's surface sits at about 0.58 of its radius)
    e.stiffness = 2.0
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5, squash=1.0):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, 1, 1, squash)
V = Vector
EARS = []
mb, mbo = family('BearBody')
# Trunk: rump (lower than the shoulders), a deep belly and chest, the hump over the shoulders, the neck.
blob(mb, V((0, 0.66, 1.34)), 0.5, 1.08, 1.0, 0.95)
blob(mb, V((0, 0.0, 1.32)), 0.56, 1.1, 1.2, 0.98)
blob(mb, V((0, -0.72, 1.38)), 0.6, 1.12, 0.95, 1.05)
blob(mb, V((0, -0.6, 2.0)), 0.46, 1.05, 1.2, 0.72)
blob(mb, V((0, -1.18, 1.52)), 0.46, 1.08, 0.9, 1.0)
blob(mb, H.lerp(B['Neck2'][0], 0.5) + V((0, 0, -0.05)), 0.4, 1.1, 1.0, 1.0)
# Forelegs: thick pillars flaring to broad paws.
for s in (1, -1):
    blob(mb, V((0.4 * s, -0.84, 1.1)), 0.35, 0.85, 1.05, 1.3)  # the shoulder's mass
    tube(mb, V((0.43 * s, -0.95, 0.9)), V((0.44 * s, -1.0, 0.3)), 0.26, 0.22, 6)
    blob(mb, V((0.45 * s, -1.1, 0.12)), 0.27, 1.1, 1.4, 0.5)
    # Haunches and hind legs.
    blob(mb, V((0.38 * s, 0.7, 1.08)), 0.41, 0.8, 1.15, 1.25)
    tube(mb, V((0.41 * s, 0.95, 0.75)), V((0.42 * s, 0.92, 0.28)), 0.24, 0.2, 5)
    blob(mb, V((0.42 * s, 0.82, 0.11)), 0.25, 1.05, 1.4, 0.5)
blob(mb, V((0, 1.08, 1.56)), 0.13)  # the stub of a tail
# Head: big and broad, fluffed cheeks, a strong muzzle; small round ears.
up = HF.cross(V((1, 0, 0))).normalized()
if up.z < 0: up = -up
def hp(f, x, u): return H + HF * f + V((x, 0, 0)) + up * u
def along(d): return V((0, 1, 0)).rotation_difference(d)  # (an ellipsoid's long axis, its local Y, laid along d)
HQ = along(-HF if HF.y > 0 else HF)
# The old world's bear head is a wedge, not a teddy's dome: a low flat skull running straight into a long muzzle, a
# heavy scowling brow ridge over small deep-set eyes, ears round and set back at the sides, snarl wrinkles over the nose.
blob(mb, hp(-0.08, 0, 0.0), 0.46, 1.12, 0.95, 0.76)
for s in (1, -1):
    blob(mb, hp(0.04, 0.27 * s, -0.1), 0.27, 1.0, 1.0, 1.0)  # cheeks
    blob(mb, hp(-0.2, 0.33 * s, 0.3), 0.13, 1.0, 0.5, 1.0)  # ears
    EARS.append(hp(-0.2, 0.33 * s, 0.3))
blob(mb, hp(0.5, 0, -0.03), 0.22, 1.15, 1.8, 0.76, rot=HQ)  # muzzle (upper)
blob(mb, hp(0.32, 0, 0.09), 0.19, 1.0, 1.45, 0.8, rot=HQ)  # the bridge
for f in (0.47, 0.55):  # snarl wrinkles across the bridge
    blob(mb, hp(f, 0, 0.1), 0.05, 2.6, 0.6, 0.7, rot=HQ)
jb, jbo = family('BearJaw')
JAW_OPEN = math.radians(30)
hinge = hp(0.0, 0, -0.14)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.46 - up * 0.02, 0.2, 1.1, 1.9, 0.68, rot=along(jd))
mi, mio = family('BearMouth')
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF
blob(mi, hinge + md * 0.4 - up * 0.02, 0.17, 0.7, 1.75, 0.6, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'bear_body'); jaw = to_mesh(jbo, 'bear_jaw'); mouth = to_mesh(mio, 'bear_mouth')
for o in (mbo, jbo, mio): bpy.data.objects.remove(o)
# The brow: its own chain of blobs laid on the face (so the skull's blobs can't smooth it away), a thick ledge over
# each eye, low over the nose and rising outwards: the old world's scowl.
_bm = bmesh.new(); _bm.from_mesh(body.data); _bvh = BVHTree.FromBMesh(_bm)
bw, bwo = family('BearBrow')
Hc = hp(-0.05, 0, 0.0)
for s in (1, -1):
    for k in range(6):
        t = k / 5
        P = hp(0.31 - 0.11 * t, (0.04 + 0.27 * t) * s, 0.13 + 0.07 * t)
        d = (P - Hc).normalized()
        hit, n, _, _ = _bvh.ray_cast(P + d * 1.0, -d)
        if hit is None: continue
        blob(bw, hit - n * 0.015 + HF * 0.02, 0.05 + 0.035 * math.sin(math.pi * min(1, t * 1.1)), 1.0, 1.0, 0.7)  # (thickest over the eye)
bpy.context.view_layer.update()
brow = to_mesh(bwo, 'bear_brow'); bpy.data.objects.remove(bwo)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 4
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.035, 0.09)
tidy(jaw, 0.025, 0.15)
tidy(mouth, 0.03, 0.15)
tidy(brow, 0.02, 0.2)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth))


# ---- 3. Skin: bone-heat weights on the body (the IK targets and pole targets kept out); jaw and mouth ride the head ----
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig
for o in (jaw, mouth, brow): rigid(o, 'Head')
# Keep each vertex to its four strongest bones, normalised (as glTF wants).
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
print('GROUPS', sorted(gname.values()))

# ---- 4. The parts: claws, fangs, nose, eyes, and shaggy fringes lying down the fur -----------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
jbm = bmesh.new(); jbm.from_mesh(jaw.data); jbvh = BVHTree.FromBMesh(jbm)
def face_weights(fi, hit):
    f = bm0.faces[fi]; acc = {}
    for v in f.verts:
        d = max(1e-4, (v.co - hit).length)
        for g in me.vertices[v.index].groups: acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return [(gname[g], w / tot) for g, w in best]
def cast(o, d, tree=None):
    hit, n, fi, _ = (tree or bvh).ray_cast(o, d.normalized())
    return (hit, n, fi) if hit is not None else None

# Part ids painted in the mask: 0 fur, 1 claw, 2 tooth, 3 nose, 4 gums/mouth, 5 eye
FUR, CLAW, TOOTH, NOSE, GUM, EYE = range(6)
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def spike(self, base, direction, length, width, thick, side, pid, weights, bend=Vector((0, 0, -1)), bendk=0.0, g0=0.0, g1=1.0, sides=6):
        """A tapering horn of `sides` sides from base along direction, bending towards bend; g runs root to tip."""
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized()
        n = direction.cross(side).normalized()
        rings = [(0.0, 1.0), (0.35, 0.85), (0.7, 0.5)]
        idx = []
        for t, w in rings:
            dd = (direction + bend * bendk * t * t).normalized(); p = base + dd * (length * t)
            ring = []
            for a in range(sides):
                ang = a * 2 * math.pi / sides
                ring.append(len(self.verts)); self.verts.append(p + side * math.cos(ang) * width * w + n * math.sin(ang) * thick * w)
                self.wts.append(weights); self.pid.append(pid); self.g.append(g0 + (g1 - g0) * t)
            idx.append(ring)
        tip = len(self.verts); self.verts.append(base + (direction + bend * bendk).normalized() * length)
        self.wts.append(weights); self.pid.append(pid); self.g.append(g1)
        for a, b in zip(idx, idx[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        for i in range(sides): self.faces.append((idx[-1][i], idx[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(idx[0])))
    def ball(self, c, r, pid, weights, sq=(1, 1, 1), seg=10, ring=7):
        st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self.verts.append(c + Vector((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])))
                self.wts.append(weights); self.pid.append(pid); self.g.append(0.5)
        top = len(self.verts); self.verts.append(c + Vector((0, 0, r * sq[2]))); bot = top + 1; self.verts.append(c - Vector((0, 0, r * sq[2])))
        for _ in range(2): self.wts.append(weights); self.pid.append(pid); self.g.append(0.5)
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
        for p in m.polygons: p.use_smooth = True
        return o

HEADW = [('Head', 1.0)]
bits = Part('bear_bits'); fur = Part('bear_fur')
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
# Claws: five long pale hooks at the front of each paw (longer on the forepaws).
for (y, s, L) in ((-1.1, 1, 0.24), (-1.1, -1, 0.24), (0.82, 1, 0.17), (0.82, -1, 0.17)):
    cx = (0.45 if y < 0 else 0.42) * s
    for k in range(5):
        x = cx + (k - 2) * 0.085
        h = cast(Vector((x, y - 1.5, 0.1 - abs(k - 2) * 0.008)), Y)
        if not h: continue
        hit, n, fi = h
        bits.spike(hit + Vector((0, 0.03, 0)), Vector((0, -1, -0.35)), L * (1 - abs(k - 2) * 0.1), 0.034, 0.03, X, CLAW, face_weights(fi, hit), bendk=0.9, sides=5)
# The nose: a broad black pad at the muzzle's tip.
tip = cast(hp(1.5, 0, 0.02), -HF)
if tip:
    bits.ball(tip[0] + HF * 0.0 + up * 0.02, 0.1, NOSE, HEADW, sq=(1.25, 0.9, 0.85))
# Eyes: small and glossy black under a heavy brow (Steve: no glow), each with a pinpoint of light.
for s in (1, -1):
    h = cast(hp(0.27, 0.165 * s, 0.075) + (HF * 0.8 + X * s * 0.6), -(HF * 0.8 + X * s * 0.6))
    if h:
        c = h[0] - h[1] * 0.015
        bits.ball(c, 0.05, EYE, HEADW, sq=(1.15, 1.0, 0.68), seg=10, ring=6)
        bits.ball(c + (h[1] * 0.75 + up * 0.45 + HF * 0.25).normalized() * 0.04, 0.012, TOOTH, HEADW, seg=6, ring=4)  # the catchlight
# Fangs: a long canine at each corner of the upper lip and of the jaw, and a row of short teeth behind.
for s in (1, -1):
    for k, (f, L) in enumerate(((0.66, 0.16), (0.56, 0.08), (0.48, 0.07), (0.4, 0.065))):
        h = cast(hp(f, 0.12 * s, -0.5), up)
        if h: bits.spike(h[0] + up * 0.03, -up + HF * 0.12, L, 0.03, 0.03, HF, TOOTH, HEADW, sides=5)
        jdn = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ -up)
        h2 = cast(hinge + jd * (f + 0.02) + X * 0.11 * s - jdn * -0.6, jdn, jbvh)
        if h2: bits.spike(h2[0] - jdn * 0.03, -jdn + jd * 0.1, L * (0.85 if k == 0 else 0.9), 0.028, 0.028, jd, TOOTH, HEADW, sides=5)
# Shaggy fur, shingled: broad flat tabs lying almost flat along the coat, overlapping in staggered rows so only their
# ragged lower edges show (standing tufts read as quills from the game's high camera):
# the backs of the forelegs and the belly's fringe (a ruff at the cheeks read as flaps, so the cheeks are fluffed in the head's own shape).
def tangent(v, n): return (v - n * v.dot(n)).normalized()
def shingle(o, d_in, flow, length, width, lift=0.12):
    h = cast(o, d_in)
    if not h: return
    hit, n, fi = h
    length *= R.uniform(0.85, 1.15)
    d = tangent(flow, n) + n * lift
    fur.spike(hit - n * 0.025, d, length, width, 0.022, n.cross(d), FUR, face_weights(fi, hit), bend=-n, bendk=0.1, sides=4)
def ring_at(y, zc, th, r=3.0):
    """A ray from outside the body at slice y, th degrees round from the top (+ to the left), aimed at the axis."""
    d = Vector((math.sin(math.radians(th)), 0, math.cos(math.radians(th))))
    return Vector((0, y, zc)) + d * r, -d
for s in (1, -1):
    for k in range(3):  # the backs of the forelegs
        shingle(Vector((0.43 * s + R.uniform(-0.04, 0.04), 0.2, 0.82 - k * 0.15)), -Y, -Z + Y * 0.35, 0.2, 0.1, lift=0.12)
    for k in range(7):  # the belly's fringe
        shingle(Vector((s * (0.12 + 0.28 * (k % 2)), -0.62 + k * 0.2, 0.0)), Z, -Z * 0.7 + Y * 0.6, 0.2, 0.12, lift=0.2)
bo = bits.build(); fo = fur.build()
for o in (bo, fo):
    for p in o.data.polygons: p.use_smooth = True
print('PARTS tris', tris(bo), tris(fo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bear_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# Per corner: R = part, G = leg (dark stockings), B = muzzle (tan) or, on claws and tufts, root-to-tip.
LEGB = ('Front', 'Back', 'FF', 'FFB')
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def mask_layer(o):
    m = o.data
    return m.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
NPART = 7.0
at = mask_layer(body)
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]; co = v.co; b = dom(body, v)
        leg = 0.0
        if b.startswith(LEGB) and 'Shoulder' not in b: leg = max(0.0, min(1.0, (1.05 - co.z) / 0.55))
        f = (co - H).dot(HF); mz = max(0.0, min(1.0, (f - 0.45) / 0.12)) if b in ('Head', 'Neck3') else 0.0  # (the snout only)
        for e in EARS:  # the ears' tan insides
            if (co - e).length < 0.15 and v.normal.dot(HF) > 0.25: mz = 0.8
        at.data[li].color = (FUR / NPART, leg, mz, 1)
at = mask_layer(jaw)
jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ up
for p in jaw.data.polygons:
    inside = p.normal.dot(jup) > 0.35
    for li in p.loop_indices: at.data[li].color = ((GUM if inside else FUR) / NPART, 0, 1, 1)
at = mask_layer(brow)
for p in brow.data.polygons:
    for li in p.loop_indices: at.data[li].color = (FUR / NPART, 0, 0, 1)
at = mask_layer(mouth)
for p in mouth.data.polygons:
    for li in p.loop_indices: at.data[li].color = (GUM / NPART, 0, 0, 1)
for o in (bo, fo):
    at = mask_layer(o); pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            pv = pa[vi].value  # (B: root to tip on the claws; the fur's tufts take the coat's own colour)
            at.data[li].color = (pv / NPART, 0, ga[vi].value if round(pv) == CLAW else 0.0, 1)
parts = [body, jaw, mouth, brow, bo, fo]
mat = bpy.data.materials.new('bear'); mat.use_nodes = True
glow = bpy.data.materials.new('bear_glow'); glow.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
for o in parts:
    for p in o.data.polygons: p.use_smooth = True
# UVs: one smart projection over every part (one atlas).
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
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # Fur strokes: noise drawn out along the body (R) and down the legs (G); B = which way the surface faces (up).
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, (16, 2.2, 16)), (1, (16, 16, 2.6))):
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; L(tc.outputs['Object'], mp.inputs['Vector'])
            nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.65
            L(mp.outputs['Vector'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail'):
    graph(mat, which); graph(glow, which)
    bpy.ops.object.bake(type='EMIT')
for m in (mat, glow):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
# The plagued bear's marks: world position and normal baked too (plaguekit.py), the sores and gashes laid on in numpy.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plaguekit as PK
POS = PK.bake_vec(bpy, (mat, glow), bake_img('pos'), 'Position')
NRM = PK.bake_vec(bpy, (mat, glow), bake_img('nrm'), 'Normal')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, AO = px('mask'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); leg = M[..., 1:2]; mz = M[..., 2:3]
streak = np.where(leg > 0.3, D[..., 1:2], D[..., 0:1]); top = D[..., 2:3]
ao = (0.45 + 0.55 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # The snowfields' grizzly: warm brown, frosted paler over the hump and back, dark stockings, a tan muzzle.
    'bear': dict(fur=rgb(120, 76, 44), dark=rgb(58, 36, 22), frost=rgb(196, 150, 100), leg=rgb(46, 30, 20), muzzle=rgb(196, 156, 108)),
    # Variant a, a black bear: blue-black, greyed over the shoulders, a tan muzzle.
    'bear-variant-a': dict(fur=rgb(44, 44, 56), dark=rgb(20, 20, 28), frost=rgb(104, 106, 124), leg=rgb(18, 18, 24), muzzle=rgb(176, 136, 94)),
    # Variant b, a white bear (the frozen north's): cream, cool shadows, a pale grey muzzle.
    'bear-variant-b': dict(fur=rgb(222, 218, 206), dark=rgb(150, 150, 156), frost=rgb(250, 250, 246), leg=rgb(176, 172, 166), muzzle=rgb(200, 196, 188)),
    # The plagued bear (the Plaguelands' Diseased Grizzlies, Felwood's Angerclaws): a washed-out mauve-grey coat, pale lilac
    # tips, a dark grey muzzle, round sores (dark-red rims, yellow-green pus) and raw red gashes down the flanks with
    # the ribs showing through (the marks: plaguekit.py).
    'bear-plagued': dict(fur=rgb(100, 86, 100), dark=rgb(52, 40, 56), frost=rgb(170, 156, 166), leg=rgb(130, 106, 116), muzzle=rgb(70, 62, 72),
                         plague=dict(rim=rgb(60, 26, 36), raw=rgb(112, 38, 48), pus=rgb(214, 196, 110), pit=rgb(120, 70, 44), wound=rgb(150, 34, 46), bone=rgb(220, 186, 176))),
}
COMMON = dict(claw=rgb(236, 226, 196), claw_d=rgb(70, 54, 42), tooth=rgb(246, 238, 212), gum=rgb(150, 30, 42), nose=rgb(30, 24, 24), eye=rgb(14, 11, 11))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.2, -1, 1)
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    fur = mix(P['fur'], P['dark'], np.clip(-up_, 0, 1) * 0.55)  # the belly and undersides in shadow colour
    fur = mix(fur, P['frost'], np.clip(up_ - 0.25, 0, 1) * np.clip(0.35 + st, 0, 1) * 0.9)  # frosted tips on top
    fur = mix(fur, P['leg'], np.clip((leg - 0.05) * 1.3 + st * 0.3, 0, 1))  # (a ragged edge to the stockings)
    fur = mix(fur, P['muzzle'], np.clip(mz * 1.2, 0, 1))
    fur = fur * (1 + st * 0.24)  # the brushwork: strands drawn along the coat
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR), fur, col)
    col = np.where(sel(CLAW), mix(P['claw_d'], P['claw'], np.clip(mz * 1.5, 0, 1) ** 0.8), col)
    col = np.where(sel(TOOTH), P['tooth'] * np.ones_like(col), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), P['nose'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    return np.clip(col * ao, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
# Where the marks go: sores over the coat (none on the face), four gashes down each flank behind the shoulder.
furpx = (pid == FUR) & (POS[..., 2] > -1.9)  # (the atlas's gaps read as pid 0 too: the position bake leaves them at -2)
FA = Vector((HF.x, HF.y, 0)).normalized(); FA = np.array(FA, np.float32)
fz = POS[furpx]; fp = fz @ FA; zlo, zhi = np.percentile(fz[:, 2], (1, 99)); fa, fb = np.percentile(fp, (1, 99)); BL_ = fb - fa
H_ = np.array(H, np.float32)
MARKS = PK.sores(POS, furpx, 14, 0.05 * BL_, 0.085 * BL_, seed=11, keep_out=lambda p: np.linalg.norm(p - H_) < 0.3 * BL_)
f0 = fa + 0.40 * BL_; f1 = fa + 0.58 * BL_
zm = 0.45 * (zlo + 0.6 * (zhi - zlo))  # (the gashes lean back: f is measured along them at mid-flank)
GASH, BAR = PK.gashes(POS, NRM, furpx, FA, f0 + zm, f1 + zm, zlo + 0.5 * (zhi - zlo), zlo + 0.82 * (zhi - zlo), 3, 0.022 * BL_)
print('PLAGUE bear length', BL_, 'height', zlo, zhi, 'f', fa, fb)
for k, P in PALETTES.items():
    col = paint(P)
    if 'plague' in P: col = PK.overlay(col, ao, MARKS, GASH, BAR, P['plague'])
    save(col, f'{OUT}/{k}_texture.png')

# ---- The game's material: the atlas (matte; the glow material is left unused since the eyes went black) ----
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.9; bsdf.inputs['Specular IOR Level'].default_value = 0.15
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/bear_texture.png'); it.image.name = 'bear_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn = glow.node_tree; gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (1.0, 0.62, 0.05, 1)
gb.inputs['Emission Color'].default_value = (1.0, 0.62, 0.05, 1); gb.inputs['Emission Strength'].default_value = 0.7
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bear.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/bear.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/bear.glb')
