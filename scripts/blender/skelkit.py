# Shared helpers for the skeletons' role variants (skeleton_warrior.py, skeleton_mage.py): open the bare skeleton's
# .blend (scripts/blender/skeleton.py), set parts aside, and build armour pieces (shells, spikes, plates) weighted to
# the rig's bones, on top of gnollkit's part builders and atlas painter.
import bpy, math
import numpy as np
from mathutils import Vector
import gnollkit as K
from gnollkit import V, Part, tube, ball, slab, blade_geo, swatch_uv


def open_skeleton(blend, name, hide=()):
    """Open skeleton.blend: its rig in the rest pose, `hide` set aside, and a copy of its atlas (named <name>) ready to
    repaint; returns (rig, material, bones), bones a {name: (head, tail)} in world space."""
    bpy.ops.wm.open_mainfile(filepath=blend)
    rig = bpy.data.objects['Skeleton_Rig']
    rig.data.pose_position = 'REST'
    if rig.animation_data: rig.animation_data.action = None
    bpy.context.view_layer.update()
    removed = bpy.data.collections['removed-original-parts']
    for n in hide:
        o = bpy.data.objects[n]
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = o.hide_viewport = True
    base = bpy.data.materials['skeleton']
    tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
    m = base.copy(); m.name = name
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for i, sl in enumerate(o.data.materials):
                if sl == base: o.data.materials[i] = m
    img = bpy.data.images.new(name + '_atlas', *tex.size)
    img.pixels[:] = tex.pixels[:]
    K.setup(rig, img, m)
    B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
    return rig, m, B


def bounds(name):
    o = bpy.data.objects[name]
    vs = [o.matrix_world @ v.co for v in o.data.vertices]
    lo = V(min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs))
    hi = V(max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs))
    return lo, hi


def dome(part, sw, c, r, bones, rings=5, sides=10, cut=0.55, flare=1.0):
    """The top of a squashed sphere (a helmet, a pauldron's shell): from its crown down to `cut` of the way round
    (0.5 the equator), the last ring pushed out by `flare`; open underneath, but given an inner face so it has
    thickness when seen from below."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings + 1):
        th = math.pi * cut * i / rings
        f = flare if i == rings else 1.0
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph) * f, r.y * math.sin(th) * math.sin(ph) * f, r.z * math.cos(th)))
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces, fuv = [], []
    uv = lambda i, k: swatch_uv(sw, (k % (sides + 1)) / sides, 1 - i / rings)
    for k in range(sides):
        faces.append((0, ring(1, k), ring(1, k + 1))); fuv.append([swatch_uv(sw, 0.5, 1), uv(1, k), uv(1, k + 1)])
        for i in range(1, rings):
            faces.append((ring(i, k), ring(i + 1, k), ring(i + 1, k + 1), ring(i, k + 1)))
            fuv.append([uv(i, k), uv(i + 1, k), uv(i + 1, k + 1), uv(i, k + 1)])
    # (a lip: the rim turned in, so the shell isn't paper-thin)
    n0 = len(verts)
    for k in range(sides):
        p = verts[ring(rings, k)]
        verts.append(c + (p - c) * 0.9 + V(0, 0, 0.015))
    for k in range(sides):
        a, b = ring(rings, k), ring(rings, k + 1)
        faces.append((a, n0 + k, n0 + (k + 1) % sides, b)); fuv.append([uv(rings, k), swatch_uv(sw, 0.5, 0), swatch_uv(sw, 0.5, 0), uv(rings, k + 1)])
    part.add(verts, faces, fuv, bones)


def spike(part, sw, base, tip, r, bones, sides=5):
    tube(part, sw, [tuple(base), tuple(V(*base) + (V(*tip) - V(*base)) * 0.4), tuple(tip)], [r, r * 0.6, 0], bones, sides=sides)


def flap(part, sw, top, down, across, length, width, bones, t=0.03, bend=None, ragged=True):
    """A cloth panel with thickness, hanging from `top`: square-ended or torn to a point."""
    blade_geo(part, sw, tuple(top), V(*down), V(*across), length, width, t=t, bones=bones, bend=bend if bend is not None else V(0, 0, 0),
              profile=(1.0, 1.0, 0.98, 0.9, 0.0) if ragged else (1.0, 1.0, 1.0, 1.0, 0.0))
