# Builds the wild gryphon (models/gryphon source GLB) in Blender, headless: the old world's gryphon, eagle in front and
# lion behind, on four legs with a pair of great feathered wings. No pack has the body plan (KayKit has no beasts;
# Quaternius has no winged quadruped, and its Birb is a chibi), so it is new geometry on a rig of its own (the dragon
# kit's four legs, neck, jaw and tail, with the vulture's three-bone feathered wings), with its own clips.
#
# What makes it read as a gryphon at phone distance, from the old world's (Wildhammer, Aerie and Razorbeak) gryphons:
#   - a big white eagle's head, all shaggy layered feathers swept back, flaring at the cheeks and running down the neck
#     into a pointed white ruff over a brown breast;
#   - a heavy golden hooked beak, a scowling white brow over a fierce gold eye;
#   - brown wings held high in a V, rows of thick layered feathers, tawny coverts, dark primaries;
#   - an eagle's forelegs: brown feathered thighs over bright yellow scaly shanks and long dark talons;
#   - a lion's hindquarters, golden tawny, and a long lion's tail ending in a dark tuft.
# The body is one smooth skin grown from soft blobs (metaballs, remeshed and smoothed), so the head, neck, breast and
# haunches run into one another; the feathers are thick blades weighted to the skin under them.
#
#   python scripts/blender/gryphon.py <out dir>
#
# Writes <out>/gryphon.glb (Idle, Run, Strike, Hit, Death), gryphon.blend, gryphon_texture.png and the other coats
# painted on the same layout: gryphon-variant-a_texture.png (snowy) and gryphon-variant-b_texture.png (ebon).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, glow_material, Poser,
                       merge, export, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
STAGE = os.environ.get('STAGE', 'all')
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(7)

# Regions (the 'reg' UV's u, as region / 16); a feather's kind in its v.
R_SKIN, R_FEATHER, R_BEAK, R_TALON, R_SCALE, R_TUFT, R_MOUTH, R_ARM = range(8)
K_PRIMARY, K_SECONDARY, K_COVERT, K_LESSER, K_MANE = 0.1, 0.3, 0.5, 0.7, 0.9

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
J = dict(
    hips=(0, 0.5, 1.0), mid=(0, 0.0, 1.12), chest=(0, -0.45, 1.28),
    neck=[(0, -0.45, 1.28), (0, -0.6, 1.55), (0, -0.72, 1.78), (0, -0.8, 1.92)],
    head=((0, -0.8, 1.92), (0, -1.2, 1.9)),
    jaw=((0, -0.97, 1.83), (0, -1.2, 1.79)),
    tail=[(0, 0.6, 1.02), (0, 0.88, 0.9), (0, 1.14, 0.7), (0, 1.38, 0.54), (0, 1.62, 0.47), (0, 1.84, 0.5)],
    back_leg=[(0.26, 0.55, 0.95), (0.3, 0.3, 0.55), (0.31, 0.6, 0.24), (0.31, 0.52, 0.06), (0.31, 0.36, 0.05)],
    front_leg=[(0.25, -0.52, 1.02), (0.3, -0.4, 0.62), (0.31, -0.58, 0.18), (0.31, -0.66, 0.06), (0.31, -0.84, 0.04)],
    wing=[(0.2, -0.4, 1.58), (0.62, -0.28, 1.74), (1.1, -0.18, 1.86), (1.78, 0.0, 1.9)],
)
HC = V(-0.0, -0.86, 1.95)     # the middle of the head
CC = V(0, -0.5, 1.22)         # where the white ruff ends on the breast

def make_rig():
    arm = bpy.data.armatures.new('Gryphon_Rig'); rig = bpy.data.objects.new('Gryphon_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', J['hips'], J['mid'], 'root'); bone('chest', J['mid'], J['chest'], 'hips')
    prev = 'chest'
    for i in range(len(J['neck']) - 1):
        bone(f'neck_{i}', J['neck'][i], J['neck'][i + 1], prev); prev = f'neck_{i}'
    bone('head', *J['head'], prev); bone('jaw', *J['jaw'], 'head')
    prev = 'hips'
    for i in range(len(J['tail']) - 1):
        bone(f'tail_{i}', J['tail'][i], J['tail'][i + 1], prev); prev = f'tail_{i}'
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        L = J['back_leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'foot.{s}', m(L[2]), m(L[3]), f'shin.{s}'); bone(f'toe.{s}', m(L[3]), m(L[4]), f'foot.{s}')
        F = J['front_leg']
        bone(f'upperarm.{s}', m(F[0]), m(F[1]), 'chest'); bone(f'forearm.{s}', m(F[1]), m(F[2]), f'upperarm.{s}')
        bone(f'hand.{s}', m(F[2]), m(F[3]), f'forearm.{s}'); bone(f'fingers.{s}', m(F[3]), m(F[4]), f'hand.{s}')
        W = J['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        bone(f'wing3.{s}', m(W[2]), m(W[3]), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the skin: metaballs round the bones
def family(name, res=0.035):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None):
    e = mb.elements.new(type='ELLIPSOID'); e.co = V(c); e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
    if rot is not None: e.rotation = rot
    return e
def tube(mb, a, b, ra, rb, n=5, sx=1.0, sz=1.0):
    a, b = V(a), V(b)
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, sx, 1, sz)
def along(d): return V(0, 1, 0).rotation_difference(V(d).normalized())

