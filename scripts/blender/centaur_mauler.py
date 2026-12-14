# Builds the Centaur Ironhoof (models/centaurbrute source GLB), the centaurs' heavy brute, on the Centaur's build: opens
# centaur.blend (its horse half, the Barbarian torso, rig, clips and atlas, so a rebuild of the Centaur carries over),
# sets his axe, thorn band and topknot aside and arms him as the Classic maulers (Kolkar, Gelkis, Magram): a red leather
# cap with an iron spike, a red plate cuirass with iron bosses, a red plate peytral over the horse's chest, red plate
# down every cannon to the feathering, and a great two-handed warhammer, a copper drum banded in steel, spiked at both
# faces. The horse's motion keyed into 2H_Melee_Attack_Chop as well (rears as the hammer goes up, slams down on it).
#
#   python scripts/blender/centaur_mauler.py <centaur.blend> <out dir>
#
# Writes <out>/centaur_mauler.glb, <out>/centaur_mauler.blend and <out>/centaur_mauler_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
BLEND, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
NAME = 'centaur_mauler'
def V(*a): return Vector(a)

bpy.ops.wm.open_mainfile(filepath=BLEND)
rig = bpy.data.objects['Centaur_Rig']
rig.animation_data.action = None
rig.data.pose_position = 'REST'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
bpy.context.view_layer.update()
removed = bpy.data.collections['removed-original-parts']
def set_aside(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
for n in ['Centaur_Axe', 'Centaur_Thorns', 'Centaur_Topknot']: set_aside(bpy.data.objects[n])
mat = bpy.data.materials['centaur']

# ---- The texture: the centaur's atlas, new swatches painted on the free ones ----
src = next(n.image for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
W_, H_ = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a = a[None, None] if np.ndim(a) == 1 else a; b = b[None, None] if np.ndim(b) == 1 else b
    return a * (1 - t) + b * t
def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

PL_D, PL, PL_L = rgb(70, 14, 12), rgb(178, 40, 28), rgb(255, 128, 90)
IRON_D, IRON, IRON_L = rgb(34, 34, 42), rgb(96, 98, 110), rgb(220, 224, 236)
CU_D, CU, CU_L = rgb(80, 34, 16), rgb(166, 86, 44), rgb(240, 170, 110)
WOOD_D, WOOD = rgb(46, 28, 18), rgb(112, 72, 40)
CAP_D, CAP, CAP_L = rgb(80, 18, 14), rgb(160, 42, 30), rgb(230, 110, 76)
GEM_D, GEM = rgb(20, 40, 110), rgb(110, 170, 255)
S_PLATE, S_IRON, S_COPPER, S_WOOD, S_CAP, S_GEM = (1, 3), (1, 4), (1, 5), (1, 6), (2, 1), (2, 2)
# Red lacquered plate (v along the part): a lit face, a bright rolled rim at the top edge, shadow in the lower edge.
paint(S_PLATE, lambda u, v: mix(PL_D, PL, ss(-0.2, 0.6, 0.5 + 0.5 * np.cos((u - 0.0) * 2 * np.pi)) * (1 - 0.45 * ss(0.75, 1.0, v)))
      + (PL_L - PL)[None, None] * (1 - ss(0.0, 0.12, v)) * 0.9)
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0.0, 0.7, v)) + (IRON_L - IRON)[None, None] * (1 - ss(0.0, 0.18, np.hypot(u - 0.35, v - 0.75))))
# The hammer's copper drum (u round it, v along it): bright up top, dark below, two raised steel bands painted at the ends.
def drum(u, v):
    c = mix(CU_D, CU, ss(-0.3, 0.7, 0.5 + 0.5 * np.cos(u * 2 * np.pi))) + (CU_L - CU)[None, None] * 0.6 * (np.abs(((u + 0.5) % 1) - 0.5) < 0.05)
    band = ((v < 0.14) | (v > 0.86) | (np.abs(v - 0.5) < 0.05)).astype(np.float32)
    return mix(c, mix(IRON_D, IRON_L, ss(-0.3, 0.8, 0.5 + 0.5 * np.cos(u * 2 * np.pi))), band)
