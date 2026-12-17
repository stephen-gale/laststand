# The Knight's plate: nine sets, each after one of World of Warcraft's best-remembered armour sets (our own names and
# models, capturing each one's silhouette, colours and motifs; docs/mechanics.md, Gear looks):
#
#   0 Recruit's        (1-5)   the starting padded gambeson
#   1 Greenforged      (6-10)  after Green Iron: green scale and plate edged in gold, a closed green helm
#   2 Crimson Vigil    (11-15) after the Scarlet Crusade's chain: red armour, a white tabard with a red flame
#   3 Highguard        (16-20) after Imperial Plate: white-silver plate, swept blue pauldrons and boots, a blue crest
#   4 Gravebone        (21-25) after Deathbone Guardian: blackened violet plate, ribbed, a hood-helm's ember slit
#   5 Iron Vow         (26-30, the Warrior's own) after Valor (Tier 0): gunmetal and heavy gold, green gems, gold wings
#   6 Sunforged        (26-30, the Paladin's own) after Lightforge (Tier 0): gold plate over crimson, a gold crown
#   7 Ashen Crown      (the Warrior's epic) after Might (Tier 1): blued gunmetal, gold, great spiked pauldrons, horns
#   8 Sunward Oath     (the Paladin's epic) after Lawbringer (Tier 1): gold and white plate, swept gold fins
#
# Each set: a helm, pauldrons, a chest piece, gauntlets, leggings and sabatons, skinned to the Knight's rig (worn over
# his own body, which the game still recolours underneath).
#
#   python scripts/blender/plate.py <knight.glb> <out dir> [set ...]
#
# <knight.glb> is the Knight the game draws (mobs/knight/knight.glb on the `models` branch, or a race's
# mobs/knight_<race>). Writes, per set N:
#   <out>/plate_N.glb   only the armour (objects Plate_<slot>, skinned to the rig's bone names): what the game loads
#   <out>/plate_N_preview.glb   the Knight wearing it, every clip kept (for scripts/blender/render.py)
#   <out>/plate_N.png   its atlas
# Pieces fitted to the body are shells of his own mesh (so they bend as he does); the rest are low-poly parts on one bone.
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
SETS = 9
CLASSES = [int(a) for a in args[2:]] or list(range(SETS))


# ── The sets' palettes ────────────────────────────────────────────────────────────────────────────────────────────
# metal, its trim, an accent (a second metal), leather, cloth, a second cloth, the chainmail's metal, the gems' and
# glow's colour (None: no glow), and what the tabard swatch shows.
PAL = [
    dict(metal=0x8a7866, trim=0x8c6c3c, accent=0x6b4428, leather=0x6b4428, cloth=0x8c7a58, cloth2=0x8c7a58, mail=0x7a6e62, glow=None, emblem=None),  # Recruit's
    dict(metal=0x2f6e34, trim=0xc89a3c, accent=0x245a2a, leather=0x4a3220, cloth=0x2c5a30, cloth2=0x2c5a30, mail=0x3a8040, glow=None, emblem=None),  # Greenforged
    dict(metal=0xa8262a, trim=0xd8b050, accent=0x7a1a1e, leather=0x4a2a1c, cloth=0xece6da, cloth2=0xb0242a, mail=0x9a8a88, glow=None, emblem='flame'),  # Crimson Vigil
    dict(metal=0xdadde4, trim=0xc89a40, accent=0x2a5ac0, leather=0x3a2a20, cloth=0x2a5ac0, cloth2=0xdadde4, mail=0xb8bcc4, glow=None, emblem=None),  # Highguard
    dict(metal=0x3e3848, trim=0x6c5c7c, accent=0x2a2632, leather=0x241e28, cloth=0x3a2a3c, cloth2=0x5a2028, mail=0x4a4452, glow=0xff6a1e, emblem=None),  # Gravebone
    dict(metal=0x5c6068, trim=0xd4a43c, accent=0x40444c, leather=0x3a2a20, cloth=0x3a4a3a, cloth2=0x3a4a3a, mail=0x6a6e76, glow=0x4cff6a, emblem=None),  # Iron Vow
    dict(metal=0xdcae3c, trim=0xf4dc8a, accent=0xb88a28, leather=0x4a2a1c, cloth=0x9a1a26, cloth2=0x7a1420, mail=0xc8a050, glow=0xffd860, emblem='sun'),  # Sunforged
    dict(metal=0x4a5466, trim=0xd0a440, accent=0x2e5ca8, leather=0x2a2224, cloth=0x2e5ca8, cloth2=0x22262e, mail=0x5a6272, glow=0x58b8ff, emblem=None),  # Ashen Crown
    dict(metal=0xe2b442, trim=0xeceef2, accent=0xc08c2a, leather=0x4a3424, cloth=0xeceef2, cloth2=0xe2b442, mail=0xd0a850, glow=0xfff0b0, emblem=None),  # Sunward Oath
]
# Swatches (row, col) on the 8 x 4 atlas
METAL, METAL_D, TRIM, LEATHER, CLOTH, MAIL, QUILT, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
SPIKE, BONE, CLOTH2, SCALE, TABARD, RIBS, GEM, ACCENT = (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)

