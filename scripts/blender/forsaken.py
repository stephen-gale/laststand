# Builds the Deathless (the game's own take on the risen-dead race of Classic WoW: the free undead, gaunt and
# rotting, still wearing their old armour and robes) in Blender, headless, on KayKit's rig, every Adventurers
# animation kept. Two roles, one script (`role` picks which):
#
#   warden   Deathless Warden: the Knight (his plate, now grey scale mail with violet bands), cape, swords and
#            shields set aside, his helm kept (blackened iron, violet trim). An iron breastplate, heavy spiked
#            pauldrons over a thin ragged lavender shawl, bone breaking through at elbows and knees, clawed bare toes, a
#            long violet tabard and a cleaver of an axe. (After Classic's deathguards.)
#   brewer   Deathless Plaguebrewer: the Mage (her robe, now dark green, let down to the ground), hat, cape, staff and
#            books set aside, and the Knight's head in place of hers (no beard), in a deep dark-green hood. Bone
#            through the shoulders, glowing green vials at the belt and a flask in the right hand to throw.
#            (After Classic's apothecaries.)
#   stalker  Deathless Deathstalker: the Rogue (her leathers, now black-plum with violet), cape set aside, the Knight's
#            head in place of hers, in a peaked dark-plum hood. Studded leather pauldrons, bracers, bone at the elbows
#            and knees, clawed bare toes, a low crouch, and a long dagger in each hand. (After Classic's deathstalkers.)
#
# Both: corpse skin (pale grey-green), glowing yellow eyes (the eyes' faces on a second material, `forsaken_glow`, so
# the game keeps their light), the lips rotted away to a bony jaw and a grin of teeth, the shared slim body drawn
# thinner still (gaunt), a slight stoop with the head pushed forward, and the shared head (ground_head) last.
# (Reference brief: mobs/forsaken/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/forsaken.py <KayKit Adventurers dir> <out dir> warden|brewer|stalker
#
# Writes <out>/<name>.glb (gravewarden, plaguebrewer or deathstalker; every clip), <out>/<name>.blend and <out>/<name>_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body, BODY
from head import ground_head
import gnollkit as K
from gnollkit import V, rgb, ss, mix, tube, ball, blade_geo, Part

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT, ROLE = args[0], args[1], args[2]
NAME = {'warden': 'gravewarden', 'brewer': 'plaguebrewer', 'stalker': 'deathstalker'}[ROLE]
os.makedirs(OUT, exist_ok=True)
GLTF = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{GLTF}/{ {"warden": "Knight", "brewer": "Mage", "stalker": "Rogue"}[ROLE] }.glb')
rig = bpy.data.objects['Rig']; rig.name = 'Forsaken_Rig'
if ROLE in ('brewer', 'stalker'):
    # The Knight's head (clean shaven, short hair: a scalp once its hair is painted as skin) on the Mage's body; the
    # two share the rig and the head's swatches (skin, hair, eyes) sit at the same places in both atlases.
    acts = set(bpy.data.actions)
    bpy.ops.import_scene.gltf(filepath=f'{GLTF}/Knight.glb')
    for a in list(bpy.data.actions):
        if a not in acts: bpy.data.actions.remove(a)  # (the Knight's copies of the same clips)
    kn = bpy.data.objects['Knight_Head']; krig = kn.parent
    mw = kn.matrix_world.copy(); kn.parent = rig; kn.matrix_world = mw
    for m in kn.modifiers:
        if m.type == 'ARMATURE': m.object = rig
    kn.data.materials[0] = bpy.data.materials['mage_texture' if ROLE == 'brewer' else 'rogue_texture']
    for o in list(bpy.data.objects):
        if o is not kn and (o is krig or o.parent is krig): bpy.data.objects.remove(o)
for o in bpy.data.objects:
    if o.type == 'ARMATURE' and o is not rig: bpy.data.objects.remove(o)
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what they don't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
def set_aside(n):
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
if ROLE == 'warden':
    ASIDE = ['Knight_Cape', '1H_Sword', '1H_Sword_Offhand', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield',
             'Round_Shield', 'Spike_Shield', 'Icosphere']
    KEEP = [('Knight_Body', 'Forsaken_Body'), ('Knight_ArmLeft', 'Forsaken_ArmLeft'), ('Knight_ArmRight', 'Forsaken_ArmRight'),
            ('Knight_LegLeft', 'Forsaken_LegLeft'), ('Knight_LegRight', 'Forsaken_LegRight'), ('Knight_Head', 'Forsaken_Head'),
            ('Knight_Helmet', 'Forsaken_Helmet')]
elif ROLE == 'stalker':
    ASIDE = ['Rogue_Head', 'Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Throwable', 'Icosphere']
    KEEP = [('Rogue_Body', 'Forsaken_Body'), ('Rogue_ArmLeft', 'Forsaken_ArmLeft'), ('Rogue_ArmRight', 'Forsaken_ArmRight'),
            ('Rogue_LegLeft', 'Forsaken_LegLeft'), ('Rogue_LegRight', 'Forsaken_LegRight'), ('Knight_Head', 'Forsaken_Head'),
            ('Knife', 'Forsaken_Dagger_R'), ('Knife_Offhand', 'Forsaken_Dagger_L')]
