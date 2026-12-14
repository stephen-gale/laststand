# Builds the Gravebound (the game's own take on the risen-dead race of Classic WoW: the free undead, gaunt and
# rotting, still wearing their old armour and robes) in Blender, headless, on KayKit's rig, every Adventurers
# animation kept. Two roles, one script (`role` picks which):
#
#   warden   Gravebound Warden: the Knight (his plate, now a dark violet mail coat), helmet, cape, swords and shields
#            set aside. A pale lavender cowl tight round the skull with a heavy mantle over the shoulders, bone spikes
#            on the pauldrons, ragged violet tabard flaps, a broad bearded axe. (After Classic's deathguards.)
#   brewer   Gravebound Plaguebrewer: the Mage (her robe, now black and violet), hat, staff and books set aside, and
#            the Knight's head in place of hers (no beard). Lank black hair hanging in strands, a tall stiff collar, a
#            bandolier of glowing green vials across the chest and a flask in the right hand to throw. (After Classic's
#            apothecaries.)
#
# Both: corpse skin (pale grey-green), glowing yellow eyes (the eyes' faces on a second material, `forsaken_glow`, so
# the game keeps their light), the lips rotted away to a bony jaw and a grin of teeth, the shared slim body drawn
# thinner still (gaunt), a slight stoop with the head pushed forward, and the shared head (ground_head) last.
# (Reference brief: mobs/forsaken/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/forsaken.py <KayKit Adventurers dir> <out dir> warden|brewer
#
# Writes <out>/<name>.glb (gravewarden or plaguebrewer; every clip), <out>/<name>.blend and <out>/<name>_texture.png.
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
NAME = {'warden': 'gravewarden', 'brewer': 'plaguebrewer'}[ROLE]
os.makedirs(OUT, exist_ok=True)
GLTF = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{GLTF}/{"Knight" if ROLE == "warden" else "Mage"}.glb')
rig = bpy.data.objects['Rig']; rig.name = 'Forsaken_Rig'
if ROLE == 'brewer':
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
    kn.data.materials[0] = bpy.data.materials['mage_texture']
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
    ASIDE = ['Knight_Helmet', 'Knight_Cape', '1H_Sword', '1H_Sword_Offhand', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield',
             'Round_Shield', 'Spike_Shield', 'Icosphere']
    KEEP = [('Knight_Body', 'Forsaken_Body'), ('Knight_ArmLeft', 'Forsaken_ArmLeft'), ('Knight_ArmRight', 'Forsaken_ArmRight'),
            ('Knight_LegLeft', 'Forsaken_LegLeft'), ('Knight_LegRight', 'Forsaken_LegRight'), ('Knight_Head', 'Forsaken_Head')]
else:
    ASIDE = ['Mage_Hat', 'Mage_Head', '1H_Wand', '2H_Staff', 'Spellbook', 'Spellbook_open', 'Icosphere']
    KEEP = [('Mage_Body', 'Forsaken_Body'), ('Mage_ArmLeft', 'Forsaken_ArmLeft'), ('Mage_ArmRight', 'Forsaken_ArmRight'),
            ('Mage_LegLeft', 'Forsaken_LegLeft'), ('Mage_LegRight', 'Forsaken_LegRight'), ('Knight_Head', 'Forsaken_Head'),
            ('Mage_Cape', 'Forsaken_Cape')]
for n in ASIDE: set_aside(n)
removed.hide_render = removed.hide_viewport = True
BASE = []
for a, b in KEEP:
    bpy.data.objects[a].name = b; BASE.append(bpy.data.objects[b])
HEADOB = bpy.data.objects['Forsaken_Head']

# ---- The atlas (8 x 4 swatches), repainted ----
mat = bpy.data.materials['knight_texture' if ROLE == 'warden' else 'mage_texture']; mat.name = 'forsaken'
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

