# The hyena (the wild plains' pack hunters, for the Barrens-like savanna to come), built in the broad Vanilla WoW style
# on the rig of Quaternius's Ultimate Animated Animals wolf, as bigcat.py builds the big cats: the wolf's armature and
# all twelve clips kept, its mesh set aside and a new body grown round the bones from soft blobs (metaballs). The old
# world's hyena: lanky and sloping, the shoulders standing high over a deep chest and the back falling away to small low
# haunches; long thin legs in dark stockings on big black-clawed paws; a thick neck carrying a big blunt head low and
# forward; heavy jaw muscles, a long deep black muzzle, the jaws open in a snarl full of white teeth; big rounded ears
# standing up; a stiff dark crest of bristles from the crown down the neck to the middle of the back; and a short bushy
# tail hanging down.
# Skinned with bone-heat weights, smooth-shaded, and painted in numpy from baked rest positions and normals: a tawny
# coat with dark spots scattered over the back and flanks, a paler belly, dark legs barred above, a black muzzle and
# dark ears; variants a (purple, as Thousand Needles' Pesterhides) and b (grey-white, as the Blasted Lands' Snickerfangs).
#
#   python scripts/blender/hyena.py <Wolf.gltf> <out dir>
# writes <out>/hyena.glb, hyena.blend and <palette>_texture.png for every palette.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], os.path.abspath(args[1])
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(11)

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

# ---- 1. Posture: the head carried low and forward on a thick neck, the short tail hanging straight down -------------
POSE = {'Neck1': -24, 'Neck2': -10, 'Neck3': -4, 'Head': 34,
        'Tail1': -62, 'Tail2': -22, 'Tail3': -6, 'Tail4': 0}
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
for n in ('Neck1', 'Neck3', 'Head', 'Tail1', 'Tail3', 'Tail4'): print('BONE', n, tuple(round(x, 2) for x in B[n][0]), tuple(round(x, 2) for x in B[n][1]))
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
def along(d): return Vector((0, 1, 0)).rotation_difference(d)
V = Vector
mb, mbo = family('HyenaBody')
# Trunk: high shoulders over a deep chest, the back falling away to a small low rump (the hyena's slope).
blob(mb, V((0, -0.86, 1.42)), 0.42, 1.0, 1.1, 1.22)  # chest, deep
blob(mb, V((0, -0.92, 1.04)), 0.28, 1.0, 1.0, 0.9)  # the brisket
blob(mb, V((0, -0.72, 2.02)), 0.31, 1.05, 1.45, 0.82)  # the shoulders' hump
for s in (1, -1):
    blob(mb, V((0.17 * s, -0.8, 1.88)), 0.2, 0.8, 1.5, 0.9, rot=Quaternion((1, 0, 0), math.radians(-25)))  # shoulder blades
blob(mb, V((0, -0.25, 1.6)), 0.33, 0.95, 1.3, 0.95)  # the waist, tucked
blob(mb, V((0, 0.3, 1.5)), 0.3, 0.95, 1.15, 0.95)  # loins, falling
blob(mb, V((0, 0.62, 1.44)), 0.27, 1.0, 1.05, 0.95)  # rump, small and low
# Neck: thick, running forward and a little down from the hump to the head.
N1 = B['Neck1'][0]; N3 = B['Neck3'][0]
tube(mb, N1 + V((0, 0.12, 0.02)), N3.lerp(H, 0.7), 0.37, 0.29, 6)
for s in (1, -1):
    # Forelegs: long and thin under a strong shoulder.
    blob(mb, V((0.28 * s, -0.88, 1.48)), 0.24, 0.8, 1.15, 1.25)
    tube(mb, V((0.32 * s, -0.86, 1.26)), V((0.33 * s, -0.86, 0.8)), 0.16, 0.115, 5)
    tube(mb, V((0.33 * s, -0.88, 0.77)), V((0.34 * s, -1.06, 0.2)), 0.1, 0.085, 6)
    blob(mb, V((0.34 * s, -1.13, 0.09)), 0.15, 1.0, 1.35, 0.6)  # forepaw, big
    # Haunches: small and low; a lean thigh to the hock, a thin shank to the paw.
    blob(mb, V((0.25 * s, 0.56, 1.38)), 0.27, 0.8, 1.15, 1.2)
    tube(mb, V((0.3 * s, 0.7, 1.2)), V((0.33 * s, 1.18, 0.84)), 0.19, 0.1, 5)
    tube(mb, V((0.34 * s, 1.2, 0.8)), V((0.34 * s, 0.94, 0.17)), 0.085, 0.08, 6)
    blob(mb, V((0.35 * s, 0.86, 0.08)), 0.14, 1.0, 1.35, 0.6)  # hind paw
