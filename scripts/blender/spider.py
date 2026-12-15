# Builds the spiders in Blender, headless, on Quaternius's Easy Enemy spider rig (easy_enemy/glb/Spider.glb on the
# models branch): its armature and all five clips (Spider_Idle, _Walk, _Attack, _Jump, _Death) kept, bone names and
# all; its chibi mesh set aside (hidden, in `removed-original-parts`), since nothing of its shape is kept. New
# low-poly parts, all weighted to the same bones (each leg's three segments to its three bones, the last one blending
# into the foot's IK bone, which the clips plant on the ground). Two forms, the two spider shapes of Classic WoW's
# census (reference brief: mobs/spider/reference-brief.md on the models branch):
#
#   widow:  the Shadeweb Widow (EnemyType 'spider'). A big round glossy blue-black abdomen with red markings on its
#           back, a small cephalothorax, a cluster of glowing red eyes, curved fangs and long thin knobbed legs.
#   lurker: the Thornleg Lurker (EnemyType 'spiderlurker'). Chunkier: a banded ovoid abdomen, cream and olive
#           stripes, a shield-like carapace, very chunky legs (Steve, 2026-12-15: "a lot thicker") flaring at every joint into tufts of thick lime spikes, and
#           big black hooked claws at the tips; pale fangs and amber eyes.
#
# One material per form: a 1024 px atlas of 8 x 4 swatches painted here from a palette (WoW-style painted shading:
# dark in the creases, light along the tops), and the eyes as a second, glowing material (`<key>_glow`). Two colour
# variants of each are written beside it as textures (-variant-a, -variant-b).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/spider.py <Spider.glb> <out dir> widow|lurker
#
# Writes <out>/<key>.glb (key 'spider' or 'spiderlurker'), <out>/<key>.blend and <out>/<key>_texture.png.
# scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT, FORM = args[0], args[1], args[2]
KEY = {'widow': 'spider', 'lurker': 'spiderlurker'}[FORM]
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
for a in bpy.data.actions:  # (the importer names them '<armature>|<clip>'; the game looks them up by clip name)
    if '|' in a.name: a.name = a.name.split('|', 1)[1]

removed = bpy.data.collections.new('removed-original-parts'); bpy.context.scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in list(o.users_collection): c.objects.unlink(o)
        removed.objects.link(o); o.hide_render = True; o.hide_viewport = True
removed.hide_render = True; removed.hide_viewport = True

def J(name):  # a bone's head in the world, rest pose (Z up, facing -Y; +X is its left)
    return rig.matrix_world @ rig.data.bones[name].head_local

# ---- The texture: 8 x 4 swatches (128 x 256 px each at 1024), painted from a palette ----
W_ = H_ = 1024
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t
rng = np.random.default_rng(11)
def blotch(h, w, cells=(6, 12), amt=0.06):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

S_CARA, S_ABD, S_LEG, S_TUFT, S_CLAW, S_FANG, S_MOUTH, S_BELLY = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)

