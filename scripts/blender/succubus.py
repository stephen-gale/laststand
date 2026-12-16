# Builds the succubus (models/succubus source GLB; in game the Shadowlash Temptress) in Blender, headless, from
# KayKit's Rogue: her rig, head, body, arms and legs and every one of the Adventurers' animations, kept; her cape,
# crossbows, knives and throwable set aside. As the Classic succubi (reference brief: mobs/succubus/reference-brief.md
# on the models branch; the warlock's minion, Mistress Nagmara, the Hederine Initiates, Moora, Salia, the Blood
# Steward of Kirtonos all share one model):
#   - lavender skin darkening to magenta down the arms and legs, glowing pale-cyan eyes, black hair to the shoulders;
#   - two great curved horns from the brow, back and up; small pointed ears;
#   - big bat wings off her shoulder blades (on new wing bones, their beat keyed into the clips the game plays),
#     purple membrane with paler spots between dark finger bones, the top finger rising above her head;
#   - as the census dresses them: a black leather top over the bust (teal rims, straps over the shoulders), her
#     midriff, back, shoulders and thighs bare, a high-cut bottom with short flaps front and back, a teal choker, arm
#     bands, bracers on both forearms;
#   - black greaves from the knee down studded with spikes, ending in big cloven hooves;
#   - a long thin tail with a row of spines and a spade tip (new tail bones, its sway keyed);
#   - a whip in her right hand: a short grip and a long lash on a chain of new bones, its swing keyed from the hand's
#     own motion (trailing, hanging, lying on the ground) and cracked forward at the attack's impact.
# One material (the Rogue's atlas, repainted) plus the glow (succubus_glow, the eyes).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/succubus.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/succubus.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/succubus.blend,
# <out>/succubus_texture.png and two colour variants' atlases (succubus-variant-a/-b_texture.png: Salia's crimson
# and Rakaiah's pale ivory).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, blade_geo, tube, ball, slab
from nelfkit import load, set_aside
from body import slim_body, BODY
from head import ground_head, HEAD

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'
P = 'Succubus'
NAME = 'succubus'

rig = load(SRC, f'{P}_Rig')
set_aside(['Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere'])
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight', 'LegLeft', 'LegRight']:
    bpy.data.objects[f'Rogue_{a}'].name = f'{P}_{a}'
BASE = [bpy.data.objects[f'{P}_{a}'] for a in ['Head', 'Body', 'ArmLeft', 'ArmRight', 'LegLeft', 'LegRight']]

mat = bpy.data.materials['rogue_texture']; mat.name = NAME
px = K.setup(rig, bpy.data.images['rogue_texture'], mat)
SW, SH = K.SW, K.SH
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local

# ---- The shared slim body and head first; her new parts are fitted to the measured result ----
slim_body(rig, BASE, dict(BODY, torso=(0.6, 0.66), limbs=0.6, hands=0.76))  # (Steve 2026-12-16: skinnier than the shared S3)
ground_head(rig, BASE, dict(HEAD, ear=0.6))
for o in BASE: o.data.update()

# ---- Palettes ----
PALETTES = {  # (the Classic default: lavender; and the two colour variants seen in the census)
    'main': dict(skin=(rgb(120, 70, 168), rgb(226, 178, 246)), limb=(rgb(86, 26, 96), rgb(176, 84, 170)),
                 hair=(rgb(8, 6, 18), rgb(60, 56, 104)), leather=(rgb(14, 12, 24), rgb(70, 62, 96)),
                 trim=(rgb(20, 110, 120), rgb(110, 240, 230)), wing=(rgb(46, 20, 70), rgb(120, 60, 150), rgb(214, 120, 200)),
                 horn=(rgb(30, 16, 34), rgb(120, 70, 120)), eye=rgb(150, 236, 255)),
    'variant-a': dict(skin=(rgb(150, 30, 36), rgb(250, 120, 104)), limb=(rgb(70, 10, 16), rgb(170, 40, 40)),
                      hair=(rgb(10, 4, 6), rgb(70, 30, 30)), leather=(rgb(18, 14, 10), rgb(80, 66, 40)),
                      trim=(rgb(40, 110, 30), rgb(150, 230, 90)), wing=(rgb(90, 30, 10), rgb(190, 90, 30), rgb(250, 190, 80)),
                      horn=(rgb(30, 12, 10), rgb(110, 60, 40)), eye=rgb(150, 236, 255)),
    'variant-b': dict(skin=(rgb(150, 160, 130), rgb(246, 244, 222)), limb=(rgb(70, 96, 70), rgb(170, 196, 160)),
                      hair=(rgb(20, 40, 24), rgb(80, 130, 90)), leather=(rgb(14, 18, 14), rgb(66, 80, 66)),
                      trim=(rgb(30, 100, 60), rgb(130, 230, 160)), wing=(rgb(30, 60, 40), rgb(70, 120, 80), rgb(170, 220, 160)),
                      horn=(rgb(24, 30, 20), rgb(100, 120, 90)), eye=rgb(170, 255, 200)),
}
METAL_D, METAL_L = rgb(40, 46, 70), rgb(200, 220, 240)
HOOF_D, HOOF_L = rgb(10, 8, 14), rgb(80, 70, 96)
BONE_D, BONE_L = rgb(70, 60, 70), rgb(236, 226, 230)

