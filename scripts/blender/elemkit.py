# Shared kit for the elementals (scripts/blender/elemental.py): every elemental is built on KayKit's Barbarian rig, so
# it plays the Adventurers' own clips (idle, punches, hits, death), with the legs left bare of mesh (an elemental has
# none: its body trails off into a tail of flame, water, wind or floating stones, hovering above the ground). The arms
# are moved out and lengthened in the rest pose (the bones only translated and stretched along their own axis, so
# every clip's rotations still hold) to give the broad, long-armed WoW silhouette.
#
# Two ways to make a body:
#   - soft: metaballs round the bones (so chest, shoulders, arms and tail run smoothly into one another), voxel
#     remeshed, smoothed and decimated, then skinned with distance weights to a chosen set of bones;
#   - stone: separate boulders (subdivided, noise-lumped, smooth-shaded), each riding one bone rigidly, as the floating
#     segments of a rock or magma elemental.
# Dressing (flame tongues, bracers, gems, eyes) is built as tubes and lathes, each weighted to its bone.
#
# Paint: every part carries a part id and a 0..1 gradient per corner; the kit bakes that mask, the surface's
# object-space position and normal, and ambient occlusion into images, and the element's painter (in elemental.py)
# lays its palette on them in numpy. One texture; two materials at most (`<mob>` matte and `<mob>_glow` emissive,
# both on the same atlas; the game keeps `_glow` materials out of the hit flash).
import bpy, bmesh, math, os, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion, noise
from mathutils.bvhtree import BVHTree

V = Vector
scene = None
rig = None
OUT = None
R = random.Random(7)

# Part ids (mask R channel = id / 16)
BODY, FLAME, BRACER, GEM, EYE, ROCK, BAND, CORE, CLAW, SPRAY, WIND, BOLT = range(1, 13)
NPART = 16.0

SHOULDER = 0.34   # (the arm's root moved out from 0.21)
ARM_K = 1.3       # (the arm chain stretched)


def load(kk, out, rig_name):
    """Opens the Barbarian, sets his meshes aside, widens and lengthens the arms in the rest pose."""
    global scene, rig, OUT
    OUT = out; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=f'{kk}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb')
    rig = bpy.data.objects['Rig']; rig.name = rig_name
    if rig.animation_data: rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
        pb.custom_shape = None
    removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
    for o in list(bpy.data.objects):
        if o.type == 'MESH':
            for c in o.users_collection: c.objects.unlink(o)
            removed.objects.link(o); o.hide_render = o.hide_viewport = True
    removed.hide_render = removed.hide_viewport = True
    # The arms: out to the broad shoulders, and longer.
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for eb in rig.data.edit_bones:
        n = eb.name
        if not n.endswith(('.l', '.r')): continue
        if not n.startswith(('upperarm', 'lowerarm', 'wrist', 'hand', 'elbowIK')): continue
        s = 1 if n.endswith('.l') else -1
        for p in (eb.head, eb.tail):
            p.x = s * SHOULDER + (p.x - s * 0.21) * ARM_K
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    return rig


def seg(name):
    b = rig.data.bones[name]
    return rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local


def link(o):
    scene.collection.objects.link(o); return o


# ---- Weights ----------------------------------------------------------------------------------------------------
def dist_seg(p, a, b, t0=0.0):
    ab = b - a; L2 = ab.length_squared
    t = max(t0, min(1.0, (p - a).dot(ab) / L2)) if L2 > 0 else 0
    return (p - (a + ab * t)).length


def soft_weights(o, bones, power=4.0, keep=3, t0=None, bias=None):
    """Distance weights to a set of bones: each vertex takes its nearest few, falling off as 1/d^power.
    t0: per bone, where along it the weight starts counting (keeps shoulders with the chest); bias: per-bone scale on
    the distance (< 1 pulls harder)."""
    t0 = t0 or {}; bias = bias or {}
    segs = {n: seg(n) for n in bones}
    groups = {n: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)) for n in bones}
    for v in o.data.vertices:
        p = o.matrix_world @ v.co
        ws = []
        for n, (a, b) in segs.items():
            d = dist_seg(p, a, b, t0.get(n, 0.0)) * bias.get(n, 1.0)
            ws.append((1.0 / (d ** power + 1e-6), n))
        ws.sort(reverse=True); ws = ws[:keep]; tot = sum(w for w, _ in ws)
        for w, n in ws:
            if w / tot > 0.01: groups[n].add([v.index], w / tot, 'REPLACE')


