# Builds the plainstrider (models/strider source GLB) in Blender, headless, on the rig of Quaternius's Velociraptor
# (Animated Dinosaurs pack, CC0; dinosaurs/Blends/Velociraptor.blend on the models branch). Neither KayKit nor any of
# the packs has a big flightless bird, and the velociraptor is the one two-legged rig with a neck, a tail and IK legs
# (see mobs/strider/reference-brief.md on the models branch). Its armature, leg IK and every clip are kept (renamed
# Idle, Walk, Run, Jump, Bite, Death); the bones are moved to a strider's shape (the neck stood up and lengthened, the
# little arms laid along the flanks as wings, the legs drawn in under the body), a Jaw bone is added, and new Peck and
# Hit clips are keyed. The pack's mesh is set aside.
#
# What sells a plainstrider of the old world at phone distance:
# - a big round egg of a body on long thin legs, a short dark tuft of a tail and stubby dark wings with a pale spur;
# - a long thick bare neck stood up from the chest, red at the throat fading to blue, a dark spiky mane down its back;
# - a cassowary's head: a tall rounded casque like a helmet from the brow back over the skull, a deep hooked beak, a
#   small orange eye under the casque, a fringe of black quills at the back of the head;
# - the shins banded light and dark, big three-toed feet with pale claws;
# - smooth: the body, neck and legs grown from metaballs into one surface, skinned with bone-heat weights; the body
#   painted with big overlapping feather plates and a dark shaggy fringe of thick feathers round its lower edge.
#
#   pip install bpy pillow numpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/strider.py <Velociraptor.blend> <out dir>
#
# Writes <out>/strider.glb, strider.blend, strider_texture.png (slate grey, red and blue neck, blue casque: as the
# Barrens' and Mulgore's) and the palettes beside it: strider-variant-a_texture.png (white with dark spots, as the
# fleeting striders) and strider-variant-b_texture.png (rose pink, as the Mulgore rares).
import bpy, bmesh, math, sys, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)
V = Vector
bpy.ops.wm.open_mainfile(filepath=SRC)
for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o)
scene = bpy.context.scene
rig = bpy.data.objects['Armature']; rig.name = 'Strider_Rig'; rig.data.name = 'Strider_Rig'
raptor = bpy.data.objects['Velociraptor']
NAMES = {'Velociraptor_Idle': 'Idle', 'Velociraptor_Walk': 'Walk', 'Velociraptor_Run': 'Run', 'Velociraptor_Jump': 'Jump',
         'Velociraptor_Attack': 'Bite', 'Velociraptor_Death': 'Death'}
for a in bpy.data.actions:
    if a.name in NAMES: a.name = NAMES[a.name]
    a.use_fake_user = True
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
for c in raptor.users_collection: c.objects.unlink(raptor)
removed.objects.link(raptor); removed.hide_render = removed.hide_viewport = True

# ---- 1. The bones moved to a strider's shape (edit mode: every clip's rotations stay relative to the new rest) ----
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
EB = rig.data.edit_bones
def setb(name, h, t):
    eb = EB[name]; z = eb.z_axis.copy(); eb.use_connect = False
    eb.head = V(h); eb.tail = V(t); eb.align_roll(z)
for eb in EB: eb.use_connect = False
setb('Torso', (0, -1.17, 3.24), (0, -2.35, 3.9))
setb('Shoulders', (0, -2.35, 3.9), (0, -2.7, 4.5))
NT = V((0, -3.02, 6.5))  # (the neck's top: stood up and lengthened, long enough to read from the game's high camera)
setb('Neck', (0, -2.7, 4.5), NT)
setb('Head', NT, NT + V((0, -1.2, -0.09)))
for s, sd in ((1, '.L'), (-1, '.R')):
    # The little arms laid back along the flanks: the wings.
    setb('FrontLeg' + sd, (0.3 * s, -2.0, 3.75), (0.72 * s, -2.0, 3.75))
    setb('FrontUpLeg' + sd, (0.72 * s, -2.0, 3.75), (0.86 * s, -1.4, 3.66))
    setb('FrontLowLeg' + sd, (0.86 * s, -1.4, 3.66), (0.9 * s, -0.9, 3.5))
    setb('FrontFoot' + sd, (0.9 * s, -0.9, 3.5), (0.9 * s, -0.6, 3.4))
    # The legs drawn in under the body, the backward joint (the ankle) raised.
    setb('BackLeg' + sd, (0.23 * s, -0.13, 3.03), (0.62 * s, -0.13, 3.03))
    setb('BackUpLeg' + sd, (0.62 * s, -0.13, 3.03), (0.66 * s, 0.48, 1.62))
    setb('BackLowLeg' + sd, (0.66 * s, 0.48, 1.62), (0.68 * s, 0.26, 0.09))
    setb('BackFoot' + sd, (0.68 * s, 0.26, 0.09), (0.68 * s, -0.74, 0.09))
