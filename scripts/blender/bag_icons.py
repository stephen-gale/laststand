"""The bag icons (Steve, 2026-12-18: the inventory opens from a satchel above the Hearthstone, the same picture as the bag
on sale at the merchant, changing as bigger bags are bought; WoW's bag icons for reference). One a tier, painted the way
the ability icons are (ability_icons.py's kit, loot_icon.py's leather, cord and stitches), each over a dark backdrop
glowing gold, through the Kuwahara filter. As WoW's, a leather pack to start and cloth sacks in the cloth they're sewn
from, richer as they go:

    Then (Steve, 2026-12-18): "ensure there's progression in the bags. So starts off as a small sack, then little bag,
    then satchel, then backpack": each drawn bigger than the last.
    bag0  Small Sack, the one you start with: lumpy rough sackcloth tied with twine
    bag1  Linen Pouch: a neat little drawstring bag of pale linen, a blue band round it
    bag2  Woollen Satchel: a satchel of grey-green woven wool, a red stripe round its flap, leather strap and buckle
    bag3  Traveller's Pack: a leather backpack, two buckled straps, a red bedroll tied over its top
    bag4  Silk Haversack: the biggest pack, dark dyed leather, gold buckles, a violet silk roll tied in gold

    python3.11 scripts/blender/bag_icons.py -- <unused> <out dir> [bag0 ...]

Writes <out dir>/bagN.png at 512 px; the game takes them as 192 px webp in public/bags/ (system python3 with PIL):
    python3 -c "import glob,os;from PIL import Image;[Image.open(f).convert('RGB').resize((192,192),Image.LANCZOS).save('public/bags/'+os.path.basename(f)[:-4]+'.webp',quality=90) for f in glob.glob('<out dir>/bag*.png')]"
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ability_icons import reset, backdrop, light, link, nodes, star, rgb, OUT, ONLY
from loot_icon import leather, metal, tube, cord_mat, stitches, surface


def cloth(name, base, dark, weave=46, sheen=0.0, stripe=None):
    """Painted cloth: mottled between the dark and the base colour, darker in its folds, a fine woven grain (threads
    across and down) in the colour and the surface; silk with a sheen. stripe: (colour, z from, z to) a band of
    another colour (in object space)."""
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.8 - sheen * 0.4
    if 'Sheen Weight' in b.inputs: b.inputs['Sheen Weight'].default_value = 0.3
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.2 + sheen * 0.3
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 6
    L(tc.outputs['Object'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].position = 0.3; c.elements[0].color = dark; c.elements[1].position = 0.7; c.elements[1].color = base
    L(nz.outputs['Fac'], rp.inputs[0])
    col = rp.outputs[0]
    if stripe:
        sc, z0, z1 = stripe
        sep0 = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'], sep0.inputs[0])
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.inputs[1].default_value = z0; L(sep0.outputs['Z'], a.inputs[0])
        bb = nt.nodes.new('ShaderNodeMath'); bb.operation = 'LESS_THAN'; bb.inputs[1].default_value = z1; L(sep0.outputs['Z'], bb.inputs[0])
        both = nt.nodes.new('ShaderNodeMath'); both.operation = 'MULTIPLY'; L(a.outputs[0], both.inputs[0]); L(bb.outputs[0], both.inputs[1])
        ms = nt.nodes.new('ShaderNodeMix'); ms.data_type = 'RGBA'; ms.blend_type = 'MULTIPLY'
        ms.inputs['B'].default_value = sc; L(both.outputs[0], ms.inputs['Factor']); L(col, ms.inputs['A'])
        mt = nt.nodes.new('ShaderNodeMix'); mt.data_type = 'RGBA'; mt.inputs['B'].default_value = sc
        L(both.outputs[0], mt.inputs['Factor']); L(col, mt.inputs['A']); col = mt.outputs['Result']
    # the weave: threads across and down
    w1 = nt.nodes.new('ShaderNodeTexWave'); w1.bands_direction = 'X'; w1.inputs['Scale'].default_value = weave; w1.inputs['Distortion'].default_value = 0.4
    w2 = nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction = 'Z'; w2.inputs['Scale'].default_value = weave; w2.inputs['Distortion'].default_value = 0.4
    L(tc.outputs['Object'], w1.inputs['Vector']); L(tc.outputs['Object'], w2.inputs['Vector'])
    wv = nt.nodes.new('ShaderNodeMath'); wv.operation = 'MULTIPLY'; L(w1.outputs['Fac'], wv.inputs[0]); L(w2.outputs['Fac'], wv.inputs[1])
    wr = nt.nodes.new('ShaderNodeMapRange'); wr.inputs['To Min'].default_value = 0.85; wr.inputs['To Max'].default_value = 1.12; L(wv.outputs[0], wr.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1
    L(col, m1.inputs['A']); L(wr.outputs['Result'], m1.inputs['B'])
    # folds darkened
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.only_local = True; ao.samples = 12; ao.inputs['Distance'].default_value = 0.2
    cav = nt.nodes.new('ShaderNodeMapRange'); cav.inputs['From Min'].default_value = 0.3; cav.inputs['From Max'].default_value = 0.95
    cav.inputs['To Min'].default_value = 0.35; L(ao.outputs['AO'], cav.inputs['Value'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs['Factor'].default_value = 1
    L(m1.outputs['Result'], m2.inputs['A']); L(cav.outputs['Result'], m2.inputs['B'])
    # warm top, cool underside
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
    tz = nt.nodes.new('ShaderNodeMapRange'); tz.inputs['From Min'].default_value = -1; L(sep.outputs['Z'], tz.inputs['Value'])
    tint = nt.nodes.new('ShaderNodeValToRGB'); t = tint.color_ramp; t.elements[0].color = (0.6, 0.62, 0.85, 1); t.elements[1].color = (1.15, 1.02, 0.85, 1)
    L(tz.outputs['Result'], tint.inputs[0])
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'; m3.inputs['Factor'].default_value = 1
    L(m2.outputs['Result'], m3.inputs['A']); L(tint.outputs[0], m3.inputs['B']); L(m3.outputs['Result'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.01
    L(wv.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs[0]); return m


def turn(deg, dz, size=1.0):
    """Turn the whole bag (everything but the backdrop and glints) about the vertical, and drop it by dz."""
    e = link(bpy.data.objects.new('turn', None))
    for o in list(bpy.context.scene.objects):
        if o.type in ('MESH', 'CURVE') and o.name != 'bg' and not o.name.startswith('star') and o.parent is None: o.parent = e
    e.rotation_euler.z = math.radians(deg); e.location.z = dz; e.scale = (size, size, size)


def smooth(o, sub=2):
    for p in o.data.polygons: p.use_smooth = True
    if sub: s = o.modifiers.new('sub', 'SUBSURF'); s.levels = 1; s.render_levels = sub
    return o


def blob(name, a, b, c, n=4.0, mat=None, sag=0.0, lumpy=0.03, at=(0, 0, 0)):
    """A soft rounded box (a superellipsoid, half sizes a, b, c), its front bellied out a little, sagging low, the
    surface rumpled."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=64, radius=1)
    for v in bm.verts:
        x, y, z = v.co; k = (abs(x) ** n + abs(y) ** n + abs(z) ** n) ** (1 / n); x, y, z = x / k, y / k, z / k
        bulge = 1 + 0.12 * (1 - x * x) * (1 - z * z)            # a full belly
        p = Vector((x * a, y * b * bulge, z * c))
        p.x *= 1 + sag * (0.5 - z * 0.5) * 0.12                 # settles wider low
        p += Vector((x, y, z)) * lumpy * noise.noise(Vector((x, y, z)) * 2.4)
        v.co = p + Vector(at)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); smooth(o, 1)
    if mat: me.materials.append(mat)
    return o


