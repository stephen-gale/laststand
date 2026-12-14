# Shared helpers for the insect build scripts (silithid.py, silithid_wasp.py): the atlas painter, and the part
# builders on a rig whose armature object may be scaled and turned (Quaternius's Easy Enemy rigs: parts are built in
# world space, Z up, facing -Y, and parented with the rig's inverse). Lifted from scorpid.py's helpers.
#
#   import bugkit as K
#   K.setup(rig, material)   # once; K.px is the 1024 px atlas (8 x 4 swatches) to paint into
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Quaternion

rig = mat = None
W_ = H_ = 1024
SW, SH = W_ // 8, H_ // 4
px = np.zeros((H_, W_, 4), dtype=np.float32); px[..., 3] = 1
rng = np.random.default_rng(7)


def setup(rig_, material):
    global rig, mat
    rig, mat = rig_, material


def V(*a): return Vector(a)


# ---- The atlas: 8 x 4 swatches (128 x 256 px each); (r, c) with r = 0 the top row ----
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t


def blotch(cells=(6, 12), amt=0.06):
    """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance), (SH, SW, 1)."""
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], SH); xi = np.linspace(0, cells[0], SW)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return (1 + (n - 0.5) * 2 * amt)[..., None]


def spots(u, v, n, rmin, rmax, aspect=0.5, seed=3, umin=0.0, umax=1.0):
    """A mask of soft round spots (a swatch is twice as tall as wide: aspect squashes v so spots stay round)."""
    g = np.random.default_rng(seed)
    m = np.zeros(u.shape, dtype=np.float32)
    for _ in range(n):
        cu, cv, r = umin + g.random() * (umax - umin), g.random(), rmin + g.random() * (rmax - rmin)
        d = np.sqrt((u - cu) ** 2 + ((v - cv) * aspect) ** 2) / r
        m = np.maximum(m, ss(1.0, 0.72, d))
    return m


def tiger(u, v, n=7, width=0.05, wob=0.06, seed=11, phase=0.0):
    """Tiger stripes: jagged dark bands across v, each tapering to a point toward the belly (u near 0 or 1),
    the old world's silithid markings. Returns a 0..1 mask."""
    g = np.random.default_rng(seed)
    m = np.zeros(u.shape, dtype=np.float32)
    top = 1 - np.abs(u - 0.5) * 2
    for k in range(n):
        v0 = (k + 0.5 + phase) / n + (g.random() - 0.5) * 0.04
        w = width * (0.7 + 0.6 * g.random())
        # (the band bends back toward its tips and wobbles; narrows as it goes down the flank)
        centre = v0 + (1 - top) * wob * 1.6 + np.sin(u * 23 + k * 1.7) * wob * 0.25
        half = w * ss(0.05, 0.55, top)
        m = np.maximum(m, ss(1.0, 0.6, np.abs(v - centre) / np.maximum(half, 1e-4)))
    return m


def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)


def save_png(name, path):
    im = bpy.data.images.new(name, W_, H_); im.pixels[:] = px.ravel()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im


def material(name, img, rough=0.45):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    tex = m.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img
    m.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = 0.0
    return m


def glow(name, colour, strength=0.8):
    g = bpy.data.materials.new(name); g.use_nodes = True
    gb = g.node_tree.nodes['Principled BSDF']
    gb.inputs['Base Color'].default_value = (*colour, 1)
    gb.inputs['Emission Color'].default_value = (*colour, 1)
    gb.inputs['Emission Strength'].default_value = strength
    gb.inputs['Roughness'].default_value = 0.3
    return g


# ---- Geometry ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)


class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += list(w) if isinstance(w, list) else [w] * len(verts)
    def build(self, subdiv=1):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat or mat)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                if x <= 0: continue
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        if subdiv:
            bpy.context.view_layer.objects.active = ob; ob.select_set(True)
            m = ob.modifiers.new('Sub', 'SUBSURF'); m.levels = subdiv; m.render_levels = subdiv; m.uv_smooth = 'PRESERVE_BOUNDARIES'
            bpy.ops.object.modifier_apply(modifier='Sub'); ob.select_set(False)
        ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted()  # (the parts are built in world space)
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        return ob


