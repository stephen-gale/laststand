# The makrura (Classic WoW's lobster-men of the Durotar coast, Desolace's Sar'theris Strand and Azshara: the Clackers,
# Snapclaws, Drysnap and Makrinni), built in the broad Vanilla WoW style on KayKit's Barbarian rig: his armature and
# every one of the Adventurers' animations kept, all his meshes set aside, and a new creature grown round the bones from
# soft blobs (metaballs, as the worgen's and the bear's), so every piece is smooth and rounded, never faceted.
# What sells a makrura at phone distance: squat and wider than tall; a pale, ridged, upright belly under a great domed
# carapace that hoods the shoulders and back, its rim a ring of overlapping plates, spotted; a narrow wedge of a face
# between two stalked eyes, two thick horn-like antennae hooking outward, a beard of long feelers drooping from the mouth
# to the belly; two huge rounded claws held low in front; four splayed, pointed crab's legs; a segmented tail curled
# under. (Reference brief: mobs/makrura/reference-brief.md on the models branch.)
#
# An arthropod is a chain of hard segments, so most pieces ride one bone each, rigidly (the gaps at the joints read as
# a shell's joints): the arms' segments and claws, the legs' segments, the head, eyes, antennae and feelers. Only the
# belly and the carapace are skinned with bone heat (hips, spine and chest).
#
# Two roles, one script (the same body, so they always match):
#   makrura      the Reefclaw Pincher: the common makrura, a red-orange shell with cream spots, a pale cream belly.
#   makrurabrute the Reefclaw Shellback: the old, heavy-shelled kind, a dark slate shell with ochre rims, an ochre belly,
#                a row of horns along the carapace's rim (its own kit, only in its GLB).
# Variants (material only, unwired): a green-shelled one (the Drysnap's) and a deep blue one.
#
#   python scripts/blender/makrura.py <KayKit Adventurers dir> <out dir>
# writes <out>/makrura.glb, <out>/makrurabrute.glb, makrura.blend and the textures.
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
FAST = os.environ.get('FAST') == '1'  # (shape checks: flat colours, no bake)
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(23)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Makrura_Rig'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1); pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o)
removed.hide_render = removed.hide_viewport = True

# ---- 1. Metaball families, each one piece (pid = what it's painted as) ----------------------------------------------
# The rest pose here is KayKit's T-pose (facing -Y, Z up, +X his left); the stance (claws forward and low) is posed and
# made the rest pose in step 4.
SHELL, BELLY, RIM, CLAW, CLAWTIP, LEG, FACE, EYE, PUPIL, FEELER, ANTENNA, HORN, TAIL = range(13)
NPART = 15.0
X, Y, UP = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); F = -Y
FAMS = []  # (metaball object, name, pid, rigid bone or None (bone heat), voxel, decimate ratio, mirror)
def family(name, pid, bone, res=0.014, voxel=0.01, ratio=0.12, mirror=False):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o)
    FAMS.append((o, name, pid, bone, voxel, ratio, mirror)); return mb
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    return e
def along(d): return V((0, 1, 0)).rotation_difference(d)
def chain(mb, a, d, L, r0, r1, n=5, curl=V((0, 0, 0)), flat=1.0):
    """A tapering chain of blobs from a along d (bending by curl as it goes): a feeler, a horn, a finger."""
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 + (r1 - r0) * t, flat, 1.3, 1.0, rot=along(dd))
        p = p + dd * (L / (n - 1))
    return p
def seg(mb, a, b, ra, rb, n=5):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t)
def path(a, d, L, n=10, curl=V((0, 0, 0))):
    """Points along a curve from a along d, bending by curl as it goes."""
    d = d.normalized(); p = a.copy(); out = [p.copy()]
    for i in range(1, n):
        t = i / (n - 1); dd = (d + curl * t).normalized(); p = p + dd * (L / (n - 1)); out.append(p.copy())
    return out
LOFTS = []  # thin tapering pieces (feelers, antennae, leg tips) as smooth lofted tubes: a metaball chain this thin
            # breaks into beads
