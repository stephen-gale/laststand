# Builds the Trogg (models/trogg source GLB, the Gravelback Skullbasher) in Blender, headless, from KayKit's
# Barbarian: his rig, body, arms and legs, his chest strap, big buckled belt and bracers, and every one of the
# Adventurers' animations, kept; his head, bear hat, cape, axes, shield and mug set aside. Slimmed with the shared S3
# body (scripts/blender/body.py), then given what makes a trogg at phone distance (reference brief:
# mobs/trogg/reference-brief.md on the models branch; 34 wiki images, one look):
#   - a deep ape hunch (spine and chest bent well forward, the head tipped back up to look ahead), made the rest pose;
#   - very long, thick arms, so his great clawed hands hang to his knees; broad three-clawed feet;
#   - a head of his own (not head.py): a low skull under a heavy brow, small fierce eyes, a big hooked nose, a jutting
#     underbite jaw lined with jagged teeth, two tusks, little pointed ears and a short tuft of beard on the chin
#     (Steve: not so hairy: no whiskers, a single row of crest shards);
#   - a crest of stone shards from the brow over the skull and down the neck, and jagged stone growths on the
#     shoulders, elbows and calves; warts and stony bumps over his hide;
#   - a hide loincloth under the Barbarian's belt, and a crude wooden club studded with stone.
#
# Two materials at most: the Barbarian's colour atlas, repainted (earthy tan hide, darker limbs, slate stone growths,
# red warts, dark leather, pale claws and teeth), the new parts on its unused swatches.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/trogg.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/trogg.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/trogg.blend,
# <out>/trogg_texture.png and two colour variants' atlases (trogg-variant-a/-b_texture.png: a slate-blue clan and a
# violet one, as the wiki's Rockjaw and Caverndeep); scripts/blender/trogg_caster.py builds the Geomancer on trogg.blend.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, loft
from body import slim_body, BODY as SLIM

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Trogg_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()

# ---- Set aside what a trogg doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Trogg_Body'), ('Barbarian_ArmLeft', 'Trogg_ArmLeft'), ('Barbarian_ArmRight', 'Trogg_ArmRight'),
             ('Barbarian_LegLeft', 'Trogg_LegLeft'), ('Barbarian_LegRight', 'Trogg_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Trogg_Body', 'Trogg_ArmLeft', 'Trogg_ArmRight', 'Trogg_LegLeft', 'Trogg_LegRight']]

