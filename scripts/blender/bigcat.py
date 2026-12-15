# The big cat (the jungle's tigers, and the panthers on the same body), built in the broad Vanilla WoW style on the rig
# of Quaternius's Ultimate Animated Animals wolf (KayKit has no quadruped rig, and no pack we hold has a cat): the
# wolf's armature and all twelve clips kept, its mesh set aside and a new body grown round the bones from soft blobs
# (metaballs, so the forms run smoothly into one another), as bear.py does: a long lean prowler with the head carried
# low, level with the shoulders, the shoulder blades standing up over a deep chest, a tucked waist, strong haunches,
# heavy forelegs on oversized paws with long hooked claws, and a long tail hanging low and curling up at its end. The
# head is a cat's: a broad round skull, a heavy brow lowered over green eyes, white cheek ruffs flaring out to points,
# a short broad muzzle with a pink nose, small rounded ears, the jaw a little open and two long sabre fangs hanging
# from the upper lip well below the chin.
# Skinned with bone-heat weights, smooth-shaded, and painted in numpy from baked rest-pose positions and normals, so
# the coat's stripes are drawn by formula and run on unbroken over the head, legs and tail (the head is painted with
# the body's own coat, never a separate colour): the tiger orange with black stripes and a white belly, chest, inner
# legs, paws and face; the panther (for the panther thread) navy blue-black; variants a white tiger and a pale
# Durotar-coloured one.
#
#   python scripts/blender/bigcat.py <Wolf.gltf> <out dir>
# writes <out>/bigcat.glb (painted as the tiger), bigcat.blend and <palette>_texture.png for every palette.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], os.path.abspath(args[1])  # (absolute: the atlas is loaded relative to the saved .blend otherwise)
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)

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

# ---- 1. Posture: the head carried low (level with the shoulders), the tail hanging and curling up at its end --------
# (baked into the rest, so every clip keeps it)
POSE = {'Neck1': -32, 'Neck2': -16, 'Neck3': -6, 'Head': 46,
        'Tail1': -38, 'Tail2': -16, 'Tail3': -4, 'Tail4': 6, 'Tail5': 12, 'Tail6': 18, 'Tail7': 22, 'Tail8': 22}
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
for n in ('Neck1', 'Neck3', 'Head', 'Tail1', 'Tail4', 'Tail8'): print('BONE', n, tuple(round(x, 2) for x in B[n][0]), tuple(round(x, 2) for x in B[n][1]))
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
def tube(mb, a, b, ra, rb, n=5, sx=1.0, sz=1.0):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, sx, 1, sz)
def along(d): return Vector((0, 1, 0)).rotation_difference(d)  # (an ellipsoid's long axis, its local Y, laid along d)
V = Vector
mb, mbo = family('CatBody')
# Trunk: a deep chest under high shoulder blades, a tucked waist, the rump and haunches.
blob(mb, V((0, -0.86, 1.36)), 0.47, 1.0, 1.1, 1.18)  # chest
blob(mb, V((0, -0.92, 0.98)), 0.32, 1.05, 1.05, 0.9)  # the brisket, low between the forelegs
for s in (1, -1):
    blob(mb, V((0.2 * s, -0.8, 1.86)), 0.22, 0.8, 1.6, 0.85, rot=Quaternion((1, 0, 0), math.radians(-20)))  # shoulder blades
