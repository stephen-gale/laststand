# The playable races: the heroes (the Knight, the Archer on KayKit's Rogue, her hooded head, and the Mage) rebuilt as
# another race, on the same rig, with every clip, every mesh name and every weapon kept (so the game dresses them,
# hangs gear on their hands and plays their animations just as it does the human ones; gearLook.ts).
#
# A race is three things, done in this order on the rig in its rest pose:
#   1. the body: bone lengths (a dwarf's legs shortened, the hips lowered to match, as dwarf.py does) and the shared
#      body (scripts/blender/body.py) run with the race's own girth (a dwarf broad, the Deathless gaunt);
#   2. new parts on the head, in KayKit's head units before the head is reshaped (a dwarf's beard and braids, the night
#      elves' long swept ears; the Deathless keep a human face), so the shared head warps them with the face;
#   3. the shared head (scripts/blender/head.py) with the race's numbers, and the head's swatches repainted (skin, hair,
#      eyes; glowing eyes moved to a `<race>_glow` material the game keeps lit).
# A race whose face isn't a human's (`own_head`: the orcs) skips 2 and 3: KayKit's head mesh is emptied and the race's
# own head (the one its enemy version wears, e.g. scripts/blender/orchead.py) built into it, so the game still finds it
# by name. A race may also stand hunched (`hunch`: spine, chest and head bent, made the rest pose, so every clip plays
# that way, as the mobs do), and grow its forearms and hands (`grow`).
# Armour is fitted later from the reshaped body (the gear overhaul's shells are copied from the body meshes), so
# nothing here is armour.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/race.py <KayKit Adventurers dir> <out dir> <dwarf|nightelf|deathless|orc|troll|gnome|tauren> [Knight Rogue Rogue_Hooded Mage]
#
# Writes <out>/<name>_<race>/<name>_<race>.glb (lower case, e.g. knight_dwarf) for each, with every clip
# (scripts/build-models.mjs keeps the game's), and a .blend beside it. scripts/blender/render.py renders them.
import bpy, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
import orchead
import trollhead
import taurenhead
from gnollkit import V, rgb, ss, mix, tube, ball, blade_geo
from body import slim_body, BODY
from head import ground_head, HEAD

# Atlas swatches (KayKit's 8 x 4 atlas, (row, column), row 0 the top): the head's own, and row 3, free in all four.
S_SKIN, S_HAIR, S_EYES = (0, 0), (0, 1), (0, 2)
S_BEARD, S_BRAID, S_BRASS, S_EAR, S_BONE, S_GUM, S_TEETH = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6)
HB = {'head': 1.0}
S_OWN, S_OWN_EYE = (3, 0), (3, 7)  # (an own-head race: its head's loft on the beard's swatch, its eyes on the free one)

