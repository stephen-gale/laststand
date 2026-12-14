# Builds the Moonwood's owls (models/owl source GLB) in Blender, headless: the old world's great owls, always on the
# wing, hovering upright on huge raised wings. Neither pack has an owl (KayKit has no birds; Quaternius's Birb is a
# round chibi with stubby wings), so this is new geometry on the vulture's kind of bird rig (scripts/blender/vulture.py:
# hips, chest, a short neck, head and jaw, two tail bones, four-bone legs, three-bone wings) with its own clips, and the
# gryphon's way of making a smooth body (scripts/blender/gryphon.py: one skin grown from soft blobs, remeshed and
# smoothed, the feathers thick blades laid on it and weighted to the skin under them).
#
# What makes it read as the old world's owl at phone distance (the Teldrassil strigids, the Winterspring owls):
#   - a big round head sunk into the shoulders (no neck), a pale round face ringed dark;
#   - two big glowing yellow eyes close together, looking straight ahead, under shaggy white brows that sweep up and
#     out into ear tufts;
#   - a big blue-green hooked beak between the eyes, white whiskers hanging down beside it;
#   - barred plumage, dark bands across grey-violet feathers; feathered legs, dark talons held forward;
#   - long wings raised high, rows of thick barred feathers; long pale streamers hanging under the tail.
#
#   python scripts/blender/owl.py <out dir>
#
# Writes <out>/owl.glb (Idle, Fly, Rake, Hit, Death), owl.blend, owl_texture.png and the other coats painted on the
# same layout: owl-screecher_texture.png (the pale snowy screecher, swapped in by the game), owl-variant-a_texture.png
# (tawny) and owl-variant-b_texture.png (forest green).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser,
                       merge, export, resample, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(11)

# Regions (the 'reg' UV's u, as region / 16); a feather's kind in its v.
R_SKIN, R_FEATHER, R_BEAK, R_TALON, R_TOE, R_MOUTH, R_ARM = range(7)
K_PRIMARY, K_SECONDARY, K_COVERT, K_LESSER, K_PLUME, K_WHITE, K_STREAM = 0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
J = dict(
    hips=(0, 0.1, 0.75), mid=(0, 0.0, 1.0), chest=(0, -0.06, 1.3),
    neck=[(0, -0.06, 1.3), (0, -0.09, 1.44)],
    head=((0, -0.09, 1.44), (0, -0.4, 1.5)),
    jaw=((0, -0.34, 1.5), (0, -0.44, 1.44)),
    tail=[(0, 0.12, 0.72), (0, 0.22, 0.5), (0, 0.27, 0.28)],
    leg=[(0.12, 0.0, 0.75), (0.14, -0.08, 0.5), (0.14, -0.04, 0.28), (0.14, -0.1, 0.1), (0.14, -0.22, 0.03)],
    wing=[(0.22, -0.02, 1.36), (0.64, 0.06, 1.52), (1.08, 0.0, 1.6), (1.72, 0.12, 1.5)],
)
HC = V(0, -0.14, 1.67)     # the middle of the head
HR = 0.31                  # its radius (big: the round head is the owl)

def make_rig():
    arm = bpy.data.armatures.new('Owl_Rig'); rig = bpy.data.objects.new('Owl_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', J['hips'], J['mid'], 'root'); bone('chest', J['mid'], J['chest'], 'hips')
    bone('neck_0', J['neck'][0], J['neck'][1], 'chest')
    bone('head', *J['head'], 'neck_0'); bone('jaw', *J['jaw'], 'head')
    bone('tail_0', J['tail'][0], J['tail'][1], 'hips'); bone('tail_1', J['tail'][1], J['tail'][2], 'tail_0')
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        L = J['leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'tarsus.{s}', m(L[2]), m(L[3]), f'shin.{s}'); bone(f'toes.{s}', m(L[3]), m(L[4]), f'tarsus.{s}')
        W = J['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        bone(f'wing3.{s}', m(W[2]), m(W[3]), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the skin: metaballs round the bones
def family(name, res=0.03):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1):
    e = mb.elements.new(type='ELLIPSOID'); e.co = V(c); e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
    return e
def tube(mb, a, b, ra, rb, n=5, sx=1.0, sz=1.0):
    a, b = V(a), V(b)
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, sx, 1, sz)

