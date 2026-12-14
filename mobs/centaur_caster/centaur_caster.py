# Builds the Centaur Windseer (models/centaurcaster source GLB), the centaurs' caster, on the Centaur's build: opens
# centaur.blend (its horse half, rig, clips and atlas, so a rebuild of the Centaur carries over), sets the Barbarian's
# torso, head, axe and armour aside, and puts KayKit's Rogue from the waist up in their place (same rig, so her meshes
# go straight onto it). As the Classic stormers and windchasers: pale skin, long pale-gold hair falling in front of her
# shoulders, a tall dark-blue plume on the crown, a bone bra over a bare midriff, arms wrapped in red-brown and blue
# bands with blue feather spikes at the elbows, blue feather spikes on the horse's knees and hocks, and a long golden
# staff with a crackling storm orb (`centaurcaster_glow`). The horse's motion keyed into Spellcast_Shoot as well (a
# brace and a little rear as she casts). Shared slim body and head on her.
#
#   python scripts/blender/centaur_caster.py <KayKit Adventurers dir> <centaur.blend> <out dir>
#
# Writes <out>/centaur_caster.glb, <out>/centaur_caster.blend and <out>/centaur_caster_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, BLEND, OUT = args[0], args[1], args[2]
os.makedirs(OUT, exist_ok=True)
NAME = 'centaur_caster'
def V(*a): return Vector(a)
LIFT = 0.86

bpy.ops.wm.open_mainfile(filepath=BLEND)
rig = bpy.data.objects['Centaur_Rig']
rig.animation_data.action = None
rig.data.pose_position = 'REST'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
bpy.context.view_layer.update()
removed = bpy.data.collections['removed-original-parts']
def set_aside(o):
    for c in list(o.users_collection): c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
for n in ['Centaur_Head', 'Centaur_Body', 'Centaur_ArmLeft', 'Centaur_ArmRight', 'Centaur_Axe', 'Centaur_Pauldron_L', 'Centaur_Pauldron_R',
          'Centaur_Thorns', 'Centaur_Topknot']:
    set_aside(bpy.data.objects[n])
mat = bpy.data.materials['centaur']

