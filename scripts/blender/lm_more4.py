# The zones' vanilla flavours (Steve, 2026-12-14): the desert as Silithus (silithid hive spikes and arches, a hive
# mound, a Twilight's Hammer camp), the wild plains' highlands as Arathi and the Hinterlands (dry-stone walls, grassy
# knolls, a ruined keep, a ring of standing stones, troll terraces), the red canyons' Desolace (a kodo graveyard), and
# The Highbough Wilds as Feralas (giant ancient trees, an elven ruin).
#
#   python scripts/blender/lm_more4.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)
CHITIN = Paint('#7a4a22', top='#c08040', dark=0.45, blotch=0.4, var='#8a5a2a', freq=1.2, smooth=True)
CHITIN_D = Paint('#4a2a18', top='#7a4a28', dark=0.5, blotch=0.35, smooth=True)
HIVEMAT = Paint('#5a2a3a', top='#8a4a5a', dark=0.6, blotch=0.45, var='#7a3a2a', freq=1.8)
SAC = Paint('#c89a50', dark=0.8, glow=('#e0a040', 0.5))
SAND = Paint('#b8904e', top='#d8b070', dark=0.6, blotch=0.3, smooth=True)
TWI = Paint('#2a2030', top='#3e3048', dark=0.5, blotch=0.35, var='#3a2040')
TWI_CLOTH = Paint('#4a2048', top='#6a3060', dark=0.5, blotch=0.35, var='#2a1a3a')
TWI_GLOW = Paint('#c070ff', dark=1.0, glow=('#a050ff', 2.0))
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3)
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
BONE_G = Paint('#9a9890', top='#d8d6cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#8a8a84')  # (Desolace's, bleached grey)
STONE = Paint('#6a6a64', top='#94928a', dark=0.45, blotch=0.35, var='#5a6250', freq=0.7)
STONE_D = Paint('#55554e', top='#7a7a70', dark=0.45, blotch=0.35, var='#4a5444', freq=0.7)
MOSS = Paint('#4a6a2e', top='#6a8a3a', dark=0.6, blotch=0.4, smooth=True)
GRASS = Paint('#5a7a30', top='#7a9a40', dark=0.55, blotch=0.35, var='#6a7a34', smooth=True)
EARTH = Paint('#4a3a28', top='#5e4a34', dark=0.5, blotch=0.4)
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35)
BANNER = Paint('#2a3a6a', top='#3a4e88', dark=0.6, blotch=0.3)
RUNE_B = Paint('#80c8ff', dark=1.0, glow=('#60b0ff', 1.6))
TROLLSTONE = Paint('#6a7058', top='#8e9474', dark=0.45, blotch=0.4, var='#5a6a44', freq=0.6)
BARK = Paint('#4a3a2a', top='#6a5440', dark=0.5, blotch=0.4, var='#3a4a2a', smooth=True)
LEAF = Paint('#2a5a22', top='#3e7a2a', dark=0.5, blotch=0.4, var='#4a6a1e')
LEAF_D = Paint('#204a1c', top='#2e6224', dark=0.5, blotch=0.4, var='#3a5a1a')
LEAF_N = Paint('#2a5a22', top='#3e7a2a', dark=0.5, blotch=0.4, var='#4a6a1e', refine=False)
LEAF_DN = Paint('#204a1c', top='#2e6224', dark=0.5, blotch=0.4, var='#3a5a1a', refine=False)
ELFSTONE = Paint('#a8b0a0', top='#d0d8c8', dark=0.45, blotch=0.3, var='#8a9a80', freq=0.7)
FLAME = Paint('#ffcf70', dark=1.0, glow=('#ffb040', 2.0))

def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)

def ribbed(k, pts, radii, paint, rings=True, ring_paint=None, n=8):
    """A silithid limb or rib: a tube with a raised ring at every joint."""
    k.tube(pts, radii, paint, n=n)
    if rings:
        for p, q, r in zip(pts[1:-1], pts[2:], radii[1:-1]):
            d = (Vector(q) - Vector(p)).normalized()
            rot = d.to_track_quat('Z', 'Y').to_euler()
            k.cyl(r * 1.25, r * 1.25, r * 0.5, Vector(p) - d * r * 0.25, rot=tuple(math.degrees(x) for x in rot), n=n, paint=ring_paint or CHITIN_D)