def lerp_w(a, b, t):
    t = min(1, max(0, t))
    return {k: a.get(k, 0) * (1 - t) + b.get(k, 0) * t for k in set(a) | set(b)}


def sweep(part, sw, pts, rx, rup, rdn, bones, up=V(0, 0, 1), sides=12, v0=0.0, v1=1.0, cap=True, ups=None):
    """A body swept along `pts`: at each an oval ring, rx wide (sideways), rup above and rdn below (`up`, or ups[i],
    sets which way is above). An r of 0 closes the end to a point. UVs: u round from the belly (0) over the top (0.5),
    v along. `bones`: one {bone: weight} for all, or one per point, or a function of t along."""
    verts, faces, fuv, rings, wts = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        p = V(*pts[i])
        d = (V(*pts[min(i + 1, n - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        U = ups[i] if ups else up
        Uo = (U - d * U.dot(d)).normalized(); S = d.cross(Uo)
        w = bones(i / (n - 1)) if callable(bones) else (bones[i] if isinstance(bones, list) else bones)
        if rx[i] == 0 and rup[i] == 0:
            verts.append(p); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides  # 0 at the belly, pi at the top
            s, cs = math.sin(ang), -math.cos(ang)
            rz = rup[i] if cs > 0 else rdn[i]
            verts.append(p + S * (rx[i] * s) + Uo * (rz * cs)); wts.append(w); ring.append(len(verts) - 1)
        rings.append(ring)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            elif q[0] == q[1]: faces.append((q[0], q[2], q[3])); fuv.append([uq[0], uq[2], uq[3]])
            else: faces.append(q); fuv.append(uq)
    if cap and rings[0][0] != rings[0][1]: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if cap and rings[-1][0] != rings[-1][1]: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, wts)


def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, up=V(0, 0, 1)):
    sweep(part, sw, pts, radii, radii, radii, bones, up=up, sides=sides, v0=v0, v1=v1)


def ball(part, sw, c, r, bones, rings=5, sides=8):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [c + V(0, 0, r.z)], [], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    uv = lambda i: swatch_uv(sw, 0.5 + 0.4 * (verts[i] - c).x / r.x, 0.5 + 0.4 * (verts[i] - c).z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        for f in [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))] + \
                 [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]:
            faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)


def spike(part, sw, root, D, L, r, bones, bend=V(0, 0, 0), sides=6):
    """A thick horn: a cone of rings from `root` along D, curving by `bend`, to a point."""
    D = D.normalized(); pts, rad = [], []
    for s, k in ((0, 1.0), (0.3, 0.8), (0.6, 0.5), (0.85, 0.25), (1.0, 0)):
        pts.append(V(*root) + D * (L * s) + bend * (L * s * s)); rad.append(r * k)
    tube(part, sw, pts, rad, bones, sides=sides, up=V(0, 1, 0) if abs(D.z) > 0.7 else V(0, 0, 1))


def leaf(part, sw, a, b, broad, thick, bones, plane_up, profile=(0.45, 0.85, 1.0, 0.9, 0.62, 0.0), v0=0.0, v1=1.0,
         bulge=0.0, sides=6, tip=None):
    """A leaf-shaped chitin plate from a to b (the old world's silithid leg segment): `broad` across in the plane
    of `plane_up` (perpendicular to a->b), `thick` through it, widest a third along, closing to a point at b
    (or to `tip`, a point past b). `bulge` pushes its middle out along plane_up (a curve, like a scythe)."""
    a, b = V(*a), V(*b); d = b - a
    U = (plane_up - d.normalized() * plane_up.dot(d.normalized())).normalized()
    n = len(profile); pts = []
    for i in range(n):
        t = i / (n - 1)
        pts.append(a + d * t + U * (bulge * math.sin(math.pi * t)))
    if tip is not None: pts[-1] = V(*tip)
    rx = [thick * p for p in profile]; ru = [broad * p for p in profile]
    sweep(part, sw, pts, rx, ru, ru, bones, up=U, sides=sides, v0=v0, v1=v1)
    return pts, U