def grow_body():
    mb, o = family('GryphonBody')
    # the trunk: a deep eagle's breast in front, a leaner lion's loin, the rump a little lower than the shoulders
    blob(mb, (0, 0.52, 1.0), 0.33, 1.05, 1.2, 0.95)
    blob(mb, (0, 0.05, 1.08), 0.34, 1.0, 1.3, 0.92)
    blob(mb, (0, -0.4, 1.17), 0.42, 1.0, 1.0, 1.12)
    blob(mb, (0, -0.52, 1.0), 0.3, 1.05, 0.9, 1.0)   # (the breast's keel, low between the forelegs)
    # the neck: thick with feathers, rising and arching into the head
    tube(mb, (0, -0.5, 1.4), (0, -0.74, 1.85), 0.3, 0.22, 6)
    # the head: a broad eagle's skull, flat on top, full cheeks, a heavy brow ridge low over each eye
    blob(mb, HC, 0.2, 1.0, 1.25, 0.9)
    blob(mb, HC + V(0, 0.08, 0.06), 0.18, 1.05, 1.0, 0.9)
    for s in (1, -1):
        blob(mb, HC + V(0.1 * s, -0.05, -0.06), 0.12, 1.0, 1.25, 0.95)     # cheeks
    blob(mb, HC + V(0, -0.12, 0.03), 0.1, 1.2, 1.3, 0.85)                 # the forehead down to the beak's root
    # the forelegs' feathered thighs (an eagle's "trousers") down from the shoulders
    for s in (1, -1):
        blob(mb, (0.22 * s, -0.48, 1.0), 0.24, 0.9, 1.0, 1.15)
        tube(mb, (0.27 * s, -0.46, 0.88), (0.3 * s, -0.45, 0.48), 0.17, 0.12, 5)
        # the haunches and the lion's hind legs: thigh, a long shin back to the hock, a round paw
        blob(mb, (0.21 * s, 0.55, 0.86), 0.28, 0.85, 1.15, 1.2)
        tube(mb, (0.27 * s, 0.42, 0.72), (0.3 * s, 0.32, 0.52), 0.17, 0.12, 4)
        tube(mb, (0.3 * s, 0.34, 0.5), (0.31 * s, 0.6, 0.24), 0.095, 0.075, 5)
        tube(mb, (0.31 * s, 0.6, 0.24), (0.31 * s, 0.53, 0.1), 0.075, 0.07, 3)
        blob(mb, (0.31 * s, 0.47, 0.065), 0.1, 1.05, 1.45, 0.62)
    # the tail: a lion's, thinning to the tuft
    T = [V(p) for p in J['tail']]
    for i in range(len(T) - 1):
        tube(mb, T[i], T[i + 1], 0.1 - 0.012 * i, 0.088 - 0.012 * i, 3)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = 'Gryphon_Skin'
    ob = bpy.data.objects.new('Gryphon_Skin', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(o)
    bpy.context.view_layer.objects.active = ob
    for typ, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.022)), ('SMOOTH', dict(factor=0.5, iterations=4)),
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
    """A point on the left wing's arm (u from 0 at the shoulder to 3 at the tip) and the bone weights there."""
    W = [V(p) for p in J['wing']]; i = min(2, int(u)); f = u - i
    p = W[i] + (W[i + 1] - W[i]) * f
    bones = ['wing1.L', 'wing2.L', 'wing3.L']
    if i == 0 and f < 0.2: w = {'chest': 0.5 - f * 2.5, 'wing1.L': 0.5 + f * 2.5}
    elif f < 0.15 and i > 0: k = 0.5 + f / 0.3; w = {bones[i - 1]: 1 - k, bones[i]: k}
    elif f > 0.85 and i < 2: k = 0.5 + (1 - f) / 0.3; w = {bones[i]: k, bones[i + 1]: 1 - k}
    else: w = {bones[i]: 1.0}
    return p, {b: x for b, x in w.items() if x > 0.01}

def wing_parts():
    """The left wing (mirrored when built): the arm's thick leading edge, two rows of coverts, the secondaries along
    the arm, the primaries fanned from the hand (an eagle's: long, broad, the outer ones fingered)."""
    arm = Part('WingArm', smooth=True, subdiv=True)
    fe = Part('WingFeathers', smooth=True)
    W = [V(p) for p in J['wing']]
    up_n = (W[3] - W[0]).normalized().cross(V(0, 1, 0)).normalized()
    if up_n.z < 0: up_n = -up_n
    path = [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2], W[2] + (W[3] - W[2]) * 0.45]
    loft(arm, path, [(0.16, 0.11), (0.12, 0.075), (0.1, 0.062), (0.08, 0.05), (0.068, 0.045), (0.035, 0.025)], R_ARM,
         ['chest', 'wing1.L', 'wing2.L', 'wing3.L'], sides=8, up=tuple(up_n))
    back = V(0, 1, 0)
    NS = 10
    for i in range(NS):
        u = 0.3 + 1.7 * i / (NS - 1)
        p, w = wing_path(u)
        out = (W[2] - W[0]).normalized()
        d = (back * 1.0 + out * (0.06 + 0.12 * i / NS) - up_n * 0.15).normalized()
        L = 0.66 + 0.18 * math.sin(math.pi * min(1, i / (NS - 1) * 1.1))
        feather(fe, p + back * 0.03 + up_n * (0.004 * i - 0.01), d, L, 0.21, 0.026, up_n, w, K_SECONDARY, curl=0.07)
    NP = 7
    hand = (W[3] - W[2]).normalized()
    for i in range(NP):
        k = i / (NP - 1)
        p, w = wing_path(2.0 + 0.8 * k)
        d = (back * (1 - k) * 1.1 + hand * (0.35 + k * 1.1) - up_n * 0.1).normalized()
        L = 0.68 + 0.36 * k - 0.14 * k * k
        wd = 0.17 if i < 4 else 0.12
        prof = None if i < 4 else [(0.0, 0.5), (0.25, 1.0), (0.7, 0.9), (0.93, 0.5), (1.0, 0.0)]
        feather(fe, p + up_n * (0.012 - 0.003 * i), d, L, wd, 0.026, up_n, {'wing3.L': 1.0}, K_PRIMARY, curl=0.1, prof=prof)
    for row, (NC, L, wd, lift, kind) in enumerate(((9, 0.38, 0.19, 0.024, K_COVERT), (8, 0.24, 0.17, 0.034, K_LESSER))):
        for i in range(NC):
            u = 0.3 + 2.15 * i / (NC - 1)
            p, w = wing_path(u)
            d = (back + (W[2] - W[0]).normalized() * 0.15 - up_n * 0.12).normalized()
            feather(fe, p + up_n * (lift + 0.003 * i) - back * 0.02, d, L * (1.15 if u > 2 else 1.0), wd, 0.02, up_n,
                    w, kind, curl=0.05)
    p, w = wing_path(2.02)
    feather(fe, p + up_n * 0.05, (hand + back * 0.3).normalized(), 0.26, 0.09, 0.026, up_n, w, K_COVERT, curl=0.04)
    return [(arm, True, 0), (fe, True, 0)]

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
skin = grow_body()

