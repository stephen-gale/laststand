# Shared builders for the armour sets (plate.py: the Knight's plate; leather.py: the Archer's leather): loading a
# character, the atlas's materials, shells of the body that keep its skin, and low-poly parts on one bone each, placed
# against the rig's bone heads (fit), so a reshaped rig (a race's) carries them along.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv

SPIKE = (1, 0)  # (the atlas's spike swatch: every set paints one there)

def hexc(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], dtype=np.float32) / 255

# ── Scene ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def load(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    for o in list(bpy.data.objects):
        if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    rig.data.pose_position = 'REST'
    for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
    return rig


def material(name, image, metal, rough, glow=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = False
    b = m.node_tree.nodes['Principled BSDF']
    t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = image; t.interpolation = 'Closest'
    m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if glow is not None:
        b.inputs['Emission Color'].default_value = (*hexc(glow), 1); b.inputs['Emission Strength'].default_value = 0.8
    return m


# ── Builders ──────────────────────────────────────────────────────────────────────────────────────────────────────
def to_ref(p):
    """A point on a race's body taken to where it would be on the human Knight (heights by the bones up the legs and
    spine, reach by the bones along the arm), so the sets' bands (`torso`, `in_leg`, `in_arm`) fall on the same parts of
    any body. The human's own points stay put."""
    if not BONES or 'foot.l' not in BONES: return p
    def piece(x, pts):  # (piecewise linear through (from, to) pairs, extended past the ends)
        pts = sorted(pts)
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            if x <= a1 or (a1, b1) == pts[-1]:
                return b0 + (x - a0) * (b1 - b0) / ((a1 - a0) or 1)
        return x
    zs = [(0.0, 0.0)] + [(BONES[n].z, REF[n].z) for n in ('foot.l', 'lowerleg.l', 'upperleg.l', 'hips', 'spine', 'chest', 'head') if n in BONES]
    xs = [(0.0, 0.0)] + [(abs(BONES[n].x), abs(REF[n].x)) for n in ('upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l') if n in BONES]
    ax = abs(p.x)
    x = piece(ax, xs) if ax > abs(BONES['upperarm.l'].x) else ax
    return V(math.copysign(x, p.x) if p.x else 0.0, p.y, piece(p.z, zs))


def shell(src, keep, off, sw, mat, name, axis='z', span=None, flat=True):
    """A shell of his own mesh `src` over the faces whose centre passes keep(c), pushed out `off` along the normals:
    it keeps his skin weights, so it bends as he does. Its UVs run round (u) and along `axis` (v) the swatch."""
    s = bpy.data.objects[src]
    me = s.data.copy(); me.name = name
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    ob.parent = s.parent; ob.matrix_world = s.matrix_world.copy()
    for g in s.vertex_groups: ob.vertex_groups.new(name=g.name)
    ob.modifiers.new('Armature', 'ARMATURE').object = s.parent
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(to_ref(s.matrix_world @ f.calc_center_median()))], context='FACES')
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.002)
    bm.normal_update()
    for v in bm.verts: v.co += v.normal * off
    lo, hi = span or (min(v.co[{'x': 0, 'y': 1, 'z': 2}[axis]] for v in bm.verts), max(v.co[{'x': 0, 'y': 1, 'z': 2}[axis]] for v in bm.verts))
    a = {'x': 0, 'y': 1, 'z': 2}[axis]
    uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        f.material_index = 0; f.smooth = not flat
        for l in f.loops:
            p = l.vert.co
            if a == 2: u = (math.atan2(p.x, -p.y) / (2 * math.pi)) % 1
            else: u = (math.atan2(p.z - 1.1, p.y) / (2 * math.pi)) % 1
            l[uvl].uv = swatch_uv(sw, u, min(1, max(0, (p[a] - lo) / (hi - lo or 1))))
    bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)
    return ob


def box(part, sw, c, h, bones, rot=None, taper=1.0):
    """A box at c with half-sizes h (x, y, z), optionally turned (a Matrix) and tapered at its top (z) end."""
    c, h = V(*c), V(*h)
    pts = []
    for z in (-1, 1):
        t = taper if z > 0 else 1
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            p = V(x * h.x * t, y * h.y * t, z * h.z)
            pts.append(c + (rot @ p if rot else p))
    K.slab(part, sw, pts, bones)


