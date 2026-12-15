# Builds the Devilsaur (models/devilsaur source GLB) in Blender, headless, on Quaternius's T-rex (Animated Dinosaurs
# pack, CC0; dinosaurs/Blends/Trex.blend on the models branch): its armature, its leg IK and every one of its clips kept
# (renamed Idle, Walk, Run, Jump, Bite, Death), a Hit clip and a Jaw bone added. KayKit has no dinosaur, so the
# Quaternius rig wins (see mobs/devilsaur/reference-brief.md on the models branch). Built the raptor's way
# (scripts/blender/raptor.py): the same sculpted-blob head, mask bakes and numpy palettes.
#
# What makes it the old world's devilsaur rather than a museum tyrannosaur:
# - heavier: the neck, shoulders and thighs bulked, the body subdivided and smooth-shaded, the tail lifted;
# - a huge boxy head of its own on the Head bone (the pack's head cut away): a deep skull, heavy brow ridges with
#   short horns swept back behind them, a blunt broad snout with a knobbly nasal ridge, bulging cheeks with a spike
#   each, a big row of teeth on each jaw, glowing yellow-green eyes, and a lower jaw on a new Jaw bone;
# - a row of big curved bone spikes down the spine from the shoulders to the base of the tail, smaller ones after;
# - painted: burnt orange with bold black tiger stripes over the back, flanks, thighs and tail, tapering down the
#   sides, a pale cream-yellow belly and throat, dark claws, ivory spikes and teeth.
#
# One material on everything but the eyes (devilsaur_glow, emissive, untextured).
#
#   pip install bpy pillow   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/devilsaur.py <Trex.blend> <out dir>
#
# Writes <out>/devilsaur.glb, .blend, devilsaur_texture.png (orange, black stripes: the Tyrant Devilsaur),
# devilsaur-ironhide_texture.png (near-black green, ochre belly: the Ironhide Devilsaur), and
# devilsaur-variant-a_texture.png (pale violet-blue, purple stripes).
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=SRC)
for o in [o for o in bpy.data.objects if o.type in ('CAMERA', 'LIGHT')]: bpy.data.objects.remove(o)
rig = bpy.data.objects['Armature']; rig.name = 'Devilsaur_Rig'; rig.data.name = 'Devilsaur_Rig'
body = bpy.data.objects['Trex']; body.name = 'Devilsaur_Body'
# (the pack's mesh sits under a parent-inverse scale: put it into the rig's own space, so verts and bones agree)
body.data.transform(body.matrix_parent_inverse); body.matrix_parent_inverse = Matrix.Identity(4)
scene = bpy.context.scene
NAMES = {'TRex_Idle': 'Idle', 'TRex_Walk': 'Walk', 'TRex_Run': 'Run', 'TRex_Jump': 'Jump', 'TRex_Attack': 'Bite', 'TRex_Death': 'Death'}
for a in bpy.data.actions:
    if a.name in NAMES: a.name = NAMES[a.name]
    a.use_fake_user = True

# The pack's own mesh, kept as it came, hidden, in `removed-original-parts`.
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
orig = body.copy(); orig.data = body.data.copy(); orig.name = 'Trex_original'
removed.objects.link(orig); removed.hide_render = removed.hide_viewport = True

# ---- Reared a little: tipped nose-up about the hips, the head levelled, the tail lifted; made the rest ----
rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()
def turn(name, deg):
    pb = rig.pose.bones[name]; h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(deg), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
TURNS = (('Body', -18), ('Neck', -4), ('Head', 22), ('Tail1', 12))
for n, d in TURNS: turn(n, d)
dg = bpy.context.evaluated_depsgraph_get()
posed = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
body.modifiers.clear(); old = body.data; body.data = posed; bpy.data.meshes.remove(old)
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False)
bpy.ops.object.mode_set(mode='OBJECT')
# The pack's body is very low and flat-shaded: subdivided once (Catmull-Clark, the claws' edges creased so they keep
# their points) for rounder, smoother muscles, as the old world's devilsaurs.
me = body.data
black = {i for i, m in enumerate(me.materials) if m.name == 'Black'}
cr = me.attributes.get('crease_edge') or me.attributes.new('crease_edge', 'FLOAT', 'EDGE')
claw_edges = {tuple(sorted(e)) for p in me.polygons if p.material_index in black for e in p.edge_keys}
for e in me.edges: cr.data[e.index].value = 1.0 if tuple(sorted(e.vertices)) in claw_edges else 0.0
sub = body.modifiers.new('Subdivision', 'SUBSURF'); sub.levels = sub.render_levels = 1
bpy.context.view_layer.objects.active = body
bpy.ops.object.modifier_apply(modifier=sub.name)
body.modifiers.new('Armature', 'ARMATURE').object = rig
bpy.context.view_layer.update()

B = {b.name: b for b in rig.data.bones}
def head(n): return B[n].head_local.copy()
def tail(n): return B[n].tail_local.copy()
def along(n, t): return head(n).lerp(tail(n), t)
def V(*a): return Vector(a)

# ---- The head's frame: from the Head bone's root, forward along it (levelled), up, and out to his left (+X) ----
H0 = head('Head'); FWD = (tail('Head') - H0); FWD.z *= 0.3; FWD.normalize()
UP = (V(0, 0, 1) - FWD * FWD.z).normalized(); SIDE = V(1, 0, 0)
HK = float(os.environ.get('HK', 1.18))  # (the head scaled up: big, but Steve found 1.35 too big for the body)
def hp(s, x, z): return H0 + (FWD * s + SIDE * x + UP * z) * HK  # s along the head, x out, z up
def mouth(s): return -0.30 - 0.02 * s