# ---------------------------------------------------------------- Silithus
def hive_spike():
    """A hive spike: a ribbed chitin horn curving up out of the sand (scenery: drawn at several sizes)."""
    k = Kit('lm_hive_spike', seed=401)
    pts = [(0, 0, -0.2), (0.1, 0, 1.0), (0.4, 0, 2.0), (0.9, 0, 2.8), (1.6, 0, 3.3)]
    ribbed(k, pts, [0.45, 0.38, 0.3, 0.2, 0.02], CHITIN)
    k.ball(0.8, (0, 0, 0), scale=(1.2, 1.2, 0.35), paint=SAND, sub=2)
    k.export(OUT)

def hive_arch():
    """A hive arch: a great ribbed claw of chitin bowed over the sand, spines along its back."""
    k = Kit('lm_hive_arch', seed=402)
    pts = [(-3.2, 0, -0.3)] + [(-3.2 * math.cos(t), 0, 4.4 * math.sin(t)) for t in [i / 8 * math.pi for i in range(1, 8)]] + [(3.0, 0, -0.3)]
    rad = [0.55, 0.5, 0.45, 0.4, 0.38, 0.36, 0.34, 0.3, 0.26]
    ribbed(k, pts, rad, CHITIN)
    for i in range(2, 7):
        p = Vector(pts[i]); out = Vector((p.x, 0, p.z)).normalized()
        k.cyl(0.14, 0.0, 0.8, p + out * 0.3, rot=(0, math.degrees(math.atan2(out.x, out.z)), 0), n=5, paint=CHITIN_D)
    for x in (-3.2, 3.0): k.ball(0.9, (x, 0, 0), scale=(1.2, 1.2, 0.4), paint=SAND, sub=2)
    k.export(OUT)

def hive():
    """A silithid hive mound (Hive'Ashi): a ribbed dome of hardened resin and chitin sunk in a mat of fleshy hive, a dark
    maw in its front, great ribbed arches bowed over it, egg sacs glowing, spikes round it."""
    k = Kit('lm_hive', seed=403)
    k.cyl(6.0, 5.4, 0.15, (0, 0, -0.08), n=20, paint=HIVEMAT, jitter=0.15)
    k.ball(3.6, (0, 0.8, -0.4), scale=(1.15, 1, 0.75), paint=Paint('#8a5a2a', top='#b07a3a', dark=0.45, blotch=0.45, var='#6a3a3a', freq=1.4), sub=2, jitter=0.18)
    for i in range(6):
        a = i / 6 * math.pi
        k.tube([(math.cos(a) * 4.2, 0.8 + math.sin(a) * 0.2, 0.2), (math.cos(a) * 3.8, 0.8, 1.6), (math.cos(a) * 2.6, 0.8, 2.6), (math.cos(a) * 0.9, 0.8, 3.0)], [0.25, 0.25, 0.22, 0.15], CHITIN_D, n=6)
    k.box((2.0, 1.6, 2.2), (0, -2.5, 0), paint=DARK, taper=0.55)
    k.tube([(-1.3, -2.7, 0), (-1.2, -3.0, 1.4), (0, -3.2, 2.3), (1.2, -3.0, 1.4), (1.3, -2.7, 0)], [0.35, 0.32, 0.3, 0.32, 0.35], CHITIN, n=7)
    for a, span, h, tilt in ((0.4, 5.2, 6.2, 18), (2.4, 4.6, 5.4, -22), (1.4, 5.8, 7.0, 4)):
        pts = [(-span * math.cos(t), 0, h * math.sin(t)) for t in [i / 8 * math.pi for i in range(9)]]
        s0 = k.mark()
        ribbed(k, pts, [0.5, 0.48, 0.44, 0.4, 0.38, 0.4, 0.44, 0.48, 0.5], CHITIN)
        k.group(s0, (0, 0.8, -0.3), (tilt, 0, math.degrees(a) * 40 % 180))
    for i in range(8):
        a = k.r.random() * math.tau; d = 4.2 + k.r.random() * 1.4
        k.ball(0.35, at(a, d, 0.25), scale=(1, 1, 1.3), paint=SAC, sub=2)
    for i in range(7):
        a = i / 7 * math.tau + 0.2; d = 5.6
        ribbed(k, [at(a, d, -0.2), at(a, d + 0.2, 1.2), at(a + 0.08, d + 0.7, 2.2)], [0.3, 0.2, 0.02], CHITIN, rings=False, n=6)
    k.export(OUT)

