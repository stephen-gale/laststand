# Builds the basilisk in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb on the
# models branch): its armature and all five clips kept (renamed Basilisk_Idle, _Walk, _Attack, _Hit, _Death), its
# chibi mesh set aside (hidden, in `removed-original-parts`). Neither KayKit nor Quaternius has a six-legged lizard;
# the spider rig already walks on splayed legs with planted feet and lifts its front pair to attack, so three of its
# leg pairs become the basilisk's six (each chain turned, moved along the body and shrunk toward the ground, so the
# clips still pose it, only shorter and stouter); its fourth pair carries nothing.
#
# The basilisk of Classic WoW (reference brief: mobs/basilisk/reference-brief.md on the models branch): a low, broad,
# six-legged lizard under a high domed shell, the shell dark and spotted, clusters of teal crystals growing out of it
# (a tall crown over the shoulders, more down the spine and flanks); a broad flat head with a wide mouth of jagged
# teeth, small glowing eyes under a heavy brow, long whisker-fins sweeping back from the cheeks; thick scaly legs with
# clawed feet; a long tail tapering to the ground with a ridge of spikes. New bones: Neck, Skull and Jaw off the
# Body, and a tail of five (Tail1..Tail5), keyed into every clip here (breathing and a swaying tail at rest, a rear
# back and snapping lunge in the attack, a flinch, a slump in death).
#
# One material: a 1024 px atlas of 8 x 4 swatches painted here from a palette (scales, shell spots, crystals), the head
# painted with the body's own scales so it is one creature; the eyes a second, glowing material (`basilisk_glow`).
# Two colour variants are written beside it as textures (-variant-a, the jungle's red-brown Crystal Spine skin;
# -variant-b, the desert's orange glasshide). Smooth: the swept parts are subdivided once; crystals, teeth and claws
# keep their facets.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/basilisk.py <Spider.glb> <out dir>
#
# Writes <out>/basilisk.glb, <out>/basilisk.blend and <out>/basilisk_texture.png (+ the variants' textures).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Quaternion, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
KEY = 'basilisk'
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
RENAME = {'Spider_Idle': 'Basilisk_Idle', 'Spider_Walk': 'Basilisk_Walk', 'Spider_Attack': 'Basilisk_Attack', 'Spider_Jump': 'Basilisk_Hit', 'Spider_Death': 'Basilisk_Death'}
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


# ---- The legs: three of the spider's four pairs, each chain turned about its hip to splay like a lizard's (front
# legs out and forward, middle out, back out and back), moved to its place along the body, and shrunk toward the
# ground under the hip (uniformly, so the clips' rotations pose it the same way, only smaller). The foot bones are
# left alone and nothing is weighted to them: the clips' rotations already plant the legs. MidFrontLeg carries nothing.
FOOT = {'FrontLeg': 'FrontFoot', 'MidBackLeg': 'MidBackFoot', 'BackLeg': 'BackFoot'}
# leg: (hip's place (x, y), heading from +X in degrees for the left side, shrink)
LEGSET = {'FrontLeg': ((0.5, -0.5), -38, 0.34), 'MidBackLeg': ((0.56, 0.1), 8, 0.34), 'BackLeg': ((0.5, 0.66), 42, 0.36)}
def foot_of(leg, side):
    n = f'{FOOT[leg]}.{side}' if not (leg == 'FrontLeg' and side == 'R') else 'FrontFoot2.R'
    return J0[n]
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
mw = rig.matrix_world; inv = mw.inverted()
LEGM = {}  # (each leg's world transform, to carry its foot's tip the same way)
for leg, ((hx, hy), head, s) in LEGSET.items():
    for side in 'LR':
        sx = 1 if side == 'L' else -1
        H = J0[f'{leg}.{side}']; T = foot_of(leg, side)
        cur = math.atan2(T.y - H.y, T.x - H.x)
        want = math.radians(head) if side == 'L' else math.pi - math.radians(head)
        Ht = V(sx * hx, hy, H.z)
        Mw = (Matrix.Translation(V(Ht.x, Ht.y, 0)) @ Matrix.Scale(s, 4) @ Matrix.Translation(-V(Ht.x, Ht.y, 0)) @
              Matrix.Translation(Ht) @ Matrix.Rotation(want - cur, 4, 'Z') @ Matrix.Translation(-H))
        LEGM[(leg, side)] = Mw
        for n in ('', '2', '3'):
            rig.data.edit_bones[f'{leg}{n}.{side}'].use_connect = False
        for n in ('', '2', '3'):
            rig.data.edit_bones[f'{leg}{n}.{side}'].transform(inv @ Mw @ mw, scale=True, roll=True)

