# Builds the Murloc Tideseer (mobs/murloc_caster source GLB), the murlocs' caster (the oracles of the reference
# brief), on top of the Murloc: it opens the murloc.blend that scripts/blender/murloc.py writes (so any change to the
# murloc carries over: run that first), sets the spear aside, wears the murloc's variant-a colours (turquoise blue,
# violet down the back, a yellow crest, green hands and feet), and gives him a crooked driftwood staff whose head is an
# open clam cradling a glowing sea-pearl, hung with strands of kelp, and a necklace of shells.
#
#   python scripts/blender/murloc_caster.py <dir holding murloc.blend and murloc-variant-a_texture.png> <out dir>
#
# Writes <out>/murloc_caster.glb (every clip), .blend and _texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f'{SRC}/murloc.blend')
rig = bpy.data.objects['Murloc_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
def V(*a): return Vector(a)

removed = bpy.data.collections['removed-original-parts']
sp_ = bpy.data.objects['Murloc_Spear']
for c in sp_.users_collection: c.objects.unlink(sp_)
removed.objects.link(sp_); sp_.hide_render = sp_.hide_viewport = True

# ---- His atlas: the murloc's variant-a, with the free swatches painted for the staff, shells and kelp ----
src = bpy.data.images.load(f'{SRC}/murloc-variant-a_texture.png')
W_, H_ = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mx(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t
def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
S_DRIFT, S_SHELL, S_KELP, S_SHELL2 = (2, 0), (2, 1), (2, 2), (2, 3)
# Driftwood: bleached grey-brown, its grain in long streaks.
paint(S_DRIFT, lambda u, v: mx(rgb(96, 84, 70), rgb(196, 184, 160), 0.5 + 0.5 * np.sin(u * 11 + np.sin(v * 6) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))
# The clam: pink-cream ridges fanning out, a dark lip.
paint(S_SHELL, lambda u, v: mx(rgb(170, 90, 110), rgb(250, 220, 200), ss(0.0, 0.8, v)) * (0.8 + 0.2 * (np.sin(u * 30) > 0)) * (1 - 0.4 * ss(0.92, 1, v)))
paint(S_SHELL2, lambda u, v: mx(rgb(200, 120, 40), rgb(255, 236, 170), ss(0.0, 0.7, v)) * (0.85 + 0.15 * (np.sin(v * 25) > 0)))
# Kelp: dark olive to a light yellow-green at the tips, a pale rib down the middle.
paint(S_KELP, lambda u, v: mx(rgb(40, 70, 20), rgb(140, 170, 50), ss(0, 0.9, v)) + 0.12 * (np.abs(u - 0.5) < 0.05))
img = bpy.data.images.new('murloc_caster_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/murloc_caster_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
base = bpy.data.materials['murloc']
mat = base.copy(); mat.name = 'murloc_caster'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Murloc') and not o.hide_render:
        for i, m in enumerate(o.data.materials):
            if m == base: o.data.materials[i] = mat
# The glow: a second material (its name ends _glow, so the game keeps its light and leaves it out of the hit flash).
glow = bpy.data.materials.new('murloc_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.5, 0.9, 1.0, 1)
bsdf.inputs['Emission Color'].default_value = (0.3, 0.8, 1.0, 1)
bsdf.inputs['Emission Strength'].default_value = 2.5
bsdf.inputs['Roughness'].default_value = 0.6

def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)
class Part:
    def __init__(self, name, material):
        self.name, self.verts, self.faces, self.uvs, self.weights, self.mat = name, [], [], [], [], material
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]; self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs; self.weights += [w] * len(verts)
    def build(self, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b); g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob
def tube(part, sw, pts, radii, bones, sides=6):
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p); d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides; verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = i / (n - 1), (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, 0)] * sides)
    if radii[-1] > 0: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, 1)] * sides)
    part.add(verts, faces, fuv, bones)
def ball(part, sw, c, r, bones, rings=5, sides=8):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    uv = lambda i: swatch_uv(sw, 0.5 + 0.5 * math.atan2((verts[i] - c).y, (verts[i] - c).x) / math.pi, 0.5 + 0.5 * (verts[i] - c).z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces = []
    for k in range(sides):
        faces.append((0, ring(1, k + 1), ring(1, k))); faces.append((bot, ring(rings - 1, k), ring(rings - 1, k + 1)))
        for i in range(1, rings - 1): faces.append((ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)))
    part.add(verts, faces, [[uv(x) for x in f] for f in faces], bones)
def fan(part, sw, c, up, out, r, bones, n=7, th=0.025):
    """Half a clam: a ridged fan of radius r, opening along `out` from the hinge c, `up` its face normal."""
    up = up.normalized(); out = out.normalized(); side = up.cross(out)
    verts = [c + up * th, c - up * th]
    for k in range(n + 1):
        a = math.pi * k / n
        rr = r * (1.0 if k % 2 == 0 else 0.93)
        p = c + (side * math.cos(a) + out * math.sin(a)) * rr
        verts += [p + up * (th * 0.6 + 0.03 * math.sin(a)), p - up * th * 0.6]
    faces, fuv = [], []
    for k in range(n):
        a0, b0, a1, b1 = 2 + 2 * k, 3 + 2 * k, 4 + 2 * k, 5 + 2 * k
        faces += [(0, a0, a1), (1, b1, b0), (a0, b0, b1, a1)]
        fuv += [[swatch_uv(sw, 0.5, 0), swatch_uv(sw, k / n, 1), swatch_uv(sw, (k + 1) / n, 1)],
                [swatch_uv(sw, 0.5, 0), swatch_uv(sw, (k + 1) / n, 1), swatch_uv(sw, k / n, 1)],
                [swatch_uv(sw, k / n, 0.97)] * 4]
    part.add(verts, faces, fuv, bones)

