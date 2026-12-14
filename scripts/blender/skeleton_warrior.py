# Builds the Skeleton Warrior (models/skeleton_warrior source GLB): the bare skeleton (skeleton.blend, from
# scripts/blender/skeleton.py) in the risen soldier's war gear that Classic's armoured skeletons wear (Duskwood,
# Tirisfal, the Plaguelands; reference brief mobs/skeleton/reference-brief.md on the models branch):
#   - a dark iron helmet with a nose guard, a spike on the crown and two short ivory horns;
#   - huge rounded iron pauldrons, rimmed and spiked;
#   - a navy tunic over the ribcage, a broad leather belt with a round iron buckle, and a ragged navy tabard to the
#     knees front and back;
#   - flared iron bracers with a violet stone set in them, fur cuffs over the shins and iron boots;
#   - a broad, curved falchion in place of the Rattler's rusty sword.
# His bones, skull and burning eyes stay the bare skeleton's, so a rebuild of skeleton.py carries over.
#
#   python scripts/blender/skeleton_warrior.py <dir with skeleton.blend> <out dir>
#
# Writes <out>/skeleton_warrior.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, tube, ball, slab, blade_geo
import skelkit as S

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
rig, mat, B = S.open_skeleton(f'{SRC}/skeleton.blend', 'skeleton_warrior', hide=['Skeleton_Sword', 'Skeleton_Loincloth'])
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)
W = lambda b: {b: 1.0}

lo, hi = S.bounds('Skeleton_Skull')
hc, hr = (lo + hi) / 2, (hi - lo) / 2
eyes = S.bounds('Skeleton_Eyes')
BROW = eyes[1].z + 0.012
print('WARRIOR skull', tuple(round(x, 3) for x in lo), tuple(round(x, 3) for x in hi), 'brow', round(BROW, 3))

# ---- Swatches and palette: dark blue-grey iron (main), navy cloth (supporting), violet stones and ivory horn (accent) ----
S_STEEL, S_STEEL_L, S_NAVY, S_FUR, S_HORN, S_GEM, S_LEATHER, S_BLADE = (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7), (2, 0), (2, 1)
STEEL_D, STEEL, STEEL_L = rgb(38, 42, 54), rgb(96, 106, 124), rgb(206, 214, 226)
NAVY_D, NAVY, NAVY_L = rgb(14, 18, 40), rgb(34, 48, 104), rgb(70, 92, 160)
FUR_D, FUR, FUR_L = rgb(52, 36, 22), rgb(118, 86, 52), rgb(176, 140, 94)
HORN_D, HORN, HORN_L = rgb(120, 98, 62), rgb(214, 196, 150), rgb(250, 242, 214)
GEM_D, GEM, GEM_L = rgb(60, 12, 96), rgb(150, 60, 220), rgb(236, 190, 255)
LEA_D, LEA = rgb(34, 20, 12), rgb(96, 60, 34)

def steel(u, v):  # (dark iron, lit along one edge and worn bright at the rims)
    col = mix(STEEL_D, STEEL, ss(0.0, 0.7, v))
    col = mix(col, STEEL_L, (1 - ss(0.0, 0.1, np.abs(u - 0.3))) * 0.55 + ss(0.9, 1.0, v) * 0.4)
    return col * blotch(0.07)
paint(S_STEEL, steel)
paint(S_STEEL_L, lambda u, v: mix(STEEL, STEEL_L, ss(0.0, 0.8, v)) * blotch(0.05))
def navy(u, v):
    col = mix(NAVY_D, NAVY, ss(0.0, 0.55, v)); col = mix(col, NAVY_L, ss(0.85, 1.0, v) * 0.6)
    col = col * (0.82 + 0.18 * np.abs(np.sin(u * 8 + v * 2)))  # (folds)
    col = mix(col, NAVY_D * 0.6, (1 - ss(0.0, 0.12, v)) * 0.6)  # (a grimy, torn hem)
    return col * blotch(0.1)
paint(S_NAVY, navy)
paint(S_FUR, lambda u, v: mix(FUR_D, FUR, ss(0.0, 0.6, v)) * (0.8 + 0.2 * np.abs(np.sin(u * 30))) + (FUR_L - FUR)[None, None] * ss(0.85, 1.0, v) * 0.5)
paint(S_HORN, lambda u, v: mix(mix(HORN_D, HORN, ss(0.0, 0.5, v)), HORN_L, ss(0.75, 1.0, v)) * (0.9 + 0.1 * (np.sin(v * 30) > 0)))
paint(S_GEM, lambda u, v: mix(GEM_D, GEM, ss(0.0, 0.6, v)) + (GEM_L - GEM)[None, None] * (1 - ss(0.05, 0.2, np.hypot(u - 0.35, v - 0.7))))
paint(S_LEATHER, lambda u, v: mix(LEA_D, LEA, ss(0.0, 0.7, v)) * blotch(0.08))
paint(S_BLADE, lambda u, v: mix(mix(STEEL_D * 1.2, STEEL, ss(0.0, 0.5, v)), STEEL_L, (1 - ss(0.0, 0.2, np.minimum(u, 1 - u))) * 0.9) * blotch(0.08))  # (dark iron, honed bright at the edges)