# ---- Her torso: KayKit's Rogue from the waist up, onto the centaur's rig ----
before = set(bpy.data.objects); acts_before = set(bpy.data.actions)
bpy.ops.import_scene.gltf(filepath=f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue.glb')
new = [o for o in bpy.data.objects if o not in before]
rogue_img = bpy.data.images['rogue_texture']
for o in new:
    if o.name in ('Rogue_Head', 'Rogue_Body', 'Rogue_ArmLeft', 'Rogue_ArmRight'):
        o.parent = rig; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_world = Matrix.Identity(4)
        for m in o.modifiers:
            if m.type == 'ARMATURE': m.object = rig
        for v in o.data.vertices: v.co.z += LIFT
        o.data.materials.clear(); o.data.materials.append(mat)
        o.name = o.name.replace('Rogue_', 'Windseer_')
    elif o.type == 'ARMATURE':
        pass
    else:
        set_aside(o)
for o in new:
    if o.type == 'ARMATURE': bpy.data.objects.remove(o)
for a in [a for a in bpy.data.actions if a not in acts_before]: bpy.data.actions.remove(a)  # (the Rogue's own copies of the clips)
body = bpy.data.objects['Windseer_Body']
gh = body.vertex_groups.get('hips') or body.vertex_groups.new(name='hips')
for g in list(body.vertex_groups):
    if g.name.split('.')[0] in ('upperleg', 'lowerleg', 'foot', 'toes'):
        for v in body.data.vertices:
            for x in v.groups:
                if x.group == g.index and x.weight > 0: gh.add([v.index], x.weight, 'ADD')
        body.vertex_groups.remove(g)

# ---- The texture: the centaur's atlas, the Barbarian's swatches replaced by the Rogue's, repainted ----
src = bpy.data.images['centaur_texture']
W_, H_ = src.size
px = np.array(src.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
rp = np.array(rogue_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    a = a[None, None] if np.ndim(a) == 1 else a; b = b[None, None] if np.ndim(b) == 1 else b
    return a * (1 - t) + b * t
def recolour(r, c, dark, light, src_px=None):
    ys, xs = rect(r, c)
    s = (src_px if src_px is not None else px)[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    px[ys, xs, :3] = np.clip(dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None], 0, 1)
def paint(sw, fn):
    ys, xs = rect(*sw)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)

def move_faces(ob, pick):
    me = ob.data; uv = me.uv_layers.active.data
    for p in me.polygons:
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        to = pick((r, c))
        if not to: continue
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4
# (the Rogue's gloves sit on a swatch the horse's tail tuft uses: moved to a free one, painted as arm wraps)
S_WRAP = (1, 4)
for n in ('Windseer_ArmLeft', 'Windseer_ArmRight'): move_faces(bpy.data.objects[n], lambda rc: S_WRAP if rc == (2, 5) else None)

SKIN_D, SKIN_L = rgb(124, 86, 104), rgb(232, 204, 210)
HAIR_D, HAIR_L = rgb(176, 140, 70), rgb(252, 238, 176)
BLUE_D, BLUE, BLUE_L = rgb(16, 30, 90), rgb(40, 90, 200), rgb(140, 200, 255)
REDB_D, REDB = rgb(70, 24, 18), rgb(150, 60, 40)
SILVER_D, SILVER_L = rgb(110, 110, 130), rgb(248, 248, 255)
GOLD_D, GOLD, GOLD_L = rgb(110, 70, 20), rgb(214, 160, 60), rgb(255, 236, 150)
recolour(0, 0, SKIN_D, SKIN_L, rp)            # face: pale
recolour(1, 0, SKIN_D, SKIN_L * 0.97, rp)     # her tunic: a bare torso
recolour(0, 1, HAIR_D, HAIR_L, rp)            # hair: pale gold
recolour(0, 2, rgb(10, 20, 40), rgb(60, 110, 190), rp)  # eyes
recolour(1, 1, BLUE_D, BLUE, rp)              # collar and cuffs: blue
for rc in [(0, 5), (0, 6), (1, 7)]: recolour(*rc, REDB_D, REDB, rp)  # straps and belt: red-brown leather
recolour(0, 3, SILVER_D, SILVER_L, rp)        # buckles: silver
# Arm wraps: red-brown and blue bands round the arm (v along the arm).
paint(S_WRAP, lambda u, v: mix(mix(REDB_D, REDB, ss(0.2, 0.8, u)), mix(BLUE_D, BLUE, ss(0.2, 0.8, u)), ((v * 7) % 1 > 0.5).astype(np.float32))
      * (0.8 + 0.2 * np.cos((u - 0.4) * np.pi)))
S_SILVER, S_PLUME, S_GOLD, S_FEATH, S_LOCK = (1, 3), (1, 5), (1, 2), (2, 2), (2, 7)
paint(S_SILVER, lambda u, v: mix(SILVER_D, SILVER_L, ss(0.0, 0.9, v)) + 0.15 * (1 - ss(0.0, 0.15, np.hypot(u - 0.35, v - 0.75))))
paint(S_PLUME, lambda u, v: mix(rgb(8, 10, 30), BLUE * 0.8, ss(0.2, 1.0, v)) * (0.75 + 0.25 * np.abs(np.sin(u * 9))))
paint(S_GOLD, lambda u, v: mix(GOLD_D, GOLD, ss(0, 0.5, 0.5 + 0.5 * np.cos((u - 0.3) * 2 * np.pi))) + (GOLD_L - GOLD)[None, None] * (np.abs(u - 0.3) < 0.06)
      * 0.8 * (((v * 9) % 1) > 0.15))
paint(S_FEATH, lambda u, v: mix(BLUE_D, BLUE_L, ss(0.0, 1.0, v)) * (1 - 0.35 * ss(0.6, 1.0, np.abs(u - 0.5) * 2)) + 0.12 * (np.abs(u - 0.5) < 0.05))
paint(S_LOCK, lambda u, v: mix(HAIR_D, HAIR_L, ss(0.0, 0.7, 0.5 + 0.5 * np.cos(u * 2 * np.pi * 3))) * (1 - 0.25 * ss(0.7, 1.0, v)))
img = bpy.data.images.new(f'{NAME}_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/{NAME}_texture.png'; img.file_format = 'PNG'; img.save(); img.pack()
mat.name = 'centaurcaster'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
glow = bpy.data.materials.new('centaurcaster_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.75, 0.88, 1.0, 1)
bsdf.inputs['Emission Color'].default_value = (0.55, 0.75, 1.0, 1); bsdf.inputs['Emission Strength'].default_value = 3.0

# ---- New parts ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)
class Part:
    def __init__(self, name, material=None):
        self.name, self.verts, self.faces, self.uvs, self.weights, self.mat = name, [], [], [], [], material or mat
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]; self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs; self.weights += w if isinstance(w, list) else [w] * len(verts)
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
        ob = bpy.data.objects.new(self.name[:-2] + '_R' if mirror else self.name, me)
        bpy.context.scene.collection.objects.link(ob); ob.parent = rig
        for vi, w in enumerate(self.weights):
            for bn, x in w.items():
                if mirror: bn = bn.replace('.l', '.r').replace('_fl_', '_fr_').replace('_hl_', '_hr_')
                (ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)).add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob
def frame_of(T, hint):
    T = T.normalized(); A = hint - T * hint.dot(T)
    if A.length < 1e-5: A = V(1, 0, 0) - T * T.x
    A.normalize(); return A, T.cross(A)
def loft(part, sw, pts, radii, weights, hint, sides=10, cap0=True, cap1=True):
    verts, faces, fuv, wts, rings = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        A, B = frame_of(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)], hint)
        ra, rb = radii[i]; ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            verts.append(pts[i] + A * math.cos(a) * ra + B * math.sin(a) * rb); ring.append(len(verts) - 1); wts.append(weights[i])
        rings.append(ring)
    for i in range(n - 1):
        va, vb = i / (n - 1), (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            fuv.append([swatch_uv(sw, k / sides, va), swatch_uv(sw, (k + 1) / sides, va), swatch_uv(sw, (k + 1) / sides, vb), swatch_uv(sw, k / sides, vb)])
    for ok, ring, vv, rev, w in ((cap0, rings[0], 0, True, weights[0]), (cap1, rings[-1], 1, False, weights[-1])):
        if not ok: continue
        verts.append(sum((verts[x] for x in ring), Vector()) / sides); wts.append(w); ci = len(verts) - 1
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], ci)
            faces.append(tuple(reversed(f)) if rev else f); fuv.append([swatch_uv(sw, 0.5, vv)] * 3)
    part.add(verts, faces, fuv, wts)