def twilight_camp():
    """A Twilight's Hammer camp: dark tents stretched on spiked iron frames, a glyph-cut obelisk glowing violet, a brazier of
    violet fire, a table of scrolls and crates."""
    k = Kit('lm_twilight_camp', seed=404)
    for a, d in ((math.pi * 0.25, 4.0), (math.pi * 0.75, 4.0), (math.pi * 1.5 + 0.3, 4.4)):
        s0 = k.mark()
        k.cyl(2.0, 0.08, 2.8, (0, 0, 0), rot=(0, 0, 45), n=4, paint=TWI_CLOTH, jitter=0.04)
        k.box((0.9, 0.1, 1.3), (0, -1.38, 0), paint=DARK, taper=0.3)
        for c in range(4):
            q = c / 4 * math.tau + math.pi / 4
            k.tube([at(q, 1.45, 0), at(q, 1.2, 1.0), at(q, 0.3, 2.6), at(q, 0.1, 3.3), at(q, 0.5, 3.7)], [0.08, 0.07, 0.06, 0.05, 0.01], IRON, n=5)
        k.group(s0, at(a, d), (0, 0, math.degrees(a) + 90))
    k.box((0.9, 0.9, 0.4), (0, 0.4, 0), paint=TWI)
    k.box((0.6, 0.6, 3.4), (0, 0.4, 0.4), paint=TWI, taper=0.45)
    for z in (1.0, 1.7, 2.4): k.box((0.3, 0.04, 0.35), (0, 0.08 + z * 0.03, z), paint=TWI_GLOW)
    k.cyl(0.1, 0.0, 0.5, (0, 0.4, 3.8), n=4, paint=TWI_GLOW)
    k.cyl(0.4, 0.3, 0.8, (1.6, -1.4, 0), n=6, paint=IRON); k.cyl(0.5, 0.5, 0.15, (1.6, -1.4, 0.8), n=6, paint=IRON)
    k.cyl(0.38, 0.0, 0.9, (1.6, -1.4, 0.95), n=6, paint=TWI_GLOW)
    k.box((1.4, 0.7, 0.08), (-1.7, -1.2, 0.8), paint=WOOD_D)
    for x in (-2.2, -1.2):
        for y in (-1.45, -0.95): k.box((0.08, 0.08, 0.8), (x, y, 0), paint=WOOD_D)
    k.box((0.4, 0.3, 0.05), (-1.8, -1.2, 0.88), paint=Paint('#d8c8a0', dark=0.8))
    for x, y in ((-3.0, -0.2), (-2.8, 0.6)): k.box((0.7, 0.7, 0.6), (x, y, 0), rot=(0, 0, 20), paint=Paint('#4a3a2a', top='#6a5440', dark=0.5))
    k.export(OUT)

# ---------------------------------------------------------------- the highlands (wild plains)
def drystone():
    """A run of dry-stone wall, 4 m: rough grey stones laid without mortar, mossy on top, a stone fallen out."""
    k = Kit('lm_drystone', seed=405)
    for row in range(3):
        x = -2.0 + (row % 2) * 0.25
        while x < 1.9:
            w = 0.45 + k.r.random() * 0.35
            k.box((w, 0.6 - row * 0.08, 0.32), (x + w / 2, k.r.uniform(-0.04, 0.04), row * 0.3), rot=(k.r.uniform(-4, 4), k.r.uniform(-4, 4), k.r.uniform(-6, 6)), paint=STONE, jitter=0.03)
            x += w + 0.03
    k.box((4.0, 0.42, 0.12), (0, 0, 0.9), paint=MOSS, jitter=0.03)
    k.box((0.5, 0.4, 0.3), (0.8, -0.6, 0), rot=(10, 20, 30), paint=STONE)
    k.export(OUT)

def hillock():
    """A grassy knoll (the highlands' rolling ground): a low green mound with a grey crag breaking out of its side."""
    k = Kit('lm_hillock', seed=406)
    k.ball(3.4, (0, 0, -1.2), scale=(1.3, 1.0, 0.7), paint=GRASS, sub=3, jitter=0.15)
    k.rock(1.5, (1.2, -0.8, 0.5), scale=(1.2, 0.9, 1.0), paint=STONE, sink=0.35)
    k.rock(0.9, (2.4, -0.2, 0.1), scale=(1, 1, 0.8), paint=STONE)
    k.export(OUT)