# The jaw's hinge, below and behind the eye; a new bone (child of Head) along the lower jaw.
HINGE = hp(-0.30, 0, mouth(-0.30) - 0.04)
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones.new('Jaw'); eb.head = HINGE; eb.tail = HINGE + (FWD * 1.0 - UP * 0.08); eb.roll = 0
eb.parent = rig.data.edit_bones['Head']; eb.use_deform = True
bpy.ops.object.mode_set(mode='OBJECT')
B = {b.name: b for b in rig.data.bones}

# ---- Cut the pack's small head away: every face whose corners are all mostly the Head bone's ----
vg = {g.index: g.name for g in body.vertex_groups}
def dom(v):
    best = max(v.groups, key=lambda g: g.weight, default=None)
    return vg[best.group] if best else None
me = body.data
def bulk(bones, k, k_end=None):
    """Push the verts belonging mostly to `bones` out from the bone's axis by k (k_end at the bone's tail)."""
    for v in me.vertices:
        b = dom(v)
        if b not in bones: continue
        h, t = head(b), tail(b); d = (t - h); L2 = d.length_squared
        u = max(0.0, min(1.0, (v.co - h).dot(d) / L2)); c = h + d * u
        kk = k if k_end is None else k + (k_end - k) * u
        v.co = c + (v.co - c) * kk
bulk(('Neck',), 1.15); bulk(('Shoulders',), 1.1)
# A heavier, longer tail (Steve: the tail looked too small for the head): thickened, and its last three bones' verts
# drawn out along the tail (the bones stay, so the clips still swing it).
bulk(('Back', 'Tail1'), 1.28); bulk(('Tail2',), 1.3); bulk(('Tail3',), 1.25); bulk(('Tail4', 'Tail5'), 1.15)
_t0 = head('Tail3'); _td = (tail('Tail5') - _t0).normalized()
for v in me.vertices:
    if dom(v) in ('Tail3', 'Tail4', 'Tail5'):
        u = (v.co - _t0).dot(_td)
        if u > 0: v.co += _td * u * 0.45
bulk(('BackUpLeg.L', 'BackUpLeg.R'), 1.12)
# (the pack's teeth and tongue hang off the Neck bone too: everything LightYellow or Red goes with the head)
mnames = {i: m.name for i, m in enumerate(me.materials)}
headv = {v.index for v in me.vertices if dom(v) == 'Head'}
def mouthf(f): return mnames.get(f.material_index) in ('LightYellow', 'Red')
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.index in headv for v in f.verts) or mouthf(f)], context='FACES')
bm.to_mesh(me); bm.free()

# ---- Parts: verts with a {bone: weight} each and a mask per vertex (part id, gradient, stripe-able) ----
SKIN, CLAW, HORN, TOOTH, MOUTH, BEAD, BONE, WRAP, FEATHER, CORD, HSKIN = range(11)  # (HSKIN: the head's skin, its gradient the painted shadow)
class Part:
    def __init__(self, name): self.name, self.verts, self.faces, self.w, self.m = name, [], [], [], []
    def add(self, verts, faces, w, m):
        b = len(self.verts); self.verts += [Vector(p) for p in verts]; self.faces += [tuple(b + i for i in f) for f in faces]
        self.w += w if isinstance(w, list) else [w] * len(verts)
        self.m += m if isinstance(m, list) else [m] * len(verts)
    def build(self, mat):
        me = bpy.data.meshes.new(self.name); me.from_pydata([tuple(v) for v in self.verts], [], self.faces)
        ob = bpy.data.objects.new(self.name, me); scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.w):
            for b, x in w.items(): (ob.vertex_groups.get(b) or ob.vertex_groups.new(name=b)).add([vi], x, 'REPLACE')
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        me.materials.append(mat)
        at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
        for p in me.polygons:
            for li in p.loop_indices:
                pid, g, st = self.m[me.loops[li].vertex_index]
                at.data[li].color = (pid / 15, g, st, 1)
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        return ob

def loft(part, rings, w, m, cap0=True, cap1=True):
    """Rings (lists of points, all the same count) joined into a tube; w and m per ring (or one for all)."""
    n = len(rings[0]); verts = [p for r in rings for p in r]
    ws = [w[i] if isinstance(w, list) else w for i in range(len(rings)) for _ in range(n)]
    ms = [m[i] if isinstance(m, list) else m for i in range(len(rings)) for _ in range(n)]
    faces = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(rings) - 1) for k in range(n)]
    if cap0: faces.append(tuple(reversed(range(n))))
    if cap1: faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    part.add(verts, faces, ws, ms)

def frame(d):
    d = d.normalized(); a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); return d, a, d.cross(a)

def smooth_path(pts, radii, n=9):
    """pts and radii resampled to n stations along a Catmull-Rom curve through them (smooth curved horns and claws)."""
    P = [V(*p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out, rr = [], []
    for j in range(n):
        u = j / (n - 1) * (len(pts) - 1); i = min(int(u), len(pts) - 2); t = u - i
        p0, p1, p2, p3 = P[i], P[i + 1], P[i + 2], P[i + 3]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        rr.append(radii[i] * (1 - t) + radii[i + 1] * t)
    return out, rr

def horn(part, pts, radii, w, pid, sides=10, squash=(1, 1)):
    """A tapering curved cone through pts (last radius 0: the point); the mask's gradient runs base (0) to tip (1)."""
    if len(pts) >= 3: pts, radii = smooth_path(pts, radii, max(len(pts) * 2, 7))
    rings, ms = [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d, a, b = frame(V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)]))
        r = max(r, 0.004)
        rings.append([V(*p) + (a * math.cos(2 * math.pi * k / sides) * squash[0] + b * math.sin(2 * math.pi * k / sides) * squash[1]) * r for k in range(sides)])
        ms.append((pid, i / (len(pts) - 1), 0))
    loft(part, rings, w, ms)