# Each race: its body, its head, its colours. `female` is the Rogue and the Mage (KayKit's women), `male` the Knight.
RACES = {
    'dwarf': dict(
        leg=0.66,                                            # the legs' length, as a share of a human's
        body=dict(BODY, torso=(1.02, 0.98), limbs=0.95, hands=1.0),
        head=dict(HEAD, width=0.95, jaw=0.96, ear=0.72, nose=(1.2, 1.1, 1.12)),
        skin=(rgb(150, 92, 66), rgb(246, 196, 164)),       # ruddy, weathered
        hair=(rgb(70, 30, 12), rgb(178, 92, 42)),           # auburn
        brass=(rgb(110, 70, 26), rgb(240, 196, 100)),
        glow=None,
    ),
    'nightelf': dict(
        leg=1.0,
        body=dict(BODY, torso=(0.66, 0.72), limbs=0.68),
        head=dict(HEAD, lower=1.14, width=0.84, jaw=0.72, ear=0.8),
        skin=(rgb(92, 66, 150), rgb(196, 168, 236)),       # violet
        hair=(rgb(14, 66, 104), rgb(84, 206, 206)),         # teal
        glow=('nightelf_glow', (0.82, 0.9, 1.0), 2.0),      # silver eyes
    ),
    'orc': dict(
        leg=1.0,
        body=dict(BODY, torso=(0.9, 0.86), limbs=0.88, hands=1.0),          # (bulk is an orc's look)
        body_f=dict(BODY, torso=(0.76, 0.8), limbs=0.76, hands=0.88),
        grow=dict(lowerarm=1.2, upperarm=1.08, hand=1.15), grow_f=dict(lowerarm=1.06, hand=1.05),
        hunch=dict(spine=7, chest=7, head=-14), hunch_f=dict(spine=3, chest=3, head=-6),
        own_head=('orc', 1.55),                                              # (KayKit-sized: the game shrinks heroes' heads)
        helm=(0.8, 0.03, -0.03),                            # the helmet or hat: its size, moved forward, up
        skin=(rgb(52, 80, 34), rgb(176, 206, 116)),        # green
        skin_m=rgb(108, 146, 60),
        hair=(rgb(14, 12, 14), rgb(104, 98, 108)),          # black
        brass=(rgb(86, 14, 12), rgb(226, 90, 64)),          # (the topknot's band: red leather)
        eye=(rgb(255, 196, 60), rgb(200, 60, 10)),          # amber
        glow=None,
    ),
    'gnome': dict(
        leg=0.5,                                             # (shorter than a dwarf's)
        body=dict(BODY, torso=(0.76, 0.8), limbs=0.74, hands=0.95),
        stretch=dict(upperarm=0.82, lowerarm=0.84, hand=1.0), stretch_f=dict(upperarm=0.82, lowerarm=0.84, hand=1.0),
        head=dict(HEAD, scale=1.1, width=0.94, jaw=0.8, lower=1.0, cranium=0.86, nose=(1.75, 1.3, 1.8), ear=0.5, eye=(0.95, 0.95)),
        helm=(1.33, 0.04, 0.0),                             # (the helm grows with the big head, clear of the brows)
        skin=(rgb(170, 110, 92), rgb(255, 222, 204)),      # rosy, pale
        hair=(rgb(150, 30, 90), rgb(255, 130, 200)),        # bright pink
        brass=(rgb(110, 70, 26), rgb(240, 196, 100)),
        glow=None,
    ),
    'tauren': dict(                                          # (the cattle-folk; their name is Steve's to pick)
        leg=1.0,
        body=dict(BODY, torso=(1.08, 1.04), limbs=1.0, hands=1.1),          # (not slimmed: the biggest of the brutes)
        body_f=dict(BODY, torso=(0.9, 0.92), limbs=0.88, hands=1.0),
        grow=dict(lowerarm=1.25, upperarm=1.15, hand=1.25), grow_f=dict(lowerarm=1.1, upperarm=1.05, hand=1.1),
        hunch=dict(spine=10, chest=10, head=-20), hunch_f=dict(spine=5, chest=5, head=-10),
        own_head=('tauren', 1.3),
        helm=(1.0, 0.12, -0.06),
        skin=(rgb(60, 34, 20), rgb(184, 132, 86)),         # brown fur, as Mulgore's
        skin_m=rgb(132, 82, 48),
        hair=(rgb(30, 18, 12), rgb(84, 56, 36)),            # dark brown
        brass=(rgb(110, 70, 20), rgb(255, 228, 140)),
        eye=(rgb(255, 196, 60), rgb(120, 60, 6)),
        glow=None,
    ),
    'troll': dict(
        leg=1.0,
        body=dict(BODY, torso=(0.62, 0.68), limbs=0.64, hands=1.0),        # (lanky)
        body_f=dict(BODY, torso=(0.6, 0.68), limbs=0.6, hands=0.9),
        stretch=dict(upperarm=1.14, lowerarm=1.18, hand=1.18), stretch_f=dict(upperarm=1.08, lowerarm=1.1, hand=1.08),
        hunch=dict(spine=12, chest=10, head=-22), hunch_f=dict(spine=6, chest=5, head=-11),
        own_head=('troll', 1.5),
        helm=(0.8, 0.05, -0.02),
        skin=(rgb(46, 98, 128), rgb(176, 226, 240)),       # sky blue, as the jungle trolls
        skin_m=rgb(104, 172, 204),
        hair=(rgb(110, 14, 10), rgb(236, 64, 38)),          # a red crest
        brass=(rgb(110, 70, 26), rgb(240, 196, 100)),
        eye=(rgb(255, 214, 70), rgb(210, 90, 10)),
        glow=None,
    ),
    'deathless': dict(
        leg=1.0,
        body=dict(BODY, torso=(0.66, 0.72), limbs=0.64, hands=0.82),  # (lean, a little thinner than the living)
        head=dict(HEAD, width=0.84, jaw=0.72),               # (a human face, a touch narrower in the cheek and jaw)
        skin=(rgb(92, 94, 110), rgb(214, 212, 222)),       # ashen, a cold lilac-grey (Steve: less green)
        hair=(rgb(26, 16, 34), rgb(104, 72, 118)),          # dark plum
        glow=('deathless_glow', (1.0, 0.84, 0.4), 1.4),     # a soft yellow glow in the eyes
    ),
}


