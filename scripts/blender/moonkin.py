# The moonkin (Classic's owlbeasts of Darkshore, Winterspring, the Hinterlands and Feralas: the wildkin), built in the
# broad Vanilla WoW style on KayKit's Barbarian rig: his armature and every one of the Adventurers' animations kept, all
# his meshes set aside, and a new body grown round the bones from soft blobs (metaballs, so the forms run smoothly into
# one another, as the bear's and the worgen's), skinned with bone-heat weights and smooth-shaded.
# What sells a moonkin at phone distance: a great pear of a body on short thick legs, a round belly of pale scaled
# feathers under a dark shaggy mantle over the shoulders; an owl's head, small on the body, with a broad flat face, a
# big hooked yellow beak gaping open, a beard of pale feathers spilling down the chest and pointed ear tufts out to the
# sides; tall branching antlers; long arms that are wings, hung with long white-tipped feathers, ending in yellow hands
# with three black talons; big yellow bird's feet with talons; round stone charms with feather tassels hung round the
# mantle. (Reference brief: mobs/moonkin/reference-brief.md on the models branch.)
#
# Two roles, one script (the same body, so they always match):
#   moonkin        the Moonkin Thrasher: the common moonkin, Darkshore's brown and cream, claws.
#   moonkincaster  the Moonkin Starcaller: the oracle, blue and pale cyan (as Classic's Moonkin Oracle), the charms'
#                  eyes glowing, an orb of moonlight in each hand (a glow material, moonkincaster_glow).
#
#   python scripts/blender/moonkin.py <KayKit Adventurers dir> <out dir>
# writes <out>/moonkin.glb, <out>/moonkincaster.glb, moonkin.blend and the textures (the Highland Owlbeast's atlas,
# moonkin-owlbeast, drawn on the moonkin's model in game; and two colour variants).
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(33)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Moonkin_Rig'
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
def family(name, res=0.018):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    return e
def tube(mb, a, b, ra, rb, n=5):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t)
def along(d): return V((0, 1, 0)).rotation_difference(d)
def frame(d, n):
    """A rotation taking local Y along d and local Z along n (made square to d)."""
    d = d.normalized(); n = (n - d * n.dot(d)).normalized(); x = d.cross(n)
    return Matrix((x, d, n)).transposed().to_quaternion()
def lock(mb, a, d, L, r0, n=4, curl=V((0, 0, 0)), flat=0.8):
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 * (1 - 0.72 * t), flat, 1.35, flat, rot=along(dd))
        p = p + dd * (L / (n - 1))
WINGT = []
def feather(mb, a, d, nrm, L, w, n=5, thick=0.42, curl=V((0, 0, 0))):
    """A broad flat feather: a chain of flattened blobs, w wide, lying square to nrm, narrowing to a point."""
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, w * (1 - 0.7 * t * t), 1.0, 1.5, thick, rot=frame(dd, nrm)); WINGT.append((p.copy(), t))
        p = p + dd * (L / (n - 1))

F = V((0, -1, 0)); UP = V((0, 0, 1)); X = V((1, 0, 0)); BK = V((0, 1, 0))
mb, mbo = family('MoonkinBody')
# The trunk: a great pear, the belly round and low, the shoulders broad under a mantle, the neck short.
blob(mb, V((0, -0.05, 0.56)), 0.27, 1.15, 1.0, 1.0)
blob(mb, V((0, -0.07, 0.76)), 0.3, 1.1, 1.05, 1.1)
blob(mb, V((0, 0.04, 0.82)), 0.25, 1.1, 0.95, 1.1)
blob(mb, V((0, -0.03, 0.99)), 0.25, 1.2, 0.95, 1.0)
blob(mb, V((0, 0.03, 1.12)), 0.2, 1.55, 0.9, 0.8)      # the mantle across the shoulders
blob(mb, V((0, -0.03, 1.25)), 0.12)                    # the neck
for s in (1, -1):
    blob(mb, V((0.2 * s, 0.01, 1.12)), 0.13, 1.0, 1.0, 1.0)
    tube(mb, V((0.26 * s, 0, 1.11)), V((0.45 * s, 0, 1.107)), 0.085, 0.075, 4)
    tube(mb, V((0.46 * s, 0, 1.107)), V((0.71 * s, 0, 1.107)), 0.072, 0.06, 6)
    blob(mb, V((0.8 * s, 0, 1.105)), 0.062, 1.4, 1.15, 0.8)                     # the hand
    for y in (-0.045, 0.0, 0.045):                                             # three thick fingers
        tube(mb, V((0.84 * s, y, 1.1)), V((0.93 * s, y * 1.35, 1.085)), 0.032, 0.026, 4)
    # Legs: great feathered thighs (pantaloons) to the ankle, a short scaled shin, a big bird's foot.
    blob(mb, V((0.17 * s, -0.01, 0.37)), 0.15, 1.05, 1.05, 1.25)
    tube(mb, V((0.17 * s, 0.0, 0.26)), V((0.17 * s, 0.01, 0.1)), 0.075, 0.055, 4)
    blob(mb, V((0.17 * s, -0.03, 0.05)), 0.06, 1.25, 1.3, 0.62)
    for dx in (-0.065, 0.0, 0.065):                                            # three toes forward
        tube(mb, V((0.17 * s, -0.05, 0.04)), V((0.17 * s + dx * 1.3, -0.2, 0.03)), 0.034, 0.024, 4)
    tube(mb, V((0.17 * s, 0.02, 0.04)), V((0.17 * s, 0.1, 0.03)), 0.03, 0.022, 3)  # and one back
    for k in range(5):                                                         # shaggy pantaloons over the shin
        a = math.radians(-70 + 35 * k) * s
        root = V((0.17 * s + math.sin(a) * 0.13, -0.01 + math.cos(a) * 0.12 * (1 if k != 2 else 0.6), 0.3))
        lock(mb, root, V((math.sin(a) * 0.25, math.cos(a) * 0.15, -1)), 0.14, 0.05, n=3)
