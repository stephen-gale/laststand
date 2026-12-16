# The hand-built chunks' bridges (docs/zone-chunks.md): a rope bridge over the red canyons' gorges, planks lashed across
# two stringers between posts sunk at either lip, rope rails sagging between them. 16 m between the lips (the game
# stretches it to each gorge's span), 5 m across, its deck flat at ground level (z 0), along Y.
#
#   python scripts/blender/lm_bridge.py <out dir>
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]
PLANK = Paint('#7a5430', top='#a07440', dark=0.55, blotch=0.4, var='#5e4026', freq=2.2)
PLANK_D = Paint('#5a3c22', top='#7a5430', dark=0.5, blotch=0.35)
POST = Paint('#4e3420', top='#6e4c2e', dark=0.5, blotch=0.35, var='#3e2a1a')
ROPE = Paint('#b0915c', top='#cdb07a', dark=0.7, blotch=0.25, smooth=True)

HALF, WIDE, RAIL = 8.0, 5.0, 1.25  # (half the span, the deck's width, how high the rails hang at the posts)

k = Kit('lm_rope_bridge', seed=7)
# The deck: planks across, a little uneven, running out a metre onto each lip.
y, n = -HALF - 1.0, 0
while y <= HALF + 1.0:
    w = 0.42 + 0.06 * math.sin(n * 2.7)
    k.box((WIDE * (0.94 + 0.05 * math.sin(n * 1.9)), w, 0.12), loc=(0.08 * math.sin(n * 3.1), y, -0.04), rot=(0, 1.5 * math.sin(n * 1.3), 2.5 * math.sin(n * 2.1)), paint=PLANK if n % 3 else PLANK_D)
    y += w + 0.07; n += 1
# Two stringers under it, and a crossbeam at each lip.
for x in (-WIDE * 0.32, WIDE * 0.32):
    k.box((0.3, (HALF + 1.2) * 2, 0.3), loc=(x, 0, -0.34), paint=POST)
for s in (-1, 1):
    k.box((WIDE + 0.6, 0.35, 0.35), loc=(0, s * (HALF + 0.6), -0.3), paint=POST)
# Posts at the lips (and a lashing round each), the rope rails slung between them, hangers down to the deck.
for s in (-1, 1):
    for x in (-WIDE / 2 - 0.1, WIDE / 2 + 0.1):
        k.cyl(0.17, 0.13, 1.8, loc=(x, s * (HALF + 0.4), -0.4), n=7, paint=POST, jitter=0.02)
        k.cyl(0.21, 0.21, 0.16, loc=(x, s * (HALF + 0.4), 0.95), n=7, paint=ROPE)
for x in (-WIDE / 2 - 0.1, WIDE / 2 + 0.1):
    for h, sag in ((RAIL, 0.45), (RAIL * 0.55, 0.3)):
        pts = [(x, (t / 12 - 0.5) * 2 * (HALF + 0.4), h - sag * (1 - (t / 6 - 1) ** 2)) for t in range(13)]
        k.tube(pts, [0.05] * len(pts), paint=ROPE, n=5)
    for t in range(1, 16):
        yy = (t / 16 - 0.5) * 2 * (HALF + 0.4)
        top = RAIL - 0.45 * (1 - (yy / (HALF + 0.4)) ** 2)
        k.tube([(x, yy, 0.0), (x, yy, top)], [0.03, 0.03], paint=ROPE, n=4)
k.export(OUT)
