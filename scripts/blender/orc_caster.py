# Builds the Orc Doomcaller (mobs/orc_caster source GLB), the orcs' warlock, on top of the Orc Grunt: it opens the
# orc.blend that scripts/blender/orc.py writes (so any change to the grunt carries over), sets the axe, shield,
# pauldron and war-cloth aside, and gives him what the wiki's shadowcasters, summoners and warlocks share (reference
# brief: mobs/orc/reference-brief.md on the models branch): a long maroon robe from the belt to his ankles with a black
# hem, a stole hung round his neck and down his chest, a horned skull on his left shoulder, a braided black beard, a
# tall staff of black wood crowned with a horned skull and a burning violet orb, and violet shadowflame in his left
# fist. He keeps back and hurls shadow bolts.
#
#   python scripts/blender/orc_caster.py <dir holding orc.blend> <out dir>
#
# Writes <out>/orc_caster.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=f'{SRC}/orc.blend')
rig = bpy.data.objects['Orc_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
removed = bpy.data.collections['removed-original-parts']
for n in ['Orc_Axe', 'Orc_Shield', 'Orc_Pauldron_L', 'Orc_WarCloth']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
base = bpy.data.materials['orc']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
mat = base.copy(); mat.name = 'orc_caster'
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, sl in enumerate(o.data.materials):
            if sl == base: o.data.materials[i] = mat
K.setup(rig, tex, mat)
K.rig = rig

# ---- His atlas: the grunt's, new swatches for the robe, stole, bone and staff ----
ROBE_D, ROBE, ROBE_L = rgb(46, 10, 24), rgb(112, 24, 46), rgb(176, 64, 84)
BLK_D, BLK = rgb(18, 14, 16), rgb(64, 54, 58)
GOLD_D, GOLD = rgb(120, 84, 30), rgb(222, 178, 84)
S_ROBE, S_BONE, S_STOLE, S_BARK = (3, 0), (3, 1), (3, 2), (3, 3)
S_HAIR, S_SKIN, S_EYE, S_STRAP = (0, 1), (0, 5), (0, 4), (0, 6)
blot = lambda a=0.07: K.blotch(K.SH, K.SW, amt=a)
# The robe: v from the hem (0) to the belt (1). Maroon, darker at the hem and down the folds, a black hem band with a
# thin gold line above it.
def robe_fn(u, v):
    col = mix(ROBE_D, ROBE, ss(0.0, 0.7, v)) * blot(0.08) * (1 - 0.3 * (0.5 + 0.5 * np.cos(u * math.pi * 16)) * ss(0.6, 0.1, v))
    col = mix(col, BLK_D, 1 - ss(0.12, 0.15, v))
    return mix(col, GOLD, (np.abs(v - 0.17) < 0.012) * 1.0)
paint(S_ROBE, robe_fn)
# The stole: black, edged in maroon, a gold rune down it.
def stole_fn(u, v):
    col = mix(BLK_D, BLK, ss(0, 0.8, v)) * blot(0.05)
    col = mix(col, ROBE, ss(0.32, 0.38, np.abs(u - 0.5)))
    rune = (np.abs(u - 0.5) < 0.06) * (np.abs(((v * 5) % 1) - 0.5) < 0.3) * ss(0.1, 0.15, v)
    return mix(col, GOLD, rune * 0.9)
paint(S_STOLE, stole_fn)
paint(S_BONE, lambda u, v: mix(rgb(140, 124, 94), rgb(236, 226, 196), ss(0.0, 0.75, v)) * blot(0.05))
paint(S_BARK, lambda u, v: mix(rgb(26, 18, 16), rgb(84, 60, 44), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))
im = K.save('orc_caster_texture', f'{OUT}/orc_caster_texture.png'); im.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = im
glow = K.glow('orc_caster_glow', (0.55, 0.15, 1.0), 2.0)

# ---- New parts, designed in the upright T-pose (Part.build(carry=True) carries each to where the hunch put it) ----
def rest0(n):
    f = list(rig[f'rest0_{n}']); return rig.matrix_world @ Matrix([f[0:4], f[4:8], f[8:12], f[12:16]])
HEAD0 = rest0('head').to_translation()
H0 = HEAD0 + V(0, -0.02, 0.17)
def hp(x, f, z): return tuple(H0 + V(x, -f, z))
HB = {'head': 1.0}

# The robe: from the belt to his ankles, flaring; each vertex follows the hips at the top and, lower down, more and
# more the leg on its own side (the middle of the front and back between the two), so it swings as he walks.
robe = Part('Orc_Robe')
NS = 16
RINGS = [(0.62, 0.3, 0.27), (0.44, 0.33, 0.29), (0.26, 0.37, 0.32), (0.08, 0.41, 0.35)]
rv, rw, rf, ruv = [], [], [], []
for j, (z, rx, ry) in enumerate(RINGS):
    for k in range(NS):
        a = 2 * math.pi * k / NS
        x, y = math.sin(a) * rx, -math.cos(a) * ry
        rv.append(V(x, y + 0.01, z))
        t = j / (len(RINGS) - 1)
        side = ss(-0.12, 0.12, x / rx * 0.3)
        legw = t * 0.85
        lower = 'lowerleg' if j == len(RINGS) - 1 else 'upperleg'
        w = {'hips': 1 - legw}
        if legw > 0:
            if side > 0.001: w[f'{lower}.l'] = legw * side
            if side < 0.999: w[f'{lower}.r'] = legw * (1 - side)
        rw.append(w)
for j in range(len(RINGS) - 1):
    for k in range(NS):
        a, b = j * NS + k, j * NS + (k + 1) % NS
        rf.append((a, b, b + NS, a + NS))
        v0, v1 = 1 - j / (len(RINGS) - 1), 1 - (j + 1) / (len(RINGS) - 1)
        ruv.append([K.swatch_uv(S_ROBE, k / NS, v0), K.swatch_uv(S_ROBE, (k + 1) / NS, v0), K.swatch_uv(S_ROBE, (k + 1) / NS, v1), K.swatch_uv(S_ROBE, k / NS, v1)])
# (the inside, so it isn't see-through from below)
n0 = len(rv)
rv += [p * 1.0 + V(0, 0, 0) for p in rv[:n0]]; rw += rw[:n0]
rv[n0:] = [V(p.x * 0.96, p.y * 0.96, p.z) for p in rv[n0:]]
for (a, b, c, d), u in zip(list(rf), list(ruv)):
    rf.append((a + n0, d + n0, c + n0, b + n0)); ruv.append([u[0], u[3], u[2], u[1]])
robe.add(rv, rf, ruv, rw)
robe.build(smooth=True)

# The stole: two black strips round the back of his neck and down his chest, a gold rune on each.
stole = Part('Orc_Stole')
CH0 = rest0('chest').to_translation()
for s in (1, -1):
    blade_geo(stole, S_STOLE, (s * 0.12, -0.21, 1.25), V(s * 0.02, -0.05, -1), V(1, 0, 0), 0.52, 0.12, t=0.03, bones={'chest': 1.0},
              bend=V(0, -0.06, 0), profile=(1.0, 1.0, 1.0, 1.0, 0.8))
    tube(stole, S_STOLE, [(s * 0.12, -0.2, 1.25), (s * 0.2, 0.0, 1.3), (s * 0.1, 0.14, 1.3), (0, 0.17, 1.28)], [0.035] * 4, {'chest': 1.0}, sides=6)
stole.build(carry=True)

# A horned skull on his left shoulder, strapped on: a beast's skull, its horns curling back.
skull = Part('Orc_SkullPad')
SHL = rest0('upperarm.l').to_translation()
SKB = {'upperarm.l': 0.8, 'chest': 0.2}
SC = SHL + V(0.08, -0.02, 0.12)
ball(skull, S_BONE, tuple(SC), (0.13, 0.15, 0.09), SKB, rings=5, sides=10)
ball(skull, S_BONE, tuple(SC + V(0, -0.13, -0.03)), (0.07, 0.08, 0.05), SKB, rings=4, sides=8)  # (the snout)
for s in (1, -1):
    ball(skull, S_HAIR, tuple(SC + V(s * 0.05, -0.12, 0.02)), (0.025, 0.02, 0.022), SKB, rings=3, sides=6)  # (eye sockets)
    tube(skull, S_BONE, [tuple(SC + V(s * 0.08, 0.0, 0.05)), tuple(SC + V(s * 0.15, 0.06, 0.13)), tuple(SC + V(s * 0.13, 0.15, 0.17)), tuple(SC + V(s * 0.08, 0.2, 0.12))],
         [0.035, 0.028, 0.018, 0.0], SKB, sides=6)
skull.build(carry=True)

# A braided black beard from the chin, bound with a gold ring.
beard = Part('Orc_Beard')
tube(beard, S_HAIR, [hp(0, 0.17, -0.17), hp(0, 0.18, -0.24), hp(0, 0.16, -0.32), hp(0, 0.14, -0.38)], [0.045, 0.04, 0.03, 0.0], HB, sides=7)
tube(beard, S_STOLE, [hp(0, 0.18, -0.25), hp(0, 0.175, -0.28)], [0.045, 0.045], HB, sides=7)
beard.build(carry=True)

# The staff, in his right fist (built in the weapon slot's upright frame, tilted to stand upright as a staff is held):
# black wood, a horned beast's skull at its head with a violet orb burning between the horns, bound with maroon cloth.
HS = rest0('handslot.r') @ Matrix.Rotation(math.radians(float(os.environ.get('STAFF_TURN', '75'))), 4, 'Z')  # (the slot's +Y points forward out of the fist; turned toward the shoulder, the staff stands upright as the arm hangs)
def sp(y, x=0.0, z=0.0): return tuple(HS @ V(x, y, z))
RH = {'hand.r': 1.0}
staff = Part('Orc_Staff')
tube(staff, S_BARK, [sp(-0.6), sp(-0.1, 0.02), sp(0.4, -0.02), sp(0.9, 0.02), sp(1.15)], [0.032, 0.036, 0.034, 0.036, 0.04], RH, sides=6)
tube(staff, S_ROBE, [sp(0.92), sp(1.04)], [0.048, 0.048], RH, sides=6)
SK = V(*sp(1.22))
UP = (V(*sp(1.3)) - V(*sp(1.2))).normalized()
FWD = (HS.to_3x3() @ V(0, 0, 1)).normalized()
ball(staff, S_BONE, tuple(SK), (0.09, 0.09, 0.09), RH, rings=5, sides=8)
ball(staff, S_BONE, tuple(SK + FWD * 0.09 - UP * 0.02), (0.05, 0.05, 0.05), RH, rings=4, sides=6)
SIDE = UP.cross(FWD).normalized()
for s in (1, -1):
    tube(staff, S_BONE, [tuple(SK + SIDE * s * 0.06 + UP * 0.03), tuple(SK + SIDE * s * 0.15 + UP * 0.12), tuple(SK + SIDE * s * 0.12 + UP * 0.26), tuple(SK + SIDE * s * 0.05 + UP * 0.32)],
         [0.035, 0.027, 0.017, 0.0], RH, sides=6)
staff.build(carry=True)
orb = Part('Orc_Orb', glow)
ball(orb, S_EYE, tuple(SK + UP * 0.22), 0.1, RH, rings=5, sides=8)
orb.build(carry=True, smooth=True)
# Shadowflame in his left fist: a violet ball of fire with tongues licking up from it.
flame = Part('Orc_Shadowflame', glow)
HL = rest0('hand.l').to_translation() + V(0.26, -0.03, 0.0)  # (just past his knuckles)
LH = {'hand.l': 1.0}
ball(flame, S_EYE, tuple(HL), 0.1, LH, rings=4, sides=8)
for k, (dx, dy) in enumerate([(0.03, 0.0), (-0.03, 0.03), (0.0, -0.035)]):
    tube(flame, S_EYE, [tuple(HL + V(dx, dy, 0.03)), tuple(HL + V(dx * 1.6, dy * 1.6, 0.14)), tuple(HL + V(dx * 0.6, dy * 0.6, 0.25 - 0.04 * k))], [0.05, 0.03, 0.0], LH, sides=5)
flame.build(carry=True, smooth=True)

K.export('Orc', OUT, 'orc_caster')
