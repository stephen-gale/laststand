"""App icon concepts (Steve, 2026-12-17: "show me concepts"), painted the same way as the ability icons
(ability_icons.py's kit: dark backdrop glowing in the scene's colour, painted surfaces, Kuwahara filter) inside a
gold-trimmed frame.

    python3.11 scripts/blender/app_icon_concepts.py -- <weapons dir> <out dir> [concept ...]

<weapons dir> holds the game's swords decompressed for Blender (see ability_icons.py). Writes <out dir>/<concept>.png
at 1024 px, and <concept>_bare.png without the frame. The app icon is the meadow: scripts/make-icon.py takes
art/icon-meadow.png and art/icon-meadow_bare.png (copy them there from <out dir>).
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ability_icons import (reset, backdrop, lights, light, solid, glow_mat, star, spikes, ring, weapon, ball, link,
                           rgb, nodes, OUT, ONLY)

SIZE = 1024


def setup(hot, dark, rim):
    sc = reset()
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.cycles.samples = 64
    ku = next(n for n in sc.compositing_node_group.nodes if n.bl_idname == 'CompositorNodeKuwahara')
    ku.inputs['Size'].default_value = 9
    backdrop(rgb(hot), rgb(dark)); lights(rgb(rim))
    return sc


def frame():
    """A gold-trimmed rounded square round the edge: a thick gold rope with a thin dark inner line."""
    def rrect(half, r, y, thick, mat):
        cu = bpy.data.curves.new('frame', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 4
        sp = cu.splines.new('POLY'); pts = []
        for cx, cz, a0 in [(half - r, half - r, 0), (-(half - r), half - r, 90), (-(half - r), -(half - r), 180), (half - r, -(half - r), 270)]:
            for i in range(13):
                a = math.radians(a0 + 90 * i / 12); pts.append((cx + r * math.cos(a), 0, cz + r * math.sin(a)))
        sp.points.add(len(pts) - 1)
        for i, p in enumerate(pts): sp.points[i].co = (*p, 1)
        sp.use_cyclic_u = True
        o = link(bpy.data.objects.new('frame', cu)); o.location.y = y; cu.materials.append(mat)
    # camera at y=-6, 50 mm: the view is 0.72 * distance across
    d = 4.6; half = 0.72 * d / 2
    rrect(half - 0.1, 0.4, -6 + d, 0.075, solid('framegold', rgb('#c08a2a'), 0.32))
    rrect(half - 0.21, 0.34, -6 + d + 0.02, 0.03, solid('framegold2', rgb('#e8b850'), 0.3))
    rrect(half - 0.26, 0.3, -6 + d + 0.05, 0.025, solid('frameline', rgb('#2a1606'), 0.6))
    # corner studs
    for sx in (-1, 1):
        for sz in (-1, 1):
            k = half - 0.2
            ball(sx * k, sz * k, 0.075, solid('stud', rgb('#f0c860'), 0.25), y=-6 + d - 0.12)


def box(name, verts_fn, mat):
    """A bevelled solid from bmesh; verts_fn fills the bmesh."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); verts_fn(bm); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); me.materials.append(mat)
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = 0.06; bv.segments = 4
    return o


