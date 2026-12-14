# Builds the Quillback Tusker (models/quilboar source GLB), the quilboar warrior, in Blender, headless, from KayKit's
# Barbarian: his rig, body, arms and legs, and every one of the Adventurers' animations, kept; his head, bear hat,
# cape, shield, mug and axes set aside. New low-poly parts, weighted to the same bones: a boar's head of its own (a
# long, flat-ended snout, small eyes under a heavy brow, pointed ears out to the sides and two ivory tusks curving up
# from the lower jaw), a great crest of banded quills fanning up and back from the crown and down the back, a massive
# pale hump of shoulders, a brown-furred belly, ochre bracers, three dark claws on each hand, cloven hooves, a rust
# kilt under a rope belt, a rope bandolier, and a knobbly thorn club. Then he's hunched: spine and chest bent forward,
# the head tipped back up so it sits low and forward under the hump, made the rig's rest pose, so every clip plays
# hunched. (Reference brief: mobs/quilboar/reference-brief.md on the models branch.)
#
# The head is a piece of its own (Quilboar_Head), not the shared humanoid head: a beast head, as the kobold's. The body
# is not slimmed (scripts/blender/body.py): a quilboar is a brawny brute, the bulk is the point.
#
# One material: the Barbarian's colour atlas, repainted in the quilboar's palette (pale tan skin, grey-mauve face,
# brown fur, rust kilt, ochre bracers, cream quills banded dark), WoW-style painted shading.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/quilboar.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/quilboar.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/quilboar.blend,
# <out>/quilboar_texture.png and two colour variants' atlases. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Quilboar_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the club is built in its frame)

# ---- Set aside what a quilboar doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', 'Barbarian_Round_Shield', 'Mug', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Quilboar_Body'), ('Barbarian_ArmLeft', 'Quilboar_ArmLeft'), ('Barbarian_ArmRight', 'Quilboar_ArmRight'),
             ('Barbarian_LegLeft', 'Quilboar_LegLeft'), ('Barbarian_LegRight', 'Quilboar_LegRight')]:
    bpy.data.objects[a].name = b

