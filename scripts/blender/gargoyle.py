# The gargoyle (Classic's Scourge gargoyles of the Plaguelands, Stratholme and Naxxramas: the Stoneskin and Plagued
# Gargoyles, Stratholme's Stonespine), built in the broad Vanilla WoW style on KayKit's Barbarian rig: his armature and
# every one of the Adventurers' animations kept, all his meshes set aside, a new body grown round the bones from soft
# blobs (metaballs, as the moonkin's and the worgen's), skinned with bone-heat weights and smooth-shaded; a pair of great
# bat's wings on new bones from the shoulder blades (the dragon kit's membranes, scripts/blender/dragonkit.py), keyed
# into the clips the game plays.
# What sells a gargoyle at phone distance: huge leathery bat's wings held high and spread, the wrists above the head;
# a gaunt, hunched, long-armed body of blue-grey stone, cracked into plates; a bat's face, pug-nosed with a leaf over
# the nose, a jutting underbite of fangs, a heavy brow over glowing eyes, great pointed ears out to the sides and short
# horns swept back; a shaggy white mane down the nape; big clawed hands and feet; a whip of a tail with a spade at its
# tip. (Reference brief: mobs/gargoyle/reference-brief.md on the models branch.)
#
#   python scripts/blender/gargoyle.py <KayKit Adventurers dir> <out dir>
# writes <out>/gargoyle.glb, gargoyle.blend and gargoyle_texture.png (and two colour variants' textures).
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dragonkit as dk

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(41)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Gargoyle_Rig'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1); pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o)
removed.hide_render = removed.hide_viewport = True

# ---- 1. Metaballs ---------------------------------------------------------------------------------------------------
def family(name, res=0.016):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, stiff=2.0, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff; e.use_negative = neg
    if rot is not None: e.rotation = rot
    return e
def tube(mb, a, b, ra, rb, n=5):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t)
def along(d): return V((0, 1, 0)).rotation_difference(d)
def chain(mb, pts, rads, per=3):
    for (a, b), (ra, rb) in zip(zip(pts, pts[1:]), zip(rads, rads[1:])): tube(mb, a, b, ra, rb, per)
def lock(mb, a, d, L, r0, n=4, curl=V((0, 0, 0)), flat=0.8, taper=0.72):
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 * (1 - taper * t), flat, 1.35, flat, rot=along(dd))
        p = p + dd * (L / (n - 1))

F = V((0, -1, 0)); UP = V((0, 0, 1)); X = V((1, 0, 0)); BK = V((0, 1, 0))
mb, mbo = family('GargBody')
# The trunk: gaunt and hunched, a narrow waist under a deep ribcage, the shoulders humped up round a thick neck.
blob(mb, V((0, 0.01, 0.53)), 0.11, 1.15, 0.95, 0.8)       # the pelvis
blob(mb, V((0, 0.02, 0.67)), 0.1, 1.2, 0.9, 1.0)          # the narrow waist
blob(mb, V((0, -0.01, 0.78)), 0.115, 1.15, 0.95, 1.0)
blob(mb, V((0, 0.0, 0.92)), 0.16, 1.3, 1.0, 1.05)         # the ribcage
for s in (1, -1):
    blob(mb, V((0.085 * s, -0.06, 1.0)), 0.095, 1.1, 0.8, 0.9)   # the chest
    blob(mb, V((0.1 * s, 0.09, 1.04)), 0.09, 1.0, 0.9, 1.2)      # the shoulder blades (the wings' roots)
