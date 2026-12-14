# Builds the scorpid in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb on the
# models branch): its armature and all five clips kept (renamed Scorpid_Idle, _Walk, _Attack, _Hit, _Death), its
# chibi mesh set aside (hidden, in `removed-original-parts`). KayKit has no arthropod; the spider rig already has
# eight limbs with planted IK feet, a head, a thorax and an abdomen, and an attack that lifts the front pair.
#
# The scorpid of Classic WoW (reference brief: mobs/scorpid/reference-brief.md on the models branch): a broad, flat
# carapace with a dark branching mark down its middle (chunky all over, Steve: WoW's scorpids are thick-set, like
# the tarantulas) and two tall horn spikes at its front corners; huge flat
# pincers (the spider's front legs: the hand is a broad blade, wide at the wrist, that comes down to two hooked
# fingers resting on the ground, toothed along their inner edges); six thin legs; a back of overlapping plates; and
# a thick segmented tail rising straight up and curling forward over the back to a big pale bulb and a hooked sting.
# The tail is new: six new bones (Tail1..Tail5, Sting) off the Abdomen bone, keyed into every clip here (a sway at
# rest, a cock-back and strike in the attack, a flinch when hit, a droop in death).
#
# One material: a 1024 px atlas of 8 x 4 swatches painted here from a palette, spotted like the old world's
# scorpids (dark spots on lilac for the main skin, the Tanaris dunestalkers'), and the eyes as a second, glowing
# material (`scorpid_glow`). Two colour variants are written beside it as textures (-variant-a, yellow leopard,
# the Scorpashi; -variant-b, black with red spots, Durotar's). Smooth: every part is subdivided once.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/scorpid.py <Spider.glb> <out dir>
#
# Writes <out>/scorpid.glb, <out>/scorpid.blend and <out>/scorpid_texture.png (+ the variants' textures).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Quaternion, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
KEY = 'scorpid'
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
RENAME = {'Spider_Idle': 'Scorpid_Idle', 'Spider_Walk': 'Scorpid_Walk', 'Spider_Attack': 'Scorpid_Attack', 'Spider_Jump': 'Scorpid_Hit', 'Spider_Death': 'Scorpid_Death'}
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

# ---- The tail's bones: a chain off the Abdomen, up and curling forward over the back ----
TP = [V(0, 1.4, 0.6), V(0, 1.8, 0.8), V(0, 2.06, 1.22), V(0, 2.12, 1.74), V(0, 1.97, 2.24), V(0, 1.64, 2.58)]
BULB = V(0, 1.22, 2.66)
TAIL = ['Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5', 'Sting']
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
inv = rig.matrix_world.inverted()
# A scorpid sits low and its legs are short: each leg's chain is shrunk toward the ground under its hip (uniformly,
# so every bone keeps its direction and the clips' rotations pose it the same way, only smaller, the tip still on
# the ground); the walking legs to 0.62, the pincers' arms to 0.85. The foot bones are left alone and nothing is
# weighted to them: the clips' rotations already plant the legs.
LEG_SCALE = {'MidFrontLeg': 0.5, 'MidBackLeg': 0.5, 'BackLeg': 0.5, 'FrontLeg': 0.8}
for leg, s in LEG_SCALE.items():
    for side in 'LR':
        chain = [rig.data.edit_bones[f'{leg}{n}.{side}'] for n in ('', '2', '3')]
        hipw = rig.matrix_world @ chain[0].head
        Q = inv @ V(hipw.x, hipw.y, 0)
        for eb in chain:
            h, t = Q + (eb.head - Q) * s, Q + (eb.tail - Q) * s
            eb.use_connect = False; eb.head, eb.tail = h, t
prev = rig.data.edit_bones['Abdomen']
for i, name in enumerate(TAIL):
    eb = rig.data.edit_bones.new(name)
    a = TP[i]; b = TP[i + 1] if i + 1 < len(TP) else BULB
    eb.head = inv @ a; eb.tail = inv @ b
    eb.align_roll(inv.to_3x3() @ V(1, 0, 0))
    eb.parent = prev; eb.use_connect = i > 0
    prev = eb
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

