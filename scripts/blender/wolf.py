# The wolf, rebuilt in the broad Vanilla WoW style on Quaternius's Ultimate Animated Animals wolf (KayKit has no
# quadruped rig): its armature and all twelve clips kept, its mesh reshaped (a longer snout, big swept-back ears, heavy
# paws, the head carried low under high shoulders) and dressed with the look that sells a WoW wolf at phone distance:
# a tall crest of spiky hackles over the neck and shoulders, a ruff at the cheeks and throat, a ridge down the back, a
# bushy spiked tail, black claws, fangs over the lip and amber eyes. Painted through a small gradient atlas (dark saddle,
# pale belly, legs and muzzle; hackles dark at the root, pale at the tip), so the canyons' light brown palette and the Hinterlands' silver-white one are the same mesh with
# another atlas (TINTS in src/ui/models.ts).
#
#   python scripts/blender/wolf.py <Wolf.gltf> <out dir>
# writes <out>/wolf.glb, wolf.blend, wolf_texture.png and the palettes wolf-canyon_texture.png, wolf-silvermane_texture.png, wolf-variant-a/b_texture.png.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
R = random.Random(15)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['AnimalArmature']
body = bpy.data.objects['Wolf']
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

me = body.data
gname = {g.index: g.name for g in body.vertex_groups}
def top(v): return gname[max(v.groups, key=lambda g: g.weight).group] if v.groups else ''
def weight(v, name):
    gi = body.vertex_groups[name].index
    return next((g.weight for g in v.groups if g.group == gi), 0.0)

# ---- 1. Reshape the mesh (in the source's rest pose) ---------------------------------------------------------------
light = set()  # the source's pale faces' vertices (muzzle, chest, belly): kept pale in the paint
for p in me.polygons:
    if me.materials[p.material_index].name == 'Main_Light': light.update(p.vertices)
eye_c = Vector((0, 0, 0)); eyes = set()
for p in me.polygons:
    if me.materials[p.material_index].name == 'Eyes_Black': eyes.update(p.vertices)
for v in me.vertices:
    co = v.co.copy(); t = top(v)
    # A longer, stronger snout: everything in front of the eyes drawn forward, the tip a touch lower.
    if t in ('Head', 'Neck3') and co.y < -2.12:
        f = (-2.12 - co.y)
        co.y -= f * 0.45; co.z -= f * 0.12
    # Ears: half as big again, swept back.
    ew = sum(weight(v, f'Ear{i}.{s}') for i in range(1, 5) for s in 'LR')
    if ew > 0.3:
        s = 1 if co.x > 0 else -1; root = Vector((0.228 * s, -1.91, 2.296))
        tip = Vector((0.346 * s, -2.081, 2.642)); axis = (tip - root).normalized()
        d = (co - root) * 1.5; along = d.dot(axis); lat = d - axis * along; lat.x *= 1.7; lat.y *= 1.3  # broad, not spiky
        co = root + Matrix.Rotation(math.radians(-32), 3, 'X') @ (axis * along + lat)
    # Heavy paws.
    if co.z < 0.24 and t in ('FF.L', 'FF.R', 'FFB.L', 'FFB.R', 'IKFrontLeg.L', 'IKFrontLeg.R', 'IKBackLeg.L', 'IKBackLeg.R'):
        cx = 0.3 if co.x > 0 else -0.3
        co.x = cx + (co.x - cx) * 1.22; co.y = co.y * 1.0
    # Shoulders and neck a little deeper (the hump the hackles sit on).
    if t in ('Torso3', 'Neck1', 'Neck2', 'FrontShoulder.L', 'FrontShoulder.R') and co.z > 1.75:
        co.z += (co.z - 1.75) * 0.35
    v.co = co
# Bigger eyes (they glow amber).
for i in eyes: eye_c += me.vertices[i].co
for s in (1, -1):
    side = [i for i in eyes if me.vertices[i].co.x * s > 0]
    c = sum((me.vertices[i].co for i in side), Vector()) / len(side)
    for i in side: me.vertices[i].co = c + (me.vertices[i].co - c) * 1.35 + Vector((0, -0.01, 0))

# ---- 2. Posture: head carried low, shoulders up (baked into the rest, so every clip keeps it) ------------------------
POSE = {'Neck1': -10, 'Neck2': -6, 'Head': 12, 'Torso3': 4}
for n, deg in POSE.items():
    pb = rig.pose.bones[n]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (math.radians(deg), 0, 0)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = body