blob(mb, V((0, -0.3, 1.5)), 0.4, 1.0, 1.25, 0.95)  # the waist
blob(mb, V((0, 0.36, 1.55)), 0.43, 1.0, 1.1, 1.0)  # loins and rump
blob(mb, V((0, 0.7, 1.58)), 0.33, 1.0, 1.0, 0.95)
# Neck: thick, running down and forward from the shoulders to the head.
N1 = B['Neck1'][0]; N3 = B['Neck3'][0]
tube(mb, N1 + V((0, 0.05, -0.02)), N3.lerp(H, 0.6), 0.36, 0.3, 5)
# Forelegs: heavy, the forearm thick to the wrist, and oversized paws.
for s in (1, -1):
    blob(mb, V((0.3 * s, -0.9, 1.36)), 0.27, 0.8, 1.15, 1.25)  # the shoulder's mass
    tube(mb, V((0.33 * s, -0.86, 1.15)), V((0.33 * s, -0.9, 0.75)), 0.23, 0.18, 5)
    tube(mb, V((0.34 * s, -0.92, 0.72)), V((0.35 * s, -1.0, 0.24)), 0.18, 0.15, 5)
    blob(mb, V((0.36 * s, -1.12, 0.11)), 0.24, 1.05, 1.3, 0.55)  # forepaw
    # Haunches and hind legs: a big thigh to the hock, a lean shank to the paw.
    blob(mb, V((0.28 * s, 0.6, 1.28)), 0.36, 0.82, 1.2, 1.28)
    tube(mb, V((0.32 * s, 0.85, 1.02)), V((0.34 * s, 1.15, 0.78)), 0.22, 0.15, 4)
    tube(mb, V((0.34 * s, 1.13, 0.72)), V((0.34 * s, 0.94, 0.2)), 0.14, 0.13, 5)
    blob(mb, V((0.35 * s, 0.84, 0.1)), 0.2, 1.0, 1.3, 0.55)  # hind paw
# Tail: long, hanging low and curling up at the end.
tb = ['Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7', 'Tail8']
pts = [B[n][0] for n in tb] + [B['Tail8'][1]]
for k, (a, b) in enumerate(zip(pts, pts[1:])):
    ra = 0.1 - 0.045 * k / len(tb); rb = 0.1 - 0.045 * (k + 1) / len(tb)
    tube(mb, a, b, ra, rb, 5)
blob(mb, pts[-1], 0.07)
# Head: a broad round skull, a heavy brow, flared cheek ruffs, a short broad muzzle; small rounded ears.
up = HF.cross(V((1, 0, 0))).normalized()
if up.z < 0: up = -up
HK = 1.15  # the head's scale
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HK
HQ = along(HF)
# (Steve: the first head read as a kitty: a round dome, a short snout and big upright ears. Now a long flat wedge as
# the old world's tigers: the skull low and flat, the bridge running straight on to the nose, small ears set back
# on the sides, the jaw nearly shut under the fangs.)
# (CAT=lion, for scripts/blender/lion.py: the lions' head, as the old world's lions and mountain lions: the crown
# domed up behind the brow, and small rounded ears standing on its back corners, facing forward.)
LIONHEAD = os.environ.get('CAT') == 'lion'
if LIONHEAD:
    blob(mb, hp(0.04, 0, 0.02), 0.28 * HK, 1.0, 1.2, 0.86, rot=HQ)  # skull
    blob(mb, hp(-0.02, 0, 0.11), 0.19 * HK, 0.88, 1.05, 0.8, rot=HQ)  # the crown, domed up behind the brow
else:
    blob(mb, hp(0.06, 0, -0.01), 0.28 * HK, 1.12, 1.25, 0.78, rot=HQ)  # skull, low and flat
blob(mb, hp(0.28, 0, 0.09), 0.16 * HK, 1.6, 1.0, 0.55, rot=HQ)  # brow, low over the eyes
for s in (1, -1):
    blob(mb, hp(0.1, 0.22 * s, -0.11), 0.16 * HK, 1.35, 1.0, 1.0, rot=HQ)  # cheek ruffs
    blob(mb, hp(0.0, 0.32 * s, -0.19), 0.085 * HK, 1.5, 0.75, 0.7, rot=HQ @ Quaternion((0, 1, 0), math.radians(-25 * s)))  # their points
    blob(mb, hp(0.46, 0.098 * s, -0.1), 0.12 * HK, 1.05, 1.3, 0.92, rot=HQ)  # whisker pads, long
    blob(mb, hp(0.29, 0.108 * s, 0.115), 0.08 * HK, 1.5, 0.9, 0.5, rot=HQ @ Quaternion((0, 1, 0), math.radians(28 * s)))  # a scowling brow over each eye
    if LIONHEAD:  # ears: small and rounded, upright on the crown's back corners, facing forward
        blob(mb, hp(-0.1, 0.22 * s, 0.29), 0.085 * HK, 0.95, 0.4, 1.35, rot=HQ @ Quaternion((0, 1, 0), math.radians(-24 * s)) @ Quaternion((1, 0, 0), math.radians(-12)), stiff=3.0)
    else:
        blob(mb, hp(-0.07, 0.22 * s, 0.24), 0.085 * HK, 0.8, 0.45, 1.3, rot=HQ @ Quaternion((0, 1, 0), math.radians(-42 * s)) @ Quaternion((1, 0, 0), math.radians(-25)))  # ears: small, pointed, laid back