# ---- New bones: the neck, skull and jaw off the Body, and the tail ----
NECK0, NECK1, SKULL1 = V(0, -0.86, 0.8), V(0, -1.12, 0.82), V(0, -1.9, 0.78)
JAW0, JAW1 = V(0, -1.08, 0.7), V(0, -1.86, 0.62)
TP = [V(0, 0.92, 0.72), V(0, 1.45, 0.6), V(0, 1.98, 0.46), V(0, 2.5, 0.33), V(0, 3.0, 0.22), V(0, 3.5, 0.13)]
TAIL = ['Tail1', 'Tail2', 'Tail3', 'Tail4', 'Tail5']
def new_bone(name, a, b, parent, connect=False):
    eb = rig.data.edit_bones.new(name)
    eb.head = inv @ a; eb.tail = inv @ b
    eb.align_roll(inv.to_3x3() @ V(1, 0, 0))
    eb.parent = rig.data.edit_bones[parent]; eb.use_connect = connect
new_bone('Neck', NECK0, NECK1, 'Body')
new_bone('Skull', NECK1, SKULL1, 'Neck', True)
new_bone('Jaw', JAW0, JAW1, 'Skull')
prev = 'Body'
for i, name in enumerate(TAIL):
    new_bone(name, TP[i], TP[i + 1], prev, i > 0); prev = name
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


(S_SHELL, S_HIDE, S_HEAD, S_JAW, S_LEG, S_CRYS, S_CLAW, S_BELLY, S_MOUTH, S_TOOTH, S_FIN) = \
    (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7), (1, 0), (1, 1), (1, 2)
S_SPIKE = S_CLAW