def loft(name, pid, bone, pts, r0, r1, sides=10, flat=1.0):
    verts, faces = [], []; n = len(pts); a = None
    for i, p in enumerate(pts):
        t = i / (n - 1); r = r0 + (r1 - r0) * t ** 0.9
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        if a is None: a = d.cross(UP) if abs(d.z) < 0.95 else d.cross(X)
        a = a - d * a.dot(d); a.normalize(); b = d.cross(a)   # (carried along the curve, so the rings never twist)
        if i == n - 1 and r1 <= 0.0005: verts.append(p); continue
        for k in range(sides):
            ang = 2 * math.pi * k / sides; verts.append(p + (a * math.cos(ang) * flat + b * math.sin(ang)) * r)
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides; A = i * sides
            if i == n - 2 and r1 <= 0.0005: faces.append((A + k, A + k2, len(verts) - 1))
            else: faces.append((A + k, A + k2, A + sides + k2, A + sides + k))
    faces.append(tuple(reversed(range(sides))))
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.validate()
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    bmx = bmesh.new(); bmx.from_mesh(me); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(me); bmx.free()
    for p in me.polygons: p.use_smooth = True
    ob['pid'] = pid; ob['bone'] = bone; LOFTS.append(ob); return ob

# The belly: an upright column of ridged segments, pale; broad and deep, pot-bellied low down, narrowing to the neck.
bm_ = family('Makrura_Belly', BELLY, None, voxel=0.011, ratio=0.1)
for k, (z, rx, ry) in enumerate(((0.45, 0.17, 0.15), (0.53, 0.25, 0.2), (0.63, 0.27, 0.21), (0.74, 0.27, 0.21), (0.85, 0.26, 0.2),
                                 (0.96, 0.24, 0.19), (1.06, 0.21, 0.17), (1.15, 0.16, 0.14))):
    blob(bm_, V((0, -0.03, z)), ry, rx / ry, 1.0, 0.42, stiff=3.0)   # (thin rings, so the ridges between them show)
blob(bm_, V((0, 0.02, 0.78)), 0.2, 1.15, 0.9, 1.75)                # the core the rings sit round
# The tail: a segmented fan curled up under the belly between the legs (the pale "apron" seen from the front).
tl = family('Makrura_Tail', TAIL, 'hips', voxel=0.009, ratio=0.14)
for k in range(4):   # plates tucked up under the belly's front, each narrower than the last
    blob(tl, V((0, -0.12 - 0.035 * k, 0.4 + 0.035 * k)), 0.11 - 0.015 * k, 1.5 - 0.1 * k, 0.6, 0.36, rot=Quaternion(X, 0.5 + 0.15 * k), stiff=3.0)
for s in (-1, 0, 1):  # the fan of flippers at its tip, folded up against the belly
    blob(tl, V((0.06 * s, -0.24, 0.56)), 0.045, 0.85, 0.4, 1.25, rot=Quaternion(Y, -0.45 * s))
# The carapace: a great dome over the back and shoulders, hooding them, down the back to the hips.
sh = family('Makrura_Shell', SHELL, None, voxel=0.012, ratio=0.1)
blob(sh, V((0, 0.13, 1.08)), 0.3, 1.45, 0.85, 0.75)
blob(sh, V((0, 0.2, 0.85)), 0.3, 1.25, 0.78, 0.85)
blob(sh, V((0, 0.2, 0.62)), 0.24, 1.15, 0.75, 0.85)
for s in (1, -1):
    blob(sh, V((0.27 * s, 0.03, 1.13)), 0.17, 1.1, 1.2, 0.7)       # the hood over each shoulder
# The rim: a ring of overlapping rounded plates round the shell's edge (lighter, the Classic makrura's banded look).
rim = family('Makrura_Rim', RIM, None, voxel=0.009, ratio=0.12)
for k in range(11):
    a = math.radians(-125 + 250 * k / 10)          # round from his left shoulder, over the back, to his right
    out = V((math.sin(a), math.cos(a) * 0.75, 0)).normalized()
    c = V((math.sin(a) * 0.44, 0.08 + math.cos(a) * 0.33, 1.1 - 0.14 * (1 - abs(math.sin(a)))))
    blob(rim, c, 0.115, 1.0, 0.36, 0.7, rot=along(out), stiff=3.0)   # (broad flat plates, overlapping)