def paint_atlas(p):
    """Hand-painted swatches: light from above (each swatch's v runs up the piece), a bright rim along its top edge."""
    def shaded(c, lo=0.62, hi=1.18, rim=0.9):
        c = hexc(c)
        def fn(u, v):
            k = lo + (hi - lo) * v
            k = k + 0.25 * np.clip((v - rim) / (1 - rim), 0, 1)  # (the rim catches the light)
            return c[None, None] * k
        return fn
    K.paint(METAL, shaded(p['metal']))
    K.paint(METAL_D, shaded(p['metal'], 0.38, 0.7))
    K.paint(TRIM, shaded(p['trim'], 0.7, 1.25, 0.8))
    K.paint(ACCENT, shaded(p['accent'], 0.6, 1.2))
    K.paint(LEATHER, shaded(p['leather'], 0.7, 1.1))
    K.paint(CLOTH, shaded(p['cloth'], 0.7, 1.1))
    K.paint(CLOTH2, shaded(p['cloth2'], 0.7, 1.1))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(0xd8d8dc if p['glow'] is None else 0xece8e2, 0.6, 1.3, 0.7))
    K.paint(BONE, shaded(0xe6dcc0, 0.65, 1.15))
    K.paint(GEM, shaded(p['glow'] or 0x58d0ff, 0.7, 1.3, 0.6))
    # Chainmail: rows of little rings (dark gaps, light tops), drawn at the swatch's scale.
    m = hexc(p['mail'])
    def mail(u, v):
        x, y = u * 14, v * 18
        y2 = y + 0.5 * (np.floor(x) % 2)
        f = (y2 % 1.0)
        ring = np.clip(1.0 - np.abs(f - 0.55) * 3.2, 0, 1)
        return m[None, None] * (0.45 + 0.75 * ring) * (0.8 + 0.3 * v)
    K.paint(MAIL, mail)
    # Scales: overlapping rounded plates of the metal, each lit at its lower edge, gold-tipped where the trim is gold.
    sm, st = hexc(p['metal']), hexc(p['trim'])
    def scale(u, v):
        x, y = u * 9, v * 12
        row = np.floor(y); x2 = x + 0.5 * (row % 2)
        fx, fy = (x2 % 1.0) - 0.5, (y % 1.0)
        edge = np.sqrt(fx * fx * 2.2 + (1 - fy) ** 2)  # (distance from the scale's round lower lip)
        lip = np.clip((edge - 0.78) * 8, 0, 1)
        body = sm[None, None] * (0.55 + 0.6 * fy)
        return body * (1 - lip * 0.6) + st[None, None] * lip * 0.55
    K.paint(SCALE, scale)
    # Quilting: a padded gambeson's diamond stitching.
    q = hexc(p['cloth'])
    def quilt(u, v):
        a, b = (u * 6 + v * 8) % 1.0, (u * 6 - v * 8) % 1.0
        seam = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b))
        return q[None, None] * (0.6 + 0.5 * np.clip(seam * 6, 0, 1)) * (0.8 + 0.3 * v)
    K.paint(QUILT, quilt)
    # Ribs: a dark breastplate sculpted as a ribcage, the ribs a lighter bone-grey.
    rb, rt = hexc(p['metal']), hexc(p['trim'])
    def ribs(u, v):
        y = v * 7; f = y % 1.0
        rib = np.clip(1 - np.abs(f - 0.5) * 4, 0, 1) * (np.abs(u - 0.5) > 0.06)
        return rb[None, None] * (0.55 + 0.35 * v) * (1 - rib) + rt[None, None] * rib * (0.8 + 0.3 * f)
    K.paint(RIBS, ribs)
    # The tabard: its field in the cloth, a border in the trim, the emblem in the second cloth.
    tf, tb, te = hexc(p['cloth']), hexc(p['trim']), hexc(p['cloth2'])
    def tabard(u, v):
        x, y = (u - 0.5) * 2, (v - 0.55) * 2
        out = tf[None, None] * (0.85 + 0.2 * v)
        border = (np.abs(x) > 0.82) | (v < 0.08)
        if p['emblem'] == 'flame':  # a flame: a teardrop with a flicking tip, two tongues beside it
            r = np.sqrt((x / 0.55) ** 2 + ((y + 0.15) / 0.5) ** 2)
            tip = (y > 0.1) & (np.abs(x - 0.18 * np.sin(y * 4)) < 0.38 * (1 - (y - 0.1) / 0.75)) & (y < 0.85)
            side = (np.sqrt(((np.abs(x) - 0.5) / 0.18) ** 2 + ((y + 0.3) / 0.35) ** 2) < 1)
            mark = (r < 1) | tip | side
        elif p['emblem'] == 'sun':  # a sunburst: a disc and its rays
            r = np.sqrt(x * x + y * y); a = np.arctan2(y, x)
            mark = (r < 0.32) | ((r < 0.72) & (np.cos(a * 8) > 0.55))
        else:
            mark = np.zeros_like(x, dtype=bool)
        out = np.where(mark, te[None, None] * (0.9 + 0.2 * v), out)
        return np.where(border, tb[None, None] * (0.9 + 0.2 * v), out)
    K.paint(TABARD, tabard)