def shell(src, name, keep, lift, mat, thick=0.05):
    """A piece cut from the surface of src where keep(face centre) holds, lifted off it, given thickness: a flap, a
    pocket's cover."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bm.from_mesh(src.data)
    bm.faces.ensure_lookup_table()
    gone = [f for f in bm.faces if not keep(f.calc_center_median())]
    bmesh.ops.delete(bm, geom=gone, context='FACES')
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * lift
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = src.location; o.rotation_euler = src.rotation_euler
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = thick; so.offset = 1
    smooth(o, 2); me.materials.append(mat); return o


def strap(body, x0, x1, z0, z1, mat, lift=0.09):
    """A flat leather strap laid on the front of body, from z0 down to z1."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=4, y_subdivisions=24, size=1); p = bpy.context.object
    for v in p.data.vertices:
        v.co = Vector((x0 + (x1 - x0) * (v.co.x + 0.5), -4, z1 + (z0 - z1) * (v.co.y + 0.5)))
    sw = p.modifiers.new('sw', 'SHRINKWRAP'); sw.target = body; sw.wrap_method = 'PROJECT'; sw.use_project_y = True
    sw.use_negative_direction = True; sw.use_positive_direction = True; sw.offset = lift
    so = p.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.045
    smooth(p, 0); p.data.materials.append(mat); return p


