# The worg, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals wolf (KayKit has
# no quadruped rig): the wolf's armature and all twelve clips kept, its mesh set aside, and a new body grown round the
# bones from soft blobs (metaballs, so the forms run smoothly into one another, as the bear's: scripts/blender/bear.py).
# A worg is a wolf grown huge and savage, and what sells it at phone distance is: a great shaggy mane over the neck and
# shoulders, hanging in long locks under the throat and down the shoulders; a deep chest over a tucked waist; long lean
# legs on broad paws with long pale claws; the head carried low, a long muzzle gaping open (pink gums, long fangs),
# tall ears laid back, pale glowing eyes; a long bushy tail carried low. Smooth-shaded, skinned with bone-heat weights,
# painted on baked masks: a charcoal coat, the mane near black with grey streaks drawn down it, paler ashen legs.
# (Reference brief: mobs/worg/reference-brief.md on the models branch.)
#
#   python scripts/blender/worg.py <Wolf.gltf> <out dir>
# writes <out>/worg.glb, worg.blend, worg_texture.png and worg-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(33)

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

# ---- 1. Posture: the head carried low under the mane, the tail drooping (baked into the rest, so every clip keeps it) ----
POSE = {'Neck1': -16, 'Neck2': -8, 'Head': 22, 'Torso3': 4, 'Tail1': -30, 'Tail2': -8}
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
def along(d): return Vector((0, 1, 0)).rotation_difference(d)  # (an ellipsoid's long axis, its local Y, laid along d)
def lock(mb, a, d, L, r0, n=5, curl=Vector((0, 0, 0))):
    """A hanging lock of hair: blobs shrinking along d (curling towards curl), so it tapers to a soft point."""
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 * (1 - 0.72 * t), 0.8, 1.35, 0.8, rot=along(dd))
        p = p + dd * (L / (n - 1))
V = Vector
mb, mbo = family('WorgBody')
# Trunk: a deep chest under the hump of the shoulders, the ribs, a tucked waist, the hips.
blob(mb, V((0, -0.85, 1.58)), 0.43, 1.0, 1.1, 1.15)
blob(mb, V((0, -0.95, 1.95)), 0.34, 1.12, 1.1, 0.9)
blob(mb, V((0, -0.32, 1.64)), 0.35, 0.98, 1.15, 1.02)
blob(mb, V((0, 0.18, 1.72)), 0.28, 0.95, 1.1, 0.95)
blob(mb, V((0, 0.6, 1.68)), 0.32, 1.06, 1.0, 1.0)
blob(mb, V((0, -1.42, 1.86)), 0.3, 1.0, 1.1, 1.05)  # the neck
# The mane: a great mass over the neck and shoulders, down the sides of the neck and under the throat...
blob(mb, V((0, -1.25, 2.06)), 0.4, 1.22, 1.4, 0.85)
blob(mb, V((0, -0.72, 2.08)), 0.3, 1.15, 1.2, 0.7)
for s in (1, -1):
    blob(mb, V((0.3 * s, -1.25, 1.78)), 0.3, 0.9, 1.25, 1.3)
blob(mb, V((0, -1.6, 1.58)), 0.25, 1.15, 0.9, 1.4)
# ...hanging in long locks under the throat and chest and down the shoulders, and swept back over the withers.
for k in range(5):
    x = (k - 2) * 0.1
    lock(mb, V((x, -1.58 + abs(x) * 0.6, 1.38)), V((0, 0.25, -1)), 0.36 - abs(x) * 0.5, 0.1)
for s in (1, -1):
    for k in range(5):
        y = -1.45 + k * 0.2
        lock(mb, V((0.36 * s, y, 1.62 - k * 0.03)), V((0.25 * s, 0.35, -1)), 0.34 + 0.04 * (k % 2), 0.09)
for k in range(6):
    y = -1.3 + k * 0.17
    for s in (-1, 0, 1):
        lock(mb, V((0.16 * s, y, 2.25 - k * 0.04 - abs(s) * 0.06)), V((0.35 * s, 1, 0.25)), 0.32 - k * 0.025, 0.085, n=4, curl=V((0, 0, -0.5)))
for s in (1, -1):
    for k in range(4):
        z = 2.12 - k * 0.15
        lock(mb, V((s * (0.18 + 0.08 * k), -0.62 + 0.04 * k, z)), V((0.3 * s, 1, -0.55)), 0.3 - 0.03 * k, 0.085, n=4)