def load(adv, name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f'{adv}/addons/kaykit_character_pack_adventures/Characters/gltf/{name}.glb')
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        pb.custom_shape = None
    widget = bpy.data.objects.get('Icosphere')  # (the importer's own bone widget)
    if widget: bpy.data.objects.remove(widget)
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    return rig


def bh(rig, n): return rig.matrix_world @ rig.data.bones[n].head_local


def shorten_legs(rig, skinned, leg):
    """The legs' bones (and the meshes on them) shortened to `leg` of their length, the hips (and all above) lowered to
    match so the feet still meet the floor; then made the rest pose (dwarf.py's way)."""
    drop = (bh(rig, 'upperleg.l').z - bh(rig, 'foot.l').z) * (1 - leg)
    rig.data.pose_position = 'POSE'
    for side in ('l', 'r'):
        rig.pose.bones[f'upperleg.{side}'].scale = (1, leg, 1)
        rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
    rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(0, 0, -drop)
    bpy.context.view_layer.update()
    for ob in skinned:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='EDIT')
    for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r', 'kneeIK.l', 'kneeIK.r'):  # (unused by the clips, kept tidy)
        b = rig.data.edit_bones.get(n)
        if b: dz = -drop if 'knee' not in n else -drop * 0.5; b.head.z += dz; b.tail.z += dz
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in skinned: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for side in ('l', 'r'): rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()


