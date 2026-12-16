# Builds the Duskmantle Dreadlord (mobs/dreadlord source GLB), the nathrezim of the demon family, in Blender, headless,
# from KayKit's Barbarian: his rig, body, arms and head, and every one of the Adventurers' animations, kept; his hat,
# cape, axes, shield, mug and legs set aside. As the Classic dreadlords (Lord Banehollow in Felwood, the Tainted Scar's
# Dreadlords, Balnazzar in Stratholme, Varimathras in the Undercity; reference brief: mobs/dreadlord/reference-brief.md
# on the models branch), what sells him at phone distance:
#   - a tall, lean, upright demon lord, a head taller than a felguard;
#   - great bat's wings from the shoulder blades, the wrists high over his head, violet membranes on dark spars;
#   - long horns swept back and up from the brow, long pointed ears, a gaunt pale lilac face, fangs, glowing green eyes;
#   - dark teal ornate plate: ribbed breastplate, huge layered pauldrons with hooked spikes, bracers; pale trim, a green
#     gem at the belt and on each pauldron;
#   - a long violet tabard down the front, a skull on it;
#   - goat legs (the shared satyr's: lengthened bones, fur thighs, the hock back, cloven hooves), plated at the thigh;
#   - long bladed claws on bare hands (he fights with them; no weapon).
#
# One material (the Barbarian's atlas repainted) and dreadlord_glow (eyes, gems). Two colour variants' atlases are
# written too: dreadlord-variant-a (red wings, gold plate: Razelikh, the Dreadcallers) and -variant-b (dark: Balnazzar).
#
#   python scripts/blender/dreadlord.py <KayKit Adventurers dir> <out dir>
# writes <out>/dreadlord.glb (every clip; scripts/build-models.mjs keeps the game's), dreadlord.blend and the atlases.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball
import dragonkit as dk
from body import slim_body
from head import ground_head, HEAD

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Dreadlord_Rig'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a dreadlord doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere',
          'Barbarian_LegLeft', 'Barbarian_LegRight']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for a, b in [('Barbarian_Body', 'Dreadlord_Body'), ('Barbarian_ArmLeft', 'Dreadlord_ArmLeft'), ('Barbarian_ArmRight', 'Dreadlord_ArmRight'),
             ('Barbarian_Head', 'Dreadlord_Head')]:
    bpy.data.objects[a].name = b
BASE = [bpy.data.objects[n] for n in ['Dreadlord_Body', 'Dreadlord_ArmLeft', 'Dreadlord_ArmRight', 'Dreadlord_Head']]

mat = bpy.data.materials['barbarian_texture']; mat.name = 'dreadlord'
px = K.setup(rig, bpy.data.images['barbarian_texture'], mat)
SW, SH = K.SW, K.SH
def mot(a=0.06): return K.blotch(SH, SW, amt=a)
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local

# ---- Long legs (as the satyr's): the leg bones lengthened, the hips (and all above) raised so every clip still plants
# the hooves ----
def apply_pose(objs):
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

LEG = 1.45
rise = (bh('upperleg.l').z - bh('foot.l').z) * (LEG - 1)
rig.data.pose_position = 'POSE'
for side in ('l', 'r'):
    rig.pose.bones[f'upperleg.{side}'].scale = (1, LEG, 1)
    rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(0, 0, rise)
apply_pose(BASE)
for side in ('l', 'r'): rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r', 'kneeIK.l', 'kneeIK.r'):
    b = rig.data.edit_bones[n]; dz = rise if 'knee' not in n else rise * 0.5
    b.head.z += dz; b.tail.z += dz
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- The shared slim body and head; lean arms, long bony hands ----
slim_body(rig, BASE, dict(torso=(0.74, 0.78), limbs=0.74, hands=0.85))
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BASE[:3]:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, B[f'wrist.{s}'][0], 1.3)
    K.grow(o, {'chest'}, B['chest'][0] + V(0, 0.02, 0.0), 1.08)
ground_head(rig, BASE, dict(HEAD, ear=0.01, jaw=0.62, lower=1.18, scale=0.6))  # (a gaunt, pointed jaw; his own long
# ears; the head much smaller than the shared one (Steve, 2026-12-16), so the horns and wings dominate)
for o in BASE: o.data.update()