def rigid(o, bone):
    g = o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
    g.add([v.index for v in o.data.vertices], 1.0, 'REPLACE')


def bind(o):
    o.parent = rig
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig


# ---- Geometry builders (bmesh into one object per call) -------------------------------------------------------------
class Part:
    """Collects verts and faces with a part id and gradient per vertex; built into one mesh object."""
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.pid = []; self.g = []; self.bone = []

    def add(self, verts, faces, pid, g, bone):
        base = len(self.verts)
        self.verts += [tuple(v) for v in verts]
        self.faces += [tuple(i + base for i in f) for f in faces]
        self.pid += [pid] * len(verts) if isinstance(pid, int) else pid
        self.g += g if isinstance(g, list) else [g] * len(verts)
        self.bone += bone if isinstance(bone, list) else [bone] * len(verts)

    def build(self, smooth=True):
        me = bpy.data.meshes.new(self.name); me.from_pydata(self.verts, [], self.faces); me.update()
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()  # (outward)
        o = link(bpy.data.objects.new(self.name, me))
        for p in me.polygons: p.use_smooth = smooth
        pa = me.attributes.new('pid', 'FLOAT', 'POINT'); ga = me.attributes.new('grad', 'FLOAT', 'POINT')
        for i, (pv, gv) in enumerate(zip(self.pid, self.g)): pa.data[i].value = pv; ga.data[i].value = gv
        for n in set(self.bone):
            if n is None: continue
            vg = o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
            vg.add([i for i, b in enumerate(self.bone) if b == n], 1.0, 'REPLACE')
        return o


def frame(d):
    """Two unit vectors perpendicular to d."""
    d = d.normalized(); a = V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))
    u = d.cross(a).normalized(); w = d.cross(u).normalized()
    return u, w


