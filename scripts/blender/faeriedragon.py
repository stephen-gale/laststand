# Builds Moonwood's faerie dragons (models/faerie source GLB) in Blender, headless: a little winged lizard the old
# world's way (Feralas's Sprite Darters and Sprite Dragons), always on the wing. No pack has one to build on: KayKit has
# no flyer at all, and Quaternius's dragons are legless chibi flyers. So this is new geometry on a rig of its own, with
# its own clips, as the pterrordax's: the body, legs, tail and head are grown from soft blobs (metaballs) and
# voxel-remeshed into ONE smooth skin, so the brow, eye ridges, snout and crest are all of a piece; the butterfly wings
# are thick fans of their own, painted with the pattern.
#
# What makes it read as a faerie dragon at phone distance (Classic's Sprite Darter, Sprite Dragon, and the later
# Brightwing and Sprite Darter Hatchling on the same model):
#   - huge butterfly wings standing up in a V, bigger than the whole body: a tall forewing and a smaller hindwing on
#     each side, scalloped edges and pointed tips;
#   - the wings' pattern: orange-red at the root shading to pink, cut into cells by dark veins, a broad dark navy border
#     with yellow spots along it, and a yellow crescent moon on each forewing;
#   - a chameleon-like lizard: a round, wide, frog-like head with a blunt snout and a wide smiling mouth, big glossy
#     dark eyes bulging on the sides under a ridge, a yellow chin and throat;
#   - orange fin-frills swept back from the cheeks and a spiky fin crest on the head;
#   - a lean body, four little legs dangling, three-toed feet;
#   - a long tail curled into a spiral at its end, banded;
#   - turquoise-green skin with darker blue-green spots down the back, a yellow belly.
#
#   python scripts/blender/faeriedragon.py <out dir>
#
# Writes <out>/faerie.glb (Idle, Fly, Bite, Cast, Hit, Death), <out>/faerie.blend, <out>/faerie_texture.png and the
# other palettes painted on the same layout: <out>/faerie-weaver_texture.png (the spellweaver's: azure skin, violet and
# magenta wings, swapped in by the game), <out>/faerie-variant-a_texture.png (the nether faerie's icy blue) and
# <out>/faerie-variant-b_texture.png (the deviate faerie's: green skin, dark red and black wings).
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from dragonkit import (Part, loft, cone, bez, build_part, join, bake_maps, blotch, rgb, ss, sm, Poser, merge,
                       export, key_clip, TAU, X_, Y_, Z_)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians

# Regions (the 'reg' UV's u, as region / 16).
R_SKIN, R_WING, R_CLAW, R_GUM, R_EYE, R_SHINE, R_FRILL, R_TAIL = 1, 2, 3, 4, 5, 6, 7, 8

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
P = dict(
    hips=(0, 0.17, 0.34), mid=(0, 0.03, 0.37), chest=(0, -0.12, 0.42),
    neck=((0, -0.13, 0.43), (0, -0.21, 0.52)),
    head=((0, -0.21, 0.52), (0, -0.47, 0.52)),
    tail=[(0, 0.17, 0.34), (0, 0.34, 0.31), (0, 0.5, 0.26), (0, 0.63, 0.2), (0, 0.72, 0.13)],
    back_leg=[(0.075, 0.15, 0.31), (0.13, 0.07, 0.2), (0.13, 0.17, 0.08), (0.13, 0.11, 0.02)],
    front_leg=[(0.07, -0.1, 0.38), (0.11, -0.07, 0.24), (0.11, -0.14, 0.09), (0.11, -0.2, 0.03)],
    fore=((0.05, -0.06, 0.47), (0.34, 0.03, 0.97)),     # the forewing: root, tip (Steve 2026-12-15: smaller, delicate)
    hind=((0.05, 0.02, 0.44), (0.42, 0.27, 0.56)),      # the hindwing: root, tip
)
TAIL_BONES = ['tail0', 'tail1', 'tail2', 'tail3']

def make_rig():
    arm = bpy.data.armatures.new('Faerie_Rig'); rig = bpy.data.objects.new('Faerie_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', P['hips'], P['mid'], 'root'); bone('chest', P['mid'], P['chest'], 'hips')
    bone('neck', *P['neck'], 'chest'); bone('head', *P['head'], 'neck'); bone('jaw', *P['jaw'], 'head')
    T = P['tail']
    for i, n in enumerate(TAIL_BONES):
        bone(n, T[i], T[i + 1], 'hips' if i == 0 else TAIL_BONES[i - 1])
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        L = P['back_leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'foot.{s}', m(L[2]), m(L[3]), f'shin.{s}')
        F = P['front_leg']
        bone(f'upperarm.{s}', m(F[0]), m(F[1]), 'chest'); bone(f'forearm.{s}', m(F[1]), m(F[2]), f'upperarm.{s}')
        bone(f'hand.{s}', m(F[2]), m(F[3]), f'forearm.{s}')
        bone(f'fore.{s}', m(P['fore'][0]), m(P['fore'][1]), 'chest')
        bone(f'hind.{s}', m(P['hind'][0]), m(P['hind'][1]), 'chest')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the body: soft blobs, remeshed into one skin
def family(name, res=0.012):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5, sx=1, sz=1):
    n = max(n, int((V(b) - V(a)).length / (min(ra, rb) * 0.5)) + 2)   # (close enough together not to bead)
    for i in range(n):
        t = i / (n - 1); blob(mb, V(a).lerp(V(b), t), ra + (rb - ra) * t, sx, 1, sz)