for m in list(body.modifiers):
    if m.type == 'ARMATURE': bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
def skin(o):
    m = o.modifiers.new('Armature', 'ARMATURE'); m.object = rig
    o.parent = rig
skin(body)

# ---- 3. The parts: spikes of fur, claws, fangs ------------------------------------------------------------------------
dg = bpy.context.evaluated_depsgraph_get()
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table()
bvh = BVHTree.FromBMesh(bm0)
TRUNK = {'Head', 'Neck1', 'Neck2', 'Neck3', 'Torso', 'Torso2', 'Torso3', 'Back', 'Body', 'Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Tail6', 'Tail7', 'Tail8'}
slices = {}
for v in me.vertices:
    if top(v) in TRUNK: slices.setdefault(round(v.co.y * 10), []).append(v.co.copy())
def centre(y):
    k = round(y * 10)
    for d in (0, 1, -1, 2, -2):
        if k + d in slices:
            pts = slices[k + d]; lo = min(p.z for p in pts); hi = max(p.z for p in pts)
            return Vector((0, y, (lo + hi) / 2)), (hi - lo) / 2
    return Vector((0, y, 1.8)), 0.4

def face_weights(fi, hit):
    f = bm0.faces[fi]; acc = {}
    ds = [max(1e-4, (v.co - hit).length) for v in f.verts]
    for v, d in zip(f.verts, ds):
        for g in me.vertices[v.index].groups:
            acc[g.group] = acc.get(g.group, 0) + g.weight / d
    best = sorted(acc.items(), key=lambda kv: -kv[1])[:4]; tot = sum(w for _, w in best)
    return [(gname[g], w / tot) for g, w in best]

def surface(y, theta, inset=0.03):
    """The body's outer surface at slice y, theta degrees round from the top (+ to the left side)."""
    c, r = centre(y)
    d = Vector((math.sin(math.radians(theta)), 0, math.cos(math.radians(theta))))
    o = c + d * 3
    hit, n, fi, _ = bvh.ray_cast(o, -d)
    if hit is None: return None
    return hit - d * inset, n, fi, hit

class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.uv = []; self.wts = []; self.mat = []
    def spike(self, base, direction, length, width, thick, side, band, weights, bend=Vector((0, 1, 0)), bendk=0.0, u0=0.15, u1=0.95, mat=0):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized()
        n = direction.cross(side).normalized()
        rings = [(0.0, 1.0), (0.4, 0.78), (0.75, 0.42)]
        start = len(self.verts); pos = base.copy(); d = direction.copy()
        idx = []
        for k, (t, w) in enumerate(rings):
            dd = (direction + bend * bendk * t * t).normalized()
            p = base + dd * (length * t)
            ring = []
            for a in range(4):
                ang = a * math.pi / 2
                off = side * math.cos(ang) * width * w + n * math.sin(ang) * thick * w
                ring.append(len(self.verts)); self.verts.append(p + off); self.uv.append((u0 + (u1 - u0) * t, band)); self.wts.append(weights)
            idx.append(ring)
        tipd = (direction + bend * bendk).normalized()
        tip = len(self.verts); self.verts.append(base + tipd * length); self.uv.append((u1, band)); self.wts.append(weights)
        for a, b in zip(idx, idx[1:]):
            for i in range(4):
                j = (i + 1) % 4; self.faces.append((a[i], a[j], b[j], b[i])); self.mat.append(mat)
        for i in range(4):
            self.faces.append((idx[-1][i], idx[-1][(i + 1) % 4], tip)); self.mat.append(mat)
        self.faces.append(tuple(reversed(idx[0]))); self.mat.append(mat)
    def build(self, mats):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = m.uv_layers.new(name='UVMap')
        for p in m.polygons:
            p.material_index = self.mat[p.index]
            for li in p.loop_indices: uvl.data[li].uv = self.uv[m.loops[li].vertex_index]
        for mt in mats: m.materials.append(mt)
        o = bpy.data.objects.new(self.name, m); bpy.context.scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, w in ws:
                vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([vi], w, 'REPLACE')
        skin(o); return o

