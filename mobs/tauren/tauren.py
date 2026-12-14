# Builds the Blackmane Hornbreaker (models/tauren source GLB), the hostile tauren warrior (Classic's Grimtotem: black
# fur, white war paint), in Blender, headless, from KayKit's Barbarian: his rig, body, arms and legs, and every one of
# the Adventurers' animations, kept; his head, bear hat, cape, shield, mug and axes set aside. New low-poly parts,
# weighted to the same bones: a bull's head of its own (a broad brow, a short blunt muzzle, a dark nose pad with a brass
# ring through it, bone-white war paint across the brow and down the bridge of the nose with dark streaks from the eyes,
# the muzzle's end left dark, small amber eyes, droopy ears and two great dark horns sweeping out and forward), a mop of
# black hair on the crown falling beside the face, dreadlocks down the back, a beard in two gold-bound braids, a massive hump of shoulders, a red leather pauldron on the left shoulder, red-wrapped bracers, a loincloth
# on a studded belt, shaggy fetlocks over big cloven hooves, a tufted tail, and a huge two-handed totem maul. Then
# he's hunched: spine and chest bent forward, the head tipped back up so it sits low and forward under the hump,
# made the rig's rest pose, so every clip plays hunched. (Reference brief: mobs/tauren/reference-brief.md on the
# models branch.)
#
# The head is a piece of its own (Tauren_Head), not the shared humanoid head: a beast head, as the quilboar's. The
# body is not slimmed (scripts/blender/body.py): a tauren is the biggest of the brutes, the bulk is the point.
#
# One material: the Barbarian's colour atlas, repainted (charcoal fur, bone-white paint, rust-red leather, brass).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/tauren.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/tauren.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/tauren.blend,
# <out>/tauren_texture.png and two colour variants' atlases. scripts/blender/tauren_caster.py builds the caster on it.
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
rig.name = 'Tauren_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the club is built in its frame)

# ---- Set aside what a tauren doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', 'Barbarian_Round_Shield', 'Mug', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Tauren_Body'), ('Barbarian_ArmLeft', 'Tauren_ArmLeft'), ('Barbarian_ArmRight', 'Tauren_ArmRight'),
             ('Barbarian_LegLeft', 'Tauren_LegLeft'), ('Barbarian_LegRight', 'Tauren_LegRight')]:
    bpy.data.objects[a].name = b

# ---- The texture: the Barbarian's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted ----
src_img = bpy.data.images['barbarian_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
rng = np.random.default_rng(23)
mat = bpy.data.materials['barbarian_texture']; mat.name = 'tauren'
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


# ---- The palette (main: charcoal fur; supporting: rust-red leather, black hair; accent: bone-white paint, brass) ----
BASE = dict(
    fur=(rgb(30, 28, 36), rgb(74, 70, 84), rgb(124, 120, 136)),       # charcoal fur, a cold violet cast (the Grimtotem)
    paint=(rgb(176, 166, 148), rgb(236, 228, 208)),                   # bone-white war paint on the face
    hair=(rgb(12, 10, 14), rgb(58, 52, 62)),                          # black dreadlocks
    leather=(rgb(92, 20, 16), rgb(168, 44, 30), rgb(226, 104, 70)),   # rust-red leather
    cloth=(rgb(70, 30, 20), rgb(132, 64, 36)),                        # the loincloth: brown-red hide
)
HORN_D, HORN, HORN_L = rgb(34, 28, 26), rgb(92, 80, 70), rgb(186, 172, 146)   # dark horns, paler at the tips
NOSE_D, NOSE = rgb(34, 30, 36), rgb(96, 86, 96)
HOOF_D, HOOF = rgb(26, 24, 26), rgb(112, 104, 100)
BRASS_D, BRASS, BRASS_L = rgb(110, 70, 20), rgb(206, 156, 60), rgb(255, 228, 140)
WOOD_D, WOOD = rgb(60, 36, 20), rgb(136, 90, 50)
EYE_D, EYE = rgb(120, 60, 6), rgb(255, 196, 60)
TEAL = rgb(40, 150, 150)

S_HEAD, S_NOSE, S_EYE, S_HORN, S_HAIR, S_EAR = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5), (1, 3)
S_FUR, S_KILT, S_LEATH, S_HOOF, S_BRASS, S_WOOD, S_TOTEM, S_SKIN, S_BONE = (1, 4), (1, 5), (1, 6), (2, 0), (2, 1), (2, 2), (2, 4), (2, 5), (2, 6)
S_HAIR2 = (3, 0)

