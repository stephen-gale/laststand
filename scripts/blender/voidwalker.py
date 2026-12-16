# Builds the Bound Voidwalker (the game's own take on Classic WoW's voidwalkers: the warlock's hulking blue demon of
# shadow, and the Voidwalker Minions the Dark Strand and the satyrs' hellcallers call up in Ashenvale and Felwood) in
# Blender, headless, on KayKit's Barbarian's rig and every one of the Adventurers' animations; none of his meshes is
# kept. The rig is hunched and drawn out first (the hips lifted off the ground, the spine bowed forward, the head sunk
# low between the shoulders and the arms lengthened, all baked into the rest pose as the apparition's), then one smooth
# body of shadow is grown round it from metaballs: a great humped back and shoulders, a small head with a heavy brow
# set low and forward, long thick arms ending in big three-taloned hands, and no legs: the waist runs down into a tail
# of smoke narrowing to a point that just brushes the ground. Two chunky bronze bracers, each set with a glowing green
# stone and a row of short spikes, bind the forearms (Classic's look, and his read at phone distance); two pale eyes
# glow under the brow. The body's material is `voidwalker_body_lit`: the game draws it a little self-lit, as the
# voidwalker's faint inner light, so he never sinks into a dark zone (src/ui/models.ts).
# (Reference brief: mobs/voidwalker/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/voidwalker.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/voidwalker.glb (every clip), <out>/voidwalker.blend and <out>/voidwalker_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Matrix, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nelfkit import V, rgb, ss, load, set_aside, Part, blade, tube, glow_material, export, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
NAME = 'voidwalker'
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
P = 'Void'

rig = load(SRC, f'{P}_Rig')
set_aside([o.name for o in bpy.data.objects if o.type == 'MESH'])

# ---- The rig hunched and drawn out (baked into the rest pose; the clips key every bone relative to its rest) ----
RISE = 0.3      # (the hips lifted: the tail fills the gap)
HUNCH = 16      # (degrees the spine bows forward)
SINK = 0.1      # (the head sunk between the shoulders)
rig.data.pose_position = 'POSE'
R = rig.matrix_world
hb = rig.pose.bones['hips']; hb.matrix = R.inverted() @ Matrix.Translation((0, 0, RISE)) @ R @ hb.matrix
bpy.context.view_layer.update()
SCALE = {'spine': (1.15, 1.05, 1.15), 'upperarm.l': (1, 1.2, 1), 'lowerarm.l': (1, 1.3, 1), 'upperarm.r': (1, 1.2, 1), 'lowerarm.r': (1, 1.3, 1)}
for n, sc in SCALE.items():
    for ch in rig.data.bones[n].children: ch.inherit_scale = 'NONE'
    rig.pose.bones[n].scale = sc
def tilt(n, deg):  # (a bone turned about the world's X axis: positive leans its tip forward, towards -Y)
    pb = rig.pose.bones[n]; m = pb.matrix.copy()
    head = m.to_translation()
    rot = Matrix.Translation(head) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-head)
    pb.matrix = R.inverted() @ rot @ R @ m
    bpy.context.view_layer.update()
tilt('spine', HUNCH * 0.55); tilt('chest', HUNCH * 0.45)
tilt('head', -HUNCH * 0.9)  # (the head kept looking ahead)
hd = rig.pose.bones['head']; hd.matrix = R.inverted() @ Matrix.Translation((0, -0.04, -SINK)) @ R @ hd.matrix
for n in ('upperarm.l', 'upperarm.r'): tilt(n, -HUNCH * 0.8)  # (the arms kept level, out to the sides)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE')
bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones:
    pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for n in SCALE:
    for ch in rig.data.bones[n].children: ch.inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local
HIPS, SPINE, CHEST, HEAD, HTOP = bh('hips'), bh('spine'), bh('chest'), bh('head'), bt('head')
SH, EL, WR, HT = bh('upperarm.l'), bh('lowerarm.l'), bh('hand.l'), bt('hand.l')
f = lambda p: tuple(round(x, 2) for x in p)
print('VOID hips', f(HIPS), 'chest', f(CHEST), 'head', f(HEAD), f(HTOP), 'shoulder', f(SH), 'elbow', f(EL), 'wrist', f(WR), 'hand', f(HT))