if ROLE == 'warden':
    paint_common()
    K.paint(S_HAIR, lambda u, v: mix(rgb(14, 12, 18), rgb(62, 52, 66), ss(0, 1, v)) * mot(0.08))
    # The coat: dark violet-grey mail, rows of rings drawn as soft scallops (big enough not to shimmer), lit at the top.
    def mail(u, v):
        col = mix(rgb(46, 40, 60), rgb(138, 128, 160), ss(0.0, 0.9, v)) * mot(0.05)
        rows = np.abs(((v * 14) % 1) - 0.5) * 2; cols = np.abs((((u * 6) + 0.5 * np.floor(v * 14)) % 1) - 0.5) * 2
        ring = ss(0.55, 0.9, np.maximum(rows, cols * 0.8))
        return col * (1 - 0.3 * ring)
    K.paint((0, 3), mail)
    K.recolour(0, 7, rgb(34, 34, 42), rgb(126, 122, 140), 0.04)   # dark metal trims
    K.recolour(0, 4, rgb(34, 26, 26), rgb(104, 84, 70), 0.05)     # gauntlet leather
    K.recolour(0, 6, rgb(44, 26, 46), rgb(112, 72, 112), 0.05)    # leather straps
    K.recolour(1, 7, rgb(22, 20, 28), rgb(74, 64, 88), 0.05)      # breeches and belt
    K.recolour(1, 2, rgb(84, 62, 38), rgb(196, 156, 96), 0.03)    # old bronze fittings
    K.recolour(1, 0, rgb(40, 16, 54), rgb(128, 64, 160), 0.08)    # the tabard: deep violet
    K.recolour(1, 1, BONE_D, BONE)                                # (white trims: bone)
    # The cowl: pale lavender-grey cloth, darker in its folds and at the hem.
    K.paint(S_COWL, lambda u, v: mix(rgb(96, 86, 112), rgb(214, 204, 226), ss(0.0, 0.85, v)) * (0.88 + 0.12 * np.sin(u * 2 * math.pi * 5) ** 2) * mot(0.06))
    K.paint(S_COWLIN, lambda u, v: mix(rgb(30, 24, 38), rgb(80, 66, 92), ss(0, 1, v)))
    # Tabard flaps: the violet, a ragged darker hem and a bronze band.
    K.paint((2, 0), lambda u, v: mix(rgb(40, 16, 54), rgb(136, 70, 168), ss(0.05, 0.9, v)) * mot(0.08) * (1 - 0.4 * (1 - ss(0.0, 0.12, v)))
            + (rgb(196, 156, 96) - rgb(120, 60, 150))[None, None] * ((np.abs(v - 0.2) < 0.03) * 0.7))
else:
    paint_common()
    # Lank black hair, a dull violet sheen.
    K.paint(S_HAIR, lambda u, v: mix(rgb(14, 12, 18), rgb(70, 60, 76), ss(0, 1, v)) * mot(0.08) * (1 - 0.2 * (np.sin(u * 40 + v * 6) > 0.85)))
    K.recolour(1, 0, rgb(16, 14, 22), rgb(76, 66, 96), 0.06)       # the robe: near black, a violet sheen
    K.recolour(0, 3, rgb(70, 64, 84), rgb(186, 176, 204), 0.03)    # trims: tarnished silver
    K.recolour(0, 5, rgb(58, 20, 76), rgb(172, 92, 204), 0.04)     # bands: violet
    K.recolour(0, 4, rgb(36, 32, 44), rgb(108, 98, 122), 0.04)     # cuffs
    K.recolour(2, 7, SKIN_D, SKIN_L * 0.95, 0.1)                  # bare hands: corpse skin
    K.recolour(1, 7, rgb(18, 16, 20), rgb(70, 60, 70), 0.04)       # sash
    K.recolour(2, 2, rgb(40, 26, 20), rgb(118, 90, 60), 0.04)      # belt leather
    K.recolour(2, 3, rgb(26, 20, 22), rgb(88, 70, 66), 0.05)       # boots
    K.recolour(1, 2, rgb(36, 14, 48), rgb(112, 52, 136), 0.06)     # the cloak: deep purple
    K.recolour(2, 0, BONE_D, BONE)
    K.paint(S_COWL, lambda u, v: mix(rgb(58, 20, 76), rgb(160, 84, 192), ss(0, 0.9, v)) * mot(0.04))  # the collar
    K.paint(S_COWLIN, lambda u, v: mix(rgb(16, 12, 20), rgb(50, 40, 60), ss(0, 1, v)))
    K.paint((2, 4), lambda u, v: mix(rgb(70, 90, 70), rgb(170, 200, 160), ss(0, 1, v)))  # glass
    K.paint((2, 5), lambda u, v: mix(rgb(8, 8, 10), rgb(40, 36, 46), ss(0, 1, v)))       # lank hair
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')

# The eyes: their faces (the dark almonds, on the eye swatch) moved onto the glow material.
HEADOB.data.materials.append(GLOW)
uv = HEADOB.data.uv_layers.active.data
for p in HEADOB.data.polygons:
    u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_EYES: p.material_index = 1

if ROLE == 'warden':
    # The fringe of the Knight's hair, over the forehead, would poke out of the cowl's opening: cut away.
    me = HEADOB.data; bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.active
    neck0 = rig.matrix_world @ rig.data.bones['head'].head_local
    def on_hair(f):
        u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
        return (3 - int(v * 4), int(u * 8)) == S_HAIR
    cut = [f for f in bm.faces if on_hair(f) and (HEADOB.matrix_world @ f.calc_center_median() - neck0).y < -0.1
           and (HEADOB.matrix_world @ f.calc_center_median() - neck0).z > 0.56]
    bmesh.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(me); bm.free()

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
face.build(); PARTS.append(face)