# Forelegs: long and lean, flaring to broad paws.
for s in (1, -1):
    blob(mb, V((0.3 * s, -0.88, 1.36)), 0.24, 0.85, 1.0, 1.3)  # the shoulder
    tube(mb, V((0.32 * s, -0.86, 1.12)), V((0.33 * s, -0.93, 0.36)), 0.165, 0.105, 7)
    blob(mb, V((0.33 * s, -0.96, 0.24)), 0.115)
    blob(mb, V((0.33 * s, -1.08, 0.09)), 0.155, 1.0, 1.45, 0.55)
    # Haunches and hind legs (knee forward, hock far back, as the bones run).
    blob(mb, V((0.3 * s, 0.58, 1.38)), 0.3, 0.85, 1.15, 1.25)
    tube(mb, V((0.33 * s, 0.45, 1.32)), V((0.34 * s, 1.18, 0.86)), 0.2, 0.12, 7)
    tube(mb, V((0.34 * s, 1.2, 0.8)), V((0.34 * s, 1.03, 0.24)), 0.11, 0.1, 5)
    blob(mb, V((0.34 * s, 0.92, 0.09)), 0.15, 1.0, 1.45, 0.55)
# The tail: long and bushy, carried low (along the drooped tail bones), thickest in the middle.
tb = [B[f'Tail{i}'][0] for i in range(1, 9)] + [B['Tail8'][1]]
for i in range(len(tb) - 1):
    t = i / (len(tb) - 2)
    r = 0.09 + 0.1 * math.sin(math.pi * min(1, t * 1.3)) if t < 0.95 else 0.07
    tube(mb, tb[i], tb[i + 1], r, 0.09 + 0.1 * math.sin(math.pi * min(1, (i + 1) / (len(tb) - 2) * 1.3)) if i < len(tb) - 2 else 0.04, 3)
# Head: a long wolf's head; tall ears laid back; the cheeks ruffed.
up = HF.cross(V((1, 0, 0))).normalized()
if up.z < 0: up = -up
HS = 1.18  # (the head drawn big, as a worg's)
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HS
HQ = along(HF)
blob(mb, hp(0.04, 0, 0.06), 0.26 * HS, 1.08, 1.1, 0.9)
for s in (1, -1):
    blob(mb, hp(0.12, 0.15 * s, -0.04), 0.15 * HS, 1.0, 1.2, 1.0)  # cheeks
    blob(mb, hp(0.24, 0.085 * s, 0.13), 0.075 * HS, 1.0, 1.4, 0.8, rot=HQ)  # brows
    lock(mb, hp(0.06, 0.2 * s, -0.08), V((0.35 * s, 0.5, -0.8)), 0.24, 0.08, n=4)  # cheek ruff
    lock(mb, hp(-0.02, 0.24 * s, 0.05), V((0.6 * s, 0.6, -0.4)), 0.2, 0.07, n=4)
blob(mb, hp(0.46, 0, -0.02), 0.135 * HS, 0.95, 2.0, 0.9, rot=HQ)  # the muzzle
blob(mb, hp(0.36, 0, 0.07), 0.1 * HS, 0.9, 1.7, 0.7, rot=HQ)  # the bridge
EARS = {}
for s, side in ((1, 'L'), (-1, 'R')):
    root = hp(0.0, 0.15 * s, 0.2)
    d = (V((0.3 * s, 0, 0)) + up * 1.0 - HF * 0.55).normalized()
    EARS[side] = (root, d)
    for i in range(5):
        t = i / 4
        blob(mb, root + d * (0.44 * t), 0.12 * (1 - 0.78 * t), 0.5, 1.0, 1.25, rot=along(d), stiff=3.0)
jb, jbo = family('WorgJaw', 0.03)
JAW_OPEN = math.radians(17)
hinge = hp(0.06, 0, -0.12)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.33 * HS - up * 0.01, 0.12 * HS, 0.85, 2.1, 0.62, rot=along(jd))
mi, mio = family('WorgMouth', 0.03)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF
blob(mi, hinge + md * 0.28 * HS + up * 0.01, 0.09 * HS, 0.75, 1.9, 0.5, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'worg_body'); jaw = to_mesh(jbo, 'worg_jaw'); mouth = to_mesh(mio, 'worg_mouth')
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
tidy(body, 0.03, 0.07)
tidy(jaw, 0.022, 0.2)
tidy(mouth, 0.025, 0.2)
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
for o in (jaw, mouth): rigid(o, 'Head')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
print('GROUPS', sorted(gname.values()))

# ---- 4. The parts: claws, fangs, nose, eyes -------------------------------------------------------------------------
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

FUR, CLAW, TOOTH, NOSE, GUM, EYE = range(6)
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def spike(self, base, direction, length, width, thick, side, pid, weights, bend=Vector((0, 0, -1)), bendk=0.0, g0=0.0, g1=1.0, sides=7):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized()
        n = direction.cross(side).normalized()
        rings = [(0.0, 1.0), (0.3, 0.88), (0.6, 0.62), (0.85, 0.32)]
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
    def ball(self, c, r, pid, weights, sq=(1, 1, 1), seg=12, ring=8):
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
        bmx = bmesh.new(); bmx.from_mesh(m); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(m); bmx.free()
        for p in m.polygons: p.use_smooth = True
        return o

