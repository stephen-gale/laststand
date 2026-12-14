# Builds the furbolgs (models/furbolg and models/furbolgshaman source GLBs), Classic's bear-folk (the
# Timbermaw, Foulweald, Thistlefur, Deadwood, Winterfall, Gnarlpine and Blackwood tribes), in Blender, headless, from
# KayKit's Barbarian: his rig, body, arms and legs, and every one of the Adventurers' animations, kept; his head, bear
# hat, cape, shield, mug and axes set aside. New low-poly parts, weighted to the same bones: a bear's head of its own
# (a broad round skull, a heavy brow, a short blunt muzzle in pale tan, a black nose, small round ears, a gaping mouth
# with four fangs), two fans of teal-and-orange feathers bound behind the ears (the furbolgs' mark, in every Classic
# tribe), a massive hump of shoulders with shaggy tufts, huge forearms and paws with long ivory claws, a necklace of
# claws and teal beads, a pointed loincloth of green-and-teal feathered hide on a cord, bear feet with claws, a stub
# of a tail. Then he's hunched: spine and chest bent forward, the head tipped back up so it sits low and forward under
# the hump, made the rig's rest pose, so every clip plays hunched. (Reference brief: mobs/furbolg/reference-brief.md on
# the models branch.)
#
# Two roles, one script (both on the same body, so they always match):
#   furbolg       the Furbolg Ravager: the warrior, a spiked wooden club in his right paw.
#   furbolgshaman the Furbolg Totemcaller, the shaman: a crest of big feathers on the crown, a fringed hide mantle, a carved disc
#                 talisman on a second string of beads, and a tall totem staff crowned by a carved bear head holding
#                 a glowing green crystal (a glow material, furbolgshaman_glow).
#
# The head is a piece of its own (Furbolg_Head), not the shared humanoid head: a beast head, as the tauren's. The body
# is not slimmed (scripts/blender/body.py): furbolgs are huge hunched bears, the bulk is the point.
#
# One material (plus the crystal's glow): the Barbarian's colour atlas, repainted (Timbermaw-brown fur, tan muzzle
# and paws, ivory claws, teal and orange feathers). Two colour variants' atlases are written beside it (variant-a: the
# Foulweald's blue-grey; variant-b: the Blackwood's black).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/furbolg.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/furbolg.glb and <out>/furbolgshaman.glb (every clip; scripts/build-models.mjs keeps the game's),
# <out>/furbolg.blend, <out>/furbolg_texture.png and the variants' atlases.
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
rig.name = 'Furbolg_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the club is built in its frame)

# ---- Set aside what a furbolg doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', 'Barbarian_Round_Shield', 'Mug', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Body', 'Furbolg_Body'), ('Barbarian_ArmLeft', 'Furbolg_ArmLeft'), ('Barbarian_ArmRight', 'Furbolg_ArmRight'),
             ('Barbarian_LegLeft', 'Furbolg_LegLeft'), ('Barbarian_LegRight', 'Furbolg_LegRight')]:
    bpy.data.objects[a].name = b

