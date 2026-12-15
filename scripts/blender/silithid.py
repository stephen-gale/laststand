# Builds the silithids that walk, in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb
# on the models branch): its armature and all five clips kept (renamed <Key>_Idle, _Walk, _Attack, _Hit, _Death), its
# chibi mesh set aside (hidden, in `removed-original-parts`). KayKit has no insect; the spider rig has eight limbs
# with knees that arch above the body, a head, a thorax and an abdomen, and an attack that lifts the front pair.
#
# The silithids of Classic WoW (reference brief: mobs/silithid/reference-brief.md on the models branch), two of the
# family's three core forms (the third, the wasp, is silithid_wasp.py):
#   drone   the crawler (the old world's workers, drones, soldiers, defenders and hive sisters: the commonest form):
#           a low, plated body slung between eight long legs that arch high above it, every leg built of leaf-shaped
#           chitin plates with serrated edges and a spur past each joint, the last segment a long dark spike; a small
#           head down in front with hooked mandibles; a big banded abdomen behind; tiger-striped teal shell.
#   reaver  the reaver (reavers, ravagers, hive guards, ambushers, hive lords): a high humped shell, its two wing
#           covers parted over folded, spotted orange wings; the front pair two great serrated scythes; six thin dark
#           spear legs under chunky spiked thighs; a head low in front with big mandibles; crimson with black stripes.
#
# One material: a 1024 px atlas of 8 x 4 swatches painted here from a palette, and the eyes as a second, glowing
# material (`<key>_glow`). Two colour variants are written beside it as textures (other hives' colours). Smooth:
# every sweep is subdivided once; spikes and teeth are separate, unsubdivided parts.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/silithid.py <Spider.glb> <out dir> drone|reaver
#
# Writes <out>/<key>.glb, <key>.blend and <key>_texture.png (+ the variants' textures); key = silithid | silithidreaver.
import bpy, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bugkit as K
from bugkit import V, Part, sweep, tube, ball, spike, leaf, lerp_w, rgb, ss, mix, paint, spots, tiger, blotch
from mathutils import Vector, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT, FORM = args[0], args[1], args[2]
KEY = {'drone': 'silithid', 'reaver': 'silithidreaver'}[FORM]
CLIP = {'drone': 'Silithid', 'reaver': 'Reaver'}[FORM]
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
RENAME = {'Spider_Idle': 'Idle', 'Spider_Walk': 'Walk', 'Spider_Attack': 'Attack', 'Spider_Jump': 'Hit', 'Spider_Death': 'Death'}
for a in bpy.data.actions:  # (the importer names them '<armature>|<clip>'; the game looks them up by clip name)
    n = a.name.split('|', 1)[1] if '|' in a.name else a.name
    a.name = f'{CLIP}_{RENAME[n]}' if n in RENAME else n

removed = bpy.data.collections.new('removed-original-parts'); bpy.context.scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in list(o.users_collection): c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = True; o.hide_viewport = True
removed.hide_render = True; removed.hide_viewport = True

def J(name): return rig.matrix_world @ rig.data.bones[name].head_local
J0 = {b.name: J(b.name) for b in rig.data.bones}

# Leg chains shrunk toward the ground under their hips (uniformly, so every bone keeps its direction and the clips
# pose it the same way, only smaller): the spider's legs are longer than a silithid's.
LEG_SCALE = {'drone': {'FrontLeg': 0.66, 'MidFrontLeg': 0.62, 'MidBackLeg': 0.62, 'BackLeg': 0.64},
             'reaver': {'FrontLeg': 1.0, 'MidFrontLeg': 0.92, 'MidBackLeg': 0.92, 'BackLeg': 0.94}}[FORM]  # (Steve 2026-12-15: chunkier, shorter legs)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