(S_CARA, S_PLATE, S_TAIL, S_CLAW, S_LEG, S_SPIKE, S_BULB, S_BELLY, S_MOUTH, S_FANG) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1)

PALETTES = {
    # The dunestalkers of the old world's great desert: lilac-pink shell, dark plum spots and branching mark, pale
    # lavender spikes darkening to violet tips, a pale bulb, blue eyes.
    'main': dict(dark=rgb(70, 26, 80), base=rgb(214, 128, 200), light=rgb(255, 224, 250), spot=rgb(40, 12, 50), mark=rgb(30, 14, 40),
                 spike=rgb(236, 222, 246), spike_d=rgb(70, 30, 110), bulb=rgb(246, 236, 250), bulb_d=rgb(150, 110, 170), belly=rgb(150, 110, 140),
                 leg=rgb(170, 120, 170), eye=(0.25, 0.6, 1.0)),
    # variant-a: yellow leopard (the Scorpashi and the sand scorpids), green-tipped spikes.
    'variant-a': dict(dark=rgb(120, 80, 10), base=rgb(226, 190, 40), light=rgb(255, 246, 150), spot=rgb(50, 34, 10), mark=rgb(40, 30, 10),
                      spike=rgb(220, 240, 120), spike_d=rgb(40, 110, 20), bulb=rgb(250, 240, 170), bulb_d=rgb(170, 140, 40), belly=rgb(170, 140, 60),
                      leg=rgb(200, 160, 50), eye=(0.5, 1.0, 0.2)),
    # variant-b: black shell with red spots (Durotar's).
    'variant-b': dict(dark=rgb(10, 10, 16), base=rgb(48, 48, 62), light=rgb(150, 150, 180), spot=rgb(220, 50, 24), mark=rgb(220, 70, 30),
                      spike=rgb(200, 200, 220), spike_d=rgb(30, 30, 40), bulb=rgb(130, 130, 150), bulb_d=rgb(40, 40, 50), belly=rgb(60, 40, 40),
                      leg=rgb(50, 50, 60), eye=(1.0, 0.25, 0.1)),
}
px = np.zeros((H_, W_, 4), dtype=np.float32); px[..., 3] = 1

def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

def spots(u, v, rng, n, rmin, rmax, aspect=0.5, top_only=True):
    """A mask of soft round spots (the swatch is twice as tall as wide: aspect squashes v so spots stay round)."""
    m = np.zeros(u.shape, dtype=np.float32)
    for _ in range(n):
        cu, cv, r = rng.random(), rng.random(), rmin + rng.random() * (rmax - rmin)
        if top_only and abs(cu - 0.5) > 0.36: continue
        d = np.sqrt((u - cu) ** 2 + ((v - cv) * aspect) ** 2) / r
        m = np.maximum(m, ss(1.0, 0.75, d))
    return m

