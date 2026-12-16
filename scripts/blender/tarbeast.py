# The tar beast, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig, the
# part builders, the bake and the export), so it plays the Adventurers' own clips.
#
# Classic's tar beasts (Un'Goro's Tar Beasts, Tar Creepers, Tar Lurkers and the elite Tar Lord, round the Lakkari Tar
# Pits) are the bog beast's model in a tar skin: a great hunched brute, gorilla-shaped, its back a hump; long, massive
# arms that reach to the ground, ending in three huge hooked claws and a thumb; short, thick stumps of legs; a body of
# glossy blue-black tar twisted like roots, cords wrapping the forearms and thighs; a shaggy mane of green moss over
# the head, shoulders and back, hanging in strands, with pale flowers and bright leaves sprouting from its crown; and
# under the mane a small, sunken face with two pale glowing eyes, its long nose drooping into a beard of moss
# tendrils. (Reference brief: mobs/tarbeast/reference-brief.md on the models branch.)
#
# Smooth: the body is metaballs round the bones (torso and arms one mass, each leg its own), voxel remeshed, smoothed
# and decimated, skinned by distance; the cords swept tubes; the mane a metaball mantle cast onto the shoulders with
# thick hanging strands; the face a sculpted sheet, rigid on the head.
#
# Two coats from one mesh: 'tar' (the game's: blue-black tar, green moss, as Un'Goro's) and 'bog' (a spare atlas,
# tarbeast_bog_texture.png: brown-green mud and yellow-green moss, as Classic's bog beasts of the swamps, for the
# Bog beast row when it's wanted).
#
#   python scripts/blender/tarbeast.py <KayKit Adventurers dir> <out dir>
# writes <out>/tarbeast.glb, tarbeast.blend, tarbeast_texture.png and tarbeast_bog_texture.png.
import bpy, math, sys, os, random
import numpy as np
from mathutils import Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, BODY, EYE, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT = args[0], args[1]
# FORM=flayer builds the bog beast proper instead (bogbeast.glb: the moss flayer, Steve's "Warpwood moss flayers"): the
# same body with great shards of crimson bark plating the arms and legs, in the 'moss' coat.
FLAYER = os.environ.get('FORM') == 'flayer'
NAME = 'bogbeast' if FLAYER else 'tarbeast'
BARK = 15

FACE, MOSS, STRAND, CLAW, CORD, PETAL, LEAF, DRIP, BEARD, CORE = 2, 13, 14, 9, 3, 6, 7, 8, 10, 11

K.ARM_K = 1.6   # (long arms: a bog beast's knuckles reach the ground)
rig = K.load(KK, OUT, 'TarBeast_Rig')


# ---- The hunch: spine and chest bent well forward, the head tipped back up, made the rest pose (so every clip plays
# hunched). No meshes yet, so only the bones move.
def bend(name, deg):
    rig.pose.bones[name].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(deg))
rig.data.pose_position = 'POSE'
rig.pose.bones['spine'].rotation_quaternion = Quaternion(V((1, 0, 0)), math.radians(10)); bpy.context.view_layer.update()
SGN = 1 if (rig.matrix_world @ rig.pose.bones['spine'].tail).y < 0 else -1
bend('spine', 14 * SGN); bend('chest', 24 * SGN); bend('head', -40 * SGN)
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
R = random.Random(11)

# ---- The torso and arms: one smooth mass -----------------------------------------------------------------------
mb, mbo = K.family('tarbeast_body', 0.022)
B(mb, CH.lerp(CT, 0.45), 0.36, 1.45, 1.0, 1.0)                              # the chest, barrel-broad
B(mb, CH.lerp(CT, 0.8) + V((0, 0.14, 0.06)), 0.28, 1.6, 1.0, 0.8)         # the hump, high behind the head
B(mb, SP.lerp(CH, 0.5) + V((0, -0.02, 0)), 0.3, 1.2, 1.0, 1.0)            # the belly, a pot
B(mb, HP + V((0, 0.0, 0.06)), 0.26, 1.25, 0.95, 0.85)                     # the hips
B(mb, HD.lerp(HT, 0.4), 0.15, 1.1, 1.0, 1.0)                              # the head's mass behind the face
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    B(mb, ua + V((0.0, 0.03, 0.08)), 0.26, 1.0, 1.0, 1.0)                  # the shoulder, a great boulder
    B(mb, CH.lerp(CT, 0.9) + V((0.24 * s, 0.1, 0.06)), 0.2, 1.2, 1.0, 0.85) # up into the hump
    K.tube(mb, ua.lerp(ue, 0.25), ue, 0.16, 0.14, 5)                       # upper arm
    K.tube(mb, la, le, 0.16, 0.23, 6)                                       # forearm, thickening toward the wrist
    B(mb, la.lerp(le, 0.72), 0.23, 1.15, 1.05, 1.0)
    B(mb, ha.lerp(he, 0.45), 0.19, 1.3, 1.2, 0.85, stiff=3.0)             # the hand, broad