inv = rig.matrix_world.inverted()
for leg, s in LEG_SCALE.items():
    if s == 1: continue
    for side in 'LR':
        chain = [rig.data.edit_bones[f'{leg}{n}.{side}'] for n in ('', '2', '3')]
        hipw = rig.matrix_world @ chain[0].head
        Q = inv @ V(hipw.x, hipw.y, 0)
        for eb in chain:
            h, t = Q + (eb.head - Q) * s, Q + (eb.tail - Q) * s
            eb.use_connect = False; eb.head, eb.tail = h, t
bpy.ops.object.mode_set(mode='OBJECT')

if FORM == 'reaver':
    # The reaver holds its scythes up like a mantis: the front legs' rest pose is turned (posed, then applied as the
    # rest, so the clips' rotations still act on them the same way, from the raised pose): the upper arm up and
    # forward from the shoulder, the forearm forward from the elbow.
    from mathutils import Matrix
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
        aim(f'FrontLeg.{side}', f'FrontLeg2.{side}', V(sx * 0.26, -0.5, 1.0))
        aim(f'FrontLeg2.{side}', f'FrontLeg3.{side}', V(sx * 0.12, -1.0, -0.12))
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()

FEET = {'FrontLeg': ('FrontFoot.L', 'FrontFoot2.R'), 'MidFrontLeg': ('MidFrontFoot.L', 'MidFrontFoot.R'),
        'MidBackLeg': ('MidBackFoot.L', 'MidBackFoot.R'), 'BackLeg': ('BackFoot.L', 'BackFoot.R')}
def tip_of(leg, side):
    s = LEG_SCALE[leg]; h0 = J0[f'{leg}.{side}']; Q = V(h0.x, h0.y, 0)
    return Q + (J0[FEET[leg][0 if side == 'L' else 1]] - Q) * s

# ---- The atlas ----
(S_SHELL, S_PLATE, S_ABD, S_LEAF, S_LEG, S_SPIKE, S_BELLY, S_HEAD, S_MAND, S_WING) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1)

def hive(base, light, dark, stripe, belly, eye, leg=None, spike=None, wing=rgb(240, 150, 60), wing_spot=rgb(60, 20, 20)):
    return dict(base=base, light=light, dark=dark, stripe=stripe, belly=belly, eye=eye, leg=leg if leg is not None else rgb(30, 24, 30),
                spike=spike if spike is not None else light, wing=wing, wing_spot=wing_spot)
PALETTES = {
    'drone': {
        # The burrower (Steve 2026-12-15: chunkier, like the old world's burrowers and tunnelers): an orange dome with
        # deep-blue flame markings, brown-orange legs, amber eyes.
        'main': hive(rgb(226, 128, 40), rgb(255, 214, 120), rgb(90, 40, 12), rgb(26, 50, 130), rgb(80, 50, 40), (1.0, 0.75, 0.2),
                     leg=rgb(40, 26, 20)),
        # variant-a: the teal hive (teal, black stripes).
        'variant-a': hive(rgb(40, 170, 175), rgb(170, 250, 235), rgb(12, 50, 62), rgb(10, 22, 30), rgb(70, 60, 60), (1.0, 0.55, 0.12)),
        # variant-b: the plum hive (violet-red, black stripes).
        'variant-b': hive(rgb(140, 48, 100), rgb(240, 140, 200), rgb(46, 12, 36), rgb(22, 8, 20), rgb(70, 40, 50), (0.4, 1.0, 0.5)),
    },
    'reaver': {
        # The crimson reavers and ravagers: crimson-magenta shell, black tiger stripes, pink edges; folded wings orange
        # with dark spots; green eyes.
        'main': hive(rgb(196, 40, 82), rgb(255, 150, 175), rgb(60, 8, 30), rgb(18, 6, 14), rgb(70, 30, 40), (0.5, 1.0, 0.25),
                     leg=rgb(26, 18, 24), spike=rgb(255, 190, 200)),
        # variant-a: the yellow hive of the jungle crater (yellow, black stripes, pale green wings).
        'variant-a': hive(rgb(230, 186, 30), rgb(255, 245, 150), rgb(90, 60, 8), rgb(26, 20, 6), rgb(80, 60, 30), (0.3, 0.9, 1.0),
                          wing=rgb(160, 240, 200), wing_spot=rgb(20, 70, 50)),
        # variant-b: the copper hive.
        'variant-b': hive(rgb(200, 104, 44), rgb(255, 196, 120), rgb(70, 26, 10), rgb(30, 12, 8), rgb(80, 50, 40), (1.0, 0.85, 0.2)),
    },
}[FORM]

