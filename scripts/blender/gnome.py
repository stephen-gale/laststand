# Builds the Leper Gnome Scrapper (models/gnome source GLB) in Blender, headless, from KayKit's Barbarian: his rig,
# body, arms, legs and head, and every one of the Adventurers' animations, kept; his bear hat, cape, axes, shield and
# mug set aside, and his beard moved to its own hidden object (Gnome_Beard: the Sparkwright, gnome_caster.py, wears it).
# Slimmed with the shared S3 body (scripts/blender/body.py) and given the shared grounded face (head.py), then made a
# leper gnome at phone distance (reference brief: mobs/gnome/reference-brief.md on the models branch):
#   - a big bald, domed head with a few stiff, dark tufts of hair, a big bulbous nose, and huge pointed ears sticking
#     out to the sides and swept up;
#   - sickly yellow-green skin, blotched with darker sores, on the head, bare arms and hands;
#   - brass goggles over the eyes with glowing radioactive-green lenses, on a leather strap round the head;
#   - a grimy off-white tunic, a dark leather vest strap and belt, charcoal trousers and big boots and hands;
#   - an oversized steel spanner with a red grip.
#
# One material for the body (the Barbarian's colour atlas, repainted) and one glowing material for the lenses.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/gnome.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/gnome.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/gnome.blend,
# <out>/gnome_texture.png and two colour variants' atlases (gnome-variant-a/-b_texture.png).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab
from body import slim_body
from head import ground_head, components

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Gnome_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the spanner is built in its frame)

# ---- Set aside what a gnome doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
def set_aside(o):
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
for n in ['Barbarian_Hat', 'Barbarian_Cape', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Barbarian_Round_Shield', 'Mug', 'Icosphere', 'Cube']:
    if bpy.data.objects.get(n): set_aside(bpy.data.objects[n])
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Gnome_Body'), ('Barbarian_ArmLeft', 'Gnome_ArmLeft'), ('Barbarian_ArmRight', 'Gnome_ArmRight'),
             ('Barbarian_LegLeft', 'Gnome_LegLeft'), ('Barbarian_LegRight', 'Gnome_LegRight'), ('Barbarian_Head', 'Gnome_Head')]:
    bpy.data.objects[a].name = b
HEADOB = bpy.data.objects['Gnome_Head']
BODY = [bpy.data.objects[n] for n in ['Gnome_Body', 'Gnome_ArmLeft', 'Gnome_ArmRight', 'Gnome_LegLeft', 'Gnome_LegRight']]
NECK = rig.matrix_world @ rig.data.bones['head'].head_local
def H(x, y, z): return tuple(NECK + V(x, y, z))  # (a point on the head, from the neck; the face looks down -Y)

# ---- The head: the beard split off; the ears shrunk into the skull (big new ones go over them); the nose enlarged ----
def swatch_of(bm, uvl, comp):
    ids = {v.index for v in comp}
    for f in bm.faces:
        if f.verts[0].index in ids:
            u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
            return (3 - int(v * 4), int(u * 8))

beard_ob = HEADOB.copy(); beard_ob.data = HEADOB.data.copy(); beard_ob.name = 'Gnome_Beard'
bpy.context.scene.collection.objects.link(beard_ob)
def edit_head(ob, keep_beard):
    mw, mi = ob.matrix_world, ob.matrix_world.inverted()
    bm = bmesh.new(); bm.from_mesh(ob.data); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    uvl = bm.loops.layers.uv.active
    drop = []
    for comp in components(bm):
        ps = [mw @ v.co - NECK for v in comp]
        c = sum(ps, V(0, 0, 0)) / len(ps)
        sw = swatch_of(bm, uvl, comp)
        beard = sw == (0, 1) and c.z < 0.3 and (len(comp) >= 20 or c.z < 0.0)
        if beard != keep_beard: drop += comp; continue
        if keep_beard: continue
        if sw == (0, 0) and abs(c.x) > 0.36:  # an ear: drawn into the skull
            root = V(0.36 if c.x > 0 else -0.36, c.y, c.z)
            for v, p in zip(comp, ps): v.co = mi @ (NECK + root + (p - root) * 0.45)
        elif sw == (0, 0) and abs(c.x) < 0.02 and c.y < -0.3 and 0.15 < c.z < 0.45:  # the nose: a big gnome's nose
            piv = V(0, -0.42, 0.27)
            for v, p in zip(comp, ps):
                d = p - piv
                v.co = mi @ (NECK + piv + V(d.x * 1.4, d.y * 1.5, d.z * 1.3))
    bmesh.ops.delete(bm, geom=list({v for v in drop}), context='VERTS')
    bm.to_mesh(ob.data); bm.free(); ob.data.update()
