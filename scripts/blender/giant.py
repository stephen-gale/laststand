# The mountain giant, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig,
# the part builders, the bake and the export), so it plays the Adventurers' own clips.
#
# Classic's mountain giants (Feralas's Cliff Giants and Land Walkers, Azshara's Cliff Thunderers, Desolace and the
# Badlands' sandstone giants): a hulking, hunched body of stone, the head sunk low between a great hump of shoulders,
# a long stone face whose beard runs in ridges down the chest, long arms ending in huge blocky fists, short thick
# legs on broad three-toed feet, moss growing over the shoulders and back, in a V down the chest and belly and in
# patches on the forearms, thighs and shins, tufts of grass standing up off the shoulders. (Reference brief:
# mobs/giant/reference-brief.md on the models branch.)
#
# Smooth, not boulders: the body is metaballs round the bones (one family for the torso and arms, one per leg), voxel
# remeshed, smoothed and decimated, skinned by distance; the face is a sculpted sheet (brow, deep eye sockets, nose,
# mouth and the beard's ridges as displacement), subdivided smooth, rigid on the head. The slabs of stone are
# painted: plates outlined by dark cracks, lit on top, over a smooth surface.
#
# Two coats from one mesh: 'grey' (light grey stone, bright yellow-green moss, as Feralas's Cliff Giants: Steve's pick,
# 2026-12-15, the game's) and 'canyon' (red sandstone, teal moss, the first coat: a spare atlas giant_canyon_texture.png).
#
#   python scripts/blender/giant.py <KayKit Adventurers dir> <out dir>
# writes <out>/giant.glb, giant.blend, giant_texture.png and giant_canyon_texture.png.
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Quaternion, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, BODY, EYE, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT = args[0], args[1]

MOSS, FACE, GRASS, NAIL = 13, 14, 15, 9   # (part ids: 9 = CLAW's slot, reused for the toenails and knuckles)

rig = K.load(KK, OUT, 'Giant_Rig')

# ---- The hunch: spine and chest bent forward, the head tipped back up, made the rest pose (so every clip plays
# hunched). No meshes yet, so only the bones move.
def bend(name, deg):
    pb = rig.pose.bones[name]
    pb.rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(deg))
rig.data.pose_position = 'POSE'
bend('spine', 0); bpy.context.view_layer.update()
# (which way local X tips the bone: check on the spine, flip if its tail went backwards)
rig.pose.bones['spine'].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(10)); bpy.context.view_layer.update()
SGN = 1 if (rig.matrix_world @ rig.pose.bones['spine'].tail).y < 0 else -1
bend('spine', 12 * SGN); bend('chest', 16 * SGN); bend('head', -30 * SGN)
bpy.context.view_layer.update()
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT')
bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()


def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bt(n): return rig.matrix_world @ rig.data.bones[n].tail_local


for n in ('hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperleg.l', 'lowerleg.l', 'foot.l'):
    print('BONE', n, tuple(round(x, 3) for x in bh(n)), tuple(round(x, 3) for x in bt(n)))

TORSO = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'hand.r']
T0 = {'upperarm.l': 0.3, 'upperarm.r': 0.3}
B = K.blob
CH = bh('chest'); CT = bt('chest'); SP = bh('spine'); HP = bh('hips'); HD = bh('head'); HT = bt('head')

