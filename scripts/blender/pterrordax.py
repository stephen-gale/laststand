# Builds the jungle's pterrordaxes (models/pterrordax source GLB) in Blender, headless: a pterrordax the old world's
# way (Un'Goro's), always on the wing. No pack has one to build on: KayKit has no flyer, and the Quaternius Animated
# Dinosaurs (the jungle's) have no pterosaur. So this is new geometry on a rig of its own, with its own clips, as the
# bat's: the body, neck and head are grown from soft blobs (metaballs) and voxel-remeshed into ONE smooth skin, so the
# beak, crest and brow are all of a piece and coloured with the body, nothing stuck on. The wings are the dragon kit's
# membranes (scripts/blender/dragonkit.py) on one long wing finger, the old pterosaur's way.
#
# What makes it read as a pterrordax at phone distance (Un'Goro's Pterrordax and Frenzied Pterrordax):
#   - huge leathery wings, thick arm along the leading edge running out to one long finger, the membrane stretched
#     from the finger's tip back to the hip, its trailing edge curving in; a big hooked claw at each wrist and two
#     small ones beside it;
#   - a long, narrow, toothy beak gaping open, a red mouth, rows of pale pointed teeth above and below;
#   - a tall blade of a crest swept up and back from the skull, as long as the beak, its edge darker;
#   - small eyes under a heavy scowling brow, on a short skull;
#   - a long S-curved neck, a small keeled body, thin legs dangling with hooked claws, a long thin tail ending in a
#     diamond vane;
#   - green skin over a paler yellow-green belly, darker stripes down the back, tan-orange wings.
#
#   python scripts/blender/pterrordax.py <out dir>
#
# Writes <out>/pterrordax.glb (Idle, Fly, Bite, Hit, Death), <out>/pterrordax.blend, <out>/pterrordax_texture.png and
# the other palettes painted on the same layout: <out>/pterrordax-ragewing_texture.png (ochre with rust-red wings, the
# frenzied ones, swapped in by the game), <out>/pterrordax-variant-a_texture.png (blue with red wings) and
# <out>/pterrordax-variant-b_texture.png (crimson with dark wings).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from dragonkit import (Part, loft, cone, bez, wing, build_part, join, bake_maps, blotch, rgb, ss, sm, Poser, merge,
                       export, key_clip, TAU, X_, Y_, Z_, R_MEMBRANE, R_SPAR, R_HORN)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(11)

# Regions (the 'reg' UV's u, as region / 16); R_MEMBRANE, R_SPAR and R_HORN (the wrist claws) come from the kit.
R_SKIN, R_CLAW, R_TOOTH, R_GUM, R_EYE, R_SHINE, R_PUPIL = 11, 12, 13, 14, 15, 10, 9

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
P = dict(
    hips=(0, 0.16, 0.42), mid=(0, 0.02, 0.5), chest=(0, -0.13, 0.56),
    neck=((0, -0.15, 0.58), (0, -0.25, 0.80)),
    head=((0, -0.25, 0.80), (0, -0.58, 0.79)),
    tail=[(0, 0.2, 0.42), (0, 0.4, 0.4), (0, 0.62, 0.37), (0, 0.86, 0.34)],
    leg=[(0.065, 0.17, 0.4), (0.1, 0.24, 0.27), (0.1, 0.33, 0.15), (0.1, 0.38, 0.08)],
    wing=[(0.08, -0.12, 0.6), (0.34, -0.04, 0.68), (0.62, -0.17, 0.8)],
    fingers=[(1.62, 0.24, 1.02)],
    wing_attach=(0.11, 0.33, 0.17),
)
TAIL_BONES = ['tail0', 'tail1', 'tail2']