# Tail: short and bushy, hanging down, thickening to a tuft.
tb = ['Tail2', 'Tail3']  # (from the rump's back, below Tail1's root, so no stub stands up over the low rump)
pts = [B['Tail1'][1] + V((0, -0.06, -0.12))] + [B['Tail3'][0], B['Tail3'][1]]
for k, (a, b) in enumerate(zip(pts, pts[1:])):
    tube(mb, a, b, 0.08 + 0.025 * k, 0.08 + 0.025 * (k + 1), 4)
blob(mb, pts[-1], 0.12, 1.0, 1.0, 1.3)
# Head: big and blunt: a broad skull, heavy jaw muscles, a long deep muzzle; big rounded upright ears.
up = HF.cross(V((1, 0, 0))).normalized()
if up.z < 0: up = -up
HK = 1.12
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HK
HQ = along(HF)
blob(mb, hp(0.02, 0, 0.02), 0.27, 1.1, 1.15, 0.92, rot=HQ)  # skull
blob(mb, hp(0.22, 0, 0.07), 0.14, 1.5, 1.0, 0.6, rot=HQ)  # brow
for s in (1, -1):
    blob(mb, hp(0.04, 0.19 * s, -0.12), 0.16, 1.0, 1.2, 1.0, rot=HQ)  # the jaw muscles, bulging
    blob(mb, hp(-0.1, 0.17 * s, 0.33), 0.12, 1.05, 0.42, 1.55, rot=HQ @ Quaternion((0, 1, 0), math.radians(-18 * s)) @ Quaternion((1, 0, 0), math.radians(-8)), stiff=3.0)  # ears: big, rounded, upright
blob(mb, hp(0.42, 0, -0.03), 0.135, 0.98, 2.0, 0.85, rot=HQ)  # muzzle: long, deep and blunt
blob(mb, hp(0.6, 0, -0.01), 0.095, 1.25, 0.9, 0.85, rot=HQ)  # nose end
jb, jbo = family('HyenaJaw', 0.03)
JAW_OPEN = math.radians(24)
hinge = hp(0.06, 0, -0.17)
jd = Matrix.Rotation(-JAW_OPEN, 3, 'X') @ HF
if jd.z > HF.z: jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF
blob(jb, hinge + jd * 0.3 * HK, 0.1 * HK, 1.15, 2.4, 0.55, rot=along(jd))
blob(jb, hinge + (jd * 0.5 - up * 0.01) * HK, 0.075 * HK, 1.05, 1.0, 0.7, rot=along(jd))  # chin
mi, mio = family('HyenaMouth', 0.03)
md = (HF + jd).normalized()
blob(mi, hinge + md * 0.3 * HK + up * 0.02, 0.085 * HK, 1.0, 2.2, 0.6, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'hyena_body'); jaw = to_mesh(jbo, 'hyena_jaw'); mouth = to_mesh(mio, 'hyena_mouth')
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


# ---- 4. The parts: claws, teeth, the nose, the eyes and the crest of bristles --------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
jbm = bmesh.new(); jbm.from_mesh(jaw.data); jvh = BVHTree.FromBMesh(jbm)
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
FUR, CLAW, TOOTH, NOSE, GUM, EYE, JAWFUR, MANE = range(8)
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
bits = Part('hyena_bits')
X = Vector((1, 0, 0)); Y = Vector((0, 1, 0)); Z = Vector((0, 0, 1))
# Claws: four big black hooks out of the front of each paw.
for (y, s, L) in ((-1.13, 1, 0.17), (-1.13, -1, 0.17), (0.86, 1, 0.14), (0.86, -1, 0.14)):
    cx = 0.34 * s if y < 0 else 0.35 * s
    for k in range(4):
        x = cx + (k - 1.5) * 0.07
        h = cast(Vector((x, y - 1.5, 0.07)), Y)
        if not h: continue
        hit, n, fi = h
        bits.spike(hit + Vector((0, 0.03, 0.0)), Vector((0, -1, -0.6)), L * (1 - abs(k - 1.5) * 0.12), 0.034, 0.03, X, CLAW, face_weights(fi, hit), bendk=1.1, sides=5)
