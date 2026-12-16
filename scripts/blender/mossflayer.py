# Builds the Mossrot Shambler (mobs/mossflayer source GLB) in Blender, headless, on the troll's build: Steve's "moss
# flayers", the undead trolls of a rotting forest tribe (Classic's Mossflayer trolls of Zul'Mashar, whose census is
# mostly the risen dead: Infected, Unliving and Zombie Mossflayers, Abducters, Rogues; mobs/mossflayer/reference-brief.md
# on the models branch). Opens scripts/blender/troll.py's troll.blend (its rig, body, head, hands and every clip), sets
# every role's kit aside, and makes him one of the dead:
#   - hunched further, the arms left empty: he claws;
#   - bleached parchment skin bound in grey-brown grave wraps up the arms, legs and trunk, the bare feet gone moss green;
#   - a shock of dead-white hair: the mohawk bleached, and long white muttonchops and a chin tuft hanging from the jaw;
#   - a matted hide thrown over his right shoulder with moss growing on it, rust-red rags at the belt;
#   - the eyes a dim, sickly green glow (a second material, mossflayer_glow, so the game keeps its light).
# The living tribe (the Mossrot Cannibal) is a palette of the troll's witch doctor (troll-moss_texture.png, painted by
# troll.py's TRIBES), not this script.
#
#   python scripts/blender/troll.py <KayKit Adventurers dir> <troll dir>      (first: writes troll.blend)
#   python scripts/blender/mossflayer.py <troll dir>/troll.blend <out dir>
#
# Writes <out>/mossflayer.glb, mossflayer.blend and mossflayer_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, rgb, ss, mix, paint, recolour, tube, ball, blade_geo, Part

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
BLEND, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)

KITS = ['Troll_Spear', 'Troll_Pauldron', 'Troll_Axe', 'Troll_AxeSling', 'Troll_Mask', 'Troll_Skirt', 'Troll_Staff',
        'Troll_Charm', 'Troll_Necklace']
mat = K.open_parent(BLEND, 'mossflayer', hide=KITS, rig_name='Troll_Rig', base_mat='troll')
rig = K.rig

# troll.py's swatches (row, column), and the spare ones this script takes over for its own parts.
S_TORSO, S_SLEEVE, S_HAND, S_FOOT = (1, 0), (1, 1), (2, 7), (2, 3)
S_STRAP, S_STRAP2, S_TROUSER, S_TRIM, S_BUCKLE = (0, 6), (0, 7), (1, 7), (1, 2), (0, 3)
S_HEAD, S_HAIR, S_TUSK, S_EYE, S_SKIN = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5)
S_LOIN, S_NOSE, S_EARIN, S_CLAW = (1, 3), (3, 0), (2, 4), (2, 6)
S_HIDE, S_MOSS, S_BEARD, S_RAG = (2, 0), (3, 1), (2, 5), (1, 4)  # (the witch doctor's mask, shrunken head, skirt; wood)

# ---- The palette (from the census sheet: the risen Mossflayers) ----
SKIN = (rgb(112, 98, 72), rgb(196, 180, 140), rgb(240, 230, 200))   # bleached parchment
WRAP = (rgb(118, 100, 74), rgb(200, 184, 148))                      # grave wraps, dirty linen
FEET = (rgb(58, 74, 34), rgb(124, 146, 72))                         # moss-green feet
HAIR = (rgb(128, 128, 120), rgb(250, 250, 242))                     # dead white
LEATHER = (rgb(40, 28, 20), rgb(104, 72, 48))
RUST = (rgb(90, 30, 20), rgb(170, 70, 44))                          # the accent: rust-red rags and bracers
HIDE = (rgb(62, 44, 30), rgb(138, 104, 70))
MOSS = (rgb(40, 62, 22), rgb(120, 156, 60))
rng = np.random.default_rng(11)
def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)

def wraps(u, v, base, n=9, tilt=0.35, depth=0.6):
    """Bands of wrapping across a swatch: dark seams between pale bands, a little crooked, each band's own shade.
    (tilt = n: slanted half and half, so the bands ring a limb whichever way its UVs run: the arms run along u, the
    shins along v, both on the sleeve swatch.)"""
    x = v * n + u * tilt
    k = np.floor(x); f = x - k
    shade = 0.82 + 0.18 * np.sin(k * 12.9898) ** 2
    seam = 1 - depth * (1 - ss(0.0, 0.14, f)) * ss(0.0, 0.03, f) - depth * 0.6 * ss(0.86, 1.0, f)
    return base * shade * seam

def skin_wrapped(u, v):
    col = mix(SKIN[0], SKIN[1], ss(0.0, 0.7, v)) + (SKIN[2] - SKIN[1])[None, None] * ss(0.75, 1.0, v) * 0.5
    col = col * mot(0.07)
    w = wraps(u, v, mix(WRAP[0], WRAP[1], ss(0.0, 0.8, v)) * mot(0.05), n=7, tilt=7)
    band = ss(0.3, 0.6, np.abs(np.sin((v + u) * 1.6 * math.pi)))  # (stretches of bare skin between wrappings)
    return mix(col, w, 0.35 + 0.6 * band)