def paint_all(P):
    rng = np.random.default_rng(7)
    B = lambda a=0.06: blotch(SH, SW, rng, amt=a)[..., None]
    top = lambda u: 1 - np.abs(u - 0.5) * 2  # (the sweeps' UVs: u round from the belly (0, 1) to the spine (0.5))
    def shell(u, v, t):
        col = mix(P['dark'], P['base'], ss(0.0, 0.45, t)); col = mix(col, P['light'], ss(0.72, 1.0, t) * 0.55)
        return col
    # The carapace: v from the back (0) to the face (1). The dark branching mark down the middle (a stem with
    # branches sweeping back and out), spots either side.
    def cara(u, v):
        t = top(u); col = shell(u, v, t)
        x = np.abs(u - 0.5)
        stem = ss(0.03, 0.015, x) * ss(0.05, 0.2, v) * ss(0.98, 0.85, v)
        br = np.zeros_like(u)
        for k in range(5):
            v0 = 0.25 + k * 0.15
            along = v0 - x * 2.2  # (a branch: from the stem at v0, back and out)
            br = np.maximum(br, ss(0.03, 0.012, np.abs(v - along)) * ss(0.24 - k * 0.02, 0.15 - k * 0.02, x))
        col = mix(col, P['mark'], np.clip(stem + br, 0, 1) * ss(0.4, 0.6, t))
        col = mix(col, P['spot'], spots(u, v, rng, 40, 0.03, 0.055) * ss(0.35, 0.55, t) * ss(0.06, 0.12, x))
        return col * B(0.05)
    paint(S_CARA, cara)
    # The back's plates: each a band (v from its front edge (0) to its back (1)), a dark crease at the front where the
    # plate ahead overlaps it, a pale rim at the back; spots; the mark's stem carries on down the middle.
    def plate(u, v):
        t = top(u); col = shell(u, v, t)
        col = col * (0.62 + 0.38 * ss(0.0, 0.3, v))
        col = mix(col, P['light'], ss(0.82, 0.96, v) * ss(0.3, 0.7, t) * 0.6)
        col = mix(col, P['mark'], ss(0.035, 0.015, np.abs(u - 0.5)) * 0.9)
        col = mix(col, P['spot'], spots(u, v, rng, 22, 0.035, 0.06, aspect=0.25) * ss(0.3, 0.5, t) * ss(0.06, 0.1, np.abs(u - 0.5)))
        return col * B(0.05)
    paint(S_PLATE, plate)
    # A tail segment: like a plate, rounder, the crease at each end.
    def tail(u, v):
        t = top(u); col = shell(u, v, t)
        col = col * (0.55 + 0.45 * ss(0.0, 0.25, v) * ss(1.0, 0.8, v))
        col = mix(col, P['spot'], spots(u, v, rng, 18, 0.03, 0.05, aspect=0.25) * ss(0.25, 0.45, t) * 0.75)
        return col * B(0.05)
    paint(S_TAIL, tail)
    # The pincers: v from the wrist (0) to the fingertips (1); big spots, the fingers darkening to black tips, a pale
    # edge highlight along the top.
    def claw(u, v):
        t = top(u); col = shell(u, v, t)
        col = mix(col, P['spot'], spots(u, v, rng, 70, 0.025, 0.05, top_only=False) * ss(0.95, 0.75, v))
        col = mix(col, P['spike_d'] * 0.5, ss(0.78, 1.0, v) * 0.85)
        col = mix(col, P['light'], ss(0.9, 1.0, t) * 0.4)
        return col * B(0.05)
    paint(S_CLAW, claw)
    def leg(u, v):
        col = mix(P['leg'], P['dark'], ss(0.5, 1.0, v) * 0.7)
        for j in (0.33, 0.66): col = mix(col, P['dark'], ss(0.05, 0.0, np.abs(v - j)) * 0.7)
        col = col + (P['light'] - P['leg'])[None, None] * ss(0.6, 1.0, np.cos((u - 0.5) * math.pi * 2)) * 0.35
        return col * B(0.04)
    paint(S_LEG, leg)
    # The spikes and horns: pale at the root, dark at the tip, a light streak.
    paint(S_SPIKE, lambda u, v: mix(P['spike'], P['spike_d'], ss(0.35, 0.95, v)) + 0.12 * ss(0.12, 0.0, np.abs(u - 0.5)) * (1 - v))
    def bulb(u, v):
        t = top(u)
        col = mix(P['bulb_d'], P['bulb'], ss(0.0, 0.6, t)); col = mix(col, rgb(255, 255, 255), ss(0.85, 1.0, t) * 0.4)
        col = mix(col, P['bulb_d'] * 0.8, ss(0.55, 1.0, v) * 0.6)
        return col * B(0.04)
    paint(S_BULB, bulb)
    paint(S_BELLY, lambda u, v: mix(P['belly'] * 0.55, P['belly'], ss(0.0, 0.5, v)) * B(0.05))
    paint(S_MOUTH, lambda u, v: mix(rgb(40, 10, 20), rgb(130, 50, 60), ss(0, 0.9, v)))
    paint(S_FANG, lambda u, v: mix(rgb(250, 240, 220), rgb(60, 40, 40), ss(0.4, 1.0, v)))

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
bsdf.inputs['Roughness'].default_value = 0.45
bsdf.inputs['Metallic'].default_value = 0.0
glow = bpy.data.materials.new(f'{KEY}_glow'); glow.use_nodes = True
gb = glow.node_tree.nodes['Principled BSDF']
gb.inputs['Base Color'].default_value = (*P['eye'], 1)
gb.inputs['Emission Color'].default_value = (*P['eye'], 1)
gb.inputs['Emission Strength'].default_value = 0.8
gb.inputs['Roughness'].default_value = 0.3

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