# ---- Palettes (from the census sheet: the commonest look is the violet one) ----
PAL = dict(
    skin=(rgb(84, 74, 112), rgb(196, 184, 222)),          # pale lilac-grey, as Diathorus, Vagath, the Defilers
    plate=(rgb(10, 20, 26), rgb(34, 66, 74), rgb(120, 200, 196)),   # dark teal-black plate, a pale teal sheen
    trim=(rgb(60, 90, 96), rgb(150, 196, 196), rgb(236, 255, 250)),  # pale teal-silver trim
    wing=(rgb(46, 16, 70), rgb(118, 58, 170), rgb(206, 140, 236)),  # violet membranes
    spar=(rgb(20, 14, 26), rgb(70, 56, 80)),
    cloth=(rgb(46, 10, 58), rgb(128, 44, 150)),            # the tabard: deep violet
    fur=(rgb(28, 18, 14), rgb(80, 54, 40), rgb(140, 100, 74)),   # the goat legs: dark brown
    horn=(rgb(16, 14, 20), rgb(70, 64, 80), rgb(200, 196, 210)),
    hoof=(rgb(20, 18, 22), rgb(70, 64, 70), rgb(150, 140, 146)),
    emblem=rgb(226, 220, 200),
    eye=(0.45, 1.0, 0.3),
)
VARIANTS = {
    # red wings and gold-bronze plate (Razelikh, Lothros, the Dreadcallers)
    'variant-a': dict(PAL, skin=(rgb(110, 92, 96), rgb(236, 222, 222)), plate=(rgb(40, 18, 8), rgb(130, 72, 24), rgb(250, 200, 110)),
                      trim=(rgb(110, 70, 20), rgb(226, 176, 80), rgb(255, 240, 190)), wing=(rgb(70, 10, 20), rgb(170, 40, 50), rgb(240, 120, 110)),
                      cloth=(rgb(80, 14, 10), rgb(190, 50, 30))),
    # dark: blue-black skin and plate, rust wings (Balnazzar, the Tainted Scar's Dreadlord)
    'variant-b': dict(PAL, skin=(rgb(22, 26, 44), rgb(84, 96, 140)), plate=(rgb(8, 10, 12), rgb(34, 38, 44), rgb(120, 130, 140)),
                      trim=(rgb(60, 44, 20), rgb(150, 110, 50), rgb(230, 200, 130)), wing=(rgb(40, 14, 10), rgb(110, 44, 30), rgb(190, 100, 70)),
                      cloth=(rgb(30, 30, 20), rgb(90, 96, 40))),
}

# Swatches: the Barbarian's own (head skin, hair, eyes, buckle, strap, belt, tunic, sleeves, fur trim, trousers,
# gloves) and new ones for the new parts (row 3 and the weapons' swatches, free now).
S_SKIN, S_HAIR, S_EYE, S_BUCKLE, S_STRAP, S_BELT = (0, 0), (0, 1), (0, 2), (0, 3), (0, 6), (0, 7)
S_SHIRT, S_SLEEVE, S_TRIM0, S_TROUSER, S_GLOVE = (1, 0), (1, 1), (1, 2), (1, 7), (2, 7)
S_FUR, S_TUFT, S_HOOF, S_HORN, S_CLAW, S_CLOTH = (0, 4), (0, 5), (1, 3), (1, 4), (1, 5), (1, 6)
S_PLATE, S_GOLD, S_MEMB, S_SPAR, S_EMBLEM, S_PLATE2, S_BSKIN = (2, 0), (2, 1), (2, 2), (2, 4), (2, 5), (2, 6), (3, 0)

