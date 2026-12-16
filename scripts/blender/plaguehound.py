# The plaguehound, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals wolf (KayKit
# has no quadruped rig): the wolf's armature and all twelve clips kept, its mesh set aside, and a new body grown round
# the bones from soft blobs (metaballs, the felhound's road: scripts/blender/felhound.py), with hard parts built on.
# Classic's plaguehounds (the Eastern Plaguelands' Plaguehound Runts, Plaguehounds and Frenzied Plaguehounds) are the
# darkhound model in a plague coat, and what sells one at phone distance is: a lean, deep-chested hunting hound on long
# legs, the waist tucked high; a long snout bared in a grin of teeth; two tall pointed ears swept back; small bone horns
# at the brow and spurs at the jaw; a spiky pale mane from the forehead down the neck to the shoulders; a dark teal-green
# hide marked with glowing green rune circles on the shoulders and haunches; dark lower legs ending in big black-clawed
# paws wrapped in green-yellow plague fire; glowing eyes; a thin tail with a pale tuft.
# Smooth-shaded, skinned with bone-heat weights, painted on baked masks; the eyes and the paw fire are a second, glowing
# material. (Reference brief: mobs/plaguehound/reference-brief.md on the models branch.)
#
#   python scripts/blender/plaguehound.py <Wolf.gltf> <out dir>
# writes <out>/plaguehound.glb, plaguehound.blend, plaguehound_texture.png and plaguehound-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], os.path.abspath(args[1])
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(71)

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

# ---- 1. Posture: the head carried level and forward, the tail low (baked into the rest) -----------------------------
POSE = {'Neck1': -5, 'Head': 6, 'Tail1': -26, 'Tail2': 8, 'Tail3': 6}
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
mb, mbo = family('PhBody')
# Trunk: a deep chest under high withers, the waist tucked up tight (a hunting hound's), lean hips.
blob(mb, V((0, -0.84, 1.46)), 0.46, 1.0, 1.22, 1.3)
blob(mb, V((0, -0.96, 1.86)), 0.34, 1.12, 1.25, 0.95)
blob(mb, V((0, -0.36, 1.64)), 0.32, 0.88, 1.3, 0.92)
blob(mb, V((0, 0.12, 1.72)), 0.27, 0.85, 1.15, 0.9)
blob(mb, V((0, 0.56, 1.72)), 0.31, 1.0, 1.1, 1.0)
blob(mb, V((0, -1.32, 1.86)), 0.33, 1.05, 1.2, 1.05)   # the neck, long and strong
blob(mb, V((0, -1.6, 1.98)), 0.29, 1.05, 1.05, 1.0)
# Legs: long and lean, big paws.
for s in (1, -1):
    blob(mb, V((0.29 * s, -0.9, 1.36)), 0.32, 0.88, 1.12, 1.3)  # the shoulder
    tube(mb, V((0.31 * s, -0.86, 1.12)), V((0.33 * s, -0.9, 0.42)), 0.23, 0.115, 7)
    blob(mb, V((0.33 * s, -0.95, 0.22)), 0.115)
    blob(mb, V((0.33 * s, -1.07, 0.08)), 0.15, 1.1, 1.55, 0.52)
    blob(mb, V((0.29 * s, 0.55, 1.46)), 0.3, 0.85, 1.15, 1.2)  # the haunch
    tube(mb, V((0.32 * s, 0.45, 1.32)), V((0.34 * s, 1.16, 0.86)), 0.24, 0.13, 7)
    tube(mb, V((0.34 * s, 1.2, 0.8)), V((0.34 * s, 1.0, 0.24)), 0.11, 0.1, 5)
    blob(mb, V((0.34 * s, 0.9, 0.08)), 0.15, 1.1, 1.55, 0.52)
# The tail: thin, hanging low and curving out.
tb = [B[f'Tail{i}'][0] for i in range(1, 9)] + [B['Tail8'][1]]
for i in range(len(tb) - 1):
    t0, t1 = i / (len(tb) - 1), (i + 1) / (len(tb) - 1)
    tube(mb, tb[i], tb[i + 1], 0.11 * (1 - 0.6 * t0), 0.11 * (1 - 0.6 * t1), 6)
