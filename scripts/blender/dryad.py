# Builds the dryads (models/dryad source GLB; the Grovewild Spearmaiden, and her green-skinned sister the Grovewild
# Thornguard as a palette of the same model) in Blender, headless: KayKit's Rogue from the waist up (her rig, head,
# body, arms and every one of the Adventurers' animations, kept), standing out of the front of a slender fawn's body
# built new on new bones, as the centaur's horse half is (scripts/blender/centaurkit.py keys its motion). Her legs,
# cape, crossbows, knives and throwable set aside. (Reference brief: mobs/dryad/reference-brief.md on the models branch.)
#
# As the Classic dryads (Ashenvale, Feralas, Moonglade, Maraudon): a night elf maiden to the waist, lilac-pink skin
# (moss green for the Thornguard, as Maraudon's), a mass of curly moss-green hair to the shoulders with leaves in it,
# long ears swept up and back, glowing gold eyes; a bra of two great gold-green leaves and leaf pauldrons on her
# shoulders, vine armlets; and below, a fawn's body: chestnut hide with a pale belly and fawn spots along the back, a
# white tuft down the front where maiden meets deer, a ruff of fur round the join, long slender legs with woven pink
# wraps on the shins, square gold cuffs above dark cloven hooves, and a short white tail. A long spear with a gold leaf
# blade in her right hand.
#
# The fawn's motion keyed into the clips the game plays (Idle, Running_A, Throw, 1H_Melee_Attack_Stab, Hit_A,
# Death_A): a light trot, rising on the hind legs as she throws, a lunge with the stab, a flinch, and the legs folding.
#
# One atlas (the Rogue's, repainted) plus a small glow material for the eyes (dryad_glow). The Thornguard's atlas
# (same layout) is written as dryad-moss_texture.png and swapped in by the game (TINTS in src/ui/models.ts).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/dryad.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/dryad.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/dryad.blend,
# <out>/dryad_texture.png and <out>/dryad-moss_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head
from body import slim_body
from nelfkit import V, rgb, ss, load, set_aside, Atlas, swatch_uv, blade, tube, glow_material, export
import nelfkit

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'
P = 'Dryad'

rig = load(SRC, f'{P}_Rig')
set_aside(['Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere', 'Rogue_LegLeft', 'Rogue_LegRight'])
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']:
    bpy.data.objects[f'Rogue_{a}'].name = f'{P}_{a}'

# ---- Raised onto the fawn: the hips and everything above them (bones and meshes) lifted ----
LIFT = 1.0
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
def lift(b):
    b.head.z += LIFT; b.tail.z += LIFT
    for c in b.children: lift(c)
lift(rig.data.edit_bones['hips'])
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r'):
    b = rig.data.edit_bones.get(n)
    if b: b.head.z += LIFT; b.tail.z += LIFT
bpy.ops.object.mode_set(mode='OBJECT')
for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']:
    for v in bpy.data.objects[f'{P}_{a}'].data.vertices: v.co.z += LIFT
bpy.context.view_layer.update()
# Her waist was skinned partly to the (now unused) leg bones: all of that to the hips.
body = bpy.data.objects[f'{P}_Body']
gh = body.vertex_groups.get('hips') or body.vertex_groups.new(name='hips')
for g in list(body.vertex_groups):
    if g.name.split('.')[0] in ('upperleg', 'lowerleg', 'foot', 'toes'):
        for v in body.data.vertices:
            for x in v.groups:
                if x.group == g.index and x.weight > 0: gh.add([v.index], x.weight, 'ADD')
        body.vertex_groups.remove(g)