body, limbs, claws, tailp, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_legs'), Part(f'{KEY}_claws'), Part(f'{KEY}_tail'), Part(f'{KEY}_eyes', glow)
spk, knobs = Part(f'{KEY}_spikes'), Part(f'{KEY}_knobs')  # (the horns, spikes and teeth, and the arms' joints: not subdivided)
HEAD, THX, ABD = {'Head': 1}, {'Thorax': 1}, {'Abdomen': 1}

# ---- The carapace: broad, flat, a little domed, its front edge squared off over the face ----
CZ = 0.52
cy = [0.2, 0.08, -0.12, -0.34, -0.55, -0.72, -0.82, -0.86]
crx = [0.66, 0.84, 0.9, 0.9, 0.84, 0.72, 0.54, 0.0]
cup = [0.26, 0.36, 0.42, 0.42, 0.38, 0.3, 0.2, 0.0]
cdn = [0.2, 0.24, 0.26, 0.26, 0.24, 0.2, 0.14, 0.0]
czo = [0.0, 0.02, 0.03, 0.03, 0.02, 0.0, -0.02, -0.04]
sweep(body, S_CARA, [V(0, y, CZ + z) for y, z in zip(cy, czo)], crx, cup, cdn, lambda t: lerp_w(THX, HEAD, t * 2.5), sides=12)
# The belly under it all, pale (a flat oval from the face to the tail's root).
sweep(body, S_BELLY, [V(0, y, CZ - 0.12) for y in (-0.7, -0.4, 0.0, 0.5, 1.0, 1.35)], [0.3, 0.52, 0.58, 0.56, 0.44, 0.2], [0.06] * 6,
      [0.08, 0.12, 0.14, 0.14, 0.12, 0.06], lambda t: lerp_w(HEAD, ABD, t * 1.3), sides=10)
# Two tall horns at the carapace's front corners (the old world's scorpids' tallest feature after the tail), curving
# in and back; and a ridge of three short spikes either side of the mark.
for sx in (-1, 1):
    spike(spk, V(sx * 0.42, -0.5, CZ + 0.16), V(sx * 0.1, 0.12, 1), 0.82, 0.11, HEAD, bend=V(-sx * 0.12, 0.16, 0), sides=10)
    for j, y in enumerate((-0.25, 0.0)):
        spike(spk, V(sx * 0.22, y, CZ + 0.27), V(sx * 0.3, 0.6, 1), 0.2, 0.05, lerp_w(THX, HEAD, 0.6 - j * 0.4))

# ---- The face: a fanged mouth under the carapace's front, two pairs of glowing eyes on its brow ----
for sx in (-1, 1):
    ball(eyes, S_CARA, V(sx * 0.13, -0.8, CZ + 0.1), (0.065, 0.06, 0.055), HEAD)
    ball(eyes, S_CARA, V(sx * 0.26, -0.7, CZ + 0.14), (0.045, 0.04, 0.04), HEAD)
    # The chelicerae: a stubby jaw each side, a pale fang curling down and in.
    tube(body, S_CLAW, [V(sx * 0.12, -0.66, CZ - 0.04), V(sx * 0.13, -0.9, CZ - 0.06), V(sx * 0.1, -0.98, CZ - 0.12)], [0.1, 0.09, 0.06], HEAD, sides=8)
    tube(body, S_FANG, [V(sx * 0.1, -0.98, CZ - 0.12), V(sx * 0.1, -1.04, CZ - 0.24), V(sx * 0.05, -1.0, CZ - 0.34), V(sx * 0.01, -0.94, CZ - 0.37)],
         [0.05, 0.04, 0.025, 0], HEAD, sides=6)