# Skin weights by bone heat (only the bones the skin follows: not the wings', the jaw's or the root's).
NODEF = [b for b in rig.data.bones if b.name.startswith(('wing', 'root', 'jaw'))]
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
    """Where a ray from far outside along -d toward c meets the skin."""
    return cast(V(c) + V(d).normalized() * 2.0, -V(d))
print('SKIN tris', sum(len(p.vertices) - 2 for p in sme.polygons))

# --- the eyes' places: on each side of the head, under the brow, looking forward
EYES = []
for X in (1, -1):
    h = surface(HC + V(0.075 * X, -0.1, 0.035), V(0.85 * X, -0.45, 0.12))
    if not h: raise SystemExit('eye missed the head')
    EYES.append(h)

# --- the mane: the white head feathers. Broad blades lying back over the crown (a shingled grid), back over the cheeks
#     behind the eye, and in rings down the neck to a pointed white ruff over the brown breast; they lie close and lift
#     only at their tips, so the head reads as one shaggy mass, coloured with the skin under it
mane = Part('Mane', smooth=True)
A = CC - HC; AL = A.length; AD = A.normalized()
SIDE = V(1, 0, 0); BACK = SIDE.cross(AD).normalized()   # (up and back from the neck: the crown and nape)
if BACK.z < 0: BACK = -BACK
MPROF = [(0.0, 0.75), (0.3, 1.0), (0.65, 0.72), (1.0, 0.0)]   # (to a point: a shaggy, ragged edge)
def lay(hit, nrm, fi, flow, ln, w, lift, curl=-0.05):
    flow = V(flow).normalized(); flow = (flow - nrm * flow.dot(nrm)).normalized() + nrm * lift
    feather(mane, hit - nrm * 0.025, flow, ln, w, 0.024, nrm, face_weights(fi, hit), K_MANE, curl=curl, sides=5, prof=MPROF)
def clear_of_eyes(p, r=0.085): return all((p - e[0]).length > r for e in EYES)
# the crown: from over the brows back to the nape, five rows across
for i in range(4):
    for j in range(4 - (i == 0)):
        xx = (j - (1.5 if i else 1.0)) * 0.07 + (0.035 if i % 2 else 0)
        h = cast(HC + V(xx, -0.12 + 0.085 * i, 1.0), V(0, 0, -1))
        if not h or not clear_of_eyes(h[0], 0.06): continue
        lay(*h, V(xx * 1.8, 1, -0.25 - 0.1 * i), 0.22 + 0.03 * i, 0.15, 0.02 + 0.02 * i, curl=0.0)
# the cheeks: behind and below the eye, swept back and flaring a little
for X in (1, -1):
    for i in range(3):
        for j in range(3):
            o = HC + V(0, -0.06 + 0.075 * i + 0.03 * (j % 2), -0.1 + 0.07 * j)
            h = cast(o + V(X, 0, 0), V(-X, 0, 0))
            if not h or not clear_of_eyes(h[0]): continue
            lay(*h, V(0.25 * X, 1, -0.35), 0.2 + 0.03 * i, 0.14, 0.12 + 0.06 * i, curl=-0.06)
# the neck: rings round it down to the breast (the lowest only in front)
ROWS = [(0.18, 11, 0.26, 0.15, 180), (0.34, 11, 0.29, 0.16, 180), (0.5, 11, 0.31, 0.17, 180),
        (0.66, 10, 0.32, 0.17, 135), (0.82, 9, 0.32, 0.16, 100), (0.95, 7, 0.28, 0.14, 70)]
for ri, (t, n, L, w, span) in enumerate(ROWS):
    c = HC + A * t
    for k in range(n):
        # angle from the nape (0), round each side to the throat (180); the lower rows only the front (the breast)
        a = -span + 2 * span * (k + 0.5 * (ri % 2)) / n if span < 180 else -180 + 360 * (k + 0.5 * (ri % 2)) / n
        th = rad(a + (180 if span < 180 else 0))
        o = (BACK * math.cos(th) + SIDE * math.sin(th)).normalized()
        h = surface(c, o)
        if not h or not clear_of_eyes(h[0]): continue
        sidek = abs(math.sin(th)) * (1 - ss(0.3, 0.7, t))
        lay(*h, AD + o * 0.06 * R.uniform(-1, 1), L * R.uniform(0.9, 1.1), w * R.uniform(0.9, 1.1), 0.08 + 0.12 * sidek,
            curl=-0.04 - 0.04 * sidek)