# ---- The texture: the Barbarian's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted ----
src_img = bpy.data.images['barbarian_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
rng = np.random.default_rng(23)
mat = bpy.data.materials['barbarian_texture']; mat.name = 'quilboar'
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

# The palette: pale tan skin on the body (main), a grey-mauve face, brown fur and a rust kilt (supporting), ochre
# bracers, ivory tusks and cream quills banded dark (accent).
SKIN_D, SKIN, SKIN_L = rgb(192, 146, 112), rgb(226, 184, 146), rgb(248, 222, 188)
FACE_D, FACE, FACE_L = rgb(92, 72, 92), rgb(150, 124, 142), rgb(200, 176, 186)
NOSE_D, NOSE = rgb(66, 48, 60), rgb(132, 104, 118)
FUR_D, FUR, FUR_L = rgb(58, 34, 22), rgb(120, 76, 44), rgb(170, 118, 70)
KILT_D, KILT, KILT_L = rgb(120, 40, 16), rgb(206, 96, 34), rgb(240, 160, 70)
OCHRE_D, OCHRE, OCHRE_L = rgb(120, 82, 14), rgb(214, 170, 52), rgb(250, 226, 130)
ROPE_D, ROPE = rgb(118, 92, 46), rgb(226, 196, 120)
IVORY_D, IVORY = rgb(176, 150, 104), rgb(252, 244, 220)
HOOF_D, HOOF = rgb(46, 34, 30), rgb(214, 196, 164)
Q_ROOT, Q_MID, Q_BROWN, Q_BAND, Q_TIP = rgb(70, 44, 30), rgb(228, 200, 150), rgb(170, 112, 62), rgb(84, 56, 40), rgb(252, 244, 222)
WOOD_D, WOOD = rgb(70, 42, 22), rgb(146, 98, 54)
EYE_D, EYE = rgb(70, 8, 6), rgb(220, 70, 30)

# The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
recolour(1, 0, SKIN_D, SKIN, 0.05)                      # tunic -> bare tan skin (chest and belly)
recolour(1, 1, SKIN_D, SKIN, 0.05)                      # sleeves -> skin
recolour(0, 7, SKIN_D, SKIN, 0.05)                      # fur collar -> skin (the neck, under the hump)
recolour(1, 2, FUR * 0.9, FUR_L, 0.08)                  # white fur trims -> light brown fur
recolour(1, 7, FUR_D, FUR, 0.08)                        # trousers -> furry legs
recolour(2, 3, FUR_D * 0.8, FUR_D * 1.6, 0.06)          # boots -> dark fur (under the hooves)
recolour(2, 7, FACE_D, FACE, 0.05)                      # hands -> grey-mauve, as the face
recolour(0, 6, OCHRE_D, OCHRE)                          # leather bands -> ochre bracers
recolour(0, 3, IVORY_D, IVORY)                          # buckles -> bone

S_HEAD, S_NOSE, S_EYE, S_IVORY, S_QUILL, S_EAR = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_FUR, S_KILT, S_ROPE, S_HOOF, S_CLAW, S_WOOD, S_GUM, S_SKIN, S_OCHRE = (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2), (2, 4), (2, 5), (2, 6)
S_QUILL2 = (3, 0)  # (the short back quills: the same bands, shorter)
# The head: u from the back of the skull (0) to the nose (1), v from under the jaw (0) to the crown (1): grey-mauve,
# darker over the crown and brow, paler down the snout, deep wrinkles across the top of the snout.
def head_fn(u, v):
    col = mix(FACE_D, FACE, ss(0.0, 0.45, v)); col = mix(col, FACE_D * 1.1, ss(0.65, 1.0, v) * (1 - ss(0.45, 0.7, u)) * 0.8)
    col = mix(col, FACE_L, ss(0.5, 0.9, u) * 0.55)
    wr = ss(0.55, 0.6, u) * (1 - ss(0.82, 0.86, u)) * ss(0.5, 0.65, v) * ss(0.7, 1.0, np.abs(np.sin(u * 34)))
    col = col * (1 - 0.25 * wr)
    return col * (0.82 + 0.18 * ss(0.0, 0.35, v)) * blotch(SH, SW, amt=0.05)[..., None]
paint(S_HEAD, head_fn)
paint(S_NOSE, lambda u, v: mix(NOSE_D, NOSE, ss(0, 0.7, v)) + 0.1 * (1 - ss(0.05, 0.3, np.hypot(u - 0.4, v - 0.7))))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.25, 0.8, d)); col = mix(col, rgb(10, 4, 4), 1 - ss(0.15, 0.24, d))
    return mix(col, rgb(255, 250, 230), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.6) * 2))
paint(S_EYE, eye_fn)
paint(S_IVORY, lambda u, v: mix(IVORY_D, IVORY, ss(0, 0.6, v)) + 0.08 * (np.abs(u - 0.3) < 0.06))
# A quill, root (v = 0) to point: dark at the root, a long cream shaft, a dark band, a pale point; its edges shaded.
def quill_fn(root, mid, band, tip, banded):
    def f(u, v):
        col = mix(root, mid, ss(0.1, 0.35, v))
        if banded: col = mix(col, band, ss(0.55, 0.6, v) * (1 - ss(0.7, 0.75, v)))
        col = mix(col, tip, ss(0.8, 0.95, v))
        return col * (1 - 0.25 * ss(0.4, 1, np.abs(u - 0.5) * 2))
    return f
paint(S_QUILL, quill_fn(Q_ROOT, Q_MID, Q_BAND, Q_TIP, False)); paint(S_QUILL2, quill_fn(Q_ROOT, Q_BROWN, Q_BAND, Q_TIP, True))
paint(S_EAR, lambda u, v: mix(FACE_D, FACE, ss(0, 0.6, v)) * blotch(SH, SW, amt=0.04)[..., None])
paint(S_FUR, lambda u, v: mix(FUR_D, FUR, ss(0, 0.8, v)) * blotch(SH, SW, amt=0.08)[..., None] + 0.08 * ss(0.85, 1, v))
paint(S_KILT, lambda u, v: mix(KILT_D, KILT, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.07)[..., None]
      + (KILT_L - KILT)[None, None] * ss(0.88, 0.95, v) * 0.7 - 0.12 * ss(0.6, 1, np.abs(u - 0.5) * 2))
