# Builds the silithid wasp, the flying third of the silithids' core forms, in Blender, headless, on Quaternius's Easy
# Enemy wasp rig (easy_enemy/glb/Wasp.glb on the models branch): its armature and three clips kept (renamed
# Stinger_Fly, Stinger_Attack, Stinger_Death) and a fourth made here from the flight (Stinger_Hit: the body thrown
# back, the wings beating on); its chibi mesh set aside (hidden, in `removed-original-parts`). The rig faces +X: the
# armature is turned to face -Y like every other mob.
#
# The old world's silithid wasps (wasps, stingers, swarmers and ambushers: the reference brief is
# mobs/silithid/reference-brief.md on the models branch): a heavy armoured thorax with great flared shoulder plates,
# serrated, in the hive's bright colour; a head of big glowing eyes over hooked mandibles; four broad wings in a V,
# orange and spotted dark, paler at the tips; a long dark banded abdomen hanging under it to a needle sting; six thin
# dark legs dangling, spiked at the thigh.
#
# One material, a 1024 px atlas painted from a palette (green-teal, the old world's commonest wasps), the eyes as a
# second, glowing material; two colour variants written as textures (crimson, gold).
#
#   python scripts/blender/silithid_wasp.py <Wasp.glb> <out dir>
#
# Writes <out>/silithidwasp.glb, .blend and _texture.png (+ the variants' textures).
import bpy, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bugkit as K
from bugkit import V, Part, sweep, tube, ball, spike, leaf, lerp_w, rgb, ss, mix, paint, spots, tiger, blotch
from mathutils import Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
KEY = 'silithidwasp'
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['WaspArmature']
rig.name = f'{KEY}_rig'
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.matrix_world = Matrix.Rotation(-math.pi / 2, 4, 'Z') @ rig.matrix_world  # (+X forward to -Y forward)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
RENAME = {'Wasp_Flying': 'Stinger_Fly', 'Wasp_Attack': 'Stinger_Attack', 'Wasp_Death': 'Stinger_Death'}
for a in bpy.data.actions:
    n = a.name.split('|', 1)[1] if '|' in a.name else a.name
    a.name = RENAME.get(n, n)

removed = bpy.data.collections.new('removed-original-parts'); bpy.context.scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in list(o.users_collection): c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = True; o.hide_viewport = True
removed.hide_render = True; removed.hide_viewport = True

def J(name): return rig.matrix_world @ rig.data.bones[name].head_local
CX = (J('Wing.L').x + J('Wing.R').x) / 2  # (the rig's midline is a little off zero)

# ---- The atlas ----
(S_SHELL, S_PLATE, S_ABD, S_LEAF, S_LEG, S_SPIKE, S_BELLY, S_HEAD, S_MAND, S_WING) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1)
def hive(base, light, dark, stripe, body, eye, wing, wing_spot):
    return dict(base=base, light=light, dark=dark, stripe=stripe, body=body, eye=eye, wing=wing, wing_spot=wing_spot, leg=rgb(26, 20, 20))
PALETTES = {
    # The green-teal wasps of the old world's desert hives: green plates, a dark body, orange wings spotted dark.
    'main': hive(rgb(46, 196, 130), rgb(190, 255, 214), rgb(8, 56, 40), rgb(14, 22, 18), rgb(58, 40, 34), (1.0, 0.5, 0.1),
                 rgb(246, 150, 70), rgb(70, 24, 20)),
    # variant-a: crimson plates, rose-orange wings (the canyon hive's wasps).
    'variant-a': hive(rgb(200, 44, 96), rgb(255, 160, 190), rgb(60, 8, 30), rgb(20, 8, 14), rgb(60, 24, 30), (0.5, 1.0, 0.3),
                      rgb(255, 170, 120), rgb(80, 20, 30)),
    # variant-b: gold plates, pale teal wings (the jungle crater's).
    'variant-b': hive(rgb(232, 190, 40), rgb(255, 245, 160), rgb(90, 60, 8), rgb(26, 20, 6), rgb(60, 40, 20), (0.3, 0.9, 1.0),
                      rgb(150, 236, 220), rgb(20, 70, 60)),
}

