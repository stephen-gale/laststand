# Shared pieces for the night elves (scripts/blender/nightelf.py, the Nightwood Sentinel on KayKit's Rogue, and
# scripts/blender/nightelf_druid.py, the Nightwood Fangcaller on KayKit's Knight): loading a KayKit character with its
# leftover clip cleared, setting parts aside, swatch painting on the 8 x 4 atlas, low-poly part builders weighted to
# the rig's bones, the long swept elf ears, and the export.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector

def V(*a): return Vector(a)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)

def load(src, rig_name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    rig = bpy.data.objects['Rig']; rig.name = rig_name
    if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        pb.custom_shape = None
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    return rig

def set_aside(names):
    removed = bpy.data.collections.get('removed-original-parts')
    if not removed:
        removed = bpy.data.collections.new('removed-original-parts')
        bpy.context.scene.collection.children.link(removed)
    for n in names:
        o = bpy.data.objects[n]
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o)
        o.hide_render = o.hide_viewport = True
    removed.hide_render = removed.hide_viewport = True

class Atlas:
    """The KayKit atlas (8 x 4 swatches, row 0 at the top), repainted in numpy."""
    def __init__(self, img_name, seed=3):
        src = bpy.data.images[img_name]
        self.W, self.H = src.size
        self.px = np.array(src.pixels[:], dtype=np.float32).reshape(self.H, self.W, 4)
        self.SW, self.SH = self.W // 8, self.H // 4
        self.rng = np.random.default_rng(seed)
    def rect(self, r, c):
        y0 = (3 - r) * self.SH
        return slice(y0, y0 + self.SH), slice(c * self.SW, (c + 1) * self.SW)
    def grid(self):
        return np.linspace(0, 1, self.SH)[:, None], np.linspace(0, 1, self.SW)[None, :]
    def blotch(self, cells=(6, 12), amt=0.06):
        """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance)."""
        h, w = self.SH, self.SW
        g = self.rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
        yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
        y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
        fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
        fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
        n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
        return 1 + (n - 0.5) * 2 * amt
    def recolour(self, rc, dark, light, mottle=0.04):
        """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
        ys, xs = self.rect(*rc)
        s = self.px[ys, xs, :3]
        lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
        t = ((lum - lum.min()) / max(1e-4, lum.max() - lum.min()))[..., None]
        self.px[ys, xs, :3] = np.clip((dark[None, None] * (1 - t) + light[None, None] * t) * self.blotch(amt=mottle)[..., None], 0, 1)
    def put(self, rc, col):
        ys, xs = self.rect(*rc)
        self.px[ys, xs, :3] = np.clip(np.broadcast_to(col, (self.SH, self.SW, 3)), 0, 1)
    def metal(self, rc, dark, light, rim=0.35, bands=0):
        """Polished plate: dark at the edges (painted occlusion), a bright highlight band down one side, an edge glint."""
        v, u = self.grid()
        d = np.abs(u - 0.5) * 2
        col = dark[None, None] * (1 - ss(0.0, 0.9, v)[..., None]) + light[None, None] * ss(0.0, 0.9, v)[..., None]
        col = col * (1 - 0.35 * ss(0.6, 1, d))[..., None]
        col = col + rim * (np.exp(-((u - 0.3) / 0.06) ** 2))[..., None]
        if bands: col = col * (0.85 + 0.15 * ss(0.15, 0.3, (v * bands) % 1))[..., None]
        self.put(rc, col * self.blotch(amt=0.03)[..., None])
    def save(self, name, path, mat):
        img = bpy.data.images.new(name, self.W, self.H)
        img.pixels[:] = self.px.ravel()
        img.filepath_raw = path; img.file_format = 'PNG'; img.save()
        for n in mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE': n.image = img
        img.pack()
        return img

def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.08 + 0.84 * u) / 8, (3 - r + 0.04 + 0.92 * v) / 4)

class Part:
    """A new low-poly part: faces with swatch UVs, every vertex weighted to the rig's bones."""
    def __init__(self, name, rig, mat):
        self.name, self.rig, self.mat = name, rig, mat
        self.verts, self.faces, self.uvs, self.weights = [], [], [], []
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += ([w] * len(verts)) if isinstance(w, dict) else w
    def build(self, mirror=False, mats=None):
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
        ob.parent = self.rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                b = (b[:-2] + '.r' if b.endswith('.l') else b) if mirror else b
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = self.rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        return ob

