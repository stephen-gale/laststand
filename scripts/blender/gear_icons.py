"""Auto-run's boots and Use's gloves, painted like the ability icons (Steve, 2026-12-17: "They look cartoony. Have them
match the style of other icons"): a glove and a boot for each kind of armour (plate, leather, cloth), modelled here,
lit and brushed (Kuwahara) as ability_icons.py does, rendered grey so the game can tint them in the colours of the pair
he wears (src/ui/gearIcons.ts), with a mask saying which parts take the trim's colour and which keep their own.

    python3.11 scripts/blender/gear_icons.py -- - <out dir>

Writes <out dir>/<slot>_<kind>.png (the grey painting, transparent round it), <slot>_<kind>_mask.png (red: the trim,
blue: parts that keep their own colour, such as a sole; the rest takes the main colour) and bg_<slot>.png (the dark
painted backdrop, glowing). The game takes them as 128 px webp in public/gear-icons/:
    python3 -c "import glob,os;from PIL import Image;[Image.open(f).resize((128,128),Image.LANCZOS).save('public/gear-icons/'+os.path.basename(f)[:-4]+'.webp',lossless=f.endswith('_mask.png'),quality=90) for f in glob.glob('<out dir>/*.png')]"
"""
import bpy, bmesh, math, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from ability_icons import reset, backdrop, lights, rgb, paint, link, nodes, glow_mat, OUT

KINDS = ['plate', 'leather', 'cloth']
GROUND = {'feet': ('#b8823a', '#3a2208', '#ffd890'), 'hands': ('#7aa84a', '#16280a', '#d0ffa0')}  # hot, dark, rim light
GREY = '#c4c4c4'   # the main colour's grey (tinted in the game)
TRIM = '#d0d0d0'
OWN = '#4a3626'    # a sole, a strap: their own dark leather


def mat_metal(name, col):
    m = bpy.data.materials.new(name); nt, out = nodes(m)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = rgb(col)
    nt.links.new(b.outputs[0], out.inputs[0]); paint(m); return m