# ---- The helmet: a dark iron dome down to the brow, a rim, a nose guard, a crown spike and two short horns ----
helm = Part('Skeleton_W_Helmet')
HB = W('head')
cy = hc.y + 0.005
S.dome(helm, S_STEEL, (0, cy, BROW), (hr.x * 1.22, hr.y * 1.24, hi.z - BROW + 0.035), HB, rings=5, sides=12, cut=0.5, flare=1.04)
rim = [(math.cos(a) * hr.x * 1.27, cy + math.sin(a) * hr.y * 1.29, BROW) for a in np.linspace(0, 2 * math.pi, 17)]
tube(helm, S_STEEL_L, rim, [0.022] * len(rim), HB, sides=5, cap_end=False)
fz = lo.y  # (the face's front)
slab(helm, S_STEEL, [V(-0.022, fz - 0.03, BROW - 0.11), V(0.022, fz - 0.03, BROW - 0.11), V(0.026, fz + 0.0, BROW + 0.02), V(-0.026, fz + 0.0, BROW + 0.02),
                     V(-0.02, fz - 0.045, BROW - 0.11), V(0.02, fz - 0.045, BROW - 0.11), V(0.024, fz - 0.02, BROW + 0.02), V(-0.024, fz - 0.02, BROW + 0.02)], HB)
S.spike(helm, S_STEEL_L, (0, cy, hi.z + 0.02), (0, cy + 0.02, hi.z + 0.13), 0.035, HB)
for sg in (1, -1):
    x0 = sg * hr.x * 1.15; z0 = BROW + 0.07
    pts = [(x0, cy, z0), (x0 + sg * 0.07, cy - 0.01, z0 + 0.02), (x0 + sg * 0.13, cy - 0.03, z0 + 0.08), (x0 + sg * 0.15, cy - 0.06, z0 + 0.16), (x0 + sg * 0.13, cy - 0.09, z0 + 0.21)]
    tube(helm, S_HORN, pts, [0.045, 0.038, 0.03, 0.018, 0.0], HB, sides=7)
    tube(helm, S_STEEL_L, [(x0 - sg * 0.01, cy, z0), (x0 + sg * 0.03, cy, z0 + 0.005)], [0.055, 0.055], HB, sides=7)

# ---- Pauldrons: big rounded iron shells over each shoulder, a rim and three spikes ----
pauld = Part('Skeleton_W_Pauldron_L')
sh = B['upperarm.l'][0]
PC = V(sh.x + 0.05, 0.0, sh.z + 0.03)
PW = {'upperarm.l': 0.7, 'chest': 0.3}
S.dome(pauld, S_STEEL, PC, (0.205, 0.19, 0.14), PW, rings=4, sides=10, cut=0.55, flare=1.12)
prim = [(PC.x + math.cos(a) * 0.222, math.sin(a) * 0.207, PC.z - 0.015) for a in np.linspace(0, 2 * math.pi, 15)]
tube(pauld, S_STEEL_L, prim, [0.02] * len(prim), PW, sides=5, cap_end=False)
for dy, h in ((-0.07, 0.11), (0.0, 0.15), (0.07, 0.11)):
    S.spike(pauld, S_STEEL_L, (PC.x + 0.02, dy * 1.2, PC.z + 0.11), (PC.x + 0.07, dy * 1.4, PC.z + 0.11 + h), 0.04, PW)

# ---- The tunic, belt and tabard ----
cloth = Part('Skeleton_W_Tunic')
ball(cloth, S_NAVY, (0, -0.02, 1.58), (0.215, 0.15, 0.20), W('chest'), rings=6, sides=12)
ball(cloth, S_NAVY, (0, 0.0, 1.32), (0.19, 0.135, 0.20), W('spine'), rings=6, sides=12)
belt = [(math.sin(a) * 0.215, -math.cos(a) * 0.155 + 0.01, 1.14) for a in np.linspace(0, 2 * math.pi, 17)]
tube(cloth, S_LEATHER, belt, [0.045] * len(belt), W('hips'), sides=6, cap_end=False, squash=(1.0, 0.5))
ball(cloth, S_STEEL_L, (0, -0.15, 1.14), (0.055, 0.03, 0.055), W('hips'), rings=4, sides=8)
for x0, y0, w, L, fwd in ((0.0, -0.15, 0.27, 0.50, 1), (0.0, 0.16, 0.30, 0.52, -1), (0.17, -0.05, 0.12, 0.36, 0), (-0.17, -0.05, 0.12, 0.36, 0)):
    D = V(0, -0.1 * fwd, -1) if fwd else V(math.copysign(0.22, x0), 0, -1)
    S.flap(cloth, S_NAVY, (x0, y0, 1.17), D, V(1, 0, 0) if fwd else V(0, 1, 0), L, w, W('hips'), t=0.03, bend=V(0, -0.03 * fwd, 0))
