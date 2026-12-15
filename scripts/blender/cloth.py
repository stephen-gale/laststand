# The Mage's cloth, a set of its own for each of the six classes (Linen, Woollen, Silken, Mageweave, Runecloth,
# Archmage's), as plate.py and leather.py do for the Warrior and the Hunter: a helm (a headwrap, a hood, a circlet, a
# wizard's hat, a horned cowl, a crown), shoulders, a robe, gloves, leggings and slippers per class, skinned to the
# Mage's rig and worn over her own (recoloured) body. Colours follow her recoloured cloth (scripts/make-cloth.py).
#
#   python scripts/blender/cloth.py <mage.glb> <out dir> [class ...]
#
# <mage.glb> is the Mage the game draws (mobs/mage/mage.glb on the `models` branch). Writes cloth_N.glb (objects
# Cloth_<slot>), cloth_N_preview.glb and cloth_N.png.
import bpy, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
CLASSES = [int(a) for a in args[2:]] or list(range(6))

# cloth, trim, its dark lining, the sash or accent, and the glow (Archmage's)
PAL = [
    dict(cloth=0xc8bc9c, trim=0x9a7a54, dark=0x7a6a50, accent=0x8a5a3a, metal=0x9a8a6a, glow=None),     # Linen: undyed, brown trim
    dict(cloth=0x8a8a7a, trim=0x5a7a4a, dark=0x5a5448, accent=0x6a4a34, metal=0x8a8a80, glow=None),     # Woollen: grey wool, moss
    dict(cloth=0x4a7ad0, trim=0xd8dce8, dark=0x2a3a6a, accent=0xd8dce8, metal=0xd8dce8, glow=None),     # Silken: deep blue, silver
    dict(cloth=0x8a62d0, trim=0xe0408a, dark=0x3a2a6a, accent=0xf0c860, metal=0xf0c860, glow=None),     # Mageweave: violet, magenta, gold
    dict(cloth=0xc83a3a, trim=0xe8b850, dark=0x3a1a2a, accent=0x2a1a22, metal=0xe8b850, glow=None),     # Runecloth: crimson, gold
    dict(cloth=0xf4f0e8, trim=0xf0c860, dark=0x3a4a8a, accent=0x3a4a8a, metal=0xf0c860, glow=0x7ad8ff),  # Archmage's: white and gold
]
CLOTH, CLOTH_D, TRIM, DARKC, ACCENT, METAL, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 7)
RUNE = (1, 1)


def paint_atlas(p):
    def shaded(c, lo=0.7, hi=1.1, rim=0.92):
        c = hexc(c)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.15 * np.clip((v - rim) / (1 - rim), 0, 1))
    K.paint(CLOTH, lambda u, v: hexc(p['cloth'])[None, None] * (0.72 + 0.36 * v + 0.05 * np.sin(u * 60) ** 2))  # (a soft weave)
    K.paint(CLOTH_D, shaded(p['cloth'], 0.5, 0.78))
    K.paint(TRIM, shaded(p['trim'], 0.72, 1.2, 0.8))
    K.paint(DARKC, shaded(p['dark']))
    K.paint(ACCENT, shaded(p['accent']))
    K.paint(METAL, shaded(p['metal'], 0.65, 1.3, 0.75))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(p['trim'], 0.65, 1.25, 0.75))
    # A band of runes: the cloth's dark lining with the trim's marks on it.
    d, t = hexc(p['dark']), hexc(p['trim'])
    def rune(u, v):  # (u, v: one column each; a mark every eighth of the way round: a stroke, a bar and a slash)
        x = (u * 8) % 1
        mark = ((np.abs(x - 0.5) < 0.08) & (np.abs(v - 0.5) < 0.32)) | ((np.abs(v - 0.5) < 0.06) & (np.abs(x - 0.5) < 0.28)) \
            | ((np.abs(v - (0.2 + 0.6 * x)) < 0.07) & (x > 0.2) & (x < 0.8))
        return np.where(mark, t[None, None], d[None, None] * (0.8 + 0.3 * v))
    K.paint(RUNE, rune)


