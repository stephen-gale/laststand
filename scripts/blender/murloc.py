# Builds the Murloc (models/murloc source GLB) in Blender, headless, on KayKit's Rogue rig: her armature and every
# one of the Adventurers' animations kept; all her meshes set aside (hidden, in `removed-original-parts`), since a
# murloc shares nothing of her shape. New low-poly parts, all weighted to the same bones: a huge frog-fish head that
# is most of the creature, with a mouth split from cheek to cheek and full of small needle teeth, a pale bulging
# throat and jaw, big round bulging eyes on the sides, a band of dark square scale-markings from each eye round the
# back of the head, and a tall crest of thick fin-spines from the brow down the back; a pot-bellied torso, pale in
# front; long thin gangly arms and legs that shade from the body's colour to the hands' and feet's; big webbed
# three-fingered hands and long-toed webbed frog's feet; and a short fishing spear. Then he's hunched far over,
# spine and chest bent forward and the head tipped back up to look ahead, made the rig's rest pose, so every clip
# plays hunched. (Reference brief: mobs/murloc/reference-brief.md on the models branch.)
#
# A beast's head of his own, so no ground_head (scripts/blender/head.py), and the limbs are built thin already, so no
# slim_body either; the murloc isn't one of models.ts's CHARACTERS or SHAPED.
#
# One material: a 1024 px atlas of 8 x 4 swatches, painted here from a palette (green skin, red-orange fins, hands
# and feet, a cream belly, teal markings: the Shorerunner). Two colour variants of the same mesh are written beside
# it: variant-a (turquoise blue, yellow fins, green hands: the Tideseer's, scripts/blender/murloc_caster.py) and
# variant-b (dusk violet, purple fins).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/murloc.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/murloc.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/murloc.blend,
# <out>/murloc_texture.png and the variants' textures. scripts/blender/render.py renders it for checking.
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
rig.name = 'Murloc_Rig'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
# ---- Long arms: the upper and lower arm bones stretched half as long again (the hand kept its size, moved out with
# them), so the arms hang nearly to the ground once he's hunched. The clips only turn these bones, so they still fit.
SHOULDER, ELBOW, WRIST, ARM_K = 0.212, 0.454, 0.713, 1.5
def arm_x(x):
    """Where a point at x along the T-posed arm (his left, +X) goes once the arm is stretched."""
    if x <= SHOULDER: return x
    if x <= ELBOW: return SHOULDER + (x - SHOULDER) * ARM_K
    if x <= WRIST: return arm_x(ELBOW) + (x - ELBOW) * ARM_K
    return x + arm_x(WRIST) - WRIST
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
for eb in rig.data.edit_bones:
    if not eb.name.endswith(('.l', '.r')) or not eb.name.split('.')[0] in ('upperarm', 'lowerarm', 'wrist', 'hand', 'handslot', 'handIK', 'elbowIK'): continue
    sgn = 1 if eb.name.endswith('.l') else -1
    for end in ('head', 'tail'):
        p = getattr(eb, end).copy()
        if eb.name.startswith('upperarm') and end == 'head': continue
        p.x = sgn * arm_x(abs(p.x)) if eb.name.split('.')[0] not in ('elbowIK',) else sgn * arm_x(ELBOW) + (abs(p.x) - ELBOW) * sgn
        setattr(eb, end, p)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the spear is built in its frame)

# ---- Set aside every one of the Rogue's meshes (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None

# ---- The texture: 8 x 4 swatches (128 x 256 px each at 1024), painted from a palette ----
W_ = H_ = 1024
SW, SH = W_ // 8, H_ // 4
def rect(r, c):  # the swatch's slice (row 0 = the top row of swatches; image row 0 at the bottom)
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t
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

S_HEAD, S_JAW, S_BODY, S_ARM, S_LEG, S_HAND, S_CREST, S_EYE = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
S_SKIN = (2, 4)
S_MARK, S_MOUTH, S_TOOTH, S_WOOD, S_IRON, S_WRAP, S_LID, S_CLAW = (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)
# (row 2's first four and row 3 left free: the Tideseer paints its staff, shells and kelp there)