# ── The sets ──────────────────────────────────────────────────────────────────────────────────────────────────────
def build(c, rig, mats):
    metal, matte = mats['metal'], mats['matte']
    glow = mats.get('glow')
    objs = {s: [] for s in ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet')}
    def P(slot, m=None): return Part(f'Plate_{slot}_{len(objs[slot])}', m or metal)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))
    def sh(slot, src, keep, off, sw, m, axis='z'):
        objs[slot].append(shell(src, keep, off, sw, m, f'Plate_{slot}_{len(objs[slot])}', axis=axis))
    def both(slot, keep, off, sw, m, arms=False):
        for n in (('Knight_ArmLeft', 'Knight_ArmRight') if arms else ('Knight_LegLeft', 'Knight_LegRight')):
            sh(slot, n, keep, off, sw, m, axis='x' if arms else 'z')

    torso = lambda lo, hi: (lambda p: lo <= p.z <= hi)
    in_arm = lambda lo, hi: (lambda p: lo <= abs(p.x) <= hi)
    in_leg = lambda lo, hi: (lambda p: lo <= p.z <= hi)
    hx, hy = HELM_C
    S = SHOULDER

    def horn(p, sw, at, d, length, r, bones, curl=(0, 0, 0.6), sides=6):
        """A curved horn or spike: out along d, bending towards curl, tapering to a point."""
        at, d, cu = V(*at), V(*d).normalized(), V(*curl)
        pts = [at - d * 0.01]; dd = d.copy()
        for k in range(1, 5):
            dd = (dd + cu * 0.35).normalized(); pts.append(pts[-1] + dd * length / 4)
        tube(p, sw, pts, [r, r * 0.85, r * 0.62, r * 0.36, 0], bones, sides=sides)

    def closed_helm(sw, top=2.12, cap=2.18, snout=0.0, ns=12):
        """A closed helm: a barrel over the whole head, rounded at the top, its front pushed out by `snout`."""
        p = P('head')
        ring_stack(p, sw, hx, hy, [(1.24, 0.38, 0.45 + snout, 0.38), (1.42, 0.44, 0.52 + snout, 0.42), (1.86, 0.45, 0.51 + snout * 0.5, 0.43),
                                   (2.02, 0.39, 0.44, 0.37), (top, 0.24, 0.27, 0.23)], HEAD, ns=ns, cap=cap)
        done('head', p)

    def gauntlets(cuff_sw, flare, cuff_len=0.14, elbow=None, spikes=0):
        both('hands', in_arm(0.5, 0.98), 0.016, METAL, metal, arms=True)
        p = P('hands')
        tube(p, cuff_sw, [WRIST + V(-0.04 - cuff_len, 0, 0), WRIST + V(-0.04, 0, 0)], [flare * 0.72, flare], la(), sides=10)
        if elbow: band(p, elbow, ELBOW + V(0.02, 0, 0), 0.1, 0.11, 0.05, la(), z_axis=V(1, 0, 0))
        for k in range(spikes): spike(p, WRIST + V(-0.11 + 0.05 * k, -0.02, flare * 0.85), (0, -0.2, 1), 0.13, 0.03, la())
        done('hands', p, mirror=True)

    def knees(sw, r, spike_len=0.0, wing=None):
        p = P('legs')
        dome(p, sw, KNEE + V(0, -0.075, 0.0), (r, r * 0.8, r * 0.9), ll(), axis=V(0, -1, 0.1), cover=0.55, ns=8)
        if spike_len: spike(p, KNEE + V(0, -0.15, 0.0), (0, -1, 0.35), spike_len, 0.04, ll())
        if wing: dome(p, wing, KNEE + V(0.06, -0.04, 0.03), (0.1, 0.07, 0.08), ll(), axis=V(1, -0.6, 0.2), cover=0.5, ns=8)
        done('legs', p, mirror=True)

    def sabatons(sw, cuff_sw, toe=None, cuff=(0.115, 0.135, 0.05), flare=None):
        both('feet', in_leg(-1, 0.22), 0.016, sw, metal)
        p = P('feet')
        band(p, cuff_sw, ANKLE + V(0, -0.03, 0.07), *cuff, ll())
        if flare:  # a boot's wide top, flaring round the shin
            tube(p, cuff_sw, [ANKLE + V(0, -0.02, 0.06), ANKLE + V(0, -0.02, 0.17)], [0.12, flare], ll(), sides=10, cap_end=False)
        if toe: tube(p, toe, [(0.171, -0.24, 0.05), (0.171, -0.34, 0.035), (0.171, -0.4, 0.03)], [0.06, 0.04, 0.0], {'toes.l': 1.0}, sides=6, squash=(1, 0.6))
        done('feet', p, mirror=True)

    def belt(sw, h=0.06, buckle=None, gem=False):
        p = P('chest'); band(p, sw, (0, -0.005, 0.68), 0.3, 0.31, h, HIPS, ns=14)
        if buckle: box(p, buckle, (0, -0.315, 0.68), (0.06, 0.02, h * 0.7), HIPS)
        done('chest', p)
        if gem and glow:
            p = P('chest', glow); ball(p, GEM, (0, -0.335, 0.68), (0.04, 0.025, 0.04), HIPS, rings=3, sides=6); done('chest', p)

    def gem(slot, at, r, bones, mirror=False):
        if not glow: return
        p = P(slot, glow); ball(p, GEM, at, r, bones, rings=3, sides=6); done(slot, p, mirror=mirror)

    # ═════════ 0 Recruit's: a padded arming cap, leather caps, a quilted gambeson, wraps, trousers, boots ═════════
    if c == 0:
        p = P('head', matte)
        ring_stack(p, LEATHER, hx, hy, [(1.66, 0.42, 0.47, 0.41), (1.86, 0.415, 0.47, 0.41), (2.0, 0.375, 0.43, 0.37), (2.09, 0.28, 0.32, 0.27)], HEAD, cap=2.15)
        done('head', p)
        p = P('head', matte); box(p, LEATHER, (0.4, -0.02, 1.52), (0.03, 0.15, 0.17), HEAD, taper=1.1); done('head', p, mirror=True)
        p = P('head', matte); band(p, TRIM, (hx, hy, 1.67), 0.425, 0.465, 0.05, HEAD); done('head', p)
        p = P('shoulders', matte); dome(p, LEATHER, S + V(0.02, 0, -0.05), (0.16, 0.15, 0.09), ua(), cover=0.5, side=V(1, 0, 0), axis=V(0.35, 0, 1)); done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.5, 1.27), 0.022, QUILT, matte)
        p = P('chest', matte); band(p, LEATHER, (0, -0.005, 0.68), 0.29, 0.3, 0.05, HIPS, ns=14); done('chest', p)
        both('hands', in_arm(0.6, 0.98), 0.012, LEATHER, matte, arms=True)
        both('legs', in_leg(0.22, 0.53), 0.01, CLOTH, matte)
        p = P('legs', matte); dome(p, LEATHER, KNEE + V(0, -0.08, 0), (0.08, 0.06, 0.07), ll(), axis=V(0, -1, 0), cover=0.5); done('legs', p, mirror=True)
        both('feet', in_leg(-1, 0.22), 0.012, LEATHER, matte)
        p = P('feet', matte); band(p, LEATHER, ANKLE + V(0, -0.03, 0.06), 0.11, 0.13, 0.05, ll()); done('feet', p, mirror=True)

    # ═════════ 1 Greenforged (Green Iron): green scale edged in gold, a closed green helm, small gold spikes ═════════
    elif c == 1:
        closed_helm(METAL, top=2.1, cap=2.2)
        p = P('head', matte); box(p, DARK, (0, -0.515, 1.7), (0.26, 0.025, 0.03), HEAD); done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.82), 0.455, 0.52, 0.05, HEAD); band(p, TRIM, (hx, hy, 1.26), 0.39, 0.46, 0.04, HEAD)
        box(p, TRIM, (0, -0.53, 1.55), (0.03, 0.02, 0.14), HEAD)                   # the nasal ridge
        done('head', p)
        p = P('shoulders'); dome(p, METAL, S + V(0.03, 0, -0.03), (0.22, 0.21, 0.13), ua(), cover=0.58, axis=V(0.45, 0, 1), ns=10); done('shoulders', p, mirror=True)
        p = P('shoulders')
        band(p, TRIM, S + V(0.1, 0, -0.09), 0.19, 0.2, 0.035, ua(), z_axis=V(0.45, 0, 1))
        spike(p, S + V(0.02, 0, 0.12), (0.3, 0, 1), 0.16, 0.035, ua(), sw=TRIM)
        spike(p, S + V(0.12, 0, 0.07), (0.9, 0, 0.6), 0.12, 0.03, ua(), sw=TRIM)
        done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.45, 1.27), 0.026, SCALE, metal)
        belt(TRIM, buckle=METAL)
        p = P('chest'); box(p, TRIM, (0, -0.32, 1.0), (0.02, 0.015, 0.2), CHEST); done('chest', p)
        gauntlets(TRIM, 0.13, elbow=None)
        both('legs', in_leg(0.24, 0.53), 0.018, SCALE, metal)
        knees(METAL, 0.095)
        p = P('legs'); band(p, TRIM, KNEE + V(0, -0.0, 0.06), 0.11, 0.115, 0.03, ll()); done('legs', p, mirror=True)
        sabatons(METAL, TRIM)

    # ═════════ 2 Crimson Vigil (the Scarlet Crusade): red armour, a white tabard with a red flame, gold rings ═════════
    elif c == 2:
        # an open-faced red war-cap with cheek guards and a mail aventail, a gold brow band
        p = P('head')
        open_face = lambda k, i: (k in (0, 1, 11) and i < 2)
        ring_stack(p, METAL, hx, hy, [(1.42, 0.44, 0.5, 0.42), (1.62, 0.45, 0.5, 0.43), (1.86, 0.44, 0.5, 0.43), (2.02, 0.38, 0.43, 0.37), (2.12, 0.24, 0.26, 0.23)], HEAD, cap=2.2, skip=open_face)
        done('head', p)
        p = P('head', matte)
        ring_stack(p, MAIL, hx, hy, [(1.22, 0.37, 0.4, 0.37), (1.34, 0.42, 0.45, 0.42), (1.44, 0.44, 0.48, 0.43)], HEAD, skip=lambda k, i: k in (0, 1, 11))
        done('head', p)
        p = P('head'); band(p, TRIM, (hx, hy, 1.88), 0.45, 0.51, 0.05, HEAD); done('head', p)
        p = P('shoulders'); dome(p, METAL, S + V(0.03, 0, -0.04), (0.2, 0.19, 0.12), ua(), cover=0.55, axis=V(0.4, 0, 1), ns=10); done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.1, 0, -0.09), 0.17, 0.18, 0.035, ua(), z_axis=V(0.4, 0, 1)); done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.45, 1.27), 0.024, METAL, metal)
        p = P('chest', matte)  # the tabard, front and back, to below the belt
        box(p, TABARD, (0, -0.335, 0.82), (0.22, 0.012, 0.36), {'chest': 0.5, 'spine': 0.5})
        box(p, TABARD, (0, 0.335, 0.82), (0.22, 0.012, 0.36), {'chest': 0.5, 'spine': 0.5})
        done('chest', p)
        p = P('chest')  # the belt with its gold rings
        band(p, TRIM, (0, -0.005, 0.66), 0.33, 0.35, 0.07, HIPS, ns=14)
        for x in (-0.12, 0.0, 0.12): band(p, METAL_D, (x, -0.36, 0.66), 0.045, 0.045, 0.02, HIPS, ns=8, z_axis=V(0, 1, 0))
        done('chest', p)
        gauntlets(METAL, 0.17, cuff_len=0.18)
        p = P('hands'); band(p, TRIM, WRIST + V(-0.2, 0, 0), 0.125, 0.135, 0.03, la(), z_axis=V(1, 0, 0)); done('hands', p, mirror=True)
        both('legs', in_leg(0.24, 0.53), 0.016, MAIL, matte)
        knees(METAL, 0.1)
        sabatons(METAL, METAL, flare=0.17)
        p = P('feet'); band(p, TRIM, ANKLE + V(0, -0.02, 0.17), 0.17, 0.18, 0.03, ll()); done('feet', p, mirror=True)

    # ═════════ 3 Highguard (Imperial Plate): white-silver, swept blue pauldrons and boots, a blue crest ═════════
    elif c == 3:
        closed_helm(METAL, top=2.12, cap=2.18, snout=0.04)
        p = P('head', matte)  # a T of eye slit and breath
        box(p, DARK, (0, -0.55, 1.7), (0.28, 0.025, 0.03), HEAD); box(p, DARK, (0, -0.55, 1.55), (0.03, 0.025, 0.12), HEAD)
        done('head', p)
        p = P('head'); band(p, TRIM, (hx, hy, 1.86), 0.46, 0.53, 0.04, HEAD); done('head', p)
        p = P('head', matte)  # the crest: a blue fan brow to nape
        tube(p, ACCENT, [(0, -0.42, 2.0), (0, -0.25, 2.28), (0, 0.05, 2.42), (0, 0.35, 2.36), (0, 0.55, 2.12)], [0.05, 0.08, 0.09, 0.07, 0.0], HEAD, sides=6, squash=(0.45, 1))
        done('head', p)
        p = P('head')  # little swept fins at the temples
        for j in range(2): tube(p, ACCENT, [(0.44, -0.05 + 0.1 * j, 1.9 - 0.08 * j), (0.52, 0.1 + 0.1 * j, 2.08 - 0.06 * j), (0.56, 0.3 + 0.08 * j, 2.24 - 0.08 * j)], [0.05, 0.04, 0.0], HEAD, sides=4, squash=(0.4, 1))
        done('head', p, mirror=True)
        # pauldrons: blue, six-sided, swept up into a point at the outer edge
        p = P('shoulders')
        dome(p, ACCENT, S + V(0.05, 0, -0.02), (0.27, 0.24, 0.15), ua(), cover=0.55, axis=V(0.55, 0, 1), ns=6, rings=3)
        tube(p, ACCENT, [S + V(0.16, 0, 0.04), S + V(0.27, 0, 0.18), S + V(0.33, 0, 0.32)], [0.1, 0.06, 0.0], ua(), sides=4, squash=(0.35, 1))
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.14, 0, -0.1), 0.23, 0.24, 0.03, ua(), z_axis=V(0.55, 0, 1), ns=6); done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.5, 1.27), 0.03, METAL, metal)
        p = P('chest'); box(p, METAL_D, (0, -0.33, 1.0), (0.12, 0.02, 0.16), CHEST, taper=0.5); done('chest', p)
        belt(TRIM, h=0.07, buckle=ACCENT)
        gauntlets(ACCENT, 0.15, elbow=TRIM)
        both('legs', in_leg(0.24, 0.53), 0.018, METAL, metal)
        knees(TRIM, 0.1)
        sabatons(ACCENT, TRIM, toe=ACCENT, flare=0.16)
        both('feet', in_leg(0.13, 0.22), 0.024, ACCENT, metal)

    # ═════════ 4 Gravebone (Deathbone Guardian): blackened violet plate, a ribcage, a hood-helm's ember slit ═════════
    elif c == 4:
        p = P('head')  # a hood of plate, peaked forward over a dark face
        ring_stack(p, METAL, hx, hy, [(1.24, 0.38, 0.5, 0.38), (1.42, 0.45, 0.58, 0.43), (1.7, 0.46, 0.58, 0.45), (1.94, 0.42, 0.5, 0.42), (2.08, 0.3, 0.34, 0.3)], HEAD, ns=10, cap=2.16, cap_xy=(0, -0.12))
        done('head', p)
        p = P('head', matte); box(p, DARK, (0, -0.585, 1.62), (0.22, 0.02, 0.2), HEAD); done('head', p)
        p = P('head', glow); box(p, GEM, (0, -0.6, 1.64), (0.028, 0.012, 0.17), HEAD); done('head', p)
        p = P('head'); box(p, TRIM, (0, -0.24, 2.14), (0.03, 0.3, 0.05), HEAD); done('head', p)
        p = P('shoulders')  # stacked angular plates, bone spines
        dome(p, METAL, S + V(0.04, 0, -0.02), (0.25, 0.23, 0.16), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=5, rings=3)
        dome(p, METAL_D, S + V(0.13, 0, -0.1), (0.23, 0.22, 0.11), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=5, rings=2)
        done('shoulders', p, mirror=True)
        p = P('shoulders', matte)
        for k, y in enumerate((-0.09, 0.0, 0.09)): horn(p, BONE, S + V(0.04, y, 0.12), (0.3, y * 2, 1), 0.2 + 0.06 * (k == 1), 0.035, ua(), curl=(0.6, 0, 0))
        done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.6, 1.27), 0.03, RIBS, metal)
        sh('chest', 'Knight_Body', torso(0.42, 0.62), 0.022, METAL_D, metal)
        p = P('chest', matte); ball(p, BONE, (0, -0.335, 0.68), (0.06, 0.035, 0.06), HIPS, rings=4, sides=6); done('chest', p)  # a skull buckle
        belt(LEATHER, h=0.07)
        gauntlets(METAL_D, 0.14, elbow=TRIM)
        p = P('hands', matte)
        for k in range(3): horn(p, BONE, WRIST + V(-0.12 + 0.05 * k, 0, 0.11), (0, 0, 1), 0.1, 0.022, la(), curl=(-0.4, 0, 0), sides=4)
        done('hands', p, mirror=True)
        both('legs', in_leg(0.24, 0.53), 0.018, METAL, metal)
        knees(METAL_D, 0.11, spike_len=0.14)
        sabatons(METAL, METAL_D, toe=METAL_D)

    # ═════════ 5 Iron Vow (Valor, the Warrior's Tier 0): gunmetal and heavy gold, green gems, a gold-winged helm ═════════
    elif c == 5:
        closed_helm(METAL, top=2.1, cap=2.22)
        p = P('head', matte); box(p, DARK, (0, -0.52, 1.66), (0.26, 0.025, 0.035), HEAD); done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.84), 0.46, 0.52, 0.06, HEAD); band(p, TRIM, (hx, hy, 1.27), 0.39, 0.46, 0.05, HEAD)
        box(p, TRIM, (0, -0.53, 1.52), (0.035, 0.02, 0.12), HEAD)
        done('head', p)
        p = P('head')
        for j, (l, up) in enumerate(((0.62, 0.6), (0.5, 0.35))):  # gold wings at the temples
            tube(p, TRIM, [(0.42, -0.02 + j * 0.06, 1.8 - j * 0.08), (0.5, 0.15 + j * 0.06, 1.92 + up * 0.25), (0.54, 0.3 + j * 0.04, 2.02 + up * 0.5)], [0.07, 0.055, 0.0], HEAD, sides=4, squash=(0.35, 1))
        done('head', p, mirror=True)
        gem('head', (0, -0.535, 1.86), (0.05, 0.03, 0.05), HEAD)
        p = P('shoulders'); dome(p, METAL, S + V(0.04, 0, -0.02), (0.27, 0.25, 0.16), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12); done('shoulders', p, mirror=True)
        p = P('shoulders')
        band(p, TRIM, S + V(0.14, 0, -0.1), 0.24, 0.25, 0.06, ua(), z_axis=V(0.45, 0, 1))
        band(p, TRIM, S + V(0.02, 0, 0.08), 0.15, 0.16, 0.04, ua(), z_axis=V(0.45, 0, 1))
        done('shoulders', p, mirror=True)
        gem('shoulders', S + V(0.12, -0.0, 0.1), (0.045, 0.045, 0.045), ua(), mirror=True)
        sh('chest', 'Knight_Body', torso(0.55, 1.27), 0.032, METAL, metal)
        p = P('chest'); box(p, TRIM, (0, -0.34, 1.05), (0.17, 0.025, 0.03), CHEST); box(p, TRIM, (0, -0.33, 0.88), (0.14, 0.025, 0.025), CHEST); done('chest', p)
        gem('chest', (0, -0.36, 0.97), (0.06, 0.03, 0.06), CHEST)
        belt(TRIM, h=0.08, buckle=METAL_D, gem=True)
        p = P('chest')
        for x in (-0.17, 0.17): box(p, METAL_D, (x, -0.3, 0.55), (0.09, 0.02, 0.1), HIPS, taper=0.8)
        done('chest', p)
        gauntlets(TRIM, 0.17, cuff_len=0.16, elbow=TRIM)
        both('legs', in_leg(0.24, 0.53), 0.018, METAL, metal)
        knees(TRIM, 0.125, wing=TRIM)
        sabatons(METAL, TRIM, toe=TRIM, flare=0.16)

    # ═════════ 6 Sunforged (Lightforge, the Paladin's Tier 0): gold plate over crimson, a gold crown-helm ═════════
    elif c == 6:
        p = P('head')  # an open gold helm, cheek guards framing the face
        ring_stack(p, METAL, hx, hy, [(1.36, 0.43, 0.48, 0.41), (1.62, 0.45, 0.5, 0.43), (1.86, 0.45, 0.51, 0.43), (2.02, 0.39, 0.44, 0.37), (2.12, 0.25, 0.27, 0.23)], HEAD, cap=2.2, skip=lambda k, i: k in (0, 1, 11) and i < 2)
        done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.9), 0.46, 0.52, 0.07, HEAD)
        for k in range(5):  # the crown's points
            a = math.radians(-50 + 25 * k)
            spike(p, (0.47 * math.sin(a), hy - 0.52 * math.cos(a), 1.93), (math.sin(a) * 0.1, -math.cos(a) * 0.1, 1), 0.26 if k == 2 else 0.17, 0.055, HEAD, sw=TRIM, sides=4)
        done('head', p)
        gem('head', (0, -0.54, 1.92), (0.05, 0.03, 0.06), HEAD)
        p = P('shoulders')
        dome(p, METAL, S + V(0.04, 0, -0.01), (0.27, 0.25, 0.16), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12)
        dome(p, METAL, S + V(0.15, 0, -0.1), (0.24, 0.23, 0.11), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=12)
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.15, 0, -0.15), 0.22, 0.23, 0.04, ua(), z_axis=V(0.6, 0, 1)); done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.42, 0.85), 0.022, CLOTH, matte)
        sh('chest', 'Knight_Body', torso(0.82, 1.27), 0.032, METAL, metal)
        p = P('chest', matte)  # a crimson tabard with a gold sun, front and back
        box(p, TABARD, (0, -0.33, 0.66), (0.19, 0.012, 0.28), {'spine': 0.5, 'hips': 0.5})
        box(p, CLOTH, (0, 0.33, 0.66), (0.19, 0.012, 0.28), {'spine': 0.5, 'hips': 0.5})
        done('chest', p)
        belt(TRIM, h=0.07, buckle=METAL, gem=True)
        gauntlets(TRIM, 0.15, elbow=TRIM)
        both('legs', in_leg(0.24, 0.53), 0.014, CLOTH, matte)
        knees(METAL, 0.11)
        sabatons(METAL, TRIM, toe=METAL, flare=0.15)

    # ═════════ 7 Ashen Crown (Might, the Warrior's Tier 1): blued gunmetal, gold, great spiked pauldrons, horns ═════════
    elif c == 7:
        closed_helm(METAL, top=2.1, cap=2.18, snout=0.05)
        p = P('head', matte); box(p, DARK, (0.14, -0.56, 1.66), (0.1, 0.025, 0.03), HEAD); box(p, DARK, (-0.14, -0.56, 1.66), (0.1, 0.025, 0.03), HEAD); done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.82), 0.46, 0.55, 0.06, HEAD)
        box(p, TRIM, (0, -0.56, 1.52), (0.035, 0.025, 0.14), HEAD)
        done('head', p)
        p = P('head', matte)  # two great horns, up and back
        horn(p, SPIKE, (0.36, -0.08, 1.98), (0.6, 0.1, 1), 0.55, 0.09, HEAD, curl=(-0.2, 0.5, 0.2))
        done('head', p, mirror=True)
        gem('head', (0, -0.56, 1.84), (0.045, 0.03, 0.045), HEAD)
        p = P('shoulders')  # massive pauldrons in two tiers
        dome(p, METAL, S + V(0.05, 0, 0.0), (0.33, 0.31, 0.2), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12)
        dome(p, ACCENT, S + V(0.17, 0, -0.11), (0.29, 0.28, 0.13), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=12)
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.17, 0, -0.17), 0.27, 0.28, 0.05, ua(), z_axis=V(0.6, 0, 1)); band(p, TRIM, S + V(0.04, 0, 0.1), 0.2, 0.21, 0.04, ua(), z_axis=V(0.45, 0, 1)); done('shoulders', p, mirror=True)
        p = P('shoulders', matte)  # a bristle of curved silver spikes
        for (x, y, z, d, L) in ((0.0, 0.0, 0.2, (0.15, 0, 1), 0.48), (0.08, 0.15, 0.15, (0.35, 0.6, 1), 0.36), (0.08, -0.15, 0.15, (0.35, -0.6, 1), 0.36), (0.22, 0.0, 0.1, (1, 0, 0.7), 0.34)):
            horn(p, SPIKE, S + V(x, y, z), d, L, 0.09, ua(), curl=(0.5, 0, 0), sides=7)
        done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.55, 1.27), 0.034, METAL, metal)
        p = P('chest')  # blue panels framed in gold
        box(p, ACCENT, (0, -0.335, 0.98), (0.15, 0.02, 0.2), CHEST, taper=0.7)
        box(p, TRIM, (0, -0.35, 1.16), (0.18, 0.02, 0.025), CHEST); box(p, TRIM, (0, -0.35, 0.8), (0.12, 0.02, 0.025), CHEST)
        done('chest', p)
        belt(TRIM, h=0.08, buckle=METAL_D, gem=True)
        p = P('chest')
        for x in (-0.18, 0.0, 0.18): box(p, METAL_D, (x, -0.31, 0.55), (0.08, 0.02, 0.11), HIPS, taper=0.8)
        done('chest', p)
        gauntlets(TRIM, 0.17, cuff_len=0.16, elbow=TRIM, spikes=3)
        both('legs', in_leg(0.24, 0.53), 0.018, METAL, metal)
        knees(TRIM, 0.13, spike_len=0.18, wing=METAL)
        sabatons(METAL, TRIM, toe=METAL_D, flare=0.16)

    # ═════════ 8 Sunward Oath (Lawbringer, the Paladin's Tier 1): gold and white plate, swept gold fins ═════════
    elif c == 8:
        closed_helm(METAL, top=2.12, cap=2.26, snout=0.03)
        p = P('head', matte); box(p, DARK, (0, -0.55, 1.68), (0.24, 0.025, 0.03), HEAD); box(p, DARK, (0, -0.55, 1.55), (0.03, 0.025, 0.11), HEAD); done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.86), 0.46, 0.53, 0.05, HEAD)
        tube(p, TRIM, [(0, -0.48, 1.86), (0, -0.4, 2.2), (0, -0.15, 2.4), (0, 0.15, 2.34)], [0.06, 0.06, 0.04, 0.0], HEAD, sides=4, squash=(0.4, 1))  # a raised brow ridge
        done('head', p)
        p = P('head')  # three swept gold fins on each side, like wings
        for j, (l, up) in enumerate(((0.7, 0.75), (0.58, 0.45), (0.46, 0.2))):
            tube(p, METAL, [(0.42, -0.06 + j * 0.06, 1.86 - j * 0.09), (0.54, 0.12 + j * 0.06, 2.0 + up * 0.3 - j * 0.05), (0.62, 0.34 + j * 0.04, 2.1 + up * 0.6)], [0.08, 0.065, 0.0], HEAD, sides=4, squash=(0.35, 1))
        done('head', p, mirror=True)
        gem('head', (0, -0.55, 1.88), (0.05, 0.03, 0.05), HEAD)
        p = P('shoulders')  # flared gold pauldrons, three plates sweeping up into fins
        dome(p, METAL, S + V(0.05, 0, 0.0), (0.3, 0.28, 0.17), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12)
        dome(p, METAL, S + V(0.16, 0, -0.1), (0.27, 0.26, 0.12), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=12)
        for j, y in enumerate((-0.12, 0.0, 0.12)):
            tube(p, METAL, [S + V(0.08, y, 0.1), S + V(0.22, y * 1.3, 0.3), S + V(0.3, y * 1.6, 0.48 - 0.08 * abs(j - 1))], [0.07, 0.05, 0.0], ua(), sides=4, squash=(1, 0.35))
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.16, 0, -0.16), 0.25, 0.26, 0.05, ua(), z_axis=V(0.6, 0, 1)); done('shoulders', p, mirror=True)
        sh('chest', 'Knight_Body', torso(0.55, 1.27), 0.034, METAL, metal)
        p = P('chest')  # white-steel panels down the front
        box(p, TRIM, (0, -0.335, 0.98), (0.13, 0.02, 0.21), CHEST, taper=0.6)
        box(p, METAL_D, (0, -0.35, 1.15), (0.17, 0.02, 0.025), CHEST)
        done('chest', p)
        gem('chest', (0, -0.36, 1.02), (0.05, 0.03, 0.06), CHEST)
        p = P('chest', matte); box(p, CLOTH, (0, -0.31, 0.5), (0.17, 0.015, 0.17), HIPS, taper=0.85); done('chest', p)  # a white loincloth
        belt(METAL, h=0.08, buckle=TRIM, gem=True)
        gauntlets(METAL, 0.17, cuff_len=0.16, elbow=TRIM)
        both('legs', in_leg(0.24, 0.53), 0.018, METAL, metal)
        knees(TRIM, 0.12, wing=METAL)
        sabatons(METAL, TRIM, toe=METAL, flare=0.16)

    return join_slots(objs, 'Plate')


def drop(c):  # the preview: his own helmet off under a helm, his spare weapons gone, no cape over the gambeson
    return ['Badge_Shield', 'Rectangle_Shield', 'Spike_Shield', '1H_Sword_Offhand', '2H_Sword', 'Knight_Helmet'] + (['Knight_Cape'] if c == 0 else [])


make_sets('plate', SRC, OUT, CLASSES, PAL, paint_atlas, build, drop)