else:
    ASIDE = ['Mage_Hat', 'Mage_Head', 'Mage_Cape', '1H_Wand', '2H_Staff', 'Spellbook', 'Spellbook_open', 'Icosphere']
    KEEP = [('Mage_Body', 'Forsaken_Body'), ('Mage_ArmLeft', 'Forsaken_ArmLeft'), ('Mage_ArmRight', 'Forsaken_ArmRight'),
            ('Mage_LegLeft', 'Forsaken_LegLeft'), ('Mage_LegRight', 'Forsaken_LegRight'), ('Knight_Head', 'Forsaken_Head')]
for n in ASIDE: set_aside(n)
removed.hide_render = removed.hide_viewport = True
BASE = []
for a, b in KEEP:
    bpy.data.objects[a].name = b; BASE.append(bpy.data.objects[b])
HEADOB = bpy.data.objects['Forsaken_Head']
if ROLE == 'warden':
    # The Knight's helm, kept: skinned to the head bone (not hung on it) so the stoop and the shared head treat it as
    # they treat the head; its plate moved onto a swatch of its own (blackened iron), its trims kept (violet).
    hm = bpy.data.objects['Forsaken_Helmet']; mw = hm.matrix_world.copy()
    hm.parent = rig; hm.parent_type = 'OBJECT'; hm.matrix_world = mw
    g = hm.vertex_groups.new(name='head'); g.add(list(range(len(hm.data.vertices))), 1.0, 'REPLACE')
    hm.modifiers.new('Armature', 'ARMATURE').object = rig
    BASE.remove(hm)
if ROLE == 'stalker':
    # The Rogue's two knives, kept: skinned to the hand slots (so the crouch carries them) and drawn longer, daggers.
    for n, slot in (('Forsaken_Dagger_R', 'handslot.r'), ('Forsaken_Dagger_L', 'handslot.l')):
        dg = bpy.data.objects[n]; mw = dg.matrix_world.copy()
        dg.parent = rig; dg.parent_type = 'OBJECT'; dg.matrix_world = mw
        h = rig.matrix_world @ rig.data.bones[slot].head_local; inv = dg.matrix_world.inverted()
        for v in dg.data.vertices: v.co = inv @ (h + (dg.matrix_world @ v.co - h) * 1.25)
        g = dg.vertex_groups.new(name=slot); g.add(list(range(len(dg.data.vertices))), 1.0, 'REPLACE')
        dg.modifiers.new('Armature', 'ARMATURE').object = rig
        BASE.remove(dg)

# ---- The atlas (8 x 4 swatches), repainted ----
mat = bpy.data.materials[{'warden': 'knight_texture', 'brewer': 'mage_texture', 'stalker': 'rogue_texture'}[ROLE]]; mat.name = 'forsaken'
src = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
K.setup(rig, src, mat)
GLOW = K.glow('forsaken_glow', (1.0, 0.82, 0.28), 3.0)       # the eyes
PLAGUE = K.glow('plaguebrewer_glow', (0.22, 0.8, 0.06), 0.6)  # the brewer's vials and flask

# New swatches (row 3 is free in both atlases).
S_BONE, S_COWL, S_COWLIN, S_IRON, S_WOOD, S_GUM, S_TEETH, S_WRAP = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7)
S_SKIN, S_HAIR, S_EYES = (0, 0), (0, 1), (0, 2)
# Corpse skin: pale grey-green with a cold bluish shadow and a sallow light.
SKIN_D, SKIN, SKIN_L = rgb(70, 82, 72), rgb(146, 162, 134), rgb(206, 214, 184)
BONE_D, BONE, BONE_L = rgb(132, 118, 92), rgb(220, 208, 176), rgb(250, 244, 222)
IRON_D, IRON, IRON_L = rgb(44, 46, 54), rgb(118, 122, 132), rgb(214, 220, 228)
WOOD_D, WOOD = rgb(46, 30, 22), rgb(116, 82, 54)
def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)

def paint_common():
    # Skin: sickly, darker blotches of rot, a little lighter up the swatch (the face and tops of the hands).
    K.paint(S_SKIN, lambda u, v: (mix(SKIN_D, SKIN, ss(0.0, 0.55, v)) + (SKIN_L - SKIN)[None, None] * ss(0.7, 1.0, v) * 0.6) * mot(0.1))
    K.paint(S_EYES, lambda u, v: mix(rgb(10, 8, 12), rgb(40, 30, 30), ss(0, 1, v)))
    K.paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0, 0.6, v)) + (BONE_L - BONE)[None, None] * ss(0.85, 1, v) * 0.8)
    K.paint(S_TEETH, lambda u, v: mix(rgb(150, 130, 90), rgb(236, 226, 190), ss(0, 0.7, v)))
    K.paint(S_GUM, lambda u, v: mix(rgb(18, 10, 14), rgb(70, 30, 40), ss(0, 0.9, v)))
    K.paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * mot(0.05) + (IRON_L - IRON)[None, None] * ss(0.82, 0.96, v))
    K.paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 12 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
    K.paint(S_WRAP, lambda u, v: mix(rgb(40, 28, 24), rgb(108, 84, 64), ss(0, 0.8, v)) * (0.8 + 0.2 * (np.sin(v * 60) > 0)))