# --- the brows: a heavy white ridge jutting over each eye, low over the beak and rising back over the eye (the scowl);
#     sunk into the skin and painted with it
brows = Part('Brows', smooth=True, subdiv=True)
for e, n_, _ in EYES:
    X = 1 if e.x > 0 else -1
    pts = [e + V(-0.045 * X, -0.075, 0.03), e + V(-0.005 * X, -0.035, 0.05), e + V(0.012 * X, 0.01, 0.058),
           e + V(0.005 * X, 0.06, 0.055), e + V(-0.03 * X, 0.11, 0.04)]
    loft(brows, pts, [(0.02, 0.018), (0.042, 0.028), (0.05, 0.032), (0.04, 0.026), (0.018, 0.015)], R_SKIN, ['head'],
         sides=8, up=(0, 0, 1))
for i in range(len(brows.verts)): brows.fixed[i] = {'head': 1.0}

# --- the beak: a deep golden hooked upper bill, broad at its root (sunk into the face), the culmen curving down into
#     a sharp hook; the gape's yellow lip running back under each eye; the lower bill on the jaw, tucked under the hook
beak = Part('Beak', smooth=True, subdiv=True)
bs = HC + V(0, -0.1, -0.02)
# the upper bill as soft blobs strung along the culmen (so it is one smooth solid, the hook as sharp as the blobs allow):
# (point, half width, half height) from the root to the hook's tip
BILL = [(bs + V(0, 0.06, 0.0), 0.095, 0.1), (bs, 0.1, 0.105), (bs + V(0, -0.1, -0.005), 0.084, 0.098),
        (bs + V(0, -0.19, -0.035), 0.062, 0.084), (bs + V(0, -0.255, -0.085), 0.044, 0.064),
        (bs + V(0, -0.285, -0.15), 0.03, 0.044), (bs + V(0, -0.275, -0.205), 0.018, 0.026),
        (bs + V(0, -0.255, -0.232), 0.008, 0.012)]
def grow_bill():
    from dragonkit import resample
    path, fr = resample([p for p, _, _ in BILL], 26)
    mb, o = family('Bill', 0.01)
    for p, f in zip(path, fr):
        k = f * (len(BILL) - 1); i = min(len(BILL) - 2, int(k)); u = k - i
        w = BILL[i][1] * (1 - u) + BILL[i + 1][1] * u; h = BILL[i][2] * (1 - u) + BILL[i + 1][2] * u
        # each blob's long axis along the bill, flattened side to side, its lower edge dropped (the cutting edge)
        e = blob(mb, p - V(0, 0, h * 0.12), h, w / h, 1.4, 1.0)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.name = 'Gryphon_Bill'
    ob = bpy.data.objects.new('Gryphon_Bill', me); bpy.context.scene.collection.objects.link(ob); bpy.data.objects.remove(o)
    for typ, kw in (('SMOOTH', dict(factor=0.5, iterations=2)), ('DECIMATE', dict(ratio=0.1))):
        m = ob.modifiers.new(typ, typ)
        for k_, v_ in kw.items(): setattr(m, k_, v_)
        with bpy.context.temp_override(object=ob, active_object=ob):
            bpy.ops.object.modifier_apply(modifier=m.name)
    # par: s along the bill (by the nearest point of the path), t 0 on top to 0.25 underneath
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
for e, n_, _ in EYES:
    X = 1 if e.x > 0 else -1
    g0 = e + V(0.0, 0.035, -0.065) - n_ * 0.012
    g1 = bs + V(0.085 * X, -0.03, -0.06)
    loft(beak, [g0, (g0 + g1) / 2 + V(0.012 * X, 0, 0), g1], [(0.016, 0.016), (0.024, 0.022), (0.03, 0.03)], R_BEAK,
         ['head'], sides=8, up=(0, 0, 1))
nb = len(beak.verts)
for i in range(nb): beak.fixed[i] = {'head': 1.0}
j0, j1 = V(J['jaw'][0]), V(J['jaw'][1]); jd = (j1 - j0).normalized()
loft(beak, [j0 + V(0, 0.04, 0.012), j0 + jd * 0.08 + V(0, 0, 0.006), j0 + jd * 0.16 + V(0, 0, 0.004),
            j0 + jd * 0.22 + V(0, 0, 0.008), j0 + jd * 0.25 + V(0, 0, 0.016)],
     [(0.082, 0.04), (0.072, 0.034), (0.052, 0.026), (0.03, 0.016), 0], R_BEAK, ['jaw'], sides=10, up=(0, 0.2, 1),
     cap1=False)
loft(beak, [j0 + jd * 0.03 + V(0, 0, 0.026), j0 + jd * 0.11 + V(0, 0, 0.022), j0 + jd * 0.18 + V(0, 0, 0.018)],
     [(0.045, 0.012), (0.034, 0.01), 0], R_MOUTH, ['jaw'], sides=6, cap1=False)   # (the tongue, seen when it screams)
for i in range(nb, len(beak.verts)): beak.fixed[i] = {'jaw': 1.0}

# --- the forelegs below the feathers: an eagle's yellow scaled shanks, three long toes forward and one back, each with
#     a long dark hooked talon
legs = Part('Shanks', smooth=True)
talons = Part('Talons', smooth=True)
F = [V(p) for p in J['front_leg']]
loft(legs, [F[1] + (F[2] - F[1]) * 0.1, (F[1] + F[2]) / 2, F[2] + V(0, 0, 0.02), F[3] + V(0, 0, 0.02)],
     [(0.09, 0.09), (0.078, 0.08), (0.084, 0.08), (0.07, 0.056)], R_SCALE, ['upperarm.L', 'forearm.L', 'hand.L'],
     sides=10)