body = K.to_mesh(mbo, 'tarbeast_body', voxel=0.02, ratio=0.07)
K.soft_weights(body, TORSO, t0=T0)
print('BODY tris', K.tris(body))

# ---- The legs: short thick stumps flaring to broad round feet, each its own mass --------------------------------
legs = []
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    fa = bh(f'foot.{side}')
    lm, lmo = K.family(f'tarbeast_leg.{side}', 0.02)
    B(lm, ula + V((0.03 * s, 0, 0.0)), 0.2, 1.0, 1.0, 1.0)
    K.tube(lm, ula, ule, 0.2, 0.17, 5)                                     # the thigh
    B(lm, ule + V((0, -0.03, 0)), 0.16, 1.05, 1.0, 1.0)                    # the knee
    K.tube(lm, lla, V((lle.x + 0.02 * s, lle.y, 0.12)), 0.16, 0.2, 5)       # the shin, flaring
    B(lm, V((fa.x + 0.02 * s, fa.y - 0.04, 0.07)), 0.22, 1.25, 1.35, 0.45)  # the foot: a broad round stump
    leg = K.to_mesh(lmo, f'tarbeast_leg.{side}', voxel=0.018, ratio=0.08)
    K.soft_weights(leg, ['hips', f'upperleg.{side}', f'lowerleg.{side}', f'foot.{side}'], t0={f'upperleg.{side}': 0.15})
    legs.append(leg)


