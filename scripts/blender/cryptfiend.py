# Builds the crypt fiend, in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb on
# the models branch), the silithid reaver's road (silithid.py): the rig and its clips kept (renamed Cryptfiend_Idle,
# _Walk, _Attack, _Death, and a Cryptfiend_Hit made from the jump's crouch), its chibi mesh set aside (hidden, in
# `removed-original-parts`). KayKit has no spider body; the spider rig has eight limbs, a body, a thorax, an abdomen
# and an attack that lunges and lifts the front pair.
#
# The crypt fiend of Classic WoW (reference brief: mobs/cryptfiend/reference-brief.md on the models branch; one look
# across the census, its colours the only variety): a gaunt, hunched man's torso standing up out of a spider's body,
# six spindly legs wrapped in bands like a mummy's with pale bone plates at the knees and pale hooked feet, a great
# dark hairy abdomen bristling with quills behind, two pale curved horns rising off the back, the two arms (the
# spider's front pair, moved up to the shoulders) ending in long pale talons, and a long beetle-skull head with a dark
# crest of quills, mandibles and small glowing eyes. Purple bands, bone white, violet-black hair, an olive ribbed belly
# and a gold sash.
#
# One material: a 1024 px atlas of 8 x 4 swatches painted here from a palette, and the eyes as a second, glowing
# material (`cryptfiend_glow`). Two colour variants are written beside it as textures (teal and gold fiends).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/cryptfiend.py <Spider.glb> <out dir>
#
# Writes <out>/cryptfiend.glb, cryptfiend.blend and cryptfiend_texture.png (+ the variants' textures).
import bpy, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bugkit as K
from bugkit import V, Part, sweep, tube, ball, spike, leaf, lerp_w, rgb, ss, mix, paint, blotch
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
KEY, CLIP = 'cryptfiend', 'Cryptfiend'
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['SpiderArmature']
rig.name = f'{KEY}_rig'
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
RENAME = {'Spider_Idle': 'Idle', 'Spider_Walk': 'Walk', 'Spider_Attack': 'Attack', 'Spider_Jump': 'Jump', 'Spider_Death': 'Death'}
for a in bpy.data.actions:  # (the importer names them '<armature>|<clip>'; the game looks them up by clip name)
    n = a.name.split('|', 1)[1] if '|' in a.name else a.name
    a.name = f'{CLIP}_{RENAME[n]}' if n in RENAME else n

removed = bpy.data.collections.new('removed-original-parts'); bpy.context.scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in list(o.users_collection): c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = True; o.hide_viewport = True
removed.hide_render = True; removed.hide_viewport = True

# ---- The hit: the jump's crouch and back (the jump itself leaps two metres) ----
jump = bpy.data.actions[f'{CLIP}_Jump']
hit = jump.copy(); hit.name = f'{CLIP}_Hit'
for fc in hit.layers[0].strips[0].channelbags[0].fcurves:
    src = next(f for f in jump.layers[0].strips[0].channelbags[0].fcurves if f.data_path == fc.data_path and f.array_index == fc.array_index)
    v0, v4 = src.evaluate(0), src.evaluate(4)
    fc.keyframe_points.clear()
    for f, v in ((0, v0), (4, v4), (7, v0 + (v4 - v0) * 0.5), (12, v0)):
        fc.keyframe_points.insert(f, v)
bpy.data.actions.remove(jump)

# ---- The death: the spider's death rolls it onto its back, which would bury a torso standing two metres tall. The
# fiend's own: the body slumps forward and down to the ground, the six legs splaying out flat under it (each turned
# up at the hip by as much as the body drops), the arms and head folding part of the way the spider's do.
from mathutils import Quaternion
dth = bpy.data.actions[f'{CLIP}_Death']
fcs = dth.layers[0].strips[0].channelbags[0].fcurves
def bone_curves(bone, prop):
    return [next((f for f in fcs if f.data_path == f'pose.bones["{bone}"].{prop}' and f.array_index == i), None) for i in range(4 if prop == 'rotation_quaternion' else 3)]
END, SINK = 14, 0.6
def local_rot(bone, qw):
    R = (rig.matrix_world @ rig.data.bones[bone].matrix_local).to_quaternion()
    return R.inverted() @ qw @ R
