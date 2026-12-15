# Builds the goblin shredder (mobs/shredder source GLB) in Blender, headless, on KayKit's Barbarian rig: his bones and
# every one of the Adventurers' animations kept, all his meshes set aside (in 'removed-original-parts'), and a new
# machine built from low-poly parts weighted to his bones (gnollkit's builders, plus chamfered hull blocks here).
#
# A goblin logging walker, as Classic's shredders in Stonetalon and Ashenvale (reference brief:
# mobs/shredder/reference-brief.md on the models branch): a squat boxy cabin that is also its face (an angry V brow
# over two small green lamp eyes, a big glowing furnace grille of a mouth with iron bars and two ivory tusks), a goblin
# pilot riding in an open hatch on top (green, huge ears, a leather cap and brass goggles), two exhaust stacks behind,
# great shoulder pods each with a green lamp, a red-painted band and a curved ivory horn, thick segmented arms, a big
# circular saw blade on the right arm and a three-hook grapple claw on the left, short piston thighs, broad armoured
# shins with a knee spike, and huge pointed boat-like feet.
#
# One build, written with three atlases (the same meshes):
#   shredder.glb                the Timbergrinder Shredder: weathered tan metal, rust, red trim (the in-game one)
#   shredder-variant-a texture  pale steel and brick red, as the XT prototypes (for later)
#   shredder-variant-b texture  dark brown iron with green trim, as the Warsong shredders (for later)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/shredder.py <KayKit Adventurers dir> <out dir>
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
import goblinhead
from gnollkit import V, Part, tube, ball, blade_geo, rgb, ss, mix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Shredder_Rig'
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

mat = bpy.data.materials['barbarian_texture']; mat.name = 'shredder'
TEX = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
K.setup(rig, TEX.image, mat)
BASE_PX = K.px.copy()
SW, SH = K.SW, K.SH
glow_mat = K.glow('shredder_glow', (0.3, 1.0, 0.08), strength=0.7)