def grow_body():
    mb, o = family('OwlBody')
    # the trunk: a deep round breast, the belly tapering to the tail's root, broad shoulders under the head
    blob(mb, (0, 0.06, 0.8), 0.26, 1.0, 1.0, 1.2)
    blob(mb, (0, -0.03, 1.06), 0.32, 1.02, 0.95, 1.05)
    blob(mb, (0, -0.02, 1.3), 0.3, 1.18, 0.92, 0.95)
    # the head: big and round, a little wider than deep, sitting straight on the shoulders; full cheeks round the face
    blob(mb, HC, HR, 1.08, 0.92, 0.95)
    blob(mb, HC + V(0, 0.05, 0.07), HR * 0.8, 1.05, 1.0, 0.9)
    for s in (1, -1):
        blob(mb, HC + V(0.13 * s, -0.04, -0.07), 0.15, 1.0, 1.0, 1.0)
    # the legs: thick feathered thighs, feathered shanks down to the feet
    for s in (1, -1):
        blob(mb, (0.14 * s, -0.04, 0.62), 0.12, 0.95, 1.0, 1.25)
        tube(mb, (0.14 * s, -0.08, 0.5), (0.14 * s, -0.04, 0.28), 0.085, 0.068, 4)
        tube(mb, (0.14 * s, -0.04, 0.28), (0.14 * s, -0.1, 0.11), 0.06, 0.05, 3)
    # the tail's root
    tube(mb, J['tail'][0], J['tail'][1], 0.12, 0.07, 4, sx=1.3, sz=0.8)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = 'Owl_Skin'
    ob = bpy.data.objects.new('Owl_Skin', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(o)
    bpy.context.view_layer.objects.active = ob
    for typ, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.02)), ('SMOOTH', dict(factor=0.5, iterations=4)),
                    ('DECIMATE', dict(ratio=0.07))):
        m = ob.modifiers.new(typ, typ)
        for k, v in kw.items(): setattr(m, k, v)
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    for p in me.polygons: p.use_smooth = True
    return ob

# ---------------------------------------------------------------- feathers
def feather(part, root, d, length, width, thick, n_up, weights, kind, curl=0.12, prof=None, sides=4):
    """A thick feather blade from root along d: broad in the plane whose normal is n_up, rounded to a blunt point,
    cambered (curling toward -n_up toward the tip by `curl`). Rigid: every vertex weighted as `weights`."""
    d = V(d).normalized(); n_up = V(n_up); n_up = (n_up - d * n_up.dot(d)).normalized()
    prof = prof or [(0.0, 0.5), (0.2, 0.9), (0.6, 1.0), (0.9, 0.62), (1.0, 0.0)]
    pts, rads = [], []
    for f, w in prof:
        pts.append(V(root) + d * (length * f) - n_up * (curl * length * f * f))
        rads.append((width * 0.5 * w, thick * (0.4 + 0.6 * w)) if w > 0 else 0)
    b = len(part.verts)
    loft(part, pts, rads, R_FEATHER, list(weights), sides=sides, up=tuple(n_up), cap1=False, extra=kind)
    for i in range(b, len(part.verts)): part.fixed[i] = dict(weights)

def wing_path(u):
    W = [V(p) for p in J['wing']]; i = min(2, int(u)); f = u - i
    p = W[i] + (W[i + 1] - W[i]) * f
    bones = ['wing1.L', 'wing2.L', 'wing3.L']
    if i == 0 and f < 0.2: w = {'chest': 0.5 - f * 2.5, 'wing1.L': 0.5 + f * 2.5}
    elif f < 0.15 and i > 0: k = 0.5 + f / 0.3; w = {bones[i - 1]: 1 - k, bones[i]: k}
    elif f > 0.85 and i < 2: k = 0.5 + (1 - f) / 0.3; w = {bones[i]: k, bones[i + 1]: 1 - k}
    else: w = {bones[i]: 1.0}
    return p, {b: x for b, x in w.items() if x > 0.01}

def wing_parts():
    """The left wing (mirrored when built): the arm's thick leading edge, two rows of coverts, broad secondaries along
    the arm, and long primaries fanned from the hand, pointed (the old world's owls end their wings in long points)."""
    arm = Part('WingArm', smooth=True, subdiv=True)
    fe = Part('WingFeathers', smooth=True)
    W = [V(p) for p in J['wing']]
    up_n = (W[3] - W[0]).normalized().cross(V(0, 1, 0)).normalized()
    if up_n.z < 0: up_n = -up_n
    path = [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2], W[2] + (W[3] - W[2]) * 0.45]
    loft(arm, path, [(0.15, 0.1), (0.11, 0.07), (0.09, 0.058), (0.075, 0.048), (0.064, 0.042), (0.032, 0.024)], R_ARM,
         ['chest', 'wing1.L', 'wing2.L', 'wing3.L'], sides=8, up=tuple(up_n))
    back = V(0, 1, 0)
    NS = 11
    for i in range(NS):
        u = 0.25 + 1.75 * i / (NS - 1)
        p, w = wing_path(u)
        out = (W[2] - W[0]).normalized()
        d = (back * 1.0 + out * (0.06 + 0.12 * i / NS) - up_n * 0.16).normalized()
        L = 0.6 + 0.2 * math.sin(math.pi * min(1, i / (NS - 1) * 1.1))
        feather(fe, p + back * 0.03 + up_n * (0.004 * i - 0.01), d, L, 0.2, 0.026, up_n, w, K_SECONDARY, curl=0.07)
    NP = 8
    hand = (W[3] - W[2]).normalized()
    for i in range(NP):
        k = i / (NP - 1)
        p, w = wing_path(2.0 + 0.78 * k)
        d = (back * (1 - k) * 1.1 + hand * (0.35 + k * 1.1) - up_n * 0.1).normalized()
        L = 0.62 + 0.38 * k - 0.12 * k * k
        prof = [(0.0, 0.5), (0.2, 0.95), (0.55, 1.0), (0.85, 0.55), (1.0, 0.0)]
        feather(fe, p + up_n * (0.012 - 0.003 * i), d, L, 0.15 if i < 5 else 0.12, 0.026, up_n, {'wing3.L': 1.0},
                K_PRIMARY, curl=0.1, prof=prof)
    for row, (NC, L, wd, lift, kind) in enumerate(((9, 0.36, 0.18, 0.024, K_COVERT), (8, 0.23, 0.16, 0.034, K_LESSER))):
        for i in range(NC):
            u = 0.3 + 2.15 * i / (NC - 1)
            p, w = wing_path(u)
            d = (back + (W[2] - W[0]).normalized() * 0.15 - up_n * 0.12).normalized()
            feather(fe, p + up_n * (lift + 0.003 * i) - back * 0.02, d, L * (1.15 if u > 2 else 1.0), wd, 0.02, up_n,
                    w, kind, curl=0.05)
    p, w = wing_path(2.02)
    feather(fe, p + up_n * 0.05, (hand + back * 0.3).normalized(), 0.24, 0.09, 0.026, up_n, w, K_COVERT, curl=0.04)
    return [(arm, True), (fe, True)]

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
skin = grow_body()

