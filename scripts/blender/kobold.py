# Builds the Kobold (models/kobold source GLB) in Blender, headless, from KayKit's Rogue: her rig, body, arms and legs,
# and every one of the Adventurers' animations, kept; her head, cape and weapons set aside. New low-poly parts, weighted
# to the same bones: a bare, wrinkled, pink rat's head with a broad blunt muzzle, a flat nose pad, a snarling open
# mouth full of yellow teeth, long whiskers, small beady eyes and round ears; a straw-coloured beard, mane and collar
# of fur; a dented tin miner's cap with a candle stub stuck on top, its flame glowing; a sack on his back; a long bare
# tail; claws; a ragged kilt; and a pickaxe. Then he's hunched low: spine and chest bent well forward and the head
# tipped back up to look ahead, made the rig's rest pose, so every clip plays hunched. (Reference brief: mobs/kobold/
# reference-brief.md on the models branch.)
#
# The head is a piece of its own (Kobold_Head), not the KayKit head reshaped, so work on the shared humanoid head base
# leaves it alone; and the kobold isn't one of models.ts's CHARACTERS (whose heads the game rescales).
#
# Two materials: the Rogue's colour atlas, repainted in the kobold's palette (its unused swatches painted as fur,
# muzzle, bare skin, teeth, eyes, wax, iron and wood, WoW-style painted shading), and the flame's, glowing.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/kobold.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/kobold.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/kobold.blend and
# <out>/kobold_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Kobold_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the pickaxe is built in its frame)

# ---- Set aside what a kobold doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Rogue_Head', 'Rogue_Cape', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Rogue_Body', 'Kobold_Body'), ('Rogue_ArmLeft', 'Kobold_ArmLeft'), ('Rogue_ArmRight', 'Kobold_ArmRight'),
             ('Rogue_LegLeft', 'Kobold_LegLeft'), ('Rogue_LegRight', 'Kobold_LegRight')]:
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

def paint(sw, fn):
    """Paint a swatch from fn(u, v) -> colour, u across (0..1), v up it (0 at the bottom)."""
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t

# The palette: bare pink skin (main), faded indigo rags and straw fur (supporting), candle wax and flame (accent); pink on
# the ears, nose, paws and tail; amber eyes that catch the light; a pickaxe of dark wood and iron.
FUR_D, FUR, FUR_L, MUZZLE = rgb(62, 42, 32), rgb(132, 94, 64), rgb(184, 142, 96), rgb(222, 194, 152)
PINK_D, PINK, PINK_L = rgb(128, 70, 78), rgb(214, 138, 138), rgb(246, 190, 180)
SKIN_D, SKIN, SKIN_L, SKIN_G = rgb(140, 84, 88), rgb(206, 140, 136), rgb(236, 186, 168), rgb(150, 124, 124)
STRAW_D, STRAW = rgb(120, 90, 46), rgb(226, 196, 128)
RAG_D, RAG, RAG_L = rgb(28, 32, 66), rgb(62, 74, 134), rgb(110, 124, 176)
LEATHER_D, LEATHER = rgb(46, 28, 18), rgb(112, 70, 40)
IRON_D, IRON, IRON_L, RUST = rgb(52, 52, 60), rgb(128, 130, 140), rgb(212, 214, 220), rgb(150, 78, 36)
WOOD_D, WOOD = rgb(64, 38, 20), rgb(140, 92, 50)
WAX_D, WAX, WAX_L = rgb(36, 112, 52), rgb(104, 196, 92), rgb(206, 250, 170)  # green tallow, as the wiki's kobolds
AMBER, AMBER_D, TOOTH = rgb(255, 196, 60), rgb(200, 80, 10), rgb(252, 240, 204)

# The Rogue's own swatches, kept on her body, arms and legs: recoloured.
recolour(1, 0, RAG_D, RAG, 0.07)                        # tunic: a faded indigo rag
recolour(1, 1, RAG_D * 1.2, RAG_L, 0.07)                # collar and cuffs
recolour(2, 3, RAG_D * 0.8, RAG * 0.85, 0.08)           # trousers: darker rags
for rc in [(0, 5), (0, 6), (1, 7)]: recolour(*rc, LEATHER_D, LEATHER)  # straps, belt and pouch
recolour(0, 3, RUST * 0.5, RUST)                        # buckles: rusted
recolour(0, 0, PINK_D, PINK)                            # bare skin