# Connections restored where the bones still meet.
for eb in EB:
    if eb.parent and (eb.head - eb.parent.tail).length < 1e-4 and not eb.name.startswith('BackFoot'): eb.use_connect = True
HINGE = NT + V((0, -0.06, -0.16)) * 1.42
jb = EB.new('Jaw'); jb.head = HINGE; jb.tail = HINGE + V((0, -1.0, -0.12)); jb.roll = 0; jb.parent = EB['Head']; jb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}

# The head's frame: forward (-Y), out to his left (+X), up.
H0 = B['Head'][0]; FWD = V((0, -1, 0)); SIDE = V((1, 0, 0)); UP = V((0, 0, 1))
HK = 1.42  # (the head drawn big: the old world's striders are all beak and casque)
def hp(s, x, z): return H0 + (FWD * s + SIDE * x + UP * z) * HK
def hf(p): q = (p - H0) / HK; return q.dot(FWD), q.dot(SIDE), q.dot(UP)

# ---- 2. Body, neck and legs: metaballs, so the forms run smoothly into one another ----
def family(name, res):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def along(d): return V((0, 1, 0)).rotation_difference(d)
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, stiff=2.0, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = V(c); e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5):
    a, b = V(a), V(b)
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t)
def path(mb, pts, radii, n=12):
    """Blobs along a Catmull-Rom curve through pts (smooth bends: the neck's S)."""
    P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    for j in range(n):
        u = j / (n - 1) * (len(pts) - 1); i = min(int(u), len(pts) - 2); t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        c = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
        blob(mb, c, radii[i] * (1 - t) + radii[i + 1] * t)

mb, mbo = family('StriderBody', 0.07)
TILT = Quaternion((1, 0, 0), math.radians(14))  # (the egg tipped up at the chest)
blob(mb, (0, -1.15, 3.6), 0.95, 0.92, 1.62, 1.0, rot=TILT)      # the egg of the body
blob(mb, (0, -2.05, 3.95), 0.78, 0.98, 1.0, 1.05)                # the chest, round and high
blob(mb, (0, 0.25, 3.62), 0.72, 0.95, 1.0, 0.95)                 # the rump
blob(mb, (0, -1.0, 2.95), 0.62, 1.05, 1.45, 0.7)                 # the belly's underside
# The neck: thick, rising from the high chest with a gentle S, narrowing under the head.
path(mb, [(0, -2.45, 4.2), (0, -2.74, 4.85), (0, -2.84, 5.55), (0, -2.95, 6.2), (0, -3.02, 6.52)], [0.46, 0.35, 0.28, 0.26, 0.26], 14)
for s in (1, -1):
    # The thighs: feathered drumsticks under the body's sides.
    hip = B['BackUpLeg' + ('.L' if s > 0 else '.R')][0]
    blob(mb, hip + V((0.02 * s, 0.05, -0.15)), 0.5, 0.75, 0.95, 1.25)
    # The shin, long and lean, down and back to the backward joint (the ankle).
    up_h, up_t = B['BackUpLeg' + ('.L' if s > 0 else '.R')]
    lo_h, lo_t = B['BackLowLeg' + ('.L' if s > 0 else '.R')]
    tube(mb, up_h.lerp(up_t, 0.35), up_t, 0.24, 0.15, 7)
    blob(mb, up_t + V((0, 0.03, 0)), 0.19)                                       # the ankle's knob
    tube(mb, lo_h, lo_t + V((0, 0, 0.06)), 0.15, 0.13, 8)                         # the tarsus, down to the foot
    # The foot: a pad and three long toes forward, a short one back.
    f0 = lo_t + V((0, -0.05, 0.05))
    blob(mb, f0, 0.2, 1.0, 1.1, 0.7)
    for ang, L in ((-0.42, 0.78), (0.0, 0.95), (0.42, 0.78)):
        dx = math.sin(ang); dvec = V((dx, -math.cos(ang), 0)).normalized()
        tube(mb, f0 + V((0, 0, -0.01)), f0 + dvec * L + V((0, 0, -0.03)), 0.12, 0.075, 6)
    tube(mb, f0, f0 + V((0, 0.36, 0.02)), 0.1, 0.07, 3)
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = name
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
def tidy(o, voxel, smooth, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    if smooth:
        m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.6; m.iterations = smooth
        bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
body = to_mesh(mbo, 'Strider_Body'); bpy.data.objects.remove(mbo)
tidy(body, 0.045, 4, 0.06)
print('BODY tris', tris(body))

# ---- 3. The head: a skull, a deep hooked beak and a tall casque, fused (voxel remesh) into one smooth surface ----
MOUTH = -0.13  # (the mouth line's height in the head's frame, rising slightly towards the back)
def mouth(s): return MOUTH + 0.05 * max(0.0, 0.2 - s)
def eblob(c, r, pitch=0.0, yaw=0.0, roll=0.0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
    o = bpy.context.active_object
    FR = Matrix((FWD, SIDE, UP)).transposed().to_4x4()
    o.matrix_world = (Matrix.Translation(hp(*c)) @ Matrix.Scale(HK, 4) @ FR @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'Y')
                      @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Diagonal((r[0], r[1], r[2], 1)))
    return o
def fuse(name, blobs, keep_above, ratio, voxel=0.022, smooth=10):
    for o in bpy.data.objects: o.select_set(False)
    for o in blobs: o.select_set(True)
    bpy.context.view_layer.objects.active = blobs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name; ob.data.name = name
    rm = ob.modifiers.new('Remesh', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = ob.modifiers.new('Smooth', 'SMOOTH'); sm.factor = 0.8; sm.iterations = smooth
    bpy.ops.object.modifier_apply(modifier=sm.name)
    if keep_above is not None:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        off = 0.0 if keep_above else -0.025
        co = hp(0, 0, MOUTH + off); no = (UP + FWD * 0.06).normalized()
        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no,
                                   clear_inner=keep_above, clear_outer=not keep_above)
        edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
        if edges: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bm.to_mesh(ob.data); bm.free()
    dm = ob.modifiers.new('Decimate', 'DECIMATE'); dm.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=dm.name)
    for p in ob.data.polygons: p.use_smooth = True
    return ob