ank = F[3] + V(0, 0, 0.01)
for dx, tip in ((0.0, (0.0, -0.24, -0.03)), (0.075, (0.085, -0.2, -0.035)), (-0.07, (-0.08, -0.2, -0.035)),
                (0.0, (0.0, 0.14, -0.03))):
    a0 = ank + V(dx * 0.3, 0, 0); t = ank + V(*tip)
    pts = bez(a0, (a0 + t) / 2 + V(0, 0, 0.04), t, 4)
    loft(legs, pts, [(0.05, 0.046), (0.043, 0.04), (0.037, 0.033), (0.031, 0.027)], R_SCALE, ['fingers.L', 'hand.L'],
         sides=8)
    dd = (pts[-1] - pts[-2]).normalized()
    cone(talons, t - dd * 0.015, t + dd * 0.12 + V(0, 0, -0.12), 0.032, ['fingers.L'], region=R_TALON, sides=7, n=6,
         bend=dd * 0.055)
for i in range(len(talons.verts)): talons.fixed[i] = {'fingers.L': 1.0}
# the hind paws' claws: short and dark, at the front of each round paw
for k in range(4):
    x = 0.31 + (k - 1.5) * 0.045
    cone(talons, V(x, 0.36, 0.06), V(x, 0.3, 0.015), 0.018, ['toe.L'], region=R_TALON, sides=5, n=4)
for i in range(len(talons.verts)):
    if talons.fixed[i] is None: talons.fixed[i] = {'toe.L': 1.0}

# --- the tail's tuft: a dark brush of locks round the tail's end
tuft = Part('Tuft', smooth=True)
T = [V(p) for p in J['tail']]; td = (T[-1] - T[-2]).normalized()
ta = td.cross(V(0, 0, 1)).normalized(); tb = ta.cross(td).normalized()
for k in range(9):
    th = TAU * k / 9
    o = (ta * math.cos(th) + tb * math.sin(th))
    root = T[-2] + td * 0.08 + o * 0.03
    cone(tuft, root, root + td * 0.34 + o * 0.045, 0.06, ['tail_4', 'tail_3'], region=R_TUFT, sides=6, n=5,
         bend=-o * 0.02)
cone(tuft, T[-2] + td * 0.05, T[-1] + td * 0.28, 0.07, ['tail_4'], region=R_TUFT, sides=7, n=5)
for i in range(len(tuft.verts)): tuft.fixed[i] = {'tail_4': 1.0}

# Every part into objects, the skin given the UV layers the parts carry, and all joined.
tmp = bpy.data.materials.new('tmp')
for lname, val in (('par', (0.0, 0.0)), ('reg', (R_SKIN / 16 + 1 / 32, 0.0))):
    uvl = sme.uv_layers.new(name=lname)
    for l in uvl.data: l.uv = val
sme.materials.append(tmp)
obs = [skin, grow_bill()]
for part, both in [(mane, False), (brows, False), (beak, False), (legs, True), (talons, True), (tuft, False)] + \
                  [(p, b) for p, b, _ in wing_parts()]:
    obs.append(build_part(part, rig, segs, tmp, False))
    if both: obs.append(build_part(part, rig, segs, tmp, True))
    print('PART', part.name, sum(len(p.vertices) - 2 for p in obs[-1].data.polygons) * (2 if both else 1))
body = join(obs, 'Gryphon_Body')
tris = sum(len(p.vertices) - 2 for p in body.data.polygons)
print('BODY triangles', tris)
if STAGE == 'body':
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/gryphon_stage.blend'); sys.exit(0)