# New swatches for the new parts (and for the arms' and feet's faces, moved onto them).
S_FUR, S_FURD, S_SKIN, S_TAIL, S_TOOTH, S_EYE = (1, 2), (1, 3), (1, 4), (2, 4), (1, 5), (1, 6)
S_WAX, S_IRON, S_WOOD, S_TIN, S_CLAW, S_HEAD, S_LIMB = (2, 0), (2, 1), (2, 2), (2, 6), (2, 7), (0, 1), (0, 2)
S_STRAW, S_GUM, S_NOSE, S_WHISK, S_SACK = (0, 7), (0, 4), (3, 2), (3, 3), (3, 4)
# The head: u runs from the back of the skull (0) to the nose (1), v from under the jaw (0) to the crown (1). Bare
# pink skin, greyer on the crown, paler on the muzzle, with deep wrinkles across the top of the snout.
def head_fn(u, v):
    col = mix(SKIN_D, SKIN, ss(0.0, 0.5, v)); col = mix(col, SKIN_G, ss(0.6, 1.0, v) * (1 - ss(0.4, 0.7, u)) * 0.7)
    col = mix(col, SKIN_L, ss(0.55, 0.85, u) * 0.6)
    wr = ss(0.55, 0.62, u) * (1 - ss(0.84, 0.88, u)) * ss(0.45, 0.6, v) * ss(0.75, 1.0, np.abs(np.sin(u * 30)))
    col = col * (1 - 0.22 * wr)
    col = col * (0.8 + 0.2 * ss(0.0, 0.35, v)) * blotch(SH, SW, amt=0.05)[..., None]
    return col
paint(S_HEAD, head_fn)
paint(S_FUR, lambda u, v: mix(FUR_D, FUR, ss(0, 0.8, v)) * blotch(SH, SW, amt=0.07)[..., None] + 0.08 * ss(0.85, 1, v))
paint(S_LIMB, lambda u, v: mix(FUR_D * 1.2, FUR_L * 0.9, ss(0, 0.9, v)) * blotch(SH, SW, amt=0.07)[..., None])
# Dark fur tufts: a blade root to tip, dark at the root, its edges in shadow, a lighter streak down the middle.
paint(S_FURD, lambda u, v: mix(FUR_D * 0.6, FUR, ss(0.1, 0.9, v)) * (1 - 0.35 * ss(0.5, 1, np.abs(u - 0.5) * 2))
      + 0.1 * (np.abs(u - 0.45) < 0.06))
paint(S_SKIN, lambda u, v: (mix(SKIN_D, SKIN, ss(0, 0.7, v)) + (SKIN_L - SKIN)[None, None] * ss(0.75, 1, v) * 0.6) * blotch(SH, SW, amt=0.05)[..., None])
paint(S_STRAW, lambda u, v: mix(STRAW_D, STRAW, ss(0.05, 0.85, v)) * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2)) + 0.1 * (np.abs(u - 0.45) < 0.05))
paint(S_GUM, lambda u, v: mix(rgb(60, 14, 22), rgb(150, 50, 60), ss(0, 0.9, v)))
paint(S_NOSE, lambda u, v: mix(rgb(120, 50, 60), rgb(196, 110, 118), ss(0, 0.8, v)) + 0.12 * (1 - ss(0.05, 0.25, np.hypot(u - 0.4, v - 0.7))))
paint(S_WHISK, lambda u, v: mix(rgb(120, 104, 90), rgb(240, 230, 212), ss(0, 0.6, v)))
paint(S_SACK, lambda u, v: mix(rgb(86, 66, 40), rgb(176, 148, 96), ss(0, 0.85, v)) * blotch(SH, SW, amt=0.08)[..., None]
      * (0.88 + 0.12 * (np.sin(u * 50) > 0)))
# The tail: bare pink skin in rings, darker towards the root where the fur ends.
paint(S_TAIL, lambda u, v: mix(FUR_D, PINK, ss(0.0, 0.18, v)) * (0.8 + 0.2 * ss(0.15, 0.6, (v * 14) % 1))[..., ]
      * (1 - 0.25 * ss(0.6, 1, np.abs(u - 0.5) * 2)))