def buckle(x, z, y, w, h, mat):
    """A square-ish brass buckle with its tongue, facing the camera."""
    bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=0.13, major_segments=48, minor_segments=10, location=(x, y, z))
    o = bpy.context.object; o.rotation_euler = (math.radians(90), 0, 0)
    for v in o.data.vertices:   # squared off
        r = math.hypot(v.co.x, v.co.y); a = math.atan2(v.co.y, v.co.x); k = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** 0.7
        v.co.x *= k; v.co.y *= k
    o.scale = (w, h, w); bpy.ops.object.shade_smooth(); o.data.materials.append(mat)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.028, depth=h * 2.0, location=(x, y - 0.05, z)); t = bpy.context.object
    bpy.ops.object.shade_smooth(); t.data.materials.append(mat)


def shoulder_strap(a, c, mat, y=0.05, top=0.95):
    pts = []
    for i in range(25):
        t = i / 24; ang = math.pi * t
        pts.append((-a * 0.86 * math.cos(ang), y + 0.25 * math.sin(ang), c * 0.55 + (top + c * 0.45) * math.sin(ang) ** 0.8))
    o = tube(pts, 0.07, mat, 'shoulder'); o.scale = (1, 1, 1)
    o.data.bevel_resolution = 2
    return o


def satchel(lth, flapm, strapm, brass, thread, tilt=10, size=1.0):
    """A shoulder satchel: a soft box, its flap over the top and down the front to a rounded hem, a strap from the flap
    to a brass buckle, a stitched hem, a strap over the top."""
    a, b, c = 1.2, 0.5, 0.9
    body = blob('body', a, b, c, 3.2, lth, sag=1)
    hemz = lambda x: -0.05 - 0.28 * c * (1 - (x / a) ** 2)          # the flap reaches lower in the middle
    shell(body, 'flap', lambda p: p.z > (c * 0.55 if p.y > 0.05 else hemz(p.x)), 0.035, flapm)
    strap(body, -0.12, 0.12, 0.2, -0.62, strapm, 0.11)
    buckle(0, -0.42, -0.62, 0.16, 0.13, brass)
    hem_pts = []
    for i in range(30):
        x = -a * 0.88 + 2 * a * 0.88 * i / 29; s = surface(body, x, hemz(x) + 0.07)
        if s: hem_pts.append(s)
    stitches(hem_pts, thread, 0.03, 0.09)
    shoulder_strap(a, c, strapm)
    turn(-tilt, -0.25 * size, size)
    return body


def pack(lth, flapm, strapm, brass, thread, roll, size=1.0, ties=None):
    """A traveller's pack: a tall soft box, a flap over its top held by two buckled straps, a
    bedroll tied across its top."""
    a, b, c = 1.0, 0.62, 1.1
    body = blob('body', a, b, c, 3.4, lth, sag=1, at=(0, 0, -0.25))
    shell(body, 'flap', lambda p: p.z > (0.6 if p.y > 0 else 0.12 + 0.18 * (p.x / a) ** 2), 0.035, flapm)
    for sx in (-0.45, 0.45):
        strap(body, sx - 0.09, sx + 0.09, 0.7, -0.85, strapm, 0.1)
        buckle(sx, -0.3, -0.84, 0.13, 0.11, brass)
    # a seam across the belly, stitched
    for zs in (-0.62,):
        seam = []
        for i in range(28):
            x = -0.85 + 1.7 * i / 27; s = surface(body, x, zs)
            if s: seam.append(s)
        stitches(seam, thread, 0.028, 0.05)
    # the bedroll: a fat roll across the top, its spiral end showing, tied with two thongs
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.34, depth=2.15, location=(0, 0.05, 1.02)); r = bpy.context.object
    r.rotation_euler = (0, math.radians(90), math.radians(-6))
    smooth(r, 0); bv = r.modifiers.new('bv', 'BEVEL'); bv.width = 0.12; bv.segments = 4; smooth(r, 2); r.data.materials.append(roll)
    for sx in (-0.62, 0.62):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.385, minor_radius=0.05, location=(sx, 0.05, 1.05 + sx * -0.08))
        t = bpy.context.object; t.rotation_euler = (0, math.radians(90), math.radians(-6)); bpy.ops.object.shade_smooth(); t.data.materials.append(ties or strapm)
    turn(-14, -0.15 - (size - 1) * 0.2, size)
    return body


