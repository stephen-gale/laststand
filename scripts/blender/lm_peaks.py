# The dragon peaks' landmarks: the bones of a great dragon fallen across the scree, the Embervein dwarves' forge, and the
# peaks' own stone (obsidian spires seamed with fire, clusters of basalt columns).
#
#   python scripts/blender/lm_peaks.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector

OUT = (sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])[0]
BONE = Paint('#c4b088', top='#f2e8cc', dark=0.4, blotch=0.35, freq=0.9, smooth=True, var='#a89470')
BONE_D = Paint('#a8946c', top='#d9c9a2', dark=0.4, blotch=0.25, smooth=True)
SOCKET = Paint('#1a120c', dark=0.9, blotch=0.05)
ASH = Paint('#3a3433', top='#5f5650', dark=0.5, blotch=0.45, freq=0.7, var='#2a2220')
BASALT = Paint('#2b2b30', top='#55555e', dark=0.45, blotch=0.4, up=0.35, var='#3a302c', freq=0.8)
OBSID = Paint('#141019', top='#4a3a60', dark=0.5, blotch=0.3, up=0.5, var='#2a1418')
LAVA = Paint('#ff7a1a', top='#ffd060', dark=1.0, blotch=0.1, glow=('#ff6a10', 3.0))
IRON = Paint('#2a2624', top='#55504a', dark=0.5, blotch=0.3, up=0.35, var='#3a2418')
RED_STONE = Paint('#5a2e24', top='#8a5040', dark=0.45, blotch=0.4, var='#4a3a34', freq=1.1)
WOOD = Paint('#4a3020', top='#6a4a30', dark=0.55, blotch=0.2)
LEATHER = Paint('#3a2a20', dark=0.6)