# ---- The texture: one atlas (8 x 4 swatches) ----
SIZE = 1024; SW = SIZE // 8; SHh = SIZE // 4
img = np.zeros((SIZE, SIZE, 3), np.float32)
vv, uu = np.linspace(0, 1, SHh)[:, None], np.linspace(0, 1, SW)[None, :]
def put(sw, col):  # (row 0 of the image is the atlas's top: v = 1)
    r, c = sw
    img[r * SHh:(r + 1) * SHh, c * SW:(c + 1) * SW] = np.clip(np.flipud(np.broadcast_to(col, (SHh, SW, 3))), 0, 1)
def mix(a, b, t): return a[None, None] * (1 - t[..., None]) + b[None, None] * t[..., None]
def bump(x, c, w): return np.exp(-((x - c) / w) ** 2)
rng = np.random.default_rng(7)
def blotch(cells=(6, 10), amt=0.08):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], SHh); xi = np.linspace(0, cells[0], SW)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    return 1 + ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy - 0.5) * 2 * amt
SMOKE, DEEP, MID, LIGHT, RIM = rgb(10, 8, 34), rgb(26, 22, 96), rgb(50, 54, 172), rgb(92, 106, 228), rgb(160, 176, 255)
S_BODY, S_ARM, S_CLAW, S_BRONZE, S_DARKBRONZE, S_HEAD = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5)
# the body (u round it, 0.75 = the front; v = height, 0 at the tail's tip, 1 at the top of the hump): the blue of the
# chest and shoulders brightest on top (the light from above), darkening down the waist into the near-black smoke of
# the tail; on the front, a broad chest cleft, the shadows under the pecs and two rows of belly ridges painted in
fr = np.minimum(np.abs(uu - 0.75), 1 - np.abs(uu - 0.75))   # (distance round from the front)
H_CHEST, H_WAIST = 0.8, 0.6    # (the v of the pecs' lower edge and of the waist: set from the mesh below)
def body_swatch(hc, hw):
    up = ss(0.15, 0.95, vv) + 0 * uu
    t = 0.12 + 0.68 * up + 0.25 * ss(0.85, 1.0, vv)
    front = 1 - ss(0.05, 0.2, fr)
    t = t - 0.35 * front * bump(vv, hc - 0.01, 0.018) * (1 - bump(fr, 0, 0.012))        # (under the pecs)
    t = t - 0.3 * front * bump(fr, 0, 0.01) * ss(hw - 0.05, hw + 0.05, vv) * (1 - ss(hc + 0.02, hc + 0.08, vv))  # (the cleft, up to the chest)
    for k in range(3):                                                               # (belly ridges)
        z = hw + (hc - hw) * (k + 0.5) / 3.2
        t = t - 0.1 * (1 - ss(0.03, 0.06, fr)) * bump(vv, z, 0.012)
    t = t * blotch()
    col = mix(SMOKE, DEEP, ss(0.0, 0.4, t)) * (1 - ss(0.35, 0.65, t))[..., None] + mix(DEEP, MID, ss(0.35, 0.7, t)) * (ss(0.35, 0.65, t) * (1 - ss(0.7, 1.0, t)))[..., None] \
        + mix(MID, LIGHT, ss(0.7, 1.05, t)) * ss(0.7, 1.0, t)[..., None]
    col = col + (RIM[None, None] - col) * (0.5 * ss(1.0, 1.25, t))[..., None]
    return col