# ---- Swatches (row, column) of the 8 x 4 atlas ----
S_HULL, S_HULL2, S_TRIM, S_HORN, S_SAW, S_SOCKET, S_SKIN, S_LEATHER = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
S_PIPE, S_BRASS, S_TOOTH, S_GRILLE, S_JOINT, S_FOOT, S_LENS, S_FACE = (1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (1, 7)
S_EYE, S_EARIN = (2, 0), (2, 1)

PALETTES = {
    # hull (dark, mid, light), joints/pistons (dark, mid), trim (dark, mid, light), foot cap (dark, mid)
    'shredder': dict(hull=(rgb(70, 56, 34), rgb(158, 136, 90), rgb(226, 210, 160)), joint=(rgb(40, 32, 24), rgb(104, 88, 64)),
                     trim=(rgb(90, 20, 14), rgb(176, 44, 30), rgb(230, 110, 80)), cap=(rgb(120, 112, 96), rgb(226, 220, 200)), rust=rgb(120, 56, 18)),
    'shredder-variant-a': dict(hull=(rgb(70, 74, 80), rgb(168, 172, 176), rgb(236, 238, 240)), joint=(rgb(36, 38, 44), rgb(96, 100, 108)),
                               trim=(rgb(96, 26, 18), rgb(170, 60, 40), rgb(226, 120, 90)), cap=(rgb(110, 110, 110), rgb(220, 220, 220)), rust=rgb(110, 60, 30)),
    'shredder-variant-b': dict(hull=(rgb(52, 32, 22), rgb(120, 80, 54), rgb(196, 150, 110)), joint=(rgb(30, 22, 18), rgb(84, 64, 48)),
                               trim=(rgb(30, 70, 20), rgb(70, 150, 40), rgb(150, 220, 90)), cap=(rgb(110, 100, 80), rgb(214, 204, 176)), rust=rgb(110, 44, 14)),
}
HORN_D, HORN, HORN_L = rgb(120, 104, 74), rgb(220, 208, 176), rgb(252, 248, 232)
STEEL_D, STEEL, STEEL_L = rgb(70, 74, 82), rgb(160, 164, 172), rgb(250, 250, 246)
SKIN_D, SKIN, SKIN_L = rgb(46, 92, 30), rgb(104, 160, 56), rgb(170, 210, 110)
LEATHER_D, LEATHER = rgb(48, 28, 16), rgb(118, 74, 40)
BRASS_D, BRASS, BRASS_L = rgb(110, 76, 20), rgb(206, 156, 52), rgb(255, 226, 130)
SOOT_D, SOOT = rgb(22, 20, 20), rgb(70, 64, 60)


def paint_atlas(T, seed):
    K.px = BASE_PX.copy()
    rng = np.random.default_rng(seed)
    def mot(a=0.06):
        K.rng = np.random.default_rng(int(rng.integers(1e6)))
        return K.blotch(SH, SW, amt=a)
    HD, HM, HL = T['hull']; JD, JM = T['joint']; TD, TM, TL = T['trim']; CD, CM = T['cap']
    def plate(u, v, D, M, L, rivets=True):
        """A riveted metal plate (hull faces are box-projected onto the whole swatch): lit towards the top, occluded
        and rust-streaked at the bottom, a dark seam inset from the edges, a bright bevel at the very edge, rivets."""
        col = mix(D, M, ss(-0.1, 0.65, v)) * mot(0.08)
        col = col + (L - M)[None, None] * ss(0.75, 1.0, v) * 0.35
        streak = (mot(0.6) - 1).clip(0, 1) * (1 - ss(0.0, 0.5, v))
        col = mix(col, T['rust'], streak * 0.8)
        e = np.minimum(np.minimum(u, 1 - u), np.minimum(v * 0.5, (1 - v) * 0.5))  # (distance to the edge; v is twice u's size)
        col = mix(col, D * 0.55, ((e > 0.04) & (e < 0.055)) * 0.85)       # the seam
        col = mix(col, L, (e < 0.02) * 0.55)                               # the worn bright edge
        if rivets:
            ru = np.abs(((u - 0.075) * 8) % 1 - 0.5); rv = np.abs(((v - 0.04) * 16) % 1 - 0.5)
            ring = (e > 0.065) & (e < 0.1)
            dot = np.hypot(ru * 2, rv * 2) < 0.45
            col = mix(col, L * 0.95, (ring & dot) * 0.9)
        return col
    K.paint(S_HULL, lambda u, v: plate(u, v, HD, HM, HL))
    K.paint(S_FACE, lambda u, v: plate(u, v, HD, HM * 1.05, HL, rivets=False))
    K.paint(S_HULL2, lambda u, v: plate(u, v, JD, JM, HM, rivets=False))
    def trim(u, v):
        col = mix(TD, TM, ss(0.0, 0.6, v)) * mot(0.08) + (TL - TM)[None, None] * ss(0.8, 1.0, v) * 0.4
        chip = (mot(0.9) - 1).clip(0, 1)
        return mix(col, HM * 0.9, ss(0.25, 0.5, chip))                   # (paint chipped back to the metal)
    K.paint(S_TRIM, trim)
    K.paint(S_HORN, lambda u, v: mix(HORN_D, HORN, ss(0.0, 0.45, v)) * mot(0.05) + (HORN_L - HORN)[None, None] * ss(0.7, 1.0, v)
            - 0.08 * (np.abs(((v * 6) % 1) - 0.5) < 0.05) * (v < 0.5))  # (ridges at the root)
    # The saw (disc mapped flat: centre at (0.5, 0.5)): a dark hub, a steel face with turning marks, bright teeth.
    def saw(u, v):
        r = np.hypot(u - 0.5, (v - 0.5)) * 2
        col = mix(STEEL_D, STEEL, ss(0.25, 0.7, r)) * (1 + 0.05 * np.sin(r * 60))
        col = mix(col, STEEL_L, ss(0.8, 0.95, r) * 0.9)
        col = mix(col, SOOT_D, (r < 0.22) * 0.9)
        return mix(col, BRASS, ((r > 0.12) & (r < 0.17)) * 0.9)
    K.paint(S_SAW, saw)
    K.paint(S_SOCKET, lambda u, v: mix(rgb(8, 6, 4), rgb(40, 24, 12), ss(0, 1, v)))
    K.paint(S_SKIN, lambda u, v: mix(SKIN_D, SKIN, ss(0.0, 0.6, v)) * mot(0.06) + (SKIN_L - SKIN)[None, None] * ss(0.75, 1.0, v) * 0.6)
    K.paint(S_LEATHER, lambda u, v: mix(LEATHER_D, LEATHER, ss(0.0, 0.7, v)) * mot(0.08))
    K.paint(S_PIPE, lambda u, v: mix(SOOT_D, SOOT, ss(0.0, 0.5, v)) * mot(0.1) + (JM - SOOT)[None, None] * 0.4 * (np.cos((u - 0.25) * 2 * np.pi) > 0.3))
    K.paint(S_BRASS, lambda u, v: mix(BRASS_D, BRASS, ss(0.0, 0.6, v)) + (BRASS_L - BRASS)[None, None] * ss(0.75, 0.95, v))
    K.paint(S_TOOTH, lambda u, v: mix(HORN_D, HORN_L, ss(0.0, 0.7, v)))
    # The grille's furnace light (shows between the bars): hot yellow, orange at the edges.
    K.paint(S_GRILLE, lambda u, v: mix(rgb(255, 120, 10), rgb(255, 236, 110), 1 - ss(0.2, 0.5, np.abs(v - 0.5))) * (1 - 0.25 * ss(0.3, 0.5, np.abs(u - 0.5))))
    K.paint(S_JOINT, lambda u, v: mix(JD, JM, 0.5 + 0.5 * np.cos((u - 0.25) * 2 * np.pi)) * (0.85 + 0.15 * (np.abs(((v * 5) % 1) - 0.5) > 0.12)))
    K.paint(S_FOOT, lambda u, v: plate(u, v, CD, CM, HORN_L, rivets=False))
    def eye(u, v):
        d = np.hypot((u - 0.5) * 1.2, v - 0.5) * 2
        col = mix(rgb(244, 232, 186), rgb(196, 176, 120), ss(0.6, 1.0, d))                    # warm cream white
        iris = np.hypot(u - 0.5, (v - 0.5) * 1.1) * 2
        col = mix(col, mix(rgb(120, 70, 20), rgb(70, 36, 10), ss(0.2, 0.5, iris)), 1 - ss(0.5, 0.58, iris))  # a big warm brown iris
        col = mix(col, rgb(14, 8, 4), 1 - ss(0.2, 0.27, iris))                                 # the pupil
        return mix(col, rgb(255, 255, 245), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.62) * 2))
    K.paint(S_EYE, eye)
    K.paint(S_EARIN, lambda u, v: mix(mix(SKIN_D * 0.8, rgb(150, 86, 60), 0.45), rgb(196, 124, 92), ss(0.1, 0.8, v) * (1 - ss(0.3, 0.5, np.abs(u - 0.5)))))
    K.paint(S_LENS, lambda u, v: mix(rgb(20, 40, 30), rgb(120, 200, 170), ss(0.4, 1.0, v)))
    return K.px