PALETTES = {
    'widow': {
        # Blue-black chitin with a cold sheen, blood-red markings, red eyes (the Classic widows and venom web spiders).
        'main': dict(dark=rgb(8, 8, 16), base=rgb(30, 32, 52), light=rgb(110, 120, 168), mark=rgb(214, 26, 24), mark_l=rgb(255, 110, 80),
                     joint=rgb(70, 40, 90), tip=rgb(16, 14, 22), fang=rgb(30, 22, 26), fang_l=rgb(180, 160, 150), eye=(1.0, 0.08, 0.04), belly=rgb(40, 30, 44)),
        # variant-a: pale lilac (the tomb and pygmy web spiders), violet marks.
        'variant-a': dict(dark=rgb(60, 50, 90), base=rgb(140, 128, 186), light=rgb(220, 214, 246), mark=rgb(90, 40, 150), mark_l=rgb(170, 120, 230),
                          joint=rgb(90, 70, 140), tip=rgb(50, 40, 80), fang=rgb(60, 50, 80), fang_l=rgb(230, 220, 240), eye=(0.7, 0.3, 1.0), belly=rgb(90, 80, 120)),
        # variant-b: mottled green and red (the recluses).
        'variant-b': dict(dark=rgb(14, 40, 14), base=rgb(56, 120, 40), light=rgb(160, 220, 90), mark=rgb(170, 30, 20), mark_l=rgb(240, 110, 60),
                          joint=rgb(130, 40, 24), tip=rgb(20, 30, 16), fang=rgb(40, 30, 20), fang_l=rgb(200, 190, 150), eye=(1.0, 0.7, 0.1), belly=rgb(40, 60, 30)),
    },
    'lurker': {
        # Lime-green tufts, an olive-and-cream banded body, black-violet claws, amber eyes (the webwood and wildthorn spiders).
        'main': dict(dark=rgb(36, 46, 10), base=rgb(118, 150, 30), light=rgb(196, 226, 70), mark=rgb(232, 230, 170), mark_l=rgb(255, 252, 220),
                     leg=rgb(74, 62, 40), leg_l=rgb(150, 140, 90), tuft_d=rgb(40, 60, 8), tuft=rgb(150, 210, 30), tuft_l=rgb(230, 255, 110), joint=rgb(70, 30, 80),
                     tip=rgb(18, 12, 24), fang=rgb(220, 210, 170), fang_l=rgb(255, 250, 230), eye=(1.0, 0.55, 0.05), belly=rgb(70, 64, 30)),
        # variant-a: burnt orange (the darkfang spiders).
        'variant-a': dict(dark=rgb(60, 20, 6), base=rgb(190, 80, 20), light=rgb(250, 160, 60), mark=rgb(240, 210, 150), mark_l=rgb(255, 240, 210),
                          leg=rgb(70, 36, 24), leg_l=rgb(150, 100, 70), tuft_d=rgb(90, 20, 6), tuft=rgb(236, 100, 20), tuft_l=rgb(255, 190, 80), joint=rgb(60, 20, 10),
                          tip=rgb(20, 12, 10), fang=rgb(230, 210, 170), fang_l=rgb(255, 250, 230), eye=(0.6, 1.0, 0.2), belly=rgb(90, 50, 30)),
        # variant-b: bone grey and dun (the cave and wildthorn stalkers).
        'variant-b': dict(dark=rgb(40, 36, 32), base=rgb(120, 112, 100), light=rgb(210, 204, 186), mark=rgb(236, 226, 200), mark_l=rgb(255, 250, 236),
                          leg=rgb(60, 54, 50), leg_l=rgb(130, 120, 110), tuft_d=rgb(50, 44, 40), tuft=rgb(150, 142, 128), tuft_l=rgb(230, 224, 210), joint=rgb(60, 40, 30),
                          tip=rgb(16, 14, 14), fang=rgb(230, 220, 190), fang_l=rgb(255, 250, 236), eye=(1.0, 0.3, 0.1), belly=rgb(70, 60, 50)),
    },
}[FORM]
px = np.zeros((H_, W_, 4), dtype=np.float32); px[..., 3] = 1

def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

