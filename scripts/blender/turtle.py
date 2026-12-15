# The snapjaw turtle, built in the broad Vanilla WoW style on the rig of Quaternius's Ultimate Animated Animals wolf
# (KayKit has no quadruped rig, and no pack we hold has a turtle): the wolf's armature and all twelve clips kept, its
# mesh set aside, its legs set wider apart, its neck bent low and its tail tucked down, and a new body grown round the
# bones from soft blobs (metaballs, so the head, neck and legs run smoothly into one another and the face is one piece
# with the neck, coloured with it): thick pillar legs on round feet with big blunt claws, a short thick neck pushed out
# under the shell's front, and a big heavy head: a broad flat skull with brow ridges over small amber eyes, a blunt
# hooked beak, and a massive underslung jaw hanging open on a red mouth, two tusks standing up from its corners.
# Over it, rigid on the spine, the shell that sells a Classic snapjaw at phone distance: a tall dome, one fat ribbed
# roll round its skirt (pale, scalloped), and rows of big faceted spikes raked back over the top. A pale plastron
# shows under the neck.
# Painted on baked masks: blue scaly skin with a pale throat and belly, a yellow carapace with cracked plates,
# cream rolls, horn-coloured claws and tusks (variants: an olive snapjaw under an orange shell, a red saltwater one
# under a slate shell).
#
#   python scripts/blender/turtle.py <Wolf.gltf> <out dir>
# writes <out>/turtle.glb, turtle.blend, turtle_texture.png and turtle-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(7)
V = Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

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

# ---- 1. Posture: the neck bent low and forward out of the shell, the head levelled, the tail tucked down ----------------
POSE = {'Torso3': -8, 'Neck1': -40, 'Neck2': -18, 'Neck3': 6, 'Head': 46, 'Tail1': -70, 'Tail2': 10}
for n, deg in POSE.items():
    pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(deg), 0, 0)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = wolf
for m in list(wolf.modifiers):
    if m.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False)
# The legs set wider (a turtle's stance, out at the shell's corners): every leg bone, its foot and IK target moved out.
bpy.ops.object.mode_set(mode='EDIT')
WIDE = 0.24
LEGS = ('FrontUpperLeg', 'FrontLowerLeg', 'IKFrontLeg', 'FF', 'BackLeg', 'BackUpperLeg', 'BackLowerLeg', 'IKBackLeg', 'FFB', 'PoleTarget', 'PoleTargetBack')
for eb in rig.data.edit_bones:
    base, _, side = eb.name.partition('.')
    if side not in ('L', 'R'): continue
    d = V((WIDE if side == 'L' else -WIDE, 0, 0))
    if base in LEGS: eb.head += d; eb.tail += d
    elif base in ('FrontShoulder', 'BackShoulder'): eb.tail += d
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
bpy.context.view_layer.update()
gone = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(gone)
for c in wolf.users_collection: c.objects.unlink(wolf)
gone.objects.link(wolf); gone.hide_viewport = gone.hide_render = True

B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for n in ('Torso', 'Torso3', 'Neck1', 'Neck2', 'Neck3', 'Head', 'Tail1', 'Tail2', 'FrontUpperLeg.L', 'FrontLowerLeg.L', 'FF.L', 'BackUpperLeg.L', 'BackLowerLeg.L', 'FFB.L'):
    print('BONE', n, tuple(round(x, 2) for x in B[n][0]), tuple(round(x, 2) for x in B[n][1]))
H, HT = B['Head']
HF = (HT - H); HF.z = 0; HF.normalize()  # the head's forward, levelled
UP = Z

# The wolf's bite dips the head to the ground, under the shell's rim here: the neck's share of it is halved.
from mathutils import Quaternion
for act in bpy.data.actions:
    if act.name != 'Attack': continue
    for cb in (c for l in act.layers for st in l.strips for c in st.channelbags):
        for bn in ('Torso3', 'Neck1', 'Neck2', 'Neck3'):
            fcs = [cb.fcurves.find(f'pose.bones["{bn}"].rotation_quaternion', index=i) for i in range(4)]
            if not all(fcs): continue
            for k in range(len(fcs[0].keyframe_points)):
                q = Quaternion([fc.keyframe_points[k].co[1] for fc in fcs])
                q2 = Quaternion().slerp(q, 0.5)
                for i, fc in enumerate(fcs):
                    kp = fc.keyframe_points[k]; dv = q2[i] - kp.co[1]
                    kp.co[1] += dv; kp.handle_left[1] += dv; kp.handle_right[1] += dv

