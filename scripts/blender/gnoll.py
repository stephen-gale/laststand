# Builds the Gnoll (models/gnoll source GLB) in Blender, headless, from KayKit's Barbarian: his rig, body, arms and
# legs, his chest strap, big buckled belt and bracers, and every one of the Adventurers' animations, kept; his head,
# bear hat, cape, axes, shield and mug set aside. Slimmed with the shared S3 body (scripts/blender/body.py), then given
# what makes a gnoll at phone distance (reference brief: mobs/gnoll/reference-brief.md on the models branch):
#   - a hyena's head of his own (not head.py): a broad, sloping skull, a short, deep, blunt muzzle in a dark mask, a
#     black nose, small close-set yellow eyes under a heavy brow, round-tipped ears sticking out to the sides, and a
#     wide grin running far back along the jaw, packed with yellowed teeth top and bottom;
#   - a tall, stiff, near-black mohawk mane from the brow over the crown, down the neck and over a great hump of
#     spotted fur across his shoulders, so his head hangs low in front of it;
#   - a deep hunch (spine and chest bent well forward, the head tipped back up to look ahead), made the rest pose;
#   - big paws with pale pads and dark claws, striped shanks, a short tufted tail, ragged mustard rags hung from the
#     belt, and a crude iron cleaver.
#
# Two materials at most: the Barbarian's colour atlas, repainted (ochre fur with dark brown spots, a cream belly, a
# dark muzzle, black mane, mustard rags, dark leather, iron), the new parts on its unused swatches.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/gnoll.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/gnoll.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/gnoll.blend,
# <out>/gnoll_texture.png and two colour variants' atlases (gnoll-variant-a/-b_texture.png).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, loft
from body import slim_body

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Gnoll_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the cleaver is built in its frame)

# ---- Set aside what a gnoll doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Gnoll_Body'), ('Barbarian_ArmLeft', 'Gnoll_ArmLeft'), ('Barbarian_ArmRight', 'Gnoll_ArmRight'),
             ('Barbarian_LegLeft', 'Gnoll_LegLeft'), ('Barbarian_LegRight', 'Gnoll_LegRight')]:
    bpy.data.objects[a].name = b
BODY = [bpy.data.objects[n] for n in ['Gnoll_Body', 'Gnoll_ArmLeft', 'Gnoll_ArmRight', 'Gnoll_LegLeft', 'Gnoll_LegRight']]

# ---- The shared slim body (S3), then a gnoll's big paws and forearms, and broad feet ----
slim_body(rig, BODY)
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.5)
        K.grow(o, {f'lowerarm.{s}'}, (bones[f'lowerarm.{s}'][0] + bones[f'lowerarm.{s}'][1]) / 2, 1.25)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.3)

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'gnoll'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette: ochre fur with dark brown spots (main), near-black mane and a dark muzzle (supporting), mustard rags,
# yellow eyes and yellowed teeth (accent).
FUR_D, FUR, FUR_L, SPOT = rgb(110, 66, 30), rgb(196, 136, 64), rgb(236, 190, 118), rgb(74, 42, 22)
BELLY_D, BELLY = rgb(150, 112, 70), rgb(232, 206, 158)
MASK_D, MASK = rgb(34, 26, 22), rgb(88, 66, 50)
MANE_D, MANE, MANE_L = rgb(18, 16, 18), rgb(52, 48, 52), rgb(128, 122, 124)
KILT_D, KILT, KILT_L = rgb(104, 76, 26), rgb(190, 156, 62), rgb(232, 206, 120)
LEATHER_D, LEATHER = rgb(48, 26, 16), rgb(124, 66, 36)
IRON_D, IRON, IRON_L, RUST = rgb(52, 52, 58), rgb(130, 132, 140), rgb(220, 222, 228), rgb(140, 74, 34)
WOOD_D, WOOD = rgb(62, 38, 20), rgb(136, 90, 50)
PAD_D, PAD = rgb(120, 92, 62), rgb(214, 190, 150)
EYE, EYE_D, TOOTH_D, TOOTH = rgb(250, 214, 60), rgb(190, 110, 10), rgb(170, 140, 80), rgb(250, 238, 200)
SPOTS_A = K.spots(18, (0.07, 0.12), seed=5)
SPOTS_B = K.spots(26, (0.05, 0.09), seed=9)

