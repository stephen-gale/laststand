# Builds the Starfallen ghosts (the game's own take on Classic WoW's Highborne apparitions and spectres, the hooded
# elven ghosts that haunt Dire Maul's halls and Darkshore's and Azshara's ruins) in Blender, headless, on KayKit's
# hooded Rogue: her rig, hooded head, body, arms and cloak, and every one of the Adventurers' animations, kept; her
# legs, crossbows, knives and throwable set aside (a ghost has no legs: the body runs down into a wisp of a tail).
# The shared slim body (scripts/blender/body.py), arms stretched long and thin, the shared head (head.py), then:
#
#   apparition  Starfallen Apparition (type 'apparition'): spectral teal-cyan. A deep peaked hood with a shadowed face
#               and two glowing eyes; a gaunt body in a robe hanging in long tattered shreds; long thin arms in ragged
#               sleeves ending in long hooked claws; below the waist a tail of mist narrowing to three glowing bands
#               (the bindings that hold it) and flaring out in tattered wisps at the ground. Rakes with both claws.
#   spectre     Starfallen Spectre (type 'spectre'): the same ghost in violet, after Dire Maul's spectres. Hurls shadow.
#
# Both: one atlas (the Rogue's, repainted in streaks of mist), its material named `<name>_ghost` (the game draws it
# a little see-through: makeFigure in src/ui/models.ts), and glow materials for the eyes and the bands.
# (Reference brief: mobs/apparition/reference-brief.md on the models branch.)
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module)
#   python scripts/blender/apparition.py <KayKit Adventurers dir> <out dir> apparition|spectre
#
# Writes <out>/<name>.glb (every clip), <out>/<name>.blend and <out>/<name>_texture.png.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body
from nelfkit import V, rgb, ss, load, set_aside, Atlas, Part, blade, tube, glow_material, export, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT, NAME = args[0], args[1], args[2]
assert NAME in ('apparition', 'spectre')
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Rogue_Hooded.glb'
P = 'Ghost'

rig = load(SRC, f'{P}_Rig')
set_aside(['1H_Crossbow', '2H_Crossbow', 'Knife', 'Knife_Offhand', 'Throwable', 'Icosphere', 'Rogue_LegLeft', 'Rogue_LegRight', 'Rogue_Cape'])
for a, b in [('Rogue_Head_Hooded', 'Head'), ('Rogue_Body', 'Body'), ('Rogue_ArmLeft', 'ArmLeft'), ('Rogue_ArmRight', 'ArmRight')]:
    bpy.data.objects[a].name = f'{P}_{b}'
BASE = [bpy.data.objects[f'{P}_{a}'] for a in ['Head', 'Body', 'ArmLeft', 'ArmRight']]
slim_body(rig, BASE)

# ---- Tall and gaunt: the body lifted RISE off the ground (the tail fills the gap), the spine drawn out, the head
# smaller in its hood, the arms long and thin (as the troll's: the pose baked into the rest pose; the clips key every
# bone relative to its rest, so they play on the new proportions) ----
RISE = 0.5
def apply_pose(objs):
    bpy.context.view_layer.update()
    for ob in objs:
        with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
            bpy.ops.object.modifier_apply(modifier='Armature')
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='POSE')
    bpy.ops.pose.select_all(action='SELECT')
    bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objs: ob.modifiers.new('Armature', 'ARMATURE').object = rig
    for pb in rig.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'POSE'
STRETCH = {'upperarm': (0.9, 1.18, 0.9), 'lowerarm': (0.85, 1.32, 0.85), 'wrist': (1, 1, 1), 'hand': (1.25, 1.35, 1.25), 'handslot': (1, 1, 1)}
from mathutils import Matrix
R = rig.matrix_world
hb = rig.pose.bones['hips']; hb.matrix = R.inverted() @ Matrix.Translation((0, 0, RISE)) @ R @ hb.matrix
bpy.context.view_layer.update()
for n, sc in (('spine', (1, 1.14, 1)), ('head', (0.74, 0.74, 0.74))):
    for ch in rig.data.bones[n].children: ch.inherit_scale = 'NONE'
    rig.pose.bones[n].scale = sc
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b != 'upperarm': rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
apply_pose(BASE)
for side in ('l', 'r'):
    for b in STRETCH: rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