for seed, (k, T) in enumerate(PALETTES.items()):
    px = paint_atlas(T, seed)
    im = bpy.data.images.new(f'{k}_texture', K.W_, K.H_); im.pixels[:] = px.ravel()
    im.filepath_raw = f'{OUT}/{k}_texture.png'; im.file_format = 'PNG'; im.save(); im.pack()
TEX.image = bpy.data.images['shredder_texture']


# ---- Hull blocks: chamfered boxes (convex hulls), UVs box-projected per face onto the whole swatch ----
def hull(part, sw, pts, bones):
    bm = bmesh.new()
    for p in pts: bm.verts.new(V(*p))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(2), verts=bm.verts[:], edges=bm.edges[:])
    for v in [v for v in bm.verts if not v.link_faces]: bm.verts.remove(v)
    bm.verts.index_update(); bm.normal_update()
    lo = V(*(min(v.co[i] for v in bm.verts) for i in range(3))); hi = V(*(max(v.co[i] for v in bm.verts) for i in range(3)))
    span = hi - lo
    verts = [v.co.copy() for v in bm.verts]; faces, uvs = [], []
    for f in bm.faces:
        n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        # u across, v up: x/y faces take z as v; top/bottom faces take y as v
        if ax == 2: ua, va = 0, 1
        elif ax == 0: ua, va = 1, 2
        else: ua, va = 0, 2
        faces.append(tuple(v.index for v in f.verts))
        uvs.append([K.swatch_uv(sw, (v.co[ua] - lo[ua]) / max(1e-6, span[ua]), (v.co[va] - lo[va]) / max(1e-6, span[va])) for v in f.verts])
    bm.free()
    part.add(verts, faces, uvs, bones)