def paint_all(P):
    B = lambda a=0.06: blotch(SH, SW, amt=a)[..., None]
    top = lambda u: 1 - np.abs(u - 0.5) * 2  # (the lofts' UVs: u round from the belly (0, 1) to the spine (0.5))
    # The carapace: v from the back (0) to the face (1). Light along the top, dark down the sides; a darker groove
    # down the middle, and (lurker) a pale rim.
    def cara(u, v):
        t = top(u)
        col = mix(P['dark'], P['base'], ss(0.1, 0.55, t)); col = mix(col, P['light'], ss(0.7, 0.95, t) * 0.7)
        col = mix(col, P['dark'], ss(0.035, 0.0, np.abs(u - 0.5)) * ss(0.15, 0.4, v) * 0.6)
        if FORM == 'lurker': col = mix(col, P['mark'], ss(0.3, 0.42, t) * ss(0.5, 0.42, t) * 0.8)
        return col * B(0.05)
    paint(S_CARA, cara)
    # The abdomen: v from the waist (0) to the spinnerets (1).
    def abd(u, v):
        t = top(u)
        col = mix(P['dark'], P['base'], ss(0.05, 0.5, t)); col = mix(col, P['light'], ss(0.72, 0.98, t) * 0.65)
        if FORM == 'widow':
            # Two red diamonds down the spine and a red hourglass under the belly (painted on the belly swatch).
            for vc, s in ((0.38, 0.14), (0.62, 0.11), (0.8, 0.07)):
                d = np.abs(u - 0.5) * 7.0 + np.abs(v - vc) / s
                col = mix(col, mix(P['mark'], P['mark_l'], ss(0.7, 0.2, d) * 0.6), ss(1.0, 0.88, d))
            col = col + (P['light'] - P['base'])[None, None] * ss(0.9, 1.0, t) * ss(0.2, 0.3, v) * ss(0.4, 0.3, v) * 0.8  # (the gloss)
        else:
            # Cream bands across the back, fading down the sides; olive between.
            band = 0.5 + 0.5 * np.cos(v * math.pi * 2 * 4.5)
            col = mix(col, mix(P['mark'], P['mark_l'], ss(0.8, 1, t) * 0.5), ss(0.45, 0.75, band) * ss(0.15, 0.45, t) * ss(0.02, 0.12, v) * ss(1, 0.88, v))
            col = col * (0.75 + 0.25 * ss(0.0, 0.3, band + 0.3))
        return col * (0.7 + 0.3 * ss(0.0, 0.15, v)) * B(0.05)
    paint(S_ABD, abd)
    # The legs: v from the hip (0) to the tip (1); u round. Banded at the joints, darker toward the tip.
    def leg(u, v):
        lb = P.get('leg', P['base'])
        col = mix(lb, P['dark'], ss(0.6, 1.0, v) * 0.6)
        for j in (0.33, 0.66):
            col = mix(col, P['joint'], ss(0.06, 0.0, np.abs(v - j)) * 0.8)
        col = col + (P.get('leg_l', P['light']) - lb)[None, None] * ss(0.6, 1.0, np.cos((u - 0.25) * math.pi * 2)) * 0.45
        return mix(col, P['tip'], ss(0.85, 0.97, v)) * B(0.05)
    paint(S_LEG, leg)
    if FORM == 'lurker':
        # The tufts: dark at the root, bright at the tip, a light streak down the middle, shadowed edges.
        paint(S_TUFT, lambda u, v: mix(mix(P['tuft_d'], P['tuft'], ss(0.0, 0.45, v)), P['tuft_l'], ss(0.75, 1, v) * 0.4)
              - 0.12 * ss(0.6, 1, np.abs(u - 0.5) * 2))
    paint(S_CLAW, lambda u, v: mix(P['tip'], P['tip'] * 0.4 + rgb(120, 100, 140) * 0.6, ss(0.2, 0.9, v) * ss(0.3, 0.8, 1 - np.abs(u - 0.5) * 2)))
    paint(S_FANG, lambda u, v: mix(P['fang'], P['fang_l'], ss(0.0, 0.9, v)))
    paint(S_MOUTH, lambda u, v: mix(rgb(30, 8, 14), rgb(120, 40, 50), ss(0, 0.9, v)))
    def belly(u, v):
        col = mix(P['belly'] * 0.6, P['belly'], ss(0.0, 0.6, v)) * B(0.05)
        if FORM == 'widow':
            d = np.maximum(np.abs(u - 0.5) * 2 - np.abs(v - 0.5) * 1.4, np.abs(v - 0.5) * 2.2)
            col = mix(col, P['mark'], ss(0.62, 0.5, d))
        return col
    paint(S_BELLY, belly)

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
bsdf.inputs['Roughness'].default_value = 0.45 if FORM == 'widow' else 0.75
bsdf.inputs['Metallic'].default_value = 0.0
glow = bpy.data.materials.new(f'{KEY}_glow'); glow.use_nodes = True
gb = glow.node_tree.nodes['Principled BSDF']
gb.inputs['Base Color'].default_value = (*P['eye'], 1)
gb.inputs['Emission Color'].default_value = (*P['eye'], 1)
gb.inputs['Emission Strength'].default_value = 0.8
gb.inputs['Roughness'].default_value = 0.3