sk = [eblob((0.02, 0, 0.04), (0.36, 0.27, 0.3)),                     # the cranium
      eblob((-0.18, 0, -0.04), (0.24, 0.24, 0.26)),                   # the back of the skull, into the neck
      eblob((0.28, 0, -0.02), (0.3, 0.24, 0.24)),                     # the cheeks, at the beak's root
      eblob((0.5, 0, 0.02), (0.38, 0.2, 0.3), pitch=8),               # the upper beak: deep...
      eblob((0.78, 0, -0.07), (0.26, 0.145, 0.23), pitch=28),         # ...narrowing, the ridge curving down...
      eblob((0.95, 0, -0.24), (0.11, 0.085, 0.19), pitch=62),         # ...to a hook curling down past the lower beak
      eblob((0.12, 0, 0.34), (0.38, 0.15, 0.27), pitch=-16),           # the casque: one tall smooth helmet from the beak's root back over the crown
      eblob((0.4, 0, 0.2), (0.26, 0.15, 0.2), pitch=-40)]             # (its front rising steeply off the beak)
skull = fuse('Strider_Head', sk, True, 0.11, voxel=0.028, smooth=14)
jw = [eblob((0.4, 0, -0.2), (0.38, 0.2, 0.1), pitch=3),
      eblob((0.7, 0, -0.23), (0.24, 0.12, 0.075), pitch=10),
      eblob((0.05, 0, -0.18), (0.26, 0.24, 0.14))]
jaw = fuse('Strider_Jaw', jw, False, 0.16, voxel=0.028)
for o in (skull, jaw): print('HEAD tris', o.name, tris(o))

