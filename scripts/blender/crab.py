# Builds the crab in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb on the
# models branch), as the scorpid does: its armature and all five clips kept (renamed Crab_Idle, _Walk, _Attack,
# _Hit, _Death), its chibi mesh set aside (hidden, in `removed-original-parts`). KayKit has no arthropod and none of
# our packs has a crab; the spider rig has the crab's body plan already: legs that arch up above the body and
# down to planted feet, and an attack that lifts the front pair (here the claws).
#
# The crawlers of Classic WoW (reference brief: mobs/crab/reference-brief.md on the models branch): a small,
# wide, glossy shell held off the ground on tall, spindly, angular legs whose knees rise above it; a frowning face
# along its front edge (two brow ridges in a V, a pale mouth of bars below), two eyestalks with dark tips; and two
# unequal claws held out in front: on its left a huge rounded crusher with thick blunt fingers in a C, on its
# right a long slender cutter with scissor fingers reaching to the ground. Glossy deep blue with pale cyan
# highlights (the Tide, Sea and Clattering Crawlers'), lavender face and joints.
#
# One material: a 1024 px atlas of 8 x 4 swatches painted here from a palette. Two colour variants are written
# beside it as textures (-variant-a, ivory, the Reef Crawlers'; -variant-b, teal and lilac, the Sand and Shore
# Crawlers'). Smooth: the swept parts are subdivided once.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/crab.py <Spider.glb> <out dir>
#
# Writes <out>/crab.glb, <out>/crab.blend and <out>/crab_texture.png (+ the variants' textures).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Quaternion, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
KEY = 'crab'
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['SpiderArmature']
rig.name = f'{KEY}_rig'
rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
RENAME = {'Spider_Idle': 'Crab_Idle', 'Spider_Walk': 'Crab_Walk', 'Spider_Attack': 'Crab_Attack', 'Spider_Jump': 'Crab_Hit', 'Spider_Death': 'Crab_Death'}
for a in bpy.data.actions:  # (the importer names them '<armature>|<clip>'; the game looks them up by clip name)
    n = a.name.split('|', 1)[1] if '|' in a.name else a.name
    a.name = RENAME.get(n, n)

removed = bpy.data.collections.new('removed-original-parts'); bpy.context.scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in list(o.users_collection): c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = True; o.hide_viewport = True
removed.hide_render = True; removed.hide_viewport = True

def V(*a): return Vector(a)
def J(name):  # a bone's head in the world, rest pose (Z up, facing -Y; +X is its left)
    return rig.matrix_world @ rig.data.bones[name].head_local
J0 = {b.name: J(b.name) for b in rig.data.bones}  # (as imported, before the legs are shrunk)

# Each leg's chain shrunk toward the ground under its hip (uniformly: every bone keeps its direction, so the clips'
# rotations pose it the same way, only smaller, the tip still on the ground). Short, thick walking legs (Steve: chunky,
# not a spider), the knees no higher than the shell; the claws' arms drawn in less, so the claws stay big.
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
inv = rig.matrix_world.inverted()
LEG_SCALE = {'MidFrontLeg': 0.52, 'MidBackLeg': 0.5, 'BackLeg': 0.48, 'FrontLeg': 0.66}
for leg, s in LEG_SCALE.items():
    for side in 'LR':
        chain = [rig.data.edit_bones[f'{leg}{n}.{side}'] for n in ('', '2', '3')]
        hipw = rig.matrix_world @ chain[0].head
        Q = inv @ V(hipw.x, hipw.y, 0)
        for eb in chain:
            h, t = Q + (eb.head - Q) * s, Q + (eb.tail - Q) * s
            eb.use_connect = False; eb.head, eb.tail = h, t
bpy.ops.object.mode_set(mode='OBJECT')

# ---- The texture: 8 x 4 swatches (128 x 256 px each at 1024), painted from a palette ----
W_ = H_ = 1024
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t

def blotch(h, w, rng, cells=(6, 12), amt=0.06):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

(S_SHELL, S_LEG, S_CLAW, S_JOINT, S_BELLY, S_FACE, S_EYE, S_SPIKE, S_FINGER, S_STALK) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1)

