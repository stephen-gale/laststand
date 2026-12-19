"""The Knight's ability icons, painted WoW-style in Blender (Steve chose this route on 2026-12-15): each move a small
scene of the weapon that does it, its look painted over the game's own model (brush strokes, light edges, a warm top
and a cool underside), an effect in the move's colour (a slash, a sweep, drops, speed streaks, rings, a burst) and a
dark painted backdrop glowing in that colour, then run through a Kuwahara filter so it reads as paint.

    python3.11 scripts/blender/ability_icons.py -- <weapons dir> <out dir> [id_weapon ...]

<weapons dir> holds the game's weapon props decompressed for Blender (the game's are meshopt-compressed):
    for f in aw_sword_1h aw_axe_1h fw_hammer_a fw_spear aw_sword_2h aw_axe_2h fw_hammer_b fw_halberd aw_dagger; do
      npx @gltf-transform/cli copy public/models/props/$f.glb <weapons dir>/$f.glb; done
    npx @gltf-transform/cli copy public/models/arrow.glb <weapons dir>/arrow.glb
Writes <out dir>/<move>_<weapon>.png (the Warrior's, one per weapon type) and <out dir>/<move>.png (the other classes')
at 512 px; the game takes them as 128 px webp in public/abilities/ (system python3 with PIL; Blender's python has none):
    python3 -c "import glob,os;from PIL import Image;[Image.open(f).convert('RGB').resize((128,128),Image.LANCZOS).save('public/abilities/'+os.path.basename(f)[:-4]+'.webp',quality=90) for f in glob.glob('<out dir>/*.png')]"
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
WDIR, OUT = argv[0], argv[1]
ONLY = set(argv[2:])
SIZE = 512

WEAPONS = ['sword', 'axe', 'mace', 'spear']
MODEL = {'sword': 'aw_sword_1h', 'axe': 'aw_axe_1h', 'mace': 'fw_hammer_a', 'spear': 'fw_spear'}
BIG = {'sword': 'aw_sword_2h', 'axe': 'aw_axe_2h', 'mace': 'fw_hammer_b', 'spear': 'fw_halberd'}


def rgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = SIZE
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.02, 0.02, 0.03)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam)
    cam.location = (0, -6, 0); cam.rotation_euler = (math.radians(90), 0, 0); cam.data.lens = 50; sc.camera = cam
    # Painted look: an anisotropic Kuwahara over the render.
    ng = bpy.data.node_groups.new('paint', 'CompositorNodeTree'); sc.compositing_node_group = ng
    rl = ng.nodes.new('CompositorNodeRLayers'); ku = ng.nodes.new('CompositorNodeKuwahara')
    out = ng.nodes.new('NodeGroupOutput'); ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    ku.inputs['Size'].default_value = 6
    ng.links.new(rl.outputs['Image'], ku.inputs['Image']); ng.links.new(ku.outputs['Image'], out.inputs[0])
    return sc


def nodes(mat):
    nt = mat.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    return nt, nt.nodes['Material Output']


def glow_mat(name, col, strength=2.0):
    m = bpy.data.materials.new(name); nt, out = nodes(m)
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs['Color'].default_value = col; e.inputs['Strength'].default_value = strength
    nt.links.new(e.outputs[0], out.inputs[0]); return m


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def backdrop(hot, dark):
    """A dark card behind everything: the move's colour glowing in the middle, fading to near black, with brushy noise."""
    me = bpy.data.meshes.new('bg'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=4.5); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('bg', me)); o.rotation_euler = (math.radians(90), 0, 0); o.location = (0, 3, 0)
    m = bpy.data.materials.new('bg'); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.27, 0.27, 0.27)
    mp.inputs['Location'].default_value = (-0.05, 0.08, 0)
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 8; nz.inputs['Roughness'].default_value = 0.65
    nm = nt.nodes.new('ShaderNodeMapping'); nm.inputs['Scale'].default_value = (1, 3.5, 1); nm.inputs['Rotation'].default_value = (0, 0, 0.6)
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; mx.inputs['Factor'].default_value = 0.3
    rp = nt.nodes.new('ShaderNodeValToRGB'); cr = rp.color_ramp
    cr.elements[0].position = 0.0; cr.elements[0].color = rgb('#07030a')
    cr.elements[1].position = 0.78; cr.elements[1].color = hot
    mid = cr.elements.new(0.3); mid.color = dark
    e = nt.nodes.new('ShaderNodeEmission')
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], gr.inputs[0]); L(tc.outputs['Object'], nm.inputs[0]); L(nm.outputs[0], nz.inputs[0])
    L(gr.outputs['Fac'], mx.inputs['A']); L(nz.outputs['Fac'], mx.inputs['B']); L(mx.outputs['Result'], rp.inputs[0])
    L(rp.outputs[0], e.inputs['Color']); L(e.outputs[0], out.inputs[0])
    me.materials.append(m)