# ---- Geometry helpers ----
def V(*a): return Vector(a)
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
    def build(self, smooth=False):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, self.uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(self.mat)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig; ob.matrix_parent_inverse = rig.matrix_world.inverted()  # (the rig is scaled 100 and turned: the parts are built in world space)
        for vi, w in enumerate(self.weights):
            for b, x in w.items():
                if x <= 0: continue
                g = ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, up=V(0, 0, 1)):
    """A tapered tube through `pts` (an end radius may be 0: a point); UVs round (u) and along (v) the swatch;
    `bones` one {bone: weight} per point. u = 0.25 faces `up`."""
    verts, faces, fuv, rings, wts = [], [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p); w = bones[i] if isinstance(bones, list) else bones
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        b = (up - d * up.dot(d)).normalized(); a = b.cross(d)
        if r == 0: verts.append(p); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * r); wts.append(w); ring.append(len(verts) - 1)
        rings.append(ring)
    n = len(pts)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            elif q[0] == q[1]: faces.append((q[0], q[2], q[3])); fuv.append([uq[0], uq[2], uq[3]])
            else: faces.append(q); fuv.append(uq)
    if radii[0] > 0: faces.append(tuple(reversed(rings[0]))); fuv.append([swatch_uv(sw, 0.5, v0)] * sides)
    if radii[-1] > 0: faces.append(tuple(rings[-1])); fuv.append([swatch_uv(sw, 0.5, v1)] * sides)
    part.add(verts, faces, fuv, wts)

def loft(part, sw, c, ys, rx, rz_up, rz_dn, bones, sides=14, zoff=None):
    """A body along Y (from the back, +Y, to the front, -Y, or as listed): an oval ring at each station, ys the Y
    offsets from c, rx the half-widths, rz_up/rz_dn the heights above and below; v along, u round from the belly."""
    pts, rings, wts = [], [], []
    verts, faces, fuv = [], [], []
    n = len(ys)
    for i in range(n):
        z0 = (zoff[i] if zoff else 0)
        w = bones(i / (n - 1)) if callable(bones) else bones
        if rx[i] == 0:
            verts.append(c + V(0, ys[i], z0)); wts.append(w); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides  # 0 at the belly, pi at the spine
            s, cs = math.sin(ang), -math.cos(ang)
            rz = rz_up[i] if cs > 0 else rz_dn[i]
            verts.append(c + V(rx[i] * s, ys[i], z0 + rz * cs)); wts.append(w); ring.append(len(verts) - 1)
        rings.append(ring)
    for i in range(n - 1):
        va, vb = i / (n - 1), (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            q = (rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k])
            uq = [swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)]
            if q[2] == q[3]: faces.append(q[:3]); fuv.append(uq[:3])
            elif q[0] == q[1]: faces.append((q[0], q[2], q[3])); fuv.append([uq[0], uq[2], uq[3]])
            else: faces.append(q); fuv.append(uq)
    part.add(verts, faces, fuv, wts)

def ball(part, sw, c, r, bones, rings=4, sides=6):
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