# ---- The torso and arms: one smooth mass ------------------------------------------------------------------------
mb, mbo = K.family('giant_body', 0.022)
fwd = (CT - CH).normalized()          # (the chest's lean)
B(mb, CH.lerp(CT, 0.45) + V((0, 0.02, 0)), 0.36, 1.5, 0.95, 1.0)          # the chest, barrel-broad
B(mb, CH.lerp(CT, 0.85) + V((0, 0.12, 0.04)), 0.26, 1.7, 1.0, 0.75)        # the hump behind and above the head
B(mb, SP.lerp(CH, 0.5) + V((0, 0.0, 0)), 0.3, 1.25, 0.95, 1.0)            # the belly
B(mb, HP + V((0, 0.0, 0.08)), 0.26, 1.2, 0.95, 0.85)                      # the hips
B(mb, CH.lerp(CT, 0.55) + V((0, -0.2, -0.04)), 0.2, 1.6, 0.6, 0.9)        # the pecs, forward
B(mb, HD.lerp(HT, 0.45) + V((0, 0.02, 0)), 0.15, 1.1, 1.0, 1.1)            # the head's mass behind the face
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    B(mb, ua + V((0.02 * s, 0.03, 0.1)), 0.27, 1.0, 1.0, 1.0)              # the shoulder, a great round boulder
    B(mb, CH.lerp(CT, 0.9) + V((0.26 * s, 0.08, 0.06)), 0.2, 1.2, 1.0, 0.85)   # the trapezius, up into the hump
    K.tube(mb, ua.lerp(ue, 0.3), ue, 0.17, 0.15, 5)                         # upper arm
    K.tube(mb, la, le.lerp(la, 0.05), 0.17, 0.21, 6)                        # forearm, thicker toward the wrist
    B(mb, la.lerp(le, 0.7), 0.21, 1.15, 1.05, 1.0)
    # The fist: a huge block, with three thick fingers curled under and a thumb.
    fc = ha.lerp(he, 0.55) + V((0.0, 0, -0.01))
    B(mb, fc, 0.18, 1.25, 1.05, 1.0, stiff=3.0)
    for k, dy in enumerate((-0.11, 0.0, 0.11)):
        root = he + V((-0.02 * s, dy, 0.02))
        K.tube(mb, root, root + V((0.08 * s, dy * 0.15, -0.07)), 0.075, 0.07, 3)
        B(mb, root + V((0.09 * s, dy * 0.1, -0.13)), 0.065, 1.0, 1.0, 1.0)
    B(mb, ha.lerp(he, 0.3) + V((0.03 * s, -0.16, -0.04)), 0.075, 1.1, 1.0, 1.0)   # the thumb
body = K.to_mesh(mbo, 'giant_body', voxel=0.02, ratio=0.09)
K.soft_weights(body, TORSO, t0=T0)
print('BODY tris', K.tris(body))

# ---- The legs: short and thick, each its own mass (so they never weld together), tucked up under the hips -----
legs = []
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    fa, fe = bh(f'foot.{side}'), bt(f'foot.{side}')
    lm, lmo = K.family(f'giant_leg.{side}', 0.02)
    B(lm, ula + V((0.03 * s, 0, 0.0)), 0.19, 1.0, 1.0, 1.0)
    K.tube(lm, ula, ule, 0.19, 0.16, 5)                       # the thigh
    B(lm, ule + V((0, -0.04, 0)), 0.15, 1.05, 1.0, 1.0)       # the knee
    K.tube(lm, lla, lle, 0.15, 0.15, 4)                       # the shin
    B(lm, lle + V((0, 0, -0.02)), 0.14, 1.1, 1.1, 0.8)        # the ankle
    # The foot: a broad flat slab, three blunt toes.
    B(lm, V((fa.x, fa.y - 0.06, 0.07)), 0.14, 1.2, 1.5, 0.6)
    for dx in (-0.08, 0.0, 0.08):
        B(lm, V((fa.x + dx * 1.1, fa.y - 0.22, 0.05)), 0.06, 1.0, 1.25, 0.85)
    leg = K.to_mesh(lmo, f'giant_leg.{side}', voxel=0.018, ratio=0.14)
    K.soft_weights(leg, ['hips', f'upperleg.{side}', f'lowerleg.{side}', f'foot.{side}', f'toes.{side}'],
                   t0={f'upperleg.{side}': 0.15})
    legs.append(leg)