def paint(m):
    """The model's own flat colour, painted: brush strokes in the value, edges picked out light, warm above, cool below."""
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf: return
    L = nt.links.new
    base = bsdf.inputs['Base Color']
    src = base.links[0].from_socket if base.links else None
    col = nt.nodes.new('ShaderNodeRGB'); col.outputs[0].default_value = base.default_value
    src = src or col.outputs[0]
    # brush strokes: stretched noise nudging the value up and down
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 3)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value = 4
    st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['To Min'].default_value = 0.82; st.inputs['To Max'].default_value = 1.18
    L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs[0]); L(nz.outputs['Fac'], st.inputs['Value'])
    m1 = nt.nodes.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs['Factor'].default_value = 1
    L(src, m1.inputs['A']); L(st.outputs['Result'], m1.inputs['B'])
    # light edges: where the surface is convex (AO, only local, inverted)
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.only_local = True; ao.inside = True; ao.samples = 8; ao.inputs['Distance'].default_value = 0.06
    edge = nt.nodes.new('ShaderNodeMapRange'); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.35
    edge.inputs['To Min'].default_value = 0.85; edge.inputs['To Max'].default_value = 0.0
    L(ao.outputs['AO'], edge.inputs['Value'])
    m2 = nt.nodes.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'SCREEN'
    m2.inputs['B'].default_value = (1, 0.93, 0.8, 1)
    L(edge.outputs['Result'], m2.inputs['Factor']); L(m1.outputs['Result'], m2.inputs['A'])
    # warm top, cool underside (world normal Z)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
    tz = nt.nodes.new('ShaderNodeMapRange'); tz.inputs['From Min'].default_value = -1; tz.inputs['From Max'].default_value = 1
    L(sep.outputs['Z'], tz.inputs['Value'])
    tint = nt.nodes.new('ShaderNodeValToRGB'); c = tint.color_ramp
    c.elements[0].color = (0.55, 0.6, 0.85, 1); c.elements[1].color = (1.15, 1.0, 0.82, 1)
    L(tz.outputs['Result'], tint.inputs[0])
    m3 = nt.nodes.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'; m3.inputs['Factor'].default_value = 1
    L(m2.outputs['Result'], m3.inputs['A']); L(tint.outputs[0], m3.inputs['B'])
    # worked steel, only where the colour is a grey (low saturation, not dark): hammer dents, scratches, worn patches
    hsv = nt.nodes.new('ShaderNodeSeparateColor'); hsv.mode = 'HSV'; L(src, hsv.inputs[0])
    sat = nt.nodes.new('ShaderNodeMapRange'); sat.inputs['From Min'].default_value = 0.38; sat.inputs['From Max'].default_value = 0.6
    sat.inputs['To Min'].default_value = 1; sat.inputs['To Max'].default_value = 0; L(hsv.outputs['Green'], sat.inputs['Value'])
    val = nt.nodes.new('ShaderNodeMapRange'); val.inputs['From Min'].default_value = 0.03; val.inputs['From Max'].default_value = 0.1
    L(hsv.outputs['Blue'], val.inputs['Value'])
    metal = nt.nodes.new('ShaderNodeMath'); metal.operation = 'MULTIPLY'; L(sat.outputs['Result'], metal.inputs[0]); L(val.outputs['Result'], metal.inputs[1])
    # hammer dents: voronoi cells, each a shallow dish with its own shade
    dm = nt.nodes.new('ShaderNodeMapping'); dm.inputs['Scale'].default_value = (4, 4, 4); L(tc.outputs['Object'], dm.inputs[0])
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'F1'; vo.inputs['Randomness'].default_value = 0.9; L(dm.outputs[0], vo.inputs['Vector'])
    vo2 = nt.nodes.new('ShaderNodeTexVoronoi'); vo2.feature = 'DISTANCE_TO_EDGE'; L(dm.outputs[0], vo2.inputs['Vector'])
    # scratches: thin stretched noise in two directions
    def scratches(rot, scale):
        sm = nt.nodes.new('ShaderNodeMapping'); sm.inputs['Rotation'].default_value = rot; sm.inputs['Scale'].default_value = scale
        L(tc.outputs['Object'], sm.inputs[0])
        sn = nt.nodes.new('ShaderNodeTexNoise'); sn.inputs['Scale'].default_value = 1; sn.inputs['Detail'].default_value = 2; L(sm.outputs[0], sn.inputs['Vector'])
        sr = nt.nodes.new('ShaderNodeMapRange'); sr.inputs['From Min'].default_value = 0.485; sr.inputs['From Max'].default_value = 0.5
        sr2 = nt.nodes.new('ShaderNodeMapRange'); sr2.inputs['From Min'].default_value = 0.515; sr2.inputs['From Max'].default_value = 0.5
        mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'
        L(sn.outputs['Fac'], sr.inputs['Value']); L(sn.outputs['Fac'], sr2.inputs['Value']); L(sr.outputs['Result'], mn.inputs[0]); L(sr2.outputs['Result'], mn.inputs[1])
        return mn.outputs[0]
    sa = scratches((0.3, 0.2, 0.7), (90, 1.6, 1.6)); sb = scratches((-0.4, 0.5, -0.6), (80, 1.4, 1.4))
    sc_ = nt.nodes.new('ShaderNodeMath'); sc_.operation = 'MAXIMUM'; L(sa, sc_.inputs[0]); L(sb, sc_.inputs[1])
    # worn patches: big soft noise, darker and warmer
    wm = nt.nodes.new('ShaderNodeTexNoise'); wm.inputs['Scale'].default_value = 1.6; wm.inputs['Detail'].default_value = 6; L(tc.outputs['Object'], wm.inputs['Vector'])
    wr = nt.nodes.new('ShaderNodeMapRange'); wr.inputs['From Min'].default_value = 0.45; wr.inputs['From Max'].default_value = 0.7; L(wm.outputs['Fac'], wr.inputs['Value'])
    t1 = nt.nodes.new('ShaderNodeMix'); t1.data_type = 'RGBA'; t1.blend_type = 'MULTIPLY'; t1.inputs['B'].default_value = (0.55, 0.48, 0.42, 1)
    L(wr.outputs['Result'], t1.inputs['Factor']); L(m3.outputs['Result'], t1.inputs['A'])
    # dents shade: darker in the middle of each cell, a light rim at its edge
    dsh = nt.nodes.new('ShaderNodeMapRange'); dsh.inputs['To Min'].default_value = 0.78; dsh.inputs['To Max'].default_value = 1.12
    L(vo.outputs['Color'], dsh.inputs['Value'])
    t2 = nt.nodes.new('ShaderNodeMix'); t2.data_type = 'RGBA'; t2.blend_type = 'MULTIPLY'; t2.inputs['Factor'].default_value = 1
    L(t1.outputs['Result'], t2.inputs['A']); L(dsh.outputs['Result'], t2.inputs['B'])
    t3 = nt.nodes.new('ShaderNodeMix'); t3.data_type = 'RGBA'; t3.blend_type = 'SCREEN'; t3.inputs['B'].default_value = (1, 0.97, 0.9, 1)
    sf = nt.nodes.new('ShaderNodeMath'); sf.operation = 'MULTIPLY'; sf.inputs[1].default_value = 0.6; L(sc_.outputs[0], sf.inputs[0])
    L(sf.outputs[0], t3.inputs['Factor']); L(t2.outputs['Result'], t3.inputs['A'])
    fin = nt.nodes.new('ShaderNodeMix'); fin.data_type = 'RGBA'
    L(metal.outputs[0], fin.inputs['Factor']); L(m3.outputs['Result'], fin.inputs['A']); L(t3.outputs['Result'], fin.inputs['B'])
    L(fin.outputs['Result'], base)
    # and the same dents and scratches in the surface, so the light catches them
    hb = nt.nodes.new('ShaderNodeMath'); hb.operation = 'ADD'; L(vo.outputs['Distance'], hb.inputs[0])
    sneg = nt.nodes.new('ShaderNodeMath'); sneg.operation = 'MULTIPLY'; sneg.inputs[1].default_value = -0.05; L(sc_.outputs[0], sneg.inputs[0]); L(sneg.outputs[0], hb.inputs[1])
    hm = nt.nodes.new('ShaderNodeMath'); hm.operation = 'MULTIPLY'; L(hb.outputs[0], hm.inputs[0]); L(metal.outputs[0], hm.inputs[1])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08; bump.inputs['Distance'].default_value = 0.04
    L(hm.outputs[0], bump.inputs['Height']); L(bump.outputs['Normal'], bsdf.inputs['Normal'])
    bsdf.inputs['Metallic'].default_value = 0.4; bsdf.inputs['Roughness'].default_value = 0.32
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = 0.7


def weapon(w, size, tilt, big=False, at=(0, 0, 0), turn=22, flip=False):
    """The weapon, its head up, its flat to the camera, `size` long, tilted `tilt` degrees (negative leans the head left)."""
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(WDIR, ((BIG if big else MODEL).get(w) or w) + '.glb'))
    new = [o for o in bpy.context.scene.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in meshes: o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for x in new:
        if x != o and x.name in bpy.data.objects: bpy.data.objects.remove(x)
    vs = [v.co.copy() for v in o.data.vertices]
    mn = Vector([min(v[i] for v in vs) for i in range(3)]); mx = Vector([max(v[i] for v in vs) for i in range(3)])
    dims = mx - mn; ctr = (mn + mx) / 2
    order = sorted(range(3), key=lambda i: -dims[i]); long, wide = order[0], order[1]
    # the head is the half along the long axis with the wider spread
    def spread(sel):
        pts = [v for v in vs if sel(v[long])]
        return max(v[wide] for v in pts) - min(v[wide] for v in pts) if pts else 0
    head_up = spread(lambda t: t > ctr[long]) >= spread(lambda t: t < ctr[long])
    if w == 'sword' or w == 'arrow': head_up = not head_up  # a sword's wide end is its hilt, an arrow's its fletching  # a sword's wide end is its hilt: the blade goes up
    if flip: head_up = not head_up
    axes = [Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))]
    zt = axes[long] * (1 if head_up else -1); xt = axes[wide]; yt = zt.cross(xt)
    M = Matrix((xt, yt, zt))  # rows: new X, Y, Z in old coordinates
    # spears and halberds are long and thin: drawn bigger, the butt run off the edge so the head stays in view
    grow = {'spear': 1.45, 'sword': 1.12}.get(w, 1.05)
    size *= grow
    k = size / dims[long]
    o.data.transform(Matrix.Translation(-ctr)); o.data.transform(M.to_4x4()); o.data.transform(Matrix.Scale(k, 4))
    o.data.update()
    o.rotation_mode = 'ZXY'  # spin about its own length first, then lean
    o.rotation_euler = (0, math.radians(tilt), math.radians(turn))
    t = math.radians(tilt); shift = size * (grow - 1) * 0.5
    o.location = (at[0] - math.sin(t) * shift, at[1], at[2] - math.cos(t) * shift)
    for m in o.data.materials:
        if m: paint(m)
    return o


def crescent(r, width, a0, a1, at, col_out, col_core, sx=1.0, sz=1.0, core=0.38):
    """A tapered slash: a coloured band with a hot white core along its outer edge. Angles in degrees, 0 = right."""
    for i, (w, col, dy, st) in enumerate([(width, col_out, 0.0, 1.6), (width * core, col_core, -0.05, 2.6)]):
        me = bpy.data.meshes.new('slash'); bm = bmesh.new(); n = 48; vo, vi = [], []
        for j in range(n + 1):
            t = j / n; a = math.radians(a0 + (a1 - a0) * t); ww = w * math.sin(math.pi * t) ** 0.7
            vo.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
            vi.append(bm.verts.new(((r - ww) * math.cos(a), 0, (r - ww) * math.sin(a))))
        for j in range(n): bm.faces.new((vo[j], vo[j + 1], vi[j + 1], vi[j]))
        bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new('slash', me)); o.location = (at[0], at[1] + dy, at[2]); o.scale = (sx, 1, sz)
        me.materials.append(glow_mat('slash', col, st))


