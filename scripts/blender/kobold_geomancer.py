# Builds the Kobold Geomancer (mobs/kobold_geomancer source GLB), the kobolds' earth-caster, on top of the Kobold:
# it opens the kobold.blend that scripts/blender/kobold.py writes (so any change to the kobold carries over), sets the
# pickaxe aside, and gives him a gnarled staff with a glowing earth crystal bound in roots at its head, a string of
# rune-stones round his neck, and his rags dyed a mossy green-brown. (The role variant from the reference brief,
# mobs/kobold/reference-brief.md on the models branch.)
#
#   python scripts/blender/kobold_geomancer.py <dir holding kobold.blend> <out dir>
#
# Writes <out>/kobold_geomancer.glb (every clip), .blend and _texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f'{SRC}/kobold.blend')
rig = bpy.data.objects['Kobold_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

removed = bpy.data.collections['removed-original-parts']
pick = bpy.data.objects['Kobold_Pickaxe']
for c in pick.users_collection: c.objects.unlink(pick)
removed.objects.link(pick); pick.hide_render = pick.hide_viewport = True

# ---- His own atlas: the kobold's, the rags dyed moss green-brown, two swatches painted for the staff and stones ----
base = bpy.data.materials['kobold']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
W_, H_ = tex.size
px = np.array(tex.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def recolour(r, c, dark, light):
    ys, xs = rect(r, c); s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32); t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    px[ys, xs, :3] = np.clip(dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None], 0, 1)
def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
def mx(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t
MOSS_D, MOSS, MOSS_L = rgb(36, 44, 22), rgb(92, 108, 52), rgb(150, 160, 86)
recolour(1, 0, MOSS_D, MOSS); recolour(1, 1, MOSS_D * 1.2, MOSS_L); recolour(2, 3, MOSS_D * 0.8, MOSS * 0.8)
S_BARK, S_STONE = (3, 5), (3, 6)
paint(S_BARK, lambda u, v: mx(rgb(48, 30, 18), rgb(122, 84, 48), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.7 + 0.3 * ss(0, 0.6, v)))
paint(S_STONE, lambda u, v: mx(rgb(70, 64, 58), rgb(168, 160, 146), ss(0, 0.8, v)) + 0.18 * (np.abs(np.sin(u * 7 + v * 5)) < 0.08))
img = bpy.data.images.new('kobold_geomancer_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/kobold_geomancer_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
mat = base.copy(); mat.name = 'kobold_geomancer'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Kobold'):
        for i, m in enumerate(o.data.materials):
            if m == base: o.data.materials[i] = mat
# The crystal glows: a material of its own, earthy green.
glow = bpy.data.materials.new('kobold_geomancer_crystal_glow'); glow.use_nodes = True
b = glow.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (0.55, 1.0, 0.35, 1); b.inputs['Emission Color'].default_value = (0.45, 1.0, 0.25, 1)
b.inputs['Emission Strength'].default_value = 2.5; b.inputs['Roughness'].default_value = 0.6

def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)
def V(*a): return Vector(a)
class Part:
    def __init__(self, name, material):
        self.name, self.mat, self.verts, self.faces, self.uvs, self.weights = name, material, [], [], [], []
    def add(self, verts, faces, uvs, w):
        base_ = len(self.verts)
        self.verts += [Vector(p) for p in verts]; self.faces += [tuple(base_ + i for i in f) for f in faces]
        self.uvs += uvs; self.weights += [w] * len(verts)
    def build(self, smooth=False):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.weights):
            for bn, x in w.items():
                g = ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn); g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob
def tube(part, sw, pts, radii, bones, sides=7):
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p); d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); bb = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides; verts.append(p + (a * math.cos(ang) + bb * math.sin(ang)) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides; q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, i / (n - 1)), swatch_uv(sw, (k + 1) / sides, i / (n - 1)), swatch_uv(sw, (k + 1) / sides, (i + 1) / (n - 1)), swatch_uv(sw, k / sides, (i + 1) / (n - 1))]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, 0)] * sides)
    if radii[-1] > 0: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, 1)] * sides)
    part.add(verts, faces, fuv, bones)
