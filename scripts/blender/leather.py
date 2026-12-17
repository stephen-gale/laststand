# The leather, on the Rogue's body (the Hunter, the Rogue and the Druid): eleven sets, each after one of World of
# Warcraft's best-remembered armour sets (our own names and models; docs/mechanics.md, Gear looks), as plate.py does:
#
#    0 Scout's        (1-5)   plain linen and leather
#    1 Redmask        (6-10)  after Defias Leather: dark grey-green leathers, a red bandana over the face
#    2 Serpentcoil    (11-15) after Embrace of the Viper: violet leather coiled with gold, serpent-headed pads
#    3 Tyranthide     (16-20) after Devilsaur Leather: ochre scaled hide banded in brown, fur, teeth
#    4 Ossuary        (21-25) after Cadaverous Garb: black leather striped grey, great round steel pauldrons, a red gem
#    5 Nightstitch    (26-30, the Rogue's own) after Shadowcraft (Tier 0): violet-grey, a dark hood and mask, green gems
#    6 Wildtracker    (26-30, the Hunter's own) after Beaststalker (Tier 0): gold-brown scale, a horned beast skull, fur
#    7 Feathermantle  (26-30, the Druid's own) after Wildheart (Tier 0): a violet robe, teal feather mantles and crest
#    8 Shadowveil     (the Rogue's epic) after Nightslayer (Tier 1): black and blood red, a closed helm, a skull
#    9 Stormrunner's  (the Hunter's epic) after Giantstalker (Tier 1): steel scale, tall gold-framed slab pauldrons
#   10 Grovewarden    (the Druid's epic) after Cenarion (Tier 1): a bark robe, leafy mantles, antlers and leaves
#
#   python scripts/blender/leather.py <rogue.glb> <out dir> [set ...]
#
# <rogue.glb> is the Rogue the game draws (mobs/rogue/rogue.glb on the `models` branch, or a race's mobs/rogue_<race>).
# Writes leather_N.glb (objects Leather_<slot>), leather_N_preview.glb and leather_N.png, as plate.py does.
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
SETS = 11
CLASSES = [int(a) for a in args[2:]] or list(range(SETS))

# ── The sets' palettes ────────────────────────────────────────────────────────────────────────────────────────────
# leather, its accent (dyed cloth or trim), a second accent (gold or steel), linen, fur, buckles' metal, the scales,
# the feathers or leaves, and the glow (None: none)
PAL = [
    dict(leather=0x8a6a48, accent=0x6a5a40, accent2=0x9e8e6a, cloth=0x9e8e6a, fur=0x9a8466, metal=0x8a8070, scale=0x6a5a48, leaf=0x6a8a3a, glow=None),   # Scout's
    dict(leather=0x3e4438, accent=0xb02a22, accent2=0x2c302a, cloth=0x3a3c36, fur=0x6a6050, metal=0x9a9a98, scale=0x3e4438, leaf=0x6a8a3a, glow=None),   # Redmask
    dict(leather=0x6a3a8c, accent=0xd0a440, accent2=0x4a2468, cloth=0x6a3a8c, fur=0x7a5e44, metal=0xd0a440, scale=0x6a3a8c, leaf=0x6a8a3a, glow=None),   # Serpentcoil
    dict(leather=0x9a7230, accent=0x4a3418, accent2=0xe8dcc0, cloth=0x7a5a2a, fur=0x7a5a3a, metal=0xa08868, scale=0xa8782e, leaf=0x6a8a3a, glow=None),   # Tyranthide
    dict(leather=0x26242c, accent=0x7c808a, accent2=0x4a4c56, cloth=0x2e2c34, fur=0x5a5660, metal=0xb4b8c0, scale=0x3a3842, leaf=0x6a8a3a, glow=0xff3a2a), # Ossuary
    dict(leather=0x55505e, accent=0x2a2830, accent2=0x7a7488, cloth=0x3a3640, fur=0x6a6670, metal=0xa8a8b4, scale=0x55505e, leaf=0x6a8a3a, glow=0x5aff7a), # Nightstitch
    dict(leather=0x8a6a26, accent=0x4e5a26, accent2=0xd0a440, cloth=0x6a5422, fur=0xeee8dc, metal=0xd0a440, scale=0x9a7a2c, leaf=0x6a8a3a, glow=0x6aff8a), # Wildtracker
    dict(leather=0x5c3c7c, accent=0x221a28, accent2=0xd0a440, cloth=0x5c3c7c, fur=0x3a2a44, metal=0xd0a440, scale=0x5c3c7c, leaf=0x3a9a98, glow=0x9af0ff), # Feathermantle
    dict(leather=0x1e1c22, accent=0xa81a22, accent2=0x50525c, cloth=0x26242a, fur=0x3a3640, metal=0x6a6c78, scale=0x1e1c22, leaf=0x6a8a3a, glow=0xff3030), # Shadowveil
    dict(leather=0x2a2426, accent=0xd0a440, accent2=0x8a1c1c, cloth=0x8a1c1c, fur=0x6a6460, metal=0xa8aeb8, scale=0x8e949e, leaf=0x6a8a3a, glow=None),     # Stormrunner's
    dict(leather=0x6e4c2e, accent=0xd8c8a0, accent2=0x8a6a48, cloth=0x6e4c2e, fur=0x5a4a32, metal=0xb09060, scale=0x6e4c2e, leaf=0x5a9e2a, glow=None),     # Grovewarden
]
LEATHER, LEATHER_D, ACCENT, CLOTH, FUR, STUD, METAL, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
SCALE, BONE, ACCENT2, SWIRL, BARK, LEAF, STRIPE = (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)
GEM = (2, 0)