# ---- The texture: the Barbarian's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted ----
src_img = bpy.data.images['barbarian_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
rng = np.random.default_rng(23)
mat = bpy.data.materials['barbarian_texture']; mat.name = 'furbolg'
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


# ---- The palette (main: Timbermaw-brown fur; supporting: tan muzzle, belly and paws, dark leather; accent: teal and
# orange feathers, teal beads, ivory claws) ----
BASE = dict(
    fur=(rgb(74, 40, 18), rgb(150, 92, 42), rgb(218, 158, 84)),        # warm brown fur, golden where the light catches
    tan=(rgb(150, 104, 58), rgb(232, 194, 132)),                         # the muzzle, the belly, the paws
    kilt=(rgb(16, 92, 88), rgb(80, 186, 120), rgb(226, 208, 88)),        # the loincloth: teal to green, yellow tips
    feath=(rgb(20, 120, 150), rgb(70, 200, 200), rgb(236, 128, 44)),     # feathers: teal at the root, orange tips
)
CLAW_D, CLAW, CLAW_L = rgb(70, 54, 40), rgb(196, 182, 150), rgb(248, 240, 220)
NOSE_D, NOSE = rgb(16, 12, 12), rgb(70, 58, 56)
LE_D, LE, LE_L = rgb(44, 26, 16), rgb(96, 60, 34), rgb(160, 112, 70)
BEAD_D, BEAD = rgb(14, 100, 110), rgb(90, 220, 210)
WOOD_D, WOOD = rgb(58, 36, 20), rgb(128, 86, 50)
IRON_D, IRON, IRON_L = rgb(40, 40, 46), rgb(104, 104, 112), rgb(200, 200, 206)
MOUTH_D, MOUTH = rgb(60, 10, 14), rgb(150, 40, 46)
EYE_D, EYE = rgb(70, 20, 4), rgb(240, 150, 40)
HIDE_D, HIDE = rgb(120, 92, 60), rgb(214, 186, 140)

S_HEAD, S_NOSE, S_EYE, S_FEATH, S_EAR, S_FUR, S_KILT, S_LEATH = (0, 0), (0, 1), (0, 2), (0, 4), (1, 3), (1, 4), (1, 5), (1, 6)
S_PAW, S_BEAD, S_WOOD, S_IRON, S_BELLY, S_CLAW, S_MOUTH, S_HIDE, S_CRYST, S_DARK = (2, 0), (2, 1), (2, 2), (2, 4), (2, 5), (2, 6), (3, 0), (3, 1), (3, 2), (3, 3)

def paint_all(P):
    FUR_D, FUR, FUR_L = P['fur']; TAN_D, TAN = P['tan']; K_D, K, K_L = P['kilt']; F_D, F, F_L = P['feath']
    # The Barbarian's own swatches, kept on his body, arms and legs: recoloured.
    recolour(1, 0, FUR_D, FUR, 0.06)              # tunic -> fur (chest and belly)
    recolour(1, 1, FUR_D, FUR, 0.06)              # sleeves -> fur
    recolour(0, 7, FUR_D, FUR, 0.06)              # fur collar -> fur
    recolour(1, 2, FUR_D, FUR_L, 0.08)            # white fur trims -> golden fur
    recolour(1, 7, FUR_D * 0.9, FUR, 0.08)        # trousers -> furry legs
    recolour(2, 3, TAN_D * 0.8, TAN, 0.06)        # boots -> paws
    recolour(2, 7, TAN_D, TAN, 0.05)              # hands -> tan paws
    recolour(0, 6, LE_D, LE)                      # leather bands -> dark leather
    recolour(0, 3, BEAD_D, BEAD)                  # buckles -> teal
    # The head, wrapped round its loft: u from the back of the skull (0) to the nose (1), v round it (0 his left side,
    # 0.25 the top, 0.5 his right side, 0.75 under the jaw). Brown fur, darker on the crown and round the eyes, the
    # muzzle and the throat pale tan (as every Classic furbolg's).
    def head_fn(u, v):
        top = np.abs(v - 0.25)
        under = 1 - ss(0.12, 0.22, np.abs(v - 0.75))
        col = mix(FUR, FUR_D, (1 - ss(0.0, 0.14, top)) * 0.55) * blotch(SH, SW, amt=0.05)[..., None]
        col = mix(col, FUR_D * 0.8, ss(0.42, 0.5, u) * (1 - ss(0.56, 0.64, u)) * ss(0.04, 0.1, top) * (1 - ss(0.2, 0.26, top)) * 0.7)  # (round the eyes)
        muzzle = ss(0.6, 0.7, u) * (1 - 0.45 * (1 - ss(0.03, 0.08, top)))
        col = mix(col, mix(TAN_D, TAN, ss(0.6, 0.9, u)), np.maximum(muzzle, under * ss(0.25, 0.4, u)))
        return col
    paint(S_HEAD, head_fn)
    paint(S_EAR, lambda u, v: mix(FUR_D * 0.6, FUR, ss(0.2, 0.7, np.hypot(u - 0.5, v - 0.5) * 2)) * blotch(SH, SW, amt=0.04)[..., None])
    paint(S_FUR, lambda u, v: (mix(FUR_D, FUR, ss(0, 0.8, v)) + (FUR_L - FUR)[None, None] * ss(0.8, 1, v) * 0.7) * blotch(SH, SW, amt=0.08)[..., None]
          * (0.9 + 0.1 * np.sin(u * 50 + v * 6)))
    paint(S_BELLY, lambda u, v: (mix(FUR, TAN, ss(0.1, 0.6, v) * 0.6)) * blotch(SH, SW, amt=0.06)[..., None])
    paint(S_PAW, lambda u, v: mix(TAN_D, TAN, ss(0, 0.8, v)) * blotch(SH, SW, amt=0.06)[..., None])
    def kilt_fn(u, v):  # feathered hide: teal at the cord (v = 0), green below, yellow at the ragged tips, feather strokes
        col = mix(mix(K_D, K, ss(0.1, 0.7, v)), K_L, ss(0.75, 1.0, v) * 0.9)
        return col * (0.85 + 0.15 * np.abs(np.sin(u * 22)))
    paint(S_KILT, kilt_fn)
    paint(S_DARK, lambda u, v: mix(FUR_D * 0.7, FUR_D, ss(0, 1, v)))
    def feath_fn(u, v):  # a feather: teal at the quill, orange at the tip, a pale shaft down the middle
        col = mix(mix(F_D, F, ss(0.0, 0.4, v)), F_L, ss(0.5, 0.8, v))
        col = col * (0.82 + 0.18 * np.abs(np.sin((u - 0.5) * 18 + v * 6)))
        return mix(col, rgb(240, 236, 220), 1 - ss(0.02, 0.05, np.abs(u - 0.5)))
    paint(S_FEATH, feath_fn)

paint(S_NOSE, lambda u, v: mix(NOSE_D, NOSE, ss(0.3, 1.0, v)) + 0.12 * (1 - ss(0.05, 0.25, np.hypot(u - 0.45, v - 0.75))))
def eye_fn(u, v):
    d = np.hypot(u - 0.5, v - 0.5) * 2
    col = mix(EYE, EYE_D, ss(0.2, 0.6, d)); col = mix(col, rgb(10, 4, 2), ss(0.6, 0.75, d))
    col = mix(col, rgb(8, 2, 2), 1 - ss(0.1, 0.18, d))
    return mix(col, rgb(255, 250, 230), 1 - ss(0.04, 0.09, np.hypot(u - 0.4, v - 0.62) * 2))
paint(S_EYE, eye_fn)
paint(S_CLAW, lambda u, v: mix(mix(CLAW_D, CLAW, ss(0.0, 0.35, v)), CLAW_L, ss(0.7, 1.0, v)) + 0.08 * (np.abs(u - 0.3) < 0.06))
paint(S_LEATH, lambda u, v: mix(LE_D, LE, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.07)[..., None] + (LE_L - LE)[None, None] * ss(0.85, 0.95, v) * 0.6)
paint(S_BEAD, lambda u, v: mix(BEAD_D, BEAD, ss(0, 0.7, v)) + 0.25 * (1 - ss(0.05, 0.2, np.hypot(u - 0.4, v - 0.75))))
paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.6, v)) + (IRON_L - IRON)[None, None] * ss(0.8, 0.95, v) * 0.8)
paint(S_MOUTH, lambda u, v: mix(MOUTH_D, MOUTH, ss(0, 0.8, v)))
paint(S_HIDE, lambda u, v: mix(HIDE_D, HIDE, ss(0, 0.6, v)) * blotch(SH, SW, amt=0.08)[..., None])
paint(S_CRYST, lambda u, v: mix(rgb(40, 160, 60), rgb(200, 255, 170), ss(0.2, 0.9, v)))

