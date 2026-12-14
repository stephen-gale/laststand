# Builds the Redmask Cutthroat (mobs/human source GLB), the outlaw brotherhood's footpad, in Blender, headless, from
# KayKit's Mage: his rig, body, arms, legs and head (dark hair tied back), and every one of the Adventurers'
# animations, kept; his hat, cape, wand, staff and spellbooks set aside. Slimmed with the shared S3 body
# (scripts/blender/body.py) and given the shared grounded face (scripts/blender/head.py), then dressed as the
# references' masked highwaymen (reference brief: mobs/human/reference-brief.md on the models branch):
#   - the red cloth mask that is the whole brotherhood's mark, over his nose and the lower half of his face, tied in a
#     knot at the back of his head with two short tails, its point hanging over his throat;
#   - a brown leather jerkin (the Mage's coat, repainted), linen shirt sleeves, dark leather bracers and belt;
#   - thick, studded leather pauldrons, so his shoulders read at phone distance;
#   - olive trousers, dark boots;
#   - a broad, heavy short sword.
#
# One material: the Mage's colour atlas, repainted (brown leather, linen, olive, iron and the mask's red), the new
# parts on its unused swatches. A sand-coloured palette of the same atlas (human-sand_texture.png) dresses the
# desert's bandits (TINTS in src/ui/models.ts).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/human.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/human.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/human.blend,
# <out>/human_texture.png and the desert palette's human-sand_texture.png. The Redmask Firebrand (human_caster.py) is
# built on human.blend.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, swatch_uv
from body import slim_body
from head import ground_head, warp

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Mage.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Human_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the sword is built in its frame)

# ---- Set aside what a cutthroat doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Mage_Hat', 'Mage_Cape', '1H_Wand', '2H_Staff', 'Spellbook', 'Spellbook_open', 'Icosphere']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Mage_Body', 'Human_Body'), ('Mage_ArmLeft', 'Human_ArmLeft'), ('Mage_ArmRight', 'Human_ArmRight'),
             ('Mage_LegLeft', 'Human_LegLeft'), ('Mage_LegRight', 'Human_LegRight'), ('Mage_Head', 'Human_Head')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Human_Body', 'Human_ArmLeft', 'Human_ArmRight', 'Human_LegLeft', 'Human_LegRight']]
HEAD = bpy.data.objects['Human_Head']

# ---- The shared slim body (S3); the face comes last (ground_head, below) ----
slim_body(rig, BODY + [HEAD])