for n in ('spine', 'head'):
    for ch in rig.data.bones[n].children: ch.inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bone_tail(n): return rig.matrix_world @ rig.data.bones[n].tail_local
ELBOW, WRIST, HAND_T = bone_head('lowerarm.l'), bone_head('hand.l'), bone_tail('hand.l')
print('GHOST elbow', tuple(round(x, 3) for x in ELBOW), 'wrist', tuple(round(x, 3) for x in WRIST), 'hand tail', tuple(round(x, 3) for x in HAND_T))

# ---- The palette ----
if NAME == 'spectre':
    MIST_D, MIST_L = rgb(30, 10, 74), rgb(206, 160, 255)         # violet mist
    HOOD_D, HOOD_L = rgb(18, 6, 46), rgb(150, 104, 230)
    FACE_D, FACE_L = rgb(6, 2, 16), rgb(34, 18, 60)               # the shadow under the hood
    CLAW_D, CLAW_L = rgb(60, 30, 110), rgb(246, 226, 255)
    EYE, BAND = (0.96, 0.78, 1.0), (0.72, 0.4, 1.0)
else:
    MIST_D, MIST_L = rgb(4, 46, 64), rgb(130, 242, 228)          # teal-cyan mist
    HOOD_D, HOOD_L = rgb(2, 28, 44), rgb(70, 186, 196)
    FACE_D, FACE_L = rgb(2, 8, 14), rgb(14, 36, 46)
    CLAW_D, CLAW_L = rgb(16, 86, 96), rgb(220, 255, 250)
    EYE, BAND = (0.7, 1.0, 0.94), (0.3, 1.0, 0.84)

A = Atlas('rogue_texture', seed=11)
v, u = A.grid()
def streaks(n=7, warp=2.0, ph=0.0):
    return 0.5 + 0.5 * np.sin(u * 2 * math.pi * n + warp * np.sin(v * 6 + ph) + ph)
def mist(d, l, lo=0.0, hi=1.0, n=7, k=0.32):
    t = ss(lo, hi, v)[..., None]
    return (d[None, None] * (1 - t) + l[None, None] * t) * (1 - k / 2 + k * streaks(n))[..., None] * A.blotch(amt=0.05)[..., None]
A.recolour((0, 0), FACE_D, FACE_L)                           # the face: lost in the hood's shadow
A.recolour((0, 1), FACE_D, FACE_L)
A.recolour((0, 2), FACE_D * 0.5, FACE_D)                     # brows, lashes (the eyes get the glow material)
for rc in [(0, 3), (0, 5), (0, 6), (1, 7), (2, 3)]:          # buckles, straps, trousers, boots: all mist
    A.recolour(rc, MIST_D, MIST_L * 0.8)