paint(S_TOOTH, lambda u, v: mix(rgb(200, 170, 110), TOOTH, ss(0, 0.6, v)) + 0.1 * (np.abs(u - 0.3) < 0.05))
# The eye: amber, a dark rim, a black pupil at the front (u = v = 0.5 is the middle of the front), a white glint.
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(AMBER, AMBER_D, ss(0.3, 0.8, d)); col = mix(col, rgb(10, 6, 4), 1 - ss(0.18, 0.26, d))
    return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.6) * 2))
paint(S_EYE, eye_fn)
paint(S_WAX, lambda u, v: mix(WAX_D, WAX, ss(0, 0.7, v)) + (WAX_L - WAX)[None, None] * ss(0.8, 1, v) * 0.8
      - 0.12 * ss(0.6, 1, np.abs(u - 0.5) * 2))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.05)[..., None]
      + (IRON_L - IRON)[None, None] * (ss(0.82, 0.92, v) * (1 - ss(0.95, 1, v))) + 0.25 * (RUST - IRON)[None, None] * ss(0.6, 1, 1 - v))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_TIN, lambda u, v: mix(IRON_D, rgb(170, 160, 140), ss(0, 0.8, v)) + 0.15 * (np.abs(u - 0.35) < 0.05))
paint(S_CLAW, lambda u, v: mix(rgb(40, 30, 28), rgb(236, 224, 196), ss(0.1, 0.9, v)))

# Colour variants (material only, same mesh and rig): their atlases saved beside the main one, for tribes later.
base_px = px.copy()
for vname, (d, l) in {'variant-a': (rgb(70, 22, 14), rgb(170, 74, 40)), 'variant-b': (rgb(40, 44, 30), rgb(110, 118, 70))}.items():
    recolour(1, 0, d, l, 0.07); recolour(1, 1, d * 1.2, l * 1.2, 0.07); recolour(2, 3, d * 0.8, l * 0.85, 0.08)
    vi = bpy.data.images.new(f'kobold_{vname}', W_, H_); vi.pixels[:] = px.ravel()
    vi.filepath_raw = f'{OUT}/kobold-{vname}_texture.png'; vi.file_format = 'PNG'; vi.save()
    px[:] = base_px
img = bpy.data.images.new('kobold_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/kobold_texture.png'; img.file_format = 'PNG'; img.save()
mat = bpy.data.materials['rogue_texture']; mat.name = 'kobold'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()
# The flame: a material of its own, glowing.
flame_mat = bpy.data.materials.new('kobold_flame_glow'); flame_mat.use_nodes = True
bsdf = flame_mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (1.0, 0.62, 0.16, 1)
bsdf.inputs['Emission Color'].default_value = (1.0, 0.55, 0.12, 1)
bsdf.inputs['Emission Strength'].default_value = 3.0
bsdf.inputs['Roughness'].default_value = 1.0

# ---- The arms and feet: faces moved onto new swatches by the bone they follow (fur arms, bare pink paws and feet) ----
def move_faces(ob, pick):
    """pick(bone) -> swatch or None; each face moves (its UVs shifted whole) onto the swatch for its main bone."""
    me = ob.data; uv = me.uv_layers.active.data
    names = {g.index: g.name for g in ob.vertex_groups}
    for p in me.polygons:
        tot = {}
        for vi in p.vertices:
            for g in me.vertices[vi].groups: tot[names[g.group]] = tot.get(names[g.group], 0) + g.weight
        to = pick(max(tot, key=tot.get)) if tot else None
        if not to: continue
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4
for side in ('Left', 'Right'):
    move_faces(bpy.data.objects[f'Kobold_Arm{side}'], lambda b: S_SKIN if b.startswith(('hand', 'upperarm')) else (0, 5) if b.startswith('lowerarm') else None)
    move_faces(bpy.data.objects[f'Kobold_Leg{side}'], lambda b: S_SKIN if b.startswith(('foot', 'toes')) else None)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material or mat
    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs one (u, v) per face corner; w a {bone: weight} for all."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += [w] * len(verts)
    def build(self, mirror=False, smooth=False):
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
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

def V(*a): return Vector(a)
def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a fur tuft, a rag flap, a claw): a diamond section at stations down its length,
    narrowing to a point; `bend` curves it, growing with the square of the distance along."""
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

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, cap_end=True):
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
    if radii[-1] > 0 and cap_end:
        faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, bones)

def ball(part, sw, c, r, bones, rings=5, sides=8, front=None):
    """A low-poly sphere (scaled by r, a number or an (x, y, z) triple). With `front` (a direction), its UVs are laid
    flat as seen from there (for the eyes); otherwise wrapped round the swatch."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [], [], []
    top = len(verts); verts.append(c + V(0, 0, r.z))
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
        f = (top, ring(1, k + 1), ring(1, k)); faces.append(f); fuv.append([uv(x) for x in f])
        f = (bot, ring(rings - 1, k), ring(rings - 1, k + 1)); faces.append(f); fuv.append([uv(x) for x in f])
        for i in range(1, rings - 1):
            f = (ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)); faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)