paint_all(BASE)
base_px = px.copy()
VARIANTS = {   # (material only, same mesh and rig)
    'variant-a': dict(fur=(rgb(36, 46, 66), rgb(92, 112, 146), rgb(166, 186, 214)), tan=(rgb(110, 118, 128), rgb(196, 204, 210)),     # the Foulweald's blue-grey
                      kilt=(rgb(14, 70, 60), rgb(60, 170, 90), rgb(220, 220, 90)), feath=(rgb(170, 90, 30), rgb(236, 150, 50), rgb(70, 200, 210))),
    'variant-b': dict(fur=(rgb(16, 14, 14), rgb(46, 40, 38), rgb(98, 84, 70)), tan=(rgb(130, 90, 40), rgb(214, 168, 96)),             # the Blackwood's black
                      kilt=(rgb(16, 92, 88), rgb(80, 186, 120), rgb(226, 208, 88)), feath=(rgb(150, 80, 30), rgb(236, 150, 60), rgb(240, 220, 150))),
}
for vname, P in VARIANTS.items():
    paint_all(P)
    vi = bpy.data.images.new(f'furbolg_{vname}', W_, H_); vi.pixels[:] = px.ravel()
    vi.filepath_raw = f'{OUT}/furbolg-{vname}_texture.png'; vi.file_format = 'PNG'; vi.save()
    px[:] = base_px