# Head: a long skull and a long snout, heavy brows, the cheeks full over the jaw's hinge.
up = HF.cross(X).normalized()
if up.z < 0: up = -up
HS = 1.7
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HS
HQ = along(HF)
blob(mb, hp(0.0, 0, 0.04), 0.2 * HS, 1.12, 1.15, 0.9)
for s in (1, -1):
    blob(mb, hp(0.05, 0.13 * s, -0.05), 0.12 * HS, 1.0, 1.3, 0.95)  # the cheeks
    blob(mb, hp(0.19, 0.08 * s, 0.1), 0.065 * HS, 1.1, 1.6, 0.7, rot=HQ)  # the brows
blob(mb, hp(0.38, 0, -0.02), 0.13 * HS, 1.05, 2.4, 0.72, rot=HQ)  # the snout, long and deep
jb, jbo = family('PhJaw', 0.03)
JAW_OPEN = math.radians(11)
hinge = hp(0.03, 0, -0.11)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.34 * HS - up * 0.01, 0.105 * HS, 1.0, 2.3, 0.55, rot=along(jd))
mi, mio = family('PhMouth', 0.03)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF
blob(mi, hinge + md * 0.32 * HS + up * 0.01, 0.085 * HS, 0.9, 2.3, 0.5, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob

def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
body = to_mesh(mbo, 'plaguehound_body'); jaw = to_mesh(jbo, 'plaguehound_jaw'); mouth = to_mesh(mio, 'plaguehound_mouth')
for o in (mbo, jbo, mio): bpy.data.objects.remove(o)
tidy(body, 0.028, 0.06)
tidy(jaw, 0.02, 0.12)
tidy(mouth, 0.025, 0.1)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth))

# ---- 3. Skin: bone-heat weights on the body (IK, pole targets and ears kept out); jaw and mouth ride the head -------
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK', 'Ear'))]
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
for x in bpy.data.objects: x.select_set(False)
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data

# ---- 4. The parts: ears, mane, horns and spurs, teeth, nose, claws; the glowing eyes and paw fire ---------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
jbm = bmesh.new(); jbm.from_mesh(jaw.data); jbvh = BVHTree.FromBMesh(jbm)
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

HIDE, CLAW, TOOTH, HORN, GUM, MANE, EAR, EARIN, NOSE, FIRE = range(10)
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
bits = Part('plaguehound_bits')
glow = Part('plaguehound_fire')
EARRING = [(0.0, 1.0), (0.22, 1.02), (0.45, 0.85), (0.68, 0.55), (0.86, 0.26)]
# Ears: tall and pointed, broad at the root, swept back and out; a darker inner ear set just in front.
for s in (1, -1):
    root = hp(-0.06, 0.12 * s, 0.15)
    d = up * 1.0 - HF * 0.62 + X * s * 0.42
    bits.spike(root, d, 0.52, 0.14, 0.05, X, EAR, HEADW, bend=-HF, bendk=0.25, sides=6, rings=EARRING)
    n = d.normalized().cross(X).normalized()
    if n.dot(HF) < 0: n = -n
    bits.spike(root + n * 0.045 + up * 0.035, d, 0.4, 0.09, 0.025, X, EARIN, HEADW, bend=-HF, bendk=0.25, sides=6, rings=EARRING)
# Horns: a short curved bone horn over each brow, and spurs flaring back from the jaw's hinge.
for s in (1, -1):
    bits.spike(hp(0.13, 0.075 * s, 0.13), up * 0.9 + HF * 0.55 + X * s * 0.2, 0.3, 0.055, 0.05, HF, HORN, HEADW,
               bend=-HF, bendk=0.7, sides=6)
    for k, (f, u, L) in enumerate(((-0.02, -0.06, 0.3), (0.06, -0.13, 0.22))):
        h = cast(hp(f, 0.5 * s, u), -X * s)
        if h: bits.spike(h[0] - X * s * 0.02, -HF * 0.8 + X * s * 0.55 - up * 0.1 * k, L, 0.05, 0.045, up, HORN, HEADW, sides=6)
