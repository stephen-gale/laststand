# The kodo, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals bull (KayKit has
# no quadruped, and no pack we hold has a kodo): the bull's armature and all thirteen clips kept, its mesh set aside and
# a new body grown round the bones from soft blobs (metaballs, so the forms run smoothly into one another, the head
# included, so it is one skin with the body, never a stuck-on piece): the great hump over the shoulders, the back
# falling away to a low rump and a thick tapering tail, a deep barrel of a chest and belly, short pillar legs on round
# elephant feet with three blunt pale toenails, the head carried low on a thick neck: a huge, broad, blunt head with a
# bony crest across the back of the skull, a heavy brow over small eyes, a big curving horn on the nose with a lesser
# one behind it, two horns sweeping forward from the sides of the skull, and the wide mouth hanging open on a thick
# lower lip and a pink tongue. Skinned with bone-heat weights, smooth-shaded, and painted on baked masks: plated hide
# (scales drawn as cells with dark seams), a dark mottled saddle down the back, a paler belly; earth brown, with
# Desolace's slate grey (variant a) and a dusk violet (variant b) on the same layout.
#
#   python scripts/blender/kodo.py <Bull.gltf> <out dir>
# writes <out>/kodo.glb, kodo.blend, kodo_texture.png and kodo-variant-a/b_texture.png.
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
rig = bpy.data.objects['AnimalArmature']; rig.name = 'Kodo_Rig'
bull = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name == 'Cow')
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
for a in bpy.data.actions: a.use_fake_user = True
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- 1. Posture: the neck dropped so the head hangs low, the tail swung back (baked into the rest) ------------------
def turn(name, deg):
    pb = rig.pose.bones[name]; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
DROP = 0.3  # the body let down onto bent legs: a lower, heavier stance
feet0 = {n: rig.pose.bones[n].tail.copy() for n in ('FrontLowerLeg.L', 'FrontLowerLeg.R', 'BackLowerLeg.L', 'BackLowerLeg.R')}
rig.pose.bones['Body'].location = rig.pose.bones['Body'].bone.matrix_local.inverted().to_3x3() @ V(0, 0, -DROP)
bpy.context.view_layer.update()
rig.pose.bones['Tail1'].location = rig.pose.bones['Tail1'].bone.matrix_local.inverted().to_3x3() @ V(0, 0.15, -0.95)
bpy.context.view_layer.update()
for n, d in (('Neck1', 40), ('Neck2', 20), ('Neck3', 8), ('Tail2', 12), ('Tail3', 17), ('Tail4', 8)): turn(n, d)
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

B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
def at(n, t): return B[n][0].lerp(B[n][1], t)
if STAGE == 'bones':
    for n, (h, t) in B.items(): print('%-16s %s %s' % (n, tuple(round(x, 2) for x in h), tuple(round(x, 2) for x in t)))
    sys.exit(0)

# ---- 2. The body: metaballs round the bones --------------------------------------------------------------------------
RES_MB = 0.1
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

H = B['Head'][0].copy()  # where the skull sits on the neck
F = V(0, -1, -0.12).normalized()  # the head's forward (a little down)
X = V(1, 0, 0); U = F.cross(X).normalized()
if U.z < 0: U = -U
HQ = along(F)
HS = 1.3  # the head drawn big
def hp(f, x, u): return H + (F * f * 1.2 + X * x + U * u * 0.92) * HS  # (long and low: the old world's kodo head)
mb, mbo = family('KodoBody')
# Trunk: the hump high over the shoulders, a deep barrel of a chest and belly, the back falling to a low rump.
blob(mb, V(0, -1.6, 2.3), 1.1, 1.0, 1.08, 1.0)  # chest
blob(mb, V(0, -1.3, 3.3), 0.9, 1.05, 1.2, 1.0)  # the hump's base
blob(mb, V(0, -1.05, 3.85), 0.7, 0.98, 1.4, 1.25)  # the hump's peak: a high tent over the shoulders, as the old world's
blob(mb, V(0, -2.3, 3.25), 0.7, 1.0, 1.0, 1.0)  # its front, falling steeply to the neck
blob(mb, V(0, -0.15, 3.5), 0.72, 1.04, 1.35, 0.95)  # the back falling away in a straight slope
blob(mb, V(0, 0.8, 3.0), 0.72, 1.04, 1.3, 0.95)
blob(mb, V(0, 0.05, 2.25), 1.0, 1.06, 1.2, 0.98)  # belly
blob(mb, V(0, 1.5, 2.45), 0.8, 1.02, 1.0, 0.95)  # rump, low
for s in (1, -1):
    blob(mb, V(0.62 * s, -2.0, 2.1), 0.74, 0.9, 1.0, 1.25)  # shoulder
    blob(mb, V(0.56 * s, 1.6, 2.05), 0.7, 0.9, 1.05, 1.2)  # haunch
