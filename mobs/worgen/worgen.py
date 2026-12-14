# The worgen (Classic's wolf-men of Silverpine, Duskwood and Shadowfang Keep: the Nightbane, Moonrage and Bloodfang),
# built in the broad Vanilla WoW style on KayKit's Barbarian rig: his armature and every one of the Adventurers'
# animations kept, all his meshes set aside, and a new body grown round the bones from soft blobs (metaballs, so the
# forms run smoothly into one another, as the bear's and the worg's), skinned with bone-heat weights and smooth-shaded.
# What sells a worgen at phone distance: hunched, the head thrust forward under a great humped back and shoulders; a
# wolf's head with a long muzzle gaping open (pink gums, long fangs), tall ears laid back, a crest of pale hair down the
# crown, glowing eyes; huge forearms and hands with long black hooked claws hanging to the knees; a pinched waist; a
# pointed gold loincloth on a belt; brass bands with spikes on the forearms and shins, spikes on the shoulders; paws
# with claws. (Reference brief: mobs/worgen/reference-brief.md on the models branch.)
#
# Two roles, one script (the same body, so they always match):
#   worgen        the Grimhowl Ripper: the common worgen, deep blue-slate fur (as the Nightbane's), claws.
#   worgencaster  the Grimhowl Nightcaller: the shadow-weaver, pale silver-blue fur (as the Moonrage Darksouls'), a
#                 tattered violet mantle with a necklace of bones, and orbs of violet shadow in both hands (a glow
#                 material, worgencaster_glow).
#
#   python scripts/blender/worgen.py <KayKit Adventurers dir> <out dir>
# writes <out>/worgen.glb, <out>/worgencaster.glb, worgen.blend and the textures.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(41)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Worgen_Rig'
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
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}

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
def lock(mb, a, d, L, r0, n=4, curl=V((0, 0, 0)), flat=0.8):
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 * (1 - 0.72 * t), flat, 1.35, flat, rot=along(dd))
        p = p + dd * (L / (n - 1))

mb, mbo = family('WorgenBody')
# Trunk: a broad hump of back and shoulders over a deep chest, the waist pinched, narrow hips.
blob(mb, V((0, 0.0, 0.5)), 0.155, 1.25, 0.95, 0.85)
blob(mb, V((0, 0.0, 0.7)), 0.13, 1.1, 0.85, 1.0)
blob(mb, V((0, -0.02, 0.95)), 0.24, 1.3, 1.0, 1.05)
blob(mb, V((0, 0.07, 1.1)), 0.23, 1.45, 0.95, 0.82)   # the hump across the shoulders
blob(mb, V((0, 0.1, 1.2)), 0.17, 1.15, 0.9, 0.8)
blob(mb, V((0, -0.03, 1.2)), 0.11)                   # the neck
blob(mb, V((0, -0.12, 0.98)), 0.15, 1.5, 0.7, 0.9)   # pectorals
for s in (1, -1):
    blob(mb, V((0.29 * s, 0.01, 1.15)), 0.2, 1.15, 1.05, 1.1)    # great squared shoulders (the Classic worgen's)
    blob(mb, V((0.2 * s, 0.03, 1.2)), 0.16, 1.1, 1.0, 0.9)
    tube(mb, V((0.36 * s, 0, 1.11)), V((0.45 * s, 0, 1.11)), 0.07, 0.06, 4)   # lean arms
    tube(mb, V((0.46 * s, 0, 1.11)), V((0.74 * s, 0, 1.11)), 0.065, 0.055, 6)
    blob(mb, V((0.82 * s, -0.005, 1.105)), 0.07, 1.5, 1.05, 0.85)  # the hand
    # Legs: thick thighs, lean shins, long clawed paws.
    blob(mb, V((0.16 * s, -0.01, 0.43)), 0.13, 1.0, 1.05, 1.25)
    tube(mb, V((0.17 * s, -0.01, 0.3)), V((0.17 * s, 0.015, 0.14)), 0.08, 0.06, 4)
    blob(mb, V((0.17 * s, -0.08, 0.05)), 0.07, 1.15, 1.9, 0.65)
    # Ruffs of fur: down the outside of the forearms and the backs of the calves.
    for k in range(3):
        lock(mb, V((0.5 * s + 0.06 * k * s, 0.07, 1.13)), V((0.3 * s, 0.6, -0.5)), 0.1, 0.05, n=3)
    lock(mb, V((0.17 * s, 0.06, 0.3)), V((0, 1, -0.6)), 0.1, 0.05, n=3)
