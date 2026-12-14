# Builds the Centaur (models/centaur source GLB) in Blender, headless: KayKit's Barbarian from the waist up (his rig,
# head, beard, bare chest, arms and every one of the Adventurers' animations, kept), standing up out of the front of a
# horse's body built new on new bones. His legs, bear hat, cape, shield, mug and spare axes set aside.
#
# The horse half: a stout barrel on a new `barrel` bone (the hips now hang from it, so the man rides along with it), four
# thick legs on three bones each (`leg_fl_0..2`, `leg_fr_*`, `leg_hl_*`, `leg_hr_*`: upper leg, cannon, pastern) with
# great bell-bottom tufts of shaggy hair round every fetlock over the hooves, red leather greaves on the upper legs, and
# a short upright tail dock ending in a dark tuft (`tail_0`, `tail_1`). Bone-white zigzag war paint down each flank.
# The man: tanned and bare-chested, bald with a black topknot and a band of bone thorns round his brow, big red layered
# pauldrons, red bracers and straps, a studded red band where man meets horse, and KayKit's axe drawn a quarter as big again.
#
# The horse's motion is keyed into the five clips the game plays (Idle, Running_A, 1H_Melee_Attack_Chop, Hit_A,
# Death_A): the barrel's bob, pitch and roll, and each leg solved by a two-bone IK (knee forward on the forelegs, hock
# back on the hind) so the hooves stay planted: a trot in the run, rearing on the hind legs while the axe winds back and
# stamping down as it lands in the attack, a jolt in the hit, and the legs folding as the body sinks and rolls in the
# death. The man's own hip motion is damped (a man's run bob is too much on a horse's back).
#
# One material: the Barbarian's colour atlas repainted, its free swatches painted as the hide (a double swatch, with the
# flank paint), legs, feathering, hooves, red leather, iron studs, hair and bone. Shared slim body and head last.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/centaur.py <KayKit Adventurers dir> <out dir> [palette]   (palette: scarhoof (default), violet, green)
#
# Writes <out>/centaur.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/centaur.blend and
# <out>/centaur_texture.png. scripts/blender/render.py renders it for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]; PALETTE = args[2] if len(args) > 2 else 'scarhoof'
NAME = 'centaur' if PALETTE == 'scarhoof' else f'centaur-{PALETTE}'
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
def V(*a): return Vector(a)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Centaur_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- Raised onto the horse: the hips and everything above them (bones and meshes) lifted ----
LIFT = 0.86
HUMAN = ['Barbarian_Head', 'Barbarian_Body', 'Barbarian_ArmLeft', 'Barbarian_ArmRight']
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
def lift(b):
    b.head.z += LIFT; b.tail.z += LIFT
    for c in b.children: lift(c)
lift(rig.data.edit_bones['hips'])
for n in ('elbowIK.l', 'elbowIK.r', 'handIK.l', 'handIK.r'):
    b = rig.data.edit_bones[n]; b.head.z += LIFT; b.tail.z += LIFT
bpy.ops.object.mode_set(mode='OBJECT')
for n in HUMAN:
    for v in bpy.data.objects[n].data.vertices: v.co.z += LIFT
bpy.context.view_layer.update()

# ---- Set aside what a centaur doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Barbarian_Hat', 'Barbarian_Cape', 'Barbarian_LegLeft', 'Barbarian_LegRight', '1H_Axe_Offhand', '2H_Axe',
          'Barbarian_Round_Shield', 'Mug', 'Icosphere']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Barbarian_Head', 'Centaur_Head'), ('Barbarian_Body', 'Centaur_Body'), ('Barbarian_ArmLeft', 'Centaur_ArmLeft'),
             ('Barbarian_ArmRight', 'Centaur_ArmRight'), ('1H_Axe', 'Centaur_Axe')]:
    bpy.data.objects[a].name = b
# The axe, a quarter as big again (about its grip, the object's origin).
for v in bpy.data.objects['Centaur_Axe'].data.vertices: v.co *= 1.25
# The body's waist was skinned partly to the (now unused) leg bones: all of that to the hips.
body = bpy.data.objects['Centaur_Body']
gh = body.vertex_groups.get('hips') or body.vertex_groups.new(name='hips')
for g in list(body.vertex_groups):
    if g.name.split('.')[0] in ('upperleg', 'lowerleg', 'foot', 'toes'):
        for v in body.data.vertices:
            for x in v.groups:
                if x.group == g.index and x.weight > 0: gh.add([v.index], x.weight, 'ADD')
        body.vertex_groups.remove(g)

# ---- The texture: the Barbarian's atlas (8 x 4 swatches), repainted ----
src_img = bpy.data.images['barbarian_texture']
W_, H_ = src_img.size
px = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom)
SW, SH = W_ // 8, H_ // 4
def rect(r, c, w=1):
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + w) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
rng = np.random.default_rng(8)
def blotch(h, w, cells=(6, 12), amt=0.06):
    g = rng.random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt
def recolour(r, c, dark, light, mottle=0.0):
    ys, xs = rect(r, c)
    s = px[ys, xs, :3]
    lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
    t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
    col = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
    if mottle: col = col * blotch(SH, SW, amt=mottle)[..., None]
    px[ys, xs, :3] = np.clip(col, 0, 1)
def paint(sw, fn, w=1):
    ys, xs = rect(*sw, w)
    v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW * w, 1)); u = np.linspace(0, 1, SW * w)[None, :, None] * np.ones((SH, 1, 1))
    px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW * w, 3)), 0, 1)
def mix(a, b, t):
    a = a[None, None] if np.ndim(a) == 1 else a; b = b[None, None] if np.ndim(b) == 1 else b
    return a * (1 - t) + b * t