HB = {'head': 1.0}
# The head: a loft of rings along his facing (-Y), from the back of the skull to a broad, blunt muzzle ending in a
# flat nose pad. Each ring (forward f, height above H0 z, half-width, half-height). Bare, wrinkled pink skin.
H0 = V(0, 0.02, 1.47)
RINGS = [(-0.3, 0.03, 0.06, 0.06), (-0.25, 0.04, 0.17, 0.17), (-0.13, 0.05, 0.25, 0.24), (0.02, 0.03, 0.26, 0.23),
         (0.14, -0.01, 0.22, 0.19), (0.26, -0.04, 0.19, 0.16), (0.36, -0.05, 0.175, 0.145), (0.43, -0.05, 0.16, 0.13),
         (0.47, -0.05, 0.125, 0.1)]
TIP = 0.49
head = Part('Kobold_Head')
NS = 14
hv, hf = [], []
def h_uv(p):  # the head swatch: u back to nose, v under the jaw to the crown
    f = -(p.y - H0.y); return swatch_uv(S_HEAD, min(1, max(0, (f + 0.3) / (TIP + 0.3))), min(1, max(0, (p.z - (H0.z - 0.28)) / 0.58)))
hv.append(H0 + V(0, 0.33, 0.03))  # the back of the skull, a point
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.8 if math.sin(a) < 0 else 1.0)  # (flattened underneath, so the jaw line reads)
        hv.append(H0 + V(math.cos(a) * rx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.05))
tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
for k in range(NS):
    hf.append((0, rid(0, k + 1), rid(0, k)))
    for i in range(len(RINGS) - 1): hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    hf.append((rid(len(RINGS) - 1, k), rid(len(RINGS) - 1, k + 1), tip))
head.add(hv, hf, [[h_uv(hv[x]) for x in f] for f in hf], HB)
head.build(smooth=True)

face = Part('Kobold_Face')
# The nose: a broad flat pad on the muzzle's blunt end, two dark nostrils in it.
ball(face, S_NOSE, tuple(H0 + V(0, -TIP + 0.01, -0.035)), (0.12, 0.04, 0.085), HB, rings=4, sides=10)
for s in (1, -1): ball(face, S_GUM, tuple(H0 + V(s * 0.045, -TIP - 0.02, -0.04)), (0.025, 0.015, 0.02), HB, rings=3, sides=6)
# Small beady eyes, set to the sides of the head, under heavy pink brows.
for s in (1, -1):
    ec = H0 + V(s * 0.19, -0.13, 0.1)
    ball(face, S_EYE, tuple(ec), 0.05, HB, rings=5, sides=10, front=(s * 0.7, -1, 0.1))
    tube(face, S_SKIN, [tuple(ec + V(-s * 0.06, -0.02, 0.05)), tuple(ec + V(0, -0.04, 0.06)), tuple(ec + V(s * 0.06, 0.0, 0.045))], [0.03, 0.038, 0.025], HB, sides=6)
# The mouth hangs open in a snarl: a lower jaw dropped below the muzzle, dark gums between, and rows of yellow teeth.
tube(face, S_SKIN, [tuple(H0 + V(0, -0.02, -0.15)), tuple(H0 + V(0, -0.2, -0.24)), tuple(H0 + V(0, -0.36, -0.26)), tuple(H0 + V(0, -0.42, -0.25))],
     [0.15, 0.13, 0.1, 0.0], HB, sides=10)