PALETTES = {
    # The common Classic skin (the Badlands', Blasted Lands' and Desolace's basilisks): a near-black green shell
    # with big olive-gold spots, slate-teal scales with pale edges, a pale jade belly, bright teal crystals, white eyes.
    'main': dict(shell_d=rgb(18, 30, 26), shell=rgb(42, 64, 54), spot=rgb(176, 168, 70), ridge=rgb(10, 16, 14),
                 hide_d=rgb(28, 52, 50), hide=rgb(64, 112, 100), hide_l=rgb(140, 196, 170), belly=rgb(150, 184, 150),
                 crys_d=rgb(10, 92, 96), crys=rgb(50, 210, 190), crys_l=rgb(210, 255, 240), claw=rgb(40, 170, 160), claw_d=rgb(10, 40, 44),
                 fin=rgb(30, 60, 56), fin_l=rgb(70, 200, 180), eye=(0.75, 1.0, 0.92)),
    # variant-a: Stranglethorn's crystal spines, red-brown shell and hide.
    'variant-a': dict(shell_d=rgb(60, 18, 10), shell=rgb(140, 52, 28), spot=rgb(200, 120, 60), ridge=rgb(40, 10, 6),
                      hide_d=rgb(60, 34, 22), hide=rgb(124, 78, 48), hide_l=rgb(200, 150, 100), belly=rgb(190, 150, 110),
                      crys_d=rgb(10, 92, 96), crys=rgb(50, 210, 190), crys_l=rgb(210, 255, 240), claw=rgb(40, 170, 160), claw_d=rgb(10, 40, 44),
                      fin=rgb(70, 40, 30), fin_l=rgb(70, 200, 180), eye=(1.0, 0.85, 0.4)),
    # variant-b: Tanaris's glasshides, orange with a darker shell.
    'variant-b': dict(shell_d=rgb(90, 30, 10), shell=rgb(186, 84, 34), spot=rgb(240, 190, 80), ridge=rgb(60, 20, 8),
                      hide_d=rgb(110, 54, 20), hide=rgb(206, 124, 52), hide_l=rgb(250, 200, 120), belly=rgb(230, 190, 130),
                      crys_d=rgb(10, 92, 96), crys=rgb(50, 210, 190), crys_l=rgb(210, 255, 240), claw=rgb(40, 170, 160), claw_d=rgb(10, 40, 44),
                      fin=rgb(110, 50, 20), fin_l=rgb(70, 200, 180), eye=(0.75, 1.0, 0.92)),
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
    rng = np.random.default_rng(11)
    B = lambda a=0.06: blotch(SH, SW, rng, amt=a)[..., None]
    top = lambda u: 1 - np.abs(u - 0.5) * 2  # (the sweeps' UVs: u round from the belly (0, 1) to the spine (0.5))
    def scales(u, v, nu, nv):
        """Rows of rounded scales: 1 at a scale's middle, 0 in the creases between (rows offset by half a scale)."""
        cv = v * nv; row = np.floor(cv)
        cu = u * nu + (row % 2) * 0.5
        du = (cu - np.floor(cu)) - 0.5; dv = (cv - row) - 0.5
        return ss(0.56, 0.4, np.maximum(np.abs(du), np.abs(dv) * 0.8 + np.abs(du) * 0.5))
    def hide(u, v, nu=10, nv=14, light=1.0):
        t = top(u)
        col = mix(P['belly'], P['hide'], ss(0.1, 0.4, t)); col = mix(col, P['hide_d'], ss(0.6, 1.0, t) * 0.75)
        sc = scales(u, v, nu, nv)
        col = col * (0.55 + 0.45 * ss(0.0, 0.25, sc)) * (0.9 + 0.1 * sc) + (P['hide_l'] - P['hide'])[None, None] * ss(0.5, 0.95, sc) * 0.12 * light
        return col * B(0.05)
    # The shell: v from the back (0) to the front (1). Near-black, a darker ridge down the middle, big round spots
    # either side, broad plates marked by creases across it, a paler rim where it meets the body.
    def shell(u, v):
        t = top(u); x = np.abs(u - 0.5)
        col = mix(P['shell_d'], P['shell'], ss(0.2, 0.7, t))
        col = col * (0.75 + 0.25 * ss(0.0, 0.08, np.abs(((v * 5) % 1) - 0.5) - 0.38))
        col = mix(col, P['ridge'], ss(0.04, 0.015, x) * 0.9)
        m = spots(u, v, rng, 60, 0.03, 0.055, aspect=0.5, top_only=False)
        col = mix(col, P['spot'], m * ss(0.05, 0.08, x) * ss(0.3, 0.45, t) * 0.8)
        col = mix(col, P['hide'], ss(0.25, 0.05, t) * 0.7)
        return col * B(0.06)
    paint(S_SHELL, shell)
    paint(S_HIDE, lambda u, v: hide(u, v))
    # The head: the body's scales (finer), darker on top behind the brow; the lip rim paler.
    paint(S_HEAD, lambda u, v: hide(u, v, 12, 10))
    paint(S_JAW, lambda u, v: hide(u, v, 12, 8))
    paint(S_LEG, lambda u, v: hide(u, v, 8, 10) * (0.8 + 0.2 * ss(1.0, 0.6, v)))
    # Crystals: v from the root (0) to the point (1): deep teal at the root, bright, then near-white at the tip, a pale
    # streak down each face.
    paint(S_CRYS, lambda u, v: mix(mix(P['crys_d'], P['crys'], ss(0.0, 0.45, v)), P['crys_l'], ss(0.6, 1.0, v) * 0.8)
          + 0.15 * ss(0.1, 0.0, np.abs(((u * 6) % 1) - 0.5)) )
    paint(S_CLAW, lambda u, v: mix(P['claw'], P['claw_d'], ss(0.2, 1.0, v) * 0.5) + 0.25 * ss(0.85, 1.0, v) * (P['crys_l'] - P['claw'])[None, None])
    paint(S_BELLY, lambda u, v: hide(u, v, 6, 10, light=0.5))
    paint(S_MOUTH, lambda u, v: mix(rgb(50, 12, 18), rgb(150, 56, 62), ss(0, 0.9, v)))
    paint(S_TOOTH, lambda u, v: mix(rgb(250, 244, 220), rgb(150, 130, 100), ss(0.0, 0.7, 1 - v)))
    paint(S_FIN, lambda u, v: mix(P['fin'], P['fin_l'], ss(0.3, 1.0, v) * 0.8))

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
gb.inputs['Emission Strength'].default_value = 1.0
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


def crystal(part, root, n, L, r, bones, sides=6):
    """One crystal: a six-sided prism from `root` (sunk a little into the hide) along n, to a point."""
    n = n.normalized(); a = V(*root) - n * 0.08
    up = V(0, 1, 0) if abs(n.z) > 0.7 else V(0, 0, 1)
    sweep(part, S_CRYS, [a, a + n * (L * 0.72), a + n * L], [r, r * 0.92, 0], [r, r * 0.92, 0], [r, r * 0.92, 0], bones,
          up=up, sides=sides)

def cluster(part, root, n, L, k, bones, seed, spread=0.45):
    """A cluster of k crystals from about one spot: the tallest in the middle, the rest leaning out round it."""
    rng = np.random.default_rng(seed); n = n.normalized()
    a = n.cross(V(0, 0, 1) if abs(n.z) < 0.9 else V(1, 0, 0)).normalized(); b = n.cross(a)
    crystal(part, root, n, L, L * 0.17, bones)
    for i in range(k - 1):
        ang = 2 * math.pi * (i + rng.random() * 0.5) / (k - 1)
        off = a * math.cos(ang) + b * math.sin(ang)
        tilt = spread * (0.7 + 0.6 * rng.random())
        crystal(part, V(*root) + off * L * 0.16, n + off * tilt, L * (0.5 + 0.35 * rng.random()), L * (0.11 + 0.04 * rng.random()), bones)

body, shell, headp, legs = Part(f'{KEY}_body'), Part(f'{KEY}_shell'), Part(f'{KEY}_head'), Part(f'{KEY}_legs')
eyes, crys, hard = Part(f'{KEY}_eyes', glow), Part(f'{KEY}_crystals'), Part(f'{KEY}_teeth_claws')  # (the last two not subdivided)
BODY, NECK, SKULL, JAW = {'Body': 1}, {'Neck': 1}, {'Skull': 1}, {'Jaw': 1}
def tail_w(y):
    """Weights along the tail by distance back (y): Body ahead of Tail1, then blended segment to segment."""
    if y <= TP[0].y: return BODY
    for i in range(len(TAIL)):
        if y <= TP[i + 1].y:
            t = (y - TP[i].y) / (TP[i + 1].y - TP[i].y)
            prev = BODY if i == 0 else {TAIL[i - 1]: 1}
            return lerp_w(prev, {TAIL[i]: 1}, min(1, 0.5 + t)) if t < 0.5 else {TAIL[i]: 1}
    return {TAIL[-1]: 1}
def trunk_w(y):
    if y < NECK0.y: return lerp_w(BODY, NECK, min(1, (NECK0.y - y) / 0.25 + 0.4))
    return tail_w(y)

# ---- The trunk: from the neck to the tail's tip, one smooth body: broad and low, the tail tapering to the ground ----
ty = [-1.12, -0.98, -0.8, -0.5, -0.1, 0.35, 0.75, 1.1, 1.5, 1.98, 2.5, 3.0, 3.42, 3.62]
tz = [0.8, 0.8, 0.79, 0.77, 0.76, 0.75, 0.72, 0.66, 0.58, 0.46, 0.33, 0.22, 0.15, 0.13]
trx = [0.4, 0.46, 0.56, 0.68, 0.74, 0.72, 0.64, 0.48, 0.36, 0.27, 0.19, 0.12, 0.06, 0.0]
tup = [0.3, 0.33, 0.37, 0.4, 0.42, 0.4, 0.36, 0.3, 0.24, 0.19, 0.14, 0.09, 0.05, 0.0]
tdn = [0.26, 0.28, 0.32, 0.36, 0.37, 0.36, 0.32, 0.26, 0.2, 0.15, 0.1, 0.07, 0.04, 0.0]
sweep(body, S_HIDE, [V(0, y, z) for y, z in zip(ty, tz)], trx, tup, tdn, [trunk_w(y) for y in ty], sides=14)
# A ridge of dark spikes down the tail, shrinking to the tip.
for y in (1.25, 1.6, 1.95, 2.3, 2.65, 3.0):
    k = np.interp(y, ty, range(len(ty))); z = np.interp(y, ty, tz) + np.interp(y, ty, tup) * 0.92
    s = np.interp(y, (1.25, 3.0), (1.0, 0.45))
    spike(hard, V(0, y, z - 0.04), V(0, 0.55, 1), 0.26 * s, 0.075 * s, tail_w(y), sides=5)

# ---- The shell: a high dome over the shoulders, lower toward the hips, overhanging the flanks like a hood ----
sy = [1.08, 0.86, 0.48, 0.05, -0.38, -0.68, -0.9, -1.0]
sz = [0.86, 0.94, 1.0, 1.04, 1.06, 1.04, 0.98, 0.94]
srx = [0.34, 0.7, 0.9, 0.98, 0.98, 0.9, 0.7, 0.4]
sup = [0.16, 0.33, 0.46, 0.53, 0.56, 0.5, 0.36, 0.16]
sdn = [0.08, 0.14, 0.18, 0.2, 0.2, 0.18, 0.14, 0.08]
sweep(shell, S_SHELL, [V(0, y, z) for y, z in zip(sy, sz)], srx, sup, sdn, [trunk_w(y) for y in sy], sides=16)
def shell_top(y): return float(np.interp(-y, [-v for v in sy], sz) + np.interp(-y, [-v for v in sy], sup))
def shell_side(y): return float(np.interp(-y, [-v for v in sy], srx))

# ---- The crystals: the crown, tallest, over the shoulders; smaller clusters down the spine; a cluster on each
# shoulder and hip, leaning out; small ones down the first of the tail ----
cluster(crys, V(0, -0.38, shell_top(-0.38)), V(0, 0.15, 1), 0.78, 7, BODY, 1)
cluster(crys, V(0, 0.12, shell_top(0.12)), V(0, 0.3, 1), 0.56, 6, BODY, 2)
cluster(crys, V(0, 0.58, shell_top(0.58)), V(0, 0.5, 1), 0.4, 5, BODY, 3)
for sx in (-1, 1):
    cluster(crys, V(sx * 0.7, -0.5, 1.28), V(sx * 1, 0.1, 0.9), 0.5, 5, BODY, 4 + sx)
    cluster(crys, V(sx * 0.76, 0.35, 1.18), V(sx * 1, 0.4, 0.8), 0.38, 4, BODY, 8 + sx)
cluster(crys, V(0, 1.12, 0.94), V(0, 0.6, 1), 0.26, 3, tail_w(1.12), 10)

# ---- The head: broad and flat, a wide mouth of jagged teeth, small glowing eyes under a heavy brow, whisker-fins
# sweeping back from the cheeks. Painted with the body's own scales (Steve: a head coloured unlike its body looks
# stuck on). Upper head on the Skull, lower jaw on the Jaw. ----
hy = [-0.98, -1.12, -1.3, -1.48, -1.64, -1.78, -1.88, -1.93]
hz = [0.86, 0.88, 0.88, 0.86, 0.84, 0.82, 0.8, 0.79]
hrx = [0.44, 0.56, 0.6, 0.57, 0.5, 0.39, 0.25, 0.0]
hup = [0.3, 0.3, 0.26, 0.21, 0.18, 0.14, 0.1, 0.0]
hdn = [0.1, 0.1, 0.09, 0.08, 0.07, 0.06, 0.05, 0.0]
hw = [lerp_w(NECK, SKULL, 0.5)] + [SKULL] * 7
sweep(headp, S_HEAD, [V(0, y, z) for y, z in zip(hy, hz)], hrx, hup, hdn, hw, sides=16)
jy = [-1.0, -1.16, -1.34, -1.52, -1.68, -1.8, -1.89]
jz = [0.7, 0.68, 0.67, 0.67, 0.67, 0.68, 0.7]
jrx = [0.42, 0.53, 0.54, 0.5, 0.41, 0.27, 0.0]
jup = [0.06, 0.06, 0.06, 0.05, 0.05, 0.04, 0.0]
jdn = [0.22, 0.22, 0.19, 0.15, 0.12, 0.09, 0.0]
sweep(headp, S_JAW, [V(0, y, z) for y, z in zip(jy, jz)], jrx, jup, jdn, [lerp_w(NECK, JAW, 0.6)] + [JAW] * 6, sides=16)
# The mouth between them: a dark red lining that stretches when the jaw drops.
sweep(headp, S_MOUTH, [V(0, y, 0.755) for y in (-1.02, -1.3, -1.6, -1.82)], [0.36, 0.44, 0.36, 0.12], [0.06, 0.06, 0.05, 0.03],
      [0.06, 0.06, 0.05, 0.03], [lerp_w(SKULL, JAW, 0.5)] * 4, sides=10)
# The brow: a heavy ridge over each eye, slanting down toward the snout (a scowl), and a low bump between.
for sx in (-1, 1):
    tube(headp, S_HEAD, [V(sx * 0.14, -1.08, 1.1), V(sx * 0.3, -1.22, 1.08), V(sx * 0.47, -1.34, 1.03)], [0.09, 0.1, 0.07], SKULL, sides=10)
    ball(eyes, S_HEAD, V(sx * 0.45, -1.38, 0.97), (0.075, 0.08, 0.06), SKULL, rings=6, sides=10)
    # Whisker-fins: three thick tapering barbels from each cheek, sweeping back, out and down past the neck.
    for k, (dz, ln) in enumerate(((0.06, 1.0), (-0.04, 0.85), (-0.13, 0.7))):
        p0 = V(sx * 0.52, -1.28 + k * 0.06, 0.8 + dz)
        pts = [p0, p0 + V(sx * 0.18, 0.18, -0.02) * ln, p0 + V(sx * 0.36, 0.46, -0.1) * ln, p0 + V(sx * 0.46, 0.82, -0.24) * ln]
        w = SKULL if k == 0 else JAW
        sweep(headp, S_FIN, pts, [0.06, 0.05, 0.035, 0.0], [0.05, 0.04, 0.03, 0.0], [0.05, 0.04, 0.03, 0.0], w, sides=8)
    # Nostrils: two low bumps near the snout's tip.
    ball(headp, S_HEAD, V(sx * 0.1, -1.8, 0.92), (0.06, 0.07, 0.04), SKULL, rings=4, sides=8)
cluster(crys, V(0, -1.12, 1.12), V(0, 0.4, 1), 0.24, 3, SKULL, 12, spread=0.6)
# Teeth: jagged rows round both lips, the upper pointing down, the lower up, longer at the front.
def lip_teeth(ys, zs, rxs, z_at, d, bones, n=7):
    for i in range(n):
        t = i / (n - 1)
        y = -1.24 - t * 0.6
        rx = float(np.interp(-y, [-v for v in ys], rxs)) * 0.9
        L = 0.1 + 0.06 * t + 0.03 * (i % 2)
        for sx in ((-1, 1) if i < n - 1 else (0,)):
            spike(hard, V(sx * rx, y, z_at), V(sx * 0.15, -0.1 * t, d), L, 0.035 + 0.01 * t, bones, sw=S_TOOTH, sides=5)
lip_teeth(hy, hz, hrx, 0.79, -1, SKULL)
lip_teeth(jy, jz, jrx, 0.72, 1, JAW)

# ---- The legs: thick and scaly, from the body out and up to the knee, down to a broad clawed foot ----
J1 = {b.name: J(b.name) for b in rig.data.bones}  # (after the legs were moved)
def tip_of(leg, side):
    return LEGM[(leg, side)] @ foot_of(leg, side)
for leg in LEGSET:
    for side in 'LR':
        sx = 1 if side == 'L' else -1
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J1[b1], J1[b2], J1[b3], tip_of(leg, side)
        tip = V(tip.x, tip.y, 0.0)
        root = V(sx * 0.4, hip.y, 0.66)
        W1, W2, W3 = {b1: 1}, {b2: 1}, {b3: 1}
        pts = [root, root.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank, ank.lerp(tip, 0.55), tip + V(0, 0, 0.12)]
        rad = [0.3, 0.28, 0.25, 0.22, 0.2, 0.19, 0.17]
        wts = [W1, W1, lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5), W3, W3]
        tube(legs, S_LEG, pts, rad, wts, sides=8)
        ball(legs, S_LEG, knee, 0.26, lerp_w(W1, W2, 0.5), rings=5, sides=8)
        # The foot: a broad flat pad, three claws spreading forward and out from it.
        out = V(tip.x - hip.x, tip.y - hip.y, 0).normalized()
        fwd = (out + V(0, -1.2, 0)).normalized()
        ball(legs, S_LEG, tip + V(0, 0, 0.09) + fwd * 0.05, (0.22, 0.22, 0.1), W3, rings=4, sides=8)
        side_v = fwd.cross(V(0, 0, 1)).normalized()
        for k in (-1, 0, 1):
            d = (fwd + side_v * k * 0.5).normalized()
            spike(hard, tip + V(0, 0, 0.07) + d * 0.16 + side_v * k * 0.06, d + V(0, 0, -0.35), 0.2, 0.06, W3, sides=6)
        # A small crystal or two on the forelegs' knees (the old world's crystal spines).
        if leg == 'FrontLeg':
            cluster(crys, knee + V(sx * 0.1, 0, 0.15), V(sx * 0.6, 0, 1), 0.22, 3, lerp_w(W1, W2, 0.5), 20 + sx)

