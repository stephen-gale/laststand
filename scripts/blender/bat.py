# Builds the cave's bats (models/bat source GLB) in Blender, headless: a bat the old world's way, always on the wing.
# No pack has one to build on: KayKit has no flyer, and the Easy Animated Enemy Pack's bat (the old cave bat) is a
# round chibi ball with paddle wings. So this is new geometry on a rig of its own (like the vulture's), with its own
# clips. The body and head are grown from soft blobs (metaballs, as the bear's and worgs'), the ears, nose leaf and
# mane joined to them and voxel-remeshed into ONE smooth skin, so the face is all of a piece and coloured with the body,
# nothing stuck on. The wings are the dragon kit's membranes on finger bones (scripts/blender/dragonkit.py).
#
# What makes it read as an old-world bat at phone distance (Duskbats, Plaguebats, the Kraul's blind bats):
#   - huge leathery wings held high in a V, finger bones fanning from the wrist, a big hooked thumb claw on top,
#     the trailing edge scalloped between the fingers;
#   - a big broad head with two tall pointed ears, cupped forward and set out to the sides;
#   - a short, upturned pug snout with a leaf of a nose, small eyes under a heavy brow, and a mouth gaping in a
#     screech: two long fangs above, two below;
#   - a short stocky body, a dark shaggy mane round the neck and chest, thin hind legs dangling with hooked claws.
#
#   python scripts/blender/bat.py <out dir>
#
# Writes <out>/bat.glb (Idle, Fly, Bite, Hit, Death), <out>/bat.blend, <out>/bat_texture.png and the other palettes
# painted on the same layout: <out>/bat-pallid_texture.png (the pale blind cave bat, swapped in by the game),
# <out>/bat-variant-a_texture.png (black) and <out>/bat-variant-b_texture.png (blood red).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from dragonkit import (Part, loft, cone, bez, wing, build_part, join, bake_maps, blotch, rgb, ss, sm, Poser, merge,
                       export, TAU, X_, Y_, Z_, R_MEMBRANE, R_SPAR, R_HORN)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(7)
scene = None

# Regions (the 'reg' UV's u, as region / 16); R_MEMBRANE, R_SPAR and R_HORN (the thumb claws) come from the kit.
R_FUR, R_CLAW, R_TOOTH, R_GUM, R_EYE, R_SHINE = 11, 12, 13, 14, 15, 10

# ---------------------------------------------------------------- joints (front -Y, up Z, origin on the ground)
P = dict(
    hips=(0, 0.11, 0.38), mid=(0, 0.04, 0.58), chest=(0, -0.04, 0.8),
    neck=((0, -0.04, 0.8), (0, -0.12, 0.97)),
    head=((0, -0.12, 0.97), (0, -0.37, 1.02)),
    leg=[(0.085, 0.11, 0.38), (0.15, 0.14, 0.2), (0.16, 0.1, 0.06), (0.16, 0.0, 0.02)],
    wing=[(0.12, -0.03, 0.8), (0.46, 0.07, 1.06), (0.82, -0.02, 1.5)],
    fingers=[(1.28, -0.05, 1.98), (1.68, 0.12, 1.48), (1.56, 0.26, 0.88), (1.06, 0.26, 0.4)],
    wing_attach=(0.16, 0.14, 0.22),
)

def make_rig():
    arm = bpy.data.armatures.new('Bat_Rig'); rig = bpy.data.objects.new('Bat_Rig', arm)
    bpy.context.scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', P['hips'], P['mid'], 'root'); bone('chest', P['mid'], P['chest'], 'hips')
    bone('neck', *P['neck'], 'chest'); bone('head', *P['head'], 'neck'); bone('jaw', *P['jaw'], 'head')
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        b = EAR['base'] + EAR['dir'] * 0.03
        bone(f'ear.{s}', m(b), m(b + EAR['dir'] * EAR['length'] * 0.85), 'head')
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
def family(name, res=0.016):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e
def tube(mb, a, b, ra, rb, n=5):
    for i in range(n):
        t = i / (n - 1); blob(mb, V(a).lerp(V(b), t), ra + (rb - ra) * t)
def along(d): return V((0, 1, 0)).rotation_difference(d)