# Teeth: a long row along both jaws bared in a grin, the canines longest.
for s in (1, -1):
    for k in range(8):
        f = 0.64 - k * 0.07; L = (0.1 - k * 0.005 + (0.05 if k == 1 else 0)) * HS / 1.38
        h = cast(hp(f, 0.09 * s * (1 - 0.2 * (k == 0)), -0.6), up)
        if h: bits.spike(h[0] + up * 0.03, -up + HF * 0.1 + X * s * 0.12, L, 0.03, 0.028, HF, TOOTH, HEADW, sides=5)
        jdn = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ -up)
        h2 = cast(hinge + jd * ((f - 0.02) * HS * 0.95) + X * 0.09 * s * (1 - 0.2 * (k == 0)) - jdn * 0.6, jdn, jbvh)
        if h2: bits.spike(h2[0] + jdn * 0.03, -jdn + jd * 0.1 + X * s * 0.12, L * 0.85, 0.028, 0.026, jd, TOOTH, HEADW, sides=5)
# The nose: a black leathery tip on the end of the snout.
h = cast(hp(1.0, 0, 0.0), -HF)
if h: bits.ball(h[0] - HF * 0.02 + up * 0.01, 0.065, NOSE, HEADW, sq=(1.1, 0.9, 0.75), seg=10, ring=6)
# The eyes: glowing, deep under the brows.
for s in (1, -1):
    h = cast(hp(0.2, 0.5 * s, 0.05), -X * s + HF * 0.15)
    if h: glow.ball(h[0] + X * s * 0.004, 0.042, FIRE, HEADW, sq=(0.7, 1.25, 0.7), seg=10, ring=6)
# The mane: a ragged crest of pale spikes from the forehead down the neck to the withers, fullest at the neck.
k = 0
y = -2.0
while y < -0.15:
    peak = math.exp(-((y + 1.4) / 0.55) ** 2)
    L0 = 0.28 + 0.62 * peak if y > -1.85 else 0.42
    for xo in ((0.0, 0.1, -0.1, 0.2, -0.2) if y < -0.8 else (0.0, 0.09, -0.09)):
        h = cast(V((xo, y + R.uniform(-0.03, 0.03), 3.8)), -Z)
        if not h: continue
        hit, n, fi = h
        L = L0 * (1 - 1.3 * abs(xo)) * R.uniform(0.8, 1.15)
        d = V((xo * 3.0, 1.1 if y > -1.85 else 0.8, 1.0))
        w = [('Head', 1.0)] if y < -1.82 else face_weights(fi, hit)
        bits.spike(hit - n * 0.03, d, L, 0.1, 0.065, X, MANE, w, bend=-Z, bendk=0.35, sides=5,
                   rings=[(0.0, 1.0), (0.4, 0.7), (0.75, 0.35)])
    y += 0.085; k += 1
# The tail's tuft: a few pale spikes off the tip.
t8, t8e = B['Tail8']; td = (t8e - t8).normalized()
for k in range(6):
    ang = k * 2 * math.pi / 6
    r = V((math.cos(ang), 0, math.sin(ang)))
    bits.spike(t8 + r * 0.03, td + r * 0.18, 0.36, 0.055, 0.045, X if abs(td.dot(X)) < 0.9 else Z, MANE, [('Tail8', 1.0)], sides=5,
               rings=[(0.0, 1.0), (0.45, 0.65), (0.8, 0.3)])
# Paws: three long black claws in front; green plague fire licking up round each foot.
FEET = ((0.33, -1.07, 'FrontLowerLeg'), (0.34, 0.9, 'BackLowerLeg'))
for cx0, fy, bone in FEET:
    for s in (1, -1):
        cx = cx0 * s; side = 'L' if s > 0 else 'R'
        for kk in range(3):
            x = cx + (kk - 1) * 0.085
            hc = cast(V((x, fy - 1.5, 0.08)), Y)
            if hc: bits.spike(hc[0] + Y * 0.03, V((0, -1, -0.35)), 0.2 - abs(kk - 1) * 0.03, 0.036, 0.032, X, CLAW, face_weights(hc[2], hc[0]), bendk=0.9, sides=5)
        for kk in range(9):
            ang = kk * 2 * math.pi / 9 + 0.2
            o = V((cx + math.cos(ang) * 0.5, fy + math.sin(ang) * 0.5, 0.2 + 0.06 * (kk % 2)))
            hh = cast(o, V((cx, fy, o.z)) - o)
            if not hh: continue
            out = hh[0] - V((cx, fy, hh[0].z)); out.z = 0; out = out.normalized()
            glow.spike(hh[0] - out * 0.03, out * 0.45 + Z * 1.0, 0.3 + 0.1 * (kk % 3 == 0), 0.08, 0.055, Z.cross(out), FIRE,
                       face_weights(hh[2], hh[0]), bend=-out, bendk=0.3, sides=5, rings=[(0.0, 1.0), (0.4, 0.75), (0.75, 0.35)])