# ---- 2. The body: metaballs round the bones ------------------------------------------------------------------------
def family(name, res=0.04):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5, squash=1.0):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, 1, 1, squash)
def along(d): return V((0, 1, 0)).rotation_difference(d)

mb, mbo = family('TurtleBody')
# The trunk inside the shell (it only shows round the neck and legs, where it carries them in).
blob(mb, V((0, 0.0, 1.45)), 0.62, 1.15, 1.75, 0.75)
FX, BX = B['FF.L'][0].x, B['FFB.L'][0].x
FY, BY = B['FF.L'][0].y - 0.05, B['FFB.L'][0].y - 0.1
for s in (1, -1):
    # Forelegs: a thick upper arm out of the shell, a pillar down to a round elephant foot.
    blob(mb, V((0.52 * s, -0.86, 1.18)), 0.34, 1.0, 1.0, 1.1)
    tube(mb, V((FX * s, -0.92, 0.95)), V((FX * s, FY, 0.3)), 0.38, 0.34, 6)
    blob(mb, V((FX * s, FY - 0.04, 0.13)), 0.37, 1.12, 1.2, 0.5)
    # Hind legs: the haunch, a shorter pillar, the foot.
    blob(mb, V((0.52 * s, 0.72, 1.15)), 0.36, 1.0, 1.1, 1.1)
    tube(mb, V((BX * s, 0.8, 0.9)), V((BX * s, BY, 0.28)), 0.37, 0.33, 5)
    blob(mb, V((BX * s, BY - 0.04, 0.12)), 0.36, 1.1, 1.2, 0.5)
# The tail: a short thick cone tucked under the back of the shell.
t0, t1 = B['Tail1'][0], B['Tail2'][1]
tube(mb, t0 + V((0, -0.1, -0.15)), t1, 0.24, 0.07, 6)
# The neck: short and thick, wrinkled folds left to the paint.
NK = [B['Torso3'][0] + V((0, 0.1, -0.3)), B['Neck1'][0] + V((0, 0, -0.18)), B['Neck2'][0] + V((0, 0, -0.08)), B['Neck3'][0], H]
for a, b in zip(NK, NK[1:]): tube(mb, a, b, 0.4, 0.37, 4)
# The head: big, broad and flat-topped, brow ridges over the eyes, a blunt beak with a little hook.
def hp(f, x, u): return H + HF * f + V((x, 0, 0)) + UP * u
HQ = along(HF)
# (Steve 2026-12-15, "check the reference": the Classic snapjaw's head is tall and boxy like a bulldog's, a short
# square muzzle whose top rises to an upturned point at the nose, a heavy brow low over the eyes, a thick ledge of an
# upper lip over the open mouth, tusks at the jaw's corners and a spike under the chin.)
blob(mb, hp(0.0, 0, 0.16), 0.44, 1.3, 0.95, 1.15, rot=HQ)  # the skull: tall and boxy
blob(mb, hp(0.28, 0, 0.1), 0.32, 1.35, 0.85, 1.05, rot=HQ)  # the muzzle: short and square
blob(mb, hp(0.48, 0, 0.28), 0.17, 1.2, 1.1, 1.0, rot=HQ)  # the bridge rising to the nose
blob(mb, hp(0.66, 0, 0.42), 0.13, 0.95, 1.1, 1.45, rot=HQ)  # the upturned nose point, out past the muzzle
for s in (1, -1):
    blob(mb, hp(0.3, 0.26 * s, 0.5), 0.19, 1.25, 1.05, 0.55, rot=HQ)  # heavy brow ridges, jutting low over the eyes
    blob(mb, hp(-0.04, 0.38 * s, 0.02), 0.27, 0.95, 1.1, 1.05, rot=HQ)  # cheeks
    blob(mb, hp(0.34, 0.2 * s, -0.08), 0.15, 1.2, 1.0, 0.7, rot=HQ)  # the corners of the upper lip