# ---- The texture: the Mage's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['mage_texture']
mat = bpy.data.materials['mage_texture']; mat.name = 'human'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette (the wiki's Westfall and Elwynn highwaymen): brown leather and olive cloth (main), dark leather and iron
# (supporting), the mask's red (accent).
LEA_D, LEA, LEA_L = rgb(70, 38, 20), rgb(138, 82, 44), rgb(196, 134, 80)
DARK_D, DARK = rgb(30, 20, 14), rgb(74, 48, 30)
LINEN_D, LINEN = rgb(150, 128, 98), rgb(232, 218, 188)
OLIVE_D, OLIVE = rgb(62, 62, 30), rgb(138, 132, 70)
BOOT_D, BOOT = rgb(36, 24, 16), rgb(96, 62, 38)
RED_D, RED, RED_L = rgb(92, 10, 12), rgb(176, 26, 24), rgb(232, 74, 54)
IRON_D, IRON, IRON_L = rgb(56, 58, 64), rgb(140, 144, 152), rgb(236, 238, 242)
BRASS_D, BRASS = rgb(110, 78, 30), rgb(222, 180, 90)
HAIR_D, HAIR = rgb(26, 18, 14), rgb(84, 58, 40)
SKIN_D, SKIN = rgb(196, 128, 92), rgb(246, 196, 160)

S_SHIRT, S_BRACER, S_MASK, S_IRON, S_BRASS, S_GRIP, S_PAULD = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (2, 4)

def palette(LEA_D, LEA, LEA_L, OLIVE_D, OLIVE, RED_D, RED, RED_L, LINEN_D, LINEN):
    recolour(0, 0, SKIN_D, SKIN); recolour(2, 7, SKIN_D, SKIN)        # (skin: face and hands)
    recolour(0, 1, HAIR_D, HAIR)                                       # hair
    recolour(0, 2, rgb(14, 10, 8), rgb(60, 44, 34))                    # eyes and the hair's tie
    recolour(1, 0, LEA_D, LEA_L, 0.07)                                 # the coat: a leather jerkin
    recolour(0, 4, DARK_D, DARK, 0.05)                                 # its hem and the cuffs: dark leather
    recolour(0, 3, IRON_D, IRON_L)                                     # buttons and buckle: iron studs
    recolour(0, 5, DARK_D * 0.8, DARK * 0.9, 0.04)                     # the belt
    recolour(2, 2, LEA_D, LEA, 0.05)                                   # the pouch
    recolour(1, 7, OLIVE_D, OLIVE, 0.07)                               # trousers
    recolour(2, 3, BOOT_D, BOOT, 0.05)                                 # boots
    # Linen sleeves, a little creased; dark leather bracers laced up the forearm.
    paint(S_SHIRT, lambda u, v: mix(LINEN_D, LINEN, ss(0.0, 0.8, v)) * blotch(0.07) * (1 - 0.12 * ss(0.3, 0.5, np.abs(((u * 3) % 1) - 0.5))))
    paint(S_BRACER, lambda u, v: mix(DARK_D, DARK, ss(0.0, 0.9, v)) * blotch(0.05) + (LEA_L - DARK)[None, None] * 0.5 * (np.abs(((v * 4) % 1) - 0.5) < 0.05))
    # The mask: red cloth, darker in the folds, a highlight where it's drawn tight over the nose and chin.
    paint(S_MASK, lambda u, v: mix(RED_D, RED, ss(0.0, 0.6, v)) * blotch(0.06) * (1 - 0.18 * ss(0.35, 0.5, np.abs(((u * 5 + v * 0.6) % 1) - 0.5)))
          + (RED_L - RED)[None, None] * 0.5 * ss(0.7, 1.0, v))
    paint(S_PAULD, lambda u, v: mix(DARK_D, DARK * 1.25, ss(0.2, 1.0, v)) * blotch(0.04))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * blotch(0.04) + (IRON_L - IRON)[None, None] * ss(0.85, 0.97, np.abs(u - 0.5) * 2))
paint(S_BRASS, lambda u, v: mix(BRASS_D, BRASS, ss(0, 0.8, v)) + 0.15 * (np.abs(u - 0.5) < 0.06))
paint(S_GRIP, lambda u, v: mix(DARK_D, DARK, 0.5 + 0.5 * np.sin(v * 40 + u * 6)))

# The desert's bandits wear the same clothes in sun-bleached sand and rust, with a dust-brown mask.
palette(rgb(110, 76, 40), rgb(190, 146, 92), rgb(236, 206, 150), rgb(112, 86, 50), rgb(204, 170, 110),
        rgb(70, 40, 22), rgb(150, 86, 40), rgb(206, 136, 70), rgb(160, 140, 110), rgb(238, 228, 204))
