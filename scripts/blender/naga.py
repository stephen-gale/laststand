# Builds the Naga (models/naga source GLB) in Blender, headless, from KayKit's Knight: his rig, head, armoured body
# and arms, and every one of the Adventurers' animations, kept; his legs, cape, helmet, shields and swords set aside.
# In place of legs, a serpent's tail: a thick column out of the waist that bends down to the ground and coils back
# round his right side, on a chain of new tail bones (parented to the root, so the tail stays on the ground when the
# hips move), swaying in the clips the game plays (keys added to Idle, 2H_Melee_Idle, Running_A, the stab, Hit_A and
# Death_A). New low-poly parts weighted to the rig: a crest of fin spines over the crown and fanned fins where his
# ears are, fins on the forearms, bronze tassets round the waist hiding the join, a row of spines down the tail and a
# trident in his right hand. One material: the Knight's colour atlas repainted (jade skin, bronze armour, violet
# fins, amber eyes), its unused swatches painted as tail scales, belly plates, fins, bronze and the trident.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/naga.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/naga.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/naga.blend and
# <out>/naga_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head  # the shared head (scripts/blender/head.py)
from mathutils import Vector, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Knight.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Naga_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Raised on his tail: the hips and everything above them (bones and meshes) lifted, so the tail's column shows ----
LIFT = 0.4
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
def lift(b):
    b.head.z += LIFT; b.tail.z += LIFT
    for c in b.children: lift(c)
lift(rig.data.edit_bones['hips'])
bpy.ops.object.mode_set(mode='OBJECT')
for n in ['Knight_Head', 'Knight_Body', 'Knight_ArmLeft', 'Knight_ArmRight']:
    for v in bpy.data.objects[n].data.vertices: v.co.z += LIFT
bpy.context.view_layer.update()

# The sword's place in his hand, in the rest pose (the trident is built along the sword's blade).
sword_mw = bpy.data.objects['2H_Sword'].matrix_world.copy()

# ---- Set aside what a naga doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Knight_LegLeft', 'Knight_LegRight', 'Knight_Cape', 'Knight_Helmet', '1H_Sword', '1H_Sword_Offhand', '2H_Sword',
          'Badge_Shield', 'Rectangle_Shield', 'Round_Shield', 'Spike_Shield', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Knight_Head', 'Naga_Head'), ('Knight_Body', 'Naga_Body'), ('Knight_ArmLeft', 'Naga_ArmLeft'), ('Knight_ArmRight', 'Naga_ArmRight')]:
    bpy.data.objects[a].name = b

