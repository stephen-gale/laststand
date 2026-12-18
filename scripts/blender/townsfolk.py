# The townsfolk in medieval clothes (Steve, 2026-12-18: "The NPCs need to look like they belong in this world. Give
# them medieval clothes"): the races' own figures (the Knight's body for the men, the Mage's for the women, as the
# heroes are drawn) dressed in our own low-poly, flat-painted clothes, as plate.py and cloth.py dress the heroes: shells
# of the body that keep its skin, and parts on one bone each, fitted to the race's bones (armourkit.fit).
#
#   men (Knight):   man      a townsman: a belted knee-length tunic, a collar, hose, boots, a soft cap
#                   worker   a labourer: an undyed tunic, sleeves rolled to the elbow, a leather apron, a headband
#                   cook     a cook: a pale tunic, a long white apron, a puffed cap
#                   elder    a brother or an old man: a long hooded robe, a rope belt, wide sleeves
#                   guard    the watch: mail, the town's blue tabard with a gold lion's stripe, a kettle helm, a sword
#   women (Mage):   goodwife a goodwife: a long plain dress, a linen apron, a kerchief over her hair
#                   woman    a townswoman: a full skirt, a laced bodice over a linen blouse
#                   lady     a lady: a long gown trimmed with gold, hanging sleeves, a circlet and a veil
#                   lass     a lass: a shorter skirt, a bodice, a shawl over her shoulders, a flower in her hair
#
#   python scripts/blender/townsfolk.py <figure.glb> <out dir> <race> <outfit> [outfit ...]
#
# <figure.glb> is the race's Knight (for the men) or Mage (for the women): mobs/knight/knight.glb and mobs/mage/mage.glb
# on the `models` branch for humans, mobs/knight_<race>, mobs/mage_<race> for the others. Writes, per outfit,
# <out>/folk_<outfit>_<race>.glb: the figure dressed, its adventuring gear gone, every clip kept (build-models keeps
# Idle and Walking_A), and <out>/folk_<outfit>_<race>.png, its clothes' atlas. Each race has its own colours.
import bpy, math, os, sys, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv
from armourkit import *

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT, RACE, OUTFITS = args[0], args[1], args[2], args[3:]
MEN = ('man', 'worker', 'cook', 'elder', 'guard')

# ── Colours ───────────────────────────────────────────────────────────────────────────────────────────────────────
# Dyes a medieval town could have: madder reds, woad blues, weld yellows, walnut browns, undyed linen and wool. Each
# race wears its own (dwarves russet and slate, gnomes brighter, the Nightwood Elves violet, teal and moss).
DYES = {
    'human':    dict(main=[0x7a4a2a, 0x3e5a8a, 0x6a7a3a, 0x8a2a24, 0x5a4a6a], second=[0x8a7a5a, 0x4a3a2a, 0x5a6a7a, 0x9a8a5a]),
    'dwarf':    dict(main=[0x8a3a20, 0x46586a, 0x6a4a2a, 0x7a6a3a], second=[0x5a4030, 0x3a3a3e, 0x8a7050, 0x6a2a1a]),
    'gnome':    dict(main=[0x3a7ab0, 0xc0702a, 0x7a3a8a, 0x4a8a5a], second=[0x5a4a3a, 0x2a4a6a, 0xa08a50, 0x6a2a4a]),
    'nightelf': dict(main=[0x5a3a8a, 0x2a6a6a, 0x4a6a3a, 0x7a2a5a], second=[0x3a2a4a, 0x2a3a4a, 0x6a5a7a, 0x3a4a2a]),
}
LINEN, WOOL_WHITE, LEATHER_C, LEATHER_D, ROPE, GOLD, IRON, MAIL_C, BLUE = 0xd8ccae, 0xece6d8, 0x7a5232, 0x4a3020, 0xa8905a, 0xd8a83c, 0x8a8c90, 0x8a8a8e, 0x2a4a9a