A.put((1, 0), mist(MIST_D, MIST_L, 0.0, 1.0))                 # tunic: the robe's bodice
A.put((1, 1), mist(HOOD_D, HOOD_L, 0.0, 1.0, n=5))           # hood and cloak
A.recolour((2, 5), CLAW_D, MIST_L)                           # gloves: bare hands
S_ROBE, S_TAIL, S_SLEEVE, S_CLAW, S_HOOD = (2, 0), (2, 1), (2, 2), (2, 4), (2, 6)
# the robe's shreds: darker at the waist, brightening and fading to the tips
A.put(S_ROBE, mist(MIST_D, MIST_L, 0.0, 1.0, n=3, k=0.4))
# the tail: v runs from the waist (0) to the ground (1): darker through the middle, bright where it flares out
t = (0.75 * (1 - ss(0.0, 0.3, v)) + ss(0.3, 0.5, v) * (1 - ss(0.5, 0.72, v)) * 0.45 + ss(0.72, 1.0, v))[..., None]
A.put(S_TAIL, (MIST_D[None, None] * (1 - t) + MIST_L[None, None] * t) * (0.78 + 0.34 * streaks(6, 3.0))[..., None])
A.put(S_SLEEVE, mist(MIST_D, MIST_L, 0.0, 1.0, n=4, k=0.4))
A.recolour(S_CLAW, CLAW_D, CLAW_L)
A.put(S_HOOD, mist(HOOD_D, HOOD_L, 0.0, 1.0, n=3))
mat = bpy.data.materials['rogue_texture']; mat.name = f'{NAME}_ghost'
A.save(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png', mat)
eyes = glow_material(f'{NAME}_eye_glow', EYE, 1.2)
bands = glow_material(f'{NAME}_glow', BAND, 0.8)

head = bpy.data.objects[f'{P}_Head']
def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True
    return ob

# ---- No face: the head's face (its skin, brows and eyes) cut away, a deep shadow filling the hood, two eyes in it ----
uvl = head.data.uv_layers.active
mw = head.matrix_world
hd = [mw @ x.co for x in head.data.vertices]
HCY = sum(p.y for p in hd) / len(hd)
bm = bmesh.new(); bm.from_mesh(head.data)
uvb = bm.loops.layers.uv.active
cut, fv = [], set()
for f in bm.faces:
    cu = sum(l[uvb].uv.x for l in f.loops) / len(f.loops); cv = sum(l[uvb].uv.y for l in f.loops) / len(f.loops)
    if cu < 3 / 8 and cv >= 0.75 and (mw @ f.calc_center_median()).y < HCY:
        cut.append(f); fv |= {tuple(mw @ v.co) for v in f.verts}
bmesh.ops.delete(bm, geom=cut, context='FACES')
bm.to_mesh(head.data); bm.free()
fx = [p[0] for p in fv]; fy = [p[1] for p in fv]; fz = [p[2] for p in fv]
FC = V((min(fx) + max(fx)) / 2, max(fy), (min(fz) + max(fz)) / 2)
FR = V((max(fx) - min(fx)) / 2, max(fy) - min(fy), (max(fz) - min(fz)) / 2)
print('GHOST face cut', len(cut), 'centre', tuple(round(x, 3) for x in FC), 'size', tuple(round(x, 3) for x in FR))
from nelfkit import shell
vd = Part(f'{P}_Void', rig, mat)   # (a bowl of shadow, its rim tucked inside the hood's opening)
shell(vd, (0, 0), tuple(FC + V(0, 0.02, 0)), (FR.x * 1.02, FR.y * 1.1 + 0.04, FR.z * 1.02), {'head': 1.0}, lat=(-90, 90), lon=(180, 360), seg=(6, 10), thick=0.02)
smooth(vd.build())
ey = Part(f'{P}_Eye_L', rig, eyes)  # (narrow slanted slits, glowing)
EZ = FC.z + FR.z * 0.08; EY = FC.y - FR.y * 1.1 - 0.02
blade(ey, (0, 2), (FR.x * 0.12, EY, EZ), V(1, 0.15, 0.32), V(0, 0, 1), FR.x * 0.5, 0.06, t=0.03, bones={'head': 1.0}, bend=V(0, 0.02, 0),
      profile=(0.7, 1.0, 0.9, 0.5, 0.0))
smooth(ey.build()); smooth(ey.build(mirror=True))

# ---- The body ends at the waist: what was below it (the hips' and thighs' tops) goes, the tail covers the cut ----
bodyo = bpy.data.objects[f'{P}_Body']
CUT = 0.56 + RISE
bm = bmesh.new(); bm.from_mesh(bodyo.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < CUT], context='FACES')
bm.to_mesh(bodyo.data); bm.free()
bv = [bodyo.matrix_world @ x.co for x in bodyo.data.vertices]
def girth(z, dz=0.04):
    pts = [p for p in bv if abs(p.z - z) < dz]
    return max(abs(p.x) for p in pts), max(-p.y for p in pts), max(p.y for p in pts)
gx, gf, gb = girth(CUT + 0.03)
print('GHOST waist', round(gx, 3), round(gf, 3), round(gb, 3))

# ---- The tail: a lofted wisp from the waist to the ground, narrowing to the bands, then flaring out in tatters ----
N = 18
W0 = CUT + 0.3
# (z, rx, ry front, ry back, y offset (+ is back), jag)
wx0, wf0, wb0 = girth(W0)
rings = [(W0, wx0 - 0.015, wf0 - 0.015, wb0 - 0.015, 0.0, 0), (CUT + 0.02, gx + 0.03, gf + 0.03, gb + 0.02, 0.0, 0),
         (CUT - 0.2, gx * 0.82, gf * 0.85, gb * 0.85, 0.02, 0), (CUT - 0.42, gx * 0.58, gf * 0.6, gb * 0.6, 0.05, 0),
         (0.5, 0.15, 0.15, 0.15, 0.07, 0), (0.36, 0.11, 0.11, 0.11, 0.07, 0), (0.26, 0.085, 0.085, 0.085, 0.06, 0),
         (0.19, 0.075, 0.075, 0.075, 0.05, 0), (0.13, 0.09, 0.09, 0.09, 0.05, 0), (0.08, 0.17, 0.17, 0.17, 0.05, 0.03),
         (0.03, 0.34, 0.34, 0.34, 0.05, 0.1)]
