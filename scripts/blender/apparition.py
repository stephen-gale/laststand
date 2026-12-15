# Builds the Starfallen Apparition (the game's own take on Classic WoW's Highborne apparitions, the hooded ghosts of
# Dire Maul's halls and Darkshore's ruins) in Blender, headless, on KayKit's hooded Rogue's rig and every one of the
# Adventurers' animations; none of her meshes is kept (Steve, 2026-12-15: "less like a humanoid ghost and more like
# energy"). The rig is drawn out tall first (the hips lifted, the spine and arms lengthened, baked into the rest pose as
# the troll's), then one smooth body of light is grown round it from metaballs: a peaked cowl, a chest of light drawn
# in at the waist and running down into a tail that narrows to three glowing bands and sweeps back over the ground, curling up to a
# point, long thin arms of light ending in long talons, streamers trailing from the forearms and the waist, ribbons of
# light winding round the body and the forearms, the light streaked in spirals (Steve: "more swirly, but not like an
# elemental": still a hooded figure). No face: two eyes glow out of the cowl's light. The body's material is `apparition_energy_lit`: the game draws it
# self-lit and a little see-through (src/ui/models.ts).
# (Reference brief: mobs/apparition/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/apparition.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/apparition.glb (every clip), <out>/apparition.blend and <out>/apparition_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nelfkit import V, rgb, ss, load, set_aside, Part, blade, tube, shell, glow_material, export, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
NAME = 'apparition'
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue_Hooded.glb'
P = 'Ghost'

rig = load(SRC, f'{P}_Rig')
set_aside([o.name for o in bpy.data.objects if o.type == 'MESH'])

# ---- The rig drawn out: hips lifted RISE (the tail fills the gap), spine and arms longer (baked into the rest pose;
# the clips key every bone relative to its rest, so they play on the new proportions) ----
RISE = 0.5
rig.data.pose_position = 'POSE'
R = rig.matrix_world
hb = rig.pose.bones['hips']; hb.matrix = R.inverted() @ Matrix.Translation((0, 0, RISE)) @ R @ hb.matrix
bpy.context.view_layer.update()
SCALE = {'spine': (1, 1.18, 1), 'upperarm.l': (1, 1.2, 1), 'lowerarm.l': (1, 1.35, 1), 'upperarm.r': (1, 1.2, 1), 'lowerarm.r': (1, 1.35, 1)}
for n, sc in SCALE.items():
    for ch in rig.data.bones[n].children: ch.inherit_scale = 'NONE'
    rig.pose.bones[n].scale = sc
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
HIPS, CHEST, HEAD = bh('hips'), bh('chest'), bh('head')
SH, EL, WR, HT = bh('upperarm.l'), bh('lowerarm.l'), bh('hand.l'), bt('hand.l')
print('GHOST hips', tuple(round(x, 2) for x in HIPS), 'chest', tuple(round(x, 2) for x in CHEST), 'head', tuple(round(x, 2) for x in HEAD),
      'shoulder', tuple(round(x, 2) for x in SH), 'elbow', tuple(round(x, 2) for x in EL), 'wrist', tuple(round(x, 2) for x in WR), 'hand', tuple(round(x, 2) for x in HT))

# ---- The texture: one atlas (8 x 4 swatches), light in streaks ----
SIZE = 1024; SW = SIZE // 8; SHh = SIZE // 4
img = np.zeros((SIZE, SIZE, 3), np.float32)
DEEP, MID, BRIGHT, WHITE = rgb(14, 92, 124), rgb(40, 180, 214), rgb(110, 236, 240), rgb(226, 255, 252)
vv, uu = np.linspace(0, 1, SHh)[:, None], np.linspace(0, 1, SW)[None, :]
def put(sw, col):  # (row 0 of the image is the atlas's top: v = 1)
    r, c = sw
    img[r * SHh:(r + 1) * SHh, c * SW:(c + 1) * SW] = np.clip(np.flipud(np.broadcast_to(col, (SHh, SW, 3))), 0, 1)
def mix(a, b, t): return a[None, None] * (1 - t[..., None]) + b[None, None] * t[..., None]
def streaks(n, warp, ph=0.0):
    return 0.5 + 0.5 * np.sin(uu * 2 * math.pi * n + warp * np.sin(vv * 9 + ph) + ph)
