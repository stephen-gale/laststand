# The Knight's plate, a set of its own for each of the six classes (Recruit's, Iron, Steel, Knight's, Reinforced,
# Champion's), so every five levels he looks different, not just recoloured: a helm, pauldrons, a chest piece, gloves,
# leggings and boots per class, each its own shape, skinned to the Knight's rig (worn over his own body, which the game
# still recolours underneath in the class's colours).
#
#   python scripts/blender/plate.py <knight.glb> <out dir> [class ...]
#
# <knight.glb> is the Knight the game draws (mobs/knight/knight.glb on the `models` branch). Writes, per class N:
#   <out>/plate_N.glb   only the armour (objects Plate_<slot>, skinned to the rig's bone names): what the game loads
#   <out>/plate_N_preview.glb   the Knight wearing it, every clip kept (for scripts/blender/render.py)
#   <out>/plate_N.png   its atlas
# Pieces fitted to the body are shells of his own mesh (so they bend as he does); the rest are low-poly parts on one bone.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import Part, V, tube, ball, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
CLASSES = [int(a) for a in args[2:]] or list(range(6))
os.makedirs(OUT, exist_ok=True)

def hexc(h): return np.array([(h >> 16) & 255, (h >> 8) & 255, h & 255], dtype=np.float32) / 255

# ── The classes' palettes ─────────────────────────────────────────────────────────────────────────────────────────
# metal, its trim, leather, cloth, the chainmail's metal, and the glow (Champion's only)
PAL = [
    dict(metal=0x8a7866, trim=0x8c6c3c, leather=0x6b4428, cloth=0x8c7a58, mail=0x7a6e62, glow=None),   # Recruit's: rusty iron, padded cloth
    dict(metal=0x8e9298, trim=0x5a3a24, leather=0x5a3a24, cloth=0x3e5a34, mail=0x8a8e94, glow=None),   # Iron: dull iron, mail, green
    dict(metal=0xc6cbd2, trim=0xb08a40, leather=0x5a3a24, cloth=0x8a2420, mail=0xa8adb4, glow=None),   # Steel: bright steel, brass, red
    dict(metal=0x6684b4, trim=0xd6a840, leather=0x3a2a20, cloth=0x23408a, mail=0x8c9ab4, glow=None),   # Knight's: blued steel, gold, royal blue
    dict(metal=0x5e626e, trim=0xa82020, leather=0x2a2224, cloth=0x8a1a1a, mail=0x55585f, glow=None),   # Reinforced: blackened, crimson
    dict(metal=0xdcac48, trim=0xeae6de, leather=0x4a3424, cloth=0xf0ece2, mail=0xc8a050, glow=0x58d0ff), # Champion's: gold, white steel, azure
]
# Swatches (row, col) on the 8 x 4 atlas
METAL, METAL_D, TRIM, LEATHER, CLOTH, MAIL, QUILT, DARK = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
SPIKE, BONE = (1, 0), (1, 1)

def paint_atlas(p):
    """Hand-painted swatches: light from above (each swatch's v runs up the piece), a bright rim along its top edge."""
    def shaded(c, lo=0.62, hi=1.18, rim=0.9):
        c = hexc(c)
        def fn(u, v):
            k = lo + (hi - lo) * v
            k = k + 0.25 * np.clip((v - rim) / (1 - rim), 0, 1)  # (the rim catches the light)
            k = k - 0.05 * np.sin(u * math.pi * 6) ** 2 * 0  # (kept flat round the piece)
            return c[None, None] * k
        return fn
    K.paint(METAL, shaded(p['metal']))
    K.paint(METAL_D, shaded(p['metal'], 0.38, 0.7))
    K.paint(TRIM, shaded(p['trim'], 0.7, 1.25, 0.8))
    K.paint(LEATHER, shaded(p['leather'], 0.7, 1.1))
    K.paint(CLOTH, shaded(p['cloth'], 0.7, 1.1))
    K.paint(DARK, lambda u, v: hexc(0x141216)[None, None] * (0.8 + 0.2 * v))
    K.paint(SPIKE, shaded(0xd8d8dc if p['glow'] is None else 0xf2eee6, 0.6, 1.3, 0.7))
    K.paint(BONE, shaded(0xe6dcc0, 0.65, 1.15))
    # Chainmail: rows of little rings (dark gaps, light tops), drawn at the swatch's scale.
    m = hexc(p['mail'])
    def mail(u, v):
        x, y = u * 14, v * 18
        y2 = y + 0.5 * (np.floor(x) % 2)
        f = (y2 % 1.0)
        ring = np.clip(1.0 - np.abs(f - 0.55) * 3.2, 0, 1)
        return m[None, None] * (0.45 + 0.75 * ring) * (0.8 + 0.3 * v)
    K.paint(MAIL, mail)
    # Quilting: a padded gambeson's diamond stitching.
    q = hexc(p['cloth'])
    def quilt(u, v):
        a, b = (u * 6 + v * 8) % 1.0, (u * 6 - v * 8) % 1.0
        seam = np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b))
        return q[None, None] * (0.6 + 0.5 * np.clip(seam * 6, 0, 1)) * (0.8 + 0.3 * v)
    K.paint(QUILT, quilt)