Mb = rig.matrix_world @ rig.data.bones['Body'].matrix_local
TARGET = {'Body': local_rot('Body', Quaternion(V(1, 0, 0), math.radians(24)))}
for leg, (fl, fr_) in {'MidFrontLeg': ('MidFrontFoot.L', 'MidFrontFoot.R'), 'MidBackLeg': ('MidBackFoot.L', 'MidBackFoot.R'),
                       'BackLeg': ('BackFoot.L', 'BackFoot.R')}.items():
    for side, foot in (('L', fl), ('R', fr_)):
        hip = rig.matrix_world @ rig.data.bones[f'{leg}.{side}'].head_local
        tip = rig.matrix_world @ rig.data.bones[foot].head_local
        TARGET[f'{leg}.{side}'] = local_rot(f'{leg}.{side}', (tip - hip).rotation_difference(tip - hip + V(0, 0, SINK)))
DROP = Mb.inverted().to_3x3() @ V(0, 0, -SINK)
ease = lambda fr: (lambda t: t * t * (3 - 2 * t))(min(1, fr / END))
for b in rig.pose.bones:
    rot = bone_curves(b.name, 'rotation_quaternion')
    if None in rot: continue
    frames = sorted({round(k.co[0]) for f in rot for k in f.keyframe_points} | {0, 4, 8, 12, END})
    q0 = Quaternion([f.evaluate(0) for f in rot])
    out = []
    for fr in frames:
        q = Quaternion([f.evaluate(fr) for f in rot])
        if b.name in TARGET: q = q0 @ Quaternion((1, 0, 0, 0)).slerp(TARGET[b.name], ease(fr))
        elif b.name.startswith(('FrontLeg', 'Head', 'Abdomen')): q = q0.slerp(q, 0.6)
        else: q = q0
        out.append((fr, q))
    for i, f in enumerate(rot):
        f.keyframe_points.clear()
        for fr, q in out: f.keyframe_points.insert(fr, q[i])
loc = bone_curves('Body', 'location')
l0 = [f.evaluate(0) for f in loc]
for i, f in enumerate(loc):
    f.keyframe_points.clear()
    for fr in (0, 4, 8, 12, END, 25): f.keyframe_points.insert(fr, l0[i] + DROP[i] * ease(fr))
for f in fcs:  # (the feet's targets: left where they stand)
    if 'Foot' in f.data_path or 'Pole' in f.data_path:
        v = f.evaluate(0); f.keyframe_points.clear(); f.keyframe_points.insert(0, v)

def J(name): return rig.matrix_world @ rig.data.bones[name].head_local
J0 = {b.name: J(b.name) for b in rig.data.bones}

# ---- The skeleton: the walking legs drawn in a little; the front pair moved up to be arms ----
LEG_SCALE = {'MidFrontLeg': 0.86, 'MidBackLeg': 0.86, 'BackLeg': 0.9}
SHOULDER = {'L': V(0.58, -0.66, 2.62), 'R': V(-0.58, -0.66, 2.62)}
ARM = 0.72  # (the spider's front legs are long: the arms drawn in toward the shoulder)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
inv = rig.matrix_world.inverted()
for leg, s in LEG_SCALE.items():
    for side in 'LR':
        chain = [rig.data.edit_bones[f'{leg}{n}.{side}'] for n in ('', '2', '3')]
        hipw = rig.matrix_world @ chain[0].head
        Q = inv @ V(hipw.x, hipw.y, 0)
        for eb in chain:
            h, t = Q + (eb.head - Q) * s, Q + (eb.tail - Q) * s
            eb.use_connect = False; eb.head, eb.tail = h, t
for side in 'LR':  # (the arm chain carried up whole, so each bone keeps its direction; then turned below)
    chain = [rig.data.edit_bones[f'FrontLeg{n}.{side}'] for n in ('', '2', '3')]
    off = inv @ SHOULDER[side] - chain[0].head
    h0 = chain[0].head.copy()
    for eb in chain:
        eb.use_connect = False
        eb.head, eb.tail = h0 + off + (eb.head - h0) * ARM, h0 + off + (eb.tail - h0) * ARM