img = bpy.data.images.new('furbolg_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/furbolg_texture.png'; img.file_format = 'PNG'; img.save()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()
glow = bpy.data.materials.new('furbolgshaman_glow'); glow.use_nodes = True
b = glow.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.35, 1.0, 0.35, 1); b.inputs['Emission Color'].default_value = (0.3, 1.0, 0.3, 1)
b.inputs['Emission Strength'].default_value = 0.7; b.inputs['Roughness'].default_value = 0.4

HB = {'head': 1.0}
# ---- The head: a loft of rings along his facing (-Y), from the back of the skull to the muzzle's blunt end ----
H0 = V(0, -0.18, 1.39)
RINGS = [(-0.16, 0.03, 0.1, 0.1), (-0.11, 0.04, 0.2, 0.18), (-0.03, 0.05, 0.245, 0.21), (0.05, 0.04, 0.24, 0.2),
         (0.11, 0.0, 0.205, 0.165), (0.16, -0.05, 0.155, 0.125), (0.21, -0.07, 0.135, 0.105), (0.26, -0.08, 0.12, 0.092),
         (0.3, -0.085, 0.1, 0.078), (0.32, -0.085, 0.072, 0.056)]
TIP = 0.33
head = Part('Furbolg_Head')
NS = 14
hv, hf = [], []
def hu(f): return min(1, max(0, (f + 0.2) / (TIP + 0.2)))
hv.append(H0 + V(0, 0.2, 0.04))
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.8 if math.sin(a) < 0 else 1.0)
        hv.append(H0 + V(math.cos(a) * rx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.085)); tip = len(hv) - 1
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

face = Part('Furbolg_Face')
# A big black nose on the muzzle's end, its top catching the light.
ball(face, S_NOSE, tuple(H0 + V(0, -0.33, -0.045)), (0.065, 0.045, 0.048), HB, rings=4, sides=8, front=(0, -1, 0.4))
# Small fierce eyes under a heavy brow ridge.
for s in (1, -1):
    ec = H0 + V(s * 0.105, -0.155, 0.035)
    ball(face, S_EYE, tuple(ec), 0.034, HB, rings=4, sides=8, front=(s * 0.4, -1, 0.1))
tube(face, S_FUR, [tuple(H0 + V(-0.17, -0.09, 0.09)), tuple(H0 + V(-0.08, -0.16, 0.1)), tuple(H0 + V(0.0, -0.17, 0.09)),
                    tuple(H0 + V(0.08, -0.16, 0.1)), tuple(H0 + V(0.17, -0.09, 0.09))], [0.03, 0.036, 0.03, 0.036, 0.03], HB, sides=6)
