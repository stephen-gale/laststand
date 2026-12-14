# Builds the Harpy Stormcaller (models/harpycaster source GLB), the harpy's spellcaster, in Blender, headless, on top
# of the Harpy: it opens the harpy.blend that scripts/blender/harpy.py writes (so any rebuild of the Harpy carries
# over: run that first), and keeps its rig, meshes and every clip. Her plumage shifts from teal to storm violet and
# her crimson crest and feather tips to electric cyan; a crown of tall plumes rises straight up over the crest (a
# storm crown, her silhouette at phone distance), a storm charm glows on her breast, and lightning gathers in balls at
# her hands (a second, glowing material). Reference brief: mobs/harpy_caster/reference-brief.md on the models branch.
#
#   python scripts/blender/harpy_caster.py <harpy.blend> <out dir>
#
# Writes <out>/harpycaster.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/harpycaster.blend and
# <out>/harpycaster_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
rig = bpy.data.objects['Harpy_Rig']
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
def V(*a): return Vector(a)
removed = bpy.data.collections['removed-original-parts']
kept = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Harpy') and removed not in o.users_collection]

# ---- The atlas: teal plumage to storm violet, crimson to electric cyan (the skin, gold legs and leather stay) ----
mat = bpy.data.materials['harpy']
tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
W_, H_ = tex.image.size
px = np.array(tex.image.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
rgbv = px[..., :3].reshape(-1, 3)
mx, mn = rgbv.max(1), rgbv.min(1); d = mx - mn + 1e-6
h = np.where(mx == rgbv[:, 0], ((rgbv[:, 1] - rgbv[:, 2]) / d) % 6, np.where(mx == rgbv[:, 1], (rgbv[:, 2] - rgbv[:, 0]) / d + 2, (rgbv[:, 0] - rgbv[:, 1]) / d + 4)) / 6
s = np.where(mx > 0, d / (mx + 1e-6), 0); v = mx.copy()
teal = (h > 150 / 360) & (h < 215 / 360) & (s > 0.2)
indigo = (h >= 215 / 360) & (h < 260 / 360) & (s > 0.2)
red = ((h > 325 / 360) | (h < 22 / 360)) & (s > 0.5)
h = np.where(teal, 272 / 360 + (h - 185 / 360) * 0.4, h)                       # plumage: storm violet
v = np.where(teal, v * 0.82, v)
h = np.where(indigo, 250 / 360, h)                                             # the mane and quills: slate indigo
h = np.where(red, 188 / 360, h)                                                # crest and tips: electric cyan
s = np.where(red, s * 0.75, s); v = np.where(red, np.minimum(1, v * 1.35 + 0.15), v)
hh = (h % 1) * 6; i = np.floor(hh).astype(int) % 6; f = hh - np.floor(hh)
p, q, t = v * (1 - s), v * (1 - s * f), v * (1 - s * (1 - f))
px[..., :3] = np.stack([np.choose(i, [v, q, p, p, t, v]), np.choose(i, [t, v, v, q, p, p]), np.choose(i, [p, p, t, v, v, q])], 1).reshape(H_, W_, 3)
# The crest's ember tips (warm, so left alone above): white-hot, like a spark. (Only on the crest's swatch: the gold
# legs are warm too.)
cu = bpy.data.objects['Harpy_Crest'].data.uv_layers.active.data[0].uv
cr, cc = 3 - int(math.floor(cu.y * 4)), int(math.floor(cu.x * 8)); SH_, SW_ = H_ // 4, W_ // 8
sw = px[(3 - cr) * SH_:(4 - cr) * SH_, cc * SW_:(cc + 1) * SW_]
warm = (sw[..., 0] > sw[..., 2] + 0.15)
sw[warm, :3] = np.array([0.88, 0.98, 1.0], dtype=np.float32)
img = bpy.data.images.new('harpycaster_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/harpycaster_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
mat.name = 'harpycaster'; tex.image = img

# The glow: a second material (its name ends _glow, so the game keeps its light and leaves it out of the hit flash).
glow = bpy.data.materials.new('harpycaster_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.6, 0.95, 1.0, 1)
bsdf.inputs['Emission Color'].default_value = (0.45, 0.9, 1.0, 1)
bsdf.inputs['Emission Strength'].default_value = 3.0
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
W = rig.matrix_world
hlo, hhi = bounds(bpy.data.objects['Harpy_Head'])
blo, bhi = bounds(bpy.data.objects['Harpy_Body'])
# The crest's swatch (now cyan), read off its UVs, so the new plumes match it.
cu = bpy.data.objects['Harpy_Crest'].data.uv_layers.active.data[0].uv
S_CREST = (3 - int(math.floor(cu.y * 4)), int(math.floor(cu.x * 8)))

# The storm crown: tall plumes rising straight up from the crown, fanned a little, the middle ones tallest.
crown = Part('Harpy_StormCrown')
top = hhi.z; cy = (hlo.y + hhi.y) / 2
for k in range(5):
    f = k / 4; a = math.radians(-26 + 52 * f)
    root = V(math.sin(a) * 0.16, cy + 0.02, top - 0.16)
    D = V(math.sin(a) * 0.55, 0.12, 1)
    L = 0.75 + 0.3 * math.cos(a * 2.2)
    blade_geo(crown, S_CREST, tuple(root), D, V(math.cos(a), 0, -math.sin(a)), L, 0.2, t=0.05, bones={'head': 1.0},
              bend=V(math.sin(a) * 0.15, 0.12, 0), profile=(0.45, 0.95, 1.0, 0.7, 0.0))
crown.build()

# The storm charm: a glowing disc on her breast, in a ring of plumes.
chest_z = (W @ bones['chest'].head_local).z + 0.08
charm = Part('Harpy_Charm')
orb(charm, (0, blo.y - 0.02, chest_z), 0.1, {'chest': 1.0})
charm.build(material=glow, smooth=True)
# Lightning gathering at each hand.
for side in ('l', 'r'):
    slot = W @ bones[f'handslot.{side}'].head_local
    ball = Part(f'Harpy_Spark_{side.upper()}'); orb(ball, tuple(slot + V(0, -0.04, 0.02)), 0.11, {f'handslot.{side}': 1.0})
    ball.build(material=glow, smooth=True)

parts = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Harpy') and removed not in o.users_collection]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print('CASTER triangles', tris, 'crest swatch', S_CREST)
rig.data.pose_position = 'POSE'  # (the clips export from the posed rig)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/harpycaster.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/harpycaster.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('CASTER exported', f'{OUT}/harpycaster.glb', os.path.getsize(f'{OUT}/harpycaster.glb'))