# The mane: shaggy locks over the hump and down the back.
for k in range(5):
    for s in (-1, 0, 1):
        x = 0.1 * s + R.uniform(-0.02, 0.02)
        lock(mb, V((x, 0.14 + 0.03 * k, 1.28 - k * 0.07)), V((0.4 * s, 1, -0.9)), 0.13 - k * 0.01, 0.055)
for s in (1, -1):
    for k in range(3):
        lock(mb, V((0.12 * s + 0.07 * k * s, -0.1, 1.2)), V((0.4 * s, -0.3, -1)), 0.13, 0.05)  # over the collarbones
bpy.context.view_layer.update()

# The head: a long wolf's head (built upright; the hunch tips the body forward and the head back up).
HC = V((0, -0.02, 1.37))
F = V((0, -1, 0)); UP = V((0, 0, 1)); X = V((1, 0, 0))
def hp(f, x, u): return HC + F * f + X * x + UP * u
hb, hbo = family('WorgenHead', 0.012)
blob(hb, hp(0.0, 0, 0.0), 0.13, 1.08, 1.12, 0.95)
for s in (1, -1):
    blob(hb, hp(0.06, 0.075 * s, -0.04), 0.08, 1.0, 1.2, 1.0)        # cheeks
    blob(hb, hp(0.12, 0.045 * s, 0.065), 0.04, 1.0, 1.5, 0.8)        # brows
    lock(hb, hp(0.02, 0.11 * s, -0.05), V((0.6 * s, 0.6, -0.5)), 0.12, 0.045, n=3)  # cheek ruff
blob(hb, hp(0.23, 0, -0.02), 0.07, 0.95, 2.0, 0.88)                  # the muzzle
blob(hb, hp(0.17, 0, 0.035), 0.055, 0.9, 1.7, 0.75)                  # the bridge
for s in (1, -1):
    root = hp(-0.01, 0.075 * s, 0.1); d = (X * 0.35 * s + UP * 1.0 - F * 0.8).normalized()
    for i in range(5):
        t = i / 4; blob(hb, root + d * (0.17 * t), 0.06 * (1 - 0.62 * t), 0.5, 1.0, 1.25, rot=along(d), stiff=3.0)
JAW_OPEN = math.radians(22)
hinge = hp(0.03, 0, -0.065)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ F
jb, jbo = family('WorgenJaw', 0.01)
blob(jb, hinge + jd * 0.17, 0.06, 0.85, 2.1, 0.6, rot=along(jd))
mi, mio = family('WorgenMouth', 0.01)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ F
blob(mi, hinge + md * 0.14 + UP * 0.005, 0.045, 0.75, 1.9, 0.5, rot=along(md))
# The crest: pale hair from the brow back over the crown and down the nape (pale in every Classic worgen).
hr, hro = family('WorgenCrest', 0.012)
for k in range(7):
    for s in (-1, 1):
        p = hp(0.03 - k * 0.04, 0.018 * s, 0.11 - k * k * 0.004)
        lock(hr, p, V((0.25 * s, 1, 0.35 - k * 0.2)), 0.11 + 0.012 * k, 0.034, n=4, flat=0.65)
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
body = to_mesh(mbo, 'Worgen_Body'); head = to_mesh(hbo, 'Worgen_Head'); jaw = to_mesh(jbo, 'Worgen_Jaw'); mouth = to_mesh(mio, 'Worgen_Mouth'); crest = to_mesh(hro, 'Worgen_Crest')
for o in (mbo, hbo, jbo, mio, hro): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio; bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.012, 0.075); tidy(head, 0.008, 0.08); tidy(jaw, 0.007, 0.14); tidy(mouth, 0.008, 0.2); tidy(crest, 0.008, 0.14)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TRIS body', tris(body), 'head', tris(head), 'jaw', tris(jaw), 'crest', tris(crest))

# ---- 2. Skin: bone heat on the body (the IK and control bones kept out); the head's pieces ride the head bone ----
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
for o in (head, jaw, mouth, crest): rigid(o, 'head')
me = body.data; gname = {g.index: g.name for g in body.vertex_groups}