# ---------------------------------------------------------------- painting
PALETTES = {
    # The wild gryphon (the Hinterlands' and Aerie Peak's): a white head and ruff, a brown breast and wings, tawny
    # coverts, golden lion's hindquarters, yellow shanks, a gold beak.
    'gryphon': dict(head=rgb(246, 242, 232), head_d=rgb(150, 146, 150), brown=rgb(122, 70, 34), brown_d=rgb(58, 30, 16),
                    brown_l=rgb(206, 150, 88), tawny=rgb(214, 148, 52), tawny_d=rgb(140, 82, 26), tawny_l=rgb(246, 200, 110),
                    wing=rgb(126, 72, 34), wing_d=rgb(50, 26, 14), wing_l=rgb(222, 170, 110), prim=rgb(70, 40, 22),
                    scale=rgb(246, 196, 50), scale_d=rgb(176, 112, 20), beak=rgb(250, 196, 48), beak_d=rgb(186, 110, 18),
                    talon=rgb(58, 56, 60), talon_l=rgb(190, 190, 196), tuft=rgb(70, 40, 22), mouth=rgb(140, 40, 48)),
    # Variant a, snowy (the northern peaks'): white all over, grey-barred wings, a pale cream lion and a silver beak.
    'variant-a': dict(head=rgb(250, 250, 252), head_d=rgb(150, 160, 176), brown=rgb(214, 218, 226), brown_d=rgb(120, 128, 146),
                      brown_l=rgb(250, 252, 255), tawny=rgb(232, 224, 206), tawny_d=rgb(160, 150, 134), tawny_l=rgb(252, 248, 236),
                      wing=rgb(206, 212, 224), wing_d=rgb(100, 108, 128), wing_l=rgb(250, 252, 255), prim=rgb(150, 158, 178),
                      scale=rgb(170, 176, 190), scale_d=rgb(100, 106, 122), beak=rgb(150, 190, 214), beak_d=rgb(60, 90, 120),
                      talon=rgb(40, 44, 56), talon_l=rgb(170, 176, 190), tuft=rgb(150, 158, 178), mouth=rgb(140, 40, 48)),
    # Variant b, ebon (the dark gryphons): blue-black feathers, a slate head, a dark red lion and a red beak.
    'variant-b': dict(head=rgb(84, 96, 122), head_d=rgb(24, 28, 40), brown=rgb(34, 40, 58), brown_d=rgb(12, 14, 22),
                      brown_l=rgb(80, 98, 130), tawny=rgb(130, 46, 36), tawny_d=rgb(70, 20, 18), tawny_l=rgb(186, 86, 62),
                      wing=rgb(36, 44, 66), wing_d=rgb(12, 14, 24), wing_l=rgb(90, 112, 150), prim=rgb(20, 24, 36),
                      scale=rgb(160, 50, 40), scale_d=rgb(80, 20, 18), beak=rgb(210, 70, 50), beak_d=rgb(110, 28, 20),
                      talon=rgb(24, 24, 30), talon_l=rgb(150, 150, 160), tuft=rgb(20, 24, 36), mouth=rgb(120, 30, 40)),
}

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
    col = np.broadcast_to(PAL['brown'], (H, W, 3)).copy()
    # where a point sits on the head-to-breast axis (0 at the head's middle, 1 at the ruff's end), and how far round
    rel = np.stack([x - HC.x, y - HC.y, z - HC.z], -1)
    ta = (rel @ np.array(AD, dtype=np.float32)) / AL
    # -- the skin: white over the head and neck, the ruff's lower edge in points over the breast; the brown breast and
    #    shoulders shingled; the lion's tawny from the loins back (a ragged edge), paler underneath, darker on the back;
    #    the feathered thighs of the forelegs brown
    ang = np.arctan2(x, (y - CC.y) * -1.0 + 1e-4)
    jag = 0.07 * np.abs(np.sin(ang * 7)) + 0.03 * np.sin(x * 40)
    white = 1 - ss(0.95, 1.06, ta + jag)
    white = white * (1 - ss(0.0, 0.08, y - (-0.25)))          # (never past the shoulders)
    plume_r = (y * 9 - z * 6); fv = plume_r - np.floor(plume_r)
    fu = (x * 10 + 0.5 * (np.floor(plume_r) % 2)) % 1.0
    scallop = 0.85 + 0.15 * ss(0.0, 0.6, fv) - 0.12 * ss(0.4, 0.5, np.abs(fu - 0.5))
    brown = mx(PAL['brown'], PAL['brown_l'], ss(0.4, 1.0, 1 - fv) * 0.35) * scallop[..., None]
    brown = mx(brown, PAL['brown_d'], ss(0.3, 0.9, nz) * 0.25)
    lion = (ss(-0.05, 0.25, y + 0.05 * np.sin(z * 30) + 0.04 * np.sin(x * 25)))
    lion = np.maximum(lion, ss(0.7, 0.5, z) * ss(0.0, 0.2, y + 0.1))        # (the hind legs all tawny)
    tw = mx(PAL['tawny'], PAL['tawny_l'], ss(0.0, -0.8, nz) * 0.6)
    tw = mx(tw, PAL['tawny_d'], ss(0.4, 0.95, nz) * 0.45)
    tw = mx(tw, PAL['tawny_l'], ss(0.16, 0.04, z) * 0.4)                    # (pale paws)
    skin = mx(brown, tw, lion)
    hd = mx(PAL['head_d'], PAL['head'], 0.35 + 0.65 * ss(-0.6, 0.5, nz))
    skin = mx(skin, hd, white)
    for e in [h[0] for h in EYES]:   # a dark socket round each eye and a line drawn back from it, so the scowl reads from above
        dd = np.linalg.norm(np.stack([x - e.x, y - e.y, z - e.z], -1), axis=2)
        skin = mx(skin, PAL['head_d'] * 0.45, (1 - ss(0.04, 0.075, dd)) * 0.9)
        back = np.linalg.norm(np.stack([(x - e.x) * 1.0, (y - e.y - 0.07) * 0.45, (z - e.z - 0.008) * 2.2], -1), axis=2)
        skin = mx(skin, PAL['head_d'] * 0.55, (1 - ss(0.025, 0.045, back)) * 0.7)
    col = np.where((reg == R_SKIN)[..., None], skin, col)
    # -- feathers: the mane's white blades (grey at the root, a darker edge so each blade reads); the wings' rows: dark
    #    at the root, the colour down the vane, a pale shaft and lit edge; coverts tawny-lit, primaries dark
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2
    edge_d = np.abs(round_ - 0.5) * 2
    top = round_ < 0.5
    mane = mx(PAL['head_d'], PAL['head'], 0.45 + 0.55 * ss(0.0, 0.5, s))
    mane = mx(mane, PAL['head'] * 1.05, ss(0.7, 1.0, s) * 0.5)          # (the tips lit)
    mane = mx(mane, PAL['head_d'], (~top) * 0.18)
    wb = mx(PAL['wing_d'], PAL['wing'], ss(0.0, 0.4, s))
    wb = mx(wb, PAL['wing_l'], ss(0.45, 1.0, s) * np.where(kind > 0.4, 0.55, 0.25))
    barb = 0.5 + 0.5 * np.sin((s * 24 - (1 - edge_d) * 5) * TAU * 0.5)
    wb = wb * (0.88 + 0.12 * barb)[..., None]
    wb = mx(wb, PAL['wing_l'], ss(0.72, 1.0, 1 - edge_d) * 0.55)
    shaft = (1 - ss(0.0, 0.1, 1 - edge_d)) * ss(0.05, 0.2, s) * (1 - ss(0.85, 1.0, s))
    wb = mx(wb, PAL['wing_l'], shaft * 0.6)
    wb = mx(wb, PAL['prim'], ((kind < 0.2) * ss(0.35, 0.9, s) * 0.75).astype(np.float32))
    wb = mx(wb, PAL['wing_d'], (~top) * 0.3)
    fe = np.where((kind > 0.8)[..., None], mane, wb)
    col = np.where((reg == R_FEATHER)[..., None], fe, col)
    # -- the wing's arm (skin region, out past the body): brown like the shoulders
    arm = (reg == R_ARM)
    col = np.where(arm[..., None], mx(PAL['wing'], PAL['wing_l'], ss(-0.2, 0.9, nz) * 0.4), col)
    # -- shanks: banded scales; beak: gold, darker at the hook and down the cutting edge; talons dark, pale tips
    band = (s * 18) % 1.0
    sc = mx(PAL['scale'], PAL['scale_d'], ss(0.7, 0.95, band) * 0.6 + ss(0.5, 1.0, round_) * 0.25)
    col = np.where((reg == R_SCALE)[..., None], sc, col)
    bk = mx(PAL['beak'], PAL['beak_d'], ss(0.55, 1.0, s) * 0.8 + ss(0.75, 1.0, round_) * 0.4)
    bk = mx(bk, PAL['beak'] * 1.1, (1 - ss(0.0, 0.3, round_)) * (1 - ss(0.4, 0.8, s)) * 0.5)
    col = np.where((reg == R_BEAK)[..., None], bk, col)
    tl = mx(PAL['talon'], PAL['talon_l'], ss(0.3, 1.0, s) * 0.55)
    col = np.where((reg == R_TALON)[..., None], tl, col)
    col = np.where((reg == R_TUFT)[..., None], mx(PAL['tuft'], PAL['tawny_d'], ss(0.6, 0.0, s) * 0.5), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.82 + 0.24 * np.clip(nz, -1, 1)
    occ = 0.5 + 0.5 * np.clip(aov, 0, 1) ** 1.1
    occ = np.where((reg == R_FEATHER) & (kind > 0.8), 0.68 + 0.32 * np.clip(aov, 0, 1), occ)   # (the mane: soft)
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
    img = save_png(paint(maps, PALETTES[key]), f'{OUT}/{key if key == "gryphon" else "gryphon-" + key}_texture.png')
    if key == 'gryphon': TEX = img
TEX.pack()
mat = bpy.data.materials.new('gryphon'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
body.data.materials.clear(); body.data.materials.append(mat)
for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])