def paint_atlas(p):
    def shaded(c, lo=0.68, hi=1.12, rim=0.92):
        c = hexc(c)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.18 * np.clip((v - rim) / (1 - rim), 0, 1))
    K.paint(LEATHER, shaded(p['leather']))
    K.paint(LEATHER_D, shaded(p['leather'], 0.45, 0.75))
    K.paint(ACCENT, shaded(p['accent']))
    K.paint(ACCENT2, shaded(p['accent2'], 0.6, 1.2, 0.8))
    K.paint(CLOTH, shaded(p['cloth'], 0.72, 1.08))
    K.paint(METAL, shaded(p['metal'], 0.6, 1.25, 0.8))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(0xe6dcc0, 0.6, 1.2, 0.75))  # (claws and spikes are bone)
    K.paint(BONE, shaded(0xece4d0, 0.65, 1.15))
    K.paint(GEM, shaded(p['glow'] or 0x58d0ff, 0.7, 1.3, 0.6))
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
    a, g = hexc(p['leather']), hexc(p['accent'])
    def swirl(u, v):  # the leather coiled with gold: wavy serpentine bands
        w = np.sin(u * math.pi * 6 + np.sin(v * math.pi * 4) * 1.6) * 0.5 + 0.5
        band_ = np.clip(1 - np.abs(w - 0.5) * 9, 0, 1)
        return a[None, None] * (0.65 + 0.4 * v) * (1 - band_) + g[None, None] * (0.75 + 0.4 * v) * band_
    K.paint(SWIRL, swirl)
    b = hexc(p['leather'])
    def bark(u, v):  # bark: a diamond lattice of plates, dark seams
        x, y = (u * 8 + v * 6) % 1, (u * 8 - v * 6) % 1
        seam = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y))
        return b[None, None] * (0.45 + 0.75 * np.clip(seam * 5, 0, 1)) * (0.8 + 0.3 * v)
    K.paint(BARK, bark)
    lf = hexc(p['leaf'])
    def leaf(u, v):  # a leaf or a feather: a pale midrib down the middle, veins out from it, a darker edge
        mid = np.clip(1 - np.abs(u - 0.5) * 18, 0, 1)
        vein = np.clip(1 - np.abs(((v * 7 - np.abs(u - 0.5) * 6) % 1) - 0.5) * 8, 0, 1) * 0.25
        edge = np.clip((np.abs(u - 0.5) - 0.38) * 8, 0, 1)
        return lf[None, None] * (0.65 + 0.45 * v + 0.5 * mid + vein) * (1 - 0.4 * edge)
    K.paint(LEAF, leaf)
    sa, sb = hexc(p['leather']), hexc(p['accent'])
    def stripe(u, v):  # bands of the accent across the leather
        k = (v * 9) % 1
        on = (k > 0.62) & (k < 0.86)
        return np.where(on[..., None] if np.ndim(on) == 2 else on, sb[None, None] * (0.7 + 0.4 * v), sa[None, None] * (0.7 + 0.35 * v))
    K.paint(STRIPE, stripe)


HX, HY = 0.0, -0.03  # her head's centre (x, y)


def hood(p, sw, top=2.05, tip=(0, 0.18), open_lo=1.38, open_hi=1.86, back=0.44, ns=12):
    """A hood over her hair: down to her shoulders behind and at the sides, open round her face, a soft point behind."""
    rings = [(1.24, 0.36, 0.34, back), (1.38, 0.41, 0.4, back + 0.02), (1.56, 0.43, 0.47, back + 0.01), (1.76, 0.43, 0.48, back - 0.02),
             (1.92, 0.38, 0.43, back - 0.06), (top - 0.04, 0.24, 0.27, back - 0.12)]
    ring_stack(p, sw, HX, HY, rings, HEAD, ns=ns, cap=top + 0.06, cap_xy=tip,
               skip=lambda k, i: (k in (0, 1, ns - 1) or (k in (2, ns - 2) and 1 <= i <= 2)) and open_lo <= rings[i][0] < open_hi)


