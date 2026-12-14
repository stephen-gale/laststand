# The dragon family's shared kit (whelps, drakes and the dragon): a winged quadruped built headless in Blender from
# new geometry on a rig of its own, with its own clips. Neither pack has the body plan: KayKit has no dragon at all, and
# Quaternius's are chibi flyers with no legs (Ultimate Monsters' Dragon and Dragon Evolved) or dinosaurs whose FBX rigs
# come through at scale 200 with their foot bones cut loose from the legs and no flinch (Animated Dinosaurs). A dragon
# needs a wing on each shoulder as well as four legs, so the rig and clips are made here, once, for all three.
#
# A creature script (whelp.py, drake.py, dragon.py) gives the joints (P) and the palette (PAL) and calls build().
# What build() does:
#   1. the rig: root, hips, chest, a neck chain, head and jaw, a tail chain, four legs, and on each shoulder a wing
#      (arm, forearm and four fingers);
#   2. the body: lofted tubes with elliptical sections (the trunk from tail tip to neck, the head and jaw, the legs),
#      smoothed with one level of subdivision; horns, back spikes, the tail's spiked club, teeth and claws as sharp
#      cones; each wing a thick leading arm, finger spars and a solid membrane between them with a scalloped edge;
#   3. weights: every vertex to its nearest bones (of the few each part may follow), by distance;
#   4. the texture: everything joined, unwrapped, and its position, normal, ambient occlusion and each part's own
#      coordinates (along and round the body, along and across the wing) baked to images, then painted texel by texel
#      in numpy: dark along the spine, the main colour down the flanks, banded belly plates, rows of scales, painted top
#      light and occlusion in the creases, veined membranes paler to the edge, horns and claws dark at the root and
#      pale to the tip. One textured material; the eyes a second, glowing (named <mob>_glow, kept out of the hit flash);
#   5. clips, keyed bone by bone: Idle (breathing, wings flexing, tail swaying), Run (a trot, wings beating), Bite (a
#      rear back, the strike at 55%, the jaw snapping), Hit (a flinch) and Death (rolled onto its side, wings slumped);
#   6. export: the GLB with every clip, the .blend and the texture.
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
TAU = math.pi * 2

def ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def sm(t):  # smoothstep on a float
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# Regions (the 'reg' UV's u, as region / 16): what each part is painted as.
R_TRUNK, R_LIMB, R_HEAD, R_JAW, R_MEMBRANE, R_SPAR, R_HORN, R_TOOTH, R_SPIKE, R_MOUTH, R_CLUB = range(11)
# (and for the dragonkin who wear and carry things)
R_GOLD, R_CLOTH, R_LEATHER, R_WOOD, R_STEEL = range(11, 16)

# ---------------------------------------------------------------- the rig
def make_rig(name, P):
    """Bones from the joints in P (front is -Y, up is Z, the origin on the ground under the middle of the body)."""
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
        return b
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', P['hips'], P['mid'], 'root')
    bone('chest', P['mid'], P['chest'], 'hips')
    nk = P['neck']; prev = 'chest'
    for i in range(len(nk) - 1):
        bone(f'neck_{i}', nk[i], nk[i + 1], prev); prev = f'neck_{i}'
    bone('head', nk[-1], V(nk[-1]) + V(P['head_dir']).normalized() * P['head_len'], prev)
    bone('jaw', P['jaw'][0], P['jaw'][1], 'head')
    tl = P['tail']; prev = 'hips'
    for i in range(len(tl) - 1):
        bone(f'tail_{i}', tl[i], tl[i + 1], prev); prev = f'tail_{i}'
    for s, X in (('L', 1), ('R', -1)):
        m = lambda p: (p[0] * X, p[1], p[2])
        L = P['back_leg']
        bone(f'thigh.{s}', m(L[0]), m(L[1]), 'hips'); bone(f'shin.{s}', m(L[1]), m(L[2]), f'thigh.{s}')
        bone(f'foot.{s}', m(L[2]), m(L[3]), f'shin.{s}'); bone(f'toe.{s}', m(L[3]), m(L[4]), f'foot.{s}')
        F = P['front_leg']
        bone(f'upperarm.{s}', m(F[0]), m(F[1]), 'chest'); bone(f'forearm.{s}', m(F[1]), m(F[2]), f'upperarm.{s}')
        bone(f'hand.{s}', m(F[2]), m(F[3]), f'forearm.{s}'); bone(f'fingers.{s}', m(F[3]), m(F[4]), f'hand.{s}')
        W = P['wing']
        bone(f'wing1.{s}', m(W[0]), m(W[1]), 'chest'); bone(f'wing2.{s}', m(W[1]), m(W[2]), f'wing1.{s}')
        for i, tip in enumerate(P['fingers']):
            bone(f'finger{i}.{s}', m(W[2]), m(tip), f'wing2.{s}')
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type = 'STICK'
    return rig

def bone_segs(rig):
    return {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}

