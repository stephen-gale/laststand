# The haunted woods' landmarks: a ruined chapel (roof fallen in, its bell tower broken, a lych-gate before it and a
# gallows nearby), and the Deathless's plague camp (ragged tents, vats of green brew, a plague cart).
#
#   python scripts/blender/lm_haunted.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
STONE = Paint('#626264', top='#8a8884', dark=0.5, blotch=0.28, var='#5a6052', freq=0.6)
STONE_D = Paint('#4a4a4e', top='#6e6c6a', dark=0.5, blotch=0.4, var='#3e4a38')
SLATE = Paint('#2e3440', top='#4a5260', dark=0.55, blotch=0.35)
WOOD = Paint('#3a2c22', top='#5a4636', dark=0.5, blotch=0.35, var='#2a2a22')
ROPE = Paint('#7a6a4a', dark=0.7, smooth=True)
CANVAS = Paint('#4a3e48', top='#6a5a62', dark=0.5, blotch=0.4, var='#3a3a30')
IRON = Paint('#2a2828', top='#4a4642', dark=0.6, blotch=0.3, var='#4a3020')
BREW = Paint('#7aff4a', top='#c0ff80', dark=1.0, blotch=0.1, glow=('#6aff30', 1.2))
DARK = Paint('#0e0c0c', dark=1.0, blotch=0.0)