# The nose: a broad black pad on the muzzle's blunt end.
tip = cast(hp(1.2, 0, 0.0), -HF)
if tip:
    st = len(bits.verts); nc = tip[0] - HF * 0.02 + up * 0.015; NOSEC = nc
    bits.ball(nc, 0.06 * HK, NOSE, HEADW, sq=(1.5, 0.6, 0.75))
    for vi in range(st, len(bits.verts)): bits.g[vi] = max(0.0, (bits.verts[vi] - nc).normalized().dot((HF + up * 0.6).normalized()))
# Eyes: small, set forward under the brow, slanted in a scowl.
EYES = []
for s in (1, -1):
    d = (HF * 0.8 + X * s * 0.6).normalized()
    h = cast(hp(0.22, 0.12 * s, 0.06) + d, -d)
    if h:
        c = h[0] - h[1] * 0.015
        st = len(bits.verts)
        bits.ball(c, 0.038 * HK, EYE, HEADW, sq=(1.3, 0.9, 0.5), seg=12, ring=7)
        tilt = Quaternion(HF, math.radians(20 * s))
        for vi in range(st, len(bits.verts)): bits.verts[vi] = c + tilt @ (bits.verts[vi] - c)
        for vi in range(st, len(bits.verts)): bits.g[vi] = max(0.0, (bits.verts[vi] - c).normalized().dot(h[1]))
        EYES.append(c)
# Teeth: a snarl of white fangs along the upper lip, pointing down, the canines long; and a row up from the lower jaw.
def tooth(base, d, L, w):
    st = len(bits.verts)
    bits.spike(base, d, L, w, w * 0.85, HF, TOOTH, HEADW, sides=5)
    for vi in range(st, len(bits.verts)): bits.g[vi] = min(1.0, (bits.verts[vi] - base).length / L)
for s in (1, -1):
    for k, ff in enumerate((0.58, 0.5, 0.42, 0.34, 0.26)):
        canine = k == 1
        h = cast(hp(ff, 0.085 * s if k else 0.05 * s, -0.6), up)
        if h: tooth(h[0] + up * 0.03, -up + HF * 0.15, (0.13 if canine else 0.06) * HK, (0.028 if canine else 0.02))
    for k, ff in enumerate((0.5, 0.42, 0.34, 0.26)):
        canine = k == 0
        o = hinge + jd * ff * HK + V((0.07 * s, 0, 0)) * HK + up * 0.3
        h = cast(o, -up, jvh)
        if h: tooth(h[0] - up * 0.02, up + HF * 0.1, (0.11 if canine else 0.05) * HK, (0.026 if canine else 0.019))
# The crest: a stiff dark ridge of bristles from the crown down the neck to the middle of the back.
crest = []
yy = H.y + 0.12
while yy < -0.05:
    crest.append(yy); yy += 0.06
for i, y0 in enumerate(crest):
    for x0 in ((-0.045, 0.045) if i % 2 else (0.0,)) + ((0.0,) if i % 2 else ()):
        x = x0 + R.uniform(-0.02, 0.02); y = y0 + R.uniform(-0.02, 0.02)
        h = cast(V((x, y, 4.0)), -Z)
        if not h: continue
        hit, n, fi = h
        t = (y - crest[0]) / (crest[-1] - crest[0])  # 0 at the crown, 1 mid-back
        L = (0.16 + 0.16 * math.sin(math.pi * min(1, t * 1.6 + 0.15))) * (1 - 0.6 * max(0, t - 0.6) / 0.4) * R.uniform(0.75, 1.1)
        if abs(x0) > 0.01: L *= 0.75
        d = (n * 0.55 + Z * 0.6 + Y * 0.55 + X * (x0 * 3)).normalized()
        st = len(bits.verts)
        bits.spike(hit - n * 0.02, d, L, 0.03, 0.022, X, MANE, face_weights(fi, hit), bend=Y, bendk=0.35, sides=4)
        for vi in range(st, len(bits.verts)): bits.g[vi] = min(1.0, (bits.verts[vi] - hit).length / L)
bo = bits.build()
for p in bo.data.polygons: p.use_smooth = True
print('PARTS tris', tris(bo))