def paint_all(P):
    K.rng = np.random.default_rng(7)
    top = lambda u: 1 - abs(u - 0.5) * 2  # (the sweeps' UVs: u round from the belly (0, 1) to the top (0.5))
    def shell(u, t):
        col = mix(P['dark'], P['base'], ss(0.0, 0.5, t)); return mix(col, P['light'], ss(0.75, 1.0, t) * 0.5)
    def carapace(u, v):
        t = top(u); col = shell(u, t)
        col = mix(col, P['stripe'], tiger(u, v, n=5, width=0.07, seed=3) * ss(0.25, 0.5, t) * 0.92)
        return col * blotch(amt=0.05)
    paint(S_SHELL, carapace)
    def plate(u, v):  # (an armour plate: a dark crease where the one ahead overlaps it, a pale rim behind)
        t = top(u); col = shell(u, t) * (0.6 + 0.4 * ss(0.0, 0.3, v))
        col = mix(col, P['light'], ss(0.8, 0.96, v) * ss(0.3, 0.7, t) * 0.6)
        col = mix(col, P['stripe'], tiger(u, v, n=2, width=0.12, seed=5, phase=0.1) * ss(0.3, 0.5, t) * 0.9)
        if FORM == 'drone':  # (the burrower's dome: a deep-blue stripe down the ridge, flames licking out from it)
            x = np.abs(u - 0.5)
            col = mix(col, P['stripe'], ss(0.045, 0.025, x) * 0.95)
            flame = ss(0.06, 0.02, np.abs(x - 0.05 - (1 - v) * 0.16 - 0.03 * np.sin(v * 9))) * ss(0.25, 0.05, x)
            col = mix(col, P['stripe'], flame * 0.9)
        return col * blotch(amt=0.05)
    paint(S_PLATE, plate)
    def abd(u, v):  # (the abdomen: banded, a dark crease between bands, tiger stripes over the top)
        t = top(u); col = shell(u, t)
        band = (v * 6) % 1
        col = col * (0.62 + 0.38 * ss(0.0, 0.18, band) * ss(1.0, 0.85, band))
        col = mix(col, P['stripe'], tiger(u, v, n=6, width=0.06, seed=9) * ss(0.2, 0.45, t) * 0.9)
        col = mix(col, P['belly'], ss(0.25, 0.0, t) * 0.7)
        return col * blotch(amt=0.05)
    paint(S_ABD, abd)
    def leafp(u, v):  # (a leg plate: u = 0 / 0.5 its edges, 0.25 / 0.75 its broad faces; v from root to point)
        t = 1 - abs(u - 0.5) * 2  # (1 at the upper edge, 0 at the lower)
        col = mix(P['dark'], P['base'], ss(0.0, 0.4, t))
        col = mix(col, P['light'], ss(0.8, 1.0, t) * 0.6)  # (a pale upper edge)
        col = mix(col, P['stripe'], ss(0.12, 0.0, t) * 0.7)  # (a dark lower edge)
        col = mix(col, P['stripe'], ss(0.06, 0.02, abs(v - 0.55 + (1 - t) * 0.12)) * ss(0.2, 0.5, t) * 0.75)  # (one slanting stripe)
        col = mix(col, P['dark'], ss(0.0, 0.12, 0.12 - v) * 0.6)  # (shadowed at the root)
        col = mix(col, P['stripe'], ss(0.82, 1.0, v) * 0.85)  # (a black point)
        return col * blotch(amt=0.04)
    paint(S_LEAF, leafp)
    def legp(u, v):
        col = mix(P['leg'] * 1.6, P['leg'], ss(0.2, 0.9, v))
        return col + (P['light'] - P['leg'])[None, None] * ss(0.6, 1.0, np.cos((u - 0.5) * math.pi * 2)) * 0.18
    paint(S_LEG, legp)
    paint(S_SPIKE, lambda u, v: mix(P['spike'], P['stripe'], ss(0.3, 0.9, v)) + 0.1 * ss(0.12, 0.0, abs(u - 0.5)) * (1 - v))
    paint(S_BELLY, lambda u, v: mix(P['belly'] * 0.6, P['belly'], ss(0.0, 0.5, v)) * blotch(amt=0.05))
    def head(u, v):
        t = top(u); col = shell(u, t) * (0.75 + 0.25 * ss(0.0, 0.4, v))
        col = mix(col, P['stripe'], ss(0.05, 0.02, abs(u - 0.5)) * ss(0.1, 0.3, v) * 0.85)  # (a dark line down the brow)
        return col * blotch(amt=0.04)
    paint(S_HEAD, head)
    paint(S_MAND, lambda u, v: mix(P['base'] * 0.7 + P['light'] * 0.3, P['stripe'], ss(0.35, 0.85, v)))
    def wing(u, v):
        col = mix(P['wing'], P['wing'] * 0.55 + rgb(255, 255, 255) * 0.45, ss(0.6, 1.0, v))
        col = mix(col, P['wing_spot'], spots(u, v, 26, 0.05, 0.1, seed=4) * ss(0.15, 0.35, v) * 0.85)
        return col
    paint(S_WING, wing)