# ---- 4. Skin: bone-heat weights on the body; the head and jaw ride their bones ----
DEFORM = {'Hips', 'Torso', 'Shoulders', 'Neck', 'Head', 'Back', 'Tail1'} | {f'{b}{sd}' for b in ('BackLeg', 'BackUpLeg', 'BackLowLeg', 'BackFoot') for sd in ('.L', '.R')}
keep = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in DEFORM
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = keep[b.name]
if not body.vertex_groups: raise SystemExit('bone heat failed')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4); o.modifiers.new('Armature', 'ARMATURE').object = rig
rigid(skull, 'Head'); rigid(jaw, 'Jaw')
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
def dom(v): return gname[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
kd = KDTree(len(me.vertices))
for v in me.vertices: kd.insert(v.co, v.index)
kd.balance()
def near_w(p, k=4):
    """A point's weights: the body's, blended from the nearest few verts (the parts ride the skin under them)."""
    acc = {}
    for co, i, d in kd.find_n(p, k):
        for g in me.vertices[i].groups: acc[gname[g.group]] = acc.get(gname[g.group], 0) + g.weight / max(d, 1e-3)
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; t = sum(w for _, w in best)
    return [(n, w / t) for n, w in best]
bm0 = bmesh.new(); bm0.from_mesh(me); bvh = BVHTree.FromBMesh(bm0)
sbm = bmesh.new(); sbm.from_mesh(skull.data); sbvh = BVHTree.FromBMesh(sbm)
def cast(o, d, tree=None):
    hit, n, fi, _ = (tree or bvh).ray_cast(V(o), V(d).normalized())
    return (hit, n) if hit is not None else None

# ---- 5. The parts: feathers (thick blades), quills, claws, the eyes, the wattle locks ----
SKIN, NECK, LEG, CLAW, BEAK, CASQUE, FEATHER, EYE, MOUTHP, FACE, SPUR = range(11)
NPART = 15.0
class Part:
    def __init__(self, name): self.name, self.verts, self.faces, self.wts, self.pid, self.g = name, [], [], [], [], []
    def _v(self, p, w, pid, g): self.verts.append(V(p)); self.wts.append(w); self.pid.append(pid); self.g.append(g); return len(self.verts) - 1
    def blade(self, root, d, side, L, W, t, w, pid=FEATHER, curl=0.15, prof=(0.6, 1.0, 0.8, 0.45, 0.0)):
        """A thick feather or quill: a flattened diamond section, widest near the root, to a point; curling by curl."""
        d = V(d).normalized(); side = (V(side) - d * V(side).dot(d)).normalized(); n = d.cross(side)
        st = np.linspace(0, 1, len(prof)); rings = []
        for s, p in zip(st, prof):
            c = V(root) + d * L * s + n * (curl * L * s * s)
            hw, th = max(W / 2 * p, 0.006), max(t / 2 * (1 - 0.6 * s) * max(p, 0.25), 0.005)
            ww = w(s) if callable(w) else w
            rings.append([self._v(c + side * (hw * a) + n * (th * b), ww, pid, s)
                          for a, b in ((-1, 0), (-0.4, 0.9), (0.4, 0.9), (1, 0), (0.4, -0.9), (-0.4, -0.9))])
        for a, b in zip(rings, rings[1:]):
            for i in range(6): j = (i + 1) % 6; self.faces.append((a[i], a[j], b[j], b[i]))
        self.faces.append(tuple(reversed(rings[0])))
    def cone(self, pts, radii, w, pid, sides=8):
        rings = []
        for i, (p, r) in enumerate(zip(pts, radii)):
            d = (V(pts[min(i + 1, len(pts) - 1)]) - V(pts[max(i - 1, 0)])).normalized()
            a = d.cross(V((0, 0, 1))) if abs(d.z) < 0.9 else d.cross(V((1, 0, 0))); a.normalize(); b = d.cross(a)
            rings.append([self._v(V(p) + (a * math.cos(2 * math.pi * k / sides) + b * math.sin(2 * math.pi * k / sides)) * max(r, 0.004), w, pid, i / (len(pts) - 1)) for k in range(sides)])
        for a, b in zip(rings, rings[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        self.faces.append(tuple(reversed(rings[0])))
    def ball(self, c, r, w, pid, sq=(1, 1, 1), seg=12, ring=8):
        c = V(c); st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self._v(c + V((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])), w, pid, i / ring)
        top = self._v(c + V((0, 0, r * sq[2])), w, pid, 0.0); bot = self._v(c - V((0, 0, r * sq[2])), w, pid, 1.0)
        for i in range(ring - 2):
            for j in range(seg):
                a = st + i * seg + j; b = st + i * seg + (j + 1) % seg; self.faces.append((a, b, b + seg, a + seg))
        for j in range(seg):
            self.faces.append((top, st + (j + 1) % seg, st + j)); l = st + (ring - 2) * seg; self.faces.append((bot, l + j, l + (j + 1) % seg))
    def build(self):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces); m.validate()
        o = bpy.data.objects.new(self.name, m); scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, w in ws: (o.vertex_groups.get(g) or o.vertex_groups.new(name=g)).add([vi], w, 'REPLACE')
        a = m.attributes.new('pid', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.pid])
        a = m.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.g])
        o.parent = rig; o.modifiers.new('Armature', 'ARMATURE').object = rig
        bmx = bmesh.new(); bmx.from_mesh(m); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(m); bmx.free()
        for p in m.polygons: p.use_smooth = True
        return o

WH = [('Head', 1.0)]
bits = Part('Strider_Feathers')
def on_body(p, d):
    """Where a ray from p (outside) along d meets the body; or None."""
    h = cast(p, d); return h[0] if h else None
# The fringe: a ring of thick dark feathers hanging round the body's lower edge, longer and shaggier at the back.
for k in range(32):
    a = 2 * math.pi * k / 32 + R.uniform(-0.05, 0.05)
    o = V((math.cos(a) * 3.0, -1.0 + math.sin(a) * 4.0, 3.15))
    c = V((0, -1.0, 3.15)); p = on_body(o, c - o)
    if p is None: continue
    back = max(0.0, math.sin(a))  # (1 at the back)
    if -math.sin(a) > 0.7: continue  # (none on the chest's front: the neck rises there)
    out = (p - c); out.z = 0; out.normalize()
    d = (out * 0.22 + V((0, 0.5 * back, -1))).normalized()
    bits.blade(p - out * 0.06 + V((0, 0, 0.14)), d, out.cross(V((0, 0, 1))), 0.6 + 0.3 * back + R.uniform(-0.06, 0.06), 0.42, 0.08,
               near_w(p), FEATHER, curl=0.18)