# Her belt, buckles and straps (the Rogue's leather, row 0 cols 3, 5, 6 on her body) painted as bare skin (the tunic's
# swatch): dryads wear leaves. (Cut away, they'd leave a gap at the waist.)
uvb = body.data.uv_layers.active.data
for p in body.data.polygons:
    u = sum(uvb[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uvb[i].uv.y for i in p.loop_indices) / p.loop_total
    r, c = 3 - int(v * 4), int(u * 8)
    if (r, c) in ((0, 3), (0, 5), (0, 6)):
        for i in p.loop_indices: uvb[i].uv.x += (0 - c) / 8; uvb[i].uv.y -= (1 - r) / 4

# ---- The shared slim body and head first (her new parts are then fitted to the measured result) ----
human = [bpy.data.objects[f'{P}_{a}'] for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']]
slim_body(rig, human)
ground_head(rig, human)

# ---- The texture: the Rogue's atlas, repainted (twice: the Thornguard's moss palette, then the Spearmaiden's) ----
S_HIDE, S_LEG, S_HOOF, S_WRAP, S_GOLD, S_TUFT, S_LEAF, S_LEAF2 = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6), (3, 7)
S_HAIR, S_EAR, S_VINE, S_SHAFT, S_BLADE, S_BAND, S_FLOWER = (2, 0), (2, 1), (2, 2), (2, 4), (2, 6), (2, 7), (0, 7)
PALETTES = {
    'lilac': dict(skin=(rgb(164, 70, 146), rgb(246, 160, 222)), hair=(rgb(40, 70, 12), rgb(176, 200, 64)),
                  leaf=(rgb(120, 110, 20), rgb(232, 218, 84), rgb(236, 150, 40)), hide=(rgb(60, 26, 16), rgb(140, 66, 34), rgb(204, 120, 66)),
                  belly=rgb(236, 214, 190), wrap=(rgb(150, 50, 84), rgb(244, 140, 170)), band=(rgb(170, 90, 20), rgb(250, 190, 70)),
                  vine=(rgb(40, 90, 30), rgb(130, 200, 80)), flower=(rgb(80, 120, 230), rgb(200, 230, 255))),
    'moss': dict(skin=(rgb(30, 100, 56), rgb(140, 232, 150)), hair=(rgb(30, 64, 14), rgb(150, 200, 60)),
                 leaf=(rgb(130, 70, 14), rgb(240, 170, 60), rgb(250, 220, 110)), hide=(rgb(46, 40, 14), rgb(104, 90, 34), rgb(170, 150, 70)),
                 belly=rgb(226, 230, 196), wrap=(rgb(40, 110, 80), rgb(170, 240, 200)), band=(rgb(150, 150, 140), rgb(250, 250, 240)),
                 vine=(rgb(90, 60, 20), rgb(200, 150, 70)), flower=(rgb(220, 120, 30), rgb(255, 230, 150))),
}
GOLD_D, GOLD_L = rgb(120, 76, 22), rgb(250, 214, 116)

def paint_atlas(A, pal):
    SKIN_D, SKIN_L = pal['skin']; HAIR_D, HAIR_L = pal['hair']; LEAF_D, LEAF_L, LEAF_T = pal['leaf']
    HIDE_D, HIDE, HIDE_L = pal['hide']; BELLY = pal['belly']; WRAP_D, WRAP_L = pal['wrap']; BAND_D, BAND_L = pal['band']
    VINE_D, VINE_L = pal['vine']
    def mix(a, b, t):
        a = a[None, None] if np.ndim(a) == 1 else a; b = b[None, None] if np.ndim(b) == 1 else b
        return a * (1 - t) + b * t
    v, u = A.grid()
    U, Vv = np.broadcast_to(u, (A.SH, A.SW)), np.broadcast_to(v, (A.SH, A.SW))
    # The Rogue's own swatches: bare skin for her face, tunic, sleeves and gloves; moss hair; gold buckles; vines for
    # her straps and belt; her shorts the fawn's hide (they're the join).
    A.recolour((0, 0), SKIN_D, SKIN_L)
    for rc in [(1, 0), (1, 1), (2, 5)]: A.recolour(rc, SKIN_D, SKIN_L * 0.97, mottle=0.03)
    A.recolour((0, 1), HAIR_D, HAIR_L, mottle=0.08)
    A.recolour((0, 2), rgb(30, 30, 10), rgb(90, 100, 40))
    A.metal((0, 3), GOLD_D, GOLD_L)
    for rc in [(0, 5), (0, 6)]: A.recolour(rc, VINE_D, VINE_L, mottle=0.06)
    A.recolour((1, 7), HIDE_D, HIDE, mottle=0.06)
    # The hide: u round the barrel (0 the spine, 0.25 her left flank, 0.5 the belly, 0.75 her right), v from the chest
    # (0) to the rump (1). Chestnut, darker down the spine, a pale belly, fawn spots in rows along the back.
    top = 0.5 + 0.5 * np.cos(2 * np.pi * U)
    col = mix(BELLY, HIDE, ss(0.08, 0.32, top)[..., None]); col = mix(col, HIDE_L, (ss(0.4, 0.62, top) * (1 - ss(0.75, 0.95, top)))[..., None] * 0.6)
    col = mix(col, HIDE_D, ss(0.85, 1.0, top)[..., None] * 0.45)
    spots = np.zeros_like(U)
    rs = np.random.default_rng(11)
    for side in (0.13, 0.87, 0.2, 0.8):
        for k in range(7):
            cv = 0.2 + 0.1 * k + rs.uniform(-0.03, 0.03) + (0.05 if side in (0.2, 0.8) else 0)
            if cv > 0.9: continue
            cu = side + rs.uniform(-0.015, 0.015)
            spots = np.maximum(spots, 1 - ss(0.016, 0.026, np.hypot((U - cu) * 1.0, (Vv - cv) * 0.45)))
    col = mix(col, BELLY * 1.04, spots[..., None] * 0.9)
    A.put(S_HIDE, col * A.blotch(amt=0.05)[..., None])
    # The legs: u round the leg (0 its front), v down it. Hide, lit down the front, a pale inside, darker to the hoof.
    front = 0.5 + 0.5 * np.cos(2 * np.pi * U)
    col = mix(HIDE_D, HIDE_L, ss(0.0, 1.0, front)[..., None] * 0.8) * (1 - 0.3 * ss(0.6, 1.0, Vv))[..., None]
    inside = 1 - ss(0.05, 0.15, np.abs(U - 0.75))
    A.put(S_LEG, mix(col, BELLY * 0.9, inside[..., None] * 0.5) * A.blotch(amt=0.04)[..., None])
    A.put(S_HOOF, mix(rgb(20, 16, 18), rgb(96, 80, 74), ss(0.0, 1.0, Vv)[..., None]) * (0.85 + 0.15 * np.cos(2 * np.pi * U))[..., None])
    # Woven wraps: diamonds of dark thread over the pink, a bright rim top and bottom.
    weave = np.abs(((U * 6 + Vv * 4) % 1) - 0.5) * 2; weave2 = np.abs(((U * 6 - Vv * 4) % 1) - 0.5) * 2
    lines = 1 - ss(0.0, 0.18, np.minimum(weave, weave2))
    col = mix(WRAP_L, WRAP_D, lines[..., None] * 0.7) * (1 - 0.3 * (1 - ss(0.0, 0.1, Vv)) - 0.3 * ss(0.9, 1.0, Vv))[..., None]
    A.put(S_WRAP, col)
    A.metal(S_GOLD, GOLD_D, GOLD_L)
    # The tuft and the ruff: white fur, in broad locks, shaded at the root.
    locks = 0.5 + 0.5 * np.cos(2 * np.pi * U * 3)
    A.put(S_TUFT, mix(BELLY * 0.72, BELLY * 1.05, ss(0.0, 0.7, Vv)[..., None]) * (0.85 + 0.15 * locks)[..., None])
    # Leaves (u across the leaf, v root to tip): gold-green, a pale midrib, veins, the tips turning orange.
    d = np.abs(U - 0.5) * 2
    col = mix(LEAF_D, LEAF_L, ss(0.0, 0.6, Vv)[..., None] * (1 - 0.4 * d)[..., None])
    col = mix(col, LEAF_T, ss(0.6, 1.0, Vv)[..., None] * 0.75)
    rib = 1 - ss(0.0, 0.08, d)
    veins = (1 - ss(0.0, 0.1, np.abs(((Vv * 5 - d * 1.5) % 1) - 0.5) * 2)) * ss(0.1, 0.3, d) * (1 - ss(0.8, 1, d))
    col = col * (1 - 0.25 * veins)[..., None] + 0.25 * rib[..., None]
    A.put(S_LEAF, col)
    A.put(S_LEAF2, mix(VINE_D, VINE_L, ss(0.0, 0.8, Vv)[..., None]) * (1 - 0.3 * d)[..., None] + 0.15 * rib[..., None])
    # Her curls: moss green, dark between the twists, lit along them.
    curl = 0.5 + 0.5 * np.sin(2 * np.pi * (Vv * 5 + U))
    A.put(S_HAIR, mix(HAIR_D, HAIR_L, (0.25 + 0.75 * curl)[..., None] * ss(-0.2, 0.6, 1 - d)[..., None]))
    # The ears: skin, darker down the cupped middle, a light rim.
    col = mix(SKIN_D, SKIN_L, ss(0, 0.6, Vv)[..., None]) * (1 - 0.35 * (1 - ss(0.1, 0.5, d)))[..., None] + 0.08 * ss(0.8, 0.95, d)[..., None]
    A.put(S_EAR, col)
    A.put(S_VINE, mix(VINE_D, VINE_L, (0.5 + 0.5 * np.sin(2 * np.pi * (U * 2 + Vv * 3)))[..., None]))
    # The spear: a red-brown shaft, a gold leaf blade with a bright edge, gold bands.
    A.put(S_SHAFT, mix(rgb(70, 22, 18), rgb(170, 60, 40), ss(0.1, 0.6, 1 - d)[..., None]))
    col = mix(GOLD_D, GOLD_L, ss(0.0, 0.7, U)[..., None]) + 0.25 * (1 - ss(0.0, 0.08, np.abs(U - 0.85)))[..., None]
    A.put(S_BLADE, col)
    A.put(S_BAND, mix(BAND_D, BAND_L, ss(0.0, 0.8, Vv)[..., None]) * (1 - 0.3 * ss(0.7, 1, d))[..., None])
    FL_D, FL_L = pal['flower']
    A.put(S_FLOWER, mix(FL_D, FL_L, ss(0.0, 0.9, Vv)[..., None]) + 0.3 * (1 - ss(0.0, 0.15, np.hypot(U - 0.5, Vv)))[..., None])

mat = bpy.data.materials['rogue_texture']; mat.name = 'dryad'
A = Atlas('rogue_texture'); paint_atlas(A, PALETTES['moss'])
A.save('dryad-moss', f'{OUT}/dryad-moss_texture.png', mat)
A = Atlas('rogue_texture'); paint_atlas(A, PALETTES['lilac'])
A.save('dryad_texture', f'{OUT}/dryad_texture.png', mat)

# Glowing gold eyes: the head's eye faces (the dark swatch, row 0 col 2, low on the front of the head) on dryad_glow.
glow = glow_material('dryad_glow', (1.0, 0.92, 0.55), 1.0)
headm = bpy.data.objects[f'{P}_Head']
headm.data.materials.append(glow)
uvl = headm.data.uv_layers.active
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv); HBOT = min(p.z for p in hv)
HFRONT = min(p.y for p in hv); HBACK = max(p.y for p in hv); HX = max(p.x for p in hv)
eyes = []
for p in headm.data.polygons:
    us = [uvl.data[i].uv for i in p.loop_indices]
    cu, cv = sum(x[0] for x in us) / len(us), sum(x[1] for x in us) / len(us)
    if 2 / 8 <= cu < 3 / 8 and cv >= 0.75 and p.center.y < HFRONT + 0.12:
        eyes.append(p)