# The mantle's fringe: long shaggy locks lying down over the chest, the back and the tops of the arms.
for k in range(15):
    a = math.radians(-160 + 320 * k / 14)
    out = V((math.sin(a), -math.cos(a), 0))
    z = 1.04 + 0.05 * abs(math.sin(a)) - (0.04 if abs(a) < 0.4 else 0)
    root = V((math.sin(a) * 0.29, -math.cos(a) * 0.2 + 0.01, z))
    lock(mb, root, out * 0.45 - UP, 0.16 + 0.04 * (k % 2), 0.06, n=3)
bpy.context.view_layer.update()

# Wing feathers: long, broad, white-tipped feathers hung from the back of each arm (in the T-pose they reach back and
# out along the arm, so with the arms down they hang down the sides and trail behind).
wb, wbo = family('MoonkinWing', 0.014)
for s in (1, -1):
    for k in range(9):
        x = 0.27 + 0.065 * k
        L = 0.26 + 0.14 * math.sin(math.pi * min(1, (k + 1) / 8)) + R.uniform(-0.02, 0.02)
        d = V((1.0 * s, 0.3, 0.45)); nrm = V((-0.4 * s, -0.5, 1)).normalized()
        feather(wb, V((x * s, 0.03, 1.13 - 0.006 * k)), d, nrm, L * 1.35, 0.055, n=5, thick=0.6, curl=V((0, 0.15, 0.1)))
    for k in range(5):  # an under-row, shorter, under the forearm
        x = 0.36 + 0.08 * k; d = V((0.8 * s, 0.25, -0.35)); nrm = V((0, -0.8, 1)).normalized()
        feather(wb, V((x * s, 0.0, 1.075)), d, nrm, 0.2 + 0.02 * k, 0.04, n=4, thick=0.6)
bpy.context.view_layer.update()

# The head: an owl's, broad and flat-faced, small on the body; ear tufts out to the sides; a beard of pale feathers.
HC = V((0, -0.08, 1.4))
def hp(f, x, u): return HC + F * f + X * x + UP * u
hb, hbo = family('MoonkinHead', 0.012)
blob(hb, hp(0.0, 0, 0.0), 0.145, 1.12, 1.0, 1.0)
blob(hb, hp(0.06, 0, -0.03), 0.13, 1.12, 0.6, 1.1)              # the flat face
for s in (1, -1):
    blob(hb, hp(0.12, 0.055 * s, 0.055), 0.04, 1.5, 0.9, 0.75)    # brows, low over the eyes
    blob(hb, hp(0.05, 0.1 * s, -0.04), 0.07, 1.0, 1.0, 1.1)       # cheeks
    lock(hb, hp(-0.01, 0.12 * s, 0.05), X * s + UP * 0.55 + BK * 0.3, 0.22, 0.06, n=4, flat=0.6)   # ear tufts
hb_beard, beo = family('MoonkinBeard', 0.012)
for k in range(9):
    x = (k - 4) * 0.026
    lock(hb_beard, hp(0.1 - abs(k - 4) * 0.014, x, -0.09), F * 0.3 - UP + X * x * 1.5, 0.27 - abs(k - 4) * 0.022 + R.uniform(-0.02, 0.02), 0.068, n=5, flat=0.62)