# ---- 3. Parts: claws, fangs, nose, eyes, the loincloth, the belt, bands and spikes ----------------------------------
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

FUR, CLAW, TOOTH, NOSE, GUM, EYE, CLOTH, METAL, LEATHER, HAIR, ROBE, BONE, ORB = range(13)
NPART = 15.0
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def _add(self, p, w, pid, g):
        self.verts.append(p); self.wts.append(w); self.pid.append(pid); self.g.append(g); return len(self.verts) - 1
    def spike(self, base, direction, length, width, thick, side, pid, w, bend=V((0, 0, -1)), bendk=0.0, sides=7):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized(); n = direction.cross(side).normalized()
        idx = []
        for t, k in ((0.0, 1.0), (0.3, 0.88), (0.6, 0.62), (0.85, 0.32)):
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

HW = [('head', 1.0)]
def W(**k): return list(k.items())
kit = Part('Worgen_Kit')
# Face: a black nose, glowing eyes, fangs.
t = cast(hp(0.6, 0, -0.01), -F, hbvh)
if t: kit.ball(t[0] + UP * 0.008, 0.036, NOSE, HW, sq=(1.2, 0.9, 0.8))
for s in (1, -1):
    dv = F * 0.8 + X * s * 0.6
    h = cast(hp(0.1, 0.05 * s, 0.04) + dv, -dv, hbvh)
    if h: kit.ball(h[0] - h[1] * 0.004, 0.018, EYE, HW, sq=(1.3, 1.0, 0.65), seg=10, ring=6)
    for k, (f, L) in enumerate(((0.3, 0.075), (0.26, 0.04), (0.22, 0.035), (0.18, 0.03))):
        h = cast(hp(f, 0.04 * s, -0.25), UP, hbvh)
        if h: kit.spike(h[0] + UP * 0.012, -UP + F * 0.1, L, 0.012, 0.012, F, TOOTH, HW, sides=6)
        jdn = Matrix.Rotation(JAW_OPEN, 3, 'X') @ -UP
        h2 = cast(hinge + jd * (f * 0.92) + X * 0.036 * s - jdn * 0.3, jdn, jbvh)
        if h2: kit.spike(h2[0] + jdn * 0.012, -jdn + jd * 0.1, L * 0.85, 0.011, 0.011, jd, TOOTH, HW, sides=6)
# Claws: four long black hooks from each hand, curving down; three from each paw.
for s, sd in ((1, 'l'), (-1, 'r')):
    for k in range(4):
        y = -0.05 + k * 0.033; z = 1.12 - abs(k - 1.5) * 0.008
        h = cast(V((1.2 * s, y, z)), V((-s, 0, 0)))
        if not h: continue
        kit.spike(h[0] - X * s * 0.015, V((s, -0.15, -0.25)), 0.2 - abs(k - 1.5) * 0.02, 0.016, 0.014, V((0, 1, 0)), CLAW, W(**{f'hand.{sd}': 1.0}), bend=V((0, -0.3, -1)), bendk=0.9, sides=6)
    for k in range(3):
        x = 0.17 * s + (k - 1) * 0.045
        h = cast(V((x, -0.5, 0.04)), V((0, 1, 0)))
        if h: kit.spike(h[0] + V((0, 0.012, 0)), V((0, -1, -0.4)), 0.075, 0.014, 0.013, X, CLAW, W(**{f'toes.{sd}': 1.0}), bendk=0.9, sides=6)
    # Brass bands on the forearms (near the wrist) and on the shins, a spike on each elbow and shoulder.
    for k in range(3):  # long segmented gold bracers down the forearm
        kit.ring(V((0.53 * s + 0.075 * k * s, 0, 1.11)), X, 0.068 - 0.004 * k, 0.068, METAL, W(**{f'lowerarm.{sd}': 1.0}), thick=0.014)
    kit.ring(V((0.17 * s, 0.005, 0.2)), UP, 0.066, 0.07, METAL, W(**{f'lowerleg.{sd}': 1.0}))
    kit.spike(V((0.49 * s, 0.05, 1.12)), V((0.3 * s, 1, 0.2)), 0.13, 0.024, 0.024, UP, METAL, W(**{f'lowerarm.{sd}': 0.6, f'upperarm.{sd}': 0.4}), sides=6)
    for k, (dx, dz) in enumerate(((0.26, 0.24), (0.33, 0.2))):
        h = cast(V((dx * s, 0.02, 1.6)), -UP)
        if h: kit.spike(h[0] - UP * 0.01, V((0.4 * s, 0.25, 1)), 0.1 + 0.02 * k, 0.022, 0.022, V((0, 1, 0)), METAL, face_weights(h[2], h[0]), sides=6)