# ---- The face: a long stone mask, the brow overhanging deep sockets, a broad nose, a grim mouth, and the beard's
# ridges running down the chest to a point -------------------------------------------------------------------------
tree0 = K.surface([body])
FTOP = HT.z + 0.08                      # (the crown, just above the head bone's tip)
FBOT = SP.lerp(CH, 0.62).z              # (the beard's point, down on the chest)
FH = FTOP - FBOT
def face_w(t):   # half-width along the face, t = 0 at the beard's point, 1 at the crown
    if t < 0.59: return 0.035 + 0.215 * (t / 0.59) ** 0.7                  # the beard, tapering to its point
    if t < 0.86: return 0.25 + 0.008 * math.sin((t - 0.59) / 0.27 * math.pi)  # mouth and cheeks, broad
    return 0.25                                                          # the crown band, square
def face_off(u, t):   # how far the surface stands forward of the base sheet (u = -1..1 across)
    z = t; au = abs(u)
    d = 0.06 * (1 - u * u) ** 0.5                                            # rounded across
    # The crown: a square band across the top, standing out, fluted with upright grooves, a shadowed groove under it.
    band = ss(0.875, 0.895, z)
    d += band * (0.07 - 0.028 * (0.5 + 0.5 * math.cos(u * math.pi * 6.5)) ** 2)
    d -= 0.035 * math.exp(-((z - 0.862) / 0.012) ** 2)
    # The brow: heavy, overhanging the sockets.
    d += 0.07 * math.exp(-((z - 0.84) / 0.018) ** 2) * (1 - 0.3 * u * u)
    for e in (-0.42, 0.42):   # eye sockets, deep under the brow
        d -= 0.08 * math.exp(-((u - e) / 0.18) ** 2 - ((z - 0.8) / 0.026) ** 2)
    # The nose: short and broad, a wedge from the brow down.
    d += 0.1 * math.exp(-(u / 0.19) ** 2) * ss(0.715, 0.735, z) * ss(0.84, 0.8, z) * (0.55 + 0.45 * ss(0.83, 0.73, z))
    d += 0.035 * math.exp(-(u / 0.34) ** 2 - ((z - 0.72) / 0.012) ** 2)        # the nostrils' flare
    # The mouth: a wide grimace, set back between thick lips, a grille of upright teeth across it.
    mouth = ss(0.61, 0.625, z) * ss(0.7, 0.685, z) * ss(0.82, 0.7, au)
    d -= 0.06 * mouth
    d += 0.04 * mouth * abs(math.cos(u * math.pi * 4.5)) ** 0.35
    d += 0.04 * math.exp(-((z - 0.705) / 0.012) ** 2) * ss(0.95, 0.6, au)   # the upper lip
    d += 0.045 * math.exp(-((z - 0.603) / 0.013) ** 2) * ss(0.95, 0.6, au)  # the lower lip
    # The beard: big locks running down from the cheeks to the point, a parting down the middle, standing out
    # more toward the point.
    if z < 0.6:
        k = 1 - z / 0.6
        lock = abs(math.cos((u + 0.12 * u * k) * math.pi * 2.5)) ** 0.5
        d += ss(0.6, 0.55, z) * (0.06 * lock + 0.05 * k * (1 - u * u))
        d -= 0.02 * math.exp(-(u / 0.05) ** 2) * ss(0.6, 0.5, z)
    return d
# The base sheet: curved round the head's front, tilted with the chest below the mouth so the beard lies on it.
face = Part('giant_face')
NU, NT = 29, 64
verts = []; gs = []; bones = []; pids = []
for j in range(NT):
    t = j / (NT - 1)
    zt = FBOT + FH * t
    for i in range(NU):
        u = -1 + 2 * i / (NU - 1)
        hw = face_w(t)
        x = u * hw
        # find the body's front at this height and x, then stand off it
        loc, n = K.hit(tree0, V((x * 0.9, -2, zt)), V((0, 1, 0)))
        yb = loc.y if loc else -0.3
        y = yb + 0.02 - face_off(u, t) - 0.04 * (1 - u * u) - (0.03 * ss(0, 0.5, t) + 0.05 * ss(0.5, 0.62, t))
        verts.append(V((x, y, zt))); gs.append(t)
        bones.append('head' if t > 0.45 else 'chest')
        pids.append(FACE)
