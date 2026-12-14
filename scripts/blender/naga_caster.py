# Builds the Naga caster (models/nagacaster source GLB) in Blender, headless, on top of the Naga: it opens the
# naga.blend that scripts/blender/naga.py writes (so any rebuild of the Naga carries over: run that first), and keeps
# its rig, tail bones, meshes and every clip. The trident is set aside; in its place a driftwood-and-coral staff
# cradling a glowing sea-orb, a second orb of water held in the off hand, a tall fanned fin hood behind the head (a
# sea-witch's silhouette at phone distance), and a skirt of kelp strands over the tail. The atlas is shifted towards
# the caster's palette (gold and orange go violet, green goes sea-blue), new parts painted on swatches nothing else
# uses (found from the UVs, so it doesn't depend on the Naga's layout), and the orbs get a second, glowing material.
# The tail's sway is keyed into the cast clip too.
#
#   python scripts/blender/naga_caster.py <naga.blend> <out dir>
#
# Writes <out>/nagacaster.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/nagacaster.blend and
# <out>/nagacaster_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os, colorsys
import numpy as np
from mathutils import Vector, Quaternion, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
ADV = args[2] if len(args) > 2 else '/tmp/kk/adv'   # KayKit Adventurers (her face is the Rogue's)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['Naga_Rig']
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
def V(*a): return Vector(a)

# ---- Set the trident aside (and keep the sword's place in the hand: the staff is built along it) ----
removed = bpy.data.collections['removed-original-parts']
# (worked out from the bone, not read off the hidden sword: a hidden object's matrix isn't kept up to date)
sw_ob = bpy.data.objects['2H_Sword']; sb = rig.data.bones[sw_ob.parent_bone]
sword_mw = rig.matrix_world @ sb.matrix_local @ Matrix.Translation((0, sb.length, 0)) @ sw_ob.matrix_parent_inverse @ sw_ob.matrix_basis
tri = bpy.data.objects['Naga_Trident']
for c in tri.users_collection: c.objects.unlink(tri)
removed.objects.link(tri); tri.hide_render = tri.hide_viewport = True
# ---- Her face: the sea witches are sirens, so the Naga's reptile head is set aside for the Rogue's (a woman's face
# and hair), carried over from the Rogue's head bone onto the Naga's (hunched) one and given the shared grounded head.
for nm in ('Naga_Head', 'Naga_Face', 'Naga_Crest'):
    o = bpy.data.objects[nm]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=next(os.path.join(d, 'Rogue.glb') for d, _, fs in os.walk(ADV) if 'Rogue.glb' in fs))
imported = [o for o in bpy.data.objects if o not in before]
r_rig = next(o for o in imported if o.type == 'ARMATURE')
r_head = next(o for o in imported if o.name.startswith('Rogue_Head'))
bpy.context.view_layer.update()
M = rig.matrix_world @ rig.data.bones['head'].matrix_local @ (r_rig.matrix_world @ r_rig.data.bones['head'].matrix_local).inverted()
me = r_head.data.copy(); me.name = 'Naga_SirenHead'
me.transform(M @ r_head.matrix_world)
me.materials.clear(); me.materials.append(bpy.data.materials['naga'])
siren = bpy.data.objects.new('Naga_SirenHead', me)
bpy.context.scene.collection.objects.link(siren)
siren.parent = rig
siren.vertex_groups.clear()
siren.vertex_groups.new(name='head').add(list(range(len(me.vertices))), 1.0, 'REPLACE')
siren.modifiers.new('Armature', 'ARMATURE').object = rig
for o in imported:
    if o.type == 'MESH' and o.data.users == 1: bpy.data.meshes.remove(o.data)
    elif o.name in bpy.data.objects: bpy.data.objects.remove(o)
for a in [a for a in bpy.data.actions if a.users == 0]: bpy.data.actions.remove(a)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from head import ground_head
ground_head(rig, [siren])
# A slimmer, narrower-waisted torso than the warrior's.
for v_ in bpy.data.objects['Naga_Body'].data.vertices: v_.co.x *= 0.9; v_.co.y *= 0.92
bpy.context.view_layer.update()
kept = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and removed not in o.users_collection]

# ---- The atlas: shifted to the caster's palette, then her own swatches painted where nothing else is ----
mat = bpy.data.materials['naga']
tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
src_img = tex.image
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