for k in range(5):  # a lower row down the back
    a = math.radians(-64 + 32 * k)
    blob(rim, V((math.sin(a) * 0.38, 0.36 + math.cos(a) * 0.05, 0.7)), 0.1, 1.0, 0.34, 0.7, rot=along(V((math.sin(a), math.cos(a), 0))), stiff=3.0)  # (upright plates)

# The head: a narrow wedge of a face (a lobster's rostrum) sunk into the front of the carapace.
HC = V((0, -0.11, 1.34))
hd = family('Makrura_Head', FACE, 'head', voxel=0.007, ratio=0.14)
blob(hd, HC, 0.08, 1.15, 1.0, 1.15)
blob(hd, HC + V((0, -0.06, 0.04)), 0.05, 0.9, 1.0, 1.4)          # the brow ridge, up between the eyes
blob(hd, HC + V((0, -0.08, -0.05)), 0.045, 0.9, 1.0, 1.4)        # the wedge narrowing down to the mouth parts
blob(hd, HC + V((0, -0.08, 0.13)), 0.03, 1.0, 1.0, 1.6)          # the rostrum's spike, up the middle
for s in (1, -1):
    blob(hd, HC + V((0.07 * s, -0.02, 0.0)), 0.05, 1.0, 1.0, 1.1)  # cheeks
# Eyestalks and the eyes: big, round, white-rimmed, on short thick stalks out to the sides and up.
ey = family('Makrura_Eyes', EYE, 'head', voxel=0.006, ratio=0.2)
pu = family('Makrura_Pupils', PUPIL, 'head', voxel=0.005, ratio=0.3)
for s in (1, -1):
    base = HC + V((0.05 * s, -0.05, 0.06)); d = V((0.8 * s, -0.25, 1.0)).normalized()
    tip = chain(hd, base, d, 0.11, 0.032, 0.03, n=4)
    blob(ey, tip + d * 0.02, 0.05)
    blob(pu, tip + d * 0.02 + V((0.012 * s, -0.04, 0.01)), 0.024, 1.0, 0.6, 1.0)
# The antennae: two thick horn-like feelers, up and out, the tips hooking outward (as the Classic makrura's).
for s in (1, -1):
    loft(f'Makrura_Antenna_{"l" if s > 0 else "r"}', ANTENNA, 'head', path(HC + V((0.03 * s, -0.05, 0.1)), V((0.35 * s, 0.05, 1.0)), 0.3, 12, curl=V((1.3 * s, 0.1, -0.5))),
         0.04, 0.016, sides=12)
# The feelers: a beard of long tapering mouth-tentacles drooping from the mouth down over the belly.
for k, x in enumerate((-0.06, -0.035, -0.012, 0.012, 0.035, 0.06)):
    L = 0.36 - abs(x) * 2.2
    loft(f'Makrura_Feeler_{k}', FEELER, 'head', path(HC + V((x, -0.13, -0.07)), V((x * 2.5, -0.5, -1.0)), L, 10, curl=V((x * 3, 0.55, 0.0))),
         0.02, 0.0, sides=8)
for s in (1, -1):  # two short mandible-feelers at the corners
    loft(f'Makrura_Mandible_{"l" if s > 0 else "r"}', FEELER, 'head', path(HC + V((0.07 * s, -0.11, -0.05)), V((0.7 * s, -0.5, -1.0)), 0.14, 6, curl=V((-0.5 * s, 0, 0))),
         0.018, 0.0, sides=8)

