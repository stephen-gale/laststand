# The Archer's leather, a set of its own for each of the six classes (Scout's, Hide, Tanned, Ranger's, Hardened,
# Stalker's), as plate.py does for the Knight: a helm (a headband, a cap or a hood), shoulders, chest, gloves, leggings
# and boots per class, each its own shape, skinned to the Rogue's rig and worn over her own (recoloured) body.
#
#   python scripts/blender/leather.py <rogue.glb> <out dir> [class ...]
#
# <rogue.glb> is the Archer the game draws (mobs/rogue/rogue.glb on the `models` branch). Writes leather_N.glb (objects
# Leather_<slot>), leather_N_preview.glb and leather_N.png, as plate.py does.
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
CLASSES = [int(a) for a in args[2:]] or list(range(6))

# ── The classes' palettes ─────────────────────────────────────────────────────────────────────────────────────────
# leather, its accent (dyed cloth or trim), linen, fur, buckles' metal, the scales (Stalker's), and the glow
PAL = [
    dict(leather=0x8a6a48, accent=0x6a5a40, cloth=0x9e8e6a, fur=0x9a8466, metal=0x8a8070, scale=0x6a5a48, glow=None),      # Scout's: undyed linen, light leather
    dict(leather=0x7a5434, accent=0x5a3e28, cloth=0x8a7050, fur=0xa89070, metal=0x8a8070, scale=0x6a5040, glow=None),      # Hide: rawhide and fur
    dict(leather=0x94602e, accent=0x4a3020, cloth=0x7a3a26, fur=0x7a5e44, metal=0xb09060, scale=0x6a4a30, glow=None),      # Tanned: tan leather, rust
    dict(leather=0x5c3e28, accent=0x3c6e34, cloth=0x3c6e34, fur=0x7a5e44, metal=0xb09060, scale=0x4a5a30, glow=None),      # Ranger's: dark leather, forest green
    dict(leather=0x3e2e26, accent=0x7a2a20, cloth=0x5a2a22, fur=0x8a8478, metal=0xc0c0c4, scale=0x4a3a32, glow=None),      # Hardened: dark studded, burgundy
    dict(leather=0x2e2a2a, accent=0x2e5a46, cloth=0x26302c, fur=0x9a968a, metal=0xc0c0c4, scale=0x3e5248, glow=0x6effa0),  # Stalker's: black scale, silver fur, bone
]
LEATHER, LEATHER_D, ACCENT, CLOTH, FUR, STUD, METAL, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
SCALE, BONE = (1, 1), (1, 2)


def paint_atlas(p):
    def shaded(c, lo=0.68, hi=1.12, rim=0.92):
        c = hexc(c)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.18 * np.clip((v - rim) / (1 - rim), 0, 1))
    K.paint(LEATHER, shaded(p['leather']))
    K.paint(LEATHER_D, shaded(p['leather'], 0.45, 0.75))
    K.paint(ACCENT, shaded(p['accent']))
    K.paint(CLOTH, shaded(p['cloth'], 0.72, 1.08))
    K.paint(METAL, shaded(p['metal'], 0.6, 1.25, 0.8))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(0xe6dcc0, 0.6, 1.2, 0.75))  # (claws and spikes are bone)
    K.paint(BONE, shaded(0xece4d0, 0.65, 1.15))
    f = hexc(p['fur'])
    K.paint(FUR, lambda u, v: f[None, None] * (0.6 + 0.35 * v + 0.22 * np.sin(u * 47 + np.sin(v * 9) * 2) ** 2))
    l, m = hexc(p['leather']), hexc(p['metal'])
    def stud(u, v):  # studded leather: rows of little bright domes
        x, y = (u * 10) % 1, (v * 8) % 1
        d = np.hypot(x - 0.5, y - 0.5)
        dot = np.clip(1 - d * 5, 0, 1)
        return l[None, None] * (0.7 + 0.35 * v) * (1 - dot) + m[None, None] * (0.7 + 0.6 * dot) * dot
    K.paint(STUD, stud)
    s = hexc(p['scale'])
    def scale(u, v):  # overlapping scales, lit along their lower edges
        x, y = u * 12, v * 10
        y2 = y + 0.5 * (np.floor(x) % 2)
        fx, fy = x % 1 - 0.5, y2 % 1
        edge = np.clip(1 - np.abs(np.hypot(fx, fy) - 0.55) * 6, 0, 1)
        return s[None, None] * (0.55 + 0.45 * fy + 0.35 * edge) * (0.85 + 0.25 * v)
    K.paint(SCALE, scale)