blob(mb, V((0, 0.04, 1.11)), 0.14, 1.75, 0.95, 0.75)      # the humped traps
blob(mb, V((0, -0.01, 1.2)), 0.08)                        # the neck
blob(mb, V((0, -0.03, 1.26)), 0.075)
for s in (1, -1):
    blob(mb, V((0.23 * s, 0, 1.115)), 0.095, 1.0, 1.0, 1.0)                # the deltoid
    tube(mb, V((0.27 * s, 0, 1.107)), V((0.45 * s, 0.005, 1.107)), 0.066, 0.05, 5)
    blob(mb, V((0.36 * s, -0.02, 1.1)), 0.06, 1.3, 1.0, 0.9)               # the biceps
    tube(mb, V((0.47 * s, 0.01, 1.107)), V((0.72 * s, 0, 1.107)), 0.062, 0.042, 6)
    blob(mb, V((0.54 * s, 0.0, 1.11)), 0.055, 1.3, 1.0, 1.0)              # the forearm's muscle
    blob(mb, V((0.8 * s, 0, 1.103)), 0.058, 1.35, 1.25, 0.72)            # the hand, big
    for y in (-0.052, -0.017, 0.018, 0.053):                                # four long fingers
        tube(mb, V((0.84 * s, y, 1.1)), V((0.95 * s, y * 1.35, 1.08)), 0.026, 0.019, 4)
    tube(mb, V((0.79 * s, -0.06, 1.1)), V((0.84 * s, -0.12, 1.085)), 0.025, 0.019, 3)   # the thumb
    # Legs: a heavy thigh, a thin shin raked back to a high hock (a beast's leg), a long foot, three toes and a spur.
    # (Steve 2026-12-16: smaller legs: thinner here, and shorter in the posture below)
    blob(mb, V((0.165 * s, -0.025, 0.42)), 0.078, 0.8, 1.0, 1.35)
    blob(mb, V((0.17 * s, -0.04, 0.3)), 0.052)
    tube(mb, V((0.17 * s, -0.035, 0.28)), V((0.17 * s, 0.045, 0.14)), 0.042, 0.032, 4)
    blob(mb, V((0.17 * s, 0.05, 0.125)), 0.036)                            # the hock
    tube(mb, V((0.17 * s, 0.045, 0.12)), V((0.17 * s, -0.08, 0.04)), 0.031, 0.034, 4)
    blob(mb, V((0.17 * s, -0.09, 0.035)), 0.04, 1.3, 1.1, 0.7)
    for dx in (-0.055, 0.0, 0.055):
        tube(mb, V((0.17 * s, -0.1, 0.033)), V((0.17 * s + dx * 1.4, -0.2, 0.022)), 0.03, 0.022, 4)
bpy.context.view_layer.update()

# The tail: a whip from the base of the spine, dropping behind and curling out along the ground.
tb, tbo = family('GargTail', 0.012)
TAILP = [V((0, 0.1, 0.55)), V((0, 0.22, 0.46)), V((0, 0.36, 0.3)), V((0.03, 0.5, 0.17)), V((0.1, 0.64, 0.1)), V((0.19, 0.74, 0.09))]
chain(tb, TAILP, [0.07, 0.055, 0.042, 0.032, 0.024, 0.018], 4)
bpy.context.view_layer.update()

# The head: a bat's, broad and heavy-browed, a short pug muzzle, a jutting jaw.
HC = V((0, -0.05, 1.37))
def hp(f, x, u): return HC + F * f + X * x + UP * u
hb, hbo = family('GargHead', 0.01)
blob(hb, hp(-0.01, 0, 0.02), 0.105, 1.08, 1.05, 0.92)               # the skull
blob(hb, hp(0.085, 0, 0.03), 0.05, 2.4, 1.0, 0.6)                  # the heavy brow
for s in (1, -1):
    blob(hb, hp(0.09, 0.05 * s, 0.03), 0.035, 1.3, 1.0, 0.7, rot=Quaternion((0, 1, 0), 0.35 * s))   # its ridges, slanting down to the nose
for s in (1, -1):
    blob(hb, hp(0.07, 0.07 * s, -0.025), 0.045, 1.0, 1.0, 1.0)      # cheekbones
blob(hb, hp(0.095, 0, -0.035), 0.06, 1.35, 1.0, 0.85)              # the muzzle
blob(hb, hp(0.145, 0, -0.012), 0.034, 1.7, 0.85, 0.95)             # the pug nose, broad
blob(hb, hp(0.14, 0, 0.035), 0.03, 1.2, 0.5, 1.7)                  # the leaf over the nose
for s in (1, -1):
    blob(hb, hp(0.17, 0.018 * s, -0.012), 0.012, 1, 1, 1, neg=True, stiff=3)   # nostrils
# Ears: great pointed bat's ears out to the sides and up, broad at the root.
eb_, ebo = family('GargEars', 0.009)
def frame(d, n):
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); x = d.cross(n)
    return Matrix((x, d, n)).transposed().to_quaternion()
for s in (1, -1):
    d = (X * s * 0.85 + UP * 0.75 + BK * 0.35).normalized(); nrm = (F * 0.8 + X * s * 0.4).normalized(); p = hp(0.0, 0.08 * s, 0.06)
    for i in range(7):
        t = i / 6
        blob(eb_, p + d * (0.27 * t), 0.075 * (1 - 0.82 * t ** 1.3), 1.0, 0.9, 0.28, rot=frame(d, nrm))
# The jaw: wide and jutting, an underbite.
jb, jbo = family('GargJaw', 0.008)
blob(jb, hp(0.08, 0, -0.1), 0.055, 1.55, 1.15, 0.58)
blob(jb, hp(0.135, 0, -0.105), 0.035, 1.7, 0.9, 0.7)
mo, moo = family('GargMouth', 0.008)
blob(mo, hp(0.1, 0, -0.068), 0.045, 1.5, 1.0, 0.55)
# The mane: shaggy white locks from the crown down the nape and over the hump.
mn, mno = family('GargMane', 0.011)
for k in range(7):          # the crest: spiky locks swept back from the crown
    x = (k - 3) * 0.032
    root = hp(0.0 - abs(k - 3) * 0.012, x, 0.085 - abs(k - 3) * 0.012)
    lock(mn, root, BK * 1.0 + UP * 0.35 + X * x * 2.6, 0.32 + R.uniform(-0.03, 0.04), 0.05, n=6, flat=0.5, taper=0.9, curl=V((0, 0.2, -0.7)))
