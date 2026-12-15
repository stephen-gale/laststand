# Builds the Mournveil banshees (the game's own take on Classic WoW's banshees: the wailing ghosts of elven women, the
# Plaguelands' and Stratholme's shriekers) in Blender, headless, on KayKit's Rogue: her rig, head, body and arms, and
# every one of the Adventurers' animations, kept; her legs, cape, crossbows, knives and throwable set aside (a banshee
# has no legs: she floats on her gown). The shared slim body and head (scripts/blender/body.py, head.py), then:
#
#   wailer    Mournveil Wailer (type 'banshee'): pale blue-white, a great upswept mane of icy hair like a cold flame,
#             long swept elf ears, a white-lavender gown that flares to the ground in tattered points and fades to a
#             cold glow at the hem, long open bell sleeves hanging in tatters, bare clawed hands, a silver belt with a
#             skull clasp and a blue gem. Rakes with both claws.
#   shrieker  Mournveil Shrieker (type 'bansheecaster'): the same ghost in pale lavender and violet (Steve, 2026-12-15:
#             the light style only, blue and purple, as Tirisfal's Lost Souls and the Forlorn Spirits): a violet mane,
#             a lilac-white overgown open at the front over a violet underskirt, both fading to a violet glow at the
#             hem, a tall fan of lilac spines behind the neck, a violet gem. Hurls shadow and shrieks.
#
# Both: glowing eyes (the head's eye faces moved to `banshee_glow`), smooth shapes (the mane is grown from metaballs,
# the gown and sleeves lofted and smooth shaded), and one atlas (the Rogue's, repainted). The body material is named
# `..._ghost`, so the game draws it a little see-through (makeFigure in src/ui/models.ts).
# (Reference brief: mobs/banshee/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/banshee.py <KayKit Adventurers dir> <out dir> wailer|shrieker
#
# Writes <out>/<name>.glb (banshee or bansheecaster; every clip), <out>/<name>.blend and <out>/<name>_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head
from body import slim_body
from nelfkit import V, rgb, ss, load, set_aside, Atlas, Part, blade, tube, shell, ear, glow_material, export, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT, ROLE = args[0], args[1], args[2]
NAME = {'wailer': 'banshee', 'shrieker': 'bansheecaster'}[ROLE]
DARK = ROLE == 'shrieker'
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'
P = 'Banshee'

rig = load(SRC, f'{P}_Rig')
set_aside(['Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere', 'Rogue_LegLeft', 'Rogue_LegRight'])
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']:
    bpy.data.objects[f'Rogue_{a}'].name = f'{P}_{a}'
