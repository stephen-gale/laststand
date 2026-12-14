# The shared head: every humanoid on KayKit's rig (the Knight, the Archer, the Mage, and the mobs built from them in
# Blender) has its head reshaped by this one function, so they all share a grounded, less chibi face in place of
# KayKit's big round toddler's head: the cranium and hair brought down and in, the face made longer and narrower with
# cheekbones that catch the light and a square jawline
# down to a firm chin, the eyes narrowed to an almond under lower, sterner brows, a longer nose and
# smaller ears. It's a warp of space round the head bone (not a new mesh), so each character keeps
# its own hair, beard, hood or helmet, and anything worn on the head (the Knight's helmet, the Mage's hat, a naga's
# crest) is warped the same way and still fits.
#
# Use it last, just before export, on the rig in its rest pose:
#     import sys; sys.path.insert(0, os.path.dirname(__file__)); from head import ground_head
#     ground_head(rig)                 # every mesh skinned to or parented under the head bone
#
# Or on its own, to rebuild the Adventurers' characters the game uses straight from the pack:
#     python scripts/blender/head.py <KayKit Adventurers dir> <out dir> [Knight Rogue ...]
# writes <out>/<name>/<name>.glb for each (every clip kept; scripts/build-models.mjs picks the game's).
import bpy, bmesh, math, os, sys
from mathutils import Vector

# Every number that shapes the head, in the Knight's units (his head is about 1.1 across at the hair; the head bone's
# root, the neck, is the origin; the face looks down -Y).
HEAD = dict(
    eye_line=0.36,       # height of the eyes above the neck
    chin_line=0.06,      # height of the chin's underside (it stays put: the face grows up from it)
    lower=1.10,          # the face below the eyes, lengthened
    cranium=0.74,        # everything above the eyes (forehead, hair, helmet), brought down
    width=0.86,          # the head's width at the eyes and above
    jaw=0.76,            # its width at the chin (tapering from the eyes down)
    back=0.80,           # the back of the skull, flattened toward the neck
    chin=0.03,           # the chin and jaw pushed forward
    brow=0.035,          # the brow ridge pushed forward over the eyes
    eye=(0.85, 0.8),    # the eyes' width and height (almond, not round beads)
    brow_drop=0.03,      # the brows lowered onto the eyes...
    brow_tilt=0.02,     # ...their inner ends lower still (a level, stern look)
    nose=(0.95, 1.06, 1.0),  # the nose's width, length down the face and reach forward
    ear=0.8,            # the ears' size
    cheekbone=(0.065, 0.04),  # the cheekbones (below the outer eye corners) pushed out and forward...
    hollow=0.02,         # ...and the cheek under them drawn in, so they catch the light
    jaw_angle=0.07,      # the corners of the jaw (below the ears) pushed out: a square jawline to the chin
    under_jaw=0.82,      # the underside of the jaw drawn in toward the neck, so the jawline casts a shadow
    scale=0.88,          # the whole head, about the neck
)


def ss(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def warp(d, h=HEAD):
    """A point relative to the neck (the head bone's root), warped."""
    x, y, z = d
    e = h['eye_line']
    # Height: the face below the eyes lengthened, the cranium above brought down.
    c0 = h['chin_line']; top = c0 + (e - c0) * h['lower']
    z2 = z if z < c0 else c0 + (z - c0) * h['lower'] if z < e else top + (z - e) * h['cranium']
    # Width: narrower at the eyes and above, tapering to the jaw at the chin.
    low = 1 - ss(0.05, e, z)
    x2 = x * (h['width'] + (h['jaw'] - h['width']) * low)
    # Depth: the back of the skull flattened; the chin and jaw forward, and the brow over the eyes.
    y2 = y * h['back'] if y > 0 else y
    front = ss(-0.15, -0.35, y)
    y2 -= h['chin'] * front * (1 - ss(0.06, 0.2, z)) * ss(0.0, 0.08, z)
    y2 -= h['brow'] * front * ss(0.34, 0.42, z) * (1 - ss(0.5, 0.6, z))
    # Cheekbones and jawline: bumps on the sides of the face (not the back of the head, nor the middle of the face).
    sgn = 1 if x >= 0 else -1
    bump = lambda c, w: max(0.0, 1 - ((z - c) / w) ** 2)
    side = ss(0.16, 0.3, abs(x)) * ss(-0.05, -0.2, y) * (1 - ss(0.39, 0.44, abs(x)))  # (not the hair hanging beside the face)
    co, cf = h['cheekbone']
    x2 += sgn * side * (co * bump(0.25, 0.08) - h['hollow'] * bump(0.15, 0.05))
    y2 -= side * cf * bump(0.25, 0.08)
    x2 += sgn * h['jaw_angle'] * ss(0.15, 0.28, abs(x)) * (1 - ss(0.39, 0.44, abs(x))) * ss(-0.32, -0.12, y) * (1 - ss(0.02, 0.12, y)) * bump(0.06, 0.08)
    if z < 0.03:  # (the ring under the jaw, where the neck goes in)
        x2 *= h['under_jaw']; y2 = y2 * h['under_jaw'] if y2 < 0 else y2
    return Vector((x2, y2, z2)) * h['scale']


def components(bm):
    seen, out = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        stack, comp = [v], []
        seen.add(v.index)
        while stack:
            a = stack.pop(); comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); stack.append(b)
        out.append(comp)
    return out


