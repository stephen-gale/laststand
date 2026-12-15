# The goblin head, shared by every goblin build (goblin.py, and so goblin_caster.py and goblin_bruiser.py, which open
# goblin.blend; shredder.py's pilot): one smooth skin grown from soft blobs (metaballs, remeshed and smoothed), so the
# skull, cheekbones, brow, jaw, chin and nose run into one another instead of reading as stuck-on lumps.
#
# The Classic goblin face (reference brief: mobs/goblin/reference-brief.md on the models branch): a broad round skull,
# a heavy scowling brow pinched down over the nose, deep-set eyes under it, narrowed by heavy lids (Steve 2026-12-15: wide round amber ones looked creepy), high sharp cheekbones, a long hooked
# nose falling to a point, a wide sly grin cut into the lower face with a few big uneven pointed teeth, and a small
# pointed chin jutting forward.
#
#   import goblinhead
#   goblinhead.build(prefix, H0, k, bones, sw, skin_mat, eye_mat=None)
#     H0: the head's centre (upright, facing -Y); k: its size (1 = the goblin mob's, about 0.4 m across the skull);
#     sw: swatches {'head', 'nose', 'eye', 'tooth', 'gum'} of the gnollkit atlas set up with K.setup().
import bpy, bmesh, math
from mathutils import Vector
import gnollkit as K
from gnollkit import V, Part, tube, ball


def _blobs(name, k):
    mb = bpy.data.metaballs.new(name); mb.resolution = 0.011 * k; mb.render_resolution = 0.011 * k; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); bpy.context.scene.collection.objects.link(o)
    return mb, o