# The Rogue's swatches: face (0,0), hair (0,1), brows (0,2), buckles (0,3), straps (0,5), (0,6), tunic (1,0), sleeves
# (1,1), trousers and pouches (1,7), boots (2,3), gloves (2,5). New ones for the new parts.
S_SKIN, S_HAIR, S_BROW, S_BUCKLE, S_STRAP, S_BELT = (0, 0), (0, 1), (0, 2), (0, 3), (0, 5), (0, 6)
S_TUNIC, S_SLEEVE, S_TROUSER, S_BOOT, S_GLOVE = (1, 0), (1, 1), (1, 7), (2, 3), (2, 5)
S_HORN, S_WING, S_FINGER, S_HOOF, S_SPIKE, S_LASH, S_GRIP, S_TRIM, S_LEATHER, S_TAIL, S_LOCK = \
    (2, 0), (2, 1), (2, 2), (2, 4), (2, 6), (2, 7), (3, 0), (3, 1), (3, 2), (3, 3), (3, 4)
S_TOP, S_BIKINI = (3, 5), (3, 6)

def paint_atlas(Pl):
    SD, SL = Pl['skin']; LD, LL = Pl['limb']; HD, HL = Pl['hair']; ED, EL = Pl['leather']; TD, TL = Pl['trim']
    WD, WM, WL = Pl['wing']; OD, OL = Pl['horn']
    v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
    full = lambda a: np.broadcast_to(a, (SH, SW)) if np.ndim(a) == 2 else a
    K.recolour(*S_SKIN, SD, SL)
    K.recolour(*S_SLEEVE, mix(SD, LD, 0.4)[0, 0], mix(SL, LL, 0.3)[0, 0], 0.04)       # bare arms, deepening
    K.recolour(*S_GLOVE, LD, LL, 0.04)                                              # bare hands, magenta
    K.recolour(*S_TROUSER, mix(SD, LD, 0.5)[0, 0], mix(SL, LL, 0.45)[0, 0], 0.04)    # bare thighs
    K.recolour(*S_HAIR, HD, HL, 0.06)
    K.recolour(*S_BROW, HD, HL * 0.7)
    K.recolour(*S_STRAP, ED, EL, 0.05); K.recolour(*S_BELT, ED, EL, 0.05)
    K.recolour(*S_BUCKLE, TD, TL)
    # The tunic is bare skin (the census' succubi wear only a leather top and a high-cut bottom): her midriff, back
    # and shoulders. The top and the bottom are faces moved onto swatches of their own (below).
    K.paint(S_TUNIC, lambda u, v: mix(SD, SL, 0.55 + 0.3 * ss(0.0, 1.0, v)) * K.blotch(SH, SW, amt=0.03))
    # The top: black leather, teal scrollwork curling over it, a teal rim top and bottom.
    def top(u, v):
        col = mix(ED, EL, 0.15 + 0.3 * ss(0.3, 1.0, v))
        sc = np.abs(np.sin(u * np.pi * 6 + np.sin(v * np.pi * 2) * 1.2)) < 0.06
        col = mix(col, TL * 0.8, sc * 0.5 * ss(0.2, 0.5, v) * (1 - ss(0.75, 0.85, v)))
        rim = 1 - ss(0.04, 0.1, np.minimum(v, 1 - v))
        return mix(col, TL, rim * 0.9) * K.blotch(SH, SW, amt=0.05)
    K.paint(S_TOP, top)
    K.paint(S_BIKINI, lambda u, v: mix(mix(ED, EL, 0.1 + 0.3 * ss(0.0, 1.0, v)), TL, (1 - ss(0.06, 0.14, 1 - v)) * 0.85) * K.blotch(SH, SW, amt=0.05))
    # The boots are her greaves: black lacquer, banded, a teal rim at the top.
    K.paint(S_BOOT, lambda u, v: mix(HOOF_D, HOOF_L, ss(0.0, 1.0, v) * 0.8) * (0.8 + 0.2 * ss(0.3, 0.7, np.abs(((v * 5) % 1) - 0.5) * 2))
            + (TL - HOOF_D)[None, None] * ss(0.9, 0.97, v) * 0.7)
    # Horns: dark at the root, ridged in bands, paling to the tips.
    K.paint(S_HORN, lambda u, v: mix(mix(OD, OL, ss(0.0, 0.7, v)), BONE_L * 0.85, ss(0.75, 1.0, v))
            * (0.72 + 0.28 * ss(0.3, 0.7, np.abs(((v * 9) % 1) - 0.5) * 2)))
    # The wing membrane: u across the panel (finger to finger), v out from the elbow. Deep at the bones, lit in the
    # middle, paler spots (the references' holes and blotches), a darker scalloped edge.
    rs = np.random.default_rng(4)
    def wing(u, v):
        mid = 1 - np.abs(u - 0.5) * 2
        col = mix(WD, WM, ss(0.0, 0.8, mid)) * (0.8 + 0.2 * v)
        sp = np.zeros_like(u * v)
        for _ in range(9):
            cu, cv, r = rs.uniform(0.15, 0.85), rs.uniform(0.15, 0.95), rs.uniform(0.05, 0.1)
            sp = np.maximum(sp, 1 - ss(r * 0.6, r, np.hypot(u - cu, (v - cv) * 0.6)))
        col = mix(col, WL, sp * 0.65)
        veins = (np.abs(((u * 3 + v * 0.4) % 1) - 0.5) < 0.025) * (v > 0.2)
        col = col * (1 - 0.25 * veins)
        return col * (1 - 0.4 * ss(0.9, 1.0, v)) * K.blotch(SH, SW, amt=0.05)
    K.paint(S_WING, wing)
    K.paint(S_FINGER, lambda u, v: mix(WD * 0.6, WM, ss(0.0, 0.8, v)) * (0.75 + 0.25 * np.cos((u - 0.3) * np.pi * 2)) )
    K.paint(S_HOOF, lambda u, v: mix(HOOF_D, HOOF_L, ss(0.1, 0.9, v)) + (TL - HOOF_L)[None, None] * (np.abs(u - 0.3) < 0.04) * 0.3)
    K.paint(S_SPIKE, lambda u, v: mix(BONE_D, BONE_L, ss(0.2, 1.0, v)) * (1 - 0.25 * ss(0.5, 1, np.abs(u - 0.5) * 2)))
    K.paint(S_LASH, lambda u, v: mix(ED, EL, 0.4 + 0.3 * np.abs(((v * 24 + u * 2) % 1) - 0.5)) )
    K.paint(S_GRIP, lambda u, v: mix(ED, EL, 0.2 + 0.6 * ss(0.3, 0.7, np.abs(((v * 7 + u) % 1) - 0.5) * 2)))
    K.paint(S_TRIM, lambda u, v: mix(TD, TL, ss(0.0, 0.8, v)) + (rgb(255, 255, 255) - TL)[None, None] * ss(0.85, 0.95, v) * 0.4)
    K.paint(S_LEATHER, lambda u, v: mix(ED, EL, ss(0.0, 0.9, v)) * K.blotch(SH, SW, amt=0.06))
    K.paint(S_TAIL, lambda u, v: mix(SD * 0.9, LD, ss(0.0, 1.0, v)) * (0.8 + 0.2 * np.cos((u - 0.25) * np.pi * 2)))
    K.paint(S_LOCK, lambda u, v: mix(HD, HL, ss(0.0, 0.9, v) * (0.5 + 0.5 * np.abs(np.sin(u * np.pi * 3)))))
    return K.px