BACK, UP = Vector((0, 1, 0)), Vector((0, 0, 1))
fur = Part('wolf_fur')
def tuft(y, theta, length, width, lean=0.75, up=0.25, band=1, out=0.6, bendk=0.35, jitter=True):
    s = surface(y, theta)
    if not s: return
    p, n, fi, hit = s
    if jitter: length *= R.uniform(0.85, 1.15)
    d = n * out + BACK * lean + UP * up
    side = Vector((math.cos(math.radians(theta)), 0, -math.sin(math.radians(theta))))
    fur.spike(p, d, length, width, width * 0.45, side, band, face_weights(fi, hit), bend=BACK - UP * 0.4, bendk=bendk)

# The hackles: the crest that peaks over the shoulders, round the top and down the sides of the neck.
for i in range(13):
    y = -1.95 + i * 0.13
    peak = math.exp(-((y + 1.15) / 0.55) ** 2)
    for th in range(-75, 76, 25):
        th2 = th + R.uniform(-7, 7) + (12 if i % 2 else 0)
        fall = math.cos(math.radians(th2) * 0.9)
        tuft(y, th2, (0.34 + 0.55 * peak) * (0.55 + 0.45 * fall), 0.085 + 0.03 * peak, lean=0.85, up=0.35 * fall)
# A ridge down the back to the hips.
for i in range(9):
    y = -0.25 + i * 0.12
    for th in (-28, 0, 28):
        tuft(y, th + R.uniform(-8, 8), 0.26 - i * 0.012, 0.07, lean=1.0, up=0.15)
# The ruff: cheeks and throat.
for y in (-1.95, -1.82, -1.68):
    for th in (85, 105, 125, 150, 180, 210, 235, 255, 275):
        th2 = th + R.uniform(-8, 8)
        tuft(y, th2, 0.3 if 120 < th < 240 else 0.26, 0.075, lean=0.6, up=-0.35, out=0.8)
# Chest shag under the neck.
for y in (-1.55, -1.4, -1.25):
    for th in (150, 180, 210):
        tuft(y, th + R.uniform(-10, 10), 0.24, 0.07, lean=0.35, up=-0.7, out=0.7)
# Elbow tufts at the backs of the front legs and a shag at the thighs.
for s in (1, -1):
    for (y, z, L) in ((-0.78, 1.25, 0.2), (-0.75, 1.05, 0.16)):
        o = Vector((0.35 * s, y + 0.8, z)); hit, n, fi, _ = bvh.ray_cast(o, Vector((0, -1, 0)))
        if hit: fur.spike(hit + Vector((0, 0.02, 0)), n * 0.4 + BACK + Vector((0.2 * s, 0, -0.3)), L, 0.06, 0.03, UP, 1, face_weights(fi, hit))
    for (y, z, L) in ((0.15, 1.45, 0.2), (0.2, 1.25, 0.18)):
        o = Vector((0.9 * s, y, z)); hit, n, fi, _ = bvh.ray_cast(o, Vector((-s, 0, 0)))
        if hit: fur.spike(hit, n * 0.6 + BACK * 0.8 - UP * 0.3, L, 0.07, 0.03, UP, 1, face_weights(fi, hit))
# The tail: bushy, all spikes, longest towards the tip.
for i in range(14):
    y = 1.0 + i * 0.145
    for th in range(0, 360, 60):
        th2 = th + (30 if i % 2 else 0) + R.uniform(-10, 10)
        tuft(y, th2, 0.16 + 0.1 * min(1, i / 6), 0.07, lean=1.1, up=0.0, out=0.55, bendk=0.15)
for k in range(5):  # the brush at the end
    a = k * 72 + 20; d = Vector((math.sin(math.radians(a)) * 0.35, 1, math.cos(math.radians(a)) * 0.35))
    hit, n, fi, _ = bvh.ray_cast(Vector((0, 3.5, 2.05)), Vector((0, -1, 0)))
    if hit: fur.spike(hit - Vector((0, 0.05, 0)), d, 0.3, 0.07, 0.035, UP, 1, face_weights(fi, hit))

# Claws: four black hooks at the front of each paw.
for foot, s in (('FF', 1), ('FF', -1), ('FFB', 1), ('FFB', -1)):
    pts = [v.co for v in me.vertices if top(v) in (f'{foot}.{"L" if s > 0 else "R"}', f'IK{"Front" if foot == "FF" else "Back"}Leg.{"L" if s > 0 else "R"}') and v.co.z < 0.2]
    cx = sum(p.x for p in pts) / len(pts); ymin = min(p.y for p in pts)
    for k in range(4):
        x = cx + (k - 1.5) * 0.07
        hit, n, fi, _ = bvh.ray_cast(Vector((x, ymin - 0.5, 0.06)), Vector((0, 1, 0)))
        if not hit: continue
        fur.spike(hit + Vector((0, 0.03, 0.0)), Vector((0, -1, -0.55)), 0.15, 0.03, 0.026, Vector((1, 0, 0)), 2, face_weights(fi, hit), bend=Vector((0, 0, -1)), bendk=0.8, u0=0.2, u1=0.9)