def skirt(p, sw, top=0.7, bottom=0.14, r_top=(0.3, 0.29), r_bot=(0.38, 0.36), ns=16, rings=4, front_cut=0.0):
    """A robe's skirt from the waist to the ankles: hung from the hips at the top, each side swinging more with its own
    thigh further down (so it follows her stride). front_cut opens a slit up the front (0: closed)."""
    verts, w, rs = [], [], []
    for i in range(rings + 1):
        t = i / rings; z = top + (bottom - top) * t
        rx, ry = r_top[0] + (r_bot[0] - r_top[0]) * t, r_top[1] + (r_bot[1] - r_top[1]) * t
        ring = []
        for k in range(ns):
            a = 2 * math.pi * k / ns
            x, y = rx * math.sin(a), -ry * math.cos(a)
            verts.append(V(x, y, z)); ring.append(len(verts) - 1)
            side = max(-1.0, min(1.0, x / 0.15)); hip = 1 - 0.75 * t
            w.append({'hips': hip, 'upperleg.l': (1 - hip) * (1 + side) / 2 + 1e-4, 'upperleg.r': (1 - hip) * (1 - side) / 2 + 1e-4})
        rs.append(ring)
    faces, fuv = [], []
    for i in range(rings):
        for k in range(ns):
            if front_cut and (k == 0 or k == ns - 1) and i >= rings * (1 - front_cut): continue
            k2 = (k + 1) % ns
            faces.append((rs[i][k], rs[i + 1][k], rs[i + 1][k2], rs[i][k2]))
            v0, v1 = 1 - i / rings, 1 - (i + 1) / rings
            fuv.append([swatch_uv(sw, k / ns, v0), swatch_uv(sw, k / ns, v1), swatch_uv(sw, (k + 1) / ns, v1), swatch_uv(sw, (k + 1) / ns, v0)])
    p.add(verts, faces, fuv, w)