NODEF = [b for b in rig.data.bones if b.name.startswith(('wing', 'root', 'jaw', 'toes'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
skin.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not skin.vertex_groups: raise SystemExit('bone heat failed')
skin.modifiers.clear(); skin.parent = None
bpy.context.view_layer.objects.active = skin; skin.select_set(True)
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
sme = skin.data
gname = {g.index: g.name for g in skin.vertex_groups}
bm0 = bmesh.new(); bm0.from_mesh(sme); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
def face_weights(fi, hit):
    f = bm0.faces[fi]; acc = {}
    for v in f.verts:
        d = max(1e-4, (v.co - hit).length)
        for g in sme.vertices[v.index].groups: acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return {gname[g]: w / tot for g, w in best}
def cast(o, d):
    hit, n, fi, _ = bvh.ray_cast(V(o), V(d).normalized())
    return (hit, n, fi) if hit is not None else None
def surface(c, d):
    return cast(V(c) + V(d).normalized() * 2.0, -V(d))
print('SKIN tris', sum(len(p.vertices) - 2 for p in sme.polygons))

# --- the face: where it meets the front, the eyes on it close together looking straight ahead
FACE = surface(HC + V(0, 0, -0.02), V(0, -1, 0))[0]
EYES = []
for X in (1, -1):
    h = surface(HC + V(0.11 * X, 0, 0.035), V(0.14 * X, -1, 0.02))
    if not h: raise SystemExit('eye missed the head')
    EYES.append(h)
ER = 0.074   # the eyes' radius: big

plumes = Part('Plumes', smooth=True)
MPROF = [(0.0, 0.75), (0.3, 1.0), (0.65, 0.72), (1.0, 0.0)]
def lay(hit, nrm, fi, flow, ln, w, lift, kind=K_PLUME, curl=-0.05, thick=0.024):
    flow = V(flow).normalized(); flow = (flow - nrm * flow.dot(nrm)).normalized() + nrm * lift
    feather(plumes, hit - nrm * 0.025, flow, ln, w, thick, nrm, face_weights(fi, hit), kind, curl=curl, sides=5, prof=MPROF)
def clear_of_eyes(p, r=0.1): return all((p - e[0]).length > r for e in EYES)

# the crown and nape: shingled rows lying back and down over the head, so it reads shaggy, not bald
for i in range(5):
    for j in range(5):
        xx = (j - 2) * 0.085 + (0.04 if i % 2 else 0)
        h = cast(HC + V(xx, -0.08 + 0.09 * i, 1.0), V(0, 0, -1))
        if not h or not clear_of_eyes(h[0], 0.13) or h[0].y < HC.y - 0.14: continue
        lay(*h, V(xx * 0.8, 1, -0.5 - 0.15 * i), 0.18 + 0.02 * i, 0.15, 0.04 + 0.02 * i, curl=0.0)
# the breast and shoulders: rows of broad plumes down the front and sides, lying down
for i in range(5):
    z = 1.3 - 0.13 * i
    n = 9
    for k in range(n):
        a = rad(-110 + 220 * (k + 0.5 * (i % 2)) / n)
        o = V(math.sin(a), -math.cos(a), 0)
        h = surface(V(0, -0.02, z), o)
        if not h: continue
        lay(*h, V(0, 0, -1) + o * 0.1, 0.2 * R.uniform(0.9, 1.1), 0.15, 0.06, curl=-0.03)
# the facial ruff: a ring of short plumes round the face's rim, lying outward and back
for k in range(14):
    a = TAU * k / 14
    o = (V(math.cos(a) * 0.98, 0, math.sin(a) * 0.86)) * 0.2
    h = surface(HC + V(o.x, 0, o.z - 0.02), V(o.x * 2.2, -1, o.z * 2.2))
    if not h or not clear_of_eyes(h[0], 0.08): continue
    lay(*h, V(o.x, 0.6, o.z).normalized(), 0.13, 0.11, 0.2, curl=-0.04)
# the brows and ear tufts: long white blades rising from over each eye, sweeping up, out and back past the head
for e, n_, _ in EYES:
    X = 1 if e.x > 0 else -1
    for k in range(7):
        h = surface(e + V(-0.05 * X + 0.035 * X * k, 0.012 * k, 0.07 + 0.01 * k), V(0.3 * X, -0.6, 0.75))
        if not h: continue
        L = 0.24 + 0.045 * k
        lay(*h, V(0.75 * X, 0.45 + 0.12 * k, 0.6 + 0.08 * k), L, 0.09, 0.32 + 0.04 * k, kind=K_WHITE, curl=0.05,
            thick=0.028)
# the whiskers: white bristle-plumes from beside the beak, hanging down and out over the breast
for X in (1, -1):
    for k in range(6):
        h = surface(FACE + V(0.07 * X + 0.03 * X * k, 0, -0.05 - 0.025 * k), V(0.4 * X, -1, -0.2))
        if not h: continue
        lay(*h, V(0.3 * X + 0.08 * X * k, -0.3, -1), 0.3 + 0.04 * k, 0.075, 0.25, kind=K_WHITE, curl=-0.06)

# --- the beak: a big hooked bill between and below the eyes, its root sunk into the face, the culmen curving down
#     into a sharp hook; the lower bill on the jaw, tucked under it
def grow_bill(bs, k=1.3):
    BILL = [(bs + V(0, 0.07, 0.03), 0.07, 0.085), (bs + V(0, 0.0, 0.01), 0.07, 0.08), (bs + V(0, -0.07, -0.015), 0.058, 0.07),
            (bs + V(0, -0.12, -0.055), 0.044, 0.056), (bs + V(0, -0.14, -0.105), 0.03, 0.04),
            (bs + V(0, -0.13, -0.15), 0.017, 0.022), (bs + V(0, -0.115, -0.17), 0.007, 0.01)]
    BILL = [(bs + (p - bs) * k, w * k, h * k) for p, w, h in BILL]
    path, fr = resample([p for p, _, _ in BILL], 22)
    mb, o = family('Bill', 0.008)
    for p, f in zip(path, fr):
        k = f * (len(BILL) - 1); i = min(len(BILL) - 2, int(k)); u = k - i
        w = BILL[i][1] * (1 - u) + BILL[i + 1][1] * u; h = BILL[i][2] * (1 - u) + BILL[i + 1][2] * u
        blob(mb, p - V(0, 0, h * 0.12), h, w / h, 1.4, 1.0)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = 'Owl_Bill'
    ob = bpy.data.objects.new('Owl_Bill', me); bpy.context.scene.collection.objects.link(ob); bpy.data.objects.remove(o)
    for typ, kw in (('SMOOTH', dict(factor=0.5, iterations=2)), ('DECIMATE', dict(ratio=0.12))):
        m = ob.modifiers.new(typ, typ)
        for k_, v_ in kw.items(): setattr(m, k_, v_)
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    near = lambda c: fr[min(range(len(path)), key=lambda i: (path[i] - c).length)]
    pu = me.uv_layers.new(name='par'); ru = me.uv_layers.new(name='reg')
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            pu.data[li].uv = (near(v.co), 0.25 * (1 - v.normal.z) * 0.5)
            ru.data[li].uv = (R_BEAK / 16 + 1 / 32, 0.0)
    g = ob.vertex_groups.new(name='head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    me.materials.append(tmp)
    print('PART Bill', sum(len(p.vertices) - 2 for p in me.polygons))
    return ob
BS = FACE + V(0, 0.03, -0.0)
beak = Part('LowerBill', smooth=True, subdiv=True)
j0 = BS + V(0, -0.03, -0.095); jd = (V(J['jaw'][1]) - V(J['jaw'][0])).normalized()
loft(beak, [j0 + V(0, 0.04, 0.01), j0 + jd * 0.05, j0 + jd * 0.1, j0 + jd * 0.13 + V(0, 0, 0.01)],
     [(0.05, 0.026), (0.042, 0.022), (0.026, 0.014), 0], R_BEAK, ['jaw'], sides=10, up=(0, 0.2, 1), cap1=False)
loft(beak, [j0 + jd * 0.02 + V(0, 0, 0.018), j0 + jd * 0.07 + V(0, 0, 0.015), j0 + jd * 0.1 + V(0, 0, 0.012)],
     [(0.03, 0.008), (0.022, 0.007), 0], R_MOUTH, ['jaw'], sides=6, cap1=False)
for i in range(len(beak.verts)): beak.fixed[i] = {'jaw': 1.0}

# --- the feet: grey scaled toes out of the feathered shanks, three forward and one back, long dark hooked talons
toes = Part('Toes', smooth=True)
talons = Part('Talons', smooth=True)
L = [V(p) for p in J['leg']]
ank = L[3] + V(0, 0, 0.01)
for dx, tip in ((0.0, (0.0, -0.17, -0.05)), (0.06, (0.07, -0.14, -0.05)), (-0.055, (-0.065, -0.14, -0.05)),
                (0.0, (0.0, 0.11, -0.05))):
    a0 = ank + V(dx * 0.3, 0, 0); t = ank + V(*tip)
    pts = bez(a0, (a0 + t) / 2 + V(0, 0, 0.03), t, 4)
    loft(toes, pts, [(0.032, 0.03), (0.028, 0.026), (0.024, 0.021), (0.02, 0.017)], R_TOE, ['toes.L'], sides=7)
    dd = (pts[-1] - pts[-2]).normalized()
    cone(talons, t - dd * 0.01, t + dd * 0.07 + V(0, 0, -0.08), 0.022, ['toes.L'], region=R_TALON, sides=6, n=5,
         bend=dd * 0.035)
for p in (toes, talons):
    for i in range(len(p.verts)): p.fixed[i] = {'toes.L': 1.0}

# --- the tail: a short fan of broad barred feathers, and under it the long pale streamers hanging down to the feet
tail = Part('Tail', smooth=True)
t0, t1, t2 = (V(p) for p in J['tail'])
for k in range(7):
    ang = (k - 3) / 3
    d = (V(0, 0.55, -1) + V(1, 0, 0) * ang * 0.5).normalized()
    feather(tail, t0 + V(0.03 * ang, 0.08, -0.02), d, 0.42 - 0.05 * abs(ang), 0.15, 0.026, V(0, 1, 0.3),
            {'tail_0': 0.4, 'tail_1': 0.6}, K_SECONDARY, curl=-0.04)
for k in range(10):
    ang = (k - 4.5) / 4.5
    d = (V(0, 0.34 + 0.04 * abs(ang), -1) + V(1, 0, 0) * ang * 0.16).normalized()
    feather(tail, t0 + V(0.06 * ang, 0.02, -0.06 - 0.02 * abs(ang)), d, 0.92 - 0.18 * abs(ang), 0.08, 0.022,
            V(0, 1, 0.2), {'tail_1': 1.0}, K_STREAM, curl=-0.03,
            prof=[(0.0, 0.6), (0.15, 1.0), (0.7, 0.85), (0.93, 0.5), (1.0, 0.0)])

tmp = bpy.data.materials.new('tmp')
for lname, val in (('par', (0.0, 0.0)), ('reg', (R_SKIN / 16 + 1 / 32, 0.0))):
    uvl = sme.uv_layers.new(name=lname)
    for l in uvl.data: l.uv = val
sme.materials.append(tmp)
obs = [skin, grow_bill(BS)]
for part, both in [(plumes, False), (beak, False), (toes, True), (talons, True), (tail, False)] + wing_parts():
    obs.append(build_part(part, rig, segs, tmp, False))
    if both: obs.append(build_part(part, rig, segs, tmp, True))
    print('PART', part.name, sum(len(p.vertices) - 2 for p in obs[-1].data.polygons) * (2 if both else 1))
body = join(obs, 'Owl_Body')
print('BODY triangles', sum(len(p.vertices) - 2 for p in body.data.polygons))
if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/owl_stage.blend'); sys.exit(0)

# ---------------------------------------------------------------- painting
PALETTES = {
    # The owl (Teldrassil's strigids): grey-violet plumage barred near black, a pale grey face ringed dark, white brows
    # and whiskers, a blue-green beak, pale streamers.
    'owl': dict(body=rgb(100, 94, 122), body_d=rgb(22, 18, 32), body_l=rgb(196, 190, 214), belly=rgb(160, 154, 176),
                face=rgb(236, 236, 244), rim=rgb(40, 34, 52), white=rgb(244, 244, 250), white_d=rgb(150, 150, 170),
                wing=rgb(98, 90, 120), wing_d=rgb(20, 16, 30), wing_l=rgb(196, 190, 212), prim=rgb(54, 46, 68),
                stream=rgb(226, 228, 236), beak=rgb(20, 190, 210), beak_d=rgb(14, 70, 110), toe=rgb(150, 146, 140),
                talon=rgb(30, 28, 34), talon_l=rgb(160, 156, 170), mouth=rgb(120, 34, 50)),
    # The screecher (Winterspring's): snowy, a blush of rose, barred grey-green; a white face, an amber beak.
    'screecher': dict(body=rgb(236, 220, 218), body_d=rgb(112, 122, 104), body_l=rgb(255, 250, 248), belly=rgb(250, 242, 236),
                      face=rgb(250, 246, 244), rim=rgb(120, 96, 100), white=rgb(255, 255, 255), white_d=rgb(190, 180, 186),
                      wing=rgb(232, 222, 206), wing_d=rgb(122, 128, 108), wing_l=rgb(255, 252, 240), prim=rgb(170, 150, 150),
                      stream=rgb(246, 240, 226), beak=rgb(214, 126, 48), beak_d=rgb(96, 46, 20), toe=rgb(170, 160, 150),
                      talon=rgb(36, 30, 30), talon_l=rgb(170, 160, 160), mouth=rgb(120, 34, 50)),
    # Variant a, tawny (the great horned owls'): russet and gold barred brown, a buff face, a dark beak.
    'variant-a': dict(body=rgb(168, 100, 44), body_d=rgb(60, 30, 14), body_l=rgb(240, 184, 110), belly=rgb(214, 160, 96),
                      face=rgb(232, 196, 140), rim=rgb(70, 36, 16), white=rgb(250, 236, 210), white_d=rgb(170, 140, 100),
                      wing=rgb(160, 96, 42), wing_d=rgb(56, 28, 12), wing_l=rgb(236, 180, 104), prim=rgb(84, 46, 22),
                      stream=rgb(240, 210, 160), beak=rgb(70, 60, 56), beak_d=rgb(20, 16, 16), toe=rgb(170, 150, 110),
                      talon=rgb(30, 26, 24), talon_l=rgb(160, 150, 140), mouth=rgb(120, 34, 50)),
    # Variant b, forest green (the ironbeaks'): moss green barred black, a pale green face, a steel beak.
    'variant-b': dict(body=rgb(98, 130, 70), body_d=rgb(24, 36, 20), body_l=rgb(190, 214, 140), belly=rgb(160, 186, 120),
                      face=rgb(206, 222, 180), rim=rgb(30, 44, 24), white=rgb(236, 246, 220), white_d=rgb(140, 160, 120),
                      wing=rgb(90, 122, 64), wing_d=rgb(22, 34, 18), wing_l=rgb(184, 210, 130), prim=rgb(40, 56, 30),
                      stream=rgb(214, 230, 190), beak=rgb(120, 140, 160), beak_d=rgb(40, 50, 64), toe=rgb(140, 140, 120),
                      talon=rgb(26, 26, 26), talon_l=rgb(150, 150, 150), mouth=rgb(120, 34, 50)),
}
FD = (FACE - HC).normalized()

def paint(maps, PAL):
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t, kind = par[..., 0], par[..., 1], ext[..., 0]
    x, y, z = pos[..., 0], pos[..., 1], pos[..., 2]
    nz = nor[..., 2]; aov = ao[..., 0]
    rng = np.random.default_rng(5)
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    col = np.broadcast_to(PAL['body'], (H, W, 3)).copy()
    # -- the skin's plumage: scalloped rows, each lit at its tip, crossed by dark wavy bars; paler down the breast
    plume_r = z * 11 + np.abs(x) * 2; fv = plume_r - np.floor(plume_r)
    fu = (x * 9 + 0.5 * (np.floor(plume_r) % 2)) % 1.0
    scallop = 0.86 + 0.14 * ss(0.0, 0.6, fv) - 0.1 * ss(0.4, 0.5, np.abs(fu - 0.5))
    front = ss(0.0, -0.6, nor[..., 1])           # (facing forward)
    sk = mx(PAL['body'], PAL['belly'], front * 0.6)
    sk = mx(sk, PAL['body_l'], ss(0.5, 1.0, 1 - fv) * 0.3) * scallop[..., None]
    bar = 0.5 + 0.5 * np.sin(z * 44 + np.abs(x) * 30 + np.sin(x * 37) * 0.8)
    sk = mx(sk, PAL['body_d'], ss(0.8, 0.97, bar) * (0.6 - 0.25 * front))
    sk = mx(sk, PAL['body_d'], ss(0.3, 0.9, nz) * 0.2 * (z < HC.z - 0.1))
    # -- the face: a pale round disc ringed dark, darker round each eye, streaked out from the middle
    rel = np.stack([x - FACE.x, y - FACE.y, z - FACE.z], -1)
    fdx = np.sqrt(rel[..., 0] ** 2 + (rel[..., 2] * 1.12) ** 2)
    ahead = ss(0.16, 0.06, y - FACE.y)          # (on the front of the head)
    disc = (1 - ss(0.2, 0.25, fdx)) * ahead
    rim = (ss(0.2, 0.235, fdx) * (1 - ss(0.26, 0.31, fdx))) * ahead
    streak = 0.5 + 0.5 * np.sin(np.arctan2(rel[..., 2], rel[..., 0]) * 22)
    fc = mx(PAL['face'], PAL['white_d'], streak * 0.25 * ss(0.03, 0.15, fdx))
    sk = mx(sk, fc, disc)
    sk = mx(sk, PAL['rim'], rim * 0.85)
    for e in [h[0] for h in EYES]:
        dd = np.linalg.norm(np.stack([x - e.x, y - e.y, z - e.z], -1), axis=2)
        sk = mx(sk, PAL['rim'], (1 - ss(ER * 1.0, ER * 1.22, dd)) * 0.85)
    col = np.where((reg == R_SKIN)[..., None], sk, col)
    # -- feathers: dark at the root, the colour down the vane barred across, a lit edge; primaries darker; the white
    #    brows and whiskers grey only at the root; the streamers pale and barely barred
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2
    edge_d = np.abs(round_ - 0.5) * 2
    top = round_ < 0.5
    wb = mx(PAL['wing_d'], PAL['wing'], ss(0.0, 0.35, s))
    wb = mx(wb, PAL['wing_l'], ss(0.45, 1.0, s) * np.where(kind > 0.3, 0.4, 0.22))
    fbar = 0.5 + 0.5 * np.sin(s * TAU * 6.5)
    wb = mx(wb, PAL['wing_d'], ss(0.66, 0.92, fbar) * 0.8)
    wb = mx(wb, PAL['wing_l'], ss(0.72, 1.0, 1 - edge_d) * 0.5)
    shaft = (1 - ss(0.0, 0.1, 1 - edge_d)) * ss(0.05, 0.2, s) * (1 - ss(0.85, 1.0, s))
    wb = mx(wb, PAL['wing_l'], shaft * 0.5)
    wb = mx(wb, PAL['prim'], ((kind < 0.1) * ss(0.55, 0.95, s) * 0.6).astype(np.float32))
    wb = mx(wb, PAL['wing_d'], (~top) * 0.25)
    pl = mx(PAL['body_d'], PAL['body'], ss(0.0, 0.45, s))
    pl = mx(pl, PAL['body_l'], ss(0.55, 1.0, s) * 0.3)
    pl = mx(pl, PAL['body_d'], ss(0.75, 0.95, 0.5 + 0.5 * np.sin(s * TAU * 3.2)) * 0.6)
    wh = mx(PAL['white_d'], PAL['white'], 0.4 + 0.6 * ss(0.0, 0.35, s))
    wh = mx(wh, PAL['white_d'], (~top) * 0.2)
    st = mx(PAL['white_d'], PAL['stream'], 0.45 + 0.55 * ss(0.0, 0.3, s))
    st = mx(st, PAL['white_d'], ss(0.85, 1.0, 0.5 + 0.5 * np.sin(s * TAU * 9)) * 0.35)
    pl = mx(pl, fc, disc)
    pl = mx(pl, PAL['rim'], rim * 0.85)
    fe = np.where((kind > 0.9)[..., None], st, np.where((kind > 0.72)[..., None], wh, np.where((kind > 0.6)[..., None], pl, wb)))
    col = np.where((reg == R_FEATHER)[..., None], fe, col)
    col = np.where((reg == R_ARM)[..., None], mx(PAL['wing'], PAL['wing_l'], ss(-0.2, 0.9, nz) * 0.35), col)
    # -- beak, toes, talons
    bk = mx(PAL['beak'], PAL['beak_d'], ss(0.6, 1.0, s) * 0.6 + ss(0.8, 1.0, round_) * 0.3)
    bk = mx(bk, PAL['beak'] * 1.25, (1 - ss(0.0, 0.3, round_)) * (1 - ss(0.35, 0.8, s)) * 0.55)
    col = np.where((reg == R_BEAK)[..., None], bk, col)
    band = (s * 14) % 1.0
    col = np.where((reg == R_TOE)[..., None], mx(PAL['toe'], PAL['toe'] * 0.55, ss(0.7, 0.95, band) * 0.6), col)
    col = np.where((reg == R_TALON)[..., None], mx(PAL['talon'], PAL['talon_l'], ss(0.3, 1.0, s) * 0.5), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.84 + 0.22 * np.clip(nz, -1, 1)
    occ = 0.5 + 0.5 * np.clip(aov, 0, 1) ** 1.1
    occ = np.where((reg == R_FEATHER) & (kind > 0.6), 0.66 + 0.34 * np.clip(aov, 0, 1), occ)
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.04)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS) \
        .quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

RES = 1024
maps = bake_maps(body, RES)
TEX = None
for key in PALETTES:
    img = save_png(paint(maps, PALETTES[key]), f'{OUT}/{key if key == "owl" else "owl-" + key}_texture.png')
    if key == 'owl': TEX = img
TEX.pack()
mat = bpy.data.materials.new('owl'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])

# --- the eyes: big, round, glowing yellow, set into the face looking straight ahead, a black pupil in each
obs = []
for h in EYES:
    n_ = (h[1] * 0.5 + V(0, -1, 0) * 0.5).normalized()
    c = h[0] - n_ * 0.02
    for r, sq, kind in ((ER, (1.0, 1.0, 0.62), 'eye'), (ER * 0.42, (1.0, 1.0, 0.5), 'pupil')):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=r)
        e = bpy.context.active_object
        e.scale = sq
        e.rotation_euler = n_.to_track_quat('Z', 'Y').to_euler()
        e.location = c + n_ * (ER * 0.5 if kind == 'pupil' else 0.0)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        e['kind'] = kind
        g = e.vertex_groups.new(name='head'); g.add(list(range(len(e.data.vertices))), 1.0, 'REPLACE')
        for p in e.data.polygons: p.use_smooth = True
        obs.append(e)
gm = glow_material('owl', (1.0, 0.82, 0.18), 0.6)
pm = bpy.data.materials.new('owl_pupil'); pm.use_nodes = True
pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.015, 0.01, 1)
for e in obs:
    e.data.materials.clear(); e.data.materials.append(gm if e['kind'] == 'eye' else pm)