# The palettes: (skin dark, skin light), hide (dark, mid, sheen), leather (dark, mid, light), war paint, hair.
PALETTES = {
    'scarhoof': dict(skin=(rgb(112, 62, 40), rgb(214, 150, 104)), hide=(rgb(22, 14, 18), rgb(52, 34, 40), rgb(120, 92, 112)),
                     leather=(rgb(84, 18, 16), rgb(168, 46, 34), rgb(232, 112, 80)), paint=rgb(232, 226, 238), hair=(rgb(14, 10, 10), rgb(64, 50, 46)),
                     feather=rgb(150, 128, 150)),
    'violet': dict(skin=(rgb(110, 60, 112), rgb(222, 160, 214)), hide=(rgb(20, 14, 26), rgb(48, 34, 60), rgb(120, 100, 150)),
                   leather=(rgb(50, 20, 80), rgb(110, 54, 160), rgb(190, 130, 236)), paint=rgb(240, 236, 220), hair=(rgb(220, 200, 140), rgb(255, 246, 200)),
                   feather=rgb(170, 140, 190)),
    'green': dict(skin=(rgb(50, 92, 44), rgb(146, 196, 110)), hide=(rgb(70, 30, 12), rgb(150, 72, 28), rgb(232, 150, 80)),
                  leather=(rgb(20, 60, 56), rgb(50, 128, 116), rgb(140, 210, 190)), paint=rgb(246, 236, 210), hair=(rgb(14, 10, 10), rgb(64, 50, 46)),
                  feather=rgb(230, 170, 110)),
}
P = PALETTES[PALETTE]
SKIN_D, SKIN_L = P['skin']; HIDE_D, HIDE, HIDE_L = P['hide']; LEA_D, LEA, LEA_L = P['leather']; PAINT = P['paint']
HAIR_D, HAIR_L = P['hair']
IRON_D, IRON, IRON_L = rgb(48, 46, 52), rgb(120, 118, 124), rgb(226, 222, 214)
BONE_D, BONE, BONE_L = rgb(120, 92, 60), rgb(214, 196, 160), rgb(252, 246, 228)
WOOD_D, WOOD = rgb(54, 32, 20), rgb(138, 88, 52)
FUR_D, FUR = rgb(40, 28, 24), rgb(110, 84, 70)

# The Barbarian's own swatches, recoloured.
recolour(0, 0, SKIN_D, SKIN_L)                          # face and hands: tanned skin
recolour(1, 0, SKIN_D, SKIN_L * 0.96, 0.04)             # his shirt: now a bare chest
recolour(1, 1, SKIN_D, SKIN_L * 0.96, 0.04)             # his sleeves: bare arms
recolour(0, 1, HAIR_D, HAIR_L)                          # hair and beard: near black
recolour(0, 6, LEA_D, LEA, 0.06)                        # straps and bracers: red leather
recolour(0, 7, LEA_D * 0.6, LEA * 0.6, 0.06)            # the belt: darker leather
recolour(1, 7, LEA_D * 0.6, LEA * 0.7)
recolour(1, 2, FUR_D, FUR, 0.08)                        # the white fur trim: dark fur
recolour(2, 7, rgb(96, 64, 44), rgb(186, 140, 100))     # hand wraps: tan leather
for rc in [(0, 3), (1, 3)]: recolour(*rc, IRON_D, IRON_L)  # buckles, studs and the axe's fittings: iron
recolour(2, 2, rgb(110, 116, 126), rgb(246, 248, 250))  # the axe's blade: bright steel
recolour(1, 5, WOOD_D, WOOD)                            # its haft: dark wood

# New swatches for the new parts. The hide is a double swatch (u round the barrel: 0 the spine, 0.25 his left flank,
# 0.5 the belly, 0.75 his right; v from the chest (0) to the rump (1)).
S_HIDE, S_LEG, S_FEATHER, S_HOOF, S_LEATHER = (3, 2), (3, 4), (3, 5), (3, 6), (3, 7)
S_STUD, S_TUFT, S_BONE, S_BAND = (2, 4), (2, 5), (2, 6), (2, 0)
def tri(x): return np.abs((x % 1.0) - 0.5) * 2
def hide_fn(u, v):
    top = 0.5 + 0.5 * np.cos(2 * np.pi * u)                 # 1 on the spine, 0 on the belly
    col = mix(HIDE_D, HIDE, ss(0.1, 0.6, top)); col = mix(col, HIDE_L, ss(0.7, 1.0, top) * 0.55)
    col = col * (0.85 + 0.15 * ss(0.0, 0.2, v)) * blotch(SH, SW * 2, amt=0.06)[..., None]
    paint_m = np.zeros_like(u)
    for c in (0.25, 0.75):
        du = u - c
        ends = ss(0.14, 0.24, v) * (1 - ss(0.86, 0.94, v))
        zig = c + 0.045 * (tri(v * 6.5) - 0.5)               # a zigzag line along the flank
        paint_m = np.maximum(paint_m, (1 - ss(0.012, 0.022, np.abs(u - zig))) * ends)
        for k, vk in enumerate((0.3, 0.42, 0.54, 0.66, 0.78)):
            L = 0.09 - 0.012 * abs(k - 2)                    # ribs: strokes round the flank, curving back
            bend = vk + 0.25 * du * du * 4
            m = (1 - ss(0.012, 0.024, np.abs(v - bend))) * (1 - ss(L * 0.7, L, np.abs(du)))
            paint_m = np.maximum(paint_m, m)
    paint_m = paint_m * blotch(SH, SW * 2, cells=(16, 16), amt=0.2)[..., None].clip(0, 1)
    return mix(col, PAINT, np.clip(paint_m * 1.1, 0, 1))
paint(S_HIDE, hide_fn, w=2)
# The legs: u round the leg (0 its front), v down it (0 the top). The front catches the light, darker down to the
# fetlock, a sheen over the knee.
paint(S_LEG, lambda u, v: mix(HIDE_D, HIDE * 1.15, ss(0.1, 0.9, 0.5 + 0.5 * np.cos(2 * np.pi * u)))
      * (1 - 0.25 * ss(0.5, 1.0, v)) * blotch(SH, SW, amt=0.05)[..., None]
      + (HIDE_L - HIDE)[None, None] * 0.5 * (1 - ss(0.05, 0.12, np.abs(v - 0.55))) * ss(0.6, 1, 0.5 + 0.5 * np.cos(2 * np.pi * u)))