for vname in ('variant-a', 'variant-b'):
    paint_all(PALETTES[vname]); K.save_png(f'{KEY}_{vname}', f'{OUT}/{KEY}-{vname}_texture.png')
P = PALETTES['main']
paint_all(P)
img = K.save_png(f'{KEY}_texture', f'{OUT}/{KEY}_texture.png'); img.pack()
mat = K.material(KEY, img)
glow = K.glow(f'{KEY}_glow', P['eye'], 0.7)
K.setup(rig, mat)

body, legs, spk, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_legs'), Part(f'{KEY}_spikes'), Part(f'{KEY}_eyes', glow)
HEAD, THX, ABD, BODY = {'Head': 1}, {'Thorax': 1}, {'Abdomen': 1}, {'Body': 1}
Z = V(0, 0, 1)

def leg_plane(hip, tip):
    """The vertical plane a leg lies in: returns its normal (horizontal, across the leg)."""
    r = V(tip.x - hip.x, tip.y - hip.y, 0).normalized()
    return r.cross(Z).normalized()

def serrate(a, b, U, n, L, r, bones, edge=0.2):
    """A row of short spikes along a plate's edge (`edge` out from its middle on the side U), raking toward b."""
    d = (b - a).normalized()
    for k in range(n):
        t = 0.25 + 0.5 * k / max(1, n - 1)
        w = math.sin(math.pi * (0.15 + 0.7 * t))  # (the plate is narrower toward its ends)
        spike(spk, S_SPIKE, a.lerp(b, t) + U * edge * w * 0.75, U + d * 0.9, L, r, bones, sides=5)

