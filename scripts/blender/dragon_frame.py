"""The elite's dragon frame round the target portrait, as WoW's: a dragon coiled round the right of the ring, its head
up over the top, a wing spread behind, its claws gripping the ring and its tail curling under. Rendered twice from one
model: gold for elites and bosses, silver for rare elites (public/frames/elite.webp, rare.webp).

  python3.11 scripts/blender/dragon_frame.py

The portrait's ring has radius 1 at the origin; the picture covers x and z from LO to HI (the CSS in style.css places
it by the same numbers: the portrait's radius is 1/SPAN of the picture's width, its centre -LO/SPAN in from the left
and HI/SPAN down from the top)."""
import bpy, bmesh, math, os, subprocess, sys
from mathutils import Matrix, Vector

LO, HI = -1.4, 2.2
SPAN = HI - LO
PX = 600
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'public', 'frames')
# (the metal's own sheen keeps it bright, so the rare's is darkened after: Steve wanted a darker grey silver, then a darker gold)
SHADE = {'rare': 0.66, 'elite': 0.8}
METALS = {'elite': ((0.82, 0.48, 0.1), (0.24, 0.11, 0.01)), 'rare': ((0.4, 0.42, 0.46), (0.07, 0.075, 0.09))}


def link(o):
    bpy.context.scene.collection.objects.link(o); return o


def catmull(pts, n):
    """n points along a Catmull-Rom curve through pts."""
    P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; t2 = t * t; t3 = t2 * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return out