def fur_fn(base_d, base, base_l, spot, sp):
    def f(u, v):
        col = mix(base_d, base, ss(0.0, 0.55, v)); col = mix(col, base_l, ss(0.75, 1.0, v) * 0.6)
        col = mix(col, spot[None, None] * np.ones_like(col), sp * 0.85)
        return col * blotch(0.06)
    return f

# The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
paint((1, 0), lambda u, v: mix(mix(BELLY_D, BELLY, ss(0.0, 0.7, v)), SPOT * 1.3, SPOTS_B * 0.35 * ss(0.3, 0.0, np.abs(u - 0.5) - 0.2)) * blotch(0.05))  # (the torso: a cream belly)
paint((1, 1), fur_fn(FUR_D, FUR, FUR_L, SPOT, SPOTS_B))  # sleeves: bare spotted arms
recolour(1, 2, KILT_D, KILT_L, 0.08)                     # fur trims: ragged rag hems
recolour(1, 7, KILT_D, KILT, 0.08)                       # trousers: mustard rags
recolour(0, 6, LEATHER_D, LEATHER, 0.05)                 # strap, belt and bracers: dark leather
recolour(0, 3, IRON_D, IRON_L)                           # the buckle: iron
paint((0, 7), fur_fn(FUR_D * 0.8, FUR * 0.9, FUR_L * 0.9, SPOT, SPOTS_A))  # (the chest's sides)

# New swatches for the new parts (and for the hands, shanks and feet, moved onto them).
S_HEAD, S_FUR, S_MANE, S_EAR, S_TOOTH, S_EYE = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_GUM, S_NOSE, S_CLAW, S_JAW, S_PAW, S_SHIN = (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2)
S_IRON, S_WOOD, S_RAG, S_TAIL = (2, 4), (2, 5), (2, 6), (3, 0)

# The head: u from the back of the skull (0) to the nose (1), v from the lip line (0) to the crown (1). Spotted ochre
# on the crown and cheeks, the muzzle in a dark mask that runs up between the eyes, the lip dark.
def head_fn(u, v):
    col = mix(FUR_D, FUR, ss(0.0, 0.45, v)); col = mix(col, FUR_L, ss(0.7, 1.0, v) * 0.5)
    col = mix(col, SPOT[None, None] * np.ones_like(col), SPOTS_A * 0.8 * (1 - ss(0.45, 0.6, u)))
    m = ss(0.5, 0.62, u) * (1 - ss(0.75, 1.0, v) * (1 - ss(0.62, 0.8, u)))  # (the mask: the muzzle, and up the brow)
    col = mix(col, mix(MASK_D, MASK, ss(0.1, 0.8, v)), m)
    col = mix(col, MASK_D[None, None] * np.ones_like(col), 1 - ss(0.0, 0.12, v))  # (the lip)
    return col * blotch(0.05)
paint(S_HEAD, head_fn)
paint(S_JAW, lambda u, v: mix(MASK_D, MASK * 1.1, ss(0.0, 0.8, v)) * blotch(0.05))
paint(S_FUR, fur_fn(FUR_D, FUR, FUR_L, SPOT, SPOTS_A))
# The mane: a stiff tuft, near black with a grey streak down the middle, root to tip.
paint(S_MANE, lambda u, v: mix(MANE_D, MANE, ss(0.1, 0.9, v)) * (1 - 0.35 * ss(0.5, 1, np.abs(u - 0.5) * 2))
      + (MANE_L - MANE)[None, None] * (np.abs(u - 0.5) < 0.07) * ss(0.2, 0.7, v))