PALETTES = {
    # The Shorerunner: frog-green skin, darker and bluer down the back, red-orange crest, hands and feet, a cream
    # belly and throat, teal markings, amber-red eyes.
    'main': dict(skin_d=rgb(28, 92, 40), skin=rgb(92, 178, 52), skin_l=rgb(178, 226, 84), back=rgb(22, 104, 92), patch=None,
                 belly_d=rgb(150, 150, 120), belly=rgb(236, 232, 204), mid=rgb(236, 210, 60),
                 acc_d=rgb(140, 18, 10), acc=rgb(226, 54, 26), acc_l=rgb(255, 132, 70),
                 fin_d=rgb(130, 14, 10), fin=rgb(218, 40, 24), fin_l=rgb(255, 120, 80),
                 mark_d=rgb(10, 58, 70), mark=rgb(30, 128, 130), mark_l=rgb(120, 220, 200),
                 eye=rgb(255, 150, 40), eye_d=rgb(200, 30, 14)),
    # variant-a (the Tideseer's): turquoise blue, violet down the back, yellow crest, green hands and feet, yellow eyes.
    'variant-a': dict(skin_d=rgb(16, 64, 150), skin=rgb(38, 138, 214), skin_l=rgb(110, 214, 240), back=rgb(30, 70, 170), patch=rgb(110, 40, 170),
                      belly_d=rgb(130, 140, 150), belly=rgb(222, 226, 226), mid=rgb(40, 190, 150),
                      acc_d=rgb(30, 110, 20), acc=rgb(90, 204, 50), acc_l=rgb(186, 250, 110),
                      fin_d=rgb(170, 120, 10), fin=rgb(246, 200, 40), fin_l=rgb(255, 244, 150),
                      mark_d=rgb(10, 30, 90), mark=rgb(30, 70, 160), mark_l=rgb(140, 200, 255),
                      eye=rgb(255, 230, 50), eye_d=rgb(190, 130, 10)),
    # variant-b: dusk violet, plum crest, grey-lilac hands, pale eyes (an old, deep-water look).
    'variant-b': dict(skin_d=rgb(60, 50, 96), skin=rgb(120, 108, 168), skin_l=rgb(184, 176, 220), back=rgb(70, 50, 110), patch=None,
                      belly_d=rgb(120, 116, 130), belly=rgb(210, 206, 220), mid=rgb(130, 110, 180),
                      acc_d=rgb(70, 60, 100), acc=rgb(130, 120, 170), acc_l=rgb(200, 190, 230),
                      fin_d=rgb(60, 16, 90), fin=rgb(120, 40, 170), fin_l=rgb(190, 120, 240),
                      mark_d=rgb(30, 20, 60), mark=rgb(70, 56, 130), mark_l=rgb(170, 160, 230),
                      eye=rgb(230, 230, 220), eye_d=rgb(120, 120, 130)),
}
px = np.zeros((H_, W_, 4), dtype=np.float32); px[..., 3] = 1

def paint(sw, fn):
    """Paint a swatch from fn(u, v) -> colour, u across (0..1), v up it (0 at the bottom)."""
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