def rbox(part, sw, c, h, bones, p=3.0, top=(1.0, 1.0), front_drop=0.0, nu=12, nv=7):
    """A rounded box (a superellipsoid of exponent p: 2 a ball, higher towards a box) at centre c, half-sizes h; tapered
    to top=(sx, sy) at the top, the front top edge lowered by front_drop (a sloped roof)."""
    c, pts, e = V(*c), [], 2.0 / p
    sp = lambda x: math.copysign(abs(x) ** e, x)
    for i in range(nv + 1):
        th = -math.pi / 2 + math.pi * i / nv
        for j in range(nu):
            ph = 2 * math.pi * j / nu
            x, y, z = sp(math.cos(th)) * sp(math.cos(ph)), sp(math.cos(th)) * sp(math.sin(ph)), sp(math.sin(th))
            t = (z + 1) / 2
            kx, ky = 1 + (top[0] - 1) * t, 1 + (top[1] - 1) * t
            dz = -front_drop * max(0.0, -y) * max(0.0, z)
            pts.append(c + V(x * h[0] * kx, y * h[1] * ky, z * h[2] + dz))
    hull(part, sw, pts, bones)


def chbox(part, sw, c, h, bones, bev=0.03, top=(1.0, 1.0), front_drop=0.0, p=None):
    """A box at centre c, half-sizes h; its top face scaled by top=(sx, sy) (a taper); front_drop lowers the front top
    edge (a sloped roof). Big pieces (bev 0.025 and up) are rounded (rbox), small trim stays chamfered."""
    if bev >= 0.025 or p: return rbox(part, sw, c, h, bones, p=p or 3.0, top=top, front_drop=front_drop)
    c, pts = V(*c), []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                k = top if sz > 0 else (1.0, 1.0)
                hx, hy, hz = h[0] * k[0], h[1] * k[1], h[2]
                dz = -front_drop if (sz > 0 and sy < 0) else 0
                for ex, ey, ez in ((bev, 0, 0), (0, bev, 0), (0, 0, bev)):
                    pts.append(c + V(sx * (hx - ex), sy * (hy - ey), sz * (hz - ez) + dz))
    hull(part, sw, pts, bones)


def horn(part, root, d, curl, L, r0, bones, seed=0):
    """A thick curved ivory horn: a tapering tube from root along d, curling by curl (grows with the square of the way along)."""
    d = V(*d).normalized(); pts, rad = [], []
    for i in range(7):
        s = i / 6
        pts.append(tuple(V(*root) + d * (L * s) + V(*curl) * (L * s * s))); rad.append(r0 * (1 - s) ** 0.8 if i < 6 else 0)
    tube(part, S_HORN, pts, rad, bones, sides=7)


# ---- The machine, in the rig's rest pose (T-pose; Z up, facing -Y; +X is its left) ----
CH, SP, HP = {'chest': 1.0}, {'spine': 1.0}, {'hips': 1.0}
CAB = {'chest': 0.7, 'spine': 0.3}
cab = Part('Shredder_Cabin')
# The cabin: wider than tall, a sloped roof down to the brow, the face plate proud of it
chbox(cab, S_HULL, (0, 0.02, 0.94), (0.37, 0.31, 0.32), CAB, p=2.8, top=(0.88, 0.88), front_drop=0.05)
chbox(cab, S_FACE, (0, -0.25, 0.9), (0.27, 0.07, 0.22), CAB, p=3.2)                         # the face plate
chbox(cab, S_TRIM, (0, 0.02, 0.72), (0.36, 0.3, 0.05), {'spine': 0.7, 'hips': 0.3}, p=2.8)  # a red band round its foot
# the brow: two thick plates angled down to a V over the nose, scowling
for s in (1, -1):
    hull(cab, S_TRIM, [(s * x, y, z + (0.1 if x > 0.1 else 0)) for x in (0.02, 0.29) for y in (-0.35, -0.24) for z in (1.03, 1.09)], CH)
# the eyes: small green lamps in dark sockets under the brow
for s in (1, -1):
    ball(cab, S_SOCKET, (s * 0.13, -0.325, 1.0), (0.065, 0.02, 0.042), CH, rings=4, sides=8)
eyes = Part('Shredder_Eyes', glow_mat)
for s in (1, -1):
    ball(eyes, S_LENS, (s * 0.13, -0.335, 1.0), (0.048, 0.016, 0.03), CH, rings=4, sides=8)