# The tail: a short dark tuft at the rump, fanned up and back, then drooping.
tail0 = on_body(V((0, 2.5, 3.9)), V((0, -1, 0))) or V((0, 1.0, 3.8))
for k in range(9):
    fan = (k - 4) / 4
    d = V((fan * 0.5, 1.0, -0.15 - abs(fan) * 0.25)).normalized()
    bits.blade(tail0 + V((fan * 0.25, -0.15, 0.1 - abs(fan) * 0.12)), d, V((1, 0, 0)), 0.95 - abs(fan) * 0.2 + R.uniform(-0.05, 0.05), 0.42, 0.1,
               [('Tail1', 0.6), ('Back', 0.4)], FEATHER, curl=-0.35)
# The wings: stubby, dark, a few blades laid back along each flank from the shoulder, a pale spur at the wrist.
for s, sd in ((1, '.L'), (-1, '.R')):
    sh = on_body(V((2.5 * s, -2.05, 3.85)), V((-s, 0, 0))) or V((0.85 * s, -2.05, 3.85))
    for k, (dz, L) in enumerate(((0.12, 1.15), (-0.05, 1.3), (-0.22, 1.2), (-0.38, 0.95))):
        d = V((0.12 * s, 1.0, -0.3 - 0.12 * k)).normalized()
        root = sh + V((0.1 * s, 0.05 * k, dz))
        bits.blade(root, d, V((0, 0, 1)), L, 0.36, 0.1, near_w(root), FEATHER, curl=0.0)
    sp = sh + V((0.14 * s, 0.1, -0.05))
    bits.cone([sp, sp + V((0.1 * s, 0.2, -0.1)), sp + V((0.12 * s, 0.4, -0.24))], [0.085, 0.055, 0.0], near_w(sh), SPUR, sides=8)
# The mane: a row of dark quills down the back of the neck, from the head to the shoulders.
nb = [V((0, -2.62, 4.45)), V((0, -2.78, 5.1)), V((0, -2.88, 5.8)), V((0, -2.98, 6.42))]
for k in range(14):
    t = k / 13
    c = nb[0].lerp(nb[-1], t) if t < 1 else nb[-1]
    p = on_body(c, V((0, 1, 0)))  # (from inside the neck out through its back)
    if p is None or t < 0.12: continue
    for side in (-1, 1):
        d = V((side * 0.18, 1.0, -0.15 - 0.45 * (1 - t))).normalized()
        bits.blade(p + V((side * 0.05, -0.04, 0)), d, V((0, 0, 1)), 0.42 - 0.1 * t + R.uniform(-0.04, 0.04), 0.13, 0.06, near_w(p), FEATHER, curl=-0.2)
# The quill crest: a fringe of black quills at the back of the head, under the casque, swept back.
for k in range(9):
    a = (k - 4) / 4
    root = hp(-0.2, a * 0.2, 0.18 - abs(a) * 0.12)
    d = V((a * 0.5, 1.0, 0.3 - abs(a) * 0.3)).normalized()
    bits.blade(root, d, V((0, 0, 1)), 0.55 - abs(a) * 0.15, 0.13, 0.07, WH, FEATHER, curl=-0.1)
# The wattle locks: two long dark strands hanging from behind the jaw down the neck's sides.
for s in (1, -1):
    r0 = hp(-0.12, s * 0.2, -0.1)
    pts = [r0, r0 + V((0.06 * s, 0.1, -0.3)), r0 + V((0.1 * s, 0.16, -0.62)), r0 + V((0.11 * s, 0.2, -0.85))]
    bits.cone(pts, [0.07, 0.055, 0.035, 0.0], [('Head', 0.5), ('Neck', 0.5)], FEATHER, sides=7)
# Claws: a pale hook at each toe's tip.
for s, sd in ((1, '.L'), (-1, '.R')):
    f0 = B['BackLowLeg' + sd][1] + V((0, -0.05, 0.05))
    for ang, L in ((-0.42, 0.78), (0.0, 0.95), (0.42, 0.78)):
        dvec = V((math.sin(ang), -math.cos(ang), 0)).normalized()
        tip = f0 + dvec * (L + 0.02) + V((0, 0, -0.02))
        bits.cone([tip - dvec * 0.06, tip + dvec * 0.12 + V((0, 0, -0.02)), tip + dvec * 0.24 + V((0, 0, -0.08))], [0.07, 0.05, 0.0], [('BackFoot' + sd, 1.0)], CLAW, sides=7)
    bits.cone([f0 + V((0, 0.36, 0.02)), f0 + V((0, 0.5, -0.02)), f0 + V((0, 0.58, -0.07))], [0.05, 0.035, 0.0], [('BackFoot' + sd, 1.0)], CLAW, sides=6)