paint(S_ROPE, lambda u, v: mix(ROPE_D, ROPE, 0.5 + 0.5 * np.sin((u * 2 + v * 14) * math.pi * 2)))
paint(S_HOOF, lambda u, v: mix(HOOF_D, HOOF, ss(0.05, 0.75, v)) + 0.1 * (np.abs(u - 0.35) < 0.05))
paint(S_CLAW, lambda u, v: mix(rgb(30, 24, 26), rgb(120, 110, 110), ss(0.1, 0.9, v)))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_GUM, lambda u, v: mix(rgb(50, 14, 20), rgb(140, 50, 60), ss(0, 0.9, v)))
paint(S_SKIN, lambda u, v: (mix(SKIN_D, SKIN, ss(0, 0.65, v)) + (SKIN_L - SKIN)[None, None] * ss(0.75, 1, v) * 0.7) * blotch(SH, SW, amt=0.05)[..., None])
paint(S_OCHRE, lambda u, v: mix(OCHRE_D, OCHRE, ss(0, 0.7, v)) + (OCHRE_L - OCHRE)[None, None] * ss(0.82, 0.92, v) * (1 - ss(0.95, 1, v)))

# Colour variants (material only, same mesh and rig): a dusky grey hide with black quills (as the plains' grey
# tribes), and a ruddy hide with rust-red quills; their atlases saved beside the main one.
base_px = px.copy()
VARIANTS = {'variant-a': dict(skin=(rgb(110, 104, 120), rgb(186, 180, 196)), quill=(rgb(30, 26, 30), rgb(70, 64, 72), rgb(230, 226, 220)), kilt=(rgb(20, 30, 70), rgb(60, 84, 150))),
            'variant-b': dict(skin=(rgb(150, 84, 64), rgb(220, 140, 108)), quill=(rgb(80, 20, 14), rgb(196, 80, 40), rgb(250, 200, 150)), kilt=(rgb(60, 70, 20), rgb(140, 150, 60)))}
for vname, P in VARIANTS.items():
    for rc in [(1, 0), (1, 1)]: recolour(*rc, *P['skin'], 0.05)
    paint(S_SKIN, lambda u, v: mix(P['skin'][0], P['skin'][1], ss(0, 0.65, v)))
    qr, qm, qt = P['quill']
    paint(S_QUILL, quill_fn(qr, qm, qr, qt, False)); paint(S_QUILL2, quill_fn(qr, (qm + qr) / 2, qr, qt, True))
    paint(S_KILT, lambda u, v: mix(P['kilt'][0], P['kilt'][1], ss(0, 0.75, v)))
    vi = bpy.data.images.new(f'quilboar_{vname}', W_, H_); vi.pixels[:] = px.ravel()
    vi.filepath_raw = f'{OUT}/quilboar-{vname}_texture.png'; vi.file_format = 'PNG'; vi.save()
    px[:] = base_px
img = bpy.data.images.new('quilboar_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/quilboar_texture.png'; img.file_format = 'PNG'; img.save()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# The arms' sleeves' faces onto the bare skin swatch; the body's leather (belt and strap) onto rope.
for side in ('Left', 'Right'):
    move_faces(bpy.data.objects[f'Quilboar_Arm{side}'], lambda b: S_SKIN if b.startswith('upperarm') else None)

HB = {'head': 1.0}
# ---- The head: a loft of rings along his facing (-Y), from the back of the skull to the snout's flat end ----
H0 = V(0, -0.04, 1.37)
RINGS = [(-0.2, 0.03, 0.08, 0.08), (-0.16, 0.04, 0.17, 0.18), (-0.07, 0.04, 0.21, 0.21), (0.05, 0.01, 0.2, 0.19),
         (0.15, -0.03, 0.16, 0.155), (0.25, -0.07, 0.125, 0.125), (0.35, -0.1, 0.11, 0.11), (0.44, -0.12, 0.105, 0.105),
         (0.49, -0.13, 0.1, 0.1), (0.51, -0.13, 0.09, 0.09)]
TIP = 0.52
head = Part('Quilboar_Head')
NS = 14
hv, hf = [], []
def h_uv(p):
    f = -(p.y - H0.y); return swatch_uv(S_HEAD, min(1, max(0, (f + 0.2) / (TIP + 0.2))), min(1, max(0, (p.z - (H0.z - 0.25)) / 0.5)))
hv.append(H0 + V(0, 0.23, 0.03))
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.85 if math.sin(a) < 0 else 1.0)
        xx = math.cos(a) * rx * (1.12 if math.sin(a) < -0.3 and f > 0.0 else 1.0)  # (fuller jowls under the cheeks)
        hv.append(H0 + V(xx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.13)); tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