# (the brows are the same swatch: the eyes are the lower faces of it)
if eyes:
    zs = sorted(p.center.z for p in eyes); zcut = zs[0] + (zs[-1] - zs[0]) * 0.55
    for p in eyes:
        if p.center.z < zcut: p.material_index = 1
eye_c = [p.center for p in eyes if p.material_index == 1]
EYE_Z = sum(p.z for p in eye_c) / len(eye_c); EYE_Y = min(p.y for p in eye_c)
print('DRYAD head', round(HBOT, 3), round(HTOP, 3), 'front', round(HFRONT, 3), 'back', round(HBACK, 3), 'x', round(HX, 3), 'eyes', len(eye_c), round(EYE_Y, 3), round(EYE_Z, 3))

# ---- Parts ----
class Part(nelfkit.Part):
    """nelfkit's Part, smooth-shaded where asked, mirroring the fawn's leg bones too."""
    def build(self, mirror=False, smooth=False):
        ob = super().build(mirror)
        if mirror:
            for g in ob.vertex_groups:
                if '_fl_' in g.name or '_hl_' in g.name: g.name = g.name.replace('_fl_', '_fr_').replace('_hl_', '_hr_')
        for p in ob.data.polygons: p.use_smooth = smooth
        return ob
def part(name): return Part(name, rig, mat)

