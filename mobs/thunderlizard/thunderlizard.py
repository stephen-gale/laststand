# The thunder lizard, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals bull
# (KayKit has no quadruped, and no pack we hold has a thunder lizard; the kodo took the same road, scripts/blender/kodo.py):
# the bull's armature and all its clips kept, its mesh set aside and a new body grown round the bones from soft blobs
# (metaballs, so the forms run smoothly into one another and the head is one skin with the body, never a stuck-on piece).
# Classic's thunder lizards (Durotar's Thunder Ridge, the Barrens, Desolace) are a rhino crossed with a stegosaur: a
# heavy low barrel of a body arched highest over the middle of the back, short thick bowed legs on round clawed feet, a
# thick tail held out behind with a cluster of spikes at its end, and down the spine a double row of big faceted crystal
# plates, tallest mid-back; the head long, low and wedge-shaped, a great horn on the nose curving back with a lesser one
# behind it, a heavy scowling brow over small pale eyes, spikes sweeping back from the cheeks, and a wide mouth a little
# open on a row of blunt teeth and two tusks jutting up from the lower jaw. Painted on baked masks (one material, the eyes
# a second, glowing one): mottled storm-blue hide with darker cells, a pale belly, jade crystal plates; Durotar's mauve
# (variant a) and the Barrens' red Stormhide with violet crystals (variant b) on the same layout.
#
#   python scripts/blender/thunderlizard.py <Bull.gltf> <out dir>
# writes <out>/thunderlizard.glb, .blend, thunderlizard_texture.png and thunderlizard-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(42)
V = lambda *a: Vector(a)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['AnimalArmature']; rig.name = 'ThunderLizard_Rig'
bull = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'Cow')
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
for a in bpy.data.actions: a.use_fake_user = True
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- 1. Posture: the body let down low on bent legs, the neck dropped so the head is carried low, the tail held out
#      behind and sloping down (baked into the rest) ----------------------------------------------------------------
def turn(name, deg):
    pb = rig.pose.bones[name]; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
DROP = 0.15
feet0 = {n: rig.pose.bones[n].tail.copy() for n in ('FrontLowerLeg.L', 'FrontLowerLeg.R', 'BackLowerLeg.L', 'BackLowerLeg.R')}
rig.pose.bones['Body'].location = rig.pose.bones['Body'].bone.matrix_local.inverted().to_3x3() @ V(0, 0, -DROP)
bpy.context.view_layer.update()
rig.pose.bones['Tail1'].location = rig.pose.bones['Tail1'].bone.matrix_local.inverted().to_3x3() @ V(0, 0.1, -0.6)
bpy.context.view_layer.update()
for n, d in (('Neck1', 22), ('Neck2', 16), ('Neck3', 10), ('Tail2', 10), ('Tail3', 20), ('Tail4', 14), ('Tail5', 6), ('Tail6', -4)): turn(n, d)
# The legs bent back onto the ground (each foot where it stood): turned about X, bone by bone, until the foot is home.
CHAINS = {'FrontLowerLeg.L': ('FrontUpperLeg.L', 'FrontLowerLeg.L'), 'FrontLowerLeg.R': ('FrontUpperLeg.R', 'FrontLowerLeg.R'),
          'BackLowerLeg.L': ('BackLeg.L', 'BackUpperLeg.L', 'BackLowerLeg.L'), 'BackLowerLeg.R': ('BackLeg.R', 'BackUpperLeg.R', 'BackLowerLeg.R')}
for end, chain in CHAINS.items():
    goal = feet0[end]
    for it in range(40):
        for bn in reversed(chain):
            pb = rig.pose.bones[bn]; e = rig.pose.bones[end].tail; h = pb.head
            a = V(0, e.y - h.y, e.z - h.z); b = V(0, goal.y - h.y, goal.z - h.z)
            if a.length < 1e-4 or b.length < 1e-4: continue
            ang = math.atan2(a.y * b.z - a.z * b.y, a.y * b.y + a.z * b.z)
            turn(bn, math.degrees(ang) * 0.5)
    print('FOOT', end, tuple(round(x, 2) for x in rig.pose.bones[end].tail), 'goal', tuple(round(x, 2) for x in goal))
bpy.context.view_layer.objects.active = bull
for m in list(bull.modifiers):
    if m.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
gone = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(gone)
for c in bull.users_collection: c.objects.unlink(bull)
gone.objects.link(bull); gone.hide_viewport = gone.hide_render = True