bpy.ops.object.mode_set(mode='OBJECT')

# The arms' rest pose turned (posed, then applied as the rest, so the clips' rotations act on them from the new
# pose): the upper arm down and forward from the shoulder, the forearm forward and up a little, the hand forward.
R3 = rig.matrix_world.to_3x3().normalized()
def aim(bone, child, want):
    pb = rig.pose.bones[bone]
    h, c = rig.matrix_world @ pb.head, rig.matrix_world @ rig.pose.bones[child].head
    q = (c - h).rotation_difference(want)
    qa = (R3.inverted() @ q.to_matrix() @ R3).to_4x4()
    T = Matrix.Translation(pb.head)
    pb.matrix = T @ qa @ T.inverted() @ pb.matrix
    bpy.context.view_layer.update()
rig.data.pose_position = 'POSE'
for side, sx in (('L', 1), ('R', -1)):
    aim(f'FrontLeg.{side}', f'FrontLeg2.{side}', V(sx * 0.4, -0.55, -1.0))
    aim(f'FrontLeg2.{side}', f'FrontLeg3.{side}', V(-sx * 0.15, -1.0, 0.1))
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

FEET = {'MidFrontLeg': ('MidFrontFoot.L', 'MidFrontFoot.R'), 'MidBackLeg': ('MidBackFoot.L', 'MidBackFoot.R'), 'BackLeg': ('BackFoot.L', 'BackFoot.R')}
def tip_of(leg, side):
    s = LEG_SCALE[leg]; h0 = J0[f'{leg}.{side}']; Q = V(h0.x, h0.y, 0)
    return Q + (J0[FEET[leg][0 if side == 'L' else 1]] - Q) * s

# ---- The atlas ----
(S_BAND, S_BONE, S_HAIR, S_QUILL, S_BELLY, S_HEAD, S_FACE, S_CLAW, S_SKIN, S_SASH, S_LOCK, S_FANG) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1), (1, 2), (1, 3)

def fiend(band, band_lt, bone, bone_dk, hair, belly, skin, sash, eye):
    return dict(band=band, band_lt=band_lt, bone=bone, bone_dk=bone_dk, hair=hair, belly=belly, skin=skin, sash=sash, eye=eye)
PALETTES = {
    # The commonest: the purple fiends (Crypt Fiend, Crawler, Slayer, Anok'suten): violet bands, bone-white plates
    # with a lilac shade, violet-black hair, an olive ribbed belly, a gold sash, green eyes.
    'main': fiend(rgb(118, 46, 160), rgb(196, 140, 226), rgb(236, 228, 240), rgb(126, 100, 150), rgb(42, 24, 58),
                  rgb(104, 124, 66), rgb(150, 110, 170), rgb(226, 176, 60), (0.55, 1.0, 0.35)),
    # variant-a: the teal fiends (Crypt Stalker, Overseer, Anub'shiah, Tomb Stalker).
    'variant-a': fiend(rgb(36, 140, 140), rgb(140, 224, 210), rgb(226, 236, 232), rgb(96, 124, 130), rgb(28, 34, 48),
                       rgb(100, 120, 70), rgb(120, 140, 150), rgb(226, 176, 60), (0.55, 1.0, 0.35)),
    # variant-b: the gold fiends (Crypt Horror).
    'variant-b': fiend(rgb(176, 132, 40), rgb(240, 204, 110), rgb(236, 226, 196), rgb(130, 110, 80), rgb(52, 36, 22),
                       rgb(110, 110, 60), rgb(160, 130, 90), rgb(150, 40, 40), (1.0, 0.7, 0.2)),
}