blob(mn, hp(-0.06, 0, 0.07), 0.07, 1.4, 1.0, 0.7)   # the mane's root over the back of the skull
for k in range(9):          # down the back of the head and the nape
    x = (k - 4) * 0.032
    root = hp(-0.08, x, 0.04 - abs(k - 4) * 0.012)
    lock(mn, root, BK * 0.8 - UP * 0.5 + X * x * 2.4, 0.27 + R.uniform(-0.02, 0.04), 0.048, n=5, flat=0.55, taper=0.88, curl=V((0, -0.1, -0.5)))
for k in range(13):         # over the hump and out onto the shoulders
    x = (k - 6) * 0.04
    root = V((x, 0.05 + 0.03 * (1 - abs(k - 6) / 6), 1.25 - abs(k - 6) * 0.012))
    lock(mn, root, BK * 0.55 - UP * 1.0 + X * x * 2.4, 0.26 + R.uniform(-0.03, 0.05), 0.05, n=5, flat=0.55, taper=0.88)
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
body = to_mesh(mbo, 'Gargoyle_Body'); tail = to_mesh(tbo, 'Gargoyle_Tail'); head = to_mesh(hbo, 'Gargoyle_Head')
ears = to_mesh(ebo, 'Gargoyle_Ears'); jaw = to_mesh(jbo, 'Gargoyle_Jaw'); mouth = to_mesh(moo, 'Gargoyle_Mouth'); mane = to_mesh(mno, 'Gargoyle_Mane')
for o in (mbo, tbo, hbo, ebo, jbo, moo, mno): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio; bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); islands = []
    for v in bm.verts:
        if v.index in seen: continue
        stack = [v]; isl = []; seen.add(v.index)
        while stack:
            u = stack.pop(); isl.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen: seen.add(w.index); stack.append(w)
        islands.append(isl)
    big = max(len(i) for i in islands)
    bmesh.ops.delete(bm, geom=[u for i in islands if len(i) < max(30, big * 0.02) for u in i], context='VERTS')
    bm.to_mesh(o.data); bm.free()
tidy(body, 0.011, 0.055); tidy(tail, 0.01, 0.12); tidy(head, 0.007, 0.1); tidy(ears, 0.006, 0.1); tidy(jaw, 0.006, 0.14)
tidy(mouth, 0.008, 0.12); tidy(mane, 0.008, 0.08)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TRIS body', tris(body), 'tail', tris(tail), 'head', tris(head), 'ears', tris(ears), 'jaw', tris(jaw), 'mane', tris(mane))

# ---- 2. Skin: bone heat on the body (the IK and control bones kept out); the head's pieces ride the head bone; the
#         tail the hips; the mane the head, giving way to the chest down the nape ----
DEFORM = {'hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'wrist.r', 'hand.r',
          'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperleg.r', 'lowerleg.r', 'foot.r', 'toes.r'}
was = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in DEFORM
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = was[b.name]
if not body.vertex_groups: raise SystemExit('bone heat failed')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
for o in (head, ears, jaw, mouth): rigid(o, 'head')
def ssf(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
# the tail: the hips, the spine taking the root
gh = tail.vertex_groups.new(name='hips'); gs = tail.vertex_groups.new(name='spine')
for v in tail.data.vertices:
    w = ssf(0.5, 0.6, v.co.z) * 0.6; gh.add([v.index], 1 - w, 'REPLACE'); gs.add([v.index], w, 'REPLACE')
tail.modifiers.new('Armature', 'ARMATURE').object = rig; tail.parent = rig
gH = mane.vertex_groups.new(name='head'); gC = mane.vertex_groups.new(name='chest')
for v in mane.data.vertices:
    w = ssf(1.2, 1.3, v.co.z); gH.add([v.index], w, 'REPLACE'); gC.add([v.index], 1 - w, 'REPLACE')
mane.modifiers.new('Armature', 'ARMATURE').object = rig; mane.parent = rig
me = body.data; gname = {g.index: g.name for g in body.vertex_groups}

# ---- 3. Parts: claws, fangs, horns, the eyes, the tail's spade, the spurs down the back -------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm0)
hbm = bmesh.new(); hbm.from_mesh(head.data); hbvh = BVHTree.FromBMesh(hbm)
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

SKIN, HEAD, MANE, MEMB, SPAR, CLAW, HORN, TOOTH, MOUTH, EYE, EAR = range(11)
NPART = 16.0
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def _add(self, p, w, pid, g):
        self.verts.append(p); self.wts.append(w); self.pid.append(pid); self.g.append(g); return len(self.verts) - 1
    def spike(self, base, direction, length, width, thick, side, pid, w, bend=V((0, 0, -1)), bendk=0.0, sides=7, prof=((0.0, 1.0), (0.3, 0.88), (0.6, 0.62), (0.85, 0.32))):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized(); n = direction.cross(side).normalized()
        idx = []
        for t, k in prof:
            dd = (direction + bend * bendk * t * t).normalized(); p = base + dd * (length * t)
            idx.append([self._add(p + side * math.cos(a * 2 * math.pi / sides) * width * k + n * math.sin(a * 2 * math.pi / sides) * thick * k, w, pid, t) for a in range(sides)])
        tip = self._add(base + (direction + bend * bendk).normalized() * length, w, pid, 1.0)
        for a, b in zip(idx, idx[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        for i in range(sides): self.faces.append((idx[-1][i], idx[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(idx[0])))
    def ball(self, c, r, pid, w, sq=(1, 1, 1), seg=12, ring=8):
        st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self._add(c + V((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])), w, pid, i / ring)
        top = self._add(c + V((0, 0, r * sq[2])), w, pid, 0.0); bot = self._add(c - V((0, 0, r * sq[2])), w, pid, 1.0)
        for i in range(ring - 2):
            for j in range(seg):
                a = st + i * seg + j; b = st + i * seg + (j + 1) % seg; self.faces.append((a, b, b + seg, a + seg))
        for j in range(seg):
            self.faces.append((top, st + (j + 1) % seg, st + j)); l = st + (ring - 2) * seg; self.faces.append((bot, l + j, l + (j + 1) % seg))
    def build(self):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces); m.validate()
        o = bpy.data.objects.new(self.name, m); scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, wt in ws:
                vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([vi], wt, 'REPLACE')
        a = m.attributes.new('pid', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.pid])
        a = m.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.g])
        o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
        bmx = bmesh.new(); bmx.from_mesh(m); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(m); bmx.free()
        for p in m.polygons: p.use_smooth = True
        return o

HW = [('head', 1.0)]
def W(**k): return list(k.items())
kit = Part('Gargoyle_Kit')
# Eyes: deep under the brow, glowing (a second material, gargoyle_glow).
for s in (1, -1):
    dv = F * 0.85 + X * s * 0.4
    h = cast(hp(0.09, 0.046 * s, 0.0) + dv, -dv, hbvh)
    if h:
        c = h[0] - h[1] * 0.007
        kit.ball(c, 0.017, EYE, HW, sq=(1.5, 1.0, 0.55), seg=12, ring=8)
# Fangs: two long upper fangs down past the jaw, and an underbite of tusks up from it.
for s in (1, -1):
    kit.spike(hp(0.12, 0.033 * s, -0.045), V((0.05 * s, -0.25, -1)), 0.075, 0.012, 0.011, X, TOOTH, HW, bend=F, bendk=0.15, sides=6)
    kit.spike(hp(0.128, 0.052 * s, -0.098), V((0.15 * s, -0.3, 1)), 0.06, 0.012, 0.011, X, TOOTH, HW, bend=V((0, 0, 0)), sides=6)
    kit.spike(hp(0.145, 0.016 * s, -0.093), V((0.0, -0.3, 1)), 0.035, 0.008, 0.008, X, TOOTH, HW, sides=6)