def quest():
    """1: a glowing gold "!" over an unrolled parchment scroll."""
    setup('#f0b030', '#2e1a04', '#fff0b0')
    spikes(16, 0.6, 1.8, rgb('#c88a20'), at=(0, 1.6, 0.15), w=0.1)
    # the scroll: a sheet with a roll top and bottom, leaning back
    parch = solid('parchment', rgb('#e8d4a0'), 0.7)
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0.45, 0)); sh = bpy.context.object
    sh.scale = (2.1, 1, 2.7); sh.rotation_euler = (math.radians(90 - 12), 0, math.radians(-6))
    m = sh.modifiers.new('sub', 'SUBSURF'); m.levels = 3; m.subdivision_type = 'SIMPLE'
    w = sh.modifiers.new('wave', 'SIMPLE_DEFORM'); w.deform_method = 'BEND'; w.angle = math.radians(18); w.deform_axis = 'Y'
    sh.data.materials.append(parch)
    for z in (1.02, -1.02):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.17, depth=2.35, location=(0, 0.45 - z * 0.2, z), rotation=(0, math.radians(90), math.radians(-6)))
        bpy.context.object.data.materials.append(parch); bpy.ops.object.shade_smooth()
        for sx in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.08, depth=0.22, location=(sx * 1.27, 0.45 - z * 0.2, z + sx * 0.1), rotation=(0, math.radians(90), math.radians(-6)))
            bpy.context.object.data.materials.append(solid('knob', rgb('#7a3a18'), 0.5))
    # ink lines on the sheet
    ink = glow_mat('ink', rgb('#5a2c10'), 0.15)
    for i, (x, z) in enumerate([(sx, z) for z in (0.6, 0.35, 0.1, -0.15, -0.4) for sx in (-0.62, 0.62)]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 0.22 + z * 0.2, z)); o = bpy.context.object
        o.scale = (0.55 - 0.15 * (i % 3 == 2), 0.01, 0.035); o.rotation_euler = (math.radians(-12), 0, math.radians(-6)); o.data.materials.append(ink)
    # the "!": a bar tapering to its foot and a ball below, gold, glowing
    gold = solid('questgold', rgb('#f2b020'), 0.22, 0.25)
    def bar(bm):
        top, bot = 0.36, 0.17
        pts = [(-top, 1.45), (top, 1.45), (bot, -0.2), (-bot, -0.2)]
        f = [bm.verts.new((x, -0.16, z)) for x, z in pts]; b = [bm.verts.new((x, 0.16, z)) for x, z in pts]
        bm.faces.new(f[::-1]); bm.faces.new(b)
        for i in range(4): bm.faces.new((f[i], f[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    o = box('bang', bar, gold); o.location = (0, -0.9, -0.05); o.rotation_euler = (0, math.radians(-5), 0)
    o.modifiers['bevel'].width = 0.12; o.modifiers['bevel'].segments = 6
    d = ball(0.07, -0.88, 0.27, gold, y=-0.9)
    for x, z, r in [(-1.15, 1.2, 0.22), (1.2, 0.75, 0.16), (-1.2, -0.7, 0.14), (1.05, -1.25, 0.2)]:
        star(x, z, r, rgb('#fff4c0'), y=-1.0)
    light('glow', (0, -2.4, 0.4), 60, (1, 0.8, 0.4), 1.0)


def hearth():
    """2: a smooth river stone with a glowing blue rune, a soft blue light round it."""
    setup('#3a8ae0', '#061430', '#c0e0ff')
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1.0, location=(0, 0, -0.05)); st = bpy.context.object
    st.scale = (1.3, 0.62, 1.12); st.rotation_euler = (0, math.radians(-12), 0)
    tex = bpy.data.textures.new('lump', 'CLOUDS'); tex.noise_scale = 0.9
    dp = st.modifiers.new('lump', 'DISPLACE'); dp.texture = tex; dp.strength = 0.12
    bpy.ops.object.shade_smooth()
    st.data.materials.append(solid('stone', rgb('#3c4250'), 0.8))
    # a band of carved gold round it, like a setting
    # the rune: glowing strokes on its face (an original mark: a hearth's roof over a flame)
    rune = glow_mat('rune', rgb('#3aa8ff'), 2.2); core = glow_mat('runecore', rgb('#d8f4ff'), 3.0)
    def stroke(pts, w, mat, y):
        cu = bpy.data.curves.new('rune', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = w; cu.bevel_resolution = 3
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, (x, z) in enumerate(pts): sp.points[i].co = (x, 0, z, 1)
        o = link(bpy.data.objects.new('rune', cu)); o.location.y = y; cu.materials.append(mat)
    flame = [(0, -0.48), (-0.22, -0.22), (-0.1, 0.02), (0, -0.1), (0.04, 0.22), (0.2, -0.05), (0.22, -0.28), (0, -0.48)]
    shapes = [[(-0.62, -0.05), (0, 0.55), (0.62, -0.05)], [(-0.45, -0.62), (0.45, -0.62)], flame]
    for s in shapes:
        stroke(s, 0.045, rune, -0.68); stroke(s, 0.018, core, -0.72)
    light('runeglow', (0, -1.6, 0.0), 40, (0.45, 0.75, 1), 0.8)
    for x, z, r in [(-1.3, 1.1, 0.22), (1.35, 0.95, 0.16), (-1.25, -1.15, 0.15), (1.2, -1.2, 0.2), (0.2, 1.45, 0.12)]:
        star(x, z, r, rgb('#d8f0ff'), y=-1.0)
    ring(1.75, -0.05, rgb('#4a88d0'), 1.0, thick=0.03, flat=1.0, y=0.4)


def meadow():
    """3: a two-handed sword planted in a grassy rise at sunset, the sun low behind it."""
    setup('#f08a30', '#2a0c20', '#ffd090')
    ball(0.45, 0.2, 0.7, glow_mat('sun', rgb('#ffc860'), 2.2), y=1.6)
    light('sunrim', (0.6, 2.5, 0.6), 900, (1, 0.7, 0.35), 2.0)
    # far hills, dark against the sky
    hill = solid('farhill', rgb('#3a2a40'), 0.9)
    for x, z, sx in [(-1.4, -0.75, 1.8), (1.5, -0.85, 1.6)]:
        b = ball(x, z, 1.0, hill, y=1.0); b.scale = (sx, 0.4, 0.55)
    # the near rise
    grass = solid('grass', rgb('#3a7a2a'), 0.85)
    g = ball(0, -2.0, 1.0, grass, y=0.0); g.scale = (2.6, 1.0, 1.15)
    # grass blades round the foot of the blade
    import random; rnd = random.Random(7)
    def plain(n, c):
        m = bpy.data.materials.new(n); nt, out = nodes(m); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        b.inputs['Base Color'].default_value = rgb(c); b.inputs['Roughness'].default_value = 0.8; nt.links.new(b.outputs[0], out.inputs[0]); return m
    blade, blade2 = plain('blade', '#3e8a2c'), plain('blade2', '#6aa83a')
    # each blade rooted on the rise's surface (its ellipsoid: centre z -2, radii 2.6 x 1.0 x 1.15), and none in front of
    # the blade
    n = 0
    while n < 70:
        x = rnd.uniform(-2.0, 2.0); y = rnd.uniform(-0.95, 0.1)
        if abs(x) < 0.45 and y < -0.45: continue
        q = 1 - (x / 2.6) ** 2 - y ** 2
        if q <= 0.05: continue
        z = -2 + 1.15 * math.sqrt(q) - 0.03; n += 1
        h = rnd.uniform(0.25, 0.55) * (1.25 if abs(x) < 0.6 else 1)
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.045, radius2=0, depth=h, location=(x, y, z + h / 2))
        o = bpy.context.object; o.rotation_euler = (rnd.uniform(-0.2, 0.2), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 3))
        o.data.materials.append(blade if n % 3 else blade2)
    # the sword, point down in the turf, leaning a touch
    weapon('aw_sword_1h', 3.2, 7, at=(0.0, -0.6, 0.0), turn=18)
    for x, z, r in [(-1.25, 1.2, 0.14), (1.3, 1.3, 0.1), (-0.7, 1.5, 0.08)]:
        star(x, z, r, rgb('#fff0d0'), 2.0, y=-1.0)


CONCEPTS = {'quest': quest, 'hearth': hearth, 'meadow': meadow}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, build in CONCEPTS.items():
        if ONLY and name not in ONLY: continue
        for framed in (True, False):  # framed for the rounded icon and home logo; bare for the maskable icon the phone crops
            build()
            if framed: frame()
            sc = bpy.context.scene; sc.render.filepath = os.path.join(OUT, name + ('' if framed else '_bare') + '.png')
            bpy.ops.render.render(write_still=True)
            print('wrote', sc.render.filepath)
