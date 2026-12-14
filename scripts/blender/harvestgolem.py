# Builds the harvest golems (mobs/harvestgolem source GLBs) in Blender, headless, on KayKit's Barbarian rig: his bones
# and every one of the Adventurers' animations kept, all his meshes set aside (in 'removed-original-parts'), and a new
# body built from low-poly parts weighted to his bones (scripts/blender/gnollkit.py's builders).
#
# A farm machine dressed as a scarecrow, as the Classic Westfall golems are (reference brief:
# mobs/harvestgolem/reference-brief.md on the models branch): a stout pot-bellied iron body under a patched burlap
# shirt and baggy patched trousers tied with rope at the arms and shins, a wide stiff shoulder yoke with points out
# past the shoulders and over the chest and back, straw bursting out under the yoke, at the cuffs and at the hems, a
# rope noose round the neck, a round sack head with a heavy brow and two glowing furnace eyes, a floppy wide-brimmed
# farmer's hat, iron gauntlets with three long curved scythe claws each, and big rounded iron clogs.
#
# One body, two roles, each its own GLB with its own atlas (the same meshes):
#   harvestgolem.glb    the Haybound Thresher: olive burlap shirt, moss-green trousers, mustard yoke, brown hat
#   harvestwatcher.glb  the Haybound Scarewatch: brick-red shirt, plum trousers, gold yoke, dusty rose hat
# Colour variants for later: harvestgolem-variant-a (straw-yellow shirt, as the reapers), -variant-b (teal, as the
# rare foe reaper).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/harvestgolem.py <KayKit Adventurers dir> <out dir>
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, tube, ball, blade_geo, rgb, ss, mix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Golem_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for o in [o for o in bpy.data.objects if o.type == 'MESH']:
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None

mat = bpy.data.materials['barbarian_texture']; mat.name = 'harvestgolem'
TEX = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
src_img = TEX.image
K.setup(rig, src_img, mat)
BASE_PX = K.px.copy()
SW, SH = K.SW, K.SH
eyes_mat = K.glow('harvestgolem_glow', (1.0, 0.16, 0.02), strength=1.4)

# ---- Swatches (row, column) of the 8 x 4 atlas ----
S_SHIRT, S_PANTS, S_YOKE, S_HEAD, S_HAT, S_BAND, S_ROPE, S_STRAW = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
S_IRON, S_CLAW, S_CLOG, S_BELT, S_BUCKLE, S_SOCKET, S_YOKE2, S_SLEEVE = (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)

PALETTES = {
    # shirt (dark, mid, light), trousers (dark, mid, light), patch, yoke (dark, mid, light), hat (dark, mid), head (dark, mid)
    'harvestgolem': dict(shirt=(rgb(70, 62, 30), rgb(146, 134, 72), rgb(204, 192, 120)), pants=(rgb(36, 48, 22), rgb(84, 102, 46), rgb(136, 150, 78)),
                         patch=rgb(178, 120, 60), yoke=(rgb(104, 82, 36), rgb(178, 150, 78), rgb(226, 204, 136)),
                         hat=(rgb(58, 38, 22), rgb(124, 86, 52)), head=(rgb(84, 86, 66), rgb(160, 160, 128))),
    'harvestwatcher': dict(shirt=(rgb(80, 22, 14), rgb(170, 60, 36), rgb(222, 112, 70)), pants=(rgb(58, 28, 34), rgb(126, 70, 74), rgb(184, 122, 116)),
                           patch=rgb(96, 60, 90), yoke=(rgb(110, 76, 30), rgb(190, 146, 72), rgb(232, 200, 130)),
                           hat=(rgb(90, 46, 46), rgb(172, 104, 96)), head=(rgb(96, 74, 56), rgb(176, 146, 108))),
    'harvestgolem-variant-a': dict(shirt=(rgb(100, 72, 20), rgb(196, 152, 56), rgb(240, 206, 120)), pants=(rgb(40, 56, 26), rgb(96, 120, 52), rgb(150, 170, 90)),
                                   patch=rgb(140, 70, 40), yoke=(rgb(110, 78, 30), rgb(196, 152, 70), rgb(240, 208, 130)),
                                   hat=(rgb(120, 60, 50), rgb(190, 110, 90)), head=(rgb(84, 86, 66), rgb(160, 160, 128))),
    'harvestgolem-variant-b': dict(shirt=(rgb(16, 62, 70), rgb(46, 140, 150), rgb(120, 210, 210)), pants=(rgb(16, 46, 66), rgb(44, 100, 140), rgb(110, 170, 200)),
                                   patch=rgb(20, 90, 80), yoke=(rgb(30, 90, 90), rgb(70, 170, 160), rgb(170, 240, 220)),
                                   hat=(rgb(20, 60, 60), rgb(50, 120, 116)), head=(rgb(40, 80, 80), rgb(110, 170, 160))),
}
IRON_D, IRON, IRON_L = rgb(40, 40, 46), rgb(106, 104, 110), rgb(210, 210, 214)
CLAW_D, CLAW, CLAW_L = rgb(70, 72, 80), rgb(170, 172, 178), rgb(250, 250, 246)
ROPE_D, ROPE = rgb(120, 86, 40), rgb(222, 184, 104)
STRAW_D, STRAW, STRAW_L = rgb(150, 104, 30), rgb(226, 182, 70), rgb(252, 232, 140)
LEATHER_D, LEATHER = rgb(40, 24, 14), rgb(104, 66, 38)