tp = Part(f'{P}_Tail', rig, mat)
verts, faces, fuv, wts = [], [], [], []
for i, (z, rx, ryf, ryb, yo, jag) in enumerate(rings):
    for k in range(N):
        a = 2 * math.pi * k / N
        c, s = math.cos(a), math.sin(a)
        f = 1 + 0.06 * math.cos(5 * a + i)
        r = (1 + (0.45 if k % 2 else -0.15) * (jag > 0.05)) * f
        verts.append(V(c * rx * r, s * (ryf if s < 0 else ryb) * r + yo, z + (jag if k % 2 == 0 else 0)))
        wts.append({'spine': 0.5, 'hips': 0.5} if i == 0 else {'hips': 1.0})
nr = len(rings)
for i in range(nr - 1):
    for k in range(N):
        k2 = (k + 1) % N
        faces.append((i * N + k, i * N + k2, (i + 1) * N + k2, (i + 1) * N + k))
        fuv.append([swatch_uv(S_TAIL, k / N, i / (nr - 1)), swatch_uv(S_TAIL, (k + 1) / N, i / (nr - 1)),
                    swatch_uv(S_TAIL, (k + 1) / N, (i + 1) / (nr - 1)), swatch_uv(S_TAIL, k / N, (i + 1) / (nr - 1))])
verts.append(V(0, 0.05, 0.06)); wts.append({'hips': 1.0}); c0 = len(verts) - 1   # (the underside: a shallow cone)
for k in range(N):
    faces.append(((nr - 1) * N + (k + 1) % N, (nr - 1) * N + k, c0)); fuv.append([swatch_uv(S_TAIL, 0.5, 0.98)] * 3)
tp.add(verts, faces, fuv, wts)
tail = smooth(tp.build())

# The bindings: three glowing bands round the narrowest part of the tail.
bd = Part(f'{P}_Bands', rig, bands)
for z, r, yo in ((0.33, 0.105, 0.065), (0.265, 0.088, 0.06), (0.2, 0.078, 0.05)):
    ring = [(math.cos(2 * math.pi * k / 14) * (r + 0.012), math.sin(2 * math.pi * k / 14) * (r + 0.012) + yo, z) for k in range(15)]
    tube(bd, (3, 0), ring, [0.024] * 15, {'hips': 1.0}, sides=5)
smooth(bd.build())

# Tattered wisps at the foot, flaring out over the ground.
wp = Part(f'{P}_Wisps', rig, mat)
for k in range(7):
    a = 2 * math.pi * (k + 0.3) / 7; rad = V(math.cos(a), math.sin(a), 0)
    blade(wp, S_TAIL, tuple(V(0, 0.05, 0.12) + rad * 0.06), rad + V(0, 0, -0.32), V(0, 0, 1).cross(rad), 0.42, 0.14, t=0.03,
          bones={'hips': 1.0}, bend=V(0, 0, 0.12), profile=(0.6, 1.0, 0.8, 0.45, 0.0))
smooth(wp.build())

# ---- The robe: long tattered shreds from the waist, lying along the tail ----
sk = Part(f'{P}_Robe', rig, mat)
for i in range(9):
    a = 2 * math.pi * (i + 0.5) / 9; rad = V(math.sin(a), -math.cos(a), 0)
    L = 0.62 + 0.18 * ((i * 7) % 3) / 2
    root = V(rad.x * (gx + 0.03), rad.y * ((gf if rad.y < 0 else gb) + 0.03), CUT + 0.1)
    blade(sk, S_ROBE, tuple(root), V(-rad.x * 0.22, -rad.y * 0.22 + 0.06, -1), rad.cross(V(0, 0, 1)), L, 0.2, t=0.03,
          bones={'hips': 1.0}, bend=rad * 0.12, profile=(1.0, 0.9, 0.7, 0.4, 0.0), stations=(0, 0.3, 0.6, 0.85))