PALETTES = {
    # The Tide, Sea and Clattering Crawlers: glossy deep blue, pale cyan sheen, lavender face and joints.
    'main': dict(dark=rgb(6, 10, 40), base=rgb(26, 56, 170), light=rgb(96, 176, 255), sheen=rgb(225, 245, 255),
                 face=rgb(184, 168, 214), face_d=rgb(60, 46, 100), joint=rgb(176, 186, 236), belly=rgb(160, 150, 200),
                 tip=rgb(14, 14, 36), eye=rgb(16, 12, 24)),
    # variant-a: the Reef Crawlers' ivory, tan in the creases.
    'variant-a': dict(dark=rgb(80, 60, 40), base=rgb(206, 186, 146), light=rgb(246, 236, 206), sheen=rgb(255, 252, 240),
                      face=rgb(226, 190, 186), face_d=rgb(120, 70, 70), joint=rgb(236, 220, 196), belly=rgb(210, 196, 170),
                      tip=rgb(60, 40, 30), eye=rgb(20, 14, 10)),
    # variant-b: the Sand and Shore Crawlers' teal legs and claws, pale lilac face.
    'variant-b': dict(dark=rgb(10, 50, 50), base=rgb(40, 150, 136), light=rgb(150, 236, 210), sheen=rgb(236, 255, 246),
                      face=rgb(220, 196, 230), face_d=rgb(110, 80, 130), joint=rgb(230, 220, 236), belly=rgb(200, 190, 210),
                      tip=rgb(20, 40, 40), eye=rgb(16, 12, 24)),
}
px = np.zeros((H_, W_, 4), dtype=np.float32); px[..., 3] = 1

def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

def paint_all(P):
    rng = np.random.default_rng(11)
    B = lambda a=0.05: blotch(SH, SW, rng, amt=a)[..., None]
    top = lambda u: 1 - np.abs(u - 0.5) * 2  # (the sweeps' UVs: u round from the belly (0, 1) to the top (0.5))
    def gloss(u, v, t):
        """Glossy enamel: dark at the sides, the base over the top, a pale band where the light catches it, a sheen line."""
        col = mix(P['dark'], P['base'], ss(0.0, 0.55, t))
        col = mix(col, P['light'], ss(0.62, 0.84, t) * 0.8)
        col = mix(col, P['sheen'], ss(0.86, 0.98, t) * 0.85)
        return col
    # The shell: v from the back (0) to the front (1). Grooves in an H over the top (the crab's regions), pale streaks
    # fanning back from the front lobes, the front rim darker where it turns under to the face.
    def shell(u, v):
        t = top(u); col = gloss(u, v, t); x = u - 0.5
        g = ss(0.022, 0.008, np.abs(np.abs(x) - 0.1)) * ss(0.25, 0.4, v) * ss(0.85, 0.7, v)  # (the H's uprights)
        g = np.maximum(g, ss(0.02, 0.006, np.abs(v - 0.5)) * ss(0.11, 0.08, np.abs(x)))  # (its bar)
        g = np.maximum(g, ss(0.02, 0.008, np.abs(v - (0.95 - np.abs(x) * 1.6))) * ss(0.24, 0.12, np.abs(x)) * ss(0.6, 0.8, v))  # (a V over the brow)
        col = mix(col, P['dark'], g * 0.8)
        streak = (0.5 + 0.5 * np.cos(np.abs(x) * 70)) * ss(0.6, 0.95, v) * ss(0.04, 0.12, np.abs(x)) * ss(0.4, 0.7, t)
        col = mix(col, P['sheen'], streak * 0.35)
        col = mix(col, P['dark'], ss(0.93, 1.0, v) * 0.4)
        return col * B(0.04)
    paint(S_SHELL, shell)
    # The legs: v from the root (0) to the tip (1), glossy, darkening to a near-black point.
    def leg(u, v):
        t = top(u); col = gloss(u, v, t)
        col = mix(col, P['tip'], ss(0.8, 1.0, v) * 0.9)
        return col * B(0.03)
    paint(S_LEG, leg)
    # The claws' arms and hands: glossy, a big sheen; the hand paler toward the fingers.
    def claw(u, v):
        t = top(u); col = gloss(u, v, t)
        col = mix(col, P['light'], ss(0.4, 1.0, v) * ss(0.3, 0.7, t) * 0.35)
        return col * B(0.04)
    paint(S_CLAW, claw)
    paint(S_JOINT, lambda u, v: mix(P['joint'] * 0.65, P['joint'], ss(0.2, 0.8, v)) * B(0.03))
    paint(S_BELLY, lambda u, v: mix(P['belly'] * 0.6, P['belly'], ss(0.0, 0.6, top(u))) * B(0.04))
    # The face (a ball's planar UVs: u across, v up): lavender, a row of dark mouth bars down its middle, darker below.
    def face(u, v):
        col = mix(P['face_d'], P['face'], ss(0.1, 0.65, v))
        bars = ss(0.018, 0.006, np.abs(((u - 0.5) * 9 + 0.5) % 1 - 0.5) / 9) * ss(0.32, 0.22, np.abs(u - 0.5)) * ss(0.78, 0.6, v) * ss(0.1, 0.25, v)
        col = mix(col, P['face_d'] * 0.5, bars * 0.85)
        return col * B(0.03)
    paint(S_FACE, face)
    # The eyes: glossy black, a white glint up and forward.
    paint(S_EYE, lambda u, v: mix(P['eye'], rgb(255, 255, 255), ss(0.09, 0.05, np.sqrt((u - 0.38) ** 2 + (v - 0.66) ** 2 * 0.3)) * 0.9))
    paint(S_SPIKE, lambda u, v: mix(P['light'], P['tip'], ss(0.3, 0.95, v)))
    # The fingers: v from the root (0) to the tip (1); glossy, the tips dark.
    def finger(u, v):
        t = top(u); col = gloss(u, v, t)
        col = mix(col, P['tip'], ss(0.65, 1.0, v) * 0.85)
        return col * B(0.03)
    paint(S_FINGER, finger)
    paint(S_STALK, lambda u, v: mix(P['joint'] * 0.7, P['joint'], ss(0.0, 1.0, v)))