for s in (1, -1):
    lock(hb_beard, hp(0.05, 0.1 * s, -0.05), F * 0.15 - UP + X * s * 0.4, 0.22, 0.05, n=4, flat=0.55)
# The beak: a big hooked upper beak, the lower one gaping open, a red mouth between.
bk, bko = family('MoonkinBeak', 0.008)
for i in range(9):
    t = i / 8
    p = hp(0.1 + 0.115 * t - 0.025 * t ** 4, 0, 0.012 - 0.125 * t ** 2.2)
    blob(bk, p, 0.064 * (1 - 0.72 * t), 1.0 - 0.35 * t, 1.0, 1.1 - 0.15 * t, stiff=2.5)
lb, lbo = family('MoonkinJaw', 0.008)
for i in range(5):
    t = i / 4
    blob(lb, hp(0.09 + 0.085 * t, 0, -0.09 - 0.065 * t), 0.042 * (1 - 0.5 * t), 1.3 - 0.3 * t, 1.0, 0.6, stiff=2.5)
mo, moo = family('MoonkinMouth', 0.008)
blob(mo, hp(0.1, 0, -0.06), 0.044, 1.1, 1.2, 0.85)
blob(mo, hp(0.145, 0, -0.085), 0.032, 1.0, 1.0, 0.8)
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
body = to_mesh(mbo, 'Moonkin_Body'); wing = to_mesh(wbo, 'Moonkin_Wings'); head = to_mesh(hbo, 'Moonkin_Head')
beard = to_mesh(beo, 'Moonkin_Beard'); beak = to_mesh(bko, 'Moonkin_Beak'); jaw = to_mesh(lbo, 'Moonkin_Jaw'); mouth = to_mesh(moo, 'Moonkin_Mouth')
for o in (mbo, wbo, hbo, beo, bko, lbo, moo): bpy.data.objects.remove(o)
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
tidy(body, 0.012, 0.07); tidy(wing, 0.01, 0.1); tidy(head, 0.008, 0.1); tidy(beard, 0.008, 0.12); tidy(beak, 0.005, 0.12); tidy(jaw, 0.005, 0.15); tidy(mouth, 0.006, 0.3)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
from mathutils.kdtree import KDTree
kdw = KDTree(len(WINGT))
for i, (pp, _) in enumerate(WINGT): kdw.insert(pp, i)
kdw.balance()
wingt = [WINGT[kdw.find(v.co)[1]][1] for v in wing.data.vertices]   # (each vertex's place along its feather, 0 root to 1 tip)
print('TRIS body', tris(body), 'wing', tris(wing), 'head', tris(head), 'beard', tris(beard), 'beak', tris(beak), 'jaw', tris(jaw))

# ---- 2. Skin: bone heat on the body (the IK and control bones kept out); the wings by their place along the arm;
#         the head's pieces ride the head bone ----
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
for o in (head, beard, beak, jaw, mouth): rigid(o, 'head')
def arm_weights(x):
    """Weights along one arm by distance out from the body (|x|), blended across each joint."""
    x = abs(x); out = []
    for name, a, b in (('chest', 0.0, 0.212), ('upperarm', 0.212, 0.454), ('lowerarm', 0.454, 0.713), ('hand', 0.713, 2.0)):
        lo = max(0.0, min(1.0, (x - a + 0.05) / 0.1)); hi = max(0.0, min(1.0, (b + 0.05 - x) / 0.1))
        w = min(lo, hi)
        if w > 0: out.append((name, w))
    tot = sum(w for _, w in out); return [(n, w / tot) for n, w in out]
for v in wing.data.vertices:
    co = v.co; dist = math.hypot(co.y, co.z - 1.1)
    for n, w in arm_weights(abs(co.x) - 0.55 * dist):
        g = n if n == 'chest' else f"{n}.{'l' if co.x > 0 else 'r'}"
        vg = wing.vertex_groups.get(g) or wing.vertex_groups.new(name=g); vg.add([v.index], w, 'REPLACE')
wing.modifiers.new('Armature', 'ARMATURE').object = rig; wing.parent = rig
me = body.data; gname = {g.index: g.name for g in body.vertex_groups}

# ---- 3. Parts: talons, eyes, antlers, the stone charms and their tassels ----------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm0)
hbm = bmesh.new(); hbm.from_mesh(head.data); hbvh = BVHTree.FromBMesh(hbm)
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