for k in range(NS):
    hf.append((0, rid(0, k + 1), rid(0, k)))
    for i in range(len(RINGS) - 1): hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    hf.append((rid(len(RINGS) - 1, k), rid(len(RINGS) - 1, k + 1), tip))
head.add(hv, hf, [[h_uv(hv[x]) for x in f] for f in hf], HB)
head.build(smooth=True)

face = Part('Quilboar_Face')
# The snout's end: a broad flat pink-grey disc, two dark nostrils in it.
disc(face, S_NOSE, H0 + V(0, -TIP - 0.005, -0.13), V(0, -1, 0.1), V(0, 0, 1), 0.11, 0.095, 0.05, HB)
for s in (1, -1): ball(face, S_GUM, tuple(H0 + V(s * 0.04, -TIP - 0.03, -0.14)), (0.026, 0.012, 0.032), HB, rings=3, sides=6)
# Small red eyes set well back on the head, under a heavy brow ridge.
for s in (1, -1):
    ec = H0 + V(s * 0.15, -0.1, 0.07)
    ball(face, S_EYE, tuple(ec), 0.04, HB, rings=5, sides=10, front=(s * 0.6, -1, 0.1))
    tube(face, S_HEAD, [tuple(ec + V(-s * 0.07, -0.04, 0.05)), tuple(ec + V(0, -0.04, 0.065)), tuple(ec + V(s * 0.07, 0.0, 0.05))], [0.035, 0.045, 0.03], HB, sides=6)
# The lower jaw under the snout, a little open: dark gums between.
tube(face, S_HEAD, [tuple(H0 + V(0, 0.0, -0.13)), tuple(H0 + V(0, -0.18, -0.21)), tuple(H0 + V(0, -0.34, -0.25)), tuple(H0 + V(0, -0.42, -0.24))],
     [0.15, 0.13, 0.09, 0.0], HB, sides=10)
ball(face, S_GUM, tuple(H0 + V(0, -0.3, -0.2)), (0.09, 0.12, 0.03), HB, rings=4, sides=10)
# The tusks: thick ivory, up out of the lower jaw's corners, curving out and back, past the snout's top.
for s in (1, -1):
    p = H0 + V(s * 0.1, -0.36, -0.23)
    tube(face, S_IVORY, [tuple(p), tuple(p + V(s * 0.04, -0.03, 0.09)), tuple(p + V(s * 0.1, -0.01, 0.18)), tuple(p + V(s * 0.15, 0.06, 0.24)), tuple(p + V(s * 0.16, 0.12, 0.27))],
         [0.05, 0.044, 0.034, 0.02, 0.0], HB, sides=7)
face.build()

# Ears: pointed, thick, standing out to the sides and up a little, at the back of the head; pink inside.
ears = Part('Quilboar_Ears_L')
EC = H0 + V(0.18, 0.04, 0.14)
blade_geo(ears, S_EAR, tuple(EC), V(1, 0.35, 0.35), V(0, -0.3, 1), 0.26, 0.17, t=0.05, bones=HB, bend=V(0, 0.03, -0.04),
          profile=(0.8, 1.0, 0.85, 0.5, 0.0))
blade_geo(ears, S_NOSE, tuple(EC + V(0.01, -0.03, 0.0)), V(1, 0.35, 0.35), V(0, -0.3, 1), 0.2, 0.1, t=0.03, bones=HB, bend=V(0, 0.0, -0.04),
          profile=(0.8, 1.0, 0.85, 0.5, 0.0))
ears.build(); ears.build(mirror=True)

# ---- The quills: a great crest, fanned up and back from the crown, and a mane of them down the back of the hump ----
quills = Part('Quilboar_Quills')
def quill(sw, root, D, L, r, bones, bend=V(0, 0.0, -0.05)):
    D = V(*D).normalized(); root = V(*root)
    pts = [root + D * (L * t) + bend * (L * t * t) for t in (0, 0.3, 0.6, 0.85, 1.0)]
    tube(quills, sw, [tuple(p) for p in pts], [r, r * 0.85, r * 0.6, r * 0.35, 0.0], bones, sides=4)