# ---- The back: six plates overlapping like roof tiles, each a little wider at its back edge, tapering toward the tail ----
PLATES = [(0.1, 0.36, 0.9), (0.32, 0.58, 0.92), (0.54, 0.8, 0.88), (0.76, 1.02, 0.78), (0.98, 1.22, 0.64), (1.18, 1.44, 0.5)]
for i, (y0, y1, w) in enumerate(PLATES):
    t0, t1 = i / 6, (i + 1) / 6
    ys = [y0, y0 + 0.06, (y0 + y1) / 2, y1 - 0.03, y1]
    rx = [w * 0.86, w * 0.94, w * 0.98, w, w * 0.9]
    up = [0.26, 0.34, 0.38, 0.38, 0.3]; dn = [0.18, 0.22, 0.24, 0.24, 0.2]
    zz = CZ + 0.02 - i * 0.015
    sweep(body, S_PLATE, [V(0, y, zz) for y in ys], rx, [u * (1 - i * 0.04) for u in up], dn,
          lambda t, a=t0, b=t1: lerp_w(THX, ABD, (a + (b - a) * t) * 1.4), sides=12, cap=False)

# ---- The tail: five barrel segments up the bone chain, each with a spike on its back, then the bulb and sting ----
def seg_w(i): return {TAIL[i]: 1}
for i in range(5):
    a, b = TP[i], TP[i + 1]
    d = (b - a); L = d.length; d.normalize()
    r = 0.38 - i * 0.03
    pts = [a - d * 0.04, a + d * 0.12 * L, a + d * 0.5 * L, a + d * 0.88 * L, b + d * 0.02]
    # (the tail's top is the side away from the body: up for the rising segments, back-and-up round the curl)
    upv = (V(0, 1, 0.3) if i < 2 else V(0, 0.4, 1) if i < 4 else V(0, -0.3, 1)).normalized()
    wts = [lerp_w(seg_w(i - 1) if i else ABD, seg_w(i), 0.5), seg_w(i), seg_w(i), seg_w(i), lerp_w(seg_w(i), seg_w(i + 1) if i < 4 else {'Sting': 1}, 0.4)]
    sweep(tailp, S_TAIL, pts, [r * 0.82, r, r * 1.08, r, r * 0.84], [r * 0.82, r, r * 1.08, r, r * 0.84], [r * 0.7, r * 0.86, r * 0.92, r * 0.86, r * 0.72],
          wts, up=upv, sides=10)
    spike(spk, a + d * 0.5 * L + upv * r * 0.95, upv + d * 0.6, 0.2 - i * 0.015, 0.06, seg_w(i))
# The bulb: a fat pale ovoid hanging forward off the last segment, the sting curling from its front down and forward.
SB = {'Sting': 1}
bd = (BULB - TP[5]).normalized()
sweep(tailp, S_BULB, [TP[5] - bd * 0.04, TP[5] + bd * 0.12, BULB - bd * 0.12, BULB + bd * 0.1, BULB + bd * 0.26, BULB + bd * 0.36],
      [0.16, 0.28, 0.36, 0.34, 0.24, 0.0], [0.16, 0.28, 0.37, 0.34, 0.24, 0.0], [0.16, 0.28, 0.37, 0.34, 0.22, 0.0], SB, up=V(0, 0, 1), sides=12)
st0 = BULB + bd * 0.3 + V(0, 0, -0.04)
tube(tailp, S_SPIKE, [st0, st0 + V(0, -0.14, -0.1), st0 + V(0, -0.2, -0.26), st0 + V(0, -0.16, -0.4), st0 + V(0, -0.08, -0.46)],
     [0.12, 0.1, 0.065, 0.03, 0], SB, sides=8, up=V(0, -1, 0))

# ---- The six legs: thin, three segments each, knobbed at the joints, to a hooked point on the ground (the
# chains were shrunk above: the tips come from the same scaling) ----
def tip_of(leg, side, foot):
    s = LEG_SCALE[leg]; h0 = J0[f'{leg}.{side}']; Q = V(h0.x, h0.y, 0)
    return Q + (J0[foot] - Q) * s