def tongue(part, base, d, length, width, pid, bone, bend=V((0, 0, 1)), bendk=0.0, sides=8, rings=7, flat=1.0,
           twist=0.0, g0=0.0, g1=1.0, profile=None):
    """A tapered, curving tube (a flame's tongue, a finger, a claw): round in section, closed at the tip."""
    pts = []; p = base.copy(); dd = d.normalized()
    step = length / (rings - 1)
    for i in range(rings):
        pts.append((p.copy(), dd.copy()))
        dd = (dd + bend.normalized() * bendk / rings).normalized(); p = p + dd * step
    verts = []; faces = []; gs = []
    for i, (c, di) in enumerate(pts[:-1]):
        t = i / (rings - 1)
        r = width * (profile(t) if profile else (1 - t) ** 0.8 * (1 + 0.5 * math.sin(t * math.pi) * 0.4))
        u, w = frame(di)
        for k in range(sides):
            a = 2 * math.pi * k / sides + twist * t
            verts.append(c + u * math.cos(a) * r + w * math.sin(a) * r * flat); gs.append(g0 + (g1 - g0) * t)
    verts.append(pts[-1][0]); gs.append(g1)
    nr = rings - 1
    for i in range(nr - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    tip = len(verts) - 1
    for k in range(sides):
        a, b = (nr - 1) * sides + k, (nr - 1) * sides + (k + 1) % sides
        faces.append((a, b, tip))
    base_c = len(verts); verts.append(pts[0][0] - pts[0][1] * width * 0.2); gs.append(g0)
    for k in range(sides):
        faces.append(((k + 1) % sides, k, base_c))
    part.add(verts, faces, pid, gs, bone)


def lathe(part, origin, axis, profile, pid, bone, sides=16, wob=None, g=None):
    """A ring built round an axis from a (t along axis, radius) profile, open ends joined to the next ring; closed
    profile (first point = last) makes a solid band. wob(angle, t) scales the radius (for spikes, notches)."""
    u, w = frame(axis); ax = axis.normalized()
    verts = []; faces = []; gs = []
    n = len(profile)
    for j, (t, r) in enumerate(profile):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            rr = r * (wob(a, j) if wob else 1.0)
            verts.append(origin + ax * t + (u * math.cos(a) + w * math.sin(a)) * rr)
            gs.append(g(j, k) if g else j / max(1, n - 1))
    for j in range(n - 1):
        for k in range(sides):
            a, b = j * sides + k, j * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    part.add(verts, faces, pid, gs, bone)


def ellipsoid(part, c, r, pid, bone, rot=None, seg=12, rings=8, g=0.5, lump=0.0, seed=0, flat_bottom=0.0):
    """A UV ellipsoid; lump adds low-frequency noise (boulders)."""
    rot = rot or Quaternion()
    verts = []; faces = []
    off = V((seed * 13.1, seed * 7.7, seed * 3.3))
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(seg):
            ph = 2 * math.pi * k / seg
            n = V((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
            s = 1.0 + lump * noise.noise(n * 1.6 + off)
            p = V((n.x * r[0], n.y * r[1], n.z * r[2])) * s
            if flat_bottom and p.z < -r[2] * (1 - flat_bottom): p.z = -r[2] * (1 - flat_bottom) + (p.z + r[2] * (1 - flat_bottom)) * 0.3
            verts.append(c + rot @ p)
    top = len(verts); verts.append(c + rot @ V((0, 0, r[2] * (1 + lump * noise.noise(V((0, 0, 1.6)) + off)))))
    bot = len(verts); verts.append(c + rot @ V((0, 0, -r[2] * (1 - flat_bottom * 0.7))))
    for i in range(rings - 2):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    for k in range(seg):
        faces.append((top, (k + 1) % seg, k))
        a = (rings - 2) * seg
        faces.append((bot, a + k, a + (k + 1) % seg))
    part.add(verts, faces, pid, [g] * len(verts) if not callable(g) else [g(v) for v in verts], bone)


def boulder(name, c, r, bone, pid=ROCK, rot=None, lump=0.18, seed=0, subdiv=1, g=0.5, chip=0.0, ratio=0.5):
    """A rounded boulder (its own object, rigid to one bone): an ellipsoid lumped with noise, subdivided smooth."""
    p = Part(name); ellipsoid(p, V((0, 0, 0)), r, pid, None, rot=rot, seg=12, rings=8, g=g, lump=lump, seed=seed)
    o = p.build()
    if subdiv:
        m = o.modifiers.new('S', 'SUBSURF'); m.levels = subdiv; m.render_levels = subdiv
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    if chip:  # flatten a few facets (planar breaks, the look of split stone), then soften
        bm = bmesh.new(); bm.from_mesh(o.data)
        rr = random.Random(seed)
        for _ in range(7):
            nrm = V((rr.uniform(-1, 1), rr.uniform(-1, 1), rr.uniform(-0.8, 0.8))).normalized()
            cut = max(r) * (1 - chip) * (abs(nrm.x) * r[0] + abs(nrm.y) * r[1] + abs(nrm.z) * r[2]) / max(r)
            for v in bm.verts:
                d = v.co.dot(nrm)
                if d > cut: v.co -= nrm * (d - cut) * 0.85
        bm.to_mesh(o.data); bm.free()
    if ratio < 1:
        m = o.modifiers.new('D', 'DECIMATE'); m.ratio = ratio
        bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=m.name)
    o.location = c
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for q in o.data.polygons: q.use_smooth = True
    if bone: rigid(o, bone)
    return o


# ---- Soft bodies: metaballs -----------------------------------------------------------------------------------------
def family(name, res=0.022):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    return mb, link(bpy.data.objects.new(name, mb))


def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, neg=False, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    if neg: e.use_negative = True
    return e


def tube(mb, a, b, ra, rb, n=5, sx=1, sz=1):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t, sx, 1, sz)


def to_mesh(o, name, voxel=0.02, ratio=0.2, smooth_it=6):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.name = name
    ob = link(bpy.data.objects.new(name, me)); bpy.data.objects.remove(o)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = ob.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = smooth_it
    bpy.ops.object.modifier_apply(modifier=m.name)
    m = ob.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=m.name)
    for p in ob.data.polygons: p.use_smooth = True
    pa = ob.data.attributes.new('pid', 'FLOAT', 'POINT'); ga = ob.data.attributes.new('grad', 'FLOAT', 'POINT')
    for i in range(len(ob.data.vertices)): pa.data[i].value = BODY; ga.data[i].value = 0.5
    return ob