# The lower jaw hanging open (the snarl in every Classic picture), a dark-red mouth inside, four fangs.
tube(face, S_PAW, [tuple(H0 + V(0, -0.02, -0.12)), tuple(H0 + V(0, -0.13, -0.21)), tuple(H0 + V(0, -0.22, -0.27)), tuple(H0 + V(0, -0.28, -0.29))],
     [0.15, 0.12, 0.09, 0.0], HB, sides=10)
ball(face, S_MOUTH, tuple(H0 + V(0, -0.2, -0.175)), (0.095, 0.12, 0.075), HB, rings=4, sides=8)
for s in (1, -1):
    p = H0 + V(s * 0.06, -0.29, -0.13)
    tube(face, S_CLAW, [tuple(p), tuple(p + V(0, -0.005, -0.045)), tuple(p + V(0, 0.0, -0.085))], [0.022, 0.016, 0.0], HB, sides=5)
    p = H0 + V(s * 0.055, -0.245, -0.26)
    tube(face, S_CLAW, [tuple(p), tuple(p + V(0, -0.005, 0.04)), tuple(p + V(0, 0.0, 0.075))], [0.02, 0.014, 0.0], HB, sides=5)
# Small round ears high on the sides of the crown.
for s in (1, -1):
    ball(face, S_EAR, tuple(H0 + V(s * 0.18, -0.01, 0.2)), (0.075, 0.035, 0.075), HB, rings=4, sides=8, front=(s * 0.3, -1, 0.2))
face.build(smooth=True)

# ---- The feathers: a fan of three big feathers bound behind each ear with a teal bead, sweeping out, back and up
# (the furbolgs' mark, in every tribe) ----
feathers = Part('Furbolg_Feathers_L')
for i, (d, L) in enumerate([((1.0, 0.45, 0.55), 0.36), ((0.8, 0.75, 0.75), 0.34), ((1.0, 0.25, 0.15), 0.3)]):
    root = H0 + V(0.2, 0.04, 0.16)
    D = V(*d).normalized()
    blade_geo(feathers, S_FEATH, tuple(root), D, V(0, 0, 1).cross(D) if i < 2 else V(0, 1, 0), L, 0.11, t=0.03, bones=HB,
              bend=V(0, 0.05, 0.08), profile=(0.45, 0.95, 1.0, 0.7, 0.0))
ball(feathers, S_BEAD, tuple(H0 + V(0.21, 0.03, 0.16)), 0.04, HB, rings=4, sides=6)
feathers.build(); feathers.build(mirror=True)

# ---- The bulk: a massive hump of shoulders, huge forearms, paws with long claws, thick legs and bear feet ----
bulk = Part('Furbolg_Bulk_L')
ball(bulk, S_FUR, (0.31, 0.03, 1.19), (0.23, 0.24, 0.22), {'chest': 0.5, 'upperarm.l': 0.5}, rings=6, sides=10)
ball(bulk, S_FUR, (0.43, 0.0, 1.12), (0.14, 0.15, 0.15), {'upperarm.l': 1.0}, rings=5, sides=8)
ball(bulk, S_FUR, (0.62, 0.0, 1.11), (0.13, 0.14, 0.13), {'lowerarm.l': 1.0}, rings=5, sides=8)   # (a huge forearm)
tube(bulk, S_LEATH, [(0.7, 0, 1.107), (0.735, 0, 1.107), (0.77, 0, 1.107)], [0.1, 0.105, 0.1], {'lowerarm.l': 1.0}, sides=8)  # a hide wrap
ball(bulk, S_BEAD, (0.735, -0.1, 1.107), 0.03, {'lowerarm.l': 1.0}, rings=3, sides=6)
ball(bulk, S_PAW, (0.85, 0.0, 1.1), (0.11, 0.115, 0.1), {'hand.l': 1.0}, rings=5, sides=8)        # the paw over the fist
for k, dy in enumerate((-0.075, -0.025, 0.025, 0.075)):  # four long claws out of the paw, curving down
    r = V(0.93, dy, 1.1 - 0.01 * (k in (0, 3)))
    tube(bulk, S_CLAW, [tuple(r), tuple(r + V(0.06, 0, -0.01)), tuple(r + V(0.11, 0, -0.045)), tuple(r + V(0.13, 0, -0.1))], [0.028, 0.022, 0.012, 0.0],
         {'hand.l': 1.0}, sides=5)