LEGS = [('MidFrontLeg', 'MidFrontFoot.L', 'MidFrontFoot.R'), ('MidBackLeg', 'MidBackFoot.L', 'MidBackFoot.R'), ('BackLeg', 'BackFoot.L', 'BackFoot.R')]
for li, (leg, fl, fr) in enumerate(LEGS):
    for side, foot in (('L', fl), ('R', fr)):
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J(b1), J(b2), J(b3), tip_of(leg, side, foot)
        root = V(hip.x * 0.8, hip.y, CZ - 0.06)
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        pts = [root, hip.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank, ank.lerp(tip, 0.5), ank.lerp(tip, 0.85), tip]
        rad = [0.18, 0.17, 0.16, 0.15, 0.14, 0.11, 0.07, 0]
        wts = [W1, W1, lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5), W3, W3, W3]
        tube(limbs, S_LEG, pts, rad, wts, sides=8)
        for p, r, w in ((knee, 0.18, wts[2]), (ank, 0.155, wts[4])):
            ball(limbs, S_LEG, p, r, w, rings=5, sides=8)

# ---- The pincers: on the front legs (rigid with their bones: the clips' rotations lift and swing them). A thick
# upper arm raised at the elbow, a forearm with a spike on its outer side; then the claw: a fat, flattened hand
# pointing forward and in from the wrist, and two long hooked fingers from it down to the ground, the outer one
# longer, both toothed along their inner edges. ----
for side in 'LR':
    sx = 1 if side == 'L' else -1
    b1, b2, b3 = f'FrontLeg.{side}', f'FrontLeg2.{side}', f'FrontLeg3.{side}'
    hip, knee, ank = J(b1), J(b2), J(b3)
    root = V(hip.x * 0.75, hip.y - 0.12, CZ - 0.02)
    W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
    tube(claws, S_LEG, [root, root.lerp(knee, 0.5), knee], [0.24, 0.25, 0.23], [W1, W1, lerp_w(W1, W2, 0.5)], sides=10, up=V(0, 0, 1))
    ball(knobs, S_LEG, knee, 0.26, lerp_w(W1, W2, 0.5), rings=7, sides=12)
    tube(claws, S_CLAW, [knee, knee.lerp(ank, 0.35), knee.lerp(ank, 0.75), ank], [0.24, 0.3, 0.3, 0.25], [lerp_w(W1, W2, 0.5), W2, W2, lerp_w(W2, W3, 0.5)], sides=10, v0=0.0, v1=0.25)
    spike(spk, knee.lerp(ank, 0.5) + V(sx * 0.22, 0, 0.16), V(sx * 0.5, 0.3, 1), 0.3, 0.06, W2, sides=8)
    ball(knobs, S_LEG, ank, 0.26, lerp_w(W2, W3, 0.5), rings=7, sides=12)
    # The hand: a fat flattened oval from the wrist, forward, in and a little down; its flat face up and out.
    hd = V(-sx * 0.4, -1, -0.32).normalized()
    N = V(sx * 0.25, 0, 1)
    hl = [-0.06, 0.12, 0.34, 0.56, 0.74, 0.84]
    sweep(claws, S_CLAW, [ank + hd * t for t in hl], [0.26, 0.44, 0.56, 0.56, 0.5, 0.38], [0.24, 0.38, 0.44, 0.42, 0.33, 0.22],
          [0.2, 0.3, 0.34, 0.32, 0.25, 0.18], W3, up=N, sides=12, v0=0.25, v1=0.62)
    # The fingers: from the hand's end, splitting; the outer (fixed) one long, hooking in; the inner shorter, hooking out.
    P1 = ank + hd * 0.8
    across = hd.cross(V(0, 0, 1)).normalized() * sx  # (toward the outside)
    fwd = V(-sx * 0.15, -1, 0).normalized()
    for k, (off, Lf, hook, r0) in enumerate(((0.22, 1.0, -0.55, 0.28), (-0.24, 0.7, 0.4, 0.21))):
        a = P1 + across * off
        hookv = V(sx, 0, 0) * hook  # (hook toward the other finger: - in, + out)
        pts = []
        for t in (0.0, 0.3, 0.6, 0.85, 1.0):
            p = a + fwd * (Lf * t) + hookv * (t ** 2) * 0.55
            p.z = a.z + (0.06 - a.z) * (t ** 1.3)
            pts.append(p)
        sweep(claws, S_CLAW, pts, [r0, r0 * 0.95, r0 * 0.75, r0 * 0.45, 0], [r0 * 0.68, r0 * 0.62, r0 * 0.48, r0 * 0.28, 0],
              [r0 * 0.55, r0 * 0.5, r0 * 0.4, r0 * 0.22, 0], W3, up=N, sides=10, v0=0.62, v1=1.0)
        # Teeth along the inner edge: short pale cones pointing at the other finger.
        inner = V(-sx, 0, 0) if k == 0 else V(sx, 0, 0)
        for tt in (0.25, 0.42, 0.58, 0.72):
            i0 = tt * 4; a_ = int(i0); f_ = i0 - a_
            p = pts[a_].lerp(pts[a_ + 1], f_)
            r_here = r0 * (1 - tt * 0.6)
            spike(spk, p + inner * r_here * 0.7, inner + V(0, -0.35, 0), 0.12, 0.035, W3, sw=S_FANG, sides=5)