# ---------------------------------------------------------------- parts
class Part:
    """Geometry with per-corner coordinates (par: along, round; reg: region, extra) and per-vertex bone candidates."""
    def __init__(self, name, smooth=False, subdiv=False):
        self.name, self.smooth, self.subdiv = name, smooth, subdiv
        self.verts, self.faces, self.par, self.reg, self.cand, self.fixed = [], [], [], [], [], []
    def add(self, verts, faces, par, region, bones, extra=0.0, fixed=None):
        base = len(self.verts)
        self.verts += [V(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.par += par
        self.reg += [[(region / 16 + 1 / 32, extra)] * len(f) for f in faces]
        self.cand += [bones] * len(verts)
        self.fixed += [fixed] * len(verts)

def loft(part, pts, rads, region, bones, sides=10, s0=0.0, s1=1.0, up=(0, 0, 1), cap0=True, cap1=True, extra=0.0,
         twist=0.0, bulge=None):
    """A tube through pts with elliptical sections rads[i] = (side radius, up radius) (or a number); a radius of 0 makes
    a point. par: u along (s0 to s1), v round (0 on top, 0.5 underneath). bulge(i, ang) -> scale, to shape sections."""
    pts = [V(p) for p in pts]; up = V(up)
    n = len(pts)
    verts, faces, par, rings = [], [], [], []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(up)
        if a.length < 1e-4: a = d.cross(V(0, -1, 0))
        a.normalize(); b = a.cross(d).normalized()
        r = rads[i]; rx, rz = (r, r) if not isinstance(r, (tuple, list)) else r
        if rx == 0 and rz == 0:
            verts.append(p); rings.append(None); continue
        ring = []
        for k in range(sides):
            th = TAU * k / sides + twist
            sc = bulge(i, th) if bulge else 1.0
            verts.append(p + (b * math.cos(th) * rz + a * math.sin(th) * rx) * sc); ring.append(len(verts) - 1)
        rings.append(ring)
    def su(i): return s0 + (s1 - s0) * i / (n - 1)
    for i in range(n - 1):
        A, B = rings[i], rings[i + 1]
        for k in range(sides):
            k2 = (k + 1) % sides
            ua, ub = su(i), su(i + 1); va, vb = k / sides, (k + 1) / sides
            if A is None:
                pa = _pt_index(rings, i, verts, pts)
                faces.append((pa, B[k2], B[k])); par.append([(ua, (va + vb) / 2), (ub, vb), (ub, va)])
            elif B is None:
                pb = _pt_index(rings, i + 1, verts, pts)
                faces.append((A[k], A[k2], pb)); par.append([(ua, va), (ua, vb), (ub, (va + vb) / 2)])
            else:
                faces.append((A[k], A[k2], B[k2], B[k])); par.append([(ua, va), (ua, vb), (ub, vb), (ub, va)])
    if cap0 and rings[0] is not None:
        faces.append(tuple(reversed(rings[0]))); par.append([(s0, 0.5)] * sides)
    if cap1 and rings[-1] is not None:
        faces.append(tuple(rings[-1])); par.append([(s1, 0.5)] * sides)
    part.add(verts, faces, par, region, bones, extra)
    return pts

def _pt_index(rings, i, verts, pts):
    # the index (within this loft's verts) of the single vertex standing for ring i
    idx = 0
    for j, r in enumerate(rings):
        if j == i: return idx
        idx += len(r) if r else 1
    raise IndexError

def bez(p0, p1, p2, n):
    p0, p1, p2 = V(p0), V(p1), V(p2)
    return [p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t for t in (i / (n - 1) for i in range(n))]

def cone(part, root, tip, r, bones, region=R_HORN, sides=6, bend=None, n=5, flat=1.0, up=(0, 0, 1), r_end=0.0):
    """A curved, tapering horn, spike, claw or tooth: root to tip, bent toward `bend` (a point the curve leans to)."""
    root, tip = V(root), V(tip)
    mid = (root + tip) / 2 + (V(bend) if bend is not None else V(0, 0, 0))
    pts = bez(root, mid, tip, n)
    rads = [(r * (1 - i / (n - 1)) ** 0.9 * flat, r * (1 - i / (n - 1)) ** 0.9) for i in range(n)]
    rads[-1] = r_end
    loft(part, pts, rads, region, bones, sides=sides, up=up, cap1=False)

# ---------------------------------------------------------------- wings
def wing(mem, spar, P, side_bones, region_extra=0.0, grid=(6, 4), sag=0.28, th=0.025, spar_r=(0.07, 0.03)):
    """The left wing (mirrored for the right when built): spars along the arm and each finger, and the membrane between
    finger and finger, and between the last finger and the body, each panel's trailing edge scalloped toward the wrist."""
    W = [V(p) for p in P['wing']]; tips = [V(p) for p in P['fingers']]; att = V(P['wing_attach'])
    wr = W[2]
    r0, r1 = spar_r
    # the arm: thick at the shoulder, a knuckle at the elbow and wrist, a hook of a thumb at the wrist
    loft(spar, [W[0], (W[0] + W[1]) / 2, W[1], (W[1] + W[2]) / 2, W[2]], [r0 * 1.3, r0, r0 * 1.1, r0 * 0.8, r0 * 0.95],
         R_SPAR, ['wing1.L', 'wing2.L', 'chest'], sides=7, up=(0, 1, 0))
    thumb_dir = (W[2] - W[1]).normalized()
    cone(spar, wr, wr + thumb_dir * r0 * 5 + V(0, -r0 * 2, r0 * 2), r0 * 0.6, ['wing2.L'], region=R_HORN, sides=5,
         bend=V(0, -r0, -r0 * 2))
    for i, t in enumerate(tips):
        b = f'finger{i}.L'
        loft(spar, [wr, wr + (t - wr) * 0.5, t], [r1 * 1.3, r1, 0], R_SPAR, [b], sides=5, up=(0, 1, 0), cap1=False)
    nu, nv = grid
    def panel(A, B, bones, idx, sag_k=sag):
        """A membrane panel between edge curve A(u) and edge curve B(u) (u from the wrist out), sagging at the far end."""
        verts, faces, par = [], [], []
        for iu in range(nu + 1):
            u = iu / nu
            for iv in range(nv + 1):
                v = iv / nv
                p = A(u) * (1 - v) + B(u) * v
                # scallop: the trailing edge pulled in toward the wrist between the two spars
                p = p + (wr - p) * (sag_k * math.sin(math.pi * v) * u ** 2.2)
                verts.append(p)
        for iu in range(nu):
            for iv in range(nv):
                a = iu * (nv + 1) + iv
                faces.append((a, a + 1, a + nv + 2, a + nv + 1))
                par.append([(iu / nu, (idx + iv / nv) / 8), (iu / nu, (idx + (iv + 1) / nv) / 8),
                            ((iu + 1) / nu, (idx + (iv + 1) / nv) / 8), ((iu + 1) / nu, (idx + iv / nv) / 8)])
        mem.add(verts, faces, par, R_MEMBRANE, bones, region_extra)
    for i in range(len(tips) - 1):
        t0, t1 = tips[i], tips[i + 1]
        panel(lambda u, t0=t0: wr + (t0 - wr) * u, lambda u, t1=t1: wr + (t1 - wr) * u,
              ['wing2.L', f'finger{i}.L', f'finger{i + 1}.L'], i)
    # the last panel: from the last finger round to the body (along the arm back to the shoulder, then to the hip)
    tl = tips[-1]
    def arm_curve(u):  # wrist (u=0) back along the arm to the shoulder (u=1)
        return W[2] + (W[1] - W[2]) * (u * 2) if u < 0.5 else W[1] + (W[0] - W[1]) * ((u - 0.5) * 2)
    def edge_curve(u):  # the last finger's tip (u=0) along the trailing edge to the body (u=1), sagging inward
        p = tl + (att - tl) * u
        return p + (W[1] - p) * (0.22 * math.sin(math.pi * u))
    verts, faces, par = [], [], []
    for iu in range(nu + 1):
        u = iu / nu
        for iv in range(nv + 1):
            v = iv / nv
            verts.append(arm_curve(u) * (1 - v) + edge_curve(u) * v)
    for iu in range(nu):
        for iv in range(nv):
            a = iu * (nv + 1) + iv
            faces.append((a, a + 1, a + nv + 2, a + nv + 1))
            idx = len(tips) - 1
            par.append([(iv / nv, (idx + iu / nu) / 8), (min(1, (iv + 1) / nv), (idx + iu / nu) / 8),
                        (min(1, (iv + 1) / nv), (idx + (iu + 1) / nu) / 8), (iv / nv, (idx + (iu + 1) / nu) / 8)])
    mem.add(verts, faces, par, R_MEMBRANE, ['wing1.L', 'wing2.L', f'finger{len(tips) - 1}.L', 'chest', 'hips'], region_extra)

# ---------------------------------------------------------------- building objects
def mirror_name(b):
    return b.replace('.L', '.R') if b.endswith('.L') else (b[:-2] + '.r' if b.endswith('.l') else b)

def build_part(part, rig, segs, mat, mirror=False, solidify=0.0):
    me = bpy.data.meshes.new(part.name + ('_R' if mirror else ''))
    vs = [V(-p.x, p.y, p.z) if mirror else p for p in part.verts]
    fs = [tuple(reversed(f)) for f in part.faces] if mirror else part.faces
    me.from_pydata([tuple(v) for v in vs], [], fs)
    for lname, data in (('par', part.par), ('reg', part.reg)):
        uvl = me.uv_layers.new(name=lname)
        for p, fu in zip(me.polygons, data):
            fu = list(reversed(fu)) if mirror else fu
            for k, li in enumerate(p.loop_indices): uvl.data[li].uv = fu[k]
    me.materials.append(mat)
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    # weights: each vertex to its nearest candidate bones, by distance
    groups = {}
    for vi, (p, cands, fx) in enumerate(zip(vs, part.cand, part.fixed)):
        if fx:
            ws = fx
        else:
            ds = []
            for b in cands:
                b = mirror_name(b) if mirror else b
                h, t = segs[b]; ht = t - h
                k = max(0.0, min(1.0, (p - h).dot(ht) / max(1e-9, ht.length_squared)))
                ds.append((max(0.015, (p - (h + ht * k)).length), b))
            ds.sort()
            ws = {b: 1 / d ** 5 for d, b in ds[:3]}
            tot = sum(ws.values()); ws = {b: w / tot for b, w in ws.items() if w / tot > 0.04}
            tot = sum(ws.values()); ws = {b: w / tot for b, w in ws.items()}
        for b, w in ws.items():
            b = mirror_name(b) if (mirror and fx) else b
            g = groups.get(b) or ob.vertex_groups.new(name=b); groups[b] = g
            g.add([vi], w, 'REPLACE')
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = part.smooth
    if part.subdiv:
        m = ob.modifiers.new('Sub', 'SUBSURF'); m.levels = 1; m.render_levels = 1
    if solidify:
        m = ob.modifiers.new('Solid', 'SOLIDIFY'); m.thickness = solidify; m.offset = 0
    for m in list(ob.modifiers):
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier=m.name)
    return ob

def join(obs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = name; ob.data.name = name
    return ob

def eyes(name, P, rig, mat, segs):
    """Each eye a squashed ball set into the brow, glowing, on the head bone."""
    obs = []
    S = Matrix(((-1, 0, 0), (0, 1, 0), (0, 0, 1)))
    for X in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=1)
        ob = bpy.context.active_object; ob.name = f'{name}_Eye_{"L" if X > 0 else "R"}'
        c, (rx, ry, rz) = V(P['eye'][0]), P['eye'][1]
        if len(P['eye']) > 3:
            M = P['eye'][3].copy()
            if X < 0: M = S @ M @ S
            ob.matrix_world = Matrix.Translation((c.x * X, c.y, c.z)) @ M.to_4x4() @ Matrix.Diagonal((rx, ry, rz, 1))
        else:
            ob.scale = (rx, ry, rz); ob.location = (c.x * X, c.y, c.z)
            ob.rotation_euler = (0, 0, -X * P['eye'][2])
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        ob.data.materials.clear(); ob.data.materials.append(mat)
        g = ob.vertex_groups.new(name='head'); g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
        for p in ob.data.polygons: p.use_smooth = True
        obs.append(ob)
        if len(P['eye']) > 3:
            # a slit pupil standing upright in the eye's face, so it reads as an eye, not a lamp
            bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=6, radius=1)
            pu = bpy.context.active_object; pu.name = ob.name + '_Pupil'
            Mp = P['eye'][3].copy()
            if X < 0: Mp = S @ Mp @ S
            n_ = Mp.col[0]
            pu.matrix_world = (Matrix.Translation(V(c.x * X, c.y, c.z) + n_ * rx * 0.72) @ Mp.to_4x4()
                               @ Matrix.Diagonal((rx * 0.35, ry * 0.16, rz * 0.82, 1)))
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            pu.data.materials.clear(); pu.data.materials.append(pupil_mat(name))
            g = pu.vertex_groups.new(name='head'); g.add(list(range(len(pu.data.vertices))), 1.0, 'REPLACE')
            obs.append(pu)
    return join(obs, f'{name}_Eyes')