def paint_all(P):
    FUR_D, FUR, FUR_L = P['fur']; PNT_D, PNT = P['paint']; HR_D, HR = P['hair']; LE_D, LE, LE_L = P['leather']; CL_D, CL = P['cloth']
    # The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
    recolour(1, 0, FUR_D, FUR, 0.06)              # tunic -> fur (chest and belly)
    recolour(1, 1, FUR_D, FUR, 0.06)              # sleeves -> fur
    recolour(0, 7, FUR_D, FUR, 0.06)              # fur collar -> fur (the neck, under the hump)
    recolour(1, 2, HR_D, HR, 0.08)                # white fur trims -> black hair
    recolour(1, 7, FUR_D * 0.9, FUR, 0.08)        # trousers -> furry legs
    recolour(2, 3, FUR_D * 0.7, FUR_D * 1.5, 0.06)  # boots -> dark fur (under the hooves)
    recolour(2, 7, FUR_D, FUR * 1.05, 0.05)       # hands -> fur
    recolour(0, 6, LE_D, LE)                      # leather bands -> red leather
    recolour(0, 3, BRASS_D, BRASS)                # buckles -> brass
    # The head, wrapped round its loft: u from the back of the skull (0) to the nose (1), v round it (0 his left side,
    # 0.25 the top, 0.5 his right side, 0.75 under the jaw). As the Classic Grimtotem: charcoal fur, a bone-white mask
    # broad across the brow and down the bridge of the nose, two dark streaks from the eyes down the cheeks, and the
    # muzzle's end, the nose and the mouth left dark.
    def head_fn(u, v):
        top = np.abs(v - 0.25)                                         # (0 on the crown's centre line, 0.25 at the sides)
        col = mix(FUR_D, FUR, 1 - ss(0.1, 0.5, np.abs(v - 0.25) * 2 * (v < 0.6) + (v >= 0.6))) * blotch(SH, SW, amt=0.05)[..., None]
        width = 0.17 * (1 - ss(0.52, 0.8, u)) + 0.1                   # (the mask: broad at the brow, narrowing down the nose)
        mask = ss(0.4, 0.47, u) * (1 - ss(0.95, 0.99, u)) * (1 - ss(width - 0.025, width + 0.01, top))
        streak = ss(0.5, 0.56, u) * (1 - ss(0.8, 0.86, u)) * (1 - ss(0.008, 0.022, np.abs(top - 0.11 - 0.05 * (u - 0.5))))
        mask = mask * (1 - streak)
        col = mix(col, mix(PNT_D, PNT, ss(0.4, 0.6, u)), mask)
        col = mix(col, NOSE_D * 1.3, ss(0.88, 0.96, u) * ss(0.4, 0.55, np.abs(v - 0.25) * 2) * 0.85)   # (the muzzle's end dark below and at the sides)
        return col
    paint(S_HEAD, head_fn)
    paint(S_EAR, lambda u, v: mix(FUR_D, FUR, ss(0, 0.6, v)) * blotch(SH, SW, amt=0.04)[..., None])
    paint(S_FUR, lambda u, v: (mix(FUR_D, FUR, ss(0, 0.8, v)) + (FUR_L - FUR)[None, None] * ss(0.8, 1, v) * 0.6) * blotch(SH, SW, amt=0.08)[..., None])
    paint(S_SKIN, lambda u, v: (mix(FUR_D, FUR, ss(0, 0.65, v)) + (FUR_L - FUR)[None, None] * ss(0.75, 1, v) * 0.6) * blotch(SH, SW, amt=0.06)[..., None])
    paint(S_HAIR, lambda u, v: mix(HR_D, HR, ss(0, 0.9, v)) * (1 - 0.35 * ss(0.3, 1, np.abs(u - 0.5) * 2)) * (0.85 + 0.15 * np.sin(v * 40)))
    paint(S_HAIR2, lambda u, v: mix(HR_D, HR * 1.3, ss(0, 0.9, v)) * (1 - 0.3 * ss(0.3, 1, np.abs(u - 0.5) * 2)))
    paint(S_LEATH, lambda u, v: mix(LE_D, LE, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.07)[..., None] + (LE_L - LE)[None, None] * ss(0.85, 0.95, v) * 0.7)
    paint(S_KILT, lambda u, v: mix(CL_D, CL, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.08)[..., None]
          + (LE_L - CL)[None, None] * (1 - ss(0.06, 0.1, v)) * 0.6 - 0.12 * ss(0.6, 1, np.abs(u - 0.5) * 2))
    # The totem maul's painted drum: red, white and teal bands with a black zigzag, as carved totems.
    def totem_fn(u, v):
        band = np.floor(v * 5).astype(int) % 3
        col = np.where(band == 0, LE[None, None], np.where(band == 1, PNT[None, None], TEAL[None, None]))
        zz = np.abs(((u * 6) % 1) - 0.5) * 2
        col = mix(col, rgb(20, 16, 18), 1 - ss(0.03, 0.05, np.abs((v * 5) % 1 - (0.3 + 0.4 * zz))))
        return col * (0.75 + 0.25 * ss(0, 0.4, (v * 5) % 1)) * blotch(SH, SW, amt=0.06)[..., None]
    paint(S_TOTEM, totem_fn)