def streak(x0, x1, z, w, col, y=-0.6):
    """A speed streak, fat at the front (x1) and thinning to a point behind."""
    me = bpy.data.meshes.new('streak'); bm = bmesh.new()
    a, b, c = bm.verts.new((x0, 0, z)), bm.verts.new((x1, 0, z + w / 2)), bm.verts.new((x1, 0, z - w / 2))
    d = bm.verts.new((x1 + w * 0.5, 0, z)); bm.faces.new((a, c, d, b)); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('streak', me)); o.location.y = y; me.materials.append(glow_mat('streak', col, 2.2))


def rush(tilt, at, side, back, length, w, col_out, col_core, y=0.6):
    """A speed streak trailing behind a weapon leaning `tilt` degrees, drawn like `crescent`'s slash (a coloured band
    with a hot white core), fat just behind the weapon and thinning to a point: `side` across it, `back` behind its centre `at` (x, z)."""
    t = math.radians(tilt); d = Vector((math.sin(t), 0, math.cos(t))); n = Vector((d.z, 0, -d.x)); o0 = Vector((at[0], 0, at[1]))
    for i, (ww, col, dy, st) in enumerate([(w, col_out, 0.0, 2.2), (w * 0.45, col_core, -0.05, 3.4)]):
        me = bpy.data.meshes.new('streak'); bm = bmesh.new(); k = 24; up, dn = [], []
        for j in range(k + 1):
            u = j / k; c = o0 + n * side - d * (back + length * u); half = ww / 2 * (1 - u) ** 0.8 * min(1.0, u * 6 + 0.35)
            up.append(bm.verts.new(c + n * half)); dn.append(bm.verts.new(c - n * half))
        for j in range(k): bm.faces.new((up[j], up[j + 1], dn[j + 1], dn[j]))
        bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new('streak', me)); o.location.y = y + dy; me.materials.append(glow_mat('streak', col, st))


def drop(x, z, k, y=-0.8):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=k, segments=16, ring_count=10, location=(x, y, z))
    o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:  # a teardrop: pinch the top to a point
        t = min(1.0, max(0.0, (v.co.z / k + 1) / 2))
        f = 1 - t ** 2.2 * 0.95; v.co.x *= f; v.co.y *= f; v.co.z *= 1.35 if v.co.z > 0 else 1
    bm.to_mesh(o.data); bm.free(); bpy.ops.object.shade_smooth()
    m = bpy.data.materials.new('blood'); nt, out = nodes(m)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = rgb('#c0101c'); b.inputs['Roughness'].default_value = 0.15
    b.inputs['Emission Color'].default_value = rgb('#6a0008'); b.inputs['Emission Strength'].default_value = 0.6
    nt.links.new(b.outputs[0], out.inputs[0]); o.data.materials.append(m)


def ring(r, z, col, strength, thick=0.06, flat=0.24, y=-0.2):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=64, minor_segments=8, location=(0, y, z))
    o = bpy.context.object; o.rotation_euler = (math.radians(90 * flat), 0, 0)
    o.data.materials.append(glow_mat('ring', col, strength))


def spikes(n, r0, r1, col, at=(0, 1.0, 0), w=0.16):
    """A burst: n tapered rays round a centre, behind the weapon."""
    me = bpy.data.meshes.new('burst'); bm = bmesh.new()
    for i in range(n):
        a = i / n * math.tau + 0.2; rr = r1 * (1 if i % 2 == 0 else 0.72); ca, sa = math.cos(a), math.sin(a)
        p0 = bm.verts.new((r0 * ca - w * sa, 0, r0 * sa + w * ca)); p1 = bm.verts.new((r0 * ca + w * sa, 0, r0 * sa - w * ca))
        p2 = bm.verts.new((rr * ca, 0, rr * sa)); bm.faces.new((p0, p1, p2))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('burst', me)); o.location = at; me.materials.append(glow_mat('burst', col, 2.0))


def light(name, loc, energy, col, size=1.5):
    d = bpy.data.lights.new(name, 'AREA'); d.energy = energy; d.color = col[:3]; d.size = size
    o = link(bpy.data.objects.new(name, d)); o.location = loc
    o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


def lights(rim):
    light('key', (-2.6, -3.2, 3.2), 520, (1, 0.9, 0.76), 2.2)
    light('rim', (2.6, 1.6, 1.8), 650, rim, 1.2)
    light('fill', (1.2, -4, -1.6), 70, (0.6, 0.72, 1), 3)


def plate():
    """Sunder Armour: a breastplate cracked through, shards flying (the same for every weapon)."""
    # a heater shield's outline: flat top, sides curving in to a point, bulged towards the camera
    out = []
    for i in range(25):
        t = i / 24; x = -1.05 + 2.1 * t; out.append((x, 1.05 + 0.08 * math.sin(math.pi * t)))
    for i in range(1, 25):
        t = i / 24; a = math.pi * t
        out.append((1.05 * math.cos(a * 0.5) ** 0.45, 1.05 - 2.45 * math.sin(a * 0.5) ** 2.2))
    out += [(-x, z) for x, z in reversed(out[25:-1])][:-1]
    me = bpy.data.meshes.new('shield'); bm = bmesh.new()
    vs = [bm.verts.new((x, 0.28 * x * x, z)) for x, z in out]
    # a fan from a centre pushed towards the camera, so the face bulges
    c = bm.verts.new((0, -0.22, 0.1))
    for i in range(len(vs)): bm.faces.new((c, vs[i], vs[(i + 1) % len(vs)]))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new('shield', me)); o.location = (0, 0.5, 0.12); o.scale = (0.82, 1, 0.8)
    mod = o.modifiers.new('s', 'SOLIDIFY'); mod.thickness = 0.12
    bev = o.modifiers.new('b', 'BEVEL'); bev.width = 0.04; bev.segments = 2
    o.rotation_euler = (0, math.radians(-8), math.radians(-6))
    m = bpy.data.materials.new('steel'); nt, out = nodes(m)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = rgb('#6c7888')
    nt.links.new(b.outputs[0], out.inputs[0]); o.data.materials.append(m); paint(m)
    b.inputs['Metallic'].default_value = 0.0; b.inputs['Roughness'].default_value = 0.5
    for poly in o.data.polygons: poly.use_smooth = True
    b.inputs['Base Color'].default_value = rgb('#8c98a8')
    # the crack: a jagged dark line with a hot glow in it
    pts = [(x * 0.78, z * 0.9 + 0.1) for x, z in [(-1.0, 0.55), (-0.55, 0.22), (-0.35, 0.4), (0.02, -0.05), (0.3, 0.12), (0.55, -0.38), (1.0, -0.25)]]
    for i in range(1, len(pts)):
        (x0, z0), (x1, z1) = pts[i - 1], pts[i]
        for w, col, st, dy in [(0.12, rgb('#ffb070'), 3.0, -0.02), (0.05, rgb('#140a06'), 0.0, -0.06)]:
            me = bpy.data.meshes.new('crack'); bm = bmesh.new(); nx, nz = -(z1 - z0), (x1 - x0); l = math.hypot(nx, nz); nx, nz = nx / l * w / 2, nz / l * w / 2
            vv = [bm.verts.new((x0 + nx, 0, z0 + nz)), bm.verts.new((x1 + nx, 0, z1 + nz)), bm.verts.new((x1 - nx, 0, z1 - nz)), bm.verts.new((x0 - nx, 0, z0 - nz))]
            bm.faces.new(vv); bm.to_mesh(me); bm.free()
            c = link(bpy.data.objects.new('crack', me)); c.location = (0, -0.05 + dy, 0)
            me.materials.append(glow_mat('crack', col, st) if st else glow_mat('dark', col, 1.0))
    for x, z, k, r in [(1.2, 0.7, 0.2, 20), (1.45, 0.25, 0.14, 50), (-1.25, -0.55, 0.12, 80)]:
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=k, depth=k * 0.4, location=(x, -0.3, z), rotation=(math.radians(90), math.radians(r), 0))
        bpy.context.object.data.materials.append(m)