# Neck: short and thick, running down into the skull.
n0, n1 = B['Neck1'][0], H
for i in range(4):
    t = i / 3; blob(mb, n0.lerp(n1, t) + V(0, 0, -0.2), 0.95 - 0.15 * t, 1.0, 1.0, 1.0)
# Legs: short pillars flaring onto broad round feet.
for s in (1, -1):
    sh = B['FrontUpperLeg.L' if s > 0 else 'FrontUpperLeg.R']; lo = B['FrontLowerLeg.L' if s > 0 else 'FrontLowerLeg.R']
    x = 0.7 * s
    a = V(x, sh[0].y, sh[0].z - 0.2); k = V(x, sh[1].y, sh[1].z); f = V(x, lo[1].y - 0.05, 0.35)
    tube(mb, a, k, 0.7, 0.55, 4)
    tube(mb, k, f, 0.52, 0.5, 4)
    blob(mb, V(x, lo[1].y - 0.08, 0.2), 0.6, 1.0, 1.1, 0.5)  # the foot
    bl, bu, bw = (B[n + ('.L' if s > 0 else '.R')] for n in ('BackLeg', 'BackUpperLeg', 'BackLowerLeg'))
    x = 0.62 * s
    blob(mb, V(x, bl[1].y + 0.25, bl[1].z + 0.15), 0.62, 0.85, 1.1, 1.1)  # thigh
    tube(mb, V(x, bu[0].y + 0.1, bu[0].z), V(x, bu[1].y, bu[1].z), 0.56, 0.46, 4)
    tube(mb, V(x, bw[0].y, bw[0].z), V(x, bw[1].y, 0.35), 0.46, 0.45, 4)
    blob(mb, V(x, bw[1].y, 0.19), 0.5, 1.0, 1.08, 0.5)
# The tail: thick at the root, tapering to a point, held out behind and drooping.
tp = [V(0, 2.1, 2.4)] + [B[n][1] for n in ('Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7')]
TAIL_R = [0.52, 0.46, 0.42, 0.34, 0.26, 0.19, 0.13, 0.07]
for i in range(len(tp) - 1):
    for k in range(3):
        t = k / 3; blob(mb, tp[i].lerp(tp[i + 1], t), TAIL_R[i] + (TAIL_R[i + 1] - TAIL_R[i]) * t, 1.0, 1.0, 0.9)