# ---- Slimmer than the shared S3 body (Steve: troggs are scrawny, as WoW's look half-starved), then an ape's arms:
# much longer, with great hands ----
slim_body(rig, BODY, dict(SLIM, torso=(0.54, 0.6), limbs=0.58, hands=0.9))
K.rig = rig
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
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
STRETCH = {'upperarm': (1, 1.22, 1), 'lowerarm': (1, 1.32, 1), 'wrist': (1.2, 1.2, 1.2), 'hand': (1.5, 1.5, 1.5), 'handslot': (1, 1, 1)}
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b != 'upperarm': rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
apply_pose(BODY)
for side in ('l', 'r'):
    for b in STRETCH: rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the club is built in its frame)
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'lowerarm.{s}'}, (bones[f'lowerarm.{s}'][0] + bones[f'lowerarm.{s}'][1]) / 2, 1.1)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.3)
print('TROGG wrist.l', tuple(round(x, 3) for x in bones['wrist.l'][0]), 'hand.l', tuple(round(x, 3) for x in bones['hand.l'][1]))

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'trogg'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette (the Stonesplinter and Stonevault troggs'): earthy tan hide (main), darker red-brown limbs and slate stone
# growths (supporting), red warts, pale claws and teeth, amber eyes (accent).
PAL = dict(SKIN_D=rgb(110, 62, 40), SKIN=rgb(184, 124, 84), SKIN_L=rgb(236, 186, 136), LIMB=rgb(120, 66, 46),
           STONE_D=rgb(52, 48, 54), STONE=rgb(104, 98, 104), STONE_L=rgb(196, 188, 178), WART=rgb(196, 84, 64),
           HAIR_D=rgb(30, 22, 20), HAIR=rgb(78, 58, 48))
HIDE_D, HIDE, HIDE_L = rgb(70, 26, 22), rgb(128, 52, 38), rgb(170, 92, 64)
LEATHER_D, LEATHER = rgb(40, 26, 18), rgb(104, 66, 40)
BRASS_D, BRASS = rgb(90, 70, 30), rgb(210, 180, 96)
WOOD_D, WOOD = rgb(66, 40, 22), rgb(140, 96, 56)
EYE, EYE_D = rgb(255, 170, 40), rgb(200, 60, 10)
TOOTH_D, TOOTH = rgb(170, 150, 100), rgb(252, 242, 210)
WARTS_A = K.spots(22, (0.04, 0.07), seed=7)
WARTS_B = K.spots(30, (0.03, 0.06), seed=11)

def hide_fn(dk, base, lt, wart, sp, amt=0.06):
    def f(u, v):
        col = mix(dk, base, ss(0.0, 0.6, v)); col = mix(col, lt, ss(0.75, 1.0, v) * 0.5)
        col = mix(col, wart[None, None] * np.ones_like(col), sp * 0.75)
        return col * blotch(amt)
    return f

S_HEAD, S_HIDE, S_STONE, S_EAR, S_TOOTH, S_EYE = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_GUM, S_HAIR, S_CLAW, S_JAW, S_PAW, S_SHIN = (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2)
S_WOOD, S_LOIN, S_BROW = (2, 5), (2, 6), (3, 0)

def paint_skin(P):
    """Everything coloured by the hide: run once per palette."""
    sd, s, sl, lb, wt = P['SKIN_D'], P['SKIN'], P['SKIN_L'], P['LIMB'], P['WART']
    paint((1, 0), lambda u, v: mix(mix(sd, s, ss(0.0, 0.5, v)), sl, ss(0.5, 1.0, v) * 0.6 * (1 - ss(0.25, 0.45, np.abs(u - 0.5)))) * blotch(0.05))  # (the torso: a paler pot belly)
    paint((1, 1), hide_fn(lb * 0.8, s, sl, wt, WARTS_B))   # the arms: warty hide
    recolour(1, 7, lb * 0.55, lb * 1.1, 0.08)            # trousers: bare, darker legs
    paint((1, 2), hide_fn(sd * 0.9, s * 0.85, sl * 0.8, wt, WARTS_B))  # fur trims: bare, warty hide
    paint((0, 7), hide_fn(sd, s * 0.92, sl * 0.9, wt, WARTS_A))  # (the chest's sides)
    paint(S_HIDE, hide_fn(sd, s, sl, wt, WARTS_A))
    paint(S_PAW, lambda u, v: mix(lb * 0.6, lb * 1.05, ss(0.0, 0.8, v)) * blotch(0.05))
    paint(S_SHIN, hide_fn(lb * 0.5, lb, lb * 1.25, wt, WARTS_B))
    # The head: u from the back of the skull (0) to the face (1), v from the lip (0) to the crown (1); warts on the crown
    # and cheeks, darker round the eyes, the lip dark.
    def head_fn(u, v):
        col = mix(sd, s, ss(0.0, 0.5, v)); col = mix(col, sl, ss(0.6, 1.0, v) * 0.45)
        col = mix(col, wt[None, None] * np.ones_like(col), WARTS_A * 0.7 * (1 - ss(0.6, 0.75, u)))
        col = mix(col, sd[None, None] * np.ones_like(col), (1 - ss(0.0, 0.1, v)) * 0.8)
        return col * blotch(0.05)
    paint(S_HEAD, head_fn)
    paint(S_JAW, lambda u, v: mix(sd * 0.8, s, ss(0.0, 0.9, v)) * blotch(0.05))
    paint(S_BROW, lambda u, v: mix(sd * 0.9, s * 0.95, ss(0.0, 1.0, v)) * blotch(0.04))
    paint(S_EAR, lambda u, v: mix(mix(sd, s, ss(0.0, 0.6, v)), wt * 0.8, (1 - ss(0.2, 0.4, np.abs(u - 0.5))) * 0.5))
    # Stone shards: dark slate at the root to pale edged tips, a bright ridge down the middle.
    sdk, st, stl = P['STONE_D'], P['STONE'], P['STONE_L']
    paint(S_STONE, lambda u, v: mix(sdk, st, ss(0.0, 0.7, v)) * blotch(0.07) + (stl - st)[None, None] * (ss(0.75, 1.0, v) * 0.7 + 0.5 * (np.abs(u - 0.5) < 0.05)))
    hd, h = P['HAIR_D'], P['HAIR']
    paint(S_HAIR, lambda u, v: mix(hd, h, ss(0.0, 0.9, v)) * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2)))