def paint(R):
    def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)
    SD, SL = R['skin']; HD, HL = R['hair']
    K.recolour(*S_SKIN, SD, SL, 0.04)
    K.recolour(*S_HAIR, HD, HL, 0.06)
    K.paint(S_BEARD, lambda u, v: (mix(HD, HL, ss(0.0, 1.0, v)) * (0.86 + 0.14 * np.sin(u * 2 * math.pi * 7) ** 2)) * mot(0.05))
    K.paint(S_BRAID, lambda u, v: mix(HD * 0.9, HL * 0.95, ss(0.0, 0.9, v)) * (0.8 + 0.2 * (np.sin(v * 40) > 0)))
    if 'brass' in R:
        BD, BL = R['brass']
        K.paint(S_BRASS, lambda u, v: mix(BD, BL, ss(0.0, 0.8, v)) + 0.15 * ss(0.85, 0.95, v))
    # the ear: skin, darker down the cupped middle, a light rim
    K.paint(S_EAR, lambda u, v: (mix(SD, SL, ss(0, 0.6, v)) * (1 - 0.3 * (1 - ss(0.1, 0.5, np.abs(u - 0.5) * 2))) + 0.06 * ss(0.8, 0.95, np.abs(u - 0.5) * 2)) * mot(0.03))
    K.paint(S_BONE, lambda u, v: mix(rgb(132, 118, 92), rgb(220, 208, 176), ss(0, 0.6, v)) + (rgb(250, 244, 222) - rgb(220, 208, 176))[None, None] * ss(0.85, 1, v) * 0.8)
    K.paint(S_TEETH, lambda u, v: mix(rgb(150, 130, 90), rgb(236, 226, 190), ss(0, 0.7, v)))
    K.paint(S_GUM, lambda u, v: mix(rgb(18, 10, 14), rgb(70, 30, 40), ss(0, 0.9, v)))
    if R.get('own_head'):
        SM = R['skin_m']
        # The own head's loft: u from the back of the skull (0) to the face (1), v from under the jaw (0) to the crown
        # (1); a darker jaw and a band of shadow under the brow, a lit forehead (orc.py's).
        def head_fn(u, v):
            col = mix(SD, SM, ss(0.05, 0.5, v)); col = mix(col, SL, ss(0.6, 0.95, v) * 0.35)
            col = col * (1 - 0.25 * ss(0.7, 0.85, u) * ss(0.45, 0.55, v) * (1 - ss(0.62, 0.7, v)))
            return col * mot(0.05)
        if R['own_head'][0] == 'tauren':
            # The bull head's loft: u from the back of the skull (0) to the nose (1), v round it (0.25 the top, 0.75
            # under the jaw). Fur lit along the top, a pale cream muzzle; a dark nose pad, ivory horns, leather wraps.
            CREAM = rgb(236, 214, 176)
            def head_fn(u, v):
                top = 1 - ss(0.1, 0.5, np.abs(v - 0.25) * 2 * (v < 0.6) + (v >= 0.6))
                col = mix(SD, SM, top) * mot(0.05)
                return mix(col, CREAM, ss(0.72, 0.86, u) * 0.85)
            K.paint(S_GUM, lambda u, v: mix(rgb(70, 40, 20), rgb(150, 96, 50), ss(0, 0.75, v)) * mot(0.06))
        K.paint(S_OWN, head_fn)
        K.paint(S_BONE, lambda u, v: mix(SD, SM, ss(0, 0.7, v)) * mot(0.04) + (SL - SM)[None, None] * 0.25 * ss(0.85, 1, v))  # (an own head's nose)
        if R['own_head'][0] == 'tauren':
            K.paint(S_BONE, lambda u, v: mix(rgb(30, 24, 26), rgb(104, 88, 92), ss(0, 0.75, v)))  # (the nose pad, and the hooves)
            K.paint(S_EAR, lambda u, v: mix(SD, SM, ss(0, 0.6, v)) * mot(0.04))                     # (fur)
        if R['own_head'][0] != 'tauren': K.paint(S_EAR, lambda u, v: mix(SD * 0.7, SM * 0.85, ss(0, 0.8, v)))
        K.paint(S_TEETH, lambda u, v: mix(rgb(150, 130, 92), rgb(236, 224, 192), ss(0, 0.5, v)))  # (the tusks: ivory)
        HM = HD * 0.65 + HL * 0.35
        K.paint(S_HAIR, lambda u, v: mix(HD, HM, ss(0.05, 0.8, v)) * (1 - 0.35 * ss(0.4, 1, np.abs(u - 0.5) * 2))
                + (HL - HM)[None, None] * 0.6 * (np.abs(u - 0.42) < 0.05) * ss(0.3, 1, v))
        E, ED = R['eye']
        def eye_fn(u, v):
            d = np.hypot(u - 0.5, v - 0.5) * 2
            col = mix(E, ED, ss(0.3, 0.85, d)); col = mix(col, rgb(20, 6, 2), 1 - ss(0.12, 0.2, d))
            return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.62) * 2))
        K.paint(S_OWN_EYE, eye_fn)
    if R['glow'] is None:
        K.paint(S_EYES, lambda u, v: mix(rgb(16, 12, 10), rgb(46, 34, 28), ss(0, 1, v)))
    else:
        K.paint(S_EYES, lambda u, v: mix(rgb(10, 8, 12), rgb(40, 30, 40), ss(0, 1, v)))


# ---- The parts on the head (KayKit head units: the neck is the origin, the face looks down -Y; the face's front is
# about y -0.5, the chin's underside z 0.06, the eyes z 0.36, the crown z 1.07) ----
def hp(neck, x, y, z): return tuple(neck + V(x, y, z))