base = px.copy()
for vname in ('variant-a', 'variant-b'):
    paint_atlas(PALETTES[vname]); K.save(f'{NAME}_{vname}', f'{OUT}/{NAME}-{vname}_texture.png'); px[:] = base
PL = PALETTES['main']
paint_atlas(PL)
img = K.save(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# ---- Glowing eyes: the head's eye faces onto a second material ----
glow = K.glow(f'{NAME}_glow', tuple(float(x) for x in PL['eye']), 1.2)
headm = bpy.data.objects[f'{P}_Head']
headm.data.materials.append(glow)
uvl = headm.data.uv_layers.active.data
def swatch_of(p):
    u = sum(uvl[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvl[i].uv.y for i in p.loop_indices) / p.loop_total
    return (3 - int(v * 4), int(u * 8))
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv); HBOT = min(p.z for p in hv)
HFRONT = min(p.y for p in hv); HBACK = max(p.y for p in hv); HX = max(p.x for p in hv)
eyes = []
for p in headm.data.polygons:
    c = headm.matrix_world @ p.center
    if swatch_of(p) == S_BROW and c.y < HFRONT + 0.12 and c.z < HTOP - 0.2:
        p.material_index = 1; eyes.append(c)
EYE_Z = sum(p.z for p in eyes) / max(1, len(eyes)); EYE_Y = min((p.y for p in eyes), default=HFRONT)
print('SUCCUBUS head', round(HBOT, 3), round(HTOP, 3), 'front', round(HFRONT, 3), 'back', round(HBACK, 3), 'x', round(HX, 3),
      'eyes', len(eyes), round(EYE_Y, 3), round(EYE_Z, 3))

HB = {'head': 1.0}
CB = {'chest': 1.0}

# ---- Horns: thick at the brow, sweeping back over the crown and curling up at the tips ----
horns = Part(f'{P}_Horns_L')
p0 = V(0.11, EYE_Y + 0.14, EYE_Z + 0.2)
pts = [p0, p0 + V(0.03, 0.04, 0.12), p0 + V(0.07, 0.14, 0.22), p0 + V(0.1, 0.28, 0.26), p0 + V(0.12, 0.41, 0.24),
       p0 + V(0.13, 0.5, 0.3), p0 + V(0.13, 0.53, 0.42)]
tube(horns, S_HORN, [tuple(p) for p in pts], [0.07, 0.064, 0.056, 0.047, 0.036, 0.024, 0.0], HB, sides=8)
horns.build(smooth=True); horns.build(mirror=True, smooth=True)

# ---- Hair: black, falling straight to the shoulders at the sides and down the back ----
hair = Part(f'{P}_Hair')
for s_ in (1, -1):
    for k in range(3):
        root = V(s_ * (HX - 0.12 - 0.03 * k), EYE_Y + 0.12 + 0.1 * k, EYE_Z + 0.12)
        L = 0.48 + 0.05 * k
        tube(hair, S_LOCK, [tuple(root), tuple(root + V(s_ * 0.05, 0.02, -L * 0.45)), tuple(root + V(s_ * 0.07, 0.03, -L))],
             [0.08, 0.07, 0.0], [HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.3, 'chest': 0.7}], sides=6)
for k in range(5):
    a = (k - 2) / 2
    root = V(a * 0.16, HBACK - 0.1, HTOP - 0.18)
    tube(hair, S_LOCK, [tuple(root), tuple(root + V(a * 0.04, 0.06, -0.3)), tuple(root + V(a * 0.06, 0.06, -0.62))],
         [0.1, 0.09, 0.0], [HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.2, 'chest': 0.8}], sides=6)
hair.build(smooth=True)

# ---- Small pointed ears (the shared head's own made smaller above) ----
ears = Part(f'{P}_Ears_L')
blade_geo(ears, S_SKIN, tuple(V(HX - 0.06, EYE_Y + 0.24, EYE_Z - 0.02)), V(1, 0.6, 0.45), V(0, 0.3, 1), 0.2, 0.1, t=0.04, bones=HB,
          bend=V(0, 0.03, 0.03), profile=(0.9, 1.0, 0.75, 0.45, 0.0))
ears.build(); ears.build(mirror=True)