def pupil_mat(name):
    m = bpy.data.materials.get(f'{name}_pupil')
    if m: return m
    m = bpy.data.materials.new(f'{name}_pupil'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.02, 0.01, 0.01, 1); b.inputs['Roughness'].default_value = 0.3
    return m

# ---------------------------------------------------------------- baking and painting
def bake_maps(ob, res):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 1
    me = ob.data
    uv = me.uv_layers.new(name='UVMap')
    me.uv_layers.active = uv; uv.active_render = True
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.006, area_weight=0.0, scale_to_bounds=True)
    bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    mat = bpy.data.materials.new('bake'); mat.use_nodes = True
    nt = mat.node_tree; nodes, links = nt.nodes, nt.links
    for n in list(nodes): nodes.remove(n)
    out = nodes.new('ShaderNodeOutputMaterial'); em = nodes.new('ShaderNodeEmission')
    links.new(em.outputs[0], out.inputs[0])
    tex = nodes.new('ShaderNodeTexImage'); nodes.active = tex
    geo = nodes.new('ShaderNodeNewGeometry')
    upar = nodes.new('ShaderNodeUVMap'); upar.uv_map = 'par'
    ureg = nodes.new('ShaderNodeUVMap'); ureg.uv_map = 'reg'
    sp1 = nodes.new('ShaderNodeSeparateXYZ'); sp2 = nodes.new('ShaderNodeSeparateXYZ'); cmb = nodes.new('ShaderNodeCombineXYZ')
    links.new(upar.outputs[0], sp1.inputs[0]); links.new(ureg.outputs[0], sp2.inputs[0])
    links.new(sp1.outputs[0], cmb.inputs[0]); links.new(sp1.outputs[1], cmb.inputs[1]); links.new(sp2.outputs[0], cmb.inputs[2])
    sp3 = nodes.new('ShaderNodeSeparateXYZ'); cmb2 = nodes.new('ShaderNodeCombineXYZ')
    links.new(ureg.outputs[0], sp3.inputs[0]); links.new(sp3.outputs[1], cmb2.inputs[0])
    saved = list(me.materials); me.materials.clear(); me.materials.append(mat)
    for p in me.polygons: p.material_index = 0
    maps = {}
    for key, src in (('pos', geo.outputs['Position']), ('nor', geo.outputs['Normal']), ('par', cmb.outputs[0]), ('ext', cmb2.outputs[0]), ('ao', None)):
        img = bpy.data.images.new(f'bake_{key}', res, res, float_buffer=True, alpha=True)
        img.colorspace_settings.name = 'Non-Color'
        img.generated_color = (0, 0, 0, 0)
        tex.image = img
        if src is None:
            s.cycles.samples = 48
            for l in list(em.inputs[0].links): links.remove(l)
            bpy.ops.object.bake(type='AO', margin=6, use_clear=True)
            s.cycles.samples = 1
        else:
            for l in list(em.inputs[0].links): links.remove(l)
            links.new(src, em.inputs[0])
            bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True)
        maps[key] = np.array(img.pixels[:], dtype=np.float32).reshape(res, res, 4)
        bpy.data.images.remove(img)
    me.materials.clear()
    for m in saved: me.materials.append(m)
    bpy.data.materials.remove(mat)
    return maps