paint(S_EAR, lambda u, v: mix(mix(MASK_D, FUR_D, ss(0.0, 0.5, v)), rgb(150, 96, 80), (1 - ss(0.22, 0.4, np.abs(u - 0.5))) * ss(0.1, 0.5, v) * (1 - ss(0.75, 0.95, v))))
paint(S_TOOTH, lambda u, v: mix(TOOTH_D, TOOTH, ss(0.0, 0.6, v)) + 0.08 * (np.abs(u - 0.3) < 0.06))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.3, 0.8, d)); col = mix(col, rgb(10, 6, 4), 1 - ss(0.16, 0.24, d))
    return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.6) * 2))
paint(S_EYE, eye_fn)
paint(S_GUM, lambda u, v: mix(rgb(70, 16, 26), rgb(176, 62, 74), ss(0, 0.9, v)))
paint(S_NOSE, lambda u, v: mix(rgb(10, 8, 8), rgb(60, 54, 56), ss(0.3, 1.0, v)))
paint(S_CLAW, lambda u, v: mix(rgb(30, 24, 20), rgb(210, 196, 170), ss(0.2, 0.95, v)))
paint(S_PAW, lambda u, v: mix(PAD_D, PAD, ss(0.0, 0.8, v)) * blotch(0.04))
# The shanks: pale fur barred with dark stripes.
paint(S_SHIN, lambda u, v: mix(PAD * 0.95, MASK_D * 1.3, ss(0.35, 0.5, np.abs(((v * 5) % 1) - 0.5) * 2) * 0.85) * blotch(0.04))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.75, v)) * blotch(0.06)
      + (IRON_L - IRON)[None, None] * (ss(0.82, 0.92, v) * (1 - ss(0.95, 1, v))) + 0.3 * (RUST - IRON)[None, None] * ss(0.5, 1, 1 - v))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_RAG, lambda u, v: mix(KILT_D, KILT, ss(0.0, 0.8, v)) * blotch(0.08) * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2)))
paint(S_TAIL, lambda u, v: mix(mix(MANE_D, MANE, 0.4), FUR, ss(0.55, 0.3, v)) * blotch(0.05))

# Colour variants (material only, same mesh and rig): a slate-blue clan and a moss-grey one, as the wiki's tribes.
VARIANTS = {'variant-a': (rgb(40, 58, 92), rgb(96, 136, 184), rgb(150, 188, 226), rgb(26, 34, 60)),
            'variant-b': (rgb(56, 70, 44), rgb(124, 142, 92), rgb(176, 190, 138), rgb(36, 46, 30))}
base_px = px.copy()
for vname, (d, m, l, sp) in VARIANTS.items():
    paint((1, 1), fur_fn(d, m, l, sp, SPOTS_B)); paint(S_FUR, fur_fn(d, m, l, sp, SPOTS_A)); paint((0, 7), fur_fn(d * 0.8, m * 0.9, l * 0.9, sp, SPOTS_A))
    FUR_D, FUR, FUR_L, SPOT = d, m, l, sp
    paint(S_HEAD, head_fn)
    K.save(f'gnoll_{vname}', f'{OUT}/gnoll-{vname}_texture.png')
    px[:] = base_px