def palette(outfit):
    d = DYES.get(RACE, DYES['human'])
    k = sum(map(ord, outfit + RACE))  # (each outfit its own dyes, the same every build)
    return dict(main=d['main'][k % len(d['main'])], second=d['second'][(k // 3) % len(d['second'])], alt=d['main'][(k + 2) % len(d['main'])])


# Swatches (row, col) on the 8 x 4 atlas
MAIN, MAIN_D, SECOND, ALT, LIN, WHITE, LEATH, LEATH_D = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
SKIN, ROPE_S, GOLD_S, IRON_S, MAIL, TABARD, LACE, STRAW = (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)
DARK, FLOWER, HEM = (2, 0), (2, 1), (2, 2)


def skin_colour(rig):
    """The race's skin, read off the figure's own face (its head's texture at the front of the face)."""
    head = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('_Head'))
    me = head.data; uv = me.uv_layers.active.data
    img = next(n.image for n in head.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
    W, H = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(H, W, 4)
    target = V(0, -0.6, 1.45)  # (the cheek, a little below the eyes)
    best = min(me.polygons, key=lambda p: ((head.matrix_world @ p.center) - target).length if p.normal.y < -0.5 else 9)
    u = sum(uv[i].uv.x for i in best.loop_indices) / best.loop_total; v = sum(uv[i].uv.y for i in best.loop_indices) / best.loop_total
    c = px[min(H - 1, int(v * H)), min(W - 1, int(u * W)), :3]
    return c


def paint_atlas(p, skin):
    def shaded(c, lo=0.72, hi=1.08, rim=0.9):
        c = hexc(c) if isinstance(c, int) else np.asarray(c, dtype=np.float32)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.12 * np.clip((v - rim) / (1 - rim), 0, 1))
    def weave(c, lo=0.74, hi=1.06):  # cloth: a soft weave and a few darker folds running down it
        c = hexc(c)
        return lambda u, v: c[None, None] * (lo + (hi - lo) * v + 0.04 * np.sin(u * 70) ** 2 - 0.07 * np.clip(np.sin(u * math.pi * 6) - 0.6, 0, 1))
    K.paint(MAIN, weave(p['main']))
    K.paint(MAIN_D, weave(p['main'], 0.5, 0.75))
    K.paint(SECOND, weave(p['second']))
    K.paint(ALT, weave(p['alt']))
    K.paint(LIN, weave(LINEN, 0.8, 1.05))
    K.paint(WHITE, weave(WOOL_WHITE, 0.82, 1.02))
    K.paint(LEATH, shaded(LEATHER_C, 0.7, 1.1, 0.85))
    K.paint(LEATH_D, shaded(LEATHER_D, 0.7, 1.05))
    K.paint(SKIN, lambda u, v: np.asarray(skin, dtype=np.float32)[None, None] * (0.94 + 0.08 * v))
    r = hexc(ROPE)
    K.paint(ROPE_S, lambda u, v: r[None, None] * (0.7 + 0.35 * np.abs(np.sin((u * 6 + v * 2) * math.pi))))
    K.paint(GOLD_S, shaded(GOLD, 0.7, 1.25, 0.75))
    K.paint(IRON_S, shaded(IRON, 0.62, 1.2, 0.75))
    m = hexc(MAIL_C)
    def mail(u, v):
        x, y = u * 16, v * 12
        x2 = x + 0.5 * (np.floor(y) % 2)
        ring = np.clip(1 - np.abs(np.hypot(x2 % 1 - 0.5, y % 1 - 0.5) - 0.32) * 9, 0, 1)
        return m[None, None] * (0.45 + 0.3 * v + 0.5 * ring)
    K.paint(MAIL, mail)
    b, g = hexc(BLUE), hexc(GOLD)
    def tabard(u, v):  # the town's blue, a gold border, a gold stripe down the middle with a lion's crown on it
        x = np.abs(u - 0.5)
        on = (x > 0.43) | (v < 0.05) | (v > 0.95) | ((x < 0.06) & (v < 0.62)) | ((np.abs(v - 0.72) < 0.08) & (x < 0.16) & ((np.floor((u + 0.04) * 12.5) % 2 == 0) | (v < 0.72)))
        return np.where(on, g[None, None] * (0.85 + 0.25 * v), b[None, None] * (0.75 + 0.3 * v))
    K.paint(TABARD, tabard)
    d, li = hexc(LEATHER_D), hexc(LINEN)
    def lace(u, v):  # a bodice: dark cloth laced up the front with linen criss-crossing
        x = np.abs(u - 0.5)
        cross = (np.abs(((v * 7) % 1) - (x * 7) % 1) < 0.12) & (x < 0.07)
        mc = hexc(p['second'])
        return np.where(cross, li[None, None], mc[None, None] * (0.6 + 0.3 * v))
    K.paint(LACE, lace)
    s = hexc(0xd8b860)
    K.paint(STRAW, lambda u, v: s[None, None] * (0.72 + 0.3 * v + 0.12 * np.sin((u * 30 + v * 8) * math.pi) ** 2))
    K.paint(DARK, lambda u, v: hexc(0x2a2420)[None, None] * (0.8 + 0.25 * v))
    K.paint(FLOWER, shaded(0xe86a8a, 0.8, 1.2))
    a, mc = hexc(p['alt']), hexc(p['main'])
    K.paint(HEM, lambda u, v: np.where(np.abs(((u * 10) % 1) - 0.5) < 0.2, a[None, None], mc[None, None]) * (0.75 + 0.3 * v))


# ── The clothes ───────────────────────────────────────────────────────────────────────────────────────────────────
def skirt(p, sw, top, bottom, r_top, r_bot, ns=16, rings=4):
    """A skirt (a tunic's, a robe's, a dress's) from the waist down: hung from the hips at the top, each side swinging
    more with its own thigh further down, so it follows the stride."""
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
            k2 = (k + 1) % ns
            faces.append((rs[i][k], rs[i + 1][k], rs[i + 1][k2], rs[i][k2]))
            v0, v1 = 1 - i / rings, 1 - (i + 1) / rings
            fuv.append([swatch_uv(sw, k / ns, v0), swatch_uv(sw, k / ns, v1), swatch_uv(sw, (k + 1) / ns, v1), swatch_uv(sw, (k + 1) / ns, v0)])
    p.add(verts, faces, fuv, w)


def build(outfit, rig, mats):
    matte, metal = mats['matte'], mats['metal']
    man = outfit in MEN
    B = 'Knight' if man else 'Mage'
    objs = {s: [] for s in ('head', 'chest', 'arms', 'legs', 'feet')}
    def P(slot, m=None): return Part(f'Folk_{slot}_{len(objs[slot])}', m or matte)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))
    def sh(slot, src, keep, off, sw, axis='z', m=None):
        objs[slot].append(shell(src, keep, off, sw, m or matte, f'Folk_{slot}_{len(objs[slot])}', axis=axis))
    torso = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    in_arm = lambda lo, hi: (lambda q: lo <= abs(q.x) <= hi)
    in_leg = lambda lo, hi: (lambda q: lo <= q.z <= hi)
    hx, hy = (HELM_C if man else (0.0, -0.03))
    S = SHOULDER
    WAIST = 0.7 if not man else 0.68
    R = (0.32, 0.31) if man else (0.355, 0.345)   # (round the waist, clear of the body)

    def body(sw, lo=0.45, off=0.022, m=None): sh('chest', f'{B}_Body', torso(lo, 1.27), off, sw, m=m)
    def sleeves(sw, to=0.66, off=0.014, m=None):
        for n in (f'{B}_ArmLeft', f'{B}_ArmRight'): sh('arms', n, in_arm(0.0, to), off, sw, axis='x', m=m)
    def hands(frm=0.66, sw=SKIN):
        for n in (f'{B}_ArmLeft', f'{B}_ArmRight'): sh('arms', n, in_arm(frm, 0.99), 0.006, sw, axis='x')
    def cuffs(sw, r=0.1, at=0.64, long=0.05):
        p = P('arms'); tube(p, sw, [V(at - long, 0, 1.107), V(at, 0, 1.107)], [r * 0.9, r], la(), sides=10); done('arms', p, mirror=True)
    def hanging_sleeve(sw, at=0.62):  # a lady's sleeve: open at the wrist and hanging long below it
        p = P('arms'); tube(p, sw, [V(at - 0.12, 0, 1.107), V(at, 0, 1.11), V(at + 0.04, 0.02, 0.98), V(at + 0.02, 0.04, 0.82)], [0.09, 0.12, 0.1, 0.0], la(), sides=8, squash=(0.45, 1)); done('arms', p, mirror=True)
    def hose(sw):
        for n in (f'{B}_LegLeft', f'{B}_LegRight'): sh('legs', n, in_leg(0.2, 0.56), 0.01, sw)
    def boots(sw=LEATH, cuff=LEATH_D, high=0.24):
        for n in (f'{B}_LegLeft', f'{B}_LegRight'): sh('feet', n, in_leg(-1, high), 0.013, sw)
        if cuff:
            p = P('feet'); band(p, cuff, ANKLE + V(0, -0.02, high - 0.13), 0.115, 0.135, 0.045, ll()); done('feet', p, mirror=True)
    def belt(sw=LEATH_D, buckle=True, r=None, h=0.05, z=None):
        r = r or (R[0] + 0.015, R[1] + 0.015); z = z or WAIST
        p = P('chest'); band(p, sw, (0, 0.0, z), r[0], r[1], h, HIPS, ns=16); done('chest', p)
        if buckle: p = P('chest', metal); box(p, IRON_S, (0, -r[1] - 0.01, z), (0.04, 0.012, h * 0.7), HIPS); done('chest', p)
    def pouch(sw=LEATH, x=0.22):
        p = P('chest'); box(p, sw, (x, -0.22, WAIST - 0.09), (0.06, 0.035, 0.07), HIPS, taper=0.8); done('chest', p)
    def rope(z=None):
        z = z or WAIST
        p = P('chest'); band(p, ROPE_S, (0, 0.0, z), R[0] + 0.03, R[1] + 0.03, 0.035, HIPS, ns=16)
        tube(p, ROPE_S, [(0.14, -R[1] - 0.03, z), (0.17, -R[1] - 0.05, z - 0.2), (0.16, -R[1] - 0.05, z - 0.34)], [0.02, 0.018, 0.014], HIPS, sides=5)
        done('chest', p)
    def apron(sw, top=1.05, bottom=0.3, w=0.2, bib=True, front=None):
        y = -(front or (R[1] + 0.05))
        p = P('chest')
        box(p, sw, (0, y, (WAIST + bottom) / 2), (w, 0.012, (WAIST - bottom) / 2), HIPS)
        done('chest', p)
        if bib:
            p = P('chest'); box(p, sw, (0, -0.31 if man else -0.29, (WAIST + top) / 2 + 0.02), (w * 0.72, 0.012, (top - WAIST) / 2), {'chest': 0.6, 'spine': 0.4}); done('chest', p)
            p = P('chest')  # its strap round the neck
            tube(p, sw, [(0.1, -0.3, top), (0.17, -0.12, 1.27), (0.0, 0.12, 1.3), (-0.17, -0.12, 1.27), (-0.1, -0.3, top)], [0.02] * 5, CHEST, sides=4)
            done('chest', p)
    def collar(sw, z=1.27, r=(0.26, 0.27), h=0.06):
        p = P('chest'); band(p, sw, (0, 0.0, z), r[0], r[1], h, CHEST, ns=14); done('chest', p)
    def hood(sw, top=2.08, back=0.48, open_lo=1.38, open_hi=1.9, ns=12):
        rings = [(1.24, 0.38, 0.36, back), (1.4, 0.44, 0.42, back + 0.02), (1.58, 0.46, 0.49, back + 0.01), (1.78, 0.46, 0.5, back - 0.02),
                 (1.94, 0.4, 0.45, back - 0.06), (top - 0.04, 0.26, 0.29, back - 0.12)]
        p = P('head'); ring_stack(p, sw, hx, hy, rings, HEAD, ns=ns, cap=top + 0.05, cap_xy=(0, 0.16),
                                  skip=lambda k, i: (k in (0, 1, ns - 1) or (k in (2, ns - 2) and 1 <= i <= 2)) and open_lo <= rings[i][0] < open_hi)
        done('head', p)
        p = P('head'); dome(p, sw, (0, 0.03, 1.02), (0.44, 0.4, 0.32), CHEST, cover=0.6, ns=14, rings=3); done('head', p)  # (the hood's cowl on the shoulders)
    def kerchief(sw):  # a cloth close over her hair, tied at the nape
        rings = [(1.52, 0.43, 0.3, 0.44), (1.72, 0.445, 0.4, 0.46), (1.88, 0.41, 0.43, 0.43), (1.98, 0.3, 0.32, 0.33)]
        p = P('head'); ring_stack(p, sw, hx, hy, rings, HEAD, ns=12, cap=2.02, skip=lambda k, i: k in (0, 1, 11) and i == 0); done('head', p)
        p = P('head')
        for sx in (1, -1): tube(p, sw, [(0.06 * sx, 0.44, 1.56), (0.12 * sx, 0.52, 1.42), (0.1 * sx, 0.5, 1.3)], [0.05, 0.04, 0.0], HEAD, sides=4, squash=(1, 0.35))
        done('head', p)
    def felt_hat(sw, band_sw, z=1.86):  # a felt hat with a peaked crown, its brim turned up behind, a feather in it
        p = P('head'); ring_stack(p, sw, hx, hy, [(z, 0.45, 0.5, 0.45), (z + 0.14, 0.42, 0.44, 0.42), (z + 0.28, 0.26, 0.26, 0.3)], HEAD, ns=12, cap=z + 0.4, cap_xy=(0, 0.14))
        done('head', p)
        p = P('head'); ring_stack(p, sw, hx, hy, [(z - 0.01, 0.46, 0.51, 0.46), (z + 0.01, 0.6, 0.72, 0.56), (z + 0.08, 0.64, 0.66, 0.6)], HEAD, ns=12,
                                  skip=lambda k, i: i == 1 and k in (0, 1, 11)); done('head', p)
        p = P('head'); band(p, band_sw, (hx, hy, z + 0.05), 0.44, 0.49, 0.05, HEAD); done('head', p)
        p = P('head'); tube(p, FLOWER if band_sw == FLOWER else WHITE, [(0.4, hy + 0.05, z + 0.08), (0.48, hy + 0.2, z + 0.3), (0.44, hy + 0.42, z + 0.42)], [0.035, 0.05, 0.0], HEAD, sides=4, squash=(0.3, 1)); done('head', p)
    def brim(p, sw, z, inner, outer, droop=0.04, ns=14):  # a flat brim: a ring of cloth or iron from the crown out
        ring_stack(p, sw, hx, hy, [(z - droop, outer[0], outer[1], outer[0]), (z, inner[0], inner[1], inner[0])], HEAD, ns=ns)
        ring_stack(p, sw, hx, hy, [(z - droop - 0.015, outer[0], outer[1], outer[0]), (z - 0.015, inner[0], inner[1], inner[0])], HEAD, ns=ns)
    def straw_hat(z=1.95):
        p = P('head'); dome(p, STRAW, (hx, hy, z), (0.42, 0.46, 0.24), HEAD, cover=0.5, ns=12, rings=3)
        brim(p, STRAW, z - 0.02, (0.42, 0.46), (0.76, 0.8), droop=0.06)
        band(p, LEATH_D, (hx, hy, z + 0.03), 0.43, 0.47, 0.05, HEAD, ns=12)
        done('head', p)
    def puffed_cap(sw=WHITE, z=1.92):
        p = P('head'); band(p, sw, (hx, hy, z), 0.44, 0.48, 0.1, HEAD, ns=12)
        ball(p, sw, (hx + 0.05, hy + 0.02, z + 0.16), (0.48, 0.5, 0.22), HEAD, rings=4, sides=10); done('head', p)
    def kettle_helm():
        p = P('head', metal)
        ring_stack(p, IRON_S, hx, hy, [(1.84, 0.46, 0.5, 0.45), (1.98, 0.44, 0.48, 0.43), (2.1, 0.34, 0.37, 0.33), (2.17, 0.18, 0.2, 0.18)], HEAD, cap=2.2)
        brim(p, IRON_S, 1.85, (0.46, 0.5), (0.66, 0.7), droop=0.08)
        done('head', p)
        p = P('head'); ring_stack(p, MAIL, hx, hy, [(1.24, 0.4, 0.4, 0.42), (1.4, 0.45, 0.46, 0.46), (1.6, 0.46, 0.5, 0.46), (1.84, 0.45, 0.5, 0.45)], HEAD,
                                  skip=lambda k, i: k in (0, 1, 11) and i >= 1); done('head', p)
    def circlet_veil(sw):
        p = P('head', metal); band(p, GOLD_S, (hx, hy - 0.02, 1.78), 0.44, 0.48, 0.04, HEAD, ns=14); done('head', p)
        p = P('head')  # the veil, from the crown of her head down her back
        ring_stack(p, sw, hx, hy + 0.02, [(1.2, 0.44, 0.3, 0.52), (1.5, 0.47, 0.36, 0.52), (1.8, 0.47, 0.42, 0.5), (1.96, 0.4, 0.4, 0.42)], HEAD, ns=12, cap=2.04,
                   skip=lambda k, i: (k in (0, 1, 2, 3, 9, 10, 11) and i < 2) or (k in (0, 1, 11) and i == 2))
        done('head', p)
    def headband(sw):
        p = P('head'); band(p, sw, (hx, hy, 1.82), 0.45, 0.5, 0.06, HEAD, ns=12); done('head', p)
    def flower():
        p = P('head'); ball(p, FLOWER, (0.36, hy - 0.22, 1.82), (0.07, 0.04, 0.07), HEAD, rings=3, sides=6); done('head', p)
    def shawl(sw):
        p = P('chest'); dome(p, sw, (0, 0.02, 1.08), (0.42, 0.36, 0.3), CHEST, cover=0.62, ns=14, rings=3); done('chest', p)
        p = P('chest'); tube(p, sw, [(0, -0.34, 1.06), (0.0, -0.36, 0.9), (0.02, -0.35, 0.78)], [0.06, 0.05, 0.0], CHEST, sides=5, squash=(1, 0.4)); done('chest', p)

    # ═════════ the men ═════════
    if outfit == 'man':
        body(MAIN); p = P('chest'); skirt(p, MAIN, WAIST + 0.02, 0.36, R, (0.36, 0.35)); done('chest', p)
        p = P('chest'); skirt(p, MAIN_D, 0.4, 0.36, (0.355, 0.345), (0.36, 0.35), rings=1); done('chest', p)  # (the hem)
        collar(SECOND); belt(); pouch()
        sleeves(MAIN); cuffs(SECOND, 0.095, 0.66, 0.04); hands()
        hose(SECOND); boots()
        felt_hat(ALT, SECOND)
    elif outfit == 'worker':
        body(LIN); p = P('chest'); skirt(p, LIN, WAIST + 0.02, 0.38, R, (0.35, 0.34)); done('chest', p)
        apron(LEATH, top=1.08, bottom=0.32, w=0.21); belt(LEATH_D, buckle=False, h=0.04)
        sleeves(LIN, to=0.46); cuffs(LIN, 0.1, 0.47, 0.05); hands(0.46)
        hose(MAIN_D); boots(cuff=LEATH)
        straw_hat()
    elif outfit == 'cook':
        body(LIN); p = P('chest'); skirt(p, LIN, WAIST + 0.02, 0.36, R, (0.35, 0.34)); done('chest', p)
        apron(WHITE, top=1.1, bottom=0.2, w=0.24); belt(SECOND, buckle=False, h=0.04)
        sleeves(LIN, to=0.52); cuffs(LIN, 0.1, 0.53, 0.05); hands(0.52)
        hose(MAIN); boots(LEATH_D, cuff=None)
        puffed_cap()
    elif outfit == 'elder':
        body(MAIN, lo=0.45); p = P('chest'); skirt(p, MAIN, WAIST + 0.02, 0.1, R, (0.4, 0.38)); done('chest', p)
        rope()
        sleeves(MAIN, to=0.64); cuffs(MAIN, 0.13, 0.7, 0.12); hands(0.64)
        hose(MAIN_D); boots(DARK, cuff=None)
        hood(MAIN)
    elif outfit == 'guard':
        body(MAIL, m=metal); p = P('chest', metal); skirt(p, MAIL, WAIST + 0.02, 0.38, R, (0.35, 0.34)); done('chest', p)
        p = P('chest')  # the tabard, front and back, to above the knee
        box(p, TABARD, (0, -0.345, 0.76), (0.2, 0.012, 0.44), {'chest': 0.5, 'spine': 0.5})
        box(p, TABARD, (0, 0.345, 0.76), (0.2, 0.012, 0.44), {'chest': 0.5, 'spine': 0.5})
        done('chest', p)
        belt(LEATH_D, r=(0.37, 0.37), h=0.06)
        p = P('chest', metal)  # small iron caps on the shoulders
        dome(p, IRON_S, S + V(0.02, 0, -0.05), (0.17, 0.16, 0.09), ua(), cover=0.5, axis=V(0.35, 0, 1)); done('chest', p, mirror=True)
        sleeves(MAIL, to=0.62, m=metal); hands(0.62, LEATH)
        cuffs(LEATH, 0.11, 0.72, 0.1)
        hose(SECOND); boots(LEATH_D, cuff=LEATH, high=0.28)
        kettle_helm()

    # ═════════ the women ═════════
    elif outfit == 'goodwife':
        body(MAIN, lo=0.6); p = P('chest'); skirt(p, MAIN, WAIST, 0.12, R, (0.4, 0.38)); done('chest', p)
        apron(LIN, top=1.02, bottom=0.22, w=0.22, front=0.4)
        belt(LIN, buckle=False, h=0.04)
        sleeves(MAIN, to=0.62); hands(0.62)
        boots(DARK, cuff=None)
        kerchief(LIN)
    elif outfit == 'woman':
        body(LIN, lo=0.6)
        sh('chest', f'{B}_Body', torso(0.62, 1.08), 0.032, LACE)  # (the bodice over the blouse)
        p = P('chest'); skirt(p, MAIN, WAIST, 0.12, R, (0.42, 0.4)); done('chest', p)
        p = P('chest'); skirt(p, HEM, 0.2, 0.12, (0.42, 0.4), (0.43, 0.41), rings=1); done('chest', p)
        sleeves(LIN, to=0.6); cuffs(LIN, 0.1, 0.6, 0.05); hands(0.6)
        boots(LEATH_D, cuff=None)
    elif outfit == 'lady':
        body(MAIN, lo=0.6); p = P('chest'); skirt(p, MAIN, WAIST, 0.1, R, (0.44, 0.42)); done('chest', p)
        p = P('chest'); skirt(p, GOLD_S, 0.15, 0.1, (0.44, 0.42), (0.45, 0.43), rings=1); done('chest', p)
        belt(GOLD_S, buckle=False, h=0.035)
        p = P('chest'); tube(p, GOLD_S, [(0, -0.37, WAIST - 0.02), (0.01, -0.4, 0.45), (0.0, -0.44, 0.26)], [0.018, 0.016, 0.012], HIPS, sides=4); done('chest', p)  # (its long end)
        collar(GOLD_S, z=1.25, r=(0.25, 0.26), h=0.04)
        sleeves(MAIN, to=0.6); hanging_sleeve(MAIN, 0.6); hands(0.6)
        boots(DARK, cuff=None)
        circlet_veil(WHITE)
    elif outfit == 'lass':
        body(LIN, lo=0.6)
        sh('chest', f'{B}_Body', torso(0.62, 1.05), 0.032, LACE)
        p = P('chest'); skirt(p, MAIN, WAIST, 0.2, R, (0.4, 0.38)); done('chest', p)
        sleeves(LIN, to=0.56); hands(0.56)
        hose(SECOND); boots(LEATH, cuff=LEATH_D, high=0.26)
        shawl(ALT); flower()
    else:
        raise SystemExit(f'no outfit {outfit}')
    if not man:  # (her own belt and pouches would poke through the skirt: the body under it goes)
        import bmesh
        b = bpy.data.objects[f'{B}_Body']; bm = bmesh.new(); bm.from_mesh(b.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if to_ref(b.matrix_world @ f.calc_center_median()).z < 0.8], context='FACES')
        bm.to_mesh(b.data); bm.free()
    return join_slots(objs, 'Folk')