paint(S_NOSE, lambda u, v: mix(NOSE_D, NOSE, ss(0, 0.7, v)) + 0.1 * (1 - ss(0.05, 0.3, np.hypot(u - 0.4, v - 0.7))))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.2, 0.55, d)); col = mix(col, rgb(10, 6, 6), ss(0.55, 0.7, d))   # amber, ringed in black paint
    col = mix(col, rgb(10, 4, 4), 1 - ss(0.1, 0.17, d))
    return mix(col, rgb(255, 250, 230), 1 - ss(0.04, 0.08, np.hypot(u - 0.42, v - 0.6) * 2))
paint(S_EYE, eye_fn)
paint(S_HORN, lambda u, v: mix(HORN_D, HORN, ss(0.0, 0.45, v)) + (HORN_L - HORN)[None, None] * ss(0.8, 1, v) * 0.8
      - 0.08 * (np.abs(np.sin(v * 30)) > 0.9))
paint(S_HOOF, lambda u, v: mix(HOOF_D, HOOF, ss(0.05, 0.75, v)) + 0.1 * (np.abs(u - 0.35) < 0.05))
paint(S_BRASS, lambda u, v: mix(BRASS_D, BRASS, ss(0, 0.6, v)) + (BRASS_L - BRASS)[None, None] * ss(0.75, 0.9, v) * (1 - ss(0.92, 1, v)))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_BONE, lambda u, v: mix(HORN_D, HORN_L, ss(0, 0.7, v)))