def frame_of(T, hint):
    T = T.normalized(); A_ = hint - T * hint.dot(T)
    if A_.length < 1e-5: A_ = V(1, 0, 0) - T * T.x
    A_.normalize(); return A_, T.cross(A_)

def loft(pt, sw, pts, radii, weights, hint, sides=12, v0=0.0, v1=1.0, cap0=True, cap1=True, wobble=None):
    """Rings round a line of points: radii (r along the hint, r across), u round from the hint side, v down the line."""
    verts, faces, fuv, wts, rings = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        T = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        A_, B = frame_of(T, hint)
        ra, rb = radii[i]; ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            f = wobble(i, k) if wobble else 1.0
            verts.append(pts[i] + (A_ * math.cos(a) * ra + B * math.sin(a) * rb) * f); ring.append(len(verts) - 1); wts.append(weights[i])
        rings.append(ring)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            fuv.append([swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)])
    for ok, ring, vv, rev in ((cap0, rings[0], v0, True), (cap1, rings[-1], v1, False)):
        if not ok: continue
        c = sum((verts[x] for x in ring), Vector()) / sides
        verts.append(c); wts.append(weights[0] if rev else weights[-1]); ci = len(verts) - 1
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], ci)
            faces.append(tuple(reversed(f)) if rev else f); fuv.append([swatch_uv(sw, 0.5, vv)] * 3)
    pt.add(verts, faces, fuv, wts)

def catmull(pts, n_per):
    out = []
    Pp = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = Pp[i], Pp[i + 1], Pp[i + 2], Pp[i + 3]
        for k in range(n_per if i < len(pts) - 2 else n_per + 1):
            t = k / n_per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    return out

# ---- The fawn's bones ----
# Joints in the rest pose (Z up, facing -Y; +X her left). Each leg: top (in the body), knee / hock, fetlock, the hoof's
# sole. Long and slender: the forelegs straight under her hips, the hind legs' hocks high and back.
LEGS = {
    'fl': [V(0.12, -0.04, 1.1), V(0.12, -0.08, 0.56), V(0.12, -0.05, 0.15), V(0.12, -0.08, 0.0)],
    'hl': [V(0.14, 0.66, 1.16), V(0.14, 0.86, 0.56), V(0.14, 0.74, 0.15), V(0.14, 0.73, 0.0)],
}
for k in ('fl', 'hl'): LEGS[k[0] + 'r'] = [V(-p.x, p.y, p.z) for p in LEGS[k]]
TAILJ = [V(0, 0.98, 1.28), V(0, 1.06, 1.38), V(0, 1.12, 1.5)]
BARREL = (V(0, 0.3, 1.15), V(0, 0.6, 1.15))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
b = eb.new('barrel'); b.head, b.tail = BARREL; b.parent = eb['root']; b.roll = 0
eb['hips'].use_connect = False; eb['hips'].parent = b
for k, J in LEGS.items():
    prev = eb['barrel']
    for i in range(3):
        nb = eb.new(f'leg_{k}_{i}'); nb.head, nb.tail = J[i], J[i + 1]; nb.parent = prev; nb.use_connect = False
        nb.align_roll(V(0, -1, 0)); prev = nb
prev = eb['barrel']
for i in range(2):
    nb = eb.new(f'tail_{i}'); nb.head, nb.tail = TAILJ[i], TAILJ[i + 1]; nb.parent = prev; nb.align_roll(V(0, 0, 1)); prev = nb
bpy.ops.object.mode_set(mode='OBJECT')

# The waist where she meets the fawn: measured from her body.
bv = [body.matrix_world @ v.co for v in body.data.vertices]
WZ = min(p.z for p in bv)
waist = [p for p in bv if p.z < WZ + 0.08]
WX = max(abs(p.x) for p in waist); WFRONT = min(p.y for p in waist); WBACK = max(p.y for p in waist)
print('DRYAD waist z', round(WZ, 3), 'x', round(WX, 3), 'y', round(WFRONT, 3), round(WBACK, 3))

BB = {'barrel': 1.0}
# The barrel: from the chest (rising up into her waist) to the rump. Each ring: (y, centre z, half-width, half-height).
RINGS = [(-0.2, 1.3, 0.1, 0.13), (-0.17, 1.27, 0.19, 0.22), (-0.1, 1.24, 0.23, 0.27), (0.04, 1.2, 0.24, 0.26),
         (0.25, 1.17, 0.22, 0.22), (0.5, 1.18, 0.22, 0.21), (0.7, 1.2, 0.23, 0.22), (0.86, 1.22, 0.2, 0.2),
         (0.96, 1.24, 0.14, 0.15), (1.02, 1.25, 0.06, 0.07), (1.03, 1.25, 0.01, 0.01)]