# The belt and the loincloth: a long pointed gold flap in front, a shorter one behind.
HIPW = [('hips', 1.0)]
kit.ring(V((0, 0, 0.56)), UP, 0.19, 0.075, METAL, HIPW, seg=20, thick=0.014, sq=0.84)   # a broad gold belt
for k in range(10):  # studded with rivets
    a = 2 * math.pi * k / 10
    kit.ball(V((math.sin(a) * 0.207, math.cos(a) * 0.175, 0.56)), 0.014, LEATHER, HIPW, seg=6, ring=4)
# The loincloth: a long, narrow pointed tabard hanging to the knees in front (a ridge down its middle), a shorter one behind.
kit.flap(V((0, -0.17, 0.53)), V((0, -0.08, -1)), X, 0.44, 0.17, 0.018, CLOTH, HIPW, curve=V((0, -0.04, 0)), point=0.92, rows=6, cols=6)
kit.flap(V((0, 0.17, 0.53)), V((0, 0.15, -1)), -X, 0.3, 0.17, 0.018, CLOTH, HIPW, curve=V((0, 0.04, 0)), point=0.9, rows=5, cols=6)
ko = kit.build()

# The Nightcaller's dress: a tattered violet mantle over the hump, a necklace of bones, an orb of shadow in each hand.
cas = Part('WorgenC_Mantle')
for k in range(11):
    a = math.radians(-130 + 260 * k / 10)
    top = V((math.sin(a) * 0.25, math.cos(a) * 0.2 + 0.02, 1.2 + 0.03 * math.cos(a)))
    h = cast(top + V((math.sin(a), math.cos(a), 0.5)) * 0.4, -V((math.sin(a), math.cos(a), 0.5)))
    if not h: continue
    out = V((math.sin(a), math.cos(a), 0)).normalized()
    cas.flap(h[0] - out * 0.01, -UP + out * 0.2, out.cross(UP), (0.3 + 0.07 * (k % 2)) * (1.25 if abs(a) > 1.6 else 1.0), 0.2, 0.014, ROBE, face_weights(h[2], h[0]), curve=out * 0.04, point=0.6, rows=4, cols=3)
neck = [V((math.sin(math.radians(a)) * 0.15, -0.09 - math.cos(math.radians(a)) * 0.08, 1.16 - 0.08 * math.cos(math.radians(a)))) for a in range(-80, 81, 20)]
for i, p in enumerate(neck):
    if i % 2: cas.spike(p, V((0, -0.3, -1)), 0.06, 0.012, 0.012, X, BONE, [('chest', 1.0)], sides=5)
    else: cas.ball(p, 0.017, BONE, [('chest', 1.0)], seg=8, ring=5)
co = cas.build()
orb = Part('WorgenC_Orbs')
for s, sd in ((1, 'l'), (-1, 'r')):
    orb.ball(V((0.92 * s, -0.11, 1.1)), 0.06, ORB, W(**{f'hand.{sd}': 1.0}), seg=12, ring=8)
oo = orb.build()