blob(mb, hp(0.36, 0, 0.56), 0.1, 1.2, 1.0, 1.0, rot=HQ, neg=True)  # (the dip between the brows: a scowl)
blob(mb, hp(0.44, 0, -0.06), 0.2, 1.8, 0.85, 0.6, rot=HQ)  # the upper lip's ledge, the muzzle's square front
# The lower jaw: massive and underslung, hanging open; and the mouth's red inside.
jb, jbo = family('TurtleJaw', 0.032)
JAW_OPEN = math.radians(38)
hinge = hp(-0.05, 0, -0.24)
jd = (Matrix.Rotation(JAW_OPEN, 3, X) @ HF).normalized()  # (down and forward)
jup = (Matrix.Rotation(JAW_OPEN, 3, X) @ UP).normalized()
blob(jb, hinge + jd * 0.34, 0.3, 1.6, 1.5, 0.6, rot=along(jd))
blob(jb, hinge + jd * 0.68 + jup * 0.05, 0.23, 1.8, 0.95, 0.7, rot=along(jd))  # the jutting chin
for s in (1, -1): blob(jb, hinge + jd * 0.12 + X * 0.36 * s, 0.2, 1.0, 1.2, 0.9)
blob(jb, hinge + jd * 0.38 + jup * 0.2, 0.2, 1.4, 1.6, 0.6, rot=along(jd), neg=True)  # the hollow of the mouth (a rim of lip round it)
mi, mio = family('TurtleMouth', 0.035)
md = (Matrix.Rotation(JAW_OPEN * 0.5, 3, X) @ HF).normalized()
blob(mi, hinge + md * 0.26 + UP * 0.02, 0.3, 1.45, 1.35, 0.8, rot=along(md))
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'turtle_body'); jaw = to_mesh(jbo, 'turtle_jaw'); mouth = to_mesh(mio, 'turtle_mouth')
for o in (mbo, jbo, mio): bpy.data.objects.remove(o)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 4
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.035, 0.065)
tidy(jaw, 0.025, 0.11)
tidy(mouth, 0.03, 0.12)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth))

# ---- 3. Skin: bone-heat weights on the body (IK and pole targets kept out); jaw and mouth ride the head ----------------
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK', 'Ear'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
def weigh(o, ws):
    for g, w in ws:
        vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add(list(range(len(o.data.vertices))), w, 'REPLACE')
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig
for o in (jaw, mouth): weigh(o, [('Head', 1.0)])
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}

# ---- 4. The shell (rigid on the spine), its rolls, the spikes; claws, tusks, eyes ---------------------------------------
SKIN, BELLY, SHELL, ROLL, SPIKE, CLAW, TOOTH, GUM, EYE, PUPIL = range(10)
NPART = 11.0
SHELLW = [('Back', 0.3), ('Torso', 0.45), ('Torso2', 0.25)]
HEADW = [('Head', 1.0)]

class Part:
    def __init__(self, name, flat=False):
        self.name = name; self.flat = flat; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []; self.h = []
    def v(self, co, pid, w, g=0.0, h=0.0):
        self.verts.append(V(co)); self.pid.append(pid); self.wts.append(w); self.g.append(g); self.h.append(h)
        return len(self.verts) - 1
    def grid(self, rows, closed=True):
        """Quads between consecutive rings of vertex indices."""
        for a, b in zip(rows, rows[1:]):
            n = len(a)
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; self.faces.append((a[i], a[j], b[j], b[i]))
    def cone(self, base, d, length, r, side, pid, w, sides=4, g0=0.0, bend=None, bendk=0.0, flat=1.0):
        """A tapering faceted horn (a spike, claw or tusk); g runs root (0) to tip (1)."""
        d = d.normalized(); side = (side - d * side.dot(d)).normalized(); n = d.cross(side)
        rings = []
        for t, k in ((0.0, 1.0), (0.45, 0.62), (0.8, 0.26)):
            dd = d if bend is None else (d + bend * bendk * t * t).normalized()
            p = base + dd * length * t
            rings.append([self.v(p + (side * math.cos(a) + n * math.sin(a) * flat) * r * k, pid, w, g0 + (1 - g0) * t)
                          for a in (2 * math.pi * i / sides + math.pi / sides for i in range(sides))])
        self.grid(rings)
        tipd = d if bend is None else (d + bend * bendk).normalized()
        tip = self.v(base + tipd * length, pid, w, 1.0)
        for i in range(sides): self.faces.append((rings[-1][i], rings[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(rings[0])))
    def ball(self, c, r, pid, w, sq=(1, 1, 1), seg=12, ring=8):
        st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self.v(c + V((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])), pid, w, 0.5)
        top = self.v(c + V((0, 0, r * sq[2])), pid, w, 0.5); bot = self.v(c - V((0, 0, r * sq[2])), pid, w, 0.5)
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
        for k, arr in (('pid', self.pid), ('grad', self.g), ('band', self.h)):
            a = m.attributes.new(k, 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in arr])
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = rig; o.parent = rig
        for p in m.polygons: p.use_smooth = not self.flat
        return o