paint_all(BASE)
# Colour variants (material only, same mesh and rig): a brown-furred tribe with red paint (as Mulgore's own), and an
# ash-grey one with blue paint and blue leather (the Grimtotem's blue-painted mercenaries); atlases saved beside.
base_px = px.copy()
VARIANTS = {
    'variant-a': dict(fur=(rgb(60, 34, 20), rgb(132, 82, 48), rgb(184, 132, 86)), paint=(rgb(150, 30, 24), rgb(206, 60, 40)), hair=(rgb(30, 18, 12), rgb(84, 56, 36)),
                      leather=(rgb(70, 46, 20), rgb(150, 104, 50), rgb(214, 170, 96)), cloth=(rgb(40, 60, 70), rgb(70, 110, 120))),
    'variant-b': dict(fur=(rgb(70, 72, 80), rgb(140, 142, 150), rgb(196, 198, 206)), paint=(rgb(30, 70, 150), rgb(70, 130, 220)), hair=(rgb(20, 20, 24), rgb(70, 70, 80)),
                      leather=(rgb(20, 40, 90), rgb(40, 80, 160), rgb(110, 160, 230)), cloth=(rgb(50, 40, 40), rgb(100, 84, 76))),
}
for vname, P in VARIANTS.items():
    paint_all(P)
    vi = bpy.data.images.new(f'tauren_{vname}', W_, H_); vi.pixels[:] = px.ravel()
    vi.filepath_raw = f'{OUT}/tauren-{vname}_texture.png'; vi.file_format = 'PNG'; vi.save()
    px[:] = base_px
img = bpy.data.images.new('tauren_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/tauren_texture.png'; img.file_format = 'PNG'; img.save()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

HB = {'head': 1.0}
# ---- The head: a loft of rings along his facing (-Y), from the back of the skull to the muzzle's broad end ----
H0 = V(0, -0.15, 1.43)  # (well forward of the hump, so the face stands clear of the shoulders)
RINGS = [(-0.17, 0.04, 0.1, 0.1), (-0.12, 0.05, 0.2, 0.19), (-0.03, 0.06, 0.235, 0.21), (0.05, 0.05, 0.23, 0.2),
         (0.11, 0.0, 0.2, 0.175), (0.17, -0.05, 0.185, 0.155), (0.22, -0.09, 0.18, 0.145), (0.26, -0.115, 0.175, 0.135),
         (0.29, -0.13, 0.165, 0.12), (0.31, -0.135, 0.14, 0.1)]
TIP = 0.32
head = Part('Tauren_Head')
NS = 14
hv, hf = [], []
def hu(f): return min(1, max(0, (f + 0.2) / (TIP + 0.2)))
hv.append(H0 + V(0, 0.22, 0.04))
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.8 if math.sin(a) < 0 else 1.0)
        top = math.sin(a) > 0.5
        xx = math.cos(a) * rx * (0.92 if top and f > 0.1 else 1.0) * (1.08 if math.sin(a) < -0.3 and f > 0.1 else 1.0)
        hv.append(H0 + V(xx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.13)); tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
fu = []
U = lambda i: hu(RINGS[i][0])
for k in range(NS):
    v0, v1 = k / NS, (k + 1) / NS
    hf.append((0, rid(0, k + 1), rid(0, k))); fu.append([swatch_uv(S_HEAD, 0, (v0 + v1) / 2), swatch_uv(S_HEAD, U(0), v1), swatch_uv(S_HEAD, U(0), v0)])
    for i in range(len(RINGS) - 1):
        hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
        fu.append([swatch_uv(S_HEAD, U(i), v0), swatch_uv(S_HEAD, U(i), v1), swatch_uv(S_HEAD, U(i + 1), v1), swatch_uv(S_HEAD, U(i + 1), v0)])
    n = len(RINGS) - 1
    hf.append((rid(n, k), rid(n, k + 1), tip)); fu.append([swatch_uv(S_HEAD, U(n), v0), swatch_uv(S_HEAD, U(n), v1), swatch_uv(S_HEAD, 1, (v0 + v1) / 2)])
head.add(hv, hf, fu, HB)
head.build(smooth=True)