S_SHAWL, S_HELM, S_PAULD = (2, 1), (2, 3), (2, 4)
S_SKIRT = (2, 1)  # (the brewer's; the warden's shawl has that swatch in his atlas)
if ROLE == 'warden':
    paint_common()
    K.paint(S_HAIR, lambda u, v: mix(rgb(14, 12, 18), rgb(62, 52, 66), ss(0, 1, v)) * mot(0.08))
    # The coat: dark grey scale mail, rows of overlapping scales drawn as soft scallops (big enough not to shimmer).
    def mail(u, v):
        col = mix(rgb(30, 30, 38), rgb(128, 128, 142), ss(0.0, 0.9, v)) * mot(0.05)
        rows = (v * 12) % 1; cols = (((u * 6) + 0.5 * np.floor(v * 12)) % 1) - 0.5
        edge = ss(0.55, 0.95, np.hypot(cols * 1.2, (rows - 0.9) * 1.0))  # (each scale lit at its middle, dark at its rim)
        return col * (1.08 - 0.45 * edge)
    K.paint((0, 3), mail)
    K.recolour(0, 7, rgb(36, 18, 50), rgb(122, 76, 152), 0.05)    # bands and cuffs: violet
    K.recolour(0, 4, rgb(36, 18, 50), rgb(112, 70, 140), 0.05)    # gauntlets: violet wraps
    K.recolour(0, 6, rgb(30, 24, 26), rgb(96, 82, 76), 0.05)      # leather straps
    K.recolour(1, 7, rgb(20, 18, 24), rgb(70, 64, 78), 0.05)      # breeches and belt
    K.recolour(1, 2, rgb(70, 70, 78), rgb(176, 176, 188), 0.03)   # old iron fittings
    K.recolour(1, 0, rgb(30, 12, 42), rgb(106, 52, 136), 0.08)    # the tabard: deep violet
    K.recolour(1, 1, BONE_D, BONE)                                # (white trims: bone)
    # The hood: dark violet cloth. The shawl: pale lavender-grey, darker in its folds and at the ragged hem.
    K.paint(S_COWL, lambda u, v: mix(rgb(30, 16, 42), rgb(104, 66, 132), ss(0.0, 0.9, v)) * (0.9 + 0.1 * np.sin(u * 2 * math.pi * 6) ** 2) * mot(0.06))
    K.paint(S_COWLIN, lambda u, v: mix(rgb(20, 12, 28), rgb(60, 40, 76), ss(0, 1, v)))
    K.paint(S_HELM, lambda u, v: mix(rgb(28, 28, 34), rgb(120, 122, 134), ss(0.0, 0.85, v)) * mot(0.05) + (rgb(220, 222, 232) - rgb(120, 122, 134))[None, None] * ss(0.9, 0.98, v) * 0.6)
    K.paint(S_PAULD, lambda u, v: mix(rgb(34, 32, 40), rgb(132, 132, 146), ss(0.1, 0.8, v)) * mot(0.05) * (1 - 0.5 * (v < 0.14))
            + (rgb(122, 76, 152) - rgb(40, 38, 46))[None, None] * ((v < 0.14) * 0.9))
    K.paint(S_SHAWL, lambda u, v: mix(rgb(92, 84, 104), rgb(206, 198, 216), ss(0.0, 0.7, v)) * (0.82 + 0.18 * np.cos(u * 2 * math.pi * 8) ** 2) * mot(0.08))
    K.paint((2, 0), lambda u, v: mix(rgb(30, 12, 42), rgb(112, 58, 142), ss(0.05, 0.9, v)) * mot(0.08) * (1 - 0.35 * (1 - ss(0.0, 0.12, v)))
            + (rgb(150, 150, 160) - rgb(100, 50, 130))[None, None] * ((np.abs(v - 0.85) < 0.025) * 0.6))