faces = []
for j in range(NT - 1):
    for i in range(NU - 1):
        a = j * NU + i; faces.append((a, a + 1, a + 1 + NU, a + NU))
# Close it: the sheet's rim pushed back into the body, joined to one point behind (it's hidden inside the body, so it
# needs no more faces than that).
ring = [i for i in range(NU)] + [j * NU + NU - 1 for j in range(1, NT)] + [(NT - 1) * NU + i for i in range(NU - 2, -1, -1)] + [j * NU for j in range(NT - 2, 0, -1)]
back0 = len(verts)
for k in ring:
    verts.append(verts[k] + V((0, 0.12, 0))); gs.append(gs[k]); bones.append(bones[k]); pids.append(FACE)
cen = len(verts); c = sum((verts[k] for k in ring), V()) / len(ring) + V((0, 0.16, 0))
verts.append(c); gs.append(0.5); bones.append('chest'); pids.append(FACE)
nr = len(ring)
for k in range(nr):
    a0, a1 = ring[k], ring[(k + 1) % nr]; b0, b1 = back0 + k, back0 + (k + 1) % nr
    faces.append((a1, a0, b0, b1)); faces.append((b1, b0, cen))
face.add(verts, faces, pids, gs, bones)
face = face.build()
bpy.context.view_layer.objects.active = face
# (the back wall is flat: dissolve it to a few faces; the front keeps every vertex, so the sculpt stays crisp)
m = face.modifiers.new('D', 'DECIMATE'); m.decimate_type = 'DISSOLVE'; m.angle_limit = math.radians(1.0); bpy.ops.object.modifier_apply(modifier=m.name)
m = face.modifiers.new('T', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier=m.name)
# (blend the weights: the beard rides the chest, the face the head)
for v in face.data.vertices:
    t = (v.co.z - FBOT) / FH; w = ss(0.38, 0.55, t)
    face.vertex_groups['head'].add([v.index], w, 'REPLACE'); face.vertex_groups['chest'].add([v.index], 1 - w, 'REPLACE')
for p in face.data.polygons: p.use_smooth = True
print('FACE tris', K.tris(face))

# ---- Eyes: small pale points deep in the sockets ----
bits = Part('giant_bits')
ftree = K.surface([face])
for s in (1, -1):
    zt = FBOT + FH * 0.795
    loc, n = K.hit(ftree, V((0.42 * face_w(0.795) * s, -2, zt)), V((0, 1, 0)))
    K.ellipsoid(bits, loc + V((0, 0.006, 0)), (0.022, 0.01, 0.01), EYE, 'head', seg=10, rings=6, g=1.0)

# ---- The moss: a thick mantle over the shoulders and back, up round the face like a hood, and grass standing up off
# it ---------------------------------------------------------------------------------------------------------------
tree = K.surface([body])
mm, mmo = K.family('giant_moss', 0.022)
R = random.Random(5)
def onbody(o, d):
    loc, n = K.hit(tree, o, d)
    return loc, n
# The mantle: blobs on the body's upper surface (cast down from above over shoulders, hump and the back).
mantle_pts = []
for ix in range(-9, 10):
    for iy in range(-4, 8):
        x = ix * 0.06; y = iy * 0.06
        if abs(x) > 0.46 - 0.1 * max(0, -y): continue
        loc, n = onbody(V((x, y, 3)), V((0, 0, -1)))
        if not loc or loc.z < CH.z + 0.02: continue
        if y < 0.06 and abs(x) < 0.3: continue                        # (the face's own place: kept clear, so the high camera sees it)
        mantle_pts.append((loc, n))
        B(mm, loc + n * (0.01 + 0.02 * R.random()), 0.05 + 0.04 * R.random(), 1.2, 1.2, 0.7)
for k in range(5):   # the hood's back, rising behind the crown
    x = -0.16 + 0.08 * k
    loc, n = onbody(V((x, 0.14, 3)), V((0, 0, -1)))
    if loc: B(mm, loc + V((0, 0.02, 0.0)), 0.07, 1.0, 1.0, 0.8)