def ball(part, sw, c, r, bones, rings=5, sides=10):
    c = V(*c); r = V(r, r, r) if isinstance(r, (int, float)) else V(*r)
    verts, faces, fuv = [c + V(0, 0, r.z)], [], []
    for i in range(1, rings):
        th = math.pi * i / rings
        for k in range(sides):
            ph = 2 * math.pi * k / sides
            verts.append(c + V(r.x * math.sin(th) * math.cos(ph), r.y * math.sin(th) * math.sin(ph), r.z * math.cos(th)))
    bot = len(verts); verts.append(c - V(0, 0, r.z))
    uv = lambda i: swatch_uv(sw, 0.5 + 0.4 * (verts[i] - c).x / max(r), 0.5 + 0.45 * (verts[i] - c).z / r.z)
    ring = lambda i, k: 1 + (i - 1) * sides + k % sides
    for k in range(sides):
        for f in [(0, ring(1, k + 1), ring(1, k)), (bot, ring(rings - 1, k), ring(rings - 1, k + 1))] + \
                 [(ring(i, k), ring(i, k + 1), ring(i + 1, k + 1), ring(i + 1, k)) for i in range(1, rings - 1)]:
            faces.append(f); fuv.append([uv(x) for x in f])
    part.add(verts, faces, fuv, bones)