face = Part('Tauren_Face')
# The nose: a broad dark pad across the muzzle's end, two big nostrils, and a heavy brass ring through it.
disc(face, S_NOSE, H0 + V(0, -TIP - 0.005, -0.135), V(0, -1, 0.1), V(0, 0, 1), 0.16, 0.105, 0.05, HB)
for s in (1, -1): ball(face, S_NOSE, tuple(H0 + V(s * 0.07, -TIP - 0.03, -0.14)), (0.03, 0.014, 0.03), HB, rings=3, sides=6)
ring_pts = [tuple(H0 + V(0.075 * math.sin(a), -TIP - 0.05 - 0.02 * math.cos(a), -0.21 + 0.075 * math.cos(a))) for a in np.linspace(0, 2 * math.pi, 13)]
tube(face, S_BRASS, ring_pts, [0.016] * 13, HB, sides=5)
# Small amber eyes ringed in black paint, set well apart under a heavy brow.
for s in (1, -1):
    ec = H0 + V(s * 0.15, -0.115, 0.075)
    ball(face, S_EYE, tuple(ec), 0.042, HB, rings=5, sides=10, front=(s * 0.45, -1, 0.1))
    tube(face, S_EAR, [tuple(ec + V(-s * 0.08, -0.03, 0.06)), tuple(ec + V(0, -0.03, 0.075)), tuple(ec + V(s * 0.08, 0.02, 0.055))], [0.04, 0.05, 0.035], HB, sides=6)
# The lower jaw, a little open under the muzzle.
tube(face, S_EAR, [tuple(H0 + V(0, -0.02, -0.12)), tuple(H0 + V(0, -0.14, -0.2)), tuple(H0 + V(0, -0.23, -0.23)), tuple(H0 + V(0, -0.28, -0.22))],
     [0.15, 0.13, 0.1, 0.0], HB, sides=10)
face.build()

# The horns: thick, pale, out to the sides from the top of the skull, then sweeping forward and up (the tauren's
# signature), a dark base bound with a leather wrap.
horns = Part('Tauren_Horns')
for s in (1, -1):
    p = H0 + V(s * 0.17, 0.0, 0.17)
    pts = [p, p + V(s * 0.12, 0.01, 0.03), p + V(s * 0.25, -0.02, 0.06), p + V(s * 0.35, -0.1, 0.12), p + V(s * 0.38, -0.2, 0.22), p + V(s * 0.36, -0.26, 0.3)]
    tube(horns, S_HORN, [tuple(x) for x in pts], [0.075, 0.068, 0.056, 0.042, 0.024, 0.0], HB, sides=8)
    tube(horns, S_LEATH, [tuple(p + V(s * 0.03, 0, 0.005)), tuple(p + V(s * 0.08, 0.005, 0.02))], [0.085, 0.082], HB, sides=8)
horns.build()

# Ears: broad and droopy, out to the sides under the horns.
ears = Part('Tauren_Ears_L')
EC = H0 + V(0.2, -0.07, 0.0)
blade_geo(ears, S_EAR, tuple(EC), V(1, -0.3, -0.35), V(0, -1, 0.1), 0.28, 0.16, t=0.05, bones=HB, bend=V(0, 0.0, -0.05),
          profile=(0.7, 1.0, 0.9, 0.55, 0.0))
ears.build(); ears.build(mirror=True)

# ---- The hair: a mop of black hair on the crown falling beside the face, dreadlocks down the back of the neck to the
# hump, and a beard in two braids bound in gold ----
hair = Part('Tauren_Hair')
hr = np.random.default_rng(7)
def lock(root, D, L, r, bones, sw=S_HAIR, droop=0.5):
    D = V(*D).normalized(); root = V(*root)
    pts = [root + D * (L * t) + V(0, 0, -droop) * (L * t * t) for t in (0, 0.33, 0.66, 1.0)]
    tube(hair, sw, [tuple(p) for p in pts], [r, r * 0.95, r * 0.8, r * 0.45], bones, sides=5)
for i in range(18):  # down the back of the head and neck, onto the hump
    a = (i % 6 - 2.5) / 2.5 + hr.uniform(-0.1, 0.1); row = i // 6
    root = H0 + V(a * 0.17, 0.1 + 0.07 * row, 0.2 - 0.05 * row)
    lock(tuple(root), (a * 0.5, 0.75, -0.25 - 0.15 * row), 0.42 + hr.uniform(-0.05, 0.06), 0.05, {'head': 0.6, 'chest': 0.4},
         sw=S_HAIR if i % 3 else S_HAIR2, droop=0.6)