def make_rig():
    arm = bpy.data.armatures.new('Pterrordax_Rig'); rig = bpy.data.objects.new('Pterrordax_Rig', arm)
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
        L = P['leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'foot.{s}', m(L[2]), m(L[3]), f'shin.{s}')
        W = P['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        for i, tip in enumerate(P['fingers']):
            bone(f'finger{i}.{s}', m(W[2]), m(tip), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the body: soft blobs, remeshed into one skin
def family(name, res=0.014):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5, sx=1, sz=1):
    for i in range(n):
        t = i / (n - 1); blob(mb, V(a).lerp(V(b), t), ra + (rb - ra) * t, sx, 1, sz)
def along(d): return V((0, 1, 0)).rotation_difference(d)

HB, HT = V(P['head'][0]), V(P['head'][1])
HF = (HT - HB).normalized()                       # along the head: forward, a touch down
UP = HF.cross(V(1, 0, 0)).normalized()
if UP.z < 0: UP = -UP
HS = 1.25     # the head drawn bigger than life, so the beak, teeth and crest read from the game's camera
def hp(f, x, u): return HB + (HF * f + V(x, 0, 0) + UP * u) * HS
JAW_OPEN = rad(24)
HINGE = hp(-0.005, 0, -0.03)
JD = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF).normalized()
P['jaw'] = (tuple(HINGE), tuple(HINGE + JD * 0.4 * HS))
BEAK_L = 0.42      # the upper beak's length from the skull (in head units)

def body_mesh():
    mb, mbo = family('PterBody')
    # trunk: small and keeled, deep in the chest (the flight muscles), tapering to narrow hips
    blob(mb, V(0, 0.16, 0.43), 0.07, 1.0, 1.3, 0.9)
    blob(mb, V(0, 0.06, 0.48), 0.095, 1.0, 1.2, 1.0)
    blob(mb, V(0, -0.06, 0.53), 0.115, 1.1, 1.1, 1.05)
    blob(mb, V(0, -0.1, 0.5), 0.07, 0.7, 1.0, 1.2)      # the keel
    blob(mb, V(0, -0.13, 0.58), 0.085, 1.1, 1.0, 1.0)
    for X in (1, -1):
        # the shoulders, where the wings' arms come out
        blob(mb, V(0.085 * X, -0.11, 0.6), 0.06, 1.2, 1.0, 0.9)
        tube(mb, V(0.09 * X, -0.11, 0.6), V(0.33 * X, -0.04, 0.68), 0.05, 0.034, 5)
        # hind legs: a little thigh, thin shins
        L = [V(p[0] * X, p[1], p[2]) for p in P['leg']]
        blob(mb, L[0].lerp(L[1], 0.3), 0.045)
        tube(mb, L[0].lerp(L[1], 0.3), L[1], 0.036, 0.026, 4)
        tube(mb, L[1], L[2], 0.024, 0.018, 4)
        blob(mb, L[2].lerp(L[3], 0.5), 0.022, 1.0, 1.4, 0.8)
    # the tail: long and thin, ending in a diamond vane standing up
    T = [V(p) for p in P['tail']]
    for i in range(3):
        tube(mb, T[i], T[i + 1], 0.055 - 0.011 * i, 0.044 - 0.011 * i, 7)
    # the neck: long, S-curved, slender, thickening at its root
    N0, N1 = V(P['neck'][0]), V(P['neck'][1])
    pts = bez(N0 + V(0, 0.02, 0), N0.lerp(N1, 0.5) + V(0, 0.05, 0.0), N1 + V(0, 0.01, 0.0), 7)
    for i, p in enumerate(pts):
        blob(mb, p, 0.07 - 0.028 * i / 6, 1.0, 1.0, 1.0)
    # head: a short skull, a long narrow beak tapering to a point that hooks a touch down
    blob(mb, hp(0.0, 0, 0.02), 0.075, 0.95, 1.25, 0.95)
    blob(mb, hp(-0.04, 0, 0.01), 0.06, 0.95, 1.0, 1.0)            # the back of the head into the neck
    for k in range(17):
        t = k / 16
        f = 0.06 + BEAK_L * t
        r = 0.058 * (1 - t) ** 0.85 + 0.013
        u = 0.012 - 0.01 * t - 0.02 * t ** 4                       # its top line falling to the hooked tip
        blob(mb, hp(f, 0, u), r, 0.72, 1.5, 0.82)
    for X in (1, -1):
        blob(mb, hp(0.03, 0.045 * X, 0.055), 0.03, 1.4, 1.6, 0.6)  # the heavy brow over each eye, slanting
        blob(mb, hp(0.075, 0.026 * X, 0.04), 0.02, 1.2, 1.8, 0.6)  # down to the beak: a scowl
        blob(mb, hp(0.04, 0.05 * X, -0.02), 0.032, 1.0, 1.4, 0.8)  # the cheek over the hinge
    # (the crest and the tail's vane are slabs joined on before the remesh)
    # a low ridge running from the crest down the top of the beak
    for k in range(4):
        blob(mb, hp(0.05 + 0.07 * k, 0, 0.045 - 0.012 * k), 0.018, 0.5, 1.6, 1.0)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = 'pter_body'
    ob = bpy.data.objects.new('pter_body', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(mbo)
    return ob

def slab(name, outline, half):
    """A thick plate in the body's middle plane (x = 0): outline = [(y, z)...] round its edge, half[i] its half
    thickness at each outline point."""
    n = len(outline)
    verts = [(h, y, z) for (y, z), h in zip(outline, half)] + [(-h, y, z) for (y, z), h in zip(outline, half)]
    faces = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    for i in range(n):
        j = (i + 1) % n; faces.append((i, n + i, n + j, j))
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

def crest_mesh():
    """The crest: a tall blade swept up and back from the skull, as long as the beak, broad at the root."""
    top = [(0.07, 0.045), (0.02, 0.085), (-0.06, 0.125), (-0.15, 0.165), (-0.25, 0.2), (-0.35, 0.225), (-0.43, 0.235)]
    bot = [(-0.42, 0.205), (-0.33, 0.165), (-0.22, 0.11), (-0.12, 0.06), (-0.05, 0.02), (0.02, 0.0)]
    pts = [hp(f, 0, u) for f, u in top + bot]
    half = [0.022, 0.024, 0.022, 0.019, 0.016, 0.012, 0.009, 0.01, 0.013, 0.017, 0.02, 0.024, 0.024]
    return slab('crest', [(p.y, p.z) for p in pts], half)

def vane_mesh():
    """The tail's diamond vane, standing up at its tip."""
    T = V(P['tail'][3])
    o = [(T.y - 0.04, T.z), (T.y + 0.04, T.z + 0.07), (T.y + 0.15, T.z + 0.01), (T.y + 0.05, T.z - 0.06)]
    return slab('vane', o, [0.016, 0.01, 0.006, 0.01])

def remesh(o, voxel, smooth_it, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth_it
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True

JUP = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ UP).normalized()
def jp(f, x, u): return HINGE + (JD * f + V(x, 0, 0) + JUP * u) * HS

def jaw_mesh():
    jb, jbo = family('PterJaw', 0.01)
    for k in range(17):
        t = k / 16
        r = 0.04 * (1 - t) ** 0.8 + 0.012
        blob(jb, jp(0.04 + (BEAK_L + 0.02) * t, 0, -0.006 - 0.004 * t), r * 1.1, 0.85, 1.5, 0.8)
    mi, mio = family('PterMouth', 0.01)
    MD = (Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF).normalized()
    for k in range(5):   # the mouth's red inside, a tongue of it filling the gape
        t = k / 4
        blob(mi, HINGE + MD * (0.04 + 0.26 * t) * HS + UP * 0.006, (0.034 - 0.018 * t) * HS, 1.0, 1.4, 0.7, rot=along(MD))
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obs = []
    for o, n in ((jbo, 'pter_jaw'), (mio, 'pter_mouth')):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = n
        ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
        bpy.data.objects.remove(o)
    return obs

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
            if r2 != reg: a, b, c = 0.0, 0.0, 0.5
            up_.data[li].uv = (a, b); ur.data[li].uv = (reg / 16 + 1 / 32, c)

def rigid(ob, bone):
    ob.vertex_groups.clear()
    g = ob.vertex_groups.new(name=bone); g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')

# ---------------------------------------------------------------- painting
PALETTES = {
    # The core pterrordax (Un'Goro's): leaf-green skin, darker stripes down the back, a pale yellow-green belly, the
    # crest tan-orange with a rust edge, tan-orange wings darkening to brown at the trailing edge.
    'pterrordax': dict(skin=rgb(104, 158, 62), skin_l=rgb(176, 206, 96), skin_d=rgb(40, 76, 34), belly=rgb(206, 204, 128),
                       stripe=rgb(44, 82, 40), crest=rgb(222, 150, 70), crest_d=rgb(150, 66, 34), mem=rgb(206, 142, 74),
                       mem_l=rgb(240, 196, 116), mem_d=rgb(122, 66, 34), bone=rgb(70, 112, 48), bone_l=rgb(140, 176, 86),
                       eye=rgb(236, 206, 60)),
    # The frenzied ones (Ragewing): ochre-olive skin, a cream belly, red crest and rust-red wings, green-gold eyes.
    'ragewing': dict(skin=rgb(170, 148, 58), skin_l=rgb(220, 200, 104), skin_d=rgb(92, 70, 28), belly=rgb(230, 216, 160),
                     stripe=rgb(110, 60, 26), crest=rgb(206, 62, 36), crest_d=rgb(110, 22, 18), mem=rgb(178, 74, 40),
                     mem_l=rgb(230, 130, 70), mem_d=rgb(92, 30, 20), bone=rgb(150, 122, 48), bone_l=rgb(210, 182, 96),
                     eye=rgb(170, 240, 80)),
    # Variant a (the later skyscreamers): slate-blue skin, red crest and wings.
    'variant-a': dict(skin=rgb(58, 92, 150), skin_l=rgb(110, 150, 204), skin_d=rgb(26, 40, 80), belly=rgb(200, 200, 214),
                      stripe=rgb(30, 44, 90), crest=rgb(196, 50, 44), crest_d=rgb(96, 16, 20), mem=rgb(170, 44, 40),
                      mem_l=rgb(222, 96, 70), mem_d=rgb(76, 16, 20), bone=rgb(50, 74, 130), bone_l=rgb(110, 140, 196),
                      eye=rgb(250, 220, 80)),
    # Variant b (blood-red): crimson skin, dark wine wings, a bone-white crest.
    'variant-b': dict(skin=rgb(150, 40, 34), skin_l=rgb(206, 90, 64), skin_d=rgb(70, 16, 18), belly=rgb(216, 170, 130),
                      stripe=rgb(60, 14, 18), crest=rgb(226, 212, 180), crest_d=rgb(120, 80, 60), mem=rgb(84, 34, 40),
                      mem_l=rgb(140, 70, 70), mem_d=rgb(34, 12, 16), bone=rgb(110, 30, 28), bone_l=rgb(180, 80, 60),
                      eye=rgb(250, 230, 120)),
}
COMMON = dict(claw=rgb(238, 226, 196), claw_d=rgb(52, 40, 32), tooth=rgb(248, 240, 214), gum=rgb(184, 40, 46),
              gum_d=rgb(96, 16, 26), pupil=rgb(12, 10, 8), shine=rgb(252, 252, 252))

def streaks(pos, scale, dirs):
    rng = np.random.default_rng(3)
    acc = np.zeros(pos.shape[:2], np.float32)
    for i in range(7):
        d = rng.normal(size=3); d /= np.linalg.norm(d)
        d = d - np.array(dirs) * (d @ np.array(dirs)) * 0.85
        ph = rng.uniform(0, TAU)
        acc += np.sin((pos[..., :3] @ d.astype(np.float32)) * scale * (0.7 + 0.6 * rng.random()) + ph)
    return 0.5 + 0.5 * np.tanh(acc / 2.2)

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
    # -- skin: green, lit on top, darker underneath, brush strokes; stripes across the back (a = dorsal), the belly
    #    pale (b), the crest (c: 0 skin .. 1 crest; its rim darker)
    st = streaks(pos, 60.0, (0, 1, 0)); st2 = streaks(pos, 150.0, (0, 1, 0))
    sk = mx(PAL['skin'], PAL['skin_d'], np.clip(-nz, 0, 1) * 0.45)
    sk = mx(sk, PAL['skin_l'], np.clip(nz - 0.2, 0, 1) * 0.45 * st)
    sk = sk * (0.9 + 0.18 * st2)[..., None]
    band = 0.5 + 0.5 * np.sin(pos[..., 1] * 46.0 + np.sin(pos[..., 0] * 30.0) * 0.8)
    sk = mx(sk, PAL['stripe'], ss(0.25, 0.9, a) * ss(0.55, 0.85, band) * 0.75)
    sk = mx(sk, PAL['belly'], ss(0.2, 0.8, b) * 0.85)
    crest = mx(PAL['crest'], PAL['crest_d'], ss(0.65, 1.0, c))
    crest = crest * (0.88 + 0.2 * st)[..., None]
    sk = mx(sk, crest, ss(0.05, 0.4, c))
    col = np.where((reg == R_SKIN)[..., None], sk, col)
    # -- membranes: warm tan, paler mid-span, darker at the trailing edge and by the arm, a web of veins fanning out
    #    (a: 0 at the arm out to 1 at the trailing edge; b: from the wrist (0) round to the body (1/8))
    fr = np.clip(b * 8, 0, 1)
    mem = mx(PAL['mem'], PAL['mem_l'], ss(0.15, 0.55, a) * (1 - ss(0.6, 0.95, a)) * 0.7)
    mem = mx(mem, PAL['mem_d'], ss(0.78, 1.0, a) * 0.8)
    mem = mx(mem, PAL['mem_d'], (1 - ss(0.0, 0.12, a)) * 0.4)
    vein = np.abs(np.sin((fr * 5.5 + a * 0.6) * math.pi))
    mem = mx(mem, PAL['mem_d'], (1 - ss(0.0, 0.1, vein)) * 0.45 * ss(0.08, 0.3, a))
    mem = mem * (0.9 + 0.2 * blotch(H, W, rng, cells=(24, 24), amt=1.0)[..., None] * 0.5)
    col = np.where((reg == R_MEMBRANE)[..., None], mem, col)
    # -- the wing's arm and finger: green skin, the knuckles lit
    bone = mx(PAL['bone'], PAL['bone_l'], np.clip(nz, 0, 1) * 0.5)
    col = np.where((reg == R_SPAR)[..., None], bone, col)
    # -- claws and teeth: dark at the root, pale at the hook
    cl = mx(PAL['claw_d'], PAL['claw'], ss(0.2, 0.9, a))
    col = np.where(((reg == R_CLAW) | (reg == R_HORN))[..., None], cl, col)
    col = np.where((reg == R_TOOTH)[..., None], mx(PAL['tooth'] * 0.82, PAL['tooth'], ss(0.0, 0.6, a)), col)
    gum = mx(PAL['gum'], PAL['gum_d'], ss(0.3, 1.0, c))
    col = np.where((reg == R_GUM)[..., None], gum, col)
    col = np.where((reg == R_EYE)[..., None], np.broadcast_to(PAL['eye'], (H, W, 3)), col)
    col = np.where((reg == R_PUPIL)[..., None], np.broadcast_to(PAL['pupil'], (H, W, 3)), col)
    col = np.where((reg == R_SHINE)[..., None], np.broadcast_to(PAL['shine'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.82 + 0.24 * np.clip(nz, -1, 1)
    occ = 0.42 + 0.58 * np.clip(aov, 0, 1) ** 1.1
    occ = np.where(reg == R_GUM, 0.65 + 0.35 * occ, occ)
    occ = np.where(reg == R_MEMBRANE, 0.7 + 0.3 * occ, occ)   # (thin wings: no deep occlusion, they'd go muddy)
    keep = ((reg == R_EYE) | (reg == R_SHINE) | (reg == R_PUPIL))[..., None]
    col = np.where(keep, col, col * (light * occ)[..., None])
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def save_png(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS) \
        .quantize(128, dither=Image.Dither.NONE).convert('RGB').save(path)
    img = bpy.data.images.load(path); img.colorspace_settings.name = 'sRGB'
    return img

# ---------------------------------------------------------------- clips
LIFT = 0.6    # how high it hovers (its claws off the ground)

def clips(rig):
    poser = Poser(rig)
    def wings(up, mid=0.0, sweep=0.0, fold=0.0):
        """Both wings: the arm raised `up` degrees, the forearm bent up by mid, the arm swept back by sweep, the long
        finger folded back toward the body by fold (0..1)."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            d[f'finger0.{s}'] = ([(Z_, X * rad(fold * 26)), (Y_, -X * rad(fold * 10))], None)
        return d
    def flap(ph, base, amp):
        """One slow beat of the great wings: the arm leading, the forearm and finger lagging behind, the finger
        folding back a little on the upstroke."""
        a = math.sin(ph); rising = max(0.0, math.cos(ph))
        return wings(base + amp * a, amp * 0.45 * math.sin(ph - 0.9), -6 * rising, 0.5 * rising)
    def legs(swing, curl=0.0):
        d = {}
        for s in ('L', 'R'):
            d[f'thigh.{s}'] = ([(X_, rad(swing))], None)
            d[f'shin.{s}'] = ([(X_, rad(-swing * 0.5))], None)
            d[f'foot.{s}'] = ([(X_, rad(curl))], None)
        return d
    def tail(pitch, yaw=0.0):
        return {n: ([(X_, rad(pitch * (0.6 + 0.4 * i))), (Z_, rad(yaw * (0.5 + 0.5 * i)))], None)
                for i, n in enumerate(TAIL_BONES)}
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    def head(pitch, yaw=0.0, jaw=0.0):
        return {'neck': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5))], None),
                'head': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5))], None),
                'jaw': ([(X_, rad(jaw))], None)}
    # Idle: hovering, one slow deep beat a loop; the body bobbing on the downstroke, legs and tail swaying, the head
    # turning, the beak working
    def idle(t):
        ph = TAU * t
        return merge(flap(ph, 2, 32), body(6 + 3 * math.sin(ph + 0.6), 0, 0.1 * math.sin(ph - 1.2)),
                     legs(10 * math.sin(ph - 2.0) + 14, 24), tail(-6 * math.sin(ph - 1.6), 8 * math.sin(TAU * t + 0.8)),
                     head(-6 + 5 * math.sin(ph + 0.5), 14 * math.sin(TAU * t), -6 * math.sin(TAU * 2 * t) ** 2))
    key_clip(rig, 'Idle', 40, idle, poser)
    # Fly: leaning into it, the wings beating deep, the legs trailing, the neck stretched out
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 6, 40), body(26 + 3 * math.sin(ph), 0, 0.06 * math.sin(ph - 1.2)),
                     legs(40 + 5 * math.sin(ph - 2.0), 30), tail(-14 + 4 * math.sin(ph - 1.5), 0), head(-22, 0, 0))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Bite: rear back with the wings thrown high and the beak gaping (to 42%), then the lunge: a downstroke driving it
    # forward, the neck darting in and the beak snapping shut on the blow at 50%; back to the hover
    def bite(t):
        wind = sm(t / 0.4) * (1 - sm((t - 0.42) / 0.1))
        strike = sm((t - 0.4) / 0.1) * (1 - sm((t - 0.62) / 0.36))
        hover = math.sin(TAU * t) * (1 - wind - strike) * 0.5
        w = wings(10 + 44 * wind - 48 * strike + 18 * hover, 14 * wind - 18 * strike, -10 * wind + 8 * strike, 0.4 * wind)
        return merge(w, body(6 - 24 * wind + 30 * strike, 0.16 * wind - 0.44 * strike, 0.14 * wind - 0.1 * strike),
                     legs(14 - 16 * wind + 30 * strike, 24), tail(10 * wind - 12 * strike),
                     head(-30 * wind + 36 * strike, 0, -20 * wind + 6 * strike))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Hit: knocked back in the air, the wings flung up, the head thrown back screeching
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(10 + 30 * e, 10 * e, -6 * e, 0.3 * e), body(6 - 22 * e, 0.2 * e, 0.06 * e, 8 * e),
                     legs(14 + 18 * e, 24), tail(16 * e, 10 * e), head(-26 * e, 14 * e, -22 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the beat fails, it drops out of the air onto its belly, the wings falling open flat on the ground
    def death(t):
        k = sm(t / 0.5); k2 = sm((t - 0.25) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(10 + 24 * fl - 34 * k2, 10 * k2, 12 * k2, 0.3 * k2),
                     body(6 - 6 * k2, 0.2 * k2, -(LIFT + 0.22) * k, 8 * k2),
                     legs(14 + 50 * k2, 40 * k2), tail(-6 * k2, 24 * k2), head(30 * k2, 46 * k2, -26 * k2))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)

# 1. The skin: body, neck, head, beak and crest, all one surface
body = join([body_mesh(), crest_mesh(), vane_mesh()], 'Pterrordax_Skin')
remesh(body, 0.0065, 3, 0.07)
jaw, mouth = jaw_mesh()
bpy.data.objects.remove(mouth)   # (the gape reads from the red jaw and roof; a tongue showed through as beads)
remesh(jaw, 0.005, 2, 0.2)
print('BODY tris', tris(body), 'jaw', tris(jaw))

# 2. Weights: bone heat over the skin, the jaw and the wings' hands kept out; then the whole head (beak and crest)
#    given to the head bone alone, so the crest doesn't bend with the neck
NODEF = [b for b in rig.data.bones if b.name == 'jaw' or b.name.startswith(('finger', 'wing2', 'root'))]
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
gn = body.vertex_groups['neck']
for v in body.data.vertices:
    f, x, u = head_coords(v.co)
    w = min(1.0, max(0.0, (f + 0.04) / 0.06))           # the skull and beak
    if u > 0.03 and f < 0.02: w = max(w, min(1.0, (u - 0.03) / 0.04))   # the crest
    if w <= 0: continue
    for g in body.vertex_groups:
        if g.name not in ('head', 'neck'):
            try:
                old = g.weight(v.index)
            except RuntimeError:
                continue
            g.add([v.index], old * (1 - w), 'REPLACE')
    gh.add([v.index], w, 'REPLACE')
    try:
        gn.add([v.index], gn.weight(v.index) * (1 - w), 'REPLACE')
    except RuntimeError:
        pass
rigid(jaw, 'jaw')
T3 = V(P['tail'][3])

# 3. Painting coordinates on the skin: dorsal stripes (a), the pale belly (b), the crest (c)
def body_par(co, n):
    co = V(co); n = V(n)
    f, x, u = head_coords(co)
    if f < 0.06:   # the crest blade: its colour rising up from the skull, its top edge and tip darker
        k = min(1.0, max(0.0, (u - max(0.085, 0.0 - 0.5 * f)) / 0.025))
        if k > 0:
            top = np.interp(-f, [-0.07, -0.02, 0.06, 0.15, 0.25, 0.35, 0.43], [0.045, 0.085, 0.125, 0.165, 0.2, 0.225, 0.235])
            rim = max(min(1.0, max(0.0, (u - (top - 0.035)) / 0.03)), min(1.0, max(0.0, (-f - 0.33) / 0.07)))
            return (R_SKIN, 0.0, 0.0, 0.5 * k + 0.5 * k * rim)
    if co.y > T3.y - 0.03 and abs(co.x) < 0.03:  # the tail's vane, crest-coloured, its rim darker
        return (R_SKIN, 0.0, 0.0, 0.5 + 0.5 * min(1.0, max(0.0, (co.y - T3.y - 0.07) / 0.06)))
    dorsal = max(0.0, n.z) * (1.0 if co.y > -0.2 else 0.0)
    if f > -0.06: dorsal = 0.0    # (the head plain)
    belly = 0.0
    if co.z < 0.9 and n.z < -0.2: belly = min(1.0, (-n.z - 0.2) * 2.0)
    if -0.3 < co.y < 0.0 and n.y < -0.3 and abs(co.x) < 0.08: belly = max(belly, min(1.0, (-n.y - 0.3) * 2.0))  # throat and chest
    if f > 0.07 and n.dot(UP) < -0.45 and abs(x) < 0.022:   # the roof of the mouth
        return (R_GUM, 0, 0, 0.5)
    return (R_SKIN, dorsal, belly, 0.0)
set_par(body, body_par)
def jaw_par(co, n):
    co, n = V(co), V(n)
    inner = n.dot(JUP) > 0.5 and abs(co.x) < 0.02 * HS
    return (R_GUM, 0, 0, 0.3) if inner else (R_SKIN, 0.0, 0.7, 0.0)
set_par(jaw, jaw_par)

# 4. Bits: teeth, claws, eyes; placed on the skin by casting rays
def bvh_of(o):
    bm = bmesh.new(); bm.from_mesh(o.data); return BVHTree.FromBMesh(bm)
bvh, jbvh = bvh_of(body), bvh_of(jaw)
def cast(o, d, tree=None):
    hit, n, _, _ = (tree or bvh).ray_cast(V(o), V(d).normalized())
    return (hit, n) if hit is not None else None
bits = Part('bits', smooth=True)
def spike(region, root, tip, r, bone, bend=None, sides=7):
    b0 = len(bits.verts)
    cone(bits, root, tip, r, [bone], region=region, sides=sides, n=5, bend=bend)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
def ball(region, c, r, bone, sq=(1, 1, 1)):
    b0 = len(bits.verts)
    loft(bits, [c - V(0, 0, r * sq[2])] + [c + V(0, 0, r * sq[2] * math.cos(math.pi * (1 - k / 6))) for k in range(1, 6)] + [c + V(0, 0, r * sq[2])],
         [0] + [(r * sq[0] * math.sin(math.pi * k / 6), r * sq[1] * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [0],
         region, [bone], sides=10, up=(0, -1, 0), cap0=False, cap1=False)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
# teeth: a row down each side of the upper beak, pointing down, longest a third of the way along; and up the jaw
NT = 8
for X in (1, -1):
    for k in range(NT):
        t = (k + 0.5) / NT
        f = 0.08 + (BEAK_L - 0.04) * t
        L = (0.034 + 0.02 * math.sin(math.pi * min(1, t * 1.6))) * (1 - 0.35 * t)
        h = cast(hp(f, 0.012 * X, -0.2), UP)
        if h:
            root = h[0] + UP * 0.012 + V(0.006 * X, 0, 0)
            spike(R_TOOTH, root, root - UP * L * HS + HF * 0.008 + V(0.004 * X, 0, 0), 0.0105 * HS * (1 - 0.3 * t), 'head',
                  bend=-HF * 0.004)
    for k in range(NT - 1):
        t = (k + 0.8) / NT
        f = 0.08 + (BEAK_L - 0.04) * t
        L = (0.03 + 0.016 * math.sin(math.pi * min(1, t * 1.6))) * (1 - 0.35 * t)
        o = jp(f, 0.012 * X, 0.2)
        h = cast(o, -JUP, jbvh)
        if h:
            root = h[0] - JUP * 0.01 + V(0.005 * X, 0, 0)
            spike(R_TOOTH, root, root + JUP * L * HS + JD * 0.006 + V(0.003 * X, 0, 0), 0.0095 * HS * (1 - 0.3 * t), 'jaw',
                  bend=JD * 0.004)
# eyes: small, yellow, deep under the brow, a slit pupil and a pinpoint of light
for X in (1, -1):
    aim = (HF * 0.45 + V(X * 0.9, 0, 0) + UP * 0.1).normalized()
    h = cast(hp(0.035, 0.042 * X, 0.025) + aim * 0.5, -aim)
    if h:
        c = h[0] - h[1] * 0.006
        ball(R_EYE, c, 0.02, 'head', (1.0, 1.15, 0.85))
        pc = c + h[1] * 0.014
        ball(R_PUPIL, pc, 0.0095, 'head', (0.55, 0.45, 1.25))
        ball(R_SHINE, pc + (h[1] * 0.5 + UP * 0.6 - HF * 0.3).normalized() * 0.008, 0.0035, 'head')
# hind claws: three hooked claws on each foot, curling under
for X in (1, -1):
    L = [V(p[0] * X, p[1], p[2]) for p in P['leg']]
    for k in range(3):
        a = L[2].lerp(L[3], 0.7) + V((k - 1) * 0.016 * X, 0, -0.004)
        tip = a + V((k - 1) * 0.016 * X, -0.045, -0.045)
        spike(R_CLAW, a, tip, 0.01, f'foot.{"L" if X > 0 else "R"}', bend=V(0, -0.012, 0.01), sides=6)
bo = build_part(bits, rig, segs, tmp)
print('BITS tris', tris(bo))

# 5. Wings: the arm and the one long finger, the membrane from the finger's tip back to the hip (the kit's), thick
#    enough not to vanish edge on; a big hooked claw on each wrist with two smaller ones beside it
wobs = []
mem = Part('Membrane', smooth=True); spar = Part('Spars', smooth=True)
wing(mem, spar, P, None, grid=(10, 6), sag=0.3, spar_r=(0.04, 0.026))
for mirror in (False, True):
    wobs.append(build_part(mem, rig, segs, tmp, mirror, 0.016))
    wobs.append(build_part(spar, rig, segs, tmp, mirror, 0))
th = Part('WristClaws', smooth=True)
W1, W2 = V(P['wing'][1]), V(P['wing'][2])
fd = (W2 - W1).normalized()
for k, (off, L, r) in enumerate(((V(0.0, -0.05, 0.12), 1.0, 0.026), (V(0.03, -0.09, 0.03), 0.6, 0.017),
                                  (V(0.05, -0.08, -0.04), 0.55, 0.015))):
    root = W2 - fd * 0.015
    cone(th, root, root + off * L + fd * 0.03 * L, r, ['wing2.L'], region=R_HORN, sides=7, n=6,
         bend=V(0, -0.04, 0.02) * L)
for i in range(len(th.verts)): th.fixed[i] = {'wing2.L': 1.0}
for mirror in (False, True): wobs.append(build_part(th, rig, segs, tmp, mirror, 0))
print('WINGS tris', sum(tris(o) for o in wobs))

# 6. One mesh, one atlas
for o in [body, jaw]:
    for m in list(o.modifiers): o.modifiers.remove(m)
allp = join([body, jaw, bo] + wobs, 'Pterrordax_Body')
for p in allp.data.polygons: p.use_smooth = True
RES = 1024
maps = bake_maps(allp, RES)
TEX = None
for key in ('pterrordax', 'ragewing', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key])
    img = save_png(col, f'{OUT}/{key if key == "pterrordax" else "pterrordax-" + key}_texture.png')
    if key == 'pterrordax': TEX = img
TEX.pack()
mat = bpy.data.materials.new('pterrordax'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tx = mat.node_tree.nodes.new('ShaderNodeTexImage'); tx.image = TEX
mat.node_tree.links.new(tx.outputs[0], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
allp.data.materials.clear(); allp.data.materials.append(mat)
for n in ('par', 'reg'): allp.data.uv_layers.remove(allp.data.uv_layers[n])
bpy.ops.object.select_all(action='DESELECT'); allp.select_set(True); bpy.context.view_layer.objects.active = allp
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
allp.parent = rig; allp.modifiers.new('Armature', 'ARMATURE').object = rig
print('PTERRORDAX triangles', tris(allp), 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/pterrordax.blend')
export(rig, [allp], f'{OUT}/pterrordax.glb')