def build(prefix, H0, k, bones, sw, skin_mat=None, eye_mat=None, budget=1600):
    """Builds `<prefix>_Head` (the skin, nose included), `<prefix>_Face` (eyes, teeth, mouth) under the gnollkit rig.
    Returns the two objects."""
    H0 = V(*H0)
    def P(x, f, z): return H0 + V(x, -f, z) * k  # (x out to his left, f forward, z up; in head units)
    mb, mo = _blobs(prefix + '_HeadBlobs', k)
    def blob(c, r, sx=1, sy=1, sz=1, neg=False, stiff=2.0):
        e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r * k / 0.58
        e.size_x, e.size_y, e.size_z = sx, sy, sz; e.stiffness = stiff; e.use_negative = neg
        return e
    # Skull: broad and round, a little longer front to back, the crown high.
    blob(P(0, 0.0, 0.07), 0.19, 1.05, 1.0, 0.95)
    blob(P(0, -0.07, 0.03), 0.15, 1.0, 1.0, 1.0)
    # The lower face: a wide, flat-fronted muzzle the grin cuts into, narrowing to the chin.
    blob(P(0, 0.08, -0.08), 0.14, 1.05, 0.75, 0.7)
    for s in (1, -1):
        blob(P(s * 0.115, 0.1, 0.0), 0.06, 1.1, 0.8, 0.7)          # high sharp cheekbones
        blob(P(s * 0.085, 0.1, -0.12), 0.055, 1.0, 0.8, 0.8)       # the jaw's corners
    blob(P(0, 0.12, -0.16), 0.05, 0.9, 1.1, 0.9)                   # the chin, jutting forward and down
    blob(P(0, 0.16, -0.19), 0.028, 0.9, 1.0, 0.9)
    # The brow: a heavy ledge over each eye, pinched down to the top of the nose (the scowl).
    for s in (1, -1):
        for t in (0.0, 0.5, 1.0):
            blob(P(s * (0.028 + 0.1 * t), 0.168 - 0.045 * t * t, 0.072 + 0.04 * t), 0.046 - 0.008 * t, 1.25, 0.95, 0.75, stiff=3.0)
    # The nose: thick at the bridge, long, falling forward and down to a hooked point.
    NOSE = [(0.165, 0.06, 0.045), (0.215, 0.04, 0.042), (0.265, 0.015, 0.036), (0.305, -0.015, 0.03), (0.335, -0.045, 0.024), (0.345, -0.07, 0.019)]
    for f, z, r in NOSE: blob(P(0, f, z), r, 1.0, 1.0, 1.0, stiff=2.5)
    for s in (1, -1): blob(P(s * 0.04, 0.185, -0.005), 0.032, 1.0, 1.0, 0.85)  # the nostrils' wings
    # Carved: the eye sockets under the brow, and the grin (a curved slot, its corners pulled up into the cheeks).
    for s in (1, -1): blob(P(s * 0.078, 0.175, 0.04), 0.034, 1.2, 1.0, 0.85, neg=True)
    for t in (-1.0, -0.6, -0.25, 0.0, 0.25, 0.6, 1.0):
        blob(P(t * 0.112, 0.195 - 0.045 * t * t, -0.09 + 0.045 * t * t), 0.03, 1.4, 1.3, 0.8, neg=True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(mo.evaluated_get(dg)); me.name = prefix + '_Head'
    bpy.data.objects.remove(mo); bpy.data.metaballs.remove(mb)
    # Smooth it, thin it to a game's budget.
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(prefix + '_Head', me); bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    m = ob.modifiers.new('Decimate', 'DECIMATE'); m.ratio = min(1.0, budget / max(1, len(me.polygons) * 2))
    bpy.ops.object.modifier_apply(modifier=m.name)
    me = ob.data
    # UVs on the head swatch: u from the back of the skull (0) to the nose's tip (1), v from under the chin to the crown;
    # the nose's own swatch past the face.
    uvl = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        c = sum((me.vertices[i].co for i in p.vertices), Vector()) / p.loop_total
        nose = (-(c.y - H0.y) / k) > 0.17 and abs(c.x - H0.x) / k < 0.07 and -0.09 < (c.z - H0.z) / k < 0.075
        for li in p.loop_indices:
            q = (me.vertices[me.loops[li].vertex_index].co - H0) / k
            if nose:
                uvl.data[li].uv = K.swatch_uv(sw['nose'], min(1, max(0, 0.5 + q.x * 4)), min(1, max(0, (q.z + 0.09) / 0.17)))
            else:
                uvl.data[li].uv = K.swatch_uv(sw['head'], min(1, max(0, (-q.y + 0.21) / 0.4)), min(1, max(0, (q.z + 0.21) / 0.47)))
    me.materials.append(skin_mat or K.mat)
    for p in me.polygons: p.use_smooth = True
    ob.parent = K.rig
    for b, w in bones.items():
        g = ob.vertex_groups.new(name=b); g.add(list(range(len(me.vertices))), w, 'REPLACE')
    ob.modifiers.new('Armature', 'ARMATURE').object = K.rig

    # ---- The face's parts: amber eyes in the sockets, the mouth's dark inside, big uneven pointed teeth ----
    face = Part(prefix + '_Face', skin_mat)
    for s in (1, -1):
        ball(face, sw['eye'], tuple(P(s * 0.077, 0.168, 0.034)), (0.03 * k, 0.02 * k, 0.022 * k), bones, rings=5, sides=10,
             front=(s * 0.35, -1, 0))
        # heavy lids: the upper one low over the eye, dipping to the nose (a sly squint, not a stare); a thin lower one
        tube(face, sw['nose'], [tuple(P(s * 0.047, 0.18, 0.047)), tuple(P(s * 0.077, 0.183, 0.058)), tuple(P(s * 0.106, 0.168, 0.057))],
             [0.011 * k, 0.013 * k, 0.01 * k], bones, sides=7)
        tube(face, sw['nose'], [tuple(P(s * 0.05, 0.177, 0.016)), tuple(P(s * 0.077, 0.178, 0.011)), tuple(P(s * 0.104, 0.166, 0.017))],
             [0.007 * k, 0.008 * k, 0.006 * k], bones, sides=6)
    for t in (-0.8, -0.4, 0.0, 0.4, 0.8):  # (the mouth's inside, set back in the grin's slot)
        ball(face, sw['gum'], tuple(P(t * 0.1, 0.165 - 0.04 * t * t, -0.09 + 0.04 * t * t)), (0.035 * k, 0.02 * k, 0.022 * k), bones, rings=3, sides=6)
    # Upper teeth: a row of big pointed ones, uneven, the two either side of the middle longest; two small fangs below.
    for t, L in ((-0.75, 0.03), (-0.42, 0.04), (-0.13, 0.05), (0.15, 0.045), (0.45, 0.035), (0.78, 0.028)):
        f = 0.19 - 0.045 * t * t; z = -0.075 + 0.04 * t * t
        tube(face, sw['tooth'], [tuple(P(t * 0.105, f - 0.012, z + 0.01)), tuple(P(t * 0.105, f, z - L * 0.4)), tuple(P(t * 0.105, f + 0.004, z - L))],
             [0.018 * k, 0.016 * k, 0.0], bones, sides=5)
    for s in (1, -1):
        t = 0.6 * s; f = 0.19 - 0.045 * t * t; z = -0.108 + 0.04 * t * t
        tube(face, sw['tooth'], [tuple(P(t * 0.105, f - 0.012, z - 0.01)), tuple(P(t * 0.105, f + 0.004, z + 0.03))], [0.014 * k, 0.0], bones, sides=5)
    fo = face.build(smooth=True)
    return ob, fo