# The feathering: dark at the root, paling to the ends, in broad locks (a few wide streaks, nothing that shimmers).
def feather_fn(u, v):
    col = mix(HIDE_D * 1.2, P['feather'], ss(0.15, 1.0, v) * 0.8)
    locks = 0.5 + 0.5 * np.cos(2 * np.pi * u * 9)            # (in step with the locks' ridges in the mesh)
    fine = 0.5 + 0.5 * np.sin(2 * np.pi * u * 21 + v * 3)
    col = col * (0.55 + 0.45 * locks) * (0.9 + 0.1 * fine) + (P['feather'] * 0.35)[None, None] * ss(0.6, 1.0, locks) * ss(0.2, 0.9, v)
    return col
paint(S_FEATHER, feather_fn)
paint(S_HOOF, lambda u, v: mix(rgb(30, 24, 22), rgb(108, 90, 76), ss(0.0, 0.8, v)) * (0.85 + 0.15 * np.cos(2 * np.pi * u)))
# Red leather plates: a gradient top to bottom, the edges in shadow, a light rim along the top, stitching near the rim.
def leather_fn(u, v):
    col = mix(LEA_D, LEA, ss(0.0, 0.7, v)); col = mix(col, LEA_L, ss(0.8, 0.96, v) * 0.6)
    col = col * (1 - 0.35 * ss(0.8, 1.0, np.abs(u - 0.5) * 2)) * (1 - 0.4 * (1 - ss(0.0, 0.12, v)))
    stitch = (np.abs(v - 0.86) < 0.012) * (((u * 18) % 1) < 0.5)
    col = col * (1 - 0.45 * stitch)
    return col * blotch(SH, SW, amt=0.07)[..., None]
paint(S_LEATHER, leather_fn)
paint(S_BAND, lambda u, v: mix(LEA_D, LEA, ss(0.0, 0.6, v)) * (1 - 0.4 * (1 - ss(0.0, 0.2, v)) - 0.35 * ss(0.8, 1.0, v))
      * (1 - 0.4 * ((np.abs(v - 0.2) < 0.015) | (np.abs(v - 0.8) < 0.015)) * (((u * 24) % 1) < 0.5)) * blotch(SH, SW, amt=0.07)[..., None])
paint(S_STUD, lambda u, v: mix(IRON_D, IRON_L, ss(0.1, 0.95, v)) + 0.25 * (1 - ss(0.0, 0.12, np.hypot(u - 0.35, v - 0.8))))
paint(S_TUFT, lambda u, v: mix(HAIR_D, HAIR_L, ss(0.2, 1.0, v) * 0.7) * (0.75 + 0.25 * (0.5 + 0.5 * np.sin(2 * np.pi * u * 6))))
paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0.0, 0.45, v)) + (BONE_L - BONE)[None, None] * ss(0.6, 1.0, v) * 0.8)

img = bpy.data.images.new(f'{NAME}_texture', W_, H_)
img.pixels[:] = px.ravel()
img.filepath_raw = f'{OUT}/{NAME}_texture.png'; img.file_format = 'PNG'; img.save()
mat = bpy.data.materials['barbarian_texture']; mat.name = 'centaur'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
img.pack()

# Faces moved onto other swatches by the bone they hang from: the wrists' wraps red leather (as the bracers).
def move_faces(ob, pick):
    me = ob.data; uv = me.uv_layers.active.data
    names = {g.index: g.name for g in ob.vertex_groups}
    for p in me.polygons:
        tot = {}
        for vi in p.vertices:
            for g in me.vertices[vi].groups: tot[names[g.group]] = tot.get(names[g.group], 0) + g.weight
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        to = pick(max(tot, key=tot.get), (r, c), p) if tot else None
        if not to: continue
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4

# ---- The horse's bones ----
# Joints, in the rest pose (Z up, facing -Y; +X his left). Each leg: top (in the body), knee / hock, fetlock, the
# hoof's sole. The forelegs' knees a little forward, the hind hocks back, so the IK bends them the right way.
LEGS = {
    'fl': [V(0.21, -0.06, 0.98), V(0.21, -0.1, 0.42), V(0.21, -0.07, 0.17), V(0.21, -0.1, 0.0)],
    'hl': [V(0.22, 1.1, 1.02), V(0.22, 1.24, 0.5), V(0.22, 1.14, 0.17), V(0.22, 1.12, 0.0)],
}
for k in ('fl', 'hl'): LEGS[k.replace('l', 'r', 1) if False else k[0] + 'r'] = [V(-p.x, p.y, p.z) for p in LEGS[k]]
TAILJ = [V(0, 1.38, 1.2), V(0, 1.54, 1.38), V(0, 1.66, 1.54)]
BARREL = (V(0, 0.55, 1.0), V(0, 0.95, 1.0))
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
b = eb.new('barrel'); b.head, b.tail = BARREL; b.parent = eb['root']; b.roll = 0
eb['hips'].use_connect = False; eb['hips'].parent = b
for k, J in LEGS.items():
    prev = eb['barrel']
    for i in range(3):
        nb = eb.new(f'leg_{k}_{i}'); nb.head, nb.tail = J[i], J[i + 1]; nb.parent = prev; nb.use_connect = False
        nb.align_roll(V(0, -1, 0)); prev = nb
prev = eb['barrel']
for i in range(2):
    nb = eb.new(f'tail_{i}'); nb.head, nb.tail = TAILJ[i], TAILJ[i + 1]; nb.parent = prev; nb.align_roll(V(0, 0, 1)); prev = nb
bpy.ops.object.mode_set(mode='OBJECT')