parts = [body.build(), shell.build(), headp.build(), legs.build(), eyes.build(subdiv=0), crys.build(subdiv=0), hard.build(subdiv=0)]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris, [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts])

# ---- Key the new bones into every clip. Angles in degrees about the world's axes: pitch about X (+ tips the
# head down, lifts the tail; - raises the head), yaw about Z (sways). ----
rig.data.pose_position = 'POSE'
W2A = rig.matrix_world.to_3x3().normalized().inverted()
def key(act, frames):
    """frames: [(frame, {bone: (pitch, yaw) or (pitch, yaw, roll)})]"""
    rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    for f, pose in frames:
        for name, ang in pose.items():
            pitch, yaw, roll = (tuple(ang) + (0,))[:3]
            pb = rig.pose.bones[name]
            to_b = rig.data.bones[name].matrix_local.to_3x3().inverted()
            ax, az = (to_b @ (W2A @ V(1, 0, 0))).normalized(), (to_b @ (W2A @ V(0, 0, 1))).normalized()
            pb.rotation_mode = 'QUATERNION'
            ay = (to_b @ (W2A @ V(0, 1, 0))).normalized()
            pb.rotation_quaternion = Quaternion(ay, math.radians(roll)) @ Quaternion(az, math.radians(yaw)) @ Quaternion(ax, math.radians(pitch))
            pb.keyframe_insert('rotation_quaternion', frame=f)