# The arms (his left; mirrored): a short thick upper arm, a heavy forearm, and a huge rounded claw on the hand bone.
for side, s in (('l', 1), ('r', -1)):
    ua = family(f'Makrura_UpperArm_{side}', CLAW, f'upperarm.{side}', voxel=0.009, ratio=0.12)
    seg(ua, V((0.24 * s, 0, 1.107)), V((0.44 * s, 0.01, 1.107)), 0.085, 0.075, 5)
    la = family(f'Makrura_Forearm_{side}', CLAW, f'lowerarm.{side}', voxel=0.009, ratio=0.12)
    seg(la, V((0.48 * s, 0.01, 1.107)), V((0.7 * s, 0, 1.107)), 0.085, 0.1, 5)
    blob(la, V((0.62 * s, 0.03, 1.13)), 0.07, 1.4, 1.0, 1.0)     # a ridge along the top
    # The claw: a big swollen palm, a fixed finger below, the hinged finger above, both curving to meet in front,
    # knobbly teeth along their inner edges. It opens in the vertical plane through the arm.
    cw = family(f'Makrura_Claw_{side}', CLAW, f'hand.{side}', voxel=0.009, ratio=0.1)
    blob(cw, V((0.87 * s, 0, 1.107)), 0.16, 1.4, 0.8, 1.1)
    blob(cw, V((0.76 * s, 0, 1.1)), 0.095)
    chain(cw, V((1.0 * s, 0, 1.02)), V((s, 0, -0.15)), 0.3, 0.09, 0.03, n=9, curl=V((-0.1 * s, 0, 1.1)))   # the fixed finger, low
    ct = family(f'Makrura_ClawTip_{side}', CLAWTIP, f'hand.{side}', voxel=0.008, ratio=0.12)
    chain(ct, V((0.99 * s, 0, 1.21)), V((s, 0, 0.25)), 0.3, 0.08, 0.028, n=9, curl=V((-0.15 * s, 0, -1.3)))   # the hinged finger, high
    for k in range(4):
        blob(cw, V((1.05 * s + 0.045 * k * s, 0, 1.07 + 0.016 * k)), 0.024, 1.0, 1.0, 1.0)   # teeth on the fixed finger
        blob(ct, V((1.04 * s + 0.045 * k * s, 0, 1.19 - 0.012 * k)), 0.022, 1.0, 1.0, 1.0)
    # The legs: two splayed, pointed crab's legs on each side, out from under the shell: the front pair on this
    # side's leg bones, the back pair on the other side's (so they walk in turn).
    for pair, (yy, ang, bones) in enumerate(((-0.06, -25, (f'upperleg.{side}', f'lowerleg.{side}')),
                                            (0.16, 30, (f'upperleg.{"r" if side == "l" else "l"}', f'lowerleg.{"r" if side == "l" else "l"}')))):
        a = math.radians(ang)
        out = V((math.cos(a) * s, math.sin(a), 0))
        hip = V((0.2 * s, yy, 0.5))
        knee = hip + out * 0.34 + UP * 0.1
        foot = knee + out * 0.24 - UP * 0.6
        th = family(f'Makrura_Thigh_{side}{pair}', LEG, bones[0], voxel=0.008, ratio=0.05)
        seg(th, hip, knee, 0.075, 0.065, 6)
        blob(th, knee, 0.07)
        d = (foot - knee).normalized()
        loft(f'Makrura_Shin_{side}{pair}', LEG, bones[0], path(knee + d * 0.02, d + out * 0.25, (foot - knee).length, 10, curl=-out * 0.5),
             0.068, 0.0, sides=12, flat=0.8)
bpy.context.view_layer.update()

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio; bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
PARTS = []   # (object, pid)
for o, name, pid, bone, voxel, ratio, _ in FAMS:
    ob = to_mesh(o, name); bpy.data.objects.remove(o)
    tidy(ob, voxel, ratio * 0.3); ob['pid'] = pid; ob['bone'] = bone or ''
    PARTS.append(ob)
PARTS += LOFTS
print('TRIS', {o.name: tris(o) for o in PARTS}, 'total', sum(tris(o) for o in PARTS))

# ---- 2. Skin: the belly and the carapace by bone heat on the trunk's bones; everything else rides one bone ---------
TRUNK = {'hips', 'spine', 'chest'}
was = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in TRUNK
for o in bpy.data.objects: o.select_set(False)
heat = [o for o in PARTS if not o['bone']]
for o in heat: o.select_set(True)
rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = was[b.name]
for o in heat:
    if not o.vertex_groups: raise SystemExit(f'bone heat failed on {o.name}')
    for v in o.data.vertices:   # (any vertex left unweighted rides the chest)
        if not v.groups: (o.vertex_groups.get('chest') or o.vertex_groups.new(name='chest')).add([v.index], 1.0, 'REPLACE')
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
for o in PARTS:
    if o['bone']: rigid(o, o['bone'])