def blotch(h, w, rng, cells=(8, 8), amt=0.06):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

def rgb(*c): return np.array(c, dtype=np.float32) / 255

def paint(maps, PAL, opts):
    """The hand-painted texture, texel by texel, from the baked maps."""
    pos, nor, par, ext, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ext', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t = par[..., 0], par[..., 1]
    nz = nor[..., 2]
    aov = ao[..., 0]
    rng = np.random.default_rng(opts.get('seed', 3))
    def mx(a, b, k):
        k = k[..., None] if np.ndim(k) == 2 else k
        return a * (1 - k) + b * k
    out = np.zeros((H, W, 3), dtype=np.float32)
    col = np.broadcast_to(PAL['main'], (H, W, 3)).copy()
    # -- the skin (the trunk, head, jaw and limbs): dark along the spine, the main colour on the flanks, the belly's
    #    banded plates underneath (the trunk and throat), staggered rows of scales
    round_ = np.abs(((t + 0.5) % 1.0) - 0.5) * 2          # 0 on top, 1 underneath
    dors = 1 - ss(0.0, 0.35, round_)
    skin = mx(PAL['main'], PAL['light'], ss(0.25, 0.75, round_))
    skin = mx(skin, PAL['dark'], dors * 0.85)
    belly_k = ss(0.68, 0.8, round_)
    is_trunk = (reg == R_TRUNK); is_head = (reg == R_HEAD) | (reg == R_JAW)
    nplates = opts.get('plates', 30)
    pv = (s * nplates) % 1.0
    plate = mx(PAL['belly_d'], PAL['belly'], ss(0.0, 0.55, pv)) * (1 - 0.35 * ss(0.82, 1.0, pv))[..., None]
    bel = belly_k * (is_trunk & (s > opts.get('belly_from', 0.15)) & (s < opts.get('belly_to', 0.95)))
    jaw_bel = ss(0.6, 0.75, round_) * (reg == R_JAW)
    skin = mx(skin, plate, bel.astype(np.float32))
    skin = mx(skin, mx(PAL['belly_d'], PAL['belly'], 0.7 * np.ones_like(s)), jaw_bel.astype(np.float32))
    # scales: rows of soft crescents (big enough to read, no fine noise)
    rows, colsn = opts.get('scale_rows', 60), opts.get('scale_cols', 14)
    rv = s * rows; row = np.floor(rv); fv = rv - row
    cu = t * colsn + 0.5 * (row % 2); fu = cu - np.floor(cu)
    sd = np.sqrt(((fu - 0.5) * 1.5) ** 2 + (fv * 0.9) ** 2)
    scale_sh = 0.8 + 0.2 * ss(0.1, 0.7, fv) - 0.14 * ss(0.55, 0.75, sd)
    scale_sh = np.where(bel > 0.5, 1.0, scale_sh)
    skin = skin * scale_sh[..., None]
    # a dark ridge stripe down the spine
    skin = mx(skin, PAL['dark'] * 0.7, (1 - ss(0.0, 0.08, round_)) * 0.6 * (is_trunk | is_head))
    is_skin = (reg == R_TRUNK) | (reg == R_LIMB) | is_head
    col = np.where(is_skin[..., None], skin, col)
    # -- the face: the mouth's inside (palate and the jaw's top) dark, a dark lip line along the upper jaw's edge, a
    #    shadowed socket round each eye and the nostrils' holes (by position on the head: opts['face'])
    is_up = (reg == R_HEAD)
    col = mx(col, PAL['mouth'], (ss(0.8, 0.88, round_) * is_up * ss(0.35, 0.5, s) * (1 - ss(0.82, 0.9, s))).astype(np.float32))
    lip = (1 - ss(0.0, 0.035, np.abs(round_ - opts.get('lip', 0.7)))) * is_up * ss(0.3, 0.45, s)
    col = mx(col, PAL['mouth'] * 0.8, (lip * 0.85).astype(np.float32))
    col = mx(col, PAL['mouth'], ((1 - ss(0.2, 0.32, round_)) * (reg == R_JAW)).astype(np.float32))
    fc = opts.get('face')
    if fc:
        P3 = pos[..., :3]
        for e in fc['eyes']:
            d = np.linalg.norm(P3 - np.array(e, dtype=np.float32), axis=2)
            col = mx(col, PAL['dark'] * 0.55, (0.8 * (1 - ss(fc['eye_r'] * 0.75, fc['eye_r'] * 1.25, d)) * is_head).astype(np.float32))
        for nz_ in fc['nose']:
            d = np.linalg.norm(P3 - np.array(nz_, dtype=np.float32), axis=2)
            col = mx(col, PAL['mouth'] * 0.6, ((1 - ss(fc['nose_r'] * 0.6, fc['nose_r'] * 1.2, d)) * is_head).astype(np.float32))
    # -- membranes: veined, darker by the arm and body, paler and warmer toward the trailing edge, a dark rim
    across = (t * 8) % 1.0
    m_u = s
    mem = mx(PAL['mem_d'], PAL['mem'], ss(0.05, 0.9, m_u))
    mem = mx(mem, PAL['mem_l'], ss(0.75, 1.0, m_u) * 0.5)
    vein = (1 - ss(0.0, 0.045, np.abs(across - 0.5))) * 0.0 + (1 - ss(0.0, 0.06, np.minimum(across, 1 - across)))
    mem = mx(mem, PAL['mem_d'] * 0.75, vein * 0.55)
    mem = mx(mem, PAL['mem_d'] * 0.6, ss(0.93, 1.0, m_u) * 0.6)
    col = np.where((reg == R_MEMBRANE)[..., None], mem, col)
    # -- spars: the skin's dark, with pale knuckle bands
    spar = mx(PAL['dark'], PAL['main'], ss(0.3, 0.8, round_) * 0.6)
    col = np.where((reg == R_SPAR)[..., None], spar, col)
    # -- horns, claws, teeth and spikes: dark at the root, pale toward the tip, ringed grooves on the horns
    hr = mx(PAL['horn_d'], PAL['horn'], ss(0.0, 0.85, s))
    hr = hr * (1 - 0.18 * ss(0.75, 0.95, (s * 6) % 1.0) * (s < 0.7))[..., None]
    hr = mx(hr, PAL['horn_l'], ss(0.6, 1.0, round_) * 0.0 + ss(0.8, 1.0, s) * 0.6)
    col = np.where((reg == R_HORN)[..., None], hr, col)
    th = mx(PAL['tooth_d'], PAL['tooth'], ss(0.0, 0.6, s))
    col = np.where((reg == R_TOOTH)[..., None], th, col)
    sp = mx(PAL['spike_d'], PAL['spike'], ss(0.1, 1.0, s))
    col = np.where((reg == R_SPIKE)[..., None], sp, col)
    col = np.where((reg == R_CLUB)[..., None], mx(PAL['dark'], PAL['spike_d'], ss(0.3, 1.0, s)), col)
    col = np.where((reg == R_MOUTH)[..., None], np.broadcast_to(PAL['mouth'], (H, W, 3)), col)
    if 'gold' in PAL:
        # gold armour: dark in the hollows, polished on the tops, a bright glint where it turns to the light
        g = mx(PAL['gold_d'], PAL['gold'], ss(-0.6, 0.8, nz)) + (0.25 * ss(0.75, 0.95, nz))[..., None]
        col = np.where((reg == R_GOLD)[..., None], g, col)
        # cloth: folds hanging down it (soft stripes across), darker toward the hem
        fold = 0.85 + 0.15 * np.sin(t * TAU * 5)
        c = mx(PAL['cloth'], PAL['cloth_d'], ss(0.5, 1.0, s)) * fold[..., None]
        col = np.where((reg == R_CLOTH)[..., None], c, col)
        c = mx(PAL['leather_d'], PAL['leather'], ss(-0.5, 0.8, nz))
        col = np.where((reg == R_LEATHER)[..., None], c, col)
        band = ss(0.0, 0.05, (s * 7) % 1.0) * (1 - ss(0.12, 0.17, (s * 7) % 1.0))
        c = mx(PAL['wood_d'], PAL['wood'], 0.5 + 0.5 * np.cos((t - 0.2) * TAU))
        c = mx(c, PAL['gold_d'], band)
        col = np.where((reg == R_WOOD)[..., None], c, col)
        c = mx(PAL['steel_d'], PAL['steel'], ss(0.0, 1.0, s)) + (0.3 * ss(0.85, 1.0, round_))[..., None]
        col = np.where((reg == R_STEEL)[..., None], c, col)
    # -- painted light: tops lit, undersides shaded; occlusion in the creases; a light rim on the upper edges
    light = 0.78 + 0.3 * np.clip(nz, -1, 1)
    light = np.where((reg == R_MEMBRANE), 0.9 + 0.12 * np.abs(nz), light)
    occ = 0.42 + 0.58 * np.clip(aov, 0, 1) ** 1.2
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