def ring_stack(part, sw, cx, cy, rings, bones, ns=12, cap=None, skip=None, v_span=None, cap_xy=(0, 0)):
    """A helm-like stack of elliptical rings (z, rx, front depth, back depth) round (cx, cy), closed at the top by a
    point `cap` (a height). skip(k, i) -> True leaves face k of band i out (an open face, a visor slit)."""
    verts, faces, fuv = [], [], []
    z0, z1 = v_span or (rings[0][0], cap if cap is not None else rings[-1][0])
    for z, rx, rf, rb in rings:
        for k in range(ns):
            a = 2 * math.pi * k / ns
            y = -rf * math.cos(a) if math.cos(a) > 0 else -rb * math.cos(a)
            verts.append(V(cx + rx * math.sin(a), cy + y, z))
    vv = lambda z: (z - z0) / (z1 - z0 or 1)
    for i in range(len(rings) - 1):
        for k in range(ns):
            if skip and skip(k, i): continue
            k2 = (k + 1) % ns
            faces.append((i * ns + k, i * ns + k2, (i + 1) * ns + k2, (i + 1) * ns + k))
            fuv.append([swatch_uv(sw, k / ns, vv(rings[i][0])), swatch_uv(sw, (k + 1) / ns, vv(rings[i][0])),
                        swatch_uv(sw, (k + 1) / ns, vv(rings[i + 1][0])), swatch_uv(sw, k / ns, vv(rings[i + 1][0]))])
    if cap is not None:
        verts.append(V(cx + cap_xy[0], cy + cap_xy[1], cap)); t = len(verts) - 1; n = len(rings) - 1
        for k in range(ns):
            faces.append((n * ns + k, n * ns + (k + 1) % ns, t))
            fuv.append([swatch_uv(sw, k / ns, vv(rings[-1][0])), swatch_uv(sw, (k + 1) / ns, vv(rings[-1][0])), swatch_uv(sw, 0.5, 1)])
    part.add(verts, faces, fuv, bones)


def dome(part, sw, c, r, bones, axis=V(0, 0, 1), cover=0.55, rings=4, ns=10, side=V(1, 0, 0)):
    """A cap: the top `cover` of an ellipsoid (radii r along side, side x axis, axis), opening the other way."""
    c, r = V(*c), V(*r)
    ax = axis.normalized(); sd = (side - ax * side.dot(ax)).normalized(); fw = ax.cross(sd)
    verts = [c + ax * r.z]
    for i in range(1, rings + 1):
        th = math.pi * cover * i / rings
        for k in range(ns):
            ph = 2 * math.pi * k / ns
            verts.append(c + sd * (r.x * math.sin(th) * math.cos(ph)) + fw * (r.y * math.sin(th) * math.sin(ph)) + ax * (r.z * math.cos(th)))
    rid = lambda i, k: 1 + (i - 1) * ns + k % ns
    faces, fuv = [], []
    for k in range(ns):
        faces.append((0, rid(1, k), rid(1, k + 1))); fuv.append([swatch_uv(sw, 0.5, 1), swatch_uv(sw, k / ns, 1 - 1 / rings), swatch_uv(sw, (k + 1) / ns, 1 - 1 / rings)])
        for i in range(1, rings):
            faces.append((rid(i, k), rid(i + 1, k), rid(i + 1, k + 1), rid(i, k + 1)))
            fuv.append([swatch_uv(sw, k / ns, 1 - i / rings), swatch_uv(sw, k / ns, 1 - (i + 1) / rings), swatch_uv(sw, (k + 1) / ns, 1 - (i + 1) / rings), swatch_uv(sw, (k + 1) / ns, 1 - i / rings)])
    part.add(verts, faces, fuv, bones)


def spike(part, at, d, length, r, bones, sw=SPIKE, sides=5):
    at, d = V(*at), V(*d).normalized()
    tube(part, sw, [at - d * 0.01, at + d * length * 0.45, at + d * length], [r, r * 0.6, 0], bones, sides=sides)


def band(part, sw, c, rx, ry, h, bones, ns=12, z_axis=None):
    """A flat ring (a belt, a cuff's rim): a short tube round c, radii rx and ry, height h along z_axis (default z)."""
    c = V(*c); za = (z_axis or V(0, 0, 1)).normalized()
    xa = V(1, 0, 0) if abs(za.x) < 0.9 else V(0, 1, 0); xa = (xa - za * xa.dot(za)).normalized(); ya = za.cross(xa)
    verts, faces, fuv = [], [], []
    for j, dz in enumerate((-h / 2, h / 2)):
        for k in range(ns):
            a = 2 * math.pi * k / ns
            verts.append(c + xa * (rx * math.sin(a)) - ya * (ry * math.cos(a)) + za * dz)
    for k in range(ns):
        k2 = (k + 1) % ns
        faces.append((k, k2, ns + k2, ns + k)); fuv.append([swatch_uv(sw, k / ns, 0), swatch_uv(sw, (k + 1) / ns, 0), swatch_uv(sw, (k + 1) / ns, 1), swatch_uv(sw, k / ns, 1)])
    part.add(verts, faces, fuv, bones)


# Bones' weights
HEAD = {'head': 1.0}
CHEST = {'chest': 1.0}
HIPS = {'hips': 1.0}
def ua(s='l'): return {f'upperarm.{s}': 1.0}
def la(s='l'): return {f'lowerarm.{s}': 1.0}
def hand(s='l'): return {f'hand.{s}': 1.0}
def ul(s='l'): return {f'upperleg.{s}': 1.0}
def ll(s='l'): return {f'lowerleg.{s}': 1.0}
def ft(s='l'): return {f'foot.{s}': 1.0}