# The dome: an oval footprint, the rim lifted at the front over the neck, a tall boxy profile peaking behind the middle.
SA, SB, SY = 1.22, 1.6, 0.05  # half-width, half-length, centre
TOP = 2.55
def rim_z(th):  # th: 0 = left, pi/2 = back, -pi/2 = front
    front = max(0.0, -math.sin(th)); return 0.86 + 0.3 * front ** 3
def dome(th, rho, out=0.0):
    """A point on the shell: rho 1 at the rim to 0 at the crown (crown a little behind the middle)."""
    p = 1.75
    h = (1 - rho ** p) ** (1 / p)
    zr = rim_z(th)
    cy = SY + 0.18 * (1 - rho)
    x = math.cos(th) * SA * rho; y = cy + math.sin(th) * SB * rho
    z = zr + (TOP - zr) * h
    q = V((x, y, z))
    if out:
        n = dome_normal(th, rho); q += n * out
    return q
def dome_normal(th, rho):
    e = 1e-3
    a = dome(th, rho); b = dome(th + e, rho); c = dome(th, max(0.0, rho - e))
    n = (b - a).cross(c - a)
    if n.length < 1e-9: return Z.copy()
    n.normalize()
    return n if n.z > -0.2 or True else -n
NT, NR = 48, 14
shell = Part('turtle_shell')
rows = []
for k in range(NR + 1):
    rho = 1.0 - k / NR * 0.999
    rows.append([shell.v(dome(2 * math.pi * i / NT, rho), SHELL, SHELLW, rho) for i in range(NT)])
crown = shell.v(dome(0, 0.0), SHELL, SHELLW, 0.0)
shell.grid(rows)
for i in range(NT): shell.faces.append((rows[-1][i], rows[-1][(i + 1) % NT], crown))
# Underneath: the plastron, a pale plate bulging down a little (the neck and legs come out through it).
plast = []
for k, (sc, dz) in enumerate(((1.0, 0.0), (0.92, -0.09), (0.7, -0.17), (0.4, -0.21))):
    plast.append([shell.v(V((math.cos(2 * math.pi * i / NT) * SA * sc * 0.97, SY + math.sin(2 * math.pi * i / NT) * SB * sc * 0.97,
                            rim_z(2 * math.pi * i / NT) - 0.08 + dz - 0.12 * k)), BELLY, SHELLW, 0.0) for i in range(NT)])
pc = shell.v(V((0, SY, 0.86 - 0.08 - 0.21 - 0.36)), BELLY, SHELLW)
for a, b in zip(plast, plast[1:]):
    for i in range(NT): j = (i + 1) % NT; shell.faces.append((a[i], b[i], b[j], a[j]))
for i in range(NT): shell.faces.append((plast[-1][i], pc, plast[-1][(i + 1) % NT]))
# Join the dome's rim to the plastron's edge.
for i in range(NT): j = (i + 1) % NT; shell.faces.append((rows[0][i], plast[0][i], plast[0][j], rows[0][j]))