if ROLE == 'warden':
    # ---- The cowl: tight round the skull, the face left open, pulled down to the collar ----
    cowl = Part('Forsaken_Cowl')
    C = V(0, 0.03, 0.47); R = V(0.53, 0.53, 0.62)
    rows = []
    for j in range(15):
        th = math.radians(1 + j * 9.6)  # from the crown down
        row = []
        for i in range(25):
            ph = math.radians(i * 15)  # (phi from +Y, the back of the head)
            row.append(hp(*(C + V(math.sin(th) * math.sin(ph) * R.x, math.sin(th) * math.cos(ph) * R.y, math.cos(th) * R.z))))
        rows.append(row)
    # the face left open: a window from the chin up to the brows, a little wider than the face
    def window(p):
        q = p - NECK
        return not (q.y < -0.15 and abs(q.x) < 0.37 - 0.25 * max(0, q.z - 0.42) and -0.2 < q.z < 0.6)
    sheet(cowl, S_COWL, rows, lambda p: HB, keep=window)
    ob = cowl.build(smooth=True); solid(ob, 0.05); PARTS.append(ob)
    # the mantle: a heavy fold of the same cloth over the shoulders and down the back, below the cowl
    mantle = Part('Forsaken_Mantle')
    rows = []
    for j, (z, r, sag) in enumerate([(1.3, 0.24, 0.0), (1.24, 0.33, 0.02), (1.16, 0.4, 0.04), (1.06, 0.43, 0.06)]):
        row = []
        for i in range(17):
            a = math.radians(i * 360 / 16)
            row.append((math.sin(a) * r * 1.15, math.cos(a) * r * 0.72 + 0.02, z - sag * (1 + math.cos(a)) * 0.5))
        rows.append(row)
    sheet(mantle, S_COWL, rows, lambda p: {'chest': 1.0})
    ob = mantle.build(smooth=True); solid(ob, 0.05); PARTS.append(ob)
    # bone spikes up off each shoulder, through the mantle
    spikes = Part('Forsaken_Spikes_L')
    S0 = bone_head('upperarm.l')
    for k, (dx, dz, ang) in enumerate([(0.06, 0.06, 0.35), (0.2, 0.04, 0.7), (0.32, 0.0, 1.0)]):
        b = V(S0.x + dx, S0.y, S0.z + dz + 0.04)
        d = V(math.sin(ang), 0.15, math.cos(ang))
        tube(spikes, S_BONE, [tuple(b), tuple(b + d * 0.14), tuple(b + d * 0.3 + V(0, 0.02, 0.02))], [0.055, 0.035, 0.0], {'upperarm.l': 1.0}, sides=6)
    ob = spikes.build(); PARTS.append(ob); PARTS.append(spikes.build(mirror=True))
    # tabard flaps: ragged violet cloth down the front and back from the belt
    flaps = Part('Forsaken_Tabard')
    for y, dy in ((-0.27, -0.06), (0.27, 0.06)):
        blade_geo(flaps, (2, 0), (0, y, 0.6), V(0, dy, -1), V(1, 0, 0), 0.5, 0.34, t=0.04, bones={'hips': 1.0}, bend=V(0, dy * 0.6, 0),
                  profile=(1.0, 1.0, 0.95, 0.85, 0.55))
    ob = flaps.build(); PARTS.append(ob)
    # the axe: a long haft bound in leather, a broad bearded blade, a spike on its back
    axe = Part('Forsaken_Axe')
    tube(axe, S_WOOD, [hl(handslot, 0, -0.2, 0), hl(handslot, 0, 0.2, 0), hl(handslot, 0, 0.62, 0), hl(handslot, 0, 0.86, 0)],
         [0.034, 0.034, 0.032, 0.03], RH, sides=6)
    tube(axe, S_WRAP, [hl(handslot, 0, -0.08, 0), hl(handslot, 0, 0.14, 0)], [0.042, 0.042], RH, sides=6)
    R3 = handslot.to_3x3()
    c = V(*hl(handslot, 0, 0.7, 0))
    # blade outline in the slot's x-y plane: from the haft out to a long curved edge with a beard hooking down
    outline = [V(0.02, -0.06, 0), V(0.14, -0.1, 0), V(0.28, -0.26, 0), V(0.34, -0.1, 0), V(0.36, 0.06, 0), V(0.32, 0.18, 0), V(0.16, 0.12, 0), V(0.02, 0.1, 0)]
    verts = [c + R3 @ (p + V(0, 0, th * (0.35 if p.x > 0.25 else 1))) for th in (0.03, -0.03) for p in outline]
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
    tube(axe, S_IRON, [hl(handslot, -0.02, 0.7, 0), hl(handslot, -0.14, 0.72, 0), hl(handslot, -0.24, 0.76, 0)], [0.04, 0.025, 0.0], RH, sides=5)
    S_AXE = 1.3
    axe.verts = [handslot.translation + (p - handslot.translation) * S_AXE for p in axe.verts]
    ob = axe.build(); PARTS.append(ob)
    bends = {'spine': 7, 'chest': 7, 'head': -6}