paint(S_TORSO, lambda u, v: mix(mix(SKIN[0], SKIN[1], ss(0.2, 0.7, v)) * mot(0.07),
                                wraps(u, v, mix(WRAP[0], WRAP[1], ss(0.1, 0.9, v)), n=14), (1 - ss(0.46, 0.54, v)) * 0.9))  # (the belly bound)
paint(S_SLEEVE, skin_wrapped)
recolour(*S_HAND, SKIN[0] * 0.9, SKIN[1], 0.05)
recolour(*S_FOOT, FEET[0], FEET[1], 0.08)
paint(S_SKIN, lambda u, v: (mix(SKIN[0], SKIN[1], ss(0.0, 0.65, v)) + (SKIN[2] - SKIN[1])[None, None] * ss(0.7, 1.0, v) * 0.6) * mot(0.06))
recolour(*S_STRAP, LEATHER[0], LEATHER[1], 0.06); recolour(*S_STRAP2, *RUST, 0.08)
paint(S_TROUSER, lambda u, v: wraps(u, v, mix(WRAP[0] * 0.9, WRAP[1], ss(0.0, 0.9, v)) * mot(0.08), n=8, tilt=0.6))
recolour(*S_TRIM, WRAP[0], rgb(170, 154, 124)); recolour(*S_BUCKLE, rgb(110, 96, 70), rgb(220, 206, 172))
# The head: parchment, sunken dark round the eyes, a grey jaw; no war paint (the dead don't keep it up).
def head_fn(u, v):
    col = mix(SKIN[0], SKIN[1], ss(0.0, 0.55, v)); col = mix(col, SKIN[2], ss(0.6, 0.95, v) * 0.3)
    col = col * (0.8 + 0.2 * ss(0.0, 0.4, v)) * mot(0.06)
    sunk = ss(0.6, 0.7, u) * ss(0.48, 0.55, v) * (1 - ss(0.68, 0.76, v))
    return mix(col, rgb(70, 60, 50), sunk * 0.55)
paint(S_HEAD, head_fn)
paint(S_NOSE, lambda u, v: mix(SKIN[0], SKIN[1], ss(0, 0.7, v)) * mot(0.04) + 0.06 * ss(0.85, 1, v))
paint(S_EARIN, lambda u, v: mix(SKIN[0] * 0.6, SKIN[0] * 1.1, ss(0, 0.8, v)))
paint(S_HAIR, lambda u, v: mix(HAIR[0], HAIR[1], ss(0.0, 0.7, v)) * (1 - 0.3 * ss(0.4, 1, np.abs(u - 0.5) * 2))
      + 0.05 * (np.abs(u - 0.4) < 0.05) * ss(0.3, 1, v))
paint(S_BEARD, lambda u, v: mix(HAIR[0], HAIR[1], ss(0.0, 0.8, 1 - v)) * (0.85 + 0.15 * (np.sin(u * 50) > 0)))
paint(S_TUSK, lambda u, v: mix(rgb(120, 100, 70), rgb(210, 196, 160), ss(0, 0.6, v)) + 0.06 * ss(0.8, 1, v))
paint(S_CLAW, lambda u, v: mix(rgb(30, 26, 22), rgb(190, 176, 150), ss(0.1, 0.9, v)))
paint(S_EYE, lambda u, v: mix(rgb(220, 255, 150), rgb(90, 150, 40), ss(0.1, 0.9, np.hypot(u - 0.5, v - 0.5) * 2)))
def loin(u, v):  # rust-red rags, frayed and darker at the hem
    col = mix(RUST[0], RUST[1], ss(0.0, 0.9, v)) * mot(0.1)
    return col * (0.75 + 0.25 * ss(0.05, 0.2, v)) * (0.88 + 0.12 * (np.sin(u * 23 + v * 4) > 0))
paint(S_LOIN, lambda u, v: mix(LEATHER[0], LEATHER[1], ss(0.0, 0.9, v)) * mot(0.1) * (0.8 + 0.2 * ss(0.05, 0.2, v)))
paint(S_RAG, loin)
paint(S_HIDE, lambda u, v: mix(HIDE[0], HIDE[1], ss(0.0, 0.85, v)) * mot(0.12) * (0.85 + 0.15 * (np.sin(u * 40 + v * 9) > 0)))
paint(S_MOSS, lambda u, v: mix(MOSS[0], MOSS[1], ss(0.0, 0.9, v)) * mot(0.18))
K.finish_atlas('mossflayer_texture', f'{OUT}/mossflayer_texture.png')