# arms (u round, v along from the shoulder 0 to the fingertips 1): blue, lit along the top, darker underneath
t = 0.62 + 0.3 * np.cos(2 * math.pi * (uu - 0.25)) * 0.7 - 0.12 * ss(0.85, 1.0, vv)
t = t * blotch((4, 8), 0.06)
put(S_ARM, mix(DEEP, MID, ss(0.3, 0.7, t)) * (1 - ss(0.75, 1.0, t))[..., None] + mix(MID, LIGHT, ss(0.75, 1.0, t)) * ss(0.75, 1.0, t)[..., None])
# the head (v = how far round from the front of the face, 0 at its middle, 1 where it sinks into the body): the face lit,
# the brow lighter, darkening to a deep crease all round, so the head stands out of the shoulders
t = 0.95 - 0.25 * ss(0.3, 0.75, vv) - 0.55 * ss(0.75, 1.0, vv) + 0.12 * bump(uu, 0.25, 0.1) * (1 - ss(0.2, 0.6, vv)) + 0 * uu
put(S_HEAD, mix(SMOKE, DEEP, ss(0.0, 0.4, t)) * (1 - ss(0.35, 0.65, t))[..., None] + mix(DEEP, MID, ss(0.35, 0.75, t)) * (ss(0.35, 0.65, t) * (1 - ss(0.75, 1.05, t)))[..., None]
    + mix(MID, LIGHT, ss(0.75, 1.1, t)) * ss(0.75, 1.05, t)[..., None])
# talons: violet-black at the root, lighter towards the point
put(S_CLAW, mix(rgb(22, 14, 50), rgb(130, 120, 220), ss(0.2, 1.0, vv) + 0 * uu))
# bronze: worn gold, the rims lit, the hollows dark (v across the band, u round it)
edge = np.maximum(bump(vv, 0.06, 0.07), bump(vv, 0.94, 0.07))
t = 0.55 + 0.35 * edge - 0.2 * bump(vv, 0.5, 0.12) + 0 * uu
t = t * blotch((5, 5), 0.1)
put(S_BRONZE, mix(rgb(86, 48, 18), rgb(214, 150, 58), ss(0.3, 0.8, t)) + (rgb(255, 222, 140)[None, None] - mix(rgb(86, 48, 18), rgb(214, 150, 58), ss(0.3, 0.8, t))) * ss(0.82, 1.0, t)[..., None])
put(S_DARKBRONZE, mix(rgb(52, 26, 12), rgb(150, 96, 40), ss(0.0, 1.0, vv) + 0 * uu))
from PIL import Image
def save_tex():
    Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{NAME}_texture.png')