HB, HT = V(P['head'][0]), V(P['head'][1])
HF = (HT - HB).normalized()                       # along the head: forward, a touch up
UP = HF.cross(V(1, 0, 0)).normalized()
if UP.z < 0: UP = -UP
HS = 1.3      # the head drawn bigger than life, so the ears, snout and fangs read from the game's camera
def hp(f, x, u): return HB + (HF * f + V(x, 0, 0) + UP * u) * HS
SKULL = hp(0.06, 0, 0.07)
NOSE = hp(0.232, 0, 0.055)
JAW_OPEN = rad(34)
HINGE = hp(0.03, 0, -0.045)
JD = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ HF).normalized()
P['jaw'] = (tuple(HINGE), tuple(HINGE + JD * 0.2 * HS))
MANE_C = V(0, -0.05, 0.85)
EAR = dict(base=hp(0.02, 0.075, 0.12), dir=V(0.42, 0.1, 0.9).normalized(), length=0.3 * HS, width=0.095 * HS)

def body_mesh():
    mb, mbo = family('BatBody')
    # trunk: a short barrel, deep in the chest, the belly tucked, a little rump
    blob(mb, V(0, 0.1, 0.42), 0.12, 1.0, 1.0, 1.1)
    blob(mb, V(0, 0.05, 0.56), 0.15, 1.05, 0.95, 1.1)
    blob(mb, V(0, -0.02, 0.72), 0.175, 1.15, 0.92, 1.05)
    blob(mb, V(0, -0.06, 0.86), 0.13, 1.1, 1.0, 0.9)
    # the shoulders, where the wings' arms come out (muscle over the wing's root)
    for X in (1, -1):
        blob(mb, V(0.11 * X, -0.02, 0.8), 0.085, 1.2, 0.9, 0.9)
        tube(mb, V(0.12 * X, -0.03, 0.8), V(0.4 * X, 0.05, 0.98), 0.07, 0.04, 5)
        # hind legs: a little thigh, thin shins, a knob of a foot
        L = [V(p[0] * X, p[1], p[2]) for p in P['leg']]
        blob(mb, L[0].lerp(L[1], 0.25), 0.06)
        tube(mb, L[0].lerp(L[1], 0.3), L[1], 0.05, 0.035, 4)
        tube(mb, L[1], L[2], 0.033, 0.026, 4)
        blob(mb, L[2].lerp(L[3], 0.4), 0.032, 1.0, 1.4, 0.8)
    # the mane: a shaggy collar round the neck's root and down the chest, lumpy so its edge reads shaggy
    for k in range(14):
        th = TAU * k / 14
        o = V(math.sin(th), -math.cos(th) * 0.95, 0)
        if math.cos(th) > 0.6: continue  # (the front left open for the jaw to hang into)
        blob(mb, MANE_C + o * 0.13 + V(0, 0, 0.02 * math.sin(th * 3)), 0.07, 1.0, 1.0, 1.2)
        # its lower edge: lumps hanging a little out and down, so the mane's outline reads shaggy
        blob(mb, MANE_C + o * 0.16 + V(0, 0, -0.08 - 0.02 * (k % 2)), 0.038, 1.0, 1.0, 1.6)
    for k in range(5):  # the bib down the chest
        x = (k - 2) * 0.05
        blob(mb, V(x, -0.14 + abs(x) * 0.3, 0.68 - abs(x) * 0.4), 0.055, 1.0, 0.8, 1.5)
    # head: big and broad, a round skull, full cheeks, a short muzzle running into an upturned pug nose
    blob(mb, SKULL, 0.125 * HS, 1.15, 1.0, 0.95)
    blob(mb, hp(-0.03, 0, 0.0), 0.1 * HS, 1.1, 1.0, 1.0)          # the back of the head into the neck
    for X in (1, -1):
        blob(mb, hp(0.115, 0.075 * X, 0.01), 0.066 * HS, 1.0, 1.0, 0.95)   # cheeks (the upper lip's corners)
        blob(mb, hp(0.162, 0.058 * X, 0.078), 0.03 * HS, 1.6, 0.9, 0.7)   # the heavy brow over each eye, sloping
        blob(mb, hp(0.172, 0.026 * X, 0.062), 0.024 * HS, 1.3, 0.9, 0.7)  # down to the nose: a scowl
    blob(mb, hp(0.17, 0, 0.03), 0.064 * HS, 1.25, 1.0, 0.8)          # the muzzle
    blob(mb, NOSE, 0.042 * HS, 1.35, 0.6, 1.0)                        # the pug nose pad, set up and forward
    for X in (1, -1):                                                 # its flared nostrils
        blob(mb, NOSE + (HF * 0.01 + V(0.026 * X, 0, 0) - UP * 0.005) * HS, 0.022 * HS, 1.0, 0.8, 1.0)
    # the gaping mouth: carved out under the upper lip (the jaw hangs open below it)
    blob(mb, hp(0.17, 0, -0.045), 0.05 * HS, 1.35, 1.8, 0.75, neg=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = 'bat_body'
    ob = bpy.data.objects.new('bat_body', me); bpy.context.scene.collection.objects.link(ob)
    bpy.data.objects.remove(mbo)
    return ob

def ear_mesh(X):
    """A tall, pointed ear: a thick plate bent into a cup, open to the front, rising up and out from the skull."""
    b, d = EAR['base'], EAR['dir']
    b = V(b.x * X, b.y, b.z); d = V(d.x * X, d.y, d.z)
    fwd = V(0.18 * X, -1, 0); fwd = (fwd - d * fwd.dot(d)).normalized()   # the cup opens forward, a little outward
    side = d.cross(fwd).normalized()
    n, sides = 9, 16
    verts, faces = [], []
    for i in range(n):
        f = i / (n - 1)
        # the outline: broad at the root, widest a third of the way up, curving in to a point
        w = EAR['width'] * (0.85 + 0.35 * math.sin(math.pi * min(1, f * 1.8))) * (1 - f) ** 1.1 + 0.003
        depth = w * 0.5                                 # how deep the cup is
        th_ = 0.02 * (1 - f * 0.5)                      # how thick the ear is
        c = b + d * (EAR['length'] * f) - fwd * (0.02 * math.sin(math.pi * f))  # (a gentle backward curve)
        for k in range(sides):
            a = TAU * k / sides
            x = math.cos(a)
            y = -depth * (1 - x * x) + th_ * math.sin(a)
            verts.append(c + side * (w * x) + fwd * (-y))
    for i in range(n - 1):
        for k in range(sides):
            a, bb = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, bb, bb + sides, a + sides))
    tip = len(verts); verts.append(b + d * (EAR['length'] * 1.03))
    for k in range(sides): faces.append(((n - 1) * sides + k, (n - 1) * sides + (k + 1) % sides, tip))
    faces.append(tuple(reversed(range(sides))))
    me = bpy.data.meshes.new('ear'); me.from_pydata([tuple(v) for v in verts], [], faces)
    ob = bpy.data.objects.new('ear', me); bpy.context.scene.collection.objects.link(ob)
    return ob, b, d, fwd