def paint_all(P):
    K.rng = np.random.default_rng(7)
    top = lambda u: 1 - abs(u - 0.5) * 2  # (the sweeps' UVs: u round from the belly (0, 1) to the top (0.5))
    def band(u, v):  # (mummy wrappings: broad bands round the limb, a dark crease between, a pale wrap every third)
        k = v * 9; f = k % 1; i = np.floor(k)
        col = mix(P['band'] * 0.55, P['band'], ss(0.0, 0.2, f) * ss(1.0, 0.8, f))
        col = mix(col, P['band_lt'], ((i % 3) == 1) * ss(0.25, 0.4, f) * ss(0.75, 0.6, f) * 0.85)
        col = col * (0.8 + 0.2 * ss(0.0, 0.5, top(u)))
        return col * blotch(amt=0.05)
    paint(S_BAND, band)
    def bone(u, v):  # (pale chitin: a lilac shade underneath and at the root, a bright edge on top, a dark point)
        t = top(u)
        col = mix(P['bone_dk'], P['bone'], ss(0.0, 0.55, t) * ss(0.0, 0.25, v))
        col = mix(col, rgb(255, 255, 255), ss(0.85, 1.0, t) * 0.4)
        col = mix(col, P['bone_dk'] * 0.6, ss(0.85, 1.0, v) * 0.6)
        return col * blotch(amt=0.04)
    paint(S_BONE, bone)
    def hair(u, v):  # (the abdomen's coat: long soft streaks running back, never fine enough to shimmer)
        t = top(u)
        streak = 0.5 + 0.5 * np.sin(u * 2 * math.pi * 9 + np.sin(v * 7) * 1.5)
        col = mix(P['hair'] * 0.6, P['hair'] * 1.5, streak * 0.6)
        col = mix(col, P['band'] * 0.6, ss(0.3, 0.0, t) * 0.5)  # (purple-tinged underneath)
        return col * blotch(amt=0.08)
    paint(S_HAIR, hair)
    paint(S_QUILL, lambda u, v: mix(P['hair'] * 1.2, P['hair'] * 2.6 + P['band'] * 0.25, ss(0.4, 1.0, v)))
    def belly(u, v):  # (the ribbed belly: olive plates, a dark crease between each)
        f = (v * 6) % 1
        col = P['belly'] * (0.5 + 0.5 * ss(0.0, 0.25, f) * ss(1.0, 0.7, f))
        col = mix(col, P['belly'] * 1.5, ss(0.4, 0.6, f) * ss(0.4, 0.8, top(u)) * 0.5)
        return col * blotch(amt=0.05)
    paint(S_BELLY, belly)
    def head(u, v):  # (the skull: bone white over the top, a violet stripe down the brow, shaded under)
        t = top(u)
        grey = rgb(108, 106, 116)  # (Steve 2026-12-16: the head grey, not white)
        col = mix(grey * 0.62, grey, ss(0.0, 0.5, t))
        col = mix(col, grey * 1.18, ss(0.8, 1.0, t) * 0.5)
        col = mix(col, P['band'], ss(0.05, 0.02, np.abs(u - 0.5)) * ss(0.15, 0.3, v) * ss(0.75, 0.6, v) * 0.8)
        return col * blotch(amt=0.04)
    paint(S_HEAD, head)
    def eye(u, v):  # (the eye domes: glossy black-violet, a painted highlight up and to one side, a dark rim)
        d = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2)
        col = mix(P['band'] * 0.35, P['hair'] * 0.25, ss(0.15, 0.42, d))
        return mix(col, rgb(235, 245, 230), ss(0.09, 0.03, np.sqrt((u - 0.4) ** 2 + (v - 0.66) ** 2)) * 0.8)
    paint(S_FACE, eye)
    paint(S_CLAW, lambda u, v: mix(P['bone'], P['bone_dk'] * 0.45, ss(0.35, 1.0, v)) + 0.08 * ss(0.15, 0.0, np.abs(u - 0.5)) * (1 - v))
    def skin(u, v):  # (the gaunt torso's skin: mauve, shaded under, a sheen over the top)
        t = top(u)
        col = mix(P['skin'] * 0.55, P['skin'], ss(0.0, 0.6, t))
        return mix(col, P['bone'], ss(0.85, 1.0, t) * 0.2) * blotch(amt=0.06)
    paint(S_SKIN, skin)
    def sash(u, v):
        f = (v * 3) % 1
        return mix(P['sash'] * 0.55, P['sash'], ss(0.0, 0.3, f) * ss(1.0, 0.7, f)) * (0.8 + 0.2 * ss(0.0, 0.5, top(u)))
    paint(S_SASH, sash)
    def lock(u, v):  # (a lock of hair: dark at the root, a violet sheen toward the tip, two soft streaks along it)
        streak = 0.5 + 0.5 * np.cos(u * 2 * math.pi * 3)
        col = mix(P['hair'] * 0.7, P['hair'] * 1.6 + P['band'] * 0.35, ss(0.15, 1.0, v))
        return col * (0.85 + 0.25 * streak) * blotch(amt=0.05)
    paint(S_LOCK, lock)
    def fang(u, v):  # (the hanging mandibles: the bands' colour, furred in soft streaks down their length, pale tips)
        streak = 0.5 + 0.5 * np.cos(u * 2 * math.pi * 4 + v * 3)
        col = mix(P['band'] * 0.6, P['band_lt'], ss(0.4, 1.0, streak) * 0.45) * (0.8 + 0.2 * ss(0.0, 0.5, top(u)))
        return mix(col, P['bone'] * 0.9, ss(0.82, 0.97, v)) * blotch(amt=0.05)
    paint(S_FANG, fang)