def ball(part, c, r, w, m, rings=7, sides=12):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts = [c + V(0, 0, r.z)]
    for i in range(1, rings):
        th = math.pi * i / rings
        verts += [c + V(r.x * math.sin(th) * math.cos(2 * math.pi * k / sides), r.y * math.sin(th) * math.sin(2 * math.pi * k / sides), r.z * math.cos(th)) for k in range(sides)]
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    faces = []
    for k in range(sides):
        faces += [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))]
        faces += [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]
    part.add(verts, faces, w, m)

def leaf(part, root, d, side, L, W, t, w, pid=FEATHER):
    """A thick leaf-shaped feather: a diamond section down its length, widest a third of the way, to a point."""
    d, _, _ = frame(d); side = (side - d * side.dot(d)).normalized(); n = d.cross(side)
    st, prof = [0, 0.12, 0.3, 0.48, 0.65, 0.82, 1.0], [0.35, 0.8, 1.0, 0.95, 0.75, 0.42, 0.0]
    rings, ms = [], []
    for s, p in zip(st, prof):
        c = V(*root) + d * L * s + n * (0.12 * L * s * s)
        hw, th = max(W / 2 * p, 0.005), max(t / 2 * (1 - 0.7 * s), 0.004)
        rings.append([c - side * hw, c - side * hw * 0.5 + n * th * 0.8, c + n * th, c + side * hw * 0.5 + n * th * 0.8, c + side * hw, c + side * hw * 0.5 - n * th * 0.8, c - n * th, c - side * hw * 0.5 - n * th * 0.8]); ms.append((pid, s, 0))
    loft(part, rings, w, ms)

def radius_near(p, axis, bones, near=0.18, reach=0.6):
    """How thick the body mesh is round p, across `axis`: the mean distance from the axis of the verts within `near`
    of the plane that belong mostly to `bones`."""
    axis = axis.normalized(); ds = []
    for v in body.data.vertices:
        if dom(v) not in bones: continue
        q = v.co - p
        r = (q - axis * q.dot(axis)).length
        if abs(q.dot(axis)) < near and r < reach: ds.append(r)
    ds.sort()
    return ds[len(ds) * 2 // 5] if ds else 0.15  # (a low percentile: toes and spurs don't count)

mat = bpy.data.materials.new('devilsaur'); mat.use_nodes = True
glow = bpy.data.materials.new('devilsaur_glow'); glow.use_nodes = True
LIMB = 11  # (skin on the thighs: its stripes run round the leg, not down it; painted as SKIN)

# ---- The head, sculpted from blended forms: a deep cranium, a long boxy snout ending broad and blunt, a knobbly nasal
# ridge, heavy brow ridges jutting over the eyes, bulging cheeks and a broad back to the skull; each an ellipsoid in
# the head's frame, all fused by a voxel remesh into one smooth surface, cut flat along the mouth line (the palate) and
# decimated (detail stays where the surface turns). The lower jaw the same way, on the Jaw bone. ----
WH = {'Head': 1.0}; WJ = {'Jaw': 1.0}
FRAME = Matrix((FWD, SIDE, UP)).transposed().to_4x4()
def blob(c, r, pitch=0.0, yaw=0.0, roll=0.0):
    """An ellipsoid at head-frame (s, x, z), radii (along, across, up), tipped by pitch (nose down +), yaw, roll."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16)
    o = bpy.context.active_object
    o.matrix_world = (Matrix.Translation(hp(*c)) @ FRAME @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(pitch), 4, 'Y')
                      @ Matrix.Rotation(math.radians(roll), 4, 'X') @ Matrix.Diagonal((r[0] * HK, r[1] * HK, r[2] * HK, 1)))
    return o
def fuse(name, blobs, keep_above, ratio):
    """The blobs fused (voxel remesh), cut along the mouth line (keep_above: the skull keeps what's above, the jaw
    what's below; the cut filled flat), decimated, smooth-shaded."""
    for o in bpy.data.objects: o.select_set(False)
    for o in blobs: o.select_set(True)
    bpy.context.view_layer.objects.active = blobs[0]
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); bpy.ops.object.join()
    ob = bpy.context.active_object; ob.name = name; ob.data.name = name
    rm = ob.modifiers.new('Remesh', 'REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = 0.035 * HK / 1.2
    bpy.ops.object.modifier_apply(modifier=rm.name)
    sm = ob.modifiers.new('Smooth', 'SMOOTH'); sm.factor = 0.9; sm.iterations = 8  # (the forms blended, no seams between them)
    bpy.ops.object.modifier_apply(modifier=sm.name)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    off = 0.0 if keep_above else -0.03
    co = H0 + UP * ((mouth(0.0) + off) * HK); no = (UP - FWD * 0.02).normalized()
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    r = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_inner=keep_above, clear_outer=not keep_above)
    edges = [e for e in r['geom_cut'] if isinstance(e, bmesh.types.BMEdge)]
    if edges: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data); bm.free()
    dm = ob.modifiers.new('Decimate', 'DECIMATE'); dm.ratio = ratio
    bpy.ops.object.modifier_apply(modifier=dm.name)
    return ob
def hf(v):
    """A point's head-frame coordinates (s along, x out to his left, z up)."""
    q = (v - H0) / HK; return q.dot(FWD), q.dot(SIDE), q.dot(UP)