moss = K.to_mesh(mmo, 'giant_moss', voxel=0.02, ratio=0.1, smooth_it=4)
pa = moss.data.attributes['pid'].data
for i in range(len(moss.data.vertices)): pa[i].value = MOSS
K.soft_weights(moss, ['chest', 'head', 'upperarm.l', 'upperarm.r', 'spine'], t0=T0)

# The moss's shaggy fringe: clumps of short, broad, flame-shaped tufts (thick, never thin cards) all over the mantle
# and round the face like a hood, so its outline is ragged as Classic's giants' moss, not a smooth cushion.
grass = Part('giant_grass')
mtree = K.surface([moss])
def tuft(loc, n, out, k=3, L=(0.07, 0.15), w=0.042):
    bones_ = ['chest', 'head'] + (['upperarm.l', 'upperarm.r'] if abs(loc.x) > 0.38 else [])
    bone = min(bones_, key=lambda nm: K.dist_seg(loc, bh(nm), bt(nm)))
    for b in range(k):
        d = (n * 0.8 + out * 0.6 + V((0, 0, 0.35)) + V((R.uniform(-0.35, 0.35), R.uniform(-0.35, 0.35), R.uniform(-0.1, 0.3)))).normalized()
        K.tongue(grass, loc - n * 0.03 + V((R.uniform(-0.035, 0.035), R.uniform(-0.035, 0.035), 0)), d, R.uniform(*L), w,
                 GRASS, bone, bend=out + V((0, 0, -0.4)), bendk=0.7, sides=5, rings=3, flat=0.45, twist=R.uniform(-1, 1), g0=0.0, g1=1.0)
spots = list(mantle_pts); R.shuffle(spots)
spots = [p for p in spots if abs(p[0].x) < 0.38]   # (off the shoulders' ends the arms swing them away from the body)
for loc, n in spots[:40]:
    out = V((loc.x, loc.y * 0.6, 0)); out = out.normalized() if out.length > 0.05 else V((0, 0.5, 0))
    ml, mn = K.hit(mtree, V((loc.x, loc.y, 3)), V((0, 0, -1)))   # (on the mantle's surface, not buried in it)
    if ml: tuft(ml + mn * 0.01, mn, out, L=(0.1, 0.2), w=0.05)
# The hood: up both sides of the face and over the crown.
for sd in (1, -1):
    for k in range(8):
        t = 0.5 + 0.07 * k
        zt = FBOT + FH * t
        loc, n = onbody(V(((face_w(t) + 0.03) * sd, -2, zt)), V((0, 1, 0)))
        if loc: tuft(loc + V((0, 0.05, 0)), n, V((sd, 0.3, 0.2)).normalized(), k=2, L=(0.08, 0.15), w=0.05)
for k in range(5):
    x = -0.18 + 0.09 * k
    ml, mn = K.hit(mtree, V((x, 0.14, 3)), V((0, 0, -1)))
    if ml: tuft(ml, V((0, 0.3, 1)).normalized(), V((x * 2, 0.8, 0.4)).normalized(), k=3, L=(0.1, 0.17), w=0.05)
grass = grass.build()

# ---- Knuckle and toe caps: blunt pale stone nails ----
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    fa = bh(f'foot.{side}')
    for dx in (-0.08, 0.0, 0.08):
        c = V((fa.x + dx * 1.1, fa.y - 0.29, 0.04))
        K.ellipsoid(bits, c + V((0, 0.02, -0.005)), (0.045, 0.028, 0.022), NAIL, f'foot.{side}', seg=8, rings=5, g=0.7)
bits = bits.build()

parts = [body] + legs + [face, moss, grass, bits]
print('TRIS', {o.name: K.tris(o) for o in parts}, sum(K.tris(o) for o in parts))