def highkeep():
    """A ruined highland keep (Stromgarde, Thoradin's Wall): a square tower broken off at the top, curtain walls running
    from it fallen to stumps, a gate arch standing alone, a torn blue banner, rubble and dressed stones strewn."""
    k = Kit('lm_highkeep', seed=407)
    T = (0, 2.0)
    k.box((4.0, 4.0, 6.5), (T[0], T[1], 0), paint=STONE, jitter=0.04)
    for i, x in enumerate((-1.5, -0.5, 0.5, 1.5)):
        if i == 2: continue
        k.box((0.7, 0.7, 0.7 + (i % 2) * 0.5), (x, T[1] - 1.65, 6.5), paint=STONE)
        k.box((0.7, 0.7, 0.9), (x, T[1] + 1.65, 6.5), paint=STONE)
    k.box((4.4, 4.4, 0.3), (T[0], T[1], 5.6), paint=STONE_D)
    k.box((1.2, 0.1, 2.2), (0, T[1] - 2.02, 0), paint=DARK)
    for z in (3.0, 4.6): k.box((0.3, 0.1, 0.8), (1.0, T[1] - 2.02, z), paint=DARK)
    k.plane((0.9, 2.2), (-1.2, T[1] - 2.06, 4.0), rot=(90, 0, 0), paint=BANNER, sub=2, jitter=0.06)
    for s in (-1, 1):
        for j in range(4):
            h = 2.6 - j * 0.6 - k.r.random() * 0.4
            k.box((1.6, 1.0, max(0.5, h)), (s * (3.0 + j * 1.6), T[1] - 0.4, 0), paint=STONE, jitter=0.05)
    for s in (-1, 1): k.box((1.0, 1.2, 3.6), (s * 1.6, -4.5, 0), paint=STONE)
    k.box((4.2, 1.2, 0.9), (0, -4.5, 3.6), paint=STONE)
    for i in range(10):
        a = k.r.random() * math.tau; d = 3 + k.r.random() * 4
        k.box((0.6 + k.r.random() * 0.5, 0.5, 0.4), at(a, d), rot=(k.r.uniform(-15, 15), k.r.uniform(-15, 15), k.r.random() * 90), paint=STONE)
    k.export(OUT)

def stone_circle():
    """A ring of standing stones on a hilltop (the Circle of East Binding): tall grey stones, two pairs capped with lintels,
    a flat altar stone in the middle cut with glowing runes."""
    k = Kit('lm_stone_circle', seed=408)
    k.ball(5.0, (0, 0, -2.6), scale=(1, 1, 0.6), paint=GRASS, sub=3, jitter=0.1)
    tops = []
    for i in range(9):
        a = i / 9 * math.tau + 0.2
        x, y, _ = at(a, 4.0); h = 2.8 + (i % 3) * 0.4; z = 0.25 - (16 - 16) * 0
        k.box((0.9, 0.6, h), (x, y, 0), rot=(k.r.uniform(-5, 5), k.r.uniform(-5, 5), math.degrees(a) + 90), paint=STONE, taper=0.85, jitter=0.05)
        tops.append((x, y, h, a))
    for i in (0, 4):
        x1, y1, h1, a1 = tops[i]; x2, y2, h2, a2 = tops[i + 1]
        k.box((math.hypot(x2 - x1, y2 - y1) + 1.0, 0.7, 0.55), ((x1 + x2) / 2, (y1 + y2) / 2, min(h1, h2) - 0.1), rot=(0, 0, math.degrees(math.atan2(y2 - y1, x2 - x1))), paint=STONE_D)
    k.box((1.8, 1.1, 0.7), (0, 0, 0.2), paint=STONE_D)
    for x in (-0.5, 0, 0.5): k.box((0.25, 0.6, 0.04), (x, 0, 0.9), paint=RUNE_B)
    k.export(OUT)