K.save('human_sand', f'{OUT}/human-sand_texture.png')
palette(LEA_D, LEA, LEA_L, OLIVE_D, OLIVE, RED_D, RED, RED_L, LINEN_D, LINEN)
img = K.save('human_texture', f'{OUT}/human_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- Bracers: the forearms' coat faces moved onto their own swatches by the bone they follow ----
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Human_Arm{side}'], lambda b, rc: S_BRACER if rc == (1, 0) and not b.startswith('upperarm') else None)

# ---- Pauldrons: two overlapping lames of hard leather over each shoulder (the upper one on the collar, the lower
# one capping the arm), dark rims and iron studs: squared and stepped, so they read as armour at a distance ----
pa = Part('Human_Pauldron_L')
for c, r, bones in ((V(0.26, 0.0, 1.235), (0.16, 0.19, 0.075), {'chest': 0.35, 'upperarm.l': 0.65}),
                    (V(0.38, 0.0, 1.18), (0.15, 0.18, 0.08), {'upperarm.l': 1.0})):
    ball(pa, S_PAULD, tuple(c), r, bones, rings=4, sides=8)
    tube(pa, S_BRASS, [tuple(c + V(-0.02, -r[1] * 0.97, -0.015)), tuple(c + V(r[0] * 0.7, -r[1] * 0.6, -0.015)), tuple(c + V(r[0] * 0.99, 0, -0.015)),
                       tuple(c + V(r[0] * 0.7, r[1] * 0.6, -0.015)), tuple(c + V(-0.02, r[1] * 0.97, -0.015))], [0.022] * 5, bones, sides=5)
    for a in (-0.8, 0.0, 0.8):
        ball(pa, S_IRON, tuple(c + V(r[0] * 0.35, r[1] * 0.6 * math.sin(a), r[2] * 0.85)), 0.03, bones, rings=3, sides=6)
pa.build(); pa.build(mirror=True)

# ---- The short sword, in his right hand's weapon slot (+Y along the blade, as the Knight's sword): broad, heavy ----
sword = Part('Human_Sword')
WB = {'hand.r': 1.0}
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
tube(sword, S_GRIP, [hl(0, -0.2, 0), hl(0, 0.0, 0), hl(0, 0.16, 0)], [0.04, 0.042, 0.04], WB, sides=6)
ball(sword, S_BRASS, hl(0, -0.25, 0), 0.07, WB, rings=4, sides=6)
slab(sword, S_BRASS, [hl(-0.2, 0.15, -0.05), hl(0.2, 0.15, -0.05), hl(0.2, 0.15, 0.05), hl(-0.2, 0.15, 0.05),
                      hl(-0.22, 0.24, -0.05), hl(0.22, 0.24, -0.05), hl(0.22, 0.24, 0.05), hl(-0.22, 0.24, 0.05)], WB)
T = 0.035
blade = [(0.24, 0.11), (0.6, 0.12), (0.88, 0.1), (1.02, 0.05), (1.1, 0.0)]
verts, faces, fuv = [], [], []
for y, w in blade:  # a diamond section: the edges thin, the spine thick
    verts += [hl(-w, y, 0), hl(0, y, T), hl(w, y, 0), hl(0, y, -T)]
for i in range(len(blade) - 1):
    a, b = i * 4, (i + 1) * 4
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append((a + k, a + k2, b + k2, b + k))
        fuv.append([swatch_uv(S_IRON, [0, 0.5, 1, 0.5][k], i / 4), swatch_uv(S_IRON, [0, 0.5, 1, 0.5][k2], i / 4),
                    swatch_uv(S_IRON, [0, 0.5, 1, 0.5][k2], (i + 1) / 4), swatch_uv(S_IRON, [0, 0.5, 1, 0.5][k], (i + 1) / 4)])
faces.append((0, 3, 2, 1)); fuv.append([swatch_uv(S_IRON, 0.5, 0)] * 4)
sword.add(verts, faces, fuv, WB)
sword.build()

# ---- The shared grounded face; the mask is laid over it after ----
ground_head(rig)

# ---- The mask: a shell of cloth over the lower face, laid over the finished (grounded) face, from just under the
# eyes down past the chin, round to behind the cheeks. Built after ground_head, so nothing of the face is moved after
# it and nothing pokes through: the cloth is an envelope of every vertex of the head under it (the nose's tip
# included), a little proud, so it's drawn taut from the nose to the cheeks ----
from mathutils.bvhtree import BVHTree
neck = rig.matrix_world @ rig.data.bones['head'].head_local
mw = HEAD.matrix_world
hv = [mw @ v.co for v in HEAD.data.vertices]
tree = BVHTree.FromPolygons(hv, [tuple(p.vertices) for p in HEAD.data.polygons])
AX = V(0, 0.12, 0)  # (the head's axis sits a little behind the neck: the face is shallower than the skull)
TOP, BOT = neck.z + warp(V(0, -0.4, 0.31)).z, neck.z + warp(V(0, -0.4, 0.0)).z  # (just under the eyes, over the bridge of the nose; and under the chin)
def surface(a, z):  # the head's surface at height z, angle a round its axis (0 = the face), and the way out
    d = V(math.sin(a), -math.cos(a), 0)
    c = V(neck.x, neck.y, z) + AX
    hit, nrm, _, _ = tree.ray_cast(c + d * 2.0, -d)
    return (hit if hit is not None else c + d * 0.3), d
ANG = np.linspace(math.radians(-118), math.radians(118), 25)
ZS = np.linspace(TOP, BOT, 9)
C0 = V(neck.x, neck.y, 0) + AX
cyl = [(math.atan2((p - C0).x, -(p - C0).y), p.z, (p - C0).to_2d().length) for p in hv]
dA, dZ = ANG[1] - ANG[0], ZS[0] - ZS[1]
rows = []
for i, z in enumerate(ZS):
    row = []
    for a in ANG:
        p, d = surface(a, z)
        r = (p - C0).to_2d().length
        # (across the face, the envelope: no vertex within a grid step of this node, the nose's tip included, may
        # stand prouder than the cloth; to the sides, where the ears are, it just follows the cheek)
        if abs(a) < math.radians(55):
            r = max([r] + [rr for aa, zz, rr in cyl if abs(aa - a) <= dA * 1.02 and abs(zz - z) <= dZ * 1.02])
        r += 0.03
        row.append(V(C0.x + d.x * r, C0.y + d.y * r, z))
    rows.append(row)
# It hangs straight down from the chin rather than tucking in to the throat.
for i in range(1, len(ZS)):
    for k in range(len(ANG)):
        up = rows[i - 1][k] - AX - V(neck.x, neck.y, 0); now = rows[i][k] - AX - V(neck.x, neck.y, 0)
        if now.to_2d().length < up.to_2d().length * 0.97:
            r = up.to_2d().length * (0.97 if i < len(ZS) - 1 else 0.93)
            xy = now.to_2d().normalized() * r
            rows[i][k] = V(xy.x, xy.y, now.z) + AX + V(neck.x, neck.y, 0)
mk = Part('Human_Mask')
verts, faces, fuv = [], [], []
NA = len(ANG)
for i, row in enumerate(rows):
    for p in row: verts.append(tuple(p))
for i, row in enumerate(rows):  # (the inner wall, a little in: thickness)
    for k, p in enumerate(row):
        p0, d = surface(ANG[k], ZS[i]); verts.append(tuple(p - d * 0.03))
off = len(rows) * NA
def uvf(i, k): return swatch_uv(S_MASK, k / (NA - 1), 1 - i / (len(ZS) - 1))
for i in range(len(ZS) - 1):
    for k in range(NA - 1):
        a0, a1, b0, b1 = i * NA + k, i * NA + k + 1, (i + 1) * NA + k, (i + 1) * NA + k + 1
        faces.append((a0, b0, b1, a1)); fuv.append([uvf(i, k), uvf(i + 1, k), uvf(i + 1, k + 1), uvf(i, k + 1)])
        faces.append((off + a0, off + a1, off + b1, off + b0)); fuv.append([uvf(i, k)] * 4)
for k in range(NA - 1):  # the top and bottom edges
    for i, flip in ((0, False), (len(ZS) - 1, True)):
        q = (i * NA + k, i * NA + k + 1, off + i * NA + k + 1, off + i * NA + k)
        faces.append(tuple(reversed(q)) if flip else q); fuv.append([uvf(i, k)] * 4)
for i in range(len(ZS) - 1):  # the side edges
    for k, flip in ((0, True), (NA - 1, False)):
        q = (i * NA + k, (i + 1) * NA + k, off + (i + 1) * NA + k, off + i * NA + k)
        faces.append(tuple(reversed(q)) if flip else q); fuv.append([uvf(i, k)] * 4)
mk.add(verts, faces, fuv, {'head': 1.0})
mk.build()

# The band round the back of the head, the knot and its two tails, and the point hanging over his throat.
HB = {'head': 1.0}
def outline(z, a):  # the head's surface at height z, angle a round its axis (0 = the face, pi = the back), and a bit out
    p, d = surface(a, z)
    return p + d * 0.035
tie = Part('Human_MaskTie')
ZB = TOP - 0.05
pts = [tuple(outline(ZB - 0.04 * math.cos(a), a)) for a in np.linspace(math.radians(112), math.radians(248), 9)]
tube(tie, S_MASK, pts, [0.05] * len(pts), HB, sides=6)
back = outline(ZB, math.pi)
ball(tie, S_MASK, tuple(back + V(0, 0.04, 0)), (0.1, 0.08, 0.08), HB, rings=4, sides=8)
for s in (1, -1):
    blade_geo(tie, S_MASK, tuple(back + V(s * 0.03, 0.06, -0.02)), V(s * 0.35, 0.5, -1), V(1, 0, 0), 0.32, 0.12, t=0.04, bones=HB, bend=V(0, 0.06, 0))
chin = min((p for p in hv if abs(p.x) < 0.08 and p.z < neck.z + 0.12), key=lambda p: p.y)  # (the front of the chin)
blade_geo(tie, S_MASK, tuple(V(0, chin.y - 0.04, neck.z + warp(V(0, -0.4, 0.1)).z)), V(0, -0.25, -1), V(1, 0, 0), 0.26, 0.5, t=0.05, bones=HB,
          bend=V(0, 0.08, 0), profile=(1.0, 0.95, 0.75, 0.4, 0.0))
tie.build()


K.export('Human', OUT, 'human')