pts = [V(0, y, z) for y, z, _, _ in RINGS]
barrel = part(f'{P}_Barrel')
loft(barrel, S_HIDE, pts, [(rz, rx) for _, _, rx, rz in RINGS], [BB] * len(RINGS), V(0, 0, 1), sides=20)
barrel.build(smooth=True)

def leg_weight(k, s):
    if s == 0: return {f'leg_{k}_0': 1.0}
    if s == 0.5: return {f'leg_{k}_0': 0.5, f'leg_{k}_1': 0.5}
    if s == 1: return {f'leg_{k}_1': 1.0}
    if s == 1.5: return {f'leg_{k}_1': 0.5, f'leg_{k}_2': 0.5}
    return {f'leg_{k}_2': 1.0}
for k, front in (('fl', True), ('hl', False)):
    top, knee, fet, sole = LEGS[k]
    if front:
        prof = [(top + V(0, 0, 0.12), 0.11, 0.1, 0), (top, 0.11, 0.095, 0), (top.lerp(knee, 0.45), 0.085, 0.075, 0), (knee + V(0, 0, 0.07), 0.062, 0.058, 0),
                (knee, 0.058, 0.055, 0.5), (knee.lerp(fet, 0.5), 0.045, 0.042, 1), (fet + V(0, 0, 0.03), 0.048, 0.045, 1.5), (fet, 0.05, 0.046, 1.5), (fet.lerp(sole, 0.55), 0.045, 0.042, 2)]
    else:
        prof = [(top + V(0, -0.03, 0.1), 0.17, 0.13, 0), (top, 0.17, 0.13, 0), (top.lerp(knee, 0.4) + V(0, -0.02, 0), 0.13, 0.1, 0), (knee + V(0, -0.02, 0.08), 0.07, 0.06, 0),
                (knee, 0.06, 0.05, 0.5), (knee.lerp(fet, 0.5), 0.045, 0.042, 1), (fet + V(0, 0, 0.03), 0.048, 0.045, 1.5), (fet, 0.05, 0.046, 1.5), (fet.lerp(sole, 0.55), 0.045, 0.042, 2)]
    leg = part(f'{P}_Leg{k[0].upper()}_L')
    loft(leg, S_LEG, [p for p, *_ in prof], [(a, b) for _, a, b, _ in prof], [leg_weight(k, s) for *_, s in prof], V(0, -1, 0), sides=12)
    # Cloven hooves: two dark toes, pointed forward.
    for sx in (-1, 1):
        o = V(sx * 0.024, 0, 0)
        loft(leg, S_HOOF, [sole + o + V(0, 0.05, 0.075), sole + o + V(0, 0.0, 0.04), sole + o + V(0, -0.06, 0.012)],
             [(0.045, 0.026), (0.042, 0.03), (0.012, 0.012)], [leg_weight(k, 2)] * 3, V(0, 0, 1), sides=8)
    # Woven wraps on the shins, a gold band at the top, a square gold cuff below.
    w0, w1 = knee.lerp(fet, 0.12), knee.lerp(fet, 0.88)
    loft(leg, S_WRAP, [w0, w0.lerp(w1, 0.5), w1], [(0.06, 0.057), (0.058, 0.055), (0.062, 0.058)], [leg_weight(k, 1)] * 3, V(0, -1, 0), sides=12)
    loft(leg, S_BAND, [w0 + (w0 - w1).normalized() * 0.02, w0 - (w0 - w1).normalized() * 0.035], [(0.072, 0.068)] * 2, [leg_weight(k, 1)] * 2, V(0, -1, 0), sides=12)
    c0 = fet + V(0, 0, 0.1)
    loft(leg, S_GOLD, [c0 + V(0, 0, 0.035), c0, c0 - V(0, 0, 0.035)], [(0.09, 0.09), (0.11, 0.11), (0.09, 0.09)], [leg_weight(k, 1)] * 3, V(0.7, -0.7, 0), sides=4)
    # Knee bands: two narrow coloured bands above the wraps (as the references' striped garters).
    for f in (0.25, 0.55):
        c = top.lerp(knee, 0.62 + 0.15 * f)
        r = (0.075 if front else 0.09) * (1.0 - 0.3 * f)
        loft(leg, S_BAND, [c + V(0, 0, 0.02), c - V(0, 0, 0.02)], [(r, r * 0.95)] * 2, [leg_weight(k, 0)] * 2, V(0, -1, 0), sides=12)
    leg.build(smooth=True); leg.build(mirror=True, smooth=True)

# The tail: short, flicked up, white beneath.
tl = part(f'{P}_Tail')
D = (TAILJ[2] - TAILJ[0]).normalized()
loft(tl, S_TUFT, [TAILJ[0] - D * 0.05, TAILJ[0] + D * 0.05, TAILJ[1], TAILJ[1] + D * 0.08, TAILJ[2]],
     [(0.06, 0.07), (0.075, 0.085), (0.07, 0.08), (0.05, 0.06), (0.0, 0.0)],
     [BB, {'tail_0': 1.0}, {'tail_0': 0.5, 'tail_1': 0.5}, {'tail_1': 1.0}, {'tail_1': 1.0}], V(0, -1, 0), sides=10, cap1=False)
tl.build(smooth=True)

