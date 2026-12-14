# Builds the Raptor (models/raptor source GLB) in Blender, headless, on Quaternius's Velociraptor (Animated Dinosaurs
# pack, CC0; dinosaurs/Blends/Velociraptor.blend on the models branch): its armature, its leg IK and every one of its
# clips kept (renamed Idle, Walk, Run, Jump, Bite, Death), a Hit clip and a Jaw bone added. KayKit has no dinosaur,
# so the Quaternius rig wins (see mobs/raptor/reference-brief.md on the models branch).
#
# What makes it a raptor of the old world rather than a museum velociraptor:
# - stood up: the body tipped nose-up, the neck raised and the head levelled again, the tail lifted, made the rig's
#   rest pose (so every clip plays upright, the bird-like stance);
# - a big boxy head of its own on the Head bone (the pack's small head cut away): a heavy brow, a long deep snout with
#   a curved ivory horn on the nose and a pair of short spikes at the back of the skull, a row of teeth on each jaw,
#   glowing teal eyes under the brow, and a lower jaw on a new Jaw bone that gapes in the bite, the idle, the hit and
#   the death;
# - teal leaf-feathers at the elbows and up the backs of the shins, cream wraps round the wrists and ankles, a cord of
#   turquoise and bone beads round the neck with a fang hanging from it, and a big sickle claw raised on each foot;
# - painted: a bold body colour with a pale belly and throat and brush-edged stripes down the back, sides, tail and
#   thighs, dark claws, ivory horn and teeth (masks baked in Cycles, the palettes painted on them in numpy).
#
# One material on everything but the eyes (raptor_glow, emissive, untextured, so a TINTS swap leaves them be).
#
#   pip install bpy pillow   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/raptor.py <Velociraptor.blend> <out dir>
#
# Writes <out>/raptor.glb, <out>/raptor.blend, <out>/raptor_texture.png (the red canyons': violet, teal stripes) and the
# palettes beside it: raptor-jungle_texture.png (green, rust stripes: the jungle's, swapped in by TINTS),
# raptor-variant-a_texture.png (blood red) and raptor-variant-b_texture.png (orange, teal stripes).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o)
rig = bpy.data.objects['Armature']; rig.name = 'Raptor_Rig'; rig.data.name = 'Raptor_Rig'
body = bpy.data.objects['Velociraptor']; body.name = 'Raptor_Body'
# (the pack's mesh sits under a parent-inverse scale: put it into the rig's own space, so verts and bones agree)
body.data.transform(body.matrix_parent_inverse); body.matrix_parent_inverse = Matrix.Identity(4)
scene = bpy.context.scene
NAMES = {'Velociraptor_Idle': 'Idle', 'Velociraptor_Walk': 'Walk', 'Velociraptor_Run': 'Run', 'Velociraptor_Jump': 'Jump',
         'Velociraptor_Attack': 'Bite', 'Velociraptor_Death': 'Death'}
for a in bpy.data.actions:
    if a.name in NAMES: a.name = NAMES[a.name]
    a.use_fake_user = True

# The pack's own mesh, kept as it came, hidden, in `removed-original-parts`.
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
orig = body.copy(); orig.data = body.data.copy(); orig.name = 'Velociraptor_original'
removed.objects.link(orig); removed.hide_render = removed.hide_viewport = True

# ---- Stood up: tipped nose-up about the hips, the neck raised, the head levelled, the tail lifted; made the rest ----
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
def turn(name, deg):
    pb = rig.pose.bones[name]; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
for n, d in (('Body', -14), ('Neck', -12), ('Head', 24), ('Tail1', 10)): turn(n, d)
dg = bpy.context.evaluated_depsgraph_get()
posed = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
body.modifiers.clear(); old = body.data; body.data = posed; bpy.data.meshes.remove(old)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
# The pack's body is very low and flat-shaded: subdivided once (Catmull-Clark, the claws' edges creased so they keep
# their points) for rounder, smoother muscles, as the old world's raptors.
me = body.data
black = {i for i, m in enumerate(me.materials) if m.name == 'Black'}
cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
claw_edges = {tuple(sorted(e)) for p in me.polygons if p.material_index in black for e in p.edge_keys}
for e in me.edges: cr.data[e.index].value = 1.0 if tuple(sorted(e.vertices)) in claw_edges else 0.0
sub = body.modifiers.new('Subdivision', 'SUBSURF'); sub.levels = sub.render_levels = 1
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier=sub.name)
body.modifiers.new('Armature', 'ARMATURE').object = rig
bpy.context.view_layer.update()