# ======== The body ========
if FORM == 'drone':
    # The burrower: one great domed shell of overlapping bands over everything, like a pill bug's, from a lip over the
    # head to a rounded rump; the head tucked under the front, chunky plated legs out from under its rim.
    CZ = 0.9
    sweep(body, S_BELLY, [V(0, y, CZ - 0.05) for y in (-0.8, -0.4, 0.2, 0.8, 1.3)], [0.4, 0.62, 0.68, 0.6, 0.3], [0.3] * 5,
          [0.22, 0.3, 0.32, 0.28, 0.16], lambda t: lerp_w(THX, ABD, t * 2), sides=12)
    BANDS = [(-0.95, -0.4, 0.78, 0.62), (-0.52, 0.06, 0.92, 0.82), (-0.06, 0.52, 0.98, 0.9), (0.4, 0.98, 0.94, 0.86), (0.86, 1.4, 0.82, 0.72), (1.28, 1.7, 0.6, 0.5)]
    for i, (y0, y1, w, h) in enumerate(BANDS):
        t0 = i / len(BANDS)
        ys = [y0, y0 + 0.06, (y0 + y1) / 2, y1 - 0.04, y1]
        zz = CZ + 0.02 - abs(i - 2.3) * 0.03
        sweep(body, S_PLATE, [V(0, y, zz) for y in ys], [w * 0.86, w * 0.95, w, w * 0.98, w * 0.9], [h * 0.82, h * 0.95, h, h * 0.97, h * 0.88],
              [0.12, 0.16, 0.18, 0.16, 0.12], lambda t, a=t0: lerp_w(HEAD if a < 0.2 else THX, ABD, max(0, a + t / len(BANDS) - 0.3) * 1.6), sides=14, cap=False)
        # A short blunt spike either side of each band's crest, and one on the ridge.
        for sx in (-1, 1):
            spike(spk, S_SPIKE, V(sx * w * 0.55, (y0 + y1) / 2, zz + h * 0.78), V(sx * 0.5, 0.4, 1), 0.16, 0.06, lerp_w(THX, ABD, t0 * 1.6))
    # The rump: the last band's end closed by a rounded plate.
    ball(body, S_PLATE, V(0, 1.58, CZ + 0.12), (0.5, 0.26, 0.44), ABD, rings=6, sides=12)
    # The head: blunt, tucked under the front lip, with glowing eyes and hooked mandibles.
    hy = [-0.75, -0.95, -1.1, -1.2]
    sweep(body, S_HEAD, [V(0, y, CZ - 0.1 - 0.06 * i) for i, y in enumerate(hy)], [0.36, 0.4, 0.32, 0.0], [0.24, 0.24, 0.16, 0.0],
          [0.2, 0.2, 0.14, 0.0], HEAD, sides=10)
    for sx in (-1, 1):
        ball(eyes, S_HEAD, V(sx * 0.24, -1.0, CZ + 0.02), (0.07, 0.08, 0.06), HEAD)
        r0 = V(sx * 0.2, -1.08, CZ - 0.26)
        tube(body, S_MAND, [r0, r0 + V(sx * 0.06, -0.2, -0.06), r0 + V(sx * 0.02, -0.36, -0.14), r0 + V(-sx * 0.1, -0.44, -0.2), r0 + V(-sx * 0.18, -0.46, -0.22)],
             [0.1, 0.09, 0.07, 0.04, 0], HEAD, sides=8)