def paint_all(P):
    B = lambda a=0.06: blotch(SH, SW, amt=a)[..., None]
    # The head: u runs from the back of the skull (0) to the snout (1), v from the mouth line (0) to the crown (1).
    # Darker over the crown and back of the head, lighter and yellower along the cheeks above the mouth.
    def head_fn(u, v):
        col = mix(P['skin_l'], P['skin'], ss(0.0, 0.45, v)); col = mix(col, P['back'], ss(0.6, 1.0, v) * 0.65)
        col = mix(col, P['skin_d'], ss(0.5, 0.0, u) * 0.35)
        return col * (0.82 + 0.18 * ss(0.0, 0.25, v)) * B(0.05)
    paint(S_HEAD, head_fn)
    # The jaw and throat: cream, shading darker down under the chin.
    paint(S_JAW, lambda u, v: mix(P['belly_d'], P['belly'], ss(0.0, 0.8, v)) * B(0.04))
    # The torso: u round it from the back (0 and 1) to the belly (0.5), v up it. Pale belly, skin sides, a dark back
    # (and the variant's violet patch high on the back).
    def body_fn(u, v):
        f = 1 - np.abs(u - 0.5) * 2  # (1 at the belly, 0 at the spine)
        col = mix(P['back'], P['skin'], ss(0.05, 0.4, f)); col = mix(col, P['belly'], ss(0.72, 0.86, f))
        if P['patch'] is not None: col = mix(col, P['patch'], ss(0.3, 0.1, f) * ss(0.35, 0.7, v) * 0.85)
        return col * (0.8 + 0.2 * ss(0.0, 0.4, v)) * B(0.05)
    paint(S_BODY, body_fn)
    # The limbs: the body's colour at the shoulder or hip (v = 0), through a band of the middle colour, to the hands'
    # and feet's at the wrist or ankle (v = 1); darker underneath (u near 0.75).
    limb = lambda u, v: (mix(mix(P['skin'], P['mid'], ss(0.35, 0.65, v)), P['acc'], ss(0.65, 0.95, v))
                         * (1 - 0.18 * ss(0.5, 1, 1 - np.abs(u - 0.75) * 4)) * B(0.05))
    paint(S_ARM, limb); paint(S_LEG, limb)
    paint(S_SKIN, lambda u, v: mix(P['skin_d'], P['skin'], ss(0.0, 0.6, v)) + (P['skin_l'] - P['skin'])[None, None] * ss(0.75, 1, v) * 0.6)
    paint(S_HAND, lambda u, v: mix(P['acc_d'], P['acc'], ss(0.0, 0.6, v)) + (P['acc_l'] - P['acc'])[None, None] * ss(0.7, 1, v) * 0.7)
    # The fin-spines: dark at the root, bright at the tip, a light streak down the middle and shadowed edges.
    paint(S_CREST, lambda u, v: mix(P['fin_d'], P['fin'], ss(0.0, 0.4, v)) + (P['fin_l'] - P['fin'])[None, None] * ss(0.6, 1, v) * 0.8
          - 0.2 * ss(0.6, 1, np.abs(u - 0.5) * 2) + 0.12 * (np.abs(u - 0.42) < 0.06))
    # The eye: iris round a big black pupil (u = v = 0.5 is the middle of the front), a dark rim, a white glint.
    def eye_fn(u, v):
        d = np.hypot(u - 0.5, v - 0.5) * 2
        col = mix(P['eye'], P['eye_d'], ss(0.4, 0.85, d)); col = mix(col, rgb(8, 6, 4), 1 - ss(0.26, 0.32, d))
        return mix(col, rgb(255, 255, 245), 1 - ss(0.06, 0.12, np.hypot(u - 0.4, v - 0.62) * 2))
    paint(S_EYE, eye_fn)
    # A scale-marking: a dark square with a light rim.
    paint(S_MARK, lambda u, v: mix(P['mark_d'], P['mark'], ss(0.0, 0.8, v))
          + (P['mark_l'] - P['mark'])[None, None] * ss(0.32, 0.42, np.maximum(np.abs(u - 0.5), np.abs(v - 0.5))))
    paint(S_MOUTH, lambda u, v: mix(rgb(40, 6, 12), rgb(150, 34, 44), ss(0, 0.9, v)))
    paint(S_TOOTH, lambda u, v: mix(rgb(200, 186, 150), rgb(255, 252, 236), ss(0, 0.5, v)))
    paint(S_WOOD, lambda u, v: mix(rgb(70, 44, 24), rgb(150, 110, 64), 0.5 + 0.5 * np.sin(u * 14 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
    paint(S_IRON, lambda u, v: mix(rgb(56, 58, 64), rgb(150, 152, 160), ss(0, 0.75, v)) * B(0.05)
          + rgb(80, 80, 80)[None, None] * (ss(0.82, 0.92, v) * (1 - ss(0.95, 1, v))) + 0.2 * (rgb(150, 78, 36) - rgb(150, 152, 160))[None, None] * ss(0.6, 1, 1 - v))
    paint(S_WRAP, lambda u, v: mix(rgb(90, 60, 30), rgb(190, 150, 90), ss(0, 0.8, v)) * (0.85 + 0.15 * (np.sin(v * 60) > 0)))
    paint(S_LID, lambda u, v: mix(P['skin_d'], P['skin'], ss(0, 0.8, v)))
    paint(S_CLAW, lambda u, v: mix(rgb(30, 24, 20), rgb(220, 210, 180), ss(0.1, 0.9, v)))

def save_png(name, path):
    im = bpy.data.images.new(name, W_, H_); im.pixels[:] = px.ravel()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im
for vname in ('variant-a', 'variant-b'):
    paint_all(PALETTES[vname]); save_png(f'murloc_{vname}', f'{OUT}/murloc-{vname}_texture.png')
paint_all(PALETTES['main'])
img = save_png('murloc_texture', f'{OUT}/murloc_texture.png')
mat = bpy.data.materials['rogue_texture']; mat.name = 'murloc'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
def V(*a): return Vector(a)
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material or mat
    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs one (u, v) per face corner; w a {bone: weight} for all, or one per vertex."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += list(w) if isinstance(w, list) else [w] * len(verts)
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

def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a fin, a web, a spearhead): a diamond section at stations down its length, narrowing
    to a point; `bend` curves it, growing with the square of the distance along."""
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

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, cap_end=True, squash=None):
    """A tapered tube through `pts` (the last radius may be 0: a point), its UVs wrapped round and down the swatch.
    `bones` is one {bone: weight} for all, or one per point (so a limb bends at its joints)."""
    verts, faces, fuv, rings, wts = [], [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p); w = bones[i] if isinstance(bones, list) else bones
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            sq = squash or (1, 1)
            verts.append(p + (a * math.cos(ang) * sq[0] + b * math.sin(ang) * sq[1]) * r); wts.append(w); ring.append(len(verts) - 1)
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
    part.add(verts, faces, fuv, wts)

def ball(part, sw, c, r, bones, rings=5, sides=8, front=None):
    """A low-poly sphere (scaled by r, a number or an (x, y, z) triple). With `front` (a direction), its UVs are laid
    flat as seen from there (for the eyes); otherwise wrapped round the swatch."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [], [], []
    verts.append(c + V(0, 0, r.z))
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

def plate(part, sw, c, n, s, th, bones):
    """A small square plate (a scale-marking) of side s and thickness th, facing n."""
    n = n.normalized(); a = V(0, 0, 1).cross(n)
    a = a.normalized() if a.length > 1e-4 else V(1, 0, 0); b = n.cross(a)
    vs, fs, uvs = [], [], []
    for side in (0, 1):
        for (x, y) in [(-1, -1), (1, -1), (1, 1), (-1, 1)]:
            vs.append(c + a * x * s / 2 + b * y * s / 2 + n * (th if side else -th * 0.3))
    q = [(0, 1), (1, 1), (1, 0), (0, 0)]
    fs.append((4, 5, 6, 7)); uvs.append([swatch_uv(sw, *q[0]), swatch_uv(sw, *q[1]), swatch_uv(sw, *q[2]), swatch_uv(sw, *q[3])])
    fs.append((3, 2, 1, 0)); uvs.append([swatch_uv(sw, 0.5, 0.5)] * 4)
    for k in range(4):
        k2 = (k + 1) % 4
        fs.append((k, k2, 4 + k2, 4 + k)); uvs.append([swatch_uv(sw, 0.02, 0.02)] * 4)
    part.add(vs, fs, uvs, bones)

def lerp_w(a, b, t): return {k: v for k, v in {**{x: 0 for x in b}, **a}.items()} if t <= 0 else \
    {k: (a.get(k, 0) * (1 - t) + b.get(k, 0) * t) for k in set(a) | set(b) if a.get(k, 0) * (1 - t) + b.get(k, 0) * t > 0}

HB = {'head': 1.0}
# ---- The head: a loft of rings along his facing (-Y), from the back of the skull to a broad blunt snout; the upper
# jaw only (its underside is the roof of the mouth). Each station: forward f, centre height zc, half-width rx, the
# height above the centre rz_up and the depth below it rz_dn.
H0 = V(0, 0.04, 1.42)
HF = np.array([-0.34, -0.29, -0.18, -0.04, 0.10, 0.22, 0.32, 0.39, 0.43])
HZ = np.array([0.0, 0.02, 0.03, 0.03, 0.01, -0.02, -0.04, -0.05, -0.06])
HRX = np.array([0.08, 0.2, 0.29, 0.33, 0.33, 0.31, 0.27, 0.21, 0.12])
HUP = np.array([0.07, 0.19, 0.27, 0.29, 0.26, 0.21, 0.15, 0.1, 0.05])
HDN = np.array([0.06, 0.14, 0.15, 0.12, 0.09, 0.07, 0.06, 0.05, 0.03])
def head_pt(f, th, out=0.0):
    """The point on the head's surface at forward f and angle th round it (0 = his left side, 90 = the crown), pushed
    `out` along the surface normal (roughly)."""
    zc, rx = np.interp(f, HF, HZ), np.interp(f, HF, HRX)
    rz = np.interp(f, HF, HUP) if math.sin(math.radians(th)) >= 0 else np.interp(f, HF, HDN)
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    p = H0 + V(c * rx, -f, zc + s * rz)
    n = V(c / max(rx, 1e-3), 0, s / max(rz, 1e-3)).normalized()
    return p + n * out, n
head = Part('Murloc_Head')
NS = 16
hv, hf, huv = [], [], []
def h_uv(f, th):
    s = math.sin(math.radians(th))
    return swatch_uv(S_HEAD, float((f - HF[0]) / (HF[-1] - HF[0])), max(0.0, s) * 0.95 + 0.02)
hv.append(H0 + V(0, -HF[0] + 0.04, HZ[0])); huv_pts = [(HF[0], 90)]
for i, f in enumerate(HF):
    for k in range(NS):
        th = 360 * k / NS
        hv.append(head_pt(f, th)[0]); huv_pts.append((f, th))
hv.append(H0 + V(0, -HF[-1] - 0.02, HZ[-1])); huv_pts.append((HF[-1], 90))
tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
for k in range(NS):
    hf.append((0, rid(0, k + 1), rid(0, k)))
    for i in range(len(HF) - 1): hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    hf.append((rid(len(HF) - 1, k), rid(len(HF) - 1, k + 1), tip))
head.add(hv, hf, [[h_uv(*huv_pts[x]) for x in f] for f in hf], HB)
head.build(smooth=True)

# ---- The lower jaw and throat: a pale, bulging loft hung below the head, dropped open, its back running down into
# the chest. Stations: forward f, top height zt (the lower lip), half-width rx, depth below the lip rz.
jaw = Part('Murloc_Jaw')
JF = [-0.12, -0.04, 0.06, 0.17, 0.27, 0.34, 0.385]
JT = [-0.12, -0.13, -0.15, -0.17, -0.18, -0.19, -0.2]
JRX = [0.2, 0.28, 0.31, 0.29, 0.25, 0.18, 0.08]
JRZ = [0.2, 0.25, 0.24, 0.19, 0.13, 0.09, 0.04]
jv, jf, juv = [], [], []
NJ = 14
for i, f in enumerate(JF):
    for k in range(NJ):
        a = 2 * math.pi * k / NJ; c, s = math.cos(a), math.sin(a)
        jv.append(H0 + V(c * JRX[i], -f, JT[i] + (s * 0.03 if s > 0 else s * JRZ[i])))
        juv.append(swatch_uv(S_JAW, (i / (len(JF) - 1)), 0.5 + 0.5 * s))
jv.append(H0 + V(0, -JF[-1] - 0.02, JT[-1] - 0.02)); juv.append(swatch_uv(S_JAW, 1, 0.5))
jv.append(H0 + V(0, -JF[0] + 0.06, JT[0] - 0.1)); juv.append(swatch_uv(S_JAW, 0, 0.5))
jt, jb = len(jv) - 2, len(jv) - 1
jr = lambda i, k: i * NJ + k % NJ
for k in range(NJ):
    for i in range(len(JF) - 1): jf.append((jr(i, k), jr(i, k + 1), jr(i + 1, k + 1), jr(i + 1, k)))
    jf.append((jr(len(JF) - 1, k), jr(len(JF) - 1, k + 1), jt))
    jf.append((jb, jr(0, k + 1), jr(0, k)))
jaw.add(jv, jf, [[juv[x] for x in f] for f in jf], HB)
jaw.build(smooth=True)

face = Part('Murloc_Face')
# The mouth: a dark red hollow between the jaws, set back, so the open mouth reads as a cheek-to-cheek grin.
ball(face, S_MOUTH, tuple(H0 + V(0, -0.2, -0.1)), (0.27, 0.19, 0.075), HB, rings=4, sides=12)
# Teeth: small, sharp, crowded all round the front of both jaws, the upper ones pointing down, the lower ones up.
def rim(t, rx, f0, f1):  # a point round the mouth's front arc: t from -1 (left corner) to 1 (right corner)
    a = t * 1.25
    return math.sin(a) * rx, f0 + (f1 - f0) * math.cos(a)
for k in range(15):
    t = (k - 7) / 7; x, f = rim(t, 0.3, 0.06, 0.40)
    z = np.interp(f, HF, HZ) - np.interp(f, HF, HDN) + 0.015
    L = 0.075 if k % 2 else 0.055
    p = H0 + V(x, -f, z)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, -0.005, -L * 0.6)), tuple(p + V(0, -0.01, -L))], [0.022, 0.016, 0.0], HB, sides=4)