FEATHER, SKIN, CLAW, BEAK, MOUTH, EYE, ANTLER, STONE, HOLE, TASSEL, ORB, SHINE, WING, BEARD, HEAD = range(15)
NPART = 15.0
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
    def ring(self, c, axis, r, h, pid, w, seg=16, thick=0.012, sq=1.0):
        """A band: a short thick-walled cylinder round axis (a bracer)."""
        axis = axis.normalized(); a = axis.cross(V((0, 0, 1)) if abs(axis.z) < 0.9 else V((1, 0, 0))).normalized(); b = axis.cross(a)
        rows = []
        for k, (dh, rr) in enumerate(((-h / 2, r), (-h / 2 + 0.008, r + thick), (h / 2 - 0.008, r + thick), (h / 2, r))):
            rows.append([self._add(c + axis * dh + (a * math.cos(2 * math.pi * j / seg) * (sq if abs(a.y) > 0.5 else 1) + b * math.sin(2 * math.pi * j / seg) * (sq if abs(b.y) > 0.5 else 1)) * rr, w, pid, k / 3) for j in range(seg)])
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(seg): j2 = (j + 1) % seg; self.faces.append((r0[j], r0[j2], r1[j2], r1[j]))
    def flap(self, top_c, down, across, L, W, T, pid, w, curve=V((0, 0, 0)), point=0.5, rows=5, cols=5):
        """A flap of cloth hanging from top_c: W wide, L long, T thick, narrowing to a point; curve bows it."""
        down = down.normalized(); across = across.normalized(); n = down.cross(across).normalized()
        grid = {}
        for i in range(rows + 1):
            t = i / rows; half = W / 2 * (1 - point * t * t)
            for j in range(cols + 1):
                u = j / cols - 0.5
                p = top_c + down * (L * t) + across * (u * 2 * half) + curve * (t * t) + n * (0.012 * (1 - abs(2 * u)))
                for sd in (0, 1): grid[(i, j, sd)] = self._add(p + n * (T / 2 if sd == 0 else -T / 2), w, pid, t)
        for i in range(rows):
            for j in range(cols):
                a, b, c, d = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
                self.faces.append(tuple(grid[k + (0,)] for k in (a, b, c, d)))
                self.faces.append(tuple(grid[k + (1,)] for k in (d, c, b, a)))
        for i in range(rows):
            for j in (0, cols):
                a, d = (i, j), (i + 1, j)
                q = (grid[a + (0,)], grid[d + (0,)], grid[d + (1,)], grid[a + (1,)])
                self.faces.append(q if j == 0 else tuple(reversed(q)))
        for j in range(cols):
            a, b = (rows, j), (rows, j + 1)
            self.faces.append((grid[a + (0,)], grid[b + (0,)], grid[b + (1,)], grid[a + (1,)]))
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

    def disc(self, c, nrm, r, t, pid, w, seg=14):
        """A flat round charm: r across, t thick, its face to nrm."""
        nrm = nrm.normalized(); a = nrm.cross(UP if abs(nrm.z) < 0.9 else X).normalized(); b = nrm.cross(a)
        rows = []
        for (dn, rr) in ((-t / 2, r * 0.85), (-t / 2 + t * 0.25, r), (t / 2 - t * 0.25, r), (t / 2, r * 0.85)):
            rows.append([self._add(c + nrm * dn + (a * math.cos(2 * math.pi * j / seg) + b * math.sin(2 * math.pi * j / seg)) * rr, w, pid, 0.0) for j in range(seg)])
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(seg): j2 = (j + 1) % seg; self.faces.append((r0[j], r0[j2], r1[j2], r1[j]))
        self.faces.append(tuple(reversed(rows[0]))); self.faces.append(tuple(rows[-1]))

HW = [('head', 1.0)]
def W(**k): return list(k.items())
kit = Part('Moonkin_Kit')
# Eyes: small, glossy black, a pin of light in each; set deep under the brows.
for s in (1, -1):
    dv = F * 0.85 + X * s * 0.5
    h = cast(hp(0.1, 0.058 * s, 0.022) + dv, -dv, hbvh)
    if h:
        c = h[0] - h[1] * 0.006
        kit.ball(c, 0.022, EYE, HW, sq=(1.15, 1.0, 1.0), seg=12, ring=8)
        kit.ball(c + (h[1] * 0.9 + UP * 0.6 + X * s * 0.2).normalized() * 0.02, 0.0055, SHINE, HW, seg=6, ring=4)