def finish(ob, w, maskfn):
    """Weights, armature, the material, smooth shading and the mask (per corner, from where each point sits)."""
    ob.parent = rig; ob.matrix_parent_inverse = Matrix.Identity(4)
    g = ob.vertex_groups.new(name=list(w)[0]); g.add(list(range(len(ob.data.vertices))), 1.0, 'REPLACE')
    me = ob.data; me.materials.clear(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth = True
    at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in me.polygons:
        for li in p.loop_indices:
            v = me.vertices[me.loops[li].vertex_index]
            pid, gg, st = maskfn(v.co, p.normal)
            at.data[li].color = (pid / 15, gg, st, 1)
    ob.modifiers.new('Armature', 'ARMATURE').object = rig
    return ob
def g2(a, a0, sa, b, b0, sb): return math.exp(-((a - a0) / sa) ** 2 - ((b - b0) / sb) ** 2)

M0 = mouth(0.0)
def skull_mask(co, n):
    s_, x, z = hf(co); m = mouth(s_); nz = n.dot(UP)
    if z < m + 0.012 and nz < -0.6: return (MOUTH, 0, 0)  # (the palate)
    ax = abs(x)
    brow_z = 0.66 - 0.30 * (s_ - 0.36)  # (the brow's underside, slanting down to the snout: a scowl)
    shade = max(g2(s_, 0.36, 0.22, z - m, 0.50, 0.12) * g2(ax, 0.46, 0.18, 0, 0, 1) * 1.0,   # the eye socket, deep under the brow
                g2(z - m, brow_z, 0.045, s_, 0.40, 0.26) * g2(ax, 0.46, 0.14, 0, 0, 1) * 1.0,  # a dark line under the brow
                g2(s_, 1.62, 0.08, z - m, 0.34, 0.08) * g2(ax, 0.17, 0.08, 0, 0, 1) * 0.9,   # nostrils
                g2(z - m, 0.025, 0.035, 0, 0, 1) * (0.8 if s_ > -0.5 else 0),                 # the lip line
                g2(z - m, 0.16, 0.025, s_, 1.05, 0.35) * 0.7,                                  # the snarl's crease over the lip
                g2(s_, 0.62, 0.05, z - m, 0.52, 0.10) * g2(ax, 0.32, 0.10, 0, 0, 1) * 0.8,   # the frown's furrow
                g2(s_, -0.62, 0.12, z - m, 0.3, 0.25) * 0.4)                                  # the crease behind the jaw
    st = max(0.0, min(1.0, (nz + 0.25) / 0.6)) * 0.75 * (1 - 0.5 * float(np.clip((s_ - 0.5) / 0.5, 0, 1)))  # (as the body's, fading down the snout: the same darker back and stripes, so the head isn't a stuck-on colour)
    return (HSKIN, min(1.0, shade), st)

sk = [blob((-0.05, 0, M0 + 0.52), (0.80, 0.64, 0.58)),                # cranium
      blob((0.80, 0, M0 + 0.32), (0.92, 0.50, 0.44), pitch=4),        # snout, deep and boxy
      blob((0.85, 0, M0 + 0.50), (0.85, 0.40, 0.22), pitch=6),        # its flat top
      blob((1.48, 0, M0 + 0.26), (0.34, 0.44, 0.33), pitch=4),        # snout tip, broad and blunt
      blob((0.95, 0, M0 + 0.66), (0.60, 0.15, 0.12), pitch=9),        # nasal ridge
      blob((-0.55, 0, M0 + 0.64), (0.38, 0.48, 0.40)),                # the broad back of the skull
      blob((0.30, 0, M0 + 0.16), (1.00, 0.66, 0.22)),                 # the upper jaw's sides, overhanging the lower
      blob((1.05, 0, M0 + 0.14), (0.60, 0.52, 0.16))]                 # the lips, hanging over the teeth
for k, s_ in enumerate((0.55, 0.85, 1.15, 1.40)):
    sk.append(blob((s_, 0, M0 + 0.76 - 0.06 * k), (0.11, 0.12, 0.08)))  # knobs along the nasal ridge
for sx in (1, -1):
    sk += [blob((0.32, sx * 0.48, M0 + 0.74), (0.52, 0.24, 0.17), pitch=30, yaw=-sx * 14, roll=-sx * 20),  # brow ridge, scowling down to the snout
           blob((0.58, sx * 0.31, M0 + 0.64), (0.24, 0.16, 0.13), pitch=24),                              # the frown's knot over the eye's front
           blob((-0.30, sx * 0.52, M0 + 0.32), (0.50, 0.22, 0.34), pitch=-8),                              # cheek
           blob((0.95, sx * 0.36, M0 + 0.44), (0.42, 0.13, 0.15), pitch=8)]                                # snout ridge
skull_ob = finish(fuse('Devilsaur_Head', sk, True, 0.08), WH, skull_mask)
SV = [hf(v.co) for v in skull_ob.data.vertices]
def skull_x(s_, z_rel, ds=0.07, dz=0.07):
    """How far out the skull's side is at s along the head, z_rel above the mouth line."""
    xs = [abs(x) for (a, x, z) in SV if abs(a - s_) < ds and abs(z - mouth(a) - z_rel) < dz]
    return max(xs) if xs else 0.3

hd = Part('Devilsaur_HeadParts')
for sx in (1, -1):
    # The eye, set in under the brow.
    e = hp(0.36, sx * (skull_x(0.36, 0.50) - 0.025), mouth(0.36) + 0.50)
    ball(hd, e, (0.08, 0.13, 0.045), WH, (-1, 0, 0), rings=7, sides=12)
    # Short horns behind the brows, swept back and up.
    b0 = hp(0.10, sx * 0.47, mouth(0.10) + 0.90)
    horn(hd, [b0 - UP * 0.10, b0 - FWD * 0.16 + UP * 0.14 + SIDE * sx * 0.06, b0 - FWD * 0.40 + UP * 0.26 + SIDE * sx * 0.10, b0 - FWD * 0.62 + UP * 0.28 + SIDE * sx * 0.12],
         [0.15, 0.11, 0.06, 0], WH, HORN, sides=10)
    # A spike out of each cheek, pointing back.
    c0 = hp(-0.40, sx * (skull_x(-0.40, 0.30) - 0.05), mouth(-0.40) + 0.30)
    horn(hd, [c0, c0 - FWD * 0.24 + SIDE * sx * 0.14, c0 - FWD * 0.56 + SIDE * sx * 0.18 + UP * 0.06], [0.13, 0.07, 0], WH, HORN, sides=8)
    # A row of knobs along the top of the skull, back from the brow.
    for k, s_ in enumerate((-0.30, -0.55)):
        p = hp(s_, sx * 0.24, mouth(s_) + 0.98 - 0.04 * k)
        horn(hd, [p - UP * 0.05, p + UP * 0.08 - FWD * 0.05], [0.07, 0], WH, HORN, sides=8)
# Upper teeth: big conical fangs down each side of the snout, the third and fourth from the front longest.
for sx in (1, -1):
    for i, s_ in enumerate(np.linspace(0.05, 1.55, 9)):
        zl = min([z for (a, x, z) in SV if abs(a - s_) < 0.06] or [mouth(s_)])  # (the skull's underside there)
        t0 = hp(s_, sx * (skull_x(s_, zl - mouth(s_) + 0.03) - 0.09), zl + 0.06); L = 0.26 + 0.10 * (i in (6, 7)) - 0.08 * (i < 2)
        horn(hd, [t0, t0 - UP * L * 0.6 + FWD * 0.01, t0 - UP * L - FWD * 0.03], [0.075, 0.05, 0], WH, TOOTH, sides=7)
hd_ob = hd.build(mat)
for p in hd_ob.data.polygons:
    if all(hd.m[v][0] == -1 for v in p.vertices): p.material_index = 1
hd_ob.data.materials.append(glow)
at = hd_ob.data.color_attributes['mask']
for p in hd_ob.data.polygons:
    for li in p.loop_indices:
        if at.data[li].color[0] < 0: at.data[li].color = (SKIN / 15, 0, 0, 1)
for o in bpy.data.objects: o.select_set(False)
hd_ob.select_set(True); skull_ob.select_set(True); bpy.context.view_layer.objects.active = skull_ob
bpy.ops.object.join(); hd_ob = skull_ob

def jaw_mask(co, n):
    s_, x, z = hf(co); m = mouth(s_); nz = n.dot(UP)
    if z > m - 0.045 and nz > 0.6: return (MOUTH, 0, 0)  # (the tongue's floor)
    belly = max(0.0, min(1.0, (-nz - 0.45) / 0.4))
    return (SKIN, belly, max(0.0, min(1.0, (nz + 0.25) / 0.6)))
jb = [blob((0.55, 0, M0 - 0.22), (1.05, 0.56, 0.32), pitch=3),       # the jaw, massive
      blob((1.30, 0, M0 - 0.22), (0.36, 0.38, 0.26), pitch=4),       # chin
      blob((-0.30, 0, M0 - 0.22), (0.52, 0.56, 0.38))]               # the throat and the jaw's back
jw_ob = finish(fuse('Devilsaur_Jaw', jb, False, 0.09), WJ, jaw_mask)
JV = [hf(v.co) for v in jw_ob.data.vertices]
jw = Part('Devilsaur_JawTeeth')
for sx in (1, -1):
    for i, s_ in enumerate(np.linspace(0.25, 1.40, 8)):
        xs = [abs(x) for (a, x, z) in JV if abs(a - s_) < 0.07 and z > mouth(a) - 0.1]
        t0 = hp(s_, sx * ((max(xs) if xs else 0.3) - 0.09), mouth(s_) - 0.06)
        horn(jw, [t0, t0 + UP * 0.14 + FWD * 0.01, t0 + UP * 0.24 - FWD * 0.02], [0.07, 0.045, 0], WJ, TOOTH, sides=7)
jt = jw.build(mat)
for o in bpy.data.objects: o.select_set(False)
jt.select_set(True); jw_ob.select_set(True); bpy.context.view_layer.objects.active = jw_ob
bpy.ops.object.join()

# ---- The spikes: a row of big curved bone spikes down the spine (biggest over the hips), smaller down the tail ----
tr = Part('Devilsaur_Spikes')
def top_at(p, bones, near=0.2):
    """The body's highest point over p (the spine's surface), among the verts of `bones`."""
    zs = [v.co.z for v in body.data.vertices if dom(v) in bones and abs(v.co.y - p.y) < near and abs(v.co.x) < 0.5]
    return max(zs) if zs else p.z
SP = [('Shoulders', 0.2, 0.55), ('Torso', 0.2, 0.75), ('Torso', 0.75, 0.95), ('Hips', 0.5, 1.0), ('Back', 0.5, 0.92),
      ('Tail1', 0.3, 0.8), ('Tail1', 0.85, 0.62), ('Tail2', 0.45, 0.46), ('Tail3', 0.1, 0.34), ('Tail3', 0.6, 0.24)]
SPN = {'Shoulders': ('Shoulders', 'Neck', 'Torso'), 'Torso': ('Torso', 'Shoulders', 'Hips', 'Body'), 'Hips': ('Hips', 'Torso', 'Body', 'Back'),
       'Back': ('Back', 'Hips', 'Body', 'Tail1'), 'Tail1': ('Tail1', 'Back'), 'Tail2': ('Tail2',), 'Tail3': ('Tail3',)}
for bone, t, size in SP:
    c = along(bone, t); z = top_at(c, SPN[bone]); base = V(0, c.y, z - 0.08)
    L = 1.15 * size; r = 0.2 * size + 0.05
    horn(tr, [base, base + V(0, 0.10 * L, 0.45 * L), base + V(0, 0.38 * L, 0.85 * L), base + V(0, 0.72 * L, 1.0 * L)],
         [r, r * 0.62, r * 0.3, 0], {bone: 1.0}, HORN, sides=10, squash=(0.55, 1))
for sx, sd in ((1, '.L'), (-1, '.R')):
    # A pair of claws on each little hand, hooked.
    fh, ft = head('FrontFoot' + sd), tail('FrontFoot' + sd)
    for dx in (-0.08, 0.08):
        p = ft + V(dx, 0, 0.12)
        horn(tr, [p, p + V(0, -0.14, -0.12), p + V(0, -0.12, -0.30)], [0.06, 0.04, 0], {'FrontFoot' + sd: 1.0}, CLAW, sides=8)
tr_ob = tr.build(mat)

# ---- The body's mask: its claws (the pack's Black) dark, its belly (LightGreen) pale, stripes where it faces up/out ----
me = body.data
mi = {i: m.name for i, m in enumerate(me.materials)}
at = me.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
bone_of = [dom(v) or '' for v in me.vertices]
for p in me.polygons:
    name = mi.get(p.material_index, '')
    # (the thigh's part id per face, never mixed across a face's corners: mixed ids blend into other parts' colours)
    thigh = sum(bone_of[v].startswith(('BackUpLeg', 'BackLeg')) for v in p.vertices) * 2 > len(p.vertices)
    for li in p.loop_indices:
        n = me.vertices[me.loops[li].vertex_index].normal
        b = bone_of[me.loops[li].vertex_index]
        if name == 'Black': at.data[li].color = (CLAW / 15, 0.5, 0, 1)
        else:
            belly = max(0.9 if name == 'LightGreen' else 0.0, min(1.0, max(0.0, (-n.z - 0.3) / 0.5)))
            st = max(0.0, min(1.0, (n.z + 0.25) / 0.6))
            pid = SKIN
            if thigh: pid, st = LIMB, 0.8  # (thighs: bands round the leg)
            elif b.startswith(('BackUpLeg', 'BackLeg')): pass
            elif b.startswith(('Front', 'BackLow', 'BackFoot')): st = 0.0  # (no stripes on the arms and feet)
            at.data[li].color = (pid / 15, belly, st, 1)
me.materials.clear(); me.materials.append(mat)

parts = [body, hd_ob, jw_ob, tr_ob]
for o in parts:
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(48))
if os.environ.get('QUICK'):
    rig.scale = (0.3, 0.3, 0.3); bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/quick.blend'); sys.exit(0)