# ---- New parts, in the rest pose ----
def swatch_uv(sw, u, v, w=1):
    r, c = sw
    return ((c + 0.04 + (w - 0.08) * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

class Part:
    def __init__(self, name):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
    def add(self, verts, faces, uvs, w):
        base = len(self.verts)
        self.verts += [Vector(p) for p in verts]
        self.faces += [tuple(base + i for i in f) for f in faces]
        self.uvs += uvs
        self.weights += w if isinstance(w, list) else [w] * len(verts)
    def build(self, mirror=False, smooth=False):
        me = bpy.data.meshes.new(self.name)
        vs = [Vector((-p.x, p.y, p.z)) if mirror else p for p in self.verts]
        fs = [tuple(reversed(f)) for f in self.faces] if mirror else self.faces
        uvs = [list(reversed(u)) for u in self.uvs] if mirror else self.uvs
        me.from_pydata([tuple(v) for v in vs], [], fs)
        uvl = me.uv_layers.new(name='UVMap')
        for p, fu in zip(me.polygons, uvs):
            for k, idx in enumerate(p.loop_indices): uvl.data[idx].uv = fu[k]
        me.materials.append(mat)
        name = self.name[:-2] + '_R' if mirror else self.name
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.parent = rig
        for vi, w in enumerate(self.weights):
            for bn, x in w.items():
                if mirror: bn = bn.replace('.l', '.r').replace('_fl_', '_fr_').replace('_hl_', '_hr_')
                g = ob.vertex_groups.get(bn) or ob.vertex_groups.new(name=bn)
                g.add([vi], x, 'REPLACE')
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        return ob

def frame_of(T, hint):
    T = T.normalized(); A = hint - T * hint.dot(T)
    if A.length < 1e-5: A = V(1, 0, 0) - T * T.x
    A.normalize(); return A, T.cross(A)

def loft(part, sw, pts, radii, weights, hint, sides=12, v0=0.0, v1=1.0, cap0=True, cap1=True, w=1, wobble=None):
    """Rings round a line of points: radii (r along the hint, r across), u round from the hint side, v down the line."""
    verts, faces, fuv, wts, rings = [], [], [], [], []
    n = len(pts)
    for i in range(n):
        T = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]
        A, B = frame_of(T, hint)
        ra, rb = radii[i]; ring = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            f = wobble(i, k) if wobble else 1.0
            verts.append(pts[i] + (A * math.cos(a) * ra + B * math.sin(a) * rb) * f); ring.append(len(verts) - 1); wts.append(weights[i])
        rings.append(ring)
    for i in range(n - 1):
        va, vb = v0 + (v1 - v0) * i / (n - 1), v0 + (v1 - v0) * (i + 1) / (n - 1)
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((rings[i][k], rings[i][k2], rings[i + 1][k2], rings[i + 1][k]))
            fuv.append([swatch_uv(sw, k / sides, va, w), swatch_uv(sw, (k + 1) / sides, va, w), swatch_uv(sw, (k + 1) / sides, vb, w), swatch_uv(sw, k / sides, vb, w)])
    for ok, ring, vv, rev in ((cap0, rings[0], v0, True), (cap1, rings[-1], v1, False)):
        if not ok: continue
        c = sum((verts[x] for x in ring), Vector()) / sides
        verts.append(c); wts.append(weights[0] if rev else weights[-1]); ci = len(verts) - 1
        for k in range(sides):
            f = (ring[k], ring[(k + 1) % sides], ci)
            faces.append(tuple(reversed(f)) if rev else f); fuv.append([swatch_uv(sw, 0.5, vv, w)] * 3)
    part.add(verts, faces, fuv, wts)

def ball(part, sw, c, r, bones, rings=4, sides=8):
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

def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A thick blade or plate (a spike, a pauldron's plate), narrowing to a point; `bend` curves it."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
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

def catmull(pts, n_per):
    out = []
    Pp = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = Pp[i], Pp[i + 1], Pp[i + 2], Pp[i + 3]
        for k in range(n_per if i < len(pts) - 2 else n_per + 1):
            t = k / n_per
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t * t * t))
    return out

BB = {'barrel': 1.0}
# The barrel: a loft from the chest to the rump. Each ring: (y, centre z, half-width, half-height).
RINGS = [(-0.36, 1.02, 0.12, 0.14), (-0.31, 1.02, 0.25, 0.28), (-0.2, 1.02, 0.32, 0.35), (-0.02, 1.03, 0.35, 0.37),
         (0.25, 1.01, 0.36, 0.35), (0.6, 1.0, 0.35, 0.33), (0.92, 1.03, 0.35, 0.33), (1.18, 1.06, 0.33, 0.31),
         (1.36, 1.08, 0.26, 0.26), (1.48, 1.09, 0.14, 0.15), (1.52, 1.09, 0.02, 0.03)]
pts = [V(0, y, z) for y, z, _, _ in RINGS]
barrel = Part('Centaur_Barrel')
# (round from the spine: the hint is up, so u = 0 on the spine, then round over his left flank (+X) to the belly)
loft(barrel, S_HIDE, pts, [(rz, rx) for _, _, rx, rz in RINGS], [BB] * len(RINGS), V(0, 0, 1), sides=18, w=2)
barrel.build(smooth=True)
# (the loft's u runs from the hint (up) towards B = T x A = Y x Z = +X: his left flank at 0.25, as painted)

# The legs: a loft down each leg's joints, thick muscle at the top tapering to a slim cannon, a knobbly knee and fetlock.
def leg_line(J, front):
    """Points and radii (front-back, side) down the leg, each with its bone weights."""
    top, knee, fet, sole = J
    up_mid = top.lerp(knee, 0.4)
    if front:
        prof = [(top + V(0, 0, 0.12), 0.17, 0.15, 0), (top, 0.16, 0.14, 0), (up_mid, 0.14, 0.12, 0), (knee + V(0, 0, 0.08), 0.125, 0.11, 0),
                (knee, 0.105, 0.1, 0.5), (knee.lerp(fet, 0.5), 0.078, 0.072, 1), (fet, 0.08, 0.075, 1.5), (fet.lerp(sole, 0.6), 0.075, 0.07, 2)]
    else:
        prof = [(top + V(0, -0.02, 0.12), 0.22, 0.17, 0), (top, 0.21, 0.16, 0), (up_mid + V(0, 0.02, 0), 0.16, 0.12, 0), (knee + V(0, -0.02, 0.08), 0.13, 0.11, 0),
                (knee, 0.11, 0.095, 0.5), (knee.lerp(fet, 0.5), 0.078, 0.072, 1), (fet, 0.08, 0.075, 1.5), (fet.lerp(sole, 0.6), 0.075, 0.07, 2)]
    return prof
