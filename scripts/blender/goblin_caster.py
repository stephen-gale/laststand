# Builds the Goblin Fireslinger (mobs/goblin_caster source GLB), the goblins' caster, on top of the Goblin Prospector:
# it opens the goblin.blend that scripts/blender/goblin.py writes (so any change to the goblin carries over), sets the
# pickaxe aside, and kits him out as the wiki's goblin geologists, foremen and taskmasters are (reference brief:
# mobs/goblin/reference-brief.md on the models branch): a blazing fireball held up in his right hand, brass goggles
# pushed up on his brow, a satchel of black powder bombs on his hip, and a foreman's rust-orange vest striped in
# dark brown, so he stands apart from the mustard diggers.
#
#   python scripts/blender/goblin_caster.py <dir holding goblin.blend> <out dir>
#
# Writes <out>/goblin_caster.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
mat = K.open_parent(f'{SRC}/goblin.blend', 'goblin_caster', hide=['Goblin_Pick'], rig_name='Goblin_Rig', base_mat='goblin')
rig = K.rig
up = K.up

# ---- His atlas: the goblin's, the vest a foreman's rust orange, new swatches for his brass, glass and bombs ----
blot = lambda a=0.06: K.blotch(K.SH, K.SW, amt=a)
VD, VM, VL, ST = rgb(120, 40, 10), rgb(220, 96, 30), rgb(250, 170, 90), rgb(60, 28, 14)
def vest(u, v):
    col = mix(VD, VM, ss(0.0, 0.55, v)); col = mix(col, VL, ss(0.8, 1.0, v) * 0.5)
    band = ss(0.42, 0.5, np.abs(((v * 3.0) % 1) - 0.5) * 2)
    return mix(col, ST[None, None] * np.ones_like(col), band * 0.85) * blot(0.05)
paint((1, 0), vest); paint((2, 6), vest)
S_BRASS, S_GLASS, S_BOMB, S_SATCHEL, S_FUSE = (2, 0), (3, 0), (3, 1), (3, 2), (3, 3)
paint(S_GLASS, lambda u, v: mix(rgb(40, 90, 110), rgb(150, 230, 240), ss(0.2, 0.9, v)) + 0.35 * (np.hypot(u - 0.35, v - 0.7) < 0.12))
paint(S_BOMB, lambda u, v: mix(rgb(16, 16, 20), rgb(80, 82, 92), ss(0.3, 1.0, v)) + 0.25 * (np.hypot(u - 0.4, v - 0.78) < 0.08))
paint(S_SATCHEL, lambda u, v: mix(rgb(70, 46, 26), rgb(150, 108, 66), ss(0.0, 0.8, v)) * blot(0.06))
paint(S_FUSE, lambda u, v: mix(rgb(120, 100, 70), rgb(210, 190, 140), ss(0.0, 0.8, v)))
K.finish_atlas('goblin_caster_texture', f'{OUT}/goblin_caster_texture.png')
fire = K.glow('goblin_glow', (1.0, 0.42, 0.05), 2.2)   # (the fireball: its name ends _glow, so the game keeps its light)
core = K.glow('goblin_core_glow', (1.0, 0.85, 0.35), 3.5)

HB, CB = {'head': 1.0}, {'chest': 1.0}
H0 = V(0, -0.03, 1.44)  # (the goblin's head centre, upright, as goblin.py built it)

# Goggles pushed up on his brow: two thick brass rims with pale glass, a leather strap round the skull.
gg = Part('Goblin_Goggles')
for s in (1, -1):
    c = H0 + V(s * 0.075, -0.175, 0.15)
    tube(gg, S_BRASS, [tuple(c + V(0, 0.02, 0)), tuple(c + V(0, -0.02, 0)), tuple(c + V(0, -0.035, 0))], [0.055, 0.058, 0.05], HB, sides=10)
    ball(gg, S_GLASS, tuple(c + V(0, -0.03, 0)), (0.046, 0.014, 0.046), HB, rings=3, sides=10, front=(0, -1, 0))
strap = [tuple(H0 + V(math.cos(a) * 0.205, math.sin(a) * 0.2 - 0.0, 0.15 - 0.03 * max(0, math.sin(a)))) for a in np.linspace(0, 2 * math.pi, 17)]
tube(gg, (0, 6), strap, [0.022] * 17, HB, sides=5, cap_end=False)
gg.build(carry=True)

# A satchel on his left hip on a strap, two black bombs with fuses poking out of it.
sa = Part('Goblin_Satchel')
HP = {'hips': 1.0}
slab(sa, S_SATCHEL, [V(0.17, -0.1, 0.5), V(0.27, -0.1, 0.5), V(0.27, 0.1, 0.5), V(0.17, 0.1, 0.5),
                     V(0.16, -0.11, 0.68), V(0.28, -0.11, 0.68), V(0.28, 0.11, 0.68), V(0.16, 0.11, 0.68)], HP)
for dy in (-0.05, 0.05):
    c = V(0.22, dy, 0.72)
    ball(sa, S_BOMB, tuple(c), 0.06, HP, rings=5, sides=8)
    tube(sa, S_FUSE, [tuple(c + V(0, 0, 0.05)), tuple(c + V(0.01, 0.01, 0.1)), tuple(c + V(0.03, 0.0, 0.13))], [0.012, 0.01, 0.006], HP, sides=4)
sa.build(carry=True)

# The fireball, held up in his right palm (on the hand bone, so it follows the cast): a bright core in a ball of
# flame, licks of fire rising off it.
fb = Part('Goblin_Fireball', fire)
hb = K.rig.data.bones['hand.r']
fbk = Part('Goblin_FireCore', core)
def fire_parts(c):
    ball(fb, (3, 0), tuple(c), 0.12, {'hand.r': 1.0}, rings=5, sides=10)
    for k in range(7):
        a = 2 * math.pi * k / 7
        d = V(math.cos(a) * 0.45, math.sin(a) * 0.45, 1.0)
        blade_geo(fb, (3, 0), tuple(c + V(math.cos(a) * 0.06, math.sin(a) * 0.06, 0.04)), d, V(-math.sin(a), math.cos(a), 0), 0.16 + 0.04 * (k % 2), 0.07, t=0.04,
                  bones={'hand.r': 1.0}, bend=V(0, 0, 0.02), profile=(0.8, 1.0, 0.8, 0.5, 0.0))
    ball(fbk, (3, 0), tuple(c), 0.065, {'hand.r': 1.0}, rings=4, sides=8)
# (the hand's world position on the hunched rest pose: the fireball sits just past the knuckles, a little above)
hand_tail = K.rig.matrix_world @ hb.tail_local
fire_parts(hand_tail + V(-0.03, -0.16, 0.0))
fb.build(smooth=True); fbk.build(smooth=True)

K.export('Goblin', OUT, 'goblin_caster')