# ---- The eyes glow: the face's eye faces moved onto a second material ----
glow = K.glow('mossflayer_glow', (0.62, 1.0, 0.32), 0.7)
face = bpy.data.objects['Troll_Face']
face.data.materials.append(glow)
uvd = face.data.uv_layers.active.data
for p in face.data.polygons:
    u = sum(uvd[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvd[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_EYE: p.material_index = 1

# ---- Hunched further: the spine and chest bent on forward, the head tipped back to look ahead ----
for n in KITS:  # (the set-aside kits stay as they were; only the shown troll is re-posed)
    bpy.data.objects[n].name = 'Kit_' + n[6:]
K.rest_pose_apply('Troll', {'spine': 10, 'chest': 8, 'head': -18})
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
# The face, measured: the jaw's underside and the front of the muzzle, so the beard hangs from them.
fv = [face.matrix_world @ v.co for v in face.data.vertices]
jaw_z = min(p.z for p in fv); front_y = min(p.y for p in fv)
print('MOSS face', round(jaw_z, 3), round(front_y, 3), [round(min(p.x for p in fv), 3), round(max(p.x for p in fv), 3)])
HB = {'head': 1.0}

# Muttonchops: thick white locks from the jaw's sides, down and a little out; a tuft under the chin.
beard = Part('Troll_Beard')
JY = front_y + float(os.environ.get('JAW_BACK', '0.22'))  # (how far back from the muzzle's tip the jaw's sides are)
for s in (1, -1):
    for k, (dx, dz, L, w) in enumerate([(0.1, 0.1, 0.3, 0.1), (0.12, 0.02, 0.36, 0.11), (0.09, -0.04, 0.3, 0.09)]):
        root = V(s * dx, JY + 0.03 * k, jaw_z + dz + 0.06)
        D = V(s * (0.35 + 0.1 * k), -0.12, -1)
        blade_geo(beard, S_BEARD, tuple(root), D, V(0, 1, 0), L, w, t=0.05, bones=HB, bend=V(s * 0.03, -0.05, 0.02),
                  profile=(0.9, 1.0, 0.9, 0.6, 0.0))
for dx in (-0.04, 0.04):
    blade_geo(beard, S_BEARD, (dx, front_y + 0.12, jaw_z + 0.04), V(dx * 2, -0.25, -1), V(1, 0, 0), 0.22, 0.08, t=0.05, bones=HB,
              bend=V(0, -0.06, 0), profile=(0.9, 1.0, 0.85, 0.5, 0.0))
beard.build(smooth=True)

# A matted hide over the right shoulder: a lumpy pad hanging down the arm and back, ragged tufts at its edge, moss on top.
hide = Part('Troll_Hide')
SR = bh('upperarm.r'); CH = bh('chest')
UA = {'upperarm.r': 1.0}
ball(hide, S_HIDE, tuple(SR + V(-0.06, 0.02, 0.08)), (0.2, 0.19, 0.09), UA, rings=5, sides=10)
ball(hide, S_HIDE, tuple(SR + V(0.08, 0.1, 0.04)), (0.16, 0.16, 0.08), {'chest': 1.0}, rings=4, sides=8)
for k in range(7):
    a = math.radians(-70 + 140 * k / 6)
    root = SR + V(-0.06 + math.sin(a) * 0.14 * -1, 0.02 + math.cos(a) * 0.15 * -1, 0.04)
    root = SR + V(-0.06 - 0.2 * math.cos(a), 0.02 - 0.17 * math.sin(a), 0.03)
    out = V(-math.cos(a), -math.sin(a), 0)
    blade_geo(hide, S_HIDE, tuple(root), out * 0.35 + V(0, 0, -1), out.cross(V(0, 0, 1)), 0.16 + 0.04 * (k % 2), 0.09, t=0.04,
              bones=UA, bend=out * 0.04, profile=(1.0, 1.0, 0.8, 0.5, 0.0))
for k, (dx, dy) in enumerate([(-0.04, -0.06), (-0.12, 0.04), (0.02, 0.06), (0.1, 0.12)]):
    ball(hide, S_MOSS, tuple(SR + V(dx, dy, 0.15 - 0.02 * k)), (0.07, 0.07, 0.035), UA if k < 3 else {'chest': 1.0}, rings=3, sides=7)
hide.build()

# Rags at the belt: two rust-red strips hanging at the hips over the wraps, frayed into points.
rags = Part('Troll_Rags')
for s, y in ((1, -0.12), (-1, 0.05)):
    blade_geo(rags, S_RAG, (s * 0.2, y, 0.64), V(s * 0.15, 0, -1), V(0, 1, 0), 0.34, 0.12, t=0.03, bones={'hips': 1.0},
              bend=V(s * 0.03, 0, 0), profile=(1.0, 1.0, 0.9, 0.7, 0.2))
rags.build()

K.export('Troll', OUT, 'mossflayer')