def textured(n, tex, strength):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.75
    tx = N('ShaderNodeTexImage'); tx.image = tex
    L(tx.outputs['Color'], b.inputs['Base Color'])
    if strength:
        L(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    L(b.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    return m
put(S_BODY, body_swatch(H_CHEST, H_WAIST)); save_tex()
tex = bpy.data.images.load(os.path.abspath(f'{OUT}/{NAME}_texture.png')); tex.name = f'{NAME}_texture'
body_mat = textured(f'{NAME}_body_lit', tex, 0.15)
eyes = glow_material(f'{NAME}_eye_glow', (0.78, 0.86, 1.0), 1.4)
gem = glow_material(f'{NAME}_gem_glow', (0.25, 1.0, 0.35), 1.0)

def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ---- The body of shadow: metaballs along the hunched skeleton ----
scene = bpy.context.scene
mb = bpy.data.metaballs.new('Shadow'); mb.resolution = 0.03; mb.render_resolution = 0.03; mb.threshold = 0.6
mbo = bpy.data.objects.new('Shadow', mb); scene.collection.objects.link(mbo)
def blob(c, r, sx=1, sy=1, sz=1, neg=False):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0; e.use_negative = neg
def chain(pts, radii, n=8, sx=1.0, sy=1.0):
    for i in range(len(pts) - 1):
        for k in range(n):
            t = k / n
            blob(pts[i].lerp(pts[i + 1], t), radii[i] + (radii[i + 1] - radii[i]) * t, sx, sy, 1)
    blob(pts[-1], radii[-1], sx, sy, 1)
CT = bt('chest')
# the chest and the great hump of the back, broad and deep, the shoulders rising almost to the top of the head
blob(CHEST + V(0, -0.04, 0.12), 0.27, 1.45, 0.95, 1.0)
blob(CHEST + V(0, 0.12, 0.2), 0.27, 1.35, 1.0, 0.95)
for s in (-1, 1):
    blob(V(s * 0.16, CHEST.y - 0.14, CHEST.z + 0.08), 0.15, 1.15, 0.8, 0.85)            # (pecs)
    blob(V(s * (SH.x + 0.06), SH.y + 0.02, SH.z + 0.05), 0.2, 1.0, 1.0, 1.0)           # (deltoids)
    blob(V(s * (SH.x - 0.06), SH.y + 0.12, SH.z + 0.1), 0.17, 1.0, 1.0, 1.0)           # (the trapezius into the hump)
# the waist, drawn in, and the tail of smoke: down to a point at the ground, a little back and then forward again
tail = [SPINE + V(0, 0.02, 0.12), HIPS + V(0, 0.04, 0.05), HIPS + V(0, 0.08, -0.22), V(0, 0.1, 0.36), V(0, 0.07, 0.18), V(0, 0.02, 0.05), V(0, -0.02, 0.0)]
chain(tail, [0.2, 0.17, 0.12, 0.08, 0.055, 0.03, 0.01], n=7, sx=1.15, sy=0.95)
# the arms: long, thick, the forearms swelling towards the wrist under the bracers, the hands big
for s in (-1, 1):
    m = lambda p: V(s * p.x, p.y, p.z)
    chain([m(SH), m(EL.lerp(SH, 0.25)), m(EL)], [0.13, 0.12, 0.095], n=6)
    blob(m(SH.lerp(EL, 0.45)) + V(0, 0, 0.04), 0.11, 1.4, 1.0, 1.0)                    # (the biceps' bulk)
    chain([m(EL), m(EL.lerp(WR, 0.45)), m(WR)], [0.095, 0.115, 0.1], n=6)
    blob(m(WR.lerp(HT, 0.55)), 0.11, 1.15, 1.0, 0.6)                                   # (the hand, broad and flat)
# the head: small and low, set forward between the shoulders, a heavy brow and a blunt jaw
HC = HEAD + V(0, -0.2, 0.04)
blob(HC, 0.14, 1.0, 1.0, 1.0)
blob(HC + V(0, -0.07, 0.05), 0.1, 1.7, 0.8, 0.45)        # (the brow ridge)
blob(HC + V(0, -0.06, -0.07), 0.09, 1.2, 0.9, 0.7)       # (the jaw)
blob(HEAD + V(0, -0.08, 0.0), 0.15, 1.2, 1.0, 0.8)       # (the neck, sunk into the hump)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = f'{P}_Body'
body = bpy.data.objects.new(f'{P}_Body', me); scene.collection.objects.link(body)
bpy.data.objects.remove(mbo)
bpy.context.view_layer.objects.active = body
for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.02)), ('SMOOTH', dict(factor=0.6, iterations=3)), ('DECIMATE', dict(ratio=0.09))):
    mo = body.modifiers.new(kind, kind)
    for k, x in kw.items(): setattr(mo, k, x)
    bpy.ops.object.modifier_apply(modifier=mo.name)
smooth(body)
body.data.materials.append(body_mat)
front = min(v.co.y for v in body.data.vertices if abs(v.co.z - (HC.z + 0.02)) < 0.04 and abs(v.co.x) < 0.05)
print('VOID face front', round(front, 3), 'tris', len(body.data.polygons))
# UVs: the trunk round its axis (u, from the front at 0.75) and up it (v); the arms and hands round and along the arm
uvm = body.data.uv_layers.new(name='UVMap')
zs = [v.co.z for v in body.data.vertices]; z0, z1 = min(zs), max(zs)
H_CHEST = (CHEST.z - 0.08 - z0) / (z1 - z0); H_WAIST = (HIPS.z + 0.05 - z0) / (z1 - z0)
put(S_BODY, body_swatch(H_CHEST, H_WAIST)); save_tex(); tex.reload(); tex.pack()
ARMX = SH.x + 0.12
def arm_uv(co):
    x = abs(co.x); along = (x - SH.x) / (HT.x + 0.05 - SH.x)
    c = SH.lerp(HT, max(0.0, min(1.0, along)))
    return (math.atan2(co.z - c.z, co.y - c.y) / (2 * math.pi)) % 1.0, max(0.0, min(1.0, along))
HEADR = 0.2
def head_uv(co):  # (round the face's forward axis, and how far from its middle)
    d = co - (HC + V(0, 0.03, 0)); dl = max(d.length, 1e-4)
    return (math.atan2(d.z, d.x) / (2 * math.pi)) % 1.0, min(1.0, math.acos(max(-1.0, min(1.0, -d.y / dl))) / (math.pi * 0.5))