for k in range(13):
    t = (k - 6) / 6; x, f = rim(t, 0.28, 0.06, 0.36)
    z = np.interp(f, JF, JT) - 0.01
    L = 0.065 if k % 2 == 0 else 0.045
    p = H0 + V(x, -f, z)
    tube(face, S_TOOTH, [tuple(p), tuple(p + V(0, -0.005, L * 0.6)), tuple(p + V(0, -0.01, L))], [0.02, 0.015, 0.0], HB, sides=4)
# The eyes: big and round, bulging from the sides of the head just behind the corners of the mouth, in thick lids.
for s in (1, -1):
    ec, en = head_pt(0.17, 40)
    ec = V(s * ec.x, ec.y, ec.z) + V(s * -0.02, 0, 0.0)
    fr = V(s * 0.75, -1, 0.25)
    ball(face, S_LID, tuple(ec - fr.normalized() * 0.025), 0.12, HB, rings=6, sides=12)
    ball(face, S_EYE, tuple(ec + fr.normalized() * 0.012), 0.112, HB, rings=6, sides=12, front=tuple(fr))
face.build(smooth=True)

# The scale-markings: a band of dark squares from behind each eye back along the head and round the back of it.
marks = Part('Murloc_Marks_L')
for k, (f, th) in enumerate([(0.04, 22), (-0.04, 25), (-0.12, 29), (-0.19, 35), (-0.25, 45), (-0.3, 58), (-0.33, 74)]):
    p, n = head_pt(f, th, 0.004)
    plate(marks, S_MARK, p, n + V(0, 0.5 if f < -0.22 else 0, 0), 0.085 - 0.004 * k, 0.02, HB)