def leaf_fan(p, sw, at, dirs, length, width, bones):
    """Flat leaves or feathers, fanned out from `at` along each direction in dirs."""
    for d in dirs:
        d = V(*d).normalized()
        tube(p, sw, [V(*at), V(*at) + d * length * 0.5, V(*at) + d * length], [width * 0.4, width, 0.0], bones, sides=4, squash=(0.25, 1))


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
    def sh(slot, src, keep, off, sw, axis='z', m=None):
        objs[slot].append(shell(src, keep, off, sw, m or matte, f'Leather_{slot}_{len(objs[slot])}', axis=axis))
    torso = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    in_arm = lambda lo, hi: (lambda q: lo <= abs(q.x) <= hi)
    in_leg = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    arms = ('Rogue_ArmLeft', 'Rogue_ArmRight'); legs = ('Rogue_LegLeft', 'Rogue_LegRight')
    S = SHOULDER

    def gloves(sw, cuff=None, flare=0.11, lo=0.55, off=0.014):
        for n in arms: sh('hands', n, in_arm(lo, 0.98), off, sw, axis='x')
        if cuff:
            p = P('hands'); tube(p, cuff, [WRIST + V(-0.18, 0, 0), WRIST + V(-0.03, 0, 0)], [flare * 0.8, flare], la(), sides=10); done('hands', p, mirror=True)
    def leggings(sw, knee=None, r=0.08, spike_len=0.0):
        for n in legs: sh('legs', n, in_leg(0.22, 0.53), 0.012, sw)
        if knee:
            p = P('legs'); dome(p, knee, KNEE + V(0, -0.07, 0.0), (r, r * 0.75, r), ll(), axis=V(0, -1, 0.1), cover=0.5, ns=8)
            if spike_len: spike(p, KNEE + V(0, -0.12, 0.0), (0, -1, 0.3), spike_len, 0.03, ll())
            done('legs', p, mirror=True)
    def boots(sw, cuff=None, top=0.24, cuff_r=(0.12, 0.14), cuff_h=0.06, cuff_z=0.1):
        for n in legs: sh('feet', n, in_leg(-1, top), 0.012, sw)
        if cuff:
            p = P('feet'); band(p, cuff, ANKLE + V(0, -0.02, cuff_z), cuff_r[0], cuff_r[1], cuff_h, ll()); done('feet', p, mirror=True)
    def belt(sw, buckle=None, z=0.66, h=0.06):
        p = P('chest'); band(p, sw, (0, 0.0, z), 0.29, 0.28, h, HIPS, ns=14); done('chest', p)
        if buckle: p = P('chest', metal); box(p, buckle, (0, -0.3, z), (0.045, 0.014, h * 0.6), HIPS); done('chest', p)
    def gem(slot, at, r, bones, mirror=False):
        if not glow: return
        p = P(slot, glow); ball(p, GEM, at, r, bones, rings=3, sides=6); done(slot, p, mirror=mirror)

    # ═════════ 0 Scout's: a linen headband and feather, linen caps, a tunic, wraps, linen, ankle ties ═════════
    if c == 0:
        p = P('head'); band(p, CLOTH, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.07, HEAD); done('head', p)
        p = P('head'); tube(p, ACCENT, [(0.38, 0.12, 1.74), (0.46, 0.26, 1.92), (0.5, 0.42, 2.06)], [0.04, 0.035, 0.0], HEAD, sides=4, squash=(0.3, 1)); done('head', p)
        p = P('shoulders'); dome(p, CLOTH, S + V(0.0, 0, -0.06), (0.14, 0.14, 0.08), ua(), cover=0.5, axis=V(0.35, 0, 1), ns=8); done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.018, CLOTH)
        p = P('chest'); band(p, ACCENT, (0, 0.0, 0.66), 0.28, 0.27, 0.04, HIPS, ns=14); done('chest', p)
        gloves(CLOTH, lo=0.62, off=0.01)
        leggings(CLOTH)
        for n in legs: sh('feet', n, in_leg(-1, 0.2), 0.012, CLOTH)
        p = P('feet'); band(p, ACCENT, ANKLE + V(0, -0.02, 0.0), 0.1, 0.12, 0.03, ll()); done('feet', p, mirror=True)

    # ═════════ 1 Redmask (Defias Leather): dark grey-green leathers, a red bandana over the face ═════════
    elif c == 1:
        p = P('head')  # the bandana: over the nose and mouth, knotted behind, its tails hanging
        ring_stack(p, ACCENT, HX, HY, [(1.24, 0.33, 0.4, 0.33), (1.38, 0.4, 0.48, 0.37), (1.5, 0.41, 0.49, 0.39), (1.56, 0.41, 0.48, 0.39)], HEAD)
        box(p, ACCENT, (0, -0.5, 1.3), (0.13, 0.02, 0.1), HEAD, taper=1.4)
        for sx in (1, -1): tube(p, ACCENT, [(0.05 * sx, 0.38, 1.52), (0.1 * sx, 0.46, 1.4), (0.14 * sx, 0.5, 1.26)], [0.05, 0.04, 0.0], HEAD, sides=4, squash=(0.35, 1))
        done('head', p)
        p = P('head'); band(p, ACCENT2, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.05, HEAD); done('head', p)  # a dark headband
        p = P('shoulders'); dome(p, LEATHER, S + V(0.01, 0, -0.04), (0.17, 0.16, 0.09), ua(), cover=0.5, axis=V(0.4, 0, 1), ns=8); done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.022, LEATHER)
        p = P('chest')
        box(p, LEATHER_D, (0.0, -0.27, 0.95), (0.03, 0.012, 0.3), CHEST, rot=Matrix.Rotation(math.radians(35), 3, 'Y'))
        box(p, LEATHER_D, (0.0, 0.25, 0.95), (0.03, 0.012, 0.3), CHEST, rot=Matrix.Rotation(math.radians(-35), 3, 'Y'))
        done('chest', p)
        belt(LEATHER_D, buckle=METAL)
        gloves(LEATHER_D, lo=0.6)
        leggings(LEATHER, knee=LEATHER_D, r=0.08)
        boots(LEATHER_D, cuff=LEATHER, cuff_z=0.12)

    # ═════════ 2 Serpentcoil (Embrace of the Viper): violet leather coiled with gold, serpent-headed pads ═════════
    elif c == 2:
        p = P('head'); band(p, ACCENT, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.06, HEAD); done('head', p)  # a gold circlet,
        p = P('head')  # a serpent's head rearing from the brow
        tube(p, LEATHER, [(0, -0.42, 1.8), (0, -0.5, 1.9), (0, -0.52, 2.02), (0, -0.6, 2.08), (0, -0.7, 2.06)], [0.05, 0.06, 0.07, 0.06, 0.0], HEAD, sides=6, squash=(1, 0.7))
        done('head', p)
        p = P('head', metal); ball(p, GEM if glow else ACCENT, (0, -0.47, 1.8), 0.04, HEAD, rings=3, sides=6); done('head', p)
        p = P('shoulders')  # violet pads, a snake's head lying on each, mouth forward
        dome(p, SWIRL, S + V(0.02, 0, -0.03), (0.19, 0.18, 0.1), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=10)
        tube(p, LEATHER, [S + V(0.0, 0.1, 0.07), S + V(0.06, 0.0, 0.1), S + V(0.08, -0.12, 0.09), S + V(0.08, -0.22, 0.06)], [0.05, 0.06, 0.05, 0.0], ua(), sides=6, squash=(1, 0.6))
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, ACCENT, S + V(0.1, 0, -0.08), 0.17, 0.18, 0.035, ua(), ns=10, z_axis=V(0.45, 0, 1)); done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.022, SWIRL)
        belt(ACCENT, buckle=METAL)
        gloves(SWIRL, cuff=ACCENT, flare=0.1)
        leggings(SWIRL)
        boots(LEATHER, cuff=ACCENT, top=0.3, cuff_r=(0.12, 0.13), cuff_h=0.04, cuff_z=0.17)

    # ═════════ 3 Tyranthide (Devilsaur Leather): ochre scaled hide banded in brown, fur, teeth ═════════
    elif c == 3:
        p = P('head'); ring_stack(p, SCALE, HX, HY, [(1.7, 0.42, 0.47, 0.41), (1.86, 0.41, 0.46, 0.4), (1.98, 0.34, 0.38, 0.33), (2.06, 0.2, 0.22, 0.2)], HEAD, cap=2.1); done('head', p)
        p = P('head')  # a row of the beast's teeth round the brow, a ridge of spines over the crown
        for k in range(7):
            a = math.radians(-60 + 20 * k)
            spike(p, (0.45 * math.sin(a), HY - 0.5 * math.cos(a), 1.72), (math.sin(a) * 0.2, -math.cos(a) * 0.6, -1), 0.1, 0.025, HEAD, sw=BONE, sides=4)
        for k in range(4): spike(p, (0, -0.2 + 0.15 * k, 2.06 - 0.03 * abs(k - 1)), (0, 0.4, 1), 0.12, 0.035, HEAD, sw=ACCENT, sides=4)
        done('head', p)
        p = P('head'); band(p, ACCENT, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.05, HEAD); done('head', p)
        p = P('shoulders'); dome(p, SCALE, S + V(0.02, 0, -0.03), (0.2, 0.19, 0.11), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=10)
        band(p, FUR, S + V(0.1, 0, -0.09), 0.18, 0.19, 0.06, ua(), ns=10, z_axis=V(0.45, 0, 1))
        horn = [S + V(0.06, 0, 0.1), S + V(0.14, 0, 0.2), S + V(0.26, 0, 0.26)]
        tube(p, BONE, horn, [0.045, 0.03, 0.0], ua(), sides=5)
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.022, SCALE)
        p = P('chest')
        for z in (0.82, 1.0): band(p, ACCENT, (0, 0.0, z), 0.3, 0.27, 0.05, CHEST if z > 0.9 else {'spine': 1.0}, ns=14)
        done('chest', p)
        belt(ACCENT, buckle=METAL)
        gloves(SCALE, cuff=FUR, flare=0.11)
        for n in legs: sh('legs', n, in_leg(0.22, 0.53), 0.012, SCALE)
        p = P('legs')
        for z in (0.3, 0.44): band(p, ACCENT, V(0.171, 0, z), 0.1, 0.1, 0.04, ul() if z > 0.35 else ll())
        done('legs', p, mirror=True)
        boots(LEATHER_D, cuff=FUR, cuff_z=0.14, cuff_h=0.07)

    # ═════════ 4 Ossuary (Cadaverous Garb): black leather striped grey, round steel pauldrons, a red gem ═════════
    elif c == 4:
        p = P('head'); hood(p, LEATHER, top=2.04, tip=(0, 0.1)); done('head', p)
        p = P('head', metal); band(p, METAL, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.04, HEAD); done('head', p)
        gem('head', (0, -0.52, 1.86), (0.04, 0.025, 0.04), HEAD)
        p = P('shoulders', metal)  # great round discs of steel, a ring sunk in each
        dome(p, ACCENT, S + V(0.04, 0, -0.01), (0.25, 0.24, 0.13), ua(), cover=0.55, axis=V(0.6, 0, 1), ns=12)
        band(p, ACCENT2, S + V(0.12, 0, 0.0), 0.13, 0.13, 0.025, ua(), ns=12, z_axis=V(0.6, 0, 1))
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.022, STRIPE)
        belt(ACCENT, buckle=METAL)
        gem('chest', (0, -0.31, 0.66), (0.035, 0.02, 0.035), HIPS)
        gloves(LEATHER, cuff=ACCENT, flare=0.11)
        leggings(STRIPE, knee=ACCENT, r=0.08)
        boots(LEATHER, cuff=ACCENT, top=0.28, cuff_z=0.15, cuff_h=0.05)

    # ═════════ 5 Nightstitch (Shadowcraft, the Rogue's Tier 0): violet-grey, a dark hood and mask, green gems ═════════
    elif c == 5:
        p = P('head'); hood(p, ACCENT, top=2.08, tip=(0, 0.24)); done('head', p)
        p = P('head'); ring_stack(p, ACCENT, HX, HY, [(1.3, 0.37, 0.42, 0.3), (1.45, 0.4, 0.49, 0.32), (1.58, 0.42, 0.5, 0.34)], HEAD, skip=lambda k, i: 3 < k < 9); done('head', p)
        p = P('shoulders')  # three layered plates of hardened leather
        for j in range(3): dome(p, LEATHER if j != 1 else ACCENT2, S + V(0.02 + 0.05 * j, 0, -0.02 - 0.05 * j), (0.21 - 0.02 * j, 0.2, 0.1), ua(), cover=0.5, axis=V(0.45 + 0.25 * j, 0, 1), ns=10)
        done('shoulders', p, mirror=True)
        gem('shoulders', S + V(0.06, -0.0, 0.09), 0.035, ua(), mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.024, LEATHER)
        p = P('chest')
        for z in (0.78, 0.92, 1.06): band(p, LEATHER_D, (0, 0.0, z), 0.29, 0.26, 0.03, CHEST if z > 0.9 else {'spine': 1.0}, ns=14)
        done('chest', p)
        belt(ACCENT, buckle=METAL)
        gem('chest', (0, -0.29, 0.98), (0.04, 0.02, 0.04), CHEST)
        gloves(LEATHER, cuff=ACCENT, flare=0.1)
        leggings(LEATHER, knee=ACCENT2, r=0.08)
        boots(ACCENT, cuff=LEATHER_D, top=0.28, cuff_z=0.16, cuff_h=0.04)

    # ═════════ 6 Wildtracker (Beaststalker, the Hunter's Tier 0): gold-brown scale, a horned beast skull, white fur ═════════
    elif c == 6:
        p = P('head'); hood(p, LEATHER, top=2.04, tip=(0, 0.2)); done('head', p)
        p = P('head')  # the beast's skull over her brow: a snout, tusks, two great curved horns
        tube(p, BONE, [(0, -0.3, 1.96), (0, -0.5, 1.92), (0, -0.66, 1.84), (0, -0.74, 1.78)], [0.2, 0.15, 0.1, 0.03], HEAD, sides=7, squash=(1, 0.7))
        for sx in (1, -1):
            tube(p, BONE, [(0.08 * sx, -0.62, 1.79), (0.1 * sx, -0.66, 1.68)], [0.025, 0.0], HEAD, sides=4)
            tube(p, ACCENT2, [(0.26 * sx, -0.16, 2.0), (0.46 * sx, -0.1, 2.12), (0.6 * sx, 0.02, 2.32), (0.62 * sx, 0.12, 2.5)], [0.08, 0.06, 0.035, 0.0], HEAD, sides=6)
        done('head', p)
        p = P('head', glow) if glow else P('head')
        for sx in (1, -1): ball(p, GEM, (0.1 * sx, -0.5, 2.02), (0.035, 0.02, 0.022), HEAD, rings=3, sides=5)
        done('head', p)
        p = P('shoulders')  # gold-rimmed scaled pauldrons, a horn curving up from each
        dome(p, SCALE, S + V(0.03, 0, -0.02), (0.22, 0.21, 0.12), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=10)
        band(p, ACCENT2, S + V(0.11, 0, -0.08), 0.2, 0.21, 0.04, ua(), ns=10, z_axis=V(0.5, 0, 1))
        tube(p, BONE, [S + V(0.06, 0, 0.1), S + V(0.16, 0, 0.26), S + V(0.12, 0, 0.42), S + V(0.04, 0, 0.5)], [0.06, 0.045, 0.025, 0.0], ua(), sides=6)
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.024, SCALE)
        p = P('chest'); box(p, ACCENT, (0, -0.28, 0.92), (0.1, 0.012, 0.22), CHEST, taper=0.6); done('chest', p)
        belt(ACCENT2, buckle=METAL)
        gem('chest', (0, -0.3, 1.02), (0.045, 0.02, 0.045), CHEST)
        gloves(SCALE, cuff=ACCENT2, flare=0.11)
        leggings(SCALE, knee=ACCENT2, r=0.085)
        boots(LEATHER, cuff=FUR, top=0.3, cuff_r=(0.13, 0.15), cuff_h=0.09, cuff_z=0.2)

    # ═════════ 7 Feathermantle (Wildheart, the Druid's Tier 0): a violet robe, teal feather mantles and crest ═════════
    elif c == 7:
        p = P('head'); band(p, ACCENT, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.07, HEAD); done('head', p)
        p = P('head')  # a crest of feathers rising from the band and sweeping back
        leaf_fan(p, LEAF, (0, -0.3, 1.84), [(x, 0.5, 1) for x in (-0.5, -0.25, 0, 0.25, 0.5)], 0.5, 0.09, HEAD)
        done('head', p)
        p = P('head', metal); ball(p, ACCENT2, (0, -0.5, 1.79), (0.05, 0.025, 0.05), HEAD, rings=3, sides=6); done('head', p)
        p = P('shoulders')  # a dark pad under a fan of feathers
        dome(p, ACCENT, S + V(0.02, 0, -0.03), (0.18, 0.17, 0.09), ua(), cover=0.5, axis=V(0.45, 0, 1), ns=8)
        leaf_fan(p, LEAF, S + V(0.04, 0, 0.04), [(0.6, -0.4, 1), (0.8, 0, 1), (0.6, 0.4, 1), (1, -0.2, 0.3), (1, 0.2, 0.3)], 0.32, 0.08, ua())
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.62, 1.25), 0.022, CLOTH)
        p = P('chest'); skirt(p, CLOTH, front_cut=0.5); done('chest', p)
        p = P('chest'); box(p, ACCENT, (0, -0.33, 0.42), (0.12, 0.012, 0.26), {'hips': 1.0}, taper=0.8); done('chest', p)  # a black panel down the front
        belt(ACCENT, buckle=ACCENT2)
        gloves(CLOTH, cuff=ACCENT2, flare=0.1)
        leggings(CLOTH)
        boots(ACCENT, cuff=ACCENT2, cuff_z=0.1, cuff_h=0.03)

    # ═════════ 8 Shadowveil (Nightslayer, the Rogue's Tier 1): black and blood red, a closed helm, a skull ═════════
    elif c == 8:
        p = P('head', metal)  # a closed black helm, a red guard over the face, a red crest
        ring_stack(p, LEATHER, HX, HY, [(1.24, 0.36, 0.43, 0.35), (1.42, 0.41, 0.49, 0.39), (1.8, 0.41, 0.48, 0.4), (1.95, 0.34, 0.39, 0.33), (2.03, 0.2, 0.23, 0.19)], HEAD, cap=2.08)
        done('head', p)
        p = P('head'); box(p, ACCENT, (0, -0.51, 1.52), (0.22, 0.025, 0.15), HEAD, taper=0.7); box(p, ACCENT, (0, -0.02, 2.06), (0.03, 0.3, 0.05), HEAD); done('head', p)
        p = P('head'); box(p, DARK, (0, -0.52, 1.7), (0.23, 0.02, 0.035), HEAD); done('head', p)
        p = P('shoulders', metal)  # round dark-steel pauldrons edged in red
        dome(p, ACCENT2, S + V(0.04, 0, -0.01), (0.25, 0.24, 0.15), ua(), cover=0.6, axis=V(0.5, 0, 1), ns=12)
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, ACCENT, S + V(0.13, 0, -0.09), 0.22, 0.23, 0.04, ua(), ns=12, z_axis=V(0.5, 0, 1)); spike(p, S + V(0.06, 0, 0.13), (0.4, 0, 1), 0.14, 0.035, ua()); done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.024, LEATHER)
        p = P('chest')
        for z in (0.76, 1.12): band(p, ACCENT, (0, 0.0, z), 0.3, 0.27, 0.03, CHEST if z > 0.9 else {'spine': 1.0}, ns=14)
        ball(p, BONE, (0, -0.29, 0.96), (0.09, 0.04, 0.09), CHEST, rings=4, sides=8)  # the skull on the breast
        done('chest', p)
        p = P('chest'); box(p, DARK, (0.035, -0.33, 0.97), (0.022, 0.01, 0.02), CHEST); box(p, DARK, (-0.035, -0.33, 0.97), (0.022, 0.01, 0.02), CHEST); done('chest', p)
        belt(ACCENT, buckle=METAL)
        gloves(LEATHER, cuff=ACCENT, flare=0.11)
        leggings(LEATHER, knee=ACCENT2, r=0.085)
        boots(LEATHER, cuff=ACCENT, top=0.28, cuff_z=0.16, cuff_h=0.04)

    # ═════════ 9 Stormrunner's (Giantstalker, the Hunter's Tier 1): steel scale, tall gold-framed slab pauldrons ═════════
    elif c == 9:
        p = P('head', metal)  # a steel cap over a scale coif, a gold rim and nasal
        ring_stack(p, SCALE, HX, HY, [(1.66, 0.43, 0.48, 0.42), (1.86, 0.43, 0.48, 0.42), (2.0, 0.37, 0.41, 0.36), (2.1, 0.24, 0.26, 0.23)], HEAD, cap=2.16)
        done('head', p)
        p = P('head', metal); band(p, ACCENT, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.05, HEAD); box(p, ACCENT, (0, -0.51, 1.58), (0.03, 0.02, 0.1), HEAD); done('head', p)
        p = P('head'); ring_stack(p, SCALE, HX, HY, [(1.24, 0.37, 0.4, 0.37), (1.4, 0.42, 0.45, 0.42), (1.68, 0.43, 0.47, 0.42)], HEAD, skip=lambda k, i: k in (0, 1, 11)); done('head', p)
        p = P('shoulders', metal)  # a tall slab of steel stood on each shoulder, framed in gold
        box(p, METAL, S + V(0.08, 0, 0.12), (0.05, 0.17, 0.2), ua(), taper=0.9)
        dome(p, METAL, S + V(0.03, 0, -0.03), (0.2, 0.19, 0.1), ua(), cover=0.5, axis=V(0.5, 0, 1), ns=10)
        done('shoulders', p, mirror=True)
        p = P('shoulders', metal)
        for (y, z, hy, hz) in ((0.17, 0.12, 0.02, 0.21), (-0.17, 0.12, 0.02, 0.21), (0, 0.33, 0.19, 0.025)):
            box(p, ACCENT, S + V(0.08, y, z), (0.06, hy, hz), ua())
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.48, 1.25), 0.024, SCALE, m=metal)
        p = P('chest'); box(p, LEATHER, (0, -0.29, 0.94), (0.13, 0.012, 0.22), CHEST, taper=0.7); box(p, CLOTH, (0, -0.295, 0.94), (0.06, 0.01, 0.18), CHEST, taper=0.6); done('chest', p)
        belt(LEATHER, buckle=ACCENT)
        p = P('chest', metal); box(p, ACCENT, (0, -0.31, 0.66), (0.06, 0.016, 0.04), HIPS); done('chest', p)
        gloves(SCALE, cuff=ACCENT, flare=0.12)
        leggings(SCALE, knee=ACCENT, r=0.085)
        boots(LEATHER, cuff=ACCENT, top=0.28, cuff_z=0.16, cuff_h=0.05)

    # ═════════ 10 Grovewarden (Cenarion, the Druid's Tier 1): a bark robe, leafy mantles, antlers and leaves ═════════
    elif c == 10:
        p = P('head'); band(p, BARK, (HX, HY - 0.02, 1.73), 0.39, 0.41, 0.06, HEAD); done('head', p)
        p = P('head')  # antlers: a beam each side, three tines off it
        for sx in (1, -1):
            beam = [(0.28 * sx, -0.1, 1.86), (0.42 * sx, -0.05, 2.08), (0.52 * sx, 0.05, 2.34), (0.56 * sx, 0.12, 2.56)]
            tube(p, ACCENT2, beam, [0.05, 0.04, 0.03, 0.0], HEAD, sides=5)
            for (a, d) in ((1, (0.1 * sx, -0.5, 1)), (2, (0.5 * sx, -0.2, 1)), (2, (-0.2 * sx, 0.3, 1))):
                o = V(*beam[a]); dd = V(*d).normalized()
                tube(p, ACCENT2, [o, o + dd * 0.12, o + dd * 0.22], [0.025, 0.018, 0.0], HEAD, sides=4)
        done('head', p)
        p = P('head'); leaf_fan(p, LEAF, (0, -0.42, 1.82), [(x, -0.4, 1) for x in (-0.6, -0.3, 0, 0.3, 0.6)], 0.24, 0.07, HEAD); done('head', p)
        p = P('shoulders')  # a mantle of leaves, standing up and spilling out over each shoulder
        dome(p, BARK, S + V(0.02, 0, -0.03), (0.18, 0.17, 0.09), ua(), cover=0.5, axis=V(0.45, 0, 1), ns=8)
        leaf_fan(p, LEAF, S + V(0.0, 0, 0.02), [(0.3, -0.5, 1), (0.6, -0.2, 1), (0.8, 0.1, 1), (0.6, 0.45, 1), (1, -0.3, 0.2), (1, 0.2, 0.1), (0.2, 0.1, 1)], 0.34, 0.08, ua())
        done('shoulders', p, mirror=True)
        sh('chest', 'Rogue_Body', torso(0.62, 1.25), 0.022, BARK)
        p = P('chest'); skirt(p, BARK); done('chest', p)
        p = P('chest'); band(p, ACCENT, (0, 0.0, 0.2), 0.37, 0.355, 0.06, {'hips': 0.25, 'upperleg.l': 0.375, 'upperleg.r': 0.375}, ns=16); done('chest', p)  # a cream hem
        p = P('chest'); leaf_fan(p, LEAF, (0, -0.3, 0.66), [(x, -0.3, -1) for x in (-0.6, -0.3, 0, 0.3, 0.6)], 0.22, 0.06, HIPS); done('chest', p)  # leaves hanging from the belt
        belt(ACCENT2, buckle=ACCENT)
        gloves(BARK, cuff=LEAF, flare=0.1)
        leggings(BARK)
        boots(LEATHER_D, cuff=ACCENT, cuff_z=0.1, cuff_h=0.03)

    return join_slots(objs, 'Leather')


def drop(c):  # the preview: her spare weapons gone
    return ['Knife', 'Knife_Offhand', '1H_Crossbow', 'Throwable']


make_sets('leather', SRC, OUT, CLASSES, PAL, paint_atlas, build, drop)
