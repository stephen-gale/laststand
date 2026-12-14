# The stag, in the broad Vanilla WoW style, on the rig of Quaternius's Ultimate Animated Animals stag (KayKit has no
# quadruped rig; the pack's own stag has the right skeleton and every clip a deer needs: Idle, Walk, Gallop,
# Attack_Headbutt, the hit reactions and Death). Its armature and all thirteen clips kept; its faceted low-poly mesh and
# its antlers set aside, and a new smooth body grown round the bones from soft blobs (metaballs, as the bear), in the
# shape of the old world's stags: a slim, leggy body (a deep chest, a tucked belly, round haunches), a long neck carried
# high under a dark shaggy mane that hangs from the throat as a beard, a long narrow head with a slightly roman nose,
# big dark eyes set at the sides, large ears standing out sideways, a black nose, a white tail, and slender legs on
# pale fetlocks and dark cloven hooves. Above it all what makes it a WoW stag at phone distance: a great bushy crown of
# antlers, two thick beams sweeping up and out and branching into many flattened, leaf-like tines.
# Skinned with bone-heat weights (the body) or rigid on the head (antlers, ears, eyes, nose), smooth-shaded, and painted
# through masks baked in Cycles with the palettes laid on in numpy: a warm russet-brown coat, darker along the back and
# legs, a paler belly, the dark brown mane (variants: the Shadowhorn's teal-black and a pale silver spirit stag).
#
#   pip install bpy pillow numpy   (Python 3.11; Blender 5.0 as a module, Cycles on the CPU)
#   python scripts/blender/stag.py <Stag.gltf> <out dir>
# writes <out>/stag.glb, stag.blend, stag_texture.png and stag-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], os.path.abspath(args[1])  # (absolute: a relative texture path is lost on export)
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
R = random.Random(11)
V = Vector
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
rig = bpy.data.objects['AnimalArmature']; rig.name = 'Stag_Rig'
for a in bpy.data.actions: a.use_fake_user = True
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
# The pack's mesh and antlers go into a hidden collection (kept, not used).
gone = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(gone)
for n in ('Stag', 'Stag_Horns'):
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    gone.objects.link(o)
gone.hide_viewport = gone.hide_render = True

B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
H, HT = B['Head']
HF = (HT - H).normalized()  # along the head: forward and a little down
UP = HF.cross(X).normalized()
if UP.z < 0: UP = -UP
HS = float(os.environ.get('HS', 1.3))  # the head drawn a size up, to read at phone distance
def hp(f, x, u): return H + (HF * f + X * x + UP * u) * HS
def along(d): return V((0, 1, 0)).rotation_difference(d.normalized())  # (an ellipsoid's long axis, its local Y, laid along d)
HQ = along(HF)

# ---- 1. The body: metaballs round the bones --------------------------------------------------------------------------
def family(name, res=0.03):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=6, sx=1.0):
    n = max(n, math.ceil((b - a).length / (min(ra, rb) * 0.55)) + 1)  # (close enough to run together, not beads)
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, sx, 1, 1)
mb, mbo = family('StagBody')
# Trunk: round haunches, a long back, a deep chest and a tucked belly, the withers a little above the rump.
blob(mb, V((0, 1.0, 2.74)), 0.47, 1.0, 1.05, 0.92)
blob(mb, V((0, 0.42, 2.66)), 0.5, 1.0, 1.15, 0.92)
blob(mb, V((0, -0.3, 2.58)), 0.55, 0.95, 1.1, 1.02)
blob(mb, V((0, -0.92, 2.56)), 0.55, 0.92, 0.9, 1.1)
blob(mb, V((0, -1.02, 3.0)), 0.3, 0.9, 1.5, 0.8)  # the withers
blob(mb, V((0, -1.38, 2.3)), 0.33, 1.0, 1.0, 1.0)  # the brisket
# The neck: long, carried high, flattened sideways; its front filled out where the mane hangs.
tube(mb, V((0, -1.4, 2.78)), V((0, -2.0, 3.62)), 0.38, 0.23, 7, sx=0.78)
for P, r in ((V((0, -2.0, 3.28)), 0.19), (V((0, -1.86, 3.0)), 0.24), (V((0, -1.7, 2.68)), 0.27), (V((0, -1.55, 2.4)), 0.25)):
    blob(mb, P, r, 0.85, 1.0, 1.0)  # the throat's beard