HEADW = [('Head', 1.0)]
bits = Part('worg_bits')
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
# Claws: four long pale hooks at the front of each paw.
for (y, s, L) in ((-1.08, 1, 0.2), (-1.08, -1, 0.2), (0.92, 1, 0.17), (0.92, -1, 0.17)):
    cx = (0.33 if y < 0 else 0.34) * s
    for k in range(4):
        x = cx + (k - 1.5) * 0.075
        h = cast(Vector((x, y - 1.5, 0.09)), Y)
        if not h: continue
        hit, n, fi = h
        bits.spike(hit + Vector((0, 0.03, 0)), Vector((0, -1, -0.3)), L * (1 - abs(k - 1.5) * 0.08), 0.03, 0.027, X, CLAW, face_weights(fi, hit), bendk=0.9, sides=6)
# The nose: a black pad at the muzzle's tip.
tip = cast(hp(1.5, 0, 0.03), -HF)
if tip: bits.ball(tip[0] + up * 0.015, 0.07, NOSE, HEADW, sq=(1.2, 0.9, 0.8))
# Eyes: pale and glowing, slanted under the brows.
for s in (1, -1):
    dvec = (HF * 0.8 + X * s * 0.65)
    h = cast(hp(0.2, 0.1 * s, 0.1) + dvec, -dvec)
    if h: bits.ball(h[0] - h[1] * 0.01, 0.036, EYE, HEADW, sq=(1.25, 1.0, 0.7), seg=10, ring=6)
# Fangs: a long canine at each corner of the upper lip and the jaw, a row of teeth behind.
for s in (1, -1):
    for k, (f, L) in enumerate(((0.64, 0.17), (0.56, 0.08), (0.49, 0.075), (0.42, 0.07), (0.35, 0.06))):
        h = cast(hp(f, 0.085 * s, -0.5), up)
        if h: bits.spike(h[0] + up * 0.03, -up + HF * 0.12, L, 0.026, 0.026, HF, TOOTH, HEADW, sides=6)
        jdn = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ -up)
        h2 = cast(hinge + jd * (f * HS * 0.92) + X * 0.075 * s - jdn * 0.6, jdn, jbvh)
        if h2: bits.spike(h2[0] + jdn * 0.03, -jdn + jd * 0.1, L * (0.85 if k == 0 else 0.9), 0.024, 0.024, jd, TOOTH, HEADW, sides=6)