# --- the eyes: fierce gold, set under the brow on each side of the head, a black pupil looking forward
obs = []
for h in EYES:
    c = h[0] - h[1] * 0.012
    n_ = h[1]
    for r, sq, mat_ in ((0.042, (0.9, 1.15, 0.85), 'eye'), (0.02, (0.6, 1.0, 1.0), 'pupil')):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=r)
        e = bpy.context.active_object
        e.location = c + (n_ * 0.03 + V(0, -0.012, 0)) * (mat_ == 'pupil')
        e.rotation_euler = n_.to_track_quat('X', 'Z').to_euler(); e.scale = sq
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        e['kind'] = mat_
        g = e.vertex_groups.new(name='head'); g.add(list(range(len(e.data.vertices))), 1.0, 'REPLACE')
        for p in e.data.polygons: p.use_smooth = True
        obs.append(e)
gm = glow_material('gryphon', (0.95, 0.66, 0.1), 0.2)
pm = bpy.data.materials.new('gryphon_pupil'); pm.use_nodes = True
pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.02, 0.015, 0.01, 1)
for e in obs:
    e.data.materials.clear(); e.data.materials.append(gm if e['kind'] == 'eye' else pm)
eye = join(obs, 'Gryphon_Eyes')
for ob in (body, eye):
    ob.parent = rig; ob.modifiers.new('Armature', 'ARMATURE').object = rig
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
print('GRYPHON triangles', tris, 'bones', len(rig.data.bones))

# ---------------------------------------------------------------- clips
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
            if pb.name in ('root', 'hips'): pb.keyframe_insert('location', frame=f)
    return act