def paint_all(P):
    K.rng = np.random.default_rng(7)
    top = lambda u: 1 - np.abs(u - 0.5) * 2
    def shell(t):
        col = mix(P['dark'], P['base'], ss(0.0, 0.5, t)); return mix(col, P['light'], ss(0.75, 1.0, t) * 0.5)
    paint(S_SHELL, lambda u, v: mix(shell(top(u)), P['stripe'], tiger(u, v, n=4, width=0.08, seed=3) * ss(0.3, 0.55, top(u)) * 0.85) * blotch(amt=0.05))
    paint(S_PLATE, lambda u, v: shell(top(u)) * (0.6 + 0.4 * ss(0.0, 0.3, v)) * blotch(amt=0.05))
    def abd(u, v):  # (the abdomen: dark, banded with rings of the hive's colour)
        t = top(u); band = (v * 7) % 1
        col = mix(P['body'] * 0.6, P['body'], ss(0.0, 0.6, t))
        col = mix(col, P['base'] * 0.8, ss(0.55, 0.75, band) * ss(0.95, 0.8, band) * 0.75)
        col = col * (0.7 + 0.3 * ss(0.0, 0.15, band))
        col = mix(col, P['light'] * 0.6, ss(0.8, 1.0, t) * 0.25)
        return col * blotch(amt=0.05)
    paint(S_ABD, abd)
    def leafp(u, v):
        t = top(u)
        col = mix(P['dark'], P['base'], ss(0.0, 0.4, t)); col = mix(col, P['light'], ss(0.8, 1.0, t) * 0.6)
        col = mix(col, P['stripe'], ss(0.06, 0.02, np.abs(v - 0.5 + (1 - t) * 0.12)) * ss(0.2, 0.5, t) * 0.75)
        col = mix(col, P['stripe'], ss(0.85, 1.0, v) * 0.7)
        return col * blotch(amt=0.04)
    paint(S_LEAF, leafp)
    paint(S_LEG, lambda u, v: mix(P['leg'] * 1.8, P['leg'], ss(0.2, 0.9, v)) + 0.08 * ss(0.6, 1.0, np.cos((u - 0.5) * math.pi * 2)))
    paint(S_SPIKE, lambda u, v: mix(P['light'], P['stripe'], ss(0.3, 0.9, v)))
    def head(u, v):
        t = top(u); col = shell(t) * (0.75 + 0.25 * ss(0.0, 0.4, v))
        col = mix(col, P['stripe'], ss(0.05, 0.02, np.abs(u - 0.5)) * ss(0.1, 0.3, v) * 0.85)
        return col * blotch(amt=0.04)
    paint(S_HEAD, head)
    paint(S_MAND, lambda u, v: mix(P['base'] * 0.7 + P['light'] * 0.3, P['stripe'], ss(0.35, 0.85, v)))
    def wing(u, v):
        col = mix(P['wing'] * 0.85 + rgb(255, 255, 255) * 0.15, P['wing'] * 0.45 + rgb(255, 255, 255) * 0.55, ss(0.55, 1.0, v))
        col = mix(col, P['wing_spot'], spots(u, v, 30, 0.05, 0.1, seed=4) * ss(0.12, 0.3, v) * 0.85)
        # (veins: a dark rim along the edges, a vein down the middle)
        edge = 1 - np.abs(u - 0.5) * 2
        col = mix(col, P['wing_spot'], ss(0.1, 0.0, edge) * 0.6)
        return col
    paint(S_WING, wing)

for vname in ('variant-a', 'variant-b'):
    paint_all(PALETTES[vname]); K.save_png(f'{KEY}_{vname}', f'{OUT}/{KEY}-{vname}_texture.png')
P = PALETTES['main']
paint_all(P)
img = K.save_png(f'{KEY}_texture', f'{OUT}/{KEY}_texture.png'); img.pack()
mat = K.material(KEY, img)
glow = K.glow(f'{KEY}_glow', P['eye'], 0.7)
K.setup(rig, mat)

body, wings, legs, spk, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_wings'), Part(f'{KEY}_legs'), Part(f'{KEY}_spikes'), Part(f'{KEY}_eyes', glow)
THX, HEAD, NECK = {'Thorax': 1}, {'Head': 1}, {'Neck': 1}
c = lambda x, y, z: V(CX + x, y, z)
jt, jn, jh = J('Thorax'), J('Neck'), J('Head')