elif ROLE == 'stalker':
    paint_common()
    K.paint(S_HAIR, lambda u, v: mix(rgb(14, 12, 16), rgb(60, 54, 62), ss(0, 1, v)) * mot(0.08))  # (the brows)
    PD, PL = rgb(26, 14, 30), rgb(96, 58, 104)                     # the leathers: black-plum
    K.recolour(1, 0, PD, PL, 0.06)                                 # jerkin and sleeves
    K.recolour(1, 1, rgb(34, 16, 46), rgb(132, 78, 158), 0.06)     # the vest: violet
    K.recolour(0, 5, rgb(20, 16, 18), rgb(84, 70, 70), 0.05)       # straps and upper arms: dark leather
    K.recolour(0, 6, rgb(30, 18, 32), rgb(104, 64, 110), 0.05)     # the sash
    K.recolour(0, 3, IRON_D, IRON_L * 0.9, 0.03)                  # buckles: iron
    K.recolour(1, 7, rgb(14, 12, 18), rgb(62, 54, 70), 0.05)       # breeches
    K.recolour(2, 5, SKIN_D, SKIN_L * 0.95, 0.1)                  # bare hands: corpse skin
    K.recolour(2, 3, rgb(18, 14, 20), rgb(76, 64, 78), 0.05)       # boots
    K.recolour(1, 2, IRON_D, IRON_L, 0.02)                        # the daggers' blades
    K.recolour(1, 3, IRON, IRON_L, 0.02)
    K.recolour(1, 6, rgb(30, 16, 34), rgb(110, 66, 120), 0.04)     # their grips: violet wrap
    K.paint(S_COWL, lambda u, v: mix(rgb(18, 10, 22), rgb(84, 50, 96), ss(0, 0.9, v)) * (0.88 + 0.12 * np.sin(u * 2 * math.pi * 6) ** 2) * mot(0.05))  # the hood
    K.paint(S_COWLIN, lambda u, v: mix(rgb(6, 4, 8), rgb(30, 20, 34), ss(0, 1, v)))
    K.paint(S_PAULD, lambda u, v: mix(rgb(22, 16, 24), rgb(92, 76, 92), ss(0.1, 0.85, v)) * mot(0.06))   # studded leather
else:
    paint_common()
    K.paint(S_HAIR, lambda u, v: mix(rgb(14, 12, 16), rgb(60, 54, 62), ss(0, 1, v)) * mot(0.08))  # (the brows)
    GD, GL = rgb(12, 30, 20), rgb(58, 104, 72)                     # the robe: dark green
    K.recolour(1, 0, GD, GL, 0.06)
    K.paint(S_SKIRT, lambda u, v: (mix(GD, GL, ss(0.0, 0.95, v)) * (0.86 + 0.14 * np.cos(u * 2 * math.pi * 6) ** 2) * mot(0.06)
                                   + (rgb(150, 150, 140) - GL)[None, None] * ((v < 0.07) * 0.8)))
    K.recolour(0, 3, rgb(60, 66, 58), rgb(160, 168, 150), 0.03)    # trims: grey-green
    K.recolour(0, 5, rgb(64, 46, 26), rgb(160, 128, 80), 0.04)     # belt and bands: dull bronze
    K.recolour(0, 4, rgb(16, 30, 22), rgb(70, 104, 80), 0.04)      # cuffs
    K.recolour(2, 7, SKIN_D, SKIN_L * 0.95, 0.1)                  # bare hands: corpse skin
    K.recolour(1, 7, rgb(14, 22, 16), rgb(56, 76, 60), 0.04)       # sash
    K.recolour(2, 2, rgb(40, 26, 20), rgb(118, 90, 60), 0.04)      # belt leather
    K.recolour(2, 3, rgb(22, 20, 22), rgb(80, 74, 72), 0.05)       # boots
    K.recolour(2, 0, BONE_D, BONE)
    K.paint(S_COWL, lambda u, v: mix(rgb(10, 26, 16), rgb(54, 96, 66), ss(0, 0.9, v)) * (0.88 + 0.12 * np.sin(u * 2 * math.pi * 6) ** 2) * mot(0.05))  # the hood
    K.paint(S_COWLIN, lambda u, v: mix(rgb(6, 12, 8), rgb(30, 44, 34), ss(0, 1, v)))
    K.paint((2, 4), lambda u, v: mix(rgb(70, 90, 70), rgb(170, 200, 160), ss(0, 1, v)))  # glass
    K.paint((2, 5), lambda u, v: mix(rgb(14, 12, 16), rgb(62, 56, 64), ss(0, 1, v)))     # lank hair
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')

# The eyes: their faces (the dark almonds, on the eye swatch) moved onto the glow material.
HEADOB.data.materials.append(GLOW)
uv = HEADOB.data.uv_layers.active.data
for p in HEADOB.data.polygons:
    u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_EYES: p.material_index = 1

if True:
    # The Knight's hair above the brows cut away (it would poke through the warden's hood and the brewer's head-wrap),
    # and the skull closed over (below): a cap of skin under the warden's hood, a cloth wrap on the brewer.
    me = HEADOB.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    neck0 = rig.matrix_world @ rig.data.bones['head'].head_local
    def on_hair(f):
        u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
        return (3 - int(v * 4), int(u * 8)) == S_HAIR
    cut = [f for f in bm.faces if on_hair(f) and (HEADOB.matrix_world @ f.calc_center_median() - neck0).z > 0.56]
    bmesh.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(me); bm.free()

if ROLE == 'warden':
    K.move_faces(bpy.data.objects['Forsaken_Helmet'], lambda b, sw: S_HELM if sw == (0, 3) else None)
    # and the chest's plate (on the body, following the chest and spine) is plate too, not mail: the breastplate
    K.move_faces(bpy.data.objects['Forsaken_Body'], lambda b, sw: S_HELM if (sw == (0, 3) and b in ('chest',)) else None)