def finish_material(name, col, res, out_dir):
    img = bpy.data.images.new(f'{name}_texture', res, res, alpha=False)
    rgba = np.concatenate([col, np.ones((res, res, 1), dtype=np.float32)], axis=2)
    img.pixels[:] = rgba.ravel()
    img.filepath_raw = f'{out_dir}/{name}_texture.png'; img.file_format = 'PNG'; img.save()
    img.pack()
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; bsdf = nt.nodes['Principled BSDF']
    tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = img
    nt.links.new(tex.outputs[0], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Metallic'].default_value = 0.0
    return mat

def glow_material(name, colour, strength=2.0):
    mat = bpy.data.materials.new(f'{name}_glow'); mat.use_nodes = True
    b = mat.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*colour, 1)
    b.inputs['Emission Color'].default_value = (*colour, 1); b.inputs['Emission Strength'].default_value = strength
    return mat

# ---------------------------------------------------------------- clips
class Poser:
    def __init__(self, rig):
        self.rig = rig
        self.M = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
    def q(self, bone, rots):
        """rots: [(world axis, angle)], applied in order, about the bone's rest frame -> a local quaternion."""
        R = Matrix.Identity(3)
        for ax, ang in rots:
            R = Matrix.Rotation(ang, 3, V(ax)) @ R
        M = self.M[bone]
        return (M.inverted() @ R @ M).to_quaternion()
    def loc(self, bone, off):
        return self.M[bone].inverted() @ V(off)

def key_clip(rig, name, frames, fn, poser):
    """fn(t) -> {bone: ([(axis, angle)...], offset or None)} for t in [0, 1]; keyed on every frame."""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for f in range(frames + 1):
        t = f / frames
        pose = fn(t)
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            rots, off = pose.get(pb.name, ([], None))
            pb.rotation_quaternion = poser.q(pb.name, rots) if rots else Quaternion()
            pb.location = poser.loc(pb.name, off) if off is not None else V(0, 0, 0)
            pb.keyframe_insert('rotation_quaternion', frame=f)
            if pb.name in ('root', 'hips'): pb.keyframe_insert('location', frame=f)
    return act

X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)

def merge(*poses):
    out = {}
    for p in poses:
        for b, (rots, off) in p.items():
            r0, o0 = out.get(b, ([], None))
            o = (V(o0) if o0 is not None else V(0, 0, 0)) + (V(off) if off is not None else V(0, 0, 0)) if (o0 is not None or off is not None) else None
            out[b] = (r0 + list(rots), o)
    return out

