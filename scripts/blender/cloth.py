# The cloth, on the Mage's body (the Mage, the Priest, the Warlock, and the Shaman's mail till mail has a body of its
# own): thirteen sets, each after one of World of Warcraft's best-remembered cloth sets (our own names and models;
# docs/mechanics.md, Gear looks), as plate.py and leather.py do:
#
#    0 Linen          (1-5)   undyed linen, a headwrap
#    1 Skysilk        (6-10)  after Azure Silk: a sky-blue robe trimmed white, a silk hood, tasselled pads
#    2 Duskweave      (11-15) after Black Mageweave: black cloth, silver trim, angular dark spiked pads
#    3 Umbral         (16-20) after Shadoweave: a violet robe with black side panels, a mask, a gold belt
#    4 Boneshroud     (21-25) after Necropile: a black-teal shroud, bone ribs and spikes, a pale hood
#    5 Spellwarden's  (26-30, the Mage's own) after Magister's (Tier 0): crimson and violet, gold, a flared high collar
#    6 Faithful       (26-30, the Priest's own) after Devout (Tier 0): a lavender robe, a tall mitre, stepped mantles
#    7 Nightwhisper   (26-30, the Warlock's own) after Dreadmist (Tier 0): a violet hood crowned with spikes, bone pads
#    8 Stormcaller's  (26-30, the Shaman's own, mail) after The Elements (Tier 0): blue mail, bronze, forked totem pads
#    9 Starweaver     (the Mage's epic) after Arcanist (Tier 1): violet and gold, a flame-red panel, a finned circlet
#   10 Dawnchoir      (the Priest's epic) after Prophecy (Tier 1): grey-blue, red and gold, two panels by the head
#   11 Hollow Pact    (the Warlock's epic) after Felheart (Tier 1): crimson and gold, fel-green gems, horns and spikes
#   12 Earthcaller    (the Shaman's epic) after Earthfury (Tier 1): violet-black mail veined with lava, stone pauldrons
#
#   python scripts/blender/cloth.py <mage.glb> <out dir> [set ...]
#
# <mage.glb> is the Mage the game draws (mobs/mage/mage.glb on the `models` branch, or a race's mobs/mage_<race>).
# Writes cloth_N.glb (objects Cloth_<slot>), cloth_N_preview.glb and cloth_N.png, as plate.py does.
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
SETS = 13
CLASSES = [int(a) for a in args[2:]] or list(range(SETS))

# ── The sets' palettes ────────────────────────────────────────────────────────────────────────────────────────────
# the cloth, a second cloth (panels, linings), the trim, a dark, the accent, the metal, the mail, the bone, the glow
PAL = [
    dict(cloth=0xc8bc9c, cloth2=0xa89a78, trim=0x9a7a54, dark=0x7a6a50, accent=0x8a5a3a, metal=0x9a8a6a, mail=0x8a8a88, bone=0xe8e0c8, glow=None),      # Linen
    dict(cloth=0x5a9ae0, cloth2=0x3a6ab0, trim=0xeef0f4, dark=0x2a4a80, accent=0xeef0f4, metal=0xd8dce8, mail=0x8a8a88, bone=0xe8e0c8, glow=None),      # Skysilk
    dict(cloth=0x24222a, cloth2=0x3a3842, trim=0xb4b8c4, dark=0x141218, accent=0x5a5866, metal=0xb4b8c4, mail=0x8a8a88, bone=0xe8e0c8, glow=None),      # Duskweave
    dict(cloth=0x8a2aa0, cloth2=0x1e1a24, trim=0xd0a440, dark=0x2a1a34, accent=0x5a1a6a, metal=0xd0a440, mail=0x8a8a88, bone=0xe8e0c8, glow=0xc060ff),  # Umbral
    dict(cloth=0x22302e, cloth2=0x3a4a46, trim=0x9ab0a0, dark=0x101614, accent=0x4a6a5e, metal=0x8a9a92, mail=0x8a8a88, bone=0xd8dcc0, glow=0x7affb0),  # Boneshroud
    dict(cloth=0xb02a2a, cloth2=0x5a2a8a, trim=0xe0b850, dark=0x3a1a2a, accent=0x5a2a8a, metal=0xe0b850, mail=0x8a8a88, bone=0xe8e0c8, glow=0x7ad8ff),  # Spellwarden's
    dict(cloth=0x8a8ac8, cloth2=0xc0c4e8, trim=0x5a5aa0, dark=0x3a3a6a, accent=0xd8dcf0, metal=0xc8ccec, mail=0x8a8a88, bone=0xe8e0c8, glow=0xfff0a0),  # Faithful
    dict(cloth=0x5a2a7a, cloth2=0x2a1a30, trim=0xd0a440, dark=0x1a1020, accent=0x8a2a6a, metal=0xd0a440, mail=0x8a8a88, bone=0xd8ccb0, glow=0xff3a2a),  # Nightwhisper
    dict(cloth=0x2a4a9a, cloth2=0x6a4a2a, trim=0xc89a4a, dark=0x1a2a50, accent=0x4a7ad0, metal=0xc89a4a, mail=0x3a5ab0, bone=0xe8e0c8, glow=0x7ad8ff),  # Stormcaller's
    dict(cloth=0x6a2a9a, cloth2=0xe0602a, trim=0xe8c050, dark=0x2a1a40, accent=0xa03a2a, metal=0xe8c050, mail=0x8a8a88, bone=0xe8e0c8, glow=0xffa040),  # Starweaver
    dict(cloth=0x8a92a8, cloth2=0xb02a2a, trim=0xe0b850, dark=0x4a4a5a, accent=0xb02a2a, metal=0xe0b850, mail=0x8a8a88, bone=0xe8e0c8, glow=0xfff0a0),  # Dawnchoir
    dict(cloth=0xa8321e, cloth2=0x5a1a14, trim=0xe0b040, dark=0x2a1010, accent=0x3a8a2a, metal=0xe0b040, mail=0x8a8a88, bone=0xd8ccb0, glow=0x6aff3a),  # Hollow Pact
    dict(cloth=0x3a1a4a, cloth2=0x5a4a3a, trim=0x8a7a6a, dark=0x1a1018, accent=0x6a2a8a, metal=0x7a7a80, mail=0x4a2a5a, bone=0x8a8680, glow=0xff7a1a),  # Earthcaller
]
CLOTH, CLOTH_D, TRIM, DARKC, ACCENT, METAL, CLOTH2, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
RUNE, MAIL, LAVA, FLAME, BONE, RIBS, STONE = (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)
GEM = (2, 0)