B = {b.name: b for b in rig.data.bones}
def head(n): return B[n].head_local.copy()
def tail(n): return B[n].tail_local.copy()
def along(n, t): return head(n).lerp(tail(n), t)
def V(*a): return Vector(a)

# ---- The head's frame: from the Head bone's root, forward along it (levelled), up, and out to his left (+X) ----
H0 = head('Head'); FWD = (tail('Head') - H0); FWD.z *= 0.3; FWD.normalize()
UP = (V(0, 0, 1) - FWD * FWD.z).normalized(); SIDE = V(1, 0, 0)
HK = 1.2  # (the whole head scaled up: the old world's raptors are big-headed)
def hp(s, x, z): return H0 + (FWD * s + SIDE * x + UP * z) * HK  # s along the head, x out, z up
def mouth(s): return -0.24 - 0.035 * s

# The jaw's hinge, below and behind the eye; a new bone (child of Head) along the lower jaw.
HINGE = hp(-0.12, 0, mouth(-0.12) - 0.04)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones.new('Jaw'); eb.head = HINGE; eb.tail = HINGE + (FWD * 1.0 - UP * 0.08); eb.roll = 0
eb.parent = rig.data.edit_bones['Head']; eb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
B = {b.name: b for b in rig.data.bones}

# ---- Cut the pack's small head away: every face whose corners are all mostly the Head bone's ----
vg = {g.index: g.name for g in body.vertex_groups}
def dom(v):
    best = max(v.groups, key=lambda g: g.weight, default=None)
    return vg[best.group] if best else None
me = body.data
def bulk(bones, k, k_end=None):
    """Push the verts belonging mostly to `bones` out from the bone's axis by k (k_end at the bone's tail)."""
    for v in me.vertices:
        b = dom(v)
        if b not in bones: continue
        h, t = head(b), tail(b); d = (t - h); L2 = d.length_squared
        u = max(0.0, min(1.0, (v.co - h).dot(d) / L2)); c = h + d * u
        kk = k if k_end is None else k + (k_end - k) * u
        v.co = c + (v.co - c) * kk
bulk(('Neck',), 1.3); bulk(('Shoulders',), 1.18)
bulk(('BackUpLeg.L', 'BackUpLeg.R'), 1.18)
bulk(('Tail1',), 1.12)
headv = {v.index for v in me.vertices if dom(v) == 'Head'}
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in headv for v in f.verts)], context='FACES')
bm.to_mesh(me); bm.free()

# ---- Parts: verts with a {bone: weight} each and a mask per vertex (part id, gradient, stripe-able) ----
SKIN, CLAW, HORN, TOOTH, MOUTH, BEAD, BONE, WRAP, FEATHER, CORD = range(10)
class Part:
    def __init__(self, name): self.name, self.verts, self.faces, self.w, self.m = name, [], [], [], []
    def add(self, verts, faces, w, m):
        b = len(self.verts); self.verts += [Vector(p) for p in verts]; self.faces += [tuple(b + i for i in f) for f in faces]
        self.w += w if isinstance(w, list) else [w] * len(verts)
        self.m += m if isinstance(m, list) else [m] * len(verts)
    def build(self, mat):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        ob = bpy.data.objects.new(self.name, me); scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.w):
            for b, x in w.items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([vi], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
        for p in me.polygons:
            for li in p.loop_indices:
                pid, g, st = self.m[me.loops[li].vertex_index]
                at.data[li].color = (pid / 15, g, st, 1)
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        return ob

def loft(part, rings, w, m, cap0=True, cap1=True):
    """Rings (lists of points, all the same count) joined into a tube; w and m per ring (or one for all)."""
    n = len(rings[0]); verts = [p for r in rings for p in r]
    ws = [w[i] if isinstance(w, list) else w for i in range(len(rings)) for _ in range(n)]
    ms = [m[i] if isinstance(m, list) else m for i in range(len(rings)) for _ in range(n)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    if cap0: faces.append(tuple(reversed(range(n))))
    if cap1: faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    part.add(verts, faces, ws, ms)

def frame(d):
    d = d.normalized(); a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); return d, a, d.cross(a)

def horn(part, pts, radii, w, pid, sides=6, squash=(1, 1)):
    """A tapering curved cone through pts (last radius 0: the point); the mask's gradient runs base (0) to tip (1)."""
    rings, ms = [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d, a, b = frame(V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)]))
        r = max(r, 0.004)
        rings.append([V(*p) + (a * math.cos(2 * math.pi * k / sides) * squash[0] + b * math.sin(2 * math.pi * k / sides) * squash[1]) * r for k in range(sides)])
        ms.append((pid, i / (len(pts) - 1), 0))
    loft(part, rings, w, ms)