for vname in ('variant-a', 'variant-b'):
    paint_all(PALETTES[vname]); K.save_png(f'{KEY}_{vname}', f'{OUT}/{KEY}-{vname}_texture.png')
P = PALETTES['main']
paint_all(P)
img = K.save_png(f'{KEY}_texture', f'{OUT}/{KEY}_texture.png'); img.pack()
mat = K.material(KEY, img, rough=0.6)
glow = K.glow(f'{KEY}_glow', P['eye'], 0.7)
K.setup(rig, mat)

body, limbs, spk, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_limbs'), Part(f'{KEY}_spikes'), Part(f'{KEY}_eyes', glow)
BODY, ABD, HEAD = {'Body': 1}, {'Abdomen': 1}, {'Body': 1}  # (the head rides the body: the Head bone sits far behind it)
Z = V(0, 0, 1)

# ======== The spider body ========
CZ = 1.05
# The cephalothorax: low and broad between the legs' roots, under the torso.
sweep(body, S_HAIR, [V(0, y, CZ + dz) for y, dz in ((-0.6, -0.05), (-0.35, 0.02), (0.05, 0.05), (0.45, 0.02), (0.7, 0.05))],
      [0.3, 0.52, 0.6, 0.52, 0.3], [0.26, 0.4, 0.44, 0.38, 0.3], [0.2, 0.3, 0.34, 0.3, 0.2], BODY, sides=10)
# The abdomen: a great round dark bulb behind, rising a little toward its back, under a shaggy coat (below). (Steve
# 2026-12-16: the quills, the pale horns and every white spike threw it off: none now; then "add some hair back".)
ay = [0.25, 0.5, 0.9, 1.35, 1.8, 2.15, 2.35]
az = [CZ + 0.15, CZ + 0.25, CZ + 0.45, CZ + 0.55, CZ + 0.5, CZ + 0.35, CZ + 0.2]
sweep(body, S_HAIR, [V(0, y, z) for y, z in zip(ay, az)], [0.35, 0.6, 0.8, 0.86, 0.78, 0.52, 0.0],
      [0.32, 0.5, 0.7, 0.76, 0.66, 0.42, 0.0], [0.28, 0.42, 0.55, 0.58, 0.5, 0.32, 0.0],
      lambda t: lerp_w(BODY, ABD, min(1, t * 3)), sides=12)
# Its coat (Steve 2026-12-16: "add some hair back", as the reference's shaggy abdomen): broad, thick locks lying along
# the surface and drooping back and down, rows overlapping from the waist to the rump; flat locks, not spikes.
fur = Part(f'{KEY}_fur')
ARX, ARU = [0.35, 0.6, 0.8, 0.86, 0.78, 0.52, 0.0], [0.32, 0.5, 0.7, 0.76, 0.66, 0.42, 0.0]
def lock(part, root, n, d, L, broad, bones, droop=0.35, lift=0.5):
    """A lock of hair from root (on a surface of normal n) along d, standing off the surface by `lift` and curling
    down at the end (a bent clump, thick enough not to shimmer)."""
    d = (d - n * d.dot(n)).normalized()
    a = root - n * 0.04
    mid = root + d * (L * 0.5) + n * (L * lift * 0.6)
    tip = root + d * L + n * (L * lift * 0.7) - V(0, 0, L * droop)
    w = [broad * k for k in (0.75, 1.0, 0.85, 0.6, 0.3, 0.0)]
    pts = [a, a.lerp(mid, 0.5), mid, mid.lerp(tip, 0.4), mid.lerp(tip, 0.75), tip]
    up = n.cross(d)
    sweep(part, S_LOCK, pts, [x * 0.45 for x in w], w, w, bones, up=up, sides=5)