HX, HY = 0.0, -0.03


def hood(p, sw, top=2.05, tip=(0, 0.18), back=0.46, ns=12, peak=0.06):
    rings = [(1.24, 0.36, 0.34, back), (1.38, 0.41, 0.4, back + 0.02), (1.56, 0.43, 0.47, back + 0.01), (1.76, 0.43, 0.48, back - 0.02),
             (1.92, 0.38, 0.43, back - 0.06), (top - 0.04, 0.24, 0.27, back - 0.12)]
    ring_stack(p, sw, HX, HY, rings, HEAD, ns=ns, cap=top + peak, cap_xy=tip,
               skip=lambda k, i: (k in (0, 1, ns - 1) or (k in (2, ns - 2) and 1 <= i <= 2)) and 1.38 <= rings[i][0] < 1.86)


def skirt(p, sw, hem, flare=0.08, ns=14, z0=0.64):
    """A robe's skirt from her waist to `hem`, flaring; each side follows its thigh a little more the lower it hangs."""
    zs = [z0, 0.5, 0.36, 0.22, hem] if hem < 0.2 else [z0, 0.5, 0.36, hem]
    verts, faces, fuv, wts = [], [], [], []
    for i, z in enumerate(zs):
        t = (z0 - z) / (z0 - hem)
        rx, rf, rb = 0.3 + flare * t, 0.31 + flare * t, 0.29 + flare * t
        for k in range(ns):
            a = 2 * math.pi * k / ns
            x = rx * math.sin(a); y = -rf * math.cos(a) if math.cos(a) > 0 else -rb * math.cos(a)
            verts.append(V(x, y, z))
            side = min(1, abs(x) / rx) * 0.55 * t
            w = {'hips': 1 - side}
            if side > 0: w['upperleg.l' if x > 0 else 'upperleg.r'] = side
            wts.append(w)
    for i in range(len(zs) - 1):
        for k in range(ns):
            k2 = (k + 1) % ns
            faces.append((i * ns + k, i * ns + k2, (i + 1) * ns + k2, (i + 1) * ns + k))
            va, vb = 1 - i / (len(zs) - 1), 1 - (i + 1) / (len(zs) - 1)
            fuv.append([swatch_uv(sw, k / ns, va), swatch_uv(sw, (k + 1) / ns, va), swatch_uv(sw, (k + 1) / ns, vb), swatch_uv(sw, k / ns, vb)])
    p.add(verts, faces, fuv, wts)
    return zs[-1], 0.3 + flare, 0.31 + flare, 0.29 + flare