# The rolls: fat ribbed tubes round the skirt, scalloped (a bulge per rib); band = the rib stripes.
def roll(part, rho, r0, ribs, out=0.0, seg=52, sides=8):
    rings = []
    for i in range(seg):
        th = 2 * math.pi * i / seg
        c = dome(th, rho, out)
        n = dome_normal(th, rho)
        t = (dome(th + 1e-3, rho) - dome(th - 1e-3, rho)).normalized()
        b = t.cross(n).normalized()
        wave = 0.5 + 0.5 * math.cos(ribs * th)
        r = r0 * (0.82 + 0.3 * wave)
        rings.append([part.v(c + (n * math.cos(a) + b * math.sin(a)) * r, ROLL, SHELLW, rho, wave)
                      for a in (2 * math.pi * k / sides for k in range(sides))])
    for i in range(seg):
        a, b2 = rings[i], rings[(i + 1) % seg]
        for k in range(sides): l = (k + 1) % sides; part.faces.append((a[k], b2[k], b2[l], a[l]))
roll(shell, 1.0, 0.26, 26, out=0.08)  # (one roll: a second one stacked the shell like a cake, Steve)

# The plates (Steve 2026-12-15, "check the reference"): Classic's shell is tiers of big broad triangular plates, each a
# flat-faced pyramid standing up off the dome and leaning back, overlapping like roof tiles in rings round the crown, a
# ridge of the biggest along the spine; not separate thin spikes.
spikes = Part('turtle_spikes', flat=True)
def spike_at(th, rho, L, r, lean=0.25):
    base = dome(th, rho, -0.08); n = dome_normal(th, rho)
    d = (n * 0.6 + Z * 0.65 + V((0, lean, 0))).normalized()  # (tips up, a little back: a jagged crown)
    side = V((-math.sin(th), math.cos(th), 0)) if rho > 0.05 else X  # broad across the dome (round the rings)
    if abs(side.dot(d)) > 0.9: side = X
    spikes.cone(base, d, L, r, side, SPIKE, SHELLW, sides=4, g0=0.0, flat=0.55)
for i in range(13):  # the outer tier, over the roll: plates edge to edge
    spike_at(2 * math.pi * (i + 0.5) / 13, 0.8, 0.5, 0.5)
for i in range(9):  # the middle tier
    spike_at(2 * math.pi * i / 9 + 0.15, 0.56, 0.56, 0.48)
for i in range(6):  # the inner tier
    spike_at(2 * math.pi * (i + 0.5) / 6, 0.32, 0.6, 0.45)
spike_at(-math.pi / 2, 0.06, 0.66, 0.42)  # the crown
spike_at(math.pi / 2, 0.12, 0.6, 0.4)

# Claws: three big blunt horn cones at the front of each foot.
bits = Part('turtle_bits')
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
claws = Part('turtle_claws', flat=True)
for (fy, fx) in ((FY - 0.04, FX), (BY - 0.04, BX)):
    for s in (1, -1):
        for k in (-1, 0, 1):
            ang = k * 0.5
            dirn = V((math.sin(ang) * s, -math.cos(ang), 0))
            o = V((fx * s, fy, 0.13)) + dirn * 1.2
            h = cast(o, -dirn)
            if not h: continue
            claws.cone(h[0] - dirn * 0.1, dirn + V((0, 0, -0.22)), 0.32 if k == 0 else 0.27, 0.13, Z, CLAW, face_weights(h[2], h[0]), sides=6)
# Tusks: two big ones standing up from the jaw's front corners, and a few short teeth along it; small upper fangs.
for s in (1, -1):
    h = cast(hinge + jd * 0.5 + X * 0.4 * s + jup * 1.0, -jup, jbvh)  # (at the jaw's corners, splayed out)
    if h: bits.cone(h[0] - jup * 0.05, jup + HF * 0.12 + X * 0.38 * s, 0.4, 0.1, HF, TOOTH, HEADW, sides=7, bend=-X * s, bendk=-0.25)
    for f in (0.62,):
        h = cast(hinge + jd * f + X * 0.3 * s + jup * 1.0, -jup, jbvh)
        if h: bits.cone(h[0] - jup * 0.03, jup, 0.09, 0.035, HF, TOOTH, HEADW, sides=5)
    h = cast(hp(0.38, 0.22 * s, -1.0), UP)
    if h: bits.cone(h[0] + UP * 0.03, -UP + HF * 0.1, 0.11, 0.04, HF, TOOTH, HEADW, sides=5)