# Antlers: a tall branching pair, the beams sweeping up and out, four tines each.
def antler(s):
    root = hp(-0.025, 0.065 * s, 0.1); d = V((0.6 * s, 0.15, 1)).normalized(); L = 0.55
    bend = V((0.55 * s, 0.3, -0.15))
    kit.spike(root, d, L, 0.042, 0.04, X, ANTLER, HW, bend=bend, bendk=0.35, sides=8)
    def on(t):
        dd = (d + bend * 0.35 * t * t).normalized(); return root + dd * (L * t)
    for t, td, tl in ((0.16, V((0.25 * s, -1, 0.6)), 0.16), (0.4, V((-0.1 * s, -0.35, 1)), 0.24), (0.6, V((0.95 * s, -0.2, 0.6)), 0.2), (0.78, V((0.1 * s, 0.3, 1)), 0.17)):
        kit.spike(on(t) - d * 0.01, td, tl, 0.027, 0.025, X, ANTLER, HW, bend=UP, bendk=0.3, sides=7)
for s in (1, -1): antler(s)
# Talons: three long black hooks from each hand, curving down; three from each foot, one behind.
for s, sd in ((1, 'l'), (-1, 'r')):
    for y in (-0.045, 0.0, 0.045):
        h = cast(V((1.2 * s, y * 1.4, 1.085)), V((-s, 0, 0)))
        if h: kit.spike(h[0] - X * s * 0.012, V((s, y * 1.5, -0.2)), 0.14, 0.022, 0.02, V((0, 1, 0)), CLAW, W(**{f'hand.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.9, sides=7)
    for dx in (-0.065, 0.0, 0.065):
        tip = V((0.17 * s + dx * 1.3, -0.2, 0.03)); d = (tip - V((0.17 * s, -0.05, 0.04))).normalized()
        h = cast(tip + d * 0.3, -d)
        if h: kit.spike(h[0] - d * 0.01, d + V((0, 0, -0.25)), 0.085, 0.02, 0.018, X, CLAW, W(**{f'toes.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.8, sides=7)
    h = cast(V((0.17 * s, 0.4, 0.03)), V((0, -1, 0)))
    if h: kit.spike(h[0] - BK * 0.01, V((0, 1, -0.3)), 0.06, 0.018, 0.016, X, CLAW, W(**{f'foot.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.8, sides=7)
# The charms: round stones with three hollows (two eyes and a mouth), hung round the mantle's edge, a feather tassel under each.
for k in range(9):
    a = math.radians(-140 + 280 * k / 8)
    out = V((math.sin(a), -math.cos(a), 0)); z = 1.06 + 0.07 * abs(math.sin(a)) ** 1.5 - (0.05 if abs(a) < 0.5 else 0)
    h = cast(V((0, 0.0, z)) + out * 0.8, -out)
    if not h: continue
    n = (h[1] * 0.7 + out * 0.3).normalized(); c = h[0] + n * 0.02; wts = face_weights(h[2], h[0])
    kit.disc(c, n, 0.055, 0.024, STONE, wts)
    side = n.cross(UP).normalized(); up2 = side.cross(n).normalized()
    for dx, dz, rr in ((0.02, 0.012, 0.009), (-0.02, 0.012, 0.009), (0.0, -0.02, 0.01)):
        kit.ball(c + n * 0.011 + side * dx + up2 * dz, rr, HOLE, wts, sq=(1, 1, 1), seg=8, ring=5)
    kit.spike(c - up2 * 0.064 + n * 0.005, -up2 + n * 0.12, 0.17, 0.034, 0.011, side, TASSEL, wts, sides=8,
              prof=((0.0, 0.3), (0.2, 0.85), (0.5, 1.0), (0.78, 0.75), (0.92, 0.4)))
    kit.ball(c - up2 * 0.058 + n * 0.005, 0.012, STONE, wts, seg=8, ring=5)   # the bead the tassel hangs from
ko = kit.build()
orb = Part('MoonkinC_Orbs')
for s, sd in ((1, 'l'), (-1, 'r')):
    orb.ball(V((0.93 * s, -0.12, 1.1)), 0.065, ORB, W(**{f'hand.{sd}': 1.0}), seg=14, ring=9)
oo = orb.build()

# ---- 4. Posture: leaning a little forward, the head thrust forward and down; long arms, big hands ---------------------
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
bend('spine', 6); bend('chest', 14); bend('head', -8)
STRETCH = {'upperarm': (1, 1.05, 1), 'lowerarm': (1, 1.2, 1), 'hand': (1.25, 1.25, 1.25)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL' if b_ == 'upperarm' else 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
bpy.context.view_layer.update()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Moonkin') and o.users_collection[0] != removed]
for ob in MESHES:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for ob in MESHES: ob.modifiers.new('Armature', 'ARMATURE').object = rig
for side in ('l', 'r'):
    for b_ in STRETCH: rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = pale (the belly; the face), B = dark (the mantle) or a part's own gradient.
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def set_mask(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p), 1)
hc_now = sum((v.co for v in head.data.vertices), V()) / len(head.data.vertices)
fwd = V((0, -1, 0))
bodyc = sum((v.co for v in body.data.vertices), V()) / len(body.data.vertices)
def body_fn(o, v, p):
    co = v.co; b = dom(o, v)
    if b.startswith(('hand', 'wrist', 'foot', 'toes')) or (b.startswith('lowerleg') and co.z < 0.17):
        return (SKIN / NPART, 0.0, 0.0)
    # the belly: the front of the trunk below the mantle, an oval
    belly = ss(-0.02, -0.14, co.y) * (1 - ss(0.16, 0.28, abs(co.x))) * (1 - ss(0.98, 1.05, co.z)) * ss(0.3, 0.42, co.z)
    # the mantle: shoulders, upper chest and back, upper arms; its edge ragged
    ang = math.atan2(co.x, -co.y)
    edge = 1.0 + 0.04 * abs(math.sin(ang)) - 0.03 * math.cos(ang) + 0.035 * math.sin(ang * 9) - (0.12 if co.y > 0.05 else 0)
    mantle = ss(edge - 0.015, edge + 0.015, co.z) if abs(co.x) < 0.42 else 0.0
    return (FEATHER / NPART, belly, mantle)
def head_fn(o, v, p):
    rel = v.co - hc_now
    face = ss(0.0, 0.08, rel.dot(fwd)) * (1 - ss(0.03, 0.1, rel.z)) * (1 - ss(0.09, 0.13, abs(rel.x)))
    return (HEAD / NPART, face, 0.0)
def wing_fn(o, v, p):
    return (WING / NPART, 0.0, wingt[v.index])
set_mask(body, body_fn); set_mask(head, head_fn); set_mask(wing, wing_fn)
set_mask(beard, lambda o, v, p: (BEARD / NPART, 0.0, ss(1.38, 1.15, v.co.z)))
set_mask(beak, lambda o, v, p: (BEAK / NPART, 0.0, ss(1.4, 1.3, v.co.z)))
set_mask(jaw, lambda o, v, p: ((MOUTH if p.normal.z > 0.5 else BEAK) / NPART, 0.0, 0.5))
set_mask(mouth, lambda o, v, p: (MOUTH / NPART, 0.0, 0.0))
for o in (ko, oo):
    pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    set_mask(o, lambda o_, v, p: (pa[v.index].value / NPART, 0.0, ga[v.index].value))
parts = [body, wing, head, beard, beak, jaw, mouth, ko, oo]
mat = bpy.data.materials.new('moonkin'); mat.use_nodes = True
glow = bpy.data.materials.new('moonkin_glow'); glow.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat); o.data.materials.append(glow)
for o in (ko, oo):
    pa = o.data.attributes['pid'].data
    for p in o.data.polygons: p.material_index = 1 if round(pa[p.vertices[0]].value) in (HOLE, ORB) else 0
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
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    else:  # feather strokes hanging down (R), feather scales (G: distance to the scale's edge), facing up (B)
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (60, 60, 8); L(tc.outputs['Object'], mp.inputs['Vector'])
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.65
        L(mp.outputs['Vector'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[0])
        mp2 = N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (17, 17, 12); L(tc.outputs['Object'], mp2.inputs['Vector'])
        vo = N('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Scale'].default_value = 1.0
        L(mp2.outputs['Vector'], vo.inputs['Vector'])
        sp1 = N('ShaderNodeSeparateXYZ'); sp2 = N('ShaderNodeSeparateXYZ'); L(mp2.outputs['Vector'], sp1.inputs[0]); L(vo.outputs['Position'], sp2.inputs[0])
        dz = N('ShaderNodeMath'); dz.operation = 'SUBTRACT'; L(sp2.outputs['Z'], dz.inputs[0]); L(sp1.outputs['Z'], dz.inputs[1])
        mz = N('ShaderNodeMath'); mz.operation = 'MULTIPLY_ADD'; mz.inputs[1].default_value = 0.7; mz.inputs[2].default_value = 0.5; mz.use_clamp = True
        L(dz.outputs[0], mz.inputs[0]); L(mz.outputs[0], comb.inputs[1])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail'):
    graph(mat, which); graph(glow, which); bpy.ops.object.bake(type='EMIT')
for m in (mat, glow):
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, AO = px('mask'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); pale = M[..., 1:2]; grad = M[..., 2:3]
streak = D[..., 0:1]; scale = D[..., 1:2]; top = D[..., 2:3]
ao = (0.4 + 0.6 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Moonkin Thrasher: Darkshore's moonkin, brown flanks and wings, a cream belly, a dark brown mantle, pale antlers.
    'moonkin': dict(flank=rgb(150, 106, 56), flank_d=rgb(84, 56, 28), belly=rgb(236, 230, 210), belly_d=rgb(160, 150, 128),
                    mantle=rgb(66, 46, 32), mantle_l=rgb(118, 90, 64), face=rgb(222, 214, 198), tip=rgb(238, 234, 222),
                    skin=rgb(240, 170, 50), skin_d=rgb(176, 90, 24), antler=rgb(204, 194, 170), antler_d=rgb(120, 104, 84),
                    stone=rgb(150, 180, 178), hole=rgb(30, 36, 40), tassel=rgb(170, 200, 194), orb=rgb(225, 200, 255)),
    # The Moonkin Starcaller: Classic's Moonkin Oracle, deep blue and teal, pale cyan belly, teal antlers, glowing charms.
    'moonkincaster': dict(flank=rgb(44, 104, 150), flank_d=rgb(18, 46, 86), belly=rgb(186, 230, 242), belly_d=rgb(110, 160, 190),
                          mantle=rgb(22, 34, 92), mantle_l=rgb(52, 72, 150), face=rgb(190, 222, 236), tip=rgb(214, 244, 250),
                          skin=rgb(110, 176, 214), skin_d=rgb(40, 80, 140), antler=rgb(84, 196, 196), antler_d=rgb(26, 96, 110),
                          stone=rgb(214, 170, 82), hole=rgb(150, 236, 255), tassel=rgb(130, 220, 230), orb=rgb(225, 200, 255)),
    # Variants (material only): the white Raging Moonkin / Winterspring owlbeast, and the red-and-black Hinterlands one.
    'moonkin-variant-a': dict(flank=rgb(214, 224, 238), flank_d=rgb(140, 160, 196), belly=rgb(248, 250, 254), belly_d=rgb(170, 190, 214),
                              mantle=rgb(32, 48, 112), mantle_l=rgb(70, 92, 170), face=rgb(214, 232, 244), tip=rgb(200, 240, 250),
                              skin=rgb(70, 110, 190), skin_d=rgb(28, 48, 110), antler=rgb(80, 186, 196), antler_d=rgb(24, 90, 110),
                              stone=rgb(214, 150, 70), hole=rgb(70, 40, 20), tassel=rgb(150, 230, 240), orb=rgb(225, 200, 255)),
    'moonkin-variant-b': dict(flank=rgb(178, 58, 26), flank_d=rgb(96, 22, 10), belly=rgb(236, 196, 116), belly_d=rgb(170, 110, 50),
                              mantle=rgb(32, 30, 36), mantle_l=rgb(80, 76, 86), face=rgb(70, 66, 72), tip=rgb(70, 64, 70),
                              skin=rgb(240, 170, 50), skin_d=rgb(176, 90, 24), antler=rgb(70, 64, 60), antler_d=rgb(28, 24, 22),
                              stone=rgb(150, 160, 160), hole=rgb(30, 30, 34), tassel=rgb(150, 150, 150), orb=rgb(225, 200, 255)),
    # The Highland Owlbeast (2026-12-15): the Hinterlands' red-and-black owlbeast (Classic's Primitive and Vicious
    # Owlbeasts): a blue-black mantle, face and antlers, flame-red arms and legs, a belly from gold to orange, black-tipped
    # wing feathers, a dark beak, bone-white charms. Drawn bigger, as the elites.
    'moonkin-owlbeast': dict(flank=rgb(200, 56, 20), flank_d=rgb(108, 20, 10), belly=rgb(252, 214, 112), belly_d=rgb(214, 118, 36),
                             mantle=rgb(28, 30, 44), mantle_l=rgb(98, 106, 134), face=rgb(104, 108, 126), tip=rgb(34, 34, 44),
                             skin=rgb(196, 92, 34), skin_d=rgb(104, 34, 14), antler=rgb(66, 64, 72), antler_d=rgb(20, 20, 26),
                             stone=rgb(214, 204, 178), hole=rgb(34, 28, 26), tassel=rgb(140, 150, 164), orb=rgb(225, 200, 255),
                             beak=rgb(112, 110, 120), beak_d=rgb(40, 38, 46)),
}
COMMON = dict(claw=rgb(28, 28, 34), claw_l=rgb(190, 190, 200), beak=rgb(250, 202, 56), beak_d=rgb(176, 110, 18), mouth=rgb(176, 36, 48),
              eye=rgb(14, 12, 16), shine=rgb(255, 255, 255))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.4, -1, 1); up_ = np.clip((top - 0.5) * 2, -1, 1)
    sc = np.clip(scale, 0, 1)                           # 1 at a scale's lower tip, 0 under the scale above
    col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
    # feathers: streaked flanks, the belly in pale scales with dark rims, the mantle dark with lighter streaks
    fl = mix(P['flank'], P['flank_d'], np.clip(-up_, 0, 1) * 0.5) * (1 + st * 0.22)
    bl = mix(P['belly_d'], P['belly'], np.clip(sc * 1.6 - 0.15, 0, 1) ** 0.7) * (0.96 + 0.05 * st)
    mn = mix(P['mantle'], P['mantle_l'], np.clip(st * 0.9, 0, 1) * 0.6)
    fe = mix(fl, bl, np.clip(pale * 1.15, 0, 1))
    fe = mix(fe, mn, np.clip(grad, 0, 1))
    # the head: the dark crown (grad) round a pale face (pale)
    col = np.where(sel(FEATHER), fe, col)
    wg = mix(P['flank_d'], P['flank'], np.clip(grad * 3, 0, 1)); wg = mix(wg, P['tip'], np.clip((grad - 0.5) * 3, 0, 1))
    hd = mix(mn * 0.9, P['face'] * (1 + st * 0.15), np.clip(pale, 0, 1))
    col = np.where(sel(HEAD), hd, col)
    col = np.where(sel(WING), wg * (1 + st * 0.25), col)
    col = np.where(sel(BEARD), mix(P['face'], P['face'] * 0.7, np.clip(grad * 0.5 - st * 0.3, 0, 1)), col)
    col = np.where(sel(SKIN), mix(P['skin'], P['skin_d'], np.clip(0.3 - up_ * 0.5 + (1 - sc) * 0.35, 0, 1)), col)
    col = np.where(sel(CLAW), mix(P['claw_l'], P['claw'], np.clip(0.2 + grad * 1.1, 0, 1)), col)
    col = np.where(sel(BEAK), mix(P['beak'], P['beak_d'], np.clip(grad * 0.8 + np.clip(-up_, 0, 1) * 0.3, 0, 1)), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(SHINE), P['shine'] * np.ones_like(col), col)
    col = np.where(sel(ANTLER), mix(P['antler_d'], P['antler'], np.clip(0.35 + grad * 0.9 + up_ * 0.2, 0, 1)), col)
    col = np.where(sel(STONE), P['stone'] * (0.85 + 0.25 * np.clip(top, 0, 1)), col)
    col = np.where(sel(HOLE), P['hole'] * np.ones_like(col), col)
    col = np.where(sel(TASSEL), mix(P['tassel'], P['tassel'] * 0.6, np.clip(grad, 0, 1)) * (1 + st * 0.2), col)
    col = np.where(sel(ORB), P['orb'] * np.ones_like(col), col)
    shade = np.where(sel(HOLE) | sel(ORB) | sel(SHINE), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(192, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PAL.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.8; bsdf.inputs['Specular IOR Level'].default_value = 0.25
TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/moonkin_texture.png'); TEX.image.name = 'moonkin_texture'
L(TEX.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn = glow.node_tree; gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gt = gn.nodes.new('ShaderNodeTexImage'); gt.image = TEX.image
gn.links.new(gt.outputs['Color'], gb.inputs['Base Color']); gn.links.new(gt.outputs['Color'], gb.inputs['Emission Color'])
gb.inputs['Emission Strength'].default_value = 0.8
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
    if all(p.material_index == 0 for p in o.data.polygons) and o not in (ko, oo):
        o.data.materials.pop(index=1)

# ---- 6. Export each role -------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/moonkin.blend')
for key, keep in (('moonkin', [body, wing, head, beard, beak, jaw, mouth, ko]), ('moonkincaster', [body, wing, head, beard, beak, jaw, mouth, ko, oo])):
    img = bpy.data.images.load(f'{OUT}/{key}_texture.png'); img.name = f'{key}_texture'
    TEX.image = img; gt.image = img
    mat.name = key; glow.name = f'{key}_glow'
    print(key.upper(), 'triangles', sum(tris(o) for o in keep))
    for o in bpy.data.objects: o.select_set(o == rig or o in keep)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{key}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
    print('WROTE', f'{OUT}/{key}.glb')