marks.build(); marks.build(mirror=True)

# ---- The crest: thick fin-spines from the brow over the crown and down the back of the head, longest at the crown,
# swept back; a pair splayed out over each cheek; smaller ones down the back. Each a tapered spine with thickness.
crest = Part('Murloc_Crest')
for k, (f, L, lean, dx) in enumerate([(0.2, 0.3, 0.35, 0.0), (0.11, 0.42, 0.45, 0.05), (0.02, 0.52, 0.55, -0.05), (-0.07, 0.58, 0.7, 0.06),
                                      (-0.16, 0.56, 0.85, -0.06), (-0.24, 0.5, 1.05, 0.05), (-0.3, 0.42, 1.3, -0.04)]):
    p, _ = head_pt(f, 90, -0.02)
    p = p + V(dx * 0.6, 0, 0)
    D = V(dx * 1.2, lean, 1.0).normalized()
    tube(crest, S_CREST, [tuple(p), tuple(p + D * L * 0.3 + V(0, 0.03, 0)), tuple(p + D * L * 0.6 + V(0, 0.1, -0.02)), tuple(p + D * L * 0.85 + V(0, 0.2, -0.06)),
                       tuple(p + D * L + V(0, 0.27, -0.1))], [0.05, 0.042, 0.032, 0.02, 0.0], HB, sides=6)