# shaggy tufts over the shoulder and down the outside of the arm
for p, d in [((0.4, 0.1, 1.3), (0.9, 0.3, -0.15)), ((0.6, 0.09, 1.2), (0.8, 0.4, -0.35))]:
    D = V(*d).normalized()
    blade_geo(bulk, S_FUR, p, D, V(0, 0, 1).cross(D) if abs(D.z) < 0.9 else V(1, 0, 0), 0.18, 0.12, t=0.04, bones={'upperarm.l': 1.0} if p[0] < 0.5 else {'lowerarm.l': 1.0},
              bend=V(0, 0, -0.04), profile=(1.0, 1.0, 0.8, 0.45, 0.0))
ball(bulk, S_FUR, (0.17, -0.01, 0.44), (0.17, 0.18, 0.17), {'upperleg.l': 1.0}, rings=5, sides=8)  # thick thighs
tube(bulk, S_FUR, [(0.171, 0.0, 0.33), (0.171, 0.01, 0.22), (0.171, 0.0, 0.13)], [0.11, 0.12, 0.1], {'lowerleg.l': 1.0}, sides=8)
ball(bulk, S_PAW, (0.171, -0.1, 0.07), (0.12, 0.17, 0.08), {'foot.l': 0.5, 'toes.l': 0.5}, rings=5, sides=8)   # a broad bear foot
for dx in (-0.075, -0.025, 0.025, 0.075):
    r = V(0.171 + dx, -0.25, 0.06)
    tube(bulk, S_CLAW, [tuple(r), tuple(r + V(dx * 0.2, -0.06, -0.01)), tuple(r + V(dx * 0.3, -0.1, -0.055))], [0.025, 0.016, 0.0], {'toes.l': 1.0}, sides=5)
bulk.build(); bulk.build(mirror=True)

torso = Part('Furbolg_Torso')
ball(torso, S_FUR, (0, 0.14, 1.36), (0.45, 0.31, 0.28), {'chest': 1.0}, rings=6, sides=12)      # the hump
ball(torso, S_FUR, (0, -0.12, 1.1), (0.34, 0.22, 0.21), {'chest': 1.0}, rings=6, sides=12)      # the chest
ball(torso, S_BELLY, (0, -0.15, 0.84), (0.33, 0.23, 0.25), {'spine': 1.0}, rings=6, sides=12)   # the belly, paler
# the loincloth: a long pointed flap of feathered hide in front, a shorter one behind, two side ones, on a cord
for ang, w, L in ((0, 0.34, 0.46), (math.pi, 0.36, 0.36), (0.75, 0.16, 0.26), (-0.75, 0.16, 0.26)):
    rad = V(math.sin(ang), -math.cos(ang), 0)
    blade_geo(torso, S_KILT, tuple(V(0, -0.03, 0.66) + V(rad.x * 0.4, rad.y * 0.37, 0)), rad * 0.18 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, w, t=0.04,
              bones={'hips': 1.0}, bend=rad * 0.05, profile=(1.0, 0.95, 0.7, 0.35, 0.0))
ring = [(math.sin(2 * math.pi * k / 16) * 0.41, -0.03 - math.cos(2 * math.pi * k / 16) * 0.38, 0.67) for k in range(17)]
tube(torso, S_LEATH, ring, [0.03] * 17, {'hips': 1.0}, sides=5)
# the necklace: a cord of teal beads round the neck with claws hanging from it
neck = []
for i in range(11):
    a = math.radians(-75 + 150 * i / 10)
    neck.append(V(math.sin(a) * 0.3, -0.08 - math.cos(a) * 0.28, 1.34 - 0.15 * math.cos(a)))
