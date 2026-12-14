# Builds the Embervein Ironguard (models/ironguard source GLB), the Dark Iron-style dwarf warrior, in Blender, headless,
# from KayKit's Barbarian: his rig, head (and its beard), body, arms, legs and round shield, and every one of the
# Adventurers' animations, kept; his bear hat, cape, mug and axes set aside.
#
# A dwarf: legs made a third shorter (the bones too, the hips lowered to match, so every clip still plants his feet),
# the torso and arms broadened (scripts/blender/body.py's slim_body run the other way: a dwarf's bulk is the point), and
# the shared grounded head (scripts/blender/head.py) made a little broader in the jaw. Coal-grey skin and eyes that
# glow like embers (the eyes moved onto a second, glowing material). New low-poly parts weighted to the same bones: a
# great braided beard of fire-red hair down to the belt with a moustache and two braids capped in brass, a domed iron
# helm with a nose guard, cheek plates and a crest, massive layered pauldrons, a breastplate, a broad belt with a brass
# buckle, plate tassets over a mail skirt, and a heavy one-handed warhammer. The Barbarian's round shield is kept,
# grown and repainted as iron banded in molten red. (Reference brief: mobs/dwarf/reference-brief.md on the models branch.)
#
# One material plus the glow: the Barbarian's colour atlas, repainted (gnollkit's painter and part builders).
# The caster (scripts/blender/dwarf_caster.py) opens dwarf.blend and swaps the warrior's kit for its own.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/dwarf.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/ironguard.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/dwarf.blend and
# <out>/dwarf_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, rgb, ss, mix, tube, ball, blade_geo, slab
from body import slim_body, BODY
from head import ground_head, HEAD

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Dwarf_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a dwarf doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Hat', 'Barbarian_Cape', 'Mug', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
BASE = []
for a, b in [('Barbarian_Head', 'Dwarf_Head'), ('Barbarian_Body', 'Dwarf_Body'), ('Barbarian_ArmLeft', 'Dwarf_ArmLeft'),
             ('Barbarian_ArmRight', 'Dwarf_ArmRight'), ('Barbarian_LegLeft', 'Dwarf_LegLeft'), ('Barbarian_LegRight', 'Dwarf_LegRight')]:
    bpy.data.objects[a].name = b; BASE.append(bpy.data.objects[b])
shield = bpy.data.objects['Barbarian_Round_Shield']; shield.name = 'Dwarf_Shield'

mat = bpy.data.materials['barbarian_texture']; mat.name = 'dwarf'
src_img = bpy.data.images['barbarian_texture']
px = K.setup(rig, src_img, mat)
glow = K.glow('dwarf_glow', (1.0, 0.2, 0.04), 3.0)

# ---- The atlas ----
# The Barbarian's own swatches (kept on his head, body, arms, legs and shield), and new ones for the new parts.
S_SKIN, S_HAIR, S_EYE, S_BUCKLE = (0, 0), (0, 1), (0, 2), (0, 3)
S_STRAP, S_BELT, S_SHIRT, S_SLEEVE, S_FUR, S_TROUSER, S_GLOVE, S_BOOT = (0, 6), (0, 7), (1, 0), (1, 1), (1, 2), (1, 7), (2, 7), (2, 3)
S_SH_FACE, S_SH_A, S_SH_B, S_SH_C, S_SH_D = (1, 4), (1, 6), (1, 3), (2, 2), (2, 0)  # (the shield's)
S_IRON, S_TRIM, S_BRASS, S_MAIL, S_BEARD, S_BRAID, S_WOOD = (0, 4), (0, 5), (1, 5), (2, 1), (2, 4), (2, 5), (2, 6)
S_STEEL, S_HELM, S_ROBE, S_ROBE2, S_CAGE, S_LEATHER = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5)

# The Ironguard's palette (from the reference sheet: coal-grey skin, fire-red beards, blackened iron plate with molten
# red trim, brass fittings, dark red cloth under it).
PAL = dict(
    skin=(rgb(40, 40, 48), rgb(138, 136, 146)),
    beard=(rgb(96, 22, 6), rgb(226, 92, 30), rgb(255, 170, 80)),
    iron=(rgb(26, 26, 32), rgb(84, 82, 92), rgb(196, 190, 196)),
    trim=(rgb(110, 16, 8), rgb(226, 72, 24)),
    brass=(rgb(110, 70, 26), rgb(226, 170, 74), rgb(255, 236, 170)),
    cloth=(rgb(64, 12, 12), rgb(150, 34, 28)),
    trouser=(rgb(28, 26, 30), rgb(78, 72, 80)),
    leather=(rgb(34, 24, 20), rgb(96, 70, 52)),
    fur=(rgb(46, 40, 40), rgb(132, 120, 116)),
)