eye = join(obs, 'Owl_Eyes')
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print('OWL triangles', tris, 'bones', len(rig.data.bones))

# ---------------------------------------------------------------- clips
LIFT = 0.4   # how high it hovers (its talons off the ground)

def key_clip(name, frames, fn, poser):
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for f in range(frames + 1):
        pose = fn(f / frames)
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            rots, off = pose.get(pb.name, ([], None))
            pb.rotation_quaternion = poser.q(pb.name, rots) if rots else (1, 0, 0, 0)
            pb.location = poser.loc(pb.name, off) if off is not None else V(0, 0, 0)
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if pb.name == 'root': pb.keyframe_insert('location', frame=f)
    return act

def clips():
    poser = Poser(rig)
    def wings(up, mid=0.0, tip=0.0, sweep=0.0, tsweep=0.0):
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            d[f'wing3.{s}'] = ([(Y_, -X * rad(tip)), (Z_, X * rad(tsweep))], None)
        return d
    def flap(ph, base, amp, fold=1.0):
        a = math.sin(ph)
        up_k = max(0.0, math.cos(ph))
        # (the hands curl forward and down at the bottom of each beat: the old world's owls cup the air)
        return wings(base + amp * a, amp * 0.35 * math.sin(ph - 0.7), amp * 0.45 * math.sin(ph - 1.3) - 10 * up_k * fold,
                     -10 + -6 * up_k * fold, -16 + 26 * up_k * fold)
    def legs(swing, curl=0.0, fwd=0.0):
        d = {}
        for s in ('L', 'R'):
            d[f'thigh.{s}'] = ([(X_, rad(swing - fwd))], None)
            d[f'shin.{s}'] = ([(X_, rad(-swing * 0.4 + fwd * 0.3))], None)
            d[f'tarsus.{s}'] = ([(X_, rad(swing * 0.5 - fwd * 0.6))], None)
            d[f'toes.{s}'] = ([(X_, rad(curl))], None)
        return d
    def head(pitch, yaw=0.0, roll=0.0):
        return {'neck_0': ([(X_, rad(pitch) * 0.4), (Z_, rad(yaw) * 0.5)], None),
                'head': ([(X_, rad(pitch) * 0.6), (Z_, rad(yaw) * 0.5), (Y_, rad(roll))], None)}
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    def tail(p): return {'tail_0': ([(X_, rad(p))], None), 'tail_1': ([(X_, rad(p * 0.6))], None)}
    # Idle: hovering upright, two slow beats a loop, rising on each downstroke; the head turning to stare about and
    # cocking aside (the owl's look); the streamers swaying
    def idle(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 22, 36), body(-4 + 3 * math.sin(ph + 0.6), 0, 0.07 * math.sin(ph - 1.2)),
                     legs(8 * math.sin(ph - 2.0) - 4, 14), head(2 * math.sin(ph), 26 * math.sin(TAU * t), 10 * math.sin(TAU * t + 1)),
                     {'jaw': ([(X_, rad(2))], None)}, tail(6 * math.sin(ph - 1.5)))
    key_clip('Idle', 48, idle, poser)
    # Fly: leaning into it, two deep beats a loop, the talons trailing, the streamers streaming back
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 12, 44), body(22 + 3 * math.sin(ph), 0, 0.06 * math.sin(ph - 1.2)),
                     legs(24 + 5 * math.sin(ph - 2.0), 28), head(-18), {'jaw': ([(X_, rad(2))], None)}, tail(28))
    key_clip('Fly', 24, fly, poser)
    # Rake: rear back with the wings thrown high and the talons drawn up (to 45%), screeching; then the swoop, a
    # downstroke driving it forward, the talons raking out ahead, the blow landing at 55%; back to the hover
    def rake(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.45) / 0.12))
        strike = sm((t - 0.44) / 0.12) * (1 - sm((t - 0.7) / 0.3))
        hover = math.sin(TAU * t) * (1 - wind - strike) * 0.5
        w = wings(22 + 50 * wind - 50 * strike + 20 * hover, 18 * wind - 22 * strike, 14 * wind - 30 * strike,
                  -10 - 8 * wind, -16 + 30 * wind)
        return merge(w, body(-4 - 26 * wind + 26 * strike, 0.16 * wind - 0.45 * strike, 0.25 * wind - 0.12 * strike),
                     legs(-4 - 30 * wind - 60 * strike, 30 * wind - 25 * strike, 30 * wind + 20 * strike),
                     head(-16 * wind + 26 * strike), {'jaw': ([(X_, rad(2 + 34 * wind + 10 * strike))], None)},
                     tail(16 * wind - 10 * strike))
    key_clip('Rake', 24, rake, poser)
    # Hit: knocked back in the air, the wings flung up, the head thrown back
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(22 + 28 * e, 10 * e, 18 * e, -10, -16), body(-4 - 20 * e, 0.2 * e, 0.08 * e, 8 * e),
                     legs(-4 + 18 * e, 16), head(-24 * e, 14 * e, 8 * e), {'jaw': ([(X_, rad(2 + 26 * e))], None)},
                     tail(14 * e))
    key_clip('Hit', 12, hit, poser)
    # Death: the beat fails, it drops out of the air and pitches onto its breast, the wings falling open across the
    # ground, the head lolling aside
    def death(t):
        k = sm(t / 0.55); k2 = sm((t - 0.3) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(22 + 24 * fl - 40 * k2, -12 * k2, -12 * k2 + 10 * fl, -10 + 14 * k2, -16 + 16 * k2),
                     body(-4 + 76 * k2, 0.1 * k2, -(LIFT + 0.55) * k - 0.1 * k2, 10 * k2),
                     legs(-4 + 40 * k2, 40 * k2), head(20 * k2, 40 * k2, 30 * k2),
                     {'jaw': ([(X_, rad(2 + 24 * k2))], None)}, tail(-10 * k2))
    key_clip('Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

clips()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/owl.blend')
export(rig, [body, eye], f'{OUT}/owl.glb')