# ---- The texture: the Knight's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted ----
src_img = bpy.data.images['knight_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):  # the swatch's slice (row 0 = the top row of swatches)
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
rng = np.random.default_rng(11)
def blotch(h, w, cells=(6, 12), amt=0.06):
    """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance)."""
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

def recolour(r, c, dark, light, mottle=0.0):
    """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
    ys, xs = rect(r, c)
    s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    col = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
    if mottle: col = col * blotch(SH, SW, amt=mottle)[..., None]
    px[ys, xs, :3] = np.clip(col, 0, 1)

# The palette: jade scales (main), deep sea-teal (supporting), violet fins (accent), bronze armour, amber eyes.
JADE_L, JADE, JADE_D, SEA = rgb(140, 214, 150), rgb(52, 156, 118), rgb(20, 88, 78), rgb(12, 44, 58)
BELLY, BELLY_D = rgb(240, 222, 160), rgb(150, 120, 70)
VIOLET_D, VIOLET, VIOLET_L = rgb(54, 22, 92), rgb(132, 58, 168), rgb(236, 150, 226)
BRONZE_D, BRONZE, BRONZE_L, PATINA = rgb(78, 44, 18), rgb(184, 124, 48), rgb(250, 214, 120), rgb(70, 160, 140)
AMBER, AMBER_D = rgb(255, 236, 96), rgb(220, 90, 10)
KELP_D, KELP = rgb(28, 36, 30), rgb(78, 96, 66)

recolour(0, 0, JADE_D, JADE_L, 0.05)                    # skin: jade scales
recolour(0, 1, SEA, rgb(40, 120, 120), 0.08)            # hair: a deep sea-teal cowl of scales
recolour(0, 2, AMBER_D, AMBER)                          # eyes: glowing amber
recolour(0, 3, SEA * 1.3, rgb(84, 176, 140), 0.08)     # armour: his own scaled hide, darker than his face
recolour(0, 4, SEA, rgb(30, 90, 96))                    # joints under the armour
for rc in [(0, 6), (0, 7), (1, 7)]: recolour(*rc, KELP_D, KELP)  # straps and belt: kelp-dark leather
recolour(1, 1, rgb(150, 170, 190), rgb(250, 246, 255))  # white trim: pearl
recolour(1, 2, BRONZE_D, BRONZE)                        # grey details: dark bronze
recolour(1, 0, VIOLET_D, VIOLET)                        # (the badge's red: violet)

def blade(r, c, root, mid, tip, tip_from=0.72, spine=None, rays=0, light_edge=0.22):
    """A fin spine or plate, root at the bottom (v = 0), tip at the top: colour down its length, a tip band, a spine
    down the middle, fine rays slanting out to the tip, darker edges (painted occlusion) with a light rim on one side,
    and its root shadowed where it tucks under the one before."""
    ys, xs = rect(r, c)
    v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
    d = np.abs(u - 0.5) * 2
    k = ss(0, 0.55, v)
    col = root[None, None] * (1 - k[..., None]) + mid[None, None] * k[..., None]
    t = ss(tip_from, tip_from + 0.14, v)[..., None]
    col = col * (1 - t) + tip[None, None] * t
    shade = 1 - 0.38 * ss(0.55, 1, d)
    if rays: shade = shade - 0.12 * (0.5 + 0.5 * np.sin(2 * np.pi * (d * rays - v * 0.8))) * ss(0.1, 0.25, d)
    shade = shade * (0.55 + 0.45 * ss(0, 0.3, v))
    rim = ss(0.62, 0.8, d) * (1 - ss(0.86, 0.98, d)) * (u < 0.5)
    col = col * shade[..., None] * blotch(SH, SW)[..., None] + light_edge * rim[..., None]
    q = (1 - ss(0.04, 0.09, d)) * (1 - ss(0.85, 0.97, v))
    qc = spine if spine is not None else root * 0.6
    col = col * (1 - 0.85 * q[..., None]) + qc[None, None] * 0.85 * q[..., None]
    px[ys, xs, :3] = np.clip(col, 0, 1)

S_FIN, S_FIN2, S_PLATE, S_TAIL, S_GOLD, S_SHAFT, S_CORAL = (2, 3), (2, 4), (2, 5), (2, 6), (2, 7), (3, 0), (3, 1)
blade(*S_FIN, VIOLET_D, VIOLET, VIOLET_L, tip_from=0.66, spine=rgb(40, 14, 60), rays=5)
blade(*S_FIN2, JADE_D, VIOLET, VIOLET_L, tip_from=0.6, spine=SEA, rays=4)
blade(*S_PLATE, BRONZE_D, BRONZE, BRONZE_L, tip_from=0.85, spine=BRONZE_D * 0.8, light_edge=0.3)

# The tail: wrapped round (u: 0 and 1 the belly, 0.5 the spine) and down its length (v: 0 the waist, 1 the tip).
# Jade scales in staggered rows, each shaded darker at its lower edge with a glint at its upper; a band of dark
# diamonds down the spine; pale banded plates along the belly.
ys, xs = rect(*S_TAIL)
v = np.linspace(0, 1, SH)[:, None] * np.ones((1, SW)); u = np.ones((SH, 1)) * np.linspace(0, 1, SW)[None, :]
ROWS, COLS = 26, 9
rv = v * ROWS; row = np.floor(rv); fv = rv - row
cu = u * COLS + 0.5 * (row % 2); fu = cu - np.floor(cu)
scale_d = np.sqrt(((fu - 0.5) * 1.6) ** 2 + (fv * 0.9) ** 2)          # distance from each scale's rounded lower edge
sh = 0.62 + 0.38 * ss(0.15, 0.75, fv) - 0.25 * ss(0.62, 0.8, scale_d)
across = np.abs(u - 0.5) * 2                                          # 0 on the spine, 1 on the belly
col = JADE_D[None, None] * (1 - ss(0.1, 0.8, across))[..., None] + JADE[None, None] * ss(0.1, 0.8, across)[..., None]
col = col * (1 - 0.35 * (1 - ss(0.05, 0.2, across)))[..., None]       # the darker spine
# diamonds along the back
dv = (v * 9) % 1
diamond = (np.abs(dv - 0.5) * 2 * 0.22 + (1 - across) * 0) - (0.22 - across * 1.0)
dm = ss(-0.02, 0.03, -(np.abs(dv - 0.5) * 0.5 + across * 1.4 - 0.32))
col = col * (1 - 0.55 * dm[..., None]) + (VIOLET_D * 0.5)[None, None] * 0.55 * dm[..., None]
col = col * sh[..., None] + 0.1 * ss(0.85, 1, fv)[..., None] * (1 - ss(0.5, 0.7, scale_d))[..., None]
# the belly plates
bel = ss(0.7, 0.78, across)
pv = (v * ROWS * 0.8) % 1
plate = BELLY_D[None, None] * (1 - ss(0.0, 0.5, pv))[..., None] + BELLY[None, None] * ss(0.0, 0.5, pv)[..., None]
plate = plate * (1 - 0.35 * ss(0.85, 1, pv))[..., None]
col = col * (1 - bel[..., None]) + plate * bel[..., None]
col = col * (1 - 0.45 * ss(0.75, 1, v))[..., None] * 0 + col * 0 + col  # (kept bright to the tip)
col = col * blotch(SH, SW, amt=0.05)[..., None]
px[ys, xs, :3] = np.clip(col, 0, 1)

# Gold for the trident's head: a polished gradient with a glint down one side.
ys, xs = rect(*S_GOLD)
v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
k = ss(0, 1, v)[..., None]
col = BRONZE_D[None, None] * (1 - k) + BRONZE_L[None, None] * k
col = col * (0.75 + 0.25 * np.cos((u - 0.3) * np.pi))[..., None] + 0.25 * (np.abs(u - 0.3) < 0.05)[..., None]
px[ys, xs, :3] = np.clip(np.broadcast_to(col, (SH, SW, 3)), 0, 1)
# The shaft: dark sea-wood bound with bronze rings.
ys, xs = rect(*S_SHAFT)
band = (v * 10) % 1
col = SEA[None, None] * 1.4 * (0.8 + 0.2 * np.cos((u - 0.3) * np.pi * 2))[..., None]
ring = (ss(0.0, 0.05, band) * (1 - ss(0.18, 0.24, band)))[..., None]
col = col * (1 - ring) + BRONZE[None, None] * ring
px[ys, xs, :3] = np.clip(np.broadcast_to(col, (SH, SW, 3)), 0, 1)
# Coral pink, for the knots of coral grown on his trident and tassets.
ys, xs = rect(*S_CORAL)
k = ss(0, 1, v)[..., None]
col = rgb(170, 50, 70)[None, None] * (1 - k) + rgb(255, 150, 130)[None, None] * k
px[ys, xs, :3] = np.clip(np.broadcast_to(col * blotch(SH, SW, amt=0.1)[..., None], (SH, SW, 3)), 0, 1)

img = bpy.data.images.new('naga_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/naga_texture.png'; img.file_format = 'PNG'; img.save()
mat = bpy.data.materials['knight_texture']; mat.name = 'naga'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- The tail's bones: a chain from the root, along the part of the tail that lies on the ground ----
def V(*a): return Vector(a)
# The tail's line (Blender Z up, facing -Y; +X is his left): out of the waist, down and back to the ground, then
# coiling round to the right of him and ending by his right foot's place, the tip curled up. Each point: (where, radius).
CTRL = [(V(0, 0.0, 1.06), 0.33), (V(0, -0.04, 0.8), 0.35), (V(0, -0.02, 0.5), 0.31), (V(0, 0.12, 0.26), 0.27),
        (V(0, 0.44, 0.18), 0.23), (V(-0.14, 0.82, 0.16), 0.2), (V(-0.52, 1.02, 0.14), 0.17), (V(-0.9, 0.82, 0.12), 0.14),
        (V(-1.0, 0.4, 0.1), 0.11), (V(-0.86, 0.0, 0.08), 0.08), (V(-0.6, -0.18, 0.06), 0.055), (V(-0.4, -0.22, 0.13), 0.0)]
FIRST = 3  # the tail's bones start at CTRL[3]: tail_0 runs CTRL[3] -> CTRL[4], and so on
NB = len(CTRL) - 1 - FIRST
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
prev = eb['root']
for i in range(NB):
    b = eb.new(f'tail_{i}')
    b.head, b.tail = CTRL[FIRST + i][0], CTRL[FIRST + i + 1][0]
    b.roll = 0
    b.parent = prev; b.use_connect = i > 0
    prev = b
bpy.ops.object.mode_set(mode='OBJECT')

def catmull(pts, n_per):
    """Points along a Catmull-Rom spline through pts, n_per to a span; returns (point, span parameter) pairs."""
    out = []
    P = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        for k in range(n_per if i < len(pts) - 2 else n_per + 1):
            t = k / n_per
            q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t)
            out.append((q, i + t))
    return out

# ---- New parts, in the rig's rest pose ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.08 + 0.84 * u) / 8, (3 - r + 0.04 + 0.92 * v) / 4)

class Part:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs one (u, v) per face corner; w a {bone: weight} for all, or a list, one a vertex."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += w if isinstance(w, list) else [w] * len(verts)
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
        name = self.name[:-2] + '_R' if mirror else self.name
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                b = b.replace('.l', '.r') if mirror else b
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob

def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a fin spine, a plate, a prong): a diamond section at stations down its length,
    narrowing to a point; `bend` (a vector) curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    verts.append(V(*root) + D * L + bend * L); ti = len(verts) - 1
    U = [0, 0.5, 1, 0.5]
    faces, fuv = [], []
    for i in range(len(st) - 1):
        a, b = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a + k, a + k2, b + k2, b + k))
            fuv.append([swatch_uv(sw, U[k], st[i]), swatch_uv(sw, U[k2], st[i]), swatch_uv(sw, U[k2], st[i + 1]), swatch_uv(sw, U[k], st[i + 1])])
    a = (len(st) - 1) * 4
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append((a + k, a + k2, ti)); fuv.append([swatch_uv(sw, U[k], st[-1]), swatch_uv(sw, U[k2], st[-1]), swatch_uv(sw, 0.5, 1)])
    faces.append((0, 3, 2, 1)); fuv.append([swatch_uv(sw, 0, 0), swatch_uv(sw, 0.5, 0), swatch_uv(sw, 1, 0), swatch_uv(sw, 0.5, 0)])
    part.add(verts, faces, fuv, bones)

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0):
    """A tapered tube through `pts` (the last radius may be 0: a point), its UVs wrapped round and down the swatch."""
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0:
        faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    part.add(verts, faces, fuv, bones)

def tail_weights(s):
    """Bone weights at span parameter s along CTRL: the hips down the column, blending onto the tail's chain."""
    if s <= 1: return {'hips': 1.0}
    if s < FIRST: f = (s - 1) / (FIRST - 1); f = f * f * (3 - 2 * f); return {'hips': 1 - f, 'tail_0': f}
    i = min(int(s) - FIRST, NB - 1); f = s - FIRST - i
    w = {f'tail_{i}': 1.0}
    if f < 0.35 and i > 0: x = (0.35 - f) / 0.7; w = {f'tail_{i - 1}': x, f'tail_{i}': 1 - x}
    if f > 0.65 and i < NB - 1: x = (f - 0.65) / 0.7; w = {f'tail_{i}': 1 - x, f'tail_{i + 1}': x}
    return w

# The tail: rings round the line, the belly facing forward on the column and down along the ground.
tail = Part('Naga_Tail')
SIDES, PER = 14, 7
line = catmull([p for p, _ in CTRL], PER)
rad = [CTRL[0][1]]
for q, s in line[1:]:
    i = min(int(s), len(CTRL) - 2); f = s - i
    rad.append(CTRL[i][1] * (1 - f) + CTRL[i + 1][1] * f)
total = sum((line[i + 1][0] - line[i][0]).length for i in range(len(line) - 1)); run = 0
verts, faces, fuv, weights = [], [], [], []
for j, (q, s) in enumerate(line):
    if j: run += (q - line[j - 1][0]).length
    T = (line[min(j + 1, len(line) - 1)][0] - line[max(j - 1, 0)][0]).normalized()
    up = max(0.0, min(1.0, (abs(T.z) - 0.3) / 0.5))   # 1 on the upright column, 0 along the ground
    belly = (V(0, -1, 0) * up + V(0, 0, -1) * (1 - up))
    belly = (belly - T * belly.dot(T)).normalized(); side = T.cross(belly)
    r = rad[j]
    w = tail_weights(s)
    if r == 0:
        verts.append(q); weights.append(w)
    else:
        for k in range(SIDES):
            a = 2 * math.pi * k / SIDES
            # (flattened a little underneath, as a snake's belly is)
            dz = math.cos(a); dz = dz * (0.82 if dz > 0 else 1.0)
            verts.append(q + belly * (r * dz) + side * (r * math.sin(a))); weights.append(w)
    vv = run / total
    line[j] = (q, s, vv, r)
idx = 0; rings = []
for q, s, vv, r in line:
    if r == 0: rings.append([idx] * (SIDES + 1)); idx += 1
    else: rings.append([idx + k for k in range(SIDES)] + [idx]); idx += SIDES
for j in range(len(line) - 1):
    va, vb = line[j][2], line[j + 1][2]
    for k in range(SIDES):
        a, b, c, d = rings[j][k], rings[j][k + 1], rings[j + 1][k + 1], rings[j + 1][k]
        uq = [swatch_uv(S_TAIL, k / SIDES, va), swatch_uv(S_TAIL, (k + 1) / SIDES, va), swatch_uv(S_TAIL, (k + 1) / SIDES, vb), swatch_uv(S_TAIL, k / SIDES, vb)]
        if c == d: faces.append((a, b, c)); fuv.append(uq[:3])
        else: faces.append((a, b, c, d)); fuv.append(uq)
tail.add(verts, faces, fuv, weights)
tail.build(smooth=True)

# Spines down the tail's back, from the small of his back to near the tip, shrinking towards it.
spines = Part('Naga_Spines')
for j in range(3, len(line) - 8, 3):
    q, s, vv, r = line[j]
    T = (line[j + 1][0] - line[j - 1][0]).normalized()
    up = max(0.0, min(1.0, (abs(T.z) - 0.3) / 0.5))
    back = V(0, 1, 0) * up + V(0, 0, 1) * (1 - up); back = (back - T * back.dot(T)).normalized()
    L = 0.12 + 0.34 * r
    blade_geo(spines, S_FIN, tuple(q + back * r * 0.85), back + T * 0.9, T.cross(back), L, 0.22 * L / 0.3 + 0.05, t=0.04, bones=tail_weights(s), bend=T * 0.06)
spines.build()

# Bronze tassets round the waist, over the belt, hanging over where the tail meets the body.
tassets = Part('Naga_Tassets')
UP = V(0, 0, 1)
for row, (z, rr, L, n, off) in enumerate([(0.6 + LIFT, 0.4, 0.3, 11, 0.0)]):
    for i in range(n):
        a = 2 * math.pi * (i + off) / n; radial = V(math.sin(a), -math.cos(a), 0)
        blade_geo(tassets, S_PLATE, tuple(V(0, 0, z) + radial * rr), radial * 0.35 + V(0, 0, -1), radial.cross(UP), L, 0.22, t=0.05,
                  bones={'hips': 1.0}, bend=radial * 0.06, profile=(0.8, 1.0, 1.0, 0.85, 0.0))
tassets.build()

# The crest: a ridge of fin spines from his brow back over the crown and down to the nape, and fanned fins where
# his ears are, three spines each.
head_ob = bpy.data.objects['Naga_Head']
hv = [v.co for v in head_ob.data.vertices]
TOP = max(v.z for v in hv); FRONT = min(v.y for v in hv); BACK = max(v.y for v in hv); HALF = max(v.x for v in hv)
CZ = TOP - 0.55
crest = Part('Naga_Crest')
for i in range(7):
    f = i / 6; th = math.radians(-30 + 140 * f)           # from over the brow, up and over, down the back of the head
    y = -0.38 * math.cos(math.radians(20 + 140 * f)) * 1.0; y = -0.36 + 0.78 * f
    z = CZ + 0.53 * math.sqrt(max(0.0, 1 - ((y - 0.02) / 0.6) ** 2))
    out = V(0, y * 0.9, z - CZ).normalized()
    D = (out + V(0, 0.9, 0)).normalized()
    L = 0.36 + 0.3 * math.sin(math.pi * (0.15 + 0.7 * f))
    blade_geo(crest, S_FIN, (0, y, z - 0.04), D, V(1, 0, 0).cross(D) * -1, L, 0.26, t=0.05, bones={'head': 1.0}, bend=V(0, 0.12, -0.04))
for s in (1, -1):
    for k, (L, up, back) in enumerate([(0.5, 0.75, 0.55), (0.44, 0.25, 0.8), (0.34, -0.2, 0.7)]):
        root = (s * (HALF - 0.06), 0.06, CZ + 0.02 - 0.05 * k)
        D = V(s * 0.9, back, up)
        blade_geo(crest, S_FIN2, root, D, V(0, 0, 1).cross(D) * s, L, 0.22, t=0.04, bones={'head': 1.0}, bend=V(0, 0.1, 0.02))
crest.build()

# Fins down the back of each forearm (built on the left arm, then mirrored).
arm_fin = Part('Naga_ArmFin_L')
ARM_Z = 1.107 + LIFT
for k, (x, L) in enumerate([(0.5, 0.3), (0.6, 0.34), (0.7, 0.26)]):
    blade_geo(arm_fin, S_FIN2, (x, 0.08, ARM_Z + 0.04), V(0.55, 1, 0.25), V(1, 0, 0), L, 0.18, t=0.04,
              bones={'lowerarm.l': 1.0}, bend=V(0, 0, 0.04))
arm_fin.build(); arm_fin.build(mirror=True)

# Bronze shell pauldrons (built on the left shoulder, then mirrored): ribs fanned from a hinge over the shoulder.
paul = Part('Naga_Pauldron_L')
for k in range(7):
    a = math.radians(-66 + 22 * k)
    D = V(1.0, 0.95 * math.sin(a), -0.28 + 0.1 * math.cos(a))
    blade_geo(paul, S_PLATE, (0.3, 0.0, ARM_Z + 0.2), D, V(0, math.cos(a), -0.1 * math.sin(a)), 0.44 - 0.1 * abs(math.sin(a)), 0.2, t=0.06,
              bones={'upperarm.l': 1.0}, bend=V(0, 0, -0.12), profile=(0.5, 0.9, 1.0, 0.95, 0.0))
tube(paul, S_CORAL, [(0.31, 0.0, ARM_Z + 0.2), (0.33, 0.0, ARM_Z + 0.24), (0.35, 0.0, ARM_Z + 0.27)], [0.07, 0.06, 0.0], {'upperarm.l': 1.0}, sides=6)
paul.build(); paul.build(mirror=True)

# The trident, built along the sword's blade (its local Z) and weighted to his right hand.
tri = Part('Naga_Trident')
def tl(*p): return tuple(sword_mw @ V(*p))
HB = {'handslot.r': 1.0}
tube(tri, S_SHAFT, [tl(0, 0, -0.55), tl(0, 0, 0.4), tl(0, 0, 1.35)], [0.045, 0.045, 0.045], HB, sides=6)
tube(tri, S_GOLD, [tl(0, 0, -0.55), tl(0, 0, -0.68), tl(0, 0, -0.78)], [0.055, 0.04, 0.0], HB, sides=6)
tube(tri, S_GOLD, [tl(0, 0, 1.3), tl(0, 0, 1.42), tl(0, 0, 1.5)], [0.06, 0.075, 0.05], HB, sides=6)
tube(tri, S_GOLD, [tl(-0.34, 0, 1.72), tl(-0.27, 0, 1.55), tl(0, 0, 1.49), tl(0.27, 0, 1.55), tl(0.34, 0, 1.72)], [0.045, 0.055, 0.065, 0.055, 0.045], HB, sides=6)
M3 = sword_mw.to_3x3()
for x, h in [(-0.34, 0.5), (0.0, 0.72), (0.34, 0.5)]:
    z0 = 1.7 if x else 1.52
    blade_geo(tri, S_GOLD, tl(x, 0, z0), M3 @ V(x * 0.25, 0, 1), M3 @ V(1, 0, 0), h, 0.15, t=0.06, bones=HB, bend=V(0, 0, 0))
    # a barb on each prong, swept back towards the shaft
    sx = -1 if x > 0 else 1
    tube(tri, S_GOLD, [tl(x + sx * 0.03, 0, z0 + h * 0.42), tl(x + sx * 0.1, 0, z0 + h * 0.3), tl(x + sx * 0.15, 0, z0 + h * 0.16)], [0.035, 0.022, 0.0], HB, sides=4)
# knots of coral grown round the shaft under the head
for z, r in [(1.3, 0.08), (1.16, 0.06)]:
    tube(tri, S_CORAL, [tl(0, 0, z - r), tl(0, 0, z), tl(0, 0, z + r)], [0.05, r, 0.05], HB, sides=6)
tri.build()

for o in bpy.data.objects:
    if o.type == 'MESH' and o.name in ('Naga_Head', 'Naga_Body', 'Naga_ArmLeft', 'Naga_ArmRight'): pass
    elif o.type == 'MESH' and o.name.startswith('Naga') and o.name != 'Naga_Tail':
        for p in o.data.polygons: p.use_smooth = False

# ---- The tail's sway, keyed into the clips the game plays ----
rig.data.pose_position = 'POSE'
rig.animation_data_create()
def bend_axis(i, world_axis):
    """A world axis in tail_i's own frame, for rotating it about that axis (small angles add up down the chain)."""
    return (rig.data.bones[f'tail_{i}'].matrix_local.to_3x3().inverted() @ world_axis).normalized()
Z_AX = V(0, 0, 1)
def key_tail(clip, fn, cycles=1):
    """fn(i, t) -> (side angle, lift angle), t from 0 to 1 over the clip; keys every 2 frames, looping cleanly."""
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(4, int(round((f1 - f0) / 2)))
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n; t = k / n
        for i in range(NB):
            pb = rig.pose.bones[f'tail_{i}']
            side, lift = fn(i, t)
            # lift: about the horizontal axis across the bone (curling the tail up off the ground)
            across = rig.data.bones[f'tail_{i}'].matrix_local.to_3x3().col[0]
            q = Quaternion(bend_axis(i, Z_AX), side) @ Quaternion(bend_axis(i, across.normalized()), lift)
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q
            pb.keyframe_insert('rotation_quaternion', frame=fr)
TAU = 2 * math.pi
idle = lambda i, t: (0.07 * (0.5 + i * 0.12) * math.sin(TAU * t - i * 0.7), 0)
key_tail('Idle', idle); key_tail('2H_Melee_Idle', idle)
key_tail('Running_A', lambda i, t: (0.16 * (0.4 + i * 0.12) * math.sin(TAU * t - i * 0.9), 0))
key_tail('2H_Melee_Attack_Stab', lambda i, t: (0.2 * (0.3 + 0.12 * i) * math.sin(TAU * t - i * 0.6) * math.sin(math.pi * t), 0))
key_tail('Hit_A', lambda i, t: (0.25 * math.sin(math.pi * t) * (0.4 + 0.1 * i) * (1 if i % 2 else -1) * 0.6, 0.05 * math.sin(math.pi * t)))
key_tail('Death_A', lambda i, t: (0.18 * (0.3 + 0.1 * i) * min(1.0, t * 1.6), 0))
# Falling, he comes down off his raised tail: the hips sink by LIFT over the death clip (their local Y is world up).
act = bpy.data.actions['Death_A']
f0, f1 = act.frame_range
for fc in act.layers[0].strips[0].channelbags[0].fcurves:
    if fc.data_path == 'pose.bones["hips"].location' and fc.array_index == 1:
        for kp in fc.keyframe_points:
            t = (kp.co.x - f0) / (f1 - f0); d = LIFT * t * t * (3 - 2 * t)
            kp.co.y -= d; kp.handle_left.y -= d; kp.handle_right.y -= d
        print('NAGA death drop keyed on', len(fc.keyframe_points), 'keys')
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and not o.hide_render)
print('NAGA triangles', tris)
# ---- The shared head: the face every humanoid on the KayKit rig wears (scripts/blender/head.py) ----
ground_head(rig, [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and not o.hide_render])

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/naga.blend')

# ---- Export: the rig, his meshes and every clip ----
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Naga') and not o.hide_render: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/naga.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('NAGA exported', f'{OUT}/naga.glb', os.path.getsize(f'{OUT}/naga.glb'))