def paint_atlas(T, seed):
    K.px = BASE_PX.copy()
    rng = np.random.default_rng(seed)
    def mot(a=0.06):
        K.rng = np.random.default_rng(int(rng.integers(1e6)))
        return K.blotch(SH, SW, amt=a)
    def weave(u, v, k=0.025):  # coarse burlap weave (broad enough not to shimmer)
        return 1 + k * (np.sin(u * 2 * np.pi * 16) * np.sin(v * 2 * np.pi * 8))
    def patches(u, v, col, n, seed2):
        """Square patches of another cloth, with a dark seam round each and a few big stitches."""
        r = np.random.default_rng(seed2)
        out = col
        for _ in range(n):
            cu, cv, hu, hv = r.uniform(0.05, 0.95), r.uniform(0.3, 0.8), r.uniform(0.05, 0.08), r.uniform(0.07, 0.11)
            du, dv = np.abs(u - cu) / hu, np.abs(v - cv) / hv
            box = np.maximum(du, dv)
            inside = 1 - ss(0.96, 1.0, box)
            pc = T['patch'][None, None] * (0.85 + 0.15 * (v - cv + 0.5)) * weave(u + 0.13, v, 0.08)
            out = mix(out, pc, inside)
            seam = (box > 0.86) & (box < 1.06)
            stitch = seam & (np.sin((u + v) * 2 * np.pi * 40) > 0.2)
            out = mix(out, rgb(30, 20, 10), stitch * 0.8)
        return out
    SD, SM, SL = T['shirt']; PD, PM, PL = T['pants']; YD, YM, YL = T['yoke']; HD, HM = T['hat']; ED, EM = T['head']
    # Shirt (balls: v 0 bottom to 1 top): occlusion low down, lit up top, patches on it.
    def shirt(u, v):
        col = mix(SD, SM, ss(0.0, 0.55, v)) + (SL - SM)[None, None] * ss(0.7, 0.98, v) * 0.5
        col = col * weave(u, v) * mot(0.07)
        return patches(u, v, col, 5, seed * 7 + 1)
    K.paint(S_SHIRT, shirt)
    # Sleeves (tubes: v along the arm from the shoulder, u round): cloth, lighter on top (u ~ 0.25), patch near the elbow.
    def sleeve(u, v):
        col = mix(SD, SM, 0.5 + 0.5 * np.cos((u - 0.25) * 2 * np.pi)) * weave(u, v) * mot(0.06)
        col = col + (SL - SM)[None, None] * 0.35 * np.clip(np.cos((u - 0.25) * 2 * np.pi), 0, 1)
        return patches(u, v, col, 2, seed * 7 + 3)
    K.paint(S_SLEEVE, sleeve)
    def pants(u, v):
        col = mix(PD, PM, 0.55 + 0.45 * np.cos((u - 0.75) * 2 * np.pi)) * weave(u, v) * mot(0.07)
        col = col + (PL - PM)[None, None] * 0.3 * ss(0.6, 1.0, v)
        col = col * (0.7 + 0.3 * ss(0.0, 0.15, v))  # (occlusion at the hem)
        return patches(u, v, col, 3, seed * 7 + 5)
    K.paint(S_PANTS, pants)
    # The yoke (plate: u round it, v from the neck (0) out to the rim (1)): stiff painted burlap over iron, darker at
    # the neck, a light edge at the rim, a ring of rivets and stitched radial seams.
    def yoke(u, v):
        col = mix(YD, YM, ss(0.0, 0.5, v)) * weave(u * 2, v, 0.05) * mot(0.06)
        col = mix(col, YL, ss(0.82, 0.96, v) * 0.7)
        seam = np.abs(((u * 4 + 0.125) % 1) - 0.5) < 0.02
        col = mix(col, YD * 0.6, seam * (v > 0.15) * 0.7)
        rivet = (np.hypot(((u * 16) % 1 - 0.5) * 2.5, (v - 0.72) * 14) < 0.5)
        return mix(col, IRON * 1.2, rivet * 0.8)
    K.paint(S_YOKE, yoke)
    K.paint(S_YOKE2, lambda u, v: mix(YD * 0.7, YD, ss(0, 1, v)))  # (its underside)
    # The sack head (ball: u = 0.75 faces forward, v up): burlap, darker down at the tie, a stitched mouth.
    def head(u, v):
        col = mix(ED, EM, ss(0.05, 0.6, v)) * weave(u * 1.5, v * 1.5, 0.06) * mot(0.06)
        du = u - 0.75
        mouth = (np.abs(v - 0.33 - 0.25 * du * du * 20) < 0.012) & (np.abs(du) < 0.1)
        ticks = (np.abs(((du + 0.1) * 45) % 1 - 0.5) < 0.12) & (np.abs(v - 0.33) < 0.035) & (np.abs(du) < 0.1)
        col = mix(col, rgb(26, 16, 8), (mouth | ticks) * 0.95)
        return col
    K.paint(S_HEAD, head)
    def hat(u, v):  # (crown and brim: darker low down and at the brim's under edge)
        return mix(HD, HM, ss(0.0, 0.8, v)) * weave(u * 2, v * 2, 0.04) * mot(0.08) + 0.06 * ss(0.85, 1.0, v)
    K.paint(S_HAT, hat)
    K.paint(S_BAND, lambda u, v: mix(LEATHER_D, LEATHER, 0.5 + 0.5 * np.cos((v - 0.5) * np.pi)) * mot(0.05))
    K.paint(S_ROPE, lambda u, v: mix(ROPE_D, ROPE, 0.5 + 0.5 * np.sin((u * 2 + v * 10) * math.pi * 2)))
    K.paint(S_STRAW, lambda u, v: mix(STRAW_D, STRAW, ss(0.0, 0.5, v)) + (STRAW_L - STRAW)[None, None] * ss(0.7, 1.0, v) * 0.8
            - 0.1 * (np.abs(u - 0.5) < 0.08))
    K.paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * mot(0.08) + (IRON_L - IRON)[None, None] * ss(0.82, 0.95, v)
            + rgb(60, 24, 0)[None, None] * 0.6 * (mot(0.5) - 1).clip(0, 1))  # (rust blooms)
    # The claws (blades: u across the width, the cutting edge at u = 0; v from root to tip): steel with a bright edge.
    K.paint(S_CLAW, lambda u, v: mix(CLAW_D, CLAW, ss(0.0, 0.6, v)) + (CLAW_L - CLAW)[None, None] * (1 - ss(0.0, 0.2, u)) * 0.9)
    K.paint(S_CLOG, lambda u, v: mix(IRON_D * 0.8, IRON * 0.85, ss(0.1, 0.8, v)) * mot(0.06) + (IRON_L - IRON)[None, None] * ss(0.85, 0.97, v) * 0.6)
    K.paint(S_BELT, lambda u, v: mix(LEATHER_D, LEATHER, 0.5 + 0.5 * np.cos((u - 0.25) * 2 * np.pi)) * mot(0.05))
    K.paint(S_BUCKLE, lambda u, v: mix(rgb(120, 90, 30), rgb(236, 196, 96), ss(0, 0.8, v)))
    K.paint(S_SOCKET, lambda u, v: mix(rgb(10, 6, 4), rgb(40, 20, 10), ss(0, 1, v)))
    return K.px