if ROLE == 'stalker':
    # the Rogue's bare thighs (her skin swatch, shared with the face) into the breeches
    for n in ('Forsaken_LegLeft', 'Forsaken_LegRight'):
        K.move_faces(bpy.data.objects[n], lambda b, sw: (1, 7) if sw == (0, 0) else None)

# ---- Gaunt: the shared slim body, thinner still ----
slim_body(rig, BASE, dict(BODY, torso=(0.64, 0.7), limbs=0.62, hands=0.8))

def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bone_tail(n): return rig.matrix_world @ rig.data.bones[n].tail_local
NECK = bone_head('head')
def hp(x, y, z): return tuple(NECK + V(x, y, z))  # (a point on the head, KayKit's head units: the face looks down -Y)
HB = {'head': 1.0}
handslot = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
RH = {'handslot.r': 1.0}
def hl(M, x, y, z): return tuple(M @ V(x, y, z))
PARTS = []

def solid(ob, t):
    """Give a single-sheet part (a cowl, a mantle, a collar) its thickness, so it never reads paper thin."""
    m = ob.modifiers.new('Solid', 'SOLIDIFY'); m.thickness = t; m.offset = 1.0
    with bpy.context.temp_override(object=ob, active_object=ob):
        bpy.ops.object.modifier_move_to_index(modifier='Solid', index=0)
        bpy.ops.object.modifier_apply(modifier='Solid')

def sheet(part, sw, rows, bones_fn, keep=None):
    """A sheet from rows of points (each row a list, the same length), its UVs across (u) and down (v) the swatch;
    keep(centre) -> False leaves a face out (an opening)."""
    nr, nc = len(rows), len(rows[0])
    verts = [p for r in rows for p in r]
    faces, fuv = [], []
    for j in range(nr - 1):
        for i in range(nc - 1):
            a = j * nc + i
            if keep and not keep(sum((V(*verts[x]) for x in (a, a + 1, a + nc + 1, a + nc)), V(0, 0, 0)) / 4): continue
            faces.append((a, a + 1, a + nc + 1, a + nc))
            fuv.append([K.swatch_uv(sw, i / (nc - 1), 1 - j / (nr - 1)), K.swatch_uv(sw, (i + 1) / (nc - 1), 1 - j / (nr - 1)),
                        K.swatch_uv(sw, (i + 1) / (nc - 1), 1 - (j + 1) / (nr - 1)), K.swatch_uv(sw, i / (nc - 1), 1 - (j + 1) / (nr - 1))])
    part.add(verts, faces, fuv, [bones_fn(p) for p in verts])

# ---- The face: lips rotted away to bare teeth and a bony jaw ----
face = Part('Forsaken_Jaw')
# the jawbone: a bone bar round the chin, from under each ear to the point of the chin, standing proud of the skin
tube(face, S_BONE, [hp(-0.3, -0.26, 0.13), hp(-0.24, -0.4, 0.06), hp(-0.1, -0.47, 0.02), hp(0.0, -0.48, 0.02), hp(0.1, -0.47, 0.02),
                    hp(0.24, -0.4, 0.06), hp(0.3, -0.26, 0.13)], [0.035, 0.045, 0.05, 0.052, 0.05, 0.045, 0.035], HB, sides=6)
# the mouth: a dark gap where the lips were, a row of long teeth top and bottom across it
ball(face, S_GUM, hp(0, -0.44, 0.13), (0.17, 0.05, 0.065), HB, rings=4, sides=10)
for k in range(8):
    x = (k - 3.5) * 0.038; y = -0.47 - 0.02 * (1 - abs(x) / 0.16)
    tube(face, S_TEETH, [hp(x, y + 0.01, 0.06), hp(x, y, 0.12)], [0.017, 0.013], HB, sides=4)
    tube(face, S_TEETH, [hp(x, y + 0.01, 0.2), hp(x, y, 0.14)], [0.017, 0.012], HB, sides=4)
# sunken cheeks: dark hollows under the cheekbones, and the cheekbones standing out above them
for s in (1, -1):
    ball(face, S_GUM, hp(s * 0.27, -0.36, 0.2), (0.07, 0.03, 0.06), HB, rings=4, sides=8)
    tube(face, S_SKIN, [hp(s * 0.14, -0.44, 0.3), hp(s * 0.26, -0.4, 0.28), hp(s * 0.36, -0.3, 0.27)], [0.03, 0.035, 0.025], HB, sides=6)
# the bald skull: a dome of skin closing the head over where the hair was
ball(face, S_SKIN, hp(0, 0.0, 0.6), (0.445, 0.445, 0.3), HB, rings=6, sides=14)
face.build(smooth=True); PARTS.append(face)