def dragon_skeleton():
    k = Kit('lm_dragon_skeleton', seed=7)
    # The spine: from the skull (on the ground at -X) up the neck, arched high over the ribcage, then down the tail,
    # which curls away along the ground.
    spine = []
    for i in range(46):
        t = i / 45
        x = -8.4 + t * 21.5
        if x < -3.6: z = 0.9 + (x + 8.4) / 4.8 * 2.0            # (the neck, rising)
        elif x < 3.0: z = 2.9 + 0.35 * math.sin((x + 3.6) / 6.6 * math.pi)  # (the back, arched)
        else: z = max(0.25, 2.9 - (x - 3.0) * 0.45)              # (the tail, down to the ground)
        y = 0.9 * math.sin(x * 0.28) + (0.0 if x < 3 else -0.18 * (x - 3) ** 1.25)
        spine.append(Vector((x, y, z)))
    for i, p in enumerate(spine[1:-1], 1):
        d = (spine[i + 1] - spine[i - 1]).normalized()
        size = 0.36 if -3.6 < p.x < 3.0 else (0.3 if p.x <= -3.6 else max(0.1, 0.32 - (p.x - 3.0) * 0.026))
        k.tube([p - d * size * 0.7, p + d * size * 0.7], [size, size * 0.85], BONE, n=7)
        if i % 2 == 0 or p.x > 3:  # (the spines along the back)
            h = size * (2.6 if -3.6 < p.x < 3.0 else 1.6)
            k.tube([p, p + Vector((0.25 * size, 0, h))], [size * 0.45, 0.02], BONE, n=5)
        if -3.6 < p.x < 3.0 and i % 2:  # (the processes out to each side)
            for s in (-1, 1): k.tube([p, p + Vector((0, s * 0.55, -0.1))], [0.13, 0.06], BONE, n=5)
    # The ribs: arching out and down to the ground, a few broken short, a few fallen.
    for j, x in enumerate([-3.0, -2.25, -1.5, -0.75, 0.0, 0.75, 1.5, 2.25]):
        top = min(spine, key=lambda p: abs(p.x - x))
        for s in (-1, 1):
            if (j, s) in ((2, 1), (6, -1)):
                # (Fallen out of the cage, lying in the ash.)
                y0 = top.y + s * (4.0 + 0.4 * j % 2)
                k.tube([(x - 0.8, y0, 0.1), (x + 0.3, y0 + s * 0.6, 0.18), (x + 1.6, y0 + s * 0.4, 0.12)], [0.15, 0.13, 0.07], BONE_D, n=6)
                continue
            reach = 3.1 - abs(x + 0.3) * 0.18
            pts = [top + Vector((0, s * 0.3, 0.05)), Vector((x + 0.15, top.y + s * reach * 0.5, top.z + 0.45)),
                   Vector((x + 0.35, top.y + s * reach * 0.92, top.z - 0.55)), Vector((x + 0.5, top.y + s * reach, 1.0)),
                   Vector((x + 0.6, top.y + s * reach * 0.86, -0.15))]
            if (j, s) in ((0, -1), (4, 1), (7, 1)): pts = pts[:3]  # (snapped off)
            k.tube(pts, [0.2, 0.18, 0.16, 0.13, 0.11][:len(pts)], BONE, n=6)
    # The skull, resting on its jaw at the end of the neck, its horns sweeping back.
    m = k.mark()
    k.ball(1.0, (0, 0, 0), scale=(1.05, 0.95, 0.72), paint=BONE)                      # (the braincase)
    k.box((2.5, 1.15, 0.7), (-1.6, 0, -0.42), rot=(0, 0, 90 * 0 + 0), paint=BONE, taper=0.7)  # (the snout)
    k.box((0.7, 1.0, 0.35), (-2.95, 0, -0.32), paint=BONE, taper=0.75)                # (the nose's tip)
    for s in (-1, 1):
        k.ball(0.32, (-0.55, s * 0.62, 0.18), scale=(1.2, 0.7, 0.85), paint=SOCKET)     # (the eye sockets)
        k.tube([(-0.95, s * 0.55, 0.45), (-0.2, s * 0.68, 0.52), (0.5, s * 0.6, 0.4)], [0.12, 0.16, 0.1], BONE, n=6)  # (the brow)
        k.tube([(0.4, s * 0.55, 0.45), (1.2, s * 0.95, 0.95), (2.0, s * 1.2, 1.3), (2.7, s * 1.25, 1.25)], [0.28, 0.22, 0.13, 0.02], BONE_D, n=7)  # (the horns)
        k.tube([(0.6, s * 0.75, -0.1), (1.3, s * 1.15, -0.2), (1.8, s * 1.35, -0.45)], [0.16, 0.1, 0.02], BONE_D, n=6)  # (the frills)
        k.ball(0.14, (-3.15, s * 0.3, -0.02), scale=(1.2, 0.8, 0.6), paint=SOCKET)        # (the nostrils)
        for t in range(6):  # (the teeth, upper)
            x = -2.9 + t * 0.42
            k.cyl(0.08, 0.0, 0.38 - t * 0.02, (x, s * (0.42 + t * 0.03), -0.4), rot=(180, 0, 0), n=5, paint=BONE)
    # (The lower jaw, dropped open on the ground.)
    jaw = k.mark()
    for s in (-1, 1): k.tube([(0.5, s * 0.55, 0), (-1.2, s * 0.5, 0.05), (-2.9, s * 0.3, 0.05)], [0.22, 0.17, 0.12], BONE, n=6, flat=(1.0, 1.6))
    k.tube([(-2.9, -0.3, 0.05), (-3.05, 0, 0.05), (-2.9, 0.3, 0.05)], 0.12, BONE, n=6)
    for s in (-1, 1):
        for t in range(5): k.cyl(0.07, 0.0, 0.3, (-2.7 + t * 0.45, s * (0.37 + t * 0.03), 0.12), n=5, paint=BONE)
    k.group(jaw, (0, 0, -0.75), (0, 14, 0))
    k.group(m, (-10.2, 0.5, 1.35), (0, -6, 28), 1.3)
    # The wings: the near one thrown up and half spread, its finger bones fanning down to the ground; the far one
    # folded flat in the ash.
    sh = min(spine, key=lambda p: abs(p.x + 2.6))
    s0 = sh + Vector((0, -0.8, 0.0))
    elbow, wrist = s0 + Vector((1.6, -2.4, 1.6)), s0 + Vector((0.3, -3.8, 4.2))
    k.tube([s0, elbow], [0.3, 0.24], BONE, n=7); k.ball(0.32, elbow, paint=BONE)
    k.tube([elbow, wrist], [0.24, 0.18], BONE, n=7); k.ball(0.26, wrist, paint=BONE)
    for f, tip in enumerate([(-2.2, -4.6, 5.6), (-3.6, -5.6, 2.6), (-2.0, -6.4, 0.6), (0.6, -6.0, 0.1)]):
        mid = (wrist + Vector(tip)) / 2 + Vector((0.3 * f - 0.6, -0.4, 0.6 - f * 0.1))
        k.tube([wrist, mid, Vector(tip)], [0.14, 0.1, 0.03], BONE, n=6)
    k.tube([wrist, wrist + Vector((0.3, 0.2, 0.75))], [0.12, 0.02], BONE, n=5)  # (the claw)
    s1 = sh + Vector((0.4, 0.9, -0.3))
    fold = [s1, Vector((-0.6, 3.6, 0.5)), Vector((2.4, 5.2, 0.25)), Vector((5.6, 5.4, 0.15))]
    k.tube(fold, [0.26, 0.2, 0.15, 0.06], BONE_D, n=6)
    for tip in [(-1.2, 6.6, 0.1), (1.0, 7.2, 0.1), (3.6, 7.0, 0.1)]: k.tube([fold[2], Vector(tip)], [0.1, 0.03], BONE_D, n=5)
    # (The hips and a hind leg, sprawled.)
    hip = min(spine, key=lambda p: abs(p.x - 3.2))
    k.box((1.5, 2.2, 0.55), hip + Vector((0, 0, -0.55)), rot=(0, 0, 10), paint=BONE, taper=0.7, bevel=0.1)
    for s in (-1, 1):
        knee, foot = hip + Vector((1.2, s * 1.9, -1.4)), hip + Vector((0.3, s * 3.0, -2.5))
        k.tube([hip + Vector((0, s * 0.8, -0.4)), knee], [0.28, 0.22], BONE, n=7); k.ball(0.28, knee, paint=BONE)
        k.tube([knee, foot], [0.2, 0.15], BONE, n=7)
        for c in (-0.5, 0, 0.5): k.tube([foot, foot + Vector((-0.8, s * 0.2 + c, -0.05)), foot + Vector((-1.2, s * 0.3 + c * 1.2, -0.25))], [0.08, 0.06, 0.01], BONE_D, n=5)
    # The ash and stones it lies in.
    for p in spine[::6]: k.ball(1.8, (p.x, p.y, -0.55), scale=(1.6, 1.4, 0.45), paint=ASH, jitter=0.25)
    for x, y, r in ((-6, -2.5, 0.9), (-1, 4.8, 1.1), (5, -3.2, 0.8), (9, 2.2, 0.7), (-10.5, 2.4, 0.8)):
        k.rock(r, (x, y, 0), paint=BASALT)
    k.export(OUT)