tube(torso, S_LEATH, [tuple(p) for p in neck], [0.018] * len(neck), {'chest': 1.0}, sides=4)
for i, p in enumerate(neck[1:-1], 1):
    if i % 2: tube(torso, S_CLAW, [tuple(p), tuple(p + V(0, -0.03, -0.06)), tuple(p + V(0, -0.02, -0.13))], [0.028, 0.02, 0.0], {'chest': 1.0}, sides=5)
    else: ball(torso, S_BEAD, tuple(p + V(0, -0.01, 0)), 0.035, {'chest': 1.0}, rings=3, sides=6)
# a stub of a tail
ball(torso, S_FUR, (0, 0.3, 0.7), (0.07, 0.08, 0.07), {'hips': 1.0}, rings=4, sides=6)
torso.build(smooth=True)

def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
CB = {'hand.r': 1.0}
# ---- The Ravager's club: a knotted wooden club swelling to a heavy head, studded with iron spikes, two feathers
# tied under it ----
club = Part('FurbolgW_Club')
tube(club, S_WOOD, [hl(0, -0.2, 0), hl(0, 0.15, 0), hl(0, 0.4, 0), hl(0, 0.62, 0), hl(0, 0.84, 0), hl(0, 0.96, 0)], [0.045, 0.048, 0.07, 0.12, 0.13, 0.09], CB, sides=8)
tube(club, S_LEATH, [hl(0, -0.1, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.056, 0.056, 0.056], CB, sides=7)
for yy, n_, r_ in ((0.6, 5, 0.115), (0.8, 6, 0.125)):
    for k in range(n_):
        a = 2 * math.pi * (k + (0.5 if yy > 0.7 else 0)) / n_
        o = V(math.cos(a), 0, math.sin(a))
        tube(club, S_IRON, [hl(*(V(0, yy, 0) + o * (r_ - 0.02))), hl(*(V(0, yy, 0) + o * (r_ + 0.05))), hl(*(V(0, yy, 0) + o * (r_ + 0.11)))], [0.03, 0.018, 0.0], CB, sides=5)
for s in (1, -1):
    blade_geo(club, S_FEATH, hl(s * 0.05, 0.42, 0), V(*hl(s * 0.12, 0.2, 0.02)) - V(*hl(s * 0.05, 0.42, 0)), V(0, 0, 1), 0.2, 0.07, t=0.025, bones=CB, bend=V(0, 0, 0))
club.build()

# ---- The Totemcaller's dress: a crest of big feathers on the crown with a bone talisman,
# a carved teal talisman disc on a second string of beads, and a tall totem staff ----
crest = Part('FurbolgS_Crest')
for i in range(3):
    a = (i - 1) / 1
    root = H0 + V(a * 0.08, 0.06, 0.21)
    D = V(a * 0.45, 0.55, 1.0).normalized()
    blade_geo(crest, S_FEATH, tuple(root), D, V(1, 0, 0) if abs(a) < 0.6 else V(0, 1, 0).cross(D), 0.46 - 0.08 * abs(a), 0.13, t=0.03, bones=HB,
              bend=V(0, 0.1, -0.02), profile=(0.45, 0.95, 1.0, 0.7, 0.0))
tube(crest, S_HIDE, [tuple(H0 + V(-0.2, 0.02, 0.17)), tuple(H0 + V(0, -0.02, 0.235)), tuple(H0 + V(0.2, 0.02, 0.17))], [0.035, 0.04, 0.035], HB, sides=6)
ball(crest, S_CLAW, tuple(H0 + V(0, -0.09, 0.2)), (0.05, 0.03, 0.06), HB, rings=4, sides=6)      # a bone talisman on the brow
crest.build()
mantle = Part('FurbolgS_Mantle')
beads = []
for i in range(9):
    a = math.radians(-60 + 120 * i / 8)
    beads.append(V(math.sin(a) * 0.26, -0.1 - math.cos(a) * 0.24, 1.27 - 0.2 * math.cos(a)))
for i, p in enumerate(beads): ball(mantle, S_BEAD if i % 2 else S_CLAW, tuple(p), 0.032, {'chest': 1.0}, rings=3, sides=6)
disc(mantle, S_BEAD, beads[4] + V(0, -0.04, -0.06), V(0, -1, 0.25), V(0, 0, 1), 0.085, 0.085, 0.03, {'chest': 1.0}, sides=10)
mantle.build()

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 14); bend('chest', 26); bend('head', -44)
# long arms and huge paws (the Classic furbolg's hang to the knees)
STRETCH = {'upperarm': (1, 1.1, 1), 'lowerarm': (1, 1.2, 1), 'wrist': (1.15, 1.15, 1.15), 'hand': (1.25, 1.25, 1.25)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        if b_ != 'upperarm': rig.data.bones[f'{b_}.{side}'].inherit_scale = 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
bpy.context.view_layer.update()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Furbolg')]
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
for side in ('l', 'r'):
    for b_ in STRETCH: rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)