def hood(name, sw, R, peak, rows_n, drape):
    """A hood close round the skull, the face left open (a sphere with a window cut in it, thickened). `peak` draws its
    crown up and back; `drape` lets its lower rows fall out over the shoulders."""
    part = Part(name)
    C = V(0, 0.03, 0.44)
    rows = []
    for j in range(rows_n):
        th = math.radians(1 + j * 9.6)  # from the crown down
        row = []
        for i in range(25):
            ph = math.radians(i * 15)  # (phi from +Y, the back of the head)
            q = V(math.sin(th) * math.sin(ph) * R.x, math.sin(th) * math.cos(ph) * R.y, math.cos(th) * R.z)
            q += V(0, 0.16, 0.1) * max(0.0, math.cos(th)) ** 3 * (0.6 + 0.4 * math.cos(ph)) * peak
            fall = max(0.0, math.degrees(th) - 120) / 40  # (the rows below the jaw spread out over the shoulders)
            q += V(q.x, q.y * 0.6, 0) * fall * drape
            row.append(hp(*(C + q)))
        rows.append(row)
    def window(p):
        q = p - NECK
        return not (q.y < -0.15 and abs(q.x) < 0.37 - 0.25 * max(0, q.z - 0.42) and -0.2 < q.z < 0.6)
    sheet(part, sw, rows, lambda p: HB if (V(*p) - NECK).z > -0.1 else {'head': 0.3, 'chest': 0.7}, keep=window)
    ob = part.build(smooth=True); solid(ob, 0.035)
    return ob

if ROLE == 'warden':
    # ---- The armour: heavy blackened-iron pauldrons over the shawl, two plates each, violet-rimmed, a spike up off
    # each (the shawl and the helm keep the deathguard's look; the iron gives it weight) ----
    pauld = Part('Forsaken_Pauldron_L')
    S0 = bone_head('upperarm.l')
    PA = {'upperarm.l': 1.0}
    ball(pauld, S_PAULD, tuple(S0 + V(0.12, 0.0, 0.08)), (0.22, 0.2, 0.13), PA, rings=6, sides=12, v0=0.0, v1=1.0)
    ball(pauld, S_PAULD, tuple(S0 + V(0.2, 0.0, -0.01)), (0.18, 0.18, 0.1), PA, rings=5, sides=12)
    for dx, ang in ((0.06, 0.25), (0.2, 0.6)):
        b = S0 + V(dx, 0.0, 0.17)
        d = V(math.sin(ang), 0.0, math.cos(ang))
        tube(pauld, S_HELM, [tuple(b), tuple(b + d * 0.1), tuple(b + d * 0.2)], [0.05, 0.032, 0.0], PA, sides=6)
    PARTS.append(pauld.build(smooth=True)); PARTS.append(pauld.build(mirror=True, smooth=True))
    # the shawl: pale lavender-grey cloth draped over the shoulders, hanging to a point down the chest and back, its
    # hem ragged (flat-shaded, thin: cloth, not padding)
    shawl = Part('Forsaken_Shawl')
    rows = []
    PROF = [(1.33, 0.17, 0.0), (1.27, 0.25, 0.0), (1.18, 0.31, 0.05), (1.08, 0.33, 0.12), (0.98, 0.33, 0.2)]
    for j, (z, r, drop) in enumerate(PROF):
        row = []
        for i in range(25):
            a = math.radians(i * 15)
            fb = abs(math.cos(a))  # (1 at the front and back, 0 over the shoulders)
            zz = z - drop * fb ** 2 - (0.05 * (i % 2) if j == len(PROF) - 1 else 0)
            row.append((math.sin(a) * r * 1.2, math.cos(a) * r * 0.75 + 0.02, zz))
        rows.append(row)
    sheet(shawl, S_SHAWL, rows, lambda p: {'chest': 1.0})
    ob = shawl.build(); solid(ob, 0.025); PARTS.append(ob)
    # bone breaking through: the joints of the elbows and knees bare
    bones_ = Part('Forsaken_Bones_L')
    E = bone_head('lowerarm.l')
    ball(bones_, S_BONE, tuple(E + V(0, 0.06, 0.01)), (0.06, 0.05, 0.05), {'lowerarm.l': 1.0}, rings=4, sides=8)
    tube(bones_, S_BONE, [tuple(E + V(-0.02, 0.07, 0)), tuple(E + V(-0.06, 0.15, 0))], [0.03, 0.0], {'upperarm.l': 1.0}, sides=5)
    Kn = bone_head('lowerleg.l')
    ball(bones_, S_BONE, tuple(Kn + V(0, -0.08, 0.0)), (0.06, 0.045, 0.065), {'lowerleg.l': 0.5, 'upperleg.l': 0.5}, rings=4, sides=8)
    # clawed bare toes, bony, out of the end of each boot
    T0 = bone_tail('toes.l')
    for dx in (-0.06, 0.0, 0.06):
        p0 = V(T0.x + dx, T0.y + 0.03, 0.04)
        tube(bones_, S_BONE, [tuple(p0), tuple(p0 + V(dx * 0.2, -0.07, 0.0)), tuple(p0 + V(dx * 0.3, -0.12, -0.035))], [0.025, 0.018, 0.0], {'toes.l': 1.0}, sides=5)
    PARTS.append(bones_.build()); PARTS.append(bones_.build(mirror=True))
    # the tabard: a long violet panel down the front to the knees, a shorter one behind
    flaps = Part('Forsaken_Tabard')
    for y, dy, L in ((-0.25, -0.04, 0.56), (0.26, 0.06, 0.42)):
        blade_geo(flaps, (2, 0), (0, y, 0.62), V(0, dy, -1), V(1, 0, 0), L, 0.28, t=0.035, bones={'hips': 1.0}, bend=V(0, dy * 0.6, 0),
                  profile=(1.0, 1.0, 1.0, 0.95, 0.8))
    ob = flaps.build(); PARTS.append(ob)
    # the axe: a short haft bound in leather, a heavy cleaver of a blade
    axe = Part('Forsaken_Axe')
    tube(axe, S_WOOD, [hl(handslot, 0, -0.16, 0), hl(handslot, 0, 0.2, 0), hl(handslot, 0, 0.5, 0), hl(handslot, 0, 0.62, 0)],
         [0.034, 0.034, 0.032, 0.03], RH, sides=6)
    tube(axe, S_WRAP, [hl(handslot, 0, -0.08, 0), hl(handslot, 0, 0.12, 0)], [0.042, 0.042], RH, sides=6)
    R3 = handslot.to_3x3()
    c = V(*hl(handslot, 0, 0.45, 0))
    outline = [V(0.02, -0.08, 0), V(0.26, -0.14, 0), V(0.3, -0.04, 0), V(0.3, 0.1, 0), V(0.26, 0.17, 0), V(0.02, 0.12, 0)]
    verts = [c + R3 @ (p + V(0, 0, th * (0.35 if p.x > 0.22 else 1))) for th in (0.035, -0.035) for p in outline]
    n = len(outline); faces, fuv = [], []
    for side in (0, 1):
        o = side * n
        for i in range(1, n - 1):
            f = (o, o + i, o + i + 1) if side == 0 else (o, o + i + 1, o + i)
            faces.append(f); fuv.append([K.swatch_uv(S_IRON, 0.5, 0.3), K.swatch_uv(S_IRON, 0.2, 0.9), K.swatch_uv(S_IRON, 0.8, 0.9)])
    for i in range(n):
        a, b = i, (i + 1) % n
        faces.append((a, b, b + n, a + n)); fuv.append([K.swatch_uv(S_IRON, 0.5, 0.97)] * 4)
    axe.add(verts, faces, fuv, RH)
    axe.verts = [handslot.translation + (p - handslot.translation) * 1.2 for p in axe.verts]
    ob = axe.build(); PARTS.append(ob)
    bends = {'spine': 10, 'chest': 9, 'head': -10}