blob(mb, hp(0.4, 0, -0.015), 0.11 * HK, 0.85, 2.2, 0.62, rot=HQ)  # the bridge, narrow and flat, straight on to the nose
blob(mb, hp(0.58, 0, -0.04), 0.08 * HK, 1.45, 0.9, 0.8, rot=HQ)  # nose tip
jb, jbo = family('CatJaw', 0.03)
JAW_OPEN = math.radians(7)
hinge = hp(0.08, 0, -0.18)
jd = Matrix.Rotation(-JAW_OPEN, 3, 'X') @ HF  # (rotated down)
if jd.z > HF.z: jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.27 * HK, 0.095 * HK, 1.2, 2.2, 0.55, rot=along(jd))
blob(jb, hinge + (jd * 0.43 - up * 0.02) * HK, 0.065 * HK, 1.0, 1.0, 0.75, rot=along(jd))  # the chin
mi, mio = family('CatMouth', 0.03)
md = (HF + jd).normalized()
blob(mi, hinge + md * 0.3 * HK, 0.08 * HK, 1.0, 2.0, 0.55, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'bigcat_body'); jaw = to_mesh(jbo, 'bigcat_jaw'); mouth = to_mesh(mio, 'bigcat_mouth')
for o in (mbo, jbo, mio): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.025, 0.07)
tidy(jaw, 0.02, 0.2)
tidy(mouth, 0.025, 0.2)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth))
if STAGE == 'blobs':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bigcat_stage.blend'); sys.exit(0)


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
for o in (jaw, mouth): rigid(o, 'Head')
# Keep each vertex to its four strongest bones, normalised (as glTF wants).
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
print('GROUPS', sorted(gname.values()))

# ---- 4. The parts: claws, sabre fangs, the nose and the eyes ---------------------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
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

# Part ids painted in the mask: 0 fur, 1 claw, 2 fang, 3 nose, 4 mouth, 5 eye, 6 the jaw's fur
FUR, CLAW, TOOTH, NOSE, GUM, EYE, JAWFUR = range(7)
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
bits = Part('bigcat_bits')
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
# Claws: four long hooks curling out of the front of each oversized paw (longest on the forepaws), as WoW's cats show.
for (y, s, L) in ((-1.12, 1, 0.26), (-1.12, -1, 0.26), (0.84, 1, 0.18), (0.84, -1, 0.18)):
    cx = 0.36 * s if y < 0 else 0.35 * s
    for k in range(4):
        x = cx + (k - 1.5) * 0.085
        h = cast(Vector((x, y - 1.5, 0.08)), Y)
        if not h: continue
        hit, n, fi = h
        bits.spike(hit + Vector((0, 0.04, 0.0)), Vector((0, -1, -0.55)), L * (1 - abs(k - 1.5) * 0.12), 0.042, 0.036, X, CLAW, face_weights(fi, hit), bendk=1.1, sides=5)
# The nose: a broad pad on the muzzle's tip.
tip = cast(hp(1.2, 0, -0.03), -HF)
if tip:
    st = len(bits.verts); nc = tip[0] - HF * 0.025 + up * 0.02; NOSEC = nc
    bits.ball(nc, 0.058 * HK, NOSE, HEADW, sq=(1.45, 0.55, 0.6))
    for vi in range(st, len(bits.verts)): bits.g[vi] = max(0.0, (bits.verts[vi] - nc).normalized().dot((HF + up * 0.6).normalized()))
# Eyes: almond-shaped and green under the heavy brow (painted with a dark pupil facing out).
EYES = []
for s in (1, -1):
    d = (HF * 0.85 + X * s * 0.55).normalized()
    h = cast(hp(0.27, 0.112 * s, 0.06) + d, -d)
    if h:
        c = h[0] - h[1] * 0.018
        st = len(bits.verts)
        bits.ball(c, 0.046 * HK, EYE, HEADW, sq=(1.3, 0.9, 0.36), seg=12, ring=7)
        tilt = Quaternion(HF, math.radians(22 * s))  # slanted, the inner corner low: a scowl
        for vi in range(st, len(bits.verts)): bits.verts[vi] = c + tilt @ (bits.verts[vi] - c)
        for vi in range(st, len(bits.verts)): bits.g[vi] = max(0.0, (bits.verts[vi] - c).normalized().dot(h[1]))
        EYES.append(c)