# ---- The Totemcaller's staff (built on the hunched rest, so it can be set upright in the idle) ----
# Held upright in the idle: the slot's direction that points up (leaning a little forward) at Idle's frame 10, so the
# staff stands as a staff does through the idle, the run and the cast (as the dwarf's firebinder's).
rig.data.pose_position = 'POSE'
rig.animation_data_create()
act = bpy.data.actions['Idle']; rig.animation_data.action = act
if act.slots: rig.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(10)
Mp = rig.matrix_world @ rig.pose.bones['handslot.r'].matrix
d_local = (Mp.to_3x3().inverted() @ V(0.1, -0.3, 1).normalized()).normalized()
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
SM = handslot_mw @ V(0, 1, 0).rotation_difference(d_local).to_matrix().to_4x4()
def sl(x, y, z): return tuple(SM @ V(x, y, z))
staff = Part('FurbolgS_Staff')
LEAN = lambda y: V(0, 0, 0)
def sp(y, d=V(0, 0, 0)): return sl(*(V(0, y, 0) + LEAN(y) + d))
tube(staff, S_WOOD, [sp(-0.4), sp(0.2), sp(0.7), sp(1.15)], [0.045, 0.048, 0.05, 0.055], CB, sides=7)
tube(staff, S_LEATH, [sp(-0.12), sp(0.0), sp(0.12)], [0.058, 0.058, 0.058], CB, sides=7)
ball(staff, S_WOOD, sp(1.25), (0.12, 0.13, 0.12), CB, rings=5, sides=8)            # a carved bear's head on top
for s in (1, -1): ball(staff, S_WOOD, sp(1.34, V(s * 0.09, 0, 0)), 0.045, CB, rings=3, sides=6)   # its ears
M3 = SM.to_3x3()
for k in range(4):   # feathers hanging from under it
    a = 2 * math.pi * k / 4 + 0.4
    p0 = V(*sp(1.12, V(math.cos(a) * 0.08, 0, math.sin(a) * 0.08)))
    blade_geo(staff, S_FEATH, tuple(p0), M3 @ V(math.cos(a) * 0.3, -1, math.sin(a) * 0.3), M3 @ V(-math.sin(a), 0, math.cos(a)), 0.22, 0.07, t=0.025, bones=CB, bend=V(0, 0, 0))
staff.build()
cryst = Part('FurbolgS_Crystal', glow)
tube(cryst, S_CRYST, [sp(1.3), sp(1.42), sp(1.56)], [0.075, 0.07, 0.0], CB, sides=6)
cryst.build()
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Furbolg')]
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/furbolg.blend')

# ---- Export each role: the shared body with the role's own parts ----
for key, mine, other in (('furbolg', 'FurbolgW_', 'FurbolgS_'), ('furbolgshaman', 'FurbolgS_', 'FurbolgW_')):
    sel = [o for o in MESHES if not o.name.startswith(other)]
    print(key.upper(), 'triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in sel))
    bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    rig.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{key}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print(key.upper(), 'exported', f'{OUT}/{key}.glb', os.path.getsize(f'{OUT}/{key}.glb'))