def spiral(n, twist, ph=0.0):  # (bands winding round the body as they rise: u runs round it, v up it)
    return 0.5 + 0.5 * np.sin(2 * math.pi * (uu * n + vv * twist) + ph)
S_BODY, S_TRAIL, S_CLAW, S_RIBBON = (0, 0), (0, 1), (0, 2), (0, 3)
# the body (v = height, 0 at the ground, 1 at the cowl's tip): streaks of light running up it, brightest at the flare,
# the chest and the cowl, dimmest through the tail, where it is most see-through
st = 0.1 + 0.9 * spiral(3, 4.0) ** 2 * (0.55 + 0.45 * spiral(7, 6.0, 1.3))
level = 0.6 + 0.45 * (1 - ss(0.0, 0.16, vv)) - 0.25 * ss(0.12, 0.25, vv) * (1 - ss(0.3, 0.5, vv)) + 0.1 * ss(0.5, 0.7, vv)
t = np.clip(level * (0.45 + 0.8 * st), 0, 1.2)
col = mix(DEEP, MID, np.clip(t * 1.6, 0, 1)) * (1 - ss(0.6, 1.0, t))[..., None] + mix(MID, BRIGHT, ss(0.6, 1.0, t)) * ss(0.6, 1.0, t)[..., None]
col = col + (WHITE[None, None] - col) * ss(0.95, 1.2, t)[..., None]
put(S_BODY, col)
# streamers: bright at the root, fading out to the tips (v along the streamer)
t = (1 - ss(0.2, 1.0, vv)) * (0.6 + 0.4 * streaks(3, 1.0))
put(S_TRAIL, mix(DEEP, BRIGHT, np.clip(t * 1.2, 0, 1)))
put(S_CLAW, mix(BRIGHT, WHITE, ss(0.3, 1.0, vv) + 0 * uu))
# ribbons: bright down the middle, fading at the edges and at both ends (u across, v along)
t = (1 - ss(0.55, 1.0, np.abs(uu - 0.5) * 2)) * ss(0.0, 0.15, vv) * (1 - ss(0.75, 1.0, vv))
put(S_RIBBON, mix(MID, WHITE, np.clip(t * 1.1, 0, 1)))
from PIL import Image
Image.fromarray((img * 255 + 0.5).astype(np.uint8)).save(f'{OUT}/{NAME}_texture.png')
tex = bpy.data.images.load(os.path.abspath(f'{OUT}/{NAME}_texture.png')); tex.name = f'{NAME}_texture'; tex.pack()
def textured(n, strength):
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    b = N('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8
    tx = N('ShaderNodeTexImage'); tx.image = tex
    L(tx.outputs['Color'], b.inputs['Base Color'])
    if strength:
        L(tx.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    L(b.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    return m
energy = textured(f'{NAME}_energy_lit', 1.0)
eyes = glow_material(f'{NAME}_eye_glow', (1.0, 1.0, 1.0), 1.6)
bands = glow_material(f'{NAME}_glow', (0.35, 1.0, 0.9), 1.0)

def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ---- The body of light: metaballs along the drawn-out skeleton ----
scene = bpy.context.scene
mb = bpy.data.metaballs.new('Light'); mb.resolution = 0.03; mb.render_resolution = 0.03; mb.threshold = 0.6
mbo = bpy.data.objects.new('Light', mb); scene.collection.objects.link(mbo)
def blob(c, r, sx=1, sy=1, sz=1):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = 2.0
def chain(pts, radii, n=8, sx=1.0, sy=1.0):
    for i in range(len(pts) - 1):
        for k in range(n):
            t = k / n
            blob(pts[i].lerp(pts[i + 1], t), radii[i] + (radii[i + 1] - radii[i]) * t, sx, sy, 1)
    blob(pts[-1], radii[-1], sx, sy, 1)
# the trunk: chest down to the waist and the tail, leaning back a little as it goes down
trunk = [V(0, 0.0, CHEST.z + 0.16), V(0, 0.0, CHEST.z - 0.05), V(0, 0.02, HIPS.z + 0.05), V(0, 0.05, HIPS.z - 0.3),
         V(0, 0.08, 0.62), V(0, 0.08, 0.36), V(0, 0.08, 0.2)]
chain(trunk, [0.2, 0.19, 0.13, 0.1, 0.075, 0.06, 0.05], n=7, sx=1.1, sy=0.85)
# the foot: no legs and no spikes (Steve: the flare of wisps "looks like a star"), the tail sweeping back low over the
# ground and curling up to a fine point, like a wisp of smoke
chain([V(0, 0.08, 0.2), V(0, 0.16, 0.1), V(0, 0.3, 0.07), V(0, 0.44, 0.1), V(0, 0.54, 0.18), V(0, 0.56, 0.27)],
      [0.05, 0.045, 0.038, 0.028, 0.018, 0.008], n=6)
# shoulders: a mantle swept back over them, the cowl's drape
blob(V(0, 0.06, CHEST.z + 0.22), 0.22, 1.45, 0.9, 0.5)
for s in (-1, 1):
    blob(V(s * (SH.x + 0.03), 0.03, SH.z + 0.02), 0.1, 1.0, 1.0, 0.9)
    arm = [V(s * SH.x, SH.y, SH.z), V(s * EL.x, EL.y, EL.z), V(s * WR.x, WR.y, WR.z), V(s * (HT.x - 0.02), HT.y, HT.z)]
    chain(arm, [0.085, 0.068, 0.05, 0.06], n=6)
    blob(V(s * (HT.x - 0.01), HT.y - 0.01, HT.z), 0.07, 1.3, 1.0, 0.55)
# the cowl: a tall hood over the head, peaked and drawn back to a point
HC = V(0, 0.04, HEAD.z + 0.2)
blob(HC, 0.25, 0.95, 1.05, 1.15)
blob(V(0, 0.01, HEAD.z + 0.02), 0.2, 1.0, 1.0, 0.8)  # (the neck under it)
chain([HC + V(0, 0.04, 0.12), HC + V(0, 0.16, 0.32), HC + V(0, 0.32, 0.44), HC + V(0, 0.46, 0.46)], [0.17, 0.11, 0.06, 0.025], n=5)
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(mbo.evaluated_get(dg)); me.name = f'{P}_Light'
body = bpy.data.objects.new(f'{P}_Light', me); scene.collection.objects.link(body)
bpy.data.objects.remove(mbo)
bpy.context.view_layer.objects.active = body
for kind, kw in (('REMESH', dict(mode='VOXEL', voxel_size=0.022)), ('SMOOTH', dict(factor=0.6, iterations=4)), ('DECIMATE', dict(ratio=0.1))):
    m = body.modifiers.new(kind, kind)
    for k, x in kw.items(): setattr(m, k, x)
    bpy.ops.object.modifier_apply(modifier=m.name)
smooth(body)
body.data.materials.append(energy)
# the face: where the cowl's front is, measured on the mesh
front = min(v.co.y for v in body.data.vertices if abs(v.co.z - HC.z) < 0.06 and abs(v.co.x) < 0.06)
print('GHOST cowl front', round(front, 3), 'tris', len(body.data.polygons))
uvm = body.data.uv_layers.new(name='UVMap')
zs = [v.co.z for v in body.data.vertices]; z0, z1 = min(zs), max(zs)
for p in body.data.polygons:
    cu = (math.atan2(p.center.y, p.center.x) / (2 * math.pi)) % 1.0
    for li in p.loop_indices:
        co = body.data.vertices[body.data.loops[li].vertex_index].co
        u = (math.atan2(co.y, co.x) / (2 * math.pi)) % 1.0
        if abs(u - cu) > 0.5: u += 1 if u < cu else -1  # (no face wraps round the seam)
        uvm.data[li].uv = swatch_uv(S_BODY, min(1.0, max(0.0, u)), min(0.99, max(0.01, (co.z - z0) / (z1 - z0))))
# weights: each vertex to its two nearest bones, blended by distance
BONES = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'hand.r']
segs = {n: (bh(n), bt(n)) for n in BONES}
segs['hips'] = (V(0, 0.05, -1.0), bh('spine'))  # (the tail hangs from the hips)
segs['head'] = (bh('head'), bh('head') + V(0, 0, 0.9))
def dseg(p, a, b):
    d = b - a; t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared)); return (p - (a + d * t)).length