for seed, (k, T) in enumerate(PALETTES.items()):
    px = paint_atlas(T, seed)
    im = bpy.data.images.new(f'{k}_texture', K.W_, K.H_); im.pixels[:] = px.ravel()
    im.filepath_raw = f'{OUT}/{k}_texture.png'; im.file_format = 'PNG'; im.save(); im.pack()
TEX.image = bpy.data.images['harvestgolem_texture']


def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local


def plate(part, sw, centre, n, r_in, r_out, z_out, thick, bones, sw_under=None):
    """A stiff collar or hat brim round `centre` (z up): an inner ring of radius r_in, an outer rim r_out(a) dropped
    by z_out(a) (a the angle round, 0 = +X, pi/2 = +Y, the back), with thickness; its UVs run u round, v outwards."""
    c = V(*centre); verts, faces, uvs = [], [], []
    sw_under = sw_under or sw
    for k in range(n):
        a = 2 * math.pi * k / n; d = V(math.cos(a), math.sin(a), 0)
        ro, zo = r_out(a), z_out(a)
        mid = c + d * (r_in + (ro - r_in) * 0.5) + V(0, 0, zo * 0.35)
        verts += [c + d * r_in, mid, c + d * ro + V(0, 0, zo),                                       # the top surface
                  c + d * r_in - V(0, 0, thick), mid - V(0, 0, thick), c + d * ro + V(0, 0, zo - thick * 0.6)]  # the underside
    for k in range(n):
        a, b = 6 * k, 6 * ((k + 1) % n)
        u0, u1 = k / n, (k + 1) / n
        for i, (v0, v1) in enumerate(((0, 0.5), (0.5, 1))):
            faces.append((a + i, b + i, b + i + 1, a + i + 1))
            uvs.append([K.swatch_uv(sw, u0, v0), K.swatch_uv(sw, u1, v0), K.swatch_uv(sw, u1, v1), K.swatch_uv(sw, u0, v1)])
            faces.append((a + 3 + i + 1, b + 3 + i + 1, b + 3 + i, a + 3 + i))
            uvs.append([K.swatch_uv(sw_under, u0, v1), K.swatch_uv(sw_under, u1, v1), K.swatch_uv(sw_under, u1, v0), K.swatch_uv(sw_under, u0, v0)])
        faces.append((a + 2, b + 2, b + 5, a + 5))  # the rim
        uvs.append([K.swatch_uv(sw, u0, 1), K.swatch_uv(sw, u1, 1), K.swatch_uv(sw, u1, 0.97), K.swatch_uv(sw, u0, 0.97)])
        faces.append((a + 3, b + 3, b, a))          # the inner wall
        uvs.append([K.swatch_uv(sw_under, u0, 0), K.swatch_uv(sw_under, u1, 0), K.swatch_uv(sw_under, u1, 0.03), K.swatch_uv(sw_under, u0, 0.03)])
    part.add(verts, faces, uvs, bones)