def leg_weight(k, s):
    if s == 0: return {f'leg_{k}_0': 1.0}
    if s == 0.5: return {f'leg_{k}_0': 0.5, f'leg_{k}_1': 0.5}
    if s == 1: return {f'leg_{k}_1': 1.0}
    if s == 1.5: return {f'leg_{k}_1': 0.5, f'leg_{k}_2': 0.5}
    return {f'leg_{k}_2': 1.0}
for k, front in (('fl', True), ('hl', False)):
    J = LEGS[k]
    prof = leg_line(J, front)
    leg = Part(f'Centaur_Leg_{k.upper()}'[:-1] + 'L' if False else f'Centaur_Leg{k[0].upper()}_L')
    loft(leg, S_LEG, [p for p, *_ in prof], [(a, b) for _, a, b, _ in prof], [leg_weight(k, s) for *_, s in prof], V(0, -1, 0), sides=10, cap0=True, cap1=True)
    # The feathering: a bell of shaggy hair from above the fetlock flaring out over the hoof, longer behind, its hem in
    # locks (every other point of the hem lower and further out).
    top_c, sole = J[2] + V(0, 0, 0.16), J[3]
    NF, LOBES = 36, 9
    rows = [(0.0, 0.075), (0.3, 0.112), (0.6, 0.142), (0.85, 0.152), (1.0, 0.138)]
    fv, ff, fuv, fw = [], [], [], []
    for ri, (s, r) in enumerate(rows):
        for j in range(NF):
            a = 2 * math.pi * j / NF
            back = 0.5 - 0.5 * math.cos(a)               # 0 at the front, 1 behind
            rr = r * (1 + 0.25 * back * s) * (1 + (0.04 + 0.06 * s) * math.cos(a * LOBES))
            dz = 0
            if ri == len(rows) - 1: dz = -0.012 * math.cos(a * LOBES)
            c = top_c.lerp(sole + V(0, 0.03 * back, 0.035), s)
            fv.append(c + V(math.sin(a) * rr, -math.cos(a) * rr + 0.04 * back * s, dz)); fw.append(leg_weight(k, 2 if s > 0.2 else 1.5))
    for ri in range(len(rows) - 1):
        for j in range(NF):
            j2 = (j + 1) % NF
            ff.append((ri * NF + j, ri * NF + j2, (ri + 1) * NF + j2, (ri + 1) * NF + j))
            v_a, v_b = rows[ri][0], rows[ri + 1][0]
            fuv.append([swatch_uv(S_FEATHER, j / NF, v_a), swatch_uv(S_FEATHER, (j + 1) / NF, v_a), swatch_uv(S_FEATHER, (j + 1) / NF, v_b), swatch_uv(S_FEATHER, j / NF, v_b)])
    # (the underside: the hem turned in to the hoof, so it's solid from below)
    last = (len(rows) - 1) * NF
    for j in range(NF):
        fv.append(sole + V(math.sin(2 * math.pi * j / NF) * 0.1, -math.cos(2 * math.pi * j / NF) * 0.1 + 0.02, 0.05)); fw.append(leg_weight(k, 2))
    inner = len(fv) - NF
    for j in range(NF):
        j2 = (j + 1) % NF
        ff.append((last + j, last + j2, inner + j2, inner + j)); fuv.append([swatch_uv(S_FEATHER, 0.5, 0.98)] * 4)
    leg.add(fv, ff, fuv, fw)
    # The hoof, just showing under the hem.
    loft(leg, S_HOOF, [sole + V(0, 0.02, 0.07), sole + V(0, 0.015, 0.0)], [(0.115, 0.11), (0.125, 0.12)], [leg_weight(k, 2)] * 2, V(0, -1, 0), sides=10)
    # Red leather greaves: two overlapping cuffs round the upper leg, studs down their fronts, and a cuff at the knee.
    top, knee = J[0], J[1]
    for a0, a1, grow in ((0.5, 0.75, 0.9), (0.7, 0.95, 0.82)):
        p0, p1 = top.lerp(knee, a0), top.lerp(knee, a1)
        r0 = (0.15 if front else 0.19) * (1 - 0.25 * a0) * grow + 0.03
        r1 = (0.15 if front else 0.19) * (1 - 0.3 * a1) * grow + 0.025
        loft(leg, S_LEATHER, [p0 + V(0, 0, 0.02), p0, p1], [(r0 * 0.96, r0 * 0.86), (r0, r0 * 0.9), (r1, r1 * 0.88)], [leg_weight(k, 0)] * 3, V(0, -1, 0), sides=10)
        for zf in (0.3, 0.7):
            c = p0.lerp(p1, zf); rr = r0 + (r1 - r0) * zf
            ball(leg, S_STUD, c + V(0, -rr * 0.98, 0), 0.03, leg_weight(k, 0), rings=3, sides=6)
            ball(leg, S_STUD, c + V(rr * 0.9 * (1 if k[1] == 'l' else -1), -rr * 0.3, 0), 0.028, leg_weight(k, 0), rings=3, sides=6)
    leg.build(smooth=True); leg.build(mirror=True, smooth=True)

# The tail: a short dock standing up and back off the rump, ending in a dark tuft.
tail = Part('Centaur_Tail')
loft(tail, S_HIDE, [TAILJ[0] + V(0, -0.06, -0.04), TAILJ[0], TAILJ[0].lerp(TAILJ[1], 0.6), TAILJ[1]], [(0.07, 0.06), (0.06, 0.055), (0.045, 0.04), (0.04, 0.035)],
     [BB, {'tail_0': 1.0}, {'tail_0': 1.0}, {'tail_0': 0.5, 'tail_1': 0.5}], V(0, -1, 0), sides=8, v0=0.02, v1=0.06, w=2)