def features(comp, to_head, h=HEAD):
    """Reshapes one loose part if it's an eye, brow, nose or ear (found by where it sits on the face)."""
    ps = [to_head(v.co) for v in comp]
    lo = Vector([min(p[i] for p in ps) for i in range(3)]); hi = Vector([max(p[i] for p in ps) for i in range(3)])
    c, size = (lo + hi) / 2, hi - lo
    ex, ez = h['eye']
    if 0.12 < abs(c.x) < 0.28 and 0.28 < c.z < 0.46 and c.y < -0.3 and size.x < 0.16 and size.z < 0.16:  # an eye
        return lambda p: Vector((c.x + (p.x - c.x) * ex, p.y, c.z + 0.01 + (p.z - c.z) * ez))
    if 0.05 < abs(c.x) < 0.3 and 0.42 < c.z < 0.58 and c.y < -0.25 and size.z < 0.16 and size.x > 0.04:  # a brow
        return lambda p: Vector((p.x, p.y, p.z - h['brow_drop'] - h['brow_tilt'] * (1 - ss(0.08, 0.34, abs(p.x)))))
    if abs(c.x) < 0.02 and 0.18 < c.z < 0.5 and lo.y < -0.48 and size.x < 0.3 and size.z > 0.03:  # the nose
        nx, nz, ny = h['nose']; top = hi.z
        return lambda p: Vector((p.x * nx, -0.25 + (p.y + 0.25) * ny, top + (p.z - top) * nz))
    # (The mouth is left as it is: it's a lip over an opening in the face, and moving one without the other shows the gap.)
    if abs(c.x) > 0.36 and 0.1 < c.z < 0.45 and abs(c.y) < 0.1:  # an ear (its inner edge stays on the head)
        root = Vector((0.37 if c.x > 0 else -0.37, c.y, c.z))
        return lambda p: root + (p - root) * h['ear']
    return None


def ground_head(rig, objs=None, h=HEAD):
    """Reshapes every head on the rig: the vertices of each mesh skinned to the head bone (blended by their weight to
    it), and every mesh parented to the head bone. Call in the rest pose, after any other change to the head."""
    was = rig.data.pose_position; rig.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    neck = rig.matrix_world @ rig.data.bones['head'].head_local
    objs = objs or [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and not o.hide_render]
    for o in objs:
        mw, mi = o.matrix_world.copy(), o.matrix_world.inverted()
        to_head = lambda co: mw @ co - neck
        if o.parent == rig and o.parent_type == 'BONE':
            if o.parent_bone != 'head': continue
            weight = lambda v: 1.0
        else:
            g = o.vertex_groups.get('head')
            if g is None: continue
            gi = g.index
            weight = lambda v: next((x.weight for x in v.groups if x.group == gi), 0.0)
        me = o.data
        bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
        dv = bm.verts.layers.deform.active
        wt = {v.index: (weight(me.vertices[v.index])) for v in bm.verts}
        new = {}
        for comp in components(bm):
            if max(wt[v.index] for v in comp) < 0.5: continue
            f = features(comp, to_head, h)
            for v in comp:
                p = to_head(v.co)
                if f: p = f(p)
                new[v.index] = p
        for v in bm.verts:
            if v.index not in new: continue
            p0 = to_head(v.co); w = wt[v.index]
            v.co = mi @ (neck + p0.lerp(warp(new[v.index], h), w))
        bm.to_mesh(me); bm.free(); me.update()
    rig.data.pose_position = was
    bpy.context.view_layer.update()


def rebuild(adv, out, names):
    for name in names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=f'{adv}/addons/kaykit_character_pack_adventures/Characters/gltf/{name}.glb')
        rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        for pb in rig.pose.bones: pb.custom_shape = None
        widget = bpy.data.objects.get('Icosphere')  # (the importer's own bone widget)
        if widget: bpy.data.objects.remove(widget)
        ground_head(rig)
        os.makedirs(f'{out}/{name.lower()}', exist_ok=True)
        bpy.ops.object.select_all(action='DESELECT')
        for o in bpy.data.objects: o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{out}/{name.lower()}/{name.lower()}.glb', export_format='GLB', use_selection=True,
                                  export_animations=True, export_animation_mode='ACTIONS', export_image_format='AUTO')


if __name__ == '__main__':
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    rebuild(args[0], args[1], args[2:] or ['Knight', 'Rogue', 'Rogue_Hooded', 'Mage'])