# The join: a ruff of fur tufts round her hips where skin turns to hide, and the white tuft down the front.
ruff = part(f'{P}_Ruff')
JZ = WZ + 0.06
NR = 16
for j in range(NR):
    a = 2 * math.pi * (j + 0.5) / NR
    rx, ry = WX + 0.03, (WBACK - WFRONT) / 2 + 0.03
    cy = (WBACK + WFRONT) / 2
    root = V(math.sin(a) * rx, cy - math.cos(a) * ry, JZ + 0.04 * ((j % 2) - 0.5))
    out = V(math.sin(a), -math.cos(a), 0)
    L = 0.17 + 0.03 * (j % 2)
    blade(ruff, (1, 7) if math.cos(a) < 0.85 else S_TUFT, tuple(root), out * 0.35 + V(0, 0, -1), out.cross(V(0, 0, 1)), L, 0.24, t=0.05,
          bones={'hips': 0.5, 'barrel': 0.5}, bend=out * 0.08, profile=(1.0, 1.0, 0.95, 0.75, 0.0))
# The white tuft: a broad fall of white fur from below her navel down the fawn's chest.
for sx, L, w_ in ((0, 0.36, 0.2), (0.06, 0.28, 0.12), (-0.06, 0.28, 0.12)):
    blade(ruff, S_TUFT, (sx, WFRONT - 0.035, JZ + 0.1), V(sx * 0.6, -0.12, -1), V(1, 0, 0), L, w_, t=0.05, bones={'hips': 0.4, 'barrel': 0.6},
          bend=V(0, -0.1, 0), profile=(0.9, 1.0, 0.85, 0.5, 0.0))
ruff.build(smooth=True)

# ---- Her leaves and hair ----
HB = {'head': 1.0}
CB = {'chest': 1.0}
def chest_front(x, z):
    near = [p for p in bv if abs(p.x - x) < 0.04 and abs(p.z - z) < 0.04]
    return min(p.y for p in near) if near else -0.2
# The bra: on each side two great leaves crossing over the breast, their tips out and up, and a vine between.
CHZ = rig.data.bones['chest'].head_local.z
bra = part(f'{P}_Bra')
for s_ in (1, -1):
    bx, bz = s_ * 0.1, CHZ + 0.1
    by = chest_front(bx, bz)
    for D_, L, w_ in ((V(s_ * 0.5, -0.05, 1.0), 0.32, 0.24), (V(s_ * 1.0, 0.1, 0.4), 0.28, 0.2)):
        blade(bra, S_LEAF, (bx - s_ * 0.05, by - 0.01, bz - 0.08), D_, V(0, -1, 0).cross(D_), L, w_, t=0.04, bones=CB,
              bend=V(0, -0.12, 0), profile=(0.7, 1.0, 0.95, 0.6, 0.0))
tube(bra, S_VINE, [(-0.2, chest_front(-0.1, CHZ + 0.04) + 0.03, CHZ + 0.04), (0, chest_front(0, CHZ + 0.06) - 0.02, CHZ + 0.06),
                   (0.2, chest_front(0.1, CHZ + 0.04) + 0.03, CHZ + 0.04)], [0.018, 0.02, 0.018], CB, sides=5)
bra.build(smooth=True)
# Leaf pauldrons: a fan of four leaves on each shoulder, swept out and down, and a vine armlet round each upper arm.
pd = part(f'{P}_Pauldron_L')
UA = {'upperarm.l': 1.0}
sh = rig.data.bones['upperarm.l'].head_local
arm = bpy.data.objects[f'{P}_ArmLeft']
av = [arm.matrix_world @ v.co for v in arm.data.vertices]
def arm_r(x):
    near = [p for p in av if abs(p.x - x) < 0.03]
    return max((V(0, p.y, p.z) - V(0, sh.y, sh.z)).length for p in near) if near else 0.08
for i, a in enumerate((-50, -15, 20, 55)):
    r = math.radians(a)
    D_ = V(0.8, math.sin(r) * 0.9, 0.4 - 0.15 * abs(math.sin(r)))
    blade(pd, S_LEAF, (sh.x + 0.05, sh.y + math.sin(r) * 0.05, sh.z + arm_r(sh.x + 0.05) * 0.9), D_, V(0, math.cos(r), -0.2), 0.4 - 0.05 * abs(math.sin(r)), 0.2,
          t=0.05, bones=UA, bend=V(0, 0, -0.12), profile=(0.7, 1.0, 0.95, 0.55, 0.0))
for x in (sh.x + 0.16, sh.x + 0.42):
    r = arm_r(x) + 0.012
    bone = UA if x < 0.454 else {'lowerarm.l': 1.0}
    tube(pd, S_VINE, [(x, sh.y + r * math.cos(t), sh.z + r * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 11)], [0.018] * 11, bone, sides=5)
    blade(pd, S_LEAF2, (x, sh.y - r, sh.z + 0.01), V(0.4, -0.3, 1), V(1, 0, 0), 0.1, 0.07, t=0.025, bones=bone)
pd.build(smooth=True); pd.build(mirror=True, smooth=True)

# Ears: long, swept up and back (an elf's), from the sides of the head.
ears = part(f'{P}_Ear_L')
nelfkit.ear(ears, S_EAR, (HX - 0.04, EYE_Y + 0.17, EYE_Z + 0.0), 1, length=0.42, width=0.15, up=0.7, back=0.6)
ears.build(); ears.build(mirror=True)