def dragon_clips(rig, P, A):
    """The five clips, from the creature's joints P and its animation settings A."""
    poser = Poser(rig)
    nN = len(P['neck']) - 1; nT = len(P['tail']) - 1; nF = len(P['fingers'])
    rad = math.radians
    def wings(spread, flap, fold=0.0, sweep=0.0):
        """Both wings: raised by `spread` + `flap` (degrees, up), folded by `fold` (0 open, 1 closed) and swept back."""
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            up = rad(spread + flap)
            d[f'wing1.{s}'] = ([(Y_, -X * up), (Z_, X * rad(sweep))], None)
            d[f'wing2.{s}'] = ([(Y_, -X * rad(flap * 0.5)), (Z_, X * rad(35) * fold)], None)
            for i in range(nF):
                d[f'finger{i}.{s}'] = ([(Z_, X * rad(25 + 10 * i) * fold), (Y_, -X * rad(flap * 0.3))], None)
        return d
    def base():
        return wings(A['wing_spread'], 0, A['wing_fold'], A['wing_sweep'])
    def tail_sway(amp, ph, lift=0.0):
        return {f'tail_{i}': ([(Z_, rad(amp) * (0.4 + 0.15 * i) * math.sin(ph - i * 0.7)), (X_, rad(lift))], None) for i in range(nT)}
    def neck(pitch, yaw=0.0):
        d = {f'neck_{i}': ([(X_, rad(pitch) / nN), (Z_, rad(yaw) / nN)], None) for i in range(nN)}
        return d
    # Idle: breathing, the wings easing, the tail swaying, the head looking a little about
    def idle(t):
        ph = TAU * t
        return merge(base(), wings(0, 4 * math.sin(ph), 0.05 * math.sin(ph)), tail_sway(6, ph),
                     neck(3 * math.sin(ph), 8 * math.sin(ph * 1)), {'head': ([(X_, rad(-3 * math.sin(ph + 1)))], None)},
                     {'chest': ([(X_, rad(-1.5 * math.sin(ph)))], None), 'hips': ([], (0, 0, 0.01 * A['size'] * math.sin(ph)))},
                     {'jaw': ([(X_, rad(4 + 3 * math.sin(ph)))], None)})
    key_clip(rig, 'Idle', 48, idle, poser)
    # Run: a trot (each back leg with the front leg across from it), the body bobbing, the wings beating
    def run(t):
        ph = TAU * t; d = {}
        for s, X, ofs in (('L', 1, 0.0), ('R', -1, math.pi)):
            pb, pf = ph + ofs, ph + ofs + math.pi
            d[f'thigh.{s}'] = ([(X_, rad(-28) * math.sin(pb))], None)
            d[f'shin.{s}'] = ([(X_, rad(30) * max(0, math.sin(pb + 1.2)))], None)
            d[f'foot.{s}'] = ([(X_, rad(-20) * max(0, math.sin(pb + 1.6)))], None)
            d[f'upperarm.{s}'] = ([(X_, rad(-30) * math.sin(pf))], None)
            d[f'forearm.{s}'] = ([(X_, rad(-40) * max(0, math.sin(pf + 1.3)))], None)
            d[f'hand.{s}'] = ([(X_, rad(25) * max(0, math.sin(pf + 1.8)))], None)
        bob = 0.04 * A['size'] * math.cos(2 * ph)
        return merge(base(), d, wings(0, A['run_flap'] * math.sin(ph), -0.08), tail_sway(10, ph * 1, 0),
                     neck(-6 + 4 * math.cos(2 * ph)), {'hips': ([(X_, rad(2) * math.cos(2 * ph))], (0, 0, bob))},
                     {'jaw': ([(X_, rad(8))], None)})
    key_clip(rig, 'Run', 16, run, poser)
    # Bite: rear back with the jaw opening (to 45%), the strike and snap (55%), back to rest
    def bite(t):
        wind = sm(t / 0.45) * (1 - sm((t - 0.45) / 0.1))
        strike = sm((t - 0.45) / 0.1) * (1 - sm((t - 0.65) / 0.35))
        jaw = rad(A['jaw_open']) * (sm(t / 0.4) * (1 - sm((t - 0.5) / 0.06)) + 0.25 * strike)
        return merge(base(), wings(A['bite_flare'] * wind, 0, -0.3 * wind),
                     neck(-24 * wind + 30 * strike), {'head': ([(X_, rad(-15 * wind + 10 * strike))], None)},
                     {'chest': ([(X_, rad(-8 * wind + 6 * strike))], None),
                      'hips': ([], (0, (0.15 * wind - 0.25 * strike) * A['size'], 0.04 * wind * A['size']))},
                     {'jaw': ([(X_, jaw)], None)}, tail_sway(12, TAU * t, 0))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Hit: a flinch, the head thrown back and aside, the wings flaring
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge(base(), wings(14 * e, 0, -0.2 * e), neck(-18 * e, 14 * e), {'head': ([(X_, rad(-12 * e))], None)},
                     {'chest': ([(X_, rad(-6 * e)), (Y_, rad(5 * e))], None), 'hips': ([], (0, 0.12 * e * A['size'], 0))},
                     {'jaw': ([(X_, rad(20 * e))], None)}, tail_sway(14 * e, 1.0))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the legs give way and splay, the body slumps onto its belly and rolls a little onto one side, the neck
    # flops to the ground, the tail goes limp and the wings fall open across the ground
    def death(t):
        k = sm(t / 0.6); k2 = sm((t - 0.25) / 0.6)
        d = {}
        for s, X in (('L', 1), ('R', -1)):
            d[f'thigh.{s}'] = ([(Y_, -X * rad(55) * k), (X_, rad(-25) * k)], None); d[f'shin.{s}'] = ([(X_, rad(40) * k)], None)
            d[f'upperarm.{s}'] = ([(Y_, -X * rad(50) * k), (X_, rad(-30) * k)], None); d[f'forearm.{s}'] = ([(X_, rad(-50) * k)], None)
        drop = A['death_drop'] * A['size']
        return merge(base(), d, wings(-A['wing_spread'] - 18 * k2, 0, -0.5 * k2, -10 * k2),
                     {'hips': ([(Y_, rad(14) * k)], (0, 0, -drop * k))},
                     neck(38 * k2, 40 * k2), {'head': ([(X_, rad(10 * k2)), (Y_, rad(25) * k2)], None)},
                     tail_sway(25 * k2, 1.5, 6 * k2), {'jaw': ([(X_, rad(22) * k2)], None)})
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- whole build
def build(name, P, PAL, A, make_parts, out_dir, res=1024, opts=None, eye_colour=(1.0, 0.85, 0.2)):
    opts = opts or {}
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = make_rig(f'{name}_Rig', P)
    segs = bone_segs(rig)
    tmp = bpy.data.materials.new('tmp')
    parts = make_parts(P)  # [(Part, mirrored too?, solidify)]
    obs = []
    for part, both, solid in parts:
        obs.append(build_part(part, rig, segs, tmp, False, solid))
        if both: obs.append(build_part(part, rig, segs, tmp, True, solid))
    body = join(obs, f'{name}_Body')
    maps = bake_maps(body, res)
    col = paint(maps, PAL, dict(opts, face=P.get('_face')))
    mat = finish_material(name, col, res, out_dir)
    body.data.materials.clear(); body.data.materials.append(mat)
    for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])  # (by name each time: removing one moves the rest)
    print('UV layers', [l.name for l in body.data.uv_layers])
    eye = eyes(name, P, rig, glow_material(name, eye_colour, opts.get('eye_glow', 1.0)), segs)
    for ob in (body, eye):
        ob.parent = rig
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eye))
    print(name.upper(), 'triangles', tris, 'bones', len(rig.data.bones))
    dragon_clips(rig, P, A)
    bpy.ops.wm.save_as_mainfile(filepath=f'{out_dir}/{name.lower()}.blend')
    export(rig, [body, eye], f'{out_dir}/{name.lower()}.glb')
    return rig, body, eye