groups = {n: body.vertex_groups.new(name=n) for n in BONES}
for v in body.data.vertices:
    ds = sorted((dseg(v.co, *segs[n]), n) for n in BONES)
    (d0, n0), (d1, n1) = ds[0], ds[1]
    w0 = 1 / max(d0, 1e-3) ** 4; w1 = 1 / max(d1, 1e-3) ** 4
    if ('arm' in n0 or 'hand' in n0) != ('arm' in n1 or 'hand' in n1) and 'upperarm' not in n0 + n1: w1 = 0   # (no hand or forearm tugging the chest)
    groups[n0].add([v.index], w0 / (w0 + w1), 'REPLACE')
    if w1: groups[n1].add([v.index], w1 / (w0 + w1), 'REPLACE')
body.parent = rig
body.modifiers.new('Armature', 'ARMATURE').object = rig

# ---- Two eyes glowing out of the cowl's light (no face) ----
FZ = HC.z - 0.04
ey = Part(f'{P}_Eye_L', rig, eyes)
blade(ey, (3, 7), (0.03, front - 0.01, FZ + 0.03), V(1, 0.25, 0.35), V(0, 0, 1), 0.13, 0.05, t=0.03, bones={'head': 1.0},
      bend=V(0, 0.02, 0), profile=(0.7, 1.0, 0.9, 0.5, 0.0))