paint(S_COPPER, drum)
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, ss(0.0, 0.6, 0.5 + 0.5 * np.cos(u * 2 * np.pi))) * (0.85 + 0.15 * np.sin(v * 60 + u * 3)) )
paint(S_CAP, lambda u, v: mix(CAP_D, CAP, ss(0.0, 0.8, v)) + (CAP_L - CAP)[None, None] * 0.5 * (np.abs(((u * 6) % 1) - 0.5) < 0.04))
paint(S_GEM, lambda u, v: mix(GEM_D, GEM, ss(0.0, 0.9, 1 - np.hypot(u - 0.4, v - 0.6) * 1.6)))
img = bpy.data.images.new(f'{NAME}_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/{NAME}_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
mat.name = 'centaurbrute'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# ---- Part builders (as centaur_caster.py) ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)
class Part:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]; self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs; self.weights += w if isinstance(w, list) else [w] * len(verts)
    def build(self, mirror=False, smooth=False):
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(mat)
        ob = bpy.data.objects.new(self.name[:-2] + '_R' if mirror else self.name, me)
        bpy.context.scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.weights):
            for bn, x in w.items():
                if mirror: bn = bn.replace('.l', '.r').replace('_fl_', '_fr_').replace('_hl_', '_hr_')
                (ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)).add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob
def frame_of(T, hint):
    T = T.normalized(); A = hint - T * hint.dot(T)
    if A.length < 1e-5: A = V(1, 0, 0) - T * T.x
    A.normalize(); return A, T.cross(A)
def loft(part, sw, pts, radii, weights, hint, sides=10, cap0=True, cap1=True, ring_fn=None):
    """Rings round a line of points; ring_fn(i, a) -> offset overrides the elliptical ring (a = angle from the hint)."""
    verts, faces, fuv, wts, rings = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        A, B = frame_of(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)], hint)
        ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            off = ring_fn(i, a) if ring_fn else A * math.cos(a) * radii[i][0] + B * math.sin(a) * radii[i][1]
            verts.append(pts[i] + off); ring.append(len(verts) - 1); wts.append(weights[i])
        rings.append(ring)
    for i in range(n - 1):
        va, vb = i / (n - 1), (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            fuv.append([swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)])
    for ok, ring, vv, rev, w in ((cap0, rings[0], 0, True, weights[0]), (cap1, rings[-1], 1, False, weights[-1])):
        if not ok: continue
        verts.append(sum((verts[x] for x in ring), Vector()) / sides); wts.append(w); ci = len(verts) - 1
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], ci)
            faces.append(tuple(reversed(f)) if rev else f); fuv.append([swatch_uv(sw, 0.5, vv)] * 3)
    part.add(verts, faces, fuv, wts)
def ball(part, sw, c, r, bones, rings=4, sides=8):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [c + V(0, 0, r.z)], [], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    uv = lambda i: swatch_uv(sw, 0.5 + 0.4 * (verts[i] - c).x / max(r), 0.5 + 0.45 * (verts[i] - c).z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        for f in [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))] + \
                 [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]:
            faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)
def shell(part, sw, grid, thick, weights):
    """A thick plate from a grid of (point, outward normal) rows: a front face, a back face thick behind it, a rim."""
    nr, nc = len(grid), len(grid[0])
    verts, faces, fuv, wts = [], [], [], []
    for side in (0, 1):
        for i in range(nr):
            for j in range(nc):
                p, nrm = grid[i][j]
                verts.append(p - nrm * thick * side); wts.append(weights(i, j))
    idx = lambda s, i, j: s * nr * nc + i * nc + j
    for i in range(nr - 1):
        for j in range(nc - 1):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            uvq = [swatch_uv(sw, b / (nc - 1), a / (nr - 1)) for a, b in q]
            faces.append(tuple(idx(0, a, b) for a, b in q)); fuv.append(uvq)
            faces.append(tuple(idx(1, a, b) for a, b in reversed(q))); fuv.append(list(reversed(uvq)))
    edge = [(0, j) for j in range(nc)] + [(i, nc - 1) for i in range(1, nr)] + [(nr - 1, j) for j in range(nc - 2, -1, -1)] + [(i, 0) for i in range(nr - 2, 0, -1)]
    for k in range(len(edge)):
        a, b = edge[k], edge[(k + 1) % len(edge)]
        faces.append((idx(0, *b), idx(0, *a), idx(1, *a), idx(1, *b))); fuv.append([swatch_uv(sw, 0.5, 0.02)] * 4)
    part.add(verts, faces, fuv, wts)