# ---- Her outfit, as the census: a leather top over the bust, her midriff, back and shoulders bare, a high-cut bottom.
# The Rogue's tunic is bare skin (above); her belt, pouches and bandolier are cut away; the top and the bottom are new
# bands wrapped round the measured body (rays cast out from the spine onto it) ----
import bmesh
from mathutils.bvhtree import BVHTree
body_obj = bpy.data.objects[f'{P}_Body']
bm = bmesh.new(); bm.from_mesh(body_obj.data); uvb = bm.loops.layers.uv.active
cut = []
for f in bm.faces:
    u = sum(l[uvb].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvb].uv.y for l in f.loops) / len(f.loops)
    sw_ = (3 - int(v * 4), int(u * 8))
    if sw_ in (S_BELT, S_BUCKLE): cut.append(f)
    elif sw_ in (S_SLEEVE, S_STRAP):  # (her collar and her belt: bare skin, the bottom's waistband is its own)
        for l in f.loops: l[uvb].uv.x += (S_TUNIC[1] - sw_[1]) / 8; l[uvb].uv.y -= (S_TUNIC[0] - sw_[0]) / 4
bmesh.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(body_obj.data); bm.free(); body_obj.data.update()
for a_ in ('ArmLeft', 'ArmRight'):  # (the arms' sleeves: bare skin too)
    o = bpy.data.objects[f'{P}_{a_}']; uv = o.data.uv_layers.active.data
    for p in o.data.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        sw = (3 - int(v * 4), int(u * 8))
        if sw == S_SLEEVE:
            for i in p.loop_indices: uv[i].uv.x += (S_TUNIC[1] - sw[1]) / 8; uv[i].uv.y -= (S_TUNIC[0] - sw[0]) / 4
print('SUCCUBUS outfit: cut', len(cut), 'pouch and bandolier faces')
# a waist: the barrel of the Rogue's torso drawn in above the hips and below the bust
for v_ in body_obj.data.vertices:
    k = 1 - 0.16 * math.exp(-((v_.co.z - 0.74) / 0.11) ** 2)  # (the body's object frame is the world's)
    v_.co.x *= k; v_.co.y *= k
body_obj.data.update()
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(body_obj, dg)
def surface(z, ang, off):
    d = V(math.cos(ang), math.sin(ang), 0)
    o = V(0, 0, z)
    hit = bvh.ray_cast(o + d * 0.8, -d, 0.8)
    if hit[0] is None: return o + d * 0.15
    return body_obj.matrix_world @ hit[0] + d * off
def wrap(part, sw, z_of, nz=4, na=24, off=0.022, bulge=None, arc=None, weights=None):
    """A band wrapped round the body: z_of(t, ang) gives each ring's height (t 0 at the bottom edge, 1 the top);
    bulge(t, ang) pushes it out (the cups); arc (a0, a1) for a strip that doesn't go all round."""
    verts, faces, uvs, ws = [], [], [], []
    a0, a1 = arc or (0, 2 * math.pi)
    closed = arc is None
    cols = na if closed else na + 1
    for j in range(nz + 1):
        t = j / nz
        for i in range(cols):
            ang = a0 + (a1 - a0) * i / na
            p = surface(z_of(t, ang), ang, off)
            if bulge: p = p + V(math.cos(ang), math.sin(ang), 0) * bulge(t, ang)
            verts.append(p); ws.append(weights(p) if weights else {'chest': 1.0})
    for j in range(nz):
        for i in range(na):
            i2 = (i + 1) % cols
            faces.append((j * cols + i, j * cols + i2, (j + 1) * cols + i2, (j + 1) * cols + i))
            uvs.append([K.swatch_uv(sw, i / na, j / nz), K.swatch_uv(sw, (i + 1) / na, j / nz), K.swatch_uv(sw, (i + 1) / na, (j + 1) / nz), K.swatch_uv(sw, i / na, (j + 1) / nz)])
    part.add(verts, faces, uvs, ws)
    return verts
outfit = Part(f'{P}_Outfit')
FRONT = -math.pi / 2  # (she faces -Y)
def adiff(a, b): return (a - b + math.pi) % (2 * math.pi) - math.pi
def cup(t, ang):
    # two rounded cups either side of the front, a dip between them
    out = 0.0
    for c in (FRONT - 0.42, FRONT + 0.42):
        out += 0.065 * math.exp(-(adiff(ang, c) / 0.32) ** 2) * math.sin(math.pi * min(1, max(0, t)) * 0.9 + 0.15)
    return out
def top_z(t, ang):
    f = math.exp(-(adiff(ang, FRONT) / 0.9) ** 2)  # (deeper at the front, a narrow band behind)
    lo, hi = 0.83 - 0.02 * f, 0.92 + 0.1 * f
    return lo + (hi - lo) * t
def chest_w(p): return {'chest': 1.0} if p.z > 0.95 else {'chest': 0.6, 'spine': 0.4}
wrap(outfit, S_TOP, top_z, nz=5, na=28, off=0.028, bulge=cup, weights=chest_w)
# straps from the top over the shoulders, down to its back band
for sx in (1, -1):
    fr = surface(0.99, FRONT + sx * 0.45, 0.08); bk = surface(0.94, math.pi / 2 - sx * 0.45, 0.025)
    sh_ = V(sx * 0.16, 0.0, 1.235)
    tube(outfit, S_TRIM, [tuple(fr), tuple(fr.lerp(sh_, 0.6) + V(0, -0.02, 0.02)), tuple(sh_), tuple(sh_.lerp(bk, 0.4) + V(0, 0.02, 0.02)), tuple(bk)],
         [0.018] * 5, {'chest': 1.0}, sides=5)