def dwarf_parts(rig, female):
    neck = bh(rig, 'head'); chest = bh(rig, 'chest')
    p = K.Part('Race_Beard')
    if not female:
        # The beard: a broad spade of hair from the cheeks and under the nose down over the chest, in rings (a loft);
        # its upper rings ride the head, the lower ones the chest.
        rings = []
        for i, t in enumerate(np.linspace(0, 1, 8)):
            z = 0.24 - 0.95 * t                                  # (head units below the neck reach the chest)
            w = 0.44 * (0.9 + 0.1 * math.sin(math.pi * min(1, t * 1.8))) * (1 - 0.85 * ss(0.5, 1.0, t))
            d = 0.1 + 0.12 * math.sin(math.pi * min(1, t * 1.5)) - 0.08 * ss(0.75, 1, t)
            y = -0.36 - 0.16 * ss(0, 0.4, t)
            rings.append((V(0, y, z), max(0.03, w), max(0.03, d)))
        verts, faces, fuv, wts = [], [], [], []
        sides = 14
        for i, (c, w, d) in enumerate(rings):
            wt = {'head': 1.0} if c.z > 0.05 else {'head': max(0.0, 1 + (c.z - 0.05) / 0.35), 'chest': min(1.0, -(c.z - 0.05) / 0.35)}
            wt = {k: x for k, x in wt.items() if x > 1e-3}
            for k in range(sides):
                a = 2 * math.pi * k / sides
                verts.append(neck + V(math.sin(a) * w, c.y - math.cos(a) * d, c.z)); wts.append(wt)
        for i in range(len(rings) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                a, b = i * sides + k, i * sides + k2
                faces.append((a, b, b + sides, a + sides))
                fuv.append([K.swatch_uv(S_BEARD, k / sides, 1 - i / 7), K.swatch_uv(S_BEARD, (k + 1) / sides, 1 - i / 7),
                            K.swatch_uv(S_BEARD, (k + 1) / sides, 1 - (i + 1) / 7), K.swatch_uv(S_BEARD, k / sides, 1 - (i + 1) / 7)])
        tip = len(verts); verts.append(neck + V(0, rings[-1][0].y, rings[-1][0].z - 0.12)); wts.append(wts[-1])
        for k in range(sides):
            faces.append(((len(rings) - 1) * sides + k, (len(rings) - 1) * sides + (k + 1) % sides, tip))
            fuv.append([K.swatch_uv(S_BEARD, 0.5, 0.0)] * 3)
        p.add(verts, faces, fuv, wts)
        # the moustache: two thick locks from under the nose, out and down past the corners of the mouth
        for s in (1, -1):
            tube(p, S_BRAID, [hp(neck, 0, -0.56, 0.24), hp(neck, s * 0.12, -0.56, 0.22), hp(neck, s * 0.24, -0.52, 0.15), hp(neck, s * 0.3, -0.48, 0.02)],
                 [0.06, 0.065, 0.05, 0.0], HB, sides=7)
        # two braids down the beard's sides, plaits ending in a brass ring
        for s in (1, -1):
            for k in range(7):
                z = 0.0 - 0.09 * k
                w = {'head': 1.0} if z > 0.05 else {'head': max(0.0, 1 + (z - 0.05) / 0.35), 'chest': min(1.0, -(z - 0.05) / 0.35)}
                ball(p, S_BRAID, hp(neck, s * 0.33, -0.5 - 0.02 * k, z), (0.09, 0.085, 0.07), {k_: x for k_, x in w.items() if x > 1e-3}, rings=4, sides=7)
            tube(p, S_BRASS, [hp(neck, s * 0.33, -0.63, -0.56), hp(neck, s * 0.33, -0.63, -0.66)], [0.09, 0.09], {'chest': 1.0}, sides=8)
    else:
        # Two thick braids from behind the ears down over the shoulders, ending in brass rings.
        for s in (1, -1):
            for k in range(9):
                z = 0.3 - 0.085 * k
                w = {'head': 1.0} if z > 0.05 else {'head': max(0.0, 1 + (z - 0.05) / 0.35), 'chest': min(1.0, -(z - 0.05) / 0.35)}
                ball(p, S_BRAID, hp(neck, s * (0.5 + 0.015 * k), -0.1 - 0.03 * k, z), (0.1, 0.095, 0.075), {k_: x for k_, x in w.items() if x > 1e-3}, rings=4, sides=7)
            zb = 0.3 - 0.085 * 8 - 0.06
            tube(p, S_BRASS, [hp(neck, s * 0.62, -0.34, zb + 0.04), hp(neck, s * 0.62, -0.34, zb - 0.06)], [0.085, 0.085], {'chest': 1.0}, sides=8)
    return [p.build(smooth=True)]


def nightelf_parts(rig, female):
    neck = bh(rig, 'head')
    p = K.Part('Race_Ear_L')
    # The long swept ear: a thick leaf from the side of the head, out, up and back, its tip a fine point.
    D = V(1.0, 0.55, 0.6)
    blade_geo(p, S_EAR, hp(neck, 0.5, 0.0, 0.42), D, V(0, 0, 1).cross(D) * -1 + V(0, 0.2, 0), 1.05 if not female else 0.95, 0.3, t=0.08,
              bend=V(-0.05, 0.14, 0.12), bones=HB, profile=(0.75, 1.0, 0.8, 0.45, 0.0))
    # (built clear of the KayKit ear's place, so the shared head doesn't take it for one and shrink it)
    return [p.build(smooth=False), p.build(mirror=True, smooth=False)]


def gnome_parts(rig, female):
    """Huge pointed ears swept out and up (KayKit's own shrunk away by the head's `ear`); the men a big curled
    moustache, the women two high pigtails."""
    neck = bh(rig, 'head')
    out = []
    p = K.Part('Race_Ear_L')
    D = V(1.0, 0.3, 0.42)
    blade_geo(p, S_EAR, hp(neck, 0.47, 0.02, 0.38), D, V(0, 0, 1).cross(D) * -1 + V(0, 0, 0.6), 0.62, 0.46, t=0.1,
              bend=V(-0.02, 0.08, 0.16), bones=HB, profile=(0.7, 1.0, 0.85, 0.5, 0.0))
    out += [p.build(smooth=False), p.build(mirror=True, smooth=False)]
    h = K.Part('Race_Hair')
    if not female:
        # The moustache: two thick locks from under the nose out past the cheeks, their ends curled up.
        for s in (1, -1):
            tube(h, S_BRAID, [hp(neck, 0, -0.6, 0.27), hp(neck, s * 0.14, -0.6, 0.25), hp(neck, s * 0.3, -0.54, 0.22), hp(neck, s * 0.4, -0.46, 0.27),
                              hp(neck, s * 0.42, -0.44, 0.36)], [0.065, 0.07, 0.06, 0.04, 0.0], HB, sides=7)
    else:
        # Two pigtails from high on the sides of the head, bound with brass, out a little and hanging down.
        for s in (1, -1):
            r = V(s * 0.44, 0.1, 0.8)
            ball(h, S_HAIR, hp(neck, *r), (0.09, 0.1, 0.1), HB, rings=4, sides=8)
            tube(h, S_BRASS, [hp(neck, *(r + V(s * 0.07, 0.0, -0.01))), hp(neck, *(r + V(s * 0.13, 0.0, -0.04)))], [0.075, 0.075], HB, sides=8)
            tube(h, S_BRAID, [hp(neck, *(r + V(s * 0.13, 0.0, -0.04))), hp(neck, *(r + V(s * 0.24, 0.02, -0.2))), hp(neck, *(r + V(s * 0.27, 0.04, -0.45))),
                               hp(neck, *(r + V(s * 0.24, 0.04, -0.66)))], [0.1, 0.11, 0.08, 0.0], HB, sides=8)
    out.append(h.build(smooth=True))
    return out


def deathless_parts(rig, female):
    """None: the Deathless keep a human face (Steve, 2026-12-15: less frightening); their skin, hair and eyes set them apart."""
    return []


PARTS = {'dwarf': dwarf_parts, 'nightelf': nightelf_parts, 'deathless': deathless_parts, 'gnome': gnome_parts}
OWN_HEADS = {'orc': orchead, 'troll': trollhead, 'tauren': taurenhead}


def own_head(rig, head, R, female):
    """Empty KayKit's head mesh and build the race's own head into it (the same object, so its name, material and
    skin stay as the game expects)."""
    kind, k = R['own_head']
    me = head.data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=list(bm.verts), context='VERTS'); bm.to_mesh(me); bm.free()
    sw = dict(head=S_OWN, skin=S_SKIN, eye=S_OWN_EYE, gum=S_GUM, tusk=S_TEETH, earin=S_EAR, hair=S_HAIR, band=S_BRASS, nose=S_BONE)
    if kind == 'tauren':
        neck = bh(rig, 'head')
        sw = dict(head=S_OWN, nose=S_BONE, eye=S_OWN_EYE, horn=S_TEETH, fur=S_EAR, wrap=S_GUM, brass=S_BRASS, hair=S_HAIR)
        parts = taurenhead.build(neck + V(0, -0.15, 0.19), sw, female=female, k=k, neck=neck, prefix='Race', hair=True)
        parts += hooves_and_tail(rig, female)
    else:
        parts = OWN_HEADS[kind].build(bh(rig, 'head'), sw, female=female, k=k, prefix='Race')
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        for m in list(o.modifiers): o.modifiers.remove(m)
        o.select_set(True)
    head.select_set(True)
    bpy.context.view_layer.objects.active = head
    bpy.ops.object.join()
    for p in head.data.polygons: p.use_smooth = True
    # What's worn on the head (the Knight's helmet, the Mage's hat) shaped as on a human's head, then fitted to this one.
    worn = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig and o.parent_type == 'BONE' and o.parent_bone == 'head']
    if worn:
        ground_head(rig, worn, HEAD)
        s, fwd, up = R['helm']
        neck = bh(rig, 'head')
        for o in worn:
            mw, mi = o.matrix_world, o.matrix_world.inverted()
            for v in o.data.vertices: v.co = mi @ (neck + (mw @ v.co - neck) * s + V(0, -fwd, up))
            o.data.update()