HX, HY = 0.0, -0.03  # her head's centre (x, y)


def hood(p, sw, top=2.05, tip=(0, 0.18), open_lo=1.38, open_hi=1.86, back=0.44, ns=12):
    """A hood over her hair: down to her shoulders behind and at the sides, open round her face, a soft point behind."""
    rings = [(1.24, 0.36, 0.34, back), (1.38, 0.41, 0.4, back + 0.02), (1.56, 0.43, 0.47, back + 0.01), (1.76, 0.43, 0.48, back - 0.02),
             (1.92, 0.38, 0.43, back - 0.06), (top - 0.04, 0.24, 0.27, back - 0.12)]
    lo = 1 if open_lo < 1.3 else 1
    ring_stack(p, sw, HX, HY, rings, HEAD, ns=ns, cap=top + 0.06, cap_xy=tip,
               skip=lambda k, i: (k in (0, 1, ns - 1) or (k in (2, ns - 2) and 1 <= i <= 2)) and open_lo <= rings[i][0] < open_hi)


# ── The sets ──────────────────────────────────────────────────────────────────────────────────────────────────────
def build(c, rig, mats):
    metal, matte = mats['metal'], mats['matte']
    glow = mats.get('glow')
    objs = {s: [] for s in ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet')}
    def P(slot, m=None): return Part(f'Leather_{slot}_{len(objs[slot])}', m or matte)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))
    torso = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    in_arm = lambda lo, hi: (lambda q: lo <= abs(q.x) <= hi)
    in_leg = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    arms = ('Rogue_ArmLeft', 'Rogue_ArmRight'); legs = ('Rogue_LegLeft', 'Rogue_LegRight')
    S = SHOULDER

    # ---------- HEAD ----------
    if c == 0:  # a linen headband, a feather tucked in it
        p = P('head'); band(p, CLOTH, (HX, HY, 1.74), 0.4, 0.45, 0.07, HEAD); done('head', p)
        p = P('head'); tube(p, ACCENT, [(0.38, 0.12, 1.74), (0.46, 0.26, 1.92), (0.5, 0.42, 2.06)], [0.04, 0.035, 0.0], HEAD, sides=4, squash=(0.3, 1)); done('head', p)
    elif c == 1:  # a hide cap, its brim a roll of fur
        p = P('head'); ring_stack(p, LEATHER, HX, HY, [(1.72, 0.41, 0.46, 0.4), (1.86, 0.4, 0.45, 0.39), (1.98, 0.33, 0.37, 0.32), (2.06, 0.2, 0.22, 0.2)], HEAD, cap=2.1); done('head', p)
        p = P('head'); ring_stack(p, FUR, HX, HY, [(1.66, 0.43, 0.48, 0.42), (1.71, 0.46, 0.51, 0.45), (1.78, 0.43, 0.48, 0.42)], HEAD); done('head', p)
    elif c == 2:  # a tanned leather hood
        p = P('head'); hood(p, LEATHER); done('head', p)
        p = P('head'); band(p, LEATHER_D, (HX, HY + 0.02, 1.27), 0.37, 0.36, 0.05, HEAD); done('head', p)
    elif c == 3:  # a forest-green hood and a leather mask over her nose and mouth
        p = P('head'); hood(p, ACCENT, top=2.1, tip=(0, 0.3)); done('head', p)
        p = P('head'); ring_stack(p, LEATHER, HX, HY, [(1.3, 0.37, 0.42, 0.3), (1.45, 0.4, 0.49, 0.32), (1.56, 0.42, 0.5, 0.34)], HEAD, skip=lambda k, i: 3 < k < 9); done('head', p)
    elif c == 4:  # a dark studded cowl, a burgundy mask, studded cheek guards
        p = P('head'); hood(p, STUD, top=2.04, tip=(0, 0.1)); done('head', p)
        p = P('head'); ring_stack(p, ACCENT, HX, HY, [(1.3, 0.37, 0.42, 0.3), (1.45, 0.4, 0.49, 0.32), (1.58, 0.42, 0.5, 0.34)], HEAD, skip=lambda k, i: 3 < k < 9); done('head', p)
        p = P('head'); box(p, LEATHER_D, (HX, HY - 0.47, 1.9), (0.2, 0.03, 0.04), HEAD); done('head', p)
    else:  # Stalker's: a wolf's pelt for a hood, its muzzle over her brow, its ears up, its eyes glowing
        p = P('head'); hood(p, FUR, top=2.06, tip=(0, 0.22)); done('head', p)
        p = P('head')
        tube(p, FUR, [(0, -0.3, 1.98), (0, -0.48, 1.94), (0, -0.66, 1.88), (0, -0.76, 1.84)], [0.2, 0.16, 0.1, 0.0], HEAD, sides=7, squash=(1, 0.7))
        for sx in (1, -1): tube(p, FUR, [(0.17 * sx, -0.06, 2.0), (0.22 * sx, 0.0, 2.2), (0.24 * sx, 0.04, 2.32)], [0.08, 0.05, 0.0], HEAD, sides=4, squash=(0.5, 1))
        done('head', p)
        p = P('head'); ball(p, DARK, (0, -0.77, 1.85), 0.035, HEAD, rings=3, sides=5)
        for sx in (1, -1): tube(p, BONE, [(0.07 * sx, -0.62, 1.81), (0.08 * sx, -0.64, 1.7)], [0.02, 0.0], HEAD, sides=4)
        done('head', p)
        p = P('head', glow)
        for sx in (1, -1): ball(p, DARK, (0.1 * sx, -0.52, 2.01), (0.035, 0.02, 0.022), HEAD, rings=3, sides=5)
        done('head', p)

    # ---------- SHOULDERS ----------
    if c == 0:  # padded linen caps
        p = P('shoulders'); dome(p, CLOTH, S + V(0.0, 0, -0.06), (0.14, 0.14, 0.08), ua(), cover=0.5, axis=V(0.35, 0, 1), ns=8); done('shoulders', p, mirror=True)
    elif c == 1:  # hide pads with a fringe of fur
        p = P('shoulders'); dome(p, LEATHER, S + V(0.01, 0, -0.05), (0.16, 0.16, 0.09), ua(), cover=0.5, axis=V(0.4, 0, 1), ns=8)
        band(p, FUR, S + V(0.08, 0, -0.09), 0.14, 0.15, 0.06, ua(), ns=10, z_axis=V(0.4, 0, 1)); done('shoulders', p, mirror=True)
    elif c == 2:  # two layered leather pads
        p = P('shoulders')
        for j in range(2): dome(p, LEATHER if j == 0 else LEATHER_D, S + V(0.02 + 0.06 * j, 0, -0.04 - 0.05 * j), (0.18 - 0.02 * j, 0.17, 0.09), ua(), cover=0.5, axis=V(0.45 + 0.35 * j, 0, 1), ns=8)
        done('shoulders', p, mirror=True)
    elif c == 3:  # leather pads trimmed green, buckled
        p = P('shoulders'); dome(p, LEATHER, S + V(0.02, 0, -0.03), (0.2, 0.19, 0.11), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=10)
        band(p, ACCENT, S + V(0.1, 0, -0.08), 0.18, 0.19, 0.04, ua(), ns=10, z_axis=V(0.45, 0, 1)); done('shoulders', p, mirror=True)
        p = P('shoulders', metal); box(p, METAL, S + V(0.04, -0.0, 0.08), (0.04, 0.03, 0.02), ua()); done('shoulders', p, mirror=True)
    elif c == 4:  # big studded pads, a ruff of grey fur round the neck
        p = P('shoulders'); dome(p, STUD, S + V(0.03, 0, -0.02), (0.23, 0.21, 0.13), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=10)
        dome(p, LEATHER_D, S + V(0.12, 0, -0.1), (0.2, 0.2, 0.09), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=10); done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, FUR, (0, 0.0, 1.27), 0.27, 0.24, 0.1, CHEST, ns=14); done('shoulders', p)
    else:  # Stalker's: beasts' skulls for pauldrons, bone spikes, their sockets glowing
        p = P('shoulders'); dome(p, BONE, S + V(0.03, 0, -0.0), (0.24, 0.22, 0.15), ua(), cover=0.6, axis=V(0.5, 0, 1), ns=10)
        band(p, FUR, S + V(0.1, 0, -0.09), 0.22, 0.22, 0.08, ua(), ns=10, z_axis=V(0.5, 0, 1))
        for (x, y, z, d, l) in ((0.0, 0.07, 0.16, (0.25, 0.3, 1), 0.3), (0.0, -0.07, 0.16, (0.25, -0.3, 1), 0.3), (0.13, 0, 0.11, (0.8, 0, 1), 0.24)):
            spike(p, S + V(x, y, z), d, l, 0.045, ua())
        done('shoulders', p, mirror=True)
        p = P('shoulders', glow)
        for sy in (1, -1): ball(p, DARK, S + V(0.17, -0.07 * sy - 0.08, 0.06), (0.03, 0.02, 0.025), ua(), rings=3, sides=5)
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, FUR, (0, 0.0, 1.27), 0.28, 0.25, 0.12, CHEST, ns=14); done('shoulders', p)

    # ---------- CHEST ----------
    if c == 0:  # a linen tunic, a rope belt
        objs['chest'].append(shell('Rogue_Body', torso(0.48, 1.25), 0.018, CLOTH, matte, 'Leather_chest_s'))
        p = P('chest'); band(p, ACCENT, (0, 0.0, 0.66), 0.28, 0.27, 0.04, HIPS, ns=14); done('chest', p)
    elif c == 1:  # a hide vest, its collar fur
        objs['chest'].append(shell('Rogue_Body', torso(0.55, 1.25), 0.02, LEATHER, matte, 'Leather_chest_s'))
        p = P('chest'); band(p, FUR, (0, 0.0, 1.22), 0.25, 0.23, 0.08, CHEST, ns=14); band(p, LEATHER_D, (0, 0.0, 0.66), 0.29, 0.28, 0.05, HIPS, ns=14); done('chest', p)
    elif c == 2:  # a tanned jerkin, two straps across it, a belt with pouches
        objs['chest'].append(shell('Rogue_Body', torso(0.5, 1.25), 0.022, LEATHER, matte, 'Leather_chest_s'))
        p = P('chest')
        for sx in (1, -1): box(p, LEATHER_D, (0.06 * sx, -0.27, 0.95), (0.025, 0.012, 0.25), {'chest': 0.5, 'spine': 0.5}, rot=None)
        band(p, LEATHER_D, (0, 0.0, 0.66), 0.29, 0.28, 0.06, HIPS, ns=14)
        for sx in (1, -1): box(p, ACCENT, (0.2 * sx, -0.25, 0.6), (0.05, 0.035, 0.05), HIPS)
        done('chest', p)
        p = P('chest', metal); box(p, METAL, (0, -0.3, 0.66), (0.04, 0.012, 0.035), HIPS); done('chest', p)
    elif c == 3:  # a dark jerkin under a green surcoat, a quiver strap across her
        objs['chest'].append(shell('Rogue_Body', torso(0.62, 1.25), 0.022, LEATHER, matte, 'Leather_chest_s'))
        objs['chest'].append(shell('Rogue_Body', torso(0.42, 0.66), 0.03, ACCENT, matte, 'Leather_chest_k'))
        p = P('chest')
        a = math.radians(35); from mathutils import Matrix; R = Matrix.Rotation(a, 3, 'Y')
        box(p, LEATHER_D, (0.0, -0.27, 0.95), (0.03, 0.012, 0.3), CHEST, rot=R)
        box(p, LEATHER_D, (0.0, 0.25, 0.95), (0.03, 0.012, 0.3), CHEST, rot=Matrix.Rotation(-a, 3, 'Y'))
        band(p, LEATHER_D, (0, 0.0, 0.67), 0.3, 0.29, 0.05, HIPS, ns=14)
        done('chest', p)
        p = P('chest', metal); box(p, METAL, (0, -0.31, 0.67), (0.04, 0.012, 0.03), HIPS); done('chest', p)
    elif c == 4:  # a studded brigandine, a burgundy sash, steel buckles
        objs['chest'].append(shell('Rogue_Body', torso(0.5, 1.25), 0.025, STUD, matte, 'Leather_chest_s'))
        p = P('chest'); band(p, ACCENT, (0, 0.0, 0.68), 0.31, 0.3, 0.08, HIPS, ns=14); box(p, ACCENT, (0.17, -0.27, 0.55), (0.05, 0.015, 0.13), HIPS); done('chest', p)
        p = P('chest', metal)
        for z in (0.82, 0.96, 1.1): box(p, METAL, (0, -0.28, z), (0.05, 0.015, 0.02), CHEST)
        done('chest', p)
    else:  # Stalker's: a jerkin of black scales, a silver fur mantle, a glowing rune
        objs['chest'].append(shell('Rogue_Body', torso(0.45, 1.25), 0.025, SCALE, matte, 'Leather_chest_s'))
        p = P('chest'); band(p, LEATHER_D, (0, 0.0, 0.67), 0.31, 0.3, 0.06, HIPS, ns=14)
        for k in range(5): box(p, LEATHER_D, (-0.2 + 0.1 * k, -0.27, 0.52), (0.035, 0.012, 0.1), HIPS, taper=0.4)
        done('chest', p)
        p = P('chest', glow); box(p, DARK, (0, -0.285, 0.95), (0.05, 0.01, 0.06), CHEST, taper=0.2); box(p, DARK, (0, -0.285, 0.95), (0.09, 0.008, 0.012), CHEST); done('chest', p)

    # ---------- HANDS ----------
    if c == 0:
        objs['hands'] += [shell(n, in_arm(0.62, 0.98), 0.01, CLOTH, matte, f'Leather_hands_{n}', axis='x') for n in arms]
    elif c == 1:  # leather gloves, fur cuffs
        objs['hands'] += [shell(n, in_arm(0.6, 0.98), 0.012, LEATHER, matte, f'Leather_hands_{n}', axis='x') for n in arms]
        p = P('hands'); band(p, FUR, WRIST + V(-0.08, 0, 0), 0.1, 0.11, 0.07, la(), z_axis=V(1, 0, 0)); done('hands', p, mirror=True)
    else:  # bracers, laced, trimmed, then studded and spiked, then bone-clawed
        sw = {2: LEATHER, 3: LEATHER, 4: STUD, 5: SCALE}[c]
        objs['hands'] += [shell(n, in_arm(0.52, 0.98), 0.014, sw, matte, f'Leather_hands_{n}', axis='x') for n in arms]
        p = P('hands')
        tube(p, ACCENT if c in (3, 4) else LEATHER_D, [WRIST + V(-0.18, 0, 0), WRIST + V(-0.03, 0, 0)], [0.09, 0.11 + 0.01 * (c - 2)], la(), sides=10)
        if c == 2:
            for k in range(3): box(p, LEATHER_D, WRIST + V(-0.15 + 0.05 * k, -0.1, 0), (0.008, 0.012, 0.06), la())
        if c == 4:
            for k in range(3): spike(p, WRIST + V(-0.14 + 0.05 * k, 0, 0.1), (0, 0, 1), 0.1, 0.025, la())
        if c == 5:
            for k in range(3): spike(p, WRIST + V(0.2, -0.05 + 0.05 * k, -0.03), (1, (k - 1) * 0.2, -0.4), 0.14, 0.022, hand())
        done('hands', p, mirror=True)

    # ---------- LEGS ----------
    sw = {0: CLOTH, 1: LEATHER, 2: LEATHER, 3: LEATHER_D, 4: STUD, 5: SCALE}[c]
    objs['legs'] += [shell(n, in_leg(0.22, 0.53), 0.012, sw, matte, f'Leather_legs_{n}') for n in legs]
    if c >= 2:
        p = P('legs')
        if c == 2: band(p, LEATHER_D, KNEE + V(0, -0.0, 0.02), 0.1, 0.1, 0.03, ll())
        else: dome(p, {3: LEATHER, 4: LEATHER_D, 5: BONE}[c], KNEE + V(0, -0.07, 0.0), (0.08, 0.06, 0.08), ll(), axis=V(0, -1, 0.1), cover=0.5, ns=8)
        if c >= 4: spike(p, KNEE + V(0, -0.12, 0.0), (0, -1, 0.3), 0.12, 0.03, ll())
        done('legs', p, mirror=True)

    # ---------- FEET ----------
    sw = {0: CLOTH, 1: LEATHER, 2: LEATHER, 3: LEATHER_D, 4: STUD, 5: LEATHER_D}[c]
    objs['feet'] += [shell(n, in_leg(-1, 0.24 if c >= 2 else 0.2), 0.012, sw, matte, f'Leather_feet_{n}') for n in legs]
    p = P('feet')
    if c == 0: band(p, ACCENT, ANKLE + V(0, -0.02, 0.0), 0.1, 0.12, 0.03, ll())
    elif c == 1: band(p, FUR, ANKLE + V(0, -0.02, 0.05), 0.12, 0.14, 0.07, ll())
    elif c == 2: band(p, LEATHER_D, ANKLE + V(0, -0.02, 0.1), 0.11, 0.12, 0.05, ll())
    elif c == 3: tube(p, ACCENT, [ANKLE + V(0, -0.02, 0.07), ANKLE + V(0, -0.02, 0.14)], [0.11, 0.14], ll(), sides=10)
    elif c == 4: band(p, LEATHER_D, ANKLE + V(0, -0.02, 0.06), 0.115, 0.13, 0.04, ll())
    else:
        band(p, FUR, ANKLE + V(0, -0.02, 0.1), 0.12, 0.14, 0.07, ll())
        for k in range(3): spike(p, (0.171 + 0.05 * (k - 1), -0.25, 0.03), ((k - 1) * 0.2, -1, -0.15), 0.09, 0.02, {'toes.l': 1.0})
    done('feet', p, mirror=True)
    if c == 4:
        p = P('feet', metal); box(p, METAL, ANKLE + V(0, -0.14, 0.06), (0.035, 0.012, 0.025), ll()); done('feet', p, mirror=True)

    return join_slots(objs, 'Leather')


def drop(c):  # the preview: her spare weapons gone
    return ['Knife', 'Knife_Offhand', '1H_Crossbow', 'Throwable']


make_sets('leather', SRC, OUT, CLASSES, PAL, paint_atlas, build, drop)