# the mop: a thick dome of black hair on the crown, parted down the middle, falling over the brow's sides and down
# beside the face to the jaw (the Classic tauren's big bushy mane)
ball(hair, S_HAIR, tuple(H0 + V(0, 0.08, 0.2)), (0.22, 0.17, 0.1), HB, rings=5, sides=12)
for s_ in (1, -1):
    for k in range(5):
        x = 0.05 + 0.045 * k
        root = H0 + V(s_ * x, -0.07 + 0.03 * k, 0.22 - 0.012 * k)
        lock(tuple(root), (s_ * (0.55 + 0.1 * k), -0.25, -1.0), 0.2 + 0.06 * k + hr.uniform(-0.02, 0.03), 0.048, HB, sw=S_HAIR if k % 2 else S_HAIR2, droop=0.15)
# the mane carried on as a mantle of black hair lying over the hump, locks hanging from its back edge (lying flat, so
# from the game's high camera it reads as hair, not a crest of spines)
ball(hair, S_HAIR, (0, 0.32, 1.4), (0.36, 0.22, 0.13), {'chest': 1.0}, rings=5, sides=12)
for i in range(9):
    a = (i - 4) / 4 + hr.uniform(-0.05, 0.05)
    root = V(a * 0.3, 0.46 - 0.1 * abs(a), 1.36)
    lock(tuple(root), (a * 0.2, -0.15, -1.0), 0.36 + hr.uniform(-0.04, 0.05), 0.05, {'chest': 1.0}, sw=S_HAIR if i % 2 else S_HAIR2, droop=0.0)
# the beard: a dark mass under the chin and two thick braids hanging from it, bound with gold rings
ball(hair, S_HAIR, tuple(H0 + V(0, -0.17, -0.26)), (0.14, 0.1, 0.1), HB, rings=4, sides=10)
for s_ in (1, -1):
    bp = [H0 + V(s_ * 0.08, -0.17, -0.28), H0 + V(s_ * 0.09, -0.17, -0.42), H0 + V(s_ * 0.085, -0.14, -0.55), H0 + V(s_ * 0.08, -0.11, -0.66)]
    tube(hair, S_HAIR, [tuple(p) for p in bp], [0.055, 0.05, 0.042, 0.0], HB, sides=6)
    for t in (0.3, 0.7):
        c = bp[1].lerp(bp[2], t)
        tube(hair, S_BRASS, [tuple(c + V(0, 0, 0.025)), tuple(c - V(0, 0, 0.025))], [0.055, 0.055], HB, sides=6)
hair.build()

# ---- The bulk: a massive hump of shoulders behind the head, big arms, a deep chest ----
bulk = Part('Tauren_Bulk_L')
ball(bulk, S_SKIN, (0.31, 0.03, 1.19), (0.22, 0.23, 0.21), {'chest': 0.5, 'upperarm.l': 0.5}, rings=6, sides=10)
ball(bulk, S_SKIN, (0.42, 0.0, 1.12), (0.14, 0.15, 0.15), {'upperarm.l': 1.0}, rings=5, sides=8)
ball(bulk, S_SKIN, (0.62, 0.0, 1.11), (0.11, 0.12, 0.12), {'lowerarm.l': 1.0}, rings=5, sides=8)   # (a big forearm)
tube(bulk, S_LEATH, [(0.6, 0, 1.107), (0.68, 0, 1.107), (0.76, 0, 1.107)], [0.115, 0.125, 0.11], {'lowerarm.l': 1.0}, sides=8)  # bracer
tube(bulk, S_BRASS, [(0.665, 0, 1.107), (0.685, 0, 1.107)], [0.13, 0.13], {'lowerarm.l': 1.0}, sides=8)
ball(bulk, S_FUR, (0.17, -0.01, 0.44), (0.16, 0.17, 0.16), {'upperleg.l': 1.0}, rings=5, sides=8)  # thick thighs
tube(bulk, S_FUR, [(0.171, 0.0, 0.32), (0.171, 0.01, 0.22), (0.171, 0.0, 0.14)], [0.1, 0.11, 0.1], {'lowerleg.l': 1.0}, sides=8)
# shaggy fetlocks: a ring of black hair tufts falling over the hooves
for k in range(8):
    a = 2 * math.pi * k / 8; rad = V(math.sin(a), -math.cos(a), 0)
    blade_geo(bulk, S_HAIR2, tuple(V(0.171, -0.02, 0.2) + rad * 0.09), rad * 0.45 + V(0, 0, -1), rad.cross(V(0, 0, 1)), 0.15, 0.09, t=0.035,
              bones={'lowerleg.l': 1.0}, bend=rad * 0.04, profile=(0.9, 1.0, 0.9, 0.5, 0.0))