rf = np.random.default_rng(11)
for row, y in enumerate((0.42, 0.68, 0.94, 1.2, 1.46, 1.72, 1.98)):
    zc = float(np.interp(y, ay, az)); rx = float(np.interp(y, ay, ARX)); ru = float(np.interp(y, ay, ARU))
    for k in range(9):
        ang = math.radians(-100 + 200 * k / 8 + (rf.random() - 0.5) * 12 + (row % 2) * 11)
        n = V(math.sin(ang) / rx, 0, math.cos(ang) / ru).normalized()
        root = V(math.sin(ang) * rx * 0.97, y, zc + math.cos(ang) * ru * 0.97)
        side = V(math.sin(ang), 0, 0)
        top = math.cos(ang)  # (1 on the ridge: the longest, shaggiest locks stand there)
        lock(fur, root, n, V(0, 1, 0) + side * 0.3, 0.5 + 0.3 * top + 0.15 * rf.random(), 0.1 + 0.03 * rf.random(),
             lerp_w(BODY, ABD, min(1, (y - 0.25) / 0.8)), droop=0.2 + 0.25 * abs(math.sin(ang)), lift=0.35 + 0.4 * max(0, top))
# A tuft over the rump, hanging.
for sx in (-0.2, 0.0, 0.2):
    lock(fur, V(sx, 2.15, float(np.interp(2.15, ay, az)) + 0.3), V(0, 0.6, 0.8).normalized(), V(sx, 1, -0.4), 0.45, 0.16, ABD, droop=0.3)

# ======== The torso: gaunt, hunched forward, standing up out of the spider body ========
TP = [V(0, -0.25, CZ + 0.3), V(0, -0.38, CZ + 0.8), V(0, -0.52, CZ + 1.25), V(0, -0.64, CZ + 1.6), V(0, -0.7, CZ + 1.82)]
sweep(body, S_SKIN, TP, [0.34, 0.27, 0.4, 0.56, 0.4], [0.28, 0.24, 0.3, 0.36, 0.26], [0.28, 0.24, 0.3, 0.36, 0.26], BODY,
      up=V(0, -1, 0), sides=10)
# The ribbed belly down its front, and a gold sash round the waist.
sweep(body, S_BELLY, [V(0, -0.47, CZ + 0.35), V(0, -0.58, CZ + 0.7), V(0, -0.7, CZ + 1.1), V(0, -0.8, CZ + 1.32)],
      [0.2, 0.22, 0.27, 0.2], [0.08, 0.1, 0.1, 0.06], [0.02] * 4, BODY, up=V(0, -1, 0.3), sides=10)
sweep(body, S_SASH, [V(0, -0.3, CZ + 0.42), V(0, -0.33, CZ + 0.56)], [0.37, 0.35], [0.31, 0.3], [0.31, 0.3], BODY, sides=10, cap=False)
# Bone shoulders.
for sx in (-1, 1):
    sh = SHOULDER['L' if sx > 0 else 'R']
    ball(body, S_BONE, sh + V(sx * 0.02, 0.02, 0.08), (0.22, 0.24, 0.16), BODY, rings=5, sides=10)