def hooves_and_tail(rig, female):
    """The cattle-folk's cloven hooves (two broad toes of dark horn out of the front of each boot) and tufted tail.
    Joined into the head's object with the head, each still skinned to its own bones."""
    out = []
    p = K.Part('Race_Hooves_L')
    toe = bh(rig, 'toes.l'); ft = bh(rig, 'foot.l')
    k = 0.85 if female else 1.0
    for dx in (-0.045, 0.045):
        ball(p, S_BONE, tuple(V(toe.x + dx * k, toe.y - 0.07, 0.055 * k)), (0.06 * k, 0.1 * k, 0.055 * k), {'toes.l': 1.0}, rings=5, sides=8)
        tube(p, S_BONE, [tuple(V(toe.x + dx * k, toe.y - 0.12, 0.05 * k)), tuple(V(toe.x + dx * 1.1 * k, toe.y - 0.18 * k, 0.025)), tuple(V(toe.x + dx * 1.15 * k, toe.y - 0.21 * k, 0.0))],
             [0.048 * k, 0.036 * k, 0.0], {'toes.l': 1.0}, sides=6)
    out += [p.build(smooth=True), p.build(mirror=True, smooth=True)]
    t = K.Part('Race_Tail')
    hip = bh(rig, 'hips')
    b0 = hip + V(0, 0.2, 0.1)
    tube(t, S_EAR, [tuple(b0), tuple(b0 + V(0, 0.1, -0.1)), tuple(b0 + V(0, 0.13, -0.28)), tuple(b0 + V(0, 0.12, -0.42))], [0.04, 0.034, 0.028, 0.024], {'hips': 1.0}, sides=6)
    for i in range(5):
        a = 2 * math.pi * i / 5; o = V(math.cos(a) * 0.3, math.sin(a) * 0.3, -1)
        blade_geo(t, S_HAIR, tuple(b0 + V(0, 0.12, -0.4)), o, V(math.cos(a + 1.5), math.sin(a + 1.5), 0), 0.15, 0.07, t=0.035, bones={'hips': 1.0}, bend=V(0, 0, 0))
    out.append(t.build(smooth=True))
    return out