# ---- 5. Paint: masks, rest positions and normals baked in Cycles, the coat drawn on them in numpy -----------------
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
    pid0 = round(pa[bo.data.loops[p.loop_indices[0]].vertex_index].value)
    for li in p.loop_indices:
        vi = bo.data.loops[li].vertex_index
        a1.data[li].color = (pid0 / NPART, 0, 1, 1); a2.data[li].color = (0, 0, ga[vi].value, 1)
parts = [body, jaw, mouth, bo]
mat = bpy.data.materials.new('hyena'); mat.use_nodes = True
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
ENC = 6.0
imgs = {k: bake_img(k) for k in ('mask', 'mask2', 'pos', 'nrm', 'ao')}
def graph(which):
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which in ('mask', 'mask2'):
        a = N('ShaderNodeAttribute'); a.attribute_name = which; L(a.outputs['Color'], em.inputs[0])
    elif which in ('pos', 'nrm'):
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
dH = P - np.array(H, np.float32)
f = (dH @ np.array(HF, np.float32)) / HK; hx = x / HK; hu = (dH @ np.array(up, np.float32)) / HK
nf = NR @ np.array(HF, np.float32)
EARC = [np.array(hp(-0.1, 0.17 * s, 0.37), np.float32) for s in (1, -1)]
ear = head * np.maximum(*[1 - sstep(0.12 * HK, 0.18 * HK, np.sqrt(((P - c) ** 2).sum(-1))) for c in EARC]) * sstep(0.16, 0.22, hu)
def hashk(k): return np.modf(np.sin(k * 12.9898) * 43758.5453)[0] % 1.0
# Spots: a jittered grid of round dark spots in rest space (so they run on over the seams), sized 0.04-0.07.
CELL = 0.105
q = P / CELL
spots = np.zeros_like(x)
base = np.floor(q)
for dx in (-1, 0, 1):
    for dy in (-1, 0, 1):
        for dz in (-1, 0, 1):
            c = base + np.array((dx, dy, dz), np.float32)
            k = c[..., 0] * 1.0 + c[..., 1] * 57.0 + c[..., 2] * 113.0
            j = np.stack([hashk(k + 0.1), hashk(k + 3.7), hashk(k + 9.3)], -1)
            pt = (c + 0.15 + 0.7 * j) * CELL
            r = 0.022 + 0.024 * hashk(k + 5.5)
            d = np.sqrt(((P - pt) ** 2).sum(-1))
            spots = np.maximum(spots, (1 - sstep(r - 0.008, r + 0.008, d)) * (hashk(k + 7.1) > 0.18))
del q, base
top = np.clip(nz, 0, 1)
theta = np.arctan2(np.abs(x), z - 1.5)  # 0 on the spine, pi under the belly
belly = sstep(1.8, 2.3, theta) * (1 - head) * (1 - leg) * (1 - tail)
# Legs: dark stockings below, a few dark bars above them.
stock = leg * sstep(0.95, 0.55, z)
bars = sstep(0.7, 0.95, leg) * sstep(1.0, 0.85, z) * (np.abs(((z * 6.5 + 0.3 * np.sin(y * 8)) % 1.0) - 0.5) < 0.21) * sstep(0.5, 0.7, z)
# Face: a black muzzle running back under the eyes, dark round the eyes, dark ears.
muzzle = head * sstep(0.3, 0.42, f + 0.25 * np.clip(-hu, 0, 1))
eyedark = np.zeros_like(x)
for c in EYES:
    r = np.sqrt(((P - np.array(c, np.float32)) ** 2).sum(-1))
    eyedark = np.maximum(eyedark, 1 - sstep(0.06 * HK, 0.09 * HK, r))