for s in (1, -1):
    # Forelegs: the shoulder's mass, a muscled forearm, a knobbly knee, a slender cannon, the fetlock, the pastern.
    blob(mb, V((0.28 * s, -1.02, 2.42)), 0.36, 0.72, 1.0, 1.35)
    tube(mb, V((0.36 * s, -1.1, 2.0)), V((0.37 * s, -1.16, 1.2)), 0.17, 0.095, 6)
    blob(mb, V((0.37 * s, -1.16, 1.15)), 0.1)
    tube(mb, V((0.37 * s, -1.16, 1.1)), V((0.37 * s, -1.11, 0.33)), 0.08, 0.072, 6)
    blob(mb, V((0.37 * s, -1.11, 0.28)), 0.092)
    tube(mb, V((0.37 * s, -1.12, 0.26)), V((0.37 * s, -1.19, 0.1)), 0.08, 0.085, 3)
    # Hind legs: a deep round haunch, the gaskin back to the hock, the cannon straight down.
    blob(mb, V((0.31 * s, 0.98, 2.42)), 0.42, 0.75, 1.12, 1.3)
    tube(mb, V((0.36 * s, 0.95, 1.95)), V((0.39 * s, 1.72, 1.46)), 0.21, 0.1, 6)
    blob(mb, V((0.39 * s, 1.76, 1.42)), 0.1, 1, 1.2, 1)
    tube(mb, V((0.39 * s, 1.74, 1.38)), V((0.39 * s, 1.6, 0.33)), 0.08, 0.072, 6)
    blob(mb, V((0.39 * s, 1.6, 0.28)), 0.092)
    tube(mb, V((0.39 * s, 1.58, 0.26)), V((0.39 * s, 1.5, 0.1)), 0.08, 0.085, 3)
# The mane's beard: long lobes hanging from the throat and the front of the chest, uneven in length, so its lower edge
# is ragged (smooth forms read as shaggy hair from the game's camera; thin hanging strands read as teeth).
NFD = V((0, -0.55, -0.83))  # (down and forward off the neck's line: its throat)
for k in range(11):
    t = k / 10
    C = V((0, -2.05, 3.66)).lerp(V((0, -1.4, 2.6)), t); rad = 0.23 + (0.4 - 0.23) * t
    drop = 0.1 + 0.16 * math.sin(math.pi * min(1, t * 1.2)) + (0.1 if k % 2 else 0.0)
    for x in ((0.0,) if k < 2 else (-0.09, 0.09)):
        blob(mb, C + NFD * rad * 0.75 + V((x, 0, -drop)), 0.12 + 0.05 * t, 0.85, 0.8, 1.9 + (0.5 if k % 2 else 0.0))
tube(mb, V((0, 1.45, 2.92)), V((0, 1.7, 2.8)), 0.13, 0.1, 4)  # the tail
# Head: a long narrow head, a rounded crown, a slightly roman nose running to a broad soft muzzle; the lower jaw closed.
blob(mb, hp(0.08, 0, 0.04), 0.26 * HS, 0.95, 1.15, 0.95, rot=HQ)  # the crown
blob(mb, hp(0.3, 0, 0.1), 0.19 * HS, 0.95, 1.4, 0.9, rot=HQ)  # the brow and bridge
for s in (1, -1): blob(mb, hp(0.3, 0.12 * s, -0.06), 0.17 * HS)  # the cheeks
blob(mb, hp(0.62, 0, 0.0), 0.15 * HS, 0.85, 2.0, 0.95, rot=HQ)  # the nose
blob(mb, hp(0.9, 0, -0.05), 0.125 * HS, 0.95, 1.1, 0.95, rot=HQ)  # the muzzle
blob(mb, hp(0.56, 0, -0.16), 0.11 * HS, 0.85, 2.4, 0.8, rot=HQ)  # the lower jaw
blob(mb, hp(0.86, 0, -0.17), 0.08 * HS)  # the chin
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob
body = to_mesh(mbo, 'stag_body'); bpy.data.objects.remove(mbo)
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
tidy(body, 0.028, float(os.environ.get('DECIM', 0.062)))
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body))