# the grille mouth: a dark recess, the furnace glow inside, thick iron bars across, ivory tusks and fangs
chbox(cab, S_SOCKET, (0, -0.33, 0.82), (0.2, 0.02, 0.11), CAB, bev=0.02)
chbox(cab, S_GRILLE, (0, -0.345, 0.82), (0.18, 0.01, 0.095), CAB, bev=0.01)
for k in range(6):
    x = -0.15 + 0.06 * k
    chbox(cab, S_JOINT, (x, -0.36, 0.82), (0.012, 0.015, 0.1), CAB, bev=0.005)
chbox(cab, S_HULL2, (0, -0.355, 0.93), (0.22, 0.03, 0.025), CAB, bev=0.01)   # the upper lip
chbox(cab, S_HULL2, (0, -0.355, 0.71), (0.22, 0.035, 0.03), CAB, bev=0.01)   # the jaw bar
for s in (1, -1):
    horn(cab, (s * 0.17, -0.37, 0.71), (s * 0.15, -0.35, 1), (s * 0.0, -0.03, 0.0), 0.16, 0.035, CAB)        # tusks up
    for x in (0.05, 0.11):
        blade_geo(cab, S_TOOTH, (s * x, -0.365, 0.92), V(0, -0.1, -1), V(1, 0, 0), 0.06, 0.035, t=0.02, bones=CAB)
# the open hatch on top, a rim round it, the goblin pilot in it
chbox(cab, S_HULL2, (0, 0.06, 1.22), (0.21, 0.18, 0.045), CH, p=3.0)
chbox(cab, S_SOCKET, (0, 0.06, 1.25), (0.16, 0.13, 0.012), CH, bev=0.004)
# exhaust stacks behind the hatch, flared and sooty
for s in (1, -1):
    tube(cab, S_PIPE, [(s * 0.2, 0.26, 1.0), (s * 0.21, 0.3, 1.2), (s * 0.22, 0.31, 1.42), (s * 0.22, 0.31, 1.47)], [0.05, 0.05, 0.05, 0.07], CH, sides=8)
    tube(cab, S_SOCKET, [(s * 0.22, 0.31, 1.465), (s * 0.22, 0.31, 1.475)], [0.05, 0.05], CH, sides=8)
    tube(cab, S_TRIM, [(s * 0.21, 0.3, 1.24), (s * 0.215, 0.305, 1.29)], [0.058, 0.058], CH, sides=8)
# the hips: a dark pelvis block and the piston housing the legs hang from
chbox(cab, S_HULL2, (0, 0.03, 0.56), (0.27, 0.2, 0.1), HP, bev=0.03)
cab.build(smooth=False)
eyes.build(smooth=True)

# ---- The pilot: a goblin from the chest up in the hatch, huge ears, a leather cap and goggles ----
PB = {'chest': 0.75, 'head': 0.25}
pilot = Part('Shredder_Pilot')
ball(pilot, S_LEATHER, (0, 0.07, 1.28), (0.12, 0.1, 0.08), CH, rings=5, sides=10)      # his jerkin's shoulders
# his head: the goblins' own (scripts/blender/goblinhead.py), half size: scowling brow, amber eyes, hooked nose, toothy grin
PH = V(0, 0.03, 1.41)
goblinhead.build('Shredder_Pilot', PH, 0.5, PB, budget=700, sw=dict(head=S_SKIN, nose=S_SKIN, eye=S_EYE, tooth=S_TOOTH, gum=S_SOCKET))
ball(pilot, S_LEATHER, tuple(PH + V(0, 0.02, 0.085)), (0.098, 0.095, 0.05), PB, rings=5, sides=12)    # a leather skullcap, pushed back
for s in (1, -1):
    blade_geo(pilot, S_SKIN, tuple(PH + V(s * 0.08, 0.01, 0.025)), V(s * 1, 0.35, 0.62), V(0, -0.45, 1), 0.25, 0.12, t=0.025, bones=PB,
              bend=V(0, 0.015, 0.03), profile=(1.0, 1.0, 0.7, 0.35, 0.0))
    blade_geo(pilot, S_EARIN, tuple(PH + V(s * 0.085, -0.002, 0.025)), V(s * 1, 0.35, 0.62), V(0, -0.45, 1), 0.2, 0.08, t=0.015, bones=PB,
              bend=V(0, 0.01, 0.025), profile=(1.0, 1.0, 0.65, 0.3, 0.0))