TWIST = 55  # (and turned on the arm so the feathers hang outward: their face toward the front, as in the old world)
WUP = 48   # the wings at rest in the clips: raised in a V (the old world's gryphons stand with their wings up)
def clips():
    poser = Poser(rig)
    nT = len(J['tail']) - 1
    def wings(up, mid=0.0, tip=0.0, sweep=0.0, tsweep=0.0, twist=0.0):
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(X_, rad(-twist)), (Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            d[f'wing3.{s}'] = ([(Y_, -X * rad(tip)), (Z_, X * rad(tsweep))], None)
        return d
    def stand(k=1.0):  # the wings' resting V: raised, the hand bent back down a little, swept back
        return wings(WUP * k, 8 * k, -14 * k, -14 * k, 18 * k, TWIST * k)
    def tail(amp, ph, lift=0.0):
        return {f'tail_{i}': ([(Z_, rad(amp) * (0.4 + 0.15 * i) * math.sin(ph - i * 0.7)), (X_, rad(lift))], None)
                for i in range(nT)}
    def neck(pitch, yaw=0.0):
        return {f'neck_{i}': ([(X_, rad(pitch) / 3), (Z_, rad(yaw) / 3)], None) for i in range(3)}
    # Idle: breathing, the raised wings easing open and shut, the tail swishing, the head turning to look about
    def idle(t):
        ph = TAU * t
        return merge(stand(), wings(5 * math.sin(ph), 3 * math.sin(ph - 0.6), 4 * math.sin(ph - 1.0)), tail(10, ph, 0),
                     neck(3 * math.sin(ph), 14 * math.sin(ph)), {'head': ([(X_, rad(-3 * math.sin(ph + 1))), (Y_, rad(6 * math.sin(ph)))], None)},
                     {'chest': ([(X_, rad(-1.5 * math.sin(ph)))], None), 'hips': ([], (0, 0, 0.012 * math.sin(2 * ph)))},
                     {'jaw': ([(X_, rad(3 + 3 * math.sin(ph)))], None)})
    key_clip('Idle', 48, idle, poser)
    # Run: a bounding lope, the forelegs reaching together and the hind legs driving, the wings beating once a stride
    def run(t):
        ph = TAU * t; d = {}
        for s, X, ofs in (('L', 1, 0.0), ('R', -1, 0.35)):
            pb, pf = ph + ofs, ph + ofs + math.pi
            d[f'thigh.{s}'] = ([(X_, rad(-30) * math.sin(pb))], None)
            d[f'shin.{s}'] = ([(X_, rad(28) * max(0, math.sin(pb + 1.2)))], None)
            d[f'foot.{s}'] = ([(X_, rad(-22) * max(0, math.sin(pb + 1.6)))], None)
            d[f'upperarm.{s}'] = ([(X_, rad(-34) * math.sin(pf))], None)
            d[f'forearm.{s}'] = ([(X_, rad(-42) * max(0, math.sin(pf + 1.3)))], None)
            d[f'hand.{s}'] = ([(X_, rad(28) * max(0, math.sin(pf + 1.8)))], None)
        bob = 0.05 * math.cos(ph)
        a = math.sin(ph)
        return merge(d, wings(30 + 30 * a, 12 * math.sin(ph - 0.7), 16 * math.sin(ph - 1.3) - 8, -10, 14),
                     tail(10, ph, -6), neck(-8 + 5 * math.cos(ph)),
                     {'hips': ([(X_, rad(4) * math.cos(ph))], (0, 0, bob))}, {'jaw': ([(X_, rad(6))], None)})
    key_clip('Run', 16, run, poser)
    # Strike: rear up on the haunches with the wings thrown high and the talons drawn up (to 45%), then lunge: the
    # beak driving down and the talons raking out ahead, landing at 55%; back to standing
    def strike(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.45) / 0.12))
        hit = sm((t - 0.44) / 0.12) * (1 - sm((t - 0.68) / 0.32))
        d = {}
        for s in ('L', 'R'):
            d[f'upperarm.{s}'] = ([(X_, rad(-50 * wind - 40 * hit))], None)
            d[f'forearm.{s}'] = ([(X_, rad(-70 * wind + 30 * hit))], None)
            d[f'hand.{s}'] = ([(X_, rad(30 * wind - 20 * hit))], None)
            d[f'fingers.{s}'] = ([(X_, rad(-30 * wind + 30 * hit))], None)
            d[f'thigh.{s}'] = ([(X_, rad(26 * wind - 10 * hit))], None)   # (the hind feet kept on the ground)
            d[f'shin.{s}'] = ([(X_, rad(10 * wind))], None)
            d[f'foot.{s}'] = ([(X_, rad(-8 * wind))], None)
        return merge(stand(1 - 0.3 * hit), d, wings(34 * wind - 40 * hit, 10 * wind - 16 * hit, 12 * wind - 20 * hit, -8 * wind, 14 * wind),
                     {'hips': ([(X_, rad(-30 * wind + 14 * hit))], (0, 0.12 * wind - 0.3 * hit, -0.04 * wind))},
                     neck(-26 * wind + 34 * hit), {'head': ([(X_, rad(-16 * wind + 22 * hit))], None),
                     'jaw': ([(X_, rad(4 + 32 * (wind + 0.6 * hit)))], None)}, tail(14, TAU * t, 10 * wind))
    key_clip('Strike', 24, strike, poser)
    # Hit: a flinch, the head thrown back and aside, the wings flaring
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(stand(), wings(16 * e, 6 * e, 12 * e), neck(-20 * e, 16 * e), {'head': ([(X_, rad(-14 * e))], None)},
                     {'chest': ([(X_, rad(-6 * e)), (Y_, rad(5 * e))], None), 'hips': ([], (0, 0.12 * e, 0))},
                     {'jaw': ([(X_, rad(4 + 26 * e))], None)}, tail(16 * e, 1.0))
    key_clip('Hit', 12, hit, poser)
    # Death: the legs give way, it slumps onto its breast and rolls onto one side, the neck flopping to the ground,
    # the wings falling open across the ground
    def death(t):
        k = sm(t / 0.6); k2 = sm((t - 0.25) / 0.6)
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'thigh.{s}'] = ([(Y_, -X * rad(50) * k), (X_, rad(-25) * k)], None); d[f'shin.{s}'] = ([(X_, rad(40) * k)], None)
            d[f'upperarm.{s}'] = ([(Y_, -X * rad(45) * k), (X_, rad(-30) * k)], None); d[f'forearm.{s}'] = ([(X_, rad(-50) * k)], None)
        return merge(stand(1 - k2), d, wings(-18 * k2, -6 * k2, -8 * k2, -6 * k2, 0),
                     {'hips': ([(Y_, rad(16) * k)], (0, 0, -0.52 * k))},
                     neck(40 * k2, 40 * k2), {'head': ([(X_, rad(12 * k2)), (Y_, rad(28) * k2)], None)},
                     tail(25 * k2, 1.5, 6 * k2), {'jaw': ([(X_, rad(4 + 24 * k2))], None)})
    key_clip('Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

clips()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/gryphon.blend')
export(rig, [body, eye], f'{OUT}/gryphon.glb')