# big cloven hooves: two broad toes of dark horn on each foot
for dx in (-0.06, 0.06):
    ball(bulk, S_HOOF, (0.171 + dx, -0.12, 0.07), (0.08, 0.15, 0.075), {'toes.l': 0.5, 'foot.l': 0.5}, rings=5, sides=8)
    tube(bulk, S_HOOF, [(0.171 + dx, -0.2, 0.06), (0.171 + dx * 1.1, -0.28, 0.03), (0.171 + dx * 1.15, -0.32, 0.0)], [0.065, 0.05, 0.0], {'toes.l': 1.0}, sides=6)
bulk.build(); bulk.build(mirror=True)

# The left shoulder's pauldron: a dome of red leather, brass-rimmed, two bone spikes up out of it.
pad = Part('Tauren_Pauldron')
PB = {'upperarm.l': 1.0}
ball(pad, S_LEATH, (0.4, 0.02, 1.25), (0.2, 0.22, 0.12), PB, rings=5, sides=10)
tube(pad, S_BRASS, [(0.4 + 0.2 * math.cos(a), 0.02 + 0.22 * math.sin(a), 1.215) for a in np.linspace(0, 2 * math.pi, 13)], [0.022] * 13, PB, sides=5)
for dy in (-0.07, 0.08):
    tube(pad, S_BONE, [(0.42, dy, 1.33), (0.47, dy, 1.42), (0.5, dy * 1.1, 1.5)], [0.04, 0.025, 0.0], PB, sides=6)
pad.build()

torso = Part('Tauren_Torso')
ball(torso, S_SKIN, (0, 0.14, 1.35), (0.44, 0.3, 0.27), {'chest': 1.0}, rings=6, sides=12)      # the hump
ball(torso, S_SKIN, (0, -0.12, 1.1), (0.33, 0.21, 0.2), {'chest': 1.0}, rings=6, sides=12)      # the chest
ball(torso, S_FUR, (0, -0.14, 0.82), (0.32, 0.22, 0.24), {'spine': 1.0}, rings=6, sides=12)     # the belly
# the loincloth: broad flaps of hide hanging front and back from the belt, ragged ends
for ang, w, L in ((0, 0.3, 0.42), (math.pi, 0.34, 0.38), (0.5, 0.16, 0.3), (-0.5, 0.16, 0.3), (math.pi - 0.55, 0.16, 0.3), (math.pi + 0.55, 0.16, 0.3)):
    rad = V(math.sin(ang), -math.cos(ang), 0)
    blade_geo(torso, S_KILT, tuple(V(0, -0.02, 0.63) + V(rad.x * 0.4, rad.y * 0.36, 0)), rad * 0.18 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, w, t=0.04,
              bones={'hips': 1.0}, bend=rad * 0.05, profile=(1.0, 1.0, 0.95, 0.8, 0.3))
# the belt: thick leather, brass studs round it and a big brass buckle at the front
ring = [(math.sin(2 * math.pi * k / 16) * 0.42, -0.02 - math.cos(2 * math.pi * k / 16) * 0.38, 0.65) for k in range(17)]
tube(torso, S_LEATH, ring, [0.055] * 17, {'hips': 1.0}, sides=6)
for k in range(0, 16, 2):
    a = 2 * math.pi * k / 16
    ball(torso, S_BRASS, (math.sin(a) * 0.47, -0.02 - math.cos(a) * 0.43, 0.65), 0.03, {'hips': 1.0}, rings=3, sides=6)