tube(pilot, S_SKIN, [(0, 0.06, 1.28), (0, 0.04, 1.36)], [0.04, 0.04], PB, sides=8)                   # his neck
for s in (1, -1):  # his hands on the levers
    tube(pilot, S_LEATHER, [(s * 0.1, 0.03, 1.32), (s * 0.13, -0.05, 1.28)], [0.03, 0.025], CH, sides=6)
    ball(pilot, S_SKIN, (s * 0.135, -0.07, 1.27), 0.028, CH, rings=3, sides=6)
    tube(pilot, S_JOINT, [(s * 0.135, -0.07, 1.22), (s * 0.135, -0.07, 1.3)], [0.012, 0.012], CH, sides=5)
pilot.build(smooth=True)

# ---- Shoulder pods: big riveted boxes over the shoulders, a red band, a green lamp, a curving horn ----
pod = Part('Shredder_Pod_L')
PD = {'chest': 0.55, 'upperarm.l': 0.45}
chbox(pod, S_HULL, (0.47, 0.0, 1.13), (0.18, 0.21, 0.19), PD, p=2.5, top=(0.8, 0.8))
chbox(pod, S_TRIM, (0.47, 0.0, 1.1), (0.186, 0.216, 0.045), PD, p=2.5)
ball(pod, S_SOCKET, (0.5, -0.2, 1.2), (0.065, 0.025, 0.065), PD, rings=4, sides=10)
horn(pod, (0.55, 0.0, 1.28), (0.7, 0.0, 1), (0.05, -0.12, 0.08), 0.34, 0.06, PD)
pod.build()
pod.build(mirror=True)
lamps = Part('Shredder_Lamps_L', glow_mat)
ball(lamps, S_LENS, (0.5, -0.215, 1.2), (0.05, 0.02, 0.05), PD, rings=4, sides=10)
lamps.build(smooth=True); lamps.build(mirror=True, smooth=True)

# ---- Arms: a thick piston upper arm, a ball elbow, a forearm housing; the saw on the right, the grapple on the left ----
def arm_core(part, side):
    L = lambda b: b + ('.l' if side > 0 else '.r')
    X = lambda x: x * side
    UA, LA, HA = {L('upperarm'): 1.0}, {L('lowerarm'): 1.0}, {L('hand'): 1.0}
    tube(part, S_JOINT, [(X(0.3), 0, 1.107), (X(0.44), 0.01, 1.107)], [0.075, 0.075], UA, sides=10)
    chbox(part, S_HULL2, (X(0.4), 0.0, 1.107), (0.07, 0.1, 0.1), UA, bev=0.025)
    ball(part, S_JOINT, (X(0.46), 0.01, 1.107), 0.09, {L('upperarm'): 0.5, L('lowerarm'): 0.5}, rings=5, sides=10)
    chbox(part, S_HULL, (X(0.6), 0.0, 1.107), (0.12, 0.12, 0.12), LA, bev=0.035, top=(1.0, 1.0))
    chbox(part, S_TRIM, (X(0.68), 0.0, 1.107), (0.035, 0.13, 0.13), LA, p=2.6)
    tube(part, S_JOINT, [(X(0.72), 0, 1.107), (X(0.8), 0, 1.107)], [0.07, 0.07], {L('wrist'): 1.0}, sides=8)
    return UA, LA, HA

armr = Part('Shredder_SawArm')
UA, LA, HA = arm_core(armr, -1)
chbox(armr, S_HULL2, (-0.86, 0.0, 1.107), (0.07, 0.09, 0.09), HA, bev=0.02)
# the saw disc: a vertical blade (facing forward) round a hub at the end of the arm, sixteen hooked teeth
SC, R0, R1, NT = V(-1.05, -0.03, 1.107), 0.27, 0.32, 16
ring = []
for k in range(NT * 2):
    a = 2 * math.pi * k / (NT * 2)
    r = R1 if k % 2 == 0 else R0
    a2 = a + (0.07 if k % 2 == 0 else 0)  # (the teeth lean round)
    ring.append(V(math.cos(a2) * r, 0, math.sin(a2) * r))
verts, faces, uvs = [], [], []
for y in (-0.016, 0.016):
    verts.append(SC + V(0, y, 0))
    verts += [SC + p + V(0, y, 0) for p in ring]