# Head: long, low and wedge-shaped, as the old world's kodo: a broad skull with a bony shelf across its back (the side
# horns grow from its ends), cheek folds under eyes set on the sides beneath a heavy brow, a long square upper muzzle
# ending in a blunt, overhanging upper lip like a beak; the lip's sides hang over the jaw.
blob(mb, hp(0.1, 0, 0.12), 0.6 * HS, 1.2, 1.1, 0.85, rot=HQ)  # cranium
blob(mb, hp(-0.15, 0, 0.42), 0.34 * HS, 1.9, 0.5, 0.7, rot=HQ)  # the bony shelf
for s in (1, -1):
    blob(mb, hp(0.35, 0.45 * s, -0.15), 0.36 * HS, 1.0, 1.1, 1.0, rot=HQ)  # cheek folds
    blob(mb, hp(0.42, 0.43 * s, 0.26), 0.19 * HS, 0.9, 1.6, 0.6, rot=HQ)  # brow ridge, low and heavy over the eye
    blob(mb, hp(0.48, 0.47 * s, 0.2), 0.08 * HS, 1.0, 1.25, 0.55, rot=HQ)  # the heavy upper lid: higher at the front,
    blob(mb, hp(0.36, 0.47 * s, 0.165), 0.08 * HS, 1.0, 1.25, 0.55, rot=HQ)  # drooping at the back corner (solemn)
    blob(mb, hp(0.43, 0.47 * s, 0.02), 0.065 * HS, 1.0, 1.5, 0.5, rot=HQ)  # the bag beneath
    blob(mb, hp(0.95, 0.33 * s, -0.3), 0.2 * HS, 0.9, 2.2, 0.7, rot=HQ)  # the upper lip's sides, hanging
blob(mb, hp(0.8, 0, 0.0), 0.48 * HS, 1.08, 1.6, 0.64, rot=HQ)  # the long square muzzle
blob(mb, hp(1.26, 0, 0.0), 0.38 * HS, 1.18, 0.85, 0.7, rot=HQ)
blob(mb, hp(1.4, 0, -0.24), 0.3 * HS, 1.35, 0.7, 0.75, rot=HQ)  # the overhanging upper lip, beak-like
blob(mb, hp(1.05, 0, 0.24), 0.22 * HS, 1.1, 1.7, 0.6, rot=HQ)  # the bridge under the horns
for s in (1, -1):
    blob(mb, hp(1.5, 0.16 * s, 0.02), 0.06 * HS, 1, 1, 1, neg=True)  # nostrils
# Jaw: thick and square, shorter than the muzzle, hanging a little open; the mouth's pink inside; the tongue lying in it.
JAW_OPEN = math.radians(26)
hinge = hp(0.05, 0, -0.4)
jd = (Matrix.Rotation(-JAW_OPEN, 3, X) @ F) if (Matrix.Rotation(-JAW_OPEN, 3, X) @ F).z < F.z else (Matrix.Rotation(JAW_OPEN, 3, X) @ F)
jb, jbo = family('KodoJaw')
blob(jb, hinge + jd * 0.62 * HS, 0.34 * HS, 1.25, 1.9, 0.55, rot=along(jd))
blob(jb, hinge + (jd * 1.02 + U * 0.03) * HS, 0.26 * HS, 1.3, 0.9, 0.75, rot=along(jd))  # the chin and thick lower lip
for s in (1, -1): blob(jb, hinge + (jd * 0.1 + X * 0.38 * s) * HS, 0.3 * HS, 1.0, 1.0, 1.0)
mi, mio = family('KodoMouth')
md = F.lerp(jd, 0.5).normalized()
blob(mi, hinge + (md * 0.65 + U * 0.08) * HS, 0.3 * HS, 1.15, 2.0, 0.5, rot=along(md))
tg, tgo = family('KodoTongue')
blob(tg, hinge + (jd * 0.5 + U * 0.1) * HS, 0.16 * HS, 1.3, 1.6, 0.4, rot=along(jd))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'kodo_body'); jaw = to_mesh(jbo, 'kodo_jaw'); mouth = to_mesh(mio, 'kodo_mouth'); tongue = to_mesh(tgo, 'kodo_tongue')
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
tidy(body, 0.06, 0.09)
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
# The skull rides the head bone outright (no smearing into the neck while the head swings), blending over the neck.
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
hg = body.vertex_groups.get('Head') or body.vertex_groups.new(name='Head')
for v in me.vertices:
    f = (v.co - H).dot(F)
    w = max(0.0, min(1.0, (f + 0.15) / 0.45))
    if w <= 0: continue
    for g in v.groups:
        if gname.get(g.group) != 'Head': g.weight *= (1 - w)
    hg.add([v.index], w, 'ADD')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
gname = {g.index: g.name for g in body.vertex_groups}