# The spike under the chin, pointing down and forward.
h = cast(hinge + jd * 0.62 - jup * 1.5, jup, jbvh)
if h: bits.cone(h[0] + jup * 0.05, -jup + jd * 0.5, 0.3, 0.09, X, TOOTH, HEADW, sides=6)
# Eyes: small amber under the brow, a dark pupil, a pinpoint of light.
for s in (1, -1):
    d = (HF * 0.55 + X * s).normalized()
    h = cast(hp(0.3, 0.29 * s, 0.33) + d * 2, -d)
    if h:
        c = h[0] - h[1] * 0.03
        bits.ball(c, 0.09, EYE, HEADW, sq=(1, 1, 0.8))
        bits.ball(c + h[1] * 0.072, 0.036, PUPIL, HEADW, sq=(1, 1, 1.2), seg=8, ring=6)
        bits.ball(c + (h[1] * 0.7 + UP * 0.5 + HF * 0.3).normalized() * 0.07, 0.013, TOOTH, HEADW, seg=6, ring=4)

so = shell.build(); po = spikes.build(); co = claws.build(); bo = bits.build()
for o in (so, po, co, bo): print('PART', o.name, tris(o))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/turtle_stage.blend')

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# Per corner: R = part, G = grad (shell: rim to crown; horns: root to tip), B = band (rolls: the ribs; skin: throat).
def mask_layer(o): return o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
at = mask_layer(body)
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]; c = v.co
        # The pale throat and belly: undersides of the neck and head, fading up the sides.
        under = max(0.0, min(1.0, (-v.normal.z - 0.15) / 0.5)) if c.y < -1.0 and 0.7 < c.z < hinge.z - 0.05 else 0.0  # (the throat only: not under the upper lip)
        at.data[li].color = (SKIN / NPART, 0.0, under, 1)
at = mask_layer(jaw)
for p in jaw.data.polygons:
    rel = p.center - hinge
    inside = p.normal.dot(jup) > 0.25 and abs(rel.x) < 0.3 and rel.dot(jd) < 0.66  # (the hollow; its rim stays skin)
    for li in p.loop_indices:
        n = jaw.data.vertices[jaw.data.loops[li].vertex_index].normal
        at.data[li].color = ((GUM if inside else SKIN) / NPART, 0, max(0.0, min(1.0, -n.dot(jup))) * 0.9, 1)
at = mask_layer(mouth)
for p in mouth.data.polygons:
    for li in p.loop_indices: at.data[li].color = (GUM / NPART, 1.0, 0, 1)  # (G: the mouth's depths, darker)