# The tail drawn out half as long again (the bull's is a switch; a thunder lizard's is a heavy club), and the bull's
# swishing tail calmed in every clip (its rotation keys on the tail bones brought 60% of the way back to rest), so the
# heavy tail sways rather than whips up.
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
for n in ('Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7'):
    b = eb[n]; d = b.tail - b.head; old = b.tail.copy(); b.tail = b.head + d * 1.45; dv = b.tail - old
    for c in b.children_recursive:
        if not c.use_connect: c.head += dv
        c.tail += dv
bpy.ops.object.mode_set(mode='OBJECT')
for act in bpy.data.actions:
    if not act.layers: continue
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        if 'Tail' not in fc.data_path or 'rotation_quaternion' not in fc.data_path: continue
        for kp in fc.keyframe_points:
            rest = 1.0 if fc.array_index == 0 else 0.0
            for attr in ('co', 'handle_left', 'handle_right'):
                v = getattr(kp, attr); v[1] = rest + (v[1] - rest) * 0.4
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
def at(n, t): return B[n][0].lerp(B[n][1], t)
if STAGE == 'bones':
    for n, (h, t) in B.items(): print('%-16s %s %s' % (n, tuple(round(x, 2) for x in h), tuple(round(x, 2) for x in t)))
    sys.exit(0)

# ---- 2. The body: metaballs round the bones --------------------------------------------------------------------------
RES_MB = 0.09
def family(name):
    mb = bpy.data.metaballs.new(name); mb.resolution = RES_MB; mb.render_resolution = RES_MB; mb.threshold = 0.6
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
def along(d): return V(0, 1, 0).rotation_difference(d)

H = B['Head'][0].copy() + V(0, -0.1, 0.05)  # where the skull sits on the neck
F = V(0, -1, -0.32).normalized()  # the head's forward (the snout held down, the horn forward)
X = V(1, 0, 0); U = F.cross(X).normalized()
if U.z < 0: U = -U
HQ = along(F)
HS = 1.45  # (the old world's thunder lizards carry a big rhino's head)
def hp(f, x, u): return H + (F * f + X * x + U * u) * HS
mb, mbo = family('TLBody')
# Trunk: short, deep and heavy (a rhino's barrel, not a crocodile's), standing well up on its legs; the back rising over
# the shoulders and highest over the middle, falling a little to the rump.
blob(mb, V(0, -1.75, 2.35), 1.05, 1.08, 1.0, 1.05)  # chest
blob(mb, V(0, -1.25, 2.95), 0.85, 1.02, 1.2, 0.9)  # over the shoulders
blob(mb, V(0, -0.3, 2.65), 1.1, 1.1, 1.25, 1.05)  # the middle, highest
blob(mb, V(0, 0.0, 2.05), 1.0, 1.12, 1.3, 0.85)  # belly
blob(mb, V(0, 1.3, 2.6), 1.0, 1.06, 1.1, 1.0)  # hips
blob(mb, V(0, 2.05, 2.55), 0.8, 1.0, 1.0, 0.95)  # rump into the tail
for s in (1, -1):
    blob(mb, V(0.72 * s, -1.9, 2.1), 0.68, 0.9, 1.0, 1.15)  # shoulder
    blob(mb, V(0.66 * s, 1.65, 2.2), 0.72, 0.9, 1.1, 1.15)  # haunch
# Neck: short and very thick, running down and forward into the skull.
n0 = B['Neck1'][0] + V(0, 0, -0.15)
for i in range(5):
    t = i / 4; blob(mb, n0.lerp(H + V(0, 0.2, -0.05), t), 0.92 - 0.22 * t, 1.0, 1.0, 1.0)
