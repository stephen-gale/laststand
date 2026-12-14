# The shared body: every humanoid on KayKit's rig that wears the shared head (scripts/blender/head.py) is slimmed by
# this one function, so none of them looks tubby: the torso (hips, spine, chest, and the cape hung on it) drawn in
# toward the spine, and the arms, legs, hands and feet drawn in toward their bones. Bones and clips are untouched (the
# skeleton keeps its size and the animations still fit); only the meshes round them get thinner.
#
# Use it on the rig in its rest pose, just before ground_head:
#     from body import slim_body
#     slim_body(rig)                   # every mesh skinned to the rig, and the cape parented to the chest
import bpy
from mathutils import Vector

BODY = dict(
    torso=(0.70, 0.76),  # the torso's width and depth, about the spine
    limbs=0.70,          # the arms' and legs' thickness, about their bones
    hands=0.82,          # the hands and feet (kept a little fuller, so they still read at a distance)
)
TORSO = ('hips', 'spine', 'chest')
LIMBS = ('upperarm', 'lowerarm', 'upperleg', 'lowerleg')
ENDS = ('wrist', 'hand', 'foot', 'toes')


def slim_body(rig, objs=None, b=BODY):
    was = rig.data.pose_position; rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    rw = rig.matrix_world
    bones = {bn.name: (rw @ bn.head_local, rw @ bn.tail_local) for bn in rig.data.bones}
    axis = bones['hips'][0]  # (the spine's line: x and y of the hips)
    tx, ty = b['torso']

    def torso(p):
        return Vector((axis.x + (p.x - axis.x) * tx, axis.y + (p.y - axis.y) * ty, p.z))

    def limb(name, k):
        a, t = bones[name]; d = t - a; L = d.length_squared
        def f(p):
            s = max(0.0, min(1.0, (p - a).dot(d) / L)) if L > 1e-9 else 0.0
            c = a + d * s
            return c + (p - c) * k
        return f

    def shaper(name):
        base = name.split('.')[0]
        if base in TORSO: return torso
        if base in LIMBS: return limb(name, b['limbs'])
        if base in ENDS: return limb(name, b['hands'])
        return None

    objs = objs or [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and not o.hide_render]
    for o in objs:
        mw, mi = o.matrix_world.copy(), o.matrix_world.inverted()
        if o.parent == rig and o.parent_type == 'BONE':
            f = shaper(o.parent_bone) if o.parent_bone.split('.')[0] in TORSO else None  # (the cape; not weapons or helmets)
            if not f: continue
            for v in o.data.vertices: v.co = mi @ f(mw @ v.co)
            o.data.update(); continue
        groups = {g.index: shaper(g.name) for g in o.vertex_groups}
        if not any(groups.values()): continue
        for v in o.data.vertices:
            p = mw @ v.co; out = Vector(p); tot = 0.0
            for g in v.groups:
                f = groups.get(g.group)
                if f and g.weight > 0: out += (f(p) - p) * g.weight
                tot += g.weight
            v.co = mi @ out
        o.data.update()
    rig.data.pose_position = was
    bpy.context.view_layer.update()