# What the figure loses: its weapons, shields and books, its helmet or hat, its cape (the guard keeps a sword).
GEAR = ['1H_Sword', '1H_Sword_Offhand', '2H_Sword', 'Badge_Shield', 'Rectangle_Shield', 'Round_Shield', 'Spike_Shield',
        '1H_Wand', '2H_Staff', 'Spellbook', 'Spellbook_open', 'Knight_Helmet', 'Mage_Hat', 'Knight_Cape', 'Mage_Cape']

os.makedirs(OUT, exist_ok=True)
for outfit in OUTFITS:
    rig = load(SRC)
    BONES.clear(); BONES.update({b.name: rig.matrix_world @ b.head_local for b in rig.data.bones})
    FIT.clear(); FIT.update({'bend': {}, 'helm': [1.0, 0.0, 0.0]}, **(json.loads(rig['fit']) if 'fit' in rig else {}))
    skin = skin_colour(rig)
    name = f'folk_{outfit}_{RACE}'
    img = bpy.data.images.new(name, 512, 256)
    K.setup(rig, img, None)
    paint_atlas(palette(outfit), skin)
    K.save(name, f'{OUT}/{name}.png')
    img = bpy.data.images.load(f'{OUT}/{name}.png'); img.pack()
    mats = {'metal': material(f'{name}_metal', img, 0.5, 0.42), 'matte': material(name, img, 0.0, 0.9)}
    K.mat = mats['matte']
    pieces = build(outfit, rig, mats)
    rig.data.pose_position = 'POSE'
    for n in GEAR:
        if outfit == 'guard' and n == '1H_Sword': continue
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    print(f'FOLK {name} triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces))
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('EXPORTED', name)