# Sabre fangs: long and pale, hanging from the corners of the upper lip well below the chin, curving a little back.
for s in (1, -1):
    h = cast(hp(0.44, 0.115 * s, -0.5), up)
    if h:
        st = len(bits.verts)
        bits.spike(h[0] + up * 0.03, -up + HF * 0.25, 0.44 * HK, 0.04, 0.034, HF, TOOTH, HEADW, bend=-HF, bendk=0.35, sides=6)
        for vi in range(st, len(bits.verts)): bits.g[vi] = (bits.verts[vi] - h[0]).length / (0.4 * HK)
bo = bits.build()
for p in bo.data.polygons: p.use_smooth = True
print('PARTS tris', tris(bo))
if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bigcat_stage.blend'); sys.exit(0)

# ---- 5. Paint: masks, rest positions and normals baked in Cycles, the coat drawn on them in numpy -----------------
# Per corner, 'mask': R = part, G = how much leg, B = how much head; 'mask2': R = how much tail, G = how much ear,
# B = root to tip (claws, fangs) or towards the pupil (eyes). Region amounts come from the bone weights, so they blend
# smoothly and the coat's formulas run on without seams.
LEGB = ('FrontUpperLeg', 'FrontLowerLeg', 'BackUpperLeg', 'BackLowerLeg', 'FF', 'FFB')
def region_amounts(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}; leg = head = tail = ear = 0.0
    for g in v.groups:
        n = gn[g.group].split('.')[0]
        if n in LEGB: leg += g.weight
        elif n == 'Head': head += g.weight
        elif n == 'Neck3': head += 0.4 * g.weight
        elif n.startswith('Ear'): head += g.weight; ear += g.weight
        elif n.startswith('Tail'): tail += g.weight
    return min(1, leg), min(1, head), min(1, tail), min(1, ear)
NPART = 8.0
def layers(o):
    return (o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER'), o.data.color_attributes.new('mask2', 'FLOAT_COLOR', 'CORNER'))
a1, a2 = layers(body)
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]
        leg, head, tail, ear = region_amounts(body, v)
        a1.data[li].color = (FUR / NPART, leg, head, 1); a2.data[li].color = (tail, ear, 0, 1)
a1, a2 = layers(jaw)
for p in jaw.data.polygons:
    inside = p.normal.dot(up) > 0.3
    for li in p.loop_indices:
        a1.data[li].color = ((GUM if inside else JAWFUR) / NPART, 0, 1, 1); a2.data[li].color = (0, 0, 0, 1)
a1, a2 = layers(mouth)
for p in mouth.data.polygons:
    for li in p.loop_indices: a1.data[li].color = (GUM / NPART, 0, 1, 1); a2.data[li].color = (0, 0, 0, 1)
a1, a2 = layers(bo); pa = bo.data.attributes['pid'].data; ga = bo.data.attributes['grad'].data
for p in bo.data.polygons:
    pid0 = round(pa[bo.data.loops[p.loop_indices[0]].vertex_index].value)  # (one part per face)
    for li in p.loop_indices:
        vi = bo.data.loops[li].vertex_index
        a1.data[li].color = (pid0 / NPART, 0, 1, 1); a2.data[li].color = (0, 0, ga[vi].value, 1)
