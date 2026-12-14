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
for n in ['Knight_Head', 'Knight_LegLeft', 'Knight_LegRight', 'Knight_Cape', 'Knight_Helmet', '1H_Sword', '1H_Sword_Offhand', '2H_Sword',
          'Badge_Shield', 'Rectangle_Shield', 'Round_Shield', 'Spike_Shield', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Knight_Body', 'Naga_Body'), ('Knight_ArmLeft', 'Naga_ArmLeft'), ('Knight_ArmRight', 'Naga_ArmRight')]:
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
JADE_L, JADE, JADE_D, SEA = rgb(120, 210, 196), rgb(36, 138, 140), rgb(14, 70, 86), rgb(10, 36, 56)
BELLY, BELLY_D = rgb(246, 196, 112), rgb(160, 96, 40)
VIOLET_D, VIOLET, VIOLET_L = rgb(110, 40, 14), rgb(236, 150, 34), rgb(255, 226, 120)  # (the fins: gold, burnt orange at the root)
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
S_NHEAD, S_TOOTH, S_GUM, S_EYE, S_WEB = (3, 2), (3, 3), (3, 4), (3, 5), (3, 6)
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

# The head: u back of the skull (0) to the snout's tip (1), v under the jaw (0) to the crown (1). Teal scales, darker
# along the top with a pale throat, scale rows painted across, a dark ridge between the eyes.
def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
def mx(a, b, t):
    a = a[None, None] if np.ndim(a) == 1 else a; b = b[None, None] if np.ndim(b) == 1 else b
    return a * (1 - t) + b * t
def nhead(u, v):
    col = mx(BELLY * 0.9, JADE, ss(0.15, 0.4, v)); col = col * (1 - 0.35 * ss(0.65, 1.0, v))[..., ] + 0 * col
    col = col * (1 - 0.3 * ss(0.65, 1.0, v)) + (JADE_D * 0.3)[None, None] * ss(0.75, 1.0, v)
    rows = ss(0.6, 0.95, (u * 16) % 1) * ss(0.3, 0.5, v)
    col = col * (1 - 0.18 * rows) + 0.06 * ss(0.0, 0.15, (u * 16) % 1) * ss(0.3, 0.5, v)
    return col * blotch(SH, SW, amt=0.05)[..., None]
paint(S_NHEAD, nhead)
paint(S_TOOTH, lambda u, v: mx(rgb(190, 170, 120), rgb(252, 246, 220), ss(0, 0.6, v)))
paint(S_GUM, lambda u, v: mx(rgb(40, 8, 20), rgb(130, 36, 52), ss(0, 0.9, v)))
def eye_fn(u, v):
    col = mx(rgb(255, 250, 150), rgb(220, 120, 10), ss(0.1, 0.9, np.hypot(u - 0.5, v - 0.5) * 2))
    slit = 1 - ss(0.04, 0.08, np.abs(u - 0.5)) * 1.0
    return col * (1 - 0.9 * (slit * (1 - ss(0.3, 0.45, np.abs(v - 0.5))))) 
paint(S_EYE, eye_fn)
# The fins' webbing: gold, burnt orange at the root, crimson at the frilled edge, with darker rays.
paint(S_WEB, lambda u, v: mx(mx(VIOLET_D, VIOLET, ss(0, 0.5, v)), rgb(190, 40, 30), ss(0.7, 0.95, v))
      * (1 - 0.18 * ss(0.6, 1, np.abs(np.sin(u * 18)))) * blotch(SH, SW, amt=0.06)[..., None])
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

def ball(part, sw, c, r, bones, rings=5, sides=8, front=None):
    """A low-poly sphere (r a number or an (x, y, z) triple); with `front`, its UVs laid flat as seen from there."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [c + V(0, 0, r.z)], [], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    def uv(i):
        p = verts[i] - c
        if front is not None:
            f = V(*front).normalized(); a = f.cross(V(0, 0, 1)).normalized(); b = a.cross(f)
            return swatch_uv(sw, 0.5 + 0.5 * p.dot(a) / max(r), 0.5 + 0.5 * p.dot(b) / max(r))
        return swatch_uv(sw, 0.5 + 0.5 * math.atan2(p.y, p.x) / math.pi, 0.5 + 0.5 * p.z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        f = (0, ring(1, k + 1), ring(1, k)); faces.append(f); fuv.append([uv(x) for x in f])
        f = (bot, ring(rings - 1, k), ring(rings - 1, k + 1)); faces.append(f); fuv.append([uv(x) for x in f])
        for i in range(1, rings - 1):
            f = (ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)); faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)

def fin_fan(part, roots, tips, bones, sw_spine=None, sw_web=None, th=0.012, sag=0.25):
    """A webbed fin: a spine from each root to its tip, and a membrane between neighbouring spines, scalloped (its
    edge sagging back towards the roots between the tips), built two-sided with a little thickness."""
    sw_spine = sw_spine or S_FIN; sw_web = sw_web or S_WEB
    for r_, t_ in zip(roots, tips):
        D = V(*t_) - V(*r_)
        side = D.cross(V(0, 0, 1)) if abs(D.normalized().z) < 0.9 else D.cross(V(1, 0, 0))
        blade_geo(part, sw_spine, r_, D, side, D.length * 1.06, 0.06, t=0.04, bones=bones, bend=V(0, 0, 0), profile=(0.8, 0.8, 0.7, 0.5, 0.0))
    for i in range(len(roots) - 1):
        a0, a1, b0, b1 = V(*roots[i]), V(*tips[i]), V(*roots[i + 1]), V(*tips[i + 1])
        mid = (a1 + b1) / 2; root_mid = (a0 + b0) / 2
        edge = mid + (root_mid - mid) * sag
        n = (a1 - a0).cross(b0 - a0)
        n = n.normalized() * th if n.length > 1e-6 else V(0, 0, th)
        for s_ in (1, -1):
            off = n * s_ * 0.5
            vs = [a0 + off, b0 + off, b1 * 0.92 + b0 * 0.08 + off, edge + off, a1 * 0.92 + a0 * 0.08 + off]
            fs = [(0, 1, 2, 3, 4)] if s_ > 0 else [(4, 3, 2, 1, 0)]
            uvs = [[swatch_uv(sw_web, 0.1, 0.0), swatch_uv(sw_web, 0.9, 0.0), swatch_uv(sw_web, 0.9, 0.95), swatch_uv(sw_web, 0.5, 0.8), swatch_uv(sw_web, 0.1, 0.95)]]
            if s_ < 0: uvs = [list(reversed(uvs[0]))]
            part.add(vs, fs, uvs, bones)

HB = {'head': 1.0}
# The head: a reptile's, low and long, the snout flat on top and wide, thrust forward from the neck. A loft of rings
# along his facing (-Y); each (forward f, height above H0 z, half-width, half-height).
H0 = V(0, 0.0, 1.5 + LIFT)
RINGS = [(-0.3, 0.06, 0.06, 0.06), (-0.24, 0.07, 0.17, 0.18), (-0.12, 0.07, 0.23, 0.23), (0.02, 0.05, 0.23, 0.2),
         (0.16, 0.02, 0.19, 0.15), (0.3, -0.01, 0.16, 0.115), (0.44, -0.03, 0.14, 0.095), (0.56, -0.04, 0.125, 0.08),
         (0.65, -0.04, 0.1, 0.065), (0.71, -0.04, 0.06, 0.045)]
TIP = 0.73
head = Part('Naga_Head')
NS = 14
hv, hf = [], []
def h_uv(p):
    f = -(p.y - H0.y); return swatch_uv(S_NHEAD, min(1, max(0, (f + 0.3) / (TIP + 0.3))), min(1, max(0, (p.z - (H0.z - 0.22)) / 0.52)))
hv.append(H0 + V(0, 0.32, 0.06))
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.7 if math.sin(a) < 0 else 1.0)
        # (a flatter top to the snout: the upper half squared off a little)
        if math.sin(a) > 0: zz *= 0.85 + 0.15 * abs(math.cos(a))
        hv.append(H0 + V(math.cos(a) * rx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.04)); tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
for k in range(NS):
    hf.append((0, rid(0, k + 1), rid(0, k)))
    for i in range(len(RINGS) - 1): hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    hf.append((rid(len(RINGS) - 1, k), rid(len(RINGS) - 1, k + 1), tip))
head.add(hv, hf, [[h_uv(hv[x]) for x in f] for f in hf], HB)
head.build(smooth=True)

face = Part('Naga_Face')
# Deep-set eyes under heavy brow ridges, glowing yellow with a slit pupil.
for s in (1, -1):
    ec = H0 + V(s * 0.16, -0.12, 0.1)
    ball(face, S_EYE, tuple(ec), 0.05, HB, rings=5, sides=10, front=(s * 0.6, -1, 0.1))
    tube(face, S_NHEAD, [tuple(ec + V(-s * 0.07, 0.02, 0.05)), tuple(ec + V(0, -0.04, 0.06)), tuple(ec + V(s * 0.06, -0.08, 0.035))], [0.035, 0.045, 0.02], HB, sides=6)
# Nostrils on the snout's tip.
for s in (1, -1): ball(face, S_GUM, tuple(H0 + V(s * 0.05, -TIP + 0.03, 0.0)), (0.025, 0.02, 0.018), HB, rings=3, sides=6)
# The jaw hangs open: a long lower jaw, dark gums, and rows of fangs, the front ones longest.
tube(face, S_NHEAD, [tuple(H0 + V(0, 0.0, -0.1)), tuple(H0 + V(0, -0.24, -0.2)), tuple(H0 + V(0, -0.48, -0.24)), tuple(H0 + V(0, -0.62, -0.23))],
     [0.17, 0.12, 0.085, 0.0], HB, sides=10)
ball(face, S_GUM, tuple(H0 + V(0, -0.36, -0.15)), (0.12, 0.24, 0.05), HB, rings=4, sides=10)
for s in (1, -1):
    for k in range(6):
        f = 0.2 + 0.085 * k; rx = 0.17 - 0.07 * (f - 0.16) / 0.55; L = 0.06 + 0.04 * (k >= 4)
        p = H0 + V(s * rx * 0.85, -f, -0.1 + 0.01 * k)
        tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -L * 0.6)), tuple(p + V(0, -0.005, -L))], [0.02, 0.015, 0.0], HB, sides=5)
    for k in range(5):
        f = 0.22 + 0.08 * k
        p = H0 + V(s * (0.09 - 0.04 * k / 4), -f, -0.2 - 0.008 * k)
        tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, 0.03)), tuple(p + V(0, 0, 0.05))], [0.017, 0.012, 0.0], HB, sides=5)
# Tendrils hanging from the chin and the corners of the jaw, swaying with the head.
for x, f, L in [(0.05, 0.5, 0.42), (-0.05, 0.5, 0.42), (0.14, 0.12, 0.34), (-0.14, 0.12, 0.34)]:
    p = H0 + V(x, -f, -0.22)
    tube(face, S_FIN2, [tuple(p), tuple(p + V(x * 0.3, 0.05, -L * 0.5)), tuple(p + V(x * 0.6, 0.12, -L))], [0.028, 0.02, 0.0], HB, sides=5)
face.build()
# A shorter snout than first built (the references' naga have a fish-dragon's head, not a crocodile's): everything
# forward of the eyes drawn back towards them.
for nm in ('Naga_Head', 'Naga_Face'):
    for v_ in bpy.data.objects[nm].data.vertices:
        f = -(v_.co.y - H0.y)
        if f > 0.08: v_.co.y = H0.y - (0.08 + (f - 0.08) * 0.55)

# The crest: a tall webbed fin from the brow back over the crown and down the nape, and swept fins fanned back from
# the corners of the jaw, gold webbing between dark spines.
crest = Part('Naga_Crest')
roots, tips = [], []
for i in range(7):
    f = i / 6
    y = -0.12 + 0.44 * f
    z = 0.16 + 0.1 * math.sin(math.pi * (0.2 + 0.8 * f)) - 0.12 * f * f
    a = math.radians(40 + 70 * f)                       # leaning back more towards the nape
    L = 0.55 + 0.35 * math.sin(math.pi * (0.1 + 0.8 * f))
    r_ = H0 + V(0, y, z); roots.append(tuple(r_)); tips.append(tuple(r_ + V(0, math.sin(a), math.cos(a)) * L))
fin_fan(crest, roots, tips, HB)
for s in (1, -1):
    roots, tips = [], []
    for k in range(4):
        r_ = H0 + V(s * 0.2, 0.04 + 0.05 * k, 0.02 - 0.07 * k)
        D = V(s * 0.85, 0.9, 0.55 - 0.45 * k).normalized()
        roots.append(tuple(r_)); tips.append(tuple(r_ + D * (0.5 - 0.06 * k)))
    fin_fan(crest, roots, tips, HB)
crest.build()

# Belly plates up the front of his body, from the waist to the chest, as the references' naga have (the tail's belly
# carried on up): banded arcs round the front of the torso, each overlapping the one below.
body = bpy.data.objects['Naga_Body']
bvs = [body.matrix_world @ v_.co for v_ in body.data.vertices]
belly = Part('Naga_Belly')
zb0 = min(v_.z for v_ in bvs) + 0.12; zb1 = max(v_.z for v_ in bvs) - 0.18
NPL = 6
for k in range(NPL):
    z = zb0 + (zb1 - zb0) * k / (NPL - 1)
    band = [v_ for v_ in bvs if abs(v_.z - z) < 0.06]
    front = min(v_.y for v_ in band); half = max(abs(v_.x) for v_ in band if v_.y < front + 0.12)
    rx, ry, h, th = half * 0.8, 0.2, 0.17, 0.035
    cyy = front + ry - 0.015
    AN = 9; vs, fs, uvs = [], [], []
    for j in range(AN):
        a = math.radians(-70 + 140 * j / (AN - 1))
        for lv, (dz, out) in enumerate([(-h / 2, 0.0), (h / 2, th)]):
            r_ = 1 + out / ry
            vs.append(V(math.sin(a) * rx * r_, cyy - math.cos(a) * ry * r_, z + dz - out * 0.6))
    for j in range(AN - 1):
        q = (2 * j, 2 * j + 2, 2 * j + 3, 2 * j + 1)
        fs.append(q); uvs.append([swatch_uv(S_TAIL, 0.02, 0.1), swatch_uv(S_TAIL, 0.02, 0.1), swatch_uv(S_TAIL, 0.02, 0.135), swatch_uv(S_TAIL, 0.02, 0.135)])
    bones_ = {'spine': 1.0} if z < 1.0 + LIFT else {'chest': 1.0}
    belly.add(vs, fs, uvs, bones_)
belly.build(smooth=True)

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
    elif o.type == 'MESH' and o.name.startswith('Naga') and o.name not in ('Naga_Tail', 'Naga_Head'):
        for p in o.data.polygons: p.use_smooth = False

# ---- Hunched: the spine and chest bent forward over the tail, the head tipped back up to look ahead, made the rest ----
from mathutils import Matrix
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig: only the hunch may be applied)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3()
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(deg), 3, 'X') @ M).to_quaternion()
bend('spine', 12); bend('chest', 14); bend('head', -22)
bpy.context.view_layer.update()
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and not o.hide_render]:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and not o.hide_render]:
    ob.modifiers.new('Armature', 'ARMATURE').object = rig

# ---- The tail's sway, keyed into the clips the game plays ----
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
# (No shared head: the naga's is a reptile's, built above, which ground_head would warp.) The shared slim body
# (scripts/blender/body.py), as every humanoid's: the torso and arms (the tail, on its own bones, is left as it is).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body
slim_body(rig, [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and not o.hide_render])

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/naga.blend')

# ---- Export: the rig, his meshes and every clip ----
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Naga') and not o.hide_render: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/naga.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('NAGA exported', f'{OUT}/naga.glb', os.path.getsize(f'{OUT}/naga.glb'))