body_meshes = [bpy.data.objects[f'{P}_{a}'] for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']]
slim_body(rig, body_meshes)  # (first, so the gown and sleeves are measured on and fitted to the slim body)

# ---- The palette ----
if DARK:
    SKIN_D, SKIN_L = rgb(112, 96, 160), rgb(232, 224, 250)       # pale lavender
    HAIR_D, HAIR_L = rgb(92, 50, 170), rgb(232, 214, 255)        # violet mane, near white at the tips
    GOWN_D, GOWN_L = rgb(118, 92, 172), rgb(238, 230, 252)       # lilac-white overgown
    UNDER_D, UNDER_L = rgb(86, 48, 150), rgb(190, 150, 236)      # violet underskirt
    TRIM_D, TRIM_L = rgb(80, 70, 116), rgb(226, 222, 244)        # silver
    GEM = (0.72, 0.4, 1.0); EYE = (0.94, 0.9, 1.0); HEM = (0.78, 0.6, 1.0)
else:
    SKIN_D, SKIN_L = rgb(92, 120, 160), rgb(222, 238, 250)       # cold blue-white
    HAIR_D, HAIR_L = rgb(70, 128, 200), rgb(226, 248, 255)        # icy mane, white at the tips
    GOWN_D, GOWN_L = rgb(110, 112, 168), rgb(236, 238, 252)      # white-lavender gown
    UNDER_D, UNDER_L = rgb(80, 90, 150), rgb(190, 200, 240)
    TRIM_D, TRIM_L = rgb(70, 80, 110), rgb(220, 228, 244)        # silver
    GEM = (0.3, 0.7, 1.0); EYE = (0.86, 0.96, 1.0); HEM = (0.55, 0.85, 1.0)

A = Atlas('rogue_texture')
A.recolour((0, 0), SKIN_D, SKIN_L)                           # face and skin
A.recolour((0, 1), HAIR_D * 0.7, HAIR_D * 1.25)              # her own hair under the mane: the mane's roots
A.recolour((0, 2), SKIN_D * 0.4, SKIN_D)                     # brows, lashes (the eyes get the glow material)
A.metal((0, 3), TRIM_D, TRIM_L)                              # buckles and studs
A.recolour((0, 5), GOWN_D, GOWN_L * 0.7)                     # straps
A.recolour((0, 6), GOWN_D, GOWN_L * 0.7)
A.recolour((1, 0), GOWN_D, GOWN_L)                           # tunic: the gown's bodice
A.recolour((1, 1), SKIN_D, SKIN_L)                           # sleeves under the bell sleeves: bare arms
A.recolour((2, 5), SKIN_D, SKIN_L)                           # gloves: bare hands
A.recolour((1, 7), GOWN_D, GOWN_L)                           # trousers and pouches: under the gown
A.recolour((2, 3), GOWN_D, GOWN_L)
v, u = A.grid()
S_GOWN, S_UNDER, S_HAIR, S_EAR, S_TRIM, S_CLAW, S_BONE, S_SLEEVE = (2, 0), (2, 1), (2, 2), (2, 4), (2, 6), (2, 7), (3, 0), (3, 1)
# the gown: darker at the waist, lighter to the hem, its folds' hollows shaded (u runs round the gown)
fold = 0.5 + 0.5 * np.cos(u * 2 * math.pi * 12)
col = GOWN_D[None, None] * (1 - ss(0.0, 0.85, v)[..., None]) + GOWN_L[None, None] * ss(0.0, 0.85, v)[..., None]
A.put(S_GOWN, col * (0.78 + 0.22 * fold)[..., None] * A.blotch(amt=0.03)[..., None])
col = UNDER_D[None, None] * (1 - ss(0.0, 0.9, v)[..., None]) + UNDER_L[None, None] * ss(0.0, 0.9, v)[..., None]
A.put(S_UNDER, col * (0.8 + 0.2 * fold)[..., None])
# the sleeves: as the gown, but along the arm
A.put(S_SLEEVE, (GOWN_D[None, None] * (1 - ss(0, 1, v)[..., None]) + GOWN_L[None, None] * ss(0, 1, v)[..., None]) * (0.8 + 0.2 * fold)[..., None])
# the mane: dark at the roots, bright at the tips, streaked (v = height up the mane)
streak = 0.5 + 0.5 * np.sin(u * 2 * math.pi * 9 + 3 * np.sin(v * 7))
col = HAIR_D[None, None] * (1 - ss(0.05, 0.95, v)[..., None]) + HAIR_L[None, None] * ss(0.05, 0.95, v)[..., None]
A.put(S_HAIR, col * (0.8 + 0.25 * streak)[..., None])
d = np.abs(u - 0.5) * 2
col = SKIN_D[None, None] * (1 - ss(0, 0.6, v)[..., None]) + SKIN_L[None, None] * ss(0, 0.6, v)[..., None]
A.put(S_EAR, col * (1 - 0.3 * (1 - ss(0.1, 0.5, d)))[..., None])
A.metal(S_TRIM, TRIM_D, TRIM_L)
A.recolour(S_CLAW, rgb(30, 34, 52), SKIN_L * 0.95)
A.recolour(S_BONE, rgb(120, 112, 96), rgb(240, 232, 210))
mat = bpy.data.materials['rogue_texture']; mat.name = f'{NAME}_ghost'
A.save(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png', mat)
glow = glow_material('banshee_glow', EYE, 1.0)
gem = glow_material('banshee_gem_glow', GEM, 1.2)
hemglow = glow_material('banshee_hem_glow', HEM, 0.6) if HEM else None

head = bpy.data.objects[f'{P}_Head']
head.data.materials.append(glow)
uvl = head.data.uv_layers.active
n_eye = 0
for p in head.data.polygons:
    us = [uvl.data[i].uv for i in p.loop_indices]
    cu, cv = sum(x[0] for x in us) / len(us), sum(x[1] for x in us) / len(us)
    if 2 / 8 <= cu < 3 / 8 and cv >= 0.75 and p.center.y < -0.2 and p.center.z < 1.78:
        p.material_index = 1; n_eye += 1
print('BANSHEE eye faces', n_eye)

# ---- Measurements of the slim body ----
bodyo = bpy.data.objects[f'{P}_Body']
bv = [bodyo.matrix_world @ x.co for x in bodyo.data.vertices]
def girth(z, dz=0.03):
    pts = [p for p in bv if abs(p.z - z) < dz]
    return max(abs(p.x) for p in pts), max(-p.y for p in pts), max(p.y for p in pts)
WAIST_Z = 0.7
wx, wyf, wyb = girth(WAIST_Z)
print('BANSHEE waist', round(wx, 3), round(wyf, 3), round(wyb, 3))

def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ---- The gown: a lofted bell from the waist to the ground, folded, its hem cut into tattered points ----
N = 36
def gown(name, sw, rings, open_front=0.0, hem_jag=0.1, front_short=0.06, inset=0.0, glow_band=None):
    """rings: (z, rx, ry_front, ry_back, fold); built as two layers (outer and inner) joined at the hem."""
    part = Part(name, rig, mat)
    verts, faces, fuv, wts = [], [], [], []
    lo = open_front  # (radians either side of the front left open)
    angs = [(-math.pi / 2 + lo) + (2 * math.pi - 2 * lo) * k / N for k in range(N + 1)] if lo else [2 * math.pi * k / N for k in range(N)]
    closed = not lo
    nr = len(rings); ncol = len(angs)
    for layer, sgrow in enumerate((1.0, 0.94)):
        for i, (z, rx, ryf, ryb, fd) in enumerate(rings):
            last = i == nr - 1
            for k, a in enumerate(angs):
                c, s = math.cos(a), math.sin(a)
                ry = ryf if s < 0 else ryb
                f = 1 + fd * math.cos(12 * a)
                x, y = c * rx * f * sgrow, s * ry * f * sgrow
                zz = z
                if last:
                    zz = z + (hem_jag if k % 2 else 0.0) + front_short * max(0.0, -s)
                    zz = max(zz, 0.03)
                verts.append(V(x, y, zz + inset))
                t = i / (nr - 1)
                wts.append({'hips': 1.0} if t > 0.15 else {'hips': 0.6, 'spine': 0.4})
    off = nr * ncol
    def vid(layer, i, k): return layer * off + i * ncol + (k % ncol)
    kmax = ncol if closed else ncol - 1
    for i in range(nr - 1):
        for k in range(kmax):
            uv = [swatch_uv(sw, k / kmax, i / (nr - 1)), swatch_uv(sw, (k + 1) / kmax, i / (nr - 1)),
                  swatch_uv(sw, (k + 1) / kmax, (i + 1) / (nr - 1)), swatch_uv(sw, k / kmax, (i + 1) / (nr - 1))]
            faces.append((vid(0, i, k), vid(0, i, k + 1), vid(0, i + 1, k + 1), vid(0, i + 1, k))); fuv.append(uv)
            faces.append((vid(1, i + 1, k), vid(1, i + 1, k + 1), vid(1, i, k + 1), vid(1, i, k))); fuv.append(list(reversed(uv)))
    for k in range(kmax):  # the hem's rim
        uv = [swatch_uv(sw, k / kmax, 0.98)] * 4
        faces.append((vid(0, nr - 1, k), vid(1, nr - 1, k), vid(1, nr - 1, k + 1), vid(0, nr - 1, k + 1))); fuv.append(uv)
    if not closed:  # the open front's edges
        for i in range(nr - 1):
            for k in (0, ncol - 1):
                faces.append((vid(0, i, k), vid(0, i + 1, k), vid(1, i + 1, k), vid(1, i, k))); fuv.append([swatch_uv(sw, 0.02, 0.5)] * 4)
    part.add(verts, faces, fuv, wts)
    ob = smooth(part.build())
    if glow_band is not None:
        ob.data.materials.append(glow_band[0])
        for p in ob.data.polygons:
            if p.center.z < glow_band[1]: p.material_index = 1
    return ob

# The Rogue's body reaches down to the top of her thighs (0.36): the gown starts at the waist and flares out past it.
WR = max(wx, (wyf + wyb) / 2) + 0.03
gown_rings = [(WAIST_Z + 0.02, wx + 0.02, wyf + 0.02, wyb + 0.02, 0.0), (0.58, WR + 0.05, wyf + 0.08, wyb + 0.06, 0.02),
              (0.45, WR + 0.12, wyf + 0.15, wyb + 0.12, 0.04), (0.32, WR + 0.22, wyf + 0.25, wyb + 0.24, 0.06),
              (0.2, WR + 0.34, wyf + 0.36, wyb + 0.38, 0.07), (0.1, WR + 0.46, wyf + 0.46, wyb + 0.52, 0.08),
              (0.04, WR + 0.56, wyf + 0.54, wyb + 0.64, 0.08)]
if DARK:
    under = gown(f'{P}_Underskirt', S_UNDER, gown_rings, hem_jag=0.06, front_short=0.0, glow_band=(hemglow, 0.11))
    over_rings = [(z, rx + 0.02, ryf + 0.02, ryb + 0.02, fd) for z, rx, ryf, ryb, fd in gown_rings]
    gown(f'{P}_Gown', S_GOWN, over_rings, open_front=math.radians(28), hem_jag=0.1, front_short=0.0, glow_band=(hemglow, 0.11))
else:
    gown(f'{P}_Gown', S_GOWN, gown_rings, hem_jag=0.1, front_short=0.05, glow_band=(hemglow, 0.11))

# ---- Bell sleeves: open from the elbow, hanging low under the arm in tatters ----
def sleeve():
    part = Part(f'{P}_Sleeve_L', rig, mat)
    xs = [0.44, 0.52, 0.6, 0.68, 0.76, 0.82]
    n = 14; verts, faces, fuv, wts = [], [], [], []
    for layer, g in enumerate((1.0, 0.9)):
        for i, x in enumerate(xs):
            t = i / (len(xs) - 1)
            ry, rz = 0.075 + 0.08 * t, 0.075 + 0.17 * t * t
            cz = 1.107 - 0.13 * t * t
            for k in range(n):
                a = 2 * math.pi * k / n
                yy, zz = math.cos(a) * ry * g, math.sin(a) * rz * g
                xx = x + (0.06 * (k % 2) if i == len(xs) - 1 else 0.0) + (0.05 * max(0, -math.sin(a)) * t)
                verts.append(V(xx, yy, cz + zz))
                wts.append({'lowerarm.l': 1.0} if i > 0 else {'lowerarm.l': 0.6, 'upperarm.l': 0.4})
    off = len(xs) * n
    for i in range(len(xs) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            uv = [swatch_uv(S_SLEEVE, k / n, i / 5), swatch_uv(S_SLEEVE, (k + 1) / n, i / 5), swatch_uv(S_SLEEVE, (k + 1) / n, (i + 1) / 5), swatch_uv(S_SLEEVE, k / n, (i + 1) / 5)]
            a, b, c, d = i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k
            faces.append((a, d, c, b)); fuv.append([uv[0], uv[3], uv[2], uv[1]])
            faces.append((off + a, off + b, off + c, off + d)); fuv.append(uv)
    i = len(xs) - 1
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((i * n + k, i * n + k2, off + i * n + k2, off + i * n + k)); fuv.append([swatch_uv(S_SLEEVE, 0.5, 0.97)] * 4)
    part.add(verts, faces, fuv, wts)
    return part
sl = sleeve(); smooth(sl.build()); smooth(sl.build(mirror=True))

# ---- Clawed hands: four long hooked claws off each hand ----
cl = Part(f'{P}_Claws_L', rig, mat)
for j, yy in enumerate((-0.07, -0.025, 0.02, 0.065)):
    L = 0.2 if j in (1, 2) else 0.16
    tube(cl, S_CLAW, [(0.875, yy, 1.1), (0.875 + L * 0.55, yy - 0.015, 1.085), (0.875 + L * 0.9, yy - 0.025, 1.04), (0.875 + L, yy - 0.03, 0.99)],
         [0.022, 0.018, 0.01, 0.0], {'hand.l': 1.0}, sides=6)
tube(cl, S_CLAW, [(0.8, -0.09, 1.1), (0.86, -0.15, 1.08), (0.9, -0.18, 1.04)], [0.02, 0.012, 0.0], {'hand.l': 1.0}, sides=6)  # (the thumb's)
smooth(cl.build()); smooth(cl.build(mirror=True))

# ---- A belt with a clasp: a skull for the wailer, a gem for both ----
bt = Part(f'{P}_Belt', rig, mat)
ring = [(math.cos(math.radians(a)) * (wx + 0.03), (-(wyf + 0.03) if math.sin(math.radians(a)) < 0 else (wyb + 0.03)) * abs(math.sin(math.radians(a))), WAIST_Z + 0.02)
        for a in range(0, 361, 20)]
tube(bt, S_TRIM, ring, [0.035] * len(ring), {'spine': 0.5, 'hips': 0.5}, sides=6)
smooth(bt.build())
cz = WAIST_Z + 0.03; cy = -(wyf + 0.06)
cp = Part(f'{P}_Clasp', rig, mat)
shell(cp, S_TRIM, (0, cy + 0.02, cz), (0.1, 0.03, 0.08), {'spine': 0.5, 'hips': 0.5}, lat=(-90, 90), lon=(180, 360), seg=(4, 8), thick=0.02)
smooth(cp.build())
gm = Part(f'{P}_Gem', rig, gem)
shell(gm, (0, 0), (0, cy - 0.005, cz), (0.045, 0.03, 0.045), {'spine': 0.5, 'hips': 0.5}, lat=(-90, 90), lon=(180, 360), seg=(4, 8), thick=0.01)
smooth(gm.build())

# (shrieker) a tall fan of lilac spines behind the neck.
if DARK:
    fan = Part(f'{P}_Collar', rig, mat)
    for i, a in enumerate(range(-70, 71, 20)):
        r = math.radians(a)
        root = V(math.sin(r) * 0.2, 0.14 + math.cos(r) * 0.04, 1.2)
        D = V(math.sin(r) * 0.55, 0.35, 1.0)
        blade(fan, S_GOWN, tuple(root), D, V(math.cos(r), -math.sin(r) * 0.3, 0), 0.62 - abs(a) * 0.002, 0.16, t=0.03,
              bones={'chest': 1.0}, bend=V(math.sin(r) * 0.08, 0.12, 0), profile=(0.8, 1.0, 0.7, 0.35, 0.0))
    smooth(fan.build())

# ---- Ears: long, swept up and back ----
ears = Part(f'{P}_Ear_L', rig, mat)
ear(ears, S_EAR, (0.42, 0.06, 1.66), 1, length=0.85, width=0.26, up=0.7, back=0.55)
ears.build(); ears.build(mirror=True)

# ---- The mane: a great upswept mass of hair like a cold (or red) flame, grown from metaballs ----
scene = bpy.context.scene
mb = bpy.data.metaballs.new('Mane'); mb.resolution = 0.035; mb.render_resolution = 0.035; mb.threshold = 0.6
mbo = bpy.data.objects.new('Mane', mb); scene.collection.objects.link(mbo)
def blob(c, r, sx=1, sy=1, sz=1, rot=None):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
    if rot is not None: e.rotation = rot
def along(d): return Vector((0, 1, 0)).rotation_difference(d)
def lock(a, d, L, r0, n=10, curl=Vector((0, 0, 0))):
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(p, r0 * (1 - 0.68 * t), 0.8, 1.6, 0.8, rot=along(dd))
        p = p + dd * (L / (n - 1))
# a cap of hair over the crown and back of the skull
blob(V(0, 0.02, 1.93), 0.46, 1.15, 1.08, 0.72)
blob(V(0, 0.22, 1.72), 0.4, 1.12, 0.9, 0.95)
# the flame: locks from the crown, the middle ones tallest, swept up and back, the outer ones splayed out
import random
rnd = random.Random(7)
for i in range(15):
    t = (i / 14) * 2 - 1                         # -1 .. 1 across the head
    base = V(t * 0.4, -0.02 + 0.06 * (1 - abs(t)), 1.98 + 0.06 * (1 - abs(t)) - 0.1 * abs(t))
    d = V(t * 0.75, 0.3 + rnd.uniform(-0.1, 0.15), 1.0)
    L = (1.3 - 0.55 * abs(t) ** 1.5) * rnd.uniform(0.9, 1.05)
    lock(base, d, L, 0.18 - 0.04 * abs(t), curl=V(t * 0.45 + rnd.uniform(-0.2, 0.2), 0.3, 0))
for i in range(8):                               # a second row behind, swept further back
    t = (i / 7) * 2 - 1
    base = V(t * 0.3, 0.3, 1.85)
    lock(base, V(t * 0.8, 0.8, 0.9), 0.95 - 0.35 * abs(t), 0.13, curl=V(t * 0.4, 0.3, 0.2))
for s in (-1, 1):                                # wisps at the temples, rising beside the ears
    lock(V(s * 0.4, -0.05, 1.82), V(s * 0.6, 0.2, 1.0), 0.6, 0.09, n=6, curl=V(s * 0.3, 0.2, 0))
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = f'{P}_Mane'
mane = bpy.data.objects.new(f'{P}_Mane', me); scene.collection.objects.link(mane)
bpy.data.objects.remove(mbo)
bpy.context.view_layer.objects.active = mane
for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.028)), ('SMOOTH', dict(factor=0.5, iterations=3)), ('DECIMATE', dict(ratio=0.13))):
    m = mane.modifiers.new(kind, kind)
    for k, x in kw.items(): setattr(m, k, x)
    bpy.ops.object.modifier_apply(modifier=m.name)
smooth(mane)
mane.data.materials.append(mat)
uvm = mane.data.uv_layers.new(name='UVMap')
zs = [x.co.z for x in mane.data.vertices]; z0, z1 = min(zs), max(zs)
for p in mane.data.polygons:
    for li in p.loop_indices:
        co = mane.data.vertices[mane.data.loops[li].vertex_index].co
        uu = (math.atan2(co.y - 0.1, co.x) / (2 * math.pi)) % 1.0
        vv = min(0.98, max(0.02, (co.z - z0) / (z1 - z0)))
        uvm.data[li].uv = swatch_uv(S_HAIR, uu, vv)
mane.parent = rig
vg = mane.vertex_groups.new(name='head'); vg.add(list(range(len(mane.data.vertices))), 1.0, 'REPLACE')
mane.modifiers.new('Armature', 'ARMATURE').object = rig
print('BANSHEE mane tris', sum(len(p.vertices) - 2 for p in mane.data.polygons))

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(P) and not o.hide_render]
ground_head(rig, meshes)
export(rig, P, OUT, NAME)