# ---- The helm: a red leather cap over the crown, a rolled rim, an iron spike on top ----
headm = bpy.data.objects['Centaur_Head']
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
zmin, zmax = min(p.z for p in hv), max(p.z for p in hv)
HB = {'head': 1.0}
top_v = [p for p in hv if p.z > zmax - 0.12]
cx, cy = 0.0, sum(p.y for p in top_v) / len(top_v)
def rad_at(z, a, band=0.035):
    d = V(math.sin(a), -math.cos(a), 0)
    near = [p for p in hv if abs(p.z - z) < band]
    r = [(p - V(cx, cy, p.z)).dot(d) for p in near if (p - V(cx, cy, p.z)).normalized().dot(d) > 0.85]
    return max(r) if r else None
CAP_Z0 = zmin + 0.69 * (zmax - zmin)
NS = 16
levels = [CAP_Z0 + (zmax - CAP_Z0) * s for s in (0.0, 0.35, 0.65, 0.88)]
base_r = [rad_at(CAP_Z0, 2 * math.pi * k / NS) or 0.3 for k in range(NS)]
cap = Part('Ironhoof_Cap')
def cap_ring(i, a):
    k = int(round(a / (2 * math.pi) * NS)) % NS
    z = levels[i]; r = rad_at(z, a)
    r = (r if r is not None else base_r[k] * 0.6) + 0.04
    return V(math.sin(a) * r, -math.cos(a) * r, 0)
loft(cap, S_CAP, [V(cx, cy, z) for z in levels], None, [HB] * len(levels), V(0, -1, 0), sides=NS, cap0=False, cap1=True, ring_fn=cap_ring)
# (the rim: a thick rolled band round the brow)
loft(cap, S_PLATE, [V(cx, cy, CAP_Z0 - 0.035), V(cx, cy, CAP_Z0 + 0.045)], None, [HB] * 2, V(0, -1, 0), sides=NS,
     ring_fn=lambda i, a: V(math.sin(a), -math.cos(a), 0) * (base_r[int(round(a / (2 * math.pi) * NS)) % NS] + 0.065))
loft(cap, S_IRON, [V(cx, cy, zmax + 0.0), V(cx, cy, zmax + 0.07), V(cx, cy, zmax + 0.26)], [(0.07, 0.07), (0.045, 0.045), (0.0, 0.0)], [HB] * 3, V(0, -1, 0), sides=8, cap1=False)
for k in range(0, NS, 2):
    a = 2 * math.pi * k / NS
    if math.cos(a) < -0.3: continue
    r = base_r[k] + 0.09
    ball(cap, S_IRON, (cx + math.sin(a) * r, cy - math.cos(a) * r, CAP_Z0 + 0.005), 0.026, HB, rings=3, sides=6)
cap.build(smooth=True)

# ---- The cuirass: red plate round his torso, from the band up under the arms, iron bosses on the breast ----
bodym = bpy.data.objects['Centaur_Body']
bv = [bodym.matrix_world @ v.co for v in bodym.data.vertices]
def body_r(z, a, band=0.04):
    d = V(math.sin(a), -math.cos(a), 0)
    r = [V(p.x, p.y, 0).dot(d) for p in bv if abs(p.z - z) < band and V(p.x, p.y, 0).normalized().dot(d) > 0.9]
    return max(r) if r else 0.2
def zw(z):
    if z < 1.46: return {'hips': 1.0}
    if z < 1.62: return {'hips': 0.4, 'spine': 0.6}
    if z < 1.8: return {'spine': 1.0}
    if z < 1.9: return {'spine': 0.5, 'chest': 0.5}
    return {'chest': 1.0}
CZS = [1.42, 1.55, 1.7, 1.84, 1.96, 2.06]
NC = 18
cr = [[body_r(z, 2 * math.pi * k / NC) + 0.045 for k in range(NC)] for z in CZS]
# (a little flare at the hem and a deep chest: the plate reads as plate, not paint)
cr[0] = [r + 0.03 for r in cr[0]]
for i in (3, 4):
    cr[i] = [r + 0.03 * max(0.0, math.cos(2 * math.pi * k / NC)) for k, r in enumerate(cr[i])]
cuir = Part('Ironhoof_Cuirass')
loft(cuir, S_PLATE, [V(0, 0, z) for z in CZS], None, [zw(z) for z in CZS], V(0, -1, 0), sides=NC, cap0=False, cap1=False,
     ring_fn=lambda i, a: V(math.sin(a), -math.cos(a), 0) * cr[i][int(round(a / (2 * math.pi) * NC)) % NC])