bo = bits.build(); go = glow.build()
print('PARTS tris', tris(bo), 'fire', tris(go))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/plaguehound_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = belly (paler underside), B = grad (root to tip); pos: rest position (runes, dark lower legs).
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def mask_obj(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            a.data[li].color = fn(p, o.data.vertices[o.data.loops[li].vertex_index], li)
def body_mask(p, v, li):
    co = v.co; nrm = v.normal
    belly = ss(-0.2, -0.75, nrm.z) * ss(1.1, 1.45, co.z) if co.y < 0.9 else 0.0
    return (HIDE / NPART, belly, 0, 1)
mask_obj(body, body_mask)
jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ up
mask_obj(jaw, lambda p, v, li: ((GUM if p.normal.dot(jup) > 0.6 else HIDE) / NPART, 0 if p.normal.dot(jup) > -0.3 else 0.8, 0, 1))
mask_obj(mouth, lambda p, v, li: (GUM / NPART, 0, 0, 1))
pa = bo.data.attributes['pid'].data; ga = bo.data.attributes['grad'].data
mask_obj(bo, lambda p, v, li: (pa[v.index].value / NPART, 0, ga[v.index].value, 1))
parts = [body, jaw, mouth, bo]
mat = bpy.data.materials.new('plaguehound'); mat.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.object.mode_set(mode='OBJECT')
for o, k in ((body, 2.2), (jaw, 1.6), (mouth, 1.0), (bo, 0.75)):  # (the hide gets the most texels; the mane's many spikes fewer)
    uv = o.data.uv_layers.active.data
    for l in uv: l.uv = l.uv * k
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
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
        # R: facing sideways; G: soft mottling; B: facing up.
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ab = N('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; L(sep.outputs['X'], ab.inputs[0]); L(ab.outputs[0], comb.inputs[0])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 3
        L(tc.outputs['Object'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[1])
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
sidev = D[..., 0:1]; mott = D[..., 1:2]; top = D[..., 2:3]
ao = (0.4 + 0.6 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
# The runes: two rings with a dot and three ticks, on each shoulder and haunch, a small one on the neck; a band of
# marks down the outside of each foreleg.
py, pz, pxx = pos[..., 1:2], pos[..., 2:3], pos[..., 0:1]
def ring(cy, cz, r, w): d = np.sqrt((py - cy) ** 2 + (pz - cz) ** 2); return np.clip(1 - np.abs(d - r) / w, 0, 1)
def disc(cy, cz, r): d = np.sqrt((py - cy) ** 2 + (pz - cz) ** 2); return np.clip((r - d) / 0.012, 0, 1)
def rune(cy, cz, s):
    d = np.sqrt((py - cy) ** 2 + (pz - cz) ** 2); ang = np.arctan2(pz - cz, py - cy)
    tick = (np.abs(((ang / (2 * np.pi / 3)) % 1.0) - 0.5) > 0.44) * (d > 0.13 * s) * (d < 0.25 * s)
    return np.maximum.reduce([ring(cy, cz, 0.25 * s, 0.026 * s), ring(cy, cz, 0.13 * s, 0.02 * s), disc(cy, cz, 0.05 * s), tick.astype(np.float32)])
RUNES = np.maximum.reduce([rune(-0.86, 1.4, 1.0), rune(0.55, 1.5, 1.0), rune(-1.42, 1.9, 0.6)])
RUNES = RUNES * np.clip((np.abs(pxx) - 0.12) / 0.06, 0, 1) * np.clip((sidev - 0.45) / 0.2, 0, 1)
legmark = ((np.abs(((pz - 0.5) / 0.12) % 1.0 - 0.5) < 0.12) * (pz > 0.45) * (pz < 1.0) * (py < -0.6) * (np.abs(pxx) > 0.3)).astype(np.float32)
RUNES = np.maximum(RUNES, legmark * np.clip((sidev - 0.5) / 0.2, 0, 1))
low = np.clip((0.95 - pz) / 0.45, 0, 1)  # (the lower legs darken towards the paws)
PALETTES = {
    # The Plaguelands' plaguehound: a slate-grey hide (Steve 2026-12-16: grey, the darkhounds' commonest coat), paler on
    # the back's light, glowing green runes; near-black legs; the mane pale ash-grey, dark at the roots.
    'plaguehound': dict(hide=rgb(92, 94, 100), hide_lt=rgb(150, 152, 156), belly=rgb(128, 128, 132), leg=rgb(30, 30, 36),
                        rune=rgb(150, 255, 150), rune_k=1.0, mane=rgb(214, 214, 210), mane_d=rgb(70, 70, 76),
                        ear=rgb(84, 86, 92), earin=rgb(40, 38, 44)),
    # Variant a, a cursed darkhound (Tirisfal's): pale lavender hide, dark violet legs, a magenta mane, no runes.
    'plaguehound-variant-a': dict(hide=rgb(160, 160, 206), hide_lt=rgb(200, 200, 236), belly=rgb(190, 186, 222), leg=rgb(56, 40, 78),
                                  rune=rgb(0, 0, 0), rune_k=0.0, mane=rgb(176, 66, 120), mane_d=rgb(90, 30, 70),
                                  ear=rgb(140, 140, 190), earin=rgb(80, 60, 110)),
    # Variant b, a bloodhound (Blackrock's): red hide, near-black legs, a flame-yellow mane, no runes.
    'plaguehound-variant-b': dict(hide=rgb(176, 44, 28), hide_lt=rgb(224, 90, 50), belly=rgb(200, 96, 70), leg=rgb(50, 18, 26),
                                  rune=rgb(0, 0, 0), rune_k=0.0, mane=rgb(255, 214, 60), mane_d=rgb(220, 90, 20),
                                  ear=rgb(150, 36, 26), earin=rgb(70, 20, 24)),
}
COMMON = dict(horn=rgb(230, 222, 194), horn_d=rgb(70, 64, 56), claw=rgb(30, 28, 30), claw_lt=rgb(110, 104, 100), tooth=rgb(248, 242, 216),
              gum=rgb(96, 30, 40), nose=rgb(24, 24, 26))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    hide = mix(P['hide'], P['hide_lt'], np.clip(up_ * 0.7 + (mott - 0.5) * 0.9, 0, 1) * 0.6)
    hide = mix(hide, P['belly'], np.clip(belly * 1.2, 0, 1))
    hide = mix(hide, P['leg'], low)
    hide = mix(hide, P['rune'], RUNES * P['rune_k'])
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(HIDE), hide, col)
    col = np.where(sel(HORN), mix(P['horn_d'], P['horn'], np.clip(grad * 2.0 - 0.1, 0, 1) ** 0.8), col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_lt'], np.clip(up_, 0, 1) * 0.5), col)
    col = np.where(sel(TOOTH), mix(P['tooth'] * 0.78, P['tooth'], np.clip(grad * 1.5, 0, 1)), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), mix(P['nose'], P['nose'] * 3, np.clip(up_, 0, 1) * 0.6), col)
    col = np.where(sel(MANE), mix(P['mane_d'], P['mane'], np.clip(grad * 1.8, 0, 1)), col)
    col = np.where(sel(EAR), mix(P['ear'] * 0.8, P['ear'], np.clip(up_ + 0.5, 0, 1)), col)
    col = np.where(sel(EARIN), P['earin'] * np.ones_like(col), col)
    lit = RUNES * P['rune_k']
    shade = np.where(sel(HIDE) | sel(GUM), mix(ao, np.ones_like(ao), lit), 0.6 + 0.4 * ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(160, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/plaguehound_texture.png'); it.image.name = 'plaguehound_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts + [go]:
    if 'mask' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
# The glow: the eyes and the paw fire, plague green (kept soft: the game washes glow out to white above about 0.6).
gm = bpy.data.materials.new('plaguehound_glow'); gm.use_nodes = True
gb = gm.node_tree.nodes['Principled BSDF']
gb.inputs['Base Color'].default_value = (0.55, 1.0, 0.3, 1); gb.inputs['Emission Color'].default_value = (0.55, 1.0, 0.3, 1)
gb.inputs['Emission Strength'].default_value = 0.6
go.data.materials.clear(); go.data.materials.append(gm)

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
allp = parts + [go]
print('TRIANGLES', sum(tris(o) for o in allp))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/plaguehound.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in allp)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/plaguehound.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/plaguehound.glb')