for o in (so, po, co, bo):
    at = mask_layer(o); pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data; ha = o.data.attributes['band'].data
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            at.data[li].color = (pa[vi].value / NPART, ga[vi].value, ha[vi].value, 1)
parts = [body, jaw, mouth, so, po, co, bo]
mat = bpy.data.materials.new('turtle'); mat.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat)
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
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # R: the shell's plates (big cells, distance to their edges); G: the skin's scales (small cells); B: facing up.
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, 2.6), (1, 11.0)):
            vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = sc
            vo.inputs['Randomness'].default_value = 0.85
            L(tc.outputs['Object'], vo.inputs['Vector']); L(vo.outputs['Distance'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'detail'):
    graph(mat, which); bpy.ops.object.bake(type='EMIT')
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
pid = np.rint(M[..., 0] * NPART).astype(int); grad = M[..., 1:2]; band = M[..., 2:3]
plate = D[..., 0:1]; scale = D[..., 1:2]; top = D[..., 2:3]
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
PALETTES = {
    # The cove's snapjaw: blue scaly skin, a pale aqua throat, a yellow carapace, a cream roll.
    'turtle': dict(skin=rgb(58, 118, 196), skin_d=rgb(22, 52, 120), skin_l=rgb(120, 182, 236), belly=rgb(176, 226, 232),
                   shell=rgb(214, 204, 74), shell_lo=rgb(186, 176, 58), shell_d=rgb(70, 82, 34),
                   roll=rgb(232, 224, 200), roll_d=rgb(150, 138, 116), spike=rgb(214, 204, 84), spike_d=rgb(98, 120, 44)),
    # Variant a, the river snapjaw: olive-green skin under an orange shell with pale gold rolls.
    'turtle-variant-a': dict(skin=rgb(118, 142, 58), skin_d=rgb(54, 70, 26), skin_l=rgb(170, 188, 96), belly=rgb(214, 214, 150),
                             shell=rgb(222, 150, 58), shell_lo=rgb(196, 128, 50), shell_d=rgb(96, 54, 22),
                             roll=rgb(226, 222, 168), roll_d=rgb(140, 128, 84), spike=rgb(236, 170, 70), spike_d=rgb(130, 70, 28)),
    # Variant b, the saltwater snapjaw: brick-red skin under a slate shell, orange rolls.
    'turtle-variant-b': dict(skin=rgb(196, 78, 42), skin_d=rgb(110, 34, 20), skin_l=rgb(236, 130, 80), belly=rgb(236, 190, 140),
                             shell=rgb(70, 74, 84), shell_lo=rgb(56, 60, 70), shell_d=rgb(24, 26, 32),
                             roll=rgb(232, 150, 76), roll_d=rgb(140, 70, 34), spike=rgb(84, 90, 102), spike_d=rgb(34, 36, 44)),
}
COMMON = dict(claw=rgb(238, 222, 140), claw_d=rgb(120, 96, 52), tooth=rgb(246, 238, 210), gum=rgb(150, 30, 40),
              eye=rgb(236, 170, 40), pupil=rgb(14, 10, 8))
def paint(P):
    P = {**COMMON, **P}
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    # Skin: scales with dark grooves, lighter on top, the throat pale.
    sc = ss(0.02, 0.12, scale)
    skin = mix(P['skin_d'], P['skin'], 0.35 + 0.65 * sc)
    skin = mix(skin, P['skin_l'], np.clip(up_, 0, 1) * 0.45 * sc)
    skin = mix(skin, P['belly'] * (0.8 + 0.2 * sc), np.clip(band * 1.3, 0, 1))
    # The carapace: cracked plates, greener toward the skirt, lighter on the crown.
    pl = ss(0.0, 0.07, plate)
    sh = mix(P['shell_lo'], P['shell'], ss(0.12, 0.45, 1 - grad))
    sh = mix(P['shell_d'], sh, 0.35 + 0.65 * pl) * (0.95 + 0.1 * np.clip(up_, 0, 1))
    # The rolls: ribs (bright on the bulges, dark in the grooves), a darker underside.
    rb = ss(0.15, 0.8, band)
    rl = mix(P['roll_d'], P['roll'], 0.45 + 0.55 * rb) * (0.88 + 0.12 * np.clip(up_ + 0.6, 0, 1))
    # Spikes: a dark root to a bright tip, the edges caught in the light.
    sp = mix(P['spike_d'], P['spike'], ss(0.0, 0.7, grad)); sp = mix(sp, np.ones(3) * 0.97, ss(0.75, 1.0, grad) * 0.5)
    cl = mix(P['claw_d'], P['claw'], ss(0.0, 0.5, grad))
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN), skin, col)
    col = np.where(sel(BELLY), P['belly'] * (0.75 + 0.25 * pl), col)
    col = np.where(sel(SHELL), sh, col)
    col = np.where(sel(ROLL), rl, col)
    col = np.where(sel(SPIKE), sp, col)
    col = np.where(sel(CLAW), cl, col)
    col = np.where(sel(TOOTH), mix(P['claw_d'], P['tooth'], ss(0.0, 0.4, grad)), col)
    col = np.where(sel(GUM), P['gum'] * (1 - 0.4 * grad) * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(PUPIL), P['pupil'] * np.ones_like(col), col)
    soft = np.where(sel(ROLL) | sel(SPIKE), 0.7 + 0.3 * ao, ao)  # (the rolls and spikes sit in the shell's shadow: kept light)
    return np.clip(col * soft, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(160, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/turtle_texture.png'); it.image.name = 'turtle_texture'
L(it.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad', 'band'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/turtle.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/turtle.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/turtle.glb')