smooth(ey.build()); smooth(ey.build(mirror=True))

# ---- The bindings: three glowing bands round the narrowest part of the tail ----
bd = Part(f'{P}_Bands', rig, bands)
for z, r in ((0.42, 0.085), (0.34, 0.075), (0.26, 0.066)):
    ring = [(math.cos(2 * math.pi * k / 14) * (r + 0.01), math.sin(2 * math.pi * k / 14) * (r + 0.01) * 0.85 + 0.08, z) for k in range(15)]
    tube(bd, (3, 7), ring, [0.022] * 15, {'hips': 1.0}, sides=5)
smooth(bd.build())

# ---- Wisps: streaming down from the waist and the forearms ----
wp = Part(f'{P}_Wisps', rig, energy)
for i in range(7):
    a = 2 * math.pi * (i + 0.5) / 7; rad = V(math.sin(a), -math.cos(a) * 0.8, 0)
    blade(wp, S_TRAIL, tuple(V(0, 0.03, HIPS.z + 0.02) + rad * 0.14), V(rad.x * 0.25, rad.y * 0.25 + 0.1, -1), rad.cross(V(0, 0, 1)),
          0.45 + 0.12 * (i % 3) / 2, 0.11, t=0.022, bones={'hips': 1.0}, bend=rad * 0.12, profile=(1.0, 0.85, 0.6, 0.35, 0.0))
smooth(wp.build())
sw = Part(f'{P}_Streamers_L', rig, energy)
for j, f in enumerate((0.35, 0.6, 0.85)):
    root = EL.lerp(WR, f) + V(0, 0.01, -0.03)
    blade(sw, S_TRAIL, tuple(root), V(-0.25, 0.2, -1), V(1, 0, 0), 0.34 - 0.06 * j, 0.09, t=0.02, bones={'lowerarm.l': 1.0},
          bend=V(0.12, 0.18, 0.05), profile=(0.9, 1.0, 0.7, 0.4, 0.0))
smooth(sw.build()); smooth(sw.build(mirror=True))

# ---- Swirls: ribbons of light winding round the body down to the tail, and round each forearm ----
PROFILE = [(CHEST.z + 0.16, 0.24, 0.0), (CHEST.z - 0.05, 0.22, 0.0), (HIPS.z + 0.05, 0.16, 0.02), (HIPS.z - 0.3, 0.12, 0.05),
           (0.62, 0.09, 0.08), (0.36, 0.07, 0.08), (0.2, 0.06, 0.07)]
def around(z):  # (the body's radius and its centre's y at height z)
    for (za, ra, ya), (zb, rb, yb) in zip(PROFILE, PROFILE[1:]):
        if zb <= z <= za:
            t = (za - z) / (za - zb); return ra + (rb - ra) * t, ya + (yb - ya) * t
    return PROFILE[-1][1], PROFILE[-1][2]