def save_png(name, path):
    im = bpy.data.images.new(name, W_, H_); im.pixels[:] = px.ravel()
    im.filepath_raw = path; im.file_format = 'PNG'; im.save(); return im
for vname in ('variant-a', 'variant-b'):
    paint_all(PALETTES[vname]); save_png(f'{KEY}_{vname}', f'{OUT}/{KEY}-{vname}_texture.png')
P = PALETTES['main']
paint_all(P)
img = save_png(f'{KEY}_texture', f'{OUT}/{KEY}_texture.png'); img.pack()
mat = bpy.data.materials.new(KEY); mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tex = mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = img
mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.35
bsdf.inputs['Metallic'].default_value = 0.0

# ---- Geometry helpers ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material or mat
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += list(w) if isinstance(w, list) else [w] * len(verts)
    def build(self, subdiv=1):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                if x <= 0: continue
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        if subdiv:
            bpy.context.view_layer.objects.active = ob; ob.select_set(True)
            m = ob.modifiers.new('Sub', 'SUBSURF'); m.levels = subdiv; m.render_levels = subdiv; m.uv_smooth = 'PRESERVE_BOUNDARIES'
            bpy.ops.object.modifier_apply(modifier='Sub'); ob.select_set(False)
        ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted()  # (the rig is scaled 100 and turned: the parts are built in world space)
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        return ob