def blade_geo(part, sw, root, D, Wd, L, w, t=0.04, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]; verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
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

# The head, measured (before the shared head reshapes it).
headm = bpy.data.objects['Windseer_Head']
hv = [v.co.copy() for v in headm.data.vertices]
zmin, zmax = min(p.z for p in hv), max(p.z for p in hv)
xmax = max(abs(p.x) for p in hv); ymin, ymax = min(p.y for p in hv), max(p.y for p in hv)
HB = {'head': 1.0}
hair = Part('Windseer_Hair')
# Long locks falling from her temples in front of her shoulders to her chest, and a mane down her back.
for s in (1, -1):
    top = V(s * xmax * 0.8, ymin * 0.2, zmin + 0.55 * (zmax - zmin))
    pts = [top, top + V(s * 0.04, -0.02, -0.25), top + V(s * 0.05, -0.06, -0.55), top + V(s * 0.03, -0.08, -0.8)]
    w = [HB, HB, {'head': 0.4, 'chest': 0.6}, {'chest': 1.0}]
    loft(hair, S_LOCK, pts, [(0.12, 0.07), (0.13, 0.07), (0.11, 0.06), (0.04, 0.03)], w, V(0, -1, 0), sides=8)
back = V(0, ymax * 0.85, zmin + 0.7 * (zmax - zmin))
loft(hair, S_LOCK, [back, back + V(0, 0.08, -0.3), back + V(0, 0.1, -0.65), back + V(0, 0.08, -0.95)], [(0.18, 0.3), (0.16, 0.3), (0.12, 0.24), (0.04, 0.1)],
     [HB, HB, {'head': 0.3, 'chest': 0.7}, {'chest': 1.0}], V(0, 1, 0), sides=10)
hair.build(smooth=True)
# The plume: a tall dark-blue feather crest standing up off the crown, curving back.
plume = Part('Windseer_Plume')
crown = V(0, (ymin + ymax) / 2 + 0.05, zmax - 0.03)
blade_geo(plume, S_PLUME, tuple(crown), V(0, 0.25, 1), V(1, 0, 0), 0.75, 0.2, t=0.07, bones=HB, bend=V(0, 0.25, 0), profile=(0.6, 1.0, 0.9, 0.6, 0.0))
blade_geo(plume, S_PLUME, tuple(crown + V(0, 0.08, -0.02)), V(0, 0.6, 0.8), V(1, 0, 0), 0.55, 0.16, t=0.06, bones=HB, bend=V(0, 0.15, -0.05))
ball(plume, S_GOLD, crown + V(0, 0.02, 0.02), (0.08, 0.08, 0.05), HB, rings=4, sides=8)
plume.build()

# The bone bra: two cups on her chest (measured from her body), a band between and straps over the shoulders.
bv = [v.co for v in body.data.vertices]
CZ = 1.07 + LIFT
band_v = [p for p in bv if abs(p.z - CZ) < 0.05 and abs(p.x) < 0.2]
front = min(p.y for p in band_v)
CB = {'chest': 1.0}
bra = Part('Windseer_Bra')
for s in (1, -1):
    ball(bra, S_SILVER, (s * 0.12, front + 0.03, CZ), (0.145, 0.09, 0.13), CB, rings=5, sides=10)
    loft(bra, S_SILVER, [V(s * 0.1, front + 0.02, CZ + 0.08), V(s * 0.13, front + 0.12, CZ + 0.22), V(s * 0.13, -front * 0.6, CZ + 0.2)], [(0.025, 0.02)] * 3, [CB] * 3, V(0, 0, 1), sides=6)
loft(bra, S_SILVER, [V(-0.22, front + 0.12, CZ - 0.02), V(0, front + 0.02, CZ - 0.03), V(0.22, front + 0.12, CZ - 0.02)], [(0.025, 0.02)] * 3, [CB] * 3, V(0, 0, 1), sides=6)
bra.build(smooth=True)