# ---- 4. The parts: horns, toenails, eyes ------------------------------------------------------------------------------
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

SKIN, HORN, NAIL, MOUTH, TONGUE, EYE, SHINE, PUPIL, LID = range(9)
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
    def ball(self, c, r, pid, weights, sq=(1, 1, 1), seg=12, ring=8, cut=None):
        """A ball; cut = (point, normal) drops the faces wholly on the normal's side of that plane (the lidded eye)."""
        st = len(self.verts); nf = len(self.faces)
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
        if cut:
            keep = lambda f: any((self.verts[i] - cut[0]).dot(cut[1]) < 0 for i in f)
            self.faces[nf:] = [f for f in self.faces[nf:] if keep(f)]
    def tube(self, pts, radii, pid, weights, sides=8, flat=1.0, out=None):
        """A closed tube along pts, radius radii[i] at each (a lid's rim); out flattens it towards that direction."""
        rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            o = (out - d * out.dot(d)).normalized(); b = d.cross(o)
            ring = []
            for k in range(sides):
                ang = 2 * math.pi * k / sides
                ring.append(len(self.verts)); self.verts.append(p + (o * math.cos(ang) * flat + b * math.sin(ang)) * radii[i])
                self.wts.append(weights); self.pid.append(pid); self.g.append(0.5)
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for k in range(sides): j = (k + 1) % sides; self.faces.append((a[k], a[j], b[j], b[k]))
        self.faces.append(tuple(reversed(rings[0]))); self.faces.append(tuple(rings[-1]))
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
bits = Part('kodo_bits')
def onto(p, d):
    """The surface point under p, cast along d from outside."""
    h = cast(p - d.normalized() * 2.0, d)
    return h
# The great nose horn, curving up and back, and a lesser horn behind it.
h = onto(hp(1.3, 0, 0.3), -U)
if h: bits.horn(h[0] - U * 0.08, U * 1.0 + F * 0.35, 1.45, 0.3, X, HORN, HEADW, bend=-F, bendk=1.25)
h = onto(hp(0.95, 0, 0.36), -U)
if h: bits.horn(h[0] - U * 0.06, U * 1.0 + F * 0.25, 0.55, 0.16, X, HORN, HEADW, bend=-F, bendk=0.6)
# Two horns sweeping forward and up from the sides of the skull.
for s in (1, -1):
    h = onto(hp(-0.12, 0.6 * s, 0.4), -(X * s * 0.8 + U * 0.5))
    if h: bits.horn(h[0] - h[1] * 0.06, F * 0.9 + X * s * 0.35 + U * 0.45, 1.25, 0.22, U, HORN, HEADW, bend=U - X * s * 0.3, bendk=1.0, flat=0.7)
# Eyes (Steve: solemn, not derpy): small, dark and deep-set on the sides of the head under the brow, half hidden by a
# heavy upper lid (part of the head's own skin, so no stuck-on piece) drooping towards the back corner, a soft bag of
# skin beneath; only a faint glint in them.
for s in (1, -1):
    d = (X * s * 1.0 + F * 0.15 + U * 0.05).normalized()
    h = onto(hp(0.42, 0.47 * s, 0.11), -d)
    if h:
        n = h[1]; R = 0.14; Rn, Ra, Rz = R * 0.8, R * 1.3, R * 0.9  # an almond, long fore and aft
        c = h[0] - n * 0.05
        a_ = (F - n * F.dot(n)).normalized(); up = (U - n * U.dot(n) - a_ * U.dot(a_)).normalized()
        cn = (up - a_ * 0.4).normalized()  # the lid's edge: across the eye's upper third, lower towards the back
        cp = c + up * Rz * 0.2
        bits.ball(c, R, EYE, HEADW, sq=(0.8, 1.3, 0.9), seg=16, ring=10, cut=(cp, cn))
        bits.ball(c + n * Rn * 0.72 - up * 0.012, 0.07, PUPIL, HEADW, sq=(0.55, 0.9, 1.0), seg=10, ring=8, cut=(cp, cn))
        bits.ball(c + n * Rn * 0.98 - up * 0.045 + a_ * 0.035, 0.012, SHINE, HEADW, seg=6, ring=4)
        # the heavy upper lid's rim along that edge, thick in the middle and thinning into the skin at the corners
        pts, rad = [], []
        for k in range(13):
            t = -1.0 + 2.0 * k / 12
            hgt = Rz * 0.2 + t * Ra * 0.4  # on the cut's plane
            dep = Rn * math.sqrt(max(0.0, 1 - t * t - (hgt / Rz) ** 2))
            pts.append(c + a_ * t * Ra + up * (hgt + 0.012) + n * (dep + 0.004)); rad.append(0.045 * (1 - t * t) ** 0.5 + 0.008)
        bits.tube(pts, rad, LID, HEADW, sides=8, flat=0.75, out=n)