def noseleaf_mesh():
    """The nose leaf: a short thick spade standing up off the nose pad."""
    p = Part('leaf')
    base = NOSE + UP * 0.035 * HS - HF * 0.008
    loft(p, [base - UP * 0.01, base + UP * 0.02 - HF * 0.006, base + UP * 0.04 - HF * 0.014],
         [(0.03, 0.013), (0.026, 0.012), (0.0, 0.0)], 0, ['head'], sides=10, up=tuple(HF))
    me = bpy.data.meshes.new('leaf'); me.from_pydata([tuple(v) for v in p.verts], [], p.faces)
    ob = bpy.data.objects.new('leaf', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def tufts_mesh():
    """Shaggy locks lying down the mane's edge (thick, close to the body, so they read as fur, not quills)."""
    p = Part('tufts')
    for k in range(18):
        th = TAU * (k + 0.5) / 18
        o = V(math.sin(th), -math.cos(th) * 0.95, 0)
        root = MANE_C + o * 0.17 + V(0, 0, -0.02)
        L = 0.09 + 0.03 * R.random()
        tip = root + o * 0.04 + V(0, 0, -L)
        cone(p, root, tip, 0.03, ['chest'], sides=8, n=5, bend=o * 0.015)
    me = bpy.data.meshes.new('tufts'); me.from_pydata([tuple(v) for v in p.verts], [], p.faces)
    ob = bpy.data.objects.new('tufts', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def remesh(o, voxel, smooth_it, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth_it
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True

def jaw_mesh():
    jb, jbo = family('BatJaw', 0.012)
    blob(jb, HINGE + JD * 0.08 * HS, 0.046 * HS, 1.6, 1.8, 0.62, rot=along(JD))
    blob(jb, HINGE + JD * 0.145 * HS, 0.04 * HS, 1.5, 1.0, 0.8, rot=along(JD))   # the chin: broad, a wide U
    mi, mio = family('BatMouth', 0.012)
    MD = (Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ HF).normalized()
    blob(mi, HINGE + MD * 0.09 * HS + UP * 0.01, 0.05 * HS, 1.2, 1.6, 0.7, rot=along(MD))  # the mouth's red inside
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    obs = []
    for o, n in ((jbo, 'bat_jaw'), (mio, 'bat_mouth')):
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = n
        ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
        bpy.data.objects.remove(o)
    return obs

# ---------------------------------------------------------------- per-corner coordinates for the painter
def set_par(ob, fn):
    """Give a built mesh the 'par' and 'reg' UV layers the kit's baker reads: fn(vertex co, normal) -> (region, a, b, c)."""
    me = ob.data
    for n in ('par', 'reg'):
        if n in me.uv_layers: me.uv_layers.remove(me.uv_layers[n])
    up_ = me.uv_layers.new(name='par'); ur = me.uv_layers.new(name='reg')
    for p in me.polygons:
        # the region decided once per face (corners of one face in two regions would blend through the ones between)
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
    # The core bat (the old world's duskbats): russet-brown fur, a near-black mane, dark wine-brown membranes, dusky
    # pink skin at the ears and nose.
    'bat': dict(fur=rgb(128, 70, 40), fur_l=rgb(186, 112, 62), fur_d=rgb(62, 32, 22), mane=rgb(64, 46, 38),
                mane_l=rgb(122, 96, 80), skin=rgb(176, 104, 100), skin_d=rgb(92, 46, 46), mem=rgb(96, 40, 34),
                mem_l=rgb(150, 70, 56), mem_d=rgb(44, 18, 18), bone=rgb(58, 30, 26), bone_l=rgb(120, 70, 56)),
    # The pallid bat (the Kraul's blind hunters and the plaguebats): ash-grey fur, a slate mane, pale pink membranes.
    'pallid': dict(fur=rgb(120, 116, 124), fur_l=rgb(180, 176, 184), fur_d=rgb(58, 54, 64), mane=rgb(60, 58, 70),
                   mane_l=rgb(130, 126, 140), skin=rgb(206, 150, 160), skin_d=rgb(120, 70, 84), mem=rgb(214, 160, 164),
                   mem_l=rgb(246, 214, 212), mem_d=rgb(140, 84, 96), bone=rgb(110, 84, 92), bone_l=rgb(190, 160, 166)),
    # Variant a, black (the vile bats of the deep caves): charcoal fur, black mane, slate-violet membranes.
    'variant-a': dict(fur=rgb(52, 48, 58), fur_l=rgb(100, 94, 110), fur_d=rgb(22, 20, 26), mane=rgb(24, 22, 26),
                      mane_l=rgb(70, 66, 76), skin=rgb(130, 96, 110), skin_d=rgb(60, 40, 50), mem=rgb(56, 50, 76),
                      mem_l=rgb(100, 92, 130), mem_d=rgb(24, 22, 34), bone=rgb(30, 28, 36), bone_l=rgb(80, 76, 96)),
    # Variant b, blood red (the vampire bats): dark brown fur, black mane, crimson membranes.
    'variant-b': dict(fur=rgb(84, 50, 38), fur_l=rgb(140, 90, 64), fur_d=rgb(40, 22, 18), mane=rgb(30, 22, 22),
                      mane_l=rgb(80, 62, 58), skin=rgb(170, 90, 90), skin_d=rgb(90, 36, 40), mem=rgb(170, 30, 30),
                      mem_l=rgb(230, 80, 60), mem_d=rgb(80, 10, 16), bone=rgb(60, 16, 18), bone_l=rgb(140, 50, 44)),
}
COMMON = dict(claw=rgb(236, 224, 196), claw_d=rgb(46, 34, 30), tooth=rgb(246, 238, 214), gum=rgb(176, 44, 54),
              gum_d=rgb(96, 18, 28), eye=rgb(14, 10, 12), shine=rgb(250, 250, 250))

def streaks(pos, scale, dirs):
    """A cheap painted-brush pattern: sines along random directions, squashed along `dirs` so the strokes run with the
    fur (sum of a few, 0..1)."""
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
    # -- fur: russet, darker underneath, lit on top; brush strokes running down the body; the mane dark and shaggy
    #    (a = mane, b = bare skin: the ears' insides, the muzzle and the nose)
    st = streaks(pos, 70.0, (0, 0, 1)); st2 = streaks(pos, 140.0, (0, 0, 1))
    fur = mx(PAL['fur'], PAL['fur_d'], np.clip(-nz, 0, 1) * 0.6)
    fur = mx(fur, PAL['fur_l'], np.clip(nz - 0.2, 0, 1) * 0.35 * st)
    fur = fur * (0.9 + 0.18 * st2)[..., None]
    mane = mx(PAL['mane'], PAL['mane_l'], ss(0.55, 0.95, st) * 0.6)
    fur = mx(fur, mane, ss(0.25, 0.75, a + (st2 - 0.5) * 0.7))   # (a ragged edge, strands of it)
    skin = mx(PAL['skin'], PAL['skin_d'], ss(0.35, 1.0, c) * 0.8)
    fur = mx(fur, skin, ss(0.15, 0.7, b))
    col = np.where((reg == R_FUR)[..., None], fur, col)
    # -- membranes: dark at the arm and along each finger, paler and warmer toward the trailing edge, a web of veins
    #    (a: 0 at the wrist out to 1 at the edge; b: across the panels, a finger at each eighth)
    fr = (b * 8) % 1.0
    near_bone = 1 - ss(0.0, 0.18, np.minimum(fr, 1 - fr))
    mem = mx(PAL['mem'], PAL['mem_l'], ss(0.35, 1.0, a) * 0.6)
    mem = mx(mem, PAL['mem_d'], near_bone * 0.55)
    vein = np.abs(np.sin((fr * 3 + a * 1.4) * math.pi))
    mem = mx(mem, PAL['mem_d'], (1 - ss(0.0, 0.08, vein)) * 0.35 * ss(0.1, 0.4, a))
    mem = mem * (0.9 + 0.2 * blotch(H, W, rng, cells=(24, 24), amt=1.0)[..., None] * 0.5)
    col = np.where((reg == R_MEMBRANE)[..., None], mem, col)
    # -- the wing's bones: dark, knuckles lit
    bone = mx(PAL['bone'], PAL['bone_l'], np.clip(nz, 0, 1) * 0.5)
    col = np.where((reg == R_SPAR)[..., None], bone, col)
    # -- claws (the thumbs' too) and fangs: dark at the root, pale at the hook
    cl = mx(PAL['claw_d'], PAL['claw'], ss(0.2, 0.9, a))
    col = np.where(((reg == R_CLAW) | (reg == R_HORN))[..., None], cl, col)
    col = np.where((reg == R_TOOTH)[..., None], mx(PAL['tooth'] * 0.8, PAL['tooth'], ss(0.0, 0.6, a)), col)
    gum = mx(PAL['gum'], PAL['gum_d'], ss(0.3, 1.0, c))
    col = np.where((reg == R_GUM)[..., None], gum, col)
    col = np.where((reg == R_EYE)[..., None], np.broadcast_to(PAL['eye'], (H, W, 3)), col)
    col = np.where((reg == R_SHINE)[..., None], np.broadcast_to(PAL['shine'], (H, W, 3)), col)
    # -- painted light: tops lit, undersides shaded, occlusion in the creases
    light = 0.82 + 0.24 * np.clip(nz, -1, 1)
    occ = 0.42 + 0.58 * np.clip(aov, 0, 1) ** 1.1
    occ = np.where(reg == R_GUM, 0.65 + 0.35 * occ, occ)   # (the open mouth kept red, not black, so the gape reads)
    keep = ((reg == R_EYE) | (reg == R_SHINE))[..., None]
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
LIFT = 0.55   # how high it hovers (its claws off the ground)

def clips(rig):
    poser = Poser(rig)
    from dragonkit import key_clip
    def wings(up, mid=0.0, spread=0.0, sweep=0.0, fold=0.0):
        """Both wings: the arm raised `up` degrees, the forearm bent up by mid, the fingers fanned by spread (and folded
        back toward the body by fold), the arm swept back by sweep."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'wing1.{s}'] = ([(Y_, -X * rad(up)), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(mid))], None)
            for i in range(4):
                k = (i - 1.5) / 1.5
                d[f'finger{i}.{s}'] = ([(Z_, X * rad(-spread * k + fold * (8 + 10 * i))),
                                         (Y_, X * rad(fold * (4 + 6 * i)))], None)
        return d
    def flap(ph, base, amp):
        """One beat: the arm leading, the forearm lagging, the fingers folding in on the upstroke (a bat's wing half
        closes as it comes up) and spread wide on the downstroke."""
        a = math.sin(ph); rising = max(0.0, math.cos(ph))
        return wings(base + amp * a, amp * 0.4 * math.sin(ph - 0.8), 6 * (1 - rising), -8 * rising, 1.6 * rising)
    def legs(swing, curl=0.0):
        d = {}
        for s in ('L', 'R'):
            d[f'thigh.{s}'] = ([(X_, rad(swing))], None)
            d[f'shin.{s}'] = ([(X_, rad(-swing * 0.5))], None)
            d[f'foot.{s}'] = ([(X_, rad(curl))], None)
        return d
    def body(pitch, y=0.0, z=0.0, roll=0.0):
        return merge({'root': ([], (0, y, LIFT + z))}, {'hips': ([(X_, rad(pitch)), (Y_, rad(roll))], None)})
    def head(pitch, yaw=0.0, jaw=0.0, ears=0.0):
        return {'neck': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5))], None),
                'head': ([(X_, rad(pitch * 0.5)), (Z_, rad(yaw * 0.5))], None),
                'jaw': ([(X_, rad(jaw))], None),
                'ear.L': ([(Y_, rad(-ears))], None), 'ear.R': ([(Y_, rad(ears))], None)}
    # Idle: hovering, two beats a loop; the body bobbing on each downstroke, the legs swinging, ears twitching,
    # the mouth working
    def idle(t):
        ph = TAU * 2 * t
        return merge(flap(ph, -4, 36), body(4 + 3 * math.sin(ph + 0.6), 0, 0.08 * math.sin(ph - 1.2)),
                     legs(8 * math.sin(ph - 2.0) + 6, 20), head(-4 + 4 * math.sin(ph + 0.5), 12 * math.sin(TAU * t),
                     4 * math.sin(TAU * t) ** 2, 6 * math.sin(TAU * 3 * t) * (t > 0.5)))
    key_clip(rig, 'Idle', 48, idle, poser)
    # Fly: leaning into it, two quick deep beats a loop, the legs trailing
    def fly(t):
        ph = TAU * 2 * t
        return merge(flap(ph, 6, 48), body(30 + 3 * math.sin(ph), 0, 0.06 * math.sin(ph - 1.2)),
                     legs(30 + 5 * math.sin(ph - 2.0), 30), head(-24, 0, 4, -8))
    key_clip(rig, 'Fly', 24, fly, poser)
    # Bite: rear back with the wings thrown high and the mouth gaping (to 42%), then the lunge: a downstroke driving it
    # forward, the head darting in and the jaw snapping shut on the blow at 50%; back to the hover
    def bite(t):
        wind = sm(t / 0.4) * (1 - sm((t - 0.42) / 0.1))
        strike = sm((t - 0.4) / 0.1) * (1 - sm((t - 0.62) / 0.36))
        hover = math.sin(TAU * t) * (1 - wind - strike) * 0.5
        w = wings(12 + 46 * wind - 50 * strike + 20 * hover, 16 * wind - 20 * strike, 10 * wind, -12 * wind + 8 * strike,
                  0.4 * wind)
        return merge(w, body(4 - 26 * wind + 30 * strike, 0.16 * wind - 0.42 * strike, 0.14 * wind - 0.1 * strike),
                     legs(6 - 20 * wind + 30 * strike, 20), head(-26 * wind + 30 * strike, 0, 4 + 22 * wind - 10 * strike,
                     -10 * wind))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Hit: knocked back in the air, the wings flung up, the head thrown back screeching
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(wings(12 + 30 * e, 10 * e, -6 * e, -6 * e, 0.3 * e), body(4 - 24 * e, 0.2 * e, 0.06 * e, 8 * e),
                     legs(6 + 18 * e, 20), head(-24 * e, 14 * e, 4 + 20 * e, 10 * e))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the beat fails, it drops out of the air onto its back and side, the wings falling open on the ground
    def death(t):
        k = sm(t / 0.5); k2 = sm((t - 0.25) / 0.55)
        fl = math.sin(TAU * 1.5 * t) * (1 - k)
        return merge(wings(12 + 26 * fl - 20 * k2, -10 * k2, 0, 10 * k2, 0.5 * k2 * (1 - k2) * 2),
                     body(4 - 70 * k2, 0.2 * k2, -(LIFT + 0.2) * k, 20 * k2),
                     legs(6 + 30 * k2, 40 * k2), head(30 * k2, 40 * k2, 4 + 18 * k2, -10 * k2))
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
rig = make_rig()
segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
tmp = bpy.data.materials.new('tmp')

# 1. The skin: body, head, mane, ears and nose leaf, all one surface
body = body_mesh()
ears = []
extra = []
for X in (1, -1):
    eo, eb, ed, ef = ear_mesh(X); extra.append(eo); ears.append((eb, ed, ef))
body = join([body] + extra, 'Bat_Body')
remesh(body, 0.0075, 3, 0.06)
jaw, mouth = jaw_mesh()
remesh(jaw, 0.006, 2, 0.25); remesh(mouth, 0.008, 2, 0.25)
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print('BODY tris', tris(body), 'jaw', tris(jaw), 'mouth', tris(mouth))

# 2. Weights: bone heat over the skin, with the jaw and the wings' hands kept out (the jaw's mesh rides the jaw; the
#    wings are their own meshes)
NODEF = [b for b in rig.data.bones if b.name == 'jaw' or b.name.startswith(('finger', 'wing2', 'root'))]
for b in NODEF: b.use_deform = False
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in NODEF: b.use_deform = True
if not body.vertex_groups: raise SystemExit('bone heat failed')
body.parent = None
for m in list(body.modifiers): body.modifiers.remove(m)
rigid(jaw, 'jaw'); rigid(mouth, 'jaw')

# 3. Painting coordinates on the skin: the mane, the bare skin (the ears' cupped fronts, the muzzle, the nose)
def body_par(co, n):
    co = V(co); n = V(n)
    rr = math.hypot(co.x, (co.y + 0.04) / 0.95)
    mane = min(1.0, max(0.0, (co.z - 0.68) / 0.06)) * min(1.0, max(0.0, (1.02 - co.z) / 0.08)) * min(1.0, max(0.0, (rr - 0.08) / 0.05))
    if co.z < 0.8 and co.y < -0.1 and abs(co.x) < 0.17:  # the bib down the chest
        mane = max(mane, min(1.0, max(0.0, (co.z - 0.6) / 0.06)))
    h = co - HB; f, u = h.dot(HF) / HS, h.dot(UP) / HS
    if f > 0.04 and u > -0.02: mane *= 0.2  # (the face stays the coat's colour)
    skin, deep = 0.0, 0.0
    for X, (eb, ed, ef) in zip((1, -1), ears):
        rel = co - eb; t = rel.dot(ed); off = rel - ed * t
        if 0.03 * HS < t < EAR['length'] * 1.05 and n.dot(ef) > 0.2 and off.length < EAR['width'] * 1.2:
            skin = max(skin, min(1.0, (n.dot(ef) - 0.2) * 4))
            deep = max(deep, 1 - min(1.0, abs(off.dot(ed.cross(ef).normalized())) / (EAR['width'] * 0.8)))
    if f > 0.2 and u < 0.07: skin = max(skin, min(1.0, (f - 0.2) / 0.03) * 0.35)  # the muzzle's front, bare and dusky
    dn = (co - NOSE).length
    if dn < 0.05 * HS: skin = 1.0; deep = max(deep, 0.75 - dn / (0.05 * HS) * 0.4)
    for X in (1, -1):  # the nostrils, dark
        if (co - (NOSE + (HF * 0.03 + V(0.024 * X, 0, 0) - UP * 0.004) * HS)).length < 0.014 * HS: deep = 1.0
    if f > 0.1 and u < 0.0 and n.dot(UP) < -0.3 and abs(h.x) < 0.07 * HS:            # the roof of the mouth
        return (R_GUM, 0, 0, 0.6)
    return (R_FUR, min(1.0, mane), skin, deep)
set_par(body, body_par)
JUP = (Matrix.Rotation(JAW_OPEN, 3, 'X') @ UP).normalized()
def jaw_par(co, n):
    co, n = V(co), V(n)
    f = (co - HINGE).dot(JD) / HS
    inner = n.dot(JUP) > 0.45 and abs(co.x) < 0.042 * HS and f < 0.15   # (a rim of lip all round the mouth's floor)
    return (R_GUM, 0, 0, 0.3) if inner else (R_FUR, 0.0, 0.35, 0.75)
set_par(jaw, jaw_par)
set_par(mouth, lambda co, n: (R_GUM, 0, 0, 1.0))

# 4. Bits: fangs, claws, eyes; placed on the skin by casting rays
def bvh_of(o):
    bm = bmesh.new(); bm.from_mesh(o.data); return BVHTree.FromBMesh(bm)
bvh, jbvh = bvh_of(body), bvh_of(jaw)
def cast(o, d, tree=None):
    hit, n, _, _ = (tree or bvh).ray_cast(V(o), V(d).normalized())
    return (hit, n) if hit is not None else None
bits = Part('bits', smooth=True)
def spike(region, root, tip, r, bone, bend=None, sides=8):
    b0 = len(bits.verts)
    cone(bits, root, tip, r, [bone], region=region, sides=sides, n=6, bend=bend)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
def ball(region, c, r, bone, sq=(1, 1, 1)):
    b0 = len(bits.verts)
    loft(bits, [c - V(0, 0, r * sq[2])] + [c + V(0, 0, r * sq[2] * math.cos(math.pi * (1 - k / 6))) for k in range(1, 6)] + [c + V(0, 0, r * sq[2])],
         [0] + [(r * sq[0] * math.sin(math.pi * k / 6), r * sq[1] * math.sin(math.pi * k / 6)) for k in range(1, 6)] + [0],
         region, [bone], sides=10, up=(0, -1, 0), cap0=False, cap1=False)
    for i in range(b0, len(bits.verts)): bits.fixed[i] = {bone: 1.0}
# upper fangs: two long ones at the front corners of the upper lip, and a short tooth beside each
for X in (1, -1):
    for (x, f, L, r) in ((0.036, 0.2, 0.085, 0.016), (0.056, 0.17, 0.045, 0.011)):
        h = cast(hp(f, x * X, -0.3), UP)
        if h:
            root = h[0] + UP * 0.02
            spike(R_TOOTH, root, root - UP * L * HS + HF * 0.012, r * HS, 'head', bend=-HF * 0.006)
    # lower fangs, rising from the jaw's tip
    for (f, x, L, r) in ((0.16, 0.032, 0.065, 0.014), (0.12, 0.046, 0.035, 0.01)):
        o = HINGE + JD * f * HS + V(x * X * HS, 0, 0)
        h = cast(o + JUP * 0.3, -JUP, jbvh)
        if h:
            root = h[0] - JUP * 0.015
            spike(R_TOOTH, root, root + JUP * L * HS + JD * 0.01, r * HS, 'jaw', bend=JD * 0.005)
# eyes: small, glossy black, deep under the brow, with a pinpoint of light
EYES = []
for X in (1, -1):
    aim = (HF * 0.85 + V(X * 0.5, 0, 0)).normalized()
    h = cast(hp(0.135, 0.058 * X, 0.045) + aim * 0.5, -aim)
    if h:
        c = h[0] - h[1] * 0.008
        ball(R_EYE, c, 0.024, 'head', (1.0, 1.0, 0.85)); EYES.append(c)
        ball(R_SHINE, c + (h[1] * 0.8 + UP * 0.4).normalized() * 0.017, 0.005, 'head')
# hind claws: three hooked claws on each foot, curling under
for X in (1, -1):
    L = [V(p[0] * X, p[1], p[2]) for p in P['leg']]
    for k in range(3):
        a = L[2].lerp(L[3], 0.55) + V((k - 1) * 0.02 * X, 0, -0.005)
        tip = a + V((k - 1) * 0.02 * X, -0.05, -0.05)
        spike(R_CLAW, a, tip, 0.012, f'foot.{"L" if X > 0 else "R"}', bend=V(0, -0.012, 0.01), sides=6)
bo = build_part(bits, rig, segs, tmp)
def bits_par(ob):
    # bits keep their own 'par' (along the claw) and 'reg' from the kit's loft: nothing to add
    return ob
print('BITS tris', tris(bo))

# 5. Wings: finger spars, a thumb claw at each wrist, membranes between (the kit's), thick enough not to vanish edge on
wobs = []
mem = Part('Membrane', smooth=True); spar = Part('Spars', smooth=True)
wing(mem, spar, P, None, grid=(7, 5), sag=0.3, spar_r=(0.032, 0.016))
for mirror in (False, True):
    wobs.append(build_part(mem, rig, segs, tmp, mirror, 0.016))
    wobs.append(build_part(spar, rig, segs, tmp, mirror, 0))
# the thumbs: a big hooked claw standing up off each wrist (the kit's thumb is a dragon's nub)
th = Part('Thumbs', smooth=True)
W1, W2 = V(P['wing'][1]), V(P['wing'][2])
cone(th, W2 - (W2 - W1).normalized() * 0.02, W2 + V(0.02, -0.07, 0.13), 0.028, ['wing2.L'], region=R_HORN, sides=8, n=6,
     bend=V(0, -0.05, 0.0))
for i in range(len(th.verts)): th.fixed[i] = {'wing2.L': 1.0}
for mirror in (False, True): wobs.append(build_part(th, rig, segs, tmp, mirror, 0))
print('WINGS tris', sum(tris(o) for o in wobs))

# 6. One mesh, one atlas
for o in [body, jaw, mouth]:
    for m in list(o.modifiers): o.modifiers.remove(m)
allp = join([body, jaw, mouth, bo] + wobs, 'Bat_Body')
for p in allp.data.polygons: p.use_smooth = True
RES = 1024
maps = bake_maps(allp, RES)
TEX = None
for key in ('bat', 'pallid', 'variant-a', 'variant-b'):
    col = paint(maps, PALETTES[key])
    img = save_png(col, f'{OUT}/{key if key == "bat" else "bat-" + key}_texture.png')
    if key == 'bat': TEX = img
TEX.pack()
mat = bpy.data.materials.new('bat'); mat.use_nodes = True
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
print('BAT triangles', tris(allp), 'bones', len(rig.data.bones))
clips(rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/bat.blend')
export(rig, [allp], f'{OUT}/bat.glb')