recolour(0, 6, LEATHER_D, LEATHER, 0.05)   # strap, belt and bracers: dark leather
recolour(0, 3, LEATHER_D, LEATHER)         # the buckle and studs: the belt's leather (Steve: no brass discs)
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.7, v)))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.3, 0.9, d)); col = mix(col, rgb(20, 6, 4), 1 - ss(0.12, 0.2, d))
    return mix(col, rgb(255, 255, 220), 1 - ss(0.05, 0.1, np.hypot(u - 0.4, v - 0.62) * 2))
paint(S_EYE, eye_fn)
paint(S_GUM, lambda u, v: mix(rgb(50, 12, 16), rgb(140, 50, 56), ss(0, 0.9, v)))
paint(S_CLAW, lambda u, v: mix(rgb(70, 60, 50), rgb(248, 240, 220), ss(0.15, 0.85, v)))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 12 + np.sin(v * 8) * 1.6)) * (0.72 + 0.28 * ss(0, 0.6, v)))
paint(S_LOIN, lambda u, v: mix(HIDE_D, HIDE, ss(0.0, 0.8, v)) * blotch(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2))
      + (HIDE_L - HIDE)[None, None] * 0.6 * (np.abs(v - 0.14) < 0.025))

# Colour variants (material only, same mesh and rig): a slate-blue clan (Rockjaw) and a violet one (Caverndeep).
VARIANTS = {
    'variant-a': dict(SKIN_D=rgb(54, 70, 96), SKIN=rgb(112, 142, 178), SKIN_L=rgb(190, 214, 232), LIMB=rgb(66, 86, 120),
                      STONE_D=rgb(70, 84, 104), STONE=rgb(150, 170, 196), STONE_L=rgb(236, 244, 250), WART=rgb(160, 120, 170),
                      HAIR_D=rgb(150, 170, 196), HAIR=rgb(236, 242, 248)),
    'variant-b': dict(SKIN_D=rgb(70, 40, 84), SKIN=rgb(140, 92, 156), SKIN_L=rgb(214, 170, 214), LIMB=rgb(86, 50, 104),
                      STONE_D=rgb(60, 40, 70), STONE=rgb(130, 104, 146), STONE_L=rgb(220, 200, 226), WART=rgb(210, 110, 150),
                      HAIR_D=rgb(80, 60, 90), HAIR=rgb(196, 176, 206)),
}
base_px = px.copy()
for vname, P in VARIANTS.items():
    paint_skin(P)
    K.save(f'trogg_{vname}', f'{OUT}/trogg-{vname}_texture.png')
    px[:] = base_px
paint_skin(PAL)
img = K.save('trogg_texture', f'{OUT}/trogg_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- Hands, shanks and feet: faces moved onto new swatches by the bone they follow; the Barbarian's leather vest bared ----
def bare_vest(ob, above):
    """Faces of the leather swatch whose centre is above `above` (the strap and vest, not the belt) onto bare hide."""
    me = ob.data; uv = me.uv_layers.active.data
    zs = []
    for p in me.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        if (r, c) != (0, 6): continue
        zs.append(round((ob.matrix_world @ p.center).z, 2))
        if (ob.matrix_world @ p.center).z <= above: continue
        for i in p.loop_indices: uv[i].uv.x += (S_HIDE[1] - c) / 8; uv[i].uv.y -= (S_HIDE[0] - r) / 4
    print('TROGG vest z', sorted(set(zs)))
bare_vest(bpy.data.objects['Trogg_Body'], 0.74)
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Trogg_Arm{side}'], lambda b, rc: S_PAW if b.startswith(('hand', 'wrist')) else None)
    K.move_faces(bpy.data.objects[f'Trogg_Leg{side}'], lambda b, rc: S_PAW if b.startswith(('foot', 'toes')) else S_SHIN if b.startswith('lowerleg') else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB, CB = {'head': 1.0}, {'chest': 1.0}
# The head: a loft along his facing, from the back of the skull to the flat of the face; its underside is the upper lip
# line. Rings (forward f, height z, half-width, top half-height, bottom half-height), about H0.
H0 = V(0, -0.04, 1.36)
HR = [(-0.17, 0.03, 0.08, 0.08, 0.06), (-0.13, 0.04, 0.16, 0.16, 0.12), (-0.04, 0.04, 0.2, 0.19, 0.15), (0.05, 0.03, 0.2, 0.16, 0.16),
      (0.12, 0.01, 0.185, 0.12, 0.15), (0.17, -0.02, 0.16, 0.085, 0.13), (0.2, -0.03, 0.12, 0.06, 0.11)]
TIP = 0.215
def rx_at(f):
    for a, b in zip(HR, HR[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); return [x + (y - x) * t for x, y in zip(a, b)]
    return list(HR[-1]) if f > HR[-1][0] else list(HR[0])
head = Part('Trogg_Head')
loft(head, S_HEAD, HR, H0, HB, ns=14, back=(0, 0.19, 0.03), tip=(0, -TIP, -0.04),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.19) / (TIP + 0.19))), min(1, max(0, (p.z - (H0.z - 0.16)) / 0.4))))
head.build(smooth=True)