# ---- Paint ----------------------------------------------------------------------------------------------------------
COATS = {
    # Steve (2026-12-15): light grey stone, as Feralas's Cliff Giants, with bright yellow-green moss.
    'grey': dict(rock=rgb(166, 166, 178), light=rgb(220, 220, 230), dark=rgb(92, 92, 110), crack=rgb(72, 72, 90),
                 face=rgb(172, 170, 190), moss=rgb(104, 150, 36), moss_l=rgb(182, 216, 76), moss_d=rgb(38, 74, 18),
                 grass=rgb(130, 186, 40), grass_t=rgb(226, 248, 120), eye=rgb(190, 210, 230), nail=rgb(230, 230, 240)),
    # The first coat: red-orange sandstone, teal-green moss (the Badlands' and Desolace's giants), kept as a spare atlas.
    'canyon': dict(rock=rgb(188, 94, 50), light=rgb(240, 156, 94), dark=rgb(98, 40, 22), crack=rgb(70, 28, 16),
                   face=rgb(214, 128, 74), moss=rgb(34, 128, 104), moss_l=rgb(96, 196, 150), moss_d=rgb(14, 64, 56),
                   grass=rgb(60, 170, 128), grass_t=rgb(170, 230, 180), eye=rgb(255, 214, 140), nail=rgb(240, 200, 160)),
}


def voronoi_edges(pos, scale, seed):
    """Distance to the nearest cell border (F2 - F1) of a 3D Voronoi over object space (the plates' cracks), and a
    random tone per cell (each plate a shade of its own, as faceted stone)."""
    g = np.random.default_rng(seed)
    P = pos * scale
    ip = np.floor(P).astype(np.int32)
    f1 = np.full(P.shape[:2], 9.0, np.float32); f2 = np.full(P.shape[:2], 9.0, np.float32)
    tone = np.zeros(P.shape[:2], np.float32)
    lat = g.random((16, 16, 16, 4)).astype(np.float32)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = ip + np.array([dx, dy, dz], np.int32)
                L = lat[c[..., 0] % 16, c[..., 1] % 16, c[..., 2] % 16]
                d = np.sqrt(((c + L[..., :3] - P) ** 2).sum(-1))
                near = d < f1
                f2 = np.where(near, f1, np.minimum(f2, d)); tone = np.where(near, L[..., 3], tone); f1 = np.minimum(f1, d)
    return (f2 - f1) / scale, tone


