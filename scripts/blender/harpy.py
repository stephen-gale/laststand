# Builds the Harpy (models/harpy source GLB) in Blender, headless, from KayKit's Rogue: her rig, head, body and arms,
# and every one of the Adventurers' animations, kept; her legs, cape and weapons set aside; new low-poly parts added and
# weighted to the same bones: wings of layered feathers along each arm, a crest and swept ear tufts, a tail fan, a
# feathered ruff and thighs, and scaly bird legs with talons. One material: the Rogue's colour atlas, repainted in
# the harpy's palette, its unused swatches painted as feathers, scales and talons (painted shading, WoW-style).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/harpy.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/harpy.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/harpy.blend and
# <out>/harpy_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head  # the shared head (scripts/blender/head.py)
from body import slim_body  # the shared slim body (scripts/blender/body.py)
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Harpy_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Long bird legs: the hips and everything above them raised by LIFT, the legs stretched down to the ground again
# (a longer thigh and a long shin), so she stands tall on her talons as the references do ----
LIFT = 0.5
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
def lift(b):
    b.head.z += LIFT; b.tail.z += LIFT
    for c in b.children: lift(c)
lift(eb['hips'])
for sd in 'lr':
    ul, ll, ft, to = eb[f'upperleg.{sd}'], eb[f'lowerleg.{sd}'], eb[f'foot.{sd}'], eb[f'toes.{sd}']
    for b in (to, ft): b.tail.z -= LIFT; b.head.z -= LIFT
    ll.tail = ft.head.copy()
    ul.tail.z = KNEE = 0.56; ul.tail.y = -0.02; ll.head = ul.tail.copy()
bpy.ops.object.mode_set(mode='OBJECT')
for n in ['Rogue_Head', 'Rogue_Body', 'Rogue_ArmLeft', 'Rogue_ArmRight']:
    for v in bpy.data.objects[n].data.vertices: v.co.z += LIFT
bpy.context.view_layer.update()
print('HARPY legs', [(b.name, tuple(round(x, 2) for x in b.head_local)) for b in rig.data.bones if b.name.split('.')[0] in ('upperleg', 'lowerleg', 'foot', 'toes')])

# ---- Set aside what a harpy doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Rogue_LegLeft', 'Rogue_LegRight', 'Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None  # (the rig's widget, the Icosphere, set aside with the rest)
# A slimmer body (the references' are lithe): the torso narrowed and flattened front to back.
for v in bpy.data.objects['Rogue_Body'].data.vertices: v.co.x *= 0.88; v.co.y *= 0.82
for a, b in [('Rogue_Head', 'Harpy_Head'), ('Rogue_Body', 'Harpy_Body'), ('Rogue_ArmLeft', 'Harpy_ArmLeft'), ('Rogue_ArmRight', 'Harpy_ArmRight')]:
    bpy.data.objects[a].name = b

