# Builds the Cackling Imp (mobs/imp source GLB) in Blender, headless, from KayKit's Barbarian: his rig, body, arms
# and legs, his belt, and every one of the Adventurers' animations, kept; his head, hat, cape, axes, shield and mug set
# aside. The Classic imp (reference brief: mobs/imp/reference-brief.md on the models branch), at phone distance:
#   - a small, wiry, hunched demon: thin limbs, a narrow chest, long arms ending in big clawed hands;
#   - a big head of his own (not head.py: his isn't a human face): a round skull, a heavy brow slanting down to the
#     snub nose, small glowing yellow eyes under it, a huge grin from ear to ear full of little pointed teeth, a
#     pointed chin;
#   - two long ridged horns rising from the brow and sweeping back, banded dark and pale;
#   - broad flat ears, wider than his shoulders, swept out sideways, the tips turned up;
#   - pale grey bare skin (the classic imp's), a shaggy dark-brown fur kilt on a leather belt;
#   - his legs wreathed in fire from the knees down, a long thin tail with a barbed tip, and a flame cupped in his
#     left hand (the firebolt he throws).
#
# One material plus the glow (eyes and fire): the Barbarian's colour atlas, repainted (gnollkit's painter and part
# builders). Colour variants (material only): a fel-green imp and a red one, as extra atlases.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/imp.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/imp.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/imp.blend, <out>/imp_texture.png
# and two colour variants' atlases (imp-variant-a/-b_texture.png).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball
from body import slim_body, BODY as SLIM

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Imp_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what an imp doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Imp_Body'), ('Barbarian_ArmLeft', 'Imp_ArmLeft'), ('Barbarian_ArmRight', 'Imp_ArmRight'),
             ('Barbarian_LegLeft', 'Imp_LegLeft'), ('Barbarian_LegRight', 'Imp_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Imp_Body', 'Imp_ArmLeft', 'Imp_ArmRight', 'Imp_LegLeft', 'Imp_LegRight']]

# ---- An imp's frame: thinner than the goblin's (a narrow chest, stick limbs), long arms, big hands ----
slim_body(rig, BODY, dict(SLIM, torso=(0.52, 0.6), limbs=0.48, hands=0.95))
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
STRETCH = {'upperarm': (1, 1.18, 1), 'lowerarm': (1, 1.24, 1), 'wrist': (1, 1, 1), 'hand': (1, 1, 1), 'handslot': (1, 1, 1)}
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
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.25)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 0.9)
print('IMP head', tuple(round(x, 3) for x in bones['head'][0]), 'hips', tuple(round(x, 3) for x in bones['hips'][0]),
      'knee', tuple(round(x, 3) for x in bones['lowerleg.l'][0]), 'ankle', tuple(round(x, 3) for x in bones['foot.l'][0]))

# His arms bare: the bracers' and shoulder pads' faces (and their studs) moved onto the skin swatch.
for o in BODY[1:3]:
    uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        if r == 0 and c in (3, 6):
            for i in p.loop_indices: uv[i].uv.x += (1 - c) / 8

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'imp'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette: pale grey skin (main), dark-brown fur and leather (supporting), horns banded near-black and bone, and
# the yellow of his eyes and fire (accent, on the glow material).
PAL = dict(skin=(rgb(62, 60, 60), rgb(150, 146, 140), rgb(222, 218, 208)), fur=(rgb(36, 32, 30), rgb(96, 88, 80), rgb(168, 158, 142)),
           horn=(rgb(26, 24, 24), rgb(74, 70, 66), rgb(214, 206, 180)))  # (the classic imp: pale grey, Steve 2026-12-16; was brick red)