# the bottom: high-cut, low at the front and back (between the legs), up over the hips at the sides
def bottom_z(t, ang):
    side = abs(math.cos(ang))  # (1 at the hips, 0 front and back)
    lo = 0.395 + 0.135 * side ** 0.4
    hi = 0.56
    return lo + (hi - lo) * t
def hip_w(p):
    if p.z > 0.5: return {'hips': 0.7, 'spine': 0.3}
    return {'hips': 1.0}
wrap(outfit, S_BIKINI, bottom_z, nz=3, na=28, off=0.02, weights=hip_w)
CB = {'chest': 1.0}
outfit.build(smooth=True)

# ---- The harness: shoulder straps, a teal-trimmed collar, a belt with a buckle, and a short loincloth ----
CH, SP, HIPS = bh('chest'), bh('spine'), bh('hips')
body_obj = bpy.data.objects[f'{P}_Body']
bv = [body_obj.matrix_world @ v.co for v in body_obj.data.vertices]
def half_width(z, dz=0.04):
    band = [p for p in bv if abs(p.z - z) < dz]
    return (max(abs(p.x) for p in band), min(p.y for p in band), max(p.y for p in band)) if band else (0.2, -0.15, 0.15)
harness = Part(f'{P}_Harness')
def ring(rx, yf, yb, z):
    return [(rx * math.cos(math.radians(a)), (yb if math.sin(math.radians(a)) > 0 else -yf) * abs(math.sin(math.radians(a))), z) for a in range(0, 361, 30)]
for ang, w, L in ((0, 0.14, 0.22), (math.pi, 0.16, 0.24)):  # (a short flap front and back)
    rad = V(math.sin(ang), -math.cos(ang), 0)
    p0 = surface(0.52, FRONT if ang == 0 else -FRONT, 0.035)  # (hung from the bottom's waistband)
    blade_geo(harness, S_LEATHER, tuple(p0), rad * 0.15 + V(0, 0, -1), V(1, 0, 0), L, w, t=0.03,
              bones={'hips': 1.0}, bend=rad * 0.04, profile=(1.0, 1.0, 0.95, 0.75, 0.3))
# a teal choker round her neck, and a band round each upper arm
choker = [(0.085 * math.cos(math.radians(a)), 0.08 * math.sin(math.radians(a)), 1.215) for a in range(0, 361, 30)]
tube(harness, S_TRIM, choker, [0.02] * len(choker), {'chest': 0.5, 'head': 0.5}, sides=5)
harness.build()

# ---- Bracers on both forearms, teal-rimmed, and a band round each upper arm ----
br = Part(f'{P}_Bracer_L')
ua = bh('upperarm.l').lerp(bt('upperarm.l'), 0.55)
tube(br, S_TRIM, [tuple(ua + V(-0.015, 0, 0)), tuple(ua + V(0.015, 0, 0))], [0.06, 0.06], {'upperarm.l': 1.0}, sides=8)
tube(br, S_LEATHER, [tuple(bh('lowerarm.l').lerp(bh('wrist.l'), t)) for t in (0.35, 0.7, 1.0)], [0.056, 0.06, 0.058], {'lowerarm.l': 1.0}, sides=8)
for t in (0.35, 1.0):
    c = bh('lowerarm.l').lerp(bh('wrist.l'), t)
    tube(br, S_TRIM, [tuple(c + V(-0.012, 0, 0)), tuple(c + V(0.012, 0, 0))], [0.064, 0.064], {'lowerarm.l': 1.0}, sides=8)
br.build(); br.build(mirror=True)

# ---- Legs: spiked greaves over the knees and shins (the Rogue's boots, recoloured, under them) and cloven hooves ----
for o in (bpy.data.objects[f'{P}_LegLeft'], bpy.data.objects[f'{P}_LegRight']):  # (the Rogue's boots cut away)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); uvb = bm.loops.layers.uv.active
    cut = [f for f in bm.faces if (3 - int(sum(l[uvb].uv.y for l in f.loops) / len(f.loops) * 4), int(sum(l[uvb].uv.x for l in f.loops) / len(f.loops) * 8)) == S_BOOT]
    bmesh.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update()
leg = Part(f'{P}_Greave_L')
KN, ANK, TOE = bh('lowerleg.l'), bh('foot.l'), bt('toes.l')
LL, FT, TS = {'lowerleg.l': 1.0}, {'foot.l': 1.0}, {'toes.l': 1.0}
x = KN.x
# the greave: black lacquer from below the knee to the ankle, flaring at the top
tube(leg, S_BOOT, [tuple(KN + V(0, 0, -0.03)), tuple(KN.lerp(ANK, 0.5)), tuple(ANK + V(0, 0, -0.01))], [0.085, 0.066, 0.06], [{'upperleg.l': 0.2, 'lowerleg.l': 0.8}, LL, {'lowerleg.l': 0.5, 'foot.l': 0.5}], sides=9, v0=0.1, v1=0.9)
tube(leg, S_TRIM, [tuple(KN + V(0, 0, -0.02)), tuple(KN + V(0, 0, -0.045))], [0.09, 0.09], LL, sides=9)
# a knee cop with a spike forward
ball(leg, S_BOOT, tuple(KN + V(0, -0.05, 0.02)), (0.07, 0.06, 0.07), {'upperleg.l': 0.4, 'lowerleg.l': 0.6}, rings=4, sides=8)
tube(leg, S_SPIKE, [tuple(KN + V(0, -0.1, 0.04)), tuple(KN + V(0, -0.17, 0.08)), tuple(KN + V(0, -0.21, 0.13))], [0.03, 0.018, 0.0], LL, sides=5)
# spikes down the back of the shin, swept back and down
for k in range(4):
    c = KN.lerp(ANK, 0.15 + 0.22 * k) + V(0, 0.05, 0)
    L = 0.13 - 0.015 * k
    tube(leg, S_SPIKE, [tuple(c), tuple(c + V(0, L * 0.6, -L * 0.2)), tuple(c + V(0, L, -L * 0.45))], [0.026, 0.014, 0.0], LL, sides=5)