face = Part('Trogg_Face')
# The heavy brow: a thick ridge across the face, overhanging the eyes.
tube(face, S_BROW, [tuple(H0 + V(x, -0.17 + 0.25 * x * x, 0.085 + 0.12 * abs(x) * abs(x))) for x in (-0.16, -0.08, 0.0, 0.08, 0.16)],
     [0.04, 0.055, 0.05, 0.055, 0.04], HB, sides=8)
# The big hooked nose: from between the eyes out and down to a heavy, drooping tip.
tube(face, S_BROW, [tuple(H0 + V(0, -0.19, 0.06)), tuple(H0 + V(0, -0.25, 0.02)), tuple(H0 + V(0, -0.31, -0.035)), tuple(H0 + V(0, -0.29, -0.1))],
     [0.055, 0.07, 0.065, 0.0], HB, sides=8, squash=(1.2, 1))
for s in (1, -1):  # (its flared nostrils)
    ball(face, S_BROW, tuple(H0 + V(s * 0.045, -0.255, -0.055)), (0.035, 0.03, 0.028), HB, rings=4, sides=8)
# The jutting jaw: wide and deep, pushed out past the face in an underbite.
JZ = -0.17
JR = [(-0.06, JZ, 0.15, 0.05, 0.06), (0.06, JZ - 0.005, 0.17, 0.055, 0.07), (0.16, JZ - 0.01, 0.155, 0.055, 0.07), (0.24, JZ, 0.12, 0.05, 0.06)]
loft(face, S_JAW, JR, H0, HB, ns=12, back=(0, 0.08, JZ), tip=(0, -0.26, JZ),
     uv_fn=lambda p: (0.5, min(1, max(0, (p.z - (H0.z + JZ - 0.08)) / 0.14))))
for f in (0.06, 0.16):  # (the dark mouth between the jaws)
    _, z, rx, rt, rb = rx_at(f)
    ball(face, S_GUM, tuple(H0 + V(0, -f, -0.12)), (rx * 0.8, 0.07, 0.05), HB, rings=4, sides=10)
# Jagged teeth up from the jaw's rim (the underbite), two tusks at its corners; a few short teeth down from the lip.
for k, a in enumerate(np.linspace(-1.1, 1.1, 7)):
    p = H0 + V(math.sin(a) * 0.13, -0.17 - math.cos(a) * 0.075, JZ + 0.05)
    L = 0.05 + 0.02 * ((k * 3) % 2)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, -0.005, L * 0.6)), tuple(p + V(0, -0.01, L))], [0.02, 0.016, 0.0], HB, sides=5)
for s in (1, -1):
    p = H0 + V(s * 0.135, -0.13, JZ + 0.04)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(s * 0.01, -0.01, 0.06)), tuple(p + V(s * 0.03, 0.0, 0.12))], [0.03, 0.024, 0.0], HB, sides=6)
for x in (-0.08, -0.03, 0.03, 0.08):
    p = H0 + V(x, -0.205 + 0.6 * x * x, -0.1)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -0.035))], [0.016, 0.0], HB, sides=5)
# Small, fierce amber eyes deep under the brow.
for s in (1, -1):
    ball(face, S_EYE, tuple(H0 + V(s * 0.075, -0.175, 0.035)), 0.034, HB, rings=5, sides=10, front=(s * 0.4, -1, 0.1))