# Colour variants (material only), as the wiki's imps run: a fel-green imp (the Felwood and Dire Maul ones) and a
# brick-red one (the Warlock's imp of later years), each with their own fur.
VARIANTS = {'variant-a': dict(skin=(rgb(30, 62, 22), rgb(84, 150, 54), rgb(182, 226, 120)), fur=(rgb(40, 24, 14), rgb(110, 50, 28), rgb(176, 104, 64)),
                              horn=(rgb(22, 20, 16), rgb(70, 64, 48), rgb(210, 204, 150))),
            'variant-b': dict(skin=(rgb(96, 22, 16), rgb(192, 58, 36), rgb(246, 128, 84)), fur=(rgb(34, 18, 12), rgb(104, 62, 36), rgb(170, 120, 78)),
                              horn=(rgb(30, 20, 18), rgb(92, 66, 50), rgb(226, 206, 160)))}
LEATHER_D, LEATHER = rgb(30, 18, 12), rgb(92, 56, 32)
BRASS_D, BRASS = rgb(110, 70, 20), rgb(236, 196, 96)
TOOTH_D, TOOTH = rgb(180, 160, 112), rgb(252, 246, 222)
CLAW_D, CLAW = rgb(20, 14, 12), rgb(214, 196, 150)

S_HEAD, S_SKIN, S_FUR, S_EARIN, S_TOOTH, S_HORN = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_GUM, S_NOSE, S_CLAW, S_FUR2 = (1, 4), (1, 5), (1, 6), (2, 0)

def skin_fn(d, m, l):
    return lambda u, v: (mix(d, m, ss(0.0, 0.6, v)) + (l - m)[None, None] * ss(0.72, 1.0, v) * 0.55) * blotch(0.06)
def fur_fn(d, m, l):
    """Shaggy fur: dark roots (v=0) to lighter tips, broken into locks across u."""
    def f(u, v):
        lock = 0.5 + 0.5 * np.sin(u * 40 + np.sin(v * 7) * 2.0)
        col = mix(d, m, ss(0.0, 0.7, v) * (0.6 + 0.4 * lock)); col = mix(col, l, ss(0.75, 1.0, v) * lock * 0.6)
        return col * blotch(0.05)
    return f

def paint_all(T):
    SD, SM, SL = T['skin']; FD, FM, FL = T['fur']; HD, HM, HL = T['horn']
    recolour(1, 0, SD, SM * 1.02, 0.05)            # the tunic: bare skin (his chest)
    recolour(1, 1, SD, SL * 0.9, 0.05)             # sleeves: bare arms
    recolour(1, 2, SD * 0.9, SM * 0.95, 0.06)       # fur trims (his cuffs and shoulders): bare skin, wiry muscle
    paint((1, 7), fur_fn(FD, FM, FL))               # trousers: the shaggy fur kilt over his thighs
    recolour(0, 6, LEATHER_D, LEATHER, 0.05)        # strap and belt: dark leather
    recolour(0, 7, SD * 0.9, SM * 0.95, 0.06)       # the back of the strap: bare skin
    recolour(0, 3, CLAW_D * 2, CLAW * 0.9)          # the buckle: a bone disc
    recolour(2, 7, SD, SM * 1.05, 0.05)             # the hands: bare skin
    recolour(2, 3, SD * 0.8, SM * 0.85, 0.05)       # the boots: bare feet, a little darker
    # The head: u from the back of the skull (0) to the face (1), v from under the chin (0) to the crown (1). Skin,
    # darker round the back and under the jaw, a lighter brow and cheeks.
    def head_fn(u, v):
        col = mix(SD, SM, ss(0.0, 0.45, v)); col = mix(col, SL, ss(0.55, 0.9, v) * 0.3 + ss(0.75, 1.0, u) * 0.2)
        return col * (0.82 + 0.18 * ss(0.1, 0.6, u)) * blotch(0.05)
    paint(S_HEAD, head_fn)
    paint(S_SKIN, skin_fn(SD, SM, SL))
    paint(S_NOSE, lambda u, v: mix(SD * 0.7, SM, ss(0.0, 0.8, v)) * blotch(0.04))
    paint(S_EARIN, lambda u, v: mix(SD * 0.7, SM * 0.7 + rgb(240, 150, 110) * 0.3, ss(0.1, 0.8, v) * (1 - ss(0.3, 0.5, np.abs(u - 0.5)))))
    paint(S_FUR2, fur_fn(FD, FM, FL))
    # Horns: banded rings along their length (v), near-black at the root to bone at the tip, each ring's edge lit.
    def horn_fn(u, v):
        band = np.abs(((v * 9.0) % 1) - 0.5) * 2
        col = mix(HD, HM, ss(0.0, 0.6, v)); col = mix(col, HL, ss(0.55, 1.0, v))
        return col * (0.7 + 0.3 * ss(0.3, 0.9, band)) + 0.08 * ss(0.85, 1.0, band)
    paint(S_HORN, horn_fn)

paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.55, v)) + 0.06 * (np.abs(u - 0.3) < 0.06))
paint(S_GUM, lambda u, v: mix(rgb(30, 6, 8), rgb(110, 26, 30), ss(0, 0.9, v)))
paint(S_CLAW, lambda u, v: mix(CLAW_D, CLAW, ss(0.2, 1.0, v)))

base_px = px.copy()
for vname, T in VARIANTS.items():
    paint_all(T)
    K.save(f'imp_{vname}', f'{OUT}/imp-{vname}_texture.png')
    px[:] = base_px
paint_all(PAL)
img = K.save('imp_texture', f'{OUT}/imp_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()
GLOW = K.glow('imp_glow', (1.0, 0.78, 0.06), 0.7)  # (the eyes and the fire: yellow, as the classic imp's; above ~1 the game washes it white)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB, CB = {'head': 1.0}, {'chest': 1.0}
H0 = V(0, -0.03, 1.42)
k = 1.12  # (his head: a little bigger than the goblin's on a thinner body)
def P(x, f, z): return H0 + V(x, -f, z) * k  # (x out to his left, f forward, z up; in head units)

# The head: one smooth skin of soft blobs (metaballs, remeshed and smoothed).
mb = bpy.data.metaballs.new('Imp_HeadBlobs'); mb.resolution = 0.011 * k; mb.render_resolution = 0.011 * k; mb.threshold = 0.6
mo = bpy.data.objects.new('Imp_HeadBlobs', mb); bpy.context.scene.collection.objects.link(mo)
def blob(c, r, sx=1, sy=1, sz=1, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r * k / 0.58
    e.size_x, e.size_y, e.size_z = sx, sy, sz; e.stiffness = stiff; e.use_negative = neg
blob(P(0, 0.0, 0.06), 0.17, 1.0, 1.05, 0.95)        # the skull: round
blob(P(0, -0.07, 0.03), 0.13, 1.0, 1.0, 1.0)
blob(P(0, 0.09, -0.06), 0.125, 1.1, 0.8, 0.75)      # the lower face, wide for the grin
for s in (1, -1):
    blob(P(s * 0.105, 0.085, 0.0), 0.055, 1.1, 0.8, 0.7)    # cheekbones
    blob(P(s * 0.08, 0.09, -0.11), 0.05, 1.0, 0.8, 0.8)     # the jaw's corners
blob(P(0, 0.11, -0.15), 0.045, 0.9, 1.0, 0.9)        # the chin, narrowing to a point forward and down
blob(P(0, 0.135, -0.2), 0.026, 0.9, 1.0, 1.0)
for s in (1, -1):                                    # the brow: a heavy ridge slanting up and out (the scowl)
    for t in (0.0, 0.5, 1.0):
        blob(P(s * (0.03 + 0.095 * t), 0.165 - 0.04 * t * t, 0.06 + 0.055 * t), 0.042 - 0.006 * t, 1.25, 0.95, 0.75, stiff=3.0)
for f, z, r in ((0.165, 0.035, 0.034), (0.2, 0.005, 0.03), (0.215, -0.015, 0.026)):  # a short snub nose
    blob(P(0, f, z), r, 1.1, 1.0, 1.0, stiff=2.5)
for s in (1, -1): blob(P(s * 0.03, 0.205, -0.02), 0.022, 1.0, 1.0, 0.85)  # its nostrils' wings
for s in (1, -1): blob(P(s * 0.072, 0.17, 0.035), 0.03, 1.25, 1.0, 0.8, neg=True)  # the eye sockets
for t in (-1.0, -0.7, -0.35, 0.0, 0.35, 0.7, 1.0):  # the grin: a wide curved slot, the corners pulled up into the cheeks
    blob(P(t * 0.13, 0.19 - 0.05 * t * t, -0.085 + 0.06 * t * t), 0.028, 1.4, 1.3, 0.8, neg=True)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); me.name = 'Imp_Head'
bpy.data.objects.remove(mo); bpy.data.metaballs.remove(mb)
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(me); bm.free()
head = bpy.data.objects.new('Imp_Head', me); bpy.context.scene.collection.objects.link(head)
bpy.context.view_layer.objects.active = head
m = head.modifiers.new('Decimate', 'DECIMATE'); m.ratio = min(1.0, 1600 / max(1, len(me.polygons) * 2))
bpy.ops.object.modifier_apply(modifier=m.name)
me = head.data
uvl = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    c = sum((me.vertices[i].co for i in p.vertices), Vector()) / p.loop_total
    nose = (-(c.y - H0.y) / k) > 0.16 and abs(c.x - H0.x) / k < 0.05 and -0.04 < (c.z - H0.z) / k < 0.06
    for li in p.loop_indices:
        q = (me.vertices[me.loops[li].vertex_index].co - H0) / k
        if nose: uvl.data[li].uv = K.swatch_uv(S_NOSE, min(1, max(0, 0.5 + q.x * 5)), min(1, max(0, (q.z + 0.04) / 0.1)))
        else: uvl.data[li].uv = K.swatch_uv(S_HEAD, min(1, max(0, (-q.y + 0.21) / 0.4)), min(1, max(0, (q.z + 0.22) / 0.46)))
me.materials.append(mat)
for p in me.polygons: p.use_smooth = True
head.parent = rig
head.vertex_groups.new(name='head').add(list(range(len(me.vertices))), 1.0, 'REPLACE')
head.modifiers.new('Armature', 'ARMATURE').object = rig

# The face: the mouth's dark inside, a row of little pointed teeth above and fangs below, the eyes glowing.
face = Part('Imp_Face')
for t in (-0.85, -0.45, 0.0, 0.45, 0.85):
    ball(face, S_GUM, tuple(P(t * 0.115, 0.165 - 0.045 * t * t, -0.085 + 0.055 * t * t)), (0.038 * k, 0.02 * k, 0.022 * k), HB, rings=3, sides=6)
for i in range(9):
    t = -0.88 + 0.22 * i; L = 0.03 if i % 2 else 0.04
    f = 0.195 - 0.05 * t * t; z = -0.072 + 0.06 * t * t
    tube(face, S_TOOTH, [tuple(P(t * 0.125, f - 0.012, z + 0.008)), tuple(P(t * 0.125, f, z - L * 0.4)), tuple(P(t * 0.125, f + 0.003, z - L))],
         [0.014 * k, 0.012 * k, 0.0], HB, sides=5)
for t in (-0.7, -0.25, 0.25, 0.7):
    f = 0.19 - 0.05 * t * t; z = -0.104 + 0.06 * t * t; L = 0.035 if abs(t) > 0.5 else 0.025
    tube(face, S_TOOTH, [tuple(P(t * 0.125, f - 0.012, z - 0.008)), tuple(P(t * 0.125, f + 0.003, z + L))], [0.013 * k, 0.0], HB, sides=5)
face.build(smooth=True)
eyes = Part('Imp_Eyes', GLOW)
for s in (1, -1):  # small, slanted up and out under the brow
    ball(eyes, S_TOOTH, tuple(P(s * 0.072, 0.163, 0.036)), (0.03 * k, 0.016 * k, 0.017 * k), HB, rings=4, sides=8)
eyes.build(smooth=True)

# The neck: thin, from the top of the chest up into the back of the skull.
neck = Part('Imp_Neck')
tube(neck, S_SKIN, [(0, 0.03, 1.17), (0, 0.0, 1.26), (0, -0.02, 1.34)], [0.07, 0.062, 0.07], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=8)
neck.build(smooth=True)

# Ears: broad and flat, swept out sideways and a little back, the tips turned up; the inside darker.
ears = Part('Imp_Ears_L')
ER = P(0.14, -0.01, 0.03)
blade_geo(ears, S_SKIN, tuple(ER), V(1, 0.3, 0.12), V(0, -0.3, 1), 0.46 * k, 0.3 * k, t=0.05, bones=HB, bend=V(0.0, 0.03, 0.14),
          profile=(0.9, 1.0, 0.75, 0.35, 0.0))
blade_geo(ears, S_EARIN, tuple(ER + V(0.01, -0.022, 0.0)), V(1, 0.3, 0.12), V(0, -0.3, 1), 0.37 * k, 0.2 * k, t=0.03, bones=HB, bend=V(0.0, 0.02, 0.12),
          profile=(0.9, 1.0, 0.7, 0.3, 0.0))
ears.build(); ears.build(mirror=True)

# Horns: long, rising from the top of the brow, sweeping back and curling up at the tips; ringed.
horns = Part('Imp_Horns_L')
HP = [(0.065, 0.07, 0.14), (0.09, 0.045, 0.26), (0.12, -0.03, 0.36), (0.145, -0.13, 0.42), (0.16, -0.24, 0.44), (0.165, -0.33, 0.43), (0.16, -0.4, 0.48)]
tube(horns, S_HORN, [tuple(P(*p)) for p in HP], [r * k for r in (0.056, 0.05, 0.043, 0.035, 0.026, 0.016, 0.0)], HB, sides=8)
horns.build(smooth=True); horns.build(mirror=True, smooth=True)

# Claws: four long hooked ones on each big hand, three on each foot.
claws = Part('Imp_Claws_L')
hl = bones['hand.l']
for dz in (-0.05, -0.017, 0.017, 0.05):
    p0 = hl[1] + V(0.06, -0.03, dz * 1.2 - 0.01)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.07, -0.02, -0.01)), tuple(p0 + V(0.12, -0.05, -0.06)), tuple(p0 + V(0.13, -0.07, -0.1))], [0.024, 0.018, 0.01, 0.0], {'hand.l': 1.0}, sides=5)