# The eyes: small and orange, set under the casque's brow.
for s in (1, -1):
    h = cast(hp(0.16, s * 0.8, 0.07), V((-s, 0, 0)), sbvh)
    e = (h[0] if h else hp(0.16, s * 0.24, 0.07)) - V((s * 0.025, 0, 0))
    bits.ball(e, 0.085, WH, EYE, sq=(0.7, 1.15, 0.9), seg=12, ring=8)
fe = bits.build()
print('PARTS tris', tris(fe))

if STAGE == 'shape':
    rig.scale = (0.3, 0.3, 0.3)
    parts = [body, skull, jaw, fe]
    for o in bpy.data.objects: o.select_set(o == rig or o in parts)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/strider.glb', export_format='GLB', use_selection=True, export_animation_mode='ACTIONS')
    sys.exit(0)

# ---- 6. Paint: masks baked in Cycles, the palettes laid on them in numpy ----
# mask: R = part, G and B per part (the body: underside, fringe shade; the neck: throat, head-ward; the legs: height,
# for the bands; feathers and claws: root to tip; the head: casque and face, by where each point sits).
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
NB0, NB1 = V((0, -2.5, 4.25)), B['Head'][0]
NAX = (NB1 - NB0).normalized()
def body_mask(co, n, b):
    if b.startswith(('BackLowLeg', 'BackFoot')) or (b.startswith('BackUpLeg') and co.z < 2.35):
        return (LEG, co.z / 6.0, ss(2.4, 1.9, co.z))  # (B: 1 below the thigh's feathers)
    t = (co - NB0).dot(NAX) / (NB1 - NB0).length
    rad = (co - (NB0 + NAX * (co - NB0).dot(NAX))).length
    if t > 0.0 and rad < 0.62 and co.z > 4.15:
        front = max(0.0, -n.y)  # (the throat faces forward)
        return (NECK, front, max(0.0, min(1.0, t)))
    under = ss(-0.1, -0.8, n.z)
    return (SKIN, under, ss(3.3, 2.6, co.z))
def head_mask(co, n, jawpart):
    s_, x, z = hf(co)
    if jawpart:
        if n.dot(UP) > 0.55 and z > -0.26: return (MOUTHP, 0, 0)
        return (BEAK if s_ > 0.12 else FACE, ss(0.15, 1.0, s_), 0)
    if z < mouth(s_) + 0.015 and n.dot(UP) < -0.6: return (MOUTHP, 0, 0)
    casque = z > 0.15 + 0.14 * ss(0.3, 0.6, s_) and s_ < 0.66  # (above the eye, back from the beak's ridge)
    if casque: return (CASQUE, ss(0.15, 0.6, z), 0)
    if s_ > 0.3: return (BEAK, ss(0.3, 1.1, s_), 0)
    return (FACE, ss(0.35, 0.05, s_), 0)
def write_mask(o, fn):
    """Per corner; the part id one per face (the face's most common), so no face blends two ids into a third."""
    at = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        vals = [fn(o.data.vertices[o.data.loops[li].vertex_index], p) for li in p.loop_indices]
        ids = [v[0] for v in vals]; pid = max(set(ids), key=ids.count)
        for li, (_, g, h) in zip(p.loop_indices, vals): at.data[li].color = (pid / NPART, g, h, 1)
write_mask(body, lambda v, p: body_mask(v.co, v.normal, dom(v)))
write_mask(skull, lambda v, p: head_mask(v.co, v.normal, False))
write_mask(jaw, lambda v, p: head_mask(v.co, v.normal, True))
pa = fe.data.attributes['pid'].data; ga = fe.data.attributes['grad'].data
write_mask(fe, lambda v, p: (round(pa[v.index].value), ga[v.index].value, 0))

