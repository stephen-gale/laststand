# Builds the Ghoul (mobs/ghoul source GLB) in Blender, headless, from KayKit's Barbarian: his rig, body, arms and legs,
# his chest strap, belt and bracers, and every one of the Adventurers' animations, kept; his head, bear hat, cape,
# axes, shield and mug set aside. Slimmed hard with the shared body (scripts/blender/body.py), arms stretched long, then
# given what makes a ghoul at phone distance (reference brief: mobs/ghoul/reference-brief.md on the models branch):
#   - a head of his own (not head.py: the face is a monster's): a big, bald, bulging skull, a heavy brow over small,
#     sunken, pale-glowing eyes, a flat nose with two slits, and a huge underbite: the lower jaw juts out past the upper,
#     wider than it, with great fangs standing up out of it and a row of jagged teeth hanging down over it;
#   - lank, stringy black hair hanging from the crown and the back of the skull down to his shoulders;
#   - a deep hunch (spine and chest bent well forward, the head tipped back up to look ahead), made the rest pose;
#   - long, gangly arms ending in big, blood-dark hands with long hooked claws;
#   - bare grey-green skin, the ribs standing out of his chest and a raw red wound in his belly;
#   - legs wound in grubby bandages, buckled leather straps, a ragged loincloth, and bare clawed feet.
#
# Two materials at most: the Barbarian's colour atlas, repainted (grey-green skin, crimson hands, off-white bandages,
# dark leather, black hair), the new parts on its unused swatches; the eyes a small glowing second material.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/ghoul.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/ghoul.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/ghoul.blend,
# <out>/ghoul_texture.png and two colour variants' atlases (ghoul-variant-a/-b_texture.png).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, loft
from body import slim_body, BODY

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Ghoul_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a ghoul doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere', 'Cube']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Ghoul_Body'), ('Barbarian_ArmLeft', 'Ghoul_ArmLeft'), ('Barbarian_ArmRight', 'Ghoul_ArmRight'),
             ('Barbarian_LegLeft', 'Ghoul_LegLeft'), ('Barbarian_LegRight', 'Ghoul_LegRight')]:
    bpy.data.objects[a].name = b
BODY_OBS = [bpy.data.objects[n] for n in ['Ghoul_Body', 'Ghoul_ArmLeft', 'Ghoul_ArmRight', 'Ghoul_LegLeft', 'Ghoul_LegRight']]

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'ghoul'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# ---- The shared slim body, then gaunter still: a starved torso, thin limbs, long arms, big hands ----
slim_body(rig, BODY_OBS, dict(BODY, torso=(0.58, 0.66), limbs=0.6, hands=1.0))


def apply_pose(objs):
    """Bake the rig's current pose into the meshes and make it the rest pose (clearing the pose after)."""
    bpy.context.view_layer.update()
    for ob in objs:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objs: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)


rig.data.pose_position = 'POSE'
# Long arms and long shanks (the hips raised by what the legs gained, so the feet stay on the ground).
STRETCH = {'upperarm': (1, 1.3, 1), 'lowerarm': (1, 1.38, 1), 'wrist': (1.0, 1.0, 1.0), 'hand': (1.0, 1.0, 1.0), 'handslot': (1, 1, 1),
           'upperleg': (1, 1.3, 1), 'lowerleg': (1, 1.35, 1), 'foot': (0.9, 0.9, 0.9), 'toes': (0.85, 0.85, 0.85)}
TOP = {'upperarm', 'upperleg'}
leg0 = {n: (rig.data.bones[n].head_local - rig.data.bones[n].tail_local).length for n in ('upperleg.l', 'lowerleg.l')}
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b not in TOP: rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
LIFT = leg0['upperleg.l'] * 0.3 + leg0['lowerleg.l'] * 0.35
rig.pose.bones['hips'].location = (0, LIFT, 0)  # (the hips bone points up: its local Y is the world's Z)
apply_pose(BODY_OBS)
for side in ('l', 'r'):
    for b in STRETCH: rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BODY_OBS:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'handslot.{s}'}, bones[f'hand.{s}'][0], 0.85)