earout = np.clip(ear * 1.4, 0, 1)
earin = ear * sstep(0.35, 0.7, nf)
tailtip = tail * sstep(0.4, 0.8, -(z - B['Tail3'][0].z) / 0.4 + 0.5)
spotmask = spots * (1 - belly) * sstep(0.85, 1.1, z) * (1 - muzzle) * (1 - ear) * (1 - stock) * (1 - 0.5 * tail)
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t[..., None]) + b * t[..., None]
PALETTES = {
    # The Barrens' and Tanaris' tawny hyena: orange-tan back, a sandier flank, dusky belly, dark brown spots,
    # dark grey-brown stockings and a black muzzle.
    'hyena': dict(back=rgb(138, 70, 30), coat=rgb(198, 118, 52), pale=rgb(170, 140, 108), spot=rgb(52, 30, 20),
                  dark=rgb(48, 40, 38), muzzle=rgb(28, 22, 22), mane=rgb(40, 26, 20), mane_tip=rgb(110, 70, 40),
                  ear_in=rgb(150, 110, 90), eye=rgb(236, 170, 40), nose=rgb(24, 20, 22)),
    # Variant a: Thousand Needles' purple (Pesterhide), magenta back fading to indigo, the spots near black.
    'hyena-variant-a': dict(back=rgb(150, 50, 120), coat=rgb(176, 84, 160), pale=rgb(110, 84, 150), spot=rgb(44, 20, 52),
                  dark=rgb(38, 30, 60), muzzle=rgb(24, 18, 30), mane=rgb(30, 18, 36), mane_tip=rgb(96, 50, 100),
                  ear_in=rgb(140, 90, 140), eye=rgb(240, 200, 60), nose=rgb(22, 18, 26)),
    # Variant b: the Blasted Lands' grey-white (Snickerfang), pale grey with dark grey spots and violet-grey stockings.
    'hyena-variant-b': dict(back=rgb(170, 170, 176), coat=rgb(214, 212, 214), pale=rgb(196, 196, 204), spot=rgb(52, 50, 58),
                  dark=rgb(70, 66, 82), muzzle=rgb(34, 32, 38), mane=rgb(40, 38, 44), mane_tip=rgb(130, 128, 136),
                  ear_in=rgb(150, 140, 150), eye=rgb(230, 190, 60), nose=rgb(26, 24, 28)),
}
COMMON = dict(fang=rgb(244, 242, 232), fang_root=rgb(210, 196, 160), gum=rgb(110, 26, 34), pupil=rgb(10, 8, 6),
              claw=rgb(22, 20, 24), claw_tip=rgb(120, 118, 126))
def paint(Pl):
    Pl = {**COMMON, **Pl}
    coat = mix(Pl['coat'], Pl['back'], sstep(0.2, 0.9, top) * 0.85 * (1 - head * 0.5))
    coat = mix(coat, Pl['pale'], np.clip(belly + sstep(0.1, -0.5, nz) * 0.5 * (1 - head) * (1 - leg), 0, 1))
    coat = mix(coat, Pl['spot'], spotmask * 0.92)
    coat = mix(coat, Pl['dark'], np.clip(stock + bars * 0.85, 0, 1))
    coat = mix(coat, Pl['muzzle'], np.clip(muzzle + eyedark * 0.7 * head, 0, 1))
    coat = mix(coat, Pl['muzzle'], earout * 0.85)
    coat = mix(coat, Pl['ear_in'], sstep(0.3, 0.7, earin) * 0.8)
    coat = mix(coat, Pl['mane'], np.clip(tailtip, 0, 1))
    col = coat.copy()
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(CLAW), mix(Pl['claw'] + 0 * col, Pl['claw_tip'] + 0 * col, sstep(0.6, 1.0, grad)), col)
    col = np.where(sel(TOOTH), mix(Pl['fang_root'] + 0 * col, Pl['fang'] + 0 * col, sstep(0.0, 0.35, grad)), col)
    col = np.where(sel(GUM), Pl['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), mix(Pl['nose'] + 0 * col, Pl['nose'] * 2.5 + 0.08 + 0 * col, sstep(0.6, 1.0, grad)), col)
    eye = mix(Pl['eye'] + 0 * col, Pl['pupil'] + 0 * col, sstep(0.88, 0.94, grad))
    col = np.where(sel(EYE), eye, col)
    col = np.where(sel(JAWFUR), Pl['muzzle'] * np.ones_like(col), col)
    col = np.where(sel(MANE), mix(Pl['mane'] + 0 * col, Pl['mane_tip'] + 0 * col, sstep(0.5, 1.0, grad)), col)
    shade = np.where(sel(EYE) | sel(TOOTH) | sel(NOSE), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, Pl in PALETTES.items(): save(paint(Pl), f'{OUT}/{k}_texture.png')

# ---- The game's material: the hyena's atlas, matte -------------------------------------------------------------------
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/{os.environ.get("PALETTE", "hyena")}_texture.png'); it.image.name = 'hyena_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    for k in ('mask', 'mask2'): o.data.color_attributes.remove(o.data.color_attributes[k])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/hyena.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/hyena.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/hyena.glb')
