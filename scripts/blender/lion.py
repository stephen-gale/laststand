# The maned lion (the wild plains' Sunhide Lion), in the broad Vanilla WoW style, layered on the shared big cat
# (scripts/blender/bigcat.py, run first): its body, head, fangs and clips kept, painted with bigcat's 'lion' palette
# (golden, a browner back, cream belly, muzzle and paws), and a great shaggy mane added as WoW's Barrens lions wear it:
# a smooth dark ruff round the neck, the back of the head, the throat and the chest, grown over with chunky pointed
# locks of chocolate brown running to rust and dark tips, framing the face and sweeping back and down, with a crest of
# shorter locks running on down the spine to the middle of the back, and a dark tuft on the tip of the tail.
# The lioness (the Sunhide Huntress) is the same body without the mane, in bigcat's 'lioness' palette. Both need the
# lions' own head (a domed crown, small rounded ears upright on its back corners): run bigcat.py with CAT=lion first.
#
#   CAT=lion python scripts/blender/bigcat.py <Wolf.gltf> <bigcat out dir>
#   python scripts/blender/lion.py <bigcat out dir> <out dir>
# reads <bigcat>/bigcat.blend, lion_texture.png and lioness_texture.png; writes <out>/lion.glb, lioness.glb, lion.blend
# and lion_mane_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
R = random.Random(11)
V = Vector
bpy.ops.wm.open_mainfile(filepath=f'{SRC}/bigcat.blend')
scene = bpy.context.scene
rig = bpy.data.objects['AnimalArmature']
body = bpy.data.objects['bigcat_body']
parts = [bpy.data.objects[n] for n in ('bigcat_body', 'bigcat_jaw', 'bigcat_mouth', 'bigcat_bits')]
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()

# The body's atlas: bigcat's 'lion' palette.
mat = bpy.data.materials['bigcat']; mat.name = 'lion'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE':
        n.image = bpy.data.images.load(os.path.abspath(f'{SRC}/lion_texture.png')); n.image.name = 'lion_texture'
for o in parts: o.name = o.name.replace('bigcat', 'lion')

# Head frame, as bigcat.py's.
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
H, HT = B['Head']; HF = (HT - H).normalized(); HK = 1.15
up = HF.cross(V((1, 0, 0))).normalized()
if up.z < 0: up = -up
def hp(f, x, u): return H + (HF * f + V((x, 0, 0)) + up * u) * HK
def fcoord(p): return (p - H).dot(HF) / HK

# The body's weights, to lend to every new vertex (from the nearest point of the body's surface).
me = body.data
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
gname = {g.index: g.name for g in body.vertex_groups}
def weights_at(p):
    hit, n, fi, _ = bvh.find_nearest(p)
    f = bm0.faces[fi]; acc = {}
    for v in f.verts:
        d = max(1e-4, (v.co - hit).length)
        for g in me.vertices[v.index].groups: acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return [(gname[g], w / tot) for g, w in best], hit, n

# ---- 1. The ruff: a smooth dark mass round the neck, the back of the head, the throat and chest ---------------------
mb = bpy.data.metaballs.new('Ruff'); mb.resolution = 0.04; mb.threshold = 0.6
mbo = bpy.data.objects.new('Ruff', mb); scene.collection.objects.link(mbo)
def blob(c, r, sx=1, sy=1, sz=1):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
N1 = B['Neck1'][0]; N3 = B['Neck3'][0]
for i in range(6):
    t = i / 5; blob(N1.lerp(N3.lerp(H, 0.5), t) + V((0, 0.02, 0.02)), 0.44 - 0.04 * t, 1.08, 1.0, 1.0)
blob(hp(-0.1, 0, 0.12), 0.36, 1.25, 1.0, 1.05)   # behind the skull, standing up round the ears
for sx in (1, -1): blob(hp(0.0, 0.2 * sx, 0.3), 0.17, 1.0, 1.0, 1.0)  # over the ears
blob(V((0, -1.22, 1.18)), 0.36, 1.05, 1.0, 1.1)   # the throat
blob(V((0, -1.1, 0.95)), 0.3, 1.0, 0.9, 1.0)      # the chest, down to the brisket
blob(V((0, -0.95, 1.72)), 0.36, 1.1, 1.1, 0.9)    # over the withers
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
rme = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); bpy.data.objects.remove(mbo)
ruff = bpy.data.objects.new('lion_ruff', rme); scene.collection.objects.link(ruff)
bpy.context.view_layer.objects.active = ruff
for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.03)), ('SMOOTH', dict(factor=0.5, iterations=3)), ('DECIMATE', dict(ratio=0.08))):
    m = ruff.modifiers.new(kind, kind)
    for k, v in kw.items(): setattr(m, k, v)
    bpy.ops.object.modifier_apply(modifier=m.name)