for s in (1, -1):
    for f, th, L in [(-0.06, 58, 0.34), (-0.17, 50, 0.3)]:
        p, n = head_pt(f, th, -0.02); p = V(s * p.x, p.y, p.z)
        D = V(s * 0.9, 0.9, 0.6).normalized()
        tube(crest, S_CREST, [tuple(p), tuple(p + D * L * 0.4), tuple(p + D * L * 0.75 + V(0, 0.04, 0)), tuple(p + D * L + V(0, 0.09, -0.03))],
             [0.04, 0.032, 0.02, 0.0], HB, sides=6)
for z, L in [(1.16, 0.3), (0.98, 0.26), (0.8, 0.2)]:  # down the back
    bw = {'chest': 1.0} if z > 0.97 else {'spine': 1.0}
    p = V(0, 0.2 if z > 1 else 0.22, z)
    D = V(0, 1, 0.55).normalized()
    tube(crest, S_CREST, [tuple(p), tuple(p + D * L * 0.45), tuple(p + D * L + V(0, 0.05, -0.02))], [0.04, 0.026, 0.0], bw, sides=6)
crest.build()

# ---- The torso: a pot-bellied loft up the spine, the belly pushed out in front. Stations: height z, half-width rx,
# depth behind the spine rb, depth in front rf, and how far forward the centre sits.
body = Part('Murloc_Body')
TZ = [0.4, 0.47, 0.58, 0.72, 0.87, 1.0, 1.12, 1.22, 1.3]
TRX = [0.1, 0.19, 0.23, 0.25, 0.25, 0.24, 0.22, 0.18, 0.1]
TRB = [0.08, 0.14, 0.16, 0.17, 0.17, 0.17, 0.17, 0.15, 0.08]
TRF = [0.08, 0.16, 0.21, 0.24, 0.24, 0.22, 0.2, 0.16, 0.08]
def tw(z):
    if z < 0.55: return {'hips': 1.0}
    if z < 0.7: return lerp_w({'hips': 1.0}, {'spine': 1.0}, (z - 0.55) / 0.15)
    if z < 0.92: return {'spine': 1.0}
    if z < 1.05: return lerp_w({'spine': 1.0}, {'chest': 1.0}, (z - 0.92) / 0.13)
    return {'chest': 1.0}
bv, bf, buv, bw = [], [], [], []
NB = 16
for i, z in enumerate(TZ):
    for k in range(NB):
        a = 2 * math.pi * k / NB  # (0 = the spine, pi = the belly)
        c, s = math.cos(a), math.sin(a)
        bv.append(V(s * TRX[i], c * (TRB[i] if c > 0 else TRF[i]), z)); bw.append(tw(z))