edit_head(HEADOB, keep_beard=False)
edit_head(beard_ob, keep_beard=True)

# ---- The shared slim body (S3); big hands (gloved or bare) and big boots ----
slim_body(rig, BODY)
bones = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
for o in BODY:
    for s in ('l', 'r'):
        K.grow(o, {f'hand.{s}', f'wrist.{s}', f'handslot.{s}'}, bones[f'wrist.{s}'][0], 1.35)
        K.grow(o, {f'foot.{s}', f'toes.{s}'}, bones[f'foot.{s}'][0] + V(0, 0, -0.12), 1.25)

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
mat = bpy.data.materials['barbarian_texture']; mat.name = 'gnome'
px = K.setup(rig, src_img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette (reference brief): sickly yellow-green skin with darker sores (main), a grimy off-white tunic, dark
# leather and charcoal cloth (supporting), radioactive green lenses and brass (accent).
SKIN_D, SKIN, SKIN_L, SORE = rgb(98, 100, 32), rgb(166, 170, 66), rgb(214, 208, 122), rgb(112, 100, 48)
SHIRT_D, SHIRT = rgb(128, 118, 92), rgb(214, 204, 172)
LEATHER_D, LEATHER = rgb(46, 30, 20), rgb(116, 78, 48)
CLOTH_D, CLOTH = rgb(40, 42, 52), rgb(98, 102, 118)
TRIM_D, TRIM = rgb(60, 52, 70), rgb(132, 120, 150)
BOOT_D, BOOT = rgb(38, 26, 18), rgb(96, 66, 42)
HAIR_D, HAIR = rgb(30, 34, 54), rgb(84, 94, 132)
BRASS_D, BRASS, BRASS_L = rgb(110, 72, 24), rgb(196, 148, 56), rgb(246, 214, 132)
STEEL_D, STEEL, STEEL_L = rgb(62, 66, 76), rgb(146, 152, 164), rgb(226, 230, 238)
GRIP_D, GRIP = rgb(110, 22, 18), rgb(204, 54, 40)
SORES = K.spots(10, (0.035, 0.06), seed=11)

def skin_fn(u, v):
    col = mix(SKIN_D, SKIN, ss(0.0, 0.6, v)); col = mix(col, SKIN_L, ss(0.75, 1.0, v) * 0.5)
    col = mix(col, SORE[None, None] * np.ones_like(col), SORES * 0.45)
    return col * blotch(0.1)

S_SKIN, S_HAIR, S_EYE = (0, 0), (0, 1), (0, 2)
S_EAR, S_BRASS, S_STEEL, S_GRIP, S_HANDS = (3, 0), (2, 1), (2, 2), (1, 3), (2, 7)
paint(S_SKIN, skin_fn)
paint(S_HANDS, skin_fn)                                  # hands: bare
paint((1, 1), skin_fn)                                   # sleeves: bare arms
paint(S_HAIR, lambda u, v: mix(HAIR_D, HAIR, ss(0.0, 0.9, v)) * blotch(0.05))
paint((1, 0), lambda u, v: mix(SHIRT_D, SHIRT, ss(0.0, 0.7, v)) * blotch(0.12))  # the tunic: grimy off-white
recolour(0, 6, LEATHER_D, LEATHER, 0.06)                 # strap, belt and bracers: dark leather
recolour(0, 7, LEATHER_D * 0.9, LEATHER * 0.85, 0.06)    # the collar: leather
recolour(1, 2, TRIM_D, TRIM, 0.06)                       # the trims: faded purple-grey cloth
recolour(1, 7, CLOTH_D, CLOTH, 0.06)                     # trousers: charcoal
recolour(2, 3, BOOT_D, BOOT, 0.05)                       # boots
recolour(0, 3, BRASS_D, BRASS_L)                         # buckle and studs: brass
paint(S_EAR, lambda u, v: mix(mix(SKIN_D, SKIN, ss(0.0, 0.6, v)), rgb(150, 110, 70), (1 - ss(0.18, 0.36, np.abs(u - 0.5))) * ss(0.1, 0.4, v) * (1 - ss(0.7, 0.95, v)) * 0.7) * blotch(0.08))
paint(S_BRASS, lambda u, v: mix(BRASS_D, BRASS, ss(0.0, 0.6, v)) + (BRASS_L - BRASS)[None, None] * ss(0.8, 0.95, v) * (1 - ss(0.95, 1, v)))
paint(S_STEEL, lambda u, v: mix(STEEL_D, STEEL, ss(0.0, 0.7, v)) * blotch(0.06) + (STEEL_L - STEEL)[None, None] * ss(0.82, 0.94, v) * (1 - ss(0.96, 1, v)))
paint(S_GRIP, lambda u, v: mix(GRIP_D, GRIP, ss(0.0, 0.8, v)) * (0.8 + 0.2 * (np.sin(v * 40) > 0)))

# Colour variants (material only): a paler, more irradiated one and a bruised, grey-violet one.
VARIANTS = {'variant-a': (rgb(80, 120, 40), rgb(150, 206, 80), rgb(214, 238, 150), rgb(70, 120, 30)),
            'variant-b': (rgb(84, 88, 70), rgb(146, 150, 118), rgb(198, 200, 168), rgb(96, 70, 92))}
base_px = px.copy()
for vname, (d, m, l, sore) in VARIANTS.items():
    SKIN_D, SKIN, SKIN_L, SORE = d, m, l, sore
    for sw in (S_SKIN, S_HANDS, (1, 1)): paint(sw, skin_fn)
    K.save(f'gnome_{vname}', f'{OUT}/gnome-{vname}_texture.png')
    px[:] = base_px
img = K.save('gnome_texture', f'{OUT}/gnome_texture.png')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()
GLOW = K.glow('gnome_glow', (0.35, 1.0, 0.15), 1.4)

# ---- New parts on the head (built before the shared face's warp, so they follow it) ----
HB = {'head': 1.0}
# Huge pointed ears, out to the sides and swept up and back: thick, with a darker hollow.
ears = Part('Gnome_Ears_L')
blade_geo(ears, S_EAR, H(0.4, 0.02, 0.27), V(1, 0.3, 0.42), V(0, -0.35, 1), 0.62, 0.36, t=0.07, bones=HB,
          bend=V(0, 0.05, 0.08), profile=(0.75, 1.0, 0.9, 0.55, 0.0))
ears.build(smooth=True); ears.build(mirror=True, smooth=True)
# Stiff dark tufts on the bald crown and behind the ears.
hair = Part('Gnome_Hair')
for x, y, dx, dy, L in [(0.0, -0.08, 0.05, 0.1, 0.36), (0.15, 0.04, 0.5, 0.2, 0.3), (-0.15, 0.04, -0.5, 0.25, 0.3), (0.06, 0.2, 0.25, 0.7, 0.28), (-0.08, 0.18, -0.3, 0.7, 0.26)]:
    blade_geo(hair, S_HAIR, H(x, y, 0.86), V(dx, dy, 1), V(1, 0, 0) if abs(dx) < 0.3 else V(0, 1, 0), L, 0.2, t=0.07, bones=HB, bend=V(0, 0.06, -0.03))
for s in (1, -1):
    for z, L in ((0.5, 0.22), (0.38, 0.18)):
        blade_geo(hair, S_HAIR, H(s * 0.4, 0.22, z), V(s * 0.6, 0.8, 0.2), V(0, 0, 1), L, 0.14, t=0.06, bones=HB, bend=V(0, 0, 0.04))
hair.build()
# The chin and jaw, under the nose where the beard was (the head's mesh is open there), and a bristly moustache.
chin = Part('Gnome_Chin')
ball(chin, S_SKIN, H(0, -0.1, 0.2), (0.43, 0.38, 0.27), HB, rings=7, sides=14)
# A big, bulbous nose, drooping over the moustache.
ball(chin, S_SKIN, H(0, -0.56, 0.24), (0.11, 0.13, 0.12), HB, rings=6, sides=10)
ball(chin, S_SKIN, H(0, -0.5, 0.31), (0.07, 0.1, 0.09), HB, rings=5, sides=8)
for s in (1, -1):
    blade_geo(chin, S_HAIR, H(s * 0.03, -0.53, 0.13), V(s * 1, -0.2, -0.3), V(0, 0, 1), 0.26, 0.11, t=0.06, bones=HB, bend=V(0, 0.03, -0.06))
chin.build(smooth=True)
# The goggles: brass rims over the eyes, a bridge, a leather strap round the head; the lenses glow green.
gog = Part('Gnome_Goggles')
EYE_Z, EYE_X = 0.37, 0.2
for s in (1, -1):
    tube(gog, S_BRASS, [H(s * EYE_X, -0.36, EYE_Z), H(s * EYE_X, -0.46, EYE_Z), H(s * EYE_X, -0.53, EYE_Z)], [0.13, 0.135, 0.125], HB, sides=10, cap_end=False)
tube(gog, S_BRASS, [H(-0.09, -0.5, EYE_Z + 0.02), H(0, -0.52, EYE_Z + 0.04), H(0.09, -0.5, EYE_Z + 0.02)], [0.03, 0.03, 0.03], HB, sides=6)
STRAP = [H(math.sin(a) * 0.475, -math.cos(a) * 0.47, EYE_Z + 0.04) for a in np.radians(np.linspace(38, 322, 11))]
tube(gog, (0, 6), STRAP, [0.04] * len(STRAP), HB, sides=6, squash=(1, 1.6))
gog.build(smooth=False)
lens = Part('Gnome_Lenses', GLOW)
for s in (1, -1):
    ball(lens, S_BRASS, H(s * EYE_X, -0.515, EYE_Z), (0.115, 0.025, 0.115), HB, rings=4, sides=10)
lens.build(smooth=True)

# ---- The shared grounded face (head.py), last of the head's changes, on everything on the head ----
HEAD_PARTS = [HEADOB, beard_ob] + [bpy.data.objects[n] for n in ('Gnome_Ears_L', 'Gnome_Ears_R', 'Gnome_Hair', 'Gnome_Chin', 'Gnome_Goggles', 'Gnome_Lenses')]
ground_head(rig, HEAD_PARTS)
set_aside(beard_ob)

# ---- The spanner, in the frame of his right hand's weapon slot (+Y along it, as the Barbarian's axe) ----
weapon = Part('Gnome_Spanner')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(weapon, S_STEEL, [hl(0, -0.14, 0), hl(0, 0.1, 0), hl(0, 0.46, 0)], [0.03, 0.032, 0.034], WB, sides=6, squash=(1, 0.7))
tube(weapon, S_GRIP, [hl(0, -0.14, 0), hl(0, 0.0, 0), hl(0, 0.14, 0)], [0.045, 0.045, 0.045], WB, sides=6)
T = 0.04
slab(weapon, S_STEEL, [hl(-T, 0.42, -0.1), hl(T, 0.42, -0.1), hl(T, 0.42, 0.1), hl(-T, 0.42, 0.1),
                       hl(-T, 0.6, -0.17), hl(T, 0.6, -0.17), hl(T, 0.6, 0.17), hl(-T, 0.6, 0.17)], WB)
for z0, z1 in ((0.05, 0.17), (-0.17, -0.05)):  # the open jaw: two broad, square prongs round a narrow gap
    slab(weapon, S_STEEL, [hl(-T, 0.6, z0), hl(T, 0.6, z0), hl(T, 0.6, z1), hl(-T, 0.6, z1),
                           hl(-T, 0.71, z0 + 0.02), hl(T, 0.71, z0 + 0.02), hl(T, 0.71, z1 - 0.02), hl(-T, 0.71, z1 - 0.02)], WB)
weapon.build()

K.export('Gnome', OUT, 'gnome')