# the hoof: a tall cloven hoof over the foot, its heel raised (a hoof on a high heel), split down the middle
for dx in (-0.032, 0.032):
    hb = V(x + dx * 1.3, ANK.y - 0.1, 0.055)
    tube(leg, S_HOOF, [tuple(ANK + V(dx * 0.7, 0.0, 0.0)), tuple(hb + V(0, 0.04, 0.03)), tuple(hb + V(0, -0.05, -0.01)), tuple(hb + V(dx * 0.4, -0.1, -0.03))],
         [0.062, 0.06, 0.055, 0.0], [FT, FT, {'foot.l': 0.5, 'toes.l': 0.5}, TS], sides=7)
ball(leg, S_HOOF, tuple(ANK + V(0, 0.03, -0.07)), (0.06, 0.06, 0.07), FT, rings=4, sides=8)  # (the heel)
tube(leg, S_TRIM, [tuple(ANK + V(0, 0, 0.0)), tuple(ANK + V(0, 0, -0.025))], [0.075, 0.075], FT, sides=9)
leg.build(smooth=True); leg.build(mirror=True, smooth=True)

# ---- New bones: the wings, the tail and the whip's lash ----
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
ROOT_W = V(0.09, 0.15, 1.14); ELB = V(0.42, 0.42, 1.52)
TIPS = [V(0.66, 0.5, 2.05), V(1.0, 0.56, 1.62), V(0.94, 0.55, 1.12), V(0.6, 0.46, 0.82)]
for s in ('l', 'r'):
    m = 1 if s == 'l' else -1
    w = eb.new(f'wing.{s}'); w.head = V(m * ROOT_W.x, ROOT_W.y, ROOT_W.z); w.tail = V(m * ELB.x, ELB.y, ELB.z); w.parent = eb['chest']
    t = eb.new(f'wingtip.{s}'); t.head = w.tail.copy(); t.tail = V(m * TIPS[1].x, TIPS[1].y, TIPS[1].z); t.parent = w; t.use_connect = True
TAILP = [V(0, 0.16, 0.6), V(0, 0.34, 0.5), V(0, 0.5, 0.34), V(0, 0.62, 0.17), V(0, 0.78, 0.07)]
NT = len(TAILP) - 1
for i in range(NT):
    b = eb.new(f'tail_{i}'); b.head = TAILP[i]; b.tail = TAILP[i + 1]
    b.parent = eb['hips'] if i == 0 else eb[f'tail_{i - 1}']; b.use_connect = i > 0
SLOT = eb['handslot.r']
GRIP0 = SLOT.head.copy() + V(0, 0.1, 0); GRIP1 = SLOT.head.copy() + V(0, -0.13, 0)
NW, WL_ = 7, 0.19  # (the lash: 7 links, 1.33 m)
for i in range(NW):
    b = eb.new(f'whip_{i}'); b.head = GRIP1 + V(0, -WL_ * i, 0); b.tail = GRIP1 + V(0, -WL_ * (i + 1), 0)
    b.parent = eb['handslot.r'] if i == 0 else eb[f'whip_{i - 1}']; b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'

# ---- The wings: a bony arm to the elbow, four fingers fanned out from it, membrane panels between them (two-sided,
# with thickness), the trailing edges scalloped ----
wing = Part(f'{P}_Wing_L', material=None)
WW, WT = {'wing.l': 1.0}, {'wingtip.l': 1.0}
tube(wing, S_FINGER, [tuple(ROOT_W), tuple(ROOT_W.lerp(ELB, 0.5) + V(0, 0, 0.03)), tuple(ELB)], [0.045, 0.05, 0.045],
     [{'chest': 0.5, 'wing.l': 0.5}, WW, WW], sides=6)
ball(wing, S_FINGER, tuple(ELB), 0.06, WW, rings=4, sides=6)
tube(wing, S_SPIKE, [tuple(ELB + V(0, 0, 0.04)), tuple(ELB + V(-0.03, 0.02, 0.14)), tuple(ELB + V(-0.06, 0.03, 0.22))], [0.03, 0.018, 0.0], WW, sides=5)
for k, T in enumerate(TIPS):
    mid = ELB.lerp(T, 0.5) + V(0, 0.02, 0.04 if k < 2 else -0.0)
    tube(wing, S_FINGER, [tuple(ELB), tuple(mid), tuple(T)], [0.03, 0.022, 0.0], [WW, WT, WT], sides=5)
