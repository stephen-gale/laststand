# The Jadeblight Weald's landmarks (Felwood, 2026-12-16): the Demon Gate (a Legion portal of black horned stone round
# a sheet of fel fire), the Infernal Crater (a fallen infernal's stone heart sunk in a scorched pit) and the Jadefire
# Springs (pools of glowing jadefire in rims of dark stone under a dead tree). (Its fel circle is lm_more3.py's; its
# Tainted Moonwell is the moonwell recoloured by the view.)
#
#   python scripts/blender/lm_fel.py <out dir> [gate crater springs]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
FEL = Paint('#8aff40', dark=1.0, glow=('#60ff20', 2.2))
FEL_DEEP = Paint('#3ad020', top='#a0ff60', dark=1.0, glow=('#30b010', 0.8))
JADE = Paint('#4ad024', dark=1.0, glow=('#38c014', 0.75))  # (pools and the portal's sheet: softer, so they read green, not white)
FELSTONE = Paint('#262a22', top='#3e4636', dark=0.5, blotch=0.4, var='#1e2a18', freq=0.9)
BLACKSTONE = Paint('#1c1a20', top='#38343e', dark=0.45, blotch=0.35, up=0.3, var='#2a2030', freq=0.8)
SCORCH = Paint('#141210', top='#2a2620', dark=0.8, blotch=0.5, var='#1a2414', freq=1.4)
IRON = Paint('#2a2826', top='#4a4440', dark=0.6, blotch=0.3)
BONE = Paint('#b4a480', top='#e0d6b8', dark=0.4, blotch=0.35, freq=0.9, smooth=True)
BARK = Paint('#121012', top='#242024', dark=0.6, blotch=0.4, var='#1a2016')
HORN = Paint('#2a1c1a', top='#5a3e30', dark=0.6, blotch=0.3, smooth=True)


def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)


def demon_gate():
    """A Legion portal: a stepped round dais of black stone with fel runes cut in, a jagged arch of horned black stone
    over it, a sheet of fel fire filling the arch, iron braziers burning green either side, spikes along the arch."""
    k = Kit('lm_demon_portal', seed=401)
    k.cyl(3.4, 3.2, 0.35, (0, 0, 0), n=14, paint=BLACKSTONE, jitter=0.04)
    k.cyl(2.7, 2.6, 0.3, (0, 0, 0.35), n=14, paint=BLACKSTONE)
    for i in range(10):  # (runes round the top step)
        a = i / 10 * math.tau
        k.box((0.5, 0.08, 0.03), at(a, 2.25, 0.65), rot=(0, 0, math.degrees(a) + 90), paint=FEL)
    # (The arch: a pointed curve from foot to foot, thick, with horns sweeping out at the shoulders and the crown.)
    pts = []
    for i in range(13):
        t = i / 12; a = math.pi * t
        x = -2.4 * math.cos(a); z = 0.6 + 4.6 * math.sin(a) ** 0.8 + (0.5 if 0.4 < t < 0.6 else 0)
        pts.append((x, 0, z))
    k.tube(pts, [0.55, 0.5, 0.46, 0.42, 0.4, 0.38, 0.42, 0.38, 0.4, 0.42, 0.46, 0.5, 0.55], BLACKSTONE, n=7)
    for s in (-1, 1):
        k.box((0.9, 0.9, 1.0), (s * 2.4, 0, 0.6), paint=BLACKSTONE, taper=0.8, bevel=0.06)
        k.tube([(s * 2.0, 0, 3.6), (s * 2.9, 0.1, 4.3), (s * 3.3, 0.2, 5.3), (s * 3.1, 0.3, 6.0)], [0.26, 0.2, 0.12, 0.01], HORN, n=6)
        k.tube([(s * 0.5, 0, 5.4), (s * 0.9, 0.1, 6.2), (s * 0.8, 0.15, 6.9)], [0.18, 0.12, 0.01], HORN, n=6)
        for j, z in enumerate((1.6, 2.6, 3.4)):
            x = s * (2.35 - j * 0.15)
            k.tube([(x + s * 0.3, 0, z), (x + s * 0.9, -0.1, z + 0.35)], [0.12, 0.01], HORN, n=5)
        # (A brazier of black iron, burning green.)
        bx = s * 3.0; by = -1.8
        k.cyl(0.12, 0.12, 1.0, (bx, by, 0.35), n=6, paint=IRON)
        k.cyl(0.25, 0.45, 0.35, (bx, by, 1.35), n=8, paint=IRON)
        k.cyl(0.38, 0.0, 0.8, (bx, by, 1.6), n=7, paint=FEL)
    # (The fel sheet filling the arch, bright at its heart, and a darker swirl behind.)
    k.ball(1.85, (0, 0.02, 2.75), scale=(1.0, 0.07, 1.25), paint=FEL_DEEP, sub=3)
    k.ball(1.1, (0, -0.06, 2.75), scale=(1.0, 0.05, 1.2), paint=JADE, sub=3)
    k.ball(0.5, (0, -0.1, 2.8), scale=(1.0, 0.04, 1.1), paint=Paint('#b8ff80', dark=1.0, glow=('#90f050', 1.2)), sub=2)
    for i in range(5):  # (rubble and a skull or two)
        a = k.r.random() * math.tau; d = 3.4 + k.r.random() * 0.8
        k.rock(0.25 + k.r.random() * 0.2, at(a, d, 0), paint=FELSTONE)
    k.ball(0.18, (1.6, -2.2, 0.7), scale=(0.8, 1.1, 0.8), paint=BONE)
    k.export(OUT)