def tube(name, pts, radii, seg=14, sub=8, band=0.0, bands=0.0, cap=True, flat=1.0):
    """A tube swept along pts (Vectors) with radii (one per point, interpolated), optionally banded like a belly's
    plates (band = how deep, bands = how many along it); flat < 1 squashes it front to back (towards the camera)."""
    P = catmull([Vector(p) for p in pts], sub)
    R = catmull([Vector((r, 0, 0)) for r in radii], sub)
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    prev_n = None
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        n = Vector((0, -1, 0)) if prev_n is None else prev_n
        n = (n - t * n.dot(t)).normalized(); prev_n = n; b = t.cross(n)
        f = i / (len(P) - 1)
        r = R[i].x * (1 + band * (0.5 + 0.5 * math.cos(f * bands * 2 * math.pi)))
        ring = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            ring.append(bm.verts.new(p + n * (math.cos(a) * r * flat) + b * (math.sin(a) * r)))
        rings.append(ring)
    for a, c in zip(rings, rings[1:]):
        for k in range(seg):
            bm.faces.new((a[k], a[(k + 1) % seg], c[(k + 1) % seg], c[k]))
    if cap:
        for ring, end in ((rings[0], P[0]), (rings[-1], P[-1])):
            c = bm.verts.new(end)
            for k in range(seg): bm.faces.new((ring[k], ring[(k + 1) % seg], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    for poly in me.polygons: poly.use_smooth = True
    return o, P, R


def cone(name, base, tip, r, seg=10):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    t = (tip - base).normalized(); n = t.orthogonal().normalized(); b = t.cross(n)
    ring = [bm.verts.new(base + (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * r) for k in range(seg)]
    tv = bm.verts.new(tip); cv = bm.verts.new(base - t * r * 0.3)
    for k in range(seg):
        bm.faces.new((ring[k], ring[(k + 1) % seg], tv)); bm.faces.new((ring[(k + 1) % seg], ring[k], cv))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me))
    for poly in me.polygons: poly.use_smooth = True
    return o


def blob(name, at, scale, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = at; o.scale = scale; o.rotation_euler = rot
    for poly in me.polygons: poly.use_smooth = True
    return o


def v(x, z, y=0.0): return Vector((x, y, z))


def claw(name, at, d, size, y):
    """A curved talon from at, hooking along d (2D) and round towards the ring."""
    d = Vector((d[0], 0, d[1])).normalized(); side = Vector((-d.z, 0, d.x))
    pts = [at, at + d * size * 0.55, at + d * size * 0.95 - side * size * 0.3]
    for p in pts: p.y = y
    return tube(name, pts, [size * 0.22, size * 0.14, 0.004], seg=10, sub=5)[0]


def build():
    parts = []
    # the ring: a heavy rolled rim, a thinner bead inside it
    for nm, R, r in (('ring', 1.07, 0.075), ('bead', 0.985, 0.03)):
        me = bpy.data.meshes.new(nm); bm = bmesh.new(); seg, sseg = 96, 14; rings = []
        for i in range(seg):
            a = 2 * math.pi * i / seg; c = Vector((math.cos(a), 0, math.sin(a)))
            rings.append([bm.verts.new(c * (R + r * math.cos(2 * math.pi * k / sseg)) + Vector((0, -r * math.sin(2 * math.pi * k / sseg), 0))) for k in range(sseg)])
        for i in range(seg):
            a, b = rings[i], rings[(i + 1) % seg]
            for k in range(sseg): bm.faces.new((a[k], a[(k + 1) % sseg], b[(k + 1) % sseg], b[k]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        o = link(bpy.data.objects.new(nm, me))
        for poly in me.polygons: poly.use_smooth = True
        parts.append(o)
    # the body: the neck up over the ring's top right, down the right side, the tail curling under the left
    path = [v(0.42, 1.34), v(0.82, 1.08), v(1.16, 0.62), v(1.30, 0.08), v(1.24, -0.45), v(1.0, -0.9), v(0.58, -1.2),
            v(0.05, -1.32), v(-0.45, -1.24), v(-0.8, -1.02), v(-0.9, -0.74), v(-0.74, -0.6), v(-0.6, -0.72)]
    radii = [0.14, 0.18, 0.22, 0.22, 0.2, 0.165, 0.13, 0.1, 0.072, 0.052, 0.036, 0.022, 0.008]
    for p in path: p.y = -0.08
    body, P, R = tube('body', path, radii, seg=18, sub=10, band=0.13, bands=34, flat=0.8)
    parts.append(body)
    # spines down the back (the outer side), shrinking towards the tail
    for i in range(6, len(P) - 8, 5):
        p, t = P[i], (P[i + 1] - P[i - 1]).normalized()
        out = Vector((t.z, 0, -t.x))  # (right of the direction of travel: away from the ring, clockwise)
        if out.dot(Vector((p.x, 0, p.z))) < 0: out = -out
        r = R[i].x
        parts.append(cone('spine', p + out * r * 0.7, p + out * r * 1.9 - t * r * 0.9, r * 0.38))
    # the head over the top, facing left across the ring and a little up (Steve 2026-12-18); jaw open
    head0 = len(parts)
    H = v(0.4, 1.5, -0.1); fwd = Vector((-0.93, 0, 0.36)).normalized(); up = Vector((fwd.z, 0, -fwd.x))
    parts.append(blob('skull', H, (0.25, 0.19, 0.19), (0, -math.atan2(fwd.z, fwd.x), 0)))
    snout = tube('snout', [H + fwd * 0.05 + up * 0.05, H + fwd * 0.34 + up * 0.04, H + fwd * 0.6 - up * 0.0],
                 [0.15, 0.105, 0.065], seg=14, sub=6, flat=0.85)[0]
    parts.append(snout)
    jd = (fwd * math.cos(-0.62) + up * math.sin(-0.62)).normalized()
    parts.append(tube('jaw', [H - up * 0.07, H - up * 0.09 + jd * 0.28, H - up * 0.07 + jd * 0.5], [0.1, 0.07, 0.03], seg=12, sub=6, flat=0.8)[0])
    for k in range(3):  # teeth: down from the upper jaw, up from the lower
        a = H + fwd * (0.26 + 0.11 * k) - up * 0.045
        parts.append(cone('tooth', a, a - up * 0.095, 0.02, 6))
        b = H - up * 0.07 + jd * (0.2 + 0.1 * k) + up * 0.03
        parts.append(cone('tooth', b, b + up * 0.075, 0.016, 6))
    parts.append(cone('nosehorn', H + fwd * 0.5 + up * 0.05, H + fwd * 0.6 + up * 0.2, 0.035))
    # brow ridge and horns sweeping back and up
    for y, s, lift in ((-0.1, 1.0, 0.0), (0.06, 0.9, 0.12), (-0.02, 0.6, -0.12)):
        b0 = H + up * (0.1 + lift * 0.3) - fwd * 0.02; b0.y = y
        pts = [b0, b0 - fwd * 0.2 * s + up * (0.06 + lift), b0 - fwd * 0.4 * s + up * (0.18 + lift * 1.5), b0 - fwd * 0.46 * s + up * (0.38 + lift * 1.6) * s]
        for p in pts: p.y = y
        parts.append(tube('horn', pts, [0.07, 0.052, 0.03, 0.004], seg=12, sub=6)[0])
    for k in range(3):  # a frill of spikes down the back of the head
        a = H - fwd * (0.14 + 0.06 * k) - up * (0.04 + 0.08 * k)
        parts.append(cone('frill', a, a - fwd * 0.28 - up * (0.08 + 0.06 * k), 0.045))
    parts.append(blob('brow', H + up * 0.09 + fwd * 0.13 + Vector((0, -0.1, 0)), (0.12, 0.05, 0.045), (0, -math.atan2(fwd.z, fwd.x) - 0.25, 0)))
    eye = blob('eye', H + up * 0.045 + fwd * 0.14 + Vector((0, -0.16, 0)), (0.038, 0.025, 0.028)); eye['eye'] = True; parts.append(eye)
    # the head drawn bigger than life, so it reads at a portrait's size
    grow = Matrix.Translation(H + Vector((-0.02, 0, 0.02))) @ Matrix.Scale(1.3, 4) @ Matrix.Translation(-H)
    bpy.context.view_layer.update()
    for o in parts[head0:]: o.matrix_world = grow @ o.matrix_world
    # the wing, spread behind the shoulders: an arm to the wrist, fingers fanning out, a scalloped membrane between
    S = v(0.95, 0.9, 0.12); W = v(1.2, 1.22, 0.12)
    tips = [v(1.0, 1.96, 0.12), v(1.5, 2.0, 0.12), v(1.9, 1.75, 0.12), v(2.0, 1.3, 0.12), v(1.85, 0.82, 0.12)]
    parts.append(tube('arm', [S, (S + W) / 2 + Vector((0.06, 0, -0.04)), W], [0.07, 0.055, 0.045], seg=12, sub=5)[0])
    for t in tips:
        m = W + (t - W) * 0.5 + Vector((0, 0.02, 0))
        parts.append(tube('finger', [W, m, t], [0.04, 0.025, 0.006], seg=10, sub=5)[0])
    parts.append(cone('thumb', W, W + Vector((-0.16, 0, 0.1)), 0.045))
    me = bpy.data.meshes.new('membrane'); bm = bmesh.new(); edge = []
    root = [S + Vector((0.12, 0, -0.18)), S]
    for a, b in zip(tips, tips[1:]):
        for k in range(8):  # the edge scalloped in between each pair of fingers
            f = k / 8; p = a + (b - a) * f; p = p + (W - p) * (0.38 * math.sin(math.pi * f))
            edge.append(p)
    edge.append(tips[-1])
    edge = [W + (tips[0] - W) * 0.55] + edge  # (the membrane's front edge part way up the first finger)
    c = bm.verts.new((W + S) / 2 + Vector((0.25, 0.14, 0.05)))
    vs = [bm.verts.new(p + Vector((0, 0.025, 0))) for p in [W] + edge + list(reversed(root))]
    for i in range(len(vs)): bm.faces.new((c, vs[i], vs[(i + 1) % len(vs)]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    mo = link(bpy.data.objects.new('membrane', me)); mo.modifiers.new('s', 'SOLIDIFY').thickness = 0.02; mo['membrane'] = True
    parts.append(mo)
    # the foreleg gripping the ring on the right, a hind leg below
    for nm, pts, rr, hand, dirs in (
            ('fore', [v(1.12, 0.55, -0.14), v(1.42, 0.3, -0.16), v(1.12, 0.12, -0.18)], [0.09, 0.07, 0.055], v(1.08, 0.1, -0.18), [(-0.6, 0.5), (-0.9, 0.0), (-0.6, -0.55)]),
            ('hind', [v(1.02, -0.72, -0.14), v(1.2, -1.12, -0.16), v(0.82, -0.98, -0.18)], [0.1, 0.07, 0.05], v(0.8, -0.96, -0.18), [(-0.25, 0.85), (-0.6, 0.6), (-0.8, 0.1)])):
        parts.append(tube(nm, pts, rr, seg=12, sub=6)[0])
        for d in dirs: parts.append(claw('talon', hand, d, 0.22, -0.18))
    return parts


def metal(name, col, dark):
    m = bpy.data.materials.new(name); nt = m.node_tree; L = nt.links.new
    bs = nt.nodes['Principled BSDF']
    bs.inputs['Metallic'].default_value = 0.9; bs.inputs['Roughness'].default_value = 0.42
    # crevices dark, edges bright: AO over the metal's colour
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.22; ao.samples = 12
    rp = nt.nodes.new('ShaderNodeValToRGB'); cr = rp.color_ramp
    cr.elements[0].position = 0.45; cr.elements[0].color = (*dark, 1); cr.elements[1].position = 0.95; cr.elements[1].color = (*col, 1)
    L(ao.outputs['AO'], rp.inputs[0]); L(rp.outputs[0], bs.inputs['Base Color'])
    return m


def scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = PX; sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.world = bpy.data.worlds.new('w'); sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.55, 0.55, 0.6, 1); bg.inputs['Strength'].default_value = 0.35
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); link(cam); sc.camera = cam
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = SPAN
    c = (LO + HI) / 2; cam.location = (c, -8, c); cam.rotation_euler = (math.radians(90), 0, 0)
    for nm, at, power, col, size in (('key', (-3, -5, 5), 900, (1, 0.95, 0.86), 3), ('rim', (5, 2, 4), 700, (0.8, 0.88, 1), 2),
                                     ('fill', (2, -6, -3), 160, (0.75, 0.8, 1), 5)):
        L = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); L.data.energy = power; L.data.color = col; L.data.size = size
        L.location = at; link(L)
        d = Vector((c, 0, c)) - Vector(at); L.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return sc


def main():
    os.makedirs(OUT, exist_ok=True)
    for kind, (col, dark) in METALS.items():
        if os.environ.get('ONLY', kind) != kind: continue
        sc = scene(); parts = build()
        m = metal(kind, col, dark)
        mem = metal(kind + 'm', tuple(x * 0.5 for x in col), tuple(x * 0.5 for x in dark))
        eye = bpy.data.materials.new('eye'); eye.diffuse_color = (0, 0, 0, 1)
        eb = eye.node_tree.nodes['Principled BSDF']; eb.inputs['Base Color'].default_value = (0.02, 0.02, 0.02, 1); eb.inputs['Roughness'].default_value = 0.15
        for o in parts: o.data.materials.append(eye if o.get('eye') else mem if o.get('membrane') else m)
        png = f'/tmp/dragon_{kind}.png'
        sc.render.filepath = png; bpy.ops.render.render(write_still=True)
        out = os.path.join(OUT, f'{kind}.webp')
        subprocess.run(['python3', '-c', f"from PIL import Image; im = Image.open('{png}').resize(({PX // 2}, {PX // 2}), Image.LANCZOS).convert('RGBA'); r, g, b, al = im.split(); Image.merge('RGBA', [c.point(lambda x: round(x * {SHADE.get(kind, 1)})) for c in (r, g, b)] + [al]).save('{out}', quality=88, method=6)"], check=True)
        print('wrote', out)


main()