# ---- 3. The Shellback's kit: a row of blunt horns round the carapace's rim -----------------------------------------
hn = bpy.data.metaballs.new('Makrura_Horns'); hn.resolution = 0.008; hn.threshold = 0.6
hno = bpy.data.objects.new('Makrura_Horns', hn); scene.collection.objects.link(hno)
for k in range(7):
    a = math.radians(-105 + 210 * k / 6)
    c = V((math.sin(a) * 0.44, 0.08 + math.cos(a) * 0.34, 1.14 - 0.16 * (1 - abs(math.sin(a)))))
    d = V((math.sin(a) * 0.8, math.cos(a) * 0.6, 0.7)).normalized()
    chain(hn, c, d, 0.16, 0.04, 0.008, n=6, curl=V((0, 0, 0.6)))
bpy.context.view_layer.update()
horns = to_mesh(hno, 'MakruraB_Horns'); bpy.data.objects.remove(hno); tidy(horns, 0.007, 0.14); horns['pid'] = HORN; horns['bone'] = 'chest'
rigid(horns, 'chest')
ALL = PARTS + [horns]

# ---- 4. The stance: claws brought forward and low in front of the belly, a slight forward lean; the rest pose -----
ARM_DOWN, ARM_FWD, ELBOW = (float(x) for x in os.environ.get('ARMS', '0 24 44').split())
rig.data.pose_position = 'POSE'
def turn(bone, *rots):
    """Rotate a bone by world-axis rotations (applied in order), set in its own rest frame."""
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Identity(3)
    for axis, deg in rots: Rm = Matrix.Rotation(math.radians(deg), 3, axis) @ Rm
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
turn('spine', ('X', 8)); turn('chest', ('X', 6)); turn('head', ('X', -14))
for side, s in (('l', 1), ('r', -1)):
    turn(f'upperarm.{side}', ('Y', ARM_DOWN * s), ('Z', -ARM_FWD * s))
    turn(f'lowerarm.{side}', ('Z', -ELBOW * s))
    turn(f'hand.{side}', ('Z', -30 * s))
bpy.context.view_layer.update()
for ob in ALL:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for ob in ALL: ob.modifiers.new('Armature', 'ARMATURE').object = rig
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
lo = min((o.matrix_world @ v.co).z for o in ALL for v in o.data.vertices)
print('LOWEST point', round(lo, 3))

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = a part's own gradient (along a limb, from the shell's rim), B = unused.
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def set_mask(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p), 1)
def centre(o): return sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
for o in ALL:
    pid = o['pid']; c = centre(o)
    far = max((v.co - c).length for v in o.data.vertices)
    if pid in (LEG, FEELER, ANTENNA, HORN):   # tips: from the root (0) to the far end (1)
        root = min(o.data.vertices, key=lambda v: (v.co - (V((0, 0, 1.0)) if pid in (FEELER, ANTENNA, HORN) else V((0, 0, 0.5)))).length).co.copy()
        L = max((v.co - root).length for v in o.data.vertices)
        set_mask(o, lambda o_, v, p, root=root, L=L, pid=pid: (pid / NPART, (v.co - root).length / L, 0.0))
    elif pid in (CLAW,):   # the claw's tip darkens towards the fingers' points
        set_mask(o, lambda o_, v, p, c=c, far=far, pid=pid: (pid / NPART, ss(0.55, 1.0, (v.co - c).length / far), 0.0))
    elif pid == CLAWTIP:
        set_mask(o, lambda o_, v, p, c=c, far=far: (CLAW / NPART, ss(0.35, 1.0, (v.co - c).length / far), 0.0))
    elif pid in (BELLY, TAIL):   # the belly's front pale, its sides darker; B = the ridges between its segments
        set_mask(o, lambda o_, v, p, pid=pid: (BELLY / NPART, ss(0.1, -0.7, v.normal.y) if pid == BELLY else 0.9,
                                               0.5 + 0.5 * math.cos((v.co.z - 0.45) * 2 * math.pi / 0.105)))
    else:
        set_mask(o, lambda o_, v, p, pid=pid: (pid / NPART, 0.0, 0.0))