FUR_D, FUR, FUR_L, SPOT = rgb(110, 66, 30), rgb(196, 136, 64), rgb(236, 190, 118), rgb(74, 42, 22)
img = K.save('gnoll_texture', f'{OUT}/gnoll_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- Hands, shanks and feet: faces moved onto new swatches by the bone they follow ----
for side in ('Left', 'Right'):
    K.move_faces(bpy.data.objects[f'Gnoll_Arm{side}'], lambda b, rc: S_PAW if b.startswith('hand') else None)
    K.move_faces(bpy.data.objects[f'Gnoll_Leg{side}'], lambda b, rc: S_PAW if b.startswith(('foot', 'toes')) else S_SHIN if b.startswith('lowerleg') else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
HB = {'head': 1.0}
CB = {'chest': 1.0}
# The head: a loft along his facing, from the back of the skull to the blunt end of the muzzle; its underside is the
# upper lip line. Rings (forward f, height z, half-width, top half-height, bottom half-height), about H0.
H0 = V(0, -0.05, 1.33)
HR = [(-0.2, 0.03, 0.08, 0.08, 0.06), (-0.15, 0.04, 0.17, 0.17, 0.1), (-0.05, 0.04, 0.23, 0.21, 0.12), (0.06, 0.03, 0.23, 0.2, 0.12),
      (0.14, 0.0, 0.19, 0.16, 0.1), (0.22, -0.03, 0.16, 0.13, 0.095), (0.3, -0.04, 0.145, 0.115, 0.09), (0.36, -0.045, 0.13, 0.105, 0.08),
      (0.4, -0.05, 0.105, 0.08, 0.07)]
TIP = 0.42
def rx_at(f):
    for a, b in zip(HR, HR[1:]):
        if a[0] <= f <= b[0]:
            t = (f - a[0]) / (b[0] - a[0]); return [x + (y - x) * t for x, y in zip(a, b)]
    return list(HR[-1]) if f > HR[-1][0] else list(HR[0])
head = Part('Gnoll_Head')
loft(head, S_HEAD, HR, H0, HB, ns=14, back=(0, 0.23, 0.03), tip=(0, -TIP, -0.05),
     uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.22) / (TIP + 0.22))), min(1, max(0, (p.z - (H0.z - 0.13)) / 0.38))))
head.build(smooth=True)

face = Part('Gnoll_Face')
# The lower jaw: hangs a little open, deep and blunt, narrower than the muzzle.
JR = []
for f in (-0.04, 0.06, 0.15, 0.23, 0.3, 0.35):
    _, z, rx, rt, rb = rx_at(f)
    top = z - rb - 0.015 - 0.06 * max(0, f) / 0.35
    JR.append((f, top - 0.05, rx * 0.86, 0.04, 0.06))
loft(face, S_JAW, JR, H0, HB, ns=10, back=(0, 0.08, JR[0][1]), tip=(0, -0.37, JR[-1][1] - 0.01),
     uv_fn=lambda p: (0.5, min(1, max(0, (p.z - (H0.z - 0.3)) / 0.18))))
# The inside of the mouth (dark gums) filling the gap between the jaws.
for f in (0.08, 0.18, 0.28):
    _, z, rx, rt, rb = rx_at(f)
    ball(face, S_GUM, tuple(H0 + V(0, -f, z - rb - 0.04)), (rx * 0.82, 0.08, 0.055), HB, rings=4, sides=10)
# The grin: rows of yellowed teeth along both jaws, far back along the sides, the front ones the biggest.
for s in (1, -1):
    for k, f in enumerate(np.linspace(0.06, 0.37, 7)):
        _, z, rx, rt, rb = rx_at(f)
        x = s * rx * (0.88 if f < 0.34 else 0.55)
        L = 0.05 + 0.04 * (f / 0.37) + (0.03 if k == 5 else 0)
        p = H0 + V(x, -f, z - rb + 0.01)
        tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -L * 0.6)), tuple(p + V(0, -0.005, -L))], [0.022, 0.017, 0.0], HB, sides=5)
        jt = H0 + V(x * 0.95, -f, z - rb - 0.015 - 0.06 * max(0, f) / 0.35 - 0.01)
        L2 = 0.045 + 0.03 * (f / 0.37) + (0.03 if k == 4 else 0)
        tube(face, S_TOOTH, [tuple(jt), tuple(jt + V(0, 0, L2 * 0.6)), tuple(jt + V(0, -0.003, L2))], [0.02, 0.015, 0.0], HB, sides=5)