D = (TAILJ[2] - TAILJ[1]).normalized()
tuft_pts = [TAILJ[1] - D * 0.02, TAILJ[1] + D * 0.06, TAILJ[1] + D * 0.2, TAILJ[1] + D * 0.36 + V(0, 0.04, -0.06), TAILJ[1] + D * 0.46 + V(0, 0.1, -0.14)]
loft(tail, S_TUFT, tuft_pts, [(0.045, 0.04), (0.1, 0.085), (0.12, 0.1), (0.08, 0.07), (0.0, 0.0)], [{'tail_1': 1.0}] * 5, V(0, -1, 0), sides=10,
     wobble=lambda i, k: (1.18 if k % 2 == 0 else 0.86) if 1 <= i <= 3 else 1.0, cap1=False)
tail.build(smooth=True)

# The band where man meets horse: a thick studded red leather band round the top of the chest, over the join.
band = Part('Centaur_Band')
BAND_Z, BAND_Y = 1.4, -0.04
ring_pts = []
NBND = 20
bv, bf, buv = [], [], []
for j in range(NBND):
    a = 2 * math.pi * j / NBND
    for lvl, (dz, out) in enumerate([(-0.09, 0.0), (-0.07, 0.035), (0.05, 0.035), (0.08, 0.0)]):
        rx, ry = 0.27 + out, 0.25 + out
        bv.append(V(math.sin(a) * rx, BAND_Y - math.cos(a) * ry, BAND_Z + dz))
for j in range(NBND):
    j2 = (j + 1) % NBND
    for lvl in range(3):
        bf.append((j * 4 + lvl, j2 * 4 + lvl, j2 * 4 + lvl + 1, j * 4 + lvl + 1))
        buv.append([swatch_uv(S_BAND, j / NBND, lvl / 3), swatch_uv(S_BAND, (j + 1) / NBND, lvl / 3), swatch_uv(S_BAND, (j + 1) / NBND, (lvl + 1) / 3), swatch_uv(S_BAND, j / NBND, (lvl + 1) / 3)])
band.add(bv, bf, buv, BB)
for j in range(0, NBND, 2):
    a = 2 * math.pi * j / NBND
    ball(band, S_STUD, (math.sin(a) * 0.31, BAND_Y - math.cos(a) * 0.29, BAND_Z - 0.01), 0.035, BB, rings=3, sides=6)
band.build()

# ---- The man's armour and head ----
ARM_Z = 1.107 + LIFT
paul = Part('Centaur_Pauldron_L')
UB = {'upperarm.l': 1.0}
for layer, (z, L, w_, n) in enumerate([(ARM_Z + 0.25, 0.5, 0.26, 6), (ARM_Z + 0.17, 0.44, 0.24, 5)]):
    for k in range(n):
        a = math.radians(-70 + 140 * k / (n - 1))
        Dd = V(1.0, 0.9 * math.sin(a), -0.32 - 0.06 * layer + 0.1 * math.cos(a))
        blade_geo(paul, S_LEATHER, (0.26 + 0.05 * layer, 0.0, z), Dd, V(0, math.cos(a), -0.1 * math.sin(a)), L - 0.08 * abs(math.sin(a)), w_, t=0.07,
                  bones=UB, bend=V(0, 0, -0.14), profile=(0.6, 0.95, 1.0, 0.95, 0.2))
ball(paul, S_STUD, (0.42, 0.0, ARM_Z + 0.2), 0.05, UB, rings=4, sides=8)
blade_geo(paul, S_BONE, (0.4, 0.0, ARM_Z + 0.22), V(0.35, 0, 1), V(0, 1, 0), 0.32, 0.12, t=0.12, bones=UB, bend=V(0.06, 0, 0))
paul.build(); paul.build(mirror=True)

# The head: its size and crown measured from the Barbarian's head mesh (before the shared head reshapes it all).
headm = bpy.data.objects['Centaur_Head']
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
zmin, zmax = min(p.z for p in hv), max(p.z for p in hv)
HB = {'head': 1.0}
crown = max(hv, key=lambda p: p.z - abs(p.x) * 2 - abs(p.y) * 0.5)
# Bald: the hair on the crown and back of the head painted as skin (the beard and brows kept).
neck_z = rig.data.bones['head'].head_local.z
def bald(bone, rc, p):
    if rc != (0, 1): return None
    c = sum((headm.data.vertices[i].co for i in p.vertices), Vector()) / len(p.vertices)
    return (0, 0) if c.z > zmin + 0.62 * (zmax - zmin) else None
move_faces(headm, bald)
# The topknot: a thick black lock rising from the crown, bound in a red cord, and sweeping back and down.
tk = Part('Centaur_Topknot')
c0 = V(0, crown.y + 0.08, zmax - 0.04)
knot = [c0, c0 + V(0, 0.03, 0.12), c0 + V(0, 0.1, 0.24), c0 + V(0, 0.26, 0.24), c0 + V(0, 0.4, 0.08), c0 + V(0, 0.46, -0.16)]
loft(tk, S_TUFT, catmull(knot, 3), [(r, r) for r in np.interp(np.linspace(0, 1, 16), [0, 0.2, 0.5, 1], [0.1, 0.085, 0.1, 0.0])], [HB] * 16, V(0, -1, 0), sides=8, cap1=False)
loft(tk, S_LEATHER, [c0 + V(0, 0.03, 0.1), c0 + V(0, 0.045, 0.16)], [(0.1, 0.1), (0.1, 0.1)], [HB] * 2, V(0, -1, 0), sides=8)
tk.build(smooth=True)
# The thorn band: a cord round the brow with bone spikes standing out of it, the longest over the forehead.
thorn = Part('Centaur_Thorns')
bz = zmin + 0.7 * (zmax - zmin)
near = [p for p in hv if abs(p.z - bz) < 0.04]
cx = sum(p.x for p in near) / len(near); cy = sum(p.y for p in near) / len(near)
def rad_at(a):
    d = V(math.sin(a), -math.cos(a), 0)
    return max([(p - V(cx, cy, p.z)).dot(d) for p in near if (p - V(cx, cy, p.z)).normalized().dot(d) > 0.8] or [0.3]) + 0.025