def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Reefclaw Pincher: a red-orange shell with cream spots, a pale cream belly, red claws darkening to the tips.
    'makrura': dict(shell=rgb(222, 74, 30), shell_d=rgb(122, 26, 14), spot=rgb(252, 226, 170), rim=rgb(246, 168, 66), rim_d=rgb(170, 76, 26),
                    belly=rgb(240, 222, 196), belly_d=rgb(176, 128, 110), claw=rgb(224, 82, 36), claw_d=rgb(110, 22, 16),
                    leg=rgb(214, 70, 30), leg_d=rgb(120, 28, 14), face=rgb(214, 60, 28), feeler=rgb(236, 120, 50), feeler_d=rgb(180, 50, 24),
                    eye=rgb(250, 246, 226), horn=rgb(240, 200, 150)),
    # The Reefclaw Shellback: a dark slate shell with ochre rims and pale spots, an ochre belly, slate claws.
    'makrurabrute': dict(shell=rgb(78, 76, 118), shell_d=rgb(32, 30, 54), spot=rgb(214, 196, 150), rim=rgb(214, 150, 66), rim_d=rgb(120, 70, 30),
                         belly=rgb(222, 174, 104), belly_d=rgb(140, 90, 50), claw=rgb(86, 82, 126), claw_d=rgb(34, 30, 54),
                         leg=rgb(80, 76, 118), leg_d=rgb(36, 32, 58), face=rgb(70, 66, 110), feeler=rgb(110, 100, 150), feeler_d=rgb(50, 44, 80),
                         eye=rgb(250, 240, 210), horn=rgb(226, 206, 160)),
    # Variants: the Drysnap's green-and-orange, and a deep sea blue.
    'makrura-variant-a': dict(shell=rgb(196, 98, 34), shell_d=rgb(110, 46, 16), spot=rgb(246, 220, 120), rim=rgb(222, 190, 70), rim_d=rgb(130, 96, 30),
                              belly=rgb(170, 190, 110), belly_d=rgb(90, 110, 60), claw=rgb(200, 96, 36), claw_d=rgb(96, 36, 16),
                              leg=rgb(190, 90, 34), leg_d=rgb(100, 40, 16), face=rgb(190, 80, 30), feeler=rgb(214, 120, 50), feeler_d=rgb(150, 60, 24),
                              eye=rgb(250, 246, 226), horn=rgb(240, 200, 150)),
    'makrura-variant-b': dict(shell=rgb(40, 100, 170), shell_d=rgb(16, 40, 80), spot=rgb(180, 220, 250), rim=rgb(90, 170, 210), rim_d=rgb(30, 70, 110),
                              belly=rgb(210, 220, 214), belly_d=rgb(120, 140, 150), claw=rgb(46, 110, 180), claw_d=rgb(16, 36, 76),
                              leg=rgb(40, 96, 166), leg_d=rgb(16, 40, 80), face=rgb(36, 90, 160), feeler=rgb(70, 150, 200), feeler_d=rgb(26, 70, 120),
                              eye=rgb(250, 246, 226), horn=rgb(220, 230, 240)),
}
mat = bpy.data.materials.new('makrura'); mat.use_nodes = True
for o in ALL: o.data.materials.clear(); o.data.materials.append(mat)
if FAST:
    # flat colours by part straight onto the material via the mask attribute: quick shape checks only
    P = PAL['makrura']
    col = {SHELL: P['shell'], BELLY: P['belly'], RIM: P['rim'], CLAW: P['claw'], CLAWTIP: P['claw'], LEG: P['leg'], FACE: P['face'],
           EYE: P['eye'], PUPIL: rgb(10, 10, 10), FEELER: P['feeler'], ANTENNA: P['face'], HORN: P['horn'], TAIL: P['belly']}
    for o in ALL:
        m = bpy.data.materials.new(o.name); m.use_nodes = True
        m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*[float(x) ** 2.2 for x in col[o['pid']]], 1)
        o.data.materials.clear(); o.data.materials.append(m)