NEW = ['Neck', 'Skull', 'Jaw'] + TAIL
def pose(neck=(0, 0), skull=(0, 0), jaw=0, tail=((0, 0),) * 5):
    d = {'Neck': neck, 'Skull': skull, 'Jaw': (jaw, 0)}
    d.update({t: tail[i] for i, t in enumerate(TAIL)}); return d
A = {a.name: a for a in bpy.data.actions}
sw = lambda f, n, amp, ph=0.7: tuple((0, amp * math.sin(f / n * 2 * math.pi - ph * i)) for i in range(5))
# Idle (100 frames): slow breathing in the neck, the jaw working a little, the tail swaying.
key(A['Basilisk_Idle'], [(f, pose(neck=(2 * math.sin(f / 50 * math.pi), 0), jaw=4 + 4 * math.sin(f / 25 * math.pi),
                                  tail=sw(f, 100, 6))) for f in range(0, 101, 10)])
# Walk (20 frames): the tail swinging with the stride, the head countering it.
key(A['Basilisk_Walk'], [(f, pose(neck=(0, -4 * math.sin(f / 20 * 2 * math.pi)), jaw=6, tail=sw(f, 20, 9))) for f in range(0, 21, 5)])
# Attack (18 frames, the bite lands at 9): rears back with the jaws gaping, lunges down and snaps them shut, recovers.
key(A['Basilisk_Attack'], [(0, pose()), (5, pose(neck=(-18, 0), skull=(-12, 0), jaw=42, tail=((8, 0),) * 5)),
                           (9, pose(neck=(16, 0), skull=(8, 0), jaw=2, tail=((-4, 0),) * 5)),
                           (12, pose(neck=(10, 0), skull=(4, 0), jaw=10)), (18, pose())])