# ---- 4. Hunched: spine and chest bent forward, the head tipped back up; long arms and big hands; the rest pose ----
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
bend('spine', 16); bend('chest', 30); bend('head', -26)
# Long arms, big hands, and long lean legs (Classic worgen stand tall on them): the hips raised to keep the feet down.
STRETCH = {'upperarm': (1, 1.15, 1), 'lowerarm': (1, 1.3, 1), 'hand': (1.2, 1.2, 1.2), 'upperleg': (1, 1.3, 1), 'lowerleg': (1, 1.4, 1), 'foot': (1, 1, 1)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL' if b_ in ('upperarm', 'upperleg') else 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
foot0 = (rig.matrix_world @ rig.data.bones['foot.l'].head_local).z
bpy.context.view_layer.update()
lift = foot0 - (rig.matrix_world @ rig.pose.bones['foot.l'].head).z
rig.pose.bones['hips'].location = (0, lift, 0)
bpy.context.view_layer.update()
print('LEGS lifted', round(lift, 3), 'foot now', round((rig.matrix_world @ rig.pose.bones['foot.l'].head).z, 3))
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Worgen') and o.users_collection[0] != removed]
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
# mask: R = part, G = pale (the chest, belly and inner arms; the muzzle and throat), B = a part's own gradient.
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
Hh, Ht = rig.data.bones['head'].head_local, rig.data.bones['head'].tail_local
hm = rig.data.bones['head'].matrix_local
HF_now = (hm.to_3x3() @ V((0, 0, -1))).normalized()  # (the head bone's frame: its local -Z faces forward? measured below)
def set_mask(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p), 1)
# the head's own frame after the hunch: the nose's direction from the skull's centre
hc_now = sum((v.co for v in head.data.vertices), V()) / len(head.data.vertices)
tipv = max(head.data.vertices, key=lambda v: -v.co.y)
fwd = (tipv.co - hc_now); fwd.z = 0; fwd.normalize()
def body_fn(o, v, p):
    co = v.co; b = dom(o, v)
    pale = 0.0
    if b in ('chest', 'spine') and co.y < -0.05: pale = ss(-0.05, -0.2, co.y) * 0.8
    hand = 1.0 if b.startswith(('hand', 'wrist')) else 0.0
    return (FUR / NPART, pale, hand)
def head_fn(o, v, p):
    f = (v.co - hc_now).dot(fwd)
    muzzle = ss(0.1, 0.2, f) * (1 - ss(0.0, 0.05, v.co.z - hc_now.z - 0.02)) + ss(0.0, -0.06, v.co.z - hc_now.z) * 0.5
    return (FUR / NPART, min(1.0, muzzle), 0.0)
set_mask(body, body_fn); set_mask(head, head_fn)
jup = None
set_mask(jaw, lambda o, v, p: ((GUM if p.normal.z > 0.55 else FUR) / NPART, 1.0, 0.0))
set_mask(mouth, lambda o, v, p: (GUM / NPART, 0.0, 0.0))
set_mask(crest, lambda o, v, p: (HAIR / NPART, 0.0, 0.0))
for o in (ko, co, oo):
    pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    set_mask(o, lambda o_, v, p: (pa[v.index].value / NPART, 0.0, ga[v.index].value))