# The nose: a broad black pad on the muzzle's blunt end.
ball(face, S_NOSE, tuple(H0 + V(0, -TIP + 0.02, -0.0)), (0.075, 0.05, 0.05), HB, rings=4, sides=10)
# Small, close-set yellow eyes where the muzzle meets the skull, under a heavy, dark brow.
for s in (1, -1):
    ec = H0 + V(s * 0.085, -0.175, 0.09)
    ball(face, S_EYE, tuple(ec), 0.036, HB, rings=5, sides=10, front=(s * 0.45, -1, 0.15))
    tube(face, S_JAW, [tuple(ec + V(-s * 0.05, -0.01, 0.05)), tuple(ec + V(s * 0.01, -0.03, 0.045)), tuple(ec + V(s * 0.06, 0.0, 0.03))], [0.025, 0.03, 0.02], HB, sides=6)
face.build()

# Ears: round-tipped, thick, sticking out to the sides and up a little, dark-rimmed with a paler inside.
ears = Part('Gnoll_Ears_L')
blade_geo(ears, S_EAR, tuple(H0 + V(0.15, 0.04, 0.13)), V(1, 0.4, 0.45), V(0, -1, 0.3), 0.24, 0.24, t=0.06, bones=HB,
          bend=V(0, 0.03, -0.04), profile=(0.7, 1.0, 1.0, 0.75, 0.0))
ears.build(); ears.build(mirror=True)

# The neck: thick and furred, from the top of the chest up into the back of the skull.
neck = Part('Gnoll_Neck')
tube(neck, S_FUR, [(0, 0.04, 1.13), (0, 0.02, 1.22), (0, -0.01, 1.3)], [0.17, 0.165, 0.15], [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
neck.build(smooth=True)

# The hump: a great mound of spotted fur over his shoulders and upper back (on the chest bone, so the hunch lifts it
# above his head), with lesser mounds over each shoulder.
hump = Part('Gnoll_Hump')
ball(hump, S_FUR, (0, 0.15, 1.2), (0.3, 0.23, 0.34), CB, rings=7, sides=12)
for s in (1, -1):
    ball(hump, S_FUR, (s * 0.2, 0.05, 1.12), (0.13, 0.15, 0.13), [{'chest': 0.5, f'upperarm.{"l" if s > 0 else "r"}': 0.5}] * 34, rings=5, sides=8)
hump.build(smooth=True)

# The mane: a tall, stiff, near-black mohawk from the brow, over the crown, down the neck and along the hump.
mane = Part('Gnoll_Mane')
for k, f in enumerate(np.linspace(0.16, -0.16, 7)):  # on the head: rooted on the crown, swept up and back
    _, z, rx, rt, rb = rx_at(f)
    root = H0 + V(0, -f, z + rt - 0.03)
    L = 0.2 + 0.1 * (1 - abs(k - 3.5) / 3.5)
    blade_geo(mane, S_MANE, tuple(root), V(0, 0.55 + 0.1 * k, 1), V(1, 0, 0), L, 0.14, t=0.07, bones=HB, bend=V(0, 0.08, -0.04))
NECK_PTS = [(0.1, 1.42, 0.0), (0.2, 1.49, 0.02), (0.3, 1.44, 0.04), (0.37, 1.33, 0.06), (0.4, 1.2, 0.08), (0.38, 1.06, 0.1), (0.3, 0.92, 0.12)]
for k, (y, z, _) in enumerate(NECK_PTS):  # down the neck and over the hump, along his back
    w = HB if k == 0 else {'chest': 1.0} if k < 5 else {'chest': 0.4, 'spine': 0.6}
    blade_geo(mane, S_MANE, (0, y - 0.03, z), V(0, 0.4 + 0.1 * k, 1.0 - 0.2 * k), V(1, 0, 0), 0.3 - 0.02 * k, 0.2, t=0.08, bones=w, bend=V(0, 0.06, -0.02))
mane.build()

# Big paws: three heavy claws curling from each fist, three from each foot.
claws = Part('Gnoll_Claws_L')
wl = bones['wrist.l'][0]
for dz in (-0.05, 0.0, 0.05):
    p0 = V(0.98, -0.05, 1.107 + dz)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.05, -0.04, -0.01)), tuple(p0 + V(0.07, -0.09, -0.04))], [0.022, 0.016, 0.0], {'hand.l': 1.0}, sides=5)