else:
    # ---- Lank strands of hair hanging from the back and sides of the head ----
    hair = Part('Forsaken_Hair')
    for k, a in enumerate([-110, -80, -40, 0, 40, 80, 110]):
        r = math.radians(a)
        root = hp(math.sin(r) * 0.42, math.cos(r) * 0.36 + 0.02, 0.62)
        blade_geo(hair, (2, 5), root, V(math.sin(r) * 0.25, math.cos(r) * 0.3 + 0.1, -1), V(math.cos(r), -math.sin(r), 0), 0.5 + 0.06 * (k % 2),
                  0.11, t=0.04, bones=HB, bend=V(math.sin(r) * 0.06, 0.08, 0), profile=(0.8, 1.0, 0.8, 0.55, 0.0))
    ob = hair.build(); PARTS.append(ob)
    # ---- A tall stiff collar, flaring up behind the head ----
    collar = Part('Forsaken_Collar')
    rows = []
    for j, (z, r, back) in enumerate([(1.36, 0.4, 0.18), (1.29, 0.35, 0.1), (1.22, 0.31, 0.04), (1.16, 0.29, 0.0)]):
        row = []
        for i in range(13):
            a = math.radians(-150 + i * 300 / 12)  # (open at the front)
            row.append((math.sin(a) * r * 1.1, math.cos(a) * r * 0.9 + back * 0.4, z + back * (0.5 + 0.5 * math.cos(a)) * 0.6))
        rows.append(row)
    sheet(collar, S_COWL, rows, lambda p: {'chest': 1.0})
    ob = collar.build(smooth=True); solid(ob, 0.045); PARTS.append(ob)
    # ---- A bandolier across the chest, glowing green vials in its loops ----
    band = Part('Forsaken_Bandolier')
    path = [(0.3, -0.06, 1.24), (0.16, -0.3, 1.08), (0.0, -0.36, 0.92), (-0.16, -0.36, 0.78), (-0.3, -0.26, 0.64)]
    tube(band, (2, 2), path, [0.04] * len(path), [{'chest': 1.0}, {'chest': 1.0}, {'chest': 0.6, 'spine': 0.4}, {'spine': 1.0}, {'hips': 1.0}], sides=6)
    band.build(); PARTS.append(bpy.data.objects['Forsaken_Bandolier'])
    vials = Part('Forsaken_Vials', PLAGUE)
    corks = Part('Forsaken_Corks')
    for k in range(4):
        t = 0.2 + 0.2 * k
        i = min(3, int(t * 4)); f = t * 4 - i
        p = V(*path[i]).lerp(V(*path[i + 1]), f) + V(0, -0.05, 0)
        bw = {'chest': 1.0} if p.z > 0.95 else {'spine': 1.0}
        ball(vials, S_EYES, tuple(p), (0.05, 0.045, 0.075), bw, rings=4, sides=8)
        tube(corks, S_WOOD, [tuple(p + V(0, 0, 0.07)), tuple(p + V(0, 0, 0.11))], [0.025, 0.028], bw, sides=6)
    PARTS.append(vials.build(smooth=True)); PARTS.append(corks.build())
    # ---- The flask in the right hand: a round bottle of glowing plague, a stoppered neck ----
    flask = Part('Forsaken_Flask', PLAGUE)
    ball(flask, S_EYES, hl(handslot, 0, 0.16, 0), (0.1, 0.1, 0.1), RH, rings=6, sides=10)
    PARTS.append(flask.build(smooth=True))
    fneck = Part('Forsaken_FlaskNeck')
    tube(fneck, (2, 4), [hl(handslot, 0, 0.24, 0), hl(handslot, 0, 0.34, 0)], [0.04, 0.035], RH, sides=8)
    tube(fneck, S_WOOD, [hl(handslot, 0, 0.33, 0), hl(handslot, 0, 0.39, 0)], [0.042, 0.046], RH, sides=8)
    PARTS.append(fneck.build())
    bends = {'spine': 9, 'chest': 8, 'head': -8}

# ---- A stoop: back bent a little, the head pushed forward (made the rest pose, so every clip plays that way) ----
K.rest_pose_apply('Forsaken', bends)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
# ---- The shared head, last ----
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Forsaken') and not o.hide_render]
ground_head(rig, MESHES)
K.export('Forsaken', OUT, NAME)