def ball(part, c, r, w, m, rings=5, sides=8):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings):
        th = math.pi * i / rings
        verts += [c + V(r.x * math.sin(th) * math.cos(2 * math.pi * k / sides), r.y * math.sin(th) * math.sin(2 * math.pi * k / sides), r.z * math.cos(th)) for k in range(sides)]
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces = []
    for k in range(sides):
        faces += [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))]
        faces += [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]
    part.add(verts, faces, w, m)

def leaf(part, root, d, side, L, W, t, w, pid=FEATHER):
    """A thick leaf-shaped feather: a diamond section down its length, widest a third of the way, to a point."""
    d, _, _ = frame(d); side = (side - d * side.dot(d)).normalized(); n = d.cross(side)
    st, prof = [0, 0.3, 0.65, 1.0], [0.35, 1.0, 0.75, 0.0]
    rings, ms = [], []
    for s, p in zip(st, prof):
        c = V(*root) + d * L * s + n * (0.12 * L * s * s)
        hw, th = max(W / 2 * p, 0.005), max(t / 2 * (1 - 0.7 * s), 0.004)
        rings.append([c - side * hw, c + n * th, c + side * hw, c - n * th]); ms.append((pid, s, 0))
    loft(part, rings, w, ms)

def radius_near(p, axis, bones, near=0.18, reach=0.6):
    """How thick the body mesh is round p, across `axis`: the mean distance from the axis of the verts within `near`
    of the plane that belong mostly to `bones`."""
    axis = axis.normalized(); ds = []
    for v in body.data.vertices:
        if dom(v) not in bones: continue
        q = v.co - p
        r = (q - axis * q.dot(axis)).length
        if abs(q.dot(axis)) < near and r < reach: ds.append(r)
    ds.sort()
    return ds[len(ds) * 2 // 5] if ds else 0.15  # (a low percentile: toes and spurs don't count)

mat = bpy.data.materials.new('raptor'); mat.use_nodes = True
glow = bpy.data.materials.new('raptor_glow'); glow.use_nodes = True

# ---- The head ----
hd = Part('Raptor_Head')
WH = {'Head': 1.0}
NS = 12
def ring_skull(s, w, h):
    m = mouth(s); out = []
    for k in range(NS):
        th = 2 * math.pi * k / NS; c, sn = math.cos(th), math.sin(th)
        x = w * math.copysign(abs(c) ** 0.8, c)
        z = m + (h * sn ** 0.85 if sn > 0 else 0.06 * sn)
        out.append(hp(s, x, z))
    return out
SK = [(-0.50, 0.36, 0.60), (-0.20, 0.46, 0.80), (0.20, 0.48, 0.82), (0.60, 0.43, 0.70), (1.00, 0.37, 0.60),
      (1.35, 0.32, 0.52), (1.62, 0.27, 0.44), (1.80, 0.20, 0.32), (1.90, 0.08, 0.12)]
rings = [ring_skull(*x) for x in SK]
# The palate (the faces under the mouth line) is the mouth's dark red; the rest is skin (stripes on top).
verts0 = len(hd.verts)
loft(hd, rings, WH, [(SKIN, 0, 1) for _ in SK])
for i in range(len(SK)):
    for k in range(NS):
        sn = math.sin(2 * math.pi * k / NS)
        hd.m[verts0 + i * NS + k] = (MOUTH, 0, 0) if sn < -0.2 else (SKIN, 0, max(0.0, min(1.0, sn * 1.3 - 0.45)) * 0.7)  # (stripes only over the crown)
# The brow: a heavy ridge over each eye, sloping down to the snout (the angry look).
for sx in (1, -1):
    brow = []
    for s, x, z, r in ((-0.15, 0.28, 0.66, 0.10), (0.20, 0.33, 0.70, 0.13), (0.55, 0.30, 0.62, 0.11), (0.85, 0.24, 0.54, 0.06)):
        c = hp(s, sx * x, mouth(s) + z)
        brow.append([c + SIDE * sx * r * math.cos(a) + UP * r * 0.8 * math.sin(a) for a in [2 * math.pi * k / 6 for k in range(6)]])
    loft(hd, brow, WH, [(SKIN, 0, 0.6)] * 4)
    # The eye, under the brow.
    e = hp(0.42, sx * 0.40, mouth(0.42) + 0.50)
    ball(hd, e, (0.07, 0.12, 0.08), WH, (-1, 0, 0), rings=4, sides=6)
    # A pair of short spikes at the back of the skull, swept back.
    b0 = hp(-0.30, sx * 0.22, mouth(-0.3) + 0.66)
    horn(hd, [b0, b0 - FWD * 0.22 + UP * 0.10 + SIDE * sx * 0.04, b0 - FWD * 0.42 + UP * 0.12 + SIDE * sx * 0.07], [0.10, 0.06, 0], WH, HORN)
# The nose horn: thick, curving up and back from the top of the snout.
n0 = hp(1.30, 0, mouth(1.30) + 0.50)
horn(hd, [n0 - UP * 0.08, n0 + UP * 0.22 + FWD * 0.03, n0 + UP * 0.44 - FWD * 0.06, n0 + UP * 0.60 - FWD * 0.22, n0 + UP * 0.66 - FWD * 0.36],
     [0.2, 0.17, 0.12, 0.06, 0], WH, HORN, sides=7, squash=(1, 0.85))
# Upper teeth, down each side of the snout and round the front.
for sx in (1, -1):
    for i, s in enumerate(np.linspace(0.35, 1.74, 8)):
        w = np.interp(s, [x[0] for x in SK], [x[1] for x in SK]) * 0.86
        t0 = hp(s, sx * w, mouth(s) + 0.03); L = 0.12 + 0.07 * (i in (5, 6))
        horn(hd, [t0, t0 - UP * L * 0.6 + FWD * 0.01, t0 - UP * L], [0.045, 0.03, 0], WH, TOOTH, sides=4)
hd_ob = hd.build(mat)

# The eyes on their own: the glow material.
for p in hd_ob.data.polygons:
    if all(hd.m[v][0] == -1 for v in p.vertices): p.material_index = 1
hd_ob.data.materials.append(glow)
at = hd_ob.data.color_attributes['mask']
for p in hd_ob.data.polygons:
    for li in p.loop_indices:
        c = at.data[li].color
        if c[0] < 0: at.data[li].color = (SKIN / 15, 0, 0, 1)

# ---- The lower jaw, on the Jaw bone: pale beneath, the tongue's red inside, teeth along the top ----
jw = Part('Raptor_Jaw')
WJ = {'Jaw': 1.0}
JW = [(-0.42, 0.34, 0.42), (-0.05, 0.42, 0.46), (0.40, 0.40, 0.40), (0.85, 0.34, 0.32), (1.25, 0.28, 0.25), (1.55, 0.22, 0.18), (1.72, 0.10, 0.08)]
rings, ms = [], []
for s, w, d in JW:
    m = mouth(s) - 0.03; r = []
    for k in range(NS):
        th = 2 * math.pi * k / NS; c, sn = math.cos(th), math.sin(th)
        r.append(hp(s, w * math.copysign(abs(c) ** 0.8, c), m + (0.05 * sn if sn > 0 else d * sn)))
    rings.append(r)
b0 = len(jw.verts)
loft(jw, rings, WJ, [(SKIN, 0, 0)] * len(JW))
for i in range(len(JW)):
    for k in range(NS):
        sn = math.sin(2 * math.pi * k / NS)
        jw.m[b0 + i * NS + k] = (MOUTH, 0, 0) if sn > 0.3 else (SKIN, min(1.0, max(0.0, -sn * 1.3 - 0.2)), max(0.0, 0.6 - abs(sn)))
for sx in (1, -1):
    for i, s in enumerate(np.linspace(0.45, 1.55, 6)):
        w = np.interp(s, [x[0] for x in JW], [x[1] for x in JW]) * 0.8
        t0 = hp(s, sx * w, mouth(s) + 0.01)
        horn(jw, [t0, t0 + UP * 0.07, t0 + UP * 0.12], [0.04, 0.028, 0], WJ, TOOTH, sides=4)
jw_ob = jw.build(mat)

# ---- The trappings: beads round the neck, wraps at the wrists and ankles, feathers at the elbows and shins ----
tr = Part('Raptor_Trappings')
# The bead necklace: low round the neck, a cord with eleven beads (turquoise, turquoise, bone) and a fang at the front.
c0 = along('Neck', 0.15); ax = (tail('Neck') - head('Neck')).normalized()
R = radius_near(c0, ax, ('Neck', 'Shoulders'), 0.3) * 1.05 + 0.05
_, a1, a2 = frame(ax)
cord = [[c0 + (a1 * math.cos(2 * math.pi * k / 16) + a2 * math.sin(2 * math.pi * k / 16)) * R + ax * dz for k in range(16)] for dz in (-0.04, 0.04)]
WN = {'Neck': 0.6, 'Shoulders': 0.4}
loft(tr, cord, WN, (CORD, 0, 0), cap0=False, cap1=False)
loft(tr, [[c0 + (a1 * math.cos(2 * math.pi * k / 16) + a2 * math.sin(2 * math.pi * k / 16)) * (R - 0.03) + ax * dz for k in range(16)] for dz in (0.04, -0.04)], WN, (CORD, 0, 0), cap0=False, cap1=False)
front = None
for k in range(11):
    ang = 2 * math.pi * k / 11
    p = c0 + (a1 * math.cos(ang) + a2 * math.sin(ang)) * (R + 0.02)
    if front is None or p.y < front.y: front = p
    ball(tr, p, 0.1 if k % 3 != 2 else 0.08, WN, (BEAD, 0, 0) if k % 3 != 2 else (BONE, 0, 0), rings=4, sides=6)
f0 = front - UP * 0.08 + V(0, -0.06, 0)
horn(tr, [f0, f0 - UP * 0.16 + V(0, -0.03, 0), f0 - UP * 0.32 + V(0, 0.02, 0)], [0.07, 0.05, 0], WN, BONE, sides=5)
for sx, sd in ((1, '.L'), (-1, '.R')):
    # Wraps: the wrists (the end of the forearm) and the ankles (the end of the shin), two bands each.
    for bone, t0, t1 in (('FrontLowLeg' + sd, 0.55, 0.95), ('BackLowLeg' + sd, 0.06, 0.40)):
        d = (tail(bone) - head(bone)).normalized(); rings = []
        for i, t in enumerate(np.linspace(t0, t1, 5)):
            c = along(bone, t); r = radius_near(c, d, (bone,), 0.12, 0.4) * 1.08 + 0.03 + (0.02 if i in (1, 3) else 0)
            _, e1, e2 = frame(d); rings.append([c + (e1 * math.cos(2 * math.pi * k / 8) + e2 * math.sin(2 * math.pi * k / 8)) * r for k in range(8)])
        loft(tr, rings, {bone: 1.0}, [(WRAP, i / 4, 0) for i in range(5)], cap0=False, cap1=False)
    # Elbow feathers: three, fanned back and down from the point of the elbow.
    el = tail('FrontUpLeg' + sd) + V(0, 0.05, 0)
    for k, (dy, dz, dx) in enumerate(((1.0, -0.35, 0.25), (1.0, -0.8, 0.35), (0.8, 0.05, 0.2))):
        leaf(tr, el, V(sx * dx, dy, dz), V(1, 0, 0), 0.9 - 0.12 * k, 0.34, 0.09, {'FrontUpLeg' + sd: 0.5, 'FrontLowLeg' + sd: 0.5})
    # Shin feathers: three up the back of the shin, swept back and up.
    for k, t in enumerate((0.14, 0.36)):
        c = along('BackLowLeg' + sd, t); c = c + V(0, radius_near(c, tail('BackLowLeg' + sd) - head('BackLowLeg' + sd), ('BackLowLeg' + sd,), 0.12) * 0.8, 0)
        leaf(tr, c, V(sx * 0.3, 1.0, 0.4 - 0.2 * k), V(1, 0, 0), 0.72 - 0.1 * k, 0.34, 0.09, {'BackLowLeg' + sd: 1.0})
    # The sickle claw: big and raised on the inside of each foot, hooking forward.
    fh, ft = head('BackFoot' + sd), tail('BackFoot' + sd)
    p = fh.lerp(ft, 0.25) + V(-sx * 0.16, 0, 0.2)
    horn(tr, [p, p + V(0, -0.12, 0.22), p + V(0, -0.36, 0.30), p + V(0, -0.56, 0.18), p + V(0, -0.62, 0.02)], [0.11, 0.09, 0.07, 0.04, 0], {'BackFoot' + sd: 1.0}, CLAW, sides=6, squash=(0.6, 1))
tr_ob = tr.build(mat)

# ---- The body's mask: its claws (the pack's Black) dark, its belly (LightBrown) pale, stripes where it faces up/out ----
me = body.data
mi = {i: m.name for i, m in enumerate(me.materials)}
at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
bone_of = [dom(v) or '' for v in me.vertices]
for p in me.polygons:
    name = mi.get(p.material_index, '')
    for li in p.loop_indices:
        n = me.vertices[me.loops[li].vertex_index].normal
        if name == 'Black': at.data[li].color = (CLAW / 15, 0.5, 0, 1)
        else:
            belly = max(0.9 if name == 'LightBrown' else 0.0, min(1.0, max(0.0, (-n.z - 0.35) / 0.5)))
            st = max(0.0, min(1.0, (n.z - 0.05) / 0.7))
            if bone_of[me.loops[li].vertex_index].startswith(('Front', 'BackLow', 'BackFoot')): st = 0.0  # (no stripes down the limbs)
            at.data[li].color = (SKIN / 15, belly, st, 1)
me.materials.clear(); me.materials.append(mat)

parts = [body, hd_ob, jw_ob, tr_ob]
for o in parts:
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(48))
# ---- UVs: one smart projection over every part (one atlas) ----
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---- Bake the masks (part, gradient/belly, stripes) and the occlusion, in the rest pose ----
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 16
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
mimg, aoimg = bake_img('masks'), bake_img('ao')
nt = mat.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
attr = N('ShaderNodeAttribute'); attr.attribute_name = 'mask'
sep = N('ShaderNodeSeparateColor'); L(attr.outputs['Color'], sep.inputs[0])
tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(-20), 0, 0)
L(tc.outputs['Object'], mp.inputs['Vector'])
wave = N('ShaderNodeTexWave'); wave.wave_type = 'BANDS'; wave.bands_direction = 'Y'
# The old world's raptor stripes: narrow dashes hanging from the spine down the neck, back and tail, each widest at
# the top and tapering to a point down the flank, fading out before the belly. A band wave along the body, kept where
# it rises above a threshold that climbs from the spine (dorsal 1) to the flank (dorsal 0): so each band narrows.
wave.inputs['Scale'].default_value = 0.62; wave.inputs['Distortion'].default_value = 1.2; wave.inputs['Detail'].default_value = 1
wave.inputs['Detail Scale'].default_value = 1.0; L(mp.outputs['Vector'], wave.inputs['Vector'])
thr = N('ShaderNodeMath'); thr.operation = 'MULTIPLY_ADD'; L(sep.outputs[2], thr.inputs[0]); thr.inputs[1].default_value = -0.5; thr.inputs[2].default_value = 1.0
dif = N('ShaderNodeMath'); dif.operation = 'SUBTRACT'; L(wave.outputs['Fac'], dif.inputs[0]); L(thr.outputs[0], dif.inputs[1])
mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; L(dif.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = 22
comb = N('ShaderNodeCombineColor'); L(sep.outputs[0], comb.inputs[0]); L(sep.outputs[1], comb.inputs[1]); L(mul.outputs[0], comb.inputs[2])
em = N('ShaderNodeEmission'); L(comb.outputs[0], em.inputs[0])
outn = N('ShaderNodeOutputMaterial'); L(em.outputs[0], outn.inputs['Surface'])
tex = N('ShaderNodeTexImage'); tex.image = mimg; nt.nodes.active = tex
gn = glow.node_tree; gt = gn.nodes.new('ShaderNodeTexImage'); gt.image = mimg; gn.nodes.active = gt  # (the eyes bake too)
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 8
bpy.ops.object.bake(type='EMIT')
dimg = bake_img('dorsal'); tex.image = dimg; gt.image = dimg
L(sep.outputs[2], comb.inputs[2]); scene.cycles.samples = 4
bpy.ops.object.bake(type='EMIT')
tex.image = aoimg; gt.image = aoimg
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
M = np.array(mimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
AO = np.array(aoimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., 0]
DORS = np.array(dimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., 2:3]
def box(x, r=4):
    """A box blur (separable): the baked occlusion is grainy at these samples, and grain only shimmers and bloats the file."""
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)

# ---- The palettes, painted on the masks ----
def rgb(*c): return np.array(c, dtype=np.float32) / 255
PALETTES = {
    # The red canyons': violet, teal stripes, a pink belly (as the old world's savanna raptors; stands out on red rock).
    'raptor': dict(skin=rgb(136, 50, 150), skin_d=rgb(72, 22, 98), belly=rgb(222, 168, 206), stripe=rgb(34, 104, 150)),
    # The jungle's: leaf green, rust-orange stripes, a pale yellow belly.
    'raptor-jungle': dict(skin=rgb(60, 122, 40), skin_d=rgb(28, 74, 26), belly=rgb(206, 206, 124), stripe=rgb(150, 78, 28)),
    # Colour variants: blood red with maroon stripes (the marsh raptors), and sunset orange with teal-blue stripes
    # (the highland raptors).
    'raptor-variant-a': dict(skin=rgb(196, 34, 26), skin_d=rgb(120, 16, 18), belly=rgb(236, 150, 120), stripe=rgb(96, 10, 24)),
    'raptor-variant-b': dict(skin=rgb(232, 116, 34), skin_d=rgb(176, 66, 20), belly=rgb(246, 214, 140), stripe=rgb(34, 112, 132)),
}
COMMON = dict(claw=rgb(54, 32, 52), claw_l=rgb(176, 160, 170), horn=rgb(236, 226, 196), horn_d=rgb(120, 104, 90),
              tooth=rgb(246, 240, 214), mouth=rgb(120, 22, 30), bead=rgb(40, 196, 190), bone=rgb(236, 226, 196),
              wrap=rgb(232, 222, 190), wrap_d=rgb(170, 150, 120), feather=rgb(30, 186, 170), feather_d=rgb(16, 96, 110), cord=rgb(70, 44, 30))
rng = np.random.default_rng(3)
def blotch(cells=24, amt=0.07):
    g = rng.random((cells + 1, cells + 1)).astype(np.float32)
    yi = np.linspace(0, cells, RES); y0 = np.floor(yi).astype(int).clip(0, cells - 1); fy = yi - y0; fy = fy * fy * (3 - 2 * fy)
    a = g[y0][:, y0]; b = g[y0][:, y0 + 1]; c = g[y0 + 1][:, y0]; d = g[y0 + 1][:, y0 + 1]
    n = (a * (1 - fy[None]) + b * fy[None]) * (1 - fy[:, None]) + (c * (1 - fy[None]) + d * fy[None]) * fy[:, None]
    return 1 + (n - 0.5) * 2 * amt
BL = blotch(12, 0.05)[..., None]
pid = np.rint(M[..., 0] * 15).astype(int); g = M[..., 1:2]; st = np.clip(M[..., 2:3], 0, 1)
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def mix(a, b, t): return a * (1 - t) + b * t
def paint(P):
    P = {**COMMON, **P}
    col = np.zeros((RES, RES, 3), np.float32)
    # Skin: the body colour, darker down the back and over the brow (the dorsal mask squared), pale underneath,
    # the stripes over the top.
    # Lighter and warmer down the flanks, darker along the back, the belly and throat pale, the stripes over all.
    dors = np.clip(DORS, 0, 1)
    skin = mix(np.clip(P['skin'] * 1.12 + 0.03, 0, 1), P['skin'], np.clip(dors * 2, 0, 1))
    skin = mix(skin, P['skin_d'], np.clip(dors * 1.4 - 0.4, 0, 1) * 0.75)
    skin = mix(skin, P['belly'], np.clip(g, 0, 1) ** 0.8)
    stripes = st * (1 - g)
    skin = mix(skin, P['stripe'], stripes) * BL
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN), skin, col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_l'], np.clip(g * 1.4 - 0.4, 0, 1) ** 2), col)
    col = np.where(sel(HORN), mix(P['horn_d'], P['horn'], np.clip(g * 2.5, 0, 1)) * mix(1, 0.75, g ** 3), col)
    col = np.where(sel(TOOTH), P['tooth'] * np.ones_like(col), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(BEAD), P['bead'] * np.ones_like(col), col)
    col = np.where(sel(BONE), P['bone'] * np.ones_like(col), col)
    wr = mix(P['wrap'], P['wrap_d'], (np.abs(np.sin(g * math.pi * 4)) < 0.25).astype(np.float32))
    col = np.where(sel(WRAP), wr, col)
    col = np.where(sel(FEATHER), mix(P['feather_d'], P['feather'], np.clip(g * 2, 0, 1)) * mix(1, 0.7, np.clip(g * 2 - 1, 0, 1)), col)
    col = np.where(sel(CORD), P['cord'] * np.ones_like(col), col)
    return np.clip(col * ao, 0, 1)