# Hair: a mass of curly moss-green locks from the crown down to the shoulders, a few falling in front of them, a cap
# over the crown, and leaves and a flower or two caught in it.
hair = part(f'{P}_Hair')
hr = np.random.default_rng(7)
CHW = {'head': 0.4, 'chest': 0.6}
def curl(root, D, L, r, w0, w1, turns=2.0, amp=0.03, phase=0.0, droop=0.2):
    """A curly lock: a tapered tube winding round a sagging line from root along D."""
    D = V(*D).normalized(); root = V(*root)
    A_, B = frame_of(D, V(0, 0, 1) if abs(D.z) < 0.9 else V(1, 0, 0))
    n = 10; pts, rads, ws = [], [], []
    for i in range(n + 1):
        t = i / n; th = 2 * math.pi * turns * t + phase
        pts.append(root + D * (L * t) + V(0, 0, -droop) * (L * t * t) + (A_ * math.cos(th) + B * math.sin(th)) * amp * min(1.0, t * 3))
        rads.append(r * (1 - 0.75 * t ** 1.5) if i < n else 0.0)
        ws.append({k_: w0.get(k_, 0) * (1 - t) + w1.get(k_, 0) * t for k_ in set(w0) | set(w1)})
    tube(hair, S_HAIR, [tuple(p) for p in pts], rads, [w for w, r in zip(ws, rads) for _ in range(6 if r > 0 else 1)], sides=6)
HMID_Y = (HFRONT + HBACK) / 2
NBACK = 13
for i in range(NBACK):  # round the back and sides of the head, falling to the shoulders
    a = math.pi * (i / (NBACK - 1) - 0.5) * 1.5      # -0.75pi .. 0.75pi round from the back
    sx, sy = math.sin(a), math.cos(a)
    root = V(sx * HX * 0.8, HMID_Y + sy * (HBACK - HMID_Y) * 0.75, HTOP - 0.1 - 0.06 * abs(sx))
    out = V(sx, sy, 0)
    curl(tuple(root), tuple(out * 0.45 + V(0, 0, -1)), 0.5 + hr.uniform(-0.05, 0.06) - 0.08 * abs(sx), 0.065, HB, CHW,
         turns=1.6 + hr.uniform(0, 0.5), amp=0.035, phase=hr.uniform(0, 6.28), droop=0.05)
for s_ in (1, -1):  # in front of the shoulders: three locks each side from behind the ears onto the chest
    for k in range(3):
        root = V(s_ * (HX * 0.85 - 0.03 * k), EYE_Y + 0.2 + 0.05 * k, EYE_Z + 0.04)
        curl(tuple(root), (s_ * (0.25 + 0.1 * k), -0.3 + 0.1 * k, -1), 0.46 + 0.04 * k, 0.06, HB, {'head': 0.3, 'chest': 0.7},
             turns=1.8, amp=0.03, phase=k * 2.1 + (0 if s_ > 0 else 1), droop=0.0)
# A fringe of short curls over the brow, swept to the sides.
for s_ in (1, -1):
    for k in range(2):
        root = V(s_ * (0.05 + 0.08 * k), HFRONT + 0.08, HTOP - 0.05 - 0.03 * k)
        curl(tuple(root), (s_ * (0.8 + 0.2 * k), -0.4, -0.5), 0.2, 0.05, HB, HB, turns=0.9, amp=0.02, phase=k * 1.4, droop=0.05)
# Leaves in her hair, and a pale blue flower over one ear.
for k, (a, z) in enumerate([(-0.5, -0.02), (0.6, -0.05), (2.3, -0.1), (-2.4, -0.08), (1.4, 0.0), (-1.3, 0.0)]):
    out = V(math.sin(a), -math.cos(a), 0.3)
    root = V(math.sin(a) * HX * 0.85, HMID_Y - math.cos(a) * (HBACK - HMID_Y) * 0.85, HTOP - 0.12 + z)
    blade(hair, S_LEAF, tuple(root), out, out.cross(V(0, 0, 1)), 0.17, 0.1, t=0.03, bones=HB, bend=V(0, 0, -0.04))
fc = V(HX * 0.85, EYE_Y + 0.1, HTOP - 0.1)
for k in range(5):
    a = 2 * math.pi * k / 5
    D_ = V(0.5, -0.3, 0) + V(0, math.cos(a), math.sin(a)) * 0.9
    blade(hair, S_FLOWER, tuple(fc), D_, V(0.5, -0.3, 0).cross(D_), 0.09, 0.07, t=0.02, bones=HB, bend=V(0.02, -0.01, 0))
hair.build(smooth=True)

# ---- The spear (right hand; a KayKit weapon points forward, down -Y from the hand) ----
hs = rig.data.bones['handslot.r'].head_local
HXs, HZs = hs.x, hs.z
RH = {'hand.r': 1.0}
sp = part(f'{P}_Spear')
tube(sp, S_SHAFT, [(HXs, 0.6, HZs), (HXs, -0.95, HZs)], [0.026, 0.026], RH, sides=6)
tube(sp, S_GOLD, [(HXs, 0.62, HZs), (HXs, 0.55, HZs)], [0.04, 0.035], RH, sides=6)
for y in (-0.92, -0.86):
    tube(sp, S_BAND, [(HXs, y + 0.02, HZs), (HXs, y - 0.02, HZs)], [0.036, 0.036], RH, sides=6)
blade(sp, S_BLADE, (HXs, -0.95, HZs), V(0, -1, 0), V(0, 0, 1), 0.42, 0.17, t=0.045, bones=RH, bend=V(0, 0, 0),
      profile=(0.35, 0.95, 1.0, 0.6, 0.0))
# two small leaves tied below the blade
for s_ in (1, -1):
    blade(sp, S_LEAF2, (HXs, -0.84, HZs), V(0, 0.6, s_ * -1.0), V(1, 0, 0), 0.14, 0.07, t=0.02, bones=RH)