def infernal_crater():
    """Where an infernal fell: a pit of scorched black earth ringed by rock thrown up and tilted out, the infernal's
    stone heart half sunk in the middle with fel fire glowing through its cracks, glowing shards strewn about."""
    k = Kit('lm_infernal_crater', seed=402)
    k.disc(3.6, (0, 0, 0.02), n=22, paint=SCORCH)
    k.disc(2.2, (0, 0, 0.04), n=18, paint=Paint('#0e1a0a', top='#183010', dark=0.9, blotch=0.4))
    for i in range(18):  # (the rim: earth and rock thrown up, broken slabs leaning out among it)
        a = i / 18 * math.tau + k.r.uniform(-0.12, 0.12); d = 3.3 + k.r.uniform(-0.2, 0.4)
        k.rock(0.55 + k.r.random() * 0.4, at(a, d, 0), scale=(1.3, 0.9, 0.55 + k.r.random() * 0.35), paint=SCORCH if i % 2 else FELSTONE, sink=0.3)
        if i % 3 == 0:
            h = 0.5 + k.r.random() * 0.8
            k.box((0.9 + k.r.random() * 0.4, 0.35, h), at(a + 0.1, d + 0.2, -0.1), rot=(0, -35 - k.r.random() * 20, math.degrees(a) + k.r.uniform(-20, 20)), paint=FELSTONE, jitter=0.08, bevel=0.05)
    # (The heart: a great lump of stone, cracked through with fel fire.)
    k.rock(1.25, (0, 0, 0.0), scale=(1.1, 1.0, 0.95), paint=BLACKSTONE, rough=0.32, sink=0.3, sub=2)
    for i in range(7):
        a = i / 7 * math.tau + 0.3; t = k.r.uniform(0.2, 0.9)
        p0 = Vector(at(a, 1.05, 0.25 + t * 0.6)); p1 = Vector(at(a + 0.35, 0.95, 0.5 + t * 0.7)); p2 = Vector(at(a + 0.6, 0.7, 1.0 + t * 0.4))
        k.tube([p0, p1, p2], [0.08, 0.07, 0.02], FEL, n=4)
    k.ball(0.32, (0, -0.4, 1.35), scale=(1, 1, 0.4), paint=FEL, sub=2)
    for i in range(9):  # (glowing shards and smoking clods)
        a = k.r.random() * math.tau; d = 1.6 + k.r.random() * 1.6
        if i % 3 == 0: k.cyl(0.12, 0.0, 0.45, at(a, d, 0), rot=(k.r.uniform(-25, 25), k.r.uniform(-25, 25), 0), n=4, paint=FEL)
        else: k.rock(0.22 + k.r.random() * 0.18, at(a, d, 0), paint=BLACKSTONE)
    k.export(OUT)


def jadefire_springs():
    """Pools of jadefire welling up out of the ground: three rims of dark stone, one above another, each brimming green,
    a spill of fel running down between them, a dead black tree leaning over, bones at the edge."""
    k = Kit('lm_jade_springs', seed=403)
    for (x, y, r, z) in ((-1.0, 1.4, 1.7, 0.35), (1.7, -0.2, 1.3, 0.2), (-0.6, -1.8, 1.0, 0.1)):
        k.cyl(r + 0.1, r - 0.05, z + 0.1, (x, y, 0), n=14, paint=FELSTONE, jitter=0.04)
        for i in range(int(r * 9)):
            a = i / int(r * 9) * math.tau
            k.rock(0.22 + k.r.random() * 0.12, (x + math.cos(a) * r, y + math.sin(a) * r, z), scale=(1, 1, 0.8), paint=FELSTONE, sink=0.2)
        k.disc(r - 0.12, (x, y, z + 0.13), n=16, paint=JADE)
        k.cyl(0.18, 0.0, 0.5, (x + 0.2, y - 0.1, z + 0.1), n=5, paint=FEL)  # (a little spout bubbling up)
    k.tube([(-0.2, 0.6, 0.42), (0.7, 0.3, 0.3), (1.2, 0.0, 0.25)], [0.18, 0.2, 0.15], JADE, n=5, flat=(1, 0.25))
    k.tube([(1.0, -1.0, 0.27), (0.3, -1.5, 0.2), (-0.2, -1.7, 0.18)], [0.15, 0.17, 0.14], JADE, n=5, flat=(1, 0.25))
    # (The dead tree, leaning in over the top pool.)
    k.tube([(-2.6, 2.6, 0), (-2.4, 2.3, 1.8), (-1.9, 1.9, 3.0), (-1.2, 1.6, 3.7)], [0.38, 0.28, 0.16, 0.03], BARK, n=6, twist=0.3)
    for a, z, L in ((2.4, 2.2, 1.5), (4.1, 2.8, 1.3), (0.9, 3.2, 1.1)):
        k.tube([(-2.4, 2.3, z), (-2.4 + math.cos(a) * L * 0.6, 2.3 + math.sin(a) * L * 0.6, z + 0.5), (-2.4 + math.cos(a) * L, 2.3 + math.sin(a) * L, z + 0.3)], [0.09, 0.05, 0.01], BARK, n=4)
    for x, y in ((2.6, 1.4), (2.1, -2.0)):
        k.ball(0.17, (x, y, 0.1), scale=(0.8, 1.2, 0.7), paint=BONE)
        k.tube([(x - 0.3, y + 0.2, 0.05), (x + 0.4, y + 0.5, 0.05)], 0.05, BONE, n=4)
    k.export(OUT)


which = ARGS[1:]
for name, fn in (('gate', demon_gate), ('crater', infernal_crater), ('springs', jadefire_springs)):
    if not which or name in which: fn()