def build(c, rig, mats):
    metal, matte = mats['metal'], mats['matte']
    glow = mats.get('glow')
    objs = {s: [] for s in ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet')}
    def P(slot, m=None): return Part(f'Cloth_{slot}_{len(objs[slot])}', m or matte)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))
    torso = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    in_arm = lambda lo, hi: (lambda q: lo <= abs(q.x) <= hi)
    in_leg = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    arms = ('Mage_ArmLeft', 'Mage_ArmRight'); legs = ('Mage_LegLeft', 'Mage_LegRight')
    S = SHOULDER

    # ---------- HEAD ----------
    if c == 0:  # a linen headwrap, its knot's tails behind
        p = P('head'); band(p, CLOTH, (HX, HY, 1.76), 0.4, 0.45, 0.09, HEAD)
        for sx in (1, -1): tube(p, CLOTH_D, [(0.05 * sx, 0.42, 1.76), (0.1 * sx, 0.5, 1.6), (0.12 * sx, 0.52, 1.46)], [0.05, 0.04, 0.0], HEAD, sides=4, squash=(1, 0.3))
        done('head', p)
    elif c == 1:  # a pointed woollen cowl
        p = P('head'); hood(p, CLOTH, top=2.1, tip=(0, 0.3), peak=0.12); done('head', p)
        p = P('head'); band(p, TRIM, (HX, HY + 0.02, 1.27), 0.37, 0.36, 0.05, HEAD); done('head', p)
    elif c == 2:  # a silver circlet, a blue gem on the brow
        p = P('head', metal); band(p, METAL, (HX, HY, 1.8), 0.395, 0.445, 0.04, HEAD)
        tube(p, METAL, [(0, -0.47, 1.8), (0, -0.48, 1.9)], [0.04, 0.0], HEAD, sides=4); done('head', p)
        p = P('head'); ball(p, CLOTH, (0, -0.48, 1.82), (0.04, 0.025, 0.045), HEAD, rings=3, sides=6); done('head', p)
    elif c == 3:  # a wizard's hat: a wide brim, a tall cone with its tip bent over, a magenta band and a gold star
        p = P('head')
        ring_stack(p, CLOTH, HX, HY, [(1.83, 0.82, 0.86, 0.82), (1.86, 0.5, 0.54, 0.5), (1.9, 0.42, 0.45, 0.42)], HEAD, ns=14)
        tube(p, CLOTH, [(0, HY, 1.88), (0, HY + 0.02, 2.2), (0, HY + 0.08, 2.48), (0, HY + 0.22, 2.64), (0, HY + 0.38, 2.6)], [0.42, 0.28, 0.16, 0.08, 0.0], HEAD, sides=10)
        done('head', p)
        p = P('head'); band(p, TRIM, (HX, HY, 1.94), 0.39, 0.42, 0.08, HEAD); done('head', p)
        p = P('head', metal); box(p, METAL, (0, HY - 0.43, 1.94), (0.05, 0.015, 0.05), HEAD); done('head', p)
    elif c == 4:  # a crimson cowl crowned with gold horns, a band of runes
        p = P('head'); hood(p, CLOTH, top=2.06, tip=(0, 0.12)); done('head', p)
        p = P('head'); band(p, RUNE, (HX, HY, 1.88), 0.42, 0.47, 0.08, HEAD); done('head', p)
        p = P('head', metal)
        for sx in (1, -1): tube(p, METAL, [(0.3 * sx, -0.18, 1.96), (0.42 * sx, -0.12, 2.12), (0.46 * sx, 0.0, 2.32), (0.4 * sx, 0.1, 2.44)], [0.07, 0.055, 0.03, 0.0], HEAD, sides=5)
        done('head', p)
    else:  # Archmage's: a tall white-and-gold crown-cowl, a fan of gold spires, a floating gem
        p = P('head'); hood(p, CLOTH, top=2.06, tip=(0, 0.1)); done('head', p)
        p = P('head', metal); band(p, METAL, (HX, HY, 1.9), 0.44, 0.49, 0.1, HEAD)
        for k in range(5):
            a = math.radians(-40 + 20 * k)
            spike(p, (0.42 * math.sin(a), HY - 0.47 * math.cos(a), 1.93), (math.sin(a) * 0.3, -math.cos(a) * 0.2, 1), 0.4 if k == 2 else 0.28, 0.05, HEAD, sw=METAL, sides=4)
        done('head', p)
        p = P('head', glow); ball(p, DARK, (0, HY - 0.5, 2.42), (0.07, 0.05, 0.09), HEAD, rings=3, sides=6); ball(p, DARK, (0, HY - 0.48, 1.9), 0.04, HEAD, rings=3, sides=6); done('head', p)

    # ---------- SHOULDERS ----------
    if c == 0:
        p = P('shoulders'); dome(p, CLOTH, S + V(0.0, 0, -0.07), (0.13, 0.13, 0.07), ua(), cover=0.5, axis=V(0.35, 0, 1), ns=8); done('shoulders', p, mirror=True)
    elif c == 1:  # a woollen shawl about her shoulders
        p = P('shoulders'); band(p, CLOTH_D, (0, 0.0, 1.22), 0.34, 0.3, 0.12, CHEST, ns=14); band(p, TRIM, (0, 0.0, 1.15), 0.36, 0.32, 0.03, CHEST, ns=14); done('shoulders', p)
    elif c == 2:  # silk pads with silver tassels
        p = P('shoulders'); dome(p, CLOTH, S + V(0.02, 0, -0.04), (0.18, 0.17, 0.09), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=10)
        for k in range(3): tube(p, TRIM, [S + V(0.14, -0.08 + 0.08 * k, -0.08), S + V(0.17, -0.08 + 0.08 * k, -0.2)], [0.02, 0.0], ua(), sides=4)
        done('shoulders', p, mirror=True)
    elif c == 3:  # round padded mantles rimmed in magenta and gold
        p = P('shoulders'); dome(p, CLOTH, S + V(0.03, 0, -0.03), (0.22, 0.21, 0.13), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12)
        band(p, TRIM, S + V(0.11, 0, -0.1), 0.2, 0.2, 0.04, ua(), ns=12, z_axis=V(0.45, 0, 1)); done('shoulders', p, mirror=True)
        p = P('shoulders', metal); ball(p, METAL, S + V(0.04, 0, 0.11), 0.04, ua(), rings=3, sides=6); done('shoulders', p, mirror=True)
    elif c == 4:  # tall crimson mantles swept up into gold-tipped horns
        p = P('shoulders'); dome(p, CLOTH, S + V(0.03, 0, -0.02), (0.24, 0.22, 0.13), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=10)
        band(p, RUNE, S + V(0.12, 0, -0.1), 0.22, 0.22, 0.06, ua(), ns=10, z_axis=V(0.5, 0, 1)); done('shoulders', p, mirror=True)
        p = P('shoulders', metal); tube(p, METAL, [S + V(0.08, 0, 0.08), S + V(0.16, 0, 0.26), S + V(0.12, 0.04, 0.42)], [0.06, 0.04, 0.0], ua(), sides=5); done('shoulders', p, mirror=True)
    else:  # Archmage's: great gold-rimmed mantles, a glowing orb floating over each, a gold spire
        p = P('shoulders'); dome(p, CLOTH, S + V(0.04, 0, -0.0), (0.27, 0.25, 0.15), ua(), cover=0.6, axis=V(0.5, 0, 1), ns=12); done('shoulders', p, mirror=True)
        p = P('shoulders', metal); band(p, METAL, S + V(0.14, 0, -0.1), 0.25, 0.25, 0.06, ua(), ns=12, z_axis=V(0.5, 0, 1))
        for d in ((0.3, 0.5, 1), (0.3, -0.5, 1)): spike(p, S + V(0.06, 0.6 * d[1] * 0.15, 0.12), d, 0.3, 0.04, ua(), sw=METAL, sides=4)
        done('shoulders', p, mirror=True)
        p = P('shoulders', glow); ball(p, DARK, S + V(0.06, 0, 0.3), 0.06, ua(), rings=4, sides=8); done('shoulders', p, mirror=True)

    # ---------- CHEST (the robe) ----------
    objs['chest'].append(shell('Mage_Body', torso(0.6, 1.25), 0.02, CLOTH, matte, 'Cloth_chest_s'))
    p = P('chest')
    if c == 0:  # a linen tunic to mid-thigh, a rope belt
        skirt(p, CLOTH, 0.4, 0.03)
        band(p, ACCENT, (0, 0.0, 0.66), 0.31, 0.3, 0.04, HIPS, ns=14)
    elif c == 1:  # a woollen robe to the shins, a moss sash
        skirt(p, CLOTH, 0.2, 0.06)
        band(p, TRIM, (0, 0.0, 0.66), 0.31, 0.3, 0.07, HIPS, ns=14); box(p, TRIM, (0.14, -0.3, 0.52), (0.04, 0.015, 0.12), HIPS)
    else:  # a full robe to the ankles, hemmed in trim
        z, rx, rf, rb = skirt(p, CLOTH, 0.08, 0.1)
        ring_stack(p, TRIM, 0, 0, [(z, rx + 0.005, rf + 0.005, rb + 0.005), (z + 0.06, rx - 0.006, rf - 0.006, rb - 0.006)], HIPS, ns=14)
        band(p, TRIM if c != 4 else ACCENT, (0, 0.0, 0.66), 0.31, 0.3, 0.07, HIPS, ns=14)
        if c >= 3: box(p, TRIM if c == 3 else RUNE, (0, -0.33, 0.36), (0.1, 0.015, 0.26), HIPS)  # a panel down the front
        if c >= 4: band(p, TRIM, (0, 0.0, 1.26), 0.27, 0.27, 0.1, CHEST, ns=14)  # a high collar
        if c == 5: band(p, METAL, (0, 0.0, 1.34), 0.32, 0.31, 0.08, CHEST, ns=14)
    done('chest', p)
    if c == 5:
        p = P('chest', glow); ball(p, DARK, (0, -0.25, 1.0), (0.05, 0.03, 0.06), CHEST, rings=3, sides=6); done('chest', p)
    if c >= 2:
        p = P('chest', metal); box(p, METAL, (0, -0.32, 0.66), (0.05, 0.015, 0.04), HIPS); done('chest', p)

    # ---------- HANDS ----------
    objs['hands'] += [shell(n, in_arm(0.6, 0.98), 0.012, CLOTH if c < 3 else CLOTH_D, matte, f'Cloth_hands_{n}', axis='x') for n in arms]
    if c >= 1:
        p = P('hands', metal if c in (2, 5) else None)
        sw = {1: TRIM, 2: METAL, 3: TRIM, 4: RUNE, 5: METAL}[c]
        tube(p, sw, [WRIST + V(-0.16, 0, 0), WRIST + V(-0.03, 0, 0)], [0.09, 0.1 + 0.015 * c], la(), sides=10)
        done('hands', p, mirror=True)
    if c == 5:
        p = P('hands', glow); ball(p, DARK, WRIST + V(-0.08, -0.12, 0), (0.03, 0.02, 0.03), la(), rings=3, sides=6); done('hands', p, mirror=True)

    # ---------- LEGS ----------
    objs['legs'] += [shell(n, in_leg(0.2, 0.53), 0.01, CLOTH_D if c else CLOTH, matte, f'Cloth_legs_{n}') for n in legs]

    # ---------- FEET ----------
    objs['feet'] += [shell(n, in_leg(-1, 0.2), 0.012, DARKC, matte, f'Cloth_feet_{n}') for n in legs]
    p = P('feet')
    if c == 0: band(p, ACCENT, ANKLE + V(0, -0.02, 0.0), 0.1, 0.12, 0.03, ll())
    elif c == 1: band(p, CLOTH_D, ANKLE + V(0, -0.02, 0.06), 0.115, 0.13, 0.06, ll())
    else:  # slippers with turned-up toes, curling further with the class
        curl = 0.04 + 0.03 * (c - 2)
        tube(p, DARKC, [(0.171, -0.22, 0.04), (0.171, -0.32, 0.04), (0.171, -0.38, 0.05 + curl), (0.171, -0.36, 0.08 + curl * 1.5)], [0.06, 0.04, 0.025, 0.0], {'toes.l': 1.0}, sides=6, squash=(1, 0.6))
        band(p, TRIM, ANKLE + V(0, -0.02, 0.03), 0.11, 0.13, 0.03, ll())
    done('feet', p, mirror=True)

    return join_slots(objs, 'Cloth')


def drop(c):
    return ['Spellbook', 'Spellbook_open', 'Mage_Hat']


make_sets('cloth', SRC, OUT, CLASSES, PAL, paint_atlas, build, drop)
