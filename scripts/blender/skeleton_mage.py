# Builds the Skeleton Mage (models/skeleton_mage source GLB): the bare skeleton (skeleton.blend, from
# scripts/blender/skeleton.py) dressed as the Scourge's skeletal casters of Classic (Scholomance, the Plaguelands,
# Duskwood's crypts; reference brief mobs/skeleton/reference-brief.md on the models branch):
#   - a skull wreathed in violet-pink fire, the same fire burning in the sockets;
#   - huge flaring iron pauldrons, each with a fan of tall blades; an iron breastplate and gorget;
#   - a long crimson cloth hung front and back from an iron belt plate to the ankles, torn at the hem;
#   - iron bracers and greaves;
#   - a tall dark staff topped with a claw holding a glowing crystal.
# His bones, skull and hands stay the bare skeleton's, so a rebuild of skeleton.py carries over.
#
#   python scripts/blender/skeleton_mage.py <dir with skeleton.blend> <out dir>
#
# Writes <out>/skeleton_mage.glb (every clip), .blend and _texture.png. Its glow is `skeleton_mage_glow`.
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
rig, mat, B = S.open_skeleton(f'{SRC}/skeleton.blend', 'skeleton_mage', hide=['Skeleton_Sword', 'Skeleton_Loincloth'])
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)
W = lambda b: {b: 1.0}
lo, hi = S.bounds('Skeleton_Skull')
hc, hr = (lo + hi) / 2, (hi - lo) / 2

FIRE = (0.92, 0.16, 0.86)
glow = K.glow('skeleton_mage_glow', FIRE, 1.6)
bpy.data.objects['Skeleton_Eyes'].data.materials[0] = glow

# ---- Swatches and palette: dark iron (main), crimson cloth (supporting), violet-pink fire (accent) ----
S_STEEL, S_STEEL_L, S_RED, S_WOOD, S_CLAW = (1, 2), (1, 3), (1, 4), (1, 5), (1, 6)
STEEL_D, STEEL, STEEL_L = rgb(34, 38, 50), rgb(92, 102, 122), rgb(200, 210, 226)
RED_D, RED, RED_L = rgb(56, 6, 16), rgb(150, 22, 40), rgb(214, 66, 84)
WOOD_D, WOOD = rgb(30, 20, 18), rgb(84, 56, 44)
def steel(u, v):
    col = mix(STEEL_D, STEEL, ss(0.0, 0.7, v))
    col = mix(col, STEEL_L, (1 - ss(0.0, 0.1, np.abs(u - 0.3))) * 0.55 + ss(0.9, 1.0, v) * 0.45)
    return col * blotch(0.07)
paint(S_STEEL, steel)
paint(S_STEEL_L, lambda u, v: mix(STEEL, STEEL_L, ss(0.0, 0.8, v)) * blotch(0.05))
def red(u, v):
    col = mix(RED_D, RED, ss(0.0, 0.5, v)); col = mix(col, RED_L, ss(0.85, 1.0, v) * 0.5)
    col = col * (0.78 + 0.22 * np.abs(np.sin(u * 7 + v * 2)))
    col = mix(col, RED_D * 0.6, (1 - ss(0.0, 0.1, v)) * 0.7)
    return col * blotch(0.1)
paint(S_RED, red)
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 20 + v * 3)) * blotch(0.1))
paint(S_CLAW, lambda u, v: mix(STEEL_D, STEEL_L, ss(0.0, 1.0, v)))

# ---- The fire on his skull: tongues of flame from the crown, leaning back ----
fire = Part('Skeleton_M_Fire', glow)
HEIGHTS = [0.14, 0.22, 0.17, 0.27, 0.2, 0.3, 0.18, 0.24, 0.15, 0.21, 0.26]
for k in range(11):
    a = 2 * math.pi * k / 11
    base = (hc.x + math.cos(a) * hr.x * 0.62, hc.y + 0.02 + math.sin(a) * hr.y * 0.6, hi.z - 0.06)
    h = HEIGHTS[k] * (1.25 if math.sin(a) > 0.2 else 1.0)  # (taller behind: streaming back)
    blade_geo(fire, (3, 7), base, V(math.cos(a) * 0.4, math.sin(a) * 0.3 + 0.3, 1), V(-math.sin(a), math.cos(a), 0), h, 0.075, t=0.04, bones=W('head'),
              bend=V(math.cos(a * 3) * 0.08, 0.14, 0))
blade_geo(fire, (3, 7), (0, hc.y + 0.04, hi.z - 0.04), V(0, 0.4, 1), V(1, 0, 0), 0.34, 0.13, t=0.05, bones=W('head'), bend=V(0, 0.16, 0))

# ---- Pauldrons: flaring iron shells with a fan of tall blades ----
pauld = Part('Skeleton_M_Pauldron_L')
sh = B['upperarm.l'][0]
PC = V(sh.x + 0.05, 0.0, sh.z + 0.03)
PW = {'upperarm.l': 0.7, 'chest': 0.3}
S.dome(pauld, S_STEEL, PC, (0.215, 0.2, 0.14), PW, rings=4, sides=10, cut=0.58, flare=1.18)
prim = [(PC.x + math.cos(a) * 0.245, math.sin(a) * 0.23, PC.z - 0.03) for a in np.linspace(0, 2 * math.pi, 15)]
tube(pauld, S_STEEL_L, prim, [0.022] * len(prim), PW, sides=5, cap_end=False)
for dy, h, lean in ((-0.09, 0.16, -0.25), (-0.03, 0.22, -0.08), (0.03, 0.22, 0.08), (0.09, 0.16, 0.25)):
    blade_geo(pauld, S_STEEL_L, (PC.x - 0.01, dy * 1.2, PC.z + 0.09), V(0.35, lean, 1), V(0, 1, 0), h * 1.15, 0.08, t=0.03, bones=PW, bend=V(0.06, 0, 0))