# The palette: grey-green dead skin (main), crimson-black hands and claws, near-black hair (supporting), off-white
# bandages, raw red wounds and pale glowing eyes (accent).
SKIN_D, SKIN, SKIN_L = rgb(70, 92, 84), rgb(136, 162, 146), rgb(196, 214, 196)
ROT = rgb(96, 112, 64)
BLOOD_D, BLOOD, BLOOD_L = rgb(58, 10, 12), rgb(132, 26, 26), rgb(196, 64, 52)
HAIR_D, HAIR, HAIR_L = rgb(14, 12, 16), rgb(40, 36, 44), rgb(92, 88, 100)
BAND_D, BAND, BAND_L = rgb(150, 132, 104), rgb(214, 202, 172), rgb(240, 234, 214)
LEATHER_D, LEATHER = rgb(40, 24, 16), rgb(104, 62, 36)
IRON_D, IRON_L = rgb(70, 70, 76), rgb(210, 212, 218)
CLOTH_D, CLOTH = rgb(40, 34, 30), rgb(96, 80, 62)
TOOTH_D, TOOTH = rgb(150, 130, 80), rgb(246, 236, 200)
GUM_D, GUM = rgb(50, 8, 14), rgb(150, 42, 52)
BONE_D, BONE = rgb(150, 138, 110), rgb(236, 228, 204)


def skin_fn(d, m, l, rot=None, amt=0.07):
    def f(u, v):
        col = mix(d, m, ss(0.0, 0.6, v)); col = mix(col, l, ss(0.78, 1.0, v) * 0.5)
        if rot is not None: col = mix(col, rot[None, None] * np.ones_like(col), K.spots(14, (0.06, 0.12), seed=11) * 0.35)
        return col * blotch(amt)
    return f


def band_fn(u, v):
    """Bandage wraps: off-white strips wound round, each edge shaded, stained brown and blood-pink here and there."""
    t = (v * 9 + u * 0.6) % 1
    col = mix(BAND_D, BAND, ss(0.0, 0.25, t) * (1 - ss(0.8, 1.0, t)))
    col = mix(col, BAND_L, ss(0.35, 0.5, t) * (1 - ss(0.5, 0.65, t)) * 0.6)
    col = mix(col, rgb(120, 84, 50)[None, None] * np.ones_like(col), K.spots(10, (0.05, 0.1), seed=3) * 0.5)
    return col * blotch(0.04)


def hand_fn(u, v):
    """The hands: crimson-black from the fingertips, fading to dead skin at the wrist."""
    return mix(mix(BLOOD_D, BLOOD, ss(0.0, 0.7, v)), SKIN_D, 0.15) * blotch(0.06)


# The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
paint((1, 0), skin_fn(SKIN_D, SKIN, SKIN_L, ROT))              # the torso: bare dead skin
paint((1, 1), skin_fn(SKIN_D, SKIN, SKIN_L, ROT))              # sleeves: bare arms
paint((0, 7), skin_fn(SKIN_D * 0.9, SKIN * 0.92, SKIN_L * 0.9, ROT))  # (the chest's sides)
paint((1, 2), band_fn)                                         # fur trims: bandage ends
paint((1, 7), band_fn)                                         # trousers: bandaged thighs
recolour(0, 6, LEATHER_D, LEATHER, 0.06)                       # strap, belt and bracers: dark leather
recolour(0, 3, IRON_D, IRON_L)                                 # buckles: iron
paint((2, 7), hand_fn)                                         # hands

# New swatches for the new parts (and the shanks and feet, moved onto them).
S_HEAD, S_JAW, S_HAIR, S_EAR, S_TOOTH, S_GUM = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_CLAW, S_FOOT, S_SHIN, S_WOUND, S_BONE, S_RAG, S_NOSE = (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2), (2, 4)