def sweep(part, sw, pts, rx, rup, rdn, bones, up=V(0, 0, 1), sides=12, v0=0.0, v1=1.0, cap=True, ups=None):
    """A body swept along `pts`: at each an oval ring, rx wide (sideways), rup above and rdn below (`up`, or ups[i],
    sets which way is above). An r of 0 closes the end to a point. UVs: u round from the belly (0) over the top (0.5),
    v along. `bones`: one {bone: weight} for all, or one per point, or a function of t along."""
    verts, faces, fuv, rings, wts = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        p = V(*pts[i])
        d = (V(*pts[min(i + 1, n - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        U = ups[i] if ups else up
        Uo = (U - d * U.dot(d)).normalized(); S = d.cross(Uo)
        w = bones(i / (n - 1)) if callable(bones) else (bones[i] if isinstance(bones, list) else bones)
        if rx[i] == 0 and rup[i] == 0:
            verts.append(p); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides  # 0 at the belly, pi at the top
            s, cs = math.sin(ang), -math.cos(ang)
            rz = rup[i] if cs > 0 else rdn[i]
            verts.append(p + S * (rx[i] * s) + Uo * (rz * cs)); wts.append(w); ring.append(len(verts) - 1)
        rings.append(ring)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            elif q[0] == q[1]: faces.append((q[0], q[2], q[3])); fuv.append([uq[0], uq[2], uq[3]])
            else: faces.append(q); fuv.append(uq)
    if cap and rings[0][0] != rings[0][1]: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if cap and rings[-1][0] != rings[-1][1]: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, wts)

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, up=V(0, 0, 1)):
    sweep(part, sw, pts, radii, radii, radii, bones, up=up, sides=sides, v0=v0, v1=v1)

def ball(part, sw, c, r, bones, rings=5, sides=8):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [c + V(0, 0, r.z)], [], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    uv = lambda i: swatch_uv(sw, 0.5 + 0.4 * (verts[i] - c).x / r.x, 0.5 + 0.4 * (verts[i] - c).z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        for f in [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))] + \
                 [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]:
            faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)

def spike(part, root, D, L, r, bones, bend=V(0, 0, 0), sw=S_SPIKE, sides=6):
    """A thick horn: a cone of rings from `root` along D, curving by `bend`, to a point."""
    D = D.normalized(); pts, rad = [], []
    for s, k in ((0, 1.0), (0.3, 0.8), (0.6, 0.5), (0.85, 0.25), (1.0, 0)):
        pts.append(V(*root) + D * (L * s) + bend * (L * s * s)); rad.append(r * k)
    tube(part, sw, pts, rad, bones, sides=sides, up=V(0, 1, 0) if abs(D.z) > 0.7 else V(0, 0, 1))

def lerp_w(a, b, t):
    t = min(1, max(0, t))
    return {k: a.get(k, 0) * (1 - t) + b.get(k, 0) * t for k in set(a) | set(b)}

body, limbs, claws, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_legs'), Part(f'{KEY}_claws'), Part(f'{KEY}_eyes')
spk, knobs = Part(f'{KEY}_spikes'), Part(f'{KEY}_knobs')  # (the spikes and the joints: not subdivided)
HEAD, THX, ABD = {'Head': 1}, {'Thorax': 1}, {'Abdomen': 1}
def shell_w(t):  # (t from the back (0) to the front (1))
    return lerp_w(ABD, THX, t * 2) if t < 0.5 else lerp_w(THX, HEAD, (t - 0.5) * 2)

# ---- The shell: small, wide and glossy, domed, wider at the front than the back, its front edge squared over the face ----
CZ = 0.56
sy = [0.8, 0.74, 0.56, 0.28, -0.02, -0.3, -0.5, -0.6, -0.66, -0.68]
srx = [0.0, 0.46, 0.76, 0.96, 1.06, 1.08, 1.02, 0.88, 0.68, 0.0]
sup = [0.0, 0.26, 0.44, 0.56, 0.6, 0.58, 0.5, 0.36, 0.2, 0.0]
sdn = [0.0, 0.16, 0.24, 0.28, 0.28, 0.28, 0.26, 0.2, 0.14, 0.0]
szo = [0.02, 0.02, 0.02, 0.02, 0.02, 0.02, 0.03, 0.04, 0.04, 0.04]
sweep(body, S_SHELL, [V(0, y, CZ + z) for y, z in zip(sy, szo)], srx, sup, sdn, lambda t: shell_w(t), sides=16)
# The belly under it, pale and flat.
sweep(body, S_BELLY, [V(0, y, CZ - 0.12) for y in (0.6, 0.4, 0.0, -0.3, -0.5)], [0.3, 0.6, 0.72, 0.66, 0.4], [0.05] * 5,
      [0.08, 0.12, 0.14, 0.12, 0.08], lambda t: shell_w(t), sides=10)