# A gorget of iron round the neck.
gor = [(math.sin(a) * 0.12, -math.cos(a) * 0.1 + 0.01, 1.76) for a in np.linspace(0, 2 * math.pi, 13)]
tube(cloth, S_STEEL, gor, [0.04] * len(gor), W('chest'), sides=6, cap_end=False)

# ---- Bracers with a violet stone; fur cuffs over the shins; iron boots ----
limb = Part('Skeleton_W_Limbs_L')
el, wr = B['lowerarm.l'][0], B['wrist.l'][0]
tube(limb, S_STEEL, [(el.x + 0.08, 0, el.z), (wr.x - 0.10, 0, wr.z), (wr.x + 0.005, 0, wr.z)], [0.06, 0.075, 0.09], W('lowerarm.l'), sides=8)
ball(limb, S_GEM, ((el.x + wr.x) / 2 + 0.03, 0, wr.z + 0.08), (0.035, 0.03, 0.02), W('lowerarm.l'), rings=4, sides=7)
kn, an, to = B['lowerleg.l'][0], B['foot.l'][0], B['toes.l'][0]
tube(limb, S_FUR, [(kn.x, kn.y + 0.01, kn.z - 0.10), (kn.x, kn.y + 0.015, kn.z - 0.2), (an.x, an.y, an.z + 0.12)], [0.085, 0.10, 0.075], W('lowerleg.l'), sides=9)
for k in range(8):
    a = 2 * math.pi * k / 8
    S.flap(limb, S_FUR, (kn.x + math.cos(a) * 0.08, kn.y + math.sin(a) * 0.08, kn.z - 0.10), V(math.cos(a) * 0.4, math.sin(a) * 0.4, -1), V(-math.sin(a), math.cos(a), 0), 0.13, 0.07, W('lowerleg.l'), t=0.025)
ball(limb, S_STEEL, (an.x, an.y - 0.04, 0.075), (0.085, 0.13, 0.08), W('foot.l'), rings=5, sides=9)
ball(limb, S_STEEL, (to.x, to.y - 0.06, 0.05), (0.08, 0.10, 0.05), W('toes.l'), rings=4, sides=9)

# ---- The falchion: a broad, curved blade, a crossguard and a pommel ----
weapon = Part('Skeleton_W_Falchion')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = W('hand.r')
M3 = handslot_mw.to_3x3()
tube(weapon, S_LEATHER, [hl(0, -0.09, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.024, 0.026, 0.024], WB, sides=6)
ball(weapon, S_STEEL_L, hl(0, -0.11, 0), 0.04, WB, rings=4, sides=6)
slab(weapon, S_STEEL, [V(*hl(-0.03, 0.10, -0.13)), V(*hl(0.03, 0.10, -0.13)), V(*hl(0.03, 0.10, 0.13)), V(*hl(-0.03, 0.10, 0.13)),
                       V(*hl(-0.03, 0.15, -0.13)), V(*hl(0.03, 0.15, -0.13)), V(*hl(0.03, 0.15, 0.13)), V(*hl(-0.03, 0.15, 0.13))], WB)
blade_geo(weapon, S_BLADE, hl(0, 0.14, 0.01), M3 @ V(0, 1, 0), M3 @ V(0, 0, 1), 0.82, 0.17, t=0.03, bones=WB, bend=M3 @ V(0, 0, -0.16), profile=(0.75, 0.9, 1.05, 1.0, 0.0))

for p in (helm, pauld, cloth, limb, weapon): p.build()
pauld.name = 'Skeleton_W_Pauldron_R'; pauld.build(mirror=True)
limb.name = 'Skeleton_W_Limbs_R'; limb.build(mirror=True)
for o in bpy.data.objects:  # (the mirrored parts' names: Part.build names a mirror by swapping its last two letters)
    if o.type == 'MESH' and o.name.startswith('Skeleton_W_') and o.name.endswith('_R'): o.data.name = o.name

K.finish_atlas('skeleton_warrior_texture', f'{OUT}/skeleton_warrior_texture.png')
K.export('Skeleton', OUT, 'skeleton_warrior')