def head_fn(u, v):
    """u from the back of the skull (0) to the face (1), v from the jaw line (0) to the crown (1): dead skin, the brow
    and the cheeks hollowed dark, mottled with rot."""
    col = mix(SKIN_D, SKIN, ss(0.0, 0.7, v))
    col = mix(col, ROT[None, None] * np.ones_like(col), K.spots(12, (0.07, 0.12), seed=7) * 0.3)
    col = mix(col, SKIN_D * 0.6, ss(0.75, 0.95, u) * (1 - ss(0.3, 0.55, v)) * 0.5)  # (sunken cheeks)
    col = mix(col, SKIN_D * 0.55, ss(0.8, 0.95, u) * ss(0.45, 0.55, v) * (1 - ss(0.6, 0.7, v)) * 0.6)  # (dark round the eyes)
    return col * blotch(0.05)


paint(S_HEAD, head_fn)
paint(S_JAW, lambda u, v: mix(SKIN_D * 0.8, SKIN, ss(0.0, 0.9, v)) * blotch(0.05))
paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0.0, 0.8, v)) * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2))
      + (HAIR_L - HAIR)[None, None] * (np.abs(((u * 3) % 1) - 0.5) < 0.05) * ss(0.3, 0.9, v) * 0.6)
paint(S_EAR, lambda u, v: mix(SKIN_D, SKIN * 0.95, ss(0.0, 0.7, v)) * blotch(0.04))
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.6, v)))
paint(S_GUM, lambda u, v: mix(GUM_D, GUM, ss(0, 0.9, v)))
paint(S_CLAW, lambda u, v: mix(rgb(36, 14, 14), rgb(226, 212, 186), ss(0.15, 0.95, v)))
paint(S_FOOT, lambda u, v: mix(mix(SKIN_D * 0.7, SKIN_D, ss(0.0, 0.5, v)), SKIN, ss(0.4, 1.0, v) * 0.6) * blotch(0.05))
paint(S_SHIN, band_fn)
paint(S_WOUND, lambda u, v: mix(rgb(40, 4, 8), BLOOD_L, ss(0.0, 1.0, np.hypot(u - 0.5, v - 0.5) * 2.2)))
paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0.0, 0.7, v)) * blotch(0.03))
paint(S_RAG, lambda u, v: mix(CLOTH_D, CLOTH, ss(0.0, 0.8, v)) * blotch(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2)))
paint(S_NOSE, lambda u, v: mix(rgb(20, 14, 16), SKIN_D, ss(0.2, 1.0, v)))

# Colour variants (material only, the same mesh and rig): a plague-green ghoul and a flayed, raw-red one.
VARIANTS = {'variant-a': (rgb(54, 92, 40), rgb(116, 170, 84), rgb(178, 220, 130), rgb(70, 110, 30)),
            'variant-b': (rgb(110, 50, 46), rgb(184, 104, 92), rgb(226, 160, 140), rgb(130, 40, 40))}
base_px = px.copy()
for vname, (d, m, l, r) in VARIANTS.items():
    for sw in ((1, 0), (1, 1)): paint(sw, skin_fn(d, m, l, r))
    paint((0, 7), skin_fn(d * 0.9, m * 0.92, l * 0.9, r))
    SKIN_D, SKIN, SKIN_L, ROT = d, m, l, r
    paint(S_HEAD, head_fn); paint(S_EAR, lambda u, v: mix(SKIN_D, SKIN * 0.95, ss(0.0, 0.7, v)))
    paint(S_JAW, lambda u, v: mix(SKIN_D * 0.8, SKIN, ss(0.0, 0.9, v)))
    K.save(f'ghoul_{vname}', f'{OUT}/ghoul-{vname}_texture.png')
    px[:] = base_px