ball(face, S_GUM, tuple(H0 + V(0, -0.3, -0.18)), (0.13, 0.13, 0.05), HB, rings=4, sides=10)
for k in range(7):  # upper teeth: round the front of the muzzle, the middle pair the longest
    a = (k - 3) / 3; x = a * 0.14; f = 0.42 - 0.08 * a * a; L = 0.09 if k in (2, 3, 4) else 0.06
    p = H0 + V(x, -f, -0.14)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, -L * 0.6)), tuple(p + V(0, -0.01, -L))], [0.024 if k in (2, 3, 4) else 0.018, 0.018, 0.0], HB, sides=5)
for k in range(5):  # lower teeth: up from the jaw's rim, two tusks at the corners
    a = (k - 2) / 2; x = a * 0.1; f = 0.36 - 0.06 * a * a; L = 0.09 if k in (0, 4) else 0.05
    p = H0 + V(x, -f, -0.235)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, 0, L * 0.6)), tuple(p + V(0, 0.005, L))], [0.02, 0.015, 0.0], HB, sides=5)
# Long whiskers out from the muzzle's sides, a little thick so they don't shimmer.
for s in (1, -1):
    for k, (dz, up) in enumerate([(0.0, 0.25), (-0.04, 0.0), (-0.08, -0.25)]):
        root = H0 + V(s * 0.13, -0.38, -0.05 + dz)
        blade_geo(face, S_WHISK, tuple(root), V(s * 1, 0.15, up), V(0, 0, 1), 0.42, 0.028, t=0.018, bones=HB, bend=V(0, 0.05, -0.05),
                  profile=(1.0, 0.9, 0.8, 0.6, 0.0))
face.build()

# Ears, round and pink: a thick disc of skin, the inside a deeper pink, set at the back of the head.
ears = Part('Kobold_Ears_L')
def disc(part, sw, c, n, up, rx, ry, th, bones, sides=12):
    n = n.normalized(); a = up.cross(n).normalized(); b = n.cross(a)
    verts, faces, fuv = [], [], []
    for side_ in (1, -1):
        verts.append(c + n * th * side_ * 0.5)
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(c + a * math.cos(ang) * rx + b * (math.sin(ang) * ry) + n * th * side_ * 0.5 * 0.6)
    uvp = lambda k: swatch_uv(sw, 0.5 + 0.5 * math.cos(2 * math.pi * k / sides), 0.5 + 0.5 * math.sin(2 * math.pi * k / sides))
    o = sides + 1
    for k in range(sides):
        k2 = (k + 1) % sides
        faces.append((0, 1 + k, 1 + k2)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(k), uvp(k2)])
        faces.append((o, o + 1 + k2, o + 1 + k)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(k2), uvp(k)])
        faces.append((1 + k, o + 1 + k, o + 1 + k2, 1 + k2)); fuv.append([uvp(k), uvp(k), uvp(k2), uvp(k2)])
    part.add(verts, faces, fuv, bones)
EC = H0 + V(0.26, 0.1, 0.18)
EN = V(0.7, -1, 0.2)
disc(ears, S_SKIN, EC, EN, V(-0.2, 0, 1), 0.17, 0.19, 0.045, HB)
disc(ears, S_GUM, EC + EN.normalized() * 0.026 + V(0, 0, -0.01), EN, V(-0.2, 0, 1), 0.115, 0.135, 0.02, HB)
ears.build(); ears.build(mirror=True)

# Straw-coloured fur: a scraggly beard under the jaw and down the chest, a few wisps on the crown, a mane down the
# back of the neck, and a collar of it over the shoulders.
ruff = Part('Kobold_Ruff')
for row, (dz, n, Lb, sp) in enumerate([(-0.24, 11, 0.46, 0.2), (-0.16, 9, 0.36, 0.24)]):  # the beard: big and shaggy, two layers
    for k in range(n):
        a = (k - (n - 1) / 2) / ((n - 1) / 2); x = a * sp; f = 0.2 - 0.1 * abs(a) - 0.03 * row
        blade_geo(ruff, S_STRAW, tuple(H0 + V(x, -f, dz)), V(x * 1.4, 0.2 + 0.1 * row, -1), V(1, 0, 0), Lb - 0.12 * abs(a) + 0.04 * ((k * 5) % 3 - 1), 0.14, t=0.05,
                  bones=HB, bend=V(0.03 * math.sin(k * 2.3), 0.08, 0.02))