# ---- The thorax: a heavy armoured barrel from the neck back to the waist ----
TZ = jt.z + 0.08
ty = [jn.y - 0.06, jn.y + 0.06, -0.5, -0.3, -0.12, -0.02]
sweep(body, S_SHELL, [c(0, y, TZ + 0.1 - 0.05 * i) for i, y in enumerate(ty)], [0.28, 0.4, 0.47, 0.45, 0.36, 0.2],
      [0.3, 0.42, 0.48, 0.46, 0.38, 0.2], [0.26, 0.36, 0.4, 0.38, 0.3, 0.17], lambda t: lerp_w(NECK, THX, t * 2), sides=12)
# A spiked ridge down its back.
for k, y in enumerate((-0.62, -0.42, -0.22)):
    spike(spk, S_SPIKE, c(0, y, TZ + 0.42 - 0.06 * k), V(0, 0.6, 1), 0.2, 0.06, THX)
# The shoulder plates: on each side two great curved leaves, flaring out and down from the top of the thorax, the
# front one bigger, their lower edges serrated.
for sx in (-1, 1):
    for k, (y0, ln, br) in enumerate(((-0.62, 0.95, 0.4), (-0.3, 0.72, 0.3))):
        a = c(sx * 0.22, y0, TZ + 0.3)
        b = c(sx * (0.22 + ln * 0.78), y0 - 0.08 + k * 0.08, TZ + 0.3 - ln * 0.66)
        U = V(0, -1, 0.15)
        pts, _ = leaf(body, S_LEAF, a, b, br, 0.1, THX, U, profile=(0.6, 0.95, 1.0, 0.85, 0.5, 0.0), bulge=0.0)
        for j in range(3):
            t = 0.35 + 0.2 * j; p = a.lerp(b, t)
            spike(spk, S_SPIKE, p + V(0, br * 0.7, 0), V(sx * 0.4, 1, -0.5), 0.14, 0.04, THX, sides=5)
        spike(spk, S_SPIKE, b + (b - a).normalized() * -0.05, (b - a).normalized(), 0.18, 0.05, THX, sides=5)

# ---- The head: round-fronted, big glowing eyes either side, a dark brow line, hooked mandibles ----
hy = [jn.y - 0.02, jh.y - 0.04, jh.y - 0.2, jh.y - 0.34, jh.y - 0.42]
sweep(body, S_HEAD, [c(0, y, jh.z + 0.02 - 0.06 * i) for i, y in enumerate(hy)], [0.2, 0.28, 0.28, 0.2, 0.0], [0.2, 0.26, 0.24, 0.14, 0.0],
      [0.18, 0.22, 0.2, 0.12, 0.0], lambda t: lerp_w(NECK, HEAD, t * 3), sides=10)
for sx in (-1, 1):
    ball(eyes, S_HEAD, c(sx * 0.2, jh.y - 0.16, jh.z + 0.06), (0.1, 0.12, 0.11), HEAD, rings=6, sides=10)
    r0 = c(sx * 0.12, jh.y - 0.3, jh.z - 0.16)
    tube(body, S_MAND, [r0, r0 + V(sx * 0.06, -0.12, -0.1), r0 + V(sx * 0.02, -0.2, -0.24), r0 + V(-sx * 0.06, -0.2, -0.34), r0 + V(-sx * 0.12, -0.16, -0.38)],
         [0.06, 0.055, 0.045, 0.025, 0], HEAD, sides=8)
    # Two horns sweeping back over the eyes.
    spike(spk, S_SPIKE, c(sx * 0.12, jh.y - 0.06, jh.z + 0.22), V(sx * 0.25, 0.9, 0.7), 0.3, 0.05, HEAD, bend=V(0, 0.1, 0.1))

# ---- The abdomen: a long dark banded body hanging down and forward through the rig's abdomen bones to a needle ----
CH = ['Abdomen', 'Abdomen2', 'Abdomen3', 'Sting']
jp = [J(n) for n in CH]
sting_dir = (jp[3] - jp[2]).normalized()
pts = [jp[0] + V(0, -0.1, 0.12), jp[0], jp[0].lerp(jp[1], 0.5), jp[1], jp[1].lerp(jp[2], 0.5), jp[2], jp[2].lerp(jp[3], 0.5), jp[3]]
pts = [V(CX, p.y, p.z) for p in pts]
rad = [0.2, 0.28, 0.38, 0.43, 0.42, 0.34, 0.24, 0.13]
wts = [THX, lerp_w(THX, {'Abdomen': 1}, 0.6), {'Abdomen': 1}, lerp_w({'Abdomen': 1}, {'Abdomen2': 1}, 0.5), {'Abdomen2': 1},
       lerp_w({'Abdomen2': 1}, {'Abdomen3': 1}, 0.5), {'Abdomen3': 1}, lerp_w({'Abdomen3': 1}, {'Sting': 1}, 0.5)]