NT = 16
cord = [V(cx + math.sin(2 * math.pi * j / NT) * rad_at(2 * math.pi * j / NT), cy - math.cos(2 * math.pi * j / NT) * rad_at(2 * math.pi * j / NT), bz) for j in range(NT)]
cv, cf, cuv = [], [], []
for j, p in enumerate(cord):
    out = (p - V(cx, cy, bz)).normalized()
    cv += [p + V(0, 0, -0.035), p + out * 0.035, p + V(0, 0, 0.035)]
for j in range(NT):
    j2 = (j + 1) % NT
    for l in range(2):
        cf.append((j * 3 + l, j2 * 3 + l, j2 * 3 + l + 1, j * 3 + l + 1)); cuv.append([swatch_uv(S_BAND, 0.3, 0.4)] * 4)
thorn.add(cv, cf, cuv, HB)
for j in range(NT):
    a = 2 * math.pi * j / NT
    fwd = math.cos(a)                           # 1 at the forehead
    if fwd < -0.5: continue
    p = cord[j]; out = (p - V(cx, cy, bz)).normalized()
    L = 0.1 + 0.1 * max(0, fwd)
    blade_geo(thorn, S_BONE, tuple(p + out * 0.02), out * 0.6 + V(0, 0, 1), out.cross(V(0, 0, 1)), L, 0.06, t=0.06, bones=HB, bend=out * 0.05)
thorn.build()

# Ears: the Barbarian's own are kept (the shared head shrinks them).

# ---- The horse's motion, keyed into the clips the game plays ----
rig.data.pose_position = 'POSE'
rig.animation_data_create()
REST = {b.name: b.matrix_local.copy() for b in rig.data.bones}
def basis(name, M, Mp):
    """The pose-bone basis that puts bone `name` at armature-space matrix M, its parent posed at Mp."""
    bn = rig.data.bones[name]
    Rb, Rp = REST[name], REST[bn.parent.name]
    return (Rp.inverted() @ Rb).inverted() @ Mp.inverted() @ M
def aim(name, head, d):
    """Armature-space matrix for bone `name` with its head at `head`, pointing along d (least twist from rest)."""
    R3 = REST[name].to_3x3(); y = R3.col[1].normalized()
    q = y.rotation_difference(d.normalized())
    return Matrix.Translation(head) @ (q.to_matrix() @ R3).to_4x4()
LEN = {k: [(J[i + 1] - J[i]).length for i in range(3)] for k, J in LEGS.items()}
PIV_HIND = V(0, 1.1, 1.0)
def barrel_M(off=V(0, 0, 0), pitch=0.0, roll=0.0, yaw=0.0, pivot=V(0, 0.5, 1.0)):
    """pitch > 0: nose up (degrees); roll > 0: rolls onto his right side."""
    R = Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(roll), 4, 'Y') @ Matrix.Rotation(math.radians(-pitch), 4, 'X')
    return Matrix.Translation(off) @ Matrix.Translation(pivot) @ R @ Matrix.Translation(-pivot) @ REST['barrel']
def solve_leg(k, Mb, sole, curl=0.0):
    """Leg k's three bones for the barrel at Mb and the hoof's sole at `sole`; curl (radians) flicks the hoof back."""
    J = LEGS[k]; L0, L1, L2 = LEN[k]; front = k[0] == 'f'
    top = (Mb @ REST['barrel'].inverted()) @ J[0]
    d2 = (J[3] - J[2]).normalized()
    d2 = Matrix.Rotation(curl, 3, 'X') @ d2       # (about X: a positive curl swings the sole back, +Y)
    fet = sole - d2 * L2
    d = fet - top; dist = min(d.length, (L0 + L1) * 0.995); dn = d.normalized()
    hint = V(0, -1, 0) if front else V(0, 1, 0)
    perp = hint - dn * hint.dot(dn); perp.normalize()
    ca = max(-1, min(1, (L0 * L0 + dist * dist - L1 * L1) / (2 * L0 * dist)))
    knee = top + dn * (L0 * ca) + perp * (L0 * math.sqrt(1 - ca * ca))
    fet = top + dn * dist
    M0 = aim(f'leg_{k}_0', top, knee - top); M1 = aim(f'leg_{k}_1', knee, fet - knee); M2 = aim(f'leg_{k}_2', fet, d2)
    return M0, M1, M2
SOLE = {k: J[3].copy() for k, J in LEGS.items()}
def key_pose(fr, Mb, soles, curls=None, tail=(0.0, 0.0)):
    curls = curls or {}
    pb = rig.pose.bones['barrel']
    Bm = basis('barrel', Mb, REST['root'])
    loc, rot, _ = Bm.decompose()
    pb.location = loc; pb.rotation_quaternion = rot
    pb.keyframe_insert('location', frame=fr); pb.keyframe_insert('rotation_quaternion', frame=fr)
    for k in LEGS:
        Ms = solve_leg(k, Mb, soles[k], curls.get(k, 0.0))
        par = Mb
        for i in range(3):
            n = f'leg_{k}_{i}'; Bi = basis(n, Ms[i], par)
            l, r, _ = Bi.decompose()
            p = rig.pose.bones[n]; p.location = l; p.rotation_quaternion = r
            p.keyframe_insert('location', frame=fr); p.keyframe_insert('rotation_quaternion', frame=fr)
            par = Ms[i]
    sway, lift_ = tail
    for i in range(2):
        p = rig.pose.bones[f'tail_{i}']
        R3 = REST[f'tail_{i}'].to_3x3()
        q = Matrix.Rotation(sway * (1 + i), 3, 'Z') @ Matrix.Rotation(-lift_ * (1 + 0.5 * i), 3, 'X')
        p.rotation_quaternion = (R3.inverted() @ q @ R3).to_quaternion()
        p.keyframe_insert('rotation_quaternion', frame=fr)
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'

def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
TAU = math.pi * 2
def key_clip(clip, fn):
    act = bpy.data.actions[clip]
    rig.animation_data.action = act
    if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
    f0, f1 = act.frame_range
    n = max(8, int(round(f1 - f0)))
    for i in range(n + 1):
        t = i / n; fn(f0 + (f1 - f0) * t, t)