# ---- Breastplate, gorget, belt plate, and the long crimson cloths ----
arm = Part('Skeleton_M_Armour')
ball(arm, S_STEEL, (0, -0.05, 1.58), (0.255, 0.19, 0.20), W('chest'), rings=6, sides=12)
ball(arm, S_RED, (0, 0.0, 1.33), (0.17, 0.125, 0.19), W('spine'), rings=6, sides=12)
gor = [(math.sin(a) * 0.13, -math.cos(a) * 0.11 + 0.01, 1.76) for a in np.linspace(0, 2 * math.pi, 13)]
tube(arm, S_STEEL_L, gor, [0.045] * len(gor), W('chest'), sides=6, cap_end=False)
for z in (1.62, 1.50):  # (raised ridges across the breastplate)
    rr = [(math.sin(a) * 0.245, -math.cos(a) * 0.185 - 0.05, z) for a in np.linspace(-1.2, 1.2, 9)]
    tube(arm, S_STEEL_L, rr, [0.018] * len(rr), W('chest'), sides=5)
belt = [(math.sin(a) * 0.205, -math.cos(a) * 0.15 + 0.01, 1.14) for a in np.linspace(0, 2 * math.pi, 17)]
tube(arm, S_STEEL, belt, [0.045] * len(belt), W('hips'), sides=6, cap_end=False, squash=(1.0, 0.5))
ball(arm, S_STEEL_L, (0, -0.155, 1.15), (0.09, 0.035, 0.07), W('hips'), rings=4, sides=8)
for x0, y0, w, L, fwd in ((0.0, -0.15, 0.26, 0.98, 1), (0.0, 0.16, 0.30, 0.98, -1), (0.16, -0.06, 0.11, 0.42, 0), (-0.16, -0.06, 0.11, 0.42, 0)):
    D = V(0, -0.06 * fwd, -1) if fwd else V(math.copysign(0.2, x0), 0, -1)
    S.flap(arm, S_RED, (x0, y0, 1.18), D, V(1, 0, 0) if fwd else V(0, 1, 0), L, w, W('hips'), t=0.03, bend=V(0, -0.02 * fwd, 0))
limb = Part('Skeleton_M_Limbs_L')
el, wr = B['lowerarm.l'][0], B['wrist.l'][0]
tube(limb, S_STEEL, [(el.x + 0.12, 0, el.z), (wr.x - 0.08, 0, wr.z), (wr.x + 0.005, 0, wr.z)], [0.045, 0.055, 0.07], W('lowerarm.l'), sides=8)
kn, an, to = B['lowerleg.l'][0], B['foot.l'][0], B['toes.l'][0]
tube(limb, S_STEEL, [(kn.x, kn.y - 0.01, kn.z + 0.05), (kn.x, kn.y + 0.01, kn.z - 0.15), (an.x, an.y, an.z + 0.08)], [0.07, 0.065, 0.06], W('lowerleg.l'), sides=8)
ball(limb, S_STEEL_L, (kn.x, kn.y - 0.06, kn.z + 0.01), (0.06, 0.04, 0.07), W('lowerleg.l'), rings=4, sides=7)
ball(limb, S_STEEL, (an.x, an.y - 0.04, 0.075), (0.08, 0.13, 0.075), W('foot.l'), rings=5, sides=9)

# ---- The staff: a tall dark shaft, an iron claw at the top holding a glowing crystal ----
staff = Part('Skeleton_M_Staff')
TILT = math.radians(float(os.environ.get('STAFF_TILT', '115')))  # (the staff tipped from the hand slot's Y, out of the fist, past its Z: upright in the idle, aimed in the cast)
def hl(x, y, z):
    c, s_ = math.cos(TILT), math.sin(TILT)
    return tuple(handslot_mw @ V(x, y * c - z * s_, y * s_ + z * c))
WB = W('hand.r')
tube(staff, S_WOOD, [hl(0, -0.62, 0), hl(0, 0.0, 0), hl(0, 0.9, 0)], [0.026, 0.03, 0.032], WB, sides=6)
ball(staff, S_STEEL_L, hl(0, -0.64, 0), 0.035, WB, rings=3, sides=6)
tube(staff, S_STEEL, [hl(0, 0.86, 0), hl(0, 0.94, 0)], [0.045, 0.05], WB, sides=7)
for k in range(4):
    a = math.pi / 2 * k + math.pi / 4
    tube(staff, S_CLAW, [hl(math.cos(a) * 0.04, 0.93, math.sin(a) * 0.04), hl(math.cos(a) * 0.09, 1.02, math.sin(a) * 0.09), hl(math.cos(a) * 0.05, 1.12, math.sin(a) * 0.05)], [0.018, 0.014, 0.0], WB, sides=5)
gem = Part('Skeleton_M_Crystal', glow)
ball(gem, (3, 7), hl(0, 1.04, 0), (0.06, 0.09, 0.06), WB, rings=4, sides=6)

for p in (fire, pauld, arm, limb, staff, gem): p.build()
pauld.build(mirror=True); limb.build(mirror=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Skeleton_M_'): o.data.name = o.name

K.finish_atlas('skeleton_mage_texture', f'{OUT}/skeleton_mage_texture.png')
K.export('Skeleton', OUT, 'skeleton_mage')