smooth(sk.build())

# ---- Ragged sleeves: from the elbow, flaring and hanging below the forearm in tatters ----
def sleeve():
    part = Part(f'{P}_Sleeve_L', rig, mat)
    x0, x1 = ELBOW.x - 0.06, WRIST.x + 0.02
    xs = [x0 + (x1 - x0) * i / 5 for i in range(6)]
    n = 14; verts, faces, fuv, wts = [], [], [], []
    for layer, g in enumerate((1.0, 0.88)):
        for i, x in enumerate(xs):
            t = i / (len(xs) - 1)
            ry, rz = 0.07 + 0.07 * t, 0.07 + 0.16 * t * t
            cz = ELBOW.z + (WRIST.z - ELBOW.z) * t - 0.12 * t * t
            for k in range(n):
                a = 2 * math.pi * k / n
                yy, zz = math.cos(a) * ry * g, math.sin(a) * rz * g
                xx = x + (0.07 * (k % 2) if i == len(xs) - 1 else 0.0) - (0.06 * max(0, -math.sin(a)) * t)
                verts.append(V(xx, yy, cz + zz))
                wts.append({'lowerarm.l': 1.0} if i > 0 else {'lowerarm.l': 0.6, 'upperarm.l': 0.4})
    off = len(xs) * n
    for i in range(len(xs) - 1):
        for k in range(n):
            k2 = (k + 1) % n
            uv = [swatch_uv(S_SLEEVE, k / n, i / 5), swatch_uv(S_SLEEVE, (k + 1) / n, i / 5), swatch_uv(S_SLEEVE, (k + 1) / n, (i + 1) / 5), swatch_uv(S_SLEEVE, k / n, (i + 1) / 5)]
            a, b, c, d = i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k
            faces.append((a, d, c, b)); fuv.append([uv[0], uv[3], uv[2], uv[1]])
            faces.append((off + a, off + b, off + c, off + d)); fuv.append(uv)
    i = len(xs) - 1
    for k in range(n):
        k2 = (k + 1) % n
        faces.append((i * n + k, i * n + k2, off + i * n + k2, off + i * n + k)); fuv.append([swatch_uv(S_SLEEVE, 0.5, 0.97)] * 4)
    part.add(verts, faces, fuv, wts)
    return part
sl = sleeve(); smooth(sl.build()); smooth(sl.build(mirror=True))

# ---- Long hooked claws: four off each hand and a thumb ----
cl = Part(f'{P}_Claws_L', rig, mat)
hx, hz = HAND_T.x - 0.02, HAND_T.z
for j, yy in enumerate((-0.075, -0.027, 0.02, 0.066)):
    L = 0.34 if j in (1, 2) else 0.27
    tube(cl, S_CLAW, [(hx, yy, hz), (hx + L * 0.5, yy - 0.02, hz - 0.01), (hx + L * 0.85, yy - 0.035, hz - 0.06), (hx + L, yy - 0.04, hz - 0.13)],
         [0.026, 0.02, 0.011, 0.0], {'hand.l': 1.0}, sides=6)
tube(cl, S_CLAW, [(hx - 0.08, -0.09, hz), (hx - 0.01, -0.17, hz - 0.02), (hx + 0.04, -0.21, hz - 0.07)], [0.022, 0.013, 0.0], {'hand.l': 1.0}, sides=6)
smooth(cl.build()); smooth(cl.build(mirror=True))

# ---- The hood: drawn up into a tall point that bends back, like a cowl's ----
hd = [head.matrix_world @ x.co for x in head.data.vertices]
top = max(p.z for p in hd)
hp = Part(f'{P}_Hood', rig, mat)
blade(hp, S_HOOD, (0, 0.06, top - 0.16), V(0, 0.55, 1.0), V(1, 0, 0), 0.5, 0.42, t=0.3, bones={'head': 1.0},
      bend=V(0, 0.3, -0.12), profile=(1.0, 0.75, 0.45, 0.2, 0.0), stations=(0, 0.25, 0.55, 0.8))
smooth(hp.build())

export(rig, P, OUT, NAME)