def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)


def surface(objs):
    """A BVH over objects (world space) for placing things on a body."""
    bm = bmesh.new()
    for o in objs:
        t = bmesh.new(); t.from_mesh(o.data); t.transform(o.matrix_world)
        me = bpy.data.meshes.new('_t'); t.to_mesh(me); t.free(); bm.from_mesh(me); bpy.data.meshes.remove(me)
    tree = BVHTree.FromBMesh(bm); bm.free(); return tree


def hit(tree, origin, d):
    loc, nrm, _, _ = tree.ray_cast(origin, d.normalized())
    return loc, nrm


# ---- Paint ---------------------------------------------------------------------------------------------------------
RES = 1024


def mask_attr(o, extra=None):
    """Corner colour 'mask': R = part id / 16, G = gradient, B = extra (0..1)."""
    m = o.data; at = m.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    pa = m.attributes['pid'].data; ga = m.attributes['grad'].data
    for p in m.polygons:
        for li in p.loop_indices:
            vi = m.loops[li].vertex_index
            at.data[li].color = (pa[vi].value / NPART, ga[vi].value, extra(vi) if extra else 0.0, 1)


def bake(parts, ao=True, ao_samples=32):
    """Bakes mask, position (object space, mapped by BOX into 0..1), normal and AO. Returns numpy arrays."""
    for o in parts: mask_attr(o)
    # UVs: one smart projection over every part.
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new('_bake')
    for o in parts: o.data.materials.clear(); o.data.materials.append(mat)
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 1
    scene.render.bake.margin = 8
    imgs = {}
    for k in ('mask', 'pos', 'nrm', 'ao'):
        im = bpy.data.images.new('_' + k, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; imgs[k] = im
    nt = mat.node_tree if mat.node_tree else None
    mat.use_nodes = True; nt = mat.node_tree
    def graph(which):
        nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
        if which == 'mask':
            a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
        elif which == 'pos':
            tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (0.5, 0.5, 0.0)
            mp.inputs['Scale'].default_value = (0.25, 0.25, 0.25)
            L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], em.inputs[0])
        elif which == 'nrm':
            geo = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (0.5, 0.5, 0.5)
            mp.inputs['Scale'].default_value = (0.5, 0.5, 0.5)
            L(geo.outputs['Normal'], mp.inputs['Vector']); L(mp.outputs['Vector'], em.inputs[0])
        t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    for which in ('mask', 'pos', 'nrm'):
        graph(which); bpy.ops.object.bake(type='EMIT')
    out = {}
    if ao:
        if not scene.world: scene.world = bpy.data.worlds.new('_w')
        scene.world.light_settings.distance = 0.18  # (local creases only, not the next boulder along)
        graph('ao'); scene.cycles.samples = ao_samples
        bpy.ops.object.bake(type='AO')
    for k, im in imgs.items():
        out[k] = np.array(im.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
    bpy.data.materials.remove(mat)
    M = out['mask']
    res = dict(pid=np.rint(M[..., 0] * NPART).astype(int), grad=M[..., 1], extra=M[..., 2],
               pos=(out['pos'][..., :3] - np.array([0.5, 0.5, 0.0], np.float32)) / 0.25,  # (back to metres, object space)
               nrm=out['nrm'][..., :3] * 2 - 1, ao=box(out['ao'][..., 0], 3) if ao else np.ones((RES, RES), np.float32),
               cover=M[..., 3] > 0.5)
    return res


def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)