def export(rig, meshes, path):
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('EXPORTED', path, os.path.getsize(path))

# ---------------------------------------------------------------- the standard body (whelp, drake and dragon alike)
def resample(pts, n):
    """A smooth path (Catmull-Rom) through pts, n points evenly spaced along it, and each one's fraction of the way."""
    pts = [V(p) for p in pts]
    dense = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(20):
            t = k / 20
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    dense.append(pts[-1])
    L = [0.0]
    for a, b in zip(dense, dense[1:]): L.append(L[-1] + (b - a).length)
    out, fr = [], []
    for j in range(n):
        target = L[-1] * j / (n - 1)
        k = next(i for i in range(len(L) - 1) if L[i + 1] >= target - 1e-9)
        f = (target - L[k]) / max(1e-9, L[k + 1] - L[k])
        out.append(dense[k] * (1 - f) + dense[k + 1] * f); fr.append(j / (n - 1))
    return out, fr

def keyed(keys, x):
    """Piecewise-linear lookup: keys [(x, value or (a, b))...]."""
    for (x0, a), (x1, b) in zip(keys, keys[1:]):
        if x0 <= x <= x1:
            f = (x - x0) / max(1e-9, x1 - x0)
            if isinstance(a, (tuple, list)): return tuple(a[i] * (1 - f) + b[i] * f for i in range(len(a)))
            return a * (1 - f) + b * f
    return keys[-1][1] if x > keys[-1][0] else keys[0][1]

