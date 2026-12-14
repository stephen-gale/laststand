# Shared helpers for the gnolls' build scripts (gnoll.py, gnoll_mystic.py, gnoll_brute.py): the atlas painter and the
# low-poly part builders (tubes, balls, blades with thickness, slabs), each part weighted to the rig's bones.
#
#   import gnollkit as K
#   K.setup(rig, image, material)    # once, with the rig and the atlas being painted
import bpy, bmesh, math
import numpy as np
from mathutils import Vector

rig = img = mat = px = None
W_ = H_ = SW = SH = 0
rng = np.random.default_rng(23)


def setup(rig_, image, material):
    global rig, img, mat, px, W_, H_, SW, SH
    rig, img, mat = rig_, image, material
    W_, H_ = image.size
    px = np.array(image.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom)
    SW, SH = W_ // 8, H_ // 4
    return px


def save(name, path):
    im = bpy.data.images.new(name, W_, H_)
    im.pixels[:] = px.ravel()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save()
    return im


# ---- The atlas: 8 x 4 swatches; (r, c) with r = 0 the top row ----
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t


def blotch(h, w, cells=(6, 12), amt=0.06):
    """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance)."""
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return (1 + (n - 0.5) * 2 * amt)[..., None]


def spots(n=16, r=(0.07, 0.11), seed=5, aspect=2.0):
    """A hyena's spots: soft-edged dark blobs scattered over a swatch (u across, v up; a swatch is twice as tall as
    wide, so they're drawn round on it). Returns a 0..1 mask (SH, SW, 1)."""
    g = np.random.default_rng(seed)
    v = np.linspace(0, 1, SH)[:, None]; u = np.linspace(0, 1, SW)[None, :]
    m = np.zeros((SH, SW), dtype=np.float32)
    for _ in range(n):
        cu, cv, rr = g.random(), g.random(), g.uniform(*r)
        for du in (-1, 0, 1):  # (wrapping across u, as the swatch wraps round a body)
            d = np.hypot((u - cu - du), (v - cv) * aspect) / rr
            m = np.maximum(m, 1 - ss(0.6, 1.0, d))
    return m[..., None]


def recolour(r, c, dark, light, mottle=0.0):
    """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
    ys, xs = rect(r, c)
    s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    col = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
    if mottle: col = col * blotch(SH, SW, amt=mottle)
    px[ys, xs, :3] = np.clip(col, 0, 1)


def paint(sw, fn):
    """Paint a swatch from fn(u, v) -> colour, u across (0..1), v up it (0 at the bottom)."""
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)


def move_faces(ob, pick):
    """pick(bone) -> swatch or None; each face moves (its UVs shifted whole) onto the swatch for its main bone."""
    me = ob.data; uv = me.uv_layers.active.data
    names = {g.index: g.name for g in ob.vertex_groups}
    for p in me.polygons:
        tot = {}
        for vi in p.vertices:
            for g in me.vertices[vi].groups: tot[names[g.group]] = tot.get(names[g.group], 0) + g.weight
        if not tot: continue
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        to = pick(max(tot, key=tot.get), (r, c))
        if not to: continue
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4


def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)


# ---- Parts: new low-poly pieces, weighted to the rig's bones ----
def V(*a): return Vector(a)


class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material

    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs one (u, v) per face corner; w a {bone: weight} for all, or a list (one per vertex)."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += list(w) if isinstance(w, list) else [w] * len(verts)

    def build(self, mirror=False, smooth=False, carry=False):
        """carry: the part was designed in the upright T-pose; each vertex is carried by its main bone to where the
        hunch put it (see up())."""
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        if carry:
            mb = lambda w: max(w, key=w.get)
            fl = lambda b: (b[:-2] + '.r' if b.endswith('.l') else b[:-2] + '.l' if b.endswith('.r') else b) if mirror else b
            vs = [Vector(up(fl(mb(w)), p)) for p, w in zip(vs, self.weights)]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat or mat)
        name = self.name[:-2] + '_R' if mirror else self.name
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                if mirror: b = b[:-2] + '.r' if b.endswith('.l') else b[:-2] + '.l' if b.endswith('.r') else b
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob


def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a fur tuft, a rag flap, an ear): a diamond section at stations down its length,
    narrowing to a point; `bend` curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    verts.append(V(*root) + D * L * (1 if profile[4] == 0 else 0.97) + bend * L); ti = len(verts) - 1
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
    `bones` a {bone: weight} for all, or a list of them, one per point. `squash` (a, b) scales the section's axes."""
    verts, faces, fuv, rings, wts = [], [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        sa, sb = squash or (1, 1)
        w = bones[i] if isinstance(bones, list) else bones
        if r == 0: verts.append(p); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) * sa + b * math.sin(ang) * sb) * r); wts.append(w); ring.append(len(verts) - 1)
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
    if radii[0] > 0:
        faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if radii[-1] > 0 and cap_end:
        faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, wts)