# ---- UVs: one smart projection over every part (one atlas) ----
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.004, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---- Bake the masks (part, gradient/belly, stripes) and the occlusion, in the rest pose ----
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 16
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
mimg, aoimg = bake_img('masks'), bake_img('ao')
nt = mat.node_tree; nt.nodes.clear()
N = nt.nodes.new; L = nt.links.new
attr = N('ShaderNodeAttribute'); attr.attribute_name = 'mask'
sep = N('ShaderNodeSeparateColor'); L(attr.outputs['Color'], sep.inputs[0])
tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.radians(-20), 0, 0)
L(tc.outputs['Object'], mp.inputs['Vector'])
# The hide's markings (Steve: no stripes, "not like a tiger"): irregular dark blotches down the spine, smaller as they
# run down the flanks and gone before the belly, with fine freckles among them. Voronoi cells (their centres) on object
# coordinates warped by noise so no blotch is round, kept where they rise above a threshold that climbs from the spine
# (dorsal 1) to the flank (dorsal 0).
nz_ = N('ShaderNodeTexNoise'); nz_.inputs['Scale'].default_value = 3.0; nz_.inputs['Detail'].default_value = 2
L(tc.outputs['Object'], nz_.inputs['Vector'])
warp = N('ShaderNodeVectorMath'); warp.operation = 'MULTIPLY_ADD'; L(nz_.outputs['Color'], warp.inputs[0])
warp.inputs[1].default_value = (0.5, 0.5, 0.5); L(tc.outputs['Object'], warp.inputs[2])
def spots(scale, k, gain):
    v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = scale; L(warp.outputs[0], v.inputs['Vector'])
    m = N('ShaderNodeMath'); m.operation = 'MULTIPLY_ADD'; L(v.outputs['Distance'], m.inputs[0]); m.inputs[1].default_value = -k; m.inputs[2].default_value = 1.0
    g = N('ShaderNodeMath'); g.operation = 'MULTIPLY'; L(m.outputs[0], g.inputs[0]); g.inputs[1].default_value = gain
    return g