# Hit (17 frames): a flinch, head thrown up and aside, jaws open.
key(A['Basilisk_Hit'], [(0, pose()), (4, pose(neck=(-14, 8), skull=(-6, 0), jaw=22, tail=((0, -10),) * 5)), (10, pose(neck=(-4, 2), jaw=8)), (17, pose())])
# The spider's body rises and drops far more than a basilisk's short legs allow (in its death, 1.7 m down to the
# ground): every clip's Body moves scaled down with the legs, and in death it no longer hops first.
for act in A.values():
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        if fc.data_path == 'pose.bones["Body"].location':
            for k in fc.keyframe_points:
                y = k.co[1] * 0.3
                if act.name == 'Basilisk_Death': y = min(y, 0)
                k.co[1] = y; k.handle_left[1] = y; k.handle_right[1] = y
# The spider's hit (its jump) flings the legs straight out, and its death curls them up over a flipped body: on a
# basilisk both read as stilts. In those two clips the legs hold the idle's stance instead (the flinch and the
# slump are carried by the body, neck and tail), and in death the body sinks onto its belly.
idle_cb = A['Basilisk_Idle'].layers[0].strips[0].channelbags[0]
for name in ('Basilisk_Hit', 'Basilisk_Death'):
    act = A[name]; cb = act.layers[0].strips[0].channelbags[0]; end = int(act.frame_range[1])
    for fc in [fc for fc in cb.fcurves if 'Leg' in fc.data_path or 'Foot' in fc.data_path or (name == 'Basilisk_Death' and fc.data_path == 'pose.bones["Body"].location')]:
        cb.fcurves.remove(fc)
    for src in idle_cb.fcurves:
        if 'Leg' not in src.data_path and 'Foot' not in src.data_path: continue
        fc = cb.fcurves.new(src.data_path, index=src.array_index)
        for f in (0, end): fc.keyframe_points.insert(f, src.evaluate(0))