HB, HT = V(P['head'][0]), V(P['head'][1])
HF = (HT - HB).normalized()                       # along the head: forward
UP = V(0, 0, 1)
HS = 1.0
def hp(f, x, u): return HB + (HF * f + V(x, 0, 0) + UP * u) * HS
JAW_OPEN = rad(10)
HINGE = hp(0.02, 0, -0.035)
JD = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF).normalized()
P['jaw'] = (tuple(HINGE), tuple(HINGE + JD * 0.2))
JUP = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ UP).normalized()
def jp(f, x, u): return HINGE + (JD * f + V(x, 0, 0) + JUP * u)

def spiral_pts():
    """The tail's end, curled down and forward into a flat spiral (in the body's middle plane), a turn and a half."""
    T = V(P['tail'][-1]); prev = V(P['tail'][-2])
    d0 = (T - prev).normalized()
    pts = []
    R0 = 0.085
    # the curl's centre: below the tail's end, so the tail runs on over the top and curls down and forward
    nrm = V(0, -d0.z, d0.y)              # d0 turned 90 degrees in the y-z plane (pointing down-forward of the line)
    if nrm.z > 0: nrm = -nrm
    C = T + nrm * R0
    a0 = math.atan2((T - C).z, (T - C).y)
    for k in range(26):
        t = k / 25
        a = a0 - t * TAU * 1.35          # clockwise seen from +X: over the top and round, down and forward
        r = R0 * (1 - 0.72 * t)
        pts.append(C + V(0, math.cos(a) * r, math.sin(a) * r))
    return pts

