# The centaur's horse half in motion (shared by scripts/blender/centaur.py and its role variants): the barrel's pose
# and each leg solved by a two-bone IK (knee forward on the forelegs, hock back on the hind) so the hooves stay planted,
# keyed into a clip; and the man's own hip motion damped. The legs' joints are read from the rig's leg bones.
#
#     import centaurkit as K; K.setup(rig)
#     K.key_clip('Idle', lambda fr, t: K.key_pose(fr, K.barrel_M(...), K.SOLE))
import bpy, math
from mathutils import Vector, Matrix, Quaternion
def V(*a): return Vector(a)
rig = None

def setup(rig_):
    global rig, REST, LEGS, LEN, SOLE, PIV_HIND
    rig = rig_
    rig.data.pose_position = 'POSE'
    rig.animation_data_create()
    REST = {b.name: b.matrix_local.copy() for b in rig.data.bones}
    LEGS = {k: [rig.data.bones[f'leg_{k}_0'].head_local.copy()] + [rig.data.bones[f'leg_{k}_{i}'].tail_local.copy() for i in range(3)]
            for k in ('fl', 'fr', 'hl', 'hr')}
    LEN = {k: [(J[i + 1] - J[i]).length for i in range(3)] for k, J in LEGS.items()}
    SOLE = {k: J[3].copy() for k, J in LEGS.items()}
    PIV_HIND = (LEGS['hl'][0] + LEGS['hr'][0]) / 2
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
def basis(name, M, Mp):
    """The pose-bone basis that puts bone `name` at armature-space matrix M, its parent posed at Mp."""
    bn = rig.data.bones[name]
    Rb, Rp = REST[name], REST[bn.parent.name]
    return (Rp.inverted() @ Rb).inverted() @ Mp.inverted() @ M
def aim(name, head, d):
    """Armature-space matrix for bone `name` with its head at `head`, pointing along d (least twist from rest)."""
    R3 = REST[name].to_3x3(); y = R3.col[1].normalized()
    q = y.rotation_difference(d.normalized())
    return Matrix.Translation(head) @ (q.to_matrix() @ R3).to_4x4()
def barrel_M(off=V(0, 0, 0), pitch=0.0, roll=0.0, yaw=0.0, pivot=V(0, 0.5, 1.0)):
    """pitch > 0: nose up (degrees); roll > 0: rolls onto his right side."""
    R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(math.radians(-pitch), 4, 'X')
    return Matrix.Translation(off) @ Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ REST['barrel']
def solve_leg(k, Mb, sole, curl=0.0):
    """Leg k's three bones for the barrel at Mb and the hoof's sole at `sole`; curl (radians) flicks the hoof back."""
    J = LEGS[k]; L0, L1, L2 = LEN[k]; front = k[0] == 'f'
    top = (Mb @ REST['barrel'].inverted()) @ J[0]
    d2 = (J[3] - J[2]).normalized()
    d2 = Matrix.Rotation(curl, 3, 'X') @ d2       # (about X: a positive curl swings the sole back, +Y)
    fet = sole - d2 * L2
    d = fet - top; dist = min(d.length, (L0 + L1) * 0.995); dn = d.normalized()
    hint = V(0, -1, 0) if front else V(0, 1, 0)
    perp = hint - dn * hint.dot(dn); perp.normalize()
    ca = max(-1, min(1, (L0 * L0 + dist * dist - L1 * L1) / (2 * L0 * dist)))
    knee = top + dn * (L0 * ca) + perp * (L0 * math.sqrt(1 - ca * ca))
    fet = top + dn * dist
    M0 = aim(f'leg_{k}_0', top, knee - top); M1 = aim(f'leg_{k}_1', knee, fet - knee); M2 = aim(f'leg_{k}_2', fet, d2)
    return M0, M1, M2
def key_pose(fr, Mb, soles, curls=None, tail=(0.0, 0.0)):
    curls = curls or {}
    pb = rig.pose.bones['barrel']
    Bm = basis('barrel', Mb, REST['root'])
    loc, rot, _ = Bm.decompose()
    pb.location = loc; pb.rotation_quaternion = rot
    pb.keyframe_insert('location', frame=fr); pb.keyframe_insert('rotation_quaternion', frame=fr)
    for k in LEGS:
        Ms = solve_leg(k, Mb, soles[k], curls.get(k, 0.0))
        par = Mb
        for i in range(3):
            n = f'leg_{k}_{i}'; Bi = basis(n, Ms[i], par)
            l, r, _ = Bi.decompose()
            p = rig.pose.bones[n]; p.location = l; p.rotation_quaternion = r
            p.keyframe_insert('location', frame=fr); p.keyframe_insert('rotation_quaternion', frame=fr)
            par = Ms[i]
    sway, lift_ = tail
    for i in range(2):
        p = rig.pose.bones[f'tail_{i}']
        R3 = REST[f'tail_{i}'].to_3x3()
        q = Matrix.Rotation(sway * (1 + i), 3, 'Z') @ Matrix.Rotation(-lift_ * (1 + 0.5 * i), 3, 'X')
        p.rotation_quaternion = (R3.inverted() @ q @ R3).to_quaternion()
        p.keyframe_insert('rotation_quaternion', frame=fr)

def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
TAU = math.pi * 2
def key_clip(clip, fn):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(8, int(round(f1 - f0)))
    for i in range(n + 1):
        t = i / n; fn(f0 + (f1 - f0) * t, t)


def damp_hips(clip, keep_loc, keep_rot):
    """The man's own hip motion in a clip scaled down (he rides on the barrel)."""
    act = bpy.data.actions[clip]
    fcs = act.layers[0].strips[0].channelbags[0].fcurves
    for fc in fcs:
        if fc.data_path == 'pose.bones["hips"].location':
            for kp in fc.keyframe_points:
                for attr in ('co', 'handle_left', 'handle_right'):
                    v = getattr(kp, attr); v.y *= keep_loc
    rq = [fc for fc in fcs if fc.data_path == 'pose.bones["hips"].rotation_quaternion']
    if len(rq) == 4 and keep_rot < 1:
        rq.sort(key=lambda f: f.array_index)
        for j in range(len(rq[0].keyframe_points)):
            q = Quaternion([rq[i].keyframe_points[j].co.y for i in range(4)])
            q2 = Quaternion().slerp(q, keep_rot)
            for i in range(4):
                kp = rq[i].keyframe_points[j]; d = q2[i] - kp.co.y
                kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d

def rest_pose():
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