SKIN_D, SKIN, SKIN_L, ROT = rgb(70, 92, 84), rgb(136, 162, 146), rgb(196, 214, 196), rgb(96, 112, 64)
img = K.save('ghoul_texture', f'{OUT}/ghoul_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- Shanks and feet: faces moved onto new swatches by the bone they follow ----
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Ghoul_Leg{side}'], lambda b, rc: S_FOOT if b.startswith(('foot', 'toes')) else S_SHIN if b.startswith('lowerleg') else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB = {'head': 1.0}
CB = {'chest': 1.0}
neck0 = bones['head'][0]
# The head: a loft along his facing, from the back of the skull to the face; its underside is the upper lip line.
# Rings (forward f, height z, half-width, top half-height, bottom half-height), about H0.
H0 = neck0 + V(0, -0.02, 0.16)
HR = [(-0.21, 0.1, 0.09, 0.1, 0.07), (-0.16, 0.1, 0.18, 0.22, 0.12), (-0.07, 0.1, 0.235, 0.28, 0.14), (0.04, 0.09, 0.235, 0.27, 0.14),
      (0.12, 0.05, 0.21, 0.2, 0.12), (0.18, 0.02, 0.17, 0.15, 0.1), (0.22, -0.01, 0.14, 0.11, 0.08), (0.245, -0.02, 0.11, 0.08, 0.06)]
TIP = 0.26


def rx_at(f):
    for a, b in zip(HR, HR[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); return [x + (y - x) * t for x, y in zip(a, b)]
    return list(HR[-1]) if f > HR[-1][0] else list(HR[0])


head = Part('Ghoul_Head')
loft(head, S_HEAD, HR, H0, HB, ns=14, back=(0, 0.22, 0.08), tip=(0, -TIP, -0.03),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.22) / (TIP + 0.22))), min(1, max(0, (p.z - (H0.z - 0.12)) / 0.46))))
head.build(smooth=True)

face = Part('Ghoul_Face')
# The underbite: a heavy lower jaw, wider than the face, jutting out past the upper lip, its front edge standing up.
JZ = -0.13  # (its top edge, below H0)
JR = [(-0.06, JZ - 0.06, 0.17, 0.05, 0.08), (0.06, JZ - 0.06, 0.2, 0.06, 0.1), (0.16, JZ - 0.05, 0.2, 0.07, 0.1),
      (0.25, JZ - 0.03, 0.17, 0.08, 0.09), (0.31, JZ - 0.01, 0.13, 0.08, 0.075)]
loft(face, S_JAW, JR, H0, HB, ns=12, back=(0, 0.1, JR[0][1]), tip=(0, -0.335, JR[-1][1] + 0.01),
     uv_fn=lambda p: (0.5, min(1, max(0, (p.z - (H0.z + JZ - 0.2)) / 0.22))))
# The inside of the mouth (dark gums) between the jaws.
for f in (0.06, 0.16, 0.24):
    _, z, rx, rt, rb = rx_at(f)
    ball(face, S_GUM, tuple(H0 + V(0, -f, z - rb - 0.03)), (rx * 0.85, 0.07, 0.06), HB, rings=4, sides=10)
# Teeth: great fangs standing up from the jaw's front corners, a row of jagged ones between and along it, and a row
# hanging from the upper lip.
for s in (1, -1):
    for k, f in enumerate(np.linspace(0.08, 0.3, 5)):
        rxj = np.interp(f, [r[0] for r in JR], [r[2] for r in JR]) * 0.9
        zt = np.interp(f, [r[0] for r in JR], [r[1] + r[3] for r in JR])
        L = 0.07 + (0.09 if k == 3 else 0.02 * k)
        p = H0 + V(s * rxj, -f, zt - 0.01)
        tube(face, S_TOOTH, [tuple(p), tuple(p + V(-s * 0.005, -0.005, L * 0.6)), tuple(p + V(-s * 0.012, 0.0, L))], [0.028, 0.02, 0.0], HB, sides=5)
    for f in np.linspace(0.06, 0.23, 4):
        _, z, rx, rt, rb = rx_at(f)
        p = H0 + V(s * rx * 0.8, -f, z - rb + 0.01)
        tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -0.04)), tuple(p + V(0, -0.005, -0.065))], [0.02, 0.015, 0.0], HB, sides=5)
for x in (-0.05, 0.0, 0.05):  # (the front of the lower jaw)
    p = H0 + V(x, -0.305, JZ - 0.01)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, 0.04)), tuple(p + V(0, 0.005, 0.07))], [0.022, 0.016, 0.0], HB, sides=5)