for i, (x, z, y, L) in enumerate([(0.08, 0.24, 0.1, 0.22), (-0.08, 0.24, 0.1, 0.22), (0, 0.14, 0.24, 0.3), (0.14, 0.04, 0.24, 0.26), (-0.14, 0.04, 0.24, 0.26)]):
    blade_geo(ruff, S_STRAW, tuple(H0 + V(x, y, z)), V(x * 1.5, 1, 0.1 - z * 0.5), V(1, 0, 0), L, 0.12, t=0.04, bones=HB, bend=V(0, 0.02, -0.12))
for i in range(16):
    a = 2 * math.pi * i / 16; rad = V(math.sin(a), -math.cos(a), 0)
    blade_geo(ruff, S_STRAW, tuple(V(0, 0.02, 1.2) + rad * 0.21), rad * 0.8 + V(0, 0, -0.6), rad.cross(V(0, 0, 1)), 0.36 + 0.05 * (i % 2), 0.2, t=0.05,
              bones={'chest': 1.0}, bend=rad * 0.04)
ruff.build()

# A sack slung on his back (his digging spoils), tied at the neck.
sack = Part('Kobold_Sack')
ball(sack, S_SACK, (0.04, 0.42, 0.98), (0.26, 0.2, 0.28), {'chest': 1.0}, rings=6, sides=10)
tube(sack, S_SACK, [(0.04, 0.42, 1.24), (0.04, 0.43, 1.3), (0.02, 0.45, 1.38)], [0.08, 0.05, 0.09], {'chest': 1.0}, sides=7)
tube(sack, (0, 5), [(0.04, 0.43, 1.27), (0.04, 0.43, 1.29)], [0.075, 0.075], {'chest': 1.0}, sides=7)
sack.build()

# His miner's cap: a dented tin dome with a brim, strapped under the chin; the candle stub stuck on top in its own wax.
cand = Part('Kobold_Candle')
CAP = H0 + V(0, 0.06, 0.12)
ball(cand, S_TIN, tuple(CAP), (0.25, 0.26, 0.2), HB, rings=6, sides=12)
tube(cand, S_TIN, [tuple(CAP + V(0, 0, -0.01)), tuple(CAP + V(0, 0, 0.0))], [0.3, 0.3], HB, sides=12)
CT = CAP + V(0, -0.02, 0.19)
tube(cand, S_WAX, [tuple(CT + V(0, 0, -0.02)), tuple(CT + V(0, 0, 0.0)), tuple(CT + V(0, 0, 0.02))], [0.12, 0.1, 0.07], HB, sides=10)
tube(cand, S_WAX, [tuple(CT + V(0, 0, 0.0)), tuple(CT + V(0, 0, 0.1)), tuple(CT + V(0, 0, 0.19))], [0.07, 0.068, 0.062], HB, sides=10)
for k, (a, L) in enumerate([(0.3, 0.12), (2.2, 0.08), (4.0, 0.15), (5.3, 0.06)]):
    p = CT + V(math.cos(a) * 0.066, math.sin(a) * 0.066, 0.18)
    tube(cand, S_WAX, [tuple(p), tuple(p + V(0, 0, -L * 0.6)), tuple(p + V(0, 0, -L))], [0.022, 0.02, 0.024], HB, sides=5)
tube(cand, S_CLAW, [tuple(CT + V(0, 0, 0.18)), tuple(CT + V(0, 0, 0.23))], [0.012, 0.01], HB, sides=4)
cand.build()
flame = Part('Kobold_Flame', flame_mat)
tube(flame, S_WAX, [tuple(CT + V(0, 0, 0.21)), tuple(CT + V(0, 0, 0.25)), tuple(CT + V(0, 0, 0.3)), tuple(CT + V(0, 0, 0.36)), tuple(CT + V(0, 0, 0.42))],
     [0.02, 0.05, 0.055, 0.035, 0.0], HB, sides=8)
flame.build(smooth=True)