def paint_atlas(P):
    SD, SL = P['skin']; PD, PM, PL = P['plate']; TD, TM, TL = P['trim']; WD, WM, WL = P['wing']
    CD, CL = P['cloth']; FD, FM, FL = P['fur']; HD, HM, HL = P['horn']; OD, OM, OL = P['hoof']
    SM = mix(SD, SL, 0.55)
    # skin: the head (KayKit paints the face flat), bare arms and hands, built skin
    K.recolour(*S_SKIN, SD, SL, 0.04)
    K.recolour(*S_HAIR, SD * 0.9, SM, 0.04)          # (bald: the Barbarian's hair and beard are skin, a pointed chin)
    K.paint(S_BSKIN, lambda u, v: mix(SD, SL, ss(0.0, 0.9, v)) * mot(0.04))
    K.recolour(*S_SLEEVE, SD, SL * 0.95, 0.05)
    K.recolour(*S_GLOVE, SD * 0.85, SL * 0.85, 0.05)
    K.paint(S_EYE, lambda u, v: mix(rgb(60, 160, 40), rgb(220, 255, 180), ss(0.4, 1, v) * 0.6))
    # plate: the tunic painted as a ribbed breastplate (dark, ribs lit along their tops), the strap and belt as plate
    def plate(u, v, ribs=0):
        col = mix(PD, PM, ss(0.0, 0.8, v)) * mot(0.05)
        if ribs:
            r = np.abs(((v * ribs) % 1) - 0.5) * 2
            col = col * (0.75 + 0.25 * ss(0.2, 0.7, r)) + (PL - PM)[None, None] * ss(0.85, 1.0, r) * 0.45
        return col + (PL - PM)[None, None] * ss(0.88, 1.0, v) * 0.6
    K.paint(S_SHIRT, lambda u, v: plate(u, v, 5))
    K.paint(S_PLATE, lambda u, v: plate(u, v))
    K.paint(S_PLATE2, lambda u, v: mix(PD * 0.8, PM * 0.8, ss(0, 1, v)) * mot(0.05))
    K.paint(S_STRAP, lambda u, v: plate(u, v))
    K.paint(S_BELT, lambda u, v: mix(PD, PM, ss(0, 1, v)) * 0.9)
    K.paint(S_TRIM0, lambda u, v: mix(TD, TM, ss(0, 1, v)))
    K.paint(S_TROUSER, lambda u, v: mix(FD, FM, ss(0, 1, v)) * mot(0.08))
    K.paint(S_GOLD, lambda u, v: mix(TD, TM, ss(0.0, 0.6, v)) + (TL - TM)[None, None] * ss(0.8, 1.0, v) * 0.8)
    K.recolour(*S_BUCKLE, TD, TL)
    # the tabard: violet, darker at its edges and hem, a pale skull near the top (u across, v up)
    def cloth(u, v):
        col = mix(CD, CL, ss(0.0, 0.9, v)) * (1 - 0.35 * ss(0.6, 1, np.abs(u - 0.5) * 2)) * mot(0.06)
        x, y = (u - 0.5), (0.27 - v) * 2.6
        skull = (np.hypot(x / 0.3, y / 0.26) < 1) | ((np.abs(x) < 0.17) & (y < -0.12) & (y > -0.36))
        sock = (np.hypot((np.abs(x) - 0.12) / 0.085, (y + 0.02) / 0.085) < 1) | ((np.abs(x) < 0.03) & (y < -0.1) & (y > -0.18))
        sock = sock | ((np.abs(((x + 0.5) * 12) % 1 - 0.5) < 0.12) & (y < -0.27) & (y > -0.36))
        col = mix(col, P['emblem'], skull * 0.95)
        col = mix(col, CD * 0.5, sock * 1.0)
        return col + (TM - CL)[None, None] * (ss(0.04, 0.0, v) + ss(0.93, 0.97, np.abs(u - 0.5) * 2)) * 0.8
    K.paint(S_CLOTH, cloth)
    K.paint(S_EMBLEM, lambda u, v: mix(rgb(30, 90, 20), rgb(190, 255, 150), ss(0, 1, v)))
    # membranes: dark at the arm, lighter out to the trailing edge, fine veins (u out from the wrist, v across)
    def memb(u, v):
        col = mix(WD, WM, ss(0.0, 0.7, u)); col = mix(col, WL, ss(0.75, 1.0, u) * 0.5)
        vein = np.abs(((v * 3) % 1) - 0.5) < 0.04
        return col * (1 - 0.25 * vein) * mot(0.05)
    K.paint(S_MEMB, memb)
    K.paint(S_SPAR, lambda u, v: mix(P['spar'][0], P['spar'][1], ss(0, 1, v)))
    def fur(u, v):
        strands = 0.5 + 0.5 * np.sin(u * 2 * np.pi * 6 + np.sin(v * 7) * 1.2)
        col = mix(FD, FM, ss(0.0, 0.7, v) * 0.6 + 0.4 * strands)
        return (col + (FL - FM)[None, None] * (strands > 0.8) * ss(0.3, 1.0, v) * 0.6) * mot(0.06)
    K.paint(S_FUR, fur)
    K.paint(S_TUFT, lambda u, v: (mix(FD, FM, ss(0.0, 0.5, v)) + (FL - FM)[None, None] * ss(0.6, 1.0, v) * 0.7) * (1 - 0.3 * ss(0.4, 1, np.abs(u - 0.5) * 2)))
    K.paint(S_HOOF, lambda u, v: mix(OD, OM, ss(0.0, 0.7, v)) + (OL - OM)[None, None] * ss(0.8, 0.95, v) * 0.8)
    K.paint(S_HORN, lambda u, v: mix(mix(HD, HM, ss(0.0, 0.5, v)), HL, ss(0.6, 1.0, v))
            * (0.78 + 0.22 * ss(0.3, 0.7, np.abs(((v * 10) % 1) - 0.5) * 2)))
    K.paint(S_CLAW, lambda u, v: mix(rgb(20, 18, 24), rgb(220, 214, 226), ss(0.1, 0.95, v)))

base_px = px.copy()
for vname, VP in VARIANTS.items():
    paint_atlas(VP); K.save(f'dreadlord_{vname}', f'{OUT}/dreadlord-{vname}_texture.png'); px[:] = base_px