def grow_arms(skinned, g):
    """Forearms, upper arms and hands grown about their bones (orc.py's huge fists and forearms, toned down)."""
    rig = K.rig
    bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    for o in skinned:
        for s in ('l', 'r'):
            if 'hand' in g: K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], g['hand'])
            if 'lowerarm' in g: K.grow(o, {f'lowerarm.{s}'}, (bones[f'lowerarm.{s}'][0] + bones[f'lowerarm.{s}'][1]) / 2, g['lowerarm'])
            if 'upperarm' in g: K.grow(o, {f'upperarm.{s}'}, (bones[f'upperarm.{s}'][0] + bones[f'upperarm.{s}'][1]) / 2, g['upperarm'])


def stretch_arms(rig, skinned, st):
    """The arms' bones (and the meshes on them) made longer, the hands bigger (troll.py's way, toned down); made the
    rest pose."""
    rig.data.pose_position = 'POSE'
    for side in ('l', 'r'):
        for b, k in st.items():
            n = f'{b}.{side}'
            sc = (1, k, 1) if b != 'hand' else (k, k, k)
            for m in ([n] if b != 'hand' else [n, f'wrist.{side}']):
                if m != f'upperarm.{side}': rig.data.bones[m].inherit_scale = 'NONE'
                rig.pose.bones[m].scale = sc if m == n else (1 + (k - 1) * 0.5,) * 3
        rig.data.bones[f'handslot.{side}'].inherit_scale = 'NONE'
    bpy.context.view_layer.update()
    for ob in skinned:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in skinned: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for b in rig.data.bones: b.inherit_scale = 'FULL'
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()