def sack(mat, cordm, bead, belly=1.15, bands=None, clasp=None, size=1.0, rumple=1.0):
    """A full sack, gathered and tied at the neck, its mouth ruffled open above the cord; the cord's ends hanging."""
    NECK = 0.45
    def rad(z):
        if z < NECK:
            t = (z + 1.15) / (NECK + 1.15)
            return max(0.26, belly * math.sin(min(1, t * 1.25 + 0.05) * math.pi / 1.15) ** 0.55 * (1 - 0.72 * t ** 2.2))
        t = (z - NECK) / 0.5
        return 0.26 + 0.42 * t ** 0.8
    me = bpy.data.meshes.new('sack'); bm = bmesh.new(); rings, segs = 90, 96; z0, z1 = -1.15, NECK + 0.5; grid = []
    for i in range(rings + 1):
        z = z0 + (z1 - z0) * i / rings; r = rad(z); row = []
        for j in range(segs):
            ang = j / segs * math.tau
            near = math.exp(-((z - NECK) / 0.3) ** 2)
            fold = 1 + (0.2 * near + 0.015) * math.sin(ang * 14 + 0.7 * math.sin(ang * 3)) + 0.05 * near * math.sin(ang * 31)
            if z > NECK: fold += 0.12 * math.sin(ang * 9 + 1.3) * (z - NECK) / 0.5
            p = Vector((math.cos(ang), math.sin(ang), z * 1.4))
            fold += rumple * (0.035 * noise.noise(p * 1.6) + 0.015 * noise.noise(p * 4))
            rr = r * fold
            x, y, zz = rr * math.cos(ang), rr * math.sin(ang) * 0.8, z
            if z > NECK: u = (z - NECK) / 0.5; x += 0.12 * u * u; zz += 0.1 * u * math.sin(ang * 5 + 0.4)
            if i == 0: x = y = 0
            row.append(bm.verts.new((x, y, zz)))
        grid.append(row)
    for i in range(rings):
        for j in range(segs):
            a_, b_ = grid[i][j], grid[i][(j + 1) % segs]; c_, d_ = grid[i + 1][(j + 1) % segs], grid[i + 1][j]
            if i == 0: bm.faces.new((a_, c_, d_))
            else: bm.faces.new((a_, b_, c_, d_))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts:
        if v.co.z < -0.98: v.co.z = -0.98 + (v.co.z + 0.98) * 0.3
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('sack', me)); smooth(o, 2)
    so = o.modifiers.new('so', 'SOLIDIFY'); so.thickness = 0.04; so.offset = -1
    o.modifiers.move(1, 0)
    me.materials.append(mat)
    bpy.context.view_layer.update()
    # gold bands round the belly, following its surface
    for zb in bands or []:
        pts = []
        for i in range(73):
            ang = i / 72 * math.tau; r = rad(zb) * 1.0 + 0.04
            x, y = r * math.cos(ang), r * math.sin(ang) * 0.8
            pts.append((x, y, zb))
        tube(pts, 0.045, bead, 'band')
    if clasp:
        s = surface(o, 0.05, -0.25)
        if s:
            p, nrm = s
            bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.2, depth=0.06, location=p + nrm * 0.05)
            k = bpy.context.object; k.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler(); bpy.ops.object.shade_smooth()
            bv = k.modifiers.new('bv', 'BEVEL'); bv.width = 0.03; bv.segments = 3; k.data.materials.append(bead)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=p + nrm * 0.1); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(clasp)
    # the cord round the neck, a knot at the front, two ends hanging
    nz = NECK - 0.2; ring = []
    for i in range(41):
        ang = i / 40 * math.tau; ring.append((0.32 * math.cos(ang), 0.32 * 0.8 * math.sin(ang), nz + 0.03 * math.sin(ang * 2)))
    tube(ring, 0.07, cordm, 'cord')
    kx, kz = 0.12, nz - 0.02
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=(kx, -0.27, kz)); k = bpy.context.object; k.scale = (1.2, 0.9, 1); bpy.ops.object.shade_smooth(); k.data.materials.append(cordm)
    for dx, length, sway in ((0.0, 0.7, 0.3), (0.2, 0.5, 0.55)):
        pts = [(kx + 0.04, -0.3, kz)]
        for i in range(1, 9):
            t = i / 8; pts.append((kx + dx + sway * t * t, -0.36 - 0.12 * t - 0.25 * math.sin(t * 2.5) * 0.3, kz - length * t))
        tube(pts, 0.05, cordm, 'end')
        ex, ey, ez = pts[-1]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(ex, ey - 0.02, ez - 0.05)); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(bead)
    turn(-10, -0.2 * size, size)
    return o