for p in body.data.polygons:
    if (p.center - HC).length < HEADR and p.center.y < HC.y + 0.06:
        cu = head_uv(p.center)[0]
        for li in p.loop_indices:
            u, v = head_uv(body.data.vertices[body.data.loops[li].vertex_index].co)
            if abs(u - cu) > 0.5: u += 1 if u < cu else -1
            uvm.data[li].uv = swatch_uv(S_HEAD, min(1.0, max(0.0, u)), min(0.99, max(0.01, v)))
        continue
    on_arm = abs(p.center.x) > ARMX
    cu = (arm_uv(p.center)[0] if on_arm else (math.atan2(p.center.y, p.center.x) / (2 * math.pi)) % 1.0)
    for li in p.loop_indices:
        co = body.data.vertices[body.data.loops[li].vertex_index].co
        if on_arm: u, v = arm_uv(co); sw = S_ARM
        else: u = (math.atan2(co.y, co.x) / (2 * math.pi)) % 1.0; v = (co.z - z0) / (z1 - z0); sw = S_BODY
        if abs(u - cu) > 0.5: u += 1 if u < cu else -1  # (no face wraps round the seam)
        uvm.data[li].uv = swatch_uv(sw, min(1.0, max(0.0, u)), min(0.99, max(0.01, v)))
# weights: each vertex to its two nearest bones, blended by distance
BONES = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'hand.r']
segs = {n: (bh(n), bt(n)) for n in BONES}
segs['hips'] = (V(0, 0.05, -1.0), bh('spine'))  # (the tail hangs from the hips)
segs['head'] = (bh('head') + V(0, -0.12, 0), bh('head') + V(0, -0.22, 0.3))
def dseg(p, a, b):
    d = b - a; t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared)); return (p - (a + d * t)).length
groups = {n: body.vertex_groups.new(name=n) for n in BONES}
for v in body.data.vertices:
    ds = sorted((dseg(v.co, *segs[n]), n) for n in BONES)
    (d0, n0), (d1, n1) = ds[0], ds[1]
    w0 = 1 / max(d0, 1e-3) ** 4; w1 = 1 / max(d1, 1e-3) ** 4
    if ('arm' in n0 or 'hand' in n0) != ('arm' in n1 or 'hand' in n1) and 'upperarm' not in n0 + n1: w1 = 0   # (no hand or forearm tugging the chest)
    if 'head' in (n0, n1) and abs(v.co.x) > 0.2: w0, w1 = (w0, 0) if n0 != 'head' else (0, w1)          # (the shoulders stay off the head)
    if w0 == 0: n0, w0, n1, w1 = n1, w1, n0, 0
    groups[n0].add([v.index], w0 / (w0 + w1), 'REPLACE')
    if w1: groups[n1].add([v.index], w1 / (w0 + w1), 'REPLACE')
body.parent = rig
body.modifiers.new('Armature', 'ARMATURE').object = rig

# ---- Two pale eyes glowing under the brow ----
EZ = HC.z + 0.015
ey = Part(f'{P}_Eye_L', rig, eyes)
blade(ey, (3, 7), (0.03, front + 0.014, EZ), V(1, 0.3, 0.22), V(0, 0, 1), 0.1, 0.05, t=0.03, bones={'head': 1.0},
      bend=V(0, 0.015, 0), profile=(0.7, 1.0, 0.9, 0.5, 0.0))
smooth(ey.build()); smooth(ey.build(mirror=True))

# ---- The bracers: chunky bronze cuffs on each forearm, flared at the wrist, a green stone on top, short spikes ----
def radius_at(c, axis):  # (the body's radius round the arm's axis at c, measured on the mesh)
    best = 0.0
    for v in body.data.vertices:
        d = v.co - c
        if v.co.x > 0 and abs(d.dot(axis)) < 0.03: best = max(best, (d - axis * d.dot(axis)).length)
    return best