paint_atlas(PAL)
img = K.save('dreadlord_texture', f'{OUT}/dreadlord_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# The Barbarian's bandolier and fur cuffs: onto plate; his hips' faces (the trousers' top) onto the dark under-armour.
K.move_faces(bpy.data.objects['Dreadlord_Body'], lambda b, sw: S_SHIRT if sw in (S_STRAP, S_TRIM0) and b in ('chest', 'spine') else None)
for nm in ('Dreadlord_ArmLeft', 'Dreadlord_ArmRight'):
    K.move_faces(bpy.data.objects[nm], lambda b, sw: S_SLEEVE if sw in (S_STRAP, S_BUCKLE) else (S_GOLD if sw == S_TRIM0 else None))

# ---- The eyes glow: the head's eye faces onto a second, glowing material ----
GLOW = K.glow('dreadlord_glow', PAL['eye'], 0.8)
headm = bpy.data.objects['Dreadlord_Head']
headm.data.materials.append(GLOW)
uvl = headm.data.uv_layers.active.data
def swatch_of(p):
    u = sum(uvl[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvl[i].uv.y for i in p.loop_indices) / p.loop_total
    return (3 - int(v * 4), int(u * 8))
eyes, hair = [], []
for p in headm.data.polygons:
    s = swatch_of(p)
    if s == S_EYE: p.material_index = 1; eyes.append(headm.matrix_world @ p.center)
    if s == S_HAIR: hair.append(headm.matrix_world @ p.center)

hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv); HBOT = min(p.z for p in hv)
HFRONT = min(p.y for p in hv); HBACK = max(p.y for p in hv); HX = max(p.x for p in hv)
EYE_Z = sum(p.z for p in eyes) / len(eyes); EYE_Y = min(p.y for p in eyes); EYE_X = max(abs(p.x) for p in eyes)
print('DREADLORD head', round(HBOT, 3), round(HTOP, 3), 'front', round(HFRONT, 3), 'back', round(HBACK, 3), 'x', round(HX, 3),
      'eyes', round(EYE_X, 3), round(EYE_Y, 3), round(EYE_Z, 3))
for n in ('hips', 'spine', 'chest', 'head', 'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l'):
    print('  bone', n, tuple(round(x, 3) for x in bh(n)))

HB = {'head': 1.0}
CB = {'chest': 1.0}

# The body's half-width and depth round a height (for fitting the armour).
BODY = BASE[0]
def extent(z, dz=0.07):
    xs, ys = [], []
    for v in BODY.data.vertices:
        p = BODY.matrix_world @ v.co
        if abs(p.z - z) < dz: xs.append(abs(p.x)); ys.append(p.y)
    return (max(xs), min(ys), max(ys)) if xs else (0.2, -0.15, 0.15)

# ---- The horns (Steve, 2026-12-16: bigger, bending outwards and up): great horns from the top of the temples, out to
# the sides, then curving up, the tips turning a little in and back ----
horns = Part('Dreadlord_Horns_L')
p0 = V(HX * 0.55, (EYE_Y + HBACK) / 2 - 0.02, HTOP - 0.04)
pts = [p0, p0 + V(0.1, 0.02, 0.03), p0 + V(0.22, 0.05, 0.05), p0 + V(0.33, 0.08, 0.13), p0 + V(0.39, 0.1, 0.27),
       p0 + V(0.39, 0.11, 0.43), p0 + V(0.34, 0.14, 0.58), p0 + V(0.27, 0.18, 0.68)]
tube(horns, S_HORN, [tuple(p) for p in pts], [0.1, 0.095, 0.085, 0.072, 0.058, 0.044, 0.026, 0.0], HB, sides=10)
horns.build(smooth=True); horns.build(mirror=True, smooth=True)

# ---- Ears: long, pointed, swept up and back ----
ears = Part('Dreadlord_Ears_L')
er = V(HX - 0.03, EYE_Y + 0.15, EYE_Z - 0.01)
blade_geo(ears, S_BSKIN, tuple(er), V(1, 0.9, 0.7), V(0, 0.3, 1), 0.34, 0.12, t=0.04, bones=HB,
          bend=V(0, 0.04, 0.03), profile=(0.9, 1.0, 0.75, 0.45, 0.0))
ears.build(); ears.build(mirror=True)

# ---- Fangs: two long ones down from the upper lip ----
fangs = Part('Dreadlord_Fangs')
MZ = HBOT + (EYE_Z - HBOT) * 0.42
for s in (1, -1):
    tube(fangs, S_CLAW, [(s * 0.035, HFRONT + 0.035, MZ + 0.02), (s * 0.033, HFRONT + 0.025, MZ - 0.03), (s * 0.03, HFRONT + 0.03, MZ - 0.07)],
         [0.014, 0.01, 0.0], HB, sides=5, v0=1.0, v1=0.9)
fangs.build()