# The tail: long and bare, out from under the kilt at the small of his back, down to the ground and trailing behind.
tail = Part('Kobold_Tail')
TP = [(0, 0.2, 0.58), (0, 0.4, 0.5), (0.02, 0.62, 0.32), (0.08, 0.84, 0.14), (0.2, 1.04, 0.05), (0.38, 1.18, 0.04), (0.56, 1.24, 0.08), (0.7, 1.22, 0.14)]
tube(tail, S_TAIL, TP, [0.075, 0.066, 0.056, 0.046, 0.036, 0.026, 0.016, 0.0], {'hips': 1.0}, sides=7)
tail.build(smooth=True)

# Claws: three on each hand, curled forward from the knuckles; three on each foot.
claws = Part('Kobold_Claws_L')
for dz in (-0.04, 0.0, 0.04):
    p0 = V(0.92, -0.04, 1.107 + dz)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(0.05, -0.03, -0.01)), tuple(p0 + V(0.08, -0.08, -0.03))], [0.016, 0.012, 0.0], {'hand.l': 1.0}, sides=5)
for dx in (-0.05, 0.0, 0.05):
    p0 = V(0.171 + dx, -0.25, 0.04)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.3, -0.06, -0.005)), tuple(p0 + V(dx * 0.5, -0.11, -0.035))], [0.022, 0.016, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# A ragged kilt of indigo rags from the belt, the flaps uneven, so its hem reads as torn.
kilt = Part('Kobold_Kilt')
for i in range(12):
    a = 2 * math.pi * (i + 0.5) / 12; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.85: continue  # (none over the hips' sides, where the legs swing out)
    L = 0.3 + 0.08 * ((i * 7) % 3) / 2
    blade_geo(kilt, (1, 0), tuple(V(0, 0.0, 0.62) + rad * 0.25), rad * 0.22 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.2, t=0.04,
              bones={'hips': 1.0}, bend=rad * 0.06, profile=(0.9, 1.0, 1.0, 0.85, 0.2))
kilt.build()

# The pickaxe, built in the frame of his right hand's weapon slot (the Rogue's knife points along its +Y, forward in
# the rest pose): a haft of dark wood with a leather grip, an iron head with a long curved spike and a short adze.
pick = Part('Kobold_Pickaxe')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
PB = {'hand.r': 1.0}
tube(pick, S_WOOD, [hl(0, -0.14, 0), hl(0, 0.2, 0), hl(0, 0.55, 0), hl(0, 0.78, 0)], [0.04, 0.038, 0.036, 0.04], PB, sides=6)
tube(pick, (0, 5), [hl(0, -0.08, 0), hl(0, 0.04, 0), hl(0, 0.14, 0)], [0.047, 0.047, 0.047], PB, sides=6)
# the head: a collar round the haft's end, the spike one way (curving back towards the hand), the adze the other
tube(pick, S_IRON, [hl(0, 0.68, 0), hl(0, 0.74, 0), hl(0, 0.82, 0)], [0.06, 0.065, 0.06], PB, sides=6)
tube(pick, S_IRON, [hl(0, 0.75, 0.04), hl(0, 0.75, 0.2), hl(0, 0.7, 0.36), hl(0, 0.6, 0.5)], [0.055, 0.045, 0.03, 0.0], PB, sides=6)
tube(pick, S_IRON, [hl(0, 0.75, -0.04), hl(0, 0.75, -0.16), hl(0, 0.73, -0.24)], [0.055, 0.05, 0.035], PB, sides=6)
blade_geo(pick, S_IRON, hl(0, 0.73, -0.22), handslot_mw.to_3x3() @ V(0, 0, -1), handslot_mw.to_3x3() @ V(1, 0, 0), 0.08, 0.13, t=0.04, bones=PB,
          bend=V(0, 0, 0), profile=(1.0, 1.0, 1.0, 1.0, 0.6))
pick.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig: only the hunch may be applied)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    """Rotate a bone about the world's X axis (positive leans it forward), set in its own frame."""
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 24); bend('chest', 20); bend('head', -36)
bpy.context.view_layer.update()
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Kobold')]:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Kobold')]:
    ob.modifiers.new('Armature', 'ARMATURE').object = rig

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Kobold'))
print('KOBOLD triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/kobold.blend')

# ---- Export: the rig, his meshes and every clip ----
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Kobold'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/kobold.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('KOBOLD exported', f'{OUT}/kobold.glb', os.path.getsize(f'{OUT}/kobold.glb'))