else:
    for o in bpy.data.objects: o.select_set(o in ALL)
    bpy.context.view_layer.objects.active = PARTS[0]
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
    bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    RES = 1024
    scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 4
    def bake_img(name):
        im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
    imgs = {k: bake_img(k) for k in ('mask', 'detail', 'ao')}
    def graph(m, which):
        nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
        if which == 'mask':
            a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
        else:  # R: soft mottling; G: round spots (Voronoi distance); B: facing up
            tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
            nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 7; nz.inputs['Detail'].default_value = 2
            L(tc.outputs['Object'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[0])
            vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 10; vo.inputs['Randomness'].default_value = 0.8
            L(tc.outputs['Object'], vo.inputs['Vector']); L(vo.outputs['Distance'], comb.inputs[1])
            geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
            ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
            L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
        t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
    for o in bpy.data.objects: o.select_set(o in ALL)
    bpy.context.view_layer.objects.active = PARTS[0]
    scene.render.bake.margin = 6
    for which in ('mask', 'detail'):
        graph(mat, which); bpy.ops.object.bake(type='EMIT')
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = imgs['ao']
    scene.cycles.samples = 48
    bpy.ops.object.bake(type='AO')
    def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
    M, D, AO = px('mask'), px('detail'), px('ao')[..., 0]
    def box(x, r=3):
        k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
        x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
        return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
    AO = box(AO)
    pid = np.rint(M[..., 0] * NPART).astype(int); grad = M[..., 1:2]; band = M[..., 2:3]
    mott = D[..., 0:1]; vor = D[..., 1:2]; top = D[..., 2:3]
    ao = (0.35 + 0.65 * np.clip(AO, 0, 1))[..., None]
    def paint(P):
        up_ = np.clip((top - 0.5) * 2, -1, 1); mo = (mott - 0.5) * 0.25
        spots = 1 - np.clip((vor - 0.12) * 18, 0, 1)
        col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
        shell = mix(P['shell_d'], P['shell'], np.clip(0.55 + up_ * 0.6, 0, 1)) * (1 + mo)
        shell = mix(shell, P['spot'], spots * 0.9)
        col = np.where(sel(SHELL), shell, col)
        rim = mix(P['rim_d'], P['rim'], np.clip(0.5 + up_ * 0.7, 0, 1)) * (1 + mo)
        col = np.where(sel(RIM), mix(rim, P['spot'], spots * 0.5), col)
        belly = mix(P['belly_d'], P['belly'], np.clip(grad * 1.2, 0, 1)) * (1 + mo * 0.4)
        belly = mix(belly, P['belly_d'] * 0.85, ss_np(0.82, 1.0, band) * 0.7)   # (dark seams between the segments)
        col = np.where(sel(BELLY) | sel(TAIL), belly, col)
        claw = mix(P['claw_d'], P['claw'], np.clip(0.55 + up_ * 0.6, 0, 1)) * (1 + mo)
        claw = mix(claw, P['claw_d'] * 0.7, np.clip(grad, 0, 1))
        col = np.where(sel(CLAW), mix(claw, P['spot'], spots * 0.35 * (1 - grad)), col)
        leg = mix(P['leg_d'], P['leg'], np.clip(0.5 + up_ * 0.7, 0, 1)) * (1 + mo)
        col = np.where(sel(LEG), mix(leg, P['leg_d'] * 0.6, ss_np(0.7, 1.0, grad)), col)
        col = np.where(sel(FACE), P['face'] * (1 + mo), col)
        col = np.where(sel(ANTENNA), mix(P['face'], P['horn'], ss_np(0.6, 1.0, grad)), col)
        col = np.where(sel(FEELER), mix(P['feeler'], P['feeler_d'], np.clip(grad, 0, 1)), col)
        col = np.where(sel(HORN), mix(P['rim_d'], P['horn'], np.clip(grad * 1.3, 0, 1)), col)
        col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
        col = np.where(sel(PUPIL), rgb(14, 12, 10) * np.ones_like(col), col)
        return np.clip(col * ao, 0, 1)
    def ss_np(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
    def save(col, path):
        from PIL import Image
        Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(192, dither=Image.Dither.NONE).convert('RGB').save(path)
    for k, P in PAL.items(): save(paint(P), f'{OUT}/{k}_texture.png')
    nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.6; bsdf.inputs['Specular IOR Level'].default_value = 0.35
    TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/makrura_texture.png'); TEX.image.name = 'makrura_texture'
    L(TEX.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    for o in ALL: o.data.color_attributes.remove(o.data.color_attributes['mask'])

# ---- 6. Export each role -------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/makrura.blend')
for key, keep in (('makrura', PARTS), ('makrurabrute', PARTS + [horns])):
    if not FAST:
        img = bpy.data.images.load(f'{OUT}/{key}_texture.png'); img.name = f'{key}_texture'; TEX.image = img
        mat.name = key
    for o in bpy.data.objects: o.select_set(o in keep or o == rig)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{key}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('WROTE', f'{OUT}/{key}.glb', sum(tris(o) for o in keep), 'tris')