def paint_atlas(P):
    def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)
    SD, SL = P['skin']
    K.recolour(*S_SKIN, SD, SL, 0.05)
    BD, BM, BL = P['beard']
    K.recolour(*S_HAIR, BD, BM * 1.05)
    K.paint(S_EYE, lambda u, v: mix(rgb(255, 120, 30), rgb(255, 230, 140), ss(0.4, 1, v)))
    K.recolour(*S_BUCKLE, P['brass'][0], P['brass'][2])
    LD, LL = P['leather']
    K.recolour(*S_STRAP, LD, LL, 0.06); K.recolour(*S_BELT, LD * 0.8, LL * 0.85, 0.06)
    CD, CL = P['cloth']
    K.recolour(*S_SHIRT, CD, CL, 0.06)
    ID, IM, IL = P['iron']
    # mail: rows of small rings, dark between them, lit on their tops
    def mail(u, v):
        rows = np.abs(((v * 26) % 1) - 0.5) * 2; cols = np.abs((((u * 9) + 0.5 * (np.floor(v * 26) % 2)) % 1) - 0.5) * 2
        ring = ss(0.55, 0.9, np.maximum(rows, cols * 0.8))
        base = mix(ID, IM, ss(0.0, 1.0, v) * 0.6 + 0.2)
        return mix(base * 1.15, ID * 0.7, ring) * mot(0.05)
    K.paint(S_MAIL, mail)
    K.paint(S_SLEEVE, mail)
    TD, TL = P['trouser']
    K.recolour(*S_TROUSER, TD, TL, 0.06)
    K.recolour(*S_GLOVE, ID, IM * 1.1)
    K.recolour(*S_BOOT, ID, IM)
    FD, FL = P['fur']
    K.recolour(*S_FUR, FD, FL, 0.1)
    TRD, TRL = P['trim']
    # plate: blackened iron, a lit top edge, painted occlusion at the bottom, a few hammered dents
    plate = lambda u, v: (mix(ID, IM, ss(0.0, 0.85, v)) + (IL - IM)[None, None] * ss(0.88, 0.97, v) * 0.8) * mot(0.07)
    K.paint(S_IRON, plate)
    K.paint(S_HELM, lambda u, v: (mix(ID, IM, ss(0.1, 0.9, v)) + (IL - IM)[None, None] * ss(0.9, 1.0, v) * 0.7
                                  + (IL - IM)[None, None] * (np.abs(u - 0.25) < 0.03) * 0.25) * mot(0.06))
    K.paint(S_TRIM, lambda u, v: mix(TRD, TRL, ss(0.0, 0.8, v)) + rgb(255, 190, 90)[None, None] * ss(0.85, 1.0, v) * 0.35)
    K.paint(S_BRASS, lambda u, v: mix(P['brass'][0], P['brass'][1], ss(0, 0.7, v)) + (P['brass'][2] - P['brass'][1])[None, None] * ss(0.8, 0.95, v))
    K.paint(S_STEEL, lambda u, v: mix(IM * 0.9, IL, ss(0.1, 0.9, v)) * mot(0.05))
    # the beard: locks running down it, dark between, lit along their middles, darker toward the tips
    def beard(u, v):
        strands = 0.5 + 0.5 * np.sin(u * 2 * np.pi * 7 + np.sin(v * 9) * 0.8)
        col = mix(BD, BM, ss(0.0, 0.6, v) * 0.7 + 0.3 * strands)
        return col + (BL - BM)[None, None] * (strands > 0.85) * ss(0.4, 1.0, v) * 0.5
    K.paint(S_BEARD, beard)
    K.paint(S_BRAID, lambda u, v: mix(BD, BM, 0.4 + 0.6 * (0.5 + 0.5 * np.sin(v * 2 * np.pi * 6 + u * 6))) + (BL - BM)[None, None] * 0.15)
    K.paint(S_WOOD, lambda u, v: mix(rgb(40, 24, 14), rgb(112, 72, 40), 0.5 + 0.5 * np.sin(u * 12 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
    K.paint(S_LEATHER, lambda u, v: mix(LD, LL, ss(0, 0.8, v)) * mot(0.06))
    # the shield: an iron face (S_SH_FACE), its rim and boss iron, its bands molten red
    K.recolour(*S_SH_FACE, ID, IM * 1.1, 0.08)
    K.recolour(*S_SH_A, TRD, TRL)
    K.recolour(*S_SH_B, ID * 0.8, IL * 0.8)
    K.recolour(*S_SH_C, IM * 0.8, IL)
    K.recolour(*S_SH_D, TRD, TRL)
    return K.px


paint_atlas(PAL)
img = K.save('dwarf_texture', f'{OUT}/dwarf_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# The boots' fur tops and the waist's fur stay fur (dark grey); the sleeves become mail; the hands iron gauntlets.

# ---- A dwarf's build: short legs (bones and meshes), the hips lowered to match ----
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

LEG = float(os.environ.get('DWARF_LEG', '0.62'))  # (the upper and lower leg's length, as a share of the Barbarian's)
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local
drop = (bh('upperleg.l').z - bh('foot.l').z) * (1 - LEG)
rig.data.pose_position = 'POSE'
for side in ('l', 'r'):
    rig.pose.bones[f'upperleg.{side}'].scale = (1, LEG, 1)
    rig.data.bones[f'foot.{side}'].inherit_scale = 'NONE'
    # (the IK controls stay where they are: the clips don't use them, and their bones keep the feet on the floor)
# The hips (and so everything above) lowered; the legs, hanging from them, now reach the floor again.
rig.pose.bones['hips'].location = rig.data.bones['hips'].matrix_local.to_3x3().inverted() @ V(0, 0, -drop)
shieldmods = shield  # (the shield follows handslot.l as a child of the bone: carried along by the pose apply)
apply_pose(BASE)
for side in ('l', 'r'): rig.data.bones[f'foot.{side}'].inherit_scale = 'FULL'
bpy.context.view_layer.update()
# The arms hang from a lower chest now: the elbow and hand IK targets lowered too (unused by the clips, kept tidy).
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r', 'kneeIK.l', 'kneeIK.r'):
    b = rig.data.edit_bones[n]; dz = -drop if 'knee' not in n else -drop * 0.5
    b.head.z += dz; b.tail.z += dz
bpy.ops.object.mode_set(mode='OBJECT')
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
print('DWARF legs', LEG, 'drop', round(drop, 3), 'hips', tuple(round(x, 3) for x in bh('hips')), 'foot', tuple(round(x, 3) for x in bh('foot.l')))

# ---- Broad, not slim: the shared body function run the other way, then the shared head, broader in the jaw ----
slim_body(rig, BASE, dict(BODY, torso=(1.14, 1.06), limbs=1.12, hands=1.2))
DHEAD = dict(HEAD, scale=float(os.environ.get('DWARF_HEAD', '0.66')), width=0.92, jaw=0.9, ear=0.75)
ground_head(rig, BASE, DHEAD)
for o in BASE: o.data.update()

# The shield: grown a little, about its grip.
for v in shield.data.vertices: v.co *= 1.12
shield.data.update()

# The eyes glow: the head's eye faces onto the glowing material.
headm = bpy.data.objects['Dwarf_Head']
headm.data.materials.append(glow)
uvl = headm.data.uv_layers.active.data
eyes = []
for p in headm.data.polygons:
    u = sum(uvl[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvl[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_EYE:
        p.material_index = 1; eyes.append(headm.matrix_world @ p.center)

# ---- Measured: the head, the face and the torso (after the reshaping) ----
NECK = bh('head')
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv); HBOT = min(p.z for p in hv)
EYE_Z = sum(p.z for p in eyes) / len(eyes); EYE_Y = min(p.y for p in eyes); EYE_X = max(abs(p.x) for p in eyes)
def head_r(z, a):
    """The head's reach from its middle line along direction a (radians, 0 = straight ahead, +pi/2 = his left), near height z."""
    d = V(math.sin(a), -math.cos(a), 0)
    near = [p for p in hv if abs(p.z - z) < 0.035]
    return max([(p - V(0, CY, p.z)).dot(d) for p in near if (p - V(0, CY, p.z)).normalized().dot(d) > 0.85] or [0.2])
CY = sum(p.y for p in hv) / len(hv)
hair = []
for p in headm.data.polygons:
    u = sum(uvl[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvl[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_HAIR: hair.append(headm.matrix_world @ p.center)
BEARD_TOP = max(p.z for p in hair if p.y < EYE_Y + 0.05 and abs(p.x) < 0.08 and p.z < EYE_Z - 0.03)  # (the moustache's top)
BEARD_BOT = min(p.z for p in hair); BEARD_Y = min(p.y for p in hair); BEARD_X = max(abs(p.x) for p in hair if p.z < EYE_Z - 0.08)
bodym = bpy.data.objects['Dwarf_Body']
bv = [bodym.matrix_world @ v.co for v in bodym.data.vertices]
def body_r(z, a, pts=None):
    """The torso's reach from the spine along direction a near height z."""
    d = V(math.sin(a), -math.cos(a), 0)
    near = [p for p in (pts or bv) if abs(p.z - z) < 0.04]
    return max([(p - V(0, 0, p.z)).dot(d) for p in near if (p - V(0, 0, p.z)).normalized().dot(d) > 0.9] or [0.2])
CHEST = bh('chest'); SPINE = bh('spine'); HIPS = bh('hips')
print('DWARF head', round(HBOT, 3), round(HTOP, 3), 'eyes z', round(EYE_Z, 3), 'y', round(EYE_Y, 3), 'x', round(EYE_X, 3),
      'beard', round(BEARD_TOP, 3), round(BEARD_BOT, 3), round(BEARD_Y, 3), round(BEARD_X, 3), 'neck', tuple(round(x, 3) for x in NECK),
      'chest', round(CHEST.z, 3), 'hips', round(HIPS.z, 3), 'front at chest', round(body_r(CHEST.z, 0), 3), 'side', round(body_r(CHEST.z, math.pi / 2), 3))
handslot_r = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
HB = {'head': 1.0}

def shell(part, sw, zs, angs, off, bones, pts=None, thick=0.03, close=False, ruv=None):
    """A plate wrapped round the torso: rows at heights zs, columns at angles angs (radians, 0 ahead), each vertex `off`
    out from the body's surface there (off a number or f(z, a)); with thickness. bones a dict or f(z, a) -> dict."""
    rows, cols = len(zs), len(angs)
    verts, wts = [], []
    for k, t in enumerate((0, thick)):
        for z in zs:
            for a in angs:
                o = off(z, a) if callable(off) else off
                r = body_r(z, a, pts) + o + t
                verts.append(V(math.sin(a) * r, -math.cos(a) * r, z)); wts.append(bones(z, a) if callable(bones) else bones)
    n = rows * cols
    idx = lambda k, i, j: k * n + i * cols + (j % cols)
    faces, fuv = [], []
    jmax = cols if close else cols - 1
    for i in range(rows - 1):
        for j in range(jmax):
            uq = [K.swatch_uv(sw, j / jmax, i / (rows - 1)), K.swatch_uv(sw, (j + 1) / jmax, i / (rows - 1)),
                  K.swatch_uv(sw, (j + 1) / jmax, (i + 1) / (rows - 1)), K.swatch_uv(sw, j / jmax, (i + 1) / (rows - 1))]
            faces.append((idx(1, i, j), idx(1, i, j + 1), idx(1, i + 1, j + 1), idx(1, i + 1, j))); fuv.append(uq)
            faces.append((idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1))); fuv.append(uq)
    edge_uv = [K.swatch_uv(sw, 0.5, 0.97)] * 4
    for j in range(jmax):  # top and bottom edges
        for i, flip in ((0, True), (rows - 1, False)):
            f = (idx(0, i, j), idx(0, i, j + 1), idx(1, i, j + 1), idx(1, i, j))
            faces.append(f if flip else tuple(reversed(f))); fuv.append(edge_uv)
    if not close:
        for i in range(rows - 1):
            for j, flip in ((0, False), (cols - 1, True)):
                f = (idx(0, i, j), idx(1, i, j), idx(1, i + 1, j), idx(0, i + 1, j))
                faces.append(f if flip else tuple(reversed(f))); fuv.append(edge_uv)
    part.add(verts, faces, fuv, wts)

def vloft(part, sw, rings, weights, sides=12, cap0=True, cap1=True, v0=0.0, v1=1.0):
    """Horizontal elliptical rings stacked down a line: rings [(centre, rx, ry)], u round from the front."""
    verts, faces, fuv, wts, rr = [], [], [], [], []
    for (c, rx, ry), w in zip(rings, weights):
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(V(*c) + V(math.sin(a) * rx, -math.cos(a) * ry, 0)); wts.append(w); ring.append(len(verts) - 1)
        rr.append(ring)
    n = len(rings)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rr[i][k], rr[i + 1][k], rr[i + 1][k2], rr[i][k2]))
            fuv.append([K.swatch_uv(sw, k / sides, 1 - va), K.swatch_uv(sw, k / sides, 1 - vb), K.swatch_uv(sw, (k + 1) / sides, 1 - vb), K.swatch_uv(sw, (k + 1) / sides, 1 - va)])
    for ok, ring, w, vv, rev in ((cap0, rr[0], weights[0], v0, False), (cap1, rr[-1], weights[-1], v1, True)):
        if not ok: continue
        c = sum((verts[x] for x in ring), Vector()) / sides
        verts.append(c); wts.append(w); ci = len(verts) - 1
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], ci)
            faces.append(tuple(reversed(f)) if rev else f); fuv.append([K.swatch_uv(sw, 0.5, 1 - vv)] * 3)
    part.add(verts, faces, fuv, wts)

def wmix(a, b, t):
    """Blend two bone-weight dicts."""
    out = {}
    for k, x in a.items(): out[k] = out.get(k, 0) + x * (1 - t)
    for k, x in b.items(): out[k] = out.get(k, 0) + x * t
    return {k: x for k, x in out.items() if x > 1e-3}

# ---- The beard: a great spade of fire-red hair from under the nose down over the chest to the belt ----
HW = head_r(EYE_Z - 0.05, math.pi / 2)  # (the head's half-width at the cheeks)
beard = K.Part('Dwarf_Beard')
FRONT = BEARD_Y + 0.07
BOT = float(os.environ.get('DWARF_BEARD_BOT', str(HIPS.z + 0.24)))
chest_front = lambda z: -body_r(z, 0)
B_RINGS = []
NB = 9
for i in range(NB):
    t = i / (NB - 1)
    z = BEARD_TOP - 0.02 + (BOT - BEARD_TOP + 0.02) * t
    w = HW * (0.86 + 0.12 * math.sin(math.pi * min(1, t * 1.6))) * (1 - 0.88 * ss(0.45, 1.0, t))
    d = 0.11 + 0.05 * math.sin(math.pi * t) - 0.06 * ss(0.8, 1, t)
    yc = min(FRONT + 0.02 - 0.06 * t, (chest_front(z) if z < NECK.z else FRONT) - d * 0.55) if z < NECK.z + 0.05 else FRONT - 0.02
    B_RINGS.append((V(0, yc, z), max(0.03, w), max(0.03, d)))
B_W = [wmix(HB, {'chest': 1.0}, ss(NECK.z + 0.02, NECK.z - 0.25, r[0].z)) for r in B_RINGS]
vloft(beard, S_BEARD, B_RINGS, B_W, sides=14)
# the moustache: two thick locks from under the nose, sweeping out and down past the corners of the mouth
for s in (1, -1):
    tube(beard, S_BRAID, [(0, FRONT - 0.07, BEARD_TOP + 0.01), (s * 0.08, FRONT - 0.06, BEARD_TOP - 0.01), (s * 0.15, FRONT - 0.02, BEARD_TOP - 0.06), (s * 0.18, FRONT + 0.01, BEARD_TOP - 0.16)],
         [0.04, 0.045, 0.035, 0.0], HB, sides=7)
# two braids down the sides, each a chain of plaits ending in a brass ring and a tuft
for s in (1, -1):
    x0, z0 = s * HW * 0.85, BEARD_TOP - 0.1
    pts = [V(x0, FRONT + 0.05, z0 - 0.06 * k) for k in range(1)]
    for k in range(7):
        z = z0 - 0.07 * k
        y = min(FRONT + 0.04, (chest_front(z) if z < NECK.z else FRONT + 0.04) - 0.06)
        ball(beard, S_BRAID, (x0 * (1 + 0.04 * k), y, z), (0.05, 0.045, 0.05), wmix(HB, {'chest': 1.0}, ss(NECK.z, NECK.z - 0.3, z)), rings=4, sides=7)
    zb = z0 - 0.07 * 7
    yb = min(FRONT + 0.04, chest_front(zb) - 0.06)
    tube(beard, S_BRASS, [(x0 * 1.28, yb, zb + 0.03), (x0 * 1.28, yb, zb - 0.04)], [0.05, 0.05], {'chest': 1.0}, sides=8)
    blade_geo(beard, S_BEARD, (x0 * 1.28, yb, zb - 0.04), V(0, -0.1, -1), V(1, 0, 0), 0.12, 0.08, t=0.05, bones={'chest': 1.0}, bend=V(0, -0.02, 0))
beard.build(smooth=True)

# ---- The Ironguard's kit ----
KIT = []
# The helm: an iron dome over the crown down to the brow, a riveted rim, a crest from brow to nape, a nose guard and
# cheek plates.
helm = K.Part('Dwarf_Helm')
HZ = EYE_Z + 0.07  # (the rim's height: just above the brows)
HCY = CY + 0.02
def hr(a, z): return head_r(z, a) + 0.035
NH, NR = 14, 5
hverts, hfaces, huv = [], [], []
RIM = [hr(2 * math.pi * k / NH, HZ + 0.02) for k in range(NH)]
TOPZ = HTOP + 0.05
for i in range(NR + 1):
    th = (math.pi / 2) * i / NR  # 0 at the rim, pi/2 at the top
    for k in range(NH):
        a = 2 * math.pi * k / NH
        r = RIM[k] * math.cos(th) * (1.0 + 0.05 * math.sin(th))
        hverts.append(V(math.sin(a) * r, HCY - math.cos(a) * r, HZ + (TOPZ - HZ) * math.sin(th)))
for i in range(NR):
    for k in range(NH):
        k2 = (k + 1) % NH
        hfaces.append((i * NH + k, i * NH + k2, (i + 1) * NH + k2, (i + 1) * NH + k))
        huv.append([K.swatch_uv(S_HELM, k / NH, i / NR), K.swatch_uv(S_HELM, (k + 1) / NH, i / NR), K.swatch_uv(S_HELM, (k + 1) / NH, (i + 1) / NR), K.swatch_uv(S_HELM, k / NH, (i + 1) / NR)])
helm.add(hverts, hfaces, huv, HB)
# the rim: a thick band round the bottom edge, with rivets
rim = [V(math.sin(2 * math.pi * k / NH) * RIM[k] * 1.04, HCY - math.cos(2 * math.pi * k / NH) * RIM[k] * 1.04, HZ) for k in range(NH)]
for k in range(NH):
    a, b = rim[k], rim[(k + 1) % NH]
    tube(helm, S_IRON, [tuple(a), tuple(b)], [0.035, 0.035], HB, sides=5)
    if k % 2 == 0: ball(helm, S_BRASS, tuple(a * 1.0 + (a - V(0, HCY, HZ)).normalized() * 0.03), 0.022, HB, rings=3, sides=5)
# the crest: a raised ridge from the brow over the top to the nape, molten red along its edge
crest = [V(0, HCY - RIM[0] * math.cos(th) * 1.02 - 0.0, HZ + (TOPZ - HZ) * math.sin(th) + 0.02) for th in np.linspace(0.15, math.pi / 2, 5)]
crest += [V(0, HCY + RIM[NH // 2] * math.cos(th) * 1.02, HZ + (TOPZ - HZ) * math.sin(th) + 0.02) for th in np.linspace(math.pi / 2 - 0.3, 0.3, 4)]
tube(helm, S_TRIM, [tuple(p) for p in crest], [0.035] * len(crest), HB, sides=5, squash=(0.6, 1.4))
# the nose guard: a broad bar down over the nose
blade_geo(helm, S_IRON, (0, rim[0].y - 0.01, HZ + 0.02), V(0, -0.15, -1), V(1, 0, 0), 0.2, 0.08, t=0.04, bones=HB, bend=V(0, 0.02, 0),
          profile=(1.0, 1.0, 0.9, 0.8, 0.6))
# cheek plates: hanging down the sides of the face, over the beard's edge
for s in (1, -1):
    k = NH // 4 if s > 0 else 3 * NH // 4
    a = rim[k] + V(0, -0.06, 0)
    blade_geo(helm, S_IRON, tuple(a + V(-s * 0.01, -0.05, 0)), V(s * 0.08, -0.05, -1), V(0, -1, 0), 0.22, 0.17, t=0.04, bones=HB,
              bend=V(-s * 0.03, 0, 0), profile=(1.0, 1.0, 0.92, 0.75, 0.5))
helm.build(); KIT.append('Dwarf_Helm')

# Pauldrons: massive layered plates on the shoulders, molten red along their rims, a brass boss on each.
pad = K.Part('Dwarf_Pauldron_L')
SH_L = bh('upperarm.l')
PW = {'upperarm.l': 0.75, 'chest': 0.25}
PC = SH_L + V(0.08, 0, 0.1)
ball(pad, S_IRON, tuple(PC), (0.24, 0.24, 0.17), PW, rings=5, sides=10)
ball(pad, S_IRON, tuple(PC + V(0.08, 0, -0.1)), (0.2, 0.22, 0.12), PW, rings=4, sides=10)
for k in range(10):  # (the rim of the top plate, red-hot)
    a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
    tube(pad, S_TRIM, [tuple(PC + V(math.cos(a0) * 0.235, math.sin(a0) * 0.235, -0.02)), tuple(PC + V(math.cos(a1) * 0.235, math.sin(a1) * 0.235, -0.02))], [0.03, 0.03], PW, sides=5)
ball(pad, S_BRASS, tuple(PC + V(0.06, 0, 0.16)), (0.06, 0.06, 0.04), PW, rings=3, sides=8)
# a short spike up from each, angular and heavy
tube(pad, S_STEEL, [tuple(PC + V(0.04, 0, 0.14)), tuple(PC + V(0.1, 0, 0.3))], [0.05, 0.0], PW, sides=5)
pad.build(); pad.build(mirror=True); KIT += ['Dwarf_Pauldron_L', 'Dwarf_Pauldron_R']

# The breastplate: blackened iron over the chest and belly, molten-red edging at its neck, a brass anvil boss.
bp = K.Part('Dwarf_Breastplate')
zs = list(np.linspace(SPINE.z + 0.02, CHEST.z + 0.16, 6))
angs = list(np.linspace(-1.15, 1.15, 9))
shell(bp, S_IRON, zs, angs, lambda z, a: 0.025, lambda z, a: wmix({'spine': 1.0}, {'chest': 1.0}, ss(SPINE.z, CHEST.z, z)), thick=0.035)
zt = CHEST.z + 0.16
for a0, a1 in zip(angs[:-1], angs[1:]):
    r0, r1 = body_r(zt, a0) + 0.07, body_r(zt, a1) + 0.07
    tube(bp, S_TRIM, [(math.sin(a0) * r0, -math.cos(a0) * r0, zt), (math.sin(a1) * r1, -math.cos(a1) * r1, zt)], [0.03, 0.03], {'chest': 1.0}, sides=5)
bp.build(); KIT.append('Dwarf_Breastplate')

# The belt: a broad leather band round the waist, a big square brass buckle.
belt = K.Part('Dwarf_Belt')
BZ = HIPS.z + 0.14
shell(belt, S_LEATHER, [BZ - 0.06, BZ + 0.06], list(np.linspace(-math.pi, math.pi, 16, endpoint=False)), 0.03, {'hips': 0.6, 'spine': 0.4}, close=True, thick=0.03)
fy = -body_r(BZ, 0) - 0.07
slab(belt, S_BRASS, [V(-0.1, fy - 0.03, BZ - 0.09), V(0.1, fy - 0.03, BZ - 0.09), V(0.1, fy + 0.03, BZ - 0.09), V(-0.1, fy + 0.03, BZ - 0.09),
                     V(-0.1, fy - 0.03, BZ + 0.09), V(0.1, fy - 0.03, BZ + 0.09), V(0.1, fy + 0.03, BZ + 0.09), V(-0.1, fy + 0.03, BZ + 0.09)], {'hips': 0.6, 'spine': 0.4})
ball(belt, S_TRIM, (0, fy - 0.035, BZ), (0.045, 0.02, 0.045), {'hips': 0.6, 'spine': 0.4}, rings=3, sides=6)
belt.build()

# Tassets: plates hung from the belt over the thighs (front and sides), the mail skirt under them.
tas = K.Part('Dwarf_Tassets')
for a in (-0.5, 0.5, -1.35, 1.35):
    side = 'l' if a > 0 else 'r'
    r = body_r(BZ, a) + 0.06
    root = V(math.sin(a) * r, -math.cos(a) * r, BZ - 0.04)
    out = V(math.sin(a), -math.cos(a), 0)
    blade_geo(tas, S_IRON, tuple(root), V(0, 0, -1) + out * 0.25, out.cross(V(0, 0, 1)), 0.26, 0.2, t=0.04,
              bones={'hips': 0.5, f'upperleg.{side}': 0.5}, bend=out * 0.04, profile=(1.0, 1.0, 0.95, 0.85, 0.7))
mskirt = [V(0, 0, 0)]
tas.build(); KIT.append('Dwarf_Tassets')
skirt = K.Part('Dwarf_MailSkirt')
for k in range(12):
    a = 2 * math.pi * (k + 0.5) / 12
    side = 'l' if math.sin(a) > 0 else 'r'
    r = body_r(BZ - 0.05, a) + 0.02
    out = V(math.sin(a), -math.cos(a), 0)
    blade_geo(skirt, S_MAIL, (out.x * r, out.y * r, BZ - 0.05), V(0, 0, -1) + out * 0.2, out.cross(V(0, 0, 1)), 0.2, 0.2, t=0.03,
              bones={'hips': 0.6, f'upperleg.{side}': 0.4}, bend=out * 0.03, profile=(1.0, 1.0, 1.0, 0.95, 0.9))
skirt.build(); KIT.append('Dwarf_MailSkirt')

# The warhammer: a short iron-banded haft, a heavy square head (a flat face one side, a spike the other), a brass cap.
def hl(M, x, y, z): return tuple(M @ V(x, y, z))
ham = K.Part('Dwarf_Hammer')
RH = {'hand.r': 1.0}
M = handslot_r
tube(ham, S_WOOD, [hl(M, 0, -0.16, 0), hl(M, 0, 0.3, 0), hl(M, 0, 0.62, 0)], [0.032, 0.034, 0.036], RH, sides=6)
for y in (-0.12, 0.2, 0.5): tube(ham, S_IRON, [hl(M, 0, y - 0.025, 0), hl(M, 0, y + 0.025, 0)], [0.044, 0.044], RH, sides=6)
tube(ham, S_LEATHER, [hl(M, 0, -0.08, 0), hl(M, 0, 0.12, 0)], [0.04, 0.04], RH, sides=6)
hx, hy, hz = 0.21, 0.14, 0.14  # (the head's half-length out to each side, half-height along the haft, half-depth)
yc = 0.7
corners = [V(-hx, yc - hy, -hz), V(hx, yc - hy, -hz), V(hx, yc - hy, hz), V(-hx, yc - hy, hz),
           V(-hx, yc + hy, -hz), V(hx, yc + hy, -hz), V(hx, yc + hy, hz), V(-hx, yc + hy, hz)]
slab(ham, S_STEEL, [V(*hl(M, *c)) for c in corners], RH)
for s in (-1, 1):  # (bands of molten red round each end)
    xb = s * (hx - 0.03)
    cb = [V(xb - 0.02, yc - hy - 0.012, -hz - 0.012), V(xb + 0.02, yc - hy - 0.012, -hz - 0.012), V(xb + 0.02, yc - hy - 0.012, hz + 0.012), V(xb - 0.02, yc - hy - 0.012, hz + 0.012),
          V(xb - 0.02, yc + hy + 0.012, -hz - 0.012), V(xb + 0.02, yc + hy + 0.012, -hz - 0.012), V(xb + 0.02, yc + hy + 0.012, hz + 0.012), V(xb - 0.02, yc + hy + 0.012, hz + 0.012)]
    slab(ham, S_TRIM, [V(*hl(M, *c)) for c in cb], RH)
tube(ham, S_STEEL, [hl(M, -hx, yc, 0), hl(M, -hx - 0.16, yc, 0)], [0.07, 0.0], RH, sides=4)  # the back spike
tube(ham, S_BRASS, [hl(M, 0, yc + hy, 0), hl(M, 0, yc + hy + 0.05, 0)], [0.05, 0.0], RH, sides=6)
ham.build(); KIT.append('Dwarf_Hammer')
KIT.append('Dwarf_Shield')

# Iron toe caps on the boots.
caps = K.Part('Dwarf_Toecaps_L')
TO = bh('toes.l'); TT = bt('toes.l')
ball(caps, S_IRON, (TO.x, (TO.y + TT.y) / 2 - 0.02, 0.07), (0.1, 0.12, 0.07), {'toes.l': 1.0}, rings=4, sides=8)
caps.build(); caps.build(mirror=True)

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Dwarf') and not o.hide_render]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
print('DWARF triangles', tris, [o.name for o in meshes])
rig['ironguard_kit'] = KIT
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/dwarf.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in meshes: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/ironguard.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('DWARF exported', f'{OUT}/ironguard.glb', os.path.getsize(f'{OUT}/ironguard.glb'))