parts = [body, head, jaw, mouth, crest, ko, co, oo]
mat = bpy.data.materials.new('worgen'); mat.use_nodes = True
glow = bpy.data.materials.new('worgen_glow'); glow.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat); o.data.materials.append(glow)
for o in (ko, oo):
    pa = o.data.attributes['pid'].data
    for p in o.data.polygons: p.material_index = 1 if round(pa[p.vertices[0]].value) in (EYE, ORB) else 0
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
    else:  # fur strokes hanging down (R), cloth weave (G), facing up (B)
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, (60, 60, 8)), (1, (40, 8, 40))):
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
streak = D[..., 0:1]; weave = D[..., 1:2]; top = D[..., 2:3]
ao = (0.4 + 0.6 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Grimhowl Ripper: deep blue-slate fur (the Nightbane's), a paler grey-blue chest and muzzle, a pale crest.
    'worgen': dict(fur=rgb(52, 62, 104), dark=rgb(22, 26, 50), frost=rgb(96, 112, 168), pale=rgb(118, 130, 170), hair=rgb(200, 206, 226),
                   cloth=rgb(206, 150, 46), cloth_d=rgb(110, 62, 20), eye=rgb(255, 70, 40)),
    # The Grimhowl Nightcaller: pale silver-blue fur (the Moonrage Darksouls'), a white crest, the violet mantle.
    'worgencaster': dict(fur=rgb(150, 170, 196), dark=rgb(70, 84, 112), frost=rgb(214, 226, 240), pale=rgb(214, 222, 234), hair=rgb(246, 248, 252),
                         cloth=rgb(100, 52, 136), cloth_d=rgb(38, 18, 58), eye=rgb(255, 70, 40)),
    # Variants (material only): a black worgen (the Bloodfang/Shadowfang) and a brown one (the Wolf Master's).
    'worgen-variant-a': dict(fur=rgb(36, 34, 38), dark=rgb(14, 13, 16), frost=rgb(74, 70, 78), pale=rgb(84, 80, 88), hair=rgb(150, 150, 156),
                             cloth=rgb(150, 120, 60), cloth_d=rgb(70, 50, 24), eye=rgb(255, 60, 30)),
    'worgen-variant-b': dict(fur=rgb(112, 70, 40), dark=rgb(54, 32, 18), frost=rgb(170, 120, 76), pale=rgb(178, 140, 100), hair=rgb(226, 200, 160),
                             cloth=rgb(206, 150, 46), cloth_d=rgb(110, 62, 20), eye=rgb(255, 200, 40)),
}
COMMON = dict(claw=rgb(30, 28, 34), claw_l=rgb(110, 104, 112), tooth=rgb(246, 240, 220), gum=rgb(190, 74, 96), nose=rgb(20, 18, 22),
              metal_d=rgb(96, 66, 22), metal=rgb(214, 172, 74), metal_l=rgb(255, 236, 160), leather=rgb(70, 44, 26),
              robe=rgb(78, 40, 110), robe_d=rgb(30, 14, 46), bone=rgb(226, 214, 186), orb=rgb(128, 48, 230))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.4, -1, 1); up_ = np.clip((top - 0.5) * 2, -1, 1)
    fur = mix(P['fur'], P['dark'], np.clip(-up_, 0, 1) * 0.55)
    fur = mix(fur, P['frost'], np.clip(up_ - 0.2, 0, 1) * np.clip(0.3 + st, 0, 1) * 0.7)
    fur = mix(fur, P['pale'], np.clip(pale * 1.1, 0, 1))
    fur = mix(fur, P['dark'] * 0.8, np.where(pid[..., None] == FUR, np.clip(grad * 0.85, 0, 1), 0))  # (dark hands, as Classic's)
    fur = fur * (1 + st * 0.2)
    col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR), fur, col)
    col = np.where(sel(HAIR), mix(P['hair'] * 0.75, P['hair'], np.clip(0.5 + st, 0, 1)), col)
    col = np.where(sel(CLAW), mix(P['claw_l'], P['claw'], np.clip(grad * 1.3, 0, 1)), col)
    col = np.where(sel(TOOTH), P['tooth'] * np.ones_like(col), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), P['nose'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    edge = np.clip((grad - 0.75) * 4, 0, 1)
    cl = mix(P['cloth'], P['cloth_d'], np.clip(grad * 0.6 + edge * 0.6, 0, 1)) * (0.9 + 0.2 * weave)
    col = np.where(sel(CLOTH), cl, col)
    mt = mix(P['metal_d'], P['metal'], np.clip(top, 0, 1)); mt = mix(mt, P['metal_l'], np.clip((top - 0.75) * 3, 0, 1))
    col = np.where(sel(METAL), mt, col)
    col = np.where(sel(LEATHER), P['leather'] * (0.85 + 0.3 * weave), col)
    col = np.where(sel(ROBE), mix(P['robe'], P['robe_d'], np.clip(grad * 0.9, 0, 1)) * (0.85 + 0.3 * weave), col)
    col = np.where(sel(BONE), P['bone'] * np.ones_like(col), col)
    col = np.where(sel(ORB), P['orb'] * np.ones_like(col), col)
    shade = np.where(sel(EYE) | sel(ORB), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(192, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PAL.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/worgen_texture.png'); TEX.image.name = 'worgen_texture'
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
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/worgen.blend')
for key, keep in (('worgen', [body, head, jaw, mouth, crest, ko]), ('worgencaster', [body, head, jaw, mouth, crest, ko, co, oo])):
    img = bpy.data.images.load(f'{OUT}/{key}_texture.png'); img.name = f'{key}_texture'
    TEX.image = img; gt.image = img
    mat.name = key; glow.name = f'{key}_glow'
    print(key.upper(), 'triangles', sum(tris(o) for o in keep))
    for o in bpy.data.objects: o.select_set(o == rig or o in keep)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{key}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
    print('WROTE', f'{OUT}/{key}.glb')