# Legs: thick pillars, elbows a little out, onto big round feet.
def legs():
    out = []
    for s, side in ((1, '.L'), (-1, '.R')):
        sh = B['FrontUpperLeg' + side]; lo = B['FrontLowerLeg' + side]
        a = V(0.76 * s, sh[0].y, sh[0].z - 0.25); k = V(0.84 * s, sh[1].y + 0.05, 1.05); f = V(0.84 * s, lo[1].y - 0.12, 0.35)
        tube(mb, a, k, 0.6, 0.5, 4); tube(mb, k, f, 0.5, 0.47, 4)
        c = V(0.85 * s, lo[1].y - 0.18, 0.22)
        blob(mb, c, 0.56, 1.05, 1.15, 0.5); out.append((c, 'front', s, k))
        bl, bu, bw = (B[n + side] for n in ('BackLeg', 'BackUpperLeg', 'BackLowerLeg'))
        blob(mb, V(0.72 * s, bl[1].y + 0.15, 1.95), 0.74, 0.85, 1.15, 1.15)  # thigh
        k = V(0.8 * s, bu[1].y - 0.15, 1.1); f = V(0.82 * s, bw[1].y - 0.05, 0.35)
        tube(mb, V(0.74 * s, bl[1].y + 0.25, 1.7), k, 0.58, 0.48, 4); tube(mb, k, f, 0.48, 0.45, 4)
        c = V(0.82 * s, bw[1].y - 0.12, 0.21)
        blob(mb, c, 0.53, 1.05, 1.15, 0.5); out.append((c, 'back', s, k))
    return out
FEET = legs()
# The tail: thick at the root, tapering fast to a spiked club end, held out behind and sloping down.
tp = [V(0, 2.3, 2.65)] + [B[n][1] for n in ('Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7')]
tp[1] = tp[1] + V(0, 0, -0.2)
TAIL_R = [0.66, 0.54, 0.44, 0.36, 0.29, 0.23, 0.18, 0.12]
for i in range(len(tp) - 1):
    for k in range(3):
        t = k / 3; blob(mb, tp[i].lerp(tp[i + 1], t), TAIL_R[i] + (TAIL_R[i + 1] - TAIL_R[i]) * t, 1.0, 1.0, 0.85)
# Head: long, low and wedge-shaped; a heavy scowling brow, broad cheeks, a long snout ending in a blunt nose.
blob(mb, hp(0.05, 0, 0.12), 0.58 * HS, 1.12, 1.1, 0.85, rot=HQ)  # cranium
for s in (1, -1):
    blob(mb, hp(0.15, 0.4 * s, -0.12), 0.38 * HS, 1.0, 1.1, 0.95, rot=HQ)  # cheeks
    blob(mb, hp(0.46, 0.36 * s, 0.33), 0.22 * HS, 1.35, 1.9, 0.7, rot=along((F - U * 0.25).normalized()))  # the brow, sloping down to the front (a scowl)
    blob(mb, hp(0.8, 0.27 * s, -0.16), 0.16 * HS, 1.0, 2.0, 0.7, rot=HQ)  # the lip's edge
blob(mb, hp(0.7, 0, 0.02), 0.44 * HS, 1.05, 1.55, 0.8, rot=HQ)  # snout
blob(mb, hp(1.15, 0, 0.02), 0.33 * HS, 1.08, 1.15, 0.72, rot=HQ)  # nose, blunt and squared
blob(mb, hp(0.95, 0, 0.27), 0.2 * HS, 1.0, 1.5, 0.7, rot=HQ)  # the bridge under the horn
for s in (1, -1):
    blob(mb, hp(1.43, 0.14 * s, 0.12), 0.06 * HS, 1, 1, 1, neg=True)  # nostrils
    blob(mb, hp(0.5, 0.37 * s, 0.15), 0.08 * HS, 1, 1.3, 1, neg=True)  # eye sockets under the brow
# Jaw: long and heavy, a little open; the mouth's dark inside; the tongue.
JAW_OPEN = math.radians(17)
hinge = hp(-0.05, 0, -0.32)
jd = Matrix.Rotation(JAW_OPEN, 3, X) @ F
if jd.z > F.z: jd = Matrix.Rotation(-JAW_OPEN, 3, X) @ F
jb, jbo = family('TLJaw')
blob(jb, hinge + jd * 0.62 * HS, 0.29 * HS, 1.35, 2.2, 0.5, rot=along(jd))
blob(jb, hinge + (jd * 1.08 + U * 0.02) * HS, 0.21 * HS, 1.3, 1.2, 0.55, rot=along(jd))  # the chin
for s in (1, -1): blob(jb, hinge + (jd * 0.12 + X * 0.36 * s) * HS, 0.28 * HS, 1.0, 1.0, 1.0)
mi, mio = family('TLMouth')
md = F.lerp(jd, 0.5).normalized()
blob(mi, hinge + (md * 0.8 + U * 0.08) * HS, 0.28 * HS, 1.15, 2.4, 0.42, rot=along(md))
tg, tgo = family('TLTongue')
blob(tg, hinge + (jd * 0.6 + U * 0.1) * HS, 0.15 * HS, 1.2, 2.0, 0.38, rot=along(jd))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'thunderlizard_body'); jaw = to_mesh(jbo, 'thunderlizard_jaw'); mouth = to_mesh(mio, 'thunderlizard_mouth'); tongue = to_mesh(tgo, 'thunderlizard_tongue')
for o in (mbo, jbo, mio, tgo): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio, smooth=4):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
tidy(body, 0.055, 0.085)
tidy(jaw, 0.04, 0.12)
tidy(mouth, 0.05, 0.12)
tidy(tongue, 0.04, 0.12)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth), 'tongue', tris(tongue))