cb = A['Basilisk_Death'].layers[0].strips[0].channelbags[0]
for i, drop in enumerate((0, -0.0034, 0)):  # (the Body's local Y points down in the world; the rig is scaled 100)
    fc = cb.fcurves.new('pose.bones["Body"].location', index=i)
    for f, k in ((0, 0), (8, 0.15), (16, 0.9), (25, 1.0)): fc.keyframe_points.insert(f, drop * k)
# Death (25 frames): the spider's body flips over; a basilisk slumps on its belly instead, rolling a little onto its
# side (the Body's rotation keys replaced; its legs still fold as the spider's do).
cb = A['Basilisk_Death'].layers[0].strips[0].channelbags[0]
for fc in [fc for fc in cb.fcurves if fc.data_path == 'pose.bones["Body"].rotation_quaternion']: cb.fcurves.remove(fc)
key(A['Basilisk_Death'], [(0, {'Body': (0, 0, 0)}), (10, {'Body': (-6, 0, 8)}), (25, {'Body': (4, 0, 18)})])
# Death (25 frames): the head drops to the ground, jaws open, the tail goes limp.
key(A['Basilisk_Death'], [(0, pose()), (8, pose(neck=(-10, 0), jaw=30)), (18, pose(neck=(8, 6), skull=(4, 0), jaw=34, tail=((-4, 6),) * 5)),
                          (25, pose(neck=(10, 8), skull=(4, 0), jaw=34, tail=((-5, 7),) * 5))])
for act in A.values():
    cb = act.layers[0].strips[0].channelbags[0]
    keyed = {fc.data_path.split('"')[1] for fc in cb.fcurves}
    assert all(t in keyed for t in NEW), (act.name, 'new bones not keyed')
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