face.build()

# Ears: small, thick and pointed, out to the sides.
ears = Part('Trogg_Ears_L')
blade_geo(ears, S_EAR, tuple(H0 + V(0.18, 0.0, 0.03)), V(1, 0.35, 0.25), V(0, -0.3, 1), 0.16, 0.12, t=0.05, bones=HB,
          bend=V(0, 0.02, 0.03), profile=(0.8, 1.0, 0.9, 0.6, 0.0))
ears.build(); ears.build(mirror=True)

# The beard: a short tuft on the chin.
beard = Part('Trogg_Beard')
for k, a in enumerate(np.linspace(-0.5, 0.5, 3)):
    root = H0 + V(math.sin(a) * 0.14, -0.15 - math.cos(a) * 0.08, JZ - 0.06)
    blade_geo(beard, S_HAIR, tuple(root), V(math.sin(a) * 0.3, -0.25, -1), V(math.cos(a), math.sin(a), 0), 0.1 + 0.03 * (1 - abs(a) / 0.5), 0.09, t=0.05, bones=HB, bend=V(0, 0.04, 0.02))
for s in ():  # (no side whiskers)
    for k in range(3):
        root = H0 + V(s * 0.17, -0.08 + 0.05 * k, -0.07 + 0.03 * k)
        blade_geo(beard, S_HAIR, tuple(root), V(s * 1, 0.2, -0.6 + 0.2 * k), V(0, 0, 1), 0.14, 0.08, t=0.045, bones=HB, bend=V(0, 0.02, -0.03))
beard.build()

# The neck: short and thick, from the top of the chest up into the back of the skull.
neck = Part('Trogg_Neck')
tube(neck, S_HIDE, [(0, 0.03, 1.13), (0, 0.01, 1.22), (0, -0.02, 1.3)], [0.11, 0.11, 0.105], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
neck.build(smooth=True)

# Stone growths: a crest of shards from the brow over the skull and down the neck; clusters on the shoulders, elbows
# and calves. Thick, blunt-pointed, so they read as stone, not fur.
crest = Part('Trogg_Crest')
for k, f in enumerate(np.linspace(0.1, -0.14, 5)):
    _, z, rx, rt, rb = rx_at(f)
    root = H0 + V(0, -f, z + rt - 0.04)
    L = 0.16 + 0.1 * (1 - abs(k - 2) / 2)
    blade_geo(crest, S_STONE, tuple(root), V(0, 0.45 + 0.12 * k, 1), V(1, 0, 0), L, 0.11, t=0.08, bones=HB, bend=V(0, 0.05, -0.02))
    if False:  # (no side rows: Steve found them too hairy)
        for s in (1, -1):
            blade_geo(crest, S_STONE, tuple(root + V(s * rx * 0.5, 0, -0.03)), V(s * 0.6, 0.5 + 0.1 * k, 0.8), V(0, 1, 0), L * 0.7, 0.09, t=0.07, bones=HB, bend=V(0, 0.03, -0.02))
for k, (y, z) in enumerate([(0.12, 1.3), (0.14, 1.18)]):  # (down the back of the neck)
    blade_geo(crest, S_STONE, (0, y, z), V(0, 1, 0.6 - 0.2 * k), V(1, 0, 0), 0.2 - 0.03 * k, 0.12, t=0.08, bones=CB, bend=V(0, 0.03, -0.03))
crest.build()

growth = Part('Trogg_Growths_L')
SH0 = bones['upperarm.l'][0] + V(0.06, 0.02, 0.06)
for d, L in [(V(0.2, 0.3, 1), 0.24), (V(0.7, 0.4, 0.8), 0.2), (V(-0.2, 0.7, 0.7), 0.2), (V(0.5, -0.3, 0.8), 0.16)]:
    blade_geo(growth, S_STONE, tuple(SH0 + V(d.x * 0.04, d.y * 0.04, 0)), d, V(0, 1, -0.2) if abs(d.y) < 0.6 else V(1, 0, 0), L, 0.13, t=0.09,
              bones={'upperarm.l': 0.6, 'chest': 0.4}, bend=V(0, 0.02, -0.02))
el = bones['lowerarm.l'][0]; ft = bones['lowerarm.l'][1]
for k, t in enumerate((0.0, 0.3, 0.6)):  # (along the back of the forearm, from the elbow)
    p = el + (ft - el) * t + V(0, 0.07, 0.03)
    blade_geo(growth, S_STONE, tuple(p), V(-0.3, 1, 0.5), V(1, 0, 0), 0.17 - 0.03 * k, 0.1, t=0.08, bones={'lowerarm.l': 1.0}, bend=V(-0.03, 0, 0))
kn, an = bones['lowerleg.l']
for k, t in enumerate((0.15, 0.6)):  # (on the calves, outward and back)
    p = kn + (an - kn) * t + V(0.05, 0.05, 0)
    blade_geo(growth, S_STONE, tuple(p), V(0.6, 0.8, 0.3), V(0, 0, 1), 0.13 - 0.02 * k, 0.09, t=0.07, bones={'lowerleg.l': 1.0}, bend=V(0, 0, 0.02))
# Stony warts: knobs on the shoulders and upper arms.
for p, r in [(V(0.3, 0.04, 1.14), 0.03), (V(0.38, -0.02, 1.1), 0.025), (V(0.48, 0.04, 1.1), 0.025), (V(0.1, 0.1, 1.06), 0.03)]:
    ball(growth, S_HIDE, tuple(p), r, {'upperarm.l': 0.7, 'chest': 0.3} if p.x > 0.25 else CB, rings=4, sides=6)
growth.build(); growth.build(mirror=True)

# Big claws: three heavy pale claws curling from each fist, three from each foot.
claws = Part('Trogg_Claws_L')
hs = bones['hand.l']
for dz in (-0.06, 0.0, 0.06):
    p0 = hs[1] + V(-0.02, -0.05, dz)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.06, -0.04, -0.01)), tuple(p0 + V(0.08, -0.1, -0.05))], [0.03, 0.022, 0.0], {'hand.l': 1.0}, sides=5)