# ---- 3. Skin: bone-heat weights on the body (the IK and pole targets kept out); jaw, mouth and tongue ride the head --
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK', 'FF'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig
for o in (jaw, mouth, tongue): rigid(o, 'Head')
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
hg = body.vertex_groups.get('Head') or body.vertex_groups.new(name='Head')
for v in me.vertices:  # the skull rides the head bone outright, blending over the neck
    f = (v.co - H).dot(F)
    w = max(0.0, min(1.0, (f + 0.25) / 0.45))
    if w <= 0: continue
    for g in v.groups:
        if gname.get(g.group) != 'Head': g.weight *= (1 - w)
    hg.add([v.index], w, 'ADD')
tg7 = body.vertex_groups.get('Tail7') or body.vertex_groups.new(name='Tail7')
for v in me.vertices:  # the tail drawn past the last bone rides it
    if v.co.y > B['Tail7'][0].y + 0.1:
        for g in v.groups: g.weight *= 0.2
        tg7.add([v.index], 0.8, 'ADD')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
gname = {g.index: g.name for g in body.vertex_groups}

# ---- 4. The parts: crystal plates, horns, spikes, teeth, claws, eyes ------------------------------------------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
def face_weights(fi, hit):
    f = bm0.faces[fi]; acc = {}
    for v in f.verts:
        d = max(1e-4, (v.co - hit).length)
        for g in me.vertices[v.index].groups: acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return [(gname[g], w / tot) for g, w in best]
def cast(o, d):
    hit, n, fi, _ = bvh.ray_cast(o, d.normalized())
    return (hit, n, fi) if hit is not None else None

SKIN, HORN, NAIL, MOUTH, TONGUE, EYE, SHINE, CRYSTAL, TOOTH = range(9)
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def horn(self, base, direction, length, width, side, pid, weights, bend=V(0, 0, 1), bendk=0.0, sides=9, rings=7, flat=1.0):
        """A tapering, curving horn from base along direction, bending towards bend; g runs root to tip."""
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized()
        nrm = direction.cross(side).normalized()
        idx = []; p = base.copy(); d = direction.copy(); step = length / rings
        for r in range(rings + 1):
            t = r / rings; w = width * (1 - t) ** 0.85 if r < rings else 0.0
            ring = []
            side = (side - d * side.dot(d)).normalized(); nrm = d.cross(side).normalized()
            if r < rings:
                for a in range(sides):
                    ang = a * 2 * math.pi / sides
                    ring.append(len(self.verts)); self.verts.append(p + side * math.cos(ang) * w + nrm * math.sin(ang) * w * flat)
                    self.wts.append(weights); self.pid.append(pid); self.g.append(t)
                idx.append(ring)
            else:
                tip = len(self.verts); self.verts.append(p); self.wts.append(weights); self.pid.append(pid); self.g.append(1.0)
            d = (d + bend.normalized() * bendk / rings).normalized(); p = p + d * step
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
                self.verts.append(c + V(math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2]))
                self.wts.append(weights); self.pid.append(pid); self.g.append(0.5)
        top = len(self.verts); self.verts.append(c + V(0, 0, r * sq[2])); bot = top + 1; self.verts.append(c - V(0, 0, r * sq[2]))
        for _ in range(2): self.wts.append(weights); self.pid.append(pid); self.g.append(0.5)
        for i in range(ring - 2):
            for j in range(seg):
                a = st + i * seg + j; b = st + i * seg + (j + 1) % seg
                self.faces.append((a, b, b + seg, a + seg))
        for j in range(seg):
            self.faces.append((top, st + (j + 1) % seg, st + j))
            l = st + (ring - 2) * seg; self.faces.append((bot, l + j, l + (j + 1) % seg))
    def plate(self, base, up, along_, length, width, thick, pid, weights):
        """A faceted crystal plate: a leaf-shaped diamond in section (wide along the body, thin across), base to point."""
        up = up.normalized(); along_ = (along_ - up * along_.dot(up)).normalized(); across = up.cross(along_).normalized()
        st = len(self.verts)
        prof = ((0.0, 0.62), (0.28, 1.0), (0.6, 0.86), (0.84, 0.45))
        for t, w in prof:
            c = base + up * length * t + along_ * length * 0.08 * t
            for v in (along_ * width * w, across * thick * w, -along_ * width * w, -across * thick * w):
                self.verts.append(c + v); self.wts.append(weights); self.pid.append(pid); self.g.append(t)
        tip = len(self.verts); self.verts.append(base + up * length + along_ * length * 0.1)
        self.wts.append(weights); self.pid.append(pid); self.g.append(1.0)
        for r in range(len(prof) - 1):
            for i in range(4):
                j = (i + 1) % 4; self.faces.append((st + r * 4 + i, st + r * 4 + j, st + (r + 1) * 4 + j, st + (r + 1) * 4 + i))
        l = st + (len(prof) - 1) * 4
        for i in range(4): self.faces.append((l + i, l + (i + 1) % 4, tip))
        self.faces.append((st + 3, st + 2, st + 1, st))
    def build(self, smooth=True, material=None):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        m.validate(); o = bpy.data.objects.new(self.name, m); scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, w in ws:
                vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([vi], w, 'REPLACE')
        a = m.attributes.new('pid', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.pid])
        a = m.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.g])
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o.parent = rig
        for p in m.polygons: p.use_smooth = smooth
        return o