# Fangs over the lip: a long canine each side and three short teeth behind.
snout = [v.co for v in me.vertices if top(v) == 'Head' and v.co.y < -2.2]
sy_min = min(p.y for p in snout)
for s in (1, -1):
    for k, (dy, L) in enumerate(((0.12, 0.17), (0.22, 0.1), (0.3, 0.09), (0.38, 0.08))):
        y = sy_min + dy
        pts = [p for p in snout if abs(p.y - y) < 0.05]
        if not pts: continue
        zl = min(p.z for p in pts) + 0.04
        hit, n, fi, _ = bvh.ray_cast(Vector((0.6 * s, y, zl)), Vector((-s, 0, 0)))
        if not hit: continue
        fur.spike(hit - Vector((0.015 * s, 0, 0)), Vector((0.1 * s, -0.15, -1)), L, 0.028, 0.022, Vector((0, 1, 0)), 3, face_weights(fi, hit), u0=0.3, u1=0.9)

# ---- 4. Paint: a gradient atlas (u = shade, v = band) -------------------------------------------------------------
BANDS = 8; TEX_W, TEX_H = 512, 512
def band_v(b): return 1 - (b + 0.5) / BANDS
PALETTES = {
    # body: belly/legs/muzzle -> sides -> saddle; hackles: root -> tip; claws; teeth; nose; eyes; mouth
    'wolf': dict(body=['#dcd8cc', '#a29d92', '#615d57', '#3b3935', '#272624'], mane=['#24231f', '#3d3b36', '#6f6a60', '#b9b2a2'],
                 claw=['#0d0d10', '#2c2c33'], teeth=['#d9d2b8', '#f4efdd'], nose=['#111114', '#2a2a2e'], eye=['#ffb21e', '#ffd25a']),
    'wolf-canyon': dict(body=['#f0e2c4', '#d9b98a', '#b08a5a', '#86643e', '#5e4429'], mane=['#5a3f26', '#8a6640', '#c7a473', '#f1e2c2'],  # the red canyons' light brown
                 claw=['#0e0b08', '#2e261e'], teeth=['#dcd2b2', '#f6f0dc'], nose=['#120e0b', '#2c2420'], eye=['#ffb21e', '#ffd25a']),
    'wolf-silvermane': dict(body=['#f6f8fa', '#dde2e7', '#b3bbc4', '#87909b', '#5f6873'], mane=['#59626d', '#8c95a0', '#c6ccd3', '#f7f9fb'],  # the Hinterlands' Silvermane Wolf: silver-white, cool grey streaks
                 claw=['#0b0c10', '#2a2c33'], teeth=['#dcd6c0', '#f7f3e4'], nose=['#0f1014', '#2a2b30'], eye=['#ffb21e', '#ffd25a']),
    'wolf-variant-a': dict(body=['#e2d2b0', '#bfa275', '#8a6a42', '#5d432a', '#3f2c1c'], mane=['#3e2a1a', '#6b4c2e', '#a7865a', '#dcc79e'],  # prairie / coyote
                 claw=['#0e0b08', '#2e261e'], teeth=['#dcd2b2', '#f6f0dc'], nose=['#120e0b', '#2c2420'], eye=['#ffb21e', '#ffd25a']),
    'wolf-variant-b': dict(body=['#7b7a80', '#4a4a50', '#2c2c32', '#1b1b20', '#121216'], mane=['#141418', '#26262c', '#4a4a52', '#7c7c86'],  # black worg-dark
                 claw=['#08080a', '#25252b'], teeth=['#d4ccb2', '#efe8d4'], nose=['#0a0a0c', '#202024'], eye=['#ff3b1e', '#ff8a5a']),
}
def hexc(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)
def ramp(cols, n):
    cs = [hexc(c) for c in cols]; out = np.zeros((n, 3), np.float32)
    for x in range(n):
        t = x / (n - 1) * (len(cs) - 1); i = min(int(t), len(cs) - 2); f = t - i
        out[x] = cs[i] * (1 - f) + cs[i + 1] * f
    return out
