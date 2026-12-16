# Builds the Crimson Oath, our zealot crusaders (Classic WoW's Scarlet Crusade: Tirisfal's and the Plaguelands'
# towers, Hearthglen, Tyr's Hand; reference brief: mobs/crusade/reference-brief.md on the models branch, census sheet
# mobs/human/census-scarlet.png), on the Redmask Cutthroat's body, so any change to his body and face carries over:
#
#   crusader    the Crimson Oath Crusader (mobs/crusader): opens human.blend, sets the mask aside (bare-faced, his
#               chestnut hair showing), a crimson tunic and trousers, crimson pauldrons with gold rims, and a long
#               white tabard from the collar to the knees, front and back, edged crimson, our own crest on it (a
#               crimson rising sun), and a bright longsword; and from Quaternius's Modular Men (the King's armour,
#               fitted to our rig by outfitkit.py), steel vambraces on his forearms, knee cops, greaves and sabatons.
#   inquisitor  the Crimson Oath Inquisitor (mobs/inquisitor): opens human_caster.blend (the Firebrand's robe and
#               staff), sets the mask aside, the robe crimson with a white panel down its front and the sun on it,
#               a white tabard on his chest, the mantle crimson and gold. He keeps back and throws holy fire.
#
#   python scripts/blender/crusade.py <dir holding human.blend and human_caster.blend> <out dir> crusader|inquisitor
#     [<modular_men dir> (models branch modular_men/; default: beside the mobs dir)]
#
# Writes <out>/<form>.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, swatch_uv
import humankit as H
import outfitkit as O

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT, FORM = args[0], args[1], args[2]
MODMEN = args[3] if len(args) > 3 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(SRC))), 'modular_men')
assert FORM in ('crusader', 'inquisitor')
NAME = FORM
os.makedirs(OUT, exist_ok=True)
if FORM == 'crusader':
    mat = K.open_parent(f'{SRC}/human.blend', NAME, hide=['Human_Mask', 'Human_MaskTie'], rig_name='Human_Rig', base_mat='human')
else:
    mat = K.open_parent(f'{SRC}/human_caster.blend', NAME, hide=['Human_Mask', 'Human_MaskTie'], rig_name='Human_Rig', base_mat='human_caster')
rig = K.rig
BODY = bpy.data.objects['Human_Body']

# ---- The palette (the census: crimson and white, gold trim) ----
CRIM_D, CRIM, CRIM_L = rgb(92, 12, 16), rgb(180, 28, 32), rgb(232, 78, 64)
WHITE_D, WHITE = rgb(176, 170, 160), rgb(248, 244, 234)
GOLD_D, GOLD = rgb(140, 96, 26), rgb(246, 206, 100)
STEEL_D, STEEL, STEEL_L = rgb(70, 74, 84), rgb(170, 176, 188), rgb(244, 248, 255)
LEA_D, LEA = rgb(40, 20, 14), rgb(100, 52, 34)
HAIR_D, HAIR = rgb(70, 38, 16), rgb(170, 104, 48)
blot = lambda a=0.06: K.blotch(K.SH, K.SW, amt=a)
S_TABARD = (3, 6)

recolour(0, 1, *((HAIR_D, HAIR) if FORM == 'crusader' else (rgb(30, 26, 26), rgb(96, 88, 84))))  # chestnut hair (the inquisitor's iron-grey)
recolour(1, 0, CRIM_D, CRIM_L, 0.05)                  # the tunic (the caster's robe body)
recolour(0, 4, GOLD_D, GOLD)                          # hems and cuffs: gold
recolour(0, 3, GOLD_D, GOLD)                          # buttons and buckle
recolour(0, 5, LEA_D, LEA, 0.04)                      # a brown belt
recolour(2, 2, LEA_D, LEA, 0.04)                      # the pouch
recolour(1, 7, CRIM_D * 0.8, CRIM * 0.85, 0.05)       # crimson trousers
recolour(2, 3, LEA_D, LEA * 1.2, 0.05)                # boots
paint((3, 1), lambda u, v: mix(CRIM_D, CRIM, ss(0.0, 0.9, v)) * blot(0.05) + (GOLD - CRIM)[None, None] * 0.8 * (np.abs(v - 0.85) < 0.05))

def tabard_px(u, v):
    """White, a crimson border down its sides and hem, the crimson sun high on it."""
    col = mix(WHITE_D, WHITE, ss(0.0, 0.7, v)) * blot(0.03)
    edge = ss(0.40, 0.44, np.abs(u - 0.5)) + (1 - ss(0.04, 0.07, v))
    col = mix(col, CRIM * np.ones_like(col), np.clip(edge, 0, 1))
    return mix(col, CRIM * np.ones_like(col), H.emblem_sun(u, v, 0.5, 0.72, 0.3))
paint(S_TABARD, tabard_px)