qr = np.random.default_rng(5)
for row in range(6):  # the crest: rows from the brow back over the crown, longest in the middle rows, raked back
    f = 0.04 - row * 0.045; n = 8 - abs(row - 2)
    for k in range(n):
        a = (k - (n - 1) / 2) / max(1, (n - 1) / 2) + qr.uniform(-0.08, 0.08)
        x = a * (0.13 + 0.015 * row)
        z = 0.19 - 0.05 * a * a - 0.015 * row
        L = (0.52 + 0.14 * (1 - abs(row - 2.5) / 2.5)) * (1 - 0.3 * abs(a)) + qr.uniform(-0.07, 0.07)
        sw = S_QUILL if qr.random() < 0.6 else S_QUILL2
        quill(sw, (x, H0.y - f, H0.z + z), (a * 0.9, 0.8 + 0.2 * row + qr.uniform(-0.15, 0.15), 1.0), L, 0.03, HB, bend=V(0, 0.08, -0.08))
for i in range(26):  # the mane: down the back of the neck and over the hump, raking back
    a = qr.uniform(-1, 1); t = i / 25
    root = (a * (0.16 + 0.1 * t), 0.08 + 0.12 * t, 1.36 - 0.26 * t)
    quill(S_QUILL if i % 3 else S_QUILL2, root, (a * 0.7, 1.0, 0.85 - 0.5 * t), 0.46 - 0.1 * t + qr.uniform(-0.04, 0.04), 0.032, {'chest': 1.0}, bend=V(0, 0.02, -0.06))
for s in (1, -1):  # a few over each shoulder, out to the sides
    for k in range(3):
        quill(S_QUILL2, (s * (0.26 + 0.05 * k), 0.06, 1.3 - 0.02 * k), (s * 0.9, 0.6, 0.7 - 0.15 * k), 0.3 - 0.04 * k, 0.026, {'chest': 1.0})
quills.build()

# ---- The bulk: a pale hump of shoulders and trapezius behind the head, big arms, a brown-furred belly ----
bulk = Part('Quilboar_Bulk_L')
ball(bulk, S_SKIN, (0.3, 0.02, 1.17), (0.2, 0.21, 0.19), {'chest': 0.5, 'upperarm.l': 0.5}, rings=6, sides=10)
ball(bulk, S_SKIN, (0.4, 0.0, 1.12), (0.12, 0.13, 0.13), {'upperarm.l': 1.0}, rings=5, sides=8)
tube(bulk, S_OCHRE, [(0.5, 0, 1.107), (0.6, 0, 1.107), (0.71, 0, 1.107)], [0.1, 0.11, 0.1], {'lowerarm.l': 1.0}, sides=8)
for dz in (-0.045, 0.0, 0.045):  # three dark claws from the knuckles, curled forward
    p0 = V(0.93, -0.05, 1.107 + dz)
    tube(bulk, S_CLAW, [tuple(p0), tuple(p0 + V(0.05, -0.04, -0.01)), tuple(p0 + V(0.07, -0.1, -0.04))], [0.022, 0.016, 0.0], {'hand.l': 1.0}, sides=5)
ball(bulk, S_FUR, (0.17, -0.01, 0.42), (0.15, 0.16, 0.14), {'upperleg.l': 1.0}, rings=5, sides=8)  # shaggy thighs
tube(bulk, S_FUR, [(0.171, 0.0, 0.3), (0.171, 0.01, 0.2), (0.171, 0.0, 0.12)], [0.1, 0.11, 0.095], {'lowerleg.l': 1.0}, sides=8)
# cloven hooves: two big toes of horn on each foot, pale at the tips
for dx in (-0.055, 0.055):
    ball(bulk, S_HOOF, (0.171 + dx, -0.15, 0.065), (0.07, 0.14, 0.07), {'toes.l': 0.6, 'foot.l': 0.4}, rings=5, sides=8)
    tube(bulk, S_HOOF, [(0.171 + dx, -0.22, 0.05), (0.171 + dx * 1.1, -0.3, 0.025), (0.171 + dx * 1.15, -0.34, 0.0)], [0.055, 0.04, 0.0], {'toes.l': 1.0}, sides=6)
bulk.build(); bulk.build(mirror=True)