def membrane(A, B, wA, wB, n_u=5, n_v=5, scallop=0.16, th=0.012):
    """A panel between polylines A and B (both from the elbow out), its far edge pulled in by `scallop`; two faces
    `th` apart, joined round the rim."""
    def pt(u, v):
        a = A[0].lerp(A[1], v) if v <= 1 else A[1]
        b = B[0].lerp(B[1], v)
        p = a.lerp(b, u)
        return p + (ELB - p) * (scallop * math.sin(math.pi * u) * v * v)
    nrm = (A[1] - A[0]).cross(B[1] - B[0]).normalized()
    verts, faces, uvs, ws = [], [], [], []
    for side in (1, -1):
        for j in range(n_v + 1):
            for i in range(n_u + 1):
                u, v = i / n_u, j / n_v
                verts.append(pt(u, v) + nrm * th * side)
                w = {}
                for bn, x in wA.items(): w[bn] = w.get(bn, 0) + x * (1 - u)
                for bn, x in wB(v).items(): w[bn] = w.get(bn, 0) + x * u
                ws.append(w)
    idx = lambda s, i, j: s * (n_u + 1) * (n_v + 1) + j * (n_u + 1) + i
    for j in range(n_v):
        for i in range(n_u):
            q = (idx(0, i, j), idx(0, i + 1, j), idx(0, i + 1, j + 1), idx(0, i, j + 1))
            uq = [K.swatch_uv(S_WING, i / n_u, j / n_v), K.swatch_uv(S_WING, (i + 1) / n_u, j / n_v),
                  K.swatch_uv(S_WING, (i + 1) / n_u, (j + 1) / n_v), K.swatch_uv(S_WING, i / n_u, (j + 1) / n_v)]
            faces.append(q); uvs.append(uq)
            faces.append(tuple(idx(1, *[(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)][k]) for k in range(4)))
            uvs.append([uq[0], uq[3], uq[2], uq[1]])
    rim = [(i, 0) for i in range(n_u)] + [(n_u, j) for j in range(n_v)] + [(i, n_v) for i in range(n_u, 0, -1)] + [(0, j) for j in range(n_v, 0, -1)]
    for k in range(len(rim)):
        a, b = rim[k], rim[(k + 1) % len(rim)]
        faces.append((idx(0, *a), idx(0, *b), idx(1, *b), idx(1, *a)))
        uvs.append([K.swatch_uv(S_WING, 0.5, 0.95)] * 4)
    wing.add(verts, faces, uvs, ws)
for k in range(len(TIPS) - 1):
    membrane((ELB, TIPS[k]), (ELB, TIPS[k + 1]), WT, lambda v: WT)
membrane((ELB, TIPS[-1]), (ELB, ROOT_W + V(0, 0.04, -0.2)), WT, lambda v: {'wing.l': 1 - v * 0.5, 'chest': v * 0.5}, scallop=0.1)
wing.build(); wing.build(mirror=True)

# ---- The tail: a thin tube on the tail bones, a row of spines down it, a spade at the tip ----
tail = Part(f'{P}_Tail')
radii = [0.045, 0.036, 0.028, 0.022, 0.018]
tw = [{'hips': 1.0}] + [{f'tail_{i}': 1.0} for i in range(NT)]
tube(tail, S_TAIL, [tuple(p) for p in TAILP], radii, [{'hips': 0.5, 'tail_0': 0.5}] + [{f'tail_{min(i, NT - 1)}': 1.0} for i in range(NT)], sides=6)
for i in range(NT):
    for f in (0.3, 0.75):
        c = TAILP[i].lerp(TAILP[i + 1], f); d = (TAILP[i + 1] - TAILP[i]).normalized()
        up_ = d.cross(V(1, 0, 0)).normalized()
        if up_.z < 0: up_ = -up_
        tube(tail, S_SPIKE, [tuple(c + up_ * 0.015), tuple(c + up_ * 0.06 + d * 0.04)], [0.016, 0.0], {f'tail_{i}': 1.0}, sides=4)
TT = TAILP[-1]; D = (TAILP[-1] - TAILP[-2]).normalized()
blade_geo(tail, S_SPIKE, tuple(TT - D * 0.02), D, V(1, 0, 0), 0.16, 0.13, t=0.03, bones={f'tail_{NT - 1}': 1.0}, bend=V(0, 0, 0),
          profile=(0.5, 1.0, 0.9, 0.5, 0.0))
tail.build(smooth=True)

# ---- The whip: a wrapped grip with a pommel, the lash tapering down the chain of links to a fine tip ----
whip = Part(f'{P}_Whip')
RH = {'handslot.r': 1.0}
tube(whip, S_GRIP, [tuple(GRIP0), tuple(GRIP0.lerp(GRIP1, 0.5)), tuple(GRIP1)], [0.028, 0.03, 0.032], RH, sides=6)
ball(whip, S_TRIM, tuple(GRIP0 + V(0, 0.02, 0)), 0.04, RH, rings=4, sides=6)
tube(whip, S_TRIM, [tuple(GRIP1 + V(0, 0.02, 0)), tuple(GRIP1 + V(0, -0.02, 0))], [0.04, 0.04], RH, sides=6)
lp, lr, lw = [], [], []
for i in range(NW * 2 + 1):
    f = i / (NW * 2); lp.append(tuple(GRIP1 + V(0, -WL_ * NW * f, 0))); lr.append(0.026 * (1 - f) + 0.007 * f if i < NW * 2 else 0.0)
    k = min(NW - 1, int(f * NW)); fr = f * NW - k
    lw.append({f'whip_{k}': 1.0 - 0.5 * max(0, fr - 0.5), **({f'whip_{k + 1}': 0.5 * max(0, fr - 0.5)} if k + 1 < NW and fr > 0.5 else {})} if i else RH)
tube(whip, S_LASH, lp, lr, lw, sides=5)
whip.build(smooth=True)

for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(P) and o not in BASE and o.name not in (f'{P}_Hair', f'{P}_Tail', f'{P}_Whip') and 'Horns' not in o.name and 'Greave' not in o.name:
        for p in o.data.polygons: p.use_smooth = False

# ---- Motion: the wings' beat, the tail's sway and the whip's swing keyed into the clips the game plays ----
rig.animation_data_create()
TAU = math.pi * 2
def use(clip):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    return act, f0, f1
def rot_world(bone, axis, ang):
    """A rotation about a world axis, expressed in the bone's rest frame (small angles, a chain adds them up)."""
    a = (rig.data.bones[bone].matrix_local.to_3x3().inverted() @ axis).normalized()
    return Quaternion(a, ang)
