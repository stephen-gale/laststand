# Builds the Redwake, our pirates (Classic WoW's Bloodsail Buccaneers: Stranglethorn's coast and Booty Bay's harbour,
# the Lost Rigger Cove of Tanaris; reference brief: mobs/pirate/reference-brief.md on the models branch, census sheet
# mobs/human/census-other.png), on the Redmask Cutthroat's body, so any change to his body and face carries over:
#
#   buccaneer  the Redwake Buccaneer (mobs/buccaneer): opens human.blend, sets the mask and the pauldrons aside, a
#              loose white shirt, a crimson sash, crimson breeches, black sea boots, a crimson headscarf knotted
#              behind with its tails hanging, a black eye patch, and a curved cutlass with a brass guard; over the
#              shirt, the open sleeveless vest of Quaternius's Modular Men's Punk (fitted to our rig by outfitkit.py),
#              in dark tarred leather.
#   magus      the Redwake Magus (mobs/magus): opens human_caster.blend (the Firebrand's robe and staff), sets the mask
#              aside, the robe black with a crimson panel and gold trim, the crimson headscarf, and a sea-green
#              glowing orb on his staff. He keeps back and throws bolts of brine.
#
#   python scripts/blender/pirate.py <dir holding human.blend and human_caster.blend> <out dir> buccaneer|magus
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
assert FORM in ('buccaneer', 'magus')
NAME = FORM
os.makedirs(OUT, exist_ok=True)
if FORM == 'buccaneer':
    mat = K.open_parent(f'{SRC}/human.blend', NAME, hide=['Human_Mask', 'Human_MaskTie', 'Human_Pauldron_L', 'Human_Pauldron_R', 'Human_Sword'],
                        rig_name='Human_Rig', base_mat='human')
else:
    mat = K.open_parent(f'{SRC}/human_caster.blend', NAME, hide=['Human_Mask', 'Human_MaskTie'], rig_name='Human_Rig', base_mat='human_caster')
rig = K.rig
HEAD = bpy.data.objects['Human_Head']
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
neck = rig.matrix_world @ rig.data.bones['head'].head_local

# ---- The palette (the census: crimson headscarves and sashes, white shirts, black and gold) ----
RED_D, RED, RED_L = rgb(96, 10, 14), rgb(190, 26, 30), rgb(236, 80, 70)
LIN_D, LIN = rgb(170, 160, 140), rgb(248, 242, 226)
BLK_D, BLK = rgb(16, 14, 18), rgb(62, 56, 62)
GOLD_D, GOLD = rgb(130, 90, 26), rgb(240, 200, 96)
STEEL_D, STEEL, STEEL_L = rgb(70, 74, 84), rgb(170, 176, 188), rgb(244, 248, 255)
SEA_D, SEA, SEA_L = rgb(20, 120, 110), rgb(60, 220, 190), rgb(200, 255, 240)
HAIR_D, HAIR = rgb(12, 10, 10), rgb(56, 44, 40)
blot = lambda a=0.06: K.blotch(K.SH, K.SW, amt=a)
S_SCARF = (2, 6)

recolour(0, 1, HAIR_D, HAIR)                          # black hair
recolour(0, 5, RED_D, RED, 0.04)                      # a crimson sash
recolour(2, 2, rgb(40, 24, 16), rgb(100, 62, 38), 0.04)  # the pouch
recolour(2, 3, BLK_D, BLK, 0.05)                      # black boots
recolour(0, 3, GOLD_D, GOLD)                          # brass buttons and buckle
# The headscarf: crimson with white spots, darker in its folds.
def scarf(u, v):
    col = mix(RED_D, RED, ss(0.0, 0.9, v)) * blot(0.05) * (1 - 0.15 * ss(0.3, 0.5, np.abs(((u * 6 + v) % 1) - 0.5)))
    sx, sy = (u * 14) % 1 - 0.5, (v * 6 + 0.5 * (np.floor(u * 14) % 2)) % 1 - 0.5
    return mix(col, LIN * np.ones_like(col), ((sx * sx + sy * sy * 1.6) < 0.035) * 0.9)
paint(S_SCARF, scarf)
if FORM == 'buccaneer':
    recolour(1, 0, LIN_D, LIN, 0.05)                  # the shirt: loose white linen
    recolour(0, 4, LIN_D * 0.9, LIN * 0.95, 0.04)     # its hem and cuffs
    recolour(1, 7, RED_D, RED * 0.95, 0.06)           # crimson breeches
    paint((3, 1), lambda u, v: mix(LIN_D, LIN, ss(0.0, 0.9, v)) * blot(0.05) * (1 - 0.1 * ss(0.3, 0.5, np.abs(((u * 4) % 1) - 0.5))))  # sleeves
    paint((3, 3), lambda u, v: mix(STEEL_D, STEEL, ss(0, 0.7, v)) + (STEEL_L - STEEL)[None, None] * ss(0.85, 0.97, np.abs(u - 0.5) * 2))
    paint((3, 4), lambda u, v: mix(GOLD_D, GOLD, ss(0, 0.8, v)) + 0.15 * (np.abs(u - 0.5) < 0.06))
    paint((3, 5), lambda u, v: mix(BLK_D, BLK, 0.5 + 0.5 * np.sin(v * 40 + u * 6)))
    paint((3, 2), lambda u, v: mix(BLK_D, BLK, ss(0, 1, v)))                            # the patch and its strap