def wall(k, a, b, h, t=0.55, ragged=0.9, gaps=(), paint=STONE):
    """A stone wall from a to b (on the ground), `h` high with a broken, uneven top; `gaps` are (from, to, sill) spans
    along it (0..1) left open above the sill (windows, a door)."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length; ang = math.degrees(math.atan2(d.y, d.x))
    n = max(2, int(L / 0.9)); w = L / n
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        hh = h - ragged * abs(math.sin(i * 2.3 + a.x)) * (0.3 + 0.7 * ((i * 37) % 5) / 4)
        g = next((g for g in gaps if t0 < g[1] and t1 > g[0]), None)
        mid = a + d * ((t0 + t1) / 2)
        if g:
            if g[2] > 0: k.box((w, t, g[2]), (mid.x, mid.y, 0), rot=(0, 0, ang), paint=paint)
            top = g[3] if len(g) > 3 else None
            if top and hh > top: k.box((w, t, hh - top), (mid.x, mid.y, top), rot=(0, 0, ang), paint=paint)
            continue
        k.box((w + 0.02, t, max(0.4, hh)), (mid.x, mid.y, 0), rot=(0, 0, ang), paint=paint, jitter=0.04)

def chapel():
    k = Kit('lm_chapel', seed=31)
    W, L, H = 5.4, 9.0, 4.2
    # (Its walls: the front gable with the door, the sides with tall windows, the back under the tower.)
    wall(k, (-W / 2, -L / 2), (-0.8, -L / 2), H + 0.6, ragged=0.4)
    wall(k, (0.8, -L / 2), (W / 2, -L / 2), H + 0.3, ragged=0.6)
    k.box((1.8, 0.55, 0.9), (0, -L / 2, 2.6), paint=STONE)  # (over the door)
    k.cyl(0.5, 0.0, 1.6, (0, -L / 2, H + 0.4), rot=(90, 0, 0), n=3, paint=STONE)  # (the gable's peak)
    for s in (-1, 1):
        wall(k, (s * W / 2, -L / 2), (s * W / 2, L / 2), H, ragged=1.4 if s > 0 else 0.8, gaps=[(0.2, 0.32, 1.1, 3.2), (0.52, 0.64, 1.1, 3.2), (0.8, 0.9, 1.1, 3.0)])
        for y in (-L / 2, 0, L / 2): k.box((0.7, 0.7, H * 0.8), (s * (W / 2 + 0.3), y, 0), paint=STONE_D, taper=0.75)  # (buttresses)
    wall(k, (-W / 2, L / 2), (W / 2, L / 2), H, ragged=0.3)
    # (The bell tower behind, its top broken off.)
    k.box((2.8, 2.8, 7.2), (0, L / 2 + 1.5, 0), paint=STONE, jitter=0.05)
    k.box((3.1, 3.1, 0.35), (0, L / 2 + 1.5, 7.2), paint=STONE_D)
    for s in (-1, 1): k.box((0.6, 3.1, 1.2), (s * 1.25, L / 2 + 1.5, 7.5), paint=STONE, jitter=0.08)
    k.box((2.0, 0.6, 0.7), (0, L / 2 + 0.25, 7.5), paint=STONE)
    for s in (-1, 1): k.box((0.9, 0.3, 1.4), (s * 0.0 + 0, L / 2 + 1.5 + s * 1.42, 5.2), paint=DARK)  # (the belfry's openings)
    k.cyl(0.45, 0.6, 0.7, (0.2, L / 2 + 1.5, 6.4), n=8, paint=IRON)  # (the bell, still hanging)
    # (What's left of the roof: rafters, a patch of slates on one side, the rest fallen in.)
    for y in (-3.2, -1.4, 0.4, 2.2, 3.8):
        if y in (0.4,): continue
        for s in (-1, 1):
            if s > 0 and y < 0: continue
            k.box((0.18, 0.18, 3.6), (s * W / 2 * 0.95, y, H - 0.1), rot=(0, -s * 58, 0), paint=WOOD)
    k.box((0.2, L * 0.9, 0.2), (0, 0.2, H + 2.2), paint=WOOD)
    k.box((3.4, 4.2, 0.15), (-1.45, 2.0, H + 1.1), rot=(0, 32, 0), paint=SLATE, jitter=0.04)
    # (Rubble and fallen slates in the nave, a broken pew or two.)
    for i in range(9): k.rock(0.35 + k.r.random() * 0.4, (k.r.uniform(-2, 2), k.r.uniform(-3.5, 3.5), 0), paint=STONE_D)
    for i in range(3): k.box((1.8, 0.4, 0.45), (k.r.uniform(-1, 1), -2 + i * 1.6, 0), rot=(0, k.r.uniform(-15, 15), k.r.uniform(-20, 20)), paint=WOOD)
    k.box((1.6, 0.8, 1.0), (0, L / 2 - 1.2, 0), paint=STONE_D)  # (the altar)
    for s in (-1, 1): k.box((0.4, 0.9, 0.5), (s * 0.5, -L / 2 - 0.8, 0), paint=STONE_D)  # (the step)
    k.export(OUT)

def lychgate():
    k = Kit('lm_lychgate', seed=32)
    for s in (-1, 1):
        k.box((0.3, 0.3, 2.6), (s * 1.4, 0, 0), paint=WOOD)
        k.box((0.6, 0.6, 0.5), (s * 1.4, 0, 0), paint=STONE)
        k.tube([(s * 1.4, 0, 2.2), (s * 0.9, 0, 2.6)], 0.08, WOOD, n=4)
    k.box((3.4, 0.3, 0.25), (0, 0, 2.6), paint=WOOD)
    for s in (-1, 1): k.box((3.8, 1.2, 0.12), (0, s * 0.45, 2.95), rot=(s * 35, 0, 0), paint=SLATE)
    k.box((0.12, 0.12, 0.9), (0, 0, 2.85), paint=WOOD); k.box((0.5, 0.1, 0.1), (0, 0, 3.4), paint=WOOD)
    k.box((1.3, 0.08, 1.1), (-0.65, -0.1, 0.2), rot=(0, 0, 25), paint=WOOD)  # (one leaf of the gate, hanging open)
    k.export(OUT)

def gallows():
    k = Kit('lm_gallows', seed=33)
    k.box((2.6, 2.0, 0.6), (0, 0, 0), paint=WOOD, bevel=0.03)
    for x in (-1.1, 1.1): k.box((0.25, 0.25, 4.2), (x, 0.6, 0), paint=WOOD)
    k.box((2.8, 0.25, 0.25), (0, 0.6, 4.0), paint=WOOD)
    k.tube([(0, 0.6, 4.0), (0.05, 0.6, 2.9)], 0.03, ROPE, n=4); k.tube([(0.05, 0.6, 2.9), (0.25, 0.6, 2.7), (0.05, 0.6, 2.5), (-0.15, 0.6, 2.7), (0.05, 0.6, 2.9)], 0.03, ROPE, n=4)
    for i in range(3): k.box((0.8, 0.35, 0.15), (0, -1.15 - i * 0.35, 0.45 - i * 0.18), paint=WOOD)  # (the steps)
    k.tube([(1.1, 0.6, 3.2), (0.6, 0.6, 4.0)], 0.07, WOOD, n=4)
    k.export(OUT)

def dtent():
    k = Kit('lm_dtent', seed=34)
    for x in (-1.3, 1.3): k.box((0.12, 0.12, 2.3), (x, 0, 0), paint=WOOD)
    k.box((2.9, 0.1, 0.1), (0, 0, 2.25), paint=WOOD)
    for s in (-1, 1): k.plane((2.8, 2.95), (0, s * 0.95, 1.12), rot=(-s * 50, 0, 0), paint=CANVAS, sub=4, jitter=0.07)
    k.plane((1.0, 0.9), (0.8, -1.6, 0.45), rot=(70, 0, 0), paint=CANVAS, sub=2, jitter=0.06)  # (a flap thrown back)
    for s in (-1, 1): k.tube([(s * 1.5, s * 1.8, 0), (s * 1.3, s * 1.0, 1.0), (s * 1.3, s * 0.1, 2.2)], 0.02, ROPE, n=3)
    k.export(OUT)

def plaguevat():
    k = Kit('lm_plaguevat', seed=35)
    k.cyl(0.95, 1.0, 1.2, (0, 0, 0), n=10, paint=WOOD, cap=False)
    k.disc(0.95, (0, 0, 0.02), n=10, paint=WOOD)
    for z in (0.2, 0.9): k.cyl(1.02, 1.02, 0.12, (0, 0, z), n=10, paint=IRON)
    k.disc(0.88, (0, 0, 1.1), n=10, paint=BREW)
    for i in range(4): k.ball(0.1 + k.r.random() * 0.08, (k.r.uniform(-0.5, 0.5), k.r.uniform(-0.5, 0.5), 1.12), scale=(1, 1, 0.6), paint=BREW)
    k.tube([(0.7, 0.4, 1.0), (1.2, 0.6, 1.5), (1.5, 0.4, 0.9), (1.6, 0.4, 0.0)], 0.08, IRON, n=5)
    k.box((0.12, 0.12, 1.6), (-0.4, 0.2, 0.9), rot=(0, 20, 0), paint=WOOD)  # (a paddle)
    k.export(OUT)

def plaguecart():
    k = Kit('lm_plaguecart', seed=36)
    k.box((2.6, 1.4, 0.15), (0, 0, 0.75), paint=WOOD)
    for s in (-1, 1): k.box((2.6, 0.1, 0.45), (0, s * 0.68, 0.9), paint=WOOD)
    for s in (-1, 1): k.cyl(0.6, 0.6, 0.12, (0.2, s * 0.8 + (0.12 if s > 0 else 0), 0.6), rot=(90, 0, 0), n=10, paint=WOOD)
    for s in (-1, 1): k.box((1.6, 0.08, 0.08), (-1.8, s * 0.35, 0.65), rot=(0, -12, 0), paint=WOOD)
    for x, y in ((-0.7, -0.3), (0.0, 0.3), (0.7, -0.25)):
        k.cyl(0.32, 0.34, 0.7, (x, y, 0.9), n=8, paint=Paint('#4a3a28', top='#6a5438', dark=0.6, blotch=0.3))
        k.disc(0.28, (x, y, 1.61), n=8, paint=BREW)
    k.cyl(0.04, 0.04, 2.4, (1.1, 0.5, 0.9), n=4, paint=WOOD)
    k.plane((0.8, 1.1), (1.1, 0.5 - 0.42, 2.7), rot=(90, 0, 90), paint=Paint('#2e4a24', top='#4a6a2e', dark=0.6, blotch=0.4), sub=2, jitter=0.05)
    k.export(OUT)

which = ARGS[1:]
for name, fn in (('chapel', chapel), ('lychgate', lychgate), ('gallows', gallows), ('dtent', dtent), ('vat', plaguevat), ('cart', plaguecart)):
    if not which or name in which: fn()