# ---- Cords: twisted bands of tar wrapping the forearms, the upper arms and the thighs, as the roots that wrap the
# bog beast's limbs ----------------------------------------------------------------------------------------------------
def sweep(part, pts, r, pid, bones_, sides=5, flat=0.7, taper=True):
    """A tube along a polyline (closed at both ends), each ring weighted to its nearest bone."""
    verts = []; faces = []; gs = []; bl = []
    n = len(pts)
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        u, w = K.frame(d)
        t = i / (n - 1)
        rr = r * ((0.35 + 0.65 * math.sin(math.pi * t) ** 0.5) if taper else 1.0)
        bone = min(bones_, key=lambda nm: K.dist_seg(p, bh(nm), bt(nm)))
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(p + u * math.cos(a) * rr + w * math.sin(a) * rr * flat); gs.append(0.5 + 0.5 * math.cos(a)); bl.append(bone)
    for i in range(n - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    c0 = len(verts); verts.append(pts[0]); gs.append(0.5); bl.append(bl[0])
    c1 = len(verts); verts.append(pts[-1]); gs.append(0.5); bl.append(bl[-2])
    for k in range(sides):
        faces.append(((k + 1) % sides, k, c0))
        a = (n - 1) * sides
        faces.append((a + k, a + (k + 1) % sides, c1))
    part.add(verts, faces, pid, gs, bl)


btree = K.surface([body] + legs)
cords = Part('tarbeast_cords')


def wrap(a, b, turns, phase, r, bones_, lift=0.012, steps=16):
    """A cord spiralling round the limb from a to b, laid on the surface (cast in from outside)."""
    ax = (b - a); L = ax.length; ax = ax.normalized()
    u, w = K.frame(ax)
    pts = []
    for i in range(steps + 1):
        t = i / steps
        ang = phase + turns * 2 * math.pi * t
        c = a + ax * L * t
        out = u * math.cos(ang) + w * math.sin(ang)
        loc, n = K.hit(btree, c + out * 0.6, -out)
        if not loc: continue
        pts.append(loc + n * (lift + r * 0.4))
    if len(pts) > 3: sweep(cords, pts, r, CORD, bones_)


for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
    for ph in (0.0, 2.6):
        wrap(la.lerp(le, 0.05), le.lerp(la, -0.05), 0.85, ph + (0.4 if s < 0 else 0), 0.045, [f'lowerarm.{side}', f'hand.{side}'])
    wrap(ua.lerp(ue, 0.35), ue, 0.6, 1.0, 0.04, [f'upperarm.{side}', f'lowerarm.{side}'])
    ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
    lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
    wrap(ula.lerp(ule, 0.15), ule, 0.7, 0.5 * s, 0.045, ['hips', f'upperleg.{side}', f'lowerleg.{side}'])
    wrap(lla, V((lle.x, lle.y, 0.1)), 0.55, 2.0 * s, 0.045, [f'lowerleg.{side}', f'foot.{side}'])
# A sash of cord round the belly and hips (the reference's wrapped waist).
for k, z0 in enumerate((HP.z + 0.12,)):
    pts = []
    for i in range(25):
        a = 2 * math.pi * i / 24
        d = V((math.cos(a), math.sin(a), 0))
        zz = z0 + 0.05 * math.sin(a + k)
        loc, n = K.hit(btree, V((0, 0, zz)) + d * 1.2, -d)
        if loc: pts.append(loc + n * 0.03)
    if len(pts) > 8: sweep(cords, pts + pts[:1], 0.035, CORD, ['hips', 'spine'], taper=False)
cords = cords.build()


# ---- The moss flayer's bark: thick curved shards plating the limbs, each a strip of shell round part of the limb that
# narrows to a point and flares out at its end (Classic's bog beasts' angular red bark armour) ----------------------
def shard(part, a, b, r, centre, half, th, bones_, flare=0.08, nt=5, na=6, twist=0.0):
    ax = (b - a); L = ax.length; ax = ax.normalized()
    u, w = K.frame(ax)
    verts, faces, gs, bl = [], [], [], []
    for i in range(nt + 1):
        t = i / nt
        hw = half * (1 - 0.85 * t ** 1.6)                                   # (narrowing to the point)
        rr = r + flare * t * t                                              # (the end lifts away from the limb)
        c = a + ax * L * t
        for side in (0, 1):
            for k in range(na + 1):
                ang = centre + twist * t + hw * (2 * k / na - 1)
                d = u * math.cos(ang) + w * math.sin(ang)
                verts.append(c + d * (rr + (th if side == 0 else 0.0) * (1 - 0.5 * t)))
                gs.append(0.9 if side == 0 else 0.2)
                bl.append(min(bones_, key=lambda nm: K.dist_seg(c, bh(nm), bt(nm))))
    row = 2 * (na + 1)
    idx = lambda i, side, k: i * row + side * (na + 1) + k
    for i in range(nt):
        for k in range(na):
            faces.append((idx(i, 0, k), idx(i, 0, k + 1), idx(i + 1, 0, k + 1), idx(i + 1, 0, k)))   # outer
            faces.append((idx(i, 1, k), idx(i + 1, 1, k), idx(i + 1, 1, k + 1), idx(i, 1, k + 1)))   # inner
        for k in (0, na):                                                                          # the edges
            faces.append((idx(i, 0, k), idx(i + 1, 0, k), idx(i + 1, 1, k), idx(i, 1, k)))
    for k in range(na):                                                                            # the root's lip
        faces.append((idx(0, 0, k), idx(0, 1, k), idx(0, 1, k + 1), idx(0, 0, k + 1)))
        faces.append((idx(nt, 0, k), idx(nt, 0, k + 1), idx(nt, 1, k + 1), idx(nt, 1, k)))
    part.add(verts, faces, BARK, gs, bl)


parts_bark = []
if FLAYER:
    bark = Part('bogbeast_bark')
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
        ua, ue = bh(f'upperarm.{side}'), bt(f'upperarm.{side}')
        ula, ule = bh(f'upperleg.{side}'), bt(f'upperleg.{side}')
        lla, lle = bh(f'lowerleg.{side}'), bt(f'lowerleg.{side}')
        FA = [f'lowerarm.{side}', f'hand.{side}']; UA = [f'upperarm.{side}', f'lowerarm.{side}']
        # the forearm: a big shard on the top and one down the outer side, pointing out over the hand; a third
        # underneath pointing back at the elbow
        shard(bark, la.lerp(le, 0.1), le.lerp(la, -0.12), 0.25, math.pi / 2, 0.9, 0.05, FA, flare=0.1)
        shard(bark, la.lerp(le, 0.2), le.lerp(la, -0.02), 0.26, math.pi / 2 - 1.5 * s, 0.6, 0.05, FA, flare=0.12, twist=0.3 * s)
        shard(bark, le.lerp(la, 0.15), la.lerp(le, -0.05), 0.24, -math.pi / 2, 0.7, 0.045, FA, flare=0.1)
        # the upper arm: one plate over the top, pointing at the shoulder
        shard(bark, ue.lerp(ua, 0.05), ua.lerp(ue, 0.25), 0.19, math.pi / 2, 0.8, 0.045, UA, flare=0.08)
        # the thigh and shin: plates down the front and outer side
        shard(bark, ula.lerp(ule, 0.05), ule.lerp(ula, -0.1), 0.23, -math.pi / 2 + 0.9 * s, 0.85, 0.045,
              ['hips', f'upperleg.{side}', f'lowerleg.{side}'], flare=0.07)
        shard(bark, V((lle.x, lle.y, 0.12)), lla.lerp(lle, -0.1), 0.23, -math.pi / 2 - 0.4 * s, 0.95, 0.05,
              [f'lowerleg.{side}', f'foot.{side}'], flare=0.08)
    parts_bark = [bark.build(smooth=False)]

# ---- The face: small and sunken under the mane, a heavy brow, deep sockets, a long drooping nose ----------------------
tree0 = K.surface([body])
FTOP = HT.z + 0.02
FBOT = HD.z - 0.12
FH = FTOP - FBOT


def face_w(t):   # an oval: narrow at the muzzle, widest at the eyes, rounded over the brow
    return 0.04 + 0.13 * max(0.0, 1 - ((t - 0.62) / 0.62) ** 2) ** 0.5


def face_off(u, t):
    d = 0.05 * (1 - u * u) ** 0.6
    d += 0.05 * math.exp(-((t - 0.8) / 0.05) ** 2) * (1 - 0.3 * u * u)              # the brow, heavy
    for e in (-0.48, 0.48):
        d -= 0.07 * math.exp(-((u - e) / 0.2) ** 2 - ((t - 0.7) / 0.06) ** 2)          # the sockets
    # The nose: a long ridge from between the eyes down, swelling to a drooping bulb.
    d += (0.04 + 0.06 * ss(0.62, 0.25, t)) * math.exp(-(u / (0.18 + 0.12 * ss(0.62, 0.2, t))) ** 2) * ss(0.08, 0.22, t) * ss(0.78, 0.66, t)
    return d


face = Part('tarbeast_face')
NU, NT = 13, 26
verts = []; gs = []; bones = []; pids = []
for j in range(NT):
    t = j / (NT - 1)
    zt = FBOT + FH * t
    for i in range(NU):
        u = -1 + 2 * i / (NU - 1)
        x = u * face_w(t)
        loc, n = K.hit(tree0, V((x * 0.8, -2, zt)), V((0, 1, 0)))
        yb = loc.y if loc else -0.25
        y = yb - 0.02 - face_off(u, t) - 0.03 * (1 - u * u) ** 0.5
        verts.append(V((x, y, zt))); gs.append(t); bones.append('head'); pids.append(FACE)
faces = []
for j in range(NT - 1):
    for i in range(NU - 1):
        a = j * NU + i; faces.append((a, a + 1, a + 1 + NU, a + NU))
back0 = len(verts)
for j in range(NT):
    for i in range(NU):
        p = verts[j * NU + i]; verts.append(p + V((0, 0.12, 0))); gs.append(gs[j * NU + i]); bones.append('head'); pids.append(FACE)
for j in range(NT - 1):
    for i in range(NU - 1):
        a = back0 + j * NU + i; faces.append((a + NU, a + 1 + NU, a + 1, a))
for j in range(NT - 1):
    for i in (0, NU - 1):
        a, b = j * NU + i, (j + 1) * NU + i
        faces.append((a, b, back0 + b, back0 + a) if i == 0 else (b, a, back0 + a, back0 + b))
for i in range(NU - 1):
    for j in (0, NT - 1):
        a, b = j * NU + i, j * NU + i + 1
        faces.append((b, a, back0 + a, back0 + b) if j == 0 else (a, b, back0 + b, back0 + a))
face.add(verts, faces, pids, gs, bones)
face = face.build()
print('FACE tris', K.tris(face))
ftree = K.surface([face])

bits = Part('tarbeast_bits')
# Eyes: pale glowing points in the sockets.
EYES = []
for s in (1, -1):
    zt = FBOT + FH * 0.7
    loc, n = K.hit(ftree, V((0.48 * face_w(0.7) * s, -2, zt)), V((0, 1, 0)))
    if loc:
        EYES.append(loc)
        K.ellipsoid(bits, loc + V((0, 0.004, 0)), (0.026, 0.014, 0.017), EYE, 'head', seg=10, rings=6, g=1.0)

# The beard: thick moss tendrils hanging from the nose and the muzzle, down over the chest.
beard = Part('tarbeast_beard')
for k in range(11):
    u = -0.85 + 1.7 * k / 10
    t = 0.12 + 0.2 * (1 - abs(u))
    loc, n = K.hit(ftree, V((u * face_w(t) * 0.9, -2, FBOT + FH * t)), V((0, 1, 0)))
    if not loc: continue
    L = 0.4 + 0.25 * (1 - abs(u)) + R.uniform(-0.05, 0.05)
    d = V((u * 0.25, -0.25, -1)).normalized()
    K.tongue(beard, loc + V((0, 0.02, 0)), d, L, 0.05 - 0.01 * abs(u), BEARD, 'head', bend=V((0, 0.6, -0.4)), bendk=0.5,
             sides=6, rings=6, flat=0.6, twist=R.uniform(-1, 1), g0=0.0, g1=1.0)
beard = beard.build()
# (the beard rides the head at its root, the chest below)
for v in beard.data.vertices:
    w = ss(FBOT - 0.25, FBOT, v.co.z)
    beard.vertex_groups['head'].add([v.index], w, 'REPLACE')
    (beard.vertex_groups.get('chest') or beard.vertex_groups.new(name='chest')).add([v.index], 1 - w, 'REPLACE')

# ---- The mane: a thick mantle of moss over crown, shoulders, hump and back, hanging in heavy strands ----------------
tree = K.surface([body])
mm, mmo = K.family('tarbeast_moss', 0.022)
mantle = []
DOME_Y = HT.y + 0.12
for ix in range(-10, 11):
    for iy in range(-5, 9):
        x = ix * 0.055; y = iy * 0.055
        if abs(x) > 0.5 - 0.12 * max(0, -y): continue
        loc, n = K.hit(tree, V((x, y, 3)), V((0, 0, -1)))
        if not loc or loc.z < CH.z - 0.05: continue
        if y < 0.02 and abs(x) < 0.17 and loc.z < FTOP + 0.02: continue          # (the face's own place)
        mantle.append((loc, n))
        r = 0.05 + 0.07 * R.random() ** 2
        # (a dome: highest over the crown and the hump, sloping down to the shoulders' ends, never a flat cushion)
        rr = ((x / 0.5) ** 2 + ((y - DOME_Y) / 0.4) ** 2) ** 0.5
        lift = 0.14 * max(0.0, 1 - rr * rr)
        B(mm, loc + n * (0.03 + 0.04 * R.random()) + V((0, 0, lift)), r, 1.2, 1.2, 0.8)
        if lift > 0.05: B(mm, loc + V((0, 0, lift * 0.5)), r + 0.02, 1.2, 1.2, 1.0)   # (filled beneath)
        if n.z < 0.75 and R.random() < 0.5:   # (the edge: lobes drooping over it)
            out = V((n.x, n.y, 0)).normalized() if V((n.x, n.y, 0)).length > 0.05 else V((0, 1, 0))
            B(mm, loc + out * 0.07 + V((0, 0, -0.1)), 0.07 + 0.03 * R.random(), 1.0, 1.0, 1.6)
for k in range(5):   # a cowl over the crown, overhanging the brow
    x = -0.14 + 0.07 * k
    B(mm, V((x, HT.y - 0.04, FTOP + 0.05)), 0.075, 1.2, 1.1, 0.8)
for s in (1, -1):    # the hood's sides, framing the face
    for k in range(6):
        t = 0.05 + 0.2 * k
        B(mm, V((s * (face_w(min(t, 1.0)) + 0.08), HD.y - 0.06 - 0.03 * (1 - t), FBOT + FH * t)), 0.09, 1.0, 1.2, 1.0)
moss = K.to_mesh(mmo, 'tarbeast_moss', voxel=0.02, ratio=0.09, smooth_it=4)
pa = moss.data.attributes['pid'].data
for i in range(len(moss.data.vertices)): pa[i].value = MOSS
K.soft_weights(moss, ['chest', 'head', 'upperarm.l', 'upperarm.r', 'spine'], t0=T0, bias={'head': 1.4})
mtree = K.surface([moss])

# The strands: thick, broad, tapering locks hanging down off the mantle's edge (front, sides and back), longest down
# the chest beside the face, as the bog beast's long shaggy mane.
strands = Part('tarbeast_strands')
edge = [(l, n) for l, n in mantle if n.z < 0.8 and not (abs(l.x) < 0.17 and l.y < 0)]
R.shuffle(edge)
for loc0, n0 in edge[:30]:
    d = V((n0.x, n0.y, 0)); d = d.normalized() if d.length > 0.05 else V((0, 1, 0))
    loc, n = K.hit(mtree, loc0 + d * 0.5 + V((0, 0, 0.02)), -d)   # (out on the mantle's own surface)
    if not loc: continue
    if abs(loc.x) > 0.5: continue                  # (off the shoulders' ends the arms swing them away)
    front = max(0.0, -d.y)
    L = 0.28 + 0.3 * front + R.uniform(-0.06, 0.08)
    dd = V((d.x * 0.3, d.y * 0.3, -1)).normalized()
    bone = 'chest' if abs(loc.x) < 0.36 else ('upperarm.l' if loc.x > 0 else 'upperarm.r')
    K.tongue(strands, loc - n * 0.03, dd, L, 0.06, STRAND, bone, bend=V((d.x, d.y, -0.2)), bendk=0.25, sides=5, rings=5,
             flat=0.45, twist=R.uniform(-1, 1), g0=0.0, g1=1.0)
for s, off in [(1, 0.1), (-1, 0.1), (1, 0.22), (-1, 0.22), (1, 0.33), (-1, 0.33)]:
    for k in range(7):
        t = 0.15 + 0.12 * k
        x = s * (face_w(min(t, 1.0)) + off + 0.04 * R.random())
        loc, n = K.hit(mtree, V((x, -2, FBOT + FH * t)), V((0, 1, 0)))
        if not loc: continue
        L = 0.45 + 0.25 * (1 - t) + R.uniform(-0.05, 0.08)
        K.tongue(strands, loc + V((0, 0.03, 0)), V((s * 0.15, -0.2, -1)).normalized(), L, 0.065, STRAND, 'chest',
                 bend=V((s * 0.3, 0.2, -0.2)), bendk=0.3, sides=5, rings=5, flat=0.45, twist=R.uniform(-1, 1), g0=0.0, g1=1.0)
# A ring of locks all round the mane's hem (sides and back; the front's are above), so it hangs as a shaggy shroud.
mz0 = min((moss.matrix_world @ v.co).z for v in moss.data.vertices)
for k in range(90):
    a = 2 * math.pi * k / 90 + R.uniform(-0.02, 0.02)
    d = V((math.sin(a), -math.cos(a), 0))
    if -d.y > 0.55: continue                        # (the front: the face and the hood's own locks)
    best = None
    for zz in [mz0 + 0.03 + 0.04 * i for i in range(8)]:
        loc, n = K.hit(mtree, V((0, DOME_Y - 0.05, zz)) + d * 1.5, -d)
        if loc: best = (loc, n); break
    if not best: continue
    loc, n = best
    if abs(loc.x) > 0.52: continue
    L = 0.3 + 0.2 * R.random() + 0.12 * max(0.0, d.y)
    bone = 'chest' if abs(loc.x) < 0.36 else ('upperarm.l' if loc.x > 0 else 'upperarm.r')
    K.tongue(strands, loc - d * 0.03, V((d.x * 0.6, d.y * 0.6, -1)).normalized(), L, 0.065, STRAND, bone,
             bend=V((0, 0, -1)), bendk=0.5, sides=4, rings=5, flat=0.45, twist=R.uniform(-1, 1), g0=0.0, g1=1.0)
strands = strands.build()

# Sprouts: pale blue flowers and bright star-leaves on the crown and the shoulders, and a few on the body.
spr = Part('tarbeast_sprouts')


def flower(loc, n, bone, size=1.0):
    u, w = K.frame(n)
    for p in range(5):
        a = 2 * math.pi * p / 5 + R.uniform(-0.1, 0.1)
        d = (u * math.cos(a) + w * math.sin(a) + n * 0.35).normalized()
        K.tongue(spr, loc + n * 0.01, d, 0.05 * size, 0.024 * size, PETAL, bone, bend=n, bendk=0.3, sides=4, rings=3, flat=0.35,
                 profile=lambda t: 0.8 + 0.6 * math.sin(t * math.pi * 0.7))
    K.ellipsoid(spr, loc + n * 0.02, (0.014 * size, 0.014 * size, 0.012 * size), CORE, bone, seg=6, rings=4, g=1.0)


def leaves(loc, n, bone, size=1.0, k=3):
    u, w = K.frame(n)
    a0 = R.uniform(0, 6.28)
    for p in range(k):
        a = a0 + 2 * math.pi * p / k
        d = (u * math.cos(a) + w * math.sin(a) + n * 0.7).normalized()
        K.tongue(spr, loc - n * 0.01, d, 0.12 * size, 0.035 * size, LEAF, bone, bend=-n, bendk=0.4, sides=4, rings=4, flat=0.3,
                 profile=lambda t: (0.6 + 0.9 * math.sin(t * math.pi)) * (1 - t) ** 0.3, g0=0.0, g1=1.0)


tops = [(l, n) for l, n in mantle]
R.shuffle(tops)
fl = 0; lv = 0
for l, n in tops:
    ml, mn = K.hit(mtree, V((l.x, l.y, 3)), V((0, 0, -1)))
    if not ml or abs(ml.x) > 0.4: continue
    bone = 'head' if (abs(ml.x) < 0.18 and ml.y < HT.y + 0.12) else 'chest'
    if fl < 7: flower(ml, mn, bone, R.uniform(0.9, 1.3)); fl += 1
    elif lv < 9: leaves(ml, mn, bone, R.uniform(0.8, 1.2)); lv += 1
    else: break
for s in (1, -1):   # a leaf-star on each knee and forearm, a flower on a foot
    side = 'l' if s > 0 else 'r'
    lle = bh(f'lowerleg.{side}')
    loc, n = K.hit(btree, lle + V((0, -1, 0.05)), V((0, 1, 0)))
    if loc: leaves(loc, n, f'lowerleg.{side}', 0.8)
    la, le = bh(f'lowerarm.{side}'), bt(f'lowerarm.{side}')
    loc, n = K.hit(btree, la.lerp(le, 0.4) + V((0, 0, 1)), V((0, 0, -1)))
    if loc: leaves(loc, n, f'lowerarm.{side}', 0.8)

# ---- Claws: three huge hooked claws and a thumb on each hand; three blunt toe claws on each foot -------------------
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    ha, he = bh(f'hand.{side}'), bt(f'hand.{side}')
    root = ha.lerp(he, 0.75)
    for k, dy in enumerate((-0.08, 0.0, 0.08)):
        d = V((1.0 * s, dy * 1.8, -0.2)).normalized()
        K.tongue(bits, root + V((0, dy, 0)), d, 0.48 - 0.06 * abs(k - 1), 0.075, CLAW, f'hand.{side}', bend=V((0, 0, -1)),
                 bendk=1.0, sides=7, rings=7, flat=0.6, g0=0.0, g1=1.0)
    K.tongue(bits, ha.lerp(he, 0.3) + V((0, -0.1, 0)), V((0.4 * s, -0.8, -0.3)), 0.22, 0.05, CLAW, f'hand.{side}',
             bend=V((0, 0, -1)), bendk=0.6, sides=6, rings=5, flat=0.6)
    fa = bh(f'foot.{side}')
    for dx in (-0.1, 0.0, 0.1):
        K.tongue(bits, V((fa.x + dx + 0.02 * s, fa.y - 0.25, 0.08)), V((dx, -1, -0.3)).normalized(), 0.12, 0.045, CLAW,
                 f'foot.{side}', bend=V((0, 0, -1)), bendk=0.8, sides=6, rings=4, flat=0.7)

# ---- Tar drips: thick black drops hanging off the elbows, the belly and the jaw of the hump ---------------------------
for s in (1, -1):
    side = 'l' if s > 0 else 'r'
    le = bh(f'lowerarm.{side}')
    for k in range(2):
        loc, n = K.hit(btree, le + V((s * 0.05 * k, 0.02, -1)), V((0, 0, 1)))
        if loc: K.tongue(bits, loc + V((0, 0, 0.02)), V((0, 0, -1)), 0.12 + 0.06 * k, 0.04, DRIP, f'lowerarm.{side}', sides=6, rings=5,
                         profile=lambda t: 0.55 + 0.5 * math.sin(t * math.pi * 0.9))
for x in (-0.18, 0.05, 0.2):
    loc, n = K.hit(btree, V((x, -1, SP.z - 0.05)), V((0, 1, 0)))
    if loc: K.tongue(bits, loc + V((0, 0.01, 0)), V((0, -0.2, -1)).normalized(), 0.14, 0.04, DRIP, 'spine', sides=6, rings=5,
                     profile=lambda t: 0.55 + 0.5 * math.sin(t * math.pi * 0.9))
bits = bits.build(); spr = spr.build()

parts = [body] + legs + [cords, face, beard, moss, strands, spr, bits] + parts_bark
print('TRIS', {o.name: K.tris(o) for o in parts}, sum(K.tris(o) for o in parts))


# ---- Paint ------------------------------------------------------------------------------------------------------------
COATS = {
    # Un'Goro's tar beasts: blue-black glossy tar, slate-blue sheen, a green moss mane, pale blue flowers.
    'tar': dict(tar=rgb(30, 38, 54), sheen=rgb(110, 140, 170), dark=rgb(8, 10, 18), cord=rgb(44, 56, 78),
                moss=rgb(34, 120, 84), moss_l=rgb(96, 200, 132), moss_d=rgb(10, 52, 40), face=rgb(40, 104, 80),
                claw=rgb(120, 150, 170), claw_t=rgb(210, 226, 236), petal=rgb(190, 220, 255), core=rgb(250, 240, 170),
                leaf=rgb(70, 200, 60), leaf_t=rgb(190, 250, 110), eye=rgb(225, 245, 255)),
    # Classic's bog beasts of the swamps (a spare atlas): brown-green mud, yellow-green moss, pale yellow flowers.
    'bog': dict(tar=rgb(64, 60, 36), sheen=rgb(150, 150, 96), dark=rgb(22, 20, 10), cord=rgb(80, 72, 40),
                moss=rgb(86, 132, 30), moss_l=rgb(176, 214, 70), moss_d=rgb(30, 60, 12), face=rgb(92, 120, 40),
                claw=rgb(150, 140, 100), claw_t=rgb(230, 222, 190), petal=rgb(255, 236, 160), core=rgb(250, 150, 60),
                leaf=rgb(110, 200, 50), leaf_t=rgb(220, 250, 120), eye=rgb(255, 230, 150)),
    # The moss flayer (FORM=flayer; Feralas's Warpwood moss flayers, and most of Classic's bog beasts): a dark, mossy
    # green-brown hide, a deep green mane, crimson bark plating, yellow flowers.
    'moss': dict(tar=rgb(42, 54, 30), sheen=rgb(116, 140, 80), dark=rgb(12, 16, 8), cord=rgb(70, 46, 30),
                 moss=rgb(24, 88, 50), moss_l=rgb(78, 168, 92), moss_d=rgb(6, 38, 22), face=rgb(40, 88, 58),
                 claw=rgb(150, 136, 110), claw_t=rgb(236, 226, 196), petal=rgb(255, 220, 90), core=rgb(250, 140, 50),
                 leaf=rgb(70, 190, 70), leaf_t=rgb(200, 250, 120), eye=rgb(240, 255, 170),
                 bark=rgb(150, 34, 30), bark_l=rgb(232, 96, 70), bark_d=rgb(54, 10, 10)),
}


def paint(Pt, C):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    z = pos[..., 2:3]
    up = np.clip(nrm[..., 2:3], -1, 1)
    n1 = fbm(pos, 3.0, 3, 3)[..., None]; n2 = fbm(pos, 9.0, 3, 4)[..., None]
    # Tar: near black, a cool sheen on the tops and in long wet streaks running down, darkest beneath and in creases.
    streak = fbm(pos * np.array([3.0, 3.0, 0.35], np.float32), 6.0, 2, 7)[..., None]
    tar = mix(C['tar'], C['sheen'], ss(0.25, 0.95, up) * 0.45 + ss(0.62, 0.8, streak) * 0.35)
    tar = mix(tar, C['sheen'], ss(0.55, 0.9, -nrm[..., 1:2]) * ss(-0.1, 0.4, up) * 0.18)      # (the planes toward us)
    tar = mix(tar, C['dark'], np.clip(-up, 0, 1) * 0.55 + ss(0.55, 0.8, n2) * 0.2)
    # Root ridges painted on: long twisting grooves.
    tw = np.sin((pos[..., 0:1] * 3 + pos[..., 2:3] * 9 + n1 * 6) * 2.0)
    tar = mix(tar, C['dark'], ss(0.75, 0.95, tw) * 0.5); tar = mix(tar, C['sheen'], ss(-0.95, -0.8, tw) * 0.15)
    # Moss creeping onto the body from the mane: the shoulders' tops and down the back.
    mossy = ss(CH.z - 0.1, CH.z + 0.15, z) * ss(0.2, 0.6, up) * ss(0.45, 0.55, n1 + 0.1) * ss(0.6, 0.45, np.abs(pos[..., 0:1]))
    mossc = mix(C['moss'], C['moss_l'], np.clip(up, 0, 1) * 0.5 + (n2 - 0.5) * 0.5)
    tar = mix(tar, mossc, mossy * 0.9)
    tar = tar * (0.4 + 0.6 * ao)
    cord = mix(C['cord'], C['sheen'], ss(0.4, 1.0, g) * 0.6 + ss(0.3, 0.9, up) * 0.25)
    cord = mix(cord, C['dark'], ss(0.3, 0.0, g) * 0.7) * (0.45 + 0.55 * ao)
    # The mane: dark in the hollows, bright on the tops, combed into downward strands.
    strands_n = fbm(pos * np.array([1, 1, 0.2], np.float32), 14.0, 2, 9)[..., None]
    mm = mix(C['moss_d'], C['moss'], ss(0.15, 0.7, ao))
    mm = mix(mm, C['moss_l'], np.clip(up, 0, 1) * 0.6 * ss(0.35, 0.8, n2 + 0.2))
    mm = mix(mm, C['moss_d'], ss(0.5, 0.8, strands_n) * 0.5); mm = mix(mm, C['moss_l'], ss(0.4, 0.2, strands_n) * 0.4)
    st = mix(C['moss_d'], C['moss'], ss(0.0, 0.3, g)); st = mix(st, C['moss_l'], ss(0.45, 1.0, g) * 0.6)
    st = mix(st, C['moss_d'], ss(0.55, 0.8, strands_n) * 0.4) * (0.5 + 0.5 * ao)
    # The face: moss-green, darker round the eyes, the brow and nose catching the light.
    fc = mix(C['face'], C['moss_l'], np.clip(up, 0, 1) * 0.4 + ss(0.6, 0.95, -nrm[..., 1:2]) * 0.2)
    fc = mix(fc, C['moss_d'], (1 - ao) ** 0.7 * 0.95) * (0.35 + 0.65 * ao ** 1.3)
    bd = mix(C['face'], C['moss_l'], ss(0.4, 1.0, g) * 0.5); bd = mix(C['moss_d'], bd, ss(0.0, 0.25, g))
    claw = mix(C['claw'], C['claw_t'], ss(0.2, 1.0, g)) * (0.55 + 0.45 * ao)
    claw = mix(C['dark'] * 2, claw, ss(0.0, 0.15, g))
    leaf = mix(C['leaf'] * 0.6, C['leaf'], ss(0.0, 0.35, g)); leaf = mix(leaf, C['leaf_t'], ss(0.6, 1.0, g))
    drip = mix(C['dark'], C['sheen'], ss(0.2, 0.9, -nrm[..., 1:2]) * 0.4 + ss(0.4, 1.0, up) * 0.3)
    col = tar
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(CORD), cord, col); col = np.where(S(MOSS), mm, col); col = np.where(S(STRAND), st, col)
    col = np.where(S(FACE), fc, col); col = np.where(S(BEARD), bd, col); col = np.where(S(CLAW), claw, col)
    col = np.where(S(LEAF), leaf, col); col = np.where(S(DRIP), drip, col)
    col = np.where(S(PETAL), C['petal'] * (0.75 + 0.25 * ao), col); col = np.where(S(CORE), C['core'] * np.ones_like(col), col)
    col = np.where(S(EYE), C['eye'] * np.ones_like(col), col)
    if 'bark' in C:  # (the moss flayer's bark plates: crimson, grooved along their length, lit edges, dark beneath)
        gr = np.sin((pos[..., 0:1] * 7 + pos[..., 1:2] * 7 + pos[..., 2:3] * 22 + n1 * 5) * 1.5)
        bk = mix(C['bark'], C['bark_l'], ss(0.1, 0.9, up) * 0.45 + ss(0.6, 0.95, g) * 0.25)
        bk = mix(bk, C['bark_d'], ss(0.55, 0.95, gr) * 0.6 + ss(0.5, 0.1, g) * 0.6) * (0.45 + 0.55 * ao)
        col = np.where(S(BARK), bk, col)
    return col


P = K.bake(parts, ao=True)
for coat in (('moss',) if FLAYER else ('tar', 'bog')):
    K.save_tex(paint(P, COATS[coat]), f'{OUT}/{NAME}{"" if coat in ("tar", "moss") else "_" + coat}_texture.png')
for o in parts: o.data.materials.clear()
mats = K.materials(NAME, parts, f'{OUT}/{NAME}_texture.png',
                   {'': ([BODY, FACE, MOSS, STRAND, CLAW, CORD, LEAF, DRIP, BEARD, BARK], 0, None), '_glow': ([EYE, PETAL, CORE], 0.4, None)})
mats[0].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8 if FLAYER else 0.5   # (wet tar: a little gloss)
K.strip_attrs(parts)
obj = K.join(parts, 'Bog_Beast' if FLAYER else 'Tar_Beast')
K.export([obj], NAME)