for dx in (-0.065, 0.0, 0.065):
    p0 = V(0.171 + dx, -0.33, 0.04)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.3, -0.06, -0.005)), tuple(p0 + V(dx * 0.5, -0.1, -0.035))], [0.026, 0.018, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# Rags: torn mustard flaps hung from the belt, front and back, uneven so the hem reads as ragged.
rags = Part('Gnoll_Rags')
for i in range(14):
    a = 2 * math.pi * (i + 0.5) / 14; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.8: continue  # (none over the hips' sides, where the legs swing out)
    L = 0.26 + 0.08 * ((i * 7) % 3) / 2
    blade_geo(rags, S_RAG, tuple(V(0, 0.0, 0.58) + V(rad.x * 0.2, rad.y * 0.17, 0)), rad * 0.25 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.17, t=0.035,
              bones={'hips': 1.0}, bend=rad * 0.06, profile=(0.9, 1.0, 1.0, 0.85, 0.2))
rags.build()

# The tail: short and bushy, out from under the rags at the small of his back, the dark tuft at its end.
tail = Part('Gnoll_Tail')
TP = [(0, 0.14, 0.6), (0, 0.26, 0.55), (0, 0.36, 0.45), (0, 0.42, 0.33), (0, 0.44, 0.24)]
tube(tail, S_TAIL, TP, [0.05, 0.065, 0.075, 0.06, 0.0], {'hips': 1.0}, sides=7)
tail.build(smooth=True)

# The cleaver, built in the frame of his right hand's weapon slot (+Y along the blade, as the Barbarian's axe): a short
# wooden haft wrapped in leather, a broad, chipped iron blade, a spike at its back.
weapon = Part('Gnoll_Cleaver')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(weapon, S_WOOD, [hl(0, -0.16, 0), hl(0, 0.1, 0), hl(0, 0.36, 0)], [0.035, 0.035, 0.032], WB, sides=6)
tube(weapon, (0, 6), [hl(0, -0.08, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.043, 0.043, 0.043], WB, sides=6)
T = 0.022
slab(weapon, S_IRON, [hl(-T, 0.26, 0.03), hl(T, 0.26, 0.03), hl(T, 0.26, -0.2), hl(-T, 0.26, -0.2),
                      hl(-T * 0.7, 0.68, 0.04), hl(T * 0.7, 0.68, 0.04), hl(T * 0.5, 0.76, -0.26), hl(-T * 0.5, 0.76, -0.26)], WB)
for y in (0.38, 0.56):  # chips in the edge: little iron teeth
    blade_geo(weapon, S_IRON, hl(0, y, -0.18), handslot_mw.to_3x3() @ V(0, 0.4, -1), handslot_mw.to_3x3() @ V(0, 1, 0), 0.08, 0.07, t=0.03, bones=WB, bend=V(0, 0, 0))
blade_geo(weapon, S_IRON, hl(0, 0.5, 0.03), handslot_mw.to_3x3() @ V(0, 0.3, 1), handslot_mw.to_3x3() @ V(0, 1, 0), 0.12, 0.07, t=0.035, bones=WB, bend=V(0, 0, 0))
weapon.build()

# ---- Hunched deep: spine and chest bent well forward, the head tipped back up to look ahead; made the rest pose ----
K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])  # (so the role variants can build in the upright frame)
K.rest_pose_apply('Gnoll', {'spine': 30, 'chest': 34, 'head': -62})

K.export('Gnoll', OUT, 'gnoll')