AX = (WR - EL).normalized()
br = Part(f'{P}_Bracer_L', rig, body_mat)
r0 = radius_at(EL.lerp(WR, 0.35), AX); r1 = radius_at(EL.lerp(WR, 0.92), AX)
print('VOID forearm radii', round(r0, 3), round(r1, 3))
ring_pts = [EL.lerp(WR, 0.4), EL.lerp(WR, 0.45), EL.lerp(WR, 0.65), EL.lerp(WR, 0.86), EL.lerp(WR, 0.95), EL.lerp(WR, 0.99)]
ring_r = [r0 - 0.005, r0 + 0.02, r0 + 0.02, r1 + 0.025, r1 + 0.04, r1 + 0.02]
tube(br, S_BRONZE, [tuple(p) for p in ring_pts], ring_r, {'lowerarm.l': 1.0}, sides=10)
tube(br, S_DARKBRONZE, [tuple(p) for p in ring_pts], [r - 0.02 for r in ring_r], {'lowerarm.l': 1.0}, sides=10)  # (its inside)
# raised rims at both ends
for c, r in ((EL.lerp(WR, 0.44), r0 + 0.035), (EL.lerp(WR, 0.95), r1 + 0.055)):
    tube(br, S_BRONZE, [tuple(c - AX * 0.022), tuple(c), tuple(c + AX * 0.022)], [r - 0.012, r, r - 0.012], {'lowerarm.l': 1.0}, sides=12)
# the stone's setting: a diamond plate on top (+Z: the outside of the forearm once the arm hangs)
GC = EL.lerp(WR, 0.62)
gr = radius_at(GC, AX) + 0.025
tube(br, S_DARKBRONZE, [tuple(GC + V(0, 0, gr - 0.01) - AX * 0.11), tuple(GC + V(0, 0, gr + 0.01)), tuple(GC + V(0, 0, gr - 0.01) + AX * 0.11)],
     [0.0, 0.1, 0.0], {'lowerarm.l': 1.0}, sides=4, flat=0.35, up=V(0, 0, 1))
# short spikes round the wrist end, pointing back along the arm and out
for k in range(3):
    a = math.radians(-55 + 55 * k)
    o = V(0, -math.sin(a), math.cos(a))
    root = EL.lerp(WR, 0.85) + o * (r1 + 0.02)
    blade(br, S_BRONZE, tuple(root), o * 1.0 - AX * 0.45, AX, 0.1, 0.06, t=0.05, bones={'lowerarm.l': 1.0}, bend=-AX * 0.05,
          profile=(1.0, 0.85, 0.6, 0.3, 0.0))
smooth(br.build()); smooth(br.build(mirror=True))
gm = Part(f'{P}_Gem_L', rig, gem)
tube(gm, (3, 7), [tuple(GC + V(0, 0, gr + 0.01) - AX * 0.085), tuple(GC + V(0, 0, gr + 0.05)), tuple(GC + V(0, 0, gr + 0.01) + AX * 0.085)],
     [0.0, 0.06, 0.0], {'lowerarm.l': 1.0}, sides=4, flat=0.55, up=V(0, 0, 1))
gm.build(); gm.build(mirror=True)

# ---- Talons: three big curved claws off each hand and a thumb ----
cl = Part(f'{P}_Claws_L', rig, body_mat)
hx, hz = HT.x - 0.02, HT.z
for j, yy in enumerate((-0.06, 0.0, 0.06)):
    L = 0.24 if j == 1 else 0.21
    tube(cl, S_CLAW, [(hx - 0.04, HT.y + yy, hz), (hx + L * 0.45, HT.y + yy * 1.15, hz - 0.01), (hx + L * 0.8, HT.y + yy * 1.25, hz - 0.07), (hx + L, HT.y + yy * 1.3, hz - 0.15)],
         [0.042, 0.036, 0.022, 0.0], {'hand.l': 1.0}, sides=6)
tube(cl, S_CLAW, [(hx - 0.12, HT.y - 0.07, hz), (hx - 0.06, HT.y - 0.15, hz - 0.02), (hx - 0.02, HT.y - 0.2, hz - 0.09)], [0.036, 0.024, 0.0], {'hand.l': 1.0}, sides=6)
smooth(cl.build()); smooth(cl.build(mirror=True))

export(rig, P, OUT, NAME)