def ring_round(part, sw, c, axis, r, thick, bones, n=12):
    """A rope or band tied round a limb: a closed loop of radius r about `axis` through c."""
    axis = V(*axis).normalized(); a = axis.cross(V(0, 0, 1)) if abs(axis.z) < 0.9 else axis.cross(V(1, 0, 0)); a.normalize(); b = axis.cross(a)
    pts = [tuple(V(*c) + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * r) for k in range(n + 1)]
    tube(part, sw, pts, [thick] * (n + 1), bones, sides=5)


def tuft(part, root, d, n, spread, L, bones, seed, w=0.045):
    """A bunch of straw: a few thick tapering blades fanned from `root` about the direction d."""
    r = np.random.default_rng(seed); d = V(*d).normalized()
    a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
    for i in range(n):
        ang = 2 * math.pi * i / n + r.uniform(-0.3, 0.3)
        dd = (d + (a * math.cos(ang) + b * math.sin(ang)) * spread * r.uniform(0.6, 1.1)).normalized()
        blade_geo(part, S_STRAW, tuple(V(*root) + (a * math.cos(ang) + b * math.sin(ang)) * 0.02), dd, a * math.sin(ang) - b * math.cos(ang),
                  L * r.uniform(0.75, 1.15), w, t=0.018, bones=bones, bend=V(0, 0, -0.06), profile=(0.6, 1.0, 0.8, 0.5, 0.0))