bo = bits.build()
print('PARTS tris', tris(bo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/worg_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = leg (paler stockings), B = muzzle or, on claws, root-to-tip. mask2: R = mane.
LEGB = ('Front', 'Back', 'FF', 'FFB')
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
NPART = 7.0
at = body.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
at2 = body.data.color_attributes.new('mask2', 'FLOAT_COLOR', 'CORNER')
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]; co = v.co; b = dom(body, v)
        leg = 0.0
        if b.startswith(LEGB) and 'Shoulder' not in b: leg = ss(1.15, 0.55, co.z)
        f = (co - H).dot(HF); mz = ss(0.3, 0.5, f) if b in ('Head', 'Neck3') else 0.0
        # The mane: over the neck and shoulders, from behind the ears to the withers, down to the locks' tips.
        mane = ss(-0.35, -0.7, co.y) * (1 - ss(-1.75, -1.95, co.y)) * (1 - leg)
        if b == 'Head' and f > 0.05: mane = 0.0
        at.data[li].color = (FUR / NPART, leg, mz, 1)
        at2.data[li].color = (mane, 0, 0, 1)
for o, pid in ((jaw, None), (mouth, GUM)):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER'); a2 = o.data.color_attributes.new('mask2', 'FLOAT_COLOR', 'CORNER')
    jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ up
    for p in o.data.polygons:
        k = pid if pid is not None else (GUM if p.normal.dot(jup) > 0.6 else FUR)
        for li in p.loop_indices: a.data[li].color = (k / NPART, 0, 1, 1); a2.data[li].color = (0, 0, 0, 1)
a = bo.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER'); a2 = bo.data.color_attributes.new('mask2', 'FLOAT_COLOR', 'CORNER')
pa = bo.data.attributes['pid'].data; ga = bo.data.attributes['grad'].data
for p in bo.data.polygons:
    for li in p.loop_indices:
        vi = bo.data.loops[li].vertex_index; pv = pa[vi].value
        a.data[li].color = (pv / NPART, 0, ga[vi].value if round(pv) in (CLAW, TOOTH) else 0.0, 1); a2.data[li].color = (0, 0, 0, 1)
parts = [body, jaw, mouth, bo]
mat = bpy.data.materials.new('worg'); mat.use_nodes = True
glow = bpy.data.materials.new('worg_glow'); glow.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
bo.data.materials.append(glow)
for p in bo.data.polygons: p.material_index = 1 if pa[p.vertices[0]].value == EYE else 0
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
imgs = {k: bake_img(k) for k in ('mask', 'mask2', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which in ('mask', 'mask2'):
        a = N('ShaderNodeAttribute'); a.attribute_name = which; L(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # Fur strokes: noise drawn out along the body (R) and hanging down (G: the legs and the mane's locks); B = facing up.
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, (18, 2.4, 18)), (1, (20, 20, 2.4))):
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
for which in ('mask', 'mask2', 'detail'):
    graph(mat, which); graph(glow, which)
    bpy.ops.object.bake(type='EMIT')
for m in (mat, glow):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, M2, D, AO = px('mask'), px('mask2'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); leg = M[..., 1:2]; mz = M[..., 2:3]; mane = M2[..., 0:1]
hang = np.clip(np.maximum(leg * 1.5, mane), 0, 1)
streak = D[..., 1:2] * hang + D[..., 0:1] * (1 - hang); top = D[..., 2:3]
ao = (0.4 + 0.6 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # The haunted woods' worg (as Classic Silverpine's and Duskwood's): a charcoal coat with a plum cast, the mane near
    # black with grey streaks, paler ashen stockings and a dusky muzzle.
    'worg': dict(fur=rgb(78, 68, 76), dark=rgb(34, 29, 35), frost=rgb(132, 122, 132), mane=rgb(30, 25, 30), streak=rgb(112, 104, 114),
                 leg=rgb(150, 140, 146), muzzle=rgb(104, 94, 100)),
    # Variant a, a bleak worg: white, cool grey shadows.
    'worg-variant-a': dict(fur=rgb(214, 214, 222), dark=rgb(140, 142, 156), frost=rgb(246, 246, 250), mane=rgb(176, 178, 192), streak=rgb(250, 250, 252),
                           leg=rgb(230, 230, 236), muzzle=rgb(196, 196, 204)),
    # Variant b, a brown timber worg: earthy brown, a black mane, tan stockings.
    'worg-variant-b': dict(fur=rgb(112, 80, 56), dark=rgb(52, 36, 26), frost=rgb(170, 132, 96), mane=rgb(40, 30, 24), streak=rgb(128, 100, 76),
                           leg=rgb(182, 150, 118), muzzle=rgb(150, 116, 86)),
}
COMMON = dict(claw=rgb(240, 234, 214), claw_d=rgb(90, 80, 74), tooth=rgb(248, 242, 222), gum=rgb(196, 78, 104), nose=rgb(22, 18, 20), eye=rgb(190, 255, 110))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.4, -1, 1)
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    fur = mix(P['fur'], P['dark'], np.clip(-up_, 0, 1) * 0.6)
    fur = mix(fur, P['frost'], np.clip(up_ - 0.3, 0, 1) * np.clip(0.3 + st, 0, 1) * 0.8)
    mcol = mix(P['mane'], P['streak'], np.clip(st * 1.2 + 0.1, 0, 1) * 0.75)  # the mane: near black, grey streaks drawn down it
    fur = mix(fur, mcol, np.clip(mane * 1.3, 0, 1))
    fur = mix(fur, P['leg'], np.clip((leg - 0.05) * 1.4 + st * 0.3, 0, 1))
    fur = mix(fur, P['muzzle'], np.clip(mz * 1.2, 0, 1))
    fur = fur * (1 + st * 0.22)
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR), fur, col)
    col = np.where(sel(CLAW), mix(P['claw_d'], P['claw'], np.clip(mz * 1.6, 0, 1) ** 0.7), col)
    col = np.where(sel(TOOTH), mix(P['tooth'] * 0.8, P['tooth'], np.clip(mz * 1.5, 0, 1)), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), P['nose'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    shade = np.where(sel(FUR) | sel(GUM), ao, 0.6 + 0.4 * ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(160, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.9; bsdf.inputs['Specular IOR Level'].default_value = 0.15
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/worg_texture.png'); it.image.name = 'worg_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn = glow.node_tree; gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (0.6, 1.0, 0.3, 1)
gb.inputs['Emission Color'].default_value = (0.6, 1.0, 0.3, 1); gb.inputs['Emission Strength'].default_value = 0.7
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    for k in ('mask', 'mask2'): o.data.color_attributes.remove(o.data.color_attributes[k])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/worg.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/worg.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/worg.glb')