bv.append(V(0, 0, TZ[0] - 0.03)); bw.append({'hips': 1.0})
bv.append(V(0, 0, TZ[-1] + 0.03)); bw.append({'chest': 1.0})
bb, bt = len(bv) - 2, len(bv) - 1
br = lambda i, k: i * NB + k % NB
def b_uv(i, k): return swatch_uv(S_BODY, k / NB, (TZ[i] - TZ[0]) / (TZ[-1] - TZ[0]))
for k in range(NB):
    for i in range(len(TZ) - 1):
        bf.append((br(i, k), br(i, k + 1), br(i + 1, k + 1), br(i + 1, k)))
        buv.append([b_uv(i, k), b_uv(i, k + 1), b_uv(i + 1, k + 1), b_uv(i + 1, k)])
    bf.append((bb, br(0, k + 1), br(0, k))); buv.append([swatch_uv(S_BODY, 0.5, 0)] * 3)
    bf.append((bt, br(len(TZ) - 1, k), br(len(TZ) - 1, k + 1))); buv.append([swatch_uv(S_BODY, 0.5, 1)] * 3)
body.add(bv, bf, buv, bw)
body.build(smooth=True)

# ---- The arms: long, with heavy muscled shoulders and upper arms and chunky forearms, the body's colour at the shoulder shading to the hands' at the wrist; big webbed
# three-fingered hands with a thumb, claws at the tips.
arms = Part('Murloc_Arm_L')
AX = [0.15, 0.22, 0.29, 0.37, 0.45, 0.52, 0.6, 0.68, 0.74, 0.8]
AR = [0.1, 0.12, 0.118, 0.095, 0.07, 0.075, 0.072, 0.056, 0.045, 0.044]
def aw(x):
    if x < 0.2: return {'chest': 0.6, 'upperarm.l': 0.4}
    if x < 0.4: return {'upperarm.l': 1.0}
    if x < 0.5: return lerp_w({'upperarm.l': 1.0}, {'lowerarm.l': 1.0}, (x - 0.4) / 0.1)
    if x < 0.7: return {'lowerarm.l': 1.0}
    return lerp_w({'lowerarm.l': 1.0}, {'hand.l': 1.0}, min(1, (x - 0.7) / 0.1))
tube(arms, S_ARM, [(arm_x(x), 0.0 + 0.01 * (0.45 - abs(x - 0.45)), 1.107) for x in AX], AR, [aw(x) for x in AX], sides=10)
# the shoulder's muscle: a heavy rounded deltoid over the top of the arm, so the shoulders read broad and strong
ball(arms, S_SKIN, (0.25, 0.01, 1.14), (0.15, 0.13, 0.12), {'chest': 0.4, 'upperarm.l': 0.6}, rings=5, sides=10)
HX = arm_x(WRIST) - WRIST  # (the hand's parts, moved out with the stretched arm)
HAND = {'hand.l': 1.0}
ball(arms, S_HAND, (0.86 + HX, -0.01, 1.1), (0.085, 0.075, 0.035), HAND, rings=4, sides=10)
fingers = [V(1, 0.45, -0.1), V(1, 0.0, -0.12), V(1, -0.45, -0.1)]
for d in fingers:
    d = d.normalized(); p0 = V(0.9 + HX, -0.01, 1.1) + V(0, d.y * 0.04, 0)
    tube(arms, S_HAND, [tuple(p0), tuple(p0 + d * 0.08), tuple(p0 + d * 0.15 + V(0, 0, -0.02))], [0.026, 0.022, 0.016], HAND, sides=6)
    tube(arms, S_CLAW, [tuple(p0 + d * 0.15 + V(0, 0, -0.02)), tuple(p0 + d * 0.19 + V(0, 0, -0.045))], [0.014, 0.0], HAND, sides=5)
p0 = V(0.84 + HX, -0.06, 1.1)  # the thumb, forward
tube(arms, S_HAND, [tuple(p0), tuple(p0 + V(0.04, -0.07, -0.01)), tuple(p0 + V(0.07, -0.12, -0.03))], [0.024, 0.02, 0.014], HAND, sides=6)
for a, b in [(0, 1), (1, 2)]:  # webbing between the fingers, with thickness
    d = (fingers[a] + fingers[b]).normalized()
    blade_geo(arms, S_HAND, (0.88 + HX, -0.01 + d.y * 0.04, 1.1), d, V(-d.y, d.x, 0), 0.12, 0.09, t=0.014, bones=HAND, bend=V(0, 0, -0.03),
              profile=(1.0, 1.0, 0.9, 0.6, 0.0))
arms.build(smooth=True); arms.build(mirror=True, smooth=True)