# Claws: long dark hooks from each finger and thumb, curving down; three from each foot and a spur at the heel.
for s, sd in ((1, 'l'), (-1, 'r')):
    for y in (-0.052, -0.017, 0.018, 0.053):
        h = cast(V((1.2 * s, y * 1.35, 1.08)), V((-s, 0, 0)))
        if h: kit.spike(h[0] - X * s * 0.012, V((s, y * 1.4, -0.15)), 0.13, 0.019, 0.017, V((0, 1, 0)), CLAW, W(**{f'hand.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.9, sides=7)
    h = cast(V((0.84 * s, -0.35, 1.085)), V((0, 1, 0)))
    if h: kit.spike(h[0] - F * 0.01, V((0.2 * s, -1, -0.1)), 0.09, 0.017, 0.015, X, CLAW, W(**{f'hand.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.8, sides=7)
    for dx in (-0.055, 0.0, 0.055):
        tip = V((0.17 * s + dx * 1.4, -0.2, 0.022)); d = (tip - V((0.17 * s, -0.1, 0.033))).normalized()
        h = cast(tip + d * 0.3, -d)
        if h: kit.spike(h[0] - d * 0.01, d + V((0, 0, -0.2)), 0.08, 0.019, 0.017, X, CLAW, W(**{f'toes.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.8, sides=7)
    h = cast(V((0.17 * s, 0.4, 0.125)), V((0, -1, 0)))
    if h: kit.spike(h[0] - BK * 0.01, V((0, 1, -0.4)), 0.07, 0.018, 0.016, X, CLAW, W(**{f'foot.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.5, sides=7)
# Spurs: a row of short horns down the spine, between the wings.
for k, z in enumerate((1.02, 0.9, 0.78)):
    h = cast(V((0, 0.6, z)), V((0, -1, 0)))
    if h: kit.spike(h[0] - BK * 0.02, V((0, 1, 0.45)), 0.15 - 0.02 * k, 0.04, 0.026, X, HORN, face_weights(h[2], h[0]), bend=V((0, 0, -1)), bendk=0.3, sides=6)
# The tail's spade: a flat arrowhead at the tip.
tip, prev = TAILP[-1], TAILP[-2]; td = (tip - prev).normalized()
tw = [('hips', 1.0)]
kit.spike(tip - td * 0.02, td, 0.16, 0.075, 0.016, V((0, 0, 1)).cross(td), HORN, tw, sides=8,
          prof=((0.0, 0.25), (0.25, 1.0), (0.55, 0.7), (0.85, 0.25)))
ko = kit.build()

# ---- 4. Posture: hunched over, the head thrust forward and lifted; long arms, big hands -------------------------------
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
bend('spine', 9); bend('chest', 17); bend('head', -20)
# Shorter legs: thigh and shin shrunk to LEG (the feet kept their size), the hips lowered to keep the feet on the ground.
LEG = 0.8
for side in ('l', 'r'):
    rig.data.bones[f'upperleg.{side}'].inherit_scale = 'FULL'; rig.data.bones[f'lowerleg.{side}'].inherit_scale = 'FULL'
    rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
    rig.pose.bones[f'upperleg.{side}'].scale = (1, LEG, 1)
drop = (rig.data.bones['upperleg.l'].head_local.z - rig.data.bones['foot.l'].head_local.z) * (1 - LEG)
rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V((0, 0, -drop))
STRETCH = {'upperarm': (1, 1.06, 1), 'lowerarm': (1, 1.15, 1), 'hand': (1.25, 1.25, 1.25)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL' if b_ == 'upperarm' else 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
bpy.context.view_layer.update()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Gargoyle') and o.users_collection[0] != removed]
for ob in MESHES:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for ob in MESHES: ob.modifiers.new('Armature', 'ARMATURE').object = rig
for side in ('l', 'r'):
    for b_ in STRETCH: rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL'
    rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)

# ---- 5. The wings: new bones from the shoulder blades (arm, forearm and four fingers each, on the chest), and the
#         dragon kit's membranes on them, set out round the hunched body: raised high, the wrists over the head ----
WT = math.radians(6)   # the wings lean forward with the hunch only a little (they rise from the shoulder blades)
CH = rig.data.bones['chest'].head_local.copy()
def wp(x, y, z):
    p = V((x, y, z)) - V((0, 0, 0.97)); p = Matrix.Rotation(WT, 3, 'X') @ p
    return tuple(p + V((0, 0, 0.97)) + V((0, 0, CH.z - 0.97)))
# where the shoulder blades sit now (cast onto the hunched body)
bmh = bmesh.new(); bmh.from_mesh(body.data); bvh2 = BVHTree.FromBMesh(bmh)
dg = bpy.context.evaluated_depsgraph_get()
hit = bvh2.ray_cast(V((0.1, 0.8, CH.z + 0.08)), V((0, -1, 0)))[0]
root = (hit.x, hit.y - 0.03, hit.z) if hit else (0.1, 0.16, CH.z + 0.08)
P = dict(
    wing=[root, wp(0.3, 0.42, 1.3), wp(0.6, 0.46, 1.7)],
    fingers=[wp(1.16, 0.4, 1.66), wp(1.32, 0.54, 1.2), wp(1.12, 0.6, 0.72), wp(0.66, 0.5, 0.42)],
    wing_attach=wp(0.1, 0.24, 0.66),
)
print('WING root', root, 'wrist', P['wing'][2])
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ebs = rig.data.edit_bones
def nb(n, h, t, parent):
    b = ebs.new(n); b.head = V(h); b.tail = V(t); b.parent = ebs[parent]; b.use_connect = False; b.use_deform = True
for s, sx in (('L', 1), ('R', -1)):
    m = lambda p: (p[0] * sx, p[1], p[2])
    Wj = P['wing']
    nb(f'wing1.{s}', m(Wj[0]), m(Wj[1]), 'chest'); nb(f'wing2.{s}', m(Wj[1]), m(Wj[2]), f'wing1.{s}')
    for i, t in enumerate(P['fingers']): nb(f'finger{i}.{s}', m(Wj[2]), m(t), f'wing2.{s}')
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
segs = dk.bone_segs(rig)
tmpm = bpy.data.materials.new('tmp')
mem = dk.Part('Membrane', smooth=True); spar = dk.Part('Spars', smooth=True)
dk.wing(mem, spar, P, None, grid=(7, 5), sag=0.3, spar_r=(0.042, 0.02))
wobs = []
for mirror in (False, True):
    wobs.append(dk.build_part(mem, rig, segs, tmpm, mirror, 0.018))
    wobs.append(dk.build_part(spar, rig, segs, tmpm, mirror, 0))
wing = dk.join(wobs, 'Gargoyle_Wings')
wing.modifiers.new('Armature', 'ARMATURE').object = rig; wing.parent = rig
# each corner's region (membrane, spar, the thumb's claw) and place on the membrane, from the kit's UVs
wreg, wpar = {}, {}
regl = wing.data.uv_layers['reg']; parl = wing.data.uv_layers['par']
for p in wing.data.polygons:
    for li in p.loop_indices:
        wreg[li] = int(regl.data[li].uv[0] * 16); wpar[li] = tuple(parl.data[li].uv)
for n in ('reg', 'par'): wing.data.uv_layers.remove(wing.data.uv_layers[n])
wing.data.materials.clear()

# ---- 6. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = a part's own shading (the face's front, the hands' and feet's darkening; on the wings across the
# membrane), B = a gradient (along a claw or lock; on the wings out from the arm).
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def set_mask(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p, li), 1)
hc_now = sum((v.co for v in head.data.vertices), V()) / len(head.data.vertices)
def body_fn(o, v, p, li):
    b = dom(o, v)
    dark = 1.0 if b.startswith(('hand', 'wrist', 'toes')) else (0.6 if b.startswith('foot') else 0.0)
    return (SKIN / NPART, dark, 0.0)
def head_fn(o, v, p, li):
    rel = v.co - hc_now
    face = ssf(0.04, 0.11, -rel.y) * (1 - ssf(0.02, 0.07, rel.z))
    q = v.co - hp(0.1, 0, 0)
    sockets = max(0.0, 1 - math.hypot((abs(q.x) - 0.046) / 0.04, q.z / 0.025))
    nose = max(0.0, 1 - (v.co - hp(0.16, 0, -0.005)).length / 0.04)
    return (HEAD / NPART, face, min(1.0, sockets * 1.6 + nose))
def ear_fn(o, v, p, li):
    inner = max(0.0, -p.normal.y)
    return (EAR / NPART, inner, 0.0)
def wing_fn(o, v, p, li):
    r = wreg[li]
    if r == dk.R_MEMBRANE: return (MEMB / NPART, wpar[li][1], wpar[li][0])
    if r == dk.R_HORN: return (CLAW / NPART, 0.0, 0.6)
    return (SPAR / NPART, 0.0, 0.0)
set_mask(body, body_fn); set_mask(head, head_fn); set_mask(ears, ear_fn); set_mask(wing, wing_fn)
set_mask(tail, lambda o, v, p, li: (SKIN / NPART, 0.0, 0.0))
set_mask(jaw, lambda o, v, p, li: ((MOUTH if p.normal.z > 0.6 else HEAD) / NPART, 0.3, 0.0))
set_mask(mouth, lambda o, v, p, li: (MOUTH / NPART, 0.0, 0.0))
mane_top = max(v.co.z for v in mane.data.vertices)
set_mask(mane, lambda o, v, p, li: (MANE / NPART, 0.0, ssf(mane_top, mane_top - 0.35, v.co.z)))
pa = ko.data.attributes['pid'].data; ga = ko.data.attributes['grad'].data
set_mask(ko, lambda o_, v, p, li: (pa[v.index].value / NPART, 0.0, ga[v.index].value))
parts = [body, tail, head, ears, jaw, mouth, mane, ko, wing]
mat = bpy.data.materials.new('gargoyle'); mat.use_nodes = True
glow = bpy.data.materials.new('gargoyle_glow'); glow.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat); o.data.materials.append(glow)
for p in ko.data.polygons: p.material_index = 1 if round(pa[p.vertices[0]].value) == EYE else 0
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 4
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'cell', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    else:
        # detail: R = mottling noise, G = distance to the nearest stone plate's edge (the cracks), B = facing up
        # cell: each plate's own random tone
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 14); L(tc.outputs['Object'], mp.inputs['Vector'])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.6
        L(mp.outputs['Vector'], nz.inputs['Vector'])
        mp2 = N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (9, 9, 9); L(tc.outputs['Object'], mp2.inputs['Vector'])
        wv = N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 0.8; L(mp2.outputs['Vector'], wv.inputs['Vector'])
        mx = N('ShaderNodeMix'); mx.data_type = 'VECTOR'; mx.inputs['Factor'].default_value = 0.18
        L(mp2.outputs['Vector'], mx.inputs[4]); L(wv.outputs['Color'], mx.inputs[5])
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.0
        L(mx.outputs[1], vo.inputs['Vector'])
        vc = N('ShaderNodeTexVoronoi'); vc.feature = 'F1'; vc.inputs['Scale'].default_value = 1.0
        L(mx.outputs[1], vc.inputs['Vector'])
        if which == 'cell':
            L(vc.outputs['Color'], em.inputs[0])
        else:
            L(nz.outputs['Fac'], comb.inputs[0]); L(vo.outputs['Distance'], comb.inputs[1])
            geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
            ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
            L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail', 'cell'):
    graph(mat, which); graph(glow, which); bpy.ops.object.bake(type='EMIT')
for m in (mat, glow):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, C, AO = px('mask'), px('detail'), px('cell'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int);  aux = M[..., 1:2]; grad = M[..., 2:3]
mott = D[..., 0:1]; edge = D[..., 1:2]; top = D[..., 2:3]; cell = C[..., 0:1]
ao = (0.35 + 0.65 * np.clip(AO, 0, 1))[..., None]
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Blightwing Gargoyle: Classic's Stoneskin and Plagued Gargoyles, blue-grey stone, a white mane, dusky lavender
    # wings, eyes glowing plague-green.
    'gargoyle': dict(stone=rgb(112, 124, 150), light=rgb(184, 194, 214), dark=rgb(52, 56, 80), crack=rgb(34, 36, 54),
                     mane=rgb(222, 222, 216), mane_d=rgb(120, 124, 136), memb=rgb(104, 98, 128), memb_d=rgb(56, 52, 74),
                     memb_l=rgb(156, 146, 172), spar=rgb(70, 74, 98), ear=rgb(150, 110, 130), eye=rgb(170, 255, 90)),
    # Variants (material only): Gargoyle Sentry's dusk violet, and Stonespine's brown sandstone with red eyes.
    'gargoyle-variant-a': dict(stone=rgb(104, 90, 132), light=rgb(160, 146, 190), dark=rgb(50, 40, 72), crack=rgb(30, 24, 46),
                               mane=rgb(40, 38, 52), mane_d=rgb(16, 14, 22), memb=rgb(70, 54, 104), memb_d=rgb(34, 24, 56),
                               memb_l=rgb(120, 100, 160), spar=rgb(48, 40, 70), ear=rgb(120, 80, 120), eye=rgb(120, 230, 255)),
    'gargoyle-variant-b': dict(stone=rgb(150, 116, 86), light=rgb(206, 172, 132), dark=rgb(78, 56, 42), crack=rgb(48, 32, 24),
                               mane=rgb(70, 58, 50), mane_d=rgb(34, 26, 22), memb=rgb(118, 74, 60), memb_d=rgb(62, 36, 28),
                               memb_l=rgb(170, 118, 92), spar=rgb(84, 62, 48), ear=rgb(160, 96, 84), eye=rgb(255, 80, 120)),
}
COMMON = dict(claw=rgb(30, 30, 38), claw_l=rgb(196, 192, 182), horn=rgb(44, 44, 54), horn_l=rgb(170, 168, 160),
              tooth=rgb(238, 230, 204), tooth_d=rgb(170, 156, 120), mouth=rgb(70, 18, 30))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1); mo = (mott - 0.5)
    col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
    # Stone: lit on top, dark beneath, each plate its own tone, outlined by dark cracks with a pale lip beside them.
    st = mix(P['stone'], P['light'], np.clip(up_ * 0.55, 0, 1)); st = mix(st, P['dark'], np.clip(-up_ * 0.6, 0, 1))
    st = st * (0.92 + 0.16 * cell) * (1 + mo * 0.18)
    st = mix(st, P['light'], ss(0.03, 0.012, edge) * 0.25)
    st = mix(st, P['crack'], ss(0.012, 0.003, edge) * 0.8)
    stone = mix(st, P['dark'], np.clip(aux, 0, 1) * 0.55)
    col = np.where(sel(SKIN), stone, col)
    face = mix(st, P['light'], np.clip(aux, 0, 1) * 0.25); face = mix(face, P['crack'], np.clip(grad, 0, 1) * 0.75)
    col = np.where(sel(HEAD), face, col)
    col = np.where(sel(EAR), mix(st, P['ear'], np.clip(aux * 1.4, 0, 1) * 0.8), col)
    # The mane: white locks, darker toward the tips and in the hollows.
    col = np.where(sel(MANE), mix(P['mane'], P['mane_d'], np.clip(grad * 0.7 - mo * 1.5 + 0.05, 0, 1)), col)
    # The wings: dark at the arm, lighter out to the trailing edge, fine veins across the membrane.
    across = (aux * 8) % 1.0
    vein = np.clip(1 - np.abs(across - 0.5) * 9, 0, 1) * 0.0 + ss(0.06, 0.0, np.abs(((aux * 8 * 3) % 1.0) - 0.5) - 0.44)
    mb_ = mix(P['memb_d'], P['memb'], ss(0.0, 0.45, grad)); mb_ = mix(mb_, P['memb_l'], ss(0.55, 1.0, grad) * 0.7)
    mb_ = mb_ * (1 + mo * 0.25); mb_ = mix(mb_, P['memb_d'], vein * 0.5)
    col = np.where(sel(MEMB), mb_, col)
    col = np.where(sel(SPAR), mix(P['spar'], P['light'] * 0.8, np.clip(up_ * 0.4, 0, 1)) * (1 + mo * 0.15), col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_l'], np.clip(grad * 1.2 - 0.25, 0, 1)), col)
    col = np.where(sel(HORN), mix(P['horn'], P['horn_l'], np.clip(grad * 1.1 - 0.15, 0, 1)) * (1 + mo * 0.2), col)
    col = np.where(sel(TOOTH), mix(P['tooth_d'], P['tooth'], np.clip(0.3 + grad, 0, 1)), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    shade = np.where(sel(EYE), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(path)
for k, P_ in PAL.items(): save(paint(P_), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/gargoyle_texture.png'); TEX.image.name = 'gargoyle_texture'
L(TEX.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn = glow.node_tree; gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gt = gn.nodes.new('ShaderNodeTexImage'); gt.image = TEX.image
gn.links.new(gt.outputs['Color'], gb.inputs['Base Color']); gn.links.new(gt.outputs['Color'], gb.inputs['Emission Color'])
gb.inputs['Emission Strength'].default_value = 0.9
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
    if all(p.material_index == 0 for p in o.data.polygons) and o is not ko:
        o.data.materials.pop(index=1)

# ---- 7. The wings' motion, keyed into the clips the game plays (the KayKit clips leave the new bones at rest) --------
rig.data.pose_position = 'POSE'
rig.animation_data_create()
poser = dk.Poser(rig)
rad = math.radians
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def wing_pose(up, mid=0.0, sweep=0.0, fold=0.0):
    """Both wings: the arm raised `up` degrees, the forearm bent up by mid, swept back by sweep, the fingers folded down."""
    d = {}
    for s, Xs in (('L', 1), ('R', -1)):
        d[f'wing1.{s}'] = [(Y_, -Xs * rad(up)), (Z_, Xs * rad(sweep))]
        d[f'wing2.{s}'] = [(Y_, -Xs * rad(mid))]
        for i in range(4): d[f'finger{i}.{s}'] = [(Y_, Xs * rad(fold * (0.5 + 0.25 * i)))]
    return d
def key_wings(clip, fn):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(6, int(round(f1 - f0)))
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n; t = k / n
        for b, rots in fn(t).items():
            pb = rig.pose.bones[b]; pb.rotation_quaternion = poser.q(b, rots)
            pb.keyframe_insert('rotation_quaternion', frame=fr)
TAU = math.tau
def sm(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
# Idle: breathing, the wings flexing a little, the fingers flicking
key_wings('Idle', lambda t: wing_pose(4 * math.sin(TAU * t), 4 * math.sin(TAU * t - 0.7), 0, 4 * math.sin(TAU * t - 1.2)))
# Run: two beats of the wings a stride, the forearm lagging, swept back
key_wings('Running_A', lambda t: wing_pose(-4 + 16 * math.sin(2 * TAU * t), 9 * math.sin(2 * TAU * t - 0.9), 10, 6 + 6 * math.sin(2 * TAU * t - 1.4)))
# The rake: the wings flung high on the wind-up, driven down as the claws strike, then settling
def rake(t):
    if t < 0.42: e = sm(t / 0.42); return wing_pose(24 * e, 12 * e, -6 * e, -8 * e)
    k = sm((t - 0.42) / 0.2); r = sm((t - 0.62) / 0.38)
    return wing_pose(24 - 46 * k + 22 * r, 12 - 22 * k + 10 * r, -6 + 10 * k - 4 * r, -8 + 14 * k - 6 * r)
key_wings('Dualwield_Melee_Attack_Slice', rake)
key_wings('Hit_A', lambda t: wing_pose(18 * math.sin(math.pi * t), 10 * math.sin(math.pi * t), 6 * math.sin(math.pi * t), -6 * math.sin(math.pi * t)))
# Death: the wings fold and sag as he goes down
key_wings('Death_A', lambda t: wing_pose(-38 * sm(t * 1.3), -24 * sm(t * 1.3), 22 * sm(t * 1.3), 30 * sm(t * 1.2)))
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

# ---- 8. Export -------------------------------------------------------------------------------------------------------
keep = parts
print('GARGOYLE triangles', sum(tris(o) for o in keep), {o.name: tris(o) for o in keep})
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/gargoyle.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in keep)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/gargoyle.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/gargoyle.glb')