def ribbon(part, pts, outs, width, weights, n_cross=4):
    """A thick strip along pts, lying flat against the body (outs: the outward direction at each point)."""
    verts, faces, fuv, wts = [], [], [], []
    N = len(pts)
    for i, (p, o) in enumerate(zip(pts, outs)):
        tg = (pts[min(i + 1, N - 1)] - pts[max(i - 1, 0)]).normalized()
        w = tg.cross(o).normalized(); f = math.sin(math.pi * i / (N - 1)) ** 0.6
        hw, th = width / 2 * f + 0.004, 0.012 * f + 0.003
        verts += [p - w * hw, p + o * th, p + w * hw, p - o * th]; wts += [weights(p)] * 4
    U = [0, 0.5, 1, 0.5]
    for i in range(N - 1):
        for k in range(4):
            k2 = (k + 1) % 4; a, b = i * 4, (i + 1) * 4
            faces.append((a + k, a + k2, b + k2, b + k))
            fuv.append([swatch_uv(S_RIBBON, U[k], i / (N - 1)), swatch_uv(S_RIBBON, U[k2], i / (N - 1)), swatch_uv(S_RIBBON, U[k2], (i + 1) / (N - 1)), swatch_uv(S_RIBBON, U[k], (i + 1) / (N - 1))])
    part.add(verts, faces, fuv, wts)
def trunk_w(p):
    if p.z < HIPS.z: return {'hips': 1.0}
    if p.z < CHEST.z: return {'hips': 0.4, 'spine': 0.6}
    return {'spine': 0.4, 'chest': 0.6}
sp = Part(f'{P}_Swirls', rig, energy)
for k, (z0, z1, turns, gap) in enumerate(((CHEST.z + 0.05, 0.3, 1.6, 0.05), (HIPS.z + 0.15, 0.24, 1.3, 0.08), (HIPS.z - 0.1, 0.18, 1.0, 0.1))):
    pts, outs = [], []
    for i in range(40):
        t = i / 39; z = z0 + (z1 - z0) * t; r, yc = around(z)
        a = 2 * math.pi * (k / 3 + turns * t)
        o = V(math.cos(a), math.sin(a), 0)
        pts.append(V(0, yc, z) + o * (r + gap)); outs.append(o)
    ribbon(sp, pts, outs, 0.09 - 0.015 * k, trunk_w)
smooth(sp.build())
sa = Part(f'{P}_ArmSwirl_L', rig, energy)
for k in range(2):
    pts, outs = [], []
    for i in range(30):
        t = i / 29; c = EL.lerp(WR, 0.05 + 0.9 * t)
        a = 2 * math.pi * (k / 2 + 1.5 * t)
        o = V(0, math.cos(a), math.sin(a))
        pts.append(c + o * (0.075 - 0.02 * t)); outs.append(o)
    ribbon(sa, pts, outs, 0.05, lambda p: {'lowerarm.l': 1.0})
smooth(sa.build()); smooth(sa.build(mirror=True))

# ---- Long talons of light: four off each hand and a thumb ----
cl = Part(f'{P}_Claws_L', rig, energy)
hx, hz = HT.x + 0.02, HT.z
for j, yy in enumerate((-0.06, -0.02, 0.02, 0.06)):
    L = 0.36 if j in (1, 2) else 0.29
    tube(cl, S_CLAW, [(hx - 0.04, yy, hz), (hx + L * 0.5, yy - 0.02, hz - 0.01), (hx + L * 0.85, yy - 0.035, hz - 0.07), (hx + L, yy - 0.04, hz - 0.14)],
         [0.024, 0.018, 0.01, 0.0], {'hand.l': 1.0}, sides=6)
tube(cl, S_CLAW, [(hx - 0.1, -0.06, hz), (hx - 0.03, -0.15, hz - 0.02), (hx + 0.02, -0.2, hz - 0.08)], [0.02, 0.012, 0.0], {'hand.l': 1.0}, sides=6)
smooth(cl.build()); smooth(cl.build(mirror=True))

export(rig, P, OUT, NAME)