# ---- Claws: four long blades out of each hand, a bony knuckle ridge ----
arm = Part('Dreadlord_Claws_L')
hd = bh('hand.l')
for k, dy in enumerate((-0.07, -0.025, 0.02, 0.065)):
    c0 = hd + V(0.15, dy * 1.1, 0.0)
    L = 1.0 if k in (1, 2) else 0.82
    tube(arm, S_CLAW, [tuple(c0), tuple(c0 + V(0.1 * L, dy * 0.3, -0.02)), tuple(c0 + V(0.2 * L, dy * 0.55, -0.08)), tuple(c0 + V(0.24 * L, dy * 0.6, -0.17 * L))],
         [0.026, 0.022, 0.013, 0.0], {'hand.l': 1.0}, sides=5, v0=0.1, v1=1.0)
arm.build(); arm.build(mirror=True)

# ---- Bracers: dark plate down each forearm, flared at the elbow with a hooked fin, pale trim at the wrist ----
brc = Part('Dreadlord_Bracers_L')
a0, a1 = bh('lowerarm.l'), bh('wrist.l')
d = a1 - a0
LB = {'lowerarm.l': 1.0}
tube(brc, S_PLATE, [tuple(a0 + d * 0.12), tuple(a0 + d * 0.45), tuple(a0 + d * 1.0)], [0.085, 0.075, 0.068], LB, sides=10)
tube(brc, S_GOLD, [tuple(a0 + d * 0.92), tuple(a0 + d * 1.02)], [0.074, 0.074], LB, sides=10)
tube(brc, S_GOLD, [tuple(a0 + d * 0.1), tuple(a0 + d * 0.18)], [0.09, 0.09], LB, sides=10)
tube(brc, S_PLATE, [tuple(a0 + d * 0.3 + V(0, 0.05, 0.02)), tuple(a0 + d * 0.15 + V(0, 0.14, 0.04)), tuple(a0 + V(-0.04, 0.22, 0.08))], [0.035, 0.025, 0.0], LB, sides=6)
brc.build(); brc.build(mirror=True)

# ---- Pauldrons: huge, layered, a hooked spike curling up from each, a green gem set in the front ----
pau = Part('Dreadlord_Pauldron_L')
gems = Part('Dreadlord_Gems', GLOW)
SHL = bh('upperarm.l')
PB = {'upperarm.l': 0.7, 'chest': 0.3}
PC = SHL + V(0.08, 0.0, 0.1)
ball(pau, S_PLATE, tuple(PC), (0.25, 0.26, 0.15), PB, rings=5, sides=12)
tube(pau, S_GOLD, [tuple(PC + V(0, 0, -0.025)), tuple(PC + V(0, 0, -0.005))], [0.255, 0.265], PB, sides=12, squash=(0.95, 1.0))
ball(pau, S_PLATE, tuple(PC + V(0.1, 0, -0.1)), (0.22, 0.24, 0.11), PB, rings=4, sides=12)
tube(pau, S_GOLD, [tuple(PC + V(0.1, 0, -0.125)), tuple(PC + V(0.1, 0, -0.1))], [0.225, 0.245], PB, sides=12)
ball(pau, S_PLATE, tuple(PC + V(0.19, 0, -0.19)), (0.17, 0.21, 0.09), PB, rings=4, sides=12)
# the hooked spike: up and out, curling back
sp = [PC + V(0.02, 0.03, 0.1), PC + V(0.1, 0.05, 0.26), PC + V(0.18, 0.12, 0.38), PC + V(0.2, 0.25, 0.44)]
tube(pau, S_HORN, [tuple(p) for p in sp], [0.07, 0.05, 0.028, 0.0], PB, sides=6)
# a smaller fin at the front
tube(pau, S_PLATE, [tuple(PC + V(0.08, -0.12, 0.04)), tuple(PC + V(0.14, -0.18, 0.12)), tuple(PC + V(0.2, -0.16, 0.18))], [0.035, 0.02, 0.0], PB, sides=5)
ball(gems, S_EMBLEM, tuple(PC + V(0.05, -0.25, 0.0)), (0.045, 0.026, 0.045), PB, rings=4, sides=8)
pau.build(smooth=False); pau.build(mirror=True)

# ---- The breastplate: a raised ridge down the sternum, ribs across the chest in pale trim, a high collar behind the
# neck; a belt with a gem ----
brp = Part('Dreadlord_Breast')
CH = bh('chest'); HP = bh('hips')
cx, cy0, cy1 = extent(CH.z + 0.08)
# the high collar: a curved plate behind the neck, open at the front, its points swept up
NK = bh('head')
for i in range(7):
    a = math.pi * (0.1 + 0.8 * i / 6)
    pnt = V(math.cos(a) * 0.17, math.sin(a) * 0.13 + 0.02, NK.z - 0.08)
    tube(brp, S_PLATE, [tuple(pnt), tuple(pnt + V(math.cos(a) * 0.04, math.sin(a) * 0.04, 0.13 + 0.04 * math.sin(a)))], [0.05, 0.015], CB, sides=5)