# ======== The head: a long skull of its own on a neck, held up clear of the shoulders (Steve 2026-12-16: a distinct head) ========
NECK0, NECK1 = TP[4], V(0, -0.94, CZ + 2.2)
tube(body, S_SKIN, [NECK0, NECK0.lerp(NECK1, 0.5) + V(0, 0, 0.02), NECK1, NECK1 + V(0, -0.1, 0.24)], [0.21, 0.16, 0.15, 0.14], BODY, sides=8)  # (on up into the skull)
hd = Part(f'{KEY}_head')
# (Steve 2026-12-16: "improve the head and face design, check census": the census faces share a broad pale hood with a
# flat face, a cluster of big dark spider's eyes glowing green, a gem on the brow, and two long furred mandibles
# hanging down over the chest like a moustache.)
# The hood: a broad pale dome over the back of the head, ending in a flat face.
SK = [(-0.8, 2.3), (-0.86, 2.42), (-0.98, 2.47), (-1.1, 2.45), (-1.2, 2.36), (-1.26, 2.28), (-1.28, 2.27), (-1.285, 2.27)]
sweep(hd, S_HEAD, [V(0, y, CZ + z) for y, z in SK], [0.0, 0.22, 0.29, 0.31, 0.3, 0.27, 0.24, 0.0], [0.0, 0.14, 0.18, 0.18, 0.16, 0.13, 0.11, 0.0],
      [0.0, 0.14, 0.2, 0.24, 0.26, 0.25, 0.22, 0.0], HEAD, sides=12)
# The eyes: three pairs of dark glossy domes across the face (the biggest high in the middle), each with a green glow.
for sx in (-1, 1):
    for ex, ey, ez, er in ((0.085, -1.275, 2.32, 0.105), (0.2, -1.215, 2.27, 0.08), (0.07, -1.28, 2.19, 0.06)):
        ball(hd, S_FACE, V(sx * ex, ey, CZ + ez), (er, er * 0.7, er), HEAD, rings=5, sides=8)
        ball(eyes, S_FACE, V(sx * ex, ey - er * 0.5, CZ + ez + er * 0.05), (er * 0.32, er * 0.22, er * 0.32), HEAD)
ball(eyes, S_FACE, V(0, -1.25, CZ + 2.46), (0.045, 0.035, 0.045), HEAD)  # (the gem on the brow)
# A brow ridge over the eyes, and the hood's sides flaring down and out past the cheeks (the census heads' wide,
# six-sided outline from the front).
tube(hd, S_HEAD, [V(-0.27, -1.2, CZ + 2.36), V(-0.12, -1.29, CZ + 2.42), V(0, -1.3, CZ + 2.43), V(0.12, -1.29, CZ + 2.42), V(0.27, -1.2, CZ + 2.36)],
     [0.03, 0.045, 0.05, 0.045, 0.03], HEAD, sides=8)
for sx in (-1, 1):
    leaf(hd, S_HEAD, V(sx * 0.17, -1.04, CZ + 2.38), V(sx * 0.46, -1.08, CZ + 2.08), 0.24, 0.06, HEAD, V(0, -1, 0),
         profile=(0.8, 1.0, 1.0, 0.85, 0.55, 0.15), bulge=0.04, sides=6)
# The mandibles: two long, broad, furred chelicerae from under the face, hanging down over the chest and curling in.
for sx in (-1, 1):
    r0 = V(sx * 0.14, -1.22, CZ + 2.14)  # (rooted well inside the face's lower edge)
    pts = [r0, r0 + V(sx * 0.02, -0.06, -0.14), r0 + V(sx * 0.01, -0.08, -0.3), r0 + V(-sx * 0.01, -0.06, -0.46), r0 + V(-sx * 0.03, -0.01, -0.58)]
    sweep(hd, S_FANG, pts, [0.09, 0.1, 0.09, 0.065, 0.0], [0.055, 0.06, 0.055, 0.04, 0.0], [0.055, 0.06, 0.055, 0.04, 0.0], HEAD,
          up=V(0, -1, 0), sides=8)
# The mane (as the reference's): a crest of dark locks from the crown sweeping back and down the back of the neck.
mane = Part(f'{KEY}_mane')
for k in range(7):
    t = k / 6
    y = -1.14 + 0.36 * t
    zc = float(np.interp(y, [s_[0] for s_ in SK][::-1], [s_[1] for s_ in SK][::-1]))
    for sx in ((0,) if k % 2 == 0 else (-0.06, 0.06)):
        root = V(sx, y, CZ + zc + 0.13 - 0.05 * t)
        n = V(sx * 3, 0.3, 1).normalized()
        lock(mane, root, n, V(sx * 2, 1, 0.6 - 0.6 * t), 0.4 + 0.18 * t, 0.1 + 0.02 * t, HEAD, droop=0.12 + 0.2 * t, lift=0.6)