SIDES = {'l': 1, 'r': -1}
def key_wings(fr, spread, lift):
    """spread: the wing swung out (+) or folded back (-) about the vertical; lift: raised about the forward axis."""
    for s, m in SIDES.items():
        q = rot_world(f'wing.{s}', V(0, 0, 1), m * spread * 0.5) @ rot_world(f'wing.{s}', V(0, 1, 0), -m * lift)
        pb = rig.pose.bones[f'wing.{s}']; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr)
        q2 = rot_world(f'wingtip.{s}', V(0, 1, 0), -m * lift * 0.6) @ rot_world(f'wingtip.{s}', V(0, 0, 1), m * spread * 0.4)
        pb = rig.pose.bones[f'wingtip.{s}']; pb.rotation_quaternion = q2; pb.keyframe_insert('rotation_quaternion', frame=fr)
def key_tail(fr, side, lift, t):
    for i in range(NT):
        q = rot_world(f'tail_{i}', V(0, 0, 1), side * (0.5 + 0.25 * i) * math.sin(TAU * t - i * 0.8)) @ rot_world(f'tail_{i}', V(1, 0, 0), lift)
        pb = rig.pose.bones[f'tail_{i}']; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr)

CLIPS = {  # clip: (wing beat fn(t) -> (spread, lift), tail side amplitude, tail lift fn, whip wind (+Y, m/s), snap time or None)
    'Idle': (lambda t: (0.08 * math.sin(TAU * t), 0.06 * math.sin(TAU * t)), 0.14, lambda t: 0.0, 0.0, None),
    'Running_A': (lambda t: (0.12 * math.sin(TAU * t), 0.1 * math.sin(TAU * t) - 0.05), 0.22, lambda t: -0.08, 2.5, None),
    '1H_Melee_Attack_Slice_Diagonal': (lambda t: (0.3 * math.sin(math.pi * min(1, t * 1.6)), 0.18 * math.sin(math.pi * min(1, t * 1.6))), 0.2, lambda t: 0.0, 0.0, 0.45),
    'Hit_A': (lambda t: (-0.2 * math.sin(math.pi * t), -0.15 * math.sin(math.pi * t)), 0.25, lambda t: 0.1 * math.sin(math.pi * t), 0.0, None),
    'Death_A': (lambda t: (-0.35 * ss(0, 1, t), -0.35 * ss(0, 1, t)), 0.1, lambda t: 0.0, 0.0, None),
}
DOWN, FWD = V(0, 0, -1), V(0, -1, 0)
for clip, (wfn, tamp, tlift, wind, snap) in CLIPS.items():
    act, f0, f1 = use(clip)
    n = max(10, int(round(f1 - f0)))
    frames = [f0 + (f1 - f0) * k / n for k in range(n + 1)]
    for k, fr in enumerate(frames):
        t = k / n
        sp, li = wfn(t)
        key_wings(fr, sp, li)
        key_tail(fr, tamp, tlift(t), t)
    # The whip: each link points where the lash would hang from the one before it: down, trailing the hand's motion
    # (with a lag growing down the lash), blown back when running, lying along the ground where it reaches it; at
    # the attack's impact it cracks out straight ahead, the crack running down the lash.
    for pb in rig.pose.bones:
        if pb.name.startswith('whip_'): pb.rotation_quaternion = (1, 0, 0, 0)
    hand = []
    for fr in frames:
        bpy.context.scene.frame_set(int(math.floor(fr)), subframe=fr - math.floor(fr))
        bpy.context.view_layer.update()
        hand.append((rig.matrix_world @ rig.pose.bones['whip_0'].head).copy())
    fps = bpy.context.scene.render.fps
    dt = (f1 - f0) / n / fps
    for k, fr in enumerate(frames):
        bpy.context.scene.frame_set(int(math.floor(fr)), subframe=fr - math.floor(fr))
        for i in range(NW): rig.pose.bones[f'whip_{i}'].rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
        t = k / n
        p = hand[k].copy()
        for i in range(NW):
            lag = min(k, 1 + i)
            vel = (hand[k - lag + 1] - hand[k - lag]) / dt if k - lag >= 0 and k - lag + 1 <= k else V(0, 0, 0)
            d = DOWN * 2.2 - vel * (0.35 + 0.05 * i) + V(0, wind * (0.25 + 0.12 * i), 0)
            d.x += 0.25 * math.sin(TAU * t - i * 0.6) * (0.2 if wind == 0 else 0.5)
            if snap is not None:
                pulse = math.exp(-((t - snap - 0.02 * i) / 0.09) ** 2)
                aim = (FWD * 1.0 + DOWN * (0.12 + 0.04 * i)).normalized()
                d = d.normalized().lerp(aim, pulse) if d.length > 1e-6 else aim
            d.normalize()
            q = p + d * WL_
            if q.z < 0.02:  # (the lash lies along the ground, trailing on the way it was going)
                h = V(d.x, d.y, 0)
                if h.length < 0.2: h = V(0, -0.6, 0) + h
                h.normalize(); d = (h * 0.97 + V(0, 0, (0.02 - p.z) / WL_)).normalized(); q = p + d * WL_
            pb = rig.pose.bones[f'whip_{i}']
            bpy.context.view_layer.update()
            M = rig.matrix_world.inverted() @ (rig.matrix_world @ pb.matrix)
            cur = M.to_3x3().col[1].normalized()
            dl = (rig.matrix_world.inverted().to_3x3() @ d).normalized()
            R = cur.rotation_difference(dl).to_matrix()
            newM = Matrix.Translation(M.to_translation()) @ (R @ M.to_3x3()).to_4x4()
            pb.matrix = newM
            bpy.context.view_layer.update()
            pb.keyframe_insert('rotation_quaternion', frame=fr)
            p = q
    print('SUCCUBUS keyed', clip, len(frames), 'frames')
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

K.export(P, OUT, NAME)