sp.build(smooth=False)

# ---- The fawn's motion, keyed into the clips the game plays ----
import centaurkit as K
K.setup(rig)
from centaurkit import REST, SOLE, PIV_HIND, barrel_M, key_pose, key_clip, sm, TAU
def idle(fr, t):
    b = math.sin(TAU * t)
    Mb = barrel_M(V(0, 0, 0.01 * b), pitch=0.6 * math.sin(TAU * t + 1), roll=0.6 * math.sin(TAU * t))
    key_pose(fr, Mb, SOLE, tail=(0.15 * math.sin(TAU * t * 2), 0.1 + 0.08 * b))
key_clip('Idle', idle)

def run(fr, t):
    # A light trot: diagonal pairs together, a springy bob.
    STRIDE, DUTY = 0.52, 0.5
    Mb = barrel_M(V(0, 0, 0.05 + 0.04 * math.cos(2 * TAU * t)), pitch=2.0 * math.sin(TAU * t * 2 + 0.6), roll=1.2 * math.sin(TAU * t))
    soles, curls = {}, {}
    for k, ph in (('fl', 0.0), ('hr', 0.0), ('fr', 0.5), ('hl', 0.5)):
        p = (t + ph) % 1.0; s0 = SOLE[k]
        if p < DUTY:
            f = p / DUTY; soles[k] = s0 + V(0, -STRIDE / 2 + STRIDE * f, 0); curls[k] = 0.0
        else:
            f = (p - DUTY) / (1 - DUTY)
            h = (0.22 if k[0] == 'f' else 0.16) * math.sin(math.pi * f)
            soles[k] = s0 + V(0, STRIDE / 2 - STRIDE * sm(f), h); curls[k] = math.radians(75 if k[0] == 'f' else 40) * math.sin(math.pi * f)
    key_pose(fr, Mb, soles, curls, tail=(0.1 * math.sin(TAU * t), 0.45 + 0.1 * math.sin(2 * TAU * t)))
key_clip('Running_A', run)

def throw(fr, t):
    # Rises a little on the hind legs as the arm goes back, and drops onto her forelegs as the spear flies (~0.55).
    rear = sm(t / 0.4) * (1 - sm((t - 0.45) / 0.2))
    drop = math.sin(math.pi * max(0.0, min(1.0, (t - 0.5) / 0.3)))
    Mb = barrel_M(V(0, 0.04 * rear - 0.05 * drop, -0.03 * drop), pitch=9 * rear - 3 * drop, pivot=PIV_HIND)
    soles, curls = dict(SOLE), {}
    for k in ('fl', 'fr'):
        moved = (Mb @ REST['barrel'].inverted()) @ SOLE[k]
        soles[k] = V(moved.x, moved.y + 0.06 * rear, max(0.0, moved.z - 0.05 * rear) + (0.05 * rear if k == 'fr' else 0.0))
        curls[k] = math.radians(60) * rear if k == 'fr' else math.radians(20) * rear
    key_pose(fr, Mb, soles, curls, tail=(0.1 * math.sin(TAU * t), 0.3 + 0.3 * rear))
key_clip('Throw', throw)

def stab(fr, t):
    # Leans back, then lunges forward and down behind the spear (the clip's thrust is about halfway).
    back = sm(t / 0.35) * (1 - sm((t - 0.35) / 0.15))
    lunge = sm((t - 0.35) / 0.2) * (1 - sm((t - 0.7) / 0.3))
    Mb = barrel_M(V(0, 0.06 * back - 0.12 * lunge, -0.04 * lunge), pitch=4 * back - 5 * lunge)
    soles = dict(SOLE)
    soles['fl'] = SOLE['fl'] + V(0, -0.14 * lunge, 0)
    key_pose(fr, Mb, soles, {}, tail=(0.0, 0.3 + 0.3 * lunge))
key_clip('1H_Melee_Attack_Stab', stab)

def hit(fr, t):
    e = sm(t / 0.25) * (1 - sm((t - 0.25) / 0.75))
    Mb = barrel_M(V(0, 0.07 * e, 0.02 * e), pitch=5 * e, roll=-2 * e)
    key_pose(fr, Mb, SOLE, tail=(-0.3 * e, 0.6 * e))
key_clip('Hit_A', hit)

def death(fr, t):
    # The legs give way: the body sinks to the ground and rolls onto her right side, the forelegs folding under.
    e = sm(t / 0.85)
    Mb = barrel_M(V(-0.1 * e, 0.0, -0.78 * e), pitch=-5 * e, roll=22 * e, pivot=V(0, 0.35, 0.8))
    soles = {}
    for k, s0 in SOLE.items():
        dy = 0.3 if k[0] == 'f' else -0.22
        dx = -0.1 if k[1] == 'r' else -0.02
        soles[k] = s0 + V(dx * e, dy * e, 0.05 * e)
    key_pose(fr, Mb, soles, {k: math.radians(45) * e for k in SOLE}, tail=(0.2 * e, -0.3 * e))
key_clip('Death_A', death)

for clip, keep_loc, keep_rot in (('Idle', 0.5, 1.0), ('Running_A', 0.2, 0.6), ('Throw', 0.3, 1.0), ('1H_Melee_Attack_Stab', 0.3, 1.0),
                                 ('Hit_A', 0.4, 1.0), ('Death_A', 0.0, 0.35)):
    K.damp_hips(clip, keep_loc, keep_rot)
K.rest_pose()

export(rig, P, OUT, 'dryad')