big, small = spots(1.5, 1.5, 1.0), spots(4.5, 2.4, 0.8)
spot = N('ShaderNodeMath'); spot.operation = 'MAXIMUM'; L(big.outputs[0], spot.inputs[0]); L(small.outputs[0], spot.inputs[1])
thr = N('ShaderNodeMath'); thr.operation = 'MULTIPLY_ADD'; L(sep.outputs[2], thr.inputs[0]); thr.inputs[1].default_value = -0.5; thr.inputs[2].default_value = 0.98
dif = N('ShaderNodeMath'); dif.operation = 'SUBTRACT'; L(spot.outputs[0], dif.inputs[0]); L(thr.outputs[0], dif.inputs[1])
mul = N('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; L(dif.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = 14
comb = N('ShaderNodeCombineColor'); L(sep.outputs[0], comb.inputs[0]); L(sep.outputs[1], comb.inputs[1]); L(mul.outputs[0], comb.inputs[2])
em = N('ShaderNodeEmission'); L(comb.outputs[0], em.inputs[0])
outn = N('ShaderNodeOutputMaterial'); L(em.outputs[0], outn.inputs['Surface'])
tex = N('ShaderNodeTexImage'); tex.image = mimg; nt.nodes.active = tex
gn = glow.node_tree; gt = gn.nodes.new('ShaderNodeTexImage'); gt.image = mimg; gn.nodes.active = gt  # (the eyes bake too)
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 8
bpy.ops.object.bake(type='EMIT')
dimg = bake_img('dorsal'); tex.image = dimg; gt.image = dimg
L(sep.outputs[2], comb.inputs[2]); scene.cycles.samples = 4
# (and big soft scales, painted not modelled: a Voronoi's cell edges, in the red channel)
vor = N('ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value = 3.5
L(tc.outputs['Object'], vor.inputs['Vector']); L(vor.outputs['Distance'], comb.inputs[0])
bpy.ops.object.bake(type='EMIT')
tex.image = aoimg; gt.image = aoimg
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
rig.data.pose_position = 'POSE'
M = np.array(mimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
AO = np.array(aoimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)[..., 0]
_D = np.array(dimg.pixels[:], dtype=np.float32).reshape(RES, RES, 4)
DORS = _D[..., 2:3]; SCALE = np.clip(_D[..., 0:1] / 0.12, 0, 1)  # (0 on a scale's edge, 1 inside)
def box(x, r=4):
    """A box blur (separable): the baked occlusion is grainy at these samples, and grain only shimmers and bloats the file."""
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)

# ---- The palettes, painted on the masks ----
def rgb(*c): return np.array(c, dtype=np.float32) / 255
PALETTES = {
    # The Tyrant Devilsaur (in game; Steve: orange, but no tiger stripes): burnt orange, a dark red-brown saddle, dark
    # brown blotches and freckles down the back, a pale cream belly.
    'devilsaur': dict(skin=rgb(214, 98, 34), skin_d=rgb(136, 46, 20), belly=rgb(236, 214, 150), stripe=rgb(98, 34, 18)),
    # The Ironhide Devilsaur (variant): dark jungle green, darker blotches, ochre belly.
    'devilsaur-ironhide': dict(skin=rgb(72, 98, 46), skin_d=rgb(34, 48, 26), belly=rgb(212, 178, 86), stripe=rgb(26, 32, 20)),
    # A colour variant: pale violet-blue with purple stripes and an ice-white belly.
    'devilsaur-variant-a': dict(skin=rgb(140, 160, 224), skin_d=rgb(88, 90, 176), belly=rgb(226, 232, 250), stripe=rgb(96, 54, 146)),
}
COMMON = dict(claw=rgb(40, 28, 24), claw_l=rgb(176, 160, 150), horn=rgb(236, 222, 186), horn_d=rgb(110, 82, 60),
              tooth=rgb(246, 240, 214), mouth=rgb(120, 22, 30), bead=rgb(40, 196, 190), bone=rgb(236, 226, 196),
              wrap=rgb(232, 222, 190), wrap_d=rgb(170, 150, 120), feather=rgb(30, 186, 170), feather_d=rgb(16, 96, 110), cord=rgb(70, 44, 30))
rng = np.random.default_rng(3)
def blotch(cells=24, amt=0.07):
    g = rng.random((cells + 1, cells + 1)).astype(np.float32)
    yi = np.linspace(0, cells, RES); y0 = np.floor(yi).astype(int).clip(0, cells - 1); fy = yi - y0; fy = fy * fy * (3 - 2 * fy)
    a = g[y0][:, y0]; b = g[y0][:, y0 + 1]; c = g[y0 + 1][:, y0]; d = g[y0 + 1][:, y0 + 1]
    n = (a * (1 - fy[None]) + b * fy[None]) * (1 - fy[:, None]) + (c * (1 - fy[None]) + d * fy[None]) * fy[:, None]
    return 1 + (n - 0.5) * 2 * amt
BL = blotch(12, 0.05)[..., None]
pid = np.rint(M[..., 0] * 15).astype(int); g = M[..., 1:2]; st = np.clip(M[..., 2:3], 0, 1)
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def mix(a, b, t): return a * (1 - t) + b * t
def paint(P):
    P = {**COMMON, **P}
    col = np.zeros((RES, RES, 3), np.float32)
    # Skin: the body colour, darker down the back and over the brow (the dorsal mask squared), pale underneath,
    # the stripes over the top.
    # Lighter and warmer down the flanks, darker along the back, the belly and throat pale, the stripes over all.
    dors = np.clip(DORS, 0, 1)
    skin = mix(np.clip(P['skin'] * 1.12 + 0.03, 0, 1), P['skin'], np.clip(dors * 2, 0, 1))
    skin = mix(skin, P['skin_d'], np.clip(dors * 1.6 - 0.55, 0, 1) * 0.9)  # (a dark saddle down the back)
    sc = (0.86 + 0.14 * SCALE) * (1 + 0.05 * np.clip(dors, 0, 1) * SCALE)  # (the scales: darker seams, lit tops)
    hskin = mix(skin, P['stripe'], st) * BL * sc * (1 - 0.8 * g)[..., :1]  # (the head: g is its painted shadow)
    skin = mix(skin, P['belly'], np.clip(g, 0, 1) ** 0.8)
    stripes = st * (1 - g)
    skin = mix(skin, P['stripe'], stripes) * BL * sc
    sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(SKIN) | sel(LIMB), skin, col)
    col = np.where(sel(HSKIN), hskin, col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_l'], np.clip(g * 1.4 - 0.4, 0, 1) ** 2), col)
    col = np.where(sel(HORN), mix(P['horn_d'], P['horn'], np.clip(g * 2.5, 0, 1)) * mix(1, 0.75, g ** 3), col)
    col = np.where(sel(TOOTH), P['tooth'] * np.ones_like(col), col)
    col = np.where(sel(MOUTH), P['mouth'] * np.ones_like(col), col)
    col = np.where(sel(BEAD), P['bead'] * np.ones_like(col), col)
    col = np.where(sel(BONE), P['bone'] * np.ones_like(col), col)
    wr = mix(P['wrap'], P['wrap_d'], (np.abs(np.sin(g * math.pi * 4)) < 0.25).astype(np.float32))
    col = np.where(sel(WRAP), wr, col)
    col = np.where(sel(FEATHER), mix(P['feather_d'], P['feather'], np.clip(g * 2, 0, 1)) * mix(1, 0.7, np.clip(g * 2 - 1, 0, 1)), col)
    col = np.where(sel(CORD), P['cord'] * np.ones_like(col), col)
    return np.clip(col * ao, 0, 1)
def save(col, path):
    """Saved at the game's 512 px in 96 flat colours (no dithering): painted flats, and a quarter of the file once
    the game's webp (painted at 1024 first, so the edges are clean)."""
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(96, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PALETTES.items(): save(paint(P), f'{OUT}/{k}_texture.png')

# ---- The game's materials: the atlas (matte), and the eyes' teal glow ----
nt.nodes.clear()
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85
bsdf.inputs['Specular IOR Level'].default_value = 0.2
it = N('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{OUT}/devilsaur_texture.png'); it.image.colorspace_settings.name = 'sRGB'
L(it.outputs['Color'], bsdf.inputs['Base Color'])
L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
gn.nodes.clear()
gb = gn.nodes.new('ShaderNodeBsdfPrincipled'); gb.inputs['Base Color'].default_value = (1.0, 0.55, 0.08, 1)
gb.inputs['Emission Color'].default_value = (1.0, 0.55, 0.08, 1); gb.inputs['Emission Strength'].default_value = 0.8
gn.links.new(gb.outputs[0], gn.nodes.new('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])

# ---- The jaw's keys in every clip, and a Hit clip ----
def keyed(act):
    rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
jaw = rig.pose.bones['Jaw']; jaw.rotation_mode = 'QUATERNION'
def jaw_keys(act, keys):
    keyed(act)
    for f, deg in keys:
        jaw.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg))  # (+X opens it)
        jaw.keyframe_insert('rotation_quaternion', frame=f)
A = {a.name: a for a in bpy.data.actions}
jaw_keys(A['Idle'], [(0, 7), (20, 14), (40, 7), (60, 7)])  # (a snarl, never quite shut)
jaw_keys(A['Walk'], [(0, 5), (33, 5)])
jaw_keys(A['Run'], [(0, 12), (11, 16), (22, 12)])
jaw_keys(A['Jump'], [(0, 5), (12, 26), (35, 5)])
jaw_keys(A['Bite'], [(0, 5), (4, 12), (10, 40), (14, 2), (19, 4), (28, 5)])  # (gaping on the wind-up, shut as it lands: tuning.ts)
jaw_keys(A['Death'], [(0, 8), (10, 32), (38, 24)])
hit = bpy.data.actions.new('Hit'); hit.use_fake_user = True
rig.animation_data.action = hit
slot = hit.slots.new('OBJECT', rig.name) if hasattr(hit, 'slots') else None
if slot: rig.animation_data.action_slot = slot
def pose_key(f, rots):
    for n, deg in rots.items():
        pb = rig.pose.bones[n]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion((1, 0, 0), math.radians(deg)); pb.keyframe_insert('rotation_quaternion', frame=f)
rest = {'Torso': 0, 'Neck': 0, 'Head': 0, 'Jaw': 0, 'Tail1': 0, 'Tail2': 0}
pose_key(0, {**rest, 'Jaw': 4})
pose_key(3, {'Torso': 8, 'Neck': 14, 'Head': 10, 'Jaw': 34, 'Tail1': -8, 'Tail2': -6})
pose_key(12, {**rest, 'Jaw': 4})
rig.animation_data.action = A['Idle']
if A['Idle'].slots: rig.animation_data.action_slot = A['Idle'].slots[0]

# ---- Export: the rig at the game's scale (about 2 m tall), its meshes and every clip ----
rig.scale = (0.3, 0.3, 0.3)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/devilsaur.blend')
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/devilsaur.glb', export_format='GLB', use_selection=True, export_animation_mode='ACTIONS',
                          export_force_sampling=True, export_image_format='AUTO')
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in parts)
print('DEVILSAUR parts', [(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons)) for o in parts]); print('DEVILSAUR triangles', tris, 'bones', len(rig.data.bones), 'clips', sorted(a.name for a in bpy.data.actions))
