# The pirate cove's landmark and shore clutter: a ship wrecked on the sand (rolled on her side, her stern stove in to the
# ribs, her mast down across the beach), driftwood, a crab pot, seaweed, a rowing boat turned over and nets drying.
#
#   python scripts/blender/lm_cove.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
WOOD = Paint('#5a4430', top='#8a7052', dark=0.45, blotch=0.4, var='#43503e', freq=0.9)
WOOD_D = Paint('#3e2e20', top='#5e4834', dark=0.5, blotch=0.35, var='#30382c')
BLEACHED = Paint('#9a8e7c', top='#cfc6b4', dark=0.5, blotch=0.35, var='#8a8070', smooth=True)
SAIL = Paint('#bdb294', top='#ddd4bc', dark=0.6, blotch=0.35, var='#a89870')
ROPE = Paint('#8a7450', dark=0.7, smooth=True)
IRON = Paint('#2e2c2a', top='#4a4642', dark=0.6, blotch=0.3, var='#5a3a22')
WEED = Paint('#2e4a2a', top='#6a7a3a', dark=0.45, blotch=0.4, var='#4a3a22', smooth=True)
SAND = Paint('#a89068', top='#c8b088', dark=0.75, blotch=0.25, smooth=True)
BARNACLE = Paint('#8a8a80', top='#c0c0b4', dark=0.6)
RED = Paint('#9a2a20', top='#c04030', dark=0.6)

def hull(k, length, beam, depth, broken=0.0, rows=12, ribs=True, paint=WOOD, plank=0.22):
    """A hull along X (bow at +X): plank strakes from keel to gunwale, the ribs inside; planks on the +Y side stop
    `broken` of the way from the stern, so her ribs show."""
    L = length / 2
    def half(x): return beam / 2 * max(0.05, 1 - ((x + L * 0.15) / (L * 1.05)) ** 2) ** 0.6
    def pt(x, a): return Vector((x, math.sin(a) * half(x), -math.cos(a) * depth * (0.55 + 0.45 * max(0.0, 1 - ((x - L * 0.1) / L) ** 4)) + depth))
    xs = [-L + i * length / 14 for i in range(15)]
    for s in (-1, 1):
        for j in range(rows):
            a = s * (0.12 + j / (rows - 1) * (math.pi / 2 + 0.15))
            pts = [pt(x, a) for x in xs]
            if s > 0 and broken and j > 0:
                cut = -L + length * broken * (0.7 + 0.3 * ((j * 7) % 3) / 2)
                pts = [p for p in pts if p.x > cut]
                if len(pts) < 2: continue
            k.tube(pts, plank, Paint(paint.base, top=paint.top, dark=paint.dark, blotch=paint.blotch, var=paint.var, freq=paint.freq, refine=False), n=4, flat=(1.0, 0.3), twist=0)
    if ribs:
        for x in xs[1:-2:2]:
            k.tube([pt(x, a / 6 * (math.pi / 2 + 0.25)) + Vector((0, 0, 0.05)) for a in range(-6, 7)], 0.11, WOOD_D, n=4)
    k.tube([pt(x, 0) for x in xs] + [pt(L, 0) + Vector((0.6, 0, depth * 0.9))], 0.18, WOOD_D, n=5)  # (the keel and stem)
    return half, pt

def shipwreck():
    k = Kit('lm_shipwreck', seed=21)
    m = k.mark()
    half, pt = hull(k, 13.0, 4.4, 2.8, broken=0.45, rows=13, plank=0.3)
    # (Her deck, what's left of it, and the stub of the mainmast.)
    for x in (-2.5, -1.0, 0.5, 2.0, 3.5):
        k.box((1.4, half(x) * 2 * 0.9, 0.12), (x, 0, 2.65), paint=WOOD_D, jitter=0.03)
    k.cyl(0.28, 0.24, 2.6, (0.8, 0, 2.6), n=7, paint=WOOD_D)
    k.box((1.2, half(5.0) * 1.6, 1.0), (5.0, 0, 2.6), paint=WOOD, taper=0.9)  # (the forecastle)
    for x in (-5.0, -3.0, 2.0, 4.0):
        for z in (0.9, 1.6):
            k.ball(0.12, pt(x, -1.1) + Vector((0, -0.05, z - 0.9)), scale=(1.4, 1, 0.6), paint=BARNACLE)
    k.tube([pt(-5.5, -1.3), pt(-3, -1.25), pt(0, -1.35), pt(3, -1.2)], 0.12, WEED, n=5)
    k.group(m, (0, 0, -0.9), (-24, 0, 0))  # (rolled over toward the camera, settled into the sand)
    # (The mainmast, snapped and lying across the beach with its yard and the torn sail.)
    base = Vector((0.6, -3.2, 0.35))
    k.tube([base, base + Vector((-1.0, -8.5, -0.1))], [0.26, 0.18], WOOD_D, n=7)
    k.tube([base + Vector((-0.75, -6.5, 0.1)) + Vector((-2.2, 0.2, 0)), base + Vector((-0.75, -6.5, 0.1)) + Vector((2.4, -0.3, 0))], 0.12, WOOD_D, n=5)
    k.plane((3.6, 2.4), base + Vector((-0.3, -4.8, 0.12)), rot=(0, 0, 10), paint=SAIL, sub=4, sag=-0.25, jitter=0.18)
    k.tube([base + Vector((-0.5, -2, 0.2)), base + Vector((1.2, -3.5, 0.05)), base + Vector((2.6, -3.0, 0.05))], 0.04, ROPE, n=4)
    # (The sand heaped against her.)
    for x, y, r in ((-4, -2.6, 2.2), (0, -3.0, 2.0), (4, -2.4, 1.8), (-5.5, 1.6, 2.0), (2, 2.2, 2.2)):
        k.ball(r, (x, y, -r * 0.18), scale=(1.5, 1.0, 0.32), paint=SAND, sub=2, jitter=0.15)
    k.export(OUT)