for part in (hd, eyes, mane):  # (the head drawn big, as WoW draws heads, grown about the top of the neck)
    part.verts = [NECK1 + (v - NECK1) * 1.35 for v in part.verts]

# ======== The six legs: wrapped, pale bone at the knees, pale hooked feet ========
for leg in ('MidFrontLeg', 'MidBackLeg', 'BackLeg'):
    for side in 'LR':
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J(b1), J(b2), J(b3), tip_of(leg, side)
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        root = V(hip.x * 0.8, hip.y, CZ - 0.02)
        dk = (knee - root).normalized()
        # (each segment rigid on its own bone, a ball over the joint: the spider's knees fold too far for a blended
        # ring, which pinches to nothing)
        tube(limbs, S_BAND, [root, root.lerp(knee, 0.5), knee], [0.15, 0.13, 0.12], W1, sides=8)
        tube(limbs, S_BAND, [knee, knee.lerp(ank, 0.5), ank], [0.12, 0.11, 0.1], W2, sides=8)
        ball(limbs, S_BAND, knee, 0.13, W2, rings=5, sides=8)
        ball(limbs, S_BAND, ank, 0.105, W3, rings=5, sides=8)
        # The knee: a rounded pale cap over the joint.
        ball(limbs, S_BONE, knee + V(0, 0, 0.04), (0.17, 0.17, 0.15), W1, rings=5, sides=8)
        # The foot: a long pale claw from the ankle to the ground.
        n = V(tip.x - ank.x, tip.y - ank.y, 0).normalized().cross(Z)
        leaf(limbs, S_CLAW, ank - (tip - ank).normalized() * 0.08, tip, 0.13, 0.09, W3, (tip - ank).normalized().cross(n),
             profile=(0.9, 1.0, 0.85, 0.6, 0.3, 0.0), sides=8)

# ======== The arms: wrapped, a pale plate on each forearm, three long talons ========
for side in 'LR':
    sx = 1 if side == 'L' else -1
    b1, b2, b3 = f'FrontLeg.{side}', f'FrontLeg2.{side}', f'FrontLeg3.{side}'
    sh, el, wr = J(b1), J(b2), J(b3)
    W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
    tube(limbs, S_BAND, [sh, sh.lerp(el, 0.5), el], [0.15, 0.13, 0.12], W1, sides=8)
    tube(limbs, S_BAND, [el, el.lerp(wr, 0.5), wr], [0.12, 0.11, 0.09], W2, sides=8)
    ball(limbs, S_BONE, el, 0.15, W2, rings=5, sides=8)
    d = (wr - el).normalized()
    leaf(limbs, S_BONE, el + d * 0.05, wr + d * 0.1, 0.17, 0.08, W2, V(sx, 0, 0.6), profile=(0.6, 1.0, 1.0, 0.85, 0.55, 0.2), sides=8)
    ball(limbs, S_SKIN, wr + d * 0.06, (0.11, 0.12, 0.09), W3, rings=5, sides=8)
    for k in (-1, 0, 1):  # (three talons fanned, hooked down at the points)
        dd = (d + V(sx * 0.0 + k * 0.25, 0, -0.15)).normalized()
        spike(spk, S_CLAW, wr + d * 0.12 + V(k * 0.05, 0, 0), dd, 0.62 - abs(k) * 0.1, 0.05, W3, bend=V(0, 0, -0.5), sides=5)

for k in range(4):  # (the mane runs on down the back of the neck to between the shoulders)
    t = k / 3
    root = NECK1.lerp(NECK0, t) + V(0, 0.12 + 0.06 * t, 0.02)
    lock(mane, root, V(0, 1, 0.3).normalized(), V(0, 0.8, -0.3 - 0.3 * t), 0.42, 0.12, BODY, droop=0.25, lift=0.4)
parts = [body.build(), hd.build(), limbs.build(subdiv=0), fur.build(subdiv=0), mane.build(subdiv=0), spk.build(subdiv=0), eyes.build(subdiv=0)]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts])

rig.data.pose_position = 'POSE'
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KEY}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KEY}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print(KEY.upper(), 'exported', f'{OUT}/{KEY}.glb', os.path.getsize(f'{OUT}/{KEY}.glb'))
