# Moonwood's and the wild plains' landmarks: a ruined moonwell (a ring of moon-white stone round glowing water, curved
# spires rising over it) with an elven arch; and the centaurs' camp (hide tents, totems, bone fences, a fire pit).
#
#   python scripts/blender/lm_wilds.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
MOON = Paint('#b8b4cc', top='#e4e2f0', dark=0.5, blotch=0.25, var='#9890b8', freq=0.7)
MOON_S = Paint('#b8b4cc', top='#e4e2f0', dark=0.5, blotch=0.2, var='#9890b8', smooth=True)
TEAL = Paint('#2a7a88', top='#4ab0b8', dark=0.6, blotch=0.2)
WELL = Paint('#7ad8ff', top='#b0f0ff', dark=1.0, blotch=0.1, glow=('#5ac8ff', 1.6))
MOSS = Paint('#2a3a4a', top='#3a5a5a', dark=0.6, blotch=0.4)
HIDE = Paint('#9a7448', top='#c09a68', dark=0.5, blotch=0.45, var='#6a4a2e', freq=1.4)
HIDE_D = Paint('#5a3e26', top='#7a5838', dark=0.55, blotch=0.35)
POLE = Paint('#4a3624', top='#6a4e34', dark=0.55, blotch=0.3, smooth=True)
BONE = Paint('#c8b890', top='#eee4c8', dark=0.5, blotch=0.3, smooth=True)
PAINT_R = Paint('#8a2a1e', dark=0.7, blotch=0.2)
PAINT_T = Paint('#2a6a6a', dark=0.7, blotch=0.2)
STONE = Paint('#5a5450', top='#7a726a', dark=0.5, blotch=0.35)
FIRE = Paint('#ff8a20', top='#ffd060', dark=1.0, blotch=0.1, glow=('#ff7a10', 2.5))
FEATHER = Paint('#e0d8c8', dark=0.7, smooth=True)

def moonwell():
    k = Kit('lm_moonwell', seed=41)
    R = 2.8
    k.cyl(R + 0.5, R + 0.3, 0.35, (0, 0, 0), n=16, paint=MOON)              # (the step round it)
    for i in range(16):  # (the rim: carved blocks, one fallen)
        a = i / 16 * math.tau
        if i == 11: k.box((1.1, 0.5, 0.55), (math.cos(a) * (R + 1.4), math.sin(a) * (R + 1.4), 0), rot=(12, 8, math.degrees(a) + 30), paint=MOON); continue
        k.box((1.25, 0.5, 0.65), (math.cos(a) * R, math.sin(a) * R, 0.3), rot=(0, 0, math.degrees(a) + 90), paint=MOON, taper=0.9)
        k.box((1.3, 0.56, 0.12), (math.cos(a) * R, math.sin(a) * R, 0.95), rot=(0, 0, math.degrees(a) + 90), paint=TEAL)
    k.disc(R - 0.15, (0, 0, 0.7), n=16, paint=WELL)
    # (The spires: four great curved horns of white stone rising from the rim and bowing in over the water, a crescent
    # at each tip; one broken short.)
    for j in range(4):
        a = j / 4 * math.tau + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        pts = [Vector((c * (R + 0.15), s * (R + 0.15), 0.9)), Vector((c * (R + 0.6), s * (R + 0.6), 2.4)), Vector((c * (R + 0.3), s * (R + 0.3), 3.9)), Vector((c * (R - 0.6), s * (R - 0.6), 4.9)), Vector((c * (R - 1.5), s * (R - 1.5), 5.2))]
        if j == 2: pts = pts[:3]
        k.tube(pts, [0.42, 0.36, 0.28, 0.2, 0.12][:len(pts)], MOON_S, n=7)
        k.box((0.9, 0.9, 0.9), (c * (R + 0.15), s * (R + 0.15), 0.3), rot=(0, 0, math.degrees(a) + 45), paint=MOON, taper=0.8)
        if j != 2:
            tip = pts[-1]
            k.tube([tip + Vector((-s * 0.5, c * 0.5, 0.2)), tip + Vector((0, 0, 0.45)), tip + Vector((s * 0.5, -c * 0.5, 0.2))], [0.03, 0.12, 0.03], TEAL, n=5)
    for i in range(5): k.rock(0.35 + k.r.random() * 0.25, (math.cos(i * 1.3 + 2) * (R + 1.8), math.sin(i * 1.3 + 2) * (R + 1.8), 0), paint=MOON)
    k.export(OUT)

def moonarch():
    k = Kit('lm_moonarch', seed=42)
    for s in (-1, 1):
        k.box((0.7, 0.7, 0.4), (s * 1.6, 0, 0), paint=MOON)
        k.cyl(0.24, 0.2, 3.4, (s * 1.6, 0, 0.4), n=8, paint=MOON_S)
    k.tube([(-1.6, 0, 3.7), (-1.2, 0, 4.6), (0, 0, 5.0), (1.2, 0, 4.6), (1.6, 0, 3.7)], [0.25, 0.22, 0.2, 0.22, 0.25], MOON_S, n=7)
    k.tube([(-0.6, 0, 5.0), (0, 0, 5.55), (0.6, 0, 5.0)], [0.04, 0.14, 0.04], TEAL, n=5)
    k.export(OUT)