MOVES = {
    # id: backdrop hot, mid, rim light, build
    'heroic': ('#d8452a', '#4a0c08', '#ff6a3a', lambda w: (
        weapon(w, 3.3, -42, at=(0.15, 0, -0.1)),
        crescent(1.75, 0.42, -20, 150, (-0.15, 0.6, -0.2), rgb('#ff3010'), rgb('#fff0d0')))),
    'charge': ('#e0a83a', '#4a2a06', '#ffd070', lambda w: (  # (at Cleave's angle, rushing along it: Steve 2026-12-19)
        weapon(w, 3.0, 35, at=(0.3, 0, 0.25)),
        [rush(35, (0.3, 0.25), side, back, 2.2 + extra, wd, rgb('#ffa020'), rgb('#fff4c8')) for side, back, extra, wd in
         [(0.0, 1.0, 0.6, 0.5), (-0.62, 0.45, 0.3, 0.42), (0.62, 0.45, 0.3, 0.42), (-1.2, 0.8, -0.3, 0.28), (1.2, 0.8, -0.3, 0.28)]])),
    'cleave': ('#56b83e', '#0e300a', '#c8ff80', lambda w: (
        weapon(w, 3.0, 35, at=(0.3, 0, 0.25)),
        crescent(1.85, 0.5, 195, 345, (0, 0.6, 0.55), rgb('#40d020'), rgb('#f0ffd0'), sz=0.6))),
    'rend': ('#b02434', '#2e060c', '#ff5060', lambda w: (
        weapon(w, 3.3 if w == 'spear' else 3.0, -45, at=(-0.25, 0, 0.3)),
        drop(0.8, -0.5, 0.27), drop(1.2, -1.0, 0.2), drop(0.4, -1.1, 0.17))),
    'sunder': ('#5a6a88', '#10141e', '#c0d8ff', lambda w: plate()),
    'thunderclap': ('#3c82d8', '#081c40', '#90c8ff', lambda w: (
        weapon(w, 2.7, -18, at=(0.1, 0, 0.35), turn=30),
        ring(0.85, -0.85, rgb('#e0f4ff'), 3.0), ring(1.4, -0.95, rgb('#80c0ff'), 1.8, thick=0.045))),
    'overpower': ('#ec8a2a', '#3e1804', '#ffd080', lambda w: (
        spikes(12, 0.55, 1.9, rgb('#fff0b0')),
        weapon(w, 3.4, -20, big=True))),
    'execute': ('#8a1420', '#1c0206', '#ff4040', lambda w: (
        weapon(w, 3.4, -32, big=True, at=(0.1, 0, 0)),
        crescent(1.6, 0.4, 120, -40, (0.25, 0.6, -0.1), rgb('#e01818'), rgb('#ffc0a0')))),
}


# ---- The other classes: one icon a move (the Hunter's bow and arrows, the Mage's spells, the Rogue's daggers) ----

def star(x, z, r, col, strength=3.0, y=-0.9):
    """A four-pointed twinkle."""
    me = bpy.data.meshes.new('star'); bm = bmesh.new(); c = bm.verts.new((0, 0, 0)); pts = []
    for i in range(8):
        a = i / 8 * math.tau; rr = r if i % 2 == 0 else r * 0.22
        pts.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    for i in range(8): bm.faces.new((c, pts[i], pts[(i + 1) % 8]))
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('star', me)); o.location = (x, y, z)
    me.materials.append(glow_mat('star', col, strength))


def fire_mat(name='fire', hot=3.5):
    """Painted flame: noise through a ramp from white-yellow to orange to deep red, glowing."""
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 6
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'FLOAT'; mx.inputs['Factor'].default_value = 0.45
    L(tc.outputs['Object'], nz.inputs['Vector']); L(lw.outputs['Facing'], mx.inputs['A']); L(nz.outputs['Fac'], mx.inputs['B'])
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].position = 0.15; c.elements[0].color = rgb('#fff6c0'); c.elements[1].position = 0.75; c.elements[1].color = rgb('#a01004')
    e = c.elements.new(0.42); e.color = rgb('#ff8a18')
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = hot
    L(mx.outputs['Result'], rp.inputs[0]); L(rp.outputs[0], em.inputs['Color']); L(em.outputs[0], out.inputs[0]); return m


def ice_mat(name='ice', tint='#9ae4ff'):
    """Painted ice: pale glowing core, deep blue at the grazing edges, a little gloss."""
    m = bpy.data.materials.new(name); nt, out = nodes(m); L = nt.links.new
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    rp = nt.nodes.new('ShaderNodeValToRGB'); c = rp.color_ramp
    c.elements[0].color = rgb('#f4fcff'); c.elements[1].color = rgb('#1a5ab0'); e = c.elements.new(0.45); e.color = rgb(tint)
    L(lw.outputs['Facing'], rp.inputs[0])
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = 0.12
    L(rp.outputs[0], b.inputs['Base Color']); L(rp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 0.9
    L(b.outputs[0], out.inputs[0]); return m


def solid(name, col, rough=0.5, glow=0.0):
    m = bpy.data.materials.new(name); nt, out = nodes(m)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = col; b.inputs['Emission Strength'].default_value = glow
    nt.links.new(b.outputs[0], out.inputs[0]); paint(m); return m


def ball(x, z, r, mat, y=-0.3):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=32, ring_count=16, location=(x, y, z)); o = bpy.context.object
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o


def comet(x, z, r, ang, length, mat, y=-0.3):
    """A ball with a tapering tail streaming behind it (ang: the way it flies, degrees, 0 = right)."""
    a = math.radians(ang); dx, dz = math.cos(a), math.sin(a)
    o = ball(x, z, r, mat, y)
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r * 0.95, radius2=0.0, depth=length, location=(x - dx * length / 2, y + 0.05, z - dz * length / 2))
    t = bpy.context.object; t.rotation_euler = (0, math.atan2(dx, dz) + math.pi, 0); bpy.ops.object.shade_smooth(); t.data.materials.append(mat)
    return o


def crystal(x, z, length, width, ang, mat, y=-0.2):
    """An ice shard: a long six-sided double point (ang: the way its point faces, degrees, 0 = right)."""
    me = bpy.data.meshes.new('shard'); bm = bmesh.new()
    tip = bm.verts.new((0, 0, length * 0.62)); butt = bm.verts.new((0, 0, -length * 0.38)); ring = []
    for i in range(6):
        t = i / 6 * math.tau; ring.append(bm.verts.new((width * math.cos(t), width * 0.7 * math.sin(t), length * 0.12)))
    for i in range(6): bm.faces.new((tip, ring[i], ring[(i + 1) % 6])); bm.faces.new((butt, ring[(i + 1) % 6], ring[i]))
    bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new('shard', me)); o.location = (x, y, z)
    o.rotation_euler = (0, math.radians(90 - ang), 0); me.materials.append(mat); return o


def flame(x, z, h, w, lean, mat, y=-0.1):
    """A tongue of flame: a cone bent over at the top."""
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=w, radius2=0, depth=h, location=(0, 0, 0)); o = bpy.context.object
    bm = bmesh.new(); bm.from_mesh(o.data)
    for v in bm.verts:
        t = (v.co.z + h / 2) / h; v.co.x += lean * t * t; v.co.x *= 1 + 0.4 * math.sin(t * math.pi) if v.co.z < h / 2 - 1e-4 else 1
    bm.to_mesh(o.data); bm.free(); o.location = (x, y, z + h / 2); bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o


def coil(r, z, turns, col, strength=2.2, thick=0.07, y=-0.3, rise=0.0):
    """A glowing spiral (a vortex seen from the front)."""
    cu = bpy.data.curves.new('coil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = thick; sp = cu.splines.new('POLY'); n = int(turns * 48)
    sp.points.add(n - 1)
    for i in range(n):
        t = i / (n - 1); a = t * turns * math.tau; rr = r * (0.12 + 0.88 * t)
        sp.points[i].co = (rr * math.cos(a), 0, rr * math.sin(a) + rise * t, 1)
    o = link(bpy.data.objects.new('coil', cu)); o.location = (0, y, z); cu.materials.append(glow_mat('coil', col, strength)); return o


def paw(x, z, k, mat, y=-0.2):
    ball(x, z - 0.15 * k, 0.55 * k, mat, y).scale = (1.1, 0.6, 0.85)
    for dx, dz in [(-0.62, 0.45), (-0.24, 0.82), (0.24, 0.82), (0.62, 0.45)]:
        ball(x + dx * k, z + dz * k, 0.24 * k, mat, y).scale = (0.85, 0.6, 1.1)


def reticle(r, col):
    ring(r, 0, col, 3.0, thick=0.06, flat=1.0, y=-0.4); ring(r * 0.45, 0, col, 2.0, thick=0.04, flat=1.0, y=-0.4)
    for i in range(4):
        a = i / 4 * math.tau
        bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.12, depth=0.5, location=(math.cos(a) * r * 1.25, -0.45, math.sin(a) * r * 1.25))
        o = bpy.context.object; o.rotation_euler = (0, math.atan2(-math.cos(a), -math.sin(a)), 0); o.data.materials.append(glow_mat('tick', col, 3.0))