def troll_terrace():
    """Highland troll ruins (the Hinterlands: Jintha'Alor, Shadra'Alor): stepped terraces of mossy green-grey stone up a
    rise, a stair up the middle, a great troll head carved in the top wall, broken pillars, a fire bowl at the top."""
    k = Kit('lm_troll_terrace', seed=409)
    for i, (w, d, h) in enumerate(((10, 7, 0.9), (8, 5.4, 0.9), (6, 3.8, 0.9))):
        k.box((w, d, h), (0, 0.6 * i, h * i), paint=TROLLSTONE, jitter=0.05)
        k.box((w + 0.1, 0.3, 0.2), (0, 0.6 * i - d / 2, h * (i + 1) - 0.1), paint=MOSS)
    for j in range(8):
        k.box((1.8, 0.45, 0.34 * (j + 1)), (0, -3.7 + j * 0.42, 0), paint=TROLLSTONE)
    k.box((4.0, 1.2, 2.6), (0, 2.4, 2.7), paint=TROLLSTONE)
    k.box((1.8, 0.6, 1.0), (0, 1.6, 3.9), paint=TROLLSTONE, taper=0.7)
    for s in (-1, 1):
        k.box((0.6, 0.15, 0.35), (s * 0.55, 1.75, 4.5), paint=DARK)
        k.tube([(s * 0.5, 1.7, 3.5), (s * 0.8, 1.3, 3.5), (s * 0.95, 1.1, 4.1)], [0.14, 0.1, 0.01], Paint('#d8d0b0', dark=0.6), n=5)
        k.box((1.2, 1.0, 3.2), (s * 1.9, 2.4, 2.7), paint=TROLLSTONE, taper=0.5)
    for x, y, h in ((-4.3, -2.6, 2.2), (4.3, -2.6, 1.4), (-3.6, 1.8, 2.6), (3.8, 1.6, 1.0)):
        k.cyl(0.4, 0.38, h, (x, y, 0.9 if y > 0 else 0), n=8, paint=TROLLSTONE)
    k.cyl(0.6, 0.4, 0.5, (2.2, 1.6, 2.7), n=8, paint=STONE_D); k.cyl(0.45, 0.0, 0.9, (2.2, 1.6, 3.2), n=6, paint=FLAME)
    k.export(OUT)

# ---------------------------------------------------------------- Desolace
def kodo_graveyard():
    """The kodos' graveyard: the great beasts come here to die, their skeletons bleached grey, heaped among the stones, a
    skull as big as a cart, its horns and tusks, ribs arching out of the dust."""
    k = Kit('lm_kodo_graveyard', seed=410)
    def kodo(o, yaw, scale, sunk):
        s0 = k.mark()
        spine = [Vector((-3.6 + t * 0.9, 0, 2.2 + math.sin(t / 8 * math.pi) * 0.6 - sunk)) for t in range(9)]
        k.tube(spine, [0.25] * 9, BONE_G, n=6)
        for p in spine[2:8]:
            for s in (-1, 1):
                k.tube([p, p + Vector((0.15, s * 1.3, -0.3)), p + Vector((0.2, s * 1.6, -1.3)), p + Vector((0.25, s * 1.2, -2.2))], [0.12, 0.11, 0.09, 0.06], BONE_G, n=4)
        h = spine[0] + Vector((-1.0, 0, -0.6))
        k.ball(1.2, h, scale=(1.4, 1.1, 0.85), paint=BONE_G)
        k.box((1.8, 1.5, 0.9), h + Vector((-1.6, 0, -0.75)), paint=BONE_G, taper=0.75)
        for s in (-1, 1):
            k.tube([h + Vector((0.2, s * 0.6, 0.5)), h + Vector((0.4, s * 1.4, 1.1)), h + Vector((-0.2, s * 1.9, 1.6))], [0.2, 0.13, 0.02], BONE_G, n=5)
            k.ball(0.18, h + Vector((-0.4, s * 0.55, 0.25)), paint=DARK)
            k.tube([h + Vector((-1.6, s * 0.3, -0.7)), h + Vector((-2.2, s * 0.5, -0.5)), h + Vector((-2.4, s * 0.55, 0.0))], [0.12, 0.09, 0.02], BONE_G, n=4)
        k.group(s0, o, (0, 0, yaw), scale)
    kodo((0.5, 0.5, 0), 20, 1.0, 0.4)
    kodo((-3.2, -2.8, 0), 150, 0.75, 0.9)
    for i in range(12):
        a = k.r.random() * math.tau; d = 2 + k.r.random() * 4.5
        p = Vector(at(a, d, 0.15)); k.tube([p, p + Vector((k.r.uniform(-1, 1), k.r.uniform(-1, 1), 0.2))], 0.1, BONE_G, n=4)
    for a, r in ((1.0, 1.2), (2.6, 0.9), (4.4, 1.4), (5.6, 1.0)): k.rock(r, at(a, 5.4), paint=Paint('#6a6a68', top='#8c8a86', dark=0.45, blotch=0.35))
    k.export(OUT)