# A flat nose: a low bridge with two dark slits.
ball(face, S_HEAD, tuple(H0 + V(0, -TIP + 0.01, 0.04)), (0.06, 0.04, 0.05), HB, rings=4, sides=8)
for s in (1, -1):
    ball(face, S_NOSE, tuple(H0 + V(s * 0.025, -TIP - 0.015, 0.01)), (0.016, 0.012, 0.022), HB, rings=3, sides=6)
# The brow: a heavy ridge over the eyes.
for s in (1, -1):
    tube(face, S_HEAD, [tuple(H0 + V(s * 0.02, -0.215, 0.12)), tuple(H0 + V(s * 0.09, -0.2, 0.125)), tuple(H0 + V(s * 0.16, -0.15, 0.11))],
         [0.035, 0.04, 0.025], HB, sides=6)
# Ears: small, pointed, swept back.
blade_geo(face, S_EAR, tuple(H0 + V(0.2, 0.02, 0.06)), V(0.6, 0.8, 0.25), V(0, 0, 1), 0.16, 0.1, t=0.04, bones=HB, bend=V(0, 0.02, 0.02))
blade_geo(face, S_EAR, tuple(H0 + V(-0.2, 0.02, 0.06)), V(-0.6, 0.8, 0.25), V(0, 0, 1), 0.16, 0.1, t=0.04, bones=HB, bend=V(0, 0.02, 0.02))
face.build()

# Eyes: small, sunk under the brow, glowing pale (a second material, `ghoul_glow`, kept lit by the game's hit flash).
eyes = Part('Ghoul_Eyes', material=K.glow('ghoul_glow', (1.0, 0.9, 0.45), 3.0))
for s in (1, -1):
    ball(eyes, S_HEAD, tuple(H0 + V(s * 0.085, -0.205, 0.07)), (0.04, 0.022, 0.028), HB, rings=4, sides=8)
eyes.build()

# Hair: lank, stringy black locks from the crown and the back of the skull, hanging down to the shoulders.
hair = Part('Ghoul_Hair')
for k in range(13):
    a = math.radians(-85 + 170 * k / 12)  # (round the back of the head, from behind one ear to the other)
    root = H0 + V(math.sin(a) * 0.17, math.cos(a) * 0.13 + 0.04, 0.3 - 0.05 * abs(math.sin(a)))
    out = V(math.sin(a) * 0.35, math.cos(a) * 0.45, 0)
    L = 0.5 + 0.07 * ((k * 5) % 3)
    blade_geo(hair, S_HAIR, tuple(root), out + V(0, 0, -1), V(math.cos(a), -math.sin(a), 0), L, 0.09, t=0.04, bones=HB,
              bend=out * 0.25 + V(0, 0, -0.05), profile=(0.8, 1.0, 0.85, 0.6, 0.0))
hair.build()

# The head as a whole, a little smaller about the neck, so his chest shows under the jaw.
for n in ('Ghoul_Head', 'Ghoul_Face', 'Ghoul_Eyes', 'Ghoul_Hair'):
    me = bpy.data.objects[n].data
    for v in me.vertices: v.co = neck0 + (v.co - neck0) * 0.86 + V(0, -0.02, 0.0)
    me.update()

# The neck: thin and sinewy, from the top of the chest up into the back of the skull.
neck = Part('Ghoul_Neck')
tube(neck, S_HEAD, [tuple(neck0 + V(0, 0.03, -0.12)), tuple(neck0 + V(0, 0.02, -0.02)), tuple(neck0 + V(0, -0.0, 0.08))],
     [0.11, 0.1, 0.1], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=8)
neck.build(smooth=True)

# The chest: ribs standing out over a hollow belly, and a raw red wound below them.
ribs = Part('Ghoul_Ribs')
spine0, chest0 = bones['spine'][0], bones['chest'][0]
for k, z in enumerate((0.04, -0.04, -0.12)):
    for s in (1, -1):
        c = chest0 + V(0, 0, z)
        pts = [c + V(s * 0.03, -0.17, 0.02), c + V(s * 0.1, -0.155, 0.0), c + V(s * 0.16, -0.1, -0.03), c + V(s * 0.19, -0.03, -0.05)]
        tube(ribs, S_BONE, [tuple(p) for p in pts], [0.026, 0.028, 0.024, 0.016], {'chest': 1.0} if k < 2 else {'chest': 0.5, 'spine': 0.5}, sides=5)