def blade(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0), stations=(0, 0.18, 0.48, 0.8)):
    """A leaf or blade with thickness: a diamond section at stations down its length, narrowing to a point; `bend`
    curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = list(stations)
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

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, flat=1.0, up=None):
    """A tapered tube through `pts` (a radius of 0 is a point); `flat` squashes its section (along `up`)."""
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        ref = up if up is not None else (V(0, 0, 1) if abs(d.z) < 0.9 else V(1, 0, 0))
        a = d.cross(ref); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang) * flat) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            elif q[0] == q[1]: faces.append((q[0], q[2], q[3])); fuv.append([uq[0], uq[2], uq[3]])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if radii[-1] > 0: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, bones)

def shell(part, sw, centre, radii, bones, lat=(0, 90), lon=(0, 360), seg=(5, 12), thick=0.03, rot=None):
    """A part of an ellipsoid's surface (latitudes and longitudes in degrees; lat 90 is the top), given thickness:
    domes for pauldrons, curved plates for a breastplate. `rot` (a Matrix) turns it about its centre."""
    C = V(*centre); n_la, n_lo = seg
    def pt(la, lo, grow):
        la, lo = math.radians(la), math.radians(lo)
        p = V(math.cos(la) * math.cos(lo) * (radii[0] + grow), math.cos(la) * math.sin(lo) * (radii[1] + grow), math.sin(la) * (radii[2] + grow))
        return C + (rot @ p if rot is not None else p)
    verts, faces, fuv = [], [], []
    for layer, grow in enumerate((thick, 0)):
        for i in range(n_la + 1):
            for j in range(n_lo + 1):
                verts.append(pt(lat[0] + (lat[1] - lat[0]) * i / n_la, lon[0] + (lon[1] - lon[0]) * j / n_lo, grow))
    row = n_lo + 1; off = (n_la + 1) * row
    for i in range(n_la):
        for j in range(n_lo):
            a, b, c, d = i * row + j, i * row + j + 1, (i + 1) * row + j + 1, (i + 1) * row + j
            uv = [swatch_uv(sw, j / n_lo, i / n_la), swatch_uv(sw, (j + 1) / n_lo, i / n_la), swatch_uv(sw, (j + 1) / n_lo, (i + 1) / n_la), swatch_uv(sw, j / n_lo, (i + 1) / n_la)]
            faces.append((a, b, c, d)); fuv.append(uv)
            faces.append((off + d, off + c, off + b, off + a)); fuv.append(list(reversed(uv)))
    # the rims (thickness)
    edge = lambda idx: [swatch_uv(sw, 0.05, 0.05)] * 4
    for i in range(n_la):
        for j in (0, n_lo):
            a, d = i * row + j, (i + 1) * row + j
            faces.append((a, d, off + d, off + a)); fuv.append(edge(0))
    for j in range(n_lo):
        for i in (0, n_la):
            a, b = i * row + j, i * row + j + 1
            faces.append((a, b, off + b, off + a)); fuv.append(edge(0))
    part.add(verts, faces, fuv, bones)

def ear(part, sw, root, side, length=0.62, width=0.24, up=0.55, back=0.55, bones=None):
    """The long swept elf ear: a thick leaf from the side of the head, out, up and back, its tip a fine point,
    its inner face cupped (painted darker in the swatch's middle)."""
    D = V(side * 1.0, back, up)
    blade(part, sw, root, D, V(0, 0, 1).cross(D) * side * -1 + V(0, 0.2, 0), length, width, t=0.07,
          bend=V(side * -0.04, 0.12, 0.10), bones=bones or {'head': 1.0}, profile=(0.75, 1.0, 0.8, 0.45, 0.0), stations=(0, 0.2, 0.5, 0.8))

def glow_material(name, colour, strength=2.5):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Emission Color'].default_value = (*colour, 1)
    b.inputs['Emission Strength'].default_value = strength
    return m

def tris(prefix):
    return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects
               if o.type == 'MESH' and o.name.startswith(prefix) and not o.hide_render)

def export(rig, prefix, out, name):
    rig.data.pose_position = 'POSE'  # (the clips export from the posed rig)
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{name}.blend')
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(prefix) and not o.hide_render: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print(name.upper(), 'exported', f'{out}/{name}.glb', os.path.getsize(f'{out}/{name}.glb'), 'triangles', tris(prefix))