HEADW = [('Head', 1.0)]
bits = Part('thunderlizard_bits'); crys = Part('thunderlizard_crystals'); eyes = Part('thunderlizard_eyes')
def onto(p, d):
    """The surface point under p, cast along d from outside."""
    return cast(p - d.normalized() * 2.0, d)
# The crystal plates: a double, staggered row down the spine, tallest over the middle of the back, smaller up the neck
# and down the tail; each leans out a little and back.
def spine_plates():
    n = 0
    for row, s in ((0, 1), (1, -1)):
        y = -2.0 + row * 0.48
        while y < 3.6:
            L = 0.45 + 1.0 * math.exp(-((y + 0.3) / 1.55) ** 2)
            if y > 1.9: L = max(0.2, 0.55 - (y - 1.9) * 0.2)
            h = cast(V(0.2 * s, y, 7.0), V(0, 0, -1))
            if h:
                hit, nrm, fi = h
                up = (V(0, 0, 1) * 0.75 + nrm * 0.25 + V(0.16 * s, 0.12, 0)).normalized()
                crys.plate(hit - up * 0.14 * L, up, V(0, 1, 0), L * 1.2, L * 0.42, L * 0.15, CRYSTAL, face_weights(fi, hit)); n += 1
            y += 1.0 if y < 1.9 else 0.55
    return n
print('PLATES', spine_plates())
# A row of short bony spikes down each side of the neck and over the shoulders (the old world's dark-tipped scutes).
for s in (1, -1):
    for k in range(6):
        y = -3.05 + k * 0.5; x = (0.48 + 0.08 * k) * s
        h = cast(V(x, y, 7.0), V(0, 0, -1))
        if not h: continue
        hit, nrm, fi = h
        d = (nrm * 0.6 + V(0, 0, 0.6) + V(0.3 * s, 0.45, 0)).normalized()
        bits.horn(hit - d * 0.06, d, 0.34 + 0.04 * min(k, 3), 0.11, V(0, 1, 0), NAIL, face_weights(fi, hit), bend=V(0, 1, 0), bendk=0.4, sides=7, rings=4)
# The tail's end: three pairs of spikes fanning out sideways, back and up.
for k, (bn, t) in enumerate((('Tail6', 0.4), ('Tail7', 0.15), ('Tail7', 0.7))):
    c = at(bn, t); d = (B[bn][1] - B[bn][0]).normalized()
    for s in (1, -1):
        out = (X * s * 1.0 + V(0, 0, 1) * 0.55 + d * 0.5).normalized()
        h = onto(c + out * 0.05, -out)
        if h: bits.horn(h[0] - out * 0.05, out, 0.62 - 0.1 * k, 0.1, d, HORN, face_weights(h[2], h[0]), bend=d, bendk=0.5, sides=7, rings=5)