def blade(part, sw, root, D, Wd, L, w, t, bones, bend=None):
    """A thick leaf-shaped spike (a tuft of the lurker's leg fur): a diamond section narrowing to a point."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else V(0, 0, 0)
    st, prof = [0, 0.25, 0.6], [0.55, 1.0, 0.7]
    verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * prof[i], t / 2 * (1 - 0.5 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    verts.append(V(*root) + D * L + bend * L); ti = len(verts) - 1
    U = [0, 0.5, 1, 0.5]; faces, fuv = [], []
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

def lerp_w(a, b, t):
    return {k: a.get(k, 0) * (1 - t) + b.get(k, 0) * t for k in set(a) | set(b)}

LURK = FORM == 'lurker'
body, legs, eyes = Part(f'{KEY}_body'), Part(f'{KEY}_legs'), Part(f'{KEY}_eyes', glow)

# ---- The cephalothorax: a domed shield from just behind the back legs' hips to the face. The back half follows the
# Thorax bone, the front the Head bone (the rig's Head carries the whole fore-body, as in the source mesh). ----
CT = V(0, 0.0, 0.74)
cys = [0.55, 0.45, 0.25, 0.0, -0.3, -0.58, -0.78, -0.88]
k = 1.08 if LURK else 0.95
crx = [x * k for x in [0.0, 0.42, 0.58, 0.64, 0.6, 0.48, 0.3, 0.0]]
cup = [x * k for x in [0.0, 0.26, 0.36, 0.42, 0.4, 0.32, 0.2, 0.0]]
cdn = [x * k for x in [0.0, 0.2, 0.26, 0.28, 0.26, 0.22, 0.14, 0.0]]
def ct_w(t): return lerp_w({'Thorax': 1}, {'Head': 1}, min(1, max(0, (t - 0.25) / 0.35)))
loft(body, S_CARA, CT, cys, crx, cup, cdn, ct_w, sides=14)
# (lurker) a raised ridge of three thick spines down the carapace, pointing back.
if LURK:
    for i, (y, h) in enumerate([(-0.35, 0.3), (-0.05, 0.36), (0.25, 0.3)]):
        blade(body, S_TUFT, CT + V(0, y, cup[3] * 0.92), V(0, 0.75, 0.66), V(1, 0, 0), h, 0.16, 0.08, ct_w(0.6 - i * 0.2))
# The belly plate under it (sternum), pale.
loft(body, S_BELLY, CT + V(0, 0, -0.18), [0.4, 0.2, -0.1, -0.4, -0.55], [0.0, 0.32, 0.36, 0.28, 0.0], [0.0, 0.06, 0.08, 0.06, 0.0], [0, 0.08, 0.1, 0.08, 0], ct_w, sides=8)

# ---- The face: a cluster of glowing eyes on the front of the carapace (two big, a row of small), curved fangs
# hanging from thick chelicerae, and two short palps. ----
HB = {'Head': 1}
face_y, face_z = CT.y - 0.72 * k, CT.z + 0.18 * k
big = 0.085 if LURK else 0.1
for sx in (-1, 1):
    ball(eyes, S_CARA, V(sx * 0.11, face_y + 0.02, face_z + 0.07), big, HB)
    ball(eyes, S_CARA, V(sx * 0.27, face_y + 0.12, face_z + 0.05), big * 0.7, HB)
    ball(eyes, S_CARA, V(sx * 0.2, face_y + 0.02, face_z + 0.2), big * 0.6, HB)
    ball(eyes, S_CARA, V(sx * 0.35, face_y + 0.26, face_z + 0.13), big * 0.55, HB)
    # The chelicera: a thick bulb under the face, then the fang curving down and in.
    cz = CT.z - 0.02
    tube(body, S_CARA, [V(sx * 0.14, face_y + 0.18, cz + 0.08), V(sx * 0.15, face_y - 0.05, cz - 0.04), V(sx * 0.12, face_y - 0.12, cz - 0.18)],
         [0.12 * k, 0.12 * k, 0.08 * k], HB, sides=7)
    fl = 1.25 if LURK else 1.0
    tube(body, S_FANG, [V(sx * 0.12, face_y - 0.12, cz - 0.18), V(sx * 0.11, face_y - 0.2 * fl, cz - 0.3 * fl), V(sx * 0.07, face_y - 0.16 * fl, cz - 0.44 * fl),
                         V(sx * 0.03, face_y - 0.05 * fl, cz - 0.5 * fl)], [0.055, 0.045, 0.028, 0], HB, sides=6)
    # The palp: a short feeler each side of the fangs.
    pb = V(sx * 0.3, face_y + 0.15, cz + 0.02)
    tube(legs, S_LEG, [pb, pb + V(sx * 0.12, -0.3, 0.12), pb + V(sx * 0.14, -0.5, -0.12), pb + V(sx * 0.1, -0.56, -0.3)],
         [0.06 * k, 0.05 * k, 0.04 * k, 0.025], HB, sides=6)

# ---- The abdomen: widow a big glossy ball, lurker a longer banded egg; on the Abdomen bone, its root on the Thorax.
AB = V(0, 1.45, 1.0) if not LURK else V(0, 1.42, 0.92)
if LURK:
    ays = [-0.95, -0.85, -0.6, -0.25, 0.15, 0.5, 0.78, 0.95, 1.02]
    arx = [0.0, 0.36, 0.66, 0.8, 0.82, 0.72, 0.52, 0.28, 0.0]
    aup = [0.0, 0.3, 0.56, 0.7, 0.72, 0.64, 0.46, 0.24, 0.0]
    adn = [0.0, 0.26, 0.46, 0.56, 0.56, 0.48, 0.34, 0.18, 0.0]
    azo = [-0.1, -0.08, -0.02, 0.04, 0.06, 0.04, -0.02, -0.1, -0.14]
else:
    ays = [-1.0, -0.92, -0.7, -0.35, 0.05, 0.42, 0.72, 0.92, 1.0]
    arx = [0.0, 0.32, 0.72, 0.94, 1.0, 0.92, 0.7, 0.4, 0.0]
    aup = [0.0, 0.3, 0.66, 0.86, 0.92, 0.84, 0.64, 0.36, 0.0]
    adn = [0.0, 0.26, 0.56, 0.74, 0.78, 0.7, 0.54, 0.3, 0.0]
    azo = [-0.16, -0.12, -0.04, 0.04, 0.08, 0.06, 0.0, -0.08, -0.12]
def ab_w(t): return lerp_w({'Thorax': 1}, {'Abdomen': 1}, min(1, t / 0.15))
loft(body, S_ABD, AB, ays, arx, aup, adn, ab_w, sides=16, zoff=azo)
# The waist (pedicel) between the two halves.
tube(body, S_LEG, [CT + V(0, 0.45, 0.02), AB + V(0, ays[1] + 0.05, azo[1])], [0.2, 0.22], [{'Thorax': 1}, {'Abdomen': 1}], sides=8)
# Spinnerets: two short stubs at the tip.
for sx in (-1, 1):
    sp = AB + V(sx * 0.07, ays[-1] - 0.03, azo[-1] - 0.04)
    tube(body, S_LEG, [sp, sp + V(sx * 0.03, 0.14, -0.06)], [0.06, 0.0], {'Abdomen': 1}, sides=6)
# (lurker) a row of short thick spines down the abdomen's back, and tufts down its sides.
if LURK:
    for i, t in enumerate([0.3, 0.45, 0.6, 0.75]):
        y = AB.y + ays[0] + (ays[-1] - ays[0]) * t; j = int(t * (len(ays) - 1))
        top_z = AB.z + azo[j] + aup[j] * 0.96
        blade(body, S_TUFT, V(0, y, top_z), V(0, 0.6, 0.8), V(1, 0, 0), 0.2 - i * 0.02, 0.09, 0.06, {'Abdomen': 1})
        for sx in (-1, 1):
            blade(body, S_TUFT, V(sx * arx[j] * 0.9, y, AB.z + azo[j] + aup[j] * 0.3), V(sx * 0.8, 0.45, 0.4), V(0, 0, 1),
                  0.16, 0.08, 0.05, {'Abdomen': 1})

# ---- The legs: three segments each (coxa-femur to the knee, the shin, the foot), from the hip at the carapace's
# edge, up to the knee, down to the planted foot. Knobbed joints; the widow's long and thin, the lurker's thick
# and flaring at the knees and shins into tufts of spikes, with a big black hooked claw at the tip. ----
LEGS = [('FrontLeg', 'FrontFoot.L', 'FrontFoot2.R'), ('MidFrontLeg', 'MidFrontFoot.L', 'MidFrontFoot.R'),
        ('MidBackLeg', 'MidBackFoot.L', 'MidBackFoot.R'), ('BackLeg', 'BackFoot.L', 'BackFoot.R')]
R = [0.32, 0.28, 0.22, 0.1] if LURK else [0.09, 0.075, 0.055, 0.025]
for li, (leg, fl, fr) in enumerate(LEGS):
    for side, foot in (('L', fl), ('R', fr)):
        b1, b2, b3 = f'{leg}.{side}', f'{leg}2.{side}', f'{leg}3.{side}'
        hip, knee, ank, tip = J(b1), J(b2), J(b3), J(foot)
        hip = CT + (hip - CT) * 0.85
        out = V(hip.x, 0, 0).normalized()
        W1, W2, W3, WF = {b1: 1}, {b2: 1}, {b3: 1}, {foot: 1}
        pts = [hip, hip.lerp(knee, 0.5), knee, knee.lerp(ank, 0.5), ank, ank.lerp(tip, 0.45), ank.lerp(tip, 0.85), tip]
        rad = [R[0], R[0] * 1.05, R[0] * 1.15, R[1], R[1] * 1.1, R[2], R[2] * 0.75, 0]
        wts = [W1, W1, lerp_w(W1, W2, 0.5), W2, lerp_w(W2, W3, 0.5), lerp_w(W3, WF, 0.35), lerp_w(W3, WF, 0.8), WF]
        if LURK:  # the last stretch is the claw: its own swatch
            tube(legs, S_LEG, pts[:6], rad[:6], wts[:6], sides=8, v0=0, v1=0.86, up=V(0, 0, 1))
            claw_root = pts[5]
            tube(legs, S_CLAW, [claw_root, pts[6] + out * 0.08, tip + V(0, 0, 0.02)], [R[2] * 1.25, R[2] * 0.7, 0], [wts[5], wts[6], WF], sides=7)
        else:
            tube(legs, S_LEG, pts, rad, wts, sides=7, up=V(0, 0, 1))
        # Knobs at the knee and ankle.
        for p, r, w in ((knee, R[0] * (1.15 if LURK else 1.3), wts[2]), (ank, R[1] * (1.15 if LURK else 1.3), wts[4])):
            ball(legs, S_LEG, p, r, w, rings=4, sides=6)
        if LURK:
            # Tufts: a fan of thick spikes at the knee (up and back), along the shin's outside and at the ankle.
            back = V(0, 1, 0)
            # Steve 2026-12-15: short thin bristles, not crystals: twice as many, about half as long, a third as wide.
            for (p, w, n, L, r) in ((knee.lerp(hip, 0.12), wts[2], 5, 0.85, R[0]), (knee.lerp(ank, 0.5), W2, 5, 0.75, R[1]), (ank, wts[4], 4, 0.6, R[1])):
                for j in range(n):
                    a = (j - (n - 1) / 2) * 0.42
                    D = (V(0, 0, 1) * math.cos(a) + out * 0.9 + back * (0.5 + 0.35 * math.sin(a)) + out * math.sin(a) * 0.3)
                    blade(legs, S_TUFT, p + out * r * 0.85, D, V(0, 0, 1).cross(D) if j % 2 else out, L * 0.6 * (1 - 0.15 * abs(a)), 0.1, 0.07, w,
                          bend=out * 0.25 + back * 0.15)

parts = [body.build(), legs.build(), eyes.build(smooth=True)]
for o in parts[:2]:
    for p in o.data.polygons: p.use_smooth = not LURK or o is parts[0]
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print(KEY.upper(), 'triangles', tris)
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{KEY}.blend')

bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{KEY}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print(KEY.upper(), 'exported', f'{OUT}/{KEY}.glb', os.path.getsize(f'{OUT}/{KEY}.glb'))