# Toenails: three big blunt pale nails round the front of each foot.
feet = []
for s in (1, -1):
    lo = B['FrontLowerLeg.L' if s > 0 else 'FrontLowerLeg.R']; feet.append((V(0.7 * s, lo[1].y - 0.08, 0.2), 0.5))
    bw = B['BackLowerLeg.L' if s > 0 else 'BackLowerLeg.R']; feet.append((V(0.62 * s, bw[1].y, 0.19), 0.5))
for c, r in feet:
    for k in (-1, 0, 1):
        ang = k * 0.62
        d = V(math.sin(ang), -math.cos(ang), 0)
        h = cast(c + d * 2.0 + V(0, 0, 0.0), -d)
        if not h: continue
        hit, n, fi = h
        bits.horn(hit - d * 0.12 + V(0, 0, 0.02), d + V(0, 0, -0.35), 0.38, 0.2, V(0, 0, 1), NAIL, face_weights(fi, hit), bend=V(0, 0, -1), bendk=0.5, sides=8, rings=4, flat=0.6)
bo = bits.build()
print('PARTS tris', tris(bo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/kodo_stage.blend')
    sys.exit(0)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# Per corner: R = part, G = leg (darker stockings), B = root-to-tip on horns and nails.
def mask_layer(o): return o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
NPART = 9.0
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
        inside = o is jaw and p.normal.dot(U) > 0.5 and (p.center - hinge).dot(jd) < 0.98 * HS
        for li in p.loop_indices: a_.data[li].color = ((MOUTH if inside else pid) / NPART, 0, 0, 1)
a_ = mask_layer(bo); pa = bo.data.attributes['pid'].data; ga = bo.data.attributes['grad'].data
for p in bo.data.polygons:
    for li in p.loop_indices:
        vi = bo.data.loops[li].vertex_index
        a_.data[li].color = (pa[vi].value / NPART, 0, ga[vi].value, 1)
parts = [body, jaw, mouth, tongue, bo]
mat = bpy.data.materials.new('kodo'); mat.use_nodes = True
for o in parts:
    o.data.materials.clear(); o.data.materials.append(mat)
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.008, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.008, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 4
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'detail2', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    tc = N('ShaderNodeTexCoord')
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # R: the hide's plates (distance to a cell's edge, big cells); G: smaller cells; B: which way the surface faces (up).
        comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, 4.2), (1, 8.5)):
            vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc
            ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.2; ns.inputs['Detail'].default_value = 2
            mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = 0.12
            L(tc.outputs['Object'], mx.inputs[4]); L(ns.outputs['Color'], mx.inputs[5]); L(mx.outputs[1], vo.inputs['Vector'])
            L(vo.outputs['Distance'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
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
for which in ('mask', 'detail', 'detail2'):
    graph(mat, which)
    bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, D2, AO = px('mask'), px('detail'), px('detail2'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); leg = M[..., 1:2]; grad = M[..., 2:3]
plate = D[..., 0:1]; plate2 = D[..., 1:2]; top = D[..., 2:3]
yy = (D2[..., 0:1] - 0.5) / 0.1; zz = D2[..., 1:2] / 0.2; nz = D2[..., 2:3]
ao = (0.42 + 0.58 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # The brown kodo (Steve, 2026-12-15): a warm earth brown, darker than the Barrens' orange so it stands off the red
    # rock, a dark umber saddle, a sandy belly.
    'kodo': dict(hide=rgb(146, 94, 54), band=rgb(78, 52, 32), belly=rgb(206, 170, 122), seam=rgb(64, 40, 22), leg=rgb(108, 70, 40)),
    # Variant a, Desolace's grey (shipped first): slate grey with a green cast, a dark mottled saddle, a pale belly.
    'kodo-variant-a': dict(hide=rgb(128, 136, 126), band=rgb(62, 70, 66), belly=rgb(190, 188, 168), seam=rgb(50, 56, 54), leg=rgb(96, 104, 98)),
    # Variant b, the dusk kodo: violet-grey, plum mottling, a lilac belly.
    'kodo-variant-b': dict(hide=rgb(124, 100, 140), band=rgb(70, 52, 86), belly=rgb(184, 164, 190), seam=rgb(56, 40, 66), leg=rgb(96, 76, 110)),
}
COMMON = dict(horn=rgb(238, 226, 196), horn_d=rgb(110, 86, 62), mouth=rgb(150, 64, 72), tongue=rgb(222, 132, 140), eye=rgb(92, 56, 28), pupil=rgb(14, 10, 8), shine=rgb(250, 250, 240))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    # Bands: wavy stripes across the back and flanks, from the hump to the tail, fading down the sides.
    wav = np.sin(yy * 4.2 + (nz - 0.5) * 9.0 + (zz - 2.5) * 1.2)
    band = np.clip((nz - 0.5) * 3.0 + wav * 0.2 + 0.7, 0, 1) * np.clip((up_ + 0.25) * 1.6, 0, 1) * np.clip((zz - 2.0) / 1.0, 0, 1)  # (a dark mottled saddle down the spine, not stripes) * np.clip(up_ + 0.6, 0, 1)
    hide = mix(P['hide'], P['band'], band * 0.8)
    hide = mix(hide, P['belly'], np.clip(-up_ - 0.15, 0, 1) * 1.1 * np.clip((2.6 - zz) / 0.8, 0, 1))
    hide = mix(hide, P['leg'], np.clip(leg * 1.2, 0, 1) * 0.7)
    # The plates: a dark seam at each cell's edge, a lighter rim inside it (the hand-painted bevel).
    seam = np.clip(1 - plate / 0.035, 0, 1); seam2 = np.clip(1 - plate2 / 0.03, 0, 1) * 0.45
    rim = np.clip((plate - 0.035) / 0.05, 0, 1) * np.clip(1 - (plate - 0.09) / 0.07, 0, 1)
    hide = mix(hide, P['seam'], np.maximum(seam, seam2) * 0.7) * (1 + rim * 0.14 + np.clip(up_, 0, 1) * 0.1)
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN), hide, col)
    hornc = mix(P['horn_d'], P['horn'], np.clip(grad * 2.0, 0, 1) ** 0.7)
    col = np.where(sel(HORN), hornc, col)
    col = np.where(sel(NAIL), mix(P['horn_d'], P['horn'], np.clip(grad * 2.5 + 0.2, 0, 1)), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(TONGUE), P['tongue'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(PUPIL), P['pupil'] * np.ones_like(col), col)
    col = np.where(sel(SHINE), P['shine'] * np.ones_like(col), col)
    col = np.where(sel(LID), mix(P['hide'], P['seam'], 0.3) * 0.95, col)  # the lid: the hide, a shade darker
    return np.clip(np.where(sel(LID), col, col * ao), 0, 1)  # (the lid's own colour, not darkened by the AO under it)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(128, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

# ---- The game's material: the atlas, matte --------------------------------------------------------------------------
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.88; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/kodo_texture.png'); it.image.name = 'kodo_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/kodo.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/kodo.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/kodo.glb')