# ---- The legs: thin, the knees bent forward a touch; long-toed webbed frog's feet.
legs = Part('Murloc_Leg_L')
LP = [(0.17, 0.0, 0.56), (0.17, -0.005, 0.44), (0.17, -0.015, 0.3), (0.171, 0.0, 0.22), (0.171, 0.019, 0.13)]
LR = [0.08, 0.062, 0.048, 0.042, 0.04]
LW = [{'hips': 0.5, 'upperleg.l': 0.5}, {'upperleg.l': 1.0}, {'upperleg.l': 0.5, 'lowerleg.l': 0.5}, {'lowerleg.l': 1.0}, {'lowerleg.l': 0.4, 'foot.l': 0.6}]
tube(legs, S_LEG, LP, LR, LW, sides=8)
FOOT, TOES = {'foot.l': 1.0}, {'toes.l': 1.0}
ball(legs, S_HAND, (0.171, -0.06, 0.06), (0.085, 0.13, 0.055), FOOT, rings=4, sides=10)
toes = [V(0.45, -1, 0), V(0.0, -1, 0), V(-0.45, -1, 0)]
for d in toes:
    d = d.normalized(); p0 = V(0.171, -0.16, 0.035) + V(d.x * 0.03, 0, 0)
    tube(legs, S_HAND, [tuple(p0), tuple(p0 + d * 0.1), tuple(p0 + d * 0.18 + V(0, 0, -0.01))], [0.03, 0.025, 0.018], TOES, sides=6)
    tube(legs, S_CLAW, [tuple(p0 + d * 0.18 + V(0, 0, -0.01)), tuple(p0 + d * 0.22 + V(0, 0, -0.03))], [0.015, 0.0], TOES, sides=5)
for a, b in [(0, 1), (1, 2)]:
    d = (toes[a] + toes[b]).normalized()
    blade_geo(legs, S_HAND, (0.171 + d.x * 0.02, -0.15, 0.03), d, V(-d.y, d.x, 0), 0.15, 0.12, t=0.014, bones=TOES, bend=V(0, 0, 0),
              profile=(1.0, 1.0, 0.9, 0.6, 0.0))
legs.build(smooth=True); legs.build(mirror=True, smooth=True)

# ---- A loincloth of kelp-green rag at the hips? No: murlocs go bare. A short fishing spear instead, built in the
# frame of his right hand's weapon slot (the Rogue's knife points along its +Y): a driftwood shaft bound with cord,
# an iron leaf-shaped head with a barb.
spear = Part('Murloc_Spear')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
PB = {'hand.r': 1.0}
tube(spear, S_WOOD, [hl(0, -0.5, 0), hl(0, -0.1, 0), hl(0, 0.4, 0), hl(0, 0.86, 0)], [0.026, 0.028, 0.026, 0.024], PB, sides=6)
for y0 in (-0.06, 0.8):
    tube(spear, S_WRAP, [hl(0, y0, 0), hl(0, y0 + 0.1, 0)], [0.034, 0.034], PB, sides=6)
F3 = handslot_mw.to_3x3()
blade_geo(spear, S_IRON, hl(0, 0.84, 0), F3 @ V(0, 1, 0), F3 @ V(1, 0, 0), 0.3, 0.11, t=0.035, bones=PB, bend=V(0, 0, 0),
          profile=(0.5, 1.0, 0.85, 0.45, 0.0))
blade_geo(spear, S_IRON, hl(0.03, 0.92, 0), F3 @ V(0.6, -1, 0), F3 @ V(0, 0, 1), 0.08, 0.03, t=0.02, bones=PB, bend=V(0, 0, 0))
blade_geo(spear, S_IRON, hl(-0.03, 0.92, 0), F3 @ V(-0.6, -1, 0), F3 @ V(0, 0, 1), 0.08, 0.03, t=0.02, bones=PB, bend=V(0, 0, 0))
spear.build()

# ---- Hunched far over: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig: only the hunch may be applied)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
def bend(bone, deg):
    """Rotate a bone about the world's X axis (positive leans it forward), set in its own frame."""
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 40); bend('chest', 38); bend('head', -78)
def turn(bone, axis, deg):
    """Rotate a bone about a world axis, set in its own frame."""
    M = rig.data.bones[bone].matrix_local.to_3x3()
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(deg), 3, axis) @ M).to_quaternion()
# The arms hang lower and further forward at rest, so in every clip they dangle long towards the ground.
for side, sg in (('l', 1), ('r', -1)):
    M = rig.data.bones[f'upperarm.{side}'].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(25 * sg), 3, 'Z') @ Matrix.Rotation(math.radians(28 * sg), 3, 'Y')
    rig.pose.bones[f'upperarm.{side}'].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bpy.context.view_layer.update()
mine = lambda: [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Murloc')]
for ob in mine():
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for ob in mine():
    ob.modifiers.new('Armature', 'ARMATURE').object = rig

tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in mine())
print('MURLOC triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/murloc.blend')

# ---- Export: the rig, his meshes and every clip ----
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Murloc'): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/murloc.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('MURLOC exported', f'{OUT}/murloc.glb', os.path.getsize(f'{OUT}/murloc.glb'))
