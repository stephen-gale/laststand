"""The Loot button's pouch (Steve, 2026-12-18: "so visible and appears often", wanted textures and detail), painted
the same way as the ability icons (ability_icons.py's kit): a fat drawstring purse of worn brown leather, grained,
scuffed and stitched, a patch sewn on its belly, cinched under a ruffled mouth by a twisted gold cord whose ends hang
in knots and brass beads, gold coins and a ruby spilling over the lip and one coin fallen at its foot, over a dark
backdrop glowing gold, through the Kuwahara filter.

    python3.11 scripts/blender/loot_icon.py -- <unused> <out dir>

Writes <out dir>/loot.png at 512 px; the game takes it as a 192 px webp in public/abilities/ (system python3 with PIL):
    python3 -c "from PIL import Image;Image.open('<out dir>/loot.png').convert('RGB').resize((192,192),Image.LANCZOS).save('public/abilities/loot.webp',quality=90)"
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ability_icons import reset, backdrop, light, link, nodes, glow_mat, star, rgb, OUT


def leather(name, base, dark, grain=1.0):
    """Painted leather: the colour mottled light and dark, darker in its creases and seams, a fine pebbled grain and
    scuffs in the surface, warm above and cool below; a little sheen."""
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.55
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.45
    # mottling: big soft noise between the dark and the base colour
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.6; nz.inputs['Detail'].default_value = 7; nz.inputs['Roughness'].default_value = 0.6
    L(tc.outputs['Object'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].position = 0.36; c.elements[0].color = dark; c.elements[1].position = 0.64; c.elements[1].color = base
    L(nz.outputs['Fac'], rp.inputs[0])
    # brush strokes: stretched noise nudging the value
    mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3, 3, 16); L(tc.outputs['Object'], mp.inputs[0])
    sn = nt.nodes.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 4; sn.inputs['Detail'].default_value = 3; L(mp.outputs[0], sn.inputs['Vector'])
    sr = nt.nodes.new('ShaderNodeMapRange'); sr.inputs['To Min'].default_value = 0.8; sr.inputs['To Max'].default_value = 1.2; L(sn.outputs['Fac'], sr.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1
    L(rp.outputs[0], m1.inputs['A']); L(sr.outputs['Result'], m1.inputs['B'])
    # creases: cavities (AO) darkened, ridges picked out light
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.only_local = True; ao.samples = 12; ao.inputs['Distance'].default_value = 0.18
    cav = nt.nodes.new('ShaderNodeMapRange'); cav.inputs['From Min'].default_value = 0.35; cav.inputs['From Max'].default_value = 0.95
    cav.inputs['To Min'].default_value = 0.35; cav.inputs['To Max'].default_value = 1.0; L(ao.outputs['AO'], cav.inputs['Value'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1
    L(m1.outputs['Result'], m2.inputs['A']); L(cav.outputs['Result'], m2.inputs['B'])
    ed = nt.nodes.new('ShaderNodeAmbientOcclusion'); ed.only_local = True; ed.inside = True; ed.samples = 8; ed.inputs['Distance'].default_value = 0.05
    er = nt.nodes.new('ShaderNodeMapRange'); er.inputs['From Max'].default_value = 0.35; er.inputs['To Min'].default_value = 0.55; er.inputs['To Max'].default_value = 0.0
    L(ed.outputs['AO'], er.inputs['Value'])
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'SCREEN'; m3.inputs['B'].default_value = rgb('#ffd8a0')
    L(er.outputs['Result'], m3.inputs['Factor']); L(m2.outputs['Result'], m3.inputs['A'])
    # scuffs: pale worn streaks where the leather has rubbed
    wm = nt.nodes.new('ShaderNodeMapping'); wm.inputs['Scale'].default_value = (9, 9, 2.5); wm.inputs['Rotation'].default_value = (0.2, 0.4, 0.5)
    L(tc.outputs['Object'], wm.inputs[0])
    wn = nt.nodes.new('ShaderNodeTexNoise'); wn.inputs['Scale'].default_value = 1.4; wn.inputs['Detail'].default_value = 5; L(wm.outputs[0], wn.inputs['Vector'])
    wr = nt.nodes.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = 0.62; wr.inputs['From Max'].default_value = 0.74
    wr.inputs['To Max'].default_value = 0.6; L(wn.outputs['Fac'], wr.inputs['Value'])
    m4 = nt.nodes.new('ShaderNodeMix'); m4.data_type = 'RGBA'; m4.blend_type = 'SCREEN'; m4.inputs['B'].default_value = rgb('#e8b880')
    L(wr.outputs['Result'], m4.inputs['Factor']); L(m3.outputs['Result'], m4.inputs['A'])
    # warm top, cool underside
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
    tz = nt.nodes.new('ShaderNodeMapRange'); tz.inputs['From Min'].default_value = -1; L(sep.outputs['Z'], tz.inputs['Value'])
    tint = nt.nodes.new('ShaderNodeValToRGB'); t = tint.color_ramp; t.elements[0].color = (0.6, 0.62, 0.85, 1); t.elements[1].color = (1.15, 1.0, 0.82, 1)
    L(tz.outputs['Result'], tint.inputs[0])
    m5 = nt.nodes.new('ShaderNodeMix'); m5.data_type = 'RGBA'; m5.blend_type = 'MULTIPLY'; m5.inputs['Factor'].default_value = 1
    L(m4.outputs['Result'], m5.inputs['A']); L(tint.outputs[0], m5.inputs['B']); L(m5.outputs['Result'], b.inputs['Base Color'])
    # the grain in the surface: pebbled voronoi plus the scuffs
    gm = nt.nodes.new('ShaderNodeMapping'); gm.inputs['Scale'].default_value = (38, 38, 38); L(tc.outputs['Object'], gm.inputs[0])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; L(gm.outputs[0], vo.inputs['Vector'])
    hb = nt.nodes.new('ShaderNodeMath'); hb.operation = 'ADD'; L(vo.outputs['Distance'], hb.inputs[0]); L(wr.outputs['Result'], hb.inputs[1])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35 * grain; bump.inputs['Distance'].default_value = 0.02
    L(hb.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0]); return m


def metal(name, col, rough=0.28, glow=0.0):
    """Painted gold or brass: bright where it faces the light, deep at the edges, a little glow so it reads small."""
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = 0.85; b.inputs['Roughness'].default_value = rough
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].color = rgb('#fff2b0'); c.elements[1].color = rgb('#6a3c08'); e = c.elements.new(0.4); e.color = col
    L(lw.outputs['Facing'], rp.inputs[0]); L(rp.outputs[0], b.inputs['Base Color'])
    if glow: L(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    L(b.outputs[0], out.inputs[0]); return m


def coin_mat():
    """A gold coin's face: a raised rim and a stamped ring round a bright middle, gold all over, a little glow."""
    m = bpy.data.materials.new('coin'); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (4.2, 4.2, 4.2)
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0])
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp  # (Fac is 1 at the middle, 0 at the rim)
    c.elements[0].position = 0.0; c.elements[0].color = rgb('#7a4a0a'); c.elements[1].position = 1.0; c.elements[1].color = rgb('#ffe080')
    for pos, col in ((0.1, '#ffd860'), (0.16, '#a06a10'), (0.3, '#f0b830'), (0.36, '#8a5a0c'), (0.42, '#e8b030')): e = c.elements.new(pos); e.color = rgb(col)
    c.interpolation = 'EASE'; L(gr.outputs['Fac'], rp.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Metallic'].default_value = 0.8; b.inputs['Roughness'].default_value = 0.3
    L(rp.outputs[0], b.inputs['Base Color']); L(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.3
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.5; L(rp.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0]); return m


def gem(name, col):
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].color = rgb('#ff6a7a'); c.elements[1].color = rgb('#30000a'); e = c.elements.new(0.35); e.color = col
    L(lw.outputs['Facing'], rp.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.08
    L(rp.outputs[0], b.inputs['Base Color']); L(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.8
    L(b.outputs[0], out.inputs[0]); return m


NECK = 0.62  # height of the drawstring


def pouch_radius(z):
    """The bag's silhouette: a fat round belly, pinched to the cord, flaring into a ruffled mouth above it."""
    if z < NECK:
        t = (z + 1.25) / (NECK + 1.25)              # 0 at the bottom, 1 at the cord
        belly = math.sin(min(1, t * 1.05) * math.pi) ** 0.55
        r = 1.28 * belly * (1 - 0.72 * t ** 3.5)
        return max(r, 0.30)
    t = (z - NECK) / 0.62                            # the mouth above the cord
    return 0.30 + 0.62 * t ** 0.8


def pouch():
    """The bag body: a lathed shape, ruffled into soft folds above and below the cord, a little lumpy as if full."""
    me = bpy.data.meshes.new('pouch'); bm = bmesh.new()
    rings, segs = 70, 72; z0, z1 = -1.25, NECK + 0.62
    grid = []
    for i in range(rings + 1):
        z = z0 + (z1 - z0) * i / rings; r = pouch_radius(z); row = []
        for j in range(segs):
            a = j / segs * math.tau
            # folds gathered by the cord: strongest at the neck, fading into the belly and out along the mouth
            near = math.exp(-((z - NECK) / 0.42) ** 2)
            fold = 1 + (0.16 * near + 0.03) * math.sin(a * 11 + 0.6 * math.sin(a * 3))
            # lumps of coin inside the belly
            lump = 1 + 0.05 * noise.noise(Vector((math.cos(a) * 1.6, math.sin(a) * 1.6, z * 1.8))) * (1 - near)
            rr = r * fold * lump
            x, y = rr * math.cos(a), rr * math.sin(a) * 0.86
            zz = z
            if z > NECK:                             # the mouth's lip wavers up and down
                zz += 0.16 * ((z - NECK) / 0.62) ** 2 * math.sin(a * 5 + 1.0)
            if i == 0: x *= 0.0; y *= 0.0
            row.append(bm.verts.new((x, y, zz)))
        grid.append(row)
    for i in range(rings):
        for j in range(segs):
            a, b = grid[i][j], grid[i][(j + 1) % segs]; c, d = grid[i + 1][(j + 1) % segs], grid[i + 1][j]
            if i == 0: bm.faces.new((a, c, d)) if a is not c else None
            else: bm.faces.new((a, b, c, d))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('pouch', me))
    for p in me.polygons: p.use_smooth = True
    sol = o.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.05; sol.offset = -1
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2
    me.materials.append(leather('leather', rgb('#a8662e'), rgb('#3e1e0c')))
    return o


def tube(pts, r, mat, name='tube', twist=0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    sp.use_smooth = True; cu.splines[0].order_u = 3
    o = link(bpy.data.objects.new(name, cu)); cu.materials.append(mat); return o


def cord_mat():
    """A twisted gold cord: diagonal strands striped light and dark, gold underneath."""
    m = bpy.data.materials.new('cord'); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = 34; wv.inputs['Distortion'].default_value = 1.5; L(tc.outputs['Object'], wv.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp; c.elements[0].color = rgb('#6a4410'); c.elements[1].color = rgb('#ffe48a')
    e = c.elements.new(0.5); e.color = rgb('#d8a030'); L(wv.outputs['Fac'], rp.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.4; b.inputs['Metallic'].default_value = 0.4
    L(rp.outputs[0], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.6; L(wv.outputs['Fac'], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0]); return m


def coin(x, z, r, rot, mat, y=-0.5):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=r * 0.22, location=(x, y, z), rotation=rot)
    o = bpy.context.object
    bev = o.modifiers.new('bev', 'BEVEL'); bev.width = r * 0.08; bev.segments = 2
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    return o


def stitches(pts, mat, size=0.05, lift=0.035, closed=False):
    """A running stitch along a seam (pts are points on the surface, with its outward normal): a dash of thread over
    each stretch between neighbouring points, lying along the seam."""
    n = len(pts) if closed else len(pts) - 1
    for i in range(n):
        (p0, n0), (p1, _) = pts[i], pts[(i + 1) % len(pts)]
        d = p1 - p0; mid = p0 + d * 0.5 + n0 * lift
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=6, location=mid)
        o = bpy.context.object; o.scale = (size, size * 0.7, d.length * 0.36)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        bpy.ops.object.shade_smooth(); o.data.materials.append(mat)


def surface(o, x, z):
    """Where the bag's front is at (x, z): cast a ray from the camera side."""
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg)
    mw = o.matrix_world; inv = mw.inverted()
    hit, loc, nrm, _ = ev.ray_cast(inv @ Vector((x, -5, z)), (inv.to_3x3() @ Vector((0, 1, 0))).normalized())
    return (mw @ loc, (mw.to_3x3() @ nrm).normalized()) if hit else None


def build():
    bag = pouch(); bag.rotation_euler = (math.radians(-8), 0, math.radians(-12)); bag.location = (0.05, 0, -0.28)
    bpy.context.view_layer.update()
    brass = metal('brass', rgb('#c89038'), 0.35); cm = coin_mat()
    thread = leather('thread', rgb('#e8d4a0'), rgb('#9a8058'), 0.3)
    # the patch: a darker square of leather wrapped onto the belly, its edges stitched
    px, pz, pw, ph = -0.4, -0.62, 0.3, 0.26
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=16, y_subdivisions=16, size=1); p = bpy.context.object
    for v in p.data.vertices:  # rounded corners, edges a little uneven
        x, yv = v.co.x * 2, v.co.y * 2; k = max(abs(x), abs(yv)) / max(1e-6, (abs(x) ** 4 + abs(yv) ** 4) ** 0.25)
        v.co = Vector((px + pw * x * k * (1 + 0.04 * math.sin(yv * 7)), -3, pz + ph * yv * k * (1 + 0.04 * math.sin(x * 9))))
    sw = p.modifiers.new('sw', 'SHRINKWRAP'); sw.target = bag; sw.wrap_method = 'PROJECT'; sw.use_project_y = True; sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = 0.025
    so = p.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.03
    for f in p.data.polygons: f.use_smooth = True
    p.data.materials.append(leather('patch', rgb('#5a2e12'), rgb('#26120a'), 1.4))
    bpy.context.view_layer.update()
    ring_pts = []
    for i in range(26):
        a = i / 26 * math.tau; c, sn = math.cos(a), math.sin(a); k = 1 / max(1e-6, (abs(c) ** 4 + abs(sn) ** 4) ** 0.25)
        s_ = surface(bag, px + pw * 0.8 * c * k, pz + ph * 0.8 * sn * k)
        if s_: ring_pts.append(s_)
    stitches(ring_pts, thread, 0.04, 0.065, closed=True)
    # a seam down the side of the belly
    seam = []
    for i in range(16):
        z = -1.05 + i * 0.1; s = surface(bag, 0.62 + 0.25 * math.sin((z + 1) * 1.2), z)
        if s: seam.append(s)
    stitches(seam, thread, 0.036, 0.045)
    # the cord round the neck, its knot at the front right, two ends hanging with knots and beads
    cord = cord_mat()
    nz = NECK - 0.28; ring = []
    for i in range(41):
        a = i / 40 * math.tau
        ring.append((0.05 + 0.36 * math.cos(a), 0.36 * 0.86 * math.sin(a) + 0.02, nz + 0.03 * math.sin(a * 2)))
    tube(ring, 0.075, cord, 'cord')
    kx, kz = 0.3, nz - 0.03
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(kx, -0.32, kz)); k = bpy.context.object; k.scale = (1.2, 0.9, 1); bpy.ops.object.shade_smooth(); k.data.materials.append(cord)
    for dx, length, sway in ((0.05, 0.85, 0.35), (0.22, 0.62, 0.6)):
        pts = [(kx + 0.04, -0.36, kz)]
        for i in range(1, 9):
            t = i / 8; pts.append((kx + dx + sway * t * t + 0.04, -0.42 - 0.1 * t, kz - length * t))
        tube(pts, 0.055, cord, 'end')
        ex, ey, ez = pts[-1]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.085, location=(ex, ey, ez + 0.08)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(cord)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(ex, ey - 0.02, ez - 0.06)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(brass)
    # coins heaped in the mouth, one tipping over the lip, a ruby among them, one fallen at the foot
    for x, z, r, rot in ((-0.26, NECK + 0.56, 0.24, (1.25, 0.25, 0.1)), (0.12, NECK + 0.62, 0.24, (1.0, -0.4, 0.3)),
                         (-0.06, NECK + 0.74, 0.23, (1.55, 0.1, -0.5)), (0.38, NECK + 0.48, 0.22, (0.6, 0.9, 0.2)),
                         (-0.5, NECK + 0.44, 0.22, (0.8, -0.9, 0.0))):
        coin(x, z, r, rot, cm, y=-0.32)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.2, location=(0.24, -0.45, NECK + 0.68)); g = bpy.context.object
    g.scale = (1, 0.8, 1.15); g.rotation_euler = (0.3, 0.5, 0.2); g.data.materials.append(gem('ruby', rgb('#e01830')))
    coin(-0.66, -1.3, 0.25, (0.25, 0.1, 0.2), cm, y=-0.9)
    coin(-0.62, -1.14, 0.23, (1.05, 0.15, 0.45), cm, y=-1.05)
    # glints
    star(0.5, 0.9, 0.28, rgb('#fff4c0'), 5.0)
    star(-0.1, NECK + 0.66, 0.17, rgb('#fffbe0'), 5.0, y=-1.2)
    star(-0.84, -1.06, 0.15, rgb('#fff4c0'), 4.0, y=-1.2)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    sc = reset()
    backdrop(rgb('#d89a30'), rgb('#3a2008'))
    light('key', (-2.6, -3.2, 3.2), 560, (1, 0.9, 0.76), 2.2)
    light('rim', (2.6, 1.6, 1.8), 600, rgb('#ffd890'), 1.2)
    light('fill', (1.2, -4, -1.6), 80, (0.6, 0.72, 1), 3)
    build()
    sc.camera.location = (0, -5.8, -0.1)
    sc.render.filepath = os.path.join(OUT, 'loot.png')
    bpy.ops.render.render(write_still=True)
    print('wrote loot')