# ---- The body, in the rig's rest pose (T-pose; Z up, facing -Y; +X is his left) ----
CH, SP, HP = {'chest': 1.0}, {'spine': 1.0}, {'hips': 1.0}
body = Part('Golem_Body')
ball(body, S_SHIRT, (0, -0.06, 0.75), (0.38, 0.34, 0.32), {'spine': 0.65, 'hips': 0.35}, rings=10, sides=18)  # the pot belly
ball(body, S_SHIRT, (0, 0.01, 1.03), (0.40, 0.30, 0.30), {'chest': 0.8, 'spine': 0.2}, rings=8, sides=16)     # the chest
ball(body, S_PANTS, (0, 0.0, 0.5), (0.33, 0.29, 0.17), HP, rings=6, sides=14)                                 # the seat
ring = [(math.sin(2 * math.pi * k / 20) * 0.35, -0.04 - math.cos(2 * math.pi * k / 20) * 0.32, 0.53) for k in range(21)]
tube(body, S_BELT, ring, [0.045] * 21, HP, sides=6, squash=(1.0, 0.6))                                        # the belt
ball(body, S_BUCKLE, (0.0, -0.37, 0.53), (0.075, 0.03, 0.06), HP, rings=4, sides=6)
# straw bursting out at the shirt's hem, over the belt
for k, (x, y) in enumerate([(-0.28, -0.24), (0.3, -0.2), (0.12, -0.36), (-0.12, -0.35), (0.34, 0.12), (-0.33, 0.14)]):
    tuft(body, (x, y, 0.5), (x, y, -0.5), 3, 0.5, 0.13, {'hips': 0.5, 'spine': 0.5}, seed=10 + k)
body.build(smooth=True)

# The yoke: wide points out over each shoulder, a shorter point over the chest and the back, sagging at the rim.
yoke = Part('Golem_Yoke')
def yoke_r(a):
    side, fb = abs(math.cos(a)), abs(math.sin(a))
    return 0.30 + 0.38 * side ** 6 + 0.15 * fb ** 8
plate(yoke, S_YOKE, (0, 0, 1.27), 32, 0.13, yoke_r, lambda a: -0.2 - 0.08 * abs(math.cos(a)) ** 6, 0.06, CH, S_YOKE2)
for s in (1, -1):  # straw poking out from under the yoke's shoulder points and over the chest
    tuft(yoke, (s * 0.42, 0.0, 1.11), (s * 1.0, 0, -0.25), 5, 0.55, 0.16, CH, seed=20 + s)
for k, x in enumerate((-0.18, 0.0, 0.18)):
    tuft(yoke, (x, -0.27, 1.07), (x, -1, -0.8), 3, 0.4, 0.12, CH, seed=30 + k)