# ── Scene ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def load():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC)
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
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(s.matrix_world @ f.calc_center_median())], context='FACES')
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
def fit(part):
    for i, (p, w) in enumerate(zip(part.verts, part.weights)):
        b = max(w, key=w.get)
        if b in REF and b in BONES: part.verts[i] = p + (BONES[b] - REF[b])
SHOULDER = V(0.3, 0.0, 1.2)       # the top of his left shoulder
ELBOW, WRIST = V(0.454, 0.01, 1.107), V(0.713, 0, 1.107)
KNEE, ANKLE = V(0.171, -0.008, 0.292), V(0.171, 0.019, 0.145)
HELM_C = (0.0, -0.04)              # the helm's centre (x, y)


# ── The sets ──────────────────────────────────────────────────────────────────────────────────────────────────────
def build(c, rig, mats):
    metal, matte = mats['metal'], mats['matte']
    glow = mats.get('glow')
    objs = {s: [] for s in ('head', 'shoulders', 'chest', 'hands', 'legs', 'feet')}
    def P(slot, m=None): return Part(f'Plate_{slot}_{len(objs[slot])}', m or metal)
    def done(slot, part, mirror=False):
        fit(part)
        objs[slot].append(part.build())
        if mirror: objs[slot].append(part.build(mirror=True))

    torso = lambda lo, hi: (lambda p: lo <= p.z <= hi)
    in_arm = lambda lo, hi: (lambda p: lo <= abs(p.x) <= hi)
    in_leg = lambda lo, hi: (lambda p: lo <= p.z <= hi)

    # ---------- HEAD ----------
    hx, hy = HELM_C
    if c == 0:  # a padded leather arming cap with ear flaps, laced under the chin
        p = P('head', matte)
        ring_stack(p, LEATHER, hx, hy, [(1.66, 0.42, 0.47, 0.41), (1.86, 0.415, 0.47, 0.41), (2.0, 0.375, 0.43, 0.37), (2.09, 0.28, 0.32, 0.27)], HEAD, cap=2.15)
        done('head', p)
        p = P('head', matte)  # ear flaps
        box(p, LEATHER, (0.4, -0.02, 1.52), (0.03, 0.15, 0.17), HEAD, taper=1.1)
        done('head', p, mirror=True)
        p = P('head', matte); band(p, TRIM, (hx, hy, 1.67), 0.425, 0.465, 0.05, HEAD); done('head', p)
    elif c == 1:  # a conical iron nasal helm over a mail coif that covers the neck and shoulders
        p = P('head')
        ring_stack(p, METAL, hx, hy, [(1.7, 0.425, 0.475, 0.415), (1.86, 0.415, 0.47, 0.41), (2.0, 0.37, 0.42, 0.36), (2.1, 0.26, 0.29, 0.25), (2.2, 0.12, 0.13, 0.12)], HEAD, cap=2.34)
        done('head', p)
        p = P('head'); band(p, METAL_D, (hx, hy, 1.71), 0.435, 0.475, 0.06, HEAD); box(p, METAL_D, (0, -0.52, 1.56), (0.035, 0.03, 0.14), HEAD); done('head', p)
        p = P('head', matte)  # the coif: open round the face
        open_face = lambda k, i: (k in (0, 1, 11) and i < 3)
        ring_stack(p, MAIL, hx, hy, [(1.22, 0.36, 0.38, 0.36), (1.34, 0.4, 0.43, 0.4), (1.5, 0.415, 0.46, 0.41), (1.7, 0.42, 0.46, 0.405)], HEAD, skip=open_face)
        done('head', p)
    elif c == 2:  # a bascinet: a steel skull peaked at the back, a pointed "hounskull" visor, a mail aventail
        p = P('head')
        ring_stack(p, METAL, hx, hy, [(1.62, 0.43, 0.47, 0.42), (1.82, 0.43, 0.48, 0.43), (1.98, 0.38, 0.42, 0.4), (2.1, 0.27, 0.28, 0.32), (2.2, 0.12, 0.1, 0.18)], HEAD, cap=2.3, cap_xy=(0, 0.08))
        done('head', p)
        p = P('head')  # the visor: a snout jutting forward from the face
        tube(p, METAL, [(0, -0.3, 1.6), (0, -0.5, 1.58), (0, -0.68, 1.52), (0, -0.78, 1.47)], [0.34, 0.3, 0.16, 0.0], HEAD, sides=8, squash=(1, 0.75))
        done('head', p)
        p = P('head', matte)
        for sx in (1, -1): box(p, DARK, (0.13 * sx, -0.56, 1.67), (0.09, 0.04, 0.022), HEAD)
        for k in range(3): box(p, DARK, (0.08 * (k - 1), -0.67, 1.5), (0.012, 0.03, 0.012), HEAD)
        done('head', p)
        p = P('head'); band(p, TRIM, (hx, hy, 1.63), 0.44, 0.48, 0.04, HEAD); done('head', p)
        p = P('head', matte)  # the aventail
        ring_stack(p, MAIL, hx, hy, [(1.22, 0.37, 0.4, 0.37), (1.34, 0.42, 0.45, 0.42), (1.5, 0.44, 0.48, 0.44), (1.64, 0.435, 0.475, 0.425)], HEAD)
        done('head', p)
    elif c == 3:  # a great helm: a flat-topped steel barrel, a cross of eye slit and breaths, gold trim, a blue plume
        p = P('head')
        ring_stack(p, METAL, hx, hy, [(1.24, 0.38, 0.44, 0.38), (1.4, 0.44, 0.5, 0.42), (1.9, 0.44, 0.5, 0.42), (2.06, 0.4, 0.46, 0.38)], HEAD, ns=12, cap=2.1)
        done('head', p)
        p = P('head', matte)
        box(p, DARK, (0, -0.51, 1.7), (0.32, 0.025, 0.035), HEAD)
        box(p, DARK, (0, -0.51, 1.53), (0.03, 0.025, 0.13), HEAD)
        done('head', p)
        p = P('head'); band(p, TRIM, (hx, hy, 1.25), 0.39, 0.45, 0.05, HEAD); band(p, TRIM, (hx, hy, 1.96), 0.45, 0.51, 0.05, HEAD)
        box(p, TRIM, (0, -0.52, 1.85), (0.03, 0.025, 0.13), HEAD)
        done('head', p)
        p = P('head', matte)  # a plume
        tube(p, CLOTH, [(0, -0.02, 2.06), (0, -0.04, 2.28), (0, 0.1, 2.46), (0, 0.32, 2.44), (0, 0.52, 2.26), (0, 0.6, 2.06)], [0.07, 0.13, 0.15, 0.13, 0.08, 0.0], HEAD, sides=7, squash=(0.7, 1))
        tube(p, TRIM, [(0, -0.02, 2.04), (0, -0.02, 2.14)], [0.06, 0.06], HEAD, sides=6)
        done('head', p)
    elif c == 4:  # a blackened armet: a ridged crest, a pointed visor, crimson horsehair down the back
        p = P('head')
        ring_stack(p, METAL, hx, hy, [(1.24, 0.38, 0.5, 0.38), (1.42, 0.44, 0.58, 0.42), (1.62, 0.45, 0.56, 0.44), (1.86, 0.43, 0.48, 0.43), (2.02, 0.33, 0.37, 0.33), (2.1, 0.18, 0.2, 0.18)], HEAD, ns=12, cap=2.14)
        done('head', p)
        p = P('head', matte)
        box(p, DARK, (0.14, -0.54, 1.64), (0.11, 0.03, 0.03), HEAD, rot=None)
        box(p, DARK, (-0.14, -0.54, 1.64), (0.11, 0.03, 0.03), HEAD, rot=None)
        done('head', p)
        p = P('head')  # the crest ridge, brow to nape, and the brow's spikes
        box(p, TRIM, (0, -0.02, 2.13), (0.035, 0.36, 0.06), HEAD)
        spike(p, (0.25, -0.38, 1.9), (0.5, -0.4, 1), 0.28, 0.05, HEAD)
        spike(p, (-0.25, -0.38, 1.9), (-0.5, -0.4, 1), 0.28, 0.05, HEAD)
        done('head', p)
        p = P('head', matte)  # horsehair
        tube(p, CLOTH, [(0, -0.2, 2.16), (0, 0.15, 2.22), (0, 0.45, 2.05), (0, 0.6, 1.7), (0, 0.62, 1.42)], [0.06, 0.1, 0.11, 0.09, 0.0], HEAD, sides=6, squash=(1, 1.6))
        done('head', p)
    else:  # Champion's: a gold winged crown-helm, its face a dark mask with glowing eyes, steel wings swept back
        p = P('head')
        ring_stack(p, METAL, hx, hy, [(1.24, 0.38, 0.46, 0.38), (1.42, 0.45, 0.52, 0.43), (1.86, 0.45, 0.51, 0.43), (2.02, 0.38, 0.43, 0.36), (2.12, 0.22, 0.25, 0.21)], HEAD, ns=12, cap=2.2)
        done('head', p)
        p = P('head', matte); box(p, DARK, (0, -0.525, 1.66), (0.27, 0.025, 0.06), HEAD); done('head', p)
        p = P('head', glow); box(p, DARK, (0.12, -0.55, 1.66), (0.07, 0.02, 0.025), HEAD); box(p, DARK, (-0.12, -0.55, 1.66), (0.07, 0.02, 0.025), HEAD); done('head', p)
        p = P('head')
        band(p, TRIM, (hx, hy, 1.9), 0.46, 0.52, 0.07, HEAD)
        for k in range(5):  # the crown's points
            a = math.radians(-50 + 25 * k)
            spike(p, (0.47 * math.sin(a), hy - 0.52 * math.cos(a), 1.93), (math.sin(a) * 0.15, -math.cos(a) * 0.15, 1), 0.3 if k == 2 else 0.2, 0.06, HEAD, sw=METAL, sides=4)
        done('head', p)
        p = P('head')  # a wing on each side: three steel feathers
        for j, (l, up) in enumerate(((0.62, 0.55), (0.52, 0.3), (0.4, 0.1))):
            tube(p, TRIM, [(0.42, 0.0 + j * 0.05, 1.78 - j * 0.07), (0.5, 0.22 + j * 0.05, 1.86 + up * 0.3 - j * 0.05), (0.56, 0.42 + j * 0.03, 1.95 + up * 0.55)], [0.07, 0.06, 0.0], HEAD, sides=4, squash=(0.35, 1))
        done('head', p, mirror=True)
        p = P('head', glow); ball(p, DARK, (0, -0.53, 1.92), (0.06, 0.04, 0.07), HEAD, rings=3, sides=6); done('head', p)

    # ---------- SHOULDERS ----------
    S = SHOULDER
    if c == 0:  # a leather shoulder cap, buckled
        p = P('shoulders', matte); dome(p, LEATHER, S + V(0.02, 0, -0.05), (0.16, 0.15, 0.09), ua(), cover=0.5, side=V(1, 0, 0), axis=V(0.35, 0, 1)); done('shoulders', p, mirror=True)
    elif c == 1:  # a small round iron spaulder
        p = P('shoulders'); dome(p, METAL, S + V(0.03, 0, -0.04), (0.18, 0.17, 0.11), ua(), cover=0.55, axis=V(0.4, 0, 1)); done('shoulders', p, mirror=True)
        p = P('shoulders', matte); band(p, LEATHER, S + V(0.12, 0, -0.08), 0.12, 0.13, 0.04, ua(), z_axis=V(1, 0, 0.2)); done('shoulders', p, mirror=True)
    elif c == 2:  # three overlapping steel lames
        p = P('shoulders')
        for j in range(3):
            dome(p, METAL if j == 0 else METAL_D, S + V(0.02 + 0.06 * j, 0, -0.03 - 0.05 * j), (0.2 - 0.02 * j, 0.19 - 0.015 * j, 0.1), ua(), cover=0.5, axis=V(0.45 + 0.25 * j, 0, 1))
        done('shoulders', p, mirror=True)
        p = P('shoulders'); band(p, TRIM, S + V(0.02, 0, 0.05), 0.04, 0.17, 0.02, ua(), z_axis=V(1, 0, 0.3)); done('shoulders', p, mirror=True)
    elif c == 3:  # big round pauldrons with a raised gold rim and rivets
        p = P('shoulders'); dome(p, METAL, S + V(0.04, 0, -0.03), (0.25, 0.24, 0.15), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12); done('shoulders', p, mirror=True)
        p = P('shoulders')
        band(p, TRIM, S + V(0.12, 0, -0.1), 0.22, 0.23, 0.04, ua(), z_axis=V(0.45, 0, 1))
        for k in range(4):
            a = math.radians(-60 + 40 * k); ball(p, TRIM, S + V(0.06 + 0.13 * math.cos(a) * 0.4, 0.16 * math.sin(a), 0.1), 0.025, ua(), rings=3, sides=5)
        done('shoulders', p, mirror=True)
    elif c == 4:  # stacked angular blackened plates, a crimson-edged ridge, two spikes
        p = P('shoulders')
        dome(p, METAL, S + V(0.04, 0, -0.02), (0.27, 0.25, 0.17), ua(), cover=0.55, axis=V(0.5, 0, 1), ns=6, rings=3)
        dome(p, METAL_D, S + V(0.13, 0, -0.1), (0.25, 0.24, 0.12), ua(), cover=0.5, axis=V(0.8, 0, 1), ns=6, rings=2)
        done('shoulders', p, mirror=True)
        p = P('shoulders')
        box(p, TRIM, S + V(0.06, 0, 0.13), (0.03, 0.22, 0.04), ua(), rot=None)
        spike(p, S + V(0.03, 0.08, 0.13), (0.4, 0.3, 1), 0.3, 0.05, ua())
        spike(p, S + V(0.03, -0.08, 0.13), (0.4, -0.3, 1), 0.3, 0.05, ua())
        done('shoulders', p, mirror=True)
    else:  # Champion's: massive gold pauldrons in three tiers, steel spikes, a glowing gem
        p = P('shoulders')
        dome(p, METAL, S + V(0.04, 0, 0.0), (0.32, 0.3, 0.2), ua(), cover=0.6, axis=V(0.45, 0, 1), ns=12)
        dome(p, METAL, S + V(0.16, 0, -0.1), (0.29, 0.28, 0.14), ua(), cover=0.5, axis=V(0.85, 0, 1), ns=12)
        done('shoulders', p, mirror=True)
        p = P('shoulders')
        band(p, TRIM, S + V(0.16, 0, -0.16), 0.27, 0.28, 0.05, ua(), z_axis=V(0.6, 0, 1))
        for (x, y, z, d) in ((0.0, 0, 0.2, (0.2, 0, 1)), (0.08, 0.14, 0.17, (0.4, 0.5, 1)), (0.08, -0.14, 0.17, (0.4, -0.5, 1)), (0.2, 0, 0.12, (0.9, 0, 1))):
            spike(p, S + V(x, y, z), d, 0.36 if x == 0 else 0.26, 0.06, ua())
        done('shoulders', p, mirror=True)
        p = P('shoulders', glow); ball(p, DARK, S + V(0.27, -0.0, 0.05), (0.05, 0.07, 0.07), ua(), rings=3, sides=6); done('shoulders', p, mirror=True)

    # ---------- CHEST ----------
    if c == 0:  # a quilted gambeson with a rope belt
        objs['chest'].append(shell('Knight_Body', torso(0.5, 1.27), 0.022, QUILT, matte, 'Plate_chest_q'))
        p = P('chest', matte); band(p, LEATHER, (0, -0.005, 0.68), 0.29, 0.3, 0.05, HIPS, ns=14); done('chest', p)
    elif c == 1:  # a mail hauberk to mid-thigh, a leather belt
        objs['chest'].append(shell('Knight_Body', torso(0.42, 1.27), 0.02, MAIL, matte, 'Plate_chest_m'))
        p = P('chest', matte); band(p, LEATHER, (0, -0.005, 0.68), 0.29, 0.3, 0.06, HIPS, ns=14); box(p, TRIM, (0, -0.31, 0.68), (0.05, 0.015, 0.04), HIPS); done('chest', p)
    elif c == 2:  # a steel breastplate over mail, faulds below the waist
        objs['chest'].append(shell('Knight_Body', torso(0.45, 0.72), 0.02, MAIL, matte, 'Plate_chest_m'))
        objs['chest'].append(shell('Knight_Body', torso(0.7, 1.27), 0.03, METAL, metal, 'Plate_chest_b'))
        p = P('chest'); band(p, METAL_D, (0, -0.005, 0.68), 0.3, 0.31, 0.07, HIPS, ns=14); band(p, METAL_D, (0, -0.005, 0.6), 0.31, 0.32, 0.07, HIPS, ns=14); done('chest', p)
        p = P('chest'); box(p, TRIM, (0, -0.315, 0.98), (0.025, 0.02, 0.22), CHEST); done('chest', p)
    elif c == 3:  # blued plate under a royal-blue tabard with a gold cross
        objs['chest'].append(shell('Knight_Body', torso(0.7, 1.27), 0.03, METAL, metal, 'Plate_chest_b'))
        p = P('chest', matte)
        box(p, CLOTH, (0, -0.32, 0.86), (0.19, 0.015, 0.33), {'chest': 0.5, 'spine': 0.5}, taper=1.0)
        box(p, CLOTH, (0, -0.31, 0.48), (0.17, 0.015, 0.16), {'hips': 1.0})
        done('chest', p)
        p = P('chest'); box(p, TRIM, (0, -0.34, 0.92), (0.03, 0.01, 0.16), CHEST); box(p, TRIM, (0, -0.34, 0.98), (0.11, 0.01, 0.03), CHEST)
        band(p, TRIM, (0, -0.005, 0.68), 0.3, 0.31, 0.05, HIPS, ns=14); done('chest', p)
    elif c == 4:  # heavy blackened plate with a ridged keel, a crimson sash and a tasset skirt of plates
        objs['chest'].append(shell('Knight_Body', torso(0.6, 1.27), 0.035, METAL, metal, 'Plate_chest_b', flat=True))
        p = P('chest'); box(p, METAL_D, (0, -0.33, 0.98), (0.04, 0.04, 0.24), CHEST, taper=0.5)
        spike(p, (0.0, -0.33, 1.08), (0, -1, 0.3), 0.12, 0.04, CHEST)
        done('chest', p)
        p = P('chest', matte); band(p, CLOTH, (0, -0.005, 0.7), 0.31, 0.32, 0.08, HIPS, ns=14); box(p, CLOTH, (0.16, -0.31, 0.56), (0.05, 0.015, 0.14), HIPS); done('chest', p)
        p = P('chest')
        for x in (-0.18, 0.0, 0.18):
            box(p, METAL_D, (x, -0.31, 0.56), (0.08, 0.02, 0.1), HIPS, taper=0.8)
        done('chest', p)
    else:  # Champion's: a sculpted gold cuirass, a glowing heart-gem, a white-and-gold tabard
        objs['chest'].append(shell('Knight_Body', torso(0.6, 1.27), 0.035, METAL, metal, 'Plate_chest_b'))
        p = P('chest', matte)
        box(p, CLOTH, (0, -0.31, 0.5), (0.18, 0.015, 0.17), HIPS, taper=0.85)
        done('chest', p)
        p = P('chest'); band(p, TRIM, (0, -0.005, 0.68), 0.31, 0.32, 0.07, HIPS, ns=14)
        box(p, TRIM, (0, -0.34, 1.03), (0.15, 0.03, 0.03), CHEST); box(p, TRIM, (0, -0.33, 0.88), (0.12, 0.03, 0.025), CHEST)
        done('chest', p)
        p = P('chest', glow); ball(p, DARK, (0, -0.35, 0.96), (0.07, 0.04, 0.08), CHEST, rings=3, sides=6); done('chest', p)

    # ---------- HANDS (gloves: the forearm from the elbow down, and the hand) ----------
    arm_lo = 0.5
    if c == 0:  # leather wraps
        objs['hands'] += [shell(n, in_arm(0.6, 0.98), 0.012, LEATHER, matte, f'Plate_hands_{n}', axis='x') for n in ('Knight_ArmLeft', 'Knight_ArmRight')]
    elif c == 1:  # mail mittens with leather cuffs
        objs['hands'] += [shell(n, in_arm(0.55, 0.98), 0.014, MAIL, matte, f'Plate_hands_{n}', axis='x') for n in ('Knight_ArmLeft', 'Knight_ArmRight')]
        p = P('hands', matte); band(p, LEATHER, WRIST + V(-0.07, 0, 0), 0.1, 0.11, 0.06, la(), z_axis=V(1, 0, 0)); done('hands', p, mirror=True)
    else:  # plate gauntlets with flared cuffs, growing with the class
        objs['hands'] += [shell(n, in_arm(arm_lo, 0.98), 0.016, METAL, metal, f'Plate_hands_{n}', axis='x') for n in ('Knight_ArmLeft', 'Knight_ArmRight')]
        p = P('hands')
        flare = (0.12, 0.13, 0.15, 0.17)[c - 2]
        tube(p, TRIM if c >= 3 else METAL_D, [WRIST + V(-0.16, 0, 0), WRIST + V(-0.04, 0, 0)], [flare * 0.75, flare], la(), sides=10)
        if c >= 3: band(p, METAL_D if c == 3 else TRIM, ELBOW + V(0.02, 0, 0), 0.1, 0.11, 0.05, la(), z_axis=V(1, 0, 0))
        if c == 4:
            for k in range(3): spike(p, WRIST + V(-0.09 + 0.05 * k, -0.02, 0.1), (0, -0.2, 1), 0.12, 0.03, la())
        if c == 5:
            for d in ((0, 0, 1), (0, -0.6, 0.8)): spike(p, WRIST + V(-0.08, 0, 0.12 if d[2] == 1 else 0.06), d, 0.18, 0.04, la())
        done('hands', p, mirror=True)
        if c == 5:
            p = P('hands', glow); ball(p, DARK, WRIST + V(-0.06, -0.15, 0), (0.04, 0.03, 0.04), la(), rings=3, sides=6); done('hands', p, mirror=True)

    # ---------- LEGS (the thigh and knee) ----------
    if c == 0:  # cloth trousers with leather knee pads
        objs['legs'] += [shell(n, in_leg(0.22, 0.53), 0.01, CLOTH, matte, f'Plate_legs_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
        p = P('legs', matte); dome(p, LEATHER, KNEE + V(0, -0.08, 0), (0.08, 0.06, 0.07), ll(), axis=V(0, -1, 0), cover=0.5); done('legs', p, mirror=True)
    elif c == 1:  # mail chausses
        objs['legs'] += [shell(n, in_leg(0.2, 0.53), 0.014, MAIL, matte, f'Plate_legs_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
    else:  # plate cuisses and poleyns (knee cops), the cops bigger and fiercer with the class
        objs['legs'] += [shell(n, in_leg(0.24, 0.53), 0.018, METAL, metal, f'Plate_legs_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
        p = P('legs')
        r = (0.09, 0.1, 0.11, 0.12)[c - 2]
        dome(p, TRIM if c in (3, 5) else METAL_D, KNEE + V(0, -0.075, 0.0), (r, r * 0.8, r * 0.9), ll(), axis=V(0, -1, 0.1), cover=0.55, ns=8)
        if c >= 4: spike(p, KNEE + V(0, -0.15, 0.0), (0, -1, 0.35), 0.16, 0.04, ll())
        if c == 5: dome(p, METAL, KNEE + V(0.06, -0.04, 0.03), (0.1, 0.07, 0.08), ll(), axis=V(1, -0.6, 0.2), cover=0.5, ns=8)
        done('legs', p, mirror=True)

    # ---------- FEET ----------
    if c == 0:  # leather boots with a turned-down cuff
        objs['feet'] += [shell(n, in_leg(-1, 0.22), 0.012, LEATHER, matte, f'Plate_feet_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
        p = P('feet', matte); band(p, LEATHER, ANKLE + V(0, -0.03, 0.06), 0.11, 0.13, 0.05, ll()); done('feet', p, mirror=True)
    elif c == 1:  # leather boots, iron toecaps
        objs['feet'] += [shell(n, in_leg(-1, 0.22), 0.012, LEATHER, matte, f'Plate_feet_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
        p = P('feet'); dome(p, METAL, V(0.171, -0.2, 0.04), (0.1, 0.1, 0.07), {'toes.l': 1.0}, axis=V(0, -0.3, 1), cover=0.55, ns=8); done('feet', p, mirror=True)
    else:  # steel sabatons with a cuff, pointed toes from Knight's on, spurs and spikes later
        objs['feet'] += [shell(n, in_leg(-1, 0.22), 0.016, METAL, metal, f'Plate_feet_{n}') for n in ('Knight_LegLeft', 'Knight_LegRight')]
        p = P('feet')
        band(p, TRIM if c in (3, 5) else METAL_D, ANKLE + V(0, -0.03, 0.07), 0.115, 0.135, 0.05, ll())
        if c >= 3: tube(p, METAL_D if c != 5 else TRIM, [(0.171, -0.24, 0.05), (0.171, -0.34, 0.035), (0.171, -0.4, 0.03)], [0.06, 0.04, 0.0], {'toes.l': 1.0}, sides=6, squash=(1, 0.6))
        if c >= 4: spike(p, ANKLE + V(0, 0.12, 0.0), (0, 1, 0.2), 0.14, 0.03, ft())
        if c == 5: spike(p, ANKLE + V(0.11, 0, 0.06), (1, 0.4, 0.8), 0.16, 0.035, ll(), sw=TRIM)
        done('feet', p, mirror=True)

    # One object per slot, named Plate_<slot>
    out = []
    for slot, obs in objs.items():
        if not obs: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = f'Plate_{slot}'; o.data.name = f'Plate_{slot}'
        out.append(o)
    return out


for c in CLASSES:
    rig = load()
    BONES.clear(); BONES.update({b.name: rig.matrix_world @ b.head_local for b in rig.data.bones})
    img = bpy.data.images.new(f'plate_{c}', 512, 256)
    K.setup(rig, img, None)
    paint_atlas(PAL[c])
    K.save(f'plate_{c}', f'{OUT}/plate_{c}.png')
    img = bpy.data.images.load(f'{OUT}/plate_{c}.png'); img.pack()
    mats = {'metal': material(f'plate_{c}_metal', img, 0.55, 0.38), 'matte': material(f'plate_{c}', img, 0.0, 0.85)}
    if PAL[c]['glow'] is not None: mats['glow'] = material(f'plate_{c}_glow', img, 0.0, 0.6, PAL[c]['glow'])
    K.mat = mats['matte']
    pieces = build(c, rig, mats)
    rig.data.pose_position = 'POSE'
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces)
    print(f'PLATE {c} triangles {tris}', {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in pieces})
    # The armour on its own (what the game loads)
    bpy.ops.object.select_all(action='DESELECT')
    for o in pieces: o.select_set(True)
    rig.select_set(True)  # (so the pieces keep their skin)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/plate_{c}.glb', export_format='GLB', use_selection=True, export_animations=False,
                              export_image_format='AUTO')
    # The preview: the Knight wearing it (his helmet off under a helm)
    bpy.data.objects['Knight_Helmet'].hide_render = True
    for n in ('Badge_Shield', 'Rectangle_Shield', 'Spike_Shield', '1H_Sword_Offhand', '2H_Sword', 'Knight_Helmet'):
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    if c == 0 and bpy.data.objects.get('Knight_Cape'): bpy.data.objects.remove(bpy.data.objects['Knight_Cape'])
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/plate_{c}_preview.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('EXPORTED', c)