torso = Part('Quilboar_Torso')
ball(torso, S_SKIN, (0, 0.12, 1.28), (0.34, 0.24, 0.21), {'chest': 1.0}, rings=6, sides=12)      # the hump
ball(torso, S_SKIN, (0, -0.12, 1.08), (0.3, 0.2, 0.18), {'chest': 1.0}, rings=6, sides=12)      # the chest
ball(torso, S_FUR, (0, -0.16, 0.78), (0.33, 0.22, 0.25), {'spine': 1.0}, rings=6, sides=12)     # the furry belly
# the kilt: rust flaps from the belt, uneven, none over the hips' sides where the legs swing
for i in range(14):
    a = 2 * math.pi * (i + 0.5) / 14; rad = V(math.sin(a), -math.cos(a), 0)
    if abs(math.sin(a)) > 0.88: continue
    L = 0.3 + 0.07 * ((i * 7) % 3) / 2
    blade_geo(torso, S_KILT, tuple(V(0, -0.02, 0.62) + V(rad.x * 0.42, rad.y * 0.38, 0)), rad * 0.25 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.24, t=0.04,
              bones={'hips': 1.0}, bend=rad * 0.06, profile=(0.9, 1.0, 1.0, 0.85, 0.2))
# the rope belt, knotted at the front, its ends hanging
ring = [(math.sin(2 * math.pi * k / 16) * 0.44, -0.02 - math.cos(2 * math.pi * k / 16) * 0.4, 0.64) for k in range(17)]
tube(torso, S_ROPE, ring, [0.04] * 17, {'hips': 1.0}, sides=6)
ball(torso, S_ROPE, (0.08, -0.44, 0.64), 0.06, {'hips': 1.0}, rings=4, sides=7)
for dx, L in ((0.06, 0.26), (0.12, 0.2)):
    tube(torso, S_ROPE, [(dx, -0.45, 0.62), (dx + 0.01, -0.47, 0.62 - L * 0.5), (dx + 0.02, -0.46, 0.62 - L)], [0.032, 0.03, 0.035], {'hips': 1.0}, sides=6)
# the bandolier: a thick rope from the right shoulder, across the chest and belly, round the left hip and back up
band = [(-0.3, -0.02, 1.33), (-0.24, -0.27, 1.2), (-0.08, -0.34, 1.02), (0.1, -0.4, 0.86), (0.28, -0.36, 0.74), (0.4, -0.05, 0.7),
        (0.3, 0.27, 0.8), (0.12, 0.33, 0.98), (-0.08, 0.32, 1.2), (-0.3, 0.12, 1.34), (-0.3, -0.02, 1.33)]
tube(torso, S_ROPE, band, [0.045] * len(band), {'spine': 0.5, 'chest': 0.5}, sides=6)
torso.build(smooth=True)

# ---- The club: a knobbly branch, thickening to a head studded with thorns, bound with rope at the grip ----
club = Part('Quilboar_Club')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
CB = {'hand.r': 1.0}
tube(club, S_WOOD, [hl(0, -0.14, 0), hl(0, 0.15, 0), hl(0.01, 0.4, 0), hl(0, 0.58, 0.01), hl(0, 0.72, 0), hl(0, 0.84, 0)],
     [0.04, 0.042, 0.055, 0.085, 0.095, 0.06], CB, sides=7)
tube(club, S_ROPE, [hl(0, -0.08, 0), hl(0, 0.03, 0), hl(0, 0.13, 0)], [0.05, 0.05, 0.05], CB, sides=7)
M3 = handslot_mw.to_3x3()
for k in range(10):
    a = k * 2.4; t = 0.5 + 0.32 * (k / 9)
    d = M3 @ V(math.cos(a), 0.15, math.sin(a))
    base = V(*hl(0, t, 0)) + d.normalized() * 0.07
    tube(club, S_IVORY, [tuple(base), tuple(base + d.normalized() * 0.06), tuple(base + d.normalized() * 0.11)], [0.025, 0.015, 0.0], CB, sides=5)
club.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 14); bend('chest', 20); bend('head', -40)
bpy.context.view_layer.update()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Quilboar')]
for ob in MESHES:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in MESHES: ob.modifiers.new('Armature', 'ARMATURE').object = rig

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in MESHES)
print('QUILBOAR triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/quilboar.blend')

bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Quilboar'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/quilboar.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('QUILBOAR exported', f'{OUT}/quilboar.glb', os.path.getsize(f'{OUT}/quilboar.glb'))