def paint(Pt, C):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    up = np.clip(nrm[..., 2:3], -1, 1)
    n1 = fbm(pos, 3.0, 3, 3)[..., None]; n2 = fbm(pos, 8.0, 3, 4)[..., None]
    # Stone: lit on top, dark beneath, plates outlined by cracks with a bevel-lit lip.
    rock = mix(C['rock'], C['light'], np.clip(up, 0, 1) * 0.5 + (n1 - 0.5) * 0.4)
    rock = mix(rock, C['dark'], np.clip(-up, 0, 1) * 0.45 + ss(0.6, 0.85, n2) * 0.15)
    e, tone = voronoi_edges(pos, 3.4, 11); e = e[..., None]; tone = tone[..., None]
    rock = mix(rock, C['dark'], np.clip(0.5 - tone, 0, 1) * 0.8); rock = mix(rock, C['light'], np.clip(tone - 0.5, 0, 1) * 0.5)
    rock = mix(rock, C['light'], ss(0.045, 0.015, e) * ss(0.008, 0.015, e) * 0.3)   # the plate's lit lip
    rock = mix(rock, C['crack'], ss(0.009, 0.002, e) * 0.75)
    # Moss on the body: a V down the chest and belly, the tops of the forearms, patches on the thighs and shins.
    zc = CH.z
    wv = 0.03 + 0.34 * np.clip((z - HP.z + 0.05) / (zc + 0.3 - HP.z), 0, 1)
    chestV = ss(0.0, -0.08, y) * ss(0.04, -0.04, np.abs(x) - wv) * ss(HP.z - 0.14, HP.z - 0.04, z)
    armtop = ss(0.66, 0.74, np.abs(x)) * ss(1.1, 1.0, np.abs(x)) * ss(0.3, 0.6, up) * ss(0.58, 0.66, n1)
    shoulder = ss(0.56, 0.46, np.abs(x)) * ss(0.3, 0.42, np.abs(x)) * ss(0.1, 0.4, up) * ss(0.4, 0.5, n1)
    back = ss(0.08, 0.18, y) * ss(HP.z + 0.25, zc, z) * ss(0.45, 0.55, n1 + 0.15)
    legp = ss(HP.z + 0.1, HP.z - 0.02, z) * ss(0.1, 0.2, z) * ss(0.56, 0.64, n1)
    shtop = ss(0.3, 0.6, up) * ss(zc - 0.05, zc + 0.08, z) * ss(0.56, 0.46, np.abs(x))
    mossmask = np.clip(chestV + armtop + shoulder + back + legp + shtop, 0, 1)
    n3 = fbm(pos, 22.0, 2, 12)[..., None]
    mossmask = mossmask * ss(0.42, 0.5, n2 * 0.6 + n3 * 0.4 + mossmask * 0.4 - 0.1)   # (a ragged edge)
    mossc = mix(C['moss'], C['moss_l'], np.clip(up, 0, 1) * 0.6 + (n2 - 0.5) * 0.6)
    strands = fbm(pos * np.array([1, 1, 0.25], np.float32), 12.0, 2, 9)[..., None]
    mossc = mix(mossc, C['moss_d'], ss(0.5, 0.8, strands) * 0.55); mossc = mix(mossc, C['moss_l'], ss(0.4, 0.2, strands) * 0.3)
    stone = mix(rock, mossc, mossmask)
    stone = stone * (0.45 + 0.55 * ao)
    # The face: smoother stone, a touch lighter, the sockets and the beard's grooves dark.
    facec = mix(C['face'], C['light'], np.clip(up, 0, 1) * 0.6 + (n1 - 0.5) * 0.25)
    facec = mix(facec, C['dark'], np.clip(-up, 0, 1) * 0.6)   # (undersides: brow, nose, lips, the beard's locks)
    facec = mix(facec, C['light'], ss(0.6, 0.95, -nrm[..., 1:2]) * ss(0.0, 0.4, up + 0.3) * 0.35)        # (the planes facing out catch the light)
    facec = mix(facec, C['crack'], (1 - ao) ** 0.8 * 0.9)
    facec = facec * (0.35 + 0.65 * ao ** 1.4)
    # Moss mantle: deep in the hollows, bright on the tops.
    mm = mix(C['moss_d'], C['moss'], ss(0.2, 0.7, ao))
    mm = mix(mm, C['moss_l'], np.clip(up, 0, 1) * 0.55 * ss(0.4, 0.8, n2 + 0.2))
    mm = mix(mm, C['moss_d'], ss(0.5, 0.8, strands) * 0.5); mm = mix(mm, C['moss_l'], ss(0.4, 0.2, strands) * 0.35)
    grass = mix(C['grass'] * 0.6, C['grass'], ss(0.0, 0.4, g)); grass = mix(grass, C['grass_t'], ss(0.6, 1.0, g))
    nail = mix(C['rock'], C['light'], 0.5) * (0.6 + 0.4 * ao)
    col = stone
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(FACE), facec, col); col = np.where(S(MOSS), mm, col); col = np.where(S(GRASS), grass, col)
    col = np.where(S(EYE), C['eye'] * np.ones_like(col), col); col = np.where(S(NAIL), nail, col)
    return col


P = K.bake(parts, ao=True)
for coat in ('grey', 'canyon'):
    K.save_tex(paint(P, COATS[coat]), f'{OUT}/giant{"" if coat == "grey" else "_" + coat}_texture.png')
for o in parts: o.data.materials.clear()
K.materials('giant', parts, f'{OUT}/giant_texture.png', {'': ([BODY, FACE, MOSS, GRASS, NAIL], 0, None), '_glow': ([EYE], 0.35, None)})
K.strip_attrs(parts)
obj = K.join(parts, 'Mountain_Giant')
K.export([obj], 'giant')