def obsidian():
    for v, seed in (('a', 3), ('b', 11)):
        k = Kit(f'lm_obsidian_{v}', seed=seed)
        shards = [(0, 0, 4.2, 0.9, 0), (1.1, 0.4, 2.6, 0.6, 16), (-0.9, 0.6, 3.0, 0.7, -14), (0.3, -1.0, 1.8, 0.5, 22), (-0.5, -0.6, 1.2, 0.4, -30)]
        if v == 'b': shards = [(0, 0, 3.0, 0.8, 8), (0.9, -0.3, 3.6, 0.7, -10), (-1.0, 0.2, 2.0, 0.6, 18), (0.2, 1.0, 1.4, 0.5, -24)]
        for x, y, h, r, lean in shards:
            k.cyl(r, 0.0, h, (x, y, -0.2), rot=(lean * 0.6, lean, k.r.random() * 360), n=5, paint=OBSID, jitter=0.06)
        for i in range(5):  # (the seams of fire at its foot)
            a = i / 5 * math.tau + k.r.random()
            k.box((0.9, 0.12, 0.08), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.0), rot=(0, 0, math.degrees(a) + 90), paint=LAVA)
        for i in range(4): k.rock(0.4 + k.r.random() * 0.3, (math.cos(i * 1.7) * 1.5, math.sin(i * 1.7) * 1.5, 0), paint=BASALT)
        k.export(OUT)

def basalt():
    k = Kit('lm_basalt', seed=5)
    import random
    rr = random.Random(5)
    for i in range(16):
        a, d = rr.random() * math.tau, rr.random() ** 0.6 * 1.9
        h = 3.6 - d * 1.2 + rr.random() * 0.9
        k.cyl(0.42, 0.4, max(0.5, h), (math.cos(a) * d, math.sin(a) * d, -0.1), rot=(rr.random() * 4, rr.random() * 4, rr.random() * 60), n=6, paint=BASALT)
    for i in range(5): k.box((0.7, 0.6, 0.35), (rr.uniform(-2.6, 2.6), rr.uniform(-2.6, 2.6), 0), rot=(rr.random() * 20, rr.random() * 20, rr.random() * 360), paint=BASALT, jitter=0.04)
    k.export(OUT)