def ball(part, sw, c, r, bones, rings=5, sides=8, front=None, v0=0.0, v1=1.0):
    """A low-poly sphere (scaled by r, a number or an (x, y, z) triple). With `front` (a direction), its UVs are laid
    flat as seen from there (for the eyes); otherwise wrapped round the swatch."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    def uv(i, k=None):
        p = verts[i] - c
        if front is not None:
            f = V(*front).normalized(); a = f.cross(V(0, 0, 1)).normalized(); b = a.cross(f)
            return swatch_uv(sw, 0.5 + 0.5 * p.dot(a) / max(r), 0.5 + 0.5 * p.dot(b) / max(r))
        uu = (k % sides) / sides if k is not None else 0.5
        return swatch_uv(sw, uu, v0 + (v1 - v0) * (0.5 + 0.5 * p.z / r.z))
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces, fuv = [], []
    for k in range(sides):
        f = (0, ring(1, k + 1), ring(1, k)); faces.append(f); fuv.append([uv(0, k), uv(f[1], k + 1), uv(f[2], k)])
        f = (bot, ring(rings - 1, k), ring(rings - 1, k + 1)); faces.append(f); fuv.append([uv(bot, k), uv(f[1], k), uv(f[2], k + 1)])
        for i in range(1, rings - 1):
            f = (ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)); faces.append(f)
            fuv.append([uv(f[0], k), uv(f[1], k + 1), uv(f[2], k + 1), uv(f[3], k)])
    part.add(verts, faces, fuv, bones)


def slab(part, sw, corners, bones):
    """A box from its 8 corners: the bottom four then the top four, each counter-clockwise."""
    fs = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    uq = [swatch_uv(sw, 0, 0), swatch_uv(sw, 1, 0), swatch_uv(sw, 1, 1), swatch_uv(sw, 0, 1)]
    part.add([tuple(c) for c in corners], fs, [uq] * 6, bones)


def loft(part, sw, rings, centre, bones, ns=14, back=None, tip=None, uv_fn=None):
    """A head-like loft along his facing (-Y): rings of (forward f, height z, half-width rx, top half-height rt, bottom
    half-height rb), closed by points at the back and the tip. uv_fn(p) -> (u, v) for the swatch."""
    verts, faces = [], []
    if back is not None: verts.append(centre + V(*back))
    for f, z, rx, rt, rb in rings:
        for k in range(ns):
            a = 2 * math.pi * k / ns
            verts.append(centre + V(math.cos(a) * rx, -f, z + math.sin(a) * (rt if math.sin(a) > 0 else rb)))
    o = 1 if back is not None else 0
    rid = lambda i, k: o + i * ns + k % ns
    for k in range(ns):
        if back is not None: faces.append((0, rid(0, k + 1), rid(0, k)))
        for i in range(len(rings) - 1): faces.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    if tip is not None:
        verts.append(centre + V(*tip)); t = len(verts) - 1
        for k in range(ns): faces.append((rid(len(rings) - 1, k), rid(len(rings) - 1, k + 1), t))
    part.add(verts, faces, [[swatch_uv(sw, *uv_fn(verts[x])) for x in f] for f in faces], bones)


def rest_pose_apply(prefix, bends):
    """Pose the rig (each bone rotated about the world's X axis, degrees, positive leaning it forward), bake that into
    every mesh starting with `prefix`, make it the rig's rest pose, and re-add the Armature modifiers."""
    from mathutils import Matrix
    rig.data.pose_position = 'POSE'
    if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    for bone, deg in bends.items():
        M = rig.data.bones[bone].matrix_local.to_3x3()
        R = Matrix.Rotation(math.radians(deg), 3, 'X')
        rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
    bpy.context.view_layer.update()
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(prefix)]
    for ob in obs:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs: ob.modifiers.new('Armature', 'ARMATURE').object = rig