def paint(pal):
    img = np.zeros((TEX_H, TEX_W, 3), np.float32); bh = TEX_H // BANDS; rr = np.random.default_rng(3)
    rows = {0: pal['body'], 1: pal['mane'], 2: pal['claw'], 3: pal['teeth'], 4: pal['nose'], 5: pal['eye'], 6: ['#5a1c1e', '#8a3a3a']}
    for b, cols in rows.items():
        r = ramp(cols, TEX_W)
        blk = np.repeat(r[None], bh, 0)
        # Brushwork: soft horizontal streaks, so the shading reads hand-painted rather than airbrushed.
        streak = rr.normal(0, 6, (bh, TEX_W // 16)).repeat(16, 1)
        blk = blk + streak[..., None] * (0.6 if b < 2 else 0.2)
        img[b * bh:(b + 1) * bh] = blk
    img[7 * bh:] = img[:bh]
    return np.clip(img, 0, 255).astype(np.uint8)
def save_png(arr, path):
    h, w, _ = arr.shape; im = bpy.data.images.new(os.path.basename(path), w, h, alpha=True)
    px = np.concatenate([arr[::-1].astype(np.float32) / 255, np.ones((h, w, 1), np.float32)], 2)
    im.pixels[:] = px.ravel(); im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im

for k, pal in PALETTES.items():
    p = f'{OUT}/{k}_texture.png'; img = save_png(paint(pal), p)
TEX = bpy.data.images.load(f'{OUT}/wolf_texture.png'); TEX.name = 'wolf_texture'

mat = bpy.data.materials.new('wolf'); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0
tn = mat.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = TEX; tn.interpolation = 'Linear'
mat.node_tree.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])
glow = bpy.data.materials.new('wolf_glow'); glow.use_nodes = True
gb = glow.node_tree.nodes['Principled BSDF']
gt = glow.node_tree.nodes.new('ShaderNodeTexImage'); gt.image = TEX
glow.node_tree.links.new(gt.outputs['Color'], gb.inputs['Base Color']); glow.node_tree.links.new(gt.outputs['Color'], gb.inputs['Emission Color'])
gb.inputs['Emission Strength'].default_value = 0.8

# The body's UVs: a shade per vertex from where it sits (top of the trunk dark, underneath and down the legs pale).
LEGS = ('Leg', 'FF', 'FFB', 'Shoulder')
shade = {}
for v in me.vertices:
    t = top(v); co = v.co
    if any(k in t for k in LEGS) and 'Torso' not in t:
        u = max(0.04, min(0.5, (co.z - 0.25) / 1.4 * 0.55))
        if co.z > 1.35: c, r = centre(co.y); u = max(u, 0.5 + 0.5 * (co.z - c.z) / max(r, 0.2))
    else:
        c, r = centre(co.y); h = (co.z - c.z) / max(r, 0.15)
        u = 0.5 + 0.55 * h
        if t == 'Head' and co.y < -2.05: u = min(u, 0.25 + 0.9 * max(0, co.z - 2.05))  # pale muzzle, darker bridge
    if v.index in light: u *= 0.45
    u += R.uniform(-0.06, 0.06)
    shade[v.index] = max(0.02, min(0.98, u))
uvl = me.uv_layers.new(name='UVMap')
mat_of = {}
for p in me.polygons:
    src = me.materials[p.material_index].name
    for li in p.loop_indices:
        vi = me.loops[li].vertex_index
        if src == 'Nose': uvl.data[li].uv = (0.4, band_v(4))
        elif src == 'Eyes_Black': uvl.data[li].uv = (0.5, band_v(5))
        else: uvl.data[li].uv = (shade[vi], band_v(0))
    mat_of[p.index] = 1 if src == 'Eyes_Black' else 0
me.materials.clear(); me.materials.append(mat); me.materials.append(glow)
for p in me.polygons: p.material_index = mat_of[p.index]
fur.uv = [(u, band_v(b)) for u, b in fur.uv]
fo = fur.build([mat])
# A touch of the saddle's mottle on the hackles' roots: none needed (they start at the saddle's own shade).
for o in (body, fo):
    for p in o.data.polygons: p.use_smooth = False
body.name = 'wolf_body'

# ---- 5. Export -----------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, fo))
print('TRIANGLES', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/wolf.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in (rig, body, fo): o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/wolf.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/wolf.glb')