# ---------------------------------------------------------------- Feralas (The Highbough Wilds)
def giant_tree():
    """One of Feralas's ancient trees: a vast trunk on buttress roots, bark ridged and mossy, its boughs spreading into
    a canopy high overhead in tiers of deep green."""
    k = Kit('lm_giant_tree', seed=411)
    k.tube([(0, 0, -0.5), (0.2, 0.1, 4), (0.1, 0, 9), (-0.2, 0.1, 14), (0, 0, 17)], [2.0, 1.6, 1.35, 1.1, 0.8], BARK, n=12)
    for i in range(7):
        a = i / 7 * math.tau + 0.3
        k.tube([at(a, 0.8, 3.5), at(a, 2.2, 1.4), at(a, 3.4, 0.2), at(a, 3.9, -0.3)], [0.7, 0.55, 0.35, 0.15], BARK, n=6)
    for i in range(10):
        a = k.r.random() * math.tau; z = 1 + k.r.random() * 12
        k.tube([at(a, 1.4 - z * 0.03, z), at(a, 1.55 - z * 0.03, z + 2.5)], 0.18, MOSS, n=4)
    boughs = ((0.4, 12.0, 6.5), (2.2, 13.0, 6.0), (3.9, 12.5, 7.0), (5.4, 14.5, 5.0), (1.2, 15.5, 4.0))
    for a, z, L in boughs:
        k.tube([at(a, 0.6, z - 1.2), at(a, L * 0.5, z + 0.6), at(a, L, z + 1.2)], [0.6, 0.4, 0.15], BARK, n=6)
        k.ball(L * 0.55, at(a, L * 0.9, z + 2.0), scale=(1.2, 1.2, 0.42), paint=LEAF_N, sub=2, jitter=0.4)
    k.ball(5.2, (0, 0, 18.5), scale=(1.15, 1.15, 0.45), paint=LEAF_DN, sub=2, jitter=0.5)
    k.ball(3.6, (0.5, 0.4, 20.5), scale=(1.1, 1.1, 0.5), paint=LEAF_N, sub=2, jitter=0.4)
    k.export(OUT)

def elf_ruin():
    """A Highborne ruin in the wood (Feralas: Isildien, Dire Maul's courts): a tall pointed arch of pale stone still
    standing, fluted columns broken at different heights, a fallen one, a stretch of carved wall, steps sunk in moss."""
    k = Kit('lm_elf_ruin', seed=412)
    k.box((7.0, 5.0, 0.3), (0, 0.6, 0), paint=ELFSTONE, jitter=0.03)
    k.box((5.0, 0.8, 0.15), (0, -2.2, 0), paint=ELFSTONE)
    for s in (-1, 1):
        k.box((0.9, 0.9, 5.0), (s * 1.6, 0, 0.3), paint=ELFSTONE)
        k.tube([(s * 1.6, 0, 5.2), (s * 1.3, 0, 6.6), (s * 0.6, 0, 7.4), (0, 0, 7.7)], [0.42, 0.38, 0.34, 0.3], ELFSTONE, n=6, flat=(1, 1))
    k.cyl(0.18, 0.0, 1.0, (0, 0, 7.6), n=6, paint=ELFSTONE)
    for x, y, h in ((-3.1, 2.4, 4.2), (3.1, 2.4, 2.6), (-3.1, -1.2, 1.4), (3.1, -1.2, 3.4)):
        k.cyl(0.45, 0.42, h, (x, y, 0.3), n=12, paint=ELFSTONE)
        k.box((1.1, 1.1, 0.3), (x, y, 0.3), paint=ELFSTONE)
        if h > 3.5: k.box((1.1, 1.1, 0.35), (x, y, 0.3 + h), paint=ELFSTONE)
    k.cyl(0.42, 0.42, 3.4, (0.8, 3.9, 0.45), rot=(0, 90, 25), n=12, paint=ELFSTONE)
    k.box((4.0, 0.6, 2.2), (0.6, 3.4, 0.3), paint=ELFSTONE, jitter=0.04)
    for x in (-0.6, 0.6, 1.8): k.box((0.6, 0.05, 1.2), (x, 3.08, 0.8), paint=Paint('#8a9a84', dark=0.6))
    for i in range(8):
        a = k.r.random() * math.tau; d = 1 + k.r.random() * 3
        k.ball(0.5 + k.r.random() * 0.5, at(a, d, 0.25), scale=(1.4, 1, 0.3), paint=MOSS)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('spike', hive_spike), ('arch', hive_arch), ('hive', hive), ('twilight', twilight_camp), ('drystone', drystone), ('hillock', hillock), ('keep', highkeep),
                 ('circle', stone_circle), ('terrace', troll_terrace), ('kodo', kodo_graveyard), ('gtree', giant_tree), ('elfruin', elf_ruin)):
    if not which or name in which: fn()