tube(ribs, S_BONE, [tuple(chest0 + V(0, -0.17, 0.08)), tuple(chest0 + V(0, -0.175, -0.04)), tuple(chest0 + V(0, -0.165, -0.14))], [0.024, 0.024, 0.018], CB, sides=5)
ball(ribs, S_WOUND, tuple(spine0 + V(0.03, -0.12, 0.2)), (0.085, 0.04, 0.1), {'spine': 1.0}, rings=5, sides=10, front=(0, -1, 0))
ribs.build()

# Claws: three long hooked claws from each hand, a short one from the thumb, and three from each foot.
claws = Part('Ghoul_Claws_L')
h0, h1 = bones['hand.l']
span = (h1 - h0).length
for k, dz in enumerate((-0.05, 0.0, 0.05)):
    # A long bony finger, blood-dark, then a long hooked claw curling down and in.
    p0 = h1 + V(-span * 0.3, -0.01, dz)
    f1 = p0 + V(0.12, -0.02, dz * 0.4)
    tube(claws, (2, 7), [tuple(p0), tuple(p0.lerp(f1, 0.5)), tuple(f1)], [0.034, 0.03, 0.026], {'hand.l': 1.0}, sides=6)
    L = 0.22 + (0.05 if k == 1 else 0)
    tube(claws, S_CLAW, [tuple(f1), tuple(f1 + V(L * 0.45, -0.04, -0.02)), tuple(f1 + V(L * 0.8, -0.1, -0.07)), tuple(f1 + V(L * 0.9, -0.15, -0.14))],
         [0.026, 0.021, 0.013, 0.0], {'hand.l': 1.0}, sides=6)
p0 = h0 + V(span * 0.4, -0.07, 0)
tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.04, -0.09, -0.01)), tuple(p0 + V(0.06, -0.17, -0.06))], [0.03, 0.02, 0.0], {'hand.l': 1.0}, sides=5)
t0 = bones['toes.l'][1]
for dx in (-0.055, 0.0, 0.055):
    p0 = V(t0.x + dx, t0.y + 0.03, 0.04)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.3, -0.06, -0.005)), tuple(p0 + V(dx * 0.5, -0.1, -0.035))], [0.024, 0.017, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# Loincloth: ragged dark flaps hung from the belt, front and back, uneven so the hem reads as torn.
rags = Part('Ghoul_Rags')
hip0 = bones['hips'][0]
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.75: continue  # (none over the hips' sides, where the legs swing out)
    L = 0.24 + 0.1 * ((i * 7) % 3) / 2
    blade_geo(rags, S_RAG, tuple(V(0, 0.0, hip0.z + 0.16) + V(rad.x * 0.16, rad.y * 0.14, 0)), rad * 0.2 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.15, t=0.03,
              bones={'hips': 1.0}, bend=rad * 0.05, profile=(0.9, 1.0, 1.0, 0.8, 0.2))
rags.build()

# Loose bandage ends trailing from the shins and the forearms.
ends = Part('Ghoul_Wraps_L')
l0, l1 = bones['lowerleg.l']
blade_geo(ends, S_SHIN, tuple(l0.lerp(l1, 0.3) + V(0.05, 0.03, 0)), V(0.3, 0.4, -1), V(0, 1, 0), 0.16, 0.05, t=0.02, bones={'lowerleg.l': 1.0}, bend=V(0.02, 0.03, 0))
a0, a1 = bones['lowerarm.l']
blade_geo(ends, S_SHIN, tuple(a0.lerp(a1, 0.6) + V(0, 0.02, -0.05)), V(0.2, 0.3, -1), V(1, 0, 0), 0.17, 0.05, t=0.02, bones={'lowerarm.l': 1.0}, bend=V(0.02, 0.03, 0))
ends.build(); ends.build(mirror=True)

# ---- Hunched deep: spine and chest bent well forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])
K.rest_pose_apply('Ghoul', {'spine': 28, 'chest': 36, 'head': -58})

K.export('Ghoul', OUT, 'ghoul')