# (the top edge rolled over: an inner lip so the open neck isn't a paper edge)
loft(cuir, S_PLATE, [V(0, 0, CZS[-1]), V(0, 0, CZS[-1] + 0.03)], None, [zw(2.06)] * 2, V(0, -1, 0), sides=NC, cap0=False, cap1=False,
     ring_fn=lambda i, a: V(math.sin(a), -math.cos(a), 0) * (cr[-1][int(round(a / (2 * math.pi) * NC)) % NC] - 0.03 * i))
for s in (1, -1):
    for z in (1.9, 1.62):
        a = math.radians(28 * s)
        k = int(round(a / (2 * math.pi) * NC)) % NC
        r = cr[CZS.index(1.96) if z > 1.8 else 2][k] + 0.01
        ball(cuir, S_IRON, (math.sin(a) * r, -math.cos(a) * r, z), (0.055, 0.04, 0.055), zw(z), rings=4, sides=8)
# (a raised ridge down the middle of the breast)
k0 = 0
loft(cuir, S_PLATE, [V(0, -cr[i][k0] - 0.005, z) for i, z in enumerate(CZS[1:5], 1)], [(0.03, 0.025)] * 4, [zw(z) for z in CZS[1:5]], V(0, -1, 0), sides=6)
cuir.build(smooth=False)

# ---- The peytral: a red plate shield over the horse's chest, under the band ----
barrel = bpy.data.objects['Centaur_Barrel']
dg = bpy.context.evaluated_depsgraph_get()
bvh = BVHTree.FromObject(barrel, dg)
grid = []
for zi, z in enumerate(np.linspace(1.3, 0.8, 6)):
    hw = 0.27 - 0.06 * abs(zi - 2) / 3              # (narrower at the top and the bottom, as the chest rounds off)
    row = []
    for xi, x in enumerate(np.linspace(-hw, hw, 9)):
        hit = bvh.ray_cast(V(x, -3, z), V(0, 1, 0))
        p = barrel.matrix_world @ hit[0] if hit[0] is not None else None
        row.append(p)
    ys = [p.y for p in row if p is not None]
    row = [(p if p is not None else V(x, max(ys), z)) for p, x in zip(row, np.linspace(-hw, hw, 9))]
    grid.append(row)
# (the plate stands off the hide along the surface's smoothed normal, so its edges don't splay out)
def nrm_at(i, j):
    a = grid[i][min(j + 1, 8)] - grid[i][max(j - 1, 0)]; b = grid[min(i + 1, 5)][j] - grid[max(i - 1, 0)][j]
    n = b.cross(a).normalized()
    return n if n.y < 0 else -n
grid = [[(grid[i][j] + nrm_at(i, j) * 0.045, nrm_at(i, j)) for j in range(9)] for i in range(6)]
pey = Part('Ironhoof_Peytral')
shell(pey, S_PLATE, grid, 0.04, lambda i, j: {'barrel': 1.0})
for i in (1, 3):
    for j in (2, 4, 6):
        p, nrm = grid[i][j]
        ball(pey, S_IRON, p + nrm * 0.015, 0.04, {'barrel': 1.0}, rings=3, sides=6)
pey.build(smooth=True)

# ---- Plate down every cannon: two overlapping cuffs from the knee to above the feathering, a cop on the knee ----
for k in ('fl', 'hl'):
    b1 = rig.data.bones[f'leg_{k}_1']
    knee, fet = b1.head_local.copy(), b1.tail_local.copy()
    LW = {f'leg_{k}_1': 1.0}
    lp = Part(f'Ironhoof_Shin{k[0].upper()}_L')
    for a0, a1, r0, r1 in ((0.02, 0.5, 0.13, 0.115), (0.42, 0.78, 0.118, 0.11)):
        p0, p1 = knee.lerp(fet, a0), knee.lerp(fet, a1)
        loft(lp, S_PLATE, [p0, p0.lerp(p1, 0.1), p1], [(r0 * 0.96, r0 * 0.86), (r0, r0 * 0.9), (r1, r1 * 0.88)], [LW] * 3, V(0, -1, 0), sides=10)
    front = -1 if k[0] == 'f' else 1
    ball(lp, S_PLATE, knee + V(0, front * 0.1, 0.02), (0.11, 0.07, 0.12), {f'leg_{k}_0': 0.5, f'leg_{k}_1': 0.5}, rings=4, sides=8)
    ball(lp, S_IRON, knee + V(0, front * 0.165, 0.02), 0.035, {f'leg_{k}_0': 0.5, f'leg_{k}_1': 0.5}, rings=3, sides=6)
    lp.build(smooth=True); lp.build(mirror=True, smooth=True)