# Cut it clear of the face: nothing in front of the cheeks.
bm = bmesh.new(); bm.from_mesh(rme)
def hu(p): return (p - H).dot(up) / HK
# (further forward over the crown, so the ears are hidden in the mane as on WoW's lions; further back under the jaw)
# (and close up under the jaw, so no bare throat shows between the fangs and the mane)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if fcoord(v.co) > -0.06 + 0.12 * min(1.0, max(0, -hu(v.co) - 0.1) / 0.2) + 0.8 * max(0, hu(v.co) - 0.17)], context='VERTS')
bm.to_mesh(rme); bm.free()
for p in rme.polygons: p.use_smooth = True
rme.calc_loop_triangles()

# ---- 2. The locks: chunky pointed clumps grown out of the ruff, and a crest down the spine ---------------------------
class Locks:
    def __init__(self): self.verts = []; self.faces = []; self.wts = []; self.uv = []
    def lock(self, base, d, n, length, width, thick, shade, weights, droop=0.35, sides=5):
        d = d.normalized(); side = n.cross(d).normalized(); nn = d.cross(side).normalized()
        rings = [(0.0, 1.0), (0.4, 0.8), (0.75, 0.42)]
        g = V((0, 0.35, -1)).normalized()
        idx = []
        for t, w in rings:
            dd = (d + g * droop * t * t).normalized(); p = base + dd * length * t
            ring = []
            for a in range(sides):
                ang = a * 2 * math.pi / sides
                ring.append(len(self.verts))
                self.verts.append(p + side * math.cos(ang) * width * w + nn * math.sin(ang) * thick * w)
                self.wts.append(weights); self.uv.append((shade, 0.04 + 0.9 * t))
            idx.append(ring)
        tip = len(self.verts); self.verts.append(base + (d + g * droop).normalized() * length)
        self.wts.append(weights); self.uv.append((shade, 0.97))
        for a, b in zip(idx, idx[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        for i in range(sides): self.faces.append((idx[-1][i], idx[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(idx[0])))
L = Locks()

def spaced(cands, gap):
    out = []
    for p, n in cands:
        if all((p - q).length > gap for q, _ in out): out.append((p, n))
    return out
# Mane roots, on the ruff.
cands = []
for tri in rme.loop_triangles:
    c = tri.center.copy(); n = tri.normal.copy()
    if n.z < -0.85: continue  # (not straight underneath)
    cands.append((c, n))
R.shuffle(cands)
roots = spaced(cands, 0.15)
BACK = V((0, 1, 0))
for p, n in roots:
    f = fcoord(p)
    face = max(0.0, min(1.0, (f + 0.35) / 0.37))  # 1 at the edge round the face, 0 well behind it
    w, hit, _ = weights_at(p)
    # Lying close over the ruff and falling away to the sides, not standing up (locks standing up and back read as a
    # hedgehog's quills from the game's high camera): out from the spine and down, a little back.
    out = V((p.x, 0, 0)).normalized() if abs(p.x) > 0.02 else V((0, 0, 0))
    top = max(0.0, n.z)
    d = n * (0.55 + 0.6 * face) * (1 - 0.5 * top) + BACK * (0.6 - 0.3 * face) + out * (0.25 + 0.55 * top) + V((0, 0, -0.25 - 0.2 * top))
    d = d.normalized(); d -= HF * max(0.0, d.dot(HF)) * 1.2  # (never forward over the face)
    length = (0.44 + 0.16 * R.random()) * (1 - 0.3 * face)
    if p.z < 1.15: length *= 0.85  # (the chest's shorter)
    width = 0.105 + 0.035 * R.random() + 0.03 * max(0.0, n.z)
    shade = R.random()
    if face > 0.6: shade = 0.55 + 0.45 * R.random()  # the locks framing the face run more to rust
    L.lock(p - n * 0.05, d, n, length, width, width * 0.6, shade, w, droop=(0.3 - 0.15 * face) * (1 - top * face))  # (no droop over the brow)
# A frame round the face: locks along the ruff's open edge, out and back, so the edge never shows.
bme = bmesh.new(); bme.from_mesh(rme)
edge = [(v.co.copy(), v.normal.copy()) for v in bme.verts if any(e.is_boundary for e in v.link_edges)]
bme.free()
R.shuffle(edge)
for p, n in spaced(edge, 0.09):
    w, hit, _ = weights_at(p)
    out = (p - H); out -= HF * out.dot(HF); out.normalize()
    L.lock(p - out * 0.02 - HF * 0.02, out * 1.0 - HF * 0.55 + V((0, 0, -0.1)), out, 0.26 + 0.08 * R.random(), 0.09, 0.055, 0.6 + 0.4 * R.random(), w, droop=0.2)
# A second, outer layer of longer locks round the neck and behind the head, for a full mane.
for p, n in spaced(cands[len(cands) // 2:], 0.22):
    f = fcoord(p)
    if f > -0.15 or p.z < 1.2: continue
    w, hit, _ = weights_at(p)
    out = V((p.x, 0, 0)).normalized() if abs(p.x) > 0.02 else V((0, 0, 0))
    L.lock(p - n * 0.04, n * 0.6 + BACK * 0.8 + out * 0.5 + V((0, 0, -0.2)), n, 0.55 + 0.15 * R.random(), 0.13, 0.075, R.random() * 0.7, w, droop=0.4)
# The crest: shorter locks along the spine from the withers to the middle of the back.
crest = []
for v in me.vertices:
    p = body.matrix_world @ v.co; n = (body.matrix_world.to_3x3() @ v.normal).normalized()
    if -0.95 < p.y < -0.2 and abs(p.x) < 0.13 and n.z > 0.7: crest.append((p, n))
R.shuffle(crest)
for p, n in spaced(crest, 0.11):
    k = (p.y + 0.95) / 0.75  # 0 at the withers, 1 at the end
    w, hit, _ = weights_at(p)
    side = V((0.5 if p.x >= 0 else -0.5, 0, 0)) * (abs(p.x) / 0.13)
    L.lock(p - n * 0.03, n * 0.9 + BACK * 1.1 + side, n, 0.36 - 0.2 * k, 0.075 - 0.02 * k, 0.045, R.random() * 0.6, w, droop=0.3)
# The tail's tuft: a dark brush of locks round the tip.
t8a, t8b = B['Tail8']; td = (t8b - t8a).normalized()
tw = [('Tail8', 1.0)]
for i in range(11):
    a = i * 2 * math.pi / 11
    sd = td.cross(V((1, 0, 0))).normalized(); s2 = td.cross(sd).normalized()
    r = sd * math.cos(a) + s2 * math.sin(a)
    base = t8a.lerp(t8b, 0.35 + 0.3 * R.random()) + r * 0.02
    L.lock(base, td * 1.0 + r * 0.45, r, 0.26 + 0.06 * R.random(), 0.05, 0.04, R.random() * 0.4, tw, droop=0.1, sides=6)
L.lock(t8b - td * 0.05, td, V((0, 0, 1)), 0.22, 0.06, 0.05, 0.2, tw, droop=0.0, sides=6)

lm = bpy.data.meshes.new('lion_mane'); lm.from_pydata([tuple(v) for v in L.verts], [], L.faces); lm.validate()
mane = bpy.data.objects.new('lion_mane', lm); scene.collection.objects.link(mane)
for vi, ws in enumerate(L.wts):
    for g, wt in ws:
        vg = mane.vertex_groups.get(g) or mane.vertex_groups.new(name=g); vg.add([vi], wt, 'REPLACE')
uvl = lm.uv_layers.new(name='UVMap')
for li, loop in enumerate(lm.loops): uvl.data[li].uv = L.uv[loop.vertex_index]
for p in lm.polygons: p.use_smooth = True
# The ruff's weights and UVs (its own patch of the mane's texture: dark brown).
for v in rme.vertices:
    for g, wt in weights_at(v.co)[0]:
        vg = ruff.vertex_groups.get(g) or ruff.vertex_groups.new(name=g); vg.add([v.index], wt, 'REPLACE')
uvr = rme.uv_layers.new(name='UVMap')
for li in range(len(rme.loops)): uvr.data[li].uv = (0.3, 0.12)
for o in (mane, ruff):
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig; o.parent = rig

# ---- 3. The mane's texture: root dark chocolate, rust through the middle, darker tips; light and dark locks ------
RES = 256
u = np.linspace(0, 1, RES)[None, :]; v = np.linspace(0, 1, RES)[:, None]
def rgb(*c): return np.array(c, np.float32) / 255
root, mid, tip, rust = rgb(48, 26, 13), rgb(116, 60, 26), rgb(58, 30, 15), rgb(176, 92, 38)
def ss(a, b, t): t = np.clip((t - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
lift = ss(0.35, 1.0, u)  # (how light a lock is)
midc = mid[None, None] * (1 - lift[..., None]) + rust[None, None] * lift[..., None]
col = root[None, None] * (1 - ss(0.0, 0.5, v)[..., None]) + midc * ss(0.0, 0.5, v)[..., None]
col = col * (1 - ss(0.62, 0.97, v)[..., None]) + tip[None, None] * ss(0.62, 0.97, v)[..., None]
col = np.broadcast_to(col, (RES, RES, 3)).copy()
from PIL import Image
Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/lion_mane_texture.png')
mm = bpy.data.materials.new('lion_mane'); mm.use_nodes = True
nt = mm.node_tree; nt.nodes.clear(); N = nt.nodes.new; Lk = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(os.path.abspath(f'{OUT}/lion_mane_texture.png')); it.image.name = 'lion_mane_texture'
Lk(it.outputs['Color'], bsdf.inputs['Base Color']); Lk(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in (mane, ruff): o.data.materials.append(mm)

# ---- 4. Export -------------------------------------------------------------------------------------------------------
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
allp = parts + [ruff, mane]
print('MANE tris', tris(mane), 'ruff', tris(ruff), 'TRIANGLES', sum(tris(o) for o in allp))
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(f'{OUT}/lion.blend'))
for o in bpy.data.objects: o.select_set(o == rig or o in allp)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'{OUT}/lion.glb'), export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/lion.glb')
# The lioness: the body alone, in her own palette.
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE':
        n.image = bpy.data.images.load(os.path.abspath(f'{SRC}/lioness_texture.png')); n.image.name = 'lioness_texture'
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(f'{OUT}/lioness.glb'), export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/lioness.glb')