# Blue feather spikes: at her elbows and on the horse's knees and hocks, raked back.
spikes = Part('Windseer_Spikes_L')
el = rig.data.bones['lowerarm.l'].head_local
for k in range(3):
    blade_geo(spikes, S_FEATH, tuple(el + V(0.02 * k, 0.05, 0.02)), V(0.25, 1, 0.35 - 0.25 * k), V(1, 0, 0), 0.32 - 0.06 * k, 0.1, t=0.04,
              bones={'lowerarm.l': 1.0}, bend=V(0, 0, 0.05))
for leg in ('fl', 'hl'):
    kn = rig.data.bones[f'leg_{leg}_1'].head_local
    for k in range(3):
        blade_geo(spikes, S_FEATH, tuple(kn + V(0.07, 0.04, -0.03 * k)), V(0.45, 1, 0.3 - 0.3 * k), V(0, 0, 1), 0.3 - 0.05 * k, 0.1, t=0.04,
                  bones={f'leg_{leg}_1': 1.0}, bend=V(0, 0, 0.04))
spikes.build(); spikes.build(mirror=True)

# The staff: a long golden staff through her right hand, a forked crown at the top round a storm orb.
hs = rig.data.bones['handslot.r']
grip, D = hs.head_local.copy(), (hs.tail_local - hs.head_local).normalized()
SB = {'handslot.r': 1.0}
staff = Part('Windseer_Staff')
loft(staff, S_GOLD, [grip - D * 0.6, grip, grip + D * 1.05], [(0.035, 0.035)] * 3, [SB] * 3, V(0, 0, 1), sides=8)
for a in range(4):
    ang = a * math.pi / 2
    side = (V(0, 0, 1) * math.cos(ang) + D.cross(V(0, 0, 1)).normalized() * math.sin(ang))
    blade_geo(staff, S_GOLD, tuple(grip + D * 1.0 + side * 0.03), D * 0.8 + side * 0.6, D.cross(side), 0.3, 0.07, t=0.05, bones=SB, bend=-side * 0.12)
for z, r in ((0.15, 0.05), (-0.15, 0.05), (1.0, 0.055)):
    ball(staff, S_GOLD, grip + D * z, (r, r, r), SB, rings=4, sides=8)
staff.build()
orb = Part('Windseer_Orb', glow)
ball(orb, S_GOLD, grip + D * 1.22, 0.12, SB, rings=6, sides=12)
orb.build(smooth=True)

# ---- The horse's motion in the cast ----
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import centaurkit as K
K.setup(rig)
def cast(fr, t):
    e = K.sm(t / 0.35) * (1 - K.sm((t - 0.5) / 0.5))
    Mb = K.barrel_M(V(0, 0.04 * e, 0.0), pitch=6 * e, pivot=K.PIV_HIND)
    soles = dict(K.SOLE)
    moved = (Mb @ K.REST['barrel'].inverted()) @ K.SOLE['fl']
    soles['fl'] = V(moved.x, moved.y + 0.06 * e, max(0.0, moved.z))
    K.key_pose(fr, Mb, soles, {'fl': math.radians(60) * e}, tail=(0.15 * math.sin(2 * math.pi * t), 0.3 * e))
K.key_clip('Spellcast_Shoot', cast)
K.damp_hips('Spellcast_Shoot', 0.3, 1.0)
K.rest_pose()

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('Centaur', 'Windseer')) and not o.hide_render]
for o in meshes:
    if o.name.startswith(('Windseer_Spikes', 'Windseer_Plume', 'Windseer_Staff')):
        for p in o.data.polygons: p.use_smooth = False
print('WINDSEER triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes))
from body import slim_body
from head import ground_head
hers = [o for o in meshes if o.name.startswith('Windseer')]
slim_body(rig, hers)
ground_head(rig, hers)
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in meshes: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('WINDSEER exported', f'{OUT}/{NAME}.glb', os.path.getsize(f'{OUT}/{NAME}.glb'))