def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)


def fbm(pos, scale=4.0, octaves=3, seed=0):
    """Smooth value noise over object-space positions (numpy, per texel): soft brush mottling."""
    g = np.random.default_rng(seed)
    tot = np.zeros(pos.shape[:2], np.float32); amp = 1.0; norm = 0.0
    for o in range(octaves):
        s = scale * 2 ** o
        P = pos * s
        lat = g.random((17, 17, 17)).astype(np.float32)
        i = np.floor(P).astype(int); f = P - i; f = f * f * (3 - 2 * f)
        def L(dx, dy, dz): return lat[(i[..., 0] + dx) % 17, (i[..., 1] + dy) % 17, (i[..., 2] + dz) % 17]
        x00 = L(0, 0, 0) * (1 - f[..., 0]) + L(1, 0, 0) * f[..., 0]
        x10 = L(0, 1, 0) * (1 - f[..., 0]) + L(1, 1, 0) * f[..., 0]
        x01 = L(0, 0, 1) * (1 - f[..., 0]) + L(1, 0, 1) * f[..., 0]
        x11 = L(0, 1, 1) * (1 - f[..., 0]) + L(1, 1, 1) * f[..., 0]
        y0 = x00 * (1 - f[..., 1]) + x10 * f[..., 1]; y1 = x01 * (1 - f[..., 1]) + x11 * f[..., 1]
        tot += (y0 * (1 - f[..., 2]) + y1 * f[..., 2]) * amp; norm += amp; amp *= 0.5
    return tot / norm


def save_tex(col, path, size=1024):
    from PIL import Image
    a = np.clip(col, 0, 1)
    Image.fromarray((np.flipud(a) * 255 + 0.5).astype(np.uint8)).resize((size, size), Image.LANCZOS).save(path)


def materials(name, parts, tex_path, kinds):
    """The game's materials, all on the one atlas, faces split by part id. kinds: {suffix: (part ids, emission
    strength or 0, alpha or None)}; the first kind takes every part not listed. Suffixes: '' matte, '_lit' (its own
    glow, and still flashes when hit: src/ui/models.ts), '_glow' (a steady glow, kept out of the hit flash)."""
    img = bpy.data.images.load(tex_path); img.name = f'{name}_texture'
    def make(n, strength, a):
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.85; b.inputs['Specular IOR Level'].default_value = 0.2
        t = N('ShaderNodeTexImage'); t.image = img
        L(t.outputs['Color'], b.inputs['Base Color'])
        if strength:
            L(t.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
        if a is not None:
            b.inputs['Alpha'].default_value = a
            m.surface_render_method = 'BLENDED'
        L(b.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
        return m
    mats = [make(name + suf, st, a) for suf, (ids, st, a) in kinds.items()]
    lists = [ids for ids, _, _ in kinds.values()]
    for o in parts:
        o.data.materials.clear()
        for m in mats: o.data.materials.append(m)
        pa = o.data.attributes['pid'].data
        for p in o.data.polygons:
            ids = [round(pa[v].value) for v in p.vertices]; top = max(set(ids), key=ids.count)
            p.material_index = next((i for i, l in enumerate(lists) if top in l), 0)
    return mats


def strip_attrs(parts):
    for o in parts:
        for k in ('pid', 'grad'):
            if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])
        if 'mask' in o.data.color_attributes: o.data.color_attributes.remove(o.data.color_attributes['mask'])


def join(parts, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    return o


def export(parts, name):
    rig.data.pose_position = 'POSE'
    for o in parts: bind(o)
    bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{name}.blend')
    bpy.ops.object.select_all(action='DESELECT')
    for o in [rig] + parts: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
    print('WROTE', f'{OUT}/{name}.glb', 'triangles', sum(tris(o) for o in parts))