used = set()
for o in kept:
    uv = o.data.uv_layers.active
    if not uv: continue
    for l in uv.data:
        u, v = l.uv
        used.add((min(3, max(0, 3 - int(math.floor(v * 4)))), min(7, max(0, int(math.floor(u * 8))))))
free = [(r, c) for r in (3, 2, 1, 0) for c in range(7, -1, -1) if (r, c) not in used]
print('CASTER free swatches', free)
assert len(free) >= 3, 'no room in the atlas for the caster swatches'
S_HOOD, S_KELP, S_WOOD = free[0], free[1], free[2]

# The tail's own swatches keep their colours (its belly stays the Naga's).
tail_cells = set()
for o in kept:
    if 'Tail' not in o.name or not o.data.uv_layers.active: continue
    for l in o.data.uv_layers.active.data:
        u, v = l.uv
        tail_cells.add((min(3, max(0, 3 - int(math.floor(v * 4)))), min(7, max(0, int(math.floor(u * 8))))))
keep_px = {rc: px[rect(*rc)].copy() for rc in tail_cells}
# Hue shift, done on the whole atlas (so it holds whatever the Naga's swatches are): warm golds and oranges become
# violet and magenta (her arcane accent), greens and teals go a little bluer (deep-sea scales).
rgbv = px[..., :3].reshape(-1, 3)
mx, mn = rgbv.max(1), rgbv.min(1); d = mx - mn + 1e-6
h = np.where(mx == rgbv[:, 0], ((rgbv[:, 1] - rgbv[:, 2]) / d) % 6, np.where(mx == rgbv[:, 1], (rgbv[:, 2] - rgbv[:, 0]) / d + 2, (rgbv[:, 0] - rgbv[:, 1]) / d + 4)) / 6
s = np.where(mx > 0, d / (mx + 1e-6), 0); v = mx
warm = (h > 15 / 360) & (h < 70 / 360) & (s > 0.42)  # (not the pale belly plates)
green = (h >= 70 / 360) & (h < 200 / 360) & (s > 0.15)
h = np.where(warm, 290 / 360 + (h - 40 / 360) * 0.5, h)
h = np.where(green, h + (200 / 360 - h) * 0.45, h)
s = np.where(warm, np.minimum(1, s * 1.05), s)
hh = (h % 1) * 6; i = np.floor(hh).astype(int) % 6; f = hh - np.floor(hh)
p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
out = np.stack([np.choose(i, [v, q, p, p, t, v]), np.choose(i, [t, v, v, q, p, p]), np.choose(i, [p, p, t, v, v, q])], 1)
px[..., :3] = out.reshape(H_, W_, 3)
for rc, k in keep_px.items(): px[rect(*rc)] = k
# Her hair (the Rogue's hair swatch) goes the hood's deep violet, so the head reads apart from the skin.
hy, hx = rect(0, 1); lum = px[hy, hx, :3].mean(-1, keepdims=True)
px[hy, hx, :3] = np.clip(np.array([0.28, 0.1, 0.5], dtype=np.float32) * (0.55 + 1.3 * lum), 0, 1)

rng = np.random.default_rng(23)
def blotch(h, w, cells=(6, 12), amt=0.06):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; dd = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + dd * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