sweep(body, S_ABD, pts, rad, rad, [r * 0.9 for r in rad], wts, up=V(0, -1, 0.3), sides=12, cap=False)
# The sting: a long dark needle, on past the rig's sting.
s0 = pts[-1]
tube(body, S_SPIKE, [s0 - sting_dir * 0.04, s0 + sting_dir * 0.2, s0 + sting_dir * 0.45, s0 + sting_dir * 0.7, s0 + sting_dir * 0.85], [0.1, 0.07, 0.045, 0.02, 0],
     {'Sting': 1}, sides=8, up=V(0, -1, 0))

# ---- The wings: four, on the rig's two wing bones; long spotted leaves in a V, the lower pair shorter ----
for side, sx in (('L', 1), ('R', -1)):
    jw = J(f'Wing.{side}'); W = {f'Wing.{side}': 1}
    root = V(CX + sx * 0.14, jw.y, jw.z + 0.02)
    for tipv, br in (((sx * 1.55, 0.25, 1.2), 0.42), ((sx * 1.4, 0.55, 0.35), 0.3)):
        tip = root + V(*tipv)
        leaf(wings, S_WING, root, tip, br, 0.025, W, V(0, 1, 0), profile=(0.25, 0.75, 1.0, 1.0, 0.8, 0.0), sides=8)

# ---- The legs: six thin dark legs dangling, a spiked green plate on each thigh ----
for side in 'LR':
    for leg in ('TopLeg', 'MidLeg', 'BottomLeg'):
        j1, j2, j3 = J(f'{leg}1.{side}'), J(f'{leg}2.{side}'), J(f'{leg}3.{side}')
        W1, W2, W3 = {f'{leg}1.{side}': 1}, {f'{leg}2.{side}': 1}, {f'{leg}3.{side}': 1}
        d2 = (j3 - j2); end = j3 + V(d2.x * 0.3, d2.y * 0.6, 0) + V(0, 0, -0.55)
        tube(legs, S_LEG, [j1, j1.lerp(j2, 0.5), j2, j2.lerp(j3, 0.5), j3, j3.lerp(end, 0.5), end],
             [0.085, 0.095, 0.085, 0.08, 0.07, 0.05, 0], [W1, W1, lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5), W3, W3], sides=6)
        U = V(0, 0, 1)
        leaf(legs, S_LEAF, j1.lerp(j2, 0.1), j2 + (j2 - j1).normalized() * 0.14, 0.16, 0.09, W1, U, profile=(0.6, 1.0, 1.0, 0.8, 0.5, 0.0))

parts = [body.build(), wings.build(), legs.build(), spk.build(subdiv=0), eyes.build(subdiv=0)]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts])

# ---- The hit: the flight's first half second, the body thrown back and up, then back ----
rig.data.pose_position = 'POSE'
A = {a.name: a for a in bpy.data.actions}
hit = A['Stinger_Fly'].copy(); hit.name = 'Stinger_Hit'
cb = hit.layers[0].strips[0].channelbags[0]
for fc in cb.fcurves:
    pts_ = [k for k in fc.keyframe_points if k.co.x > 12.01]
    for k in reversed(pts_): fc.keyframe_points.remove(k)
rig.animation_data.action = hit
if hit.slots: rig.animation_data.action_slot = hit.slots[0]
pb = rig.pose.bones['Body']; pb.rotation_mode = 'QUATERNION'
R3 = rig.matrix_world.to_3x3().normalized()
ax = rig.data.bones['Body'].matrix_local.to_3x3().inverted() @ (R3.inverted() @ V(1, 0, 0))
for f, deg in ((0, 0), (3, 26), (7, 12), (12, 0)):
    pb.rotation_quaternion = Quaternion(ax.normalized(), math.radians(deg)); pb.keyframe_insert('rotation_quaternion', frame=f)
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KEY}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KEY}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print(KEY.upper(), 'exported', f'{OUT}/{KEY}.glb', os.path.getsize(f'{OUT}/{KEY}.glb'))