else:
    CZ = 1.45  # (the ambusher stands high on long legs, Steve 2026-12-15: more nimble)
    # The forebody: a raised armoured dome over the hips, its front lip jutting over the head.
    ys = [-0.86, -0.7, -0.4, -0.05, 0.25, 0.4]
    zs = [CZ - 0.05, CZ + 0.02, CZ + 0.1, CZ + 0.14, CZ + 0.12, CZ + 0.1]
    sweep(body, S_SHELL, [V(0, y, z) for y, z in zip(ys, zs)], [0.4, 0.58, 0.7, 0.72, 0.64, 0.4],
          [0.26, 0.42, 0.56, 0.6, 0.52, 0.3], [0.2, 0.3, 0.38, 0.4, 0.36, 0.22], lambda t: lerp_w(HEAD, THX, t * 2), sides=14)
    sweep(body, S_BELLY, [V(0, y, CZ - 0.3) for y in (-0.6, -0.2, 0.3, 0.9, 1.4)], [0.25, 0.48, 0.5, 0.42, 0.2], [0.06] * 5,
          [0.14, 0.2, 0.22, 0.18, 0.1], lambda t: lerp_w(THX, ABD, t * 2), sides=10)
    # The abdomen under the wing covers, banded, its end showing behind them with a sting.
    ay = [0.2, 0.5, 0.9, 1.3, 1.7, 2.0, 2.22]
    az = [CZ, CZ + 0.12, CZ + 0.3, CZ + 0.42, CZ + 0.44, CZ + 0.36, CZ + 0.26]
    sweep(body, S_ABD, [V(0, y, z) for y, z in zip(ay, az)], [0.4, 0.6, 0.72, 0.72, 0.6, 0.4, 0.0],
          [0.34, 0.5, 0.58, 0.56, 0.46, 0.3, 0.0], [0.3, 0.42, 0.48, 0.46, 0.38, 0.24, 0.0], lambda t: lerp_w(THX, ABD, t * 3), sides=14)
    spike(spk, S_SPIKE, V(0, 2.16, CZ + 0.28), V(0, 1, -0.5), 0.45, 0.09, ABD, bend=V(0, 0, -0.3))
    # The wing covers: two great humped shells from the forebody's back over the abdomen, parted a little behind.
    for sx in (-1, 1):
        # (Steve 2026-12-15: pointed at the top, more triangular: the covers lean in to an A-frame and rise in a straight
        # slope to a narrow apex over the hips, then fall steeply behind.)
        # Each cover is one broad triangular plate standing on the back, apex over the hips, leaning in to its twin.
        AP = V(sx * 0.05, 1.05, CZ + 1.95)
        leaf(body, S_PLATE, V(sx * 0.52, 0.85, CZ + 0.3), AP, 1.0, 0.16, lambda t: lerp_w(THX, ABD, 0.3 + t * 0.4),
             V(0, 1, 0), profile=(1.0, 0.86, 0.68, 0.48, 0.26, 0.0), sides=10)
        # The folded wing between the covers: a long spotted leaf from the shoulder back past the covers' end.
        leaf(body, S_WING, V(sx * 0.1, 0.1, CZ + 0.62), V(sx * 0.2, 2.15, CZ + 0.72), 0.2, 0.035, lambda t: lerp_w(THX, ABD, t * 2),
             V(sx, 0, 0.3), profile=(0.3, 0.8, 1.0, 1.0, 0.85, 0.0), sides=8)
        # A row of spikes up each cover's front edge.
        for k, t in enumerate((0.3, 0.52, 0.74)):
            pt = V(sx * (0.58 - 0.5 * t), -0.15 + 1.2 * t, CZ + 0.32 + 1.6 * t)
            spike(spk, S_SPIKE, pt, V(sx * 0.7, -0.6, 0.5), 0.2, 0.06, lerp_w(THX, ABD, 0.3 + k * 0.2))
    # The apex: one tall horn of chitin where the covers meet, raking up and back, so the top ends in a point.
    spike(spk, S_SPIKE, V(0, 1.05, CZ + 1.85), V(0, 0.2, 1), 0.5, 0.12, lerp_w(THX, ABD, 0.7))
    # A crest of three spikes over the forebody, raking back.
    for k, y in enumerate((-0.55, -0.3, -0.05)):
        spike(spk, S_SPIKE, V(0, y, CZ + 0.62 + 0.04 * k), V(0, 0.7, 1), 0.3 + 0.04 * k, 0.07, lerp_w(HEAD, THX, 0.4 + 0.3 * k))
    # The head: low in front, under the dome's lip; a dark face, glowing eyes, big hooked mandibles.
    hy = [-0.7, -0.88, -1.06, -1.2, -1.28]
    sweep(body, S_HEAD, [V(0, y, CZ - 0.18 - 0.1 * i) for i, y in enumerate(hy)], [0.3, 0.36, 0.34, 0.24, 0.0], [0.26, 0.28, 0.22, 0.14, 0.0],
          [0.2, 0.22, 0.18, 0.12, 0.0], HEAD, sides=10)
    for sx in (-1, 1):
        ball(eyes, S_HEAD, V(sx * 0.22, -1.0, CZ - 0.12), (0.08, 0.09, 0.07), HEAD)
        r0 = V(sx * 0.22, -1.12, CZ - 0.48)
        tube(body, S_MAND, [r0, r0 + V(sx * 0.1, -0.22, -0.06), r0 + V(sx * 0.06, -0.46, -0.16), r0 + V(-sx * 0.1, -0.6, -0.24), r0 + V(-sx * 0.24, -0.62, -0.26)],
             [0.1, 0.09, 0.07, 0.04, 0], HEAD, sides=8)