p0 = hl[0] + V(0.06, -0.09, 0.0)  # the thumb's claw
tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.03, -0.04, 0.0)), tuple(p0 + V(0.06, -0.05, -0.02))], [0.018, 0.012, 0.0], {'hand.l': 1.0}, sides=5)
toe = bones['toes.l'][0]
for dx in (-0.045, 0.0, 0.045):
    p0 = toe + V(dx, -0.06, 0.02)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.3, -0.05, -0.005)), tuple(p0 + V(dx * 0.5, -0.09, -0.03))], [0.02, 0.014, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# The fur kilt: shaggy locks hanging from the belt round his hips to the middle of his thighs.
kilt = Part('Imp_Kilt')
hp = bones['hips'][0]
for i in range(14):
    a = 2 * math.pi * i / 14
    rd = V(math.sin(a), -math.cos(a), 0)
    side = 'l' if math.sin(a) > 0.2 else 'r' if math.sin(a) < -0.2 else None
    w = {'hips': 0.5, f'upperleg.{side}': 0.5} if side else {'hips': 1.0}
    root = hp + V(rd.x * 0.17, rd.y * 0.13, 0.02)
    blade_geo(kilt, S_FUR2, tuple(root), rd * 0.3 + V(0, 0, -1), rd.cross(V(0, 0, 1)), 0.3 + 0.05 * (i % 2), 0.13, t=0.05, bones=w,
              bend=rd * 0.06, profile=(1.0, 1.0, 0.85, 0.5, 0.0))
kilt.build()
# Tufts of fur at the shoulders and on his upper back.
tufts = Part('Imp_Tufts_L')
SP = bones['upperarm.l'][0]
for j, (d, L) in enumerate([(V(0.6, 0.1, 0.8), 0.13), (V(0.9, 0.3, 0.4), 0.12), (V(0.3, 0.6, 0.8), 0.12)]):
    blade_geo(tufts, S_FUR2, tuple(SP + V(-0.03, 0.02, 0.02)), d, V(0, 1, 0), L, 0.08, t=0.04, bones={'chest': 0.5, 'upperarm.l': 0.5},
              profile=(1.0, 1.0, 0.8, 0.45, 0.0))
tufts.build(); tufts.build(mirror=True)

# The tail: long and thin, out from the small of his back, down and curling up, a barbed tip.
tail = Part('Imp_Tail')
TP = [hp + V(0, 0.1, 0.04), hp + V(0, 0.24, -0.08), hp + V(0, 0.4, -0.2), hp + V(0, 0.56, -0.2), hp + V(0, 0.68, -0.08), hp + V(0, 0.74, 0.06)]
tube(tail, S_SKIN, [tuple(p) for p in TP], [0.04, 0.032, 0.026, 0.021, 0.017, 0.014], {'hips': 1.0}, sides=7)
tip = TP[-1]
for s in (1, -1):
    blade_geo(tail, S_NOSE, tuple(tip), V(s * 0.6, 0.35, 1), V(0, 1, -0.3), 0.12, 0.07, t=0.03, bones={'hips': 1.0}, bend=V(0, 0.02, 0),
              profile=(0.6, 1.0, 0.8, 0.45, 0.0))
blade_geo(tail, S_NOSE, tuple(tip), V(0, 0.4, 1), V(1, 0, 0), 0.16, 0.06, t=0.03, bones={'hips': 1.0}, profile=(0.6, 1.0, 0.8, 0.4, 0.0))
tail.build(smooth=False)

# ---- Fire: tongues of flame round each leg from the knee down, and a flame cupped in his left hand ----
fire = Part('Imp_Fire_L', GLOW)
kn, an = bones['lowerleg.l'][0], bones['foot.l'][0]
for ring, (t, n, L) in enumerate([(0.0, 8, 0.36), (0.35, 7, 0.32), (0.7, 6, 0.26), (1.0, 5, 0.2)]):
    c = an.lerp(kn, t) + V(0, 0, -0.02)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5 * ring) / n
        rd = V(math.cos(a), math.sin(a), 0)
        wb = {'foot.l': 1.0} if t == 0 else {'lowerleg.l': 1.0}
        blade_geo(fire, S_TOOTH, tuple(c + rd * 0.06), rd * 0.45 + V(0, 0, 1), rd.cross(V(0, 0, 1)), L * (0.85 + 0.3 * ((i * 7) % 3) / 2), 0.1,
                  t=0.04, bones=wb, bend=rd * 0.08 + V(0, 0.03, 0), profile=(0.9, 1.0, 0.75, 0.4, 0.0))
fire.build(); fire.build(mirror=True)
flame = Part('Imp_Flame', GLOW)
hc = bones['hand.l'][1] + V(0.02, -0.12, 0.08)  # (over the palm, held out front)
ball(flame, S_TOOTH, tuple(hc), 0.07, {'hand.l': 1.0}, rings=5, sides=8)
for i in range(5):
    a = 2 * math.pi * i / 5; rd = V(math.cos(a), math.sin(a), 0)
    blade_geo(flame, S_TOOTH, tuple(hc + rd * 0.04), rd * 0.3 + V(0, 0, 1), rd.cross(V(0, 0, 1)), 0.16, 0.07, t=0.03, bones={'hand.l': 1.0},
              bend=V(0, 0.02, 0), profile=(0.9, 1.0, 0.7, 0.35, 0.0))
flame.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])
K.rest_pose_apply('Imp', {'spine': 18, 'chest': 14, 'head': -28})

K.export('Imp', OUT, 'imp')