def save(col, path):
    """Saved at the game's 512 px in 96 flat colours (no dithering): painted flats, and a quarter of the file once
    the game's webp (painted at 1024 first, so the edges are clean)."""
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(96, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

# ---- The game's materials: the atlas (matte), and the eyes' teal glow ----
nt.nodes.clear()
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85
bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/raptor_texture.png'); it.image.colorspace_settings.name = 'sRGB'
L(it.outputs['Color'], bsdf.inputs['Base Color'])
L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (0.3, 1.0, 0.85, 1)
gb.inputs['Emission Color'].default_value = (0.3, 1.0, 0.85, 1); gb.inputs['Emission Strength'].default_value = 0.8
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])

# ---- The jaw's keys in every clip, and a Hit clip ----
def keyed(act):
    rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
jaw = rig.pose.bones['Jaw']; jaw.rotation_mode = 'QUATERNION'
def jaw_keys(act, keys):
    keyed(act)
    for f, deg in keys:
        jaw.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg))  # (+X opens it)
        jaw.keyframe_insert('rotation_quaternion', frame=f)
A = {a.name: a for a in bpy.data.actions}
jaw_keys(A['Idle'], [(0, 4), (20, 12), (40, 4), (60, 4)])
jaw_keys(A['Walk'], [(0, 6), (58, 6)])
jaw_keys(A['Run'], [(0, 14), (6, 18), (13, 14)])
jaw_keys(A['Jump'], [(0, 6), (10, 30), (27, 6)])
jaw_keys(A['Bite'], [(0, 6), (6, 40), (10, 2), (14, 4), (20, 6)])  # (snapping shut as the lunge lands, 0.4 s in: tuning.ts)
jaw_keys(A['Death'], [(0, 10), (8, 34), (31, 26)])
hit = bpy.data.actions.new('Hit'); hit.use_fake_user = True
rig.animation_data.action = hit
slot = hit.slots.new('OBJECT', rig.name) if hasattr(hit, 'slots') else None
if slot: rig.animation_data.action_slot = slot
def pose_key(f, rots):
    for n, deg in rots.items():
        pb = rig.pose.bones[n]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg)); pb.keyframe_insert('rotation_quaternion', frame=f)
rest = {'Torso': 0, 'Neck': 0, 'Head': 0, 'Jaw': 0, 'Tail1': 0, 'Tail2': 0}
pose_key(0, {**rest, 'Jaw': 4})
pose_key(3, {'Torso': 8, 'Neck': 14, 'Head': 10, 'Jaw': 34, 'Tail1': -8, 'Tail2': -6})
pose_key(12, {**rest, 'Jaw': 4})
rig.animation_data.action = A['Idle']
if A['Idle'].slots: rig.animation_data.action_slot = A['Idle'].slots[0]

# ---- Export: the rig at the game's scale (about 2 m tall), its meshes and every clip ----
rig.scale = (0.3, 0.3, 0.3)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/raptor.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/raptor.glb', export_format='GLB', use_selection=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_image_format='AUTO')
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print('RAPTOR triangles', tris, 'bones', len(rig.data.bones), 'clips', sorted(a.name for a in bpy.data.actions))