# Two brow ridges in a V over the face, and short spikes along the shell's front corners.
for sx in (-1, 1):
    sweep(body, S_SHELL, [V(sx * 0.05, -0.53, CZ + 0.36), V(sx * 0.2, -0.5, CZ + 0.42), V(sx * 0.36, -0.42, CZ + 0.43), V(sx * 0.52, -0.32, CZ + 0.38)],
          [0.08, 0.1, 0.09, 0.05], [0.07, 0.09, 0.07, 0.03], [0.04] * 4, HEAD, sides=8, v0=0.85, v1=1.0)
    for k, (y, x) in enumerate(((-0.5, 0.74), (-0.36, 0.88), (-0.18, 0.95))):
        spike(spk, V(sx * x * 1.1, y, CZ + 0.04), V(sx * 1, -0.5 + k * 0.2, 0.25), 0.2 - k * 0.03, 0.06, lerp_w(THX, HEAD, 0.8 - k * 0.3), sides=8)

# ---- The face: a pale lavender mouth below the shell's front edge (its bars painted on), and the eyestalks ----
ball(body, S_FACE, V(0, -0.6, CZ + 0.0), (0.36, 0.13, 0.2), HEAD, rings=7, sides=12)
for sx in (-1, 1):
    base = V(sx * 0.15, -0.56, CZ + 0.3)
    top_ = V(sx * 0.21, -0.64, CZ + 0.62)
    tube(body, S_STALK, [base, base.lerp(top_, 0.5) + V(sx * 0.01, 0, 0), top_], [0.055, 0.045, 0.04], HEAD, sides=8)
    ball(eyes, S_EYE, top_ + V(0, -0.02, 0.04), (0.075, 0.075, 0.085), HEAD, rings=7, sides=10)

# ---- The six walking legs: tall and spindly, the knee above the shell, angular segments to a dark point ----
def tip_of(leg, side, foot):
    s = LEG_SCALE[leg]; h0 = J0[f'{leg}.{side}']; Q = V(h0.x, h0.y, 0)
    return Q + (J0[foot] - Q) * s
LEGS = [('MidFrontLeg', 'MidFrontFoot.L', 'MidFrontFoot.R'), ('MidBackLeg', 'MidBackFoot.L', 'MidBackFoot.R'), ('BackLeg', 'BackFoot.L', 'BackFoot.R')]
for li, (leg, fl, fr) in enumerate(LEGS):
    for side, foot in (('L', fl), ('R', fr)):
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J(b1), J(b2), J(b3), tip_of(leg, side, foot)
        root = V(hip.x * 1.15, hip.y * 1.1, CZ - 0.06)
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        # (each segment fattest in its middle, pinched at the joints: the crab's look; the upper segment flattened)
        pts = [root, root.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank, ank.lerp(tip, 0.45), ank.lerp(tip, 0.85), tip]
        rad = [0.17, 0.21, 0.15, 0.18, 0.13, 0.13, 0.08, 0]
        wts = [W1, W1, lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5), W3, W3, W3]
        sweep(limbs, S_LEG, pts, [r * 0.85 for r in rad], [r * 1.35 for r in rad], [r * 1.15 for r in rad], wts, sides=8)
        for p, r, w in ((knee, 0.15, wts[2]), (ank, 0.13, wts[4])):
            ball(knobs, S_JOINT, p, r, w, rings=5, sides=8)