# ======== The legs ========
WALK = ['MidFrontLeg', 'MidBackLeg', 'BackLeg'] + (['FrontLeg'] if FORM == 'drone' else [])
for leg in WALK:
    for side in 'LR':
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J(b1), J(b2), J(b3), tip_of(leg, side)
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        n = leg_plane(hip, tip)
        root = V(hip.x * 0.75, hip.y, hip.z + (CZ - 0.95) * 0.6 + 0.2)
        up_of = lambda a, b: (b - a).normalized().cross(n)  # (in the leg's plane, across the segment: its "up" edge)
        if FORM == 'drone':
            # Three leaf plates, each pointed at its far end and spurred past the joint; joints dark knobs.
            U1 = up_of(root, knee)
            if U1.z < 0: U1 = -U1
            leaf(legs, S_LEAF, root, knee + (knee - root).normalized() * 0.18, 0.28, 0.15, [W1] * 5 + [lerp_w(W1, W2, 0.5)], U1)
            U2 = up_of(knee, ank)
            if U2.z < 0: U2 = -U2
            leaf(legs, S_LEAF, knee - (ank - knee).normalized() * 0.08, ank + (ank - knee).normalized() * 0.3, 0.38, 0.16,
                 [lerp_w(W1, W2, 0.5), W2, W2, W2, W2, W3], U2, profile=(0.5, 0.92, 1.0, 0.85, 0.55, 0.0), bulge=0.08)
            serrate(knee, ank, U2, 3, 0.22, 0.06, W2, edge=0.38)
            ball(legs, S_LEG, knee, 0.17, lerp_w(W1, W2, 0.5), rings=5, sides=8)
            ball(legs, S_LEG, ank, 0.15, lerp_w(W2, W3, 0.5), rings=5, sides=8)
            U3 = up_of(ank, tip)
            leaf(legs, S_LEAF, ank, tip, 0.22, 0.13, W3, U3, profile=(0.8, 1.0, 0.85, 0.6, 0.32, 0.0))
        else:
            # (Steve 2026-12-15: chunkier, less like a spider's.) Broad crimson chitin plates like the burrower's, longer:
            # a spiked thigh, a serrated shin bulging out, a pointed foot plate; dark knobbed joints.
            U1 = up_of(root, knee)
            if U1.z < 0: U1 = -U1
            leaf(legs, S_LEAF, root, knee + (knee - root).normalized() * 0.16, 0.3, 0.16, [W1] * 5 + [lerp_w(W1, W2, 0.5)], U1,
                 profile=(0.7, 1.0, 1.0, 0.85, 0.55, 0.0))
            serrate(root, knee, U1, 2, 0.18, 0.06, W1, edge=0.3)
            U2 = up_of(knee, ank)
            if U2.z < 0: U2 = -U2
            leaf(legs, S_LEAF, knee - (ank - knee).normalized() * 0.08, ank + (ank - knee).normalized() * 0.26, 0.3, 0.15,
                 [lerp_w(W1, W2, 0.5), W2, W2, W2, W2, W3], U2, profile=(0.55, 0.95, 1.0, 0.85, 0.55, 0.0), bulge=0.08)
            serrate(knee, ank, U2, 3, 0.2, 0.06, W2, edge=0.3)
            ball(legs, S_LEG, knee, 0.17, lerp_w(W1, W2, 0.5), rings=5, sides=8)
            ball(legs, S_LEG, ank, 0.15, lerp_w(W2, W3, 0.5), rings=5, sides=8)
            U3 = up_of(ank, tip)
            leaf(legs, S_LEAF, ank, tip, 0.2, 0.12, W3, U3, profile=(0.8, 1.0, 0.85, 0.6, 0.32, 0.0))