# the sternum ridge and rib bands over the tunic's ribbed plate
fz = [CH.z + 0.2, CH.z + 0.08, CH.z - 0.06, CH.z - 0.2]
fy = [extent(z)[1] - 0.012 for z in fz]
tube(brp, S_GOLD, [(0, y, z) for y, z in zip(fy, fz)], [0.025, 0.028, 0.026, 0.022], [CB, CB, {'chest': 0.6, 'spine': 0.4}, {'spine': 1.0}], sides=6)
for k, z in enumerate((CH.z + 0.12, CH.z + 0.0, CH.z - 0.12)):
    x, y0, y1 = extent(z)
    for s in (1, -1):
        pts_ = [(s * 0.02, y0 - 0.01, z + 0.02), (s * x * 0.55, y0 + 0.01, z - 0.02), (s * x * 0.95, (y0 + y1) / 2 - 0.02, z - 0.06)]
        tube(brp, S_PLATE2, pts_, [0.02, 0.02, 0.015], CB if k < 2 else {'chest': 0.6, 'spine': 0.4}, sides=5)
# the belt: a band at the hips, a gem in the buckle
bz = HP.z + 0.12
x, y0, y1 = extent(bz)
ball(brp, S_GOLD, (0, y0 - 0.025, bz), (0.07, 0.035, 0.06), {'hips': 1.0}, rings=4, sides=10)
ball(gems, S_EMBLEM, (0, y0 - 0.055, bz), (0.035, 0.02, 0.035), {'hips': 1.0}, rings=4, sides=8)
# the tabard: a long violet panel down the front from the belt to the shins, and a shorter one behind
blade_geo(brp, S_CLOTH, (0, y0 - 0.03, bz - 0.02), V(0, -0.12, -1), V(1, 0, 0), 0.78, 0.3, t=0.03, bones={'hips': 1.0},
          bend=V(0, -0.02, 0), profile=(1.0, 1.0, 1.0, 0.95, 0.75))
blade_geo(brp, S_CLOTH, (0, y1 + 0.03, bz - 0.02), V(0, 0.15, -1), V(1, 0, 0), 0.55, 0.3, t=0.03, bones={'hips': 1.0},
          bend=V(0, 0.03, 0), profile=(1.0, 1.0, 1.0, 0.95, 0.75))
# tassets: plate over each hip
for s in (1, -1):
    blade_geo(brp, S_PLATE, (s * (x - 0.01), -0.01, bz - 0.01), V(s * 0.4, -0.05, -1), V(0, 1, 0), 0.26, 0.24, t=0.05,
              bones={'hips': 0.4, ('upperleg.l' if s > 0 else 'upperleg.r'): 0.6}, bend=V(s * 0.04, 0, 0), profile=(1.0, 1.0, 0.95, 0.8, 0.1))
brp.build()
gems.build()

# ---- Goat legs (the satyr's): fur thighs, the knee forward, the hock back, a thin cannon and a cloven hoof; a plate
# over the knee ----
leg = Part('Dreadlord_Leg_L')
HIP, KNEE, ANK, TOE = bh('upperleg.l'), bh('lowerleg.l'), bh('foot.l'), bh('toes.l')
x = HIP.x
UL, LL, FT, TS = {'upperleg.l': 1.0}, {'lowerleg.l': 1.0}, {'foot.l': 1.0}, {'toes.l': 1.0}
kn = V(x, KNEE.y - 0.13, KNEE.z + 0.05)
hock = V(x, ANK.y + 0.15, ANK.z + 0.1)
fet = V(x, ANK.y - 0.07, 0.075)
tube(leg, S_FUR, [tuple(HIP + V(0, 0.01, 0.07)), tuple(HIP + V(0, -0.01, -0.06)), tuple(HIP.lerp(kn, 0.55) + V(0, 0.01, 0)), tuple(kn + V(0, 0.01, 0.05))],
     [0.09, 0.12, 0.105, 0.075], [{'upperleg.l': 0.6, 'hips': 0.4}, UL, UL, {'upperleg.l': 0.5, 'lowerleg.l': 0.5}], sides=10)