def driftwood():
    k = Kit('lm_driftwood', seed=4)
    k.tube([(-1.6, 0, 0.18), (-0.4, 0.2, 0.24), (0.8, -0.1, 0.2), (1.8, 0.3, 0.14)], [0.24, 0.22, 0.18, 0.1], BLEACHED, n=6)
    k.tube([(-0.4, 0.2, 0.24), (-0.9, 0.9, 0.5), (-1.1, 1.3, 0.75)], [0.1, 0.07, 0.03], BLEACHED, n=5)
    k.tube([(0.8, -0.1, 0.2), (1.2, -0.7, 0.45)], [0.09, 0.03], BLEACHED, n=5)
    k.tube([(-0.6, -0.8, 0.1), (0.6, -1.1, 0.12)], [0.12, 0.08], BLEACHED, n=5)
    k.export(OUT)

def crabpot():
    k = Kit('lm_crabpot', seed=5)
    k.box((0.9, 0.7, 0.55), (0, 0, 0), paint=Paint('#6a5034', top='#8a6e48', dark=0.55, blotch=0.4), taper=0.92)
    for x in (-0.3, 0, 0.3): k.box((0.04, 0.72, 0.04), (x, 0, 0.55), paint=WOOD_D)
    k.cyl(0.18, 0.18, 0.26, (0.75, 0.2, 0), n=8, paint=RED)
    k.tube([(0.45, 0, 0.3), (0.62, 0.18, 0.15), (0.75, 0.2, 0.26)], 0.025, ROPE, n=4)
    k.export(OUT)

def seaweed():
    k = Kit('lm_seaweed', seed=6)
    for i in range(9):
        a = i / 9 * math.tau + k.r.random() * 0.4; d = 0.15 + k.r.random() * 0.35; h = 0.7 + k.r.random() * 0.8
        x, y = math.cos(a) * d, math.sin(a) * d
        k.tube([(x, y, 0), (x + math.cos(a) * 0.2, y + math.sin(a) * 0.2, h * 0.5), (x + math.cos(a) * 0.45, y + math.sin(a) * 0.45, h)], [0.09, 0.07, 0.01], WEED, n=4, flat=(1.0, 0.3))
    k.export(OUT)

def rowboat():
    k = Kit('lm_rowboat', seed=7)
    m = k.mark()
    hull(k, 3.6, 1.3, 0.6, rows=5, plank=0.16, ribs=False, paint=Paint('#5a4630', top='#7a6248', dark=0.5, blotch=0.35, var='#3e5a52'))
    k.group(m, (0, 0, 0.62), (180, 0, 0))  # (turned over on the sand)
    k.box((0.08, 0.14, 2.2), (0.4, -0.9, 0.05), rot=(0, 90, 15), paint=WOOD_D); k.box((0.4, 0.06, 0.18), (1.55, -0.6, 0.02), rot=(0, 0, 15), paint=WOOD_D)
    k.export(OUT)

def net():
    k = Kit('lm_net', seed=8)
    for x in (-1.5, 1.5): k.cyl(0.08, 0.06, 1.9, (x, 0, 0), n=6, paint=WOOD_D)
    k.tube([(-1.5, 0, 1.85), (1.5, 0, 1.85)], 0.035, ROPE, n=4)
    NET = Paint('#5a4a34', dark=0.7, smooth=True)
    for i in range(6):  # (the net: cords, sagging between the posts)
        z = 1.75 - i * 0.24
        k.tube([(x, 0.02 * math.sin(x * 3), z - 0.12 * (1 - (x / 1.5) ** 2) * (1 + i * 0.3)) for x in [-1.45 + j * 0.29 for j in range(11)]], 0.018, NET, n=3)
    for j in range(10):
        x = -1.35 + j * 0.3
        k.tube([(x, 0, 1.8), (x, 0.02, 1.0 - 0.15 * (1 - (x / 1.5) ** 2)), (x + 0.05, 0.04, 0.5)], 0.018, NET, n=3)
    for x in (-0.9, 0, 0.9): k.ball(0.09, (x, -0.05, 0.45), paint=RED)
    k.box((0.6, 0.4, 0.5), (1.9, 0.3, 0), paint=WOOD, taper=0.9)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('wreck', shipwreck), ('driftwood', driftwood), ('crabpot', crabpot), ('seaweed', seaweed), ('rowboat', rowboat), ('net', net)):
    if not which or name in which: fn()