# The great nose horn, curving up and back, and a lesser one behind it; and two short spikes sweeping back from each
# cheek (the frill of the old world's thunder lizards).
h = onto(hp(1.1, 0, 0.4), -U)
if h: bits.horn(h[0] - U * 0.08, U * 1.0 + F * 0.42, 1.15 * HS, 0.26 * HS, X, HORN, HEADW, bend=-F, bendk=1.05)
h = onto(hp(0.72, 0, 0.45), -U)
if h: bits.horn(h[0] - U * 0.06, U * 1.0 + F * 0.15, 0.38 * HS, 0.14 * HS, X, HORN, HEADW, bend=-F, bendk=0.6)
for s in (1, -1):
    for f_, u_, L in ((-0.02, 0.05, 0.55), (0.08, -0.22, 0.42)):
        d = (-F * 1.0 + X * s * 0.55 + U * 0.15).normalized()
        h = onto(hp(f_, 0.5 * s, u_), -(X * s))
        if h: bits.horn(h[0] - X * s * 0.06, d, L * HS, 0.1 * HS, U, HORN, HEADW, bend=-X * s, bendk=0.3, sides=7, rings=5)
# Teeth: blunt pegs hanging from the upper lip, and two tusks jutting up from the front of the lower jaw.
for s in (1, -1):
    for i in range(5):
        f_ = 0.42 + i * 0.16; x_ = (0.3 - 0.035 * i) * s
        h = onto(hp(f_, x_, -0.9), U)  # (the underside of the upper lip)
        if h: bits.horn(h[0] + U * 0.05, -U + F * 0.12 + X * s * 0.1, (0.26 - 0.02 * i) * HS, 0.065 * HS, F, TOOTH, HEADW, sides=6, rings=3)
    bits.horn(hinge + (jd * 1.0 + X * 0.33 * s + U * 0.02) * HS, (U * 1.0 + F * 0.15 + X * s * 0.35), 0.55 * HS, 0.085 * HS, F, TOOTH, HEADW, bend=-F, bendk=0.3, sides=7, rings=4)
# Eyes: small and pale, glowing a little, sunk under the brow.
for s in (1, -1):
    d = (X * s * 1.0 + F * 0.3).normalized()
    h = onto(hp(0.5, 0.37 * s, 0.15), -d)
    if h:
        eyes.ball(h[0] - h[1] * 0.03, 0.06 * HS, EYE, HEADW, sq=(1.0, 1.0, 0.75), seg=10, ring=6)
# Claws: three dark blunt claws round the front of each foot.
for c, which, s, knee in FEET:
    for k in (-1, 0, 1):
        ang = k * 0.6 + 0.15 * s
        d = V(math.sin(ang), -math.cos(ang), 0)
        h = cast(c + d * 2.0, -d)
        if not h: continue
        hit, n, fi = h
        bits.horn(hit - d * 0.1 + V(0, 0, 0.02), d + V(0, 0, -0.35), 0.24, 0.13, V(0, 0, 1), NAIL, face_weights(fi, hit), bend=V(0, 0, -1), bendk=0.5, sides=8, rings=4, flat=0.6)