def wand(size, tilt, at=(0, 0, 0)):
    """A wand: a dark wooden rod banded in gold with a glowing violet gem at its tip."""
    wood = solid('wood', rgb('#5a3418'), 0.6); gold = solid('gold', rgb('#d8a840'), 0.3)
    t = math.radians(tilt); d = Vector((math.sin(t), 0, math.cos(t)))
    def seg(a0, a1, r, m):
        p = Vector(at) + d * ((a0 + a1) / 2 * size)
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=(a1 - a0) * size, location=p); o = bpy.context.object
        o.rotation_euler = (0, t, 0); o.data.materials.append(m)
    seg(-0.5, 0.35, 0.07, wood); seg(-0.5, -0.4, 0.095, gold); seg(0.0, 0.06, 0.09, gold); seg(0.33, 0.4, 0.11, gold)
    g = Vector(at) + d * (0.5 * size)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.22, location=g); gm = bpy.context.object
    gm.scale = (0.8, 0.8, 1.2); gm.rotation_euler = (0, t, 0); gm.data.materials.append(solid('gem', rgb('#b060ff'), 0.1, 2.5))
    return g


GAME_ICONS_TS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'src', 'ui', 'gameIcons.ts')


def glyph(key, size, mat, at=(0, 0, 0), depth=0.16, tilt=0.0, turn=-12):
    """A game-icons symbol (the one the button used to show; CC BY, credited) raised into a painted relief: its outline
    extruded and bevelled, standing facing the camera, `size` across its longest side."""
    import re, tempfile, addon_utils
    addon_utils.enable('io_curve_svg')
    m = re.search(r"""['"]?""" + re.escape(key) + r"""['"]?: '([^']+)'""", open(GAME_ICONS_TS).read())
    svg = os.path.join(tempfile.gettempdir(), f'glyph_{key}.svg')
    open(svg, 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512"><path d="{m.group(1)}"/></svg>')
    before = set(bpy.context.scene.objects)
    bpy.ops.import_curve.svg(filepath=svg)
    new = [o for o in bpy.context.scene.objects if o not in before and o.type == 'CURVE']
    bpy.ops.object.select_all(action='DESELECT')
    for o in new: o.select_set(True)
    bpy.context.view_layer.objects.active = new[0]
    if len(new) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    for c in list(bpy.data.collections):
        if o.name in c.objects and c != bpy.context.scene.collection: c.objects.unlink(o); bpy.context.scene.collection.objects.link(o)
    o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    cu = o.data; cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    vs = [p.co for sp in cu.splines for p in sp.bezier_points] + [p.co for sp in cu.splines for p in sp.points]
    mn = Vector((min(v[0] for v in vs), min(v[1] for v in vs))); mx = Vector((max(v[0] for v in vs), max(v[1] for v in vs)))
    k = size / max(mx.x - mn.x, mx.y - mn.y); cx, cy = (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    o.data.transform(Matrix.Translation((-cx, -cy, 0))); o.data.transform(Matrix.Scale(k, 4))
    for sp in cu.splines:  # the importer sets each point's radius from its scale, which would swell the bevel
        for pt in list(sp.bezier_points) + list(sp.points): pt.radius = 1.0
    cu.extrude = depth / 2; cu.bevel_depth = depth * 0.18; cu.bevel_resolution = 2
    o.data.materials.clear(); o.data.materials.append(mat)
    # The curve's own bevel can throw a sharp cusp's corner metres out (a hairline across the whole icon): bevelled
    # as a mesh instead, with the overlap clamped.
    cu.bevel_depth = 0
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.view_layer.objects.active
    bv = o.modifiers.new('bevel', 'BEVEL'); bv.width = depth * 0.18; bv.segments = 2; bv.limit_method = 'ANGLE'; bv.use_clamp_overlap = True
    o.rotation_mode = 'ZXY'; o.rotation_euler = (math.radians(90), math.radians(tilt), math.radians(turn)); o.location = at
    return o


HUNTER_ARROW = 'arrow'
CLASS_MOVES = {
    # The Hunter: her bow and arrows
    'arcane': ('#7a4ad8', '#1a0c3a', '#c090ff', lambda: (
        star(0, 0, 1.25, rgb('#f4e8ff'), 3.2, y=-0.3), ring(0.95, 0, rgb('#b070ff'), 2.6, thick=0.06, flat=1.0, y=0.1),
        [star(x, z, r, rgb('#e0c8ff')) for x, z, r in [(-1.0, 0.95, 0.28), (1.05, 0.85, 0.2), (1.0, -0.9, 0.26), (-0.95, -0.95, 0.18)]])),
    'concussive': ('#2a8ac8', '#061a30', '#c8f4ff', lambda: (
        coil(1.85, 0, 3.0, rgb('#d8f8ff'), 2.6, 0.11, y=0.0), ball(0, 0, 0.16, glow_mat('eye', rgb('#ffffff'), 3.0), y=-0.1))),
    'multishot': ('#3aa86a', '#0a2a16', '#a0ffc0', lambda: [
        weapon(HUNTER_ARROW, 2.6, -45 + d, at=(0.25 + dx, 0, -0.1 + dz), turn=10) for d, dx, dz in [(-22, -0.5, -0.25), (0, 0, 0), (22, 0.25, -0.55)]]),
    'sting': ('#6aa82a', '#142806', '#c0ff70', lambda: (
        glyph('ab_sting', 2.8, solid('chitin', rgb('#b8822e'), 0.35)), drop(-0.95, 0.85, 0.2), tint_drops('#58d020'))),
    'mark': ('#d8a02a', '#3a2404', '#ffe090', lambda: reticle(1.05, rgb('#ffe8a0'))),
    'pet': ('#c8843a', '#2e1606', '#ffc890', lambda: paw(0, -0.05, 1.45, solid('pawpad', rgb('#4a2c1a'), 0.6))),
    'trap': ('#6ad8f0', '#082838', '#c0f4ff', lambda: glyph('ab_trap', 2.8, ice_mat(), depth=0.22)),
    'pierce': ('#2a8ad8', '#08183a', '#90c8ff', lambda: (
        ring(0.75, 0.05, rgb('#c0e4ff'), 2.4, thick=0.08, flat=0.85, y=0.2), weapon(HUNTER_ARROW, 3.4, -60, turn=10),
        [streak(-2.2, -0.3, z, 0.08, rgb('#d8f0ff'), y=-0.2) for z in []])),
    'rapidfire': ('#e0d040', '#3a3006', '#fff0a0', lambda: (
        [weapon(HUNTER_ARROW, 2.4, -90, at=(-0.3 + dx, 0, z), turn=10) for z, dx in [(0.6, 0.2), (0.0, -0.2), (-0.6, 0.2)]],
        [streak(2.1, 0.95 + dx, z, 0.1, rgb('#fff6c0')) for z, dx in [(0.6, 0.2), (0.0, -0.2), (-0.6, 0.2)]])),
    'killshot': ('#d83a3a', '#3a0808', '#ff8080', lambda: (
        crescent(1.75, 0.36, -20, 150, (-0.05, 0.8, -0.05), rgb('#ff2a1a'), rgb('#ffe0c0')), glyph('skull', 2.3, solid('bone', rgb('#e8dcc0'), 0.5)))),
    # The Mage: fire orange and red, frost icy blue, arcane violet
    'fireblast': ('#ff8a2a', '#3e1004', '#ffc070', lambda: (spikes(14, 0.5, 1.9, rgb('#ffd890'), at=(0, 1.0, 0), w=0.2), ball(0, 0, 0.75, fire_mat()))),
    'frostbolt': ('#7ad0ff', '#08204a', '#c0ecff', lambda: (
        comet(0.45, 0.35, 0.62, 40, 2.4, ice_mat()), [star(x, z, r, rgb('#e8f8ff')) for x, z, r in [(-0.9, 0.6, 0.18), (0.2, -1.0, 0.22), (1.1, -0.4, 0.14)]])),
    'missiles': ('#c07aff', '#220840', '#e0b0ff', lambda: [  # three bolts fanned out from one point, each to its own mob (Steve)
        comet(-0.95 + math.cos(math.radians(a)) * 1.95, -0.95 + math.sin(math.radians(a)) * 1.95, 0.27, a, 0.95, solid('arc', rgb('#9a40ff'), 0.2, 1.6))
        for a in (8, 45, 82)]),
    'ignite': ('#ff5a1a', '#360802', '#ffa060', lambda: [
        flame(x, -1.2, h, w, lean, fire_mat()) for x, h, w, lean in [(0, 2.3, 0.55, -0.25), (-0.65, 1.5, 0.4, 0.3), (0.65, 1.7, 0.42, -0.4), (-1.1, 0.9, 0.28, 0.25), (1.05, 1.0, 0.3, -0.3)]]),
    'weakness': ('#d070ff', '#240438', '#e8a0ff', lambda: glyph('ab_weakness', 2.6, solid('arcsteel', rgb('#9a80c8'), 0.3, 0.15))),
    'wandspec': ('#b08aff', '#1a0a3a', '#d8c0ff', lambda: (
        wand(3.0, 35), [star(x, z, r, rgb('#f0e0ff')) for x, z, r in [(1.25, 1.35, 0.32), (0.5, 1.05, 0.16), (1.35, 0.55, 0.14)]])),
    'nova': ('#a8ecff', '#082a40', '#e0f8ff', lambda: (
        [crystal(math.cos(a) * 1.05, math.sin(a) * 0.38 - 0.35, 1.0, 0.16, 90 + math.degrees(math.cos(a)) * -0.4, ice_mat()) for a in [i / 9 * math.tau + 0.2 for i in range(9)]],
        ring(1.2, -0.4, rgb('#e0f8ff'), 3.0, thick=0.07, flat=0.28), ball(0, -0.1, 0.35, solid('core', rgb('#d8f8ff'), 0.1, 3.0)))),
    'icelance': ('#9ae4ff', '#06244a', '#d8f4ff', lambda: (
        crystal(0.1, 0.1, 3.6, 0.24, 45, ice_mat()), [streak(-2.0, -0.6, z, 0.07, rgb('#e8f8ff'), y=0.3) for z in []],
        [star(x, z, r, rgb('#f0fcff')) for x, z, r in [(1.25, 1.25, 0.3), (-1.0, -0.5, 0.16)]])),
    'pyroblast': ('#ff4a2a', '#400602', '#ffa060', lambda: comet(0.4, 0.35, 0.95, 40, 2.6, fire_mat(hot=4.0))),
    # The Rogue: her daggers
    'cheapshot': ('#f0c86a', '#3a2806', '#ffe8a0', lambda: (
        glyph('ab_cheapshot', 2.5, solid('fist', rgb('#d89a6a'), 0.55), at=(0.1, 0, -0.15)),
        [star(x, z, r, rgb('#fff0b0')) for x, z, r in [(-0.95, 1.0, 0.34), (0.0, 1.3, 0.24), (-1.3, 0.3, 0.22), (0.9, 1.1, 0.18)]])),
    'sinister': ('#c8c8dc', '#1a1c28', '#ffffff', lambda: (
        weapon('aw_dagger', 2.9, -42, at=(0.15, 0, -0.1)), crescent(1.55, 0.36, -20, 150, (-0.15, 0.6, -0.2), rgb('#c0c8e0'), rgb('#ffffff')))),
    'bladeflurry': ('#e0e070', '#2a2a06', '#ffffa0', lambda: (
        weapon('aw_dagger', 2.6, -35, at=(-0.35, 0, 0)), weapon('aw_dagger', 2.6, 35, at=(0.35, 0, 0)),
        crescent(1.75, 0.3, 200, 330, (0, 0.6, 0.35), rgb('#f0f060'), rgb('#ffffe0'), sz=0.6),
        crescent(1.75, 0.3, 20, 150, (0, 0.6, -0.35), rgb('#f0f060'), rgb('#ffffe0'), sz=0.6))),
    'garrote': ('#8a1c24', '#200406', '#ff7070', lambda: (
        glyph('ab_garrote', 2.6, solid('wound', rgb('#ff4a4a'), 0.25, 0.5)), [drop(x, z, k) for x, z, k in [(0.95, -1.05, 0.18), (-0.9, -1.15, 0.15)]])),
    'expose': ('#c88a4a', '#2a1404', '#ffc890', lambda: plate()),
    'riposte': ('#f0e0a0', '#2a2410', '#fff4c8', lambda: (
        spikes(10, 0.25, 0.9, rgb('#fff6d0'), at=(0, -0.1, 0.25), w=0.1),
        weapon('aw_dagger', 2.6, -40, at=(-0.1, 0, 0)), weapon('aw_dagger', 2.6, 50, at=(0.1, 0, 0), turn=-20))),
    'fanofknives': ('#9ad8c0', '#08261e', '#c8fff0', lambda: [
        weapon('aw_dagger', 1.7, a, at=(math.sin(math.radians(a)) * 0.75, 0, math.cos(math.radians(a)) * 0.75 - 0.45)) for a in (-70, -35, 0, 35, 70)]),
    'eviscerate': ('#ff4a4a', '#3a0606', '#ff8080', lambda: (
        weapon('aw_dagger', 3.0, -38, at=(0.1, 0, 0.05)), crescent(1.6, 0.4, 120, -40, (0.25, 0.6, -0.1), rgb('#e01818'), rgb('#ffc0a0')),
        [drop(x, z, k) for x, z, k in [(-0.75, -0.75, 0.2), (-1.1, -1.15, 0.15)]])),
    # The Priest: holy gold and shadow violet
    'mindblast': ('#b070ff', '#1e0838', '#e0b0ff', lambda: (
        glyph('ab_mindblast', 2.7, solid('psyche', rgb('#c890ff'), 0.3, 1.2)), [star(x, z, r, rgb('#f0e0ff')) for x, z, r in [(-1.1, 1.0, 0.26), (1.1, -0.9, 0.2)]])),
    'mindflay': ('#8a5ad8', '#160830', '#d0b0ff', lambda: (
        coil(1.8, 0, 3.0, rgb('#c8a0ff'), 2.6, 0.1, y=0.0), ball(0, 0, 0.2, glow_mat('eye', rgb('#f0e0ff'), 3.0), y=-0.1))),
    'holynova': ('#ffe070', '#3a2806', '#fff4c0', lambda: (
        spikes(16, 0.5, 1.95, rgb('#fff0a0'), at=(0, 1.0, 0), w=0.16), ball(0, 0, 0.62, solid('light', rgb('#fff6d0'), 0.2, 3.0)),
        ring(1.25, 0, rgb('#fff0a0'), 2.6, thick=0.06, flat=1.0, y=0.1))),
    'swpain': ('#9a4ae0', '#160428', '#d090ff', lambda: (
        glyph('ab_swpain', 2.7, solid('shade', rgb('#5a2a8a'), 0.4, 0.5)), [drop(x, z, k) for x, z, k in [(1.0, -1.0, 0.18), (-0.95, -1.1, 0.15)]], tint_drops('#a050ff'))),
    'weaving': ('#7a3ac8', '#120424', '#c080ff', lambda: (
        coil(1.6, 0, 2.5, rgb('#9a50e0'), 2.2, 0.09, y=0.0), coil(1.1, 0, 2.0, rgb('#e0b0ff'), 2.0, 0.05, y=-0.2))),
    'pwshield': ('#fff0a0', '#3a3010', '#fffbe0', lambda: (
        glyph('ab_pwshield', 2.8, solid('holyshield', rgb('#f0d070'), 0.25, 0.6)), ring(1.5, 0, rgb('#fff4c0'), 2.4, thick=0.05, flat=1.0, y=0.2))),
    'psychicscream': ('#d08aff', '#26083e', '#f0d0ff', lambda: (
        glyph('ab_psychicscream', 2.4, solid('pale', rgb('#d8c8f0'), 0.45, 0.3)),
        [ring(r, 0, rgb('#e0a0ff'), 2.2, thick=0.045, flat=1.0, y=0.25) for r in (1.35, 1.65, 1.95)])),
    'smite': ('#ffe890', '#3a2c08', '#fffbe0', lambda: (
        glyph('ab_smite', 2.9, solid('beam', rgb('#ffe890'), 0.2, 2.2)), [star(x, z, r, rgb('#ffffff')) for x, z, r in [(-1.0, -1.0, 0.3), (1.05, -0.95, 0.22)]])),
    'holyfire': ('#ffa040', '#401604', '#fff0b0', lambda: (
        spikes(12, 0.4, 1.8, rgb('#fff0a0'), at=(0, 1.0, 0.1), w=0.14),
        [flame(x, -1.2, h, w, lean, fire_mat(hot=4.0)) for x, h, w, lean in [(0, 2.4, 0.6, -0.2), (-0.7, 1.5, 0.42, 0.3), (0.7, 1.6, 0.42, -0.35)]])),
    # The Warlock: fel green, shadow and hellfire
    'shadowbolt': ('#a060ff', '#1a0632', '#d8b0ff', lambda: (
        comet(0.45, 0.35, 0.7, 40, 2.5, solid('void', rgb('#7020c0'), 0.2, 2.0)), [star(x, z, r, rgb('#e0c0ff')) for x, z, r in [(-0.9, 0.7, 0.18), (0.2, -1.0, 0.2)]])),
    'deathcoil': ('#70d040', '#0e2604', '#c0ff90', lambda: (
        coil(1.7, 0, 2.6, rgb('#90ff60'), 2.4, 0.08, y=0.15), glyph('ab_deathcoil', 1.8, solid('bone', rgb('#d8e0c0'), 0.5, 0.2)))),
    'rainoffire': ('#ff7a2a', '#401004', '#ffc070', lambda: [
        comet(x, z, 0.32, -65, 1.3, fire_mat()) for x, z in [(-0.9, 1.0), (0.2, 1.3), (1.1, 0.6), (-0.3, -0.2), (0.8, -0.8)]]),
    'corruption': ('#8ad040', '#162604', '#c8ff80', lambda: (
        glyph('ab_corruption', 2.7, solid('rot', rgb('#7a9a40'), 0.45, 0.2)), [drop(x, z, k) for x, z, k in [(1.0, -1.05, 0.18), (-1.0, -1.1, 0.15)]], tint_drops('#70e030'))),
    'shadowvuln': ('#c050ff', '#24043a', '#e8a0ff', lambda: glyph('ab_shadowvuln', 2.8, solid('evil', rgb('#b060e0'), 0.3, 1.0))),
    'demon': ('#e05a3a', '#360806', '#ffa080', lambda: (
        glyph('ab_demon', 2.8, solid('impskin', rgb('#c84a2a'), 0.5, 0.15)), spikes(10, 1.3, 1.9, rgb('#ff8040'), at=(0, 1.0, 0), w=0.12))),
    'howl': ('#b08ad8', '#1c0e2e', '#e0c8ff', lambda: (
        glyph('ab_howl', 2.6, solid('wraith', rgb('#c8b8e0'), 0.5, 0.4)), [ring(r, 0, rgb('#c090ff'), 2.0, thick=0.045, flat=1.0, y=0.25) for r in (1.45, 1.8)])),
    'shadowburn': ('#d050ff', '#260038', '#f0a0ff', lambda: (
        glyph('ab_shadowburn', 2.7, solid('shadowskull', rgb('#d8a0ff'), 0.35, 1.2)), spikes(10, 1.3, 1.9, rgb('#c060ff'), at=(0, 1.0, 0), w=0.12))),
    'drainsoul': ('#9a7aff', '#120838', '#d0c0ff', lambda: (
        glyph('ab_drainsoul', 2.7, solid('vessel', rgb('#c8b8ff'), 0.3, 1.4)), [star(x, z, r, rgb('#f0e8ff')) for x, z, r in [(-1.1, 1.0, 0.26), (1.1, 1.05, 0.2), (1.0, -1.0, 0.18)]])),
    # The Shaman: storm, frost, flame and earth
    'lightningbolt': ('#7ab0ff', '#081848', '#e0f0ff', lambda: (
        glyph('ab_lightningbolt', 2.9, solid('bolt', rgb('#d8ecff'), 0.2, 3.0)), [star(x, z, r, rgb('#ffffff')) for x, z, r in [(-1.1, 1.0, 0.24), (1.0, -1.0, 0.2)]])),
    'frostshock': ('#8ae4ff', '#06264a', '#d8f8ff', lambda: (glyph('ab_frostshock', 2.6, ice_mat(), depth=0.22), ring(1.45, 0, rgb('#d8f8ff'), 2.4, thick=0.05, flat=1.0, y=0.2))),
    'chainlightning': ('#a0c8ff', '#0c1c48', '#f0f8ff', lambda: glyph('ab_chainlightning', 2.9, solid('chain', rgb('#e0f0ff'), 0.2, 2.6))),
    'flameshock': ('#ff6a1a', '#360802', '#ffb070', lambda: (
        [flame(x, -1.2, h, w, lean, fire_mat()) for x, h, w, lean in [(0, 2.2, 0.55, -0.2), (-0.7, 1.4, 0.4, 0.3), (0.7, 1.5, 0.4, -0.35)]],
        ring(1.4, -1.2, rgb('#ffb060'), 2.6, thick=0.07, flat=0.28))),
    'stormstrike': ('#90b8ff', '#0a183a', '#e0ecff', lambda: glyph('ab_stormstrike', 2.8, solid('storm', rgb('#c8dcff'), 0.25, 2.0))),
    'searing': ('#ff9a3a', '#3a1404', '#ffd090', lambda: (
        glyph('ab_searing', 2.4, solid('totemwood', rgb('#8a5a30'), 0.6), at=(0, 0, -0.25)), flame(0, 0.75, 0.9, 0.3, 0.0, fire_mat(), y=-0.3))),
    'earthbind': ('#c8a060', '#2a1a06', '#f0d8a0', lambda: (
        glyph('ab_earthbind', 2.6, solid('earthwood', rgb('#7a6040'), 0.6), at=(0, 0, 0.15)), ring(1.4, -1.1, rgb('#e0c080'), 2.4, thick=0.07, flat=0.28))),
    'earthshock': ('#b08a50', '#261806', '#f0d8a0', lambda: (
        glyph('ab_earthshock', 2.8, solid('stone', rgb('#a08868'), 0.7, 0.1)), [star(x, z, r, rgb('#ffe8b0')) for x, z, r in [(-1.0, 1.05, 0.22), (1.1, 0.9, 0.18)]])),
    'elemastery': ('#60a0ff', '#081a44', '#d0e8ff', lambda: (
        glyph('ab_elemastery', 2.8, solid('tempest', rgb('#b0d0ff'), 0.25, 1.6)), spikes(12, 1.35, 1.95, rgb('#c0e0ff'), at=(0, 1.0, 0), w=0.1))),
    # The Paladin: holy gold and white, his mace
    'judgement': ('#ffe080', '#3a2806', '#fff4c0', lambda: (
        spikes(14, 0.5, 1.9, rgb('#fff0a0'), at=(0, 1.0, 0), w=0.16), weapon('fw_hammer_a', 2.8, -30, at=(0.1, 0, -0.1)))),
    'hammerjustice': ('#f0d070', '#362604', '#fff0b0', lambda: (
        weapon('fw_hammer_a', 2.6, -55, at=(0.25, 0, 0.1)), [streak(-0.4, -2.2, z, 0.08, rgb('#fff0b0')) for z in (-0.35, 0.05, 0.45)],
        [star(x, z, r, rgb('#ffffff')) for x, z, r in [(1.2, 1.1, 0.3), (0.7, 1.45, 0.16)]])),
    'sealcommand': ('#ffd060', '#3a2204', '#fff0b0', lambda: (
        weapon('fw_hammer_a', 2.9, -40, at=(0.15, 0, -0.1)), crescent(1.6, 0.36, -20, 150, (-0.15, 0.6, -0.2), rgb('#ffc030'), rgb('#fff8d0')))),
    'consecration': ('#fff0a0', '#3a3008', '#fffbe0', lambda: (
        ring(1.5, -0.9, rgb('#fff0a0'), 3.0, thick=0.08, flat=0.28), ring(1.0, -0.9, rgb('#ffe070'), 2.4, thick=0.05, flat=0.28),
        spikes(10, 0.2, 1.4, rgb('#fff4c0'), at=(0, 1.0, -0.5), w=0.1), glyph('ab_consecration', 1.6, solid('halo', rgb('#ffe8a0'), 0.3, 1.5), at=(0, 0, 0.4)))),
    'crusader': ('#f0c060', '#362204', '#fff0c0', lambda: glyph('ab_crusader', 2.8, solid('gauntlet', rgb('#c8b080'), 0.3))),
    'reckoning': ('#e8e0c0', '#2a2410', '#fffbe8', lambda: (
        spikes(10, 0.3, 1.0, rgb('#fff6d0'), at=(0, -0.1, 0.25), w=0.1), glyph('ab_reckoning', 2.6, solid('silver', rgb('#c8ccd8'), 0.25)))),
    'holywrath': ('#fff4b0', '#3a3410', '#fffbe0', lambda: (
        glyph('ab_holywrath', 2.8, solid('sunface', rgb('#ffe070'), 0.3, 2.0)), ring(1.6, 0, rgb('#fff4c0'), 2.4, thick=0.05, flat=1.0, y=0.2))),
    'hammerwrath': ('#ffc040', '#3a1c04', '#fff0b0', lambda: (
        weapon('fw_hammer_b', 3.1, -38, big=False, at=(0.1, 0, 0.05)), crescent(1.6, 0.4, 120, -40, (0.25, 0.6, -0.1), rgb('#ff9a20'), rgb('#fff0c0')))),
    # The Druid: claws and the wild, Faerie Fire's violet
    'claw': ('#e0a060', '#3a1806', '#ffd8a0', lambda: (
        glyph('ab_claw', 2.8, solid('claws', rgb('#e8dcc8'), 0.4)), crescent(1.6, 0.3, -20, 150, (-0.15, 0.6, -0.2), rgb('#e08a40'), rgb('#fff0d0')))),
    'pounce': ('#d8b070', '#2a1c06', '#fff0c0', lambda: (
        paw(0.25, 0.1, 1.25, solid('pawpad', rgb('#4a2c1a'), 0.6)), [streak(-0.6, -2.2, z, 0.08, rgb('#fff0c0')) for z in (-0.5, 0.1, 0.7)])),
    'swipe': ('#e08a40', '#361204', '#ffc080', lambda: (
        glyph('ab_swipe', 2.6, solid('claw', rgb('#e0d0b0'), 0.4, 0.2)), crescent(1.8, 0.32, 200, 330, (0, 0.6, 0.3), rgb('#ff9a40'), rgb('#fff0d0')))),
    'rake': ('#e0402a', '#360604', '#ff9080', lambda: (
        glyph('ab_rake', 2.6, solid('talon', rgb('#e8dcc8'), 0.4)), [drop(x, z, k) for x, z, k in [(0.95, -1.05, 0.18), (-0.9, -1.15, 0.15)]])),
    'faeriefire': ('#e070ff', '#2c0640', '#f8c0ff', lambda: (
        glyph('ab_faeriefire', 2.6, solid('faerie', rgb('#f0a0ff'), 0.2, 2.2)), [star(x, z, r, rgb('#ffe0ff')) for x, z, r in [(-1.1, 1.0, 0.3), (1.1, 0.9, 0.22), (-0.9, -1.0, 0.18), (1.0, -1.05, 0.24)]])),
    'shred': ('#f0b060', '#361a04', '#ffe0a0', lambda: (
        spikes(10, 0.3, 1.0, rgb('#fff0c0'), at=(0, -0.1, 0.25), w=0.1), glyph('ab_shred', 2.6, solid('fang', rgb('#f0e8d8'), 0.4)))),
    'roar': ('#c0a070', '#261a08', '#f0dcb0', lambda: (
        glyph('ab_roar', 2.5, solid('pelt', rgb('#8a6a48'), 0.6)), [ring(r, 0, rgb('#f0d8a0'), 2.0, thick=0.045, flat=1.0, y=0.25) for r in (1.45, 1.8)])),
    'bite': ('#ff5a3a', '#360806', '#ffa080', lambda: (
        glyph('ab_bite', 2.6, solid('fang', rgb('#f0e8d8'), 0.4)), [drop(x, z, k) for x, z, k in [(-0.75, -1.05, 0.2), (0.9, -1.1, 0.15)]])),
    # The interrupts (2026-12-18): each class's own, a symbol cracking into the light of a spell broken off
    'pummel': ('#d8602a', '#3a1004', '#ffb080', lambda: (
        spikes(12, 0.55, 1.9, rgb('#ffe0b0')), glyph('ab_pummel', 2.5, solid('gauntlet', rgb('#a8b0bc'), 0.35)))),
    'kick': ('#c8b070', '#2a2208', '#fff0b0', lambda: (
        spikes(10, 0.5, 1.8, rgb('#fff0c0'), at=(-0.5, 1.0, 0.5)), glyph('ab_kick', 2.6, solid('boot', rgb('#5a3a24'), 0.6)))),
    'rebuke': ('#f0d070', '#382806', '#fff4c0', lambda: (
        ring(1.25, 0, rgb('#fff0b0'), 2.4, thick=0.06, flat=1.0, y=0.2), glyph('ab_rebuke', 2.4, solid('holyhand', rgb('#ffe8a0'), 0.3, 1.2)))),
    'bash': ('#c07a40', '#2a1404', '#ffc890', lambda: (
        spikes(12, 0.55, 1.8, rgb('#ffe0b0')), glyph('ab_bash', 2.4, solid('bearpaw', rgb('#5a3a22'), 0.6)))),
    'scatter': ('#c8a040', '#2e2006', '#fff0a0', lambda: (
        glyph('ab_scatter', 2.7, solid('shafts', rgb('#d8c8a8'), 0.45)), [star(x, z, r, rgb('#fff6c8')) for x, z, r in [(-1.1, 1.05, 0.26), (1.1, -1.0, 0.2)]])),
    'counterspell': ('#9a5aff', '#1c0838', '#e0c0ff', lambda: (
        ring(1.2, 0, rgb('#d8b0ff'), 2.6, thick=0.06, flat=1.0, y=0.2), glyph('ab_counterspell', 2.5, solid('ward', rgb('#c8a0ff'), 0.25, 1.4)))),
    'silence': ('#b070ff', '#1e0838', '#e0c0ff', lambda: (
        glyph('ab_silence', 2.6, solid('hush', rgb('#d8c8f0'), 0.35, 0.4)), [star(x, z, r, rgb('#f0e0ff')) for x, z, r in [(-1.1, 1.0, 0.22), (1.15, 0.95, 0.18)]])),
    'spelllock': ('#70d040', '#0e2a06', '#c8ff90', lambda: (
        ring(1.25, 0, rgb('#a0ff60'), 2.4, thick=0.06, flat=1.0, y=0.2), glyph('ab_spelllock', 2.4, solid('fellock', rgb('#5a6a50'), 0.35, 0.3)))),
    'windshear': ('#6ab8ff', '#08204a', '#c0e8ff', lambda: (
        glyph('ab_windshear', 2.7, solid('gale', rgb('#d0ecff'), 0.2, 1.4)), [streak(-2.0, -0.7, z, 0.07, rgb('#e0f4ff'), y=0.3) for z in (0.9, -0.95)])),
}


def tint_drops(hexcol):
    """Make the drops just added poison instead of blood."""
    m = bpy.data.materials.get('blood')
    for mm in bpy.data.materials:
        if mm.name.startswith('blood'):
            b = next(n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            b.inputs['Base Color'].default_value = rgb(hexcol); b.inputs['Emission Color'].default_value = rgb(hexcol)


def crack_line(pts, y=-0.5):
    for i in range(1, len(pts)):
        (x0, z0), (x1, z1) = pts[i - 1], pts[i]
        for w, col, st, dy in [(0.13, rgb('#f0c0ff'), 3.0, 0), (0.05, rgb('#10041a'), 1.0, -0.03)]:
            me = bpy.data.meshes.new('crack'); bm = bmesh.new(); nx, nz = -(z1 - z0), (x1 - x0); l = math.hypot(nx, nz); nx, nz = nx / l * w / 2, nz / l * w / 2
            vv = [bm.verts.new((x0 + nx, 0, z0 + nz)), bm.verts.new((x1 + nx, 0, z1 + nz)), bm.verts.new((x1 - nx, 0, z1 - nz)), bm.verts.new((x0 - nx, 0, z0 - nz))]
            bm.faces.new(vv); bm.to_mesh(me); bm.free()
            c = link(bpy.data.objects.new('crack', me)); c.location = (0, y + dy, 0); me.materials.append(glow_mat('crack', col, st))

# Every icon faces up and to the left (Steve): the buttons sit bottom right, so they face the action, not away from it.
# Scenes built moving right are mirrored once rendered.
MIRROR = {'charge', 'cleave', 'frostbolt', 'missiles', 'wandspec', 'icelance', 'pyroblast', 'shadowbolt', 'pounce', 'hammerjustice'}


def mirror(path):
    import numpy as np
    im = bpy.data.images.load(path); w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    im.pixels.foreach_set(px.reshape(h, w, 4)[:, ::-1, :].ravel()); im.save(); bpy.data.images.remove(im)


if __name__ == '__main__':  # (zone_icons.py imports the kit above)
    os.makedirs(OUT, exist_ok=True)
    for mid, (hot, dark, rim, build) in MOVES.items():
        for w in WEAPONS:
            name = f'{mid}_{w}'
            if ONLY and name not in ONLY and mid not in ONLY: continue
            sc = reset()
            backdrop(rgb(hot), rgb(dark)); lights(rgb(rim)); build(w)
            sc.render.filepath = os.path.join(OUT, name + '.png')
            bpy.ops.render.render(write_still=True)
            if mid in MIRROR: mirror(sc.render.filepath)
            print('wrote', name)

    for mid, (hot, dark, rim, build) in CLASS_MOVES.items():
        if ONLY and mid not in ONLY: continue
        sc = reset()
        backdrop(rgb(hot), rgb(dark)); lights(rgb(rim)); build()
        sc.render.filepath = os.path.join(OUT, mid + '.png')
        bpy.ops.render.render(write_still=True)
        if mid in MIRROR: mirror(sc.render.filepath)
        print('wrote', mid)