for dx in (-0.07, 0.0, 0.07):
    p0 = V(0.171 + dx, -0.34, 0.04)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.3, -0.07, -0.005)), tuple(p0 + V(dx * 0.5, -0.12, -0.035))], [0.032, 0.022, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# The loincloth: a long hide flap front and back from the belt, shorter ragged ones round the hips.
loin = Part('Trogg_Loincloth')
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.8: continue
    front = abs(math.cos(a)) > 0.95
    L = 0.34 if front else 0.22 + 0.04 * (i % 2)
    blade_geo(loin, S_LOIN, tuple(V(0, 0.0, 0.58) + V(rad.x * 0.19, rad.y * 0.16, 0)), rad * 0.2 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.24 if front else 0.15, t=0.035,
              bones={'hips': 1.0}, bend=rad * 0.05, profile=(0.95, 1.0, 1.0, 0.9, 0.3))
loin.build()

# The club, in his right hand's weapon slot (+Y along it): a gnarled wooden haft bound with leather, swelling to a
# heavy knotted head studded with stone shards.
club = Part('Trogg_Club')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(club, S_WOOD, [hl(0, -0.16, 0), hl(0, 0.1, 0.005), hl(0.01, 0.3, 0), hl(0, 0.5, -0.01), hl(0, 0.68, 0), hl(0, 0.76, 0)], [0.04, 0.042, 0.06, 0.1, 0.11, 0.0], WB, sides=8)
tube(club, (0, 6), [hl(0, -0.07, 0), hl(0, 0.0, 0), hl(0, 0.08, 0)], [0.05, 0.05, 0.05], WB, sides=6)
M3 = handslot_mw.to_3x3()
for k, (y, a) in enumerate([(0.42, 0.0), (0.5, 2.1), (0.56, 4.2), (0.62, 1.0), (0.66, 3.2), (0.48, 5.3)]):
    d = V(math.cos(a), 0.15, math.sin(a))
    blade_geo(club, S_STONE, hl(d.x * 0.08, y, d.z * 0.08), M3 @ d, M3 @ V(0, 1, 0), 0.09, 0.07, t=0.06, bones=WB, bend=V(0, 0, 0))
club.build(smooth=False)

# ---- Hunched deep: spine and chest bent well forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'lowerarm.l', 'lowerarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])
K.rest_pose_apply('Trogg', {'spine': 30, 'chest': 36, 'head': -60})

K.export('Trogg', OUT, 'trogg')