elif ROLE == 'brewer':
    # ---- A deep hood of the robe's dark green, falling over the shoulders ----
    PARTS.append(hood('Forsaken_Hood', S_COWL, V(0.53, 0.53, 0.56), 0.25, 17, 1.2))
    # ---- The robe let down to the ground: a long skirt from the belt, flaring a little, its hem trimmed ----
    skirt = Part('Forsaken_Skirt')
    rows = []
    for j, (z, r) in enumerate([(0.52, 0.25), (0.36, 0.29), (0.2, 0.33), (0.03, 0.37)]):
        row = []
        for i in range(25):
            a = math.radians(i * 15)
            row.append((math.sin(a) * r, math.cos(a) * r * 0.8, z))
        rows.append(row)
    def skirt_w(p):
        p = V(*p); t = max(0.0, min(1.0, (0.52 - p.z) / 0.5))  # (down the skirt the legs carry it more)
        side = 'l' if p.x > 0 else 'r'
        return {'hips': 1 - 0.6 * t, f'upperleg.{side}': 0.6 * t} if abs(p.x) > 0.06 else {'hips': 1.0}
    sheet(skirt, S_SKIRT, rows, skirt_w)
    ob = skirt.build(smooth=True); solid(ob, 0.03); PARTS.append(ob)
    # ---- Bone breaking through at the shoulders and elbows ----
    bones_ = Part('Forsaken_Bones_L')
    S0 = bone_head('upperarm.l')
    for dx, ang in ((0.1, 0.45), (0.22, 0.8)):
        b = V(S0.x + dx, S0.y + 0.02, S0.z + 0.07)
        d = V(math.sin(ang), 0.2, math.cos(ang))
        tube(bones_, S_BONE, [tuple(b), tuple(b + d * 0.09), tuple(b + d * 0.17)], [0.04, 0.028, 0.0], {'upperarm.l': 1.0}, sides=6)
    E = bone_head('lowerarm.l')
    ball(bones_, S_BONE, tuple(E + V(0, 0.06, 0.01)), (0.055, 0.045, 0.045), {'lowerarm.l': 1.0}, rings=4, sides=8)
    PARTS.append(bones_.build()); PARTS.append(bones_.build(mirror=True))
    # ---- Vials of glowing plague hung from the belt ----
    vials = Part('Forsaken_Vials', PLAGUE)
    corks = Part('Forsaken_Corks')
    for x, y in ((0.2, -0.24), (0.27, -0.12), (-0.24, -0.2)):
        p = V(x, y, 0.62)
        ball(vials, S_EYES, tuple(p), (0.045, 0.04, 0.07), {'hips': 1.0}, rings=4, sides=8)
        tube(corks, S_WOOD, [tuple(p + V(0, 0, 0.065)), tuple(p + V(0, 0, 0.1))], [0.022, 0.025], {'hips': 1.0}, sides=6)
    PARTS.append(vials.build(smooth=True)); PARTS.append(corks.build())
    # ---- The flask in the right hand: a round bottle of glowing plague, a stoppered neck ----
    flask = Part('Forsaken_Flask', PLAGUE)
    ball(flask, S_EYES, hl(handslot, 0, 0.16, 0), (0.1, 0.1, 0.1), RH, rings=6, sides=10)
    PARTS.append(flask.build(smooth=True))
    fneck = Part('Forsaken_FlaskNeck')
    tube(fneck, (2, 4), [hl(handslot, 0, 0.24, 0), hl(handslot, 0, 0.34, 0)], [0.04, 0.035], RH, sides=8)
    tube(fneck, S_WOOD, [hl(handslot, 0, 0.33, 0), hl(handslot, 0, 0.39, 0)], [0.042, 0.046], RH, sides=8)
    PARTS.append(fneck.build())
    bends = {'spine': 11, 'chest': 9, 'head': -10}