if FORM == 'crusader':
    paint((2, 4), lambda u, v: mix(CRIM_D, CRIM_L, ss(0.1, 1.0, v)) * blot(0.04))          # crimson pauldrons
    paint((3, 4), lambda u, v: mix(GOLD_D, GOLD, ss(0, 0.8, v)) + 0.15 * (np.abs(u - 0.5) < 0.06))  # gold rims, hilt
    paint((3, 3), lambda u, v: mix(STEEL_D, STEEL, ss(0, 0.7, v)) + (STEEL_L - STEEL)[None, None] * ss(0.85, 0.97, np.abs(u - 0.5) * 2))
    paint((3, 5), lambda u, v: mix(CRIM_D, CRIM, 0.5 + 0.5 * np.sin(v * 40 + u * 6)))   # a crimson-bound grip
else:
    S_ROBE, S_MANTLE = (3, 6), (3, 7)
    S_TABARD = (2, 6)
    paint(S_TABARD, tabard_px)
    def robe(u, v):
        col = mix(CRIM_D, CRIM, ss(0.0, 0.85, v)) * blot(0.05)
        f = np.minimum(u, 1 - u)
        front = 1 - ss(0.09, 0.11, f)
        col = mix(col, mix(WHITE_D, WHITE, ss(0.0, 0.8, v)), front)
        col = mix(col, GOLD[None, None] * np.ones_like(col), (np.abs(f - 0.1) < 0.012) * 1.0)
        return mix(col, mix(GOLD_D, GOLD, ss(0.0, 0.1, v)), 1 - ss(0.1, 0.13, v))
    paint(S_ROBE, robe)
    paint(S_MANTLE, lambda u, v: mix(mix(CRIM_D, CRIM, ss(0.2, 1.0, v)), GOLD[None, None] * np.ones((1, 1, 3)), 1 - ss(0.1, 0.16, v)) * blot(0.04))
    paint((1, 4), lambda u, v: mix(rgb(120, 84, 40), rgb(236, 210, 150), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))  # a pale ash staff
    paint((1, 5), lambda u, v: mix(rgb(255, 170, 60), rgb(255, 246, 200), ss(0.2, 1.0, v)))
S_PLATE, S_PLATE_D = (0, 6), (0, 7)  # (the Modular Men armour's swatches)
paint(S_PLATE, lambda u, v: mix(STEEL_D, STEEL, ss(0.0, 0.8, v)) * blot(0.03) + (STEEL_L - STEEL)[None, None] * 0.4 * ss(0.7, 1.0, v))
paint(S_PLATE_D, lambda u, v: mix(STEEL_D * 0.7, STEEL_D, ss(0.0, 0.9, v)) * blot(0.03))
if FORM == 'crusader':
    recolour(2, 3, STEEL_D * 0.8, STEEL * 0.85, 0.03)  # (his boots steel, under the sabatons)
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')
if FORM == 'inquisitor':
    for m in bpy.data.materials:
        if m.name == 'firebrand_glow':
            m.name = 'inquisitor_glow'
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (1.0, 0.72, 0.3, 1); b.inputs['Emission Color'].default_value = (1.0, 0.72, 0.3, 1)

# ---- The tabard: from the collar to the knees in front (the crusader's also behind); the caster's only to the sash,
# over his robe ----
TB = {'chest': 1.0}
rows = [(1.28, {'chest': 1.0}), (1.12, {'chest': 1.0}), (0.97, {'chest': 0.6, 'hips': 0.4}), (0.86, {'hips': 1.0})]
if FORM == 'crusader':
    rows += [(0.62, {'hips': 0.75, 'upperleg.l': 0.125, 'upperleg.r': 0.125}), (0.38, {'hips': 0.45, 'upperleg.l': 0.275, 'upperleg.r': 0.275})]
    widths = [0.15, 0.17, 0.18, 0.18, 0.19, 0.2]
else:
    widths = [0.15, 0.17, 0.18, 0.18]
tb = Part('Human_Tabard')
H.tabard(tb, S_TABARD, BODY, rows, widths, front=True, v0=0.04 if FORM == 'crusader' else 0.3)
if FORM == 'crusader':
    H.tabard(tb, S_TABARD, BODY, rows, widths, front=False, v0=0.04, v1=0.42)  # (the back: plain white, crimson edge)
tb.build()

if FORM == 'crusader':
    # ---- Plate from the King of Quaternius's Modular Men: vambraces (his breastplate and pauldrons are left: the
    # tabard and our pauldrons have those places), knee cops and greaves, sabatons ----
    LIMBS = [bpy.data.objects[n] for n in ('Human_Body', 'Human_ArmLeft', 'Human_ArmRight', 'Human_LegLeft', 'Human_LegRight')]
    SW = {'Metal': S_PLATE, 'Metal_Dark': S_PLATE_D}
    king = f'{MODMEN}/King.gltf'
    O.transfer(king, 'King_Body', rig, LIMBS, keep=['Metal', 'Metal_Dark'], swatches={'Metal': S_PLATE, 'Metal_Dark': S_PLATE}, material=mat, name='Human_Vambraces',
               cut=lambda c: abs(c.x) < 0.42)  # (only the forearms')
    O.transfer(king, 'King_Legs', rig, LIMBS, keep=['Metal', 'Metal_Dark'], swatches=SW, material=mat, name='Human_Greaves')
    O.transfer(king, 'King_Feet', rig, LIMBS, keep=['Metal'], swatches=SW, material=mat, name='Human_Sabatons', margin=0.02)

K.export('Human', OUT, NAME)