else:
    recolour(1, 0, BLK_D, BLK, 0.05)                  # the robe's body: black
    recolour(0, 4, GOLD_D, GOLD)                      # gold hems and cuffs
    recolour(1, 7, BLK_D, BLK, 0.04)
    paint((3, 1), lambda u, v: mix(RED_D, RED, ss(0.0, 0.9, v)) * blot(0.05))         # crimson sleeves
    def robe(u, v):
        col = mix(BLK_D, BLK, ss(0.0, 0.85, v)) * blot(0.05)
        f = np.minimum(u, 1 - u)
        col = mix(col, mix(RED_D, RED, ss(0.0, 0.8, v)), 1 - ss(0.09, 0.11, f))
        col = mix(col, GOLD[None, None] * np.ones_like(col), (np.abs(f - 0.1) < 0.012) * 1.0)
        return mix(col, mix(GOLD_D, GOLD, ss(0.0, 0.1, v)), 1 - ss(0.1, 0.13, v))
    paint((3, 6), robe)
    paint((3, 7), lambda u, v: mix(mix(RED_D, RED, ss(0.2, 1.0, v)), GOLD[None, None] * np.ones((1, 1, 3)), 1 - ss(0.1, 0.16, v)) * blot(0.04))
    paint((1, 4), lambda u, v: mix(rgb(70, 60, 50), rgb(170, 156, 134), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))  # driftwood
    paint((1, 5), lambda u, v: mix(SEA, SEA_L, ss(0.2, 1.0, v)))
S_VEST = (0, 6)  # (the Modular Men vest's swatch)
VEST_D, VEST = rgb(34, 22, 18), rgb(88, 56, 40)
paint(S_VEST, lambda u, v: mix(VEST_D, VEST, ss(0.0, 0.9, v)) * blot(0.05))
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')
if FORM == 'magus':
    for m in bpy.data.materials:
        if m.name == 'firebrand_glow':
            m.name = 'magus_glow'
            b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (0.25, 1.0, 0.8, 1); b.inputs['Emission Color'].default_value = (0.25, 1.0, 0.8, 1)
            b.inputs['Emission Strength'].default_value = 2.0

HB = {'head': 1.0}
# ---- The headscarf: a cap of cloth over the crown from the brow to the nape, a knot behind and two tails ----
sc = Part('Human_Scarf')
C = (0, 0.05, 1.48)
at = H.head_cap(sc, S_SCARF, HEAD, C, 52, 100, HB, off=0.03)
back, _ = at(math.pi, 0.85)
ball(sc, S_SCARF, tuple(back + V(0, 0.05, 0)), (0.1, 0.08, 0.08), HB, rings=4, sides=8)
for s in (1, -1):
    blade_geo(sc, S_SCARF, tuple(back + V(s * 0.03, 0.08, -0.02)), V(s * 0.3, 0.45, -1), V(1, 0, 0), 0.36, 0.13, t=0.04, bones=HB, bend=V(0, 0.06, 0))
sc.build(smooth=True)

if FORM == 'buccaneer':
    # ---- The eye patch: a black disc over his right eye, its strap round the head under the scarf ----
    e = H.eye_centre(HEAD, side=-1)
    if e is not None:
        ep = Part('Human_Patch')
        ball(ep, (3, 2), tuple(e + V(0, -0.035, 0.01)), (0.085, 0.03, 0.08), HB, rings=4, sides=8)
        tree = H.tree_of(HEAD)
        pts = []
        for a in np.linspace(-0.3, 2 * math.pi - 0.3, 13)[:-1]:
            d = V(math.sin(a), -math.cos(a), 0.35 * math.cos(a)).normalized()
            c = V(0, 0.05, e.z - 0.1)
            hit, _, _, _ = tree.ray_cast(c + d * 2, -d)
            pts.append((hit if hit is not None else c + d * 0.4) + d * 0.02)
        tube(ep, (3, 2), [tuple(p) for p in pts[3:11]], [0.014] * 8, HB, sides=4)
        ep.build()

    # ---- The cutlass, in his right hand's slot (+Y along it): a black grip, a brass cup guard and a broad blade
    # curving back to its point ----
    def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
    RH = {'hand.r': 1.0}
    cu = Part('Human_Cutlass')
    tube(cu, (3, 5), [hl(0, -0.2, 0), hl(0, 0.0, 0), hl(0, 0.16, 0)], [0.04, 0.042, 0.04], RH, sides=6)
    ball(cu, (3, 4), hl(0, -0.24, 0), 0.06, RH, rings=4, sides=6)
    ball(cu, (3, 4), hl(0, 0.17, 0), (0.15, 0.05, 0.11), RH, rings=4, sides=8)
    tube(cu, (3, 4), [hl(0.0, 0.17, -0.1), hl(0.0, 0.0, -0.13), hl(0, -0.2, -0.06)], [0.02, 0.02, 0.018], RH, sides=5)
    ax = V(*hl(0, 1, 0)) - V(*hl(0, 0, 0)); ax.normalize()
    side = V(*hl(0, 0, 1)) - V(*hl(0, 0, 0)); side.normalize()
    across = V(*hl(1, 0, 0)) - V(*hl(0, 0, 0)); across.normalize()
    blade_geo(cu, (3, 3), hl(0, 0.2, 0), ax, side, 0.95, 0.16, t=0.03, bones=RH, bend=side * 0.22, profile=(1.0, 1.05, 1.15, 0.9, 0.0))
    cu.build()

    # ---- The open vest, from the Punk of Quaternius's Modular Men, over his shirt ----
    TORSO = [bpy.data.objects[n] for n in ('Human_Body', 'Human_ArmLeft', 'Human_ArmRight', 'Human_LegLeft', 'Human_LegRight')]
    O.transfer(f'{MODMEN}/Punk.gltf', 'Punk_Body', rig, TORSO, keep=['Black'], swatches={'Black': S_VEST}, material=mat,
               name='Human_Vest', margin=0.02)

K.export('Human', OUT, NAME)