# ======== The reaver's scythes (on the front legs: the attack lifts them and swings them down) ========
if FORM == 'reaver':
    for side in 'LR':
        sx = 1 if side == 'L' else -1
        b1, b2, b3 = f'FrontLeg.{side}', f'FrontLeg2.{side}', f'FrontLeg3.{side}'
        hip, knee, ank = J(b1), J(b2), J(b3)
        tip = ank + V(sx * 0.05, -0.5, -1.0).normalized() * 1.4
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        n = leg_plane(hip, ank)
        root = V(hip.x * 0.7, hip.y - 0.1, CZ - 0.05)
        # The upper arm: thick, plated, up from the shoulder to the elbow.
        U1 = (knee - root).normalized().cross(n)
        if U1.z < 0: U1 = -U1
        leaf(legs, S_LEAF, root, knee + (knee - root).normalized() * 0.2, 0.36, 0.26, [W1] * 5 + [lerp_w(W1, W2, 0.5)], U1,
             profile=(0.75, 1.0, 1.0, 0.9, 0.6, 0.0))
        ball(legs, S_LEG, knee, 0.16, lerp_w(W1, W2, 0.5), rings=6, sides=10)
        # The forearm: a broad blade from the elbow to the wrist, its cutting edge underneath, serrated.
        U2 = (ank - knee).normalized().cross(n)
        if U2.z < 0: U2 = -U2
        leaf(legs, S_LEAF, knee - (ank - knee).normalized() * 0.1, ank + (ank - knee).normalized() * 0.1, 0.38, 0.2,
             [lerp_w(W1, W2, 0.5), W2, W2, W2, W2, lerp_w(W2, W3, 0.5)], U2, profile=(0.6, 0.95, 1.0, 1.0, 0.8, 0.3), bulge=0.1)
        serrate(knee, ank, -U2, 4, 0.16, 0.045, W2, edge=0.32)
        spike(spk, S_SPIKE, knee + U2 * 0.15, U2 + (knee - root).normalized() * 0.6, 0.3, 0.07, W2)
        ball(legs, S_LEG, ank, 0.12, lerp_w(W2, W3, 0.5), rings=5, sides=8)
        # The scythe: a long curved blade from the wrist, sweeping forward and down to its point, its inner edge toothed.
        d3 = (tip - ank)
        U3 = d3.normalized().cross(n)
        if U3.dot(V(0, -1, 0)) < 0: U3 = -U3
        pts, _ = leaf(legs, S_LEAF, ank - d3.normalized() * 0.1, tip, 0.34, 0.1, W3, U3,
                      profile=(0.7, 1.0, 1.0, 0.85, 0.5, 0.0), bulge=0.42, sides=8)
        for k in range(4):
            t = 0.2 + 0.17 * k
            i0 = t * (len(pts) - 1); a_ = int(i0)
            p = pts[a_].lerp(pts[a_ + 1], i0 - a_)
            spike(spk, S_SPIKE, p - U3 * 0.22, -U3 + d3.normalized() * 0.6, 0.18, 0.045, W3, sides=5)

parts = [body.build(), legs.build(), spk.build(subdiv=0), eyes.build(subdiv=0)]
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