V_D, V_M, V_L, CYAN, PEARL = rgb(48, 18, 86), rgb(140, 52, 170), rgb(240, 140, 220), rgb(120, 240, 255), rgb(236, 240, 246)
yv = np.linspace(0, 1, SH)[:, None]; xu = np.linspace(0, 1, SW)[None, :]
dd = np.abs(xu - 0.5) * 2
# The hood's fins: violet membrane brightening to a pink edge, a dark spine, rays, and a row of pale-cyan eye-spots
# near the top (painted, not glowing) that read as a sea-witch's markings.
ys, xs = rect(*S_HOOD)
k = ss(0, 0.7, yv)[..., None]
col = V_D[None, None] * (1 - k) + V_M[None, None] * k
col = col * (1 - ss(0.75, 0.92, yv))[..., None] + V_L[None, None] * ss(0.75, 0.92, yv)[..., None]
col = col * (1 - 0.35 * ss(0.55, 1, dd))[..., None] * (1 - 0.12 * (0.5 + 0.5 * np.sin(2 * np.pi * dd * 4)))[..., None]
spot = 1 - ss(0.05, 0.09, np.sqrt(((xu - 0.5) * 1.0) ** 2 + ((yv - 0.66) * 0.5) ** 2))
col = col * (1 - spot[..., None]) + CYAN[None, None] * spot[..., None]
spine = (1 - ss(0.03, 0.07, dd)) * (1 - ss(0.85, 0.97, yv))
col = col * (1 - 0.8 * spine[..., None]) + (V_D * 0.6)[None, None] * 0.8 * spine[..., None]
col = col * blotch(SH, SW)[..., None] * (0.6 + 0.4 * ss(0, 0.3, yv))[..., None]
px[ys, xs, :3] = np.clip(col, 0, 1)
# Kelp: dark olive-green blades with a paler midrib and ragged light edges.
ys, xs = rect(*S_KELP)
k = ss(0, 1, yv)[..., None]
col = rgb(20, 44, 30)[None, None] * (1 - k) + rgb(80, 120, 60)[None, None] * k
col = col + 0.12 * (1 - ss(0.03, 0.08, dd))[..., None] + 0.1 * ss(0.8, 0.95, dd)[..., None]
px[ys, xs, :3] = np.clip(col * blotch(SH, SW, amt=0.1)[..., None], 0, 1)
# Driftwood bleached pale, banded with pearl-white coral.
ys, xs = rect(*S_WOOD)
grain = 0.88 + 0.12 * np.sin(2 * np.pi * (xu * 3 + yv * 0.5 + 0.2 * np.sin(yv * 25)))
col = rgb(150, 128, 104)[None, None] * grain[..., None]
band = (yv * 6) % 1
ring = (ss(0.0, 0.06, band) * (1 - ss(0.2, 0.26, band)))[..., None]
col = col * (1 - ring) + PEARL[None, None] * ring
col = col * (0.75 + 0.25 * np.cos((xu - 0.3) * np.pi * 2))[..., None]
px[ys, xs, :3] = np.clip(col * blotch(SH, SW)[..., None], 0, 1)

img = bpy.data.images.new('nagacaster_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/nagacaster_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
mat.name = 'nagacaster'; tex.image = img

# The glow: a second material (its name ends _glow, so the game keeps its light and leaves it out of the hit flash).
glow = bpy.data.materials.new('nagacaster_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.45, 0.95, 1.0, 1)
bsdf.inputs['Emission Color'].default_value = (0.35, 0.9, 1.0, 1)
bsdf.inputs['Emission Strength'].default_value = 2.5
bsdf.inputs['Roughness'].default_value = 0.2

# ---- New parts ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.08 + 0.84 * u) / 8, (3 - r + 0.04 + 0.92 * v) / 4)

class Part:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += w if isinstance(w, list) else [w] * len(verts)
    def build(self, material=None, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(material or mat)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob

def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness: a diamond section at stations down its length, narrowing to a point."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
    for i, s_ in enumerate(st):
        C = V(*root) + D * (L * s_) + bend * (L * s_ * s_)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s_)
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

def tube(part, sw, pts, radii, bones, sides=8):
    """A tapered tube through `pts` (the last radius may be 0: a point)."""
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d_ = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d_.cross(V(0, 0, 1)) if abs(d_.z) < 0.9 else d_.cross(V(1, 0, 0)); a.normalize(); b = d_.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = i / (n - 1), (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q_ = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q_[2] == q_[3]: faces.append(q_[:3]); fuv.append(uq[:3])
            else: faces.append(q_); fuv.append(uq)
    if radii[0] > 0:
        faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, 0)] * sides)
    part.add(verts, faces, fuv, bones)