n = len(ring)
uvp = lambda p: K.swatch_uv(S_SAW, 0.5 + (p.x - SC.x) / (2 * R1), 0.5 + (p.z - SC.z) / (2 * R1))
for k in range(n):
    a, b = 1 + k, 1 + (k + 1) % n
    faces.append((0, b, a)); uvs.append([uvp(verts[0]), uvp(verts[b]), uvp(verts[a])])
    o = n + 1
    faces.append((o, o + a, o + b)); uvs.append([uvp(verts[o]), uvp(verts[o + a]), uvp(verts[o + b])])
    faces.append((a, b, o + b, o + a)); uvs.append([K.swatch_uv(S_SAW, 0.5, 0.99)] * 4)
armr.add(verts, faces, uvs, HA)
tube(armr, S_BRASS, [tuple(SC + V(0, -0.05, 0)), tuple(SC + V(0, 0.05, 0))], [0.07, 0.07], HA, sides=10)      # the hub
tube(armr, S_HULL2, [(-0.86, 0, 1.107), tuple(SC + V(0.02, 0, 0))], [0.05, 0.05], HA, sides=8)               # its axle arm
horn(armr, (-0.6, 0.0, 1.22), (-0.2, 0.0, 1), (-0.04, 0.0, 0.0), 0.16, 0.035, LA)                            # a spike on the forearm
armr.build()

arml = Part('Shredder_ClawArm')
UA, LA, HA = arm_core(arml, 1)
chbox(arml, S_HULL, (0.88, 0.0, 1.107), (0.09, 0.12, 0.11), HA, bev=0.03)
# the grapple: three thick hooked claws (two above, one below), curling forward
for y, z, up in ((-0.06, 1.17, 1), (0.06, 1.17, 1), (0.0, 1.04, -1)):
    blade_geo(arml, S_HORN, (0.95, y, z), V(1, 0, 0.35 * up), V(0, 1, 0), 0.34, 0.09, t=0.05, bones=HA,
              bend=V(0.0, -0.05, -0.55 * up), profile=(0.9, 1.0, 0.85, 0.55, 0.0))
horn(arml, (0.6, 0.0, 1.22), (0.2, 0.0, 1), (0.04, 0.0, 0.0), 0.16, 0.035, LA)
arml.build()

# ---- Legs: a short piston thigh, a ball knee with a spike, a broad shin plate widening down, a huge pointed foot ----
leg = Part('Shredder_Leg_L')
UL, LL, FT, TO = {'upperleg.l': 1.0}, {'lowerleg.l': 1.0}, {'foot.l': 1.0}, {'toes.l': 1.0}
tube(leg, S_JOINT, [(0.17, 0.0, 0.52), (0.17, -0.005, 0.3)], [0.07, 0.07], UL, sides=10)
chbox(leg, S_HULL2, (0.17, 0.0, 0.44), (0.1, 0.1, 0.08), UL, bev=0.025)
ball(leg, S_JOINT, (0.17, -0.01, 0.29), 0.085, {'upperleg.l': 0.5, 'lowerleg.l': 0.5}, rings=5, sides=10)
chbox(leg, S_HULL, (0.17, 0.0, 0.2), (0.12, 0.13, 0.11), LL, bev=0.035, top=(0.8, 0.8))
chbox(leg, S_TRIM, (0.17, 0.0, 0.27), (0.112, 0.12, 0.03), LL, p=2.6)
horn(leg, (0.17, -0.12, 0.26), (0, -1, 0.5), (0, 0, 0.06), 0.13, 0.035, LL)
# the foot: a wide sole, a pointed prow of a toe cap turned up a little, a heel block
hull(leg, S_HULL2, [(0.17 + x, y, z) for x in (-0.13, 0.13) for y in (-0.08, 0.14) for z in (0.0, 0.11)], FT)
hull(leg, S_FOOT, [(0.17 + x, y, z) for x, y, z in
                   ((-0.135, -0.07, 0.0), (0.135, -0.07, 0.0), (-0.12, -0.07, 0.13), (0.12, -0.07, 0.13),
                    (-0.09, -0.25, 0.0), (0.09, -0.25, 0.0), (-0.05, -0.25, 0.08), (0.05, -0.25, 0.08),
                    (0.0, -0.38, 0.03), (0.0, -0.37, 0.07))], TO)
leg.build()
leg.build(mirror=True)

PARTS = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Shredder')]
print('SHREDDER triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in PARTS))
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/shredder.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in PARTS: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/shredder.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('SHREDDER exported', f'{OUT}/shredder.glb', os.path.getsize(f'{OUT}/shredder.glb'))