# ---- The claws: on the front legs (rigid with their bones: the clips' rotations lift and swing them). On its left
# (+X) a huge rounded crusher, thick blunt fingers meeting in a C; on its right a long slender cutter whose scissor
# fingers reach to the ground. ----
for side in 'LR':
    sx = 1 if side == 'L' else -1
    big = side == 'L'
    b1, b2, b3 = f'FrontLeg.{side}', f'FrontLeg2.{side}', f'FrontLeg3.{side}'
    hip, knee, ank = J(b1), J(b2), J(b3)
    root = V(hip.x * 1.1, hip.y - 0.1, CZ - 0.04)
    W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
    ra = 0.22 if big else 0.16
    sweep(claws, S_CLAW, [root, root.lerp(knee, 0.5), knee], [ra * 0.8, ra, ra * 0.8], [ra, ra * 1.25, ra], [ra * 0.9, ra * 1.1, ra * 0.9],
          [W1, W1, lerp_w(W1, W2, 0.5)], sides=10, v0=0.0, v1=0.2)
    ball(knobs, S_JOINT, knee, ra * 0.9, lerp_w(W1, W2, 0.5), rings=7, sides=10)
    rb = 0.26 if big else 0.18
    sweep(claws, S_CLAW, [knee, knee.lerp(ank, 0.5), ank], [rb * 0.8, rb, rb * 0.85], [rb * 0.9, rb * 1.2, rb], [rb * 0.8, rb * 1.1, rb * 0.9],
          [lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5)], sides=10, v0=0.2, v1=0.4)
    ball(knobs, S_JOINT, ank, rb * 0.9, lerp_w(W2, W3, 0.5), rings=7, sides=10)
    # The hand: forward and in from the wrist; tall and narrow (a crab's claw is flattened side to side).
    hd = V(-sx * (0.5 if big else 0.25), -1, 0.02 if big else -0.3).normalized()
    up = V(0, 0, 1)
    Uz = (up - hd * up.dot(hd)).normalized()
    if big:
        hl, hrx, hup, hdn, HL = [-0.1, 0.12, 0.4, 0.68, 0.9, 1.0], [0.2, 0.34, 0.4, 0.4, 0.36, 0.28], [0.22, 0.4, 0.48, 0.48, 0.45, 0.37], [0.2, 0.36, 0.42, 0.42, 0.4, 0.33], 0.98
    else:
        hl, hrx, hup, hdn, HL = [-0.06, 0.12, 0.36, 0.58, 0.7], [0.16, 0.22, 0.24, 0.21, 0.16], [0.17, 0.27, 0.3, 0.27, 0.21], [0.16, 0.24, 0.27, 0.24, 0.19], 0.68
    sweep(claws, S_CLAW, [ank + hd * t for t in hl], hrx, hup, hdn, W3, up=up, sides=14, v0=0.4, v1=1.0)
    # The fingers from the hand's end: the fixed one from its lower edge curling up, the movable one from its upper
    # edge curling down, the tips almost meeting (a gap between: the C).
    P1 = ank + hd * (HL - 0.04)
    if big: fl, fr0, gap, curl = 0.78, 0.19, 0.22, 0.26
    else: fl, fr0, gap, curl = 0.8, 0.13, 0.12, 0.08
    for k, sgn in enumerate((-1, 1)):  # (-1: the fixed finger below; +1: the movable one above)
        a = P1 + Uz * (sgn * gap)
        pts = []
        for t in (0.0, 0.25, 0.5, 0.75, 0.92, 1.0):
            p = a + hd * (fl * t) - Uz * (sgn * curl * t * t) + Uz * (0.06 * math.sin(math.pi * t) if big else 0)
            pts.append(p)
        r_ = [fr0, fr0 * 0.95, fr0 * 0.82, fr0 * 0.6, fr0 * 0.35, 0]
        sweep(claws, S_FINGER, pts, [r * (0.85 if big else 0.8) for r in r_], r_, r_, W3, up=up, sides=10)
        if big:  # (blunt knobs of teeth along the inner edges)
            for tt in (0.3, 0.55, 0.75):
                p = a + hd * (fl * tt) - Uz * (sgn * curl * tt * tt) + Uz * (0.06 * math.sin(math.pi * tt))
                ball(knobs, S_JOINT, p - Uz * sgn * fr0 * 0.75, 0.06, W3, rings=5, sides=8)

parts = [body.build(), limbs.build(), claws.build(), eyes.build(subdiv=0), spk.build(subdiv=0), knobs.build(subdiv=0)]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts])

rig.data.pose_position = 'POSE'
rig.animation_data.action = None
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KEY}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KEY}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print(KEY.upper(), 'exported', f'{OUT}/{KEY}.glb', os.path.getsize(f'{OUT}/{KEY}.glb'))