bo = bits.build(); co = crys.build(smooth=False); eo = eyes.build()
print('PARTS tris', tris(bo), 'crystals', tris(co), 'eyes', tris(eo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/thunderlizard_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# Per corner: R = part, G = leg (darker stockings), B = root-to-tip on horns and nails.
def mask_layer(o): return o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
NPART = 10.0
LEGB = ('Front', 'Back')
a_ = mask_layer(body)
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]; b = dom(body, v)
        leg = 0.0
        if b.startswith(LEGB) and 'Shoulder' not in b and b != 'Back': leg = max(0.0, min(1.0, (1.4 - v.co.z) / 0.9))
        a_.data[li].color = (SKIN / NPART, leg, 0, 1)
for o, pid in ((jaw, SKIN), (mouth, MOUTH), (tongue, TONGUE)):
    a_ = mask_layer(o)
    for p in o.data.polygons:
        inside = o is jaw and p.normal.dot(U) > 0.5 and (p.center - hinge).dot(jd) < 1.0 * HS
        for li in p.loop_indices: a_.data[li].color = ((MOUTH if inside else pid) / NPART, 0, 0, 1)
for o in (bo, co):
    a_ = mask_layer(o); pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            a_.data[li].color = (pa[vi].value / NPART, 0, ga[vi].value, 1)
parts = [body, jaw, mouth, tongue, bo, co]
mat = bpy.data.materials.new('thunderlizard'); mat.use_nodes = True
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
SCALE_SC = 2.7  # (big plate scales, about 30 cm across)
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'detail2', 'detail3', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    tc = N('ShaderNodeTexCoord')
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # R: the hide's plates (distance to a cell's edge, big cells); G: smaller cells; B: which way the surface faces (up).
        comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, SCALE_SC), (1, 8.5)):
            vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc
            ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.2; ns.inputs['Detail'].default_value = 2
            mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = 0.12
            L(tc.outputs['Object'], mx.inputs[4]); L(ns.outputs['Color'], mx.inputs[5]); L(mx.outputs[1], vo.inputs['Vector'])
            L(vo.outputs['Distance'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    elif which == 'detail3':
        # The same big cells as detail's R (the same warp): R = distance from the cell's centre (a scale's dome), G = a
        # random value per cell (each scale its own shade), B = which way the surface faces along the body (+Y).
        comb = N('ShaderNodeCombineColor')
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = SCALE_SC
        ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.2; ns.inputs['Detail'].default_value = 2
        mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = 0.12
        L(tc.outputs['Object'], mx.inputs[4]); L(ns.outputs['Color'], mx.inputs[5]); L(mx.outputs[1], vo.inputs['Vector'])
        L(vo.outputs['Distance'], comb.inputs[0])
        sc = N('ShaderNodeSeparateColor'); L(vo.outputs['Color'], sc.inputs[0]); L(sc.outputs[0], comb.inputs[1])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Y'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    elif which == 'detail2':
        # R: object Y (along the body, for the bands), G: object Z (height), B: a soft noise to break the bands.
        comb = N('ShaderNodeCombineColor'); sep = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep.inputs[0])
        for ch, ax, mul, add in ((0, 'Y', 0.1, 0.5), (1, 'Z', 0.2, 0.0)):
            ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = mul; ma.inputs[2].default_value = add
            L(sep.outputs[ax], ma.inputs[0]); L(ma.outputs[0], comb.inputs[ch])
        ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 0.9; ns.inputs['Detail'].default_value = 3
        L(tc.outputs['Object'], ns.inputs['Vector']); L(ns.outputs['Fac'], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail', 'detail2', 'detail3'):
    graph(mat, which)
    bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, D2, D3, AO = px('mask'), px('detail'), px('detail2'), px('detail3'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); leg = M[..., 1:2]; grad = M[..., 2:3]
plate = D[..., 0:1]; plate2 = D[..., 1:2]; top = D[..., 2:3]
f1 = D3[..., 0:1]; cellr = D3[..., 1:2]
yy = (D2[..., 0:1] - 0.5) / 0.1; zz = D2[..., 1:2] / 0.2; nz = D2[..., 2:3]
ao = (0.42 + 0.58 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # The Barrens' storm-blue thunder lizard (it reads against the plains' gold grass): slate blue mottled with a darker
    # navy, a pale grey-lilac belly, pale jade crystal plates.
    'thunderlizard': dict(hide=rgb(92, 132, 164), band=rgb(48, 70, 108), belly=rgb(190, 194, 200), seam=rgb(30, 40, 62), leg=rgb(72, 102, 132),
                          cbase=rgb(24, 92, 88), cmid=rgb(92, 196, 160), ctip=rgb(214, 255, 236)),
    # Variant a, Durotar's Thunder Ridge: mauve-pink hide mottled plum, green crystals.
    'thunderlizard-variant-a': dict(hide=rgb(190, 146, 156), band=rgb(122, 80, 104), belly=rgb(226, 206, 200), seam=rgb(92, 56, 74), leg=rgb(160, 116, 128),
                                    cbase=rgb(40, 96, 60), cmid=rgb(120, 200, 110), ctip=rgb(226, 255, 210)),
    # Variant b, the Barrens' red Stormhide: rust-red hide, dark umber mottling, violet crystals.
    'thunderlizard-variant-b': dict(hide=rgb(168, 82, 62), band=rgb(96, 42, 36), belly=rgb(214, 170, 140), seam=rgb(70, 28, 24), leg=rgb(132, 62, 48),
                                    cbase=rgb(70, 30, 96), cmid=rgb(170, 96, 224), ctip=rgb(246, 220, 255)),
}
COMMON = dict(horn=rgb(236, 226, 200), horn_d=rgb(96, 84, 74), nail=rgb(58, 50, 46), nail_t=rgb(150, 136, 118), tooth=rgb(240, 232, 206),
              mouth=rgb(60, 22, 30), tongue=rgb(150, 66, 80), eye=rgb(255, 214, 90), shine=rgb(250, 250, 240))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    # Bands: wavy stripes across the back and flanks, from the hump to the tail, fading down the sides.
    wav = np.sin(yy * 4.2 + (nz - 0.5) * 9.0 + (zz - 2.5) * 1.2)
    # A dark saddle down the spine, and dark mottles (blotches of plates) over the flanks, the head and the tail.
    band = np.clip((up_ - 0.25) * 1.8, 0, 1) * np.clip((zz - 2.4) / 0.8, 0, 1)
    blot = np.clip((nz - 0.52) * 7.0 + wav * 0.25, 0, 1) * np.clip(1.2 - plate2 * 4, 0, 1)
    hide = mix(P['hide'], P['band'], np.clip(band * 0.75 + blot * 0.55, 0, 0.85))
    hide = mix(hide, P['belly'], np.clip(-up_ - 0.1, 0, 1) * 1.15 * np.clip((2.5 - zz) / 0.8, 0, 1))
    hide = mix(hide, P['leg'], np.clip(leg * 1.2, 0, 1) * 0.7)
    # The scales: big plates, each its own shade, domed (light in the middle, darkening to its edge, lit from above), a
    # bright bevel just inside the edge and a hard dark seam between scales; fine cracks in the smaller cells too.
    tone = 0.86 + 0.28 * cellr
    dome = 1.1 - 0.32 * np.clip(f1 / 0.5, 0, 1) ** 1.5
    hide = hide * tone * dome
    seam = np.clip(1 - plate / 0.04, 0, 1) ** 0.8; seam2 = np.clip(1 - plate2 / 0.025, 0, 1) * 0.35
    rim = np.clip((plate - 0.04) / 0.04, 0, 1) * np.clip(1 - (plate - 0.09) / 0.05, 0, 1)
    hide = mix(hide, P['seam'], np.maximum(seam, seam2) * 0.9) * (1 + rim * 0.22 + np.clip(up_, 0, 1) * 0.08)
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN), hide, col)
    hornc = mix(P['horn_d'], P['horn'], np.clip(grad * 2.0, 0, 1) ** 0.7)
    col = np.where(sel(HORN), hornc, col)
    col = np.where(sel(NAIL), mix(P['nail'], P['nail_t'], np.clip(grad * 1.6, 0, 1)), col)
    col = np.where(sel(TOOTH), mix(P['tooth'] * 0.7, P['tooth'], np.clip(grad * 2.0, 0, 1)), col)
    # The crystals: dark at the root (grown out of the hide), jade through the body, near-white at the point, with a
    # bright streak up each face (the hand-painted glint).
    cc = mix(P['cbase'], P['cmid'], np.clip(grad * 3.2, 0, 1))
    cc = mix(cc, P['ctip'], np.clip((grad - 0.55) * 2.2, 0, 1))
    cc = cc * (1 + 0.35 * np.clip(1 - plate / 0.06, 0, 1))
    col = np.where(sel(CRYSTAL), cc, col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(TONGUE), P['tongue'] * np.ones_like(col), col)
    aok = np.where(sel(CRYSTAL), 0.55 + 0.45 * ao, ao)
    return np.clip(col * aok, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

# ---- The game's material: the atlas, matte --------------------------------------------------------------------------
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.88; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/thunderlizard_texture.png'); it.image.name = 'thunderlizard_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
glow = bpy.data.materials.new('thunderlizard_glow'); glow.use_nodes = True
gb = glow.node_tree.nodes['Principled BSDF']
gb.inputs['Base Color'].default_value = (*COMMON['eye'], 1); gb.inputs['Emission Color'].default_value = (*COMMON['eye'], 1)
gb.inputs['Emission Strength'].default_value = 0.8; gb.inputs['Roughness'].default_value = 0.3
eo.data.materials.clear(); eo.data.materials.append(glow)
for k in ('pid', 'grad'):
    if k in eo.data.attributes: eo.data.attributes.remove(eo.data.attributes[k])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
parts.append(eo)
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/thunderlizard.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/thunderlizard.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/thunderlizard.glb')