# The staff's line in the hand's own frame: whichever way points straight up out of his fist in the Idle clip (the
# murloc's arms hang long and forward at rest, so the hand's axes alone don't give it).
act = bpy.data.actions['Idle']
rig.animation_data_create(); rig.animation_data.action = act
if act.slots: rig.animation_data.action_slot = act.slots[0]
rig.data.pose_position = 'POSE'; bpy.context.scene.frame_set(10); bpy.context.view_layer.update()
pose3 = (rig.matrix_world @ rig.pose.bones['handslot.r'].matrix).to_3x3()
UPL = (pose3.inverted() @ V(-0.15, 0.1, 1)).normalized()  # (leaning a little out from his side and back)
XL = (V(1, 0, 0) - UPL * UPL.x).normalized(); ZL = XL.cross(UPL)
rig.animation_data.action = None; rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
R3 = handslot_mw.to_3x3()
def hl(x, y, z): return tuple(handslot_mw.translation + R3 @ (XL * x + UPL * y + ZL * z))  # (y: up the staff)
HB = {'hand.r': 1.0}
# The staff: a crooked driftwood branch held upright, splitting at the head into a fork that holds the clam.
staff = Part('Murloc_Staff', mat)
def sp(y, d=V(0, 0, 0)): return hl(*(V(0, y, 0) + V(0, 0, 0.14 * max(0.0, y) / 1.3) + d))
tube(staff, S_DRIFT, [sp(-0.3), sp(-0.05, V(0.02, 0, 0)), sp(0.45, V(-0.03, 0, 0)), sp(0.95, V(0.03, 0, 0)), sp(1.25)], [0.032, 0.036, 0.034, 0.038, 0.048], HB)
for s in (1, -1):
    tube(staff, S_DRIFT, [sp(1.22), sp(1.33, V(s * 0.08, 0, 0)), sp(1.48, V(s * 0.12, 0, 0)), sp(1.58, V(s * 0.08, 0, 0))], [0.03, 0.026, 0.02, 0.0], HB, sides=5)
staff.build()
F = handslot_mw.to_3x3()
UP, OUTX = (R3 @ UPL).normalized(), (R3 @ XL).normalized()
fwd = UP.cross(OUTX).normalized()
clam = Part('Murloc_Clam', mat)
hinge = V(*sp(1.36))
fan(clam, S_SHELL, hinge, fwd.cross(UP) * 0 + (UP * 0.3 + fwd).normalized(), UP, 0.2, HB)  # the back half, standing up
fan(clam, S_SHELL, hinge + fwd * 0.04, (UP * 0.2 - fwd).normalized(), (UP - fwd * 0.8).normalized(), 0.18, HB)  # the front half, open
# Kelp hanging from the fork: flat-ish ribbons with thickness, swaying down.
for k, (dx, L) in enumerate([(0.1, 0.42), (-0.1, 0.36), (0.02, 0.5)]):
    p = V(*sp(1.3, V(dx, 0, 0)))
    pts = [p + (-UP * L * t) + OUTX * (0.04 * math.sin(t * 6 + k)) for t in (0, 0.33, 0.66, 1.0)]
    tube(clam, S_KELP, [tuple(q) for q in pts], [0.03, 0.035, 0.028, 0.0], HB, sides=4)
clam.build()
pearl = Part('Murloc_Pearl', glow)
ball(pearl, S_SHELL, tuple(hinge + UP * 0.12 - fwd * 0.03), 0.1, HB, rings=6, sides=10)
pearl.build(smooth=True)

# A necklace of shells round his throat, where the jaw meets the chest (placed on the hunched rest).
chest = rig.data.bones['chest']
top = rig.matrix_world @ chest.tail_local; cax = (rig.matrix_world.to_3x3() @ (chest.tail_local - chest.head_local)).normalized()
lace = Part('Murloc_Necklace', mat)
side = V(1, 0, 0); fw = side.cross(cax).normalized()  # (forward, -Y-ish)
fw = -fw if fw.y > 0 else fw
for i in range(9):
    a = math.radians(-80 + 160 * i / 8)
    c = top - cax * 0.12 + (side * math.sin(a) * 0.27 + fw * math.cos(a) * 0.26)
    sw = S_SHELL2 if i % 2 else S_SHELL
    ball(lace, sw, tuple(c), (0.05, 0.05, 0.04) if i % 2 == 0 else (0.035, 0.035, 0.035), {'chest': 1.0}, rings=3, sides=6)
lace.build()

rig.data.pose_position = 'POSE'
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Murloc') and not o.hide_render)
print('TIDESEER triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/murloc_caster.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in bpy.data.objects:
    if o.name.startswith('Murloc') and not o.hide_render and o.name in bpy.context.view_layer.objects: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/murloc_caster.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('TIDESEER exported', os.path.getsize(f'{OUT}/murloc_caster.glb'))