def idle(fr, t):
    b = math.sin(TAU * t)
    Mb = barrel_M(V(0, 0, 0.012 * b), pitch=0.6 * math.sin(TAU * t + 1), roll=0.8 * math.sin(TAU * t))
    key_pose(fr, Mb, SOLE, tail=(0.18 * math.sin(TAU * t), 0.05 * b))
key_clip('Idle', idle)

def run(fr, t):
    # A trot: the diagonal pairs (near fore with off hind) step together; the body bobs twice a cycle.
    STRIDE, DUTY = 0.62, 0.55
    Mb = barrel_M(V(0, 0, 0.05 + 0.035 * math.cos(2 * TAU * t)), pitch=2.0 * math.sin(TAU * t * 2 + 0.6), roll=1.5 * math.sin(TAU * t))
    soles, curls = {}, {}
    for k, ph in (('fl', 0.0), ('hr', 0.0), ('fr', 0.5), ('hl', 0.5)):
        p = (t + ph) % 1.0; s0 = SOLE[k]
        if p < DUTY:
            f = p / DUTY; soles[k] = s0 + V(0, -STRIDE / 2 + STRIDE * f, 0); curls[k] = 0.0
        else:
            f = (p - DUTY) / (1 - DUTY)
            h = (0.24 if k[0] == 'f' else 0.17) * math.sin(math.pi * f)
            soles[k] = s0 + V(0, STRIDE / 2 - STRIDE * sm(f), h); curls[k] = math.radians(70 if k[0] == 'f' else 40) * math.sin(math.pi * f)
    key_pose(fr, Mb, soles, curls, tail=(0.12 * math.sin(TAU * t), 0.35 + 0.1 * math.sin(2 * TAU * t)))
key_clip('Running_A', run)

def chop(fr, t):
    # Rears on the hind legs as the axe goes back, and stamps down as it lands (the clip's impact is about halfway).
    rear = sm(t / 0.3) * (1 - sm((t - 0.32) / 0.18))
    stomp = math.sin(math.pi * max(0.0, min(1.0, (t - 0.48) / 0.2)))
    Mb = barrel_M(V(0, -0.06 * rear + 0.03 * stomp, -0.04 * stomp), pitch=15 * rear - 2.5 * stomp, pivot=PIV_HIND)
    soles, curls = dict(SOLE), {}
    for k in ('fl', 'fr'):
        moved = (Mb @ REST['barrel'].inverted()) @ SOLE[k]
        soles[k] = V(moved.x, moved.y + 0.12 * rear, max(0.0, moved.z - 0.08 * rear) + (0.06 * rear if k == 'fl' else 0.0))
        curls[k] = math.radians(85) * rear
    key_pose(fr, Mb, soles, curls, tail=(0.1 * math.sin(TAU * t), 0.3 * rear))
key_clip('1H_Melee_Attack_Chop', chop)

def hit(fr, t):
    e = sm(t / 0.25) * (1 - sm((t - 0.25) / 0.75))
    Mb = barrel_M(V(0, 0.08 * e, 0.03 * e), pitch=5 * e, roll=-2 * e)
    key_pose(fr, Mb, SOLE, tail=(-0.3 * e, 0.4 * e))
key_clip('Hit_A', hit)

def death(fr, t):
    # The legs give way: the body sinks to the ground and rolls onto his right side, the forelegs folding under.
    e = sm(t / 0.85)
    Mb = barrel_M(V(-0.12 * e, 0.0, -0.62 * e), pitch=-5 * e, roll=22 * e, pivot=V(0, 0.55, 0.7))
    soles = {}
    for k, s0 in SOLE.items():
        dy = 0.32 if k[0] == 'f' else -0.22
        dx = -0.12 if k[1] == 'r' else -0.02
        soles[k] = s0 + V(dx * e, dy * e, 0.05 * e)
    key_pose(fr, Mb, soles, {k: math.radians(40) * e for k in SOLE}, tail=(0.2 * e, -0.3 * e))
key_clip('Death_A', death)

# The man's own hip motion damped (it rides on the barrel now), most of all in the death (the body falls, he slumps).
for clip, keep_loc, keep_rot in (('Idle', 0.5, 1.0), ('Running_A', 0.2, 0.6), ('1H_Melee_Attack_Chop', 0.3, 1.0), ('Hit_A', 0.4, 1.0), ('Death_A', 0.0, 0.35)):
    act = bpy.data.actions[clip]
    fcs = act.layers[0].strips[0].channelbags[0].fcurves
    for fc in fcs:
        if fc.data_path == 'pose.bones["hips"].location':
            for kp in fc.keyframe_points:
                for attr in ('co', 'handle_left', 'handle_right'):
                    v = getattr(kp, attr); v.y *= keep_loc
    rq = [fc for fc in fcs if fc.data_path == 'pose.bones["hips"].rotation_quaternion']
    if len(rq) == 4 and keep_rot < 1:
        rq.sort(key=lambda f: f.array_index)
        for j in range(len(rq[0].keyframe_points)):
            q = Quaternion([rq[i].keyframe_points[j].co.y for i in range(4)])
            q2 = Quaternion().slerp(q, keep_rot)
            for i in range(4):
                kp = rq[i].keyframe_points[j]; d = q2[i] - kp.co.y
                kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Centaur') and not o.hide_render]
for o in meshes:
    if o.name.startswith(('Centaur_Pauldron', 'Centaur_Thorns', 'Centaur_Band')):
        for p in o.data.polygons: p.use_smooth = False
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
print('CENTAUR triangles', tris)

# The shared slim body and head (scripts/blender/body.py, head.py), as every humanoid's: the man's torso and arms (the
# horse, on its own bones, is left as it is), then his face.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body
from head import ground_head
slim_body(rig, meshes)
ground_head(rig, meshes)
rig.data.pose_position = 'POSE'

bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/{NAME}.blend')
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True)
for o in meshes: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/{NAME}.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_image_format='AUTO')
print('CENTAUR exported', f'{OUT}/{NAME}.glb', os.path.getsize(f'{OUT}/{NAME}.glb'))