def forge():
    """The Embervein forge: a squat hearth of red stone, its mouth aglow, a tall iron-banded chimney, an anvil on a
    stump, a quenching trough, bellows and a heap of slag."""
    k = Kit('lm_forge', seed=9)
    k.box((3.0, 2.4, 1.6), (0, 0.4, 0), paint=RED_STONE, bevel=0.08, jitter=0.03)
    k.box((3.3, 2.7, 0.3), (0, 0.4, 1.6), paint=IRON, bevel=0.05)
    k.box((1.4, 0.4, 0.8), (0, -0.85, 0.35), paint=Paint('#120805', dark=1.0, blotch=0.0))       # (the mouth)
    k.box((1.1, 0.2, 0.5), (0, -0.9, 0.4), paint=LAVA)                                           # (the fire in it)
    k.cyl(0.85, 0.6, 4.2, (0.5, 1.0, 1.9), n=8, paint=RED_STONE, jitter=0.03)                       # (the chimney)
    for z in (2.6, 3.8, 5.0): k.cyl(0.82 - (z - 1.9) * 0.06, 0.8 - (z - 1.9) * 0.06, 0.18, (0.5, 1.0, z), n=8, paint=IRON)
    k.cyl(0.62, 0.7, 0.35, (0.5, 1.0, 6.1), n=8, paint=IRON)
    k.disc(0.55, (0.5, 1.0, 6.44), n=8, paint=Paint('#120805', dark=1.0, blotch=0.0))
    for s in (-1, 1): k.box((0.5, 0.5, 2.0), (s * 1.6, -0.75, 0), paint=IRON, taper=0.85)   # (iron posts at the corners)
    # (The anvil on its stump.)
    k.cyl(0.45, 0.4, 0.55, (-1.0, -2.4, 0), n=8, paint=WOOD)
    k.box((0.9, 0.38, 0.25), (-1.0, -2.4, 0.55), paint=IRON, taper=0.7); k.box((1.1, 0.42, 0.22), (-1.0, -2.4, 0.78), paint=IRON)
    k.cyl(0.18, 0.0, 0.5, (-1.55, -2.4, 0.86), rot=(0, -90, 0), n=6, paint=IRON)
    k.box((0.08, 0.08, 0.5), (-0.8, -2.3, 1.0), rot=(0, 70, 20), paint=WOOD); k.box((0.25, 0.14, 0.14), (-0.62, -2.28, 1.05), paint=IRON)  # (a hammer laid on it)
    # (The trough, the bellows, the slag.)
    k.box((1.6, 0.7, 0.55), (1.6, -2.0, 0), paint=IRON, taper=0.95); k.box((1.4, 0.5, 0.05), (1.6, -2.0, 0.5), paint=Paint('#203038', dark=1.0))
    k.box((0.9, 1.1, 0.35), (-2.1, 0.8, 0.55), rot=(0, -15, 0), paint=LEATHER, taper=0.6); k.box((0.15, 0.6, 0.15), (-2.7, 0.8, 0.75), rot=(0, -15, 0), paint=WOOD)
    k.cyl(0.12, 0.12, 1.0, (-1.6, 0.8, 0.85), rot=(0, 90, 0), n=6, paint=IRON)
    for i in range(6): k.rock(0.35 + k.r.random() * 0.3, (2.4 + k.r.random() * 1.2, 1.2 + k.r.random() * 1.4, 0), paint=Paint('#1c1a1a', top='#3a3030', dark=0.6))
    for i in range(3): k.box((0.3, 0.3, 0.12), (2.6 + i * 0.25, 1.6, 0.1 + i * 0.02), paint=LAVA)
    for x, y in ((-2.3, -1.4), (-2.6, -0.8)): k.cyl(0.28, 0.3, 0.6, (x, y, 0), n=8, paint=IRON)  # (ingot barrels)
    k.export(OUT)

which = (sys.argv[sys.argv.index('--') + 2:] if '--' in sys.argv else sys.argv[2:])
for name, fn in (('skeleton', dragon_skeleton), ('obsidian', obsidian), ('basalt', basalt), ('forge', forge)):
    if not which or name in which: fn()