def keep_rest(names):
    """Remember these bones' upright rest matrices on the rig (before the hunch), for up() in the variants' scripts."""
    for n in names: rig[f'rest0_{n}'] = [x for row in rig.data.bones[n].matrix_local for x in row]


def up(bone, p):
    """A point designed in the upright T-pose, following `bone`, carried to where the hunch put it."""
    from mathutils import Matrix
    f = list(rig[f'rest0_{bone}']); M0 = Matrix([f[0:4], f[4:8], f[8:12], f[12:16]])
    return tuple(rig.matrix_world @ rig.data.bones[bone].matrix_local @ M0.inverted() @ rig.matrix_world.inverted() @ Vector(p))


def grow(ob, bone_names, centre, k):
    """Scale the vertices following `bone_names` about `centre` by up to k (by their weight on those bones)."""
    names = {g.index: g.name for g in ob.vertex_groups}
    mw, mi = ob.matrix_world, ob.matrix_world.inverted()
    for v in ob.data.vertices:
        w = sum(g.weight for g in v.groups if names[g.group] in bone_names)
        if w <= 0: continue
        p = mw @ v.co
        v.co = mi @ (centre + (p - centre) * (1 + (k - 1) * min(1, w)))
    ob.data.update()


def open_parent(blend, name, hide=(), rig_name='Gnoll_Rig', base_mat='gnoll'):
    """Open the parent's .blend (the gnoll's, unless told another's rig and material) for a role variant: its rig in
    the rest pose, `hide` set aside, and a copy of its atlas (named <name>) ready to repaint; returns the copy's material."""
    global rig
    bpy.ops.wm.open_mainfile(filepath=blend)
    rig = bpy.data.objects[rig_name]
    rig.data.pose_position = 'REST'
    if rig.animation_data: rig.animation_data.action = None
    bpy.context.view_layer.update()
    removed = bpy.data.collections['removed-original-parts']
    for n in hide:
        o = bpy.data.objects[n]
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = o.hide_viewport = True
    base = bpy.data.materials[base_mat]
    tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
    m = base.copy(); m.name = name
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, sl in enumerate(o.data.materials):
                if sl == base: o.data.materials[i] = m
    setup(rig, tex, m)
    return m


def finish_atlas(name, path):
    """Save the repainted atlas and put it on the variant's material."""
    im = save(name, path); im.pack()
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = im


def glow(name, colour, strength=3.0):
    g = bpy.data.materials.new(name); g.use_nodes = True
    b = g.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Emission Color'].default_value = (*colour, 1)
    b.inputs['Emission Strength'].default_value = strength
    b.inputs['Roughness'].default_value = 1.0
    return g


def export(prefix, out, name):
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(prefix) and not o.hide_render)
    print(name.upper(), 'triangles', tris)
    rig.data.pose_position = 'POSE'
    bpy.ops.wm.save_as_mainfile(filepath=f'{out}/{name}.blend')
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.name.startswith(prefix) and not o.hide_render: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{out}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print(name.upper(), 'exported', f'{out}/{name}.glb')