def orb(part, centre, r, bones):
    """A low-poly ball (for the glowing orbs)."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    vs = [tuple(V(*centre) + v.co) for v in bm.verts]
    fs = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    part.add(vs, fs, [[(0.5, 0.5)] * len(f) for f in fs], bones)

def bounds(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    vs = [o.matrix_world @ x.co for x in m.vertices]; e.to_mesh_clear()
    return V(*(min(v[i] for v in vs) for i in range(3))), V(*(max(v[i] for v in vs) for i in range(3)))

bones = rig.data.bones
CHEST_TOP = (rig.matrix_world @ bones['chest'].tail_local).z
HIPS = (rig.matrix_world @ bones['hips'].head_local).z
hlo, hhi = bounds(bpy.data.objects['Naga_SirenHead'])
blo, bhi = bounds(bpy.data.objects['Naga_Body'])

# The staff, along the sword's blade (its local Z) in his right hand: a pale driftwood shaft, three coral prongs
# curling up round the orb at its head.
staff = Part('Naga_Staff')
def tl(*p): return tuple(sword_mw @ V(*p))
HB = {'handslot.r': 1.0}
tube(staff, S_WOOD, [tl(0, 0, -0.6), tl(0.02, 0, 0.2), tl(-0.02, 0, 0.9), tl(0, 0, 1.45)], [0.035, 0.045, 0.045, 0.05], HB, sides=6)
for a in (0, 2.1, 4.2):
    ca, sa = math.cos(a), math.sin(a)
    pts = [tl(0, 0, 1.42), tl(0.12 * ca, 0.12 * sa, 1.55), tl(0.2 * ca, 0.2 * sa, 1.75), tl(0.14 * ca, 0.14 * sa, 1.95), tl(0.04 * ca, 0.04 * sa, 2.02)]
    tube(staff, S_WOOD, pts, [0.045, 0.04, 0.035, 0.025, 0.0], HB, sides=5)
staff.build()
staff_orb = Part('Naga_StaffOrb'); orb(staff_orb, tl(0, 0, 1.75), 0.16, HB); staff_orb.build(material=glow, smooth=True)
# A ball of water held up in the off hand, just off the palm.
slot_l = rig.matrix_world @ bones['handslot.l'].head_local
hand_orb = Part('Naga_HandOrb'); orb(hand_orb, tuple(slot_l + V(0.05, -0.08, 0.06)), 0.1, {'handslot.l': 1.0}); hand_orb.build(material=glow, smooth=True)

# The hood: a fan of tall fins rising from her shoulders behind the head and flaring past it on both sides.
hood = Part('Naga_Hood')
head_w = (hhi.x - hlo.x) / 2; head_top = hhi.z; back_y = max(0.05, bhi.y * 0.55)
N_FIN = 7
for i in range(N_FIN):
    f = i / (N_FIN - 1); a = math.radians(-62 + 124 * f)           # across the fan, from her right to her left
    root = V(math.sin(a) * 0.22, back_y + 0.05, CHEST_TOP - 0.1)
    D = V(math.sin(a) * 1.15, 0.28, math.cos(a) * 1.0 + 0.15)
    L = (head_top - root.z + 0.1) * (0.6 + 0.35 * math.cos(a * 0.9))
    blade_geo(hood, S_HOOD, tuple(root), D, V(math.cos(a), 0, -math.sin(a)), L, 0.34, t=0.06, bones={'chest': 1.0},
              bend=V(0, -0.22, 0), profile=(0.6, 1.0, 1.0, 0.8, 0.0))
hood.build()

# (No kelp skirt: the sea witches go bare-tailed below a scaled bodice.)

# ---- The tail's sway, keyed into the cast clip too (the Naga's script keys the others) ----
NB = len([b for b in bones if b.name.startswith('tail_')])
if NB:
    rig.data.pose_position = 'POSE'
    act = bpy.data.actions['Spellcast_Shoot']
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range; n = max(4, int(round((f1 - f0) / 2)))
    for k in range(n + 1):
        fr = f0 + (f1 - f0) * k / n; t_ = k / n
        for i in range(NB):
            ax = (bones[f'tail_{i}'].matrix_local.to_3x3().inverted() @ V(0, 0, 1)).normalized()
            pb = rig.pose.bones[f'tail_{i}']; pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion(ax, 0.14 * (0.3 + 0.12 * i) * math.sin(2 * math.pi * t_ - i * 0.6) * math.sin(math.pi * t_))
            pb.keyframe_insert('rotation_quaternion', frame=fr)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Naga') and removed not in o.users_collection]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print('CASTER triangles', tris, 'swatches hood/kelp/wood', S_HOOD, S_KELP, S_WOOD)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/nagacaster.blend')

bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/nagacaster.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('CASTER exported', f'{OUT}/nagacaster.glb', os.path.getsize(f'{OUT}/nagacaster.glb'))