parts = [body, jaw, mouth, bo]
mat = bpy.data.materials.new('bigcat'); mat.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = True
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 1
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
ENC = 6.0  # positions baked as p / ENC + 0.5
imgs = {k: bake_img(k) for k in ('mask', 'mask2', 'pos', 'nrm', 'ao')}
def graph(which):
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which in ('mask', 'mask2'):
        a = N('ShaderNodeAttribute'); a.attribute_name = which; L(a.outputs['Color'], em.inputs[0])
    elif which in ('pos', 'nrm'):  # (encoded into 0..1: the bake clamps negative values)
        g = N('ShaderNodeNewGeometry'); ma = N('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
        ma.inputs[1].default_value = (0.5, 0.5, 0.5) if which == 'nrm' else (1 / ENC, 1 / ENC, 1 / ENC)
        ma.inputs[2].default_value = (0.5, 0.5, 0.5)
        L(g.outputs['Position' if which == 'pos' else 'Normal'], ma.inputs[0]); L(ma.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'mask2', 'pos', 'nrm'):
    graph(which); bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, M2, AO = px('mask'), px('mask2'), px('ao')[..., 0]
P = (px('pos')[..., :3] - 0.5) * ENC; NR = (px('nrm')[..., :3] - 0.5) * 2
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int)
leg, head, tail, ear, grad = M[..., 1], M[..., 2], M2[..., 0], M2[..., 1], M2[..., 2]
x, y, z = P[..., 0], P[..., 1], P[..., 2]
nx, ny, nz = NR[..., 0], NR[..., 1], NR[..., 2]
def sstep(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# Head-local coordinates: f along the head, hx across, hu up.
dH = P - np.array(H, np.float32)
f = (dH @ np.array(HF, np.float32)) / HK; hx = x / HK; hu = (dH @ np.array(up, np.float32)) / HK
nf = NR @ np.array(HF, np.float32)
# The ears, found by where they stand (the ear bones' weights spread over the crown).
EARC = [np.array(hp(-0.1, 0.24 * s, 0.34) if LIONHEAD else hp(-0.07, 0.22 * s, 0.26), np.float32) for s in (1, -1)]
ear = head * np.maximum(*[1 - sstep(0.1 * HK, 0.15 * HK, np.sqrt(((P - c) ** 2).sum(-1))) for c in EARC]) * sstep(0.14, 0.2, hu)
def hashk(k): return np.modf(np.sin(k * 12.9898) * 43758.5453)[0] % 1.0
def bands(phase, width, soft=0.05):
    """1 inside a stripe: bands one unit apart, `width` wide (0..1), with soft edges."""
    k = np.floor(phase); fr = phase - k; w = width * (0.65 + 0.55 * np.abs(hashk(k)))
    d = np.abs(fr - 0.5)
    return 1 - sstep(w / 2 - soft, w / 2 + soft, d)
wob = 0.18 * np.sin(z * 7.0 + x * 3.0) + 0.1 * np.sin(z * 17.0 + y * 5.0)
# Trunk stripes: wedges from the spine down the flanks, narrowing to points before the belly.
theta = np.arctan2(np.abs(x), z - 1.45)  # 0 on the spine, pi under the belly
trunk = bands(y * 5.6 + wob, np.clip(0.5 * (1 - theta / 2.1), 0, 1))
trunk = np.maximum(trunk, bands(y * 5.6 + wob + 0.5, np.clip(0.4 * (1 - theta / 1.2), 0, 1)) * (hashk(np.floor(y * 5.6 + wob + 0.5) + 3.0) > 0.35))  # forks off the spine
trunk *= sstep(-1.25, -1.05, -y + 0)  # (none on the chest's front)
# Legs: a few bands round the upper outside of each leg.
outer = np.clip(nx * np.sign(x) * 1.5, 0, 1)
legs = bands(z * 5.0 + 0.25 * np.sin(y * 9), 0.32) * outer * sstep(0.45, 0.65, z)
# Tail: rings all round, the tip black.
tl = bands(y * 5.2 + 0.1 * np.sin(z * 9), 0.48) + sstep(2.2, 2.3, y)
# Head: thin stripes up the forehead, arcs back across the cheeks, a dark line back from each eye.
fore = bands(hx * 17 + 0.5 + 0.25 * np.sin(f * 14), 0.36) * sstep(0.05, 0.12, hu) * sstep(0.36, 0.26, f) * sstep(0.17, 0.13, np.abs(hx))  # thin stripes over the brow and crown
fore = np.maximum(fore, bands(f * 11 + 0.2, 0.42) * sstep(0.15, 0.2, np.abs(hx)) * sstep(0.02, 0.08, hu) * sstep(0.2, 0.08, f))  # and round the sides of the head
cheek = bands((hu * 1.0 - f * 0.4) * 13.0 + 0.2, 0.42) * sstep(0.13, 0.19, np.abs(hx)) * sstep(0.3, 0.16, f) * sstep(0.06, -0.02, hu)  # across the cheeks and ruffs
lip = (1 - sstep(0.012, 0.024, np.abs(hu + 0.145 - (f - 0.3) * 0.12))) * sstep(0.2, 0.3, f) * sstep(0.18, 0.12, np.abs(hx))  # the dark line of the lips
eyel = np.zeros_like(x)
eyelion = np.zeros_like(x)  # (the lions' own: a heavy upper lid, a thick scowl line, dark tear lines; no rim below, no streak back)
for k, c in enumerate(EYES):
    cl = np.array(c, np.float32); d = P - cl
    sk = 1 if k == 0 else -1; upt = Quaternion(HF, math.radians(24)) @ up
    if upt.x * sk > 0: upt = Quaternion(HF, math.radians(-24)) @ up
    upt = np.array(upt, np.float32)  # (tilted so a line across it drops towards the nose: a scowl)
    back = -(d @ np.array(HF, np.float32))
    r = np.sqrt((d ** 2).sum(-1))
    lid = d @ upt
    eyel = np.maximum(eyel, 1 - sstep(0.055 * HK, 0.075 * HK, r))  # a dark rim all round
    down = (d @ np.array(HF, np.float32)); side = np.abs(d[..., 0])
    eyel = np.maximum(eyel, (1 - sstep(0.012, 0.024, np.abs(side - np.abs(cl[0]) + 0.03 + (lid + 0.0) * 0.1))) * sstep(0.0, -0.03, lid) * sstep(-0.16, -0.08, lid) * sstep(0.01, -0.02, down))  # a tear line down from the inner corner
    eyel = np.maximum(eyel, (1 - sstep(0.012, 0.022, np.abs(lid - 0.05 * HK))) * (1 - sstep(0.07 * HK, 0.1 * HK, r)))  # a dark brow line, sloping down to the nose
    lat = np.abs(d @ np.array(up, np.float32) + back * 0.25)
    lat = np.abs(d @ np.array(up, np.float32) - back * 0.35)
    eyel = np.maximum(eyel, (1 - sstep(0.015, 0.035, lat)) * sstep(0.0, 0.04, back) * sstep(0.26, 0.12, back))
    eyelion = np.maximum(eyelion, (1 - sstep(0.058 * HK, 0.08 * HK, r)) * sstep(-0.012, 0.008, lid))  # the upper lid
    eyelion = np.maximum(eyelion, (1 - sstep(0.012, 0.022, r - 0.052 * HK)) * 0.7)  # a thin rim all round
    eyelion = np.maximum(eyelion, (1 - sstep(0.014, 0.026, np.abs(lid - 0.062 * HK))) * (1 - sstep(0.08 * HK, 0.115 * HK, r)))  # the scowl, sloping down to the nose
    eyelion = np.maximum(eyelion, (1 - sstep(0.012, 0.024, np.abs(side - np.abs(cl[0]) + 0.03 - lid * 0.3))) * sstep(-0.01, -0.03, lid) * sstep(-0.17, -0.12, lid) * sstep(-0.03, 0.0, down))  # tear lines, down and in towards the nose
nrim = np.zeros_like(x)
if 'NOSEC' in globals():  # a dark edge round the nose leather, and the line down to the lip
    dn = P - np.array(NOSEC, np.float32); rn = np.sqrt((dn ** 2).sum(-1))
    nrim = (1 - sstep(0.06 * HK, 0.068 * HK, rn)) * sstep(0.2, 0.3, f)
    nrim = np.maximum(nrim, (1 - sstep(0.008, 0.016, np.abs(x))) * sstep(0.04, 0.0, dn @ np.array(up, np.float32)) * (1 - sstep(0.12 * HK, 0.15 * HK, rn)))
headst = np.maximum(np.maximum(np.maximum(np.maximum(fore, cheek), eyel), lip), nrim)
stripe = trunk * (1 - leg) * (1 - head) * (1 - tail) + legs * leg * (1 - head) + tl * tail
stripe = np.clip(stripe, 0, 1)
facest = np.clip(headst * head * (1 - ear), 0, 1)  # (drawn over the white too)
# The face's dark marks without its stripes (eye rims, tear lines, brow line, lip line, nose rim), for the stripeless coats.
marks = np.clip(np.maximum(np.maximum(eyelion, lip), nrim) * head * (1 - ear), 0, 1)
# White: the belly, the throat and chest, the inner legs and the paws; the muzzle, chin, lower cheeks and ruffs, a spot
# over each eye, the ears' insides.
white = sstep(1.85, 2.25, theta) * (1 - head) * (1 - tail) * (1 - leg)
white = np.maximum(white, sstep(0.25, -0.3, nz) * sstep(-0.95, -1.2, y) * (1 - head) * (1 - leg))  # the throat and chest
white = np.maximum(white, leg * np.clip(sstep(0.0, -0.5, nx * np.sign(x)) + sstep(0.55, 0.3, z), 0, 1))
white = np.maximum(white, head * sstep(0.36, 0.44, f) * sstep(-0.02, -0.07, hu))  # the whisker pads
eyespot = np.zeros_like(x)
for c in EYES:  # a pale patch over each eye
    spot = np.array(c, np.float32) + np.array(up, np.float32) * 0.075 * HK - np.array(HF, np.float32) * 0.015
    eyespot = np.maximum(eyespot, head * (1 - sstep(0.025, 0.04, np.sqrt(((P - spot) ** 2).sum(-1)))) * 0.55)

white = np.maximum(white, head * sstep(-0.08, -0.15, hu) * sstep(0.12, 0.2, np.abs(hx)))  # the lower cheeks and ruffs
white = np.maximum(white, head * sstep(-0.17, -0.23, hu))  # under the chin
earw = ear * sstep(0.45, 0.7, nf) * np.maximum(*[1 - sstep(0.075 * HK, 0.115 * HK, np.sqrt(((P - c) ** 2).sum(-1))) for c in EARC])  # the ears' insides
white = np.maximum(white, earw)

white = np.clip(white, 0, 1)
WHITE = white
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
PALETTES = {
    # Stranglethorn tiger: deep red-orange on the back, warmer and paler down the flanks, black stripes, white undersides.
    'tiger': dict(back=rgb(196, 66, 10), coat=rgb(238, 112, 22), pale=rgb(248, 180, 96), white=rgb(250, 244, 232),
                  stripe=rgb(22, 16, 14), stripes=1.0, stripe_on_white=0.55, eye=rgb(150, 210, 40), nose=rgb(214, 96, 110),
                  claw=rgb(46, 46, 54), claw_tip=rgb(208, 210, 220)),
    # Variant a, the white tiger (King Bangalash's kind): white with cool grey shading and black stripes.
    'tiger-variant-a': dict(back=rgb(196, 204, 214), coat=rgb(232, 236, 240), pale=rgb(246, 248, 250), white=rgb(252, 252, 252),
                  stripe=rgb(30, 30, 36), stripes=1.0, stripe_on_white=0.6, eye=rgb(120, 230, 90), nose=rgb(226, 140, 146),
                  claw=rgb(46, 46, 54), claw_tip=rgb(208, 210, 220)),
    # Variant b, a pale sandy tiger (as Durotar's).
    'tiger-variant-b': dict(back=rgb(206, 120, 46), coat=rgb(236, 164, 76), pale=rgb(248, 206, 140), white=rgb(250, 242, 226),
                  stripe=rgb(48, 26, 16), stripes=1.0, stripe_on_white=0.5, eye=rgb(150, 220, 70), nose=rgb(214, 120, 110),
                  claw=rgb(50, 46, 46), claw_tip=rgb(214, 210, 204)),
    # The panther (Stranglethorn's, for the panther thread): navy blue-black with a blue-violet sheen over the back,
    # shoulders and top of the head, paler blue-grey paws and muzzle, no stripes, yellow-green eyes, pale fangs and claws.
    'panther': dict(back=rgb(56, 70, 112), coat=rgb(17, 20, 34), pale=rgb(28, 33, 52), white=rgb(48, 58, 88),
                  stripe=rgb(14, 16, 26), stripes=0.0, stripe_on_white=0.0, eye=rgb(200, 224, 64), nose=rgb(36, 38, 56),
                  claw=rgb(150, 170, 200), claw_tip=rgb(232, 240, 250), sheen=True),
    # The lions (for the lion thread, scripts/blender/lion.py): the maned lion's golden coat, a browner back, cream
    # belly, muzzle and paws, amber eyes; and the lioness (Savannah Huntress, the mountain lions) a little paler and
    # tawnier with a darker brown back. No stripes.
    'lion': dict(back=rgb(170, 96, 30), coat=rgb(226, 150, 50), pale=rgb(242, 196, 116), white=rgb(248, 236, 210),
                  stripe=rgb(48, 26, 14), stripes=0.0, stripe_on_white=0.0, marks=0.95, nospot=True, ear_in=rgb(222, 170, 120), eye=rgb(236, 184, 52), nose=rgb(150, 84, 72),
                  claw=rgb(70, 58, 50), claw_tip=rgb(226, 222, 210)),
    'lioness': dict(back=rgb(150, 82, 34), coat=rgb(220, 140, 58), pale=rgb(240, 194, 128), white=rgb(248, 238, 218),
                  stripe=rgb(56, 30, 16), stripes=0.0, stripe_on_white=0.0, marks=0.9, nospot=True, ear_in=rgb(224, 176, 130), eye=rgb(236, 190, 64), nose=rgb(176, 100, 92),
                  claw=rgb(70, 58, 50), claw_tip=rgb(226, 222, 210)),
}
COMMON = dict(fang=rgb(236, 238, 232), fang_root=rgb(200, 190, 160), gum=rgb(96, 22, 30), pupil=rgb(10, 12, 8))
def paint(Pl):
    Pl = {**COMMON, **Pl}
    white = WHITE if Pl.get('nospot') else np.maximum(WHITE, eyespot)  # (the lions have no pale spots over the eyes)
    top = np.clip(nz, 0, 1)
    if Pl.get('sheen'):  # the panther: the highlight colour broad over the back, shoulders and top of the head
        coat = mix(Pl['coat'], Pl['back'], sstep(0.15, 0.85, nz) * 0.85)
    else:
        coat = mix(Pl['coat'], Pl['back'], sstep(0.2, 0.9, top) * 0.8 * (1 - 0.7 * head * sstep(0.2, 0.32, f)))  # (not on the face: it blotched the nose)
        coat = mix(coat, Pl['pale'], sstep(0.15, -0.35, nz) * 0.7 * (1 - head))
    coat = mix(coat, Pl['pale'], white * 0.6)
    coat = mix(coat, Pl['white'], sstep(0.35, 0.75, white))
    st = np.maximum(stripe * (1 - white * (1 - Pl['stripe_on_white'])), facest) * Pl['stripes']
    coat = mix(coat, Pl['stripe'], st)
    if Pl.get('ear_in') is not None: coat = mix(coat, Pl['ear_in'], sstep(0.35, 0.75, earw))
    if Pl.get('marks'): coat = mix(coat, Pl['stripe'], marks * Pl['marks'] * (1 - st))  # (the lions: a fierce face, no stripes)
    col = coat.copy()
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(CLAW), mix(Pl['claw'] + 0 * col, Pl['claw_tip'] + 0 * col, sstep(0.45, 1.0, grad)), col)
    col = np.where(sel(TOOTH), mix(Pl['fang_root'] + 0 * col, Pl['fang'] + 0 * col, sstep(0.0, 0.3, grad)), col)
    col = np.where(sel(GUM), Pl['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), mix(Pl['nose'] * 0.55 + 0 * col, Pl['nose'] + 0 * col, sstep(0.0, 0.5, grad)), col)
    eye = mix(Pl['eye'] + 0 * col, Pl['pupil'] + 0 * col, sstep(0.9, 0.95, grad))
    col = np.where(sel(EYE), eye, col)
    col = np.where(sel(JAWFUR), Pl['white'] * np.ones_like(col), col)
    shade = np.where(sel(EYE) | sel(TOOTH) | sel(NOSE), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
if os.environ.get('DEBUG'): np.savez(f'{OUT}/debug.npz', P=P, NR=NR, leg=leg, head=head, tail=tail, ear=ear, white=white, stripe=stripe, pid=pid, fore=fore, cheek=cheek, f=f, hx=hx, hu=hu)
for k, Pl in PALETTES.items(): save(paint(Pl), f'{OUT}/{k}_texture.png')

# ---- The game's material: the tiger's atlas, matte -------------------------------------------------------------------
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/{os.environ.get("PALETTE", "tiger")}_texture.png'); it.image.name = 'bigcat_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    for k in ('mask', 'mask2'): o.data.color_attributes.remove(o.data.color_attributes[k])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bigcat.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/bigcat.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/bigcat.glb')