# ---- The warhammer: a long haft through his right hand (the left joins it in the two-handed clips), its head a great
# copper drum across the haft, banded in steel, a blue-gemmed spike on each face, a spike on top ----
hs_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
def hl(x, y, z): return hs_mw @ V(x, y, z)
SB = {'handslot.r': 1.0}
ham = Part('Ironhoof_Hammer')
loft(ham, S_WOOD, [hl(0, -0.5, 0), hl(0, 0.2, 0), hl(0, 0.7, 0), hl(0, 1.12, 0)], [(0.048, 0.048)] * 4, [SB] * 4, hs_mw.to_3x3() @ V(1, 0, 0), sides=8)
loft(ham, S_IRON, [hl(0, -0.56, 0), hl(0, -0.5, 0), hl(0, -0.46, 0)], [(0.04, 0.04), (0.07, 0.07), (0.06, 0.06)], [SB] * 3, hs_mw.to_3x3() @ V(1, 0, 0), sides=8)
HY, HR, HL_ = 1.02, 0.21, 0.36
ax = hs_mw.to_3x3() @ V(0, 1, 0)
loft(ham, S_COPPER, [hl(x, HY, 0) for x in np.linspace(-HL_, HL_, 5)], [(HR * f, HR * f) for f in (0.92, 1.0, 1.04, 1.0, 0.92)], [SB] * 5, ax, sides=12)
for s in (1, -1):
    face = hl(s * HL_, HY, 0)
    loft(ham, S_IRON, [hl(s * (HL_ - 0.02), HY, 0), hl(s * (HL_ + 0.03), HY, 0)], [(HR * 0.98, HR * 0.98), (HR * 0.85, HR * 0.85)], [SB] * 2, ax, sides=12)
    loft(ham, S_IRON, [hl(s * (HL_ + 0.03), HY, 0), hl(s * (HL_ + 0.1), HY, 0), hl(s * (HL_ + 0.22), HY, 0)], [(0.1, 0.1), (0.07, 0.07), (0.0, 0.0)], [SB] * 3, ax, sides=4, cap1=False)
    ball(ham, S_GEM, hl(s * (HL_ + 0.06), HY, 0), 0.06, SB, rings=3, sides=4)
loft(ham, S_IRON, [hl(0, HY + HR - 0.02, 0), hl(0, HY + HR + 0.08, 0), hl(0, HY + HR + 0.2, 0)], [(0.06, 0.06), (0.04, 0.04), (0.0, 0.0)], [SB] * 3,
     hs_mw.to_3x3() @ V(1, 0, 0), sides=6, cap1=False)
ham.build()

# ---- The horse's motion in the two-handed chop: rears as the hammer goes up, both forehooves slam down with it ----
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import centaurkit as K
K.setup(rig)
def chop2(fr, t):
    # (the clip's hammer lands at about 0.48 of it)
    rear = K.sm(t / 0.33) * (1 - K.sm((t - 0.36) / 0.12))
    stomp = math.sin(math.pi * max(0.0, min(1.0, (t - 0.46) / 0.22)))
    Mb = K.barrel_M(V(0, -0.06 * rear + 0.04 * stomp, -0.06 * stomp), pitch=18 * rear - 4 * stomp, pivot=K.PIV_HIND)
    soles, curls = dict(K.SOLE), {}
    for k in ('fl', 'fr'):
        moved = (Mb @ K.REST['barrel'].inverted()) @ K.SOLE[k]
        soles[k] = V(moved.x, moved.y + 0.14 * rear, max(0.0, moved.z - 0.06 * rear))
        curls[k] = math.radians(90) * rear
    K.key_pose(fr, Mb, soles, curls, tail=(0.1 * math.sin(K.TAU * t), 0.4 * rear + 0.2 * stomp))
K.key_clip('2H_Melee_Attack_Chop', chop2)
K.damp_hips('2H_Melee_Attack_Chop', 0.3, 1.0)
K.rest_pose()

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('Centaur', 'Ironhoof')) and not o.hide_render]
print('IRONHOOF triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes))
# (the man's body and head were slimmed and grounded in centaur.blend already; the new parts are fitted to them)
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in meshes: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('IRONHOOF exported', f'{OUT}/{NAME}.glb', os.path.getsize(f'{OUT}/{NAME}.glb'))