def hidetent():
    """A centaur tent: hides stretched over a cone of long poles, their ends crossed out of the top, a door flap, painted
    bands and a fringe of fur."""
    k = Kit('lm_hidetent', seed=43)
    k.cyl(2.1, 0.25, 3.2, (0, 0, 0), n=9, paint=HIDE, cap=False, jitter=0.06, rings=3)
    for i in range(7):
        a = i / 7 * math.tau + 0.2
        k.tube([(math.cos(a) * 2.15, math.sin(a) * 2.15, 0), (math.cos(a + 3.1) * 0.35, math.sin(a + 3.1) * 0.35, 4.2)], [0.07, 0.04], POLE, n=4)
    k.cyl(1.55, 1.15, 0.3, (0, 0, 0.9), n=9, paint=PAINT_R, cap=False)
    k.cyl(1.0, 0.82, 0.2, (0, 0, 1.6), n=9, paint=PAINT_T, cap=False)
    k.box((0.9, 0.12, 1.5), (0, -1.75, 0), paint=Paint('#1a120c', dark=1.0), taper=0.4)  # (the door)
    k.plane((0.8, 1.2), (0.55, -1.95, 0.7), rot=(80, 0, -30), paint=HIDE_D, sub=2, jitter=0.05)
    for i in range(10):
        a = i / 10 * math.tau
        k.cyl(0.12, 0.0, 0.35, (math.cos(a) * 1.95, math.sin(a) * 1.95, 0.35), rot=(180, 0, 0), n=4, paint=HIDE_D)
    k.export(OUT)

def totem():
    k = Kit('lm_totem', seed=44)
    k.cyl(0.28, 0.24, 3.4, (0, 0, 0), n=8, paint=POLE)
    for z, p in ((0.6, PAINT_R), (1.4, PAINT_T), (2.2, PAINT_R)): k.cyl(0.3, 0.29, 0.3, (0, 0, z), n=8, paint=p)
    # (A bull's skull on top, long horns out to each side.)
    k.ball(0.38, (0, -0.1, 3.55), scale=(0.9, 1.2, 0.8), paint=BONE)
    k.box((0.4, 0.5, 0.3), (0, -0.5, 3.35), paint=BONE, taper=0.8)
    for s in (-1, 1):
        k.ball(0.09, (s * 0.18, -0.35, 3.62), paint=Paint('#140e08', dark=1.0))
        k.tube([(s * 0.3, 0, 3.7), (s * 0.8, 0.05, 3.85), (s * 1.15, -0.05, 4.2), (s * 1.2, -0.15, 4.5)], [0.13, 0.1, 0.06, 0.02], BONE, n=6)
        k.tube([(s * 0.3, -0.05, 3.3), (s * 0.35, -0.1, 2.7)], 0.03, Paint('#5a4030', dark=0.7), n=3)
        k.tube([(s * 0.35, -0.1, 2.7), (s * 0.38, -0.15, 2.35)], [0.08, 0.01], FEATHER, n=4, flat=(1.0, 0.3))
    k.export(OUT)

def bonefence():
    k = Kit('lm_bonefence', seed=45)
    for i in range(6):
        x = -2.0 + i * 0.8
        k.tube([(x, 0, -0.1), (x + 0.1, -0.15, 0.8), (x + 0.05, -0.45, 1.5)], [0.12, 0.09, 0.02], BONE, n=5)
    k.tube([(-2.1, -0.08, 0.6), (-1, -0.1, 0.5), (0, -0.1, 0.62), (1, -0.1, 0.5), (2.1, -0.08, 0.6)], 0.035, Paint('#5a4030', dark=0.7, smooth=True), n=4)
    k.ball(0.25, (0.4, -0.3, 1.0), scale=(0.8, 1.1, 0.8), paint=BONE)
    k.export(OUT)

def firepit():
    k = Kit('lm_firepit', seed=46)
    for i in range(10):
        a = i / 10 * math.tau
        k.rock(0.32, (math.cos(a) * 1.1, math.sin(a) * 1.1, 0), paint=STONE, scale=(1, 1, 0.75))
    k.disc(0.95, (0, 0, 0.03), n=10, paint=Paint('#201410', dark=1.0, blotch=0.2))
    for i in range(4):
        a = i / 4 * math.tau + 0.4
        k.tube([(math.cos(a) * 0.8, math.sin(a) * 0.8, 0.1), (math.cos(a) * 0.1, math.sin(a) * 0.1, 0.45)], 0.09, POLE, n=5)
    for i, (h, r) in enumerate(((1.0, 0.32), (0.7, 0.22), (0.6, 0.2))):
        a = i * 2.1
        k.cyl(r, 0.0, h, (math.cos(a) * 0.15, math.sin(a) * 0.15, 0.1), n=5, paint=FIRE)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('moonwell', moonwell), ('moonarch', moonarch), ('hidetent', hidetent), ('totem', totem), ('bonefence', bonefence), ('firepit', firepit)):
    if not which or name in which: fn()