disc(torso, S_BRASS, V(0, -0.44, 0.65), V(0, -1, 0), V(0, 0, 1), 0.09, 0.075, 0.04, {'hips': 1.0})
# a leather strap from the right shoulder across the chest to the left hip, a bone fetish on it
band = [(-0.32, -0.02, 1.36), (-0.25, -0.28, 1.22), (-0.06, -0.35, 1.03), (0.14, -0.38, 0.86), (0.33, -0.3, 0.72), (0.42, -0.02, 0.68),
        (0.32, 0.3, 0.8), (0.12, 0.38, 1.0), (-0.1, 0.38, 1.24), (-0.32, 0.14, 1.36), (-0.32, -0.02, 1.36)]
tube(torso, S_LEATH, band, [0.045] * len(band), {'spine': 0.5, 'chest': 0.5}, sides=6)
ball(torso, S_BONE, (-0.06, -0.37, 1.04), (0.06, 0.035, 0.07), {'chest': 1.0}, rings=4, sides=7)
# the tail: from the small of the back, hanging down behind, with a black tuft
tube(torso, S_FUR, [(0, 0.3, 0.72), (0, 0.42, 0.6), (0, 0.45, 0.42), (0, 0.44, 0.3)], [0.05, 0.04, 0.034, 0.03], {'hips': 1.0}, sides=6)
for k in range(5):
    a = 2 * math.pi * k / 5; o = V(math.cos(a) * 0.3, math.sin(a) * 0.3, -1)
    blade_geo(torso, S_HAIR2, (0, 0.44, 0.33), o, V(math.cos(a + 1.5), math.sin(a + 1.5), 0), 0.17, 0.07, t=0.035, bones={'hips': 1.0}, bend=V(0, 0, 0))
torso.build(smooth=True)

# ---- The totem maul: a long haft, its head a great painted wooden drum (a carved totem's banded colours) bound in
# brass, with a bone spike on top ----
maul = Part('Tauren_Maul')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
CB = {'hand.r': 1.0}
tube(maul, S_WOOD, [hl(0, -0.32, 0), hl(0, 0.2, 0), hl(0, 0.6, 0), hl(0, 0.98, 0)], [0.045, 0.045, 0.048, 0.05], CB, sides=7)
tube(maul, S_LEATH, [hl(0, -0.14, 0), hl(0, 0.0, 0), hl(0, 0.14, 0)], [0.056, 0.056, 0.056], CB, sides=7)
tube(maul, S_TOTEM, [hl(-0.27, 0.92, 0), hl(-0.1, 0.92, 0), hl(0.1, 0.92, 0), hl(0.27, 0.92, 0)], [0.15, 0.17, 0.17, 0.15], CB, sides=10)
for x in (-0.27, 0.27):
    tube(maul, S_BRASS, [hl(x * 0.97, 0.92, 0), hl(x * 1.07, 0.92, 0)], [0.165, 0.165], CB, sides=10)
    tube(maul, S_BONE, [hl(x * 1.07, 0.92, 0), hl(x * 1.07 + math.copysign(0.07, x), 0.92, 0), hl(x * 1.07 + math.copysign(0.13, x), 0.92, 0)], [0.06, 0.035, 0.0], CB, sides=6)
tube(maul, S_BONE, [hl(0, 1.07, 0), hl(0, 1.15, 0), hl(0, 1.24, 0)], [0.05, 0.03, 0.0], CB, sides=6)
maul.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 12); bend('chest', 22); bend('head', -38)
bpy.context.view_layer.update()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Tauren')]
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
print('TAUREN triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/tauren.blend')

bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Tauren'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/tauren.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('TAUREN exported', f'{OUT}/tauren.glb', os.path.getsize(f'{OUT}/tauren.glb'))