def gem(part, c, r, h, bones, sides=6):
    """A crystal: a hexagonal prism pointed at both ends."""
    c = V(*c); verts = [c + V(0, 0, h), c - V(0, 0, h * 0.7)]
    for k in range(sides):
        a = 2 * math.pi * k / sides
        verts += [c + V(math.cos(a) * r, math.sin(a) * r, h * 0.3), c + V(math.cos(a) * r, math.sin(a) * r, -h * 0.25)]
    faces, fuv = [], []
    for k in range(sides):
        k2 = (k + 1) % sides; a0, b0, a1, b1 = 2 + 2 * k, 3 + 2 * k, 2 + 2 * k2, 3 + 2 * k2
        faces += [(0, a0, a1), (a0, b0, b1, a1), (1, b1, b0)]
        fuv += [[(0.5, 1), (0, 0.7), (1, 0.7)], [(0, 0.7), (0, 0.3), (1, 0.3), (1, 0.7)], [(0.5, 0), (1, 0.3), (0, 0.3)]]
    part.add(verts, faces, fuv, bones)

def hl(x, y, z): return tuple(handslot_mw @ V(x, -y, z))  # (its -Y: up out of his fist as his arm hangs)
HB = {'hand.r': 1.0}
# The staff: a crooked branch held upright, its head split into three roots clutching the crystal.
staff = Part('Kobold_Staff', mat)
LEAN = lambda y: V(0.0, 0, 0.18 * max(0.0, y) / 1.4)  # (leaning out from his side, so it reads)
def sp(y, d=V(0, 0, 0)): return hl(*(V(0, y, 0) + LEAN(y) + d))
tube(staff, S_BARK, [sp(-0.28), sp(-0.05, V(0.02, 0, 0)), sp(0.5, V(-0.02, 0, 0)), sp(1.1, V(0.03, 0, 0)), sp(1.4)], [0.035, 0.04, 0.037, 0.042, 0.055], HB)
for k in range(3):
    a = 2 * math.pi * k / 3
    o = V(math.cos(a), 0, math.sin(a))
    tube(staff, S_BARK, [sp(1.37, o * 0.03), sp(1.5, o * 0.13), sp(1.7, o * 0.11), sp(1.8, o * 0.02)],
         [0.025, 0.022, 0.016, 0.0], HB, sides=5)
staff.build()
crystal = Part('Kobold_Crystal', glow)
c = V(*sp(1.6)); M = handslot_mw.to_3x3() @ Matrix.Scale(-1, 3, V(0, 1, 0))
gem_part_verts_start = 0
gem(crystal, (0, 0, 0), 0.11, 0.2, HB)
crystal.verts = [c + M @ V(p.x, p.z, p.y) for p in crystal.verts]  # (stood along the staff)
crystal.build()
# A string of rune-stones round his neck, over the fur collar.
beads = Part('Kobold_Beads', mat)
for i in range(9):
    a = math.radians(-70 + 140 * i / 8)
    p = V(math.sin(a) * 0.26, -math.cos(a) * 0.26 - 0.02, 1.08 + 0.05 * abs(math.sin(a)))
    r = 0.045 if i % 2 == 0 else 0.032
    tube(beads, S_STONE, [tuple(p + V(0, 0, r)), tuple(p + V(0, -r * 0.3, 0)), tuple(p - V(0, 0, r))], [0.0, r, 0.0], {'chest': 1.0}, sides=5)
beads.build()
# (Built in the T-pose rest, before the hunch: the hunch is already the rig's rest, so they're placed on it as it is.)

rig.data.pose_position = 'POSE'
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Kobold') and not o.hide_render)
print('GEOMANCER triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/kobold_geomancer.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Kobold') and not o.hide_render and o.name in bpy.context.view_layer.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/kobold_geomancer.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('GEOMANCER exported', os.path.getsize(f'{OUT}/kobold_geomancer.glb'))