# ---- The texture: the Rogue's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted ----
src_img = bpy.data.images['rogue_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):  # the swatch's slice (row 0 = the top row of swatches)
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
rng = np.random.default_rng(7)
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

def recolour(r, c, dark, light):
    """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
    ys, xs = rect(r, c)
    s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    px[ys, xs, :3] = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]

# The palette: teal plumage (main), deep indigo (supporting), crimson crest and tips (accent), gold legs, bone talons.
TEAL_L, TEAL, TEAL_D, INDIGO = rgb(110, 214, 212), rgb(36, 150, 168), rgb(22, 84, 116), rgb(30, 32, 86)
CRIMSON, CRIMSON_L, EMBER = rgb(186, 28, 56), rgb(246, 90, 72), rgb(255, 170, 70)
GOLD, GOLD_D, BONE, CLAW = rgb(236, 180, 64), rgb(128, 78, 26), rgb(240, 230, 200), rgb(48, 40, 46)
LEATHER_D, LEATHER = rgb(52, 30, 22), rgb(124, 76, 46)

recolour(0, 1, rgb(18, 20, 58), rgb(70, 66, 150))       # hair: an indigo mane
# Her skin pale and cool, sky-blue (the references' harpies have coloured skin, bare but for jewellery and plumage):
# the tunic and sleeves become bare skin, the straps and belt gold bands, the gloves her dark clawed hands.
SKIN_D, SKIN_L = rgb(96, 116, 178), rgb(200, 220, 246)
recolour(0, 0, SKIN_D, SKIN_L)                           # face and skin
recolour(1, 0, SKIN_D, SKIN_L * 0.97)                    # tunic: her bare body
recolour(1, 1, SKIN_D, SKIN_L)                           # sleeves: bare arms
for rc in [(0, 5), (0, 6), (1, 7)]: recolour(*rc, GOLD_D, GOLD)  # straps, belt and pouch: gold bands and a girdle
recolour(2, 5, rgb(16, 16, 36), rgb(70, 70, 120))        # gloves: her dark clawed hands

def feather(r, c, root, mid, tip, tip_from=0.72, quill=None, barbs=9, light_edge=0.22):
    """A feather, root at the bottom (v = 0), tip at the top: colour down its length, a tip band, a pale quill,
    barbs slanting out towards the tip, its edges darker (painted occlusion) with a light rim on the leading side,
    and its root shadowed where it tucks under the feather before."""
    ys, xs = rect(r, c)
    v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
    d = np.abs(u - 0.5) * 2
    k = ss(0, 0.55, v)
    col = root[None, None] * (1 - k[..., None]) + mid[None, None] * k[..., None]
    t = ss(tip_from, tip_from + 0.12, v)[..., None]
    col = col * (1 - t) + tip[None, None] * t
    shade = 1 - 0.38 * ss(0.55, 1, d)
    shade = shade - 0.09 * (0.5 + 0.5 * np.sin(2 * np.pi * (v * barbs - d * 1.8))) * ss(0.08, 0.2, d)
    shade = shade * (0.55 + 0.45 * ss(0, 0.3, v))
    rim = ss(0.62, 0.8, d) * (1 - ss(0.86, 0.98, d)) * (u < 0.5)
    col = col * shade[..., None] * blotch(SH, SW)[..., None] + light_edge * rim[..., None]
    q = (1 - ss(0.03, 0.07, d)) * (1 - ss(0.8, 0.95, v))
    qc = quill if quill is not None else np.minimum(1, mid * 1.5 + 0.15)
    col = col * (1 - 0.8 * q[..., None]) + qc[None, None] * 0.8 * q[..., None]
    px[ys, xs, :3] = np.clip(col, 0, 1)

S_PRIM, S_SEC, S_COVERT, S_CREST, S_TAIL, S_DOWN, S_SHANK, S_CLAW = (2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 6), (2, 7), (3, 0)
feather(*S_PRIM, INDIGO, TEAL_D, CRIMSON, tip_from=0.7)
feather(*S_SEC, TEAL_D, TEAL, TEAL_L, tip_from=0.8)
feather(*S_COVERT, TEAL, TEAL_L, rgb(200, 246, 236), tip_from=0.78, barbs=6)
feather(*S_CREST, CRIMSON * 0.7, CRIMSON, EMBER, tip_from=0.74, quill=rgb(255, 220, 170))
feather(*S_TAIL, INDIGO, TEAL_D, CRIMSON_L, tip_from=0.66)
feather(*S_DOWN, TEAL_D, TEAL_L, rgb(190, 240, 230), tip_from=0.8, barbs=5, light_edge=0.15)
# Scaly shins: gold, banded in overlapping scutes, darker towards the toes.
ys, xs = rect(*S_SHANK)
v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
band = (v * 7) % 1
SCALE_D, SCALE_L = rgb(20, 24, 52), rgb(70, 84, 140)  # (dark slate scales, as the references' shins)
col = SCALE_D[None, None] * (1 - ss(0.1, 0.9, v)[..., None]) + SCALE_L[None, None] * ss(0.1, 0.9, v)[..., None]
col = col * (0.72 + 0.28 * ss(0, 0.75, band))[..., None] * blotch(SH, SW, amt=0.05)[..., None]
col = col + 0.18 * (ss(0.8, 0.9, band) * (1 - ss(0.9, 1, band)))[..., None]
px[ys, xs, :3] = np.clip(np.broadcast_to(col, (SH, SW, 3)), 0, 1)
# Talons: dark at the root, bone-white tips, a glint down one side.
ys, xs = rect(*S_CLAW)
k = ss(0.15, 0.85, v)[..., None]
col = rgb(60, 64, 90)[None, None] * (1 - k) + rgb(8, 8, 14)[None, None] * k  # (black hooked talons)
col = col * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2))[..., None] + 0.35 * (np.abs(u - 0.3) < 0.06)[..., None]
px[ys, xs, :3] = np.clip(np.broadcast_to(col, (SH, SW, 3)), 0, 1)

img = bpy.data.images.new('harpy_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/harpy_texture.png'; img.file_format = 'PNG'; img.save()
mat = bpy.data.materials['rogue_texture']; mat.name = 'harpy'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y) ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.08 + 0.84 * u) / 8, (3 - r + 0.04 + 0.92 * v) / 4)

class Part:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs is one (u, v) per face corner, swatch-mapped; w a {bone: weight} for all."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += [w] * len(verts)
    def build(self, mirror=False):
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        li = 0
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
        return ob

def V(*a): return Vector(a)
def feather_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A feather blade with thickness: a diamond section (edge, top, edge, bottom) at stations down its length,
    narrowing to a point; `bend` (a vector) curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts, uvs_v = [], []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    tip = V(*root) + D * L + bend * L
    verts.append(tip); ti = len(verts) - 1
    U = [0, 0.5, 1, 0.5]
    faces, fuv = [], []
    for i in range(len(st) - 1):
        a, b = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a + k, a + k2, b + k2, b + k))
            u1, u2 = U[k], U[k2]
            fuv.append([swatch_uv(sw, u1, st[i]), swatch_uv(sw, u2, st[i]), swatch_uv(sw, u2, st[i + 1]), swatch_uv(sw, u1, st[i + 1])])
    a = (len(st) - 1) * 4
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append((a + k, a + k2, ti)); fuv.append([swatch_uv(sw, U[k], st[-1]), swatch_uv(sw, U[k2], st[-1]), swatch_uv(sw, 0.5, 1)])
    faces.append((0, 3, 2, 1)); fuv.append([swatch_uv(sw, 0, 0), swatch_uv(sw, 0.5, 0), swatch_uv(sw, 1, 0), swatch_uv(sw, 0.5, 0)])
    part.add(verts, faces, fuv, bones)

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0):
    """A tapered tube through `pts` (the last radius may be 0: a point), its UVs wrapped round and down the swatch."""
    verts, faces, fuv = [], [], []
    rings = []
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

ARM_Z, UP = 1.107 + LIFT, V(0, 0, 1)

# Wings (built on the left arm, then mirrored): a row of coverts over the arm, secondaries trailing back from it,
# and long primaries fanned from the hand. Arms hanging, they fold into a panel down her side; raised, they spread.
wing = Part('Harpy_Wing_L')
for i in range(8):
    f = i / 7; x = 0.24 + 0.52 * f
    bones = {'upperarm.l': 1.0} if x < 0.42 else {'lowerarm.l': 1.0} if x > 0.5 else {'upperarm.l': 0.5, 'lowerarm.l': 0.5}
    feather_geo(wing, S_SEC, (x, 0.03, ARM_Z - 0.01 - 0.004 * i), V(0.12 + 0.45 * f, 1, -0.22), V(1, 0, 0), (0.75 + 0.3 * f) * 1.15, 0.34, bones=bones, bend=V(0, 0, -0.06))
for i in range(5):
    f = i / 4; a = math.radians(14 + 50 * f)
    feather_geo(wing, S_PRIM, (0.74 + 0.15 * f, 0.02, ARM_Z - 0.03 - 0.004 * i), V(math.sin(a), math.cos(a), -0.2), UP.cross(V(math.sin(a), math.cos(a), 0)) * -1,
                (1.0 + 0.3 * math.sin(math.pi * (0.3 + 0.7 * f))) * 1.1, 0.34, bones={'hand.l': 1.0}, bend=V(0, 0, -0.07))
for i in range(7):
    f = i / 6; x = 0.22 + 0.5 * f
    bones = {'upperarm.l': 1.0} if x < 0.42 else {'lowerarm.l': 1.0} if x > 0.5 else {'upperarm.l': 0.5, 'lowerarm.l': 0.5}
    feather_geo(wing, S_COVERT, (x, -0.04, ARM_Z + 0.06), V(0.25, 1, -0.3), V(1, 0, 0), 0.55, 0.28, t=0.04, bones=bones, bend=V(0, 0, -0.05))
wing.build(); wing.build(mirror=True)

# The crest: a fan of crimson feathers swept back over the crown, and a pair of swept tufts where her ears are.
crest = Part('Harpy_Crest')
for i, (y, th, L) in enumerate([(-0.28, 18, 0.5), (-0.14, 32, 0.68), (0.02, 46, 0.82), (0.17, 60, 0.74), (0.3, 74, 0.58)]):
    z = 1.66 + LIFT + 0.51 * math.sqrt(max(0, 1 - (y / 0.52) ** 2)) - 0.06
    t_ = math.radians(th); D = V(0, math.sin(t_), math.cos(t_))
    feather_geo(crest, S_CREST, (0, y, z), D, V(0, math.cos(t_), -math.sin(t_)), L * 1.1, 0.27, t=0.06, bones={'head': 1.0}, bend=V(0, 0.18, -0.05))
for s in (1, -1):
    for k, (L, up) in enumerate([(0.46, 0.55), (0.36, 0.2)]):
        root = (s * 0.47, 0.06 + 0.05 * k, 1.74 + LIFT - 0.08 * k)
        D = V(s * 0.75, 0.7, up)
        feather_geo(crest, S_CREST, root, D, V(0, 0, 1).cross(D) * s, L * 1.15, 0.22, t=0.05, bones={'head': 1.0}, bend=V(0, 0.08, 0.04))
crest.build()

# The tail: a fan of seven, back and down from the small of her back, the middle ones longest and on top.
tail = Part('Harpy_Tail')
for i in range(7):
    ph = math.radians(-48 + 16 * i); c = abs(i - 3)
    D = V(math.sin(ph) * 0.9, math.cos(ph), -0.45)
    feather_geo(tail, S_TAIL, (0.03 * (i - 3), 0.26, 0.6 + LIFT - 0.012 * c), D, UP.cross(D) * -1, 0.9 - 0.07 * c, 0.26, t=0.05, bones={'hips': 1.0}, bend=V(0, 0, 0.1))
tail.build()

# A short ruff of soft feathers round her neck and shoulders (her body bare below it, as the references').
ruff = Part('Harpy_Ruff')
for i in range(14):
    a = 2 * math.pi * i / 14; rad = V(math.sin(a), -math.cos(a), 0)
    feather_geo(ruff, S_DOWN, tuple(V(0, 0, 1.2 + LIFT) + rad * 0.27), rad * 0.9 + V(0, 0, -0.55), rad.cross(UP), 0.2, 0.2, t=0.05, bones={'chest': 1.0}, bend=rad * 0.05)
ruff.build()

# A short skirt of feathers from the waist, over the belt: short, so her long legs show.
skirt = Part('Harpy_Skirt')
for i in range(13):
    a = 2 * math.pi * i / 13; rad = V(math.sin(a), -math.cos(a), 0)
    feather_geo(skirt, S_SEC, tuple(V(0, 0.0, 0.92 + LIFT) + rad * 0.37), rad * 0.4 + V(0, 0, -1), rad.cross(UP), 0.3, 0.26, t=0.05,
                bones={'spine': 1.0}, bend=rad * 0.08)
skirt.build()

# Legs (built left, mirrored): long feathered thighs, long scaly shins banded in scutes, and big hooked talons, three
# forward and one behind, along the stretched leg bones.
leg = Part('Harpy_Leg_L')
X = 0.171; HIP = 0.519 + LIFT
# the thigh (her skin under it), feathered from the hip right down past the knee in overlapping rings (the
# references' feathered 'trousers'), then the long scaly shin
tube(leg, (0, 0), [(X, 0.0, HIP + 0.04), (X, -0.01, HIP - 0.15), (X, -0.02, KNEE + 0.02)], [0.11, 0.095, 0.075], {'upperleg.l': 1.0}, sides=8)
n_r = 5; rings = []
for k in range(n_r):
    t_ = k / (n_r - 1); z = HIP + 0.02 - (HIP + 0.02 - (KNEE - 0.02)) * t_
    rings.append((z, 0.28 - 0.06 * t_, 0.5 * (k % 2), 0.11 - 0.045 * t_))
for ring, (z, L, off, r) in enumerate(rings):
    for i in range(9):
        a = 2 * math.pi * (i + off) / 9; rad = V(math.sin(a), -math.cos(a), 0)
        feather_geo(leg, S_DOWN, tuple(V(X, -0.02, z) + rad * r), rad * 0.35 + V(0, 0, -1), rad.cross(UP), L, 0.16, t=0.035,
                    bones={'upperleg.l': 1.0} if ring < n_r - 1 else {'lowerleg.l': 1.0}, bend=rad * 0.04)
tube(leg, S_SHANK, [(X, -0.02, KNEE + 0.06), (X, -0.01, KNEE - 0.1), (X, 0.01, 0.32), (X, 0.02, 0.15)], [0.07, 0.06, 0.05, 0.06], {'lowerleg.l': 1.0})
for dx, L in [(-0.1, 0.24), (0.0, 0.3), (0.1, 0.24)]:
    p0 = V(X, 0.0, 0.1); dirn = V(dx * 3.0, -1, -0.25).normalized()
    p1 = p0 + dirn * L
    tube(leg, S_SHANK, [tuple(p0), tuple(p0 + dirn * L * 0.5), tuple(p1)], [0.055, 0.045, 0.038], {'foot.l': 1.0}, sides=6)
    cl = [tuple(p1), tuple(p1 + V(dx * 0.4, -0.08, 0.0)), tuple(p1 + V(dx * 0.7, -0.2, -0.07))]
    tube(leg, S_CLAW, cl, [0.042, 0.03, 0.0], {'foot.l': 1.0}, sides=6)
p0 = V(X, 0.04, 0.1)
tube(leg, S_SHANK, [tuple(p0), tuple(p0 + V(0, 0.12, -0.05))], [0.045, 0.035], {'foot.l': 1.0}, sides=6)
tube(leg, S_CLAW, [tuple(p0 + V(0, 0.12, -0.05)), tuple(p0 + V(0, 0.19, -0.07)), tuple(p0 + V(0, 0.22, -0.11))], [0.034, 0.024, 0.0], {'foot.l': 1.0}, sides=6)
leg.build(); leg.build(mirror=True)

for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Harpy'):
        for p in o.data.polygons: p.use_smooth = o.name in ('Harpy_Head', 'Harpy_Body', 'Harpy_ArmLeft', 'Harpy_ArmRight') and p.use_smooth

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Harpy'))
print('HARPY triangles', tris)
# ---- The shared head: the face every humanoid on the KayKit rig wears (scripts/blender/head.py) ----
harpy_meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Harpy')]
slim_body(rig, harpy_meshes)
ground_head(rig, harpy_meshes)

rig.data.pose_position = 'POSE'  # (the clips export from the posed rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/harpy.blend')

# ---- Export: the rig, her meshes and every clip ----
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Harpy'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/harpy.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('HARPY exported', f'{OUT}/harpy.glb', os.path.getsize(f'{OUT}/harpy.glb'))