def hunch(rig, skinned, bends):
    """Each bone bent about the world's X (degrees, forward positive), baked into the meshes and made the rest pose
    (gnollkit.rest_pose_apply's way, on these meshes)."""
    from mathutils import Matrix
    rig.data.pose_position = 'POSE'
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for bone, deg in bends.items():
        M = rig.data.bones[bone].matrix_local.to_3x3()
        rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(deg), 3, 'X') @ M).to_quaternion()
    bpy.context.view_layer.update()
    for ob in skinned:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in skinned: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()


def build(adv, out, race, name):
    R = RACES[race]
    rig = load(adv, name)
    female = name != 'Knight'
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    skinned = [o for o in meshes if any(m.type == 'ARMATURE' for m in o.modifiers)]
    head = next(o for o in meshes if o.name in ('Knight_Head', 'Rogue_Head', 'Rogue_Head_Hooded', 'Mage_Head'))
    mat = head.data.materials[0]
    img = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
    K.setup(rig, img, mat)

    # 1. The body.
    if R['leg'] != 1.0: shorten_legs(rig, skinned, R['leg'])
    slim_body(rig, None, R['body_f'] if female and 'body_f' in R else R['body'])
    st = R.get('stretch_f' if female else 'stretch')
    if st: stretch_arms(rig, skinned, st)
    g = R.get('grow_f' if female else 'grow')
    if g: grow_arms(skinned, g)
    if R.get('own_head'):
        # 2-3. A head of the race's own in place of KayKit's.
        own_head(rig, head, R, female)
    else:
        # 2. The parts on the head (warped with it below).
        parts = PARTS[race](rig, female)
        # 3. The head, its swatches repainted, glowing eyes.
        ground_head(rig, None, R['head'])
    paint(R)
    bends = R.get('hunch_f' if female else 'hunch')
    if bends: hunch(rig, [o for o in bpy.data.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' for m in o.modifiers)], bends)
    K.finish_atlas(f'{name.lower()}_{race}_texture', f'{out}/{name.lower()}_{race}_texture.png')
    if R['glow']:
        g = K.glow(*R['glow'])
        head.data.materials.append(g)
        uv = head.data.uv_layers.active.data
        for p in head.data.polygons:
            u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
            if (3 - int(v * 4), int(u * 8)) == S_EYES: p.material_index = 1
    # The race, and its skin's colour for the bare hands, for the game (glTF extras on the rig: the node's userData).
    rig['race'] = race
    # How the armour's parts (authored on the human Knight, scripts/blender/armourkit.py fit()) follow this body: each
    # bone's total forward bend from the hunch, and the helm's fit (its size, moved forward, up).
    import json
    bends = R.get('hunch_f' if female else 'hunch') or {}
    total = {}
    for b in rig.data.bones:
        a, q = 0.0, b
        while q: a += bends.get(q.name, 0.0); q = q.parent
        if a: total[b.name] = a
    rig['fit'] = json.dumps({'bend': total, 'helm': list(R.get('helm', (1.0, 0.0, 0.0)))})
    rig['skin'] = '#%02x%02x%02x' % tuple(int(round(c * 255)) for c in (R['skin'][0] * 0.35 + R['skin'][1] * 0.65))

    key = f'{name.lower()}_{race}'
    os.makedirs(f'{out}/{key}', exist_ok=True)
    rig.data.pose_position = 'POSE'
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{key}/{key}.blend')
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{out}/{key}/{key}.glb', export_format='GLB', use_selection=True, export_extras=True,
                              export_animations=True, export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('RACE', key, 'exported', os.path.getsize(f'{out}/{key}/{key}.glb'))


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    adv, out, race = args[0], args[1], args[2]
    os.makedirs(out, exist_ok=True)
    for name in args[3:] or ['Knight', 'Rogue', 'Rogue_Hooded', 'Mage']:
        build(adv, out, race, name)