elif ROLE == 'stalker':
    # ---- A peaked hood of dark plum, close round the skull, falling to the shoulders ----
    PARTS.append(hood('Forsaken_Hood', S_COWL, V(0.48, 0.5, 0.52), 0.6, 17, 1.3))
    # ---- Studded leather pauldrons, a stud row along each ----
    pauld = Part('Forsaken_Pauldron_L')
    S0 = bone_head('upperarm.l'); PA = {'upperarm.l': 1.0}
    ball(pauld, S_PAULD, tuple(S0 + V(0.09, 0.0, 0.05)), (0.15, 0.14, 0.09), PA, rings=5, sides=10)
    for dx in (-0.09, -0.03, 0.03, 0.09):  # (iron studs set into its crown, along the shoulder)
        ball(pauld, S_IRON, tuple(S0 + V(0.09 + dx, 0.0, 0.05 + 0.085 * math.sqrt(1 - (dx / 0.15) ** 2))), (0.024, 0.024, 0.02), PA, rings=3, sides=6)
    # a bracer on the forearm, dark leather banded in iron
    W0, W1 = bone_head('lowerarm.l'), bone_tail('lowerarm.l')
    tube(pauld, S_PAULD, [tuple(W0.lerp(W1, 0.35)), tuple(W0.lerp(W1, 0.95))], [0.06, 0.065], {'lowerarm.l': 1.0}, sides=8)
    tube(pauld, S_IRON, [tuple(W0.lerp(W1, 0.9)), tuple(W0.lerp(W1, 0.98))], [0.07, 0.07], {'lowerarm.l': 1.0}, sides=8)
    PARTS.append(pauld.build(smooth=True)); PARTS.append(pauld.build(mirror=True, smooth=True))
    # ---- Bone breaking through at the elbows and knees; clawed bare toes out of the boots ----
    bones_ = Part('Forsaken_Bones_L')
    E = bone_head('lowerarm.l')
    ball(bones_, S_BONE, tuple(E + V(0, 0.05, 0.01)), (0.05, 0.045, 0.045), {'lowerarm.l': 1.0}, rings=4, sides=8)
    tube(bones_, S_BONE, [tuple(E + V(-0.02, 0.06, 0)), tuple(E + V(-0.05, 0.13, 0))], [0.026, 0.0], {'upperarm.l': 1.0}, sides=5)
    Kn = bone_head('lowerleg.l')
    ball(bones_, S_BONE, tuple(Kn + V(0, -0.07, 0.0)), (0.05, 0.04, 0.055), {'lowerleg.l': 0.5, 'upperleg.l': 0.5}, rings=4, sides=8)
    T0 = bone_tail('toes.l')
    for dx in (-0.05, 0.0, 0.05):
        p0 = V(T0.x + dx, T0.y + 0.02, 0.035)
        tube(bones_, S_BONE, [tuple(p0), tuple(p0 + V(dx * 0.2, -0.06, 0.0)), tuple(p0 + V(dx * 0.3, -0.1, -0.03))], [0.022, 0.016, 0.0], {'toes.l': 1.0}, sides=5)
    PARTS.append(bones_.build()); PARTS.append(bones_.build(mirror=True))
    bends = {'spine': 14, 'chest': 9, 'head': -13}

# ---- A stoop: back bent a little, the head pushed forward (made the rest pose, so every clip plays that way) ----
K.rest_pose_apply('Forsaken', bends)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
# ---- The shared head, last ----
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Forsaken') and not o.hide_render]
ground_head(rig, MESHES)
K.export('Forsaken', OUT, NAME)