tube(leg, S_FUR, [tuple(kn + V(0, 0.005, 0.02)), tuple(kn.lerp(hock, 0.5)), tuple(hock)], [0.07, 0.06, 0.05], [{'upperleg.l': 0.3, 'lowerleg.l': 0.7}, LL, LL], sides=8)
tube(leg, S_FUR, [tuple(hock), tuple(hock.lerp(fet, 0.5)), tuple(fet)], [0.046, 0.04, 0.044], [LL, {'lowerleg.l': 0.4, 'foot.l': 0.6}, FT], sides=7, v0=0.4, v1=0.7)
# shaggy fur round the shin, a fringe at the hock and over the hoof
for t in (0.25, 0.7):
    c = kn.lerp(hock, t)
    for k in range(7):
        a = 2 * math.pi * (k + 0.5 * t) / 7; rad = V(math.sin(a), -math.cos(a), 0)
        blade_geo(leg, S_TUFT, tuple(c + rad * 0.05), rad * 0.3 + V(0, 0.2, -1), rad.cross(V(0, 0, 1)), 0.17, 0.09, t=0.04,
                  bones=LL, bend=rad * 0.03, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
for dx in (-0.04, 0.04):
    blade_geo(leg, S_TUFT, tuple(hock + V(dx, 0.03, 0.05)), V(dx, 0.5, -1), V(1, 0, 0), 0.2, 0.1, t=0.04, bones=LL, bend=V(0, 0.02, -0.02))
for k in range(9):
    a = 2 * math.pi * k / 9; rad = V(math.sin(a), -math.cos(a), 0)
    blade_geo(leg, S_TUFT, tuple(fet + V(0, 0, 0.07) + rad * 0.05), rad * 0.45 + V(0, 0, -1), rad.cross(V(0, 0, 1)), 0.13, 0.075, t=0.03,
              bones=FT, bend=rad * 0.02, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
for dx in (-0.034, 0.034):
    hb = V(x + dx, fet.y - 0.05, 0.045)
    ball(leg, S_HOOF, tuple(hb), (0.04, 0.075, 0.048), {'foot.l': 0.6, 'toes.l': 0.4}, rings=5, sides=8)
    tube(leg, S_HOOF, [tuple(hb + V(0, -0.04, 0)), tuple(hb + V(dx * 0.3, -0.1, -0.02)), tuple(hb + V(dx * 0.5, -0.135, -0.04))],
         [0.04, 0.03, 0.0], TS, sides=6, v0=0.6, v1=1.0)
# the thigh plate (cuisse) and a spiked knee cop
tube(leg, S_PLATE, [tuple(HIP.lerp(kn, 0.15) + V(0, -0.02, 0)), tuple(HIP.lerp(kn, 0.55) + V(0, -0.015, 0)), tuple(kn + V(0, -0.01, 0.07))],
     [0.13, 0.12, 0.09], [UL, UL, {'upperleg.l': 0.6, 'lowerleg.l': 0.4}], sides=10)
tube(leg, S_GOLD, [tuple(kn + V(0, -0.01, 0.06)), tuple(kn + V(0, -0.01, 0.085))], [0.095, 0.1], {'upperleg.l': 0.6, 'lowerleg.l': 0.4}, sides=10)
KC = kn + V(0, -0.06, 0.0)
ball(leg, S_PLATE, tuple(KC), (0.07, 0.05, 0.07), {'upperleg.l': 0.5, 'lowerleg.l': 0.5}, rings=4, sides=8)
tube(leg, S_HORN, [tuple(KC + V(0, -0.03, 0.0)), tuple(KC + V(0, -0.1, 0.05)), tuple(KC + V(0, -0.13, 0.14))], [0.03, 0.02, 0.0],
     {'upperleg.l': 0.5, 'lowerleg.l': 0.5}, sides=5)
# a greave down the front of the shin
tube(leg, S_PLATE, [tuple(kn.lerp(hock, 0.1) + V(0, -0.03, 0)), tuple(kn.lerp(hock, 0.55) + V(0, -0.035, 0)), tuple(kn.lerp(hock, 0.92) + V(0, -0.02, 0))],
     [0.07, 0.065, 0.055], LL, sides=8, squash=(1.0, 0.7))
leg.build(smooth=True); leg.build(mirror=True, smooth=True)

# ---- The wings: new bones from the shoulder blades (arm, forearm and four fingers each, on the chest), the dragon
# kit's membranes on them, held high and spread, the wrists over the head ----
cxb, cyb0, cyb1 = extent(CH.z + 0.14)
R0 = V(0.1, cyb1 - 0.02, CH.z + 0.16)
def wp(x, y, z): return (x, y, z)
P = dict(
    wing=[tuple(R0), wp(0.38, 0.42, CH.z + 0.62), wp(0.72, 0.55, CH.z + 1.02)],
    fingers=[wp(1.45, 0.5, CH.z + 0.92), wp(1.6, 0.62, CH.z + 0.35), wp(1.38, 0.68, CH.z - 0.3), wp(0.85, 0.6, CH.z - 0.68)],
    wing_attach=wp(0.14, 0.3, CH.z - 0.5),
)
print('WING root', tuple(round(c, 3) for c in R0), 'wrist', P['wing'][2])
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
ebs = rig.data.edit_bones
def nb(n, h, t, parent):
    b = ebs.new(n); b.head = V(*h); b.tail = V(*t); b.parent = ebs[parent]; b.use_connect = False; b.use_deform = True
for s, sx in (('L', 1), ('R', -1)):
    m = lambda p: (p[0] * sx, p[1], p[2])
    Wj = P['wing']
    nb(f'wing1.{s}', m(Wj[0]), m(Wj[1]), 'chest'); nb(f'wing2.{s}', m(Wj[1]), m(Wj[2]), f'wing1.{s}')
    for i, t in enumerate(P['fingers']): nb(f'finger{i}.{s}', m(Wj[2]), m(t), f'wing2.{s}')
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
segs = dk.bone_segs(rig)
mem = dk.Part('Membrane', smooth=True); spar = dk.Part('Spars', smooth=True)
dk.wing(mem, spar, P, None, grid=(7, 5), sag=0.3, spar_r=(0.04, 0.018))
wobs = []
for mirror in (False, True):
    wobs.append(dk.build_part(mem, rig, segs, mat, mirror, 0.018))
    wobs.append(dk.build_part(spar, rig, segs, mat, mirror, 0))
wing = dk.join(wobs, 'Dreadlord_Wings')
wing.parent = rig; wing.modifiers.new('Armature', 'ARMATURE').object = rig
# the kit's region and place UVs onto the atlas's swatches
regl = wing.data.uv_layers['reg']; parl = wing.data.uv_layers['par']
uvw = wing.data.uv_layers.new(name='UVMap')
for p in wing.data.polygons:
    for li in p.loop_indices:
        r = int(regl.data[li].uv[0] * 16)
        pu, pv = parl.data[li].uv
        if r == dk.R_MEMBRANE: uvw.data[li].uv = K.swatch_uv(S_MEMB, min(1, max(0, pu)), (pv * 8) % 1)
        elif r == dk.R_HORN: uvw.data[li].uv = K.swatch_uv(S_CLAW, 0.5, 0.8)
        else: uvw.data[li].uv = K.swatch_uv(S_SPAR, 0.5, 0.5)
for n in ('reg', 'par'): wing.data.uv_layers.remove(wing.data.uv_layers[n])
uvw.active = True; uvw.active_render = True

# ---- The wings' motion, keyed into the clips the game plays (the KayKit clips leave the new bones at rest) ----
rig.data.pose_position = 'POSE'
rig.animation_data_create()
poser = dk.Poser(rig)
rad = math.radians
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)
def wing_pose(up, mid=0.0, sweep=0.0, fold=0.0):
    """Both wings: the arm raised `up` degrees, the forearm bent up by mid, swept back by sweep, the fingers folded down."""
    d = {}
    for s, Xs in (('L', 1), ('R', -1)):
        d[f'wing1.{s}'] = [(Y_, -Xs * rad(up)), (Z_, Xs * rad(sweep))]
        d[f'wing2.{s}'] = [(Y_, -Xs * rad(mid))]
        for i in range(4): d[f'finger{i}.{s}'] = [(Y_, Xs * rad(fold * (0.5 + 0.25 * i)))]
    return d
def key_wings(clip, fn):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(6, int(round(f1 - f0)))
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n; t = k / n
        for b, rots in fn(t).items():
            pb = rig.pose.bones[b]; pb.rotation_quaternion = poser.q(b, rots)
            pb.keyframe_insert('rotation_quaternion', frame=fr)
TAU = math.tau
def sm(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
ATTACK = 'Dualwield_Melee_Attack_Slice'
key_wings('Idle', lambda t: wing_pose(3 * math.sin(TAU * t), 3 * math.sin(TAU * t - 0.7), 0, 3 * math.sin(TAU * t - 1.2)))
key_wings('Running_A', lambda t: wing_pose(-6 + 8 * math.sin(2 * TAU * t), 5 * math.sin(2 * TAU * t - 0.9), 14, 8 + 4 * math.sin(2 * TAU * t - 1.4)))
def rake(t):
    if t < 0.42: e = sm(t / 0.42); return wing_pose(18 * e, 10 * e, -8 * e, -6 * e)
    k = sm((t - 0.42) / 0.2); r = sm((t - 0.62) / 0.38)
    return wing_pose(18 - 34 * k + 16 * r, 10 - 18 * k + 8 * r, -8 + 12 * k - 4 * r, -6 + 12 * k - 6 * r)
key_wings(ATTACK, rake)
key_wings('Hit_A', lambda t: wing_pose(14 * math.sin(math.pi * t), 8 * math.sin(math.pi * t), 6 * math.sin(math.pi * t), -6 * math.sin(math.pi * t)))
key_wings('Death_A', lambda t: wing_pose(-34 * sm(t * 1.3), -22 * sm(t * 1.3), 24 * sm(t * 1.3), 30 * sm(t * 1.2)))
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)
rig.data.pose_position = 'REST'

K.export('Dreadlord', OUT, 'dreadlord')