parts = [body.build(), limbs.build(subdiv=0), claws.build(), tailp.build(), eyes.build(subdiv=0), spk.build(subdiv=0), knobs.build(subdiv=0)]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts])

# ---- Key the tail into every clip (rotations about the world's X axis bend it in its own plane: + curls it
# forward over the back, - straightens it back) ----
rig.data.pose_position = 'POSE'
def key_tail(act, frames):
    rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    for f, angles in frames:
        for name, deg in zip(TAIL, angles):
            pb = rig.pose.bones[name]
            ax = rig.data.bones[name].matrix_local.to_3x3().inverted() @ V(1, 0, 0)
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion(ax.normalized(), math.radians(deg))
            pb.keyframe_insert('rotation_quaternion', frame=f)
A = {a.name: a for a in bpy.data.actions}
# Idle (100 frames): a slow sway of the curl, the sting bobbing.
key_tail(A['Scorpid_Idle'], [(f, [2 * math.sin(f / 100 * 2 * math.pi)] + [3 * math.sin(f / 100 * 2 * math.pi + 0.6 * i) for i in range(1, 6)]) for f in range(0, 101, 10)])
# Walk (20 frames): a bob with the stride.
key_tail(A['Scorpid_Walk'], [(f, [3 * math.sin(f / 20 * 4 * math.pi + 0.5 * i) for i in range(6)]) for f in range(0, 21, 5)])
# Attack (18 frames, the bite lands at 9): cocked back, then the sting whips forward over the head, and back.
key_tail(A['Scorpid_Attack'], [(0, [0] * 6), (5, [-16, -8, -6, -4, -4, -10]), (9, [50, -6, -20, -22, -16, 36]), (12, [38, -4, -15, -15, -10, 26]), (18, [0] * 6)])
# Hit (17 frames): a flinch back.
key_tail(A['Scorpid_Hit'], [(0, [0] * 6), (4, [-8, -8, -6, -6, -4, -4]), (10, [2, 2, 2, 2, 2, 2]), (17, [0] * 6)])
# Death (25 frames): the curl falls open and the tail drops back to the ground.
key_tail(A['Scorpid_Death'], [(0, [0] * 6), (8, [-10, -10, -10, -12, -12, -8]), (16, [-30, -22, -20, -22, -20, -10]), (25, [-38, -26, -24, -24, -20, -10])])
for act in A.values():
    cb = act.layers[0].strips[0].channelbags[0]
    keyed = {fc.data_path.split('"')[1] for fc in cb.fcurves}
    assert all(t in keyed for t in TAIL), (act.name, 'tail not keyed')
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0)

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KEY}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KEY}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print(KEY.upper(), 'exported', f'{OUT}/{KEY}.glb', os.path.getsize(f'{OUT}/{KEY}.glb'))