# the noose: a rope ring at the neck, a knot under the chin, its tail hanging down the chest
tube(yoke, S_ROPE, [(math.sin(2 * math.pi * k / 14) * 0.15, -math.cos(2 * math.pi * k / 14) * 0.14, 1.29) for k in range(15)], [0.03] * 15, CH, sides=6)
ball(yoke, S_ROPE, (0.0, -0.16, 1.25), (0.05, 0.045, 0.055), CH, rings=4, sides=7)
tube(yoke, S_ROPE, [(0.0, -0.17, 1.22), (0.02, -0.3, 1.12), (0.0, -0.36, 1.0), (-0.02, -0.4, 0.9)], [0.028, 0.026, 0.025, 0.02], CH, sides=6)
yoke.build(smooth=True)

# ---- The head: a round sack, tied off at the neck, a heavy brow, sunken sockets with furnace eyes ----
HB = {'head': 1.0}
head = Part('Golem_Head')
ball(head, S_HEAD, (0, -0.02, 1.43), (0.17, 0.165, 0.17), HB, rings=9, sides=16)
ball(head, S_HEAD, (0, -0.04, 1.35), (0.15, 0.14, 0.08), HB, rings=5, sides=14)        # (the sack's full lower part)
tube(head, S_HEAD, [(-0.13, -0.1, 1.475), (-0.06, -0.16, 1.49), (0, -0.165, 1.48), (0.06, -0.16, 1.49), (0.13, -0.1, 1.475)],
     [0.03, 0.04, 0.032, 0.04, 0.03], HB, sides=7)                                         # the heavy brow
for s in (1, -1):
    ball(head, S_SOCKET, (s * 0.06, -0.14, 1.435), (0.045, 0.03, 0.035), HB, rings=4, sides=8)
ball(head, S_HEAD, (0.0, -0.18, 1.41), (0.03, 0.035, 0.04), HB, rings=4, sides=6)         # (a stuffed bump of a nose)
head.build(smooth=True)
eyes = Part('Golem_Eyes', eyes_mat)
for s in (1, -1):
    ball(eyes, S_SOCKET, (s * 0.062, -0.162, 1.435), (0.036, 0.018, 0.027), HB, rings=4, sides=8)
eyes.build(smooth=True)
# the hat: a floppy wide brim (dipping at front and back, up at the sides), a dented crown, a leather band
hat = Part('Golem_Hat')
plate(hat, S_HAT, (0, -0.02, 1.565), 28, 0.15, lambda a: 0.34 + 0.02 * math.sin(3 * a),
      lambda a: -0.06 - 0.05 * abs(math.sin(a)) ** 2 + 0.02 * math.sin(5 * a), 0.03, HB)
tube(hat, S_HAT, [(0, -0.02, 1.55), (0, -0.02, 1.6), (0, -0.015, 1.65), (0.0, -0.01, 1.685)], [0.18, 0.18, 0.15, 0.0], HB, sides=14)
tube(hat, S_BAND, [(0, -0.02, 1.565), (0, -0.02, 1.605)], [0.175, 0.172], HB, sides=14)
hat.build(smooth=True)

# ---- Arms: patched sleeves tied with rope, straw at the cuffs, iron gauntlets with three scythe claws ----
arm = Part('Golem_Arm_L')
UA, LA = {'upperarm.l': 1.0}, {'lowerarm.l': 1.0}
ball(arm, S_SHIRT, (0.3, 0.0, 1.13), (0.16, 0.16, 0.15), {'upperarm.l': 0.6, 'chest': 0.4}, rings=6, sides=12)  # the shoulder
tube(arm, S_SLEEVE, [(0.24, 0, 1.12), (0.36, 0, 1.11), (0.454, 0.01, 1.107), (0.56, 0, 1.107), (0.7, 0, 1.107)],
     [0.12, 0.12, 0.115, 0.125, 0.145], [{'chest': 0.3, 'upperarm.l': 0.7}, UA, {'upperarm.l': 0.5, 'lowerarm.l': 0.5}, LA, LA], sides=12)