def paint_atlas(p):
    def shaded(c, lo=0.7, hi=1.1, rim=0.92):
        c = hexc(c)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.15 * np.clip((v - rim) / (1 - rim), 0, 1))
    K.paint(CLOTH, lambda u, v: hexc(p['cloth'])[None, None] * (0.72 + 0.36 * v + 0.05 * np.sin(u * 60) ** 2))  # (a soft weave)
    K.paint(CLOTH_D, shaded(p['cloth'], 0.5, 0.78))
    K.paint(CLOTH2, lambda u, v: hexc(p['cloth2'])[None, None] * (0.72 + 0.36 * v + 0.05 * np.sin(u * 60) ** 2))
    K.paint(TRIM, shaded(p['trim'], 0.72, 1.2, 0.8))
    K.paint(DARKC, shaded(p['dark']))
    K.paint(ACCENT, shaded(p['accent']))
    K.paint(METAL, shaded(p['metal'], 0.65, 1.3, 0.75))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(p['bone'], 0.6, 1.2, 0.75))
    K.paint(BONE, shaded(p['bone'], 0.65, 1.15))
    K.paint(GEM, shaded(p['glow'] or 0x58d0ff, 0.7, 1.3, 0.6))
    d, t = hexc(p['dark']), hexc(p['trim'])
    def rune(u, v):  # a band of runes: the dark lining with the trim's marks on it
        x = (u * 8) % 1
        mark = ((np.abs(x - 0.5) < 0.08) & (np.abs(v - 0.5) < 0.32)) | ((np.abs(v - 0.5) < 0.06) & (np.abs(x - 0.5) < 0.28)) \
            | ((np.abs(v - (0.2 + 0.6 * x)) < 0.07) & (x > 0.2) & (x < 0.8))
        return np.where(mark, t[None, None], d[None, None] * (0.8 + 0.3 * v))
    K.paint(RUNE, rune)
    m = hexc(p['mail'])
    def mail(u, v):  # mail: rows of little rings, staggered
        x, y = u * 16, v * 12
        x2 = x + 0.5 * (np.floor(y) % 2)
        r = np.hypot(x2 % 1 - 0.5, y % 1 - 0.5)
        ring = np.clip(1 - np.abs(r - 0.32) * 9, 0, 1)
        return m[None, None] * (0.45 + 0.35 * v + 0.55 * ring)
    K.paint(MAIL, mail)
    lv, gl = hexc(p['cloth']), hexc(p['glow'] or 0xff7a1a)
    def lava(u, v):  # dark cloth veined with glowing cracks
        w = np.abs(np.sin(u * 17 + np.sin(v * 11) * 2.2) * np.sin(v * 13 + np.sin(u * 7) * 1.8))
        crack = np.clip(1 - w * 7, 0, 1)
        return lv[None, None] * (0.6 + 0.3 * v) * (1 - crack) + gl[None, None] * crack
    K.paint(LAVA, lava)
    f1, f2 = hexc(p['cloth2']), hexc(p['accent'])
    def flame(u, v):  # a panel of flame: bright at the hem, licking up into the darker red
        tongue = 0.55 + 0.18 * np.sin(u * math.pi * 6) + 0.08 * np.sin(u * math.pi * 14)
        on = v > tongue
        return np.where(on, f2[None, None] * (0.8 + 0.2 * v), f1[None, None] * (1.15 - 0.4 * v))
    K.paint(FLAME, flame)
    bo, cd = hexc(p['bone']), hexc(p['cloth2'])
    def ribs(u, v):  # bone ribs across dark cloth
        k = (v * 6) % 1
        on = (k > 0.3) & (k < 0.7) & (np.abs(u - 0.5) > 0.06)
        return np.where(on, bo[None, None] * (0.7 + 0.4 * k), cd[None, None] * (0.6 + 0.3 * v))
    K.paint(RIBS, ribs)
    st = hexc(p['bone'])
    def stone(u, v):  # rough stone: blotches and a few dark cracks
        n = np.sin(u * 23 + np.sin(v * 17)) * np.sin(v * 19 + np.sin(u * 13))
        crack = np.clip(1 - np.abs(np.sin(u * 9 + v * 5) * 0.6 + np.sin(v * 8) * 0.4) * 10, 0, 1)
        return st[None, None] * (0.7 + 0.25 * n + 0.25 * v) * (1 - 0.6 * crack) + gl[None, None] * crack * 0.5
    K.paint(STONE, stone)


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
    def P(slot, m=None): return Part(f'Cloth_{slot}_{len(objs[slot])}', m or matte)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))
    def sh(slot, src, keep, off, sw, axis='z', m=None):
        objs[slot].append(shell(src, keep, off, sw, m or matte, f'Cloth_{slot}_{len(objs[slot])}', axis=axis))
    torso = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    in_arm = lambda lo, hi: (lambda q: lo <= abs(q.x) <= hi)
    in_leg = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    arms = ('Mage_ArmLeft', 'Mage_ArmRight'); legs = ('Mage_LegLeft', 'Mage_LegRight')
    S = SHOULDER

    def robe(sw, hem=0.14, top=0.62, flare=(0.38, 0.36), cut=0.0, body=None, m=None):
        """The bodice (a shell over her body) and a skirt from the waist to `hem`."""
        sh('chest', 'Mage_Body', torso(top, 1.25), 0.02, body or sw, m=m)
        p = P('chest'); skirt(p, sw, top=0.7, bottom=hem, r_bot=flare, front_cut=cut); done('chest', p)
    def hem_band(sw, z=0.16, r=(0.37, 0.355), h=0.05):
        p = P('chest'); band(p, sw, (0, 0.0, z), r[0], r[1], h, {'hips': 0.25, 'upperleg.l': 0.375, 'upperleg.r': 0.375}, ns=16); done('chest', p)
    def panel(sw, w=0.1, z=0.4, h=0.28, y=-0.36, taper=0.8):
        p = P('chest'); box(p, sw, (0, y, z), (w, 0.012, h), {'hips': 1.0}, taper=taper); done('chest', p)
    def belt(sw, buckle=None, z=0.66, h=0.06):
        p = P('chest'); band(p, sw, (0, 0.0, z), 0.31, 0.3, h, HIPS, ns=14); done('chest', p)
        if buckle: p = P('chest', metal); box(p, buckle, (0, -0.32, z), (0.05, 0.015, h * 0.6), HIPS); done('chest', p)
    def collar(sw, z=1.27, r=(0.27, 0.27), h=0.1):
        p = P('chest'); band(p, sw, (0, 0.0, z), r[0], r[1], h, CHEST, ns=14); done('chest', p)
    def gloves(sw, cuff=None, flare=0.11, lo=0.6, m=None):
        for n in arms: sh('hands', n, in_arm(lo, 0.98), 0.012, sw, axis='x', m=m)
        if cuff:
            p = P('hands', m); tube(p, cuff, [WRIST + V(-0.16, 0, 0), WRIST + V(-0.03, 0, 0)], [flare * 0.85, flare], la(), sides=10); done('hands', p, mirror=True)
    def leggings(sw, m=None):
        for n in legs: sh('legs', n, in_leg(0.2, 0.53), 0.01, sw, m=m)
    def slippers(sw, trim=None, curl=0.0):
        for n in legs: sh('feet', n, in_leg(-1, 0.2), 0.012, sw)
        p = P('feet')
        if curl: tube(p, sw, [(0.171, -0.22, 0.04), (0.171, -0.32, 0.04), (0.171, -0.38, 0.05 + curl), (0.171, -0.36, 0.08 + curl * 1.5)], [0.06, 0.04, 0.025, 0.0], {'toes.l': 1.0}, sides=6, squash=(1, 0.6))
        if trim: band(p, trim, ANKLE + V(0, -0.02, 0.03), 0.11, 0.13, 0.03, ll())
        if curl or trim: done('feet', p, mirror=True)
    def pad(sw, r=(0.19, 0.18, 0.1), rim=None, off=V(0.02, 0, -0.04), tilt=0.45, m=None):
        p = P('shoulders', m); dome(p, sw, S + off, r, ua(), cover=0.55, axis=V(tilt, 0, 1), ns=10)
        if rim: band(p, rim, S + off + V(0.08, 0, -0.05), r[0] - 0.01, r[0], 0.035, ua(), ns=10, z_axis=V(tilt, 0, 1))
        done('shoulders', p, mirror=True)
    def gem(slot, at, r, bones, mirror=False):
        if not glow: return
        p = P(slot, glow); ball(p, GEM, at, r, bones, rings=3, sides=6); done(slot, p, mirror=mirror)
    def circlet(sw, z=1.73, h=0.05, m=None):
        p = P('head', m); band(p, sw, (HX, HY - 0.02, z), 0.39, 0.41, h, HEAD); done('head', p)
    def mask(sw):  # a cloth over the nose and mouth
        p = P('head'); ring_stack(p, sw, HX, HY, [(1.28, 0.34, 0.41, 0.3), (1.42, 0.4, 0.48, 0.33), (1.56, 0.41, 0.48, 0.35)], HEAD, skip=lambda k, i: 3 < k < 9); done('head', p)

    # ═════════ 0 Linen: a headwrap, small linen caps, a tunic to mid-thigh, a rope belt ═════════
    if c == 0:
        circlet(CLOTH, h=0.09)
        p = P('head')
        for sx in (1, -1): tube(p, CLOTH_D, [(0.05 * sx, 0.4, 1.73), (0.1 * sx, 0.48, 1.58), (0.12 * sx, 0.5, 1.44)], [0.05, 0.04, 0.0], HEAD, sides=4, squash=(1, 0.3))
        done('head', p)
        pad(CLOTH, (0.13, 0.13, 0.07), off=V(0.0, 0, -0.07), tilt=0.35)
        robe(CLOTH, hem=0.4, flare=(0.33, 0.32))
        belt(ACCENT, h=0.04)
        gloves(CLOTH, lo=0.64)
        leggings(CLOTH_D)
        slippers(DARKC, trim=ACCENT)

    # ═════════ 1 Skysilk (Azure Silk): a sky-blue robe trimmed white, a silk hood, tasselled pads ═════════
    elif c == 1:
        p = P('head'); hood(p, CLOTH, top=2.06, tip=(0, 0.2), back=0.5); done('head', p)
        p = P('head'); band(p, TRIM, (HX, HY + 0.02, 1.27), 0.37, 0.36, 0.05, HEAD); done('head', p)
        p = P('shoulders'); dome(p, CLOTH, S + V(0.02, 0, -0.04), (0.18, 0.17, 0.09), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=10)
        for k in range(3): tube(p, TRIM, [S + V(0.14, -0.08 + 0.08 * k, -0.08), S + V(0.17, -0.08 + 0.08 * k, -0.22)], [0.02, 0.0], ua(), sides=4)
        done('shoulders', p, mirror=True)
        robe(CLOTH)
        hem_band(TRIM)
        panel(CLOTH2, w=0.08)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH, cuff=TRIM, flare=0.1)
        leggings(CLOTH_D)
        slippers(CLOTH2, trim=TRIM, curl=0.04)

    # ═════════ 2 Duskweave (Black Mageweave): black cloth, silver trim, angular dark spiked pads ═════════
    elif c == 2:
        circlet(METAL, h=0.04, m=metal)
        p = P('head', metal); box(p, METAL, (0, -0.47, 1.78), (0.04, 0.015, 0.06), HEAD, taper=0.3); done('head', p)
        p = P('shoulders')  # angular black pads, three silver-edged blades sweeping back
        dome(p, CLOTH2, S + V(0.03, 0, -0.03), (0.21, 0.2, 0.1), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=6)
        done('shoulders', p, mirror=True)
        p = P('shoulders', metal)
        for k in range(3): spike(p, S + V(0.05 + 0.05 * k, -0.06 + 0.07 * k, 0.07 - 0.03 * k), (0.5, 0.6, 0.7), 0.18 - 0.03 * k, 0.04, ua(), sw=TRIM, sides=4)
        done('shoulders', p, mirror=True)
        robe(CLOTH, hem=0.3, flare=(0.36, 0.34), cut=0.5)
        hem_band(TRIM, z=0.31, r=(0.36, 0.345), h=0.03)
        belt(TRIM, buckle=METAL)
        collar(TRIM, z=1.25, h=0.05)
        gloves(CLOTH, cuff=TRIM, flare=0.1)
        leggings(CLOTH)
        slippers(CLOTH2, trim=TRIM)

    # ═════════ 3 Umbral (Shadoweave): a violet robe with black side panels, a mask, a gold belt ═════════
    elif c == 3:
        p = P('head'); hood(p, CLOTH2, top=2.06, tip=(0, 0.2), back=0.5); done('head', p)
        mask(CLOTH)
        p = P('shoulders')  # dark pads with three violet-edged plates and a spike
        for j in range(2): dome(p, CLOTH2 if j == 0 else ACCENT, S + V(0.02 + 0.06 * j, 0, -0.02 - 0.06 * j), (0.21 - 0.02 * j, 0.2, 0.1), ua(), cover=0.5, axis=V(0.45 + 0.3 * j, 0, 1), ns=8)
        spike(p, S + V(0.05, 0, 0.1), (0.3, 0, 1), 0.16, 0.04, ua(), sw=CLOTH2)
        done('shoulders', p, mirror=True)
        robe(CLOTH)
        p = P('chest')  # black panels down each side, a gold border on the hem
        for sx in (1, -1): box(p, CLOTH2, (0.25 * sx, -0.17, 0.4), (0.06, 0.1, 0.27), {'hips': 0.5, 'upperleg.l' if sx > 0 else 'upperleg.r': 0.5}, rot=Matrix.Rotation(math.radians(-50 * sx), 3, 'Z'), taper=0.7)
        done('chest', p)
        hem_band(TRIM, h=0.04)
        collar(CLOTH2, z=1.24, h=0.08)
        belt(TRIM, buckle=METAL)
        gem('chest', (0, -0.34, 0.66), (0.03, 0.015, 0.03), HIPS)
        gloves(CLOTH2, cuff=CLOTH, flare=0.1)
        leggings(CLOTH2)
        slippers(CLOTH2, trim=TRIM, curl=0.05)

    # ═════════ 4 Boneshroud (Necropile): a black-teal shroud, bone ribs and spikes, a pale hood ═════════
    elif c == 4:
        p = P('head'); hood(p, CLOTH, top=2.1, tip=(0, 0.28), back=0.52); done('head', p)
        p = P('head'); band(p, BONE, (HX, HY - 0.02, 1.88), 0.36, 0.42, 0.05, HEAD); done('head', p)
        gem('head', (0, -0.48, 1.9), (0.035, 0.02, 0.035), HEAD)
        p = P('shoulders')  # a ruff of bone spines over dark pads
        dome(p, CLOTH2, S + V(0.02, 0, -0.04), (0.19, 0.18, 0.09), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=8)
        for k in range(3): spike(p, S + V(0.02 + 0.06 * k, -0.08 + 0.08 * k, 0.06 - 0.02 * k), (0.4, -0.3 + 0.3 * k, 1), 0.2 - 0.03 * k, 0.03, ua(), sw=BONE, sides=4)
        done('shoulders', p, mirror=True)
        robe(CLOTH, body=RIBS)
        hem_band(ACCENT, h=0.04)
        belt(BONE, buckle=METAL, h=0.05)
        gloves(CLOTH2, cuff=BONE, flare=0.1)
        leggings(CLOTH)
        slippers(DARKC, trim=BONE)

    # ═════════ 5 Spellwarden's (Magister's, the Mage's Tier 0): crimson and violet, gold, a flared high collar ═════════
    elif c == 5:
        circlet(TRIM, h=0.05, m=metal)
        p = P('head')  # the great collar: a crimson fan standing up round the back of her head, open in front
        rings = [(1.26, 0.34, 0.3, 0.36), (1.5, 0.46, 0.36, 0.5), (1.8, 0.56, 0.4, 0.58), (2.0, 0.6, 0.42, 0.6)]
        ring_stack(p, CLOTH, HX, HY + 0.04, rings, HEAD, ns=12, skip=lambda k, i: k in (0, 1, 2, 10, 11))
        done('head', p)
        p = P('head', metal)  # its gold rim, and a point at each corner
        ring_stack(p, TRIM, HX, HY + 0.04, [(1.98, 0.6, 0.42, 0.6), (2.04, 0.62, 0.43, 0.62)], HEAD, ns=12, skip=lambda k, i: k in (0, 1, 2, 10, 11))
        for sx in (1, -1): spike(p, (0.42 * sx, -0.12, 2.0), (0.4 * sx, -0.2, 1), 0.16, 0.04, HEAD, sw=TRIM, sides=4)
        done('head', p)
        gem('head', (0, -0.47, 1.76), (0.035, 0.02, 0.04), HEAD)
        pad(CLOTH, (0.2, 0.19, 0.11), rim=TRIM)
        p = P('shoulders', metal); spike(p, S + V(0.08, 0, 0.08), (0.4, 0, 1), 0.16, 0.05, ua(), sw=TRIM, sides=4); done('shoulders', p, mirror=True)
        robe(CLOTH)
        panel(CLOTH2, w=0.12, h=0.29)
        p = P('chest'); box(p, CLOTH2, (0, -0.27, 0.98), (0.1, 0.012, 0.2), CHEST, taper=0.5); done('chest', p)
        hem_band(TRIM, h=0.06)
        collar(TRIM, z=1.26, h=0.09)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH, cuff=TRIM, flare=0.12)
        leggings(CLOTH2)
        slippers(CLOTH2, trim=TRIM, curl=0.07)

    # ═════════ 6 Faithful (Devout, the Priest's Tier 0): a lavender robe, a tall mitre, stepped mantles ═════════
    elif c == 6:
        p = P('head')  # a tall flat-sided mitre, widening to the top, a pale band and two little wings
        ring_stack(p, CLOTH, HX, HY, [(1.7, 0.41, 0.45, 0.41), (1.86, 0.38, 0.42, 0.38), (2.1, 0.3, 0.28, 0.25), (2.3, 0.36, 0.2, 0.18)], HEAD, ns=8, cap=2.34)
        done('head', p)
        circlet(CLOTH2, h=0.06)
        p = P('head')
        for sx in (1, -1): box(p, CLOTH2, (0.38 * sx, -0.02, 2.16), (0.08, 0.02, 0.12), HEAD, rot=Matrix.Rotation(math.radians(-20 * sx), 3, 'Y'), taper=0.4)
        done('head', p)
        gem('head', (0, -0.46, 2.0), (0.04, 0.02, 0.05), HEAD)
        p = P('shoulders')  # stepped square mantles, a fin rising at the back
        for j in range(2): box(p, CLOTH if j == 0 else CLOTH2, S + V(0.06 + 0.06 * j, 0, 0.02 - 0.07 * j), (0.15, 0.19, 0.04), ua(), rot=Matrix.Rotation(math.radians(-25 - 15 * j), 3, 'Y'))
        box(p, TRIM, S + V(0.04, 0.12, 0.16), (0.1, 0.02, 0.12), ua(), taper=0.3)
        done('shoulders', p, mirror=True)
        robe(CLOTH, flare=(0.4, 0.38))
        panel(CLOTH2, w=0.13, h=0.29)
        p = P('chest'); box(p, TRIM, (0, -0.37, 0.32), (0.13, 0.014, 0.04), {'hips': 1.0}); box(p, TRIM, (0, -0.37, 0.5), (0.13, 0.014, 0.02), {'hips': 1.0}); done('chest', p)
        hem_band(TRIM, h=0.05)
        collar(CLOTH2, z=1.25, h=0.07)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH, cuff=CLOTH2, flare=0.13)
        leggings(CLOTH)
        slippers(DARKC, trim=CLOTH2)

    # ═════════ 7 Nightwhisper (Dreadmist, the Warlock's Tier 0): a violet hood crowned with spikes, bone pads ═════════
    elif c == 7:
        p = P('head'); hood(p, CLOTH, top=2.06, tip=(0, 0.16), back=0.5); done('head', p)
        mask(CLOTH2)
        p = P('head', metal)  # a crown of gold-edged violet spikes fanning up off the hood
        band(p, TRIM, (HX, HY, 1.92), 0.4, 0.45, 0.05, HEAD)
        for k in range(5):
            a = math.radians(-70 + 35 * k)
            tube(p, CLOTH if k % 2 else TRIM, [(0.38 * math.sin(a), HY - 0.4 * math.cos(a) + 0.1, 1.92), (0.62 * math.sin(a), HY - 0.25 * math.cos(a) + 0.12, 2.26 - 0.05 * abs(k - 2))], [0.06, 0.0], HEAD, sides=4)
        done('head', p)
        p = P('head', glow) if glow else P('head')
        for sx in (1, -1): ball(p, GEM, (0.12 * sx, -0.43, 1.66), (0.035, 0.015, 0.02), HEAD, rings=3, sides=5)
        done('head', p)
        p = P('shoulders')  # a beast's skull on each shoulder, its horn curling forward
        dome(p, CLOTH2, S + V(0.02, 0, -0.04), (0.19, 0.18, 0.09), ua(), cover=0.55, axis=V(0.45, 0, 1), ns=8)
        ball(p, BONE, S + V(0.06, -0.04, 0.06), (0.12, 0.14, 0.09), ua(), rings=4, sides=8)
        tube(p, BONE, [S + V(0.1, 0.06, 0.12), S + V(0.16, -0.06, 0.24), S + V(0.12, -0.2, 0.26)], [0.04, 0.03, 0.0], ua(), sides=5)
        done('shoulders', p, mirror=True)
        robe(CLOTH, flare=(0.4, 0.38))
        panel(CLOTH2, w=0.11)
        hem_band(TRIM, h=0.05)
        collar(TRIM, z=1.25, h=0.06)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH2, cuff=TRIM, flare=0.1)
        leggings(CLOTH2)
        slippers(CLOTH2, trim=TRIM, curl=0.06)

    # ═════════ 8 Stormcaller's (The Elements, the Shaman's Tier 0, mail): blue mail, bronze, forked totem pads ═════════
    elif c == 8:
        p = P('head', metal)  # a bronze-rimmed mail cap, two little horns
        ring_stack(p, MAIL, HX, HY, [(1.68, 0.42, 0.47, 0.42), (1.86, 0.42, 0.47, 0.41), (2.0, 0.35, 0.39, 0.34), (2.08, 0.2, 0.22, 0.2)], HEAD, cap=2.12)
        band(p, TRIM, (HX, HY - 0.01, 1.71), 0.41, 0.45, 0.06, HEAD)
        for sx in (1, -1): tube(p, TRIM, [(0.36 * sx, -0.08, 1.92), (0.5 * sx, -0.06, 2.04), (0.54 * sx, -0.02, 2.2)], [0.05, 0.035, 0.0], HEAD, sides=5)
        done('head', p)
        p = P('shoulders', metal)  # broad bronze pads, a forked totem standing up off each
        dome(p, METAL, S + V(0.03, 0, -0.02), (0.23, 0.22, 0.12), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=10)
        band(p, ACCENT, S + V(0.12, 0, -0.08), 0.21, 0.22, 0.04, ua(), ns=10, z_axis=V(0.5, 0, 1))
        base = S + V(0.04, 0.06, 0.1)
        tube(p, CLOTH2, [base, base + V(0, 0, 0.4)], [0.035, 0.03], ua(), sides=6)
        for sy in (1, -1): tube(p, TRIM, [base + V(0, 0, 0.36), base + V(0, 0.1 * sy, 0.42), base + V(0, 0.12 * sy, 0.56)], [0.03, 0.025, 0.0], ua(), sides=5)
        done('shoulders', p, mirror=True)
        gem('shoulders', S + V(0.04, 0.06, 0.46), 0.04, ua(), mirror=True)
        sh('chest', 'Mage_Body', torso(0.62, 1.25), 0.022, MAIL, m=metal)
        p = P('chest'); skirt(p, CLOTH2, top=0.7, bottom=0.34, r_bot=(0.36, 0.34), front_cut=0.6); done('chest', p)
        p = P('chest', metal); box(p, TRIM, (0, -0.28, 0.95), (0.12, 0.014, 0.18), CHEST, taper=0.6); done('chest', p)
        gem('chest', (0, -0.3, 0.98), (0.05, 0.02, 0.05), CHEST)
        belt(TRIM, buckle=METAL, h=0.08)
        gloves(MAIL, cuff=TRIM, flare=0.12, m=metal)
        leggings(MAIL, m=metal)
        slippers(CLOTH2, trim=TRIM)

    # ═════════ 9 Starweaver (Arcanist, the Mage's Tier 1): violet and gold, a flame-red panel, a finned circlet ═════════
    elif c == 9:
        circlet(TRIM, h=0.06, m=metal)
        p = P('head', metal)  # a fan of gold fins rising over the brow
        for k in range(3):
            a = math.radians(-25 + 25 * k)
            box(p, TRIM, (0.15 * math.sin(a), HY - 0.38, 1.94 + (0.06 if k == 1 else 0)), (0.06, 0.015, 0.16 if k == 1 else 0.12), HEAD, rot=Matrix.Rotation(-a, 3, 'Y'), taper=0.3)
        done('head', p)
        gem('head', (0, -0.47, 1.76), (0.04, 0.02, 0.045), HEAD)
        pad(CLOTH, (0.22, 0.21, 0.12), rim=TRIM)
        p = P('shoulders', metal)
        for sy in (-1, 1): box(p, TRIM, S + V(0.08, 0.08 * sy, 0.12), (0.03, 0.015, 0.12), ua(), rot=Matrix.Rotation(math.radians(-20), 3, 'Y'), taper=0.3)
        done('shoulders', p, mirror=True)
        gem('shoulders', S + V(0.08, -0.14, 0.02), 0.035, ua(), mirror=True)
        robe(CLOTH)
        panel(FLAME, w=0.14, h=0.29)
        p = P('chest'); box(p, FLAME, (0, -0.27, 0.98), (0.1, 0.012, 0.2), CHEST, taper=0.5); done('chest', p)
        hem_band(TRIM, h=0.06)
        collar(TRIM, z=1.26, h=0.09)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH, cuff=TRIM, flare=0.13)
        leggings(CLOTH)
        slippers(CLOTH, trim=TRIM, curl=0.08)

    # ═════════ 10 Dawnchoir (Prophecy, the Priest's Tier 1): grey-blue, red and gold, two panels by the head ═════════
    elif c == 10:
        circlet(TRIM, h=0.05, m=metal)
        p = P('head')  # two square red panels framed in gold, standing on rods above each temple
        for sx in (1, -1):
            box(p, CLOTH2, (0.34 * sx, -0.02, 2.18), (0.14, 0.03, 0.11), HEAD)
            box(p, TRIM, (0.34 * sx, -0.02, 2.18), (0.16, 0.025, 0.13), HEAD)
            tube(p, TRIM, [(0.3 * sx, -0.02, 1.74), (0.34 * sx, -0.02, 2.06)], [0.025, 0.02], HEAD, sides=4)
        done('head', p)
        gem('head', (0, -0.47, 1.76), (0.035, 0.02, 0.04), HEAD)
        p = P('shoulders', metal)  # flat gold-and-red plates, swept up at the outer edge
        box(p, TRIM, S + V(0.08, 0, 0.0), (0.17, 0.18, 0.035), ua(), rot=Matrix.Rotation(math.radians(-15), 3, 'Y'))
        box(p, CLOTH2, S + V(0.08, 0, 0.03), (0.14, 0.15, 0.03), ua(), rot=Matrix.Rotation(math.radians(-15), 3, 'Y'))
        box(p, TRIM, S + V(0.24, 0, 0.1), (0.03, 0.16, 0.1), ua(), rot=Matrix.Rotation(math.radians(-15), 3, 'Y'), taper=0.6)
        done('shoulders', p, mirror=True)
        robe(CLOTH, flare=(0.4, 0.38))
        p = P('chest')  # a red V down the breast, a red and gold hem
        for sx in (1, -1): box(p, CLOTH2, (0.1 * sx, -0.28, 1.02), (0.035, 0.012, 0.2), CHEST, rot=Matrix.Rotation(math.radians(25 * sx), 3, 'Y'))
        done('chest', p)
        panel(CLOTH2, w=0.1, h=0.29)
        hem_band(CLOTH2, h=0.08)
        hem_band(TRIM, z=0.22, r=(0.375, 0.36), h=0.025)
        collar(TRIM, z=1.25, h=0.06)
        belt(TRIM, buckle=METAL)
        gloves(DARKC, cuff=TRIM, flare=0.12)
        leggings(CLOTH)
        slippers(DARKC, trim=TRIM)

    # ═════════ 11 Hollow Pact (Felheart, the Warlock's Tier 1): crimson and gold, fel-green gems, horns and spikes ═════════
    elif c == 11:
        p = P('head'); ring_stack(p, CLOTH, HX, HY, [(1.66, 0.42, 0.46, 0.42), (1.86, 0.41, 0.45, 0.4), (2.0, 0.34, 0.37, 0.33), (2.08, 0.2, 0.22, 0.2)], HEAD, cap=2.12); done('head', p)
        circlet(TRIM, z=1.7, h=0.06, m=metal)
        p = P('head')  # two great curved horns, gold-ringed
        for sx in (1, -1):
            tube(p, BONE, [(0.3 * sx, -0.12, 1.94), (0.5 * sx, -0.1, 2.06), (0.6 * sx, 0.0, 2.26), (0.54 * sx, 0.1, 2.44), (0.42 * sx, 0.06, 2.52)], [0.08, 0.06, 0.045, 0.025, 0.0], HEAD, sides=6)
            band(p, TRIM, (0.44 * sx, -0.11, 2.02), 0.06, 0.06, 0.03, HEAD)
        done('head', p)
        gem('head', (0, -0.48, 1.74), (0.045, 0.02, 0.05), HEAD)
        p = P('shoulders')  # crimson pads bristling with horns
        dome(p, CLOTH, S + V(0.03, 0, -0.02), (0.22, 0.21, 0.12), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=10)
        band(p, TRIM, S + V(0.12, 0, -0.08), 0.2, 0.21, 0.04, ua(), ns=10, z_axis=V(0.5, 0, 1))
        for k in range(3): tube(p, BONE, [S + V(0.04 + 0.06 * k, -0.08 + 0.08 * k, 0.1 - 0.03 * k), S + V(0.12 + 0.08 * k, -0.1 + 0.1 * k, 0.26 - 0.04 * k), S + V(0.08 + 0.12 * k, -0.04 + 0.1 * k, 0.36 - 0.06 * k)], [0.04, 0.025, 0.0], ua(), sides=5)
        done('shoulders', p, mirror=True)
        gem('shoulders', S + V(0.14, -0.15, -0.02), 0.035, ua(), mirror=True)
        robe(CLOTH, body=CLOTH, flare=(0.4, 0.38))
        panel(CLOTH2, w=0.12, h=0.29)
        p = P('chest'); ball(p, BONE, (0, -0.29, 1.0), (0.08, 0.04, 0.08), CHEST, rings=4, sides=8); done('chest', p)  # a skull on the breast
        gem('chest', (0, -0.36, 0.42), (0.04, 0.02, 0.05), HIPS)
        hem_band(TRIM, h=0.06)
        collar(TRIM, z=1.26, h=0.08)
        belt(TRIM, buckle=METAL)
        gloves(CLOTH, cuff=TRIM, flare=0.13)
        leggings(CLOTH2)
        slippers(CLOTH2, trim=TRIM, curl=0.06)

    # ═════════ 12 Earthcaller (Earthfury, the Shaman's Tier 1, mail): violet-black mail veined with lava, stone pauldrons ═════════
    elif c == 12:
        p = P('head', metal)  # a dark helm cracked with fire, a stone ridge over the brow
        ring_stack(p, LAVA, HX, HY, [(1.62, 0.43, 0.48, 0.42), (1.86, 0.43, 0.48, 0.41), (2.0, 0.36, 0.4, 0.34), (2.08, 0.2, 0.22, 0.2)], HEAD, cap=2.12)
        done('head', p)
        p = P('head'); box(p, STONE, (0, -0.42, 1.74), (0.3, 0.07, 0.07), HEAD, taper=0.8); box(p, STONE, (0, -0.1, 2.1), (0.06, 0.28, 0.06), HEAD); done('head', p)
        p = P('shoulders')  # huge blocks of stone, cracked and glowing, on violet pads
        dome(p, ACCENT, S + V(0.03, 0, -0.03), (0.2, 0.19, 0.1), ua(), cover=0.5, axis=V(0.5, 0, 1), ns=8)
        box(p, STONE, S + V(0.08, 0, 0.12), (0.17, 0.2, 0.15), ua(), rot=Matrix.Rotation(math.radians(-15), 3, 'Y'), taper=0.85)
        box(p, STONE, S + V(0.12, 0.02, 0.3), (0.11, 0.13, 0.07), ua(), rot=Matrix.Rotation(math.radians(-25), 3, 'Y'), taper=0.7)
        done('shoulders', p, mirror=True)
        sh('chest', 'Mage_Body', torso(0.62, 1.25), 0.022, LAVA, m=metal)
        p = P('chest'); skirt(p, MAIL, top=0.7, bottom=0.3, r_bot=(0.37, 0.35), front_cut=0.5); done('chest', p)
        p = P('chest'); box(p, STONE, (0, -0.28, 0.96), (0.11, 0.02, 0.14), CHEST, taper=0.7); done('chest', p)
        gem('chest', (0, -0.31, 0.96), (0.05, 0.02, 0.05), CHEST)
        belt(CLOTH2, buckle=METAL, h=0.08)
        gloves(MAIL, cuff=STONE, flare=0.13, m=metal)
        leggings(LAVA, m=metal)
        slippers(DARKC, trim=STONE)

    return join_slots(objs, 'Cloth')


def drop(c):  # the preview: her book and her own hat gone
    return ['Spellbook', 'Spellbook_open', 'Mage_Hat']


make_sets('cloth', SRC, OUT, CLASSES, PAL, paint_atlas, build, drop)
