# Builds the Quillback Earthcaller (models/earthcaller source GLB), the quilboar's earth-caster, on top of the Quillback
# Tusker: it opens the quilboar.blend that scripts/blender/quilboar.py writes (so any change to the tusker carries
# over), sets the club aside, and dresses it as the references' geomancers and thornweavers: a long red robe to the
# ground, its shoulders, chest and sleeves red with a teal zigzag band, its hem banded teal; blue-teal quills; a
# gnarled staff of root and bark with a glowing amber earth-stone clutched in its head; a string of bone beads and
# stones round the neck. (The role variant from the reference brief, mobs/quilboar/reference-brief.md on the models
# branch.)
#
#   python scripts/blender/quilboar_caster.py <dir holding quilboar.blend> <out dir>
#
# Writes <out>/earthcaller.glb (every clip), .blend and _texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=f'{SRC}/quilboar.blend')
rig = bpy.data.objects['Quilboar_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local

removed = bpy.data.collections['removed-original-parts']
club = bpy.data.objects['Quilboar_Club']
for c in club.users_collection: c.objects.unlink(club)
removed.objects.link(club); club.hide_render = club.hide_viewport = True

base = bpy.data.materials['quilboar']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
W_, H_ = tex.size
px = np.array(tex.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
rng = np.random.default_rng(29)
mat = base.copy(); mat.name = 'earthcaller'
def rect(r, c):  # the swatch's slice (row 0 = the top row of swatches)
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
rng = np.random.default_rng(11)
def blotch(h, w, cells=(6, 12), amt=0.06):
    """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance)."""
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

def recolour(r, c, dark, light, mottle=0.0):
    """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
    ys, xs = rect(r, c)
    s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    col = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
    if mottle: col = col * blotch(SH, SW, amt=mottle)[..., None]
    px[ys, xs, :3] = np.clip(col, 0, 1)

def paint(sw, fn):
    """Paint a swatch from fn(u, v) -> colour, u across (0..1), v up it (0 at the bottom)."""
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t

def move_faces(ob, pick):
    """pick(bone) -> swatch or None; each face moves (its UVs shifted whole) onto the swatch for its main bone."""
    me = ob.data; uv = me.uv_layers.active.data
    names = {g.index: g.name for g in ob.vertex_groups}
    for p in me.polygons:
        tot = {}
        for vi in p.vertices:
            for g in me.vertices[vi].groups: tot[names[g.group]] = tot.get(names[g.group], 0) + g.weight
        to = pick(max(tot, key=tot.get)) if tot else None
        if not to: continue
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4


def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material or mat
    def add(self, verts, faces, uvs, w):
        """faces index into `verts`; uvs one (u, v) per face corner; w a {bone: weight} for all."""
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += [w] * len(verts)
    def build(self, mirror=False, smooth=False):
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
        name = self.name[:-2] + '_R' if mirror else self.name
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                b = b.replace('.l', '.r') if mirror else b
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob

def V(*a): return Vector(a)
def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a fur tuft, a rag flap, a claw): a diamond section at stations down its length,
    narrowing to a point; `bend` curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    verts.append(V(*root) + D * L + bend * L); ti = len(verts) - 1
    U = [0, 0.5, 1, 0.5]
    faces, fuv = [], []
    for i in range(len(st) - 1):
        a, b = i * 4, (i + 1) * 4
        for k in range(4):
            k2 = (k + 1) % 4
            faces.append((a + k, a + k2, b + k2, b + k))
            fuv.append([swatch_uv(sw, U[k], st[i]), swatch_uv(sw, U[k2], st[i]), swatch_uv(sw, U[k2], st[i + 1]), swatch_uv(sw, U[k], st[i + 1])])
    a = (len(st) - 1) * 4
    for k in range(4):
        k2 = (k + 1) % 4
        faces.append((a + k, a + k2, ti)); fuv.append([swatch_uv(sw, U[k], st[-1]), swatch_uv(sw, U[k2], st[-1]), swatch_uv(sw, 0.5, 1)])
    faces.append((0, 3, 2, 1)); fuv.append([swatch_uv(sw, 0, 0), swatch_uv(sw, 0.5, 0), swatch_uv(sw, 1, 0), swatch_uv(sw, 0.5, 0)])
    part.add(verts, faces, fuv, bones)

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, cap_end=True):
    """A tapered tube through `pts` (the last radius may be 0: a point), its UVs wrapped round and down the swatch."""
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0:
        faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if radii[-1] > 0 and cap_end:
        faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, bones)

def ball(part, sw, c, r, bones, rings=5, sides=8, front=None):
    """A low-poly sphere (scaled by r, a number or an (x, y, z) triple). With `front` (a direction), its UVs are laid
    flat as seen from there (for the eyes); otherwise wrapped round the swatch."""
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [], [], []
    top = len(verts); verts.append(c + V(0, 0, r.z))
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    def uv(i):
        p = verts[i] - c
        if front is not None:
            f = V(*front).normalized(); a = f.cross(V(0, 0, 1)).normalized(); b = a.cross(f)
            return swatch_uv(sw, 0.5 + 0.5 * p.dot(a) / max(r), 0.5 + 0.5 * p.dot(b) / max(r))
        return swatch_uv(sw, 0.5 + 0.5 * math.atan2(p.y, p.x) / math.pi, 0.5 + 0.5 * p.z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        f = (top, ring(1, k + 1), ring(1, k)); faces.append(f); fuv.append([uv(x) for x in f])
        f = (bot, ring(rings - 1, k), ring(rings - 1, k + 1)); faces.append(f); fuv.append([uv(x) for x in f])
        for i in range(1, rings - 1):
            f = (ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)); faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)


def disc(part, sw, c, n, up, rx, ry, th, bones, sides=12):
    n = n.normalized(); a = up.cross(n).normalized(); b = n.cross(a)
    verts, faces, fuv = [], [], []
    for side_ in (1, -1):
        verts.append(c + n * th * side_ * 0.5)
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(c + a * math.cos(ang) * rx + b * (math.sin(ang) * ry) + n * th * side_ * 0.5 * 0.6)
    uvp = lambda k: swatch_uv(sw, 0.5 + 0.5 * math.cos(2 * math.pi * k / sides), 0.5 + 0.5 * math.sin(2 * math.pi * k / sides))
    o = sides + 1
    for k in range(sides):
        k2 = (k + 1) % sides
        faces.append((0, 1 + k, 1 + k2)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(k), uvp(k2)])
        faces.append((o, o + 1 + k2, o + 1 + k)); fuv.append([swatch_uv(sw, 0.5, 0.5), uvp(k2), uvp(k)])
        faces.append((1 + k, o + 1 + k, o + 1 + k2, 1 + k2)); fuv.append([uvp(k), uvp(k), uvp(k2), uvp(k2)])
    part.add(verts, faces, fuv, bones)
S_SKIN, S_FUR, S_KILT, S_QUILL, S_QUILL2 = (2, 5), (1, 4), (1, 5), (0, 5), (3, 0)

# ---- The atlas: robe red where the tusker is bare, teal zigzags, blue-teal quills ----
RED_D, RED, RED_L = rgb(70, 10, 16), rgb(146, 24, 30), rgb(196, 60, 52)
TEAL_D, TEAL, TEAL_L = rgb(10, 90, 96), rgb(36, 170, 160), rgb(130, 230, 210)
QT_ROOT, QT_MID, QT_TIP = rgb(24, 50, 62), rgb(110, 176, 186), rgb(226, 246, 240)
def zig(u, v, at, h=0.06, n=4, w=0.035):
    """A zigzag band round the swatch at height `at`: n teeth across, amplitude h, half-width w."""
    tri = np.abs(((u * n) % 1) - 0.5) * 2
    return 1 - ss(w * 0.6, w, np.abs(v - (at - h / 2 + h * tri)))
def robe_fn(dark=1.0, bands=(0.82,)):
    def f(u, v):
        col = mix(RED_D, RED, ss(0, 0.75, v)) * blotch(SH, SW, amt=0.06)[..., None] * dark
        for at in bands:
            col = mix(col, TEAL_D, (1 - ss(0.05, 0.07, np.abs(v - at))))           # a dark teal band
            col = mix(col, TEAL_L, zig(u, v, at, h=0.07, n=5, w=0.025))             # its zigzag
        return col
    return f
paint((1, 0), robe_fn(bands=(0.85,)))
paint((1, 1), robe_fn(bands=(0.2,)))
paint(S_SKIN, robe_fn(bands=(0.35, 0.6, 0.85)))           # (the hump, chest and upper arms: the robe's shoulders)
paint(S_FUR, robe_fn(dark=0.85, bands=(0.25, 0.75)))   # (the belly: the robe's front)
paint(S_KILT, robe_fn(dark=0.7, bands=()))
S_ROBE, S_BARK, S_STONE, S_BEAD = (3, 1), (3, 2), (3, 3), (3, 4)
recolour(1, 2, TEAL_D, TEAL)                     # (the tusker's fur trims: teal braid)
recolour(0, 6, RED_D, RED)                       # (the bracers: red cuffs)
recolour(0, 7, RED_D, RED)                       # (the neck under the hump: the robe's collar)
# The tusker's kilt (its faces on the kilt swatch, in the torso mesh) would poke through the robe: taken off.
torso_ob = bpy.data.objects['Quilboar_Torso']
bm = bmesh.new(); bm.from_mesh(torso_ob.data); uvl = bm.loops.layers.uv.active
def on_swatch(f, sw):
    u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
    return (3 - int(v * 4), int(u * 8)) == sw
bmesh.ops.delete(bm, geom=[f for f in bm.faces if on_swatch(f, S_KILT)], context='FACES')
bm.to_mesh(torso_ob.data); bm.free()
paint(S_ROBE, lambda u, v: mix(mix(RED_D * 0.8, RED, ss(0.0, 0.8, v)) * blotch(SH, SW, amt=0.06)[..., None], TEAL, (1 - ss(0.1, 0.12, v)) * 0.9)
      + (TEAL_L - RED)[None, None] * zig(u, v, 0.2, h=0.08, n=6, w=0.03))      # (v = 0 at the hem)
def qfn(u, v):
    col = mix(QT_ROOT, QT_MID, ss(0.1, 0.35, v)); col = mix(col, QT_TIP, ss(0.78, 0.95, v))
    return col * (1 - 0.25 * ss(0.4, 1, np.abs(u - 0.5) * 2))
paint(S_QUILL, qfn); paint(S_QUILL2, lambda u, v: qfn(u, v) * 0.82)
paint(S_BARK, lambda u, v: mix(rgb(44, 28, 18), rgb(116, 80, 46), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.7 + 0.3 * ss(0, 0.6, v)))
paint(S_STONE, lambda u, v: mix(rgb(70, 60, 50), rgb(160, 146, 126), ss(0, 0.8, v)))
paint(S_BEAD, lambda u, v: mix(rgb(176, 160, 120), rgb(250, 242, 220), ss(0, 0.7, v)))
img = bpy.data.images.new('earthcaller_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/earthcaller_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Quilboar'):
        for i, m in enumerate(o.data.materials):
            if m == base: o.data.materials[i] = mat
glow = bpy.data.materials.new('earthcaller_glow'); glow.use_nodes = True
b = glow.node_tree.nodes['Principled BSDF']
b.inputs['Base Color'].default_value = (1.0, 0.7, 0.25, 1); b.inputs['Emission Color'].default_value = (1.0, 0.6, 0.15, 1)
b.inputs['Emission Strength'].default_value = 2.5; b.inputs['Roughness'].default_value = 0.6

# ---- The robe's skirt: from the belt to the ground, flaring; its lower rings follow the legs, so it swings ----
skirt = Part('Quilboar_Skirt')
NS_, ZS = 16, [0.66, 0.5, 0.34, 0.18, 0.04]
verts, faces, fuv, ws = [], [], [], []
for i, z in enumerate(ZS):
    t = i / (len(ZS) - 1)
    for k in range(NS_ + 1):
        a = 2 * math.pi * k / NS_
        rx, ry = 0.45 + 0.14 * t, 0.41 + 0.14 * t
        x = math.sin(a) * rx; verts.append((x, -0.02 - math.cos(a) * ry, z))
        wl = min(1, max(0, 0.5 + x / 0.3)); leg = 0.55 * t
        ws.append({'hips': 1 - leg, 'upperleg.l': leg * wl, 'upperleg.r': leg * (1 - wl)})
for i in range(len(ZS) - 1):
    for k in range(NS_):
        a, b2 = i * (NS_ + 1) + k, (i + 1) * (NS_ + 1) + k
        faces.append((a, a + 1, b2 + 1, b2))
        vv = lambda j: 1 - j / (len(ZS) - 1)
        fuv.append([swatch_uv(S_ROBE, k / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i + 1)), swatch_uv(S_ROBE, k / NS_, vv(i + 1))])
# (a second, inner wall a little inside, facing in, so the skirt has thickness and no see-through back faces)
n0 = len(verts)
for i, z in enumerate(ZS):
    for k in range(NS_ + 1):
        x, y, zz = verts[i * (NS_ + 1) + k]; verts.append((x * 0.94, -0.02 + (y + 0.02) * 0.94, zz)); ws.append(ws[i * (NS_ + 1) + k])
for i in range(len(ZS) - 1):
    for k in range(NS_):
        a, b2 = n0 + i * (NS_ + 1) + k, n0 + (i + 1) * (NS_ + 1) + k
        faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.5, 0.5)] * 4)
for k in range(NS_):  # the hem joining the walls
    a, b2 = (len(ZS) - 1) * (NS_ + 1) + k, n0 + (len(ZS) - 1) * (NS_ + 1) + k
    faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.5, 0.05)] * 4)
skirt.add(verts, faces, fuv, {}); skirt.weights = ws
ob = skirt.build(smooth=True)
for p in ob.data.polygons: p.use_smooth = True

# ---- The staff: a crooked branch held upright, its head a cage of roots clutching the glowing earth-stone ----
def hl(x, y, z): return tuple(handslot_mw @ V(x, -y, z))  # (its -Y: up out of his fist as his arm hangs)
SB = {'hand.r': 1.0}
staff = Part('Quilboar_Staff')
LEAN = lambda y: V(0.0, 0, 0.18 * max(0.0, y) / 1.5)
def sp(y, d=V(0, 0, 0)): return hl(*(V(0, y, 0) + LEAN(y) + d))
tube(staff, S_BARK, [sp(-0.3), sp(-0.05, V(0.02, 0, 0)), sp(0.55, V(-0.03, 0, 0)), sp(1.15, V(0.03, 0, 0)), sp(1.45)], [0.04, 0.045, 0.042, 0.048, 0.06], SB, sides=7)
for k in range(4):
    a = 2 * math.pi * k / 4 + 0.4; o = V(math.cos(a), 0, math.sin(a))
    tube(staff, S_BARK, [sp(1.42, o * 0.03), sp(1.56, o * 0.15), sp(1.76, o * 0.13), sp(1.88, o * 0.02)], [0.028, 0.024, 0.018, 0.0], SB, sides=5)
for k in range(5):  # quills bound round the staff under its head, sticking out
    a = 2 * math.pi * k / 5; o = V(math.cos(a), 0.25, math.sin(a)).normalized()
    p0 = V(*sp(1.32)); M3 = handslot_mw.to_3x3() @ Matrix.Scale(-1, 3, V(0, 1, 0))
    d = M3 @ o
    tube(staff, S_QUILL, [tuple(p0), tuple(p0 + d * 0.15), tuple(p0 + d * 0.28)], [0.022, 0.016, 0.0], SB, sides=4)
tube(staff, S_BEAD, [sp(1.28), sp(1.33), sp(1.38)], [0.065, 0.068, 0.065], SB, sides=7)
staff.build()
stone = Part('Quilboar_Stone', glow)
ball(stone, S_STONE, sp(1.66), (0.12, 0.12, 0.14), SB, rings=5, sides=8)
stone.build(smooth=True)
# Beads and stones round the neck, over the robe.
beads = Part('Quilboar_Beads')
NB = V(0, -0.2, 1.08)
for i in range(11):
    a = math.radians(-80 + 160 * i / 10)
    p = V(math.sin(a) * 0.3, -math.cos(a) * 0.2 - 0.18, 1.0 + 0.12 * abs(math.sin(a)))
    big = i % 2 == 0
    ball(beads, S_BEAD if big else S_STONE, tuple(p), 0.045 if big else 0.035, {'chest': 1.0}, rings=4, sides=6)
beads.build()

rig.data.pose_position = 'POSE'
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Quilboar') and not o.hide_render]
print('EARTHCALLER triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in MESHES))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/earthcaller.blend')
bpy.ops.object.select_all(action='DESELECT')
for o in MESHES: o.select_set(True)
rig.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/earthcaller.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('EARTHCALLER exported', os.path.getsize(f'{OUT}/earthcaller.glb'))