def body_mesh():
    mb, mbo = family('FaerieBody')
    # trunk: lean, a little deeper in the chest, tapering into the tail
    blob(mb, V(0, 0.17, 0.34), 0.065, 1.0, 1.4, 0.95)
    blob(mb, V(0, 0.07, 0.36), 0.08, 1.0, 1.3, 1.0)
    blob(mb, V(0, -0.04, 0.39), 0.09, 1.05, 1.2, 1.05)
    blob(mb, V(0, -0.11, 0.42), 0.078, 1.0, 1.0, 1.0)
    blob(mb, V(0, -0.06, 0.34), 0.06, 0.9, 1.3, 0.9)      # the belly's fullness
    for X in (1, -1):
        # shoulders, where the wings come out
        blob(mb, V(0.05 * X, -0.07, 0.46), 0.042, 1.1, 1.0, 0.9)
        # hind legs: a frog's: a fat thigh, thin shin, long foot; front legs thin with a little hand
        L = [V(p[0] * X, p[1], p[2]) for p in P['back_leg']]
        blob(mb, L[0].lerp(L[1], 0.35), 0.05, 1.0, 1.3, 1.0)
        tube(mb, L[0].lerp(L[1], 0.35), L[1], 0.04, 0.026, 4)
        tube(mb, L[1], L[2], 0.024, 0.018, 5)
        tube(mb, L[2], L[3], 0.019, 0.016, 3)
        F = [V(p[0] * X, p[1], p[2]) for p in P['front_leg']]
        blob(mb, F[0].lerp(F[1], 0.3), 0.036)
        tube(mb, F[0].lerp(F[1], 0.3), F[1], 0.03, 0.022, 4)
        tube(mb, F[1], F[2], 0.021, 0.016, 5)
        tube(mb, F[2], F[3], 0.017, 0.015, 3)
    # the tail: long and tapering, ending in a curled spiral
    T = [V(p) for p in P['tail']]
    rs = [0.055, 0.042, 0.032, 0.025, 0.02]
    for i in range(len(T) - 1):
        tube(mb, T[i], T[i + 1], rs[i], rs[i + 1], 6)
    sp = spiral_pts()
    for k, p in enumerate(sp):
        blob(mb, p, 0.02 - 0.009 * k / (len(sp) - 1))
    # the neck: short and thick, the head sits right on the shoulders
    N0, N1 = V(P['neck'][0]), V(P['neck'][1])
    tube(mb, N0, N1, 0.072, 0.07, 5)
    # head: round and wide, frog-like: a broad skull, a blunt rounded snout, full cheeks, eye ridges bulging on top
    blob(mb, hp(0.07, 0, 0.02), 0.105, 1.15, 1.05, 0.92)      # the skull
    blob(mb, hp(0.0, 0, 0.0), 0.085, 1.05, 1.0, 0.95)         # the back of the head into the neck
    blob(mb, hp(0.17, 0, -0.005), 0.085, 1.15, 1.0, 0.75)     # the muzzle, wide and flat
    blob(mb, hp(0.235, 0, -0.012), 0.06, 1.25, 0.9, 0.62)     # the blunt snout's end
    for X in (1, -1):
        blob(mb, hp(0.09, 0.075 * X, -0.015), 0.06, 1.0, 1.25, 0.85)   # full cheeks
        blob(mb, hp(0.1, 0.07 * X, 0.07), 0.048, 1.0, 1.1, 0.9)        # the eye ridges, bulging on top-sides
        blob(mb, hp(0.215, 0.032 * X, 0.025), 0.016, 1.0, 1.0, 0.8)    # nostril bumps
    # (the frills and crest are slabs joined on before the remesh)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = 'faerie_body'
    ob = bpy.data.objects.new('faerie_body', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(mbo)
    return ob

def jaw_mesh():
    jb, jbo = family('FaerieJaw', 0.009)
    # the lower jaw: wide and rounded, a frog's, its chin full (the yellow throat)
    for k in range(8):
        t = k / 7
        blob(jb, jp(0.02 + 0.2 * t, 0, -0.012 - 0.006 * t), 0.05 - 0.018 * t, 1.6 - 0.35 * t, 1.2, 0.55)
    blob(jb, jp(0.06, 0, -0.03), 0.05, 1.3, 1.2, 0.7)          # the throat pouch
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(jbo.evaluated_get(dg)); me.name = 'faerie_jaw'
    ob = bpy.data.objects.new('faerie_jaw', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(jbo)
    return ob

def fan(name, root, spikes, th0, th1, widen):
    """A thick finned frill: a fan from `root` out to the spike tips `spikes` (points), a web between neighbouring
    spikes sagging toward the root; th0 its half thickness at the root, th1 at the edge; widen = the side it lies
    flat against (its normal)."""
    bm = bmesh.new()
    n = V(widen).normalized()
    root = V(root)
    rings = []
    for i, tip in enumerate(spikes):
        tip = V(tip)
        rings.append(tip)
        if i < len(spikes) - 1:
            mid = (tip + V(spikes[i + 1])) / 2
            rings.append(root + (mid - root) * 0.62)       # the web between spikes cut in toward the root
    vs_top, vs_bot = [], []
    r0t = bm.verts.new(root + n * th0); r0b = bm.verts.new(root - n * th0)
    for p in rings:
        vs_top.append(bm.verts.new(p + n * th1)); vs_bot.append(bm.verts.new(p - n * th1))
    for i in range(len(rings) - 1):
        bm.faces.new((r0t, vs_top[i], vs_top[i + 1]))
        bm.faces.new((r0b, vs_bot[i + 1], vs_bot[i]))
        bm.faces.new((vs_top[i], vs_bot[i], vs_bot[i + 1], vs_top[i + 1]))
    bm.faces.new((r0t, r0b, vs_bot[0], vs_top[0])); bm.faces.new((r0t, vs_top[-1], vs_bot[-1], r0b))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def frills():
    obs = []
    # the cheek frills: a fan swept back and up from behind each cheek, four long spines
    for X in (1, -1):
        root = hp(0.04, 0.095 * X, 0.0)
        tips = [hp(-0.03, 0.15 * X, 0.12), hp(-0.1, 0.17 * X, 0.08), hp(-0.14, 0.17 * X, 0.02),
                hp(-0.13, 0.15 * X, -0.05)]
        obs.append(fan(f'frill{X}', root, tips, 0.012, 0.006, (1 * X, 0.15, 0)))
    # the crest: a spiky fin standing up from the brow back over the skull
    root = hp(0.06, 0, 0.075)
    tips = [hp(0.13, 0, 0.14), hp(0.06, 0, 0.19), hp(-0.03, 0, 0.17), hp(-0.09, 0, 0.11)]
    obs.append(fan('crest', root, tips, 0.014, 0.006, (1, 0, 0)))
    return obs

def remesh(o, voxel, smooth_it, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth_it
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- per-corner coordinates for the painter
def set_par(ob, fn):
    me = ob.data
    for n in ('par', 'reg'):
        if n in me.uv_layers: me.uv_layers.remove(me.uv_layers[n])
    up_ = me.uv_layers.new(name='par'); ur = me.uv_layers.new(name='reg')
    for p in me.polygons:
        reg = fn(p.center, p.normal)[0]
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            r2, a, b, c = fn(v.co, v.normal)
            if r2 != reg: a, b, c = fn(p.center, p.normal)[1:]
            up_.data[li].uv = (a, b); ur.data[li].uv = (reg / 16 + 1 / 32, c)

def rigid(ob, bone):
    ob.vertex_groups.clear()
    g = ob.vertex_groups.new(name=bone); g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')

# ---------------------------------------------------------------- the butterfly wings
def wing_outline(kind):
    """The wing's edge as a radius (as a fraction of its length) for each angle fraction w from the leading edge
    (0) round to the trailing edge (1), and the angle the fan spans."""
    if kind == 'fore':
        span = rad(78)
        def R(w):
            base = 1.0 - 0.38 * w ** 1.6                      # long at the leading edge, shorter toward the body
            base *= 1 + 0.1 * math.exp(-((w - 0.06) / 0.05) ** 2)   # a pointed tip, swept forward
            scal = 1 - 0.035 * abs(math.sin(w * math.pi * 6.5)) ** 0.6   # the scalloped edge
            return base * scal
    else:
        span = rad(80)
        def R(w):
            base = 0.62 + 0.38 * math.exp(-((w - 0.62) / 0.2) ** 2)        # a round lobe, longest toward the back
            base += 0.3 * math.exp(-((w - 0.9) / 0.05) ** 2)                # a tail-tip trailing from it
            scal = 1 - 0.06 * abs(math.sin(w * math.pi * 5)) ** 0.6
            return base * scal
    return R, span

def wing_part(kind, region=R_WING):
    """One wing (the left), a fan from its root: rings out to the scalloped edge; cupped a little. par: a = radius
    fraction (0 at the root, 1 at the edge), b = angle fraction (0 at the leading edge, 1 at the trailing edge);
    the region's extra = 0 for the forewing, 1 for the hindwing."""
    root, tip = (V(p) for p in P[kind])
    L = (tip - root).length
    lead = (tip - root).normalized()
    # the wing's plane: the leading edge and the body's backward direction, tipped up a little
    back = V(0, 1, -0.25)
    nrm = lead.cross(back).normalized()
    if nrm.x < 0: nrm = -nrm
    back = nrm.cross(lead).normalized()
    if back.y < 0: back = -back
    R, span = wing_outline(kind)
    if kind == 'hind':
        # the hindwing's leading edge is its tip direction turned forward a little, the fan sweeping back from there
        pass
    nw, nr = (18, 8) if kind == 'fore' else (14, 6)
    part = Part(f'{kind}wing', smooth=True)
    verts, faces, par = [], [], []
    idx = {}
    def vid(i, k):
        key = (0, 0) if k == 0 else (i, k)
        if key not in idx:
            w = i / nw; f = k / nr
            ang = (w - (0.0 if kind == 'fore' else 0.25)) * span
            d = lead * math.cos(ang) + back * math.sin(ang)
            r = f * R(w) * L
            cup = 0.025 * L * f ** 2 * math.sin(math.pi * w)    # cupped toward the body's front
            verts.append(root + d * r + nrm * (-cup) * 0.4 + V(0, -cup * 0.3, 0)); idx[key] = len(verts) - 1
        return idx[key]
    for i in range(nw):
        for k in range(nr):
            w0, w1 = i / nw, (i + 1) / nw; f0, f1 = k / nr, (k + 1) / nr
            if k == 0:
                faces.append((vid(i, 0), vid(i, 1), vid(i + 1, 1)))
                par.append([(0.0, (w0 + w1) / 2), (f1, w0), (f1, w1)])
            else:
                faces.append((vid(i, k), vid(i, k + 1), vid(i + 1, k + 1), vid(i + 1, k)))
                par.append([(f0, w0), (f1, w0), (f1, w1), (f0, w1)])
    bone = f'{kind}.L'
    part.add(verts, faces, par, region, [bone], 0.0 if kind == 'fore' else 1.0, fixed={bone: 1.0})
    return part

# ---------------------------------------------------------------- painting
PALETTES = {
    # The darter (Feralas's Sprite Darters): turquoise-green skin with blue-green spots down the back, a yellow belly,
    # orange frills; wings orange-red at the root shading to rose, a dark navy border with yellow spots and a crescent.
    'faerie': dict(skin=rgb(46, 178, 152), skin_l=rgb(130, 226, 176), skin_d=rgb(22, 92, 104), spot=rgb(30, 96, 140),
                   belly=rgb(246, 214, 84), frill=rgb(250, 128, 40), frill_d=rgb(176, 50, 60),
                   w_root=rgb(250, 120, 34), w_mid=rgb(236, 64, 72), w_out=rgb(232, 96, 150), w_rim=rgb(38, 30, 104),
                   w_vein=rgb(70, 26, 70), w_spot=rgb(255, 226, 70), w_hind=rgb(255, 150, 50),
                   band=rgb(250, 140, 44), band2=rgb(120, 60, 150), eye=rgb(40, 22, 70)),
    # The spellweaver (the Sprite Dragons, and the blue faeries of Moonglow and the feywings): azure skin with indigo
    # spots, a pale lilac belly, magenta frills; wings violet at the root to magenta-pink, a deep indigo border with
    # cyan spots and a pale crescent.
    'weaver': dict(skin=rgb(60, 120, 220), skin_l=rgb(140, 190, 250), skin_d=rgb(30, 48, 130), spot=rgb(40, 34, 120),
                   belly=rgb(214, 196, 250), frill=rgb(226, 70, 180), frill_d=rgb(110, 30, 120),
                   w_root=rgb(150, 70, 220), w_mid=rgb(214, 70, 200), w_out=rgb(250, 120, 210), w_rim=rgb(26, 20, 84),
                   w_vein=rgb(40, 16, 80), w_spot=rgb(110, 240, 250), w_hind=rgb(190, 110, 240),
                   band=rgb(226, 90, 200), band2=rgb(40, 40, 140), eye=rgb(30, 16, 60)),
    # Variant a (the nether faerie's ghostly blue): pale cyan skin, icy blue wings, white spots.
    'variant-a': dict(skin=rgb(110, 200, 230), skin_l=rgb(190, 240, 250), skin_d=rgb(40, 110, 160), spot=rgb(50, 120, 190),
                      belly=rgb(220, 250, 255), frill=rgb(120, 220, 250), frill_d=rgb(40, 100, 170),
                      w_root=rgb(90, 200, 250), w_mid=rgb(60, 150, 240), w_out=rgb(150, 230, 255), w_rim=rgb(20, 50, 120),
                      w_vein=rgb(20, 60, 120), w_spot=rgb(240, 255, 255), w_hind=rgb(120, 210, 250),
                      band=rgb(140, 230, 255), band2=rgb(40, 80, 160), eye=rgb(20, 40, 80)),
    # Variant b (the deviate faerie's): leaf-green skin, wings dark red to black with orange spots.
    'variant-b': dict(skin=rgb(90, 170, 60), skin_l=rgb(170, 220, 100), skin_d=rgb(40, 90, 30), spot=rgb(30, 70, 40),
                      belly=rgb(240, 220, 110), frill=rgb(200, 50, 40), frill_d=rgb(90, 20, 26),
                      w_root=rgb(200, 40, 34), w_mid=rgb(150, 24, 40), w_out=rgb(110, 20, 50), w_rim=rgb(24, 14, 20),
                      w_vein=rgb(30, 10, 16), w_spot=rgb(255, 150, 40), w_hind=rgb(220, 70, 40),
                      band=rgb(220, 70, 40), band2=rgb(40, 30, 30), eye=rgb(30, 10, 10)),
}
COMMON = dict(claw=rgb(238, 230, 200), claw_d=rgb(60, 50, 40), gum=rgb(170, 50, 80), gum_d=rgb(90, 20, 50),
              shine=rgb(255, 255, 255))

def paint(maps, PAL):
    PAL = {**COMMON, **PAL}
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    a, b, c = par[..., 0], par[..., 1], ext[..., 0]
    nz = nor[..., 2]; aov = ao[..., 0]
    rng = np.random.default_rng(5)
    def mx(x, y, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return x * (1 - k) + y * k
    col = np.zeros((H, W, 3), np.float32)
    P3 = pos[..., :3]
    # -- skin: turquoise, lit on top, a darker back (a = dorsal) with round spots, the belly and chin yellow (b)
    sk = mx(PAL['skin'], PAL['skin_d'], np.clip(-nz, 0, 1) * 0.35)
    sk = mx(sk, PAL['skin_l'], np.clip(nz - 0.1, 0, 1) * 0.5)
    sk = mx(sk, PAL['skin_d'], ss(0.4, 1.0, a) * 0.45)
    # spots down the back: a lattice of soft discs in world space
    g = P3 * np.array([26.0, 22.0, 26.0], np.float32)
    g[..., 0] += 0.5 * np.floor(g[..., 1])
    f = g - np.floor(g) - 0.5
    dsp = np.sqrt((f ** 2).sum(axis=2))
    sk = mx(sk, PAL['spot'], (1 - ss(0.22, 0.32, dsp)) * ss(0.3, 0.8, a) * 0.8)
    sk = mx(sk, PAL['belly'], ss(0.15, 0.75, b) * 0.95)
    col = np.where((reg == R_SKIN)[..., None], sk, col)
    # -- the tail: the skin with bands round it, orange and violet, along its length (a: 0 at the root .. 1 at the tip)
    bands = 0.5 + 0.5 * np.sin(a * TAU * 7.5)
    tl = mx(sk, PAL['band'], ss(0.25, 0.4, a) * ss(0.35, 0.65, bands) * 0.85)
    tl = mx(tl, PAL['band2'], ss(0.25, 0.4, a) * (1 - ss(0.1, 0.35, bands)) * 0.7)
    col = np.where((reg == R_TAIL)[..., None], tl, col)
    # -- frills and crest: orange, darker rays along each spine, the edge rosier (a: 0 root .. 1 edge)
    fr = mx(PAL['frill'], PAL['frill_d'], ss(0.55, 1.0, a) * 0.7)
    fr = mx(PAL['skin_d'], fr, ss(0.0, 0.25, a))
    ray = 0.5 + 0.5 * np.cos(b * TAU * 4)
    fr = fr * (0.8 + 0.2 * ray)[..., None]
    col = np.where((reg == R_FRILL)[..., None], fr, col)
    # -- the wings (a: radius 0 root .. 1 edge; b: angle 0 leading .. 1 trailing; c: 0 fore, 1 hind)
    hind = c > 0.5
    root_c = np.where(hind[..., None], PAL['w_hind'], PAL['w_root'])
    wc = mx(root_c, PAL['w_mid'], ss(0.15, 0.55, a))
    wc = mx(wc, PAL['w_out'], ss(0.4, 0.8, a) * 0.75)
    border = np.where(hind, 0.86, 0.8)
    # the dark border, its inner edge wavy, the leading edge dark all the way down
    wave = 0.04 * np.sin(b * TAU * 6.5)
    rim = ss(border - 0.05 + wave, border + 0.02 + wave, a)
    rim = np.maximum(rim, (1 - ss(0.01, 0.04, b)) * ss(0.12, 0.3, a))
    wc = mx(wc, PAL['w_rim'], rim)
    # veins: rays fanning out from the root, and cross-veins making cells
    rays = np.abs(np.sin(b * math.pi * np.where(hind, 5.0, 6.5)))
    cross = np.abs(np.sin((a * np.where(hind, 3.0, 4.0) + 0.3 * np.sin(b * TAU * 3)) * math.pi))
    vein = np.maximum(1 - ss(0.0, 0.06, rays), (1 - ss(0.0, 0.05, cross)) * ss(0.12, 0.25, a) * (1 - rim))
    wc = mx(wc, PAL['w_vein'], vein * 0.9 * ss(0.05, 0.15, a))
    # yellow spots in the border, one to a cell
    nb = np.where(hind, 5.0, 6.5)
    cell = (b * nb) % 1.0
    sd = np.sqrt(((cell - 0.5) * 1.3) ** 2 + ((a - (border + 0.085)) * 10.0) ** 2)
    spots = (1 - ss(0.16, 0.24, sd)) * ss(0.12, 0.2, b) * (b < 0.97)
    wc = mx(wc, PAL['w_spot'], spots)
    # a crescent moon toward the forewing's tip
    mc = np.sqrt(((a - 0.7) * 7.0) ** 2 + ((b - 0.16) * 5.0) ** 2)
    mc2 = np.sqrt(((a - 0.72) * 7.0) ** 2 + ((b - 0.21) * 5.0) ** 2)
    moon = (1 - ss(0.3, 0.38, mc)) * ss(0.24, 0.32, mc2) * (~hind)
    wc = mx(wc, PAL['w_spot'], moon)
    # the root, where it joins the shoulder: the body's colour
    wc = mx(wc, PAL['skin_d'], 1 - ss(0.02, 0.1, a))
    col = np.where((reg == R_WING)[..., None], wc, col)
    # -- claws, mouth, eyes
    col = np.where((reg == R_CLAW)[..., None], mx(PAL['claw_d'], PAL['claw'], ss(0.2, 0.9, a)), col)
    col = np.where((reg == R_GUM)[..., None], mx(PAL['gum'], PAL['gum_d'], ss(0.3, 1.0, c)), col)
    eyec = mx(PAL['eye'] * 0.6, PAL['eye'] * 1.6, ss(0.2, 0.9, a))
    col = np.where((reg == R_EYE)[..., None], eyec, col)
    col = np.where((reg == R_SHINE)[..., None], np.broadcast_to(PAL['shine'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.84 + 0.22 * np.clip(nz, -1, 1)
    light = np.where(reg == R_WING, 0.96 + 0.06 * np.abs(nz), light)
    occ = 0.45 + 0.55 * np.clip(aov, 0, 1) ** 1.1
    occ = np.where(reg == R_WING, 0.8 + 0.2 * occ, occ)   # (thin wings: no deep occlusion, they'd go muddy)
    keep = ((reg == R_EYE) | (reg == R_SHINE))[..., None]
    col = np.where(keep, col, col * (light * occ)[..., None])
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.04)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# ---------------------------------------------------------------- clips
LIFT = 0.55    # how high it hovers (its toes off the ground)

def clips(rig):
    poser = Poser(rig)
    def wings(up, sweep=0.0, hind_lag=0.0):
        """Both pairs: raised `up` degrees about the body's length (0 = as built, a tall V), swept forward/back by
        sweep, the hindwings following `hind_lag` behind."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'fore.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'hind.{s}'] = ([(Y_, -X * rad(up * 0.8 - hind_lag)), (Z_, X * rad(sweep * 0.6))], None)
        return d
    def flap(ph, base, amp):
        """One beat of the butterfly wings: up to a clap above the back, down to spread wide."""
        return wings(base + amp * math.sin(ph), 4 * math.cos(ph), 8 * math.cos(ph))
    def legs(swing, curl=0.0):
        d = {}
        for s in ('L', 'R'):
            d[f'thigh.{s}'] = ([(X_, rad(swing))], None)
            d[f'shin.{s}'] = ([(X_, rad(-swing * 0.6))], None)
            d[f'foot.{s}'] = ([(X_, rad(curl))], None)
            d[f'upperarm.{s}'] = ([(X_, rad(-swing * 0.6))], None)
            d[f'forearm.{s}'] = ([(X_, rad(swing * 0.5))], None)
            d[f'hand.{s}'] = ([(X_, rad(curl * 0.5))], None)
        return d
    def tail(pitch, yaw=0.0):
        return {n: ([(X_, rad(pitch * (0.6 + 0.25 * i))), (Z_, rad(yaw * (0.5 + 0.3 * i)))], None)
                for i, n in enumerate(TAIL_BONES)}
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    def head(pitch, yaw=0.0, jaw=0.0, tilt=0.0):
        return {'neck': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5))], None),
                'head': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5)), (Y_, rad(tilt))], None),
                'jaw': ([(X_, rad(jaw))], None)}
    # Idle: hovering, two quick beats a loop; the body bobbing, legs dangling and paddling, the tail swaying, the head
    # cocking about curiously
    def idle(t):
        ph = TAU * 2 * t
        return merge(flap(ph, -8, 30), body(-4 + 3 * math.sin(ph + 0.6), 0, 0.05 * math.sin(ph - 1.2)),
                     legs(16 + 8 * math.sin(ph - 2.0), 20), tail(-6 * math.sin(TAU * t - 1.6), 12 * math.sin(TAU * t + 0.8)),
                     head(4 + 4 * math.sin(TAU * t + 0.5), 16 * math.sin(TAU * t), 4 + 4 * math.sin(TAU * 2 * t) ** 2,
                          10 * math.sin(TAU * t + 1.0)))
    key_clip(rig, 'Idle', 32, idle, poser)
    # Fly: leaning into it, the wings beating fast, the legs tucked back, the tail streaming
    def fly(t):
        ph = TAU * 3 * t
        return merge(flap(ph, -4, 36), body(14 + 3 * math.sin(ph), 0, 0.04 * math.sin(ph - 1.2)),
                     legs(42 + 5 * math.sin(ph - 2.0), 30), tail(-10 + 4 * math.sin(TAU * t - 1.5), 6 * math.sin(TAU * t)),
                     head(-14, 0, 2))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Bite (the darter): rear back with the wings thrown high and the mouth gaping (to 42%), then dart in on a
    # downstroke, the head snapping forward and the jaw shutting on the blow at 50%; back to the hover
    def bite(t):
        wind = sm(t / 0.4) * (1 - sm((t - 0.42) / 0.1))
        strike = sm((t - 0.4) / 0.1) * (1 - sm((t - 0.62) / 0.36))
        hover = math.sin(TAU * 2 * t) * (1 - wind - strike)
        w = wings(-8 + 24 * hover * 0.6 + 28 * wind - 40 * strike, -8 * wind + 10 * strike, 6 * wind)
        return merge(w, body(-4 - 22 * wind + 28 * strike, 0.12 * wind - 0.38 * strike, 0.1 * wind - 0.08 * strike),
                     legs(16 - 14 * wind + 30 * strike, 20 + 20 * strike), tail(12 * wind - 14 * strike),
                     head(-24 * wind + 30 * strike, 0, 4 + 34 * wind * (1 - strike)))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Cast (the spellweaver): rear up, the wings opening wide and still, the head drawn back and the mouth opening on a
    # gathering spark (to 45%), then the head thrust forward, the wings snapping down and the spell spat out at 50%
    def cast(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.46) / 0.1))
        rel = sm((t - 0.44) / 0.08) * (1 - sm((t - 0.65) / 0.35))
        hover = math.sin(TAU * 2 * t) * (1 - wind - rel)
        w = wings(-8 + 18 * hover + 34 * wind - 36 * rel, -14 * wind + 6 * rel, 10 * wind)
        return merge(w, body(-4 - 26 * wind + 16 * rel, 0.1 * wind - 0.12 * rel, 0.14 * wind),
                     legs(16 - 18 * wind + 18 * rel, 20 + 10 * wind), tail(16 * wind - 8 * rel, 0),
                     head(-20 * wind + 26 * rel, 0, 6 + 26 * wind + 30 * rel * (1 - sm((t - 0.6) / 0.3))))
    key_clip(rig, 'Cast', 24, cast, poser)
    # Hit: knocked back in the air, tumbling a little, the wings flung up
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(-8 + 30 * e, -6 * e, 6 * e), body(-4 - 22 * e, 0.18 * e, 0.06 * e, 14 * e),
                     legs(16 + 16 * e, 24), tail(18 * e, 12 * e), head(-24 * e, 14 * e, 20 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the wings stop, it flutters down and falls onto its side, the wings lying open on the ground
    def death(t):
        k = sm(t / 0.55); k2 = sm((t - 0.3) / 0.55)
        fl = math.sin(TAU * 2 * t) * (1 - k)
        return merge(wings(-8 + 26 * fl - 40 * k2, 4 * k2, -10 * k2),
                     body(-4 + 4 * k2, 0.1 * k2, -(LIFT + 0.02) * k, 24 * k2),
                     legs(16 + 30 * k2, 40 * k2), tail(-10 * k2, 24 * k2), head(26 * k2, 30 * k2, 16 * k2))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)

# 1. The skin: body, legs, tail, head, frills and crest, all one surface
body = join([body_mesh()] + frills(), 'Faerie_Skin')
remesh(body, 0.0055, 3, 0.055)
jaw = jaw_mesh()
remesh(jaw, 0.005, 2, 0.1)
print('BODY tris', tris(body), 'jaw', tris(jaw))

# 2. Weights: bone heat over the skin, the jaw and the wings kept out; then the whole head (skull, crest and frills)
#    given to the head bone alone, so the frills don't bend with the neck
NODEF = [b for b in rig.data.bones if b.name in ('jaw', 'root') or b.name.startswith(('fore', 'hind'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
body.parent = None
for m in list(body.modifiers): body.modifiers.remove(m)
def head_coords(co):
    h = V(co) - HB; return h.dot(HF) / HS, h.x / HS, h.dot(UP) / HS
gh = body.vertex_groups.get('head') or body.vertex_groups.new(name='head')
for v in body.data.vertices:
    f, x, u = head_coords(v.co)
    w = min(1.0, max(0.0, (f + 0.02) / 0.06))
    if abs(x) > 0.08 and f > -0.18 and u > -0.08 and v.co.y < -0.12 and v.co.z > 0.45: w = max(w, 1.0)   # the frills
    if u > 0.07 and f > -0.12: w = max(w, 1.0)                                          # the crest
    if w <= 0: continue
    for g in body.vertex_groups:
        if g.name != 'head':
            try:
                old = g.weight(v.index)
            except RuntimeError:
                continue
            g.add([v.index], old * (1 - w), 'REPLACE')
    gh.add([v.index], w, 'REPLACE')
rigid(jaw, 'jaw')

# 3. Painting coordinates on the skin: the dorsal darkening and spots (a), the pale belly and chin (b); the tail's own
#    length coordinate for its bands; the frills and crest
TAILPATH = [V(p) for p in P['tail']] + spiral_pts()
TL = [0.0]
for p0, p1 in zip(TAILPATH, TAILPATH[1:]): TL.append(TL[-1] + (p1 - p0).length)
def tail_frac(co):
    best = min(range(len(TAILPATH)), key=lambda i: (TAILPATH[i] - co).length)
    return TL[best] / TL[-1], (TAILPATH[best] - co).length
def frill_par(co):
    f, x, u = head_coords(co)
    for X in (1, -1):
        root = hp(0.04, 0.095 * X, 0.0)
        d = (V(co) - root)
        if x * X > 0.105 and f < 0.04 and d.length < 0.22 and u > -0.09:
            ang = math.atan2(d.dot(UP), -d.dot(HF))
            return min(1.0, d.length / 0.19), (ang / math.pi + 0.5) % 1.0
    if abs(x) < 0.02 and u > 0.1:
        root = hp(0.06, 0, 0.075); d = V(co) - root
        ang = math.atan2(d.dot(UP), -d.dot(HF))
        return min(1.0, d.length / 0.13), (ang / math.pi) % 1.0
    return None
def body_par(co, n):
    co = V(co); n = V(n)
    fp = frill_par(co)
    if fp: return (R_FRILL, fp[0], fp[1], 0.0)
    if co.y > 0.2:
        tf, dist = tail_frac(co)
        if dist < 0.07: return (R_TAIL, tf, 0.0, 0.0)
    f, x, u = head_coords(co)
    dorsal = max(0.0, n.z) * (1.0 if f < 0.06 else 0.4)
    belly = 0.0
    if n.z < -0.12: belly = min(1.0, (-n.z - 0.12) * 2.2)
    if co.y > 0.1 or abs(co.x) > 0.07: belly *= 0.6 if co.y < 0.25 else 0.0
    if f > 0.12 and n.dot(UP) < -0.45 and abs(x) < 0.06 and u < -0.02:   # the roof of the mouth
        return (R_GUM, 0, 0, 0.5)
    return (R_SKIN, dorsal, belly, 0.0)
set_par(body, body_par)
def jaw_par(co, n):
    co, n = V(co), V(n)
    inner = n.dot(JUP) > 0.55 and (co - HINGE).dot(JD) > 0.03
    return (R_GUM, 0, 0, 0.3) if inner else (R_SKIN, 0.0, 1.0 if n.dot(JUP) < 0.2 else 0.6, 0.0)
set_par(jaw, jaw_par)

# 4. Bits: eyes, claws; placed on the skin by casting rays
def bvh_of(o):
    bm = bmesh.new(); bm.from_mesh(o.data); return BVHTree.FromBMesh(bm)
bvh = bvh_of(body)
def cast(o, d):
    hit, n, _, _ = bvh.ray_cast(V(o), V(d).normalized())
    return (hit, n) if hit is not None else None
bits = Part('bits', smooth=True)
def spike(region, root, tip, r, bone, bend=None, sides=7):
    b0 = len(bits.verts)
    cone(bits, root, tip, r, [bone], region=region, sides=sides, n=5, bend=bend)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
def ball(region, c, r, bone, sq=(1, 1, 1), axis=None):
    """A ball; its par a runs 0 at the back to 1 at the front along `axis` (for the eye's light)."""
    b0 = len(bits.verts)
    ax = V(axis).normalized() if axis else V(0, 0, 1)
    up = V(0, 0, 1) if abs(ax.z) < 0.9 else V(0, 1, 0)
    pts = [c - ax * r * sq[2]] + [c + ax * r * sq[2] * math.cos(math.pi * (1 - k / 6)) for k in range(1, 6)] + [c + ax * r * sq[2]]
    loft(bits, pts, [0] + [(r * sq[0] * math.sin(math.pi * k / 6), r * sq[1] * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [0],
         region, [bone], sides=12, up=tuple(up), cap0=False, cap1=False)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
# eyes: big, glossy and dark, bulging out of the sides of the head under the ridge, a big catchlight and a small one
for X in (1, -1):
    aim = (V(X * 1.0, 0, 0) - HF * 0.45 + UP * 0.25).normalized()
    h = cast(hp(0.1, 0.03 * X, 0.04) + aim * 0.5, -aim)
    if h:
        n = h[1]
        c = h[0] - n * 0.012
        ball(R_EYE, c, 0.036, 'head', (1.0, 1.0, 1.0), axis=n)
        s1 = c + (n * 0.85 + UP * 0.4 - HF * 0.25).normalized() * 0.035
        ball(R_SHINE, s1, 0.009, 'head')
        s2 = c + (n * 0.85 - UP * 0.35 + HF * 0.3).normalized() * 0.035
        ball(R_SHINE, s2, 0.0045, 'head')
# three little hooked claws on each foot and hand
for X, s in ((1, 'L'), (-1, 'R')):
    for leg, bone_, L in ((P['back_leg'], f'foot.{s}', 0.03), (P['front_leg'], f'hand.{s}', 0.025)):
        a0, a1 = V(leg[-2]), V(leg[-1])
        a0 = V(a0.x * X, a0.y, a0.z); a1 = V(a1.x * X, a1.y, a1.z)
        for k in range(3):
            root = a1 + V((k - 1) * 0.013, 0.006, 0)
            tip = root + V((k - 1) * 0.012, -L, -L * 0.4)
            spike(R_CLAW, root, tip, 0.008, bone_, bend=V(0, -0.006, -0.008), sides=5)
bo = build_part(bits, rig, segs, tmp)
print('BITS tris', tris(bo))

# 5. The wings: thick butterfly fans
wobs = []
for kind in ('fore', 'hind'):
    wp = wing_part(kind)
    for mirror in (False, True):
        wobs.append(build_part(wp, rig, segs, tmp, mirror, 0.0045))   # (thin: delicate, not slabs)
print('WINGS tris', sum(tris(o) for o in wobs))

# 6. One mesh, one atlas
for o in [body, jaw]:
    for m in list(o.modifiers): o.modifiers.remove(m)
allp = join([body, jaw, bo] + wobs, 'Faerie_Body')
for p in allp.data.polygons: p.use_smooth = True
RES = 1024
maps = bake_maps(allp, RES)
TEX = None
for key in ('faerie', 'weaver', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key])
    img = save_png(col, f'{OUT}/{key if key == "faerie" else "faerie-" + key}_texture.png')
    if key == 'faerie': TEX = img
TEX.pack()
mat = bpy.data.materials.new('faerie'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.8; bsdf.inputs['Metallic'].default_value = 0.0
allp.data.materials.clear(); allp.data.materials.append(mat)
for n in ('par', 'reg'): allp.data.uv_layers.remove(allp.data.uv_layers[n])
bpy.ops.object.select_all(action='DESELECT'); allp.select_set(True); bpy.context.view_layer.objects.active = allp
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
allp.parent = rig; allp.modifiers.new('Armature', 'ARMATURE').object = rig
print('FAERIE triangles', tris(allp), 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/faerie.blend')
export(rig, [allp], f'{OUT}/faerie.glb')