def twine():
    """Plain twine: a pale twisted cord, no gold."""
    m = cord_mat(); nt = m.node_tree
    rp = next(n for n in nt.nodes if n.type == 'VALTORGB'); c = rp.color_ramp
    c.elements[0].color = rgb('#5a4426'); c.elements[-1].color = rgb('#e8d6a8')
    for e in c.elements:
        if 0.3 < e.position < 0.7: e.color = rgb('#b89a64')
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value = 0; b.inputs['Roughness'].default_value = 0.85
    return m


def build(k):
    brass = metal('brass', rgb('#c89038'), 0.35)
    thread = leather('thread', rgb('#e8d4a0'), rgb('#9a8058'), 0.3)
    # As Steve asked (2026-12-18), they grow as they go: a small sack, a little bag, a satchel, a backpack, a bigger one.
    if k == 'bag0':    # Small Sack: rough sackcloth, lumpy, tied with twine
        sack(cloth('burlap', rgb('#a88a5a'), rgb('#4a3820'), 22), twine(), leather('knot', rgb('#7a5a34'), rgb('#3a2414'), 0.4), belly=1.05, size=0.8, rumple=2.2)
    elif k == 'bag1':  # Linen Pouch: a neat little drawstring bag of linen, a blue band woven round it
        sack(cloth('linen', rgb('#e0d0a8'), rgb('#7a6444'), 60, stripe=(rgb('#3a5a9a'), -0.62, -0.48)), twine(), leather('wood', rgb('#7a5030'), rgb('#3a2414'), 0.4), belly=1.1, size=0.9)
    elif k == 'bag2':  # Woollen Satchel: a shoulder satchel of wool, red-striped flap, leather strap and buckle
        wool = cloth('wool', rgb('#7e8c74'), rgb('#3a4234'), 30)
        flap = cloth('woolflap', rgb('#7e8c74'), rgb('#3a4234'), 30, stripe=(rgb('#a8342a'), -0.3, -0.12))
        satchel(wool, flap, leather('strap', rgb('#6a3a18'), rgb('#26120a'), 0.6), brass, thread, tilt=-8, size=0.92)
    elif k == 'bag3':  # Traveller's Pack: a leather backpack, a red bedroll on top
        lth = leather('leather', rgb('#8a6a44'), rgb('#33240f'))
        roll = cloth('roll', rgb('#b0402e'), rgb('#4a1610'), 34, stripe=(rgb('#e0c080'), 1.1, 1.18))
        pack(lth, leather('flap', rgb('#6e4e2c'), rgb('#2a1a0a')), leather('strap', rgb('#4e2c12'), rgb('#1e0e06'), 0.6), brass, thread, roll, size=0.98)
    elif k == 'bag4':  # Silk Haversack: the biggest pack, dark dyed leather, gold buckles, a violet silk roll tied in gold
        gold = metal('gold', rgb('#e0b040'), 0.25, 0.4)
        lth = leather('leather', rgb('#5a3a5a'), rgb('#1e1020'))
        roll = cloth('silk', rgb('#8a44c0'), rgb('#2a0e4a'), 90, sheen=0.8, stripe=(rgb('#e8c060'), 1.1, 1.18))
        pack(lth, leather('flap', rgb('#4a2c48'), rgb('#180c18')), leather('strap', rgb('#2e1a14'), rgb('#120806'), 0.6), gold, thread, roll, size=1.1, ties=gold)

GLOW = {'bag0': ('#c89a50', '#302010'), 'bag1': ('#d8b060', '#3a2a10'), 'bag2': ('#a8b070', '#22280e'), 'bag3': ('#d88a30', '#3a1a08'), 'bag4': ('#b070e0', '#24103a')}

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in ['bag0', 'bag1', 'bag2', 'bag3', 'bag4']:
        if ONLY and k not in ONLY: continue
        sc = reset()
        backdrop(rgb(GLOW[k][0]), rgb(GLOW[k][1]))
        light('key', (-2.6, -3.2, 3.2), 560, (1, 0.9, 0.76), 2.2)
        light('rim', (2.6, 1.6, 1.8), 600, rgb('#ffd890'), 1.2)
        light('fill', (1.2, -4, -1.6), 80, (0.6, 0.72, 1), 3)
        build(k)
        sc.camera.location = (0, -5.4, -0.15)
        sc.render.filepath = os.path.join(OUT, f'{k}.png')
        bpy.ops.render.render(write_still=True)
        print('wrote', k)