ring_round(arm, S_ROPE, (0.37, 0, 1.11), (1, 0, 0), 0.122, 0.022, UA)
ring_round(arm, S_ROPE, (0.62, 0, 1.107), (1, 0, 0), 0.138, 0.024, LA)
tuft(arm, (0.69, 0, 1.107), (1, 0, -0.1), 7, 0.9, 0.1, LA, seed=40)                     # straw out of the cuff
# the gauntlet: an iron block of a hand, knuckle plates, a bolt each side
WR = {'wrist.l': 0.5, 'hand.l': 0.5}
tube(arm, S_IRON, [(0.68, 0, 1.105), (0.74, 0, 1.105), (0.82, 0, 1.1), (0.88, 0, 1.095)], [0.09, 0.1, 0.11, 0.1],
     [LA, WR, {'hand.l': 1.0}, {'hand.l': 1.0}], sides=10, squash=(1.0, 0.85))
for y in (-0.06, 0.0, 0.06):
    ball(arm, S_IRON, (0.9, y, 1.1), (0.04, 0.032, 0.05), {'hand.l': 1.0}, rings=4, sides=6)
    # the claw: a long flat curved blade, its edge down, sweeping out and down
    blade_geo(arm, S_CLAW, (0.91, y, 1.1), V(1, y * 0.8, -0.1), V(0, 0, 1), 0.48, 0.075, t=0.03, bones={'hand.l': 1.0},
              bend=V(0, 0, -0.38), profile=(0.9, 1.0, 0.85, 0.55, 0.0))
for y in (-0.105, 0.105):
    ball(arm, S_BUCKLE, (0.78, y, 1.1), 0.025, WR, rings=3, sides=6)
arm.build(smooth=True); arm.build(mirror=True, smooth=True)

# ---- Legs: baggy patched trousers flaring at the hem, a rope at the shin, straw at the ankle, rounded iron clogs ----
leg = Part('Golem_Leg_L')
UL, LL = {'upperleg.l': 1.0}, {'lowerleg.l': 1.0}
ball(leg, S_PANTS, (0.17, -0.01, 0.4), (0.17, 0.18, 0.16), {'upperleg.l': 0.8, 'hips': 0.2}, rings=6, sides=12)
tube(leg, S_PANTS, [(0.17, 0, 0.5), (0.17, -0.005, 0.38), (0.17, -0.008, 0.292), (0.17, 0.0, 0.2), (0.17, 0.01, 0.1)],
     [0.15, 0.155, 0.145, 0.16, 0.19], [{'upperleg.l': 0.7, 'hips': 0.3}, UL, {'upperleg.l': 0.5, 'lowerleg.l': 0.5}, LL, {'lowerleg.l': 0.7, 'foot.l': 0.3}], sides=12)
ring_round(leg, S_ROPE, (0.17, 0.0, 0.22), (0, 0, 1), 0.165, 0.022, LL)
tuft(leg, (0.17, 0.0, 0.1), (0, 0, -1), 9, 1.3, 0.09, {'lowerleg.l': 0.7, 'foot.l': 0.3}, seed=50)  # straw round the hem
ball(leg, S_CLOG, (0.17, -0.07, 0.06), (0.13, 0.19, 0.075), {'foot.l': 0.6, 'toes.l': 0.4}, rings=6, sides=12)
ball(leg, S_CLOG, (0.17, -0.2, 0.05), (0.11, 0.09, 0.055), {'toes.l': 1.0}, rings=4, sides=10)
leg.build(smooth=True); leg.build(mirror=True, smooth=True)

GOLEM = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Golem')]
print('GOLEM triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in GOLEM))
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/harvestgolem.blend')

for role in ('harvestgolem', 'harvestwatcher'):
    TEX.image = bpy.data.images[f'{role}_texture']
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in GOLEM: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{role}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('GOLEM exported', f'{OUT}/{role}.glb', os.path.getsize(f'{OUT}/{role}.glb'))
TEX.image = bpy.data.images['harvestgolem_texture']