def standard_parts(P, F):
    """The parts of a dragon-shaped body from its joints P and its features F."""
    neckb = [f'neck_{i}' for i in range(len(P['neck']) - 1)]
    tailb = [f'tail_{i}' for i in range(len(P['tail']) - 1)]
    trunk_bones = ['hips', 'chest'] + neckb + tailb
    skin = Part('Trunk', smooth=True, subdiv=True)
    # the trunk: tail tip, down the tail, the hips, chest and up the neck to the head
    spine = list(reversed(P['tail'])) + [P['mid'], P['chest']] + P['neck'][1:]
    path, fr = resample(spine, F.get('trunk_n', 30))
    rads = [keyed(F['trunk_r'], f) for f in fr]
    loft(skin, path, rads, R_TRUNK, trunk_bones + ['head'], sides=F.get('trunk_sides', 12))
    # the head: a boxy skull and snout (squared sections, flat underneath, a blunt end), a heavy jaw tucked under it
    # and showing below it from the side, a brow ridge jutting over each eye, nostrils raised on the snout's end, and a
    # row of teeth all along the mouth line (WoW's dragons grin even with the mouth shut)
    hb = V(P['neck'][-1]); hd = V(P['head_dir']).normalized(); L = P['head_len']
    up = hd.cross(V(1, 0, 0)).normalized()
    if up.z < 0: up = -up
    side = V(1, 0, 0)
    nsq, flat = F.get('head_square', 2.8), F.get('head_flat', 0.35)
    def sq(th, fl=flat, top=0.0):
        c, s_ = math.cos(th), math.sin(th)
        k = (abs(c) ** nsq + abs(s_) ** nsq) ** (-1 / nsq)
        if c < 0: k *= 1 - fl * abs(c) ** 2
        else: k *= 1 - top * c ** 2
        return k
    def hpt(f): return hb + hd * (L * f) + up * keyed(F['head_lift'], f)
    def surf(f, th, X=1, keys=None, centre=None, fl=flat, top=0.0):
        """A point on the head's (or jaw's) surface: f along it, th round it (0 on top, pi underneath), side X."""
        rx, rz = keyed(keys or F['head_r'], f)
        c = centre if centre is not None else hpt(f)
        k = sq(th, fl, top)
        return c + up * (math.cos(th) * rz * k) + side * (X * math.sin(th) * rx * k)
    hp = [hpt(f) for f, _ in F['head_r']]
    head = Part('Head', smooth=True, subdiv=True)
    loft(head, hp, [r for _, r in F['head_r']], R_HEAD, ['head', neckb[-1]], sides=16, up=tuple(up),
         bulge=lambda i, th: sq(th))
    jw, jh = F.get('jaw_scale', (1.0, 1.0))
    jr = [(f, (r[0] * jw, r[1] * jh)) for f, r in F['jaw_r']]
    j0, j1 = V(P['jaw'][0]), V(P['jaw'][1])
    jdrop = up * (-L * F.get('jaw_drop', 0.0))
    def jpt(g): return j0 + (j1 - j0) * g + jdrop
    jp = [jpt(f) for f, _ in jr]
    jtop = F.get('jaw_top', 0.45)
    loft(head, jp, [r for _, r in jr], R_JAW, ['jaw'], sides=12, up=tuple(up),
         bulge=lambda i, th: sq(th, 0.1, jtop))
    face = P.setdefault('_face', {})
    # the brows: a heavy ridge over each eye, from the snout back past the eye and up into the skull
    ef, eth = F.get('eye_at', (0.3, 0.55))
    er = F.get('eye_r', (0.045, 0.09, 0.05))  # (deep, long, high)
    ec = surf(ef, math.pi * eth)
    en = (ec - hpt(ef)); en = (en - hd * en.dot(hd)).normalized()
    ec = ec - en * er[0] * 0.45
    tilt = math.radians(F.get('eye_tilt', 14))
    ax_l = (hd * math.cos(tilt) + up * math.sin(tilt)).normalized()           # the eye's long axis: back end raised
    ax_l = -ax_l if ax_l.dot(hd) < 0 else ax_l
    ax_h = en.cross(ax_l).normalized()
    if ax_h.dot(up) < 0: ax_h = -ax_h
    M = Matrix((en, ax_l, ax_h)).transposed()
    P['eye'] = (tuple(ec), (er[0], er[1], er[2]), 0.0, M)
    face['eyes'] = [tuple(ec), (-ec.x, ec.y, ec.z)]; face['eye_r'] = max(er) * 1.3
    bs = F.get('brow', 1.0)
    for X in (1, -1):
        e = V(ec.x * X, ec.y, ec.z); n_ = V(en.x * X, en.y, en.z)
        pts = [e + hd * er[1] * 1.8 + up * er[2] * 0.5 - n_ * er[0] * 0.9,
               e + hd * er[1] * 0.9 + up * er[2] * 1.05 - n_ * er[0] * 0.1,
               e - hd * er[1] * 0.2 + up * er[2] * 1.3 + n_ * er[0] * 0.2,
               e - hd * er[1] * 1.3 + up * er[2] * 1.5 + n_ * er[0] * 0.0,
               e - hd * er[1] * 2.4 + up * er[2] * 1.6 - n_ * er[0] * 0.8]
        rr = [(er[2] * 0.35 * bs, er[2] * 0.3 * bs), (er[2] * 0.75 * bs, er[2] * 0.6 * bs), (er[2] * 0.95 * bs, er[2] * 0.75 * bs),
              (er[2] * 0.85 * bs, er[2] * 0.7 * bs), (er[2] * 0.5 * bs, er[2] * 0.45 * bs)]
        loft(head, pts, rr, R_HEAD, ['head'], sides=8, up=tuple(up), s0=0.0, s1=0.2)
    # the nostrils: two knobs on the snout's end, their holes painted dark
    nf = F.get('nose_at', 0.92); nr = keyed(F['head_r'], nf)
    face['nose'] = []
    for X in (1, -1):
        c = surf(nf, math.pi * 0.2, X)
        loft(head, [c - hd * nr[0] * 0.35, c, c + hd * nr[0] * 0.3], [(0, 0), (nr[0] * 0.32, nr[1] * 0.3), (0, 0)], R_HEAD,
             ['head'], sides=8, up=tuple(up), s0=0.0, s1=0.2)
        face['nose'].append(tuple(c + hd * nr[0] * 0.2 + up * nr[1] * 0.12))
    face['nose_r'] = nr[0] * 0.2
    face['up'] = tuple(up); face['hd'] = tuple(hd)
    for pp in (head,):
        pp.fixed = [None if c != ['jaw'] else {'jaw': 1.0} for c in pp.cand]
    sharp = Part('Spikes')
    # teeth: a row down each side of the upper jaw's edge, the fangs bigger, and the lower jaw's set between them
    tth = math.pi * F.get('teeth_round', 0.68)
    jl2 = (j1 - j0).length_squared
    for f, w in F['teeth']:
        for X in (1, -1):
            root = surf(f, tth, X)
            cone(sharp, root + up * w * 0.25, root - up * w + hd * w * 0.12, w * 0.3, ['head'], region=R_TOOTH, sides=4, n=3)
            g = max(0.05, min(0.97, ((hpt(f) - j0).dot(j1 - j0)) / jl2 - 0.04))
            root = surf(g, math.pi * 0.3, X, keys=jr, centre=jpt(g), fl=0.1, top=jtop)
            cone(sharp, root - up * w * 0.2, root + up * w * 0.8 + hd * w * 0.1, w * 0.26, ['jaw'], region=R_TOOTH, sides=4, n=3)
    # horns and brow spikes (each given in the head's own frame: f along, side, height; and its tip relative)
    for (f, x, h), (tf, tx, th), r, bend in F['horns']:
        root = hb + hd * (L * f) + side * x + up * h
        tip = hb + hd * (L * tf) + side * tx + up * th
        cone(sharp, root, tip, r, ['head'], region=R_HORN, sides=6, n=6, bend=V(bend) if bend else None)
        cone(sharp, V(-root.x, root.y, root.z), V(-tip.x, tip.y, tip.z), r, ['head'], region=R_HORN, sides=6, n=6,
             bend=V(-bend[0], bend[1], bend[2]) if bend else None)
    # spikes down the back: on the trunk's top line at fractions along it (tail tip 0, head 1)
    for f, h, r in F['spikes']:
        i = min(range(len(fr)), key=lambda k: abs(fr[k] - f))
        c = path[i]; rr = rads[i]; rz = rr[1] if isinstance(rr, tuple) else rr
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        nup = V(0, 0, 1) - d * d.z; nup.normalize()
        root = c + nup * rz * 0.75
        tip = root + nup * h + d * (-h * 0.55)  # (raked back toward the tail: d runs tail to head)
        cone(sharp, root, tip, r, trunk_bones, region=R_SPIKE, sides=4, n=4, flat=0.35, up=tuple(d))
    # the tail's club: spikes standing out round its end
    for f, h, r, angs in F.get('club', []):
        i = min(range(len(fr)), key=lambda k: abs(fr[k] - f))
        c = path[i]; rr = rads[i]; rx, rz = rr if isinstance(rr, tuple) else (rr, rr)
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        a = d.cross(V(0, 0, 1)).normalized(); b = a.cross(d).normalized()
        for ang in angs:
            th = math.radians(ang)
            n_ = (b * math.cos(th) + a * math.sin(th)).normalized()
            root = c + n_ * (rz * 0.7)
            cone(sharp, root, root + n_ * h - d * h * 0.5, r, tailb[:1] + tailb[-2:], region=R_CLUB, sides=4, n=3)
    limbs = Part('Limbs', smooth=True, subdiv=True)
    claws = Part('Claws')
    BL, FL = P['back_leg'], P['front_leg']
    loft(limbs, BL, F['back_r'], R_LIMB, ['hips', 'thigh.L', 'shin.L', 'foot.L', 'toe.L'], sides=8, up=(0, -1, 0))
    loft(limbs, FL, F['front_r'], R_LIMB, ['chest', 'upperarm.L', 'forearm.L', 'hand.L', 'fingers.L'], sides=8, up=(0, -1, 0))
    for leg, bone_, cl in ((BL, 'toe.L', F['claw']), (FL, 'fingers.L', F['claw'] * 0.9)):
        toe = V(leg[-1]); ball = V(leg[-2])
        fwd = (toe - ball); fwd.z = 0; fwd.normalize()
        for k in (-1, 0, 1):
            sd = V(fwd.y, -fwd.x, 0) * k * cl * 0.9
            root = toe + sd - fwd * cl * 0.4 + V(0, 0, cl * 0.35)
            cone(claws, root, root + fwd * cl * 1.3 + sd * 0.3 - V(0, 0, cl * 0.35), cl * 0.32, [bone_], region=R_HORN,
                 sides=5, n=4, bend=V(0, 0, cl * 0.3))
    claws.fixed = [{c[0]: 1.0} for c in claws.cand]
    mem = Part('Membrane'); spar = Part('Spars', smooth=True)
    wing(mem, spar, P, None, grid=F.get('wing_grid', (6, 4)), sag=F.get('sag', 0.28), spar_r=F['spar_r'])
    head_fixed = lambda part: setattr(part, 'fixed', [({'head': 1.0} if c == ['head'] else ({'jaw': 1.0} if c == ['jaw'] else None)) for c in part.cand])
    head_fixed(sharp)
    return [(skin, False, 0), (head, False, 0), (sharp, False, 0), (limbs, True, 0), (claws, True, 0),
            (mem, True, F.get('membrane_th', 0.03)), (spar, True, 0)]