# ---- 2. Skin: bone-heat weights on the body (IK targets and pole targets kept out) ---------------------------------
NODEF = [b for b in rig.data.bones if b.name.startswith(('PoleTarget', 'IK'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
me = body.data
gname = {g.index: g.name for g in body.vertex_groups}

# ---- 3. The parts: antlers, ears, eyes, nose, hooves --------------------------------------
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

# Part ids painted in the mask
FUR, ANTLER, HOOF, NOSE, EYE, SHINE, EARIN, MANE = range(8)
NPART = 10.0
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def _v(self, p, w, pid, g):
        self.verts.append(p); self.wts.append(w); self.pid.append(pid); self.g.append(g); return len(self.verts) - 1
    def path(self, pts, radii, nref, pid, weights, flat=1.0, sides=7, g0=0.0, g1=1.0):
        """A tube along the points, its cross-section an ellipse (flat = thickness / width, the thin way along nref);
        a radius of 0 at the end closes it to a point. g runs g0 to g1 along it."""
        rings = []; n = len(pts)
        for i, (p, r) in enumerate(zip(pts, radii)):
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
            side = nref.cross(t)
            if side.length < 1e-4: side = t.orthogonal()
            side.normalize(); nn = t.cross(side).normalized()
            g = g0 + (g1 - g0) * i / (n - 1)
            if r <= 1e-5: rings.append([self._v(p, weights, pid, g)]); continue
            rings.append([self._v(p + side * math.cos(a * 2 * math.pi / sides) * r + nn * math.sin(a * 2 * math.pi / sides) * r * flat, weights, pid, g) for a in range(sides)])
        for a, b in zip(rings, rings[1:]):
            if len(b) == 1:
                for i in range(sides): self.faces.append((a[i], a[(i + 1) % sides], b[0]))
            else:
                for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        if len(rings[0]) > 1: self.faces.append(tuple(reversed(rings[0])))
    def ball(self, c, r, pid, weights, sq=(1, 1, 1), rot=None, seg=10, ring=7):
        st = len(self.verts); q = rot or Quaternion()
        def P(x, y, z): return c + q @ V((x * r * sq[0], y * r * sq[1], z * r * sq[2]))
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self._v(P(math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)), weights, pid, 0.5)
        top = self._v(P(0, 0, 1), weights, pid, 0.5); bot = self._v(P(0, 0, -1), weights, pid, 0.5)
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
horns = Part('stag_antlers'); bits = Part('stag_bits')
# Antlers: from the crown, each beam sweeps up and out and a little back, then forward at the top; tines spring off it
# forward, outward and up, each a flattened, leaf-like blade, fat in the middle, curling up at the tip; the longer ones fork.
def curve(base, d, length, curl, n=5):
    d = d.normalized(); return [base + d * (length * t) + Z * (curl * length * t * t) for t in (i / (n - 1) for i in range(n))]
ANT = float(os.environ.get('ANT', 1.0))
BEAM = [(0, 0, 0), (0.28, 0.24, 0.12), (0.6, 0.48, 0.16), (0.9, 0.76, 0.08), (1.1, 1.06, -0.05), (1.2, 1.36, -0.2), (1.22, 1.6, -0.34)]
BEAMR = [0.11, 0.1, 0.088, 0.075, 0.062, 0.048, 0.0]
# (where along the beam, direction (out, up, back), length, curl)
TINES = [(0.8, (0.1, 0.25, -1.0), 0.55, 0.3), (1.7, (-0.1, 0.4, -0.9), 0.6, 0.3), (2.2, (0.8, 0.25, 0.55), 0.5, 0.25),
         (2.6, (0.6, 0.6, -0.55), 0.55, 0.2), (3.0, (0.1, 0.55, 0.85), 0.46, 0.25), (3.4, (1.0, 0.45, -0.1), 0.52, 0.2),
         (3.8, (-0.4, 0.65, -0.65), 0.5, 0.2), (4.2, (0.75, 0.6, 0.45), 0.46, 0.2), (4.6, (0.2, 0.8, -0.55), 0.42, 0.2),
         (5.0, (0.85, 0.75, -0.2), 0.36, 0.15), (5.4, (-0.3, 0.85, 0.35), 0.32, 0.15)]
for s in (1, -1):
    root = hp(0.1, 0.13 * s, 0.24)
    def L(a, b, c): return (X * (a * s) + Z * b + Y * c) * ANT
    beam = [root + L(*p) for p in BEAM]
    horns.path(beam, [r * ANT for r in BEAMR], Y, ANTLER, HEADW, flat=0.8, sides=8, g0=0.0, g1=1.0)
    for at, d, ln, curl in TINES:
        i = int(at); f = at - i; base = beam[i].lerp(beam[min(i + 1, 6)], f)
        r0 = (BEAMR[i] + (BEAMR[min(i + 1, 6)] - BEAMR[i]) * f) * ANT * 1.15
        dd = L(*d).normalized(); ln *= ANT * R.uniform(0.9, 1.1) * 1.4
        pts = curve(base - dd * r0 * 0.5, dd, ln, curl, 6)
        nref = dd.cross(Z).normalized() if abs(dd.dot(Z)) < 0.95 else X
        nref = dd.cross(nref).normalized()  # the blade lies in the plane of the tine and the up direction
        g0 = 0.2 + 0.6 * at / 6
        horns.path(pts, [r0, r0 * 1.3, r0 * 1.35, r0 * 1.1, r0 * 0.6, 0.0], nref, ANTLER, HEADW, flat=0.38, sides=7, g0=g0, g1=1.0)
        if ln > 0.62 * ANT:  # a fork near the tip
            fb = pts[3]; fd = (dd + Z * 0.8 + X * s * 0.3).normalized()
            horns.path(curve(fb, fd, ln * 0.4, 0.2, 4), [r0 * 0.8, r0 * 0.75, r0 * 0.4, 0.0], nref, ANTLER, HEADW, flat=0.5, sides=6, g0=0.85, g1=1.0)
    bits.ball(root + Z * 0.02, 0.1, ANTLER, HEADW, sq=(1, 1, 0.6), seg=8, ring=5)  # the burr where the antler meets the skull
# Ears: big, standing out sideways and a little up, leaf-shaped, the opening to the front.
for s in (1, -1):
    base = hp(0.02, 0.17 * s, 0.14)
    d = (X * s * 0.95 + Z * 0.35 + Y * 0.15).normalized()
    pts = curve(base, d, 0.56, 0.15, 6)
    bits.path(pts, [0.06, 0.12, 0.14, 0.12, 0.07, 0.0], -HF, EARIN, HEADW, flat=0.38, sides=8)
EYES = []
# Eyes: big, dark and glossy, set at the sides, each with a pinpoint of light.
for s in (1, -1):
    d = (X * s * 0.85 + HF * 0.35 + UP * 0.15).normalized()
    h = cast(hp(0.34, 0.13 * s, 0.07) + d * 0.8, -d)
    if h:
        c = h[0] - h[1] * 0.02; EYES.append(c)
        bits.ball(c, 0.078, EYE, HEADW, sq=(0.7, 1.15, 0.9), rot=along(HF))
        bits.ball(c + (h[1] * 0.8 + UP * 0.4 + HF * 0.3).normalized() * 0.055, 0.014, SHINE, HEADW, seg=6, ring=4)
# The nose: a black pad at the muzzle's tip.
h = cast(hp(1.5, 0, -0.03), -HF)
if h: bits.ball(h[0] + HF * 0.0, 0.09, NOSE, HEADW, sq=(1.25, 0.75, 0.9), rot=along(HF))
# Hooves: dark cloven wedges under each leg.
for (x, y, bone) in ((0.37, -1.19, 'FF'), (0.39, 1.5, 'FFB')):
    for s in (1, -1):
        w = [(f'{bone}.{"L" if s > 0 else "R"}', 1.0)]
        for k in (1, -1):
            c = V((x * s + 0.045 * k, y - 0.03, 0.075))
            bits.ball(c, 0.075, HOOF, w, sq=(0.7, 1.25, 1.0), rot=Quaternion(X, math.radians(-12)), seg=8, ring=5)
# (Tufts or strands on the beard read as pine-cone scales or teeth, as on the bear: the mane is shaped and painted.)
ho = horns.build(); bo = bits.build()
print('PARTS tris antlers', tris(ho), 'bits', tris(bo))

if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/stag_stage.blend'); sys.exit(0)

# ---- 4. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask:  R = part, G = legs (the dark stockings), B = mane (the dark neck)
# mask2: R = muzzle (pale round the nose and chin), G = white (tail, inner ears), B = fetlock band
LEGB = ('Front', 'BackLeg', 'BackUpper', 'BackLower', 'FF', 'FFB')
def dom(o, v):
    gn = {g.index: g.name for g in o.vertex_groups}
    return gn[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def layer(o, name): return o.data.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER')
def clamp(x): return max(0.0, min(1.0, x))
m1, m2 = layer(body, 'mask'), layer(body, 'mask2')
for p in body.data.polygons:
    for li in p.loop_indices:
        v = body.data.vertices[body.data.loops[li].vertex_index]; co = v.co; b = dom(body, v)
        leg = clamp((1.55 - co.z) / 0.8) if b.startswith(LEGB) or co.z < 1.2 else 0.0
        f = (co - H).dot(HF)
        # the mane: the neck from behind the jaw to the chest, heaviest at the throat
        edge = -1.25 - (3.0 - co.z) * 0.3  # (slanting back over the withers)
        under = (co - H).dot(UP) < -0.22 * HS and f < 0.55 * HS  # (behind and under the jaw: the beard begins there)
        mn = clamp((edge - co.y) / 0.35) if co.z > 1.9 and (b != 'Head' and f < 0.1 * HS or under) else 0.0
        mz = clamp((f - 0.78) / 0.12) if b in ('Head', 'Neck3') and f > 0 else 0.0
        if b in ('Head',) and (co - H).dot(UP) < -0.12 and f > 0.4: mz = max(mz, 0.7)  # the chin
        wt = 1.0 if co.y > 1.5 and co.z > 2.6 and abs(co.x) < 0.16 else 0.0  # the tail
        for e in EYES: wt = max(wt, 0.55 * clamp((0.14 - (co - e).length) / 0.03))  # a pale ring round each eye
        band = 1.0 if 0.14 < co.z < 0.3 else 0.0
        m1.data[li].color = (FUR / NPART, leg, mn, 1); m2.data[li].color = (mz, wt, band, 1)
for o in (ho, bo):
    m1, m2 = layer(o, 'mask'), layer(o, 'mask2'); pa = o.data.attributes['pid'].data; ga = o.data.attributes['grad'].data
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi = o.data.loops[li].vertex_index
            pv = round(pa[vi].value)
            m1.data[li].color = (pv / NPART, 0, 1.0 if pv == MANE else 0.0, 1)
            m2.data[li].color = (ga[vi].value if pv == ANTLER else 0.0, 0, 0, 1)
# The ears' insides: pale where the surface faces forward.
m2 = bo.data.color_attributes['mask2']; pa = bo.data.attributes['pid'].data
for p in bo.data.polygons:
    if round(pa[bo.data.loops[p.loop_indices[0]].vertex_index].value) == EARIN and p.normal.dot(HF) > 0.2:
        for li in p.loop_indices: m2.data[li].color = (0, 0.6, 0, 1)
parts = [body, ho, bo]
mat = bpy.data.materials.new('stag'); mat.use_nodes = True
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
imgs = {k: bake_img(k) for k in ('mask', 'mask2', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
    em = N('ShaderNodeEmission'); Lk(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which in ('mask', 'mask2'):
        a = N('ShaderNodeAttribute'); a.attribute_name = which; Lk(a.outputs['Color'], em.inputs[0])
    elif which == 'detail':
        # Coat strokes: noise drawn out along the body (R) and down the legs (G); B = which way the surface faces (up).
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, (14, 2.4, 14)), (1, (14, 14, 2.4))):
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; Lk(tc.outputs['Object'], mp.inputs['Vector'])
            nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.6
            Lk(mp.outputs['Vector'], nz.inputs['Vector']); Lk(nz.outputs['Fac'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); Lk(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        Lk(sep.outputs['Z'], ma.inputs[0]); Lk(ma.outputs[0], comb.inputs[2]); Lk(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'mask2', 'detail'):
    graph(mat, which); bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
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
pid = np.rint(M[..., 0] * NPART).astype(int); leg = M[..., 1:2]; mn = M[..., 2:3]
mz = M2[..., 0:1]; wt = M2[..., 1:2]; band = M2[..., 2:3]
streak = np.where(leg > 0.3, D[..., 1:2], D[..., 0:1]); top = D[..., 2:3]
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PALETTES = {
    # Moonwood's stag: a warm russet coat, a darker saddle, a paler belly, dark stockings, the dark brown mane.
    'stag': dict(coat=rgb(178, 104, 50), back=rgb(120, 66, 34), belly=rgb(214, 168, 112), leg=rgb(82, 50, 32), mane=rgb(58, 38, 26),
                 muzzle=rgb(104, 64, 40), white=rgb(240, 232, 216), ant=rgb(70, 48, 32), anttip=rgb(196, 168, 120)),
    # Variant a, the Shadowhorn's: teal-black, a black mane and antlers, grey-green tips.
    'stag-variant-a': dict(coat=rgb(46, 72, 74), back=rgb(26, 40, 44), belly=rgb(76, 104, 102), leg=rgb(20, 28, 30), mane=rgb(16, 20, 22),
                           muzzle=rgb(60, 76, 76), white=rgb(150, 170, 164), ant=rgb(24, 24, 26), anttip=rgb(110, 124, 116)),
    # Variant b, a pale silver spirit stag: blue-white, slate antlers.
    'stag-variant-b': dict(coat=rgb(196, 214, 224), back=rgb(150, 170, 190), belly=rgb(232, 240, 244), leg=rgb(120, 136, 156), mane=rgb(110, 124, 146),
                           muzzle=rgb(170, 184, 198), white=rgb(250, 252, 255), ant=rgb(70, 84, 104), anttip=rgb(190, 206, 222)),
}
COMMON = dict(hoof=rgb(44, 40, 44), band=rgb(222, 214, 196), nose=rgb(22, 18, 18), eye=rgb(30, 18, 12), shine=rgb(255, 255, 250))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.2, -1, 1)
    up_ = np.clip((top - 0.5) * 2, -1, 1)
    coat = mix(P['coat'], P['back'], np.clip(up_ - 0.35, 0, 1) * 1.1)  # the darker saddle along the back
    coat = mix(coat, P['belly'], np.clip(-up_ - 0.25, 0, 1) * 1.2)  # the pale belly and undersides
    coat = mix(coat, P['leg'], np.clip((leg - 0.1) * 1.4 + st * 0.25, 0, 1))
    coat = mix(coat, P['mane'], np.clip((mn - 0.5 + st * 0.45) * 4, 0, 1))  # (a ragged, shaggy edge to the mane)
    coat = mix(coat, P['muzzle'], np.clip(mz, 0, 1))
    coat = mix(coat, P['white'], np.clip(wt, 0, 1))
    coat = mix(coat, P['band'], np.clip(band, 0, 1) * 0.9)
    coat = coat * (1 + st * 0.2)  # the brushwork: strokes drawn along the coat
    ant = mix(P['ant'], P['anttip'], np.clip((mz - 0.7) * 2.6, 0, 1) * 0.8) * (1 + st * 0.35)  # (mask2 R holds root-to-tip on the antlers)
    col = np.zeros((RES, RES, 3), np.float32)
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR) | sel(EARIN), coat, col)
    col = np.where(sel(MANE), mix(P['mane'], P['back'], np.clip(st * 0.6 + 0.15, 0, 1)), col)
    col = np.where(sel(ANTLER), ant, col)
    col = np.where(sel(HOOF), P['hoof'] * np.ones_like(col), col)
    col = np.where(sel(NOSE), P['nose'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(SHINE), P['shine'] * np.ones_like(col), col)
    return np.clip(col * ao, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(160, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

# ---- The game's material: the atlas, matte -------------------------------------------------------------------------
nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/stag_texture.png'); it.image.name = 'stag_texture'
Lk(it.outputs['Color'], bsdf.inputs['Base Color']); Lk(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    for k in ('mask', 'mask2'): o.data.color_attributes.remove(o.data.color_attributes[k])
    for k in ('pid', 'grad'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 5. Export --------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
print('TRIANGLES', sum(tris(o) for o in parts))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/stag.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/stag.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/stag.glb')