parts = [body, skull, jaw, fe]
mat = bpy.data.materials.new('strider'); mat.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat)
for o in bpy.data.objects: o.select_set(o in parts)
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
def graph(which):
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    else:
        # R: the feather plates (a Voronoi's distance to its cells' edges, cells stretched along the body); G: soft
        # noise for painted mottling; B: spots (for the spotted palette).
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.35, 0.85, 1.25); L(tc.outputs['Object'], mp.inputs['Vector'])
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.9
        L(mp.outputs['Vector'], vo.inputs['Vector']); L(vo.outputs['Distance'], comb.inputs[0])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 3
        L(tc.outputs['Object'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[1])
        sp = N('ShaderNodeTexVoronoi'); sp.inputs['Scale'].default_value = 3.2; sp.inputs['Randomness'].default_value = 0.85
        L(tc.outputs['Object'], sp.inputs['Vector']); L(sp.outputs['Distance'], comb.inputs[2])
        L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail'):
    graph(which); bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, AO = px('mask'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); G = M[..., 1:2]; Hh = M[..., 2:3]
plate = np.clip(D[..., 0:1] / 0.13, 0, 1)   # (0 on a plate's edge, 1 inside)
mott = (D[..., 1:2] - 0.5) * 2
spot = (D[..., 2:3] < 0.16).astype(np.float32)
ao = (0.45 + 0.55 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # The wild plains' (as the Barrens' and Mulgore's adults): slate grey with a green cast, the throat red fading to
    # blue down the neck, a pale blue casque, a slate beak, grey-green legs banded dark, near-black feathers.
    'strider': dict(body=rgb(118, 124, 116), body_d=rgb(70, 76, 74), under=rgb(150, 150, 140), throat=rgb(206, 58, 66),
                    neck=rgb(96, 104, 176), nape=rgb(70, 74, 92), face=rgb(196, 70, 84), casque=rgb(132, 176, 222), casque_d=rgb(66, 100, 150),
                    beak=rgb(70, 82, 108), beak_t=rgb(150, 160, 176), leg=rgb(104, 122, 112), band=rgb(42, 52, 50),
                    feather=rgb(30, 32, 38), feather_t=rgb(70, 78, 96), spots=0.0),
    # Variant a (as the fleeting striders): white, dark slate spots, a near-black casque and beak.
    'strider-variant-a': dict(body=rgb(226, 230, 226), body_d=rgb(160, 168, 170), under=rgb(240, 240, 236), throat=rgb(224, 226, 226),
                              neck=rgb(214, 220, 222), nape=rgb(150, 160, 168), face=rgb(200, 208, 212), casque=rgb(64, 72, 84), casque_d=rgb(30, 34, 42),
                              beak=rgb(44, 50, 60), beak_t=rgb(110, 118, 130), leg=rgb(74, 90, 92), band=rgb(30, 38, 42),
                              feather=rgb(34, 44, 48), feather_t=rgb(80, 100, 104), spots=1.0, spot=rgb(70, 84, 100)),
    # Variant b (as Mulgore's rose rares): rose pink, a black casque, a white throat.
    'strider-variant-b': dict(body=rgb(214, 102, 128), body_d=rgb(150, 56, 84), under=rgb(232, 150, 166), throat=rgb(240, 226, 230),
                              neck=rgb(222, 120, 150), nape=rgb(120, 46, 70), face=rgb(236, 196, 206), casque=rgb(54, 54, 66), casque_d=rgb(26, 26, 34),
                              beak=rgb(44, 44, 56), beak_t=rgb(110, 110, 124), leg=rgb(76, 80, 96), band=rgb(32, 32, 42),
                              feather=rgb(30, 26, 34), feather_t=rgb(84, 64, 90), spots=0.0),
}
COMMON = dict(claw=rgb(238, 232, 214), claw_d=rgb(120, 112, 100), eye=rgb(246, 140, 30), mouth=rgb(150, 52, 70), spur=rgb(236, 230, 212))
def paint(P):
    P = {**COMMON, **P}
    sel = lambda k: (pid == k)[..., None]
    col = np.zeros((RES, RES, 3), np.float32)
    # The body: big overlapping feather plates, each lit at its centre and dark at its seam; paler underneath, darker
    # towards the fringe; spots for the spotted palette.
    b = mix(P['body_d'], P['body'], 0.62 + 0.38 * plate ** 0.45)
    b = mix(b, P['under'], np.clip(G, 0, 1) * 0.6)
    b = mix(b, P['body_d'], np.clip(Hh, 0, 1) * 0.5)
    if P['spots']: b = mix(b, P['spot'], spot * 0.9)
    b = b * (1 + 0.06 * mott)
    col = np.where(sel(SKIN), b, col)
    # The neck: bare; the throat (its front) red, fading to blue lower down and round the sides, darker at the nape.
    front = np.clip(G, 0, 1); up_ = np.clip(Hh, 0, 1)
    nk = mix(P['nape'], P['neck'], np.clip(front * 2.2, 0, 1))
    nk = mix(nk, P['throat'], np.clip(front * 1.6 - 0.2, 0, 1) * np.clip(up_ * 1.8 - 0.25, 0, 1))
    if P['spots']: nk = mix(nk, P['spot'], spot * 0.8 * (1 - up_))
    col = np.where(sel(NECK), nk * (1 + 0.05 * mott), col)
    # The legs: banded light and dark round the shins, the thighs' feathers above.
    band = (np.sin(G * 6.0 * 2 * math.pi * 2.6) > 0.25).astype(np.float32) * np.clip(Hh, 0, 1)
    lg = mix(P['leg'], P['band'], band * 0.85)
    lg = mix(P['body_d'], lg, np.clip(Hh * 1.5, 0, 1))
    col = np.where(sel(LEG), lg, col)
    col = np.where(sel(FACE), mix(P['nape'], P['face'], np.clip(G * 1.2, 0, 1)), col)
    col = np.where(sel(CASQUE), mix(P['casque_d'], P['casque'], np.clip(G * 1.4, 0, 1) ** 0.8) * (1 + 0.05 * mott), col)
    col = np.where(sel(BEAK), mix(P['beak'], P['beak_t'], np.clip(G - 0.55, 0, 1) * 1.6), col)
    col = np.where(sel(MOUTHP), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(FEATHER), mix(P['feather'], P['feather_t'], np.clip(G * 1.3 - 0.2, 0, 1) * 0.7), col)
    col = np.where(sel(CLAW), mix(P['claw_d'], P['claw'], np.clip(G * 1.6, 0, 1)), col)
    col = np.where(sel(SPUR), mix(P['claw_d'], P['spur'], np.clip(G * 2, 0, 1)), col)
    eye = mix(P['eye'], rgb(20, 14, 10), (np.abs(G - 0.5) < 0.12).astype(np.float32) * 0)
    col = np.where(sel(EYE), eye, col)
    shade = np.where(sel(EYE), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/strider_texture.png'); it.image.name = 'strider_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 7. Clips: the jaw keyed in the pack's clips; new Peck and Hit ----
A = {a.name: a for a in bpy.data.actions}
def use(act):
    rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
def new_action(name):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data.action = act
    slot = act.slots.new('OBJECT', rig.name); rig.animation_data.action_slot = slot
    return act
jawb = rig.pose.bones['Jaw']; jawb.rotation_mode = 'QUATERNION'
def jaw_keys(act, keys):
    use(act)
    for f, deg in keys:
        jawb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg)); jawb.keyframe_insert('rotation_quaternion', frame=f)