# Where things are on him (Blender's frame: +x his left, -y his front, z up; metres on the 1.4-tall Knight). The parts
# are authored against the Knight's bones (REF, their heads); on a rig whose bones have moved (a race's reshaped Knight),
# each part's points move with the head of the bone they hang on (fit()), so the same sets carry over.
REF = {'head': V(0, 0, 1.241), 'chest': V(0, 0, 0.973), 'spine': V(0, 0, 0.598), 'hips': V(0, 0, 0.406),
       'upperarm.l': V(0.212, 0, 1.107), 'lowerarm.l': V(0.454, 0.014, 1.107), 'wrist.l': V(0.713, 0, 1.107), 'hand.l': V(0.787, 0, 1.107),
       'upperleg.l': V(0.171, 0, 0.519), 'lowerleg.l': V(0.171, -0.008, 0.292), 'foot.l': V(0.171, 0.019, 0.145), 'toes.l': V(0.171, -0.096, 0.026)}
BONES = {}
FIT = {'bend': {}, 'helm': [1.0, 0.0, 0.0]}  # (a race's body: scripts/blender/race.py writes it on the rig, rig['fit'])
SEG = {'upperleg.l': 'lowerleg.l', 'lowerleg.l': 'foot.l', 'upperarm.l': 'lowerarm.l', 'lowerarm.l': 'wrist.l'}
def fit(part):
    from mathutils import Matrix
    s, fwd, up = FIT['helm']
    for i, (p, w) in enumerate(zip(part.verts, part.weights)):
        b = max(w, key=w.get)
        if b in REF and b in BONES:
            d = p - REF[b]
            if b == 'head': d = d * s + V(0, -fwd, up)  # (the helm sized and set for the race's own head)
            if b in SEG and SEG[b] in BONES:  # (a limb longer or shorter than the human's: the piece stretched along it)
                ax = REF[SEG[b]] - REF[b]; L0 = ax.length; ax.normalize()
                k = (BONES[SEG[b]] - BONES[b]).length / L0
                if abs(k - 1) > 0.03: d = d + ax * (d.dot(ax) * (k - 1))
            a = FIT['bend'].get(b, 0.0)
            if a: d = Matrix.Rotation(math.radians(a), 3, 'X') @ d  # (bent forward with a hunched body)
            part.verts[i] = BONES[b] + d
SHOULDER = V(0.3, 0.0, 1.2)       # the top of his left shoulder
ELBOW, WRIST = V(0.454, 0.01, 1.107), V(0.713, 0, 1.107)
KNEE, ANKLE = V(0.171, -0.008, 0.292), V(0.171, 0.019, 0.145)
HELM_C = (0.0, -0.04)              # the helm's centre (x, y)



def make_sets(name, src, out, classes, pal, paint_atlas, build, drop=()):
    """Build each class's set: <out>/<name>_N.glb (the armour alone), <out>/<name>_N_preview.glb (on the character,
    with `drop` removed, every clip kept) and <out>/<name>_N.png (its atlas)."""
    os.makedirs(out, exist_ok=True)
    for c in classes:
        rig = load(src)
        BONES.clear(); BONES.update({b.name: rig.matrix_world @ b.head_local for b in rig.data.bones})
        import json
        FIT.clear(); FIT.update({'bend': {}, 'helm': [1.0, 0.0, 0.0]}, **(json.loads(rig['fit']) if 'fit' in rig else {}))
        img = bpy.data.images.new(f'{name}_{c}', 512, 256)
        K.setup(rig, img, None)
        paint_atlas(pal[c])
        K.save(f'{name}_{c}', f'{out}/{name}_{c}.png')
        img = bpy.data.images.load(f'{out}/{name}_{c}.png'); img.pack()
        mats = {'metal': material(f'{name}_{c}_metal', img, 0.55, 0.38), 'matte': material(f'{name}_{c}', img, 0.0, 0.85)}
        if pal[c].get('glow') is not None: mats['glow'] = material(f'{name}_{c}_glow', img, 0.0, 0.6, pal[c]['glow'])
        K.mat = mats['matte']
        pieces = build(c, rig, mats)
        rig.data.pose_position = 'POSE'
        tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces)
        print(f'{name.upper()} {c} triangles {tris}', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces})
        bpy.ops.object.select_all(action='DESELECT')
        for o in pieces: o.select_set(True)
        rig.select_set(True)  # (so the pieces keep their skin)
        bpy.ops.export_scene.gltf(filepath=f'{out}/{name}_{c}.glb', export_format='GLB', use_selection=True, export_animations=False,
                                  export_image_format='AUTO')
        for n in drop(c) if callable(drop) else drop:
            o = bpy.data.objects.get(n)
            if o: bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action='SELECT')
        bpy.ops.export_scene.gltf(filepath=f'{out}/{name}_{c}_preview.glb', export_format='GLB', use_selection=True, export_animations=True,
                                  export_animation_mode='ACTIONS', export_image_format='AUTO')
        print('EXPORTED', name, c)


def join_slots(objs, prefix):
    """One object per slot, named <prefix>_<slot>."""
    out = []
    for slot, obs in objs.items():
        if not obs: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = f'{prefix}_{slot}'; o.data.name = f'{prefix}_{slot}'
        out.append(o)
    return out