def mat_soft(name, col, grain=40.0, rough=0.75):
    """Leather or cloth: the painted value strokes, warm top and cool underside of paint(), but no worked steel: a grain
    in the surface instead (fine cells for leather, a weave-like noise for cloth)."""
    m = bpy.data.materials.new(name); nt, out = nodes(m)
    b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = rgb(col)
    nt.links.new(b.outputs[0], out.inputs[0])
    paint(m)  # (adds the metal look only on greys: undone below)
    b.inputs['Metallic'].default_value = 0.0; b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs: b.inputs['Specular IOR Level'].default_value = 0.35
    L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = grain
    L(tc.outputs['Object'], vo.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25; bump.inputs['Distance'].default_value = 0.02
    L(vo.outputs['Distance'], bump.inputs['Height']); L(bump.outputs['Normal'], b.inputs['Normal'])
    # the worked-steel mix keys on grey: force its factor to 0 so only the painted strokes stay
    for n in nt.nodes:
        if n.type == 'MIX' and n.data_type == 'RGBA' and n.blend_type == 'MIX' and n.inputs['Factor'].links:
            nt.links.remove(n.inputs['Factor'].links[0]); n.inputs['Factor'].default_value = 0.0
    return m


def mats(kind):
    if kind == 'plate': return mat_metal('main', GREY), mat_metal('trim', TRIM), mat_soft('own', OWN, 60, 0.8)
    grain = 45 if kind == 'leather' else 110
    return mat_soft('main', GREY, grain), mat_soft('trim', TRIM, grain), mat_soft('own', OWN, 60, 0.8)


def blob(name, parts, voxel=0.022, smooth=10):
    """One smooth body from simple parts, fused with soft fillets where they meet (a voxel remesh, then smoothed):
    ('cap', (x, y, z) start, (x, y, z) end, radius) a capsule, ('cone', start, end, r0, r1) a tapered one, ('egg', (x, y, z), (rx, ry, rz)) an ellipsoid."""
    from mathutils import Vector
    made = []
    for p in parts:
        if p[0] == 'cone':
            a, b = Vector(p[1]), Vector(p[2]); d = b - a
            bpy.ops.mesh.primitive_cone_add(radius1=p[3], radius2=p[4], depth=d.length, vertices=24, location=(a + b) / 2)
            o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); made.append(o)
            for c, r in ((a, p[3]), (b, p[4])):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=20, ring_count=12, location=c); o = bpy.context.object; o.scale = (1, 1, 0.35); made.append(o)
            continue
        if p[0] == 'egg':
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=14, location=p[1]); o = bpy.context.object; o.scale = p[2]
        else:
            a, b, r = Vector(p[1]), Vector(p[2]), p[3]; d = b - a
            bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, vertices=20, location=(a + b) / 2)
            o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y'); made.append(o)
            for c in (a, b):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=20, ring_count=12, location=c); made.append(bpy.context.object)
            continue
        made.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in made: o.select_set(True)
    bpy.context.view_layer.objects.active = made[0]; bpy.ops.object.transform_apply(location=False, rotation=True, scale=True); bpy.ops.object.join()
    o = bpy.context.object; o.name = name
    rm = o.modifiers.new('r', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = voxel
    sm = o.modifiers.new('s', 'SMOOTH'); sm.factor = 0.9; sm.iterations = smooth
    bpy.ops.object.shade_smooth(); return o


def band(name, z0, z1, r0, r1, flat=0.62, thick=0.06, at=(0, 0, 0), roll=True):
    """A flared ring (a cuff): an open cone from radius r0 at z0 to r1 at z1, squashed front to back, given thickness,
    with a rolled lip at the z1 end."""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); n = 40
    rings = []
    for z, r in [(z0, r0), (z1, r1)]:
        rings.append([bm.verts.new((r * math.cos(i / n * math.tau), r * flat * math.sin(i / n * math.tau), z)) for i in range(n)])
    for i in range(n): bm.faces.new((rings[0][i], rings[0][(i + 1) % n], rings[1][(i + 1) % n], rings[1][i]))
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = at
    s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = 1
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 2
    for p in me.polygons: p.use_smooth = True
    out = [o]
    if roll:
        bpy.ops.mesh.primitive_torus_add(major_radius=r1, minor_radius=thick * 1.1, major_segments=48, minor_segments=10, location=(at[0], at[1], at[2] + z1))
        t = bpy.context.object; t.scale = (1, flat, 1); bpy.ops.object.shade_smooth(); out.append(t)
    return out