# (which way opens: the jaw bone runs forward and the rotation about its X tips its tail down for a positive angle,
#  checked below against the bone's own axis)
jx = rig.data.bones['Jaw'].matrix_local.to_3x3() @ V((1, 0, 0))
OPEN = 1 if jx.x < 0 else -1
jaw_keys(A['Idle'], [(0, 4 * OPEN), (20, 10 * OPEN), (40, 4 * OPEN), (60, 4 * OPEN)])
jaw_keys(A['Walk'], [(0, 5 * OPEN), (58, 5 * OPEN)])
jaw_keys(A['Run'], [(0, 12 * OPEN), (6, 18 * OPEN), (13, 12 * OPEN)])
jaw_keys(A['Bite'], [(0, 5 * OPEN), (6, 30 * OPEN), (10, 2 * OPEN), (20, 5 * OPEN)])
jaw_keys(A['Death'], [(0, 8 * OPEN), (10, 30 * OPEN), (31, 24 * OPEN)])
CHAIN = ['Hips', 'Torso', 'Shoulders', 'Neck', 'Head']
def pose_world(rots):
    """Each bone turned by a world-space pitch (degrees, + tips forward and down) about its own head, parents first."""
    for n in CHAIN + ['Jaw', 'Tail1', 'Body']:
        pb = rig.pose.bones[n]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
    for n, deg in rots.items():
        if n == 'lift': continue
        pb = rig.pose.bones[n]; h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
        bpy.context.view_layer.update()
def key(f, rots, jaw_deg=4):
    pose_world(rots)
    jawb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(jaw_deg * OPEN))
    for n in CHAIN + ['Jaw', 'Tail1']:
        rig.pose.bones[n].keyframe_insert('rotation_quaternion', frame=f)
# Peck: rears the neck back and up, then stabs forward and down with the beak gaping, snapping shut on the strike
# (frame 14 of 24: tuning.ts clipImpact 0.58), and recovers.
new_action('Peck')
key(0, {}, 4)
key(8, {'Torso': -6, 'Neck': -22, 'Head': 14, 'Tail1': 6}, 14)
key(11, {'Torso': -8, 'Neck': -26, 'Head': 18, 'Tail1': 8}, 30)
key(14, {'Torso': 10, 'Neck': 48, 'Head': -12, 'Tail1': -6}, 2)
key(17, {'Torso': 8, 'Neck': 40, 'Head': -8, 'Tail1': -4}, 6)
key(24, {}, 4)
# Hit: a flinch, the neck jerked back, the beak gaping.
new_action('Hit')
key(0, {}, 4)
key(3, {'Torso': -6, 'Neck': -20, 'Head': 16, 'Tail1': 10}, 26)
key(12, {}, 4)
use(A['Idle'])
for o in parts: o.data.set_sharp_from_angle(angle=math.radians(180))  # (all smooth)

# ---- 8. Export: the rig at the game's scale (about 2 m tall), its meshes and every clip ----
rig.scale = (0.3, 0.3, 0.3)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/strider.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/strider.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_force_sampling=True, export_image_format='AUTO')
print('TRIANGLES', sum(tris(o) for o in parts), [(o.name, tris(o)) for o in parts])
print('CLIPS', sorted(a.name for a in bpy.data.actions), 'BONES', len(rig.data.bones))