def plate_bit(name, size, loc, rot=(0, 0, 0), bend=0.0):
    """A small curved plate (a lame): a bevelled box, bent round its length."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=[math.radians(a) for a in rot])
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bend:
        sd = o.modifiers.new('bend', 'SIMPLE_DEFORM'); sd.deform_method = 'BEND'; sd.angle = math.radians(bend); sd.deform_axis = 'Z'
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = min(size) * 0.35; bv.segments = 3
    sub = o.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 1
    bpy.ops.object.shade_smooth(); return o


def glove(kind):
    """A right glove, its back to us, fingers up (the whole leant up and to the left after), cuff flaring below."""
    main, trim, own = mats(kind)
    parts = [('egg', (0, 0, 0.02), (0.5, 0.2, 0.46))]
    fingers = [(-0.34, 0.64, -9), (-0.11, 0.74, -3), (0.12, 0.7, 3), (0.34, 0.54, 10)]
    for x, ln, a in fingers:
        # each finger from the knuckle up, its tip bent a little towards the palm
        t = math.radians(a); k = (x, 0.0, 0.42); m = (x + math.sin(t) * ln * 0.6, 0.02, 0.42 + math.cos(t) * ln * 0.6)
        e = (m[0] + math.sin(t) * ln * 0.4, 0.1, m[2] + math.cos(t) * ln * 0.38)
        parts += [('cap', k, m, 0.118), ('cap', m, e, 0.108)]
    parts += [('cap', (-0.36, 0.02, -0.12), (-0.62, 0.0, 0.14), 0.13), ('cap', (-0.62, 0.0, 0.14), (-0.76, 0.06, 0.4), 0.115)]  # thumb
    parts += [('egg', (0, 0, -0.48), (0.38, 0.19, 0.3))]  # the wrist
    hand = blob('glove', parts); hand.data.materials.append(main)
    objs = [hand]
    cuff = band('cuff', -0.45, -1.25, 0.42, 0.66, thick=0.07 if kind == 'plate' else 0.05)
    for o in cuff: o.data.materials.append(trim)
    objs += cuff
    if kind == 'plate':
        # a knuckle plate across the back, lames down each finger, a plate on the back of the hand
        objs.append(plate_bit('knuckles', (0.95, 0.16, 0.16), (0, -0.2, 0.45), bend=-40)); objs[-1].data.materials.append(trim)
        objs.append(plate_bit('back', (0.82, 0.14, 0.6), (0, -0.18, 0.02), bend=-35)); objs[-1].data.materials.append(main)
        for x, ln, a in fingers:
            for j, t in enumerate([0.38, 0.78]):
                objs.append(plate_bit(f'lame{x}{j}', (0.23, 0.1, ln * 0.26), (x + math.sin(math.radians(a)) * ln * t, -0.1 + t * 0.08, 0.45 + ln * t * 0.95), rot=(0, a, 0), bend=-50))
                objs[-1].data.materials.append(main)
    elif kind == 'leather':
        # a strap round the wrist, with a buckle
        objs.append(plate_bit('strap', (0.9, 0.36, 0.12), (0, 0, -0.42), bend=-70)); objs[-1].data.materials.append(own)
    return objs, -24


def boot(kind):
    """A right boot from its outside, toe to the left (Steve, 2026-12-18: the first one "looks like a sock"): what makes
    it read as a boot rather than a sock is a stiff shaft flaring to its top, a heel that juts out behind the ankle, a
    long low foot with the instep sloping down to a pointed, slightly upturned toe, and a thick sole that follows the
    foot, split into a raised heel block and the forefoot with the arch open between them."""
    main, trim, own = mats(kind)
    parts = [
        ('cone', (0.22, 0, -0.5), (0.27, 0, 0.5), 0.25, 0.31),   # the shaft, widening up to its top
        ('egg', (0.24, 0, -0.62), (0.3, 0.27, 0.26)),            # the ankle
        ('egg', (0.36, 0, -0.74), (0.2, 0.25, 0.2)),             # the heel cup, jutting out behind
        ('cap', (0.06, 0, -0.5), (-0.42, 0, -0.74), 0.2),        # the instep, sloping down
        ('egg', (-0.38, 0, -0.8), (0.36, 0.27, 0.15)),           # the ball of the foot, low and wide
        ('egg', (-0.8, 0, -0.81), (0.24, 0.2, 0.11)),            # the toe, narrowing to a point
    ]
    body = blob('boot', parts); body.data.materials.append(main)
    objs = [body]
    # the sole: the forefoot's, its toe turned up, and a raised heel block, with the arch open between them
    objs.append(plate_bit('sole', (0.95, 0.5, 0.09), (-0.53, 0, -0.95), rot=(0, 2, 0), bend=-14)); objs[-1].data.materials.append(own)
    objs.append(plate_bit('heel', (0.36, 0.48, 0.2), (0.32, 0, -1.0))); objs[-1].data.materials.append(own)
    if kind == 'plate':
        # a cuff at the top, a greave down the front of the shin, overlapping lames over the instep, a pointed toe cap
        cuff = band('cuff', 0.38, 0.72, 0.32, 0.4, flat=0.95, thick=0.06)
        for o in cuff: o.data.materials.append(trim); o.location.x += 0.27
        objs += cuff
        objs.append(plate_bit('greave', (0.2, 0.42, 0.95), (0.03, 0, -0.02), rot=(0, -3, 0))); objs[-1].data.materials.append(main)
        for j, t in enumerate([0.15, 0.45, 0.75]):  # down the slope of the instep, each over the next
            x, z = 0.06 - 0.48 * t - 0.447 * 0.13, -0.5 - 0.24 * t + 0.894 * 0.13
            objs.append(plate_bit(f'sab{j}', (0.24, 0.48, 0.08), (x, 0, z), rot=(0, 26, 0))); objs[-1].data.materials.append(main)
        objs.append(plate_bit('toe', (0.34, 0.42, 0.16), (-0.78, 0, -0.78), rot=(0, 6, 0))); objs[-1].data.materials.append(trim)
        objs.append(plate_bit('kneecop', (0.2, 0.36, 0.3), (0.02, 0, 0.48))); objs[-1].data.materials.append(trim)
    else:
        # a cuff folded down over the top, and laces crossing up the front of the shaft (leather) or a strap and
        # buckle round the ankle (cloth)
        cuff = band('cuff', 0.22, 0.62, 0.33, 0.4, flat=0.95, thick=0.05, roll=False)
        for o in cuff: o.data.materials.append(trim); o.location.x += 0.27
        objs += cuff
        if kind == 'leather':
            for j, z in enumerate([-0.42, -0.24, -0.06, 0.12]):  # crossed laces up the front of the shaft
                for a in (40, -40):
                    objs.append(plate_bit(f'lace{j}{a}', (0.05, 0.04, 0.17), (0.08 + (z + 0.5) * 0.04 - (0.05 if j == 0 else 0), -0.24 - (z + 0.5) * 0.08, z), rot=(0, a, 0)))
                    objs[-1].data.materials.append(own)
        else:
            objs.append(plate_bit('strap', (0.6, 0.58, 0.08), (0.2, 0, -0.42), rot=(0, -18, 0))); objs[-1].data.materials.append(own)
            objs.append(plate_bit('buckle', (0.14, 0.08, 0.14), (0.24, -0.3, -0.43), rot=(0, -18, 0))); objs[-1].data.materials.append(trim)
    return objs, -4


def place(objs, tilt, at=(0.05, 0, 0.1), scale=1.0):
    root = bpy.data.objects.new('root', None); link(root)
    for o in objs: o.parent = root
    root.location = at; root.rotation_euler = (0, math.radians(tilt), 0); root.scale = (scale,) * 3
    return root


def masks(objs):
    """Swap every material for a flat emission saying where it goes: red the trim, blue its own, black the main."""
    flat = {'main': glow_mat('m_main', (0, 0, 0, 1), 1), 'trim': glow_mat('m_trim', (1, 0, 0, 1), 1), 'own': glow_mat('m_own', (0, 0, 1, 1), 1)}
    for o in objs:
        for i, m in enumerate(o.data.materials):
            o.data.materials[i] = flat[m.name.split('.')[0]]


def render(sc, path, painted=True):
    sc.render.film_transparent = True
    sc.render.use_compositing = painted
    if not painted: sc.cycles.samples = 8; sc.cycles.use_denoising = False
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('wrote', path)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    only = os.environ.get('ONLY')  # (ONLY=feet redraws just the boots)
    for slot, build, scale in [('hands', glove, 1.45), ('feet', boot, 1.62)]:
        if only and slot != only: continue
        hot, dark, rim = GROUND[slot]
        sc = reset(); backdrop(rgb(hot), rgb(dark)); render_bg = os.path.join(OUT, f'bg_{slot}.png')
        sc.render.filepath = render_bg; bpy.ops.render.render(write_still=True)
        for kind in KINDS:
            sc = reset(); lights(rgb(rim))
            objs, tilt = build(kind); place(objs, tilt, scale=scale)
            render(sc, os.path.join(OUT, f'{slot}_{kind}.png'))
            masks(objs)
            render(sc, os.path.join(OUT, f'{slot}_{kind}_mask.png'), painted=False)
