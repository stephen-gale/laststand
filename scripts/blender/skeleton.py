# Builds the Skeleton Rattler (models/skeleton source GLB), the bare skeleton every other skeleton is built on, in
# Blender, headless, from KayKit's Skeleton Minion: his rig and every one of the Skeletons pack's animations kept
# (the crypt's lie-on-the-floor and awaken clips too); his chibi body, arms, legs and cloak set aside, his skull kept
# and cut down to size. Reference brief: mobs/skeleton/reference-brief.md on the models branch. What makes a Classic
# skeleton at phone distance, built new on the same bones:
#   - gangly: the legs lifted and stretched nearly twice as long, the arms half as long again (the clips only turn
#     these bones, so they still fit), so he stands six heads tall instead of three;
#   - a long skull with deep black sockets and a burning glow in them, a heavy brow, cheekbones and a long jaw full of
#     teeth (KayKit's skull, made smaller, narrower and longer);
#   - a big open ribcage of thick curved ribs on a knobbly spine, a pelvis with broad wings, collarbones and
#     shoulder blades, knobs at every joint;
#   - oversized bony hands with long curled fingers, and big splayed feet with long toes;
#   - a ragged dark loincloth hung from a rope belt, and a notched, rusty short sword.
#
# One material, a 1024 px atlas of 8 x 4 swatches painted from a palette here (yellowed ivory bone, dark brown rags,
# rusty iron), and the glow of the eyes as a second (`skeleton_glow`, kept out of the hit flash in the game).
# The Skeleton Warrior (skeleton_warrior.py) and Skeleton Mage (skeleton_mage.py) open skeleton.blend and dress him.
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/skeleton.py <KayKit Skeletons dir> <out dir>
#
# Writes <out>/skeleton.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/skeleton.blend,
# <out>/skeleton_texture.png and a colour variant's atlas, skeleton-blue_texture.png (the archer's).
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, tube, ball, slab, blade_geo, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SKEL, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{SKEL}/addons/kaykit_character_pack_skeletons/Characters/gltf/Skeleton_Minion.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Skeleton_Rig'
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
bpy.context.view_layer.update()

# ---- Gangly: everything from the hips up lifted by LIFT, the legs stretched back down to the ground; the arms
# stretched by ARM_K (the hand kept its size, moved out with them); the legs drawn in a little under the pelvis ----
LIFT, HIPX, ARM_K = 0.55, 0.13, 1.4
SHOULDER, ELBOW, WRIST = 0.212, 0.454, 0.713
def arm_x(x):
    if x <= SHOULDER: return x
    if x <= ELBOW: return SHOULDER + (x - SHOULDER) * ARM_K
    if x <= WRIST: return arm_x(ELBOW) + (x - ELBOW) * ARM_K
    return x + arm_x(WRIST) - WRIST
bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
eb = rig.data.edit_bones
def lift(b):
    b.head.z += LIFT; b.tail.z += LIFT
    for c in b.children: lift(c)
lift(eb['hips'])
for side, sg in (('l', 1), ('r', -1)):
    for n in ('upperleg', 'lowerleg', 'foot', 'toes', 'kneeIK', 'control-toe-roll', 'control-heel-roll', 'control-foot-roll', 'heelIK', 'IK-foot', 'IK-toe'):
        b = eb[f'{n}.{side}']; b.head.x = sg * HIPX; b.tail.x = sg * HIPX
    ul, ll, ft, to = eb[f'upperleg.{side}'], eb[f'lowerleg.{side}'], eb[f'foot.{side}'], eb[f'toes.{side}']
    for b in (ft, to): b.head.z -= LIFT; b.tail.z -= LIFT
    ul.head.z = 1.0
    ul.tail = V(sg * HIPX, -0.03, 0.575); ll.head = ul.tail.copy(); ll.tail = ft.head.copy()
    eb[f'kneeIK.{side}'].head.z = eb[f'kneeIK.{side}'].tail.z = 0.575
    for n in ('upperarm', 'lowerarm', 'wrist', 'hand', 'handslot', 'handIK', 'elbowIK'):
        b = eb[f'{n}.{side}']
        for end in ('head', 'tail'):
            if n == 'upperarm' and end == 'head': continue
            p = getattr(b, end).copy()
            if n in ('handIK', 'elbowIK'): p.z += LIFT
            base = ELBOW if n == 'elbowIK' else WRIST if n == 'handIK' else None
            p.x = sg * (arm_x(abs(p.x)) if base is None else arm_x(base) + abs(p.x) - base)
            setattr(b, end, p)
bpy.ops.object.mode_set(mode='OBJECT')
bpy.context.view_layer.update()
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}
print('SKELETON bones', {n: tuple(round(x, 3) for x in B[n][0]) for n in ('hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l', 'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l')})
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local  # (the sword is built in its frame)

# The clips lift the hips by keys relative to the rest pose: the low ones (lying on the floor, the heap he falls
# into) would now float LIFT above the floor, so the lift is taken back out of them as the hips come down.
HIP0 = 0.406  # (the hips' height in KayKit's rest pose)
for act in bpy.data.actions:
    for lay in act.layers:
        for strip in lay.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    if fc.data_path != 'pose.bones["hips"].location' or fc.array_index != 1: continue  # (the hips bone's Y is up)
                    for kp in fc.keyframe_points:
                        h = HIP0 + kp.co.y  # (how high the hips were in KayKit's clip)
                        k = 1 - ss(0.12, HIP0 * 0.85, h)  # (0 standing, 1 on the floor)
                        dz = -LIFT * k
                        kp.co.y += dz; kp.handle_left.y += dz; kp.handle_right.y += dz
                    fc.update()

# ---- Set aside the Minion's chibi body (kept, hidden, in their own collection); his skull, jaw and eyes kept ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
for n in ['Skeleton_Minion_Body', 'Skeleton_Minion_ArmLeft', 'Skeleton_Minion_ArmRight', 'Skeleton_Minion_LegLeft', 'Skeleton_Minion_LegRight', 'Skeleton_Minion_Cloak', 'Icosphere']:
    o = bpy.data.objects.get(n)
    if not o: continue
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
removed.hide_render = removed.hide_viewport = True
for n in ['Camera', 'Light']:
    if bpy.data.objects.get(n): bpy.data.objects.remove(bpy.data.objects[n])
for pb in rig.pose.bones: pb.custom_shape = None
for a, b in [('Skeleton_Minion_Head', 'Skeleton_Skull'), ('Skeleton_Minion_Jaw', 'Skeleton_Jaw'), ('Skeleton_Minion_Eyes', 'Skeleton_Eyes')]:
    bpy.data.objects[a].name = b; bpy.data.objects[b].data.name = b

# ---- The skull: KayKit's cut down from a chibi's to a man's (it was a third of his height), narrowed, made longer
# in the face, and set on the lifted neck. The jaw dropped and pushed forward a little: a long, heavy jaw ----
NECK = B['head'][0]
SKULL_K = V(0.35, 0.40, 0.40)
def skull_xf(p, jaw=False):
    q = p - V(0, 0, 1.241)  # (from KayKit's neck)
    q = V(q.x * SKULL_K.x, q.y * SKULL_K.y, q.z * SKULL_K.z)
    if q.y < 0: q.z += q.y * 0.30  # (the face drawn down: longer, less baby-faced)
    if jaw: q.z -= 0.03; q.y -= 0.015; q.x *= 1.1
    return NECK + V(0, -0.02, 0.0) + q
for n, jaw in (('Skeleton_Skull', False), ('Skeleton_Jaw', True), ('Skeleton_Eyes', False)):
    o = bpy.data.objects[n]
    mw, mi = o.matrix_world.copy(), o.matrix_world.inverted()
    for v in o.data.vertices:
        p = mw @ v.co
        v.co = mi @ skull_xf(p, jaw)  # (the mesh is still where KayKit had it; the head bone moved up with the lift)
    o.data.update()

# The eyes: KayKit's big glowing discs cut down to embers deep in black sockets (dark balls set in behind them).
EYES = []
eo = bpy.data.objects['Skeleton_Eyes']
for sg in (1, -1):
    vs = [v for v in eo.data.vertices if (eo.matrix_world @ v.co).x * sg > 0]
    c = sum((eo.matrix_world @ v.co for v in vs), Vector()) / len(vs)
    ext = max((eo.matrix_world @ v.co - c).length for v in vs)
    for v in vs: v.co = eo.matrix_world.inverted() @ (c + (eo.matrix_world @ v.co - c) * 0.6 + V(0, 0.012, 0))
    EYES.append((c, ext))
eo.data.update()

# ---- The texture: a new 1024 px atlas of 8 x 4 swatches, painted from a palette ----
src_img = bpy.data.images['skeleton_texture']
mat = bpy.data.materials['skeleton']
img = bpy.data.images.new('skeleton_atlas', 1024, 1024)
img.pixels[:] = np.array(src_img.pixels[:], dtype=np.float32)  # (the skull keeps its own swatches; repainted below)
px = K.setup(rig, img, mat)
SW, SH = K.SW, K.SH
blotch = lambda amt=0.06: K.blotch(SH, SW, amt=amt)

# The palette: warm, yellowed old bone with brown-grey shading in the hollows (main), near-black brown rags (supporting),
# rusty iron and the sockets' green-gold glow (accent).
PAL = dict(
    BONE_D=rgb(112, 74, 40), BONE=rgb(218, 178, 112), BONE_L=rgb(250, 228, 176),
    RAG_D=rgb(26, 20, 16), RAG=rgb(70, 54, 38), RAG_L=rgb(112, 90, 64),
    ROPE_D=rgb(70, 50, 30), ROPE=rgb(150, 118, 72),
    IRON_D=rgb(58, 46, 40), IRON=rgb(122, 108, 96), IRON_L=rgb(206, 196, 180), RUST=rgb(132, 66, 30),
    GRIP_D=rgb(40, 24, 14), GRIP=rgb(100, 64, 38),
    SOCKET=rgb(12, 10, 10),
)
GLOW = (1.0, 0.86, 0.36)
S_BONE, S_JOINT, S_SKULL, S_SKULL2, S_TEETH, S_RAG, S_ROPE, S_IRON = (0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7)
S_GRIP, S_SOCK = (1, 0), (3, 2)

def paint_all(P):
    # Bone: ivory, shading to a grimy brown at the ends of each piece (v runs along it) and in the creases.
    def bone(u, v):
        col = mix(P['BONE'], P['BONE_L'], ss(0.25, 0.55, v) * (1 - ss(0.6, 0.95, v)))
        col = mix(col, P['BONE_D'], (1 - ss(0.0, 0.2, v)) * 0.55 + (1 - ss(0.0, 0.2, 1 - v)) * 0.45)
        col = mix(col, P['BONE_L'] * 1.05, (np.abs(u - 0.25) < 0.05) * 0.5)  # (an edge highlight down one side)
        return col * blotch(0.07)
    paint(S_BONE, bone)
    paint(S_JOINT, lambda u, v: mix(P['BONE_D'], P['BONE'], ss(0.1, 0.9, v)) * blotch(0.08))
    # KayKit's skull and jaw are on one swatch, (1, 1): ivory, darker low down.
    paint((1, 1), lambda u, v: mix(mix(P['BONE_D'], P['BONE'], ss(0.0, 0.45, v)), P['BONE_L'], ss(0.55, 1.0, v) * 0.8) * blotch(0.06))
    paint(S_SKULL, lambda u, v: mix(mix(P['BONE_D'], P['BONE'], ss(0.0, 0.5, v)), P['BONE_L'], ss(0.6, 1.0, v)) * blotch(0.06))
    paint(S_SKULL2, lambda u, v: mix(P['BONE_D'] * 0.8, P['BONE'], ss(0.0, 1.0, v)) * blotch(0.05))
    paint(S_TEETH, lambda u, v: mix(P['BONE_D'], P['BONE_L'], ss(0.0, 0.7, v)) * (0.85 + 0.15 * (np.abs(np.sin(u * 40)) > 0.15)))
    def rag(u, v):
        col = mix(P['RAG_D'], P['RAG'], ss(0.0, 0.5, v)); col = mix(col, P['RAG_L'], ss(0.8, 1.0, v) * 0.5)
        col = col * (0.85 + 0.15 * np.abs(np.sin(u * 9 + v * 3)))  # (folds)
        return col * blotch(0.1)
    paint(S_RAG, rag)
    paint(S_ROPE, lambda u, v: mix(P['ROPE_D'], P['ROPE'], 0.5 + 0.5 * np.sin((u * 6 + v * 14) * math.pi)) * blotch(0.05))
    def iron(u, v):
        col = mix(P['IRON_D'], P['IRON'], ss(0.0, 0.6, v)); col = mix(col, P['IRON_L'], ss(0.42, 0.5, u) * (1 - ss(0.5, 0.58, u)) * 0.8)
        col = mix(col, P['RUST'], np.clip(K.spots(14, (0.06, 0.12), seed=11)[..., 0] * 0.8, 0, 1)[..., None])
        return col * blotch(0.08)
    paint(S_IRON, iron)
    paint(S_GRIP, lambda u, v: mix(P['GRIP_D'], P['GRIP'], 0.5 + 0.5 * np.sin(v * 40)) * blotch(0.05))
    paint(S_SOCK, lambda u, v: P['SOCKET'][None, None] * np.ones((1, 1, 1)) + 0 * u)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
body = Part('Skeleton_Bones')
def W(b): return {b: 1.0}
def side_parts(sg, s):
    """One side's bones (sg = +1 his left, -1 his right): built at +X and mirrored for the right."""
    sh, el, wr, hd = B[f'upperarm.l'][0], B[f'lowerarm.l'][0], B[f'wrist.l'][0], B[f'hand.l'][0]
    ul, kn, an, to = B['upperleg.l'][0], B['lowerleg.l'][0], B['foot.l'][0], B['toes.l'][0]
    return sh, el, wr, hd, ul, kn, an, to
sh, el, wr, hd, ul, kn, an, to = side_parts(1, 'l')

limb = Part('Skeleton_Limbs_L')
TH = 1.5  # (every bone drawn half as thick again as a real one: chunky enough to read at phone distance)
def btube(part, sw, pts, radii, *a, **k): tube(part, sw, pts, [r * TH for r in radii], *a, **k)
def bball(part, sw, c, r, *a, **k): ball(part, sw, c, (r * TH * 0.9) if isinstance(r, (int, float)) else tuple(x * TH * 0.9 for x in r), *a, **k)
# Collarbone and shoulder blade.
btube(limb, S_BONE, [(0.03, -0.11, 1.705), (0.12, -0.075, 1.705), (sh.x - 0.02, -0.01, sh.z + 0.025)], [0.022, 0.024, 0.026], W('chest'), sides=6)
slab(limb, S_JOINT, [V(0.06, 0.07, 1.50), V(0.19, 0.06, 1.55), V(0.19, 0.10, 1.55), V(0.06, 0.11, 1.50),
                     V(0.07, 0.06, 1.70), V(0.20, 0.03, 1.70), V(0.20, 0.07, 1.70), V(0.07, 0.10, 1.70)], W('chest'))
bball(limb, S_JOINT, (sh.x + 0.005, sh.y, sh.z), 0.05, W('upperarm.l'), rings=4, sides=7)
# The upper arm, the forearm's two bones, the knobs.
btube(limb, S_BONE, [(sh.x + 0.03, 0, sh.z), (sh.x + 0.12, 0, sh.z), (el.x - 0.10, 0, el.z), (el.x - 0.02, 0, el.z)], [0.036, 0.026, 0.026, 0.036], W('upperarm.l'), sides=7)
bball(limb, S_JOINT, (el.x, el.y, el.z), (0.042, 0.04, 0.038), W('lowerarm.l'), rings=4, sides=7)
for dy, r in ((-0.016, 0.019), (0.018, 0.016)):
    btube(limb, S_BONE, [(el.x + 0.02, dy, el.z), (wr.x - 0.04, dy * 1.2, wr.z), (wr.x, dy * 1.3, wr.z)], [r * 1.25, r, r * 1.25], W('lowerarm.l'), sides=6)
bball(limb, S_JOINT, (wr.x + 0.02, 0, wr.z), (0.035, 0.045, 0.03), W('wrist.l'), rings=4, sides=7)
# A big bony hand: a broad palm, four long fingers of three joints curled down round the grip, a thumb.
slab(limb, S_BONE, [V(wr.x + 0.03, -0.05, wr.z - 0.02), V(hd.x + 0.07, -0.06, wr.z - 0.03), V(hd.x + 0.07, 0.055, wr.z - 0.03), V(wr.x + 0.03, 0.045, wr.z - 0.02),
                    V(wr.x + 0.03, -0.045, wr.z + 0.022), V(hd.x + 0.07, -0.055, wr.z + 0.02), V(hd.x + 0.07, 0.05, wr.z + 0.02), V(wr.x + 0.03, 0.04, wr.z + 0.022)], {'wrist.l': 0.4, 'hand.l': 0.6})
for i, dy in enumerate((-0.045, -0.015, 0.015, 0.043)):
    L = 1.0 - 0.12 * abs(i - 1.3)
    x0 = hd.x + 0.07
    pts = [(x0, dy, wr.z), (x0 + 0.06 * L, dy * 1.05, wr.z - 0.005), (x0 + 0.10 * L, dy * 1.08, wr.z - 0.04 * L), (x0 + 0.105 * L, dy * 1.08, wr.z - 0.085 * L), (x0 + 0.08 * L, dy * 1.06, wr.z - 0.11 * L)]
    btube(limb, S_BONE, pts, [0.015, 0.013, 0.012, 0.010, 0.004], W('hand.l'), sides=5)
    for p in pts[1:3]: bball(limb, S_JOINT, p, 0.017, W('hand.l'), rings=3, sides=5)
btube(limb, S_BONE, [(wr.x + 0.05, -0.05, wr.z - 0.01), (wr.x + 0.09, -0.10, wr.z - 0.03), (wr.x + 0.13, -0.11, wr.z - 0.06), (wr.x + 0.14, -0.095, wr.z - 0.09)], [0.017, 0.014, 0.011, 0.004], W('hand.l'), sides=5)
# The thigh bone (a knob into the pelvis), a kneecap, the shin's two bones, the ankle.
btube(limb, S_BONE, [(ul.x + 0.04, ul.y, ul.z + 0.01), (ul.x, ul.y - 0.005, ul.z - 0.06), (kn.x, kn.y - 0.01, kn.z + 0.08), (kn.x, kn.y, kn.z + 0.01)], [0.045, 0.034, 0.03, 0.046], W('upperleg.l'), sides=7)
bball(limb, S_JOINT, (ul.x + 0.035, ul.y, ul.z + 0.015), 0.046, W('upperleg.l'), rings=4, sides=7)
bball(limb, S_JOINT, (kn.x, kn.y - 0.045, kn.z + 0.005), (0.035, 0.025, 0.04), W('lowerleg.l'), rings=4, sides=6)
for dx, r in ((-0.012, 0.026), (0.03, 0.016)):
    btube(limb, S_BONE, [(kn.x + dx, kn.y + (0.0 if dx < 0 else 0.02), kn.z - 0.02), (an.x + dx * 0.8, an.y, an.z + 0.06), (an.x + dx * 0.6, an.y, an.z + 0.02)], [r * 1.3, r, r * 1.3], W('lowerleg.l'), sides=6)
bball(limb, S_JOINT, (an.x, an.y, an.z), (0.045, 0.05, 0.04), W('foot.l'), rings=4, sides=7)
# A big splayed foot: the heel, the instep (foot bone), four long toes on the toes bone.
bball(limb, S_JOINT, (an.x, an.y + 0.05, 0.04), (0.04, 0.05, 0.04), W('foot.l'), rings=4, sides=6)
slab(limb, S_BONE, [V(an.x - 0.05, an.y + 0.02, 0.0), V(an.x + 0.06, an.y + 0.02, 0.0), V(to.x + 0.075, to.y, 0.0), V(to.x - 0.06, to.y, 0.0),
                    V(an.x - 0.035, an.y, an.z - 0.02), V(an.x + 0.04, an.y, an.z - 0.02), V(to.x + 0.06, to.y, 0.05), V(to.x - 0.045, to.y, 0.05)], W('foot.l'))
for i, dx in enumerate((-0.045, -0.012, 0.022, 0.055)):
    L = 1.0 - 0.13 * abs(i - 0.6)
    pts = [(to.x + dx * 0.8, to.y + 0.01, 0.03), (to.x + dx, to.y - 0.07 * L, 0.03), (to.x + dx * 1.15, to.y - 0.13 * L, 0.018), (to.x + dx * 1.2, to.y - 0.16 * L, 0.004)]
    btube(limb, S_BONE, pts, [0.019, 0.016, 0.013, 0.006], W('toes.l'), sides=5)
    bball(limb, S_JOINT, pts[1], 0.019, W('toes.l'), rings=3, sides=5)

# The spine: knobbly vertebrae from the pelvis up through the ribcage to the skull.
for i in range(11):
    t = i / 10
    z = 1.08 + t * 0.78
    y = 0.05 + 0.03 * math.sin(t * math.pi) - 0.04 * ss(0.85, 1.0, t)
    bn = 'hips' if z < B['spine'][0].z else 'spine' if z < B['chest'][0].z else 'chest' if z < 1.80 else 'head'
    ball(body, S_JOINT, (0, y, z), (0.055, 0.05, 0.034), W(bn), rings=4, sides=6)
    ball(body, S_BONE, (0, y + 0.035, z), (0.012, 0.03, 0.02), W(bn), rings=3, sides=5)
tube(body, S_JOINT, [(0, 0.055, 1.06), (0, 0.07, 1.25), (0, 0.075, 1.45)], [0.03, 0.028, 0.03], [W('hips'), W('spine'), W('spine')], sides=6)
tube(body, S_JOINT, [(0, 0.03, 1.72), (0, 0.0, 1.80), (0, -0.01, 1.86)], [0.03, 0.028, 0.026], [W('chest'), W('head'), W('head')], sides=6)
# The pelvis: two broad flaring wings, the sacrum behind, the pubic arch in front, the hip sockets.
for sg in (1, -1):
    tube(body, S_BONE, [(sg * 0.04, 0.05, 1.07), (sg * 0.14, 0.02, 1.16), (sg * 0.20, -0.04, 1.17), (sg * 0.18, -0.08, 1.12)], [0.03, 0.045, 0.04, 0.02], W('hips'), sides=6, squash=(1.0, 0.55))
    tube(body, S_BONE, [(sg * 0.17, -0.06, 1.10), (sg * HIPX + sg * 0.05, -0.02, 1.02), (sg * 0.05, -0.07, 0.97), (0, -0.08, 0.965)], [0.022, 0.03, 0.022, 0.02], W('hips'), sides=6)
ball(body, S_JOINT, (0, 0.06, 1.03), (0.06, 0.04, 0.08), W('hips'), rings=4, sides=7)
# The ribcage: six pairs of thick curved ribs from the spine round to the breastbone, widest in the middle, the
# lowest floating short; a breastbone down the front.
for i in range(6):
    t = i / 5
    z = 1.70 - t * 0.30
    wdt = 0.15 + 0.08 * math.sin(min(1, t * 1.25) * math.pi * 0.62)
    depth = 0.12 + 0.03 * math.sin(t * math.pi)
    bn = 'chest' if z > B['chest'][0].z - 0.02 else 'spine'
    reach = 1.0 if i < 4 else 0.7 if i == 4 else 0.5
    for sg in (1, -1):
        n = 7
        pts = []
        for k in range(n):
            ph = reach * math.pi * k / (n - 1)  # (0 at the spine behind, pi at the breastbone in front)
            pts.append((sg * (0.035 + wdt * math.sin(ph) ** 0.85), -0.03 - depth * (1 - math.cos(ph)) / 2 * 2 + depth, z - 0.07 * ph / math.pi))
        btube(body, S_BONE, pts, [0.02, 0.022, 0.022, 0.02, 0.019, 0.017, 0.012 if reach < 1 else 0.016], W(bn), sides=5, squash=(1.0, 0.6))
tube(body, S_BONE, [(0, -0.135, 1.72), (0, -0.15, 1.58), (0, -0.14, 1.46)], [0.03, 0.028, 0.018], W('chest'), sides=6, squash=(1.0, 0.5))
# The sockets: black hollows round the embers.
for c, ext in EYES: ball(body, S_SOCK, tuple(c + V(0, 0.02, 0)), (ext * 0.95, ext * 0.5, ext * 1.05), W('head'), rings=4, sides=8)

# The loincloth: a rope belt round the hips, ragged flaps front and back, shorter strips at the sides.
belt = Part('Skeleton_Loincloth')
ring = [(math.sin(a) * 0.20, 0.0 - math.cos(a) * 0.15 + 0.01, 1.10 - 0.02 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 15)]
tube(belt, S_ROPE, ring, [0.022] * len(ring), W('hips'), sides=5, cap_end=False)
for x0, y0, w, L, fwd in ((-0.07, -0.16, 0.13, 0.34, 1), (0.07, -0.16, 0.12, 0.30, 1), (0.0, 0.16, 0.20, 0.38, -1), (0.14, 0.11, 0.1, 0.25, -1), (-0.14, 0.11, 0.1, 0.27, -1), (0.18, -0.04, 0.08, 0.2, 0), (-0.18, -0.04, 0.08, 0.22, 0)):
    D = V(0, -0.12 * fwd, -1) if fwd else V(math.copysign(0.25, x0), 0, -1)
    Wd = V(1, 0, 0) if fwd else V(0, 1, 0)
    bones = {'hips': 1.0}
    blade_geo(belt, S_RAG, (x0, y0, 1.11), D, Wd, L, w, t=0.025, bones=bones, bend=V(0, -0.04 * fwd, 0), profile=(1.0, 1.0, 0.95, 0.7, 0.0))

# The sword: a short, notched, rusty blade with a plain crossguard, held in the right hand (built in the hand slot's
# frame: its Y runs out of the fist, its Z up the back of the hand).
weapon = Part('Skeleton_Sword')
def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
WB = {'hand.r': 1.0}
tube(weapon, S_GRIP, [hl(0, -0.08, 0), hl(0, 0.0, 0), hl(0, 0.1, 0)], [0.022, 0.024, 0.022], WB, sides=6)
ball(weapon, S_IRON, hl(0, -0.10, 0), 0.034, WB, rings=3, sides=6)
slab(weapon, S_IRON, [V(*hl(-0.025, 0.10, -0.10)), V(*hl(0.025, 0.10, -0.10)), V(*hl(0.025, 0.10, 0.10)), V(*hl(-0.025, 0.10, 0.10)),
                      V(*hl(-0.025, 0.14, -0.10)), V(*hl(0.025, 0.14, -0.10)), V(*hl(0.025, 0.14, 0.10)), V(*hl(-0.025, 0.14, 0.10))], WB)
blade_geo(weapon, S_IRON, hl(0, 0.13, 0), handslot_mw.to_3x3() @ V(0, 1, 0), handslot_mw.to_3x3() @ V(0, 0, 1), 0.66, 0.11, t=0.025, bones=WB, bend=handslot_mw.to_3x3() @ V(0, 0, 0.03), profile=(1.0, 1.0, 0.9, 0.75, 0.0))

for p in (body, belt, weapon): p.build()
lp = limb.build(); limb.name = 'Skeleton_Limbs_R'; limb.build(mirror=True)
# The skull, jaw and eyes: the eyes' glow material; the skull's old shading kept on its own swatches.
glow = K.glow('skeleton_glow', GLOW, 4.0)
bpy.data.objects['Skeleton_Eyes'].data.materials[0] = glow
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Skeleton_') and o.name != 'Skeleton_Eyes':
        for i, m in enumerate(o.data.materials):
            if m is not None and m.name != 'skeleton_glow': o.data.materials[i] = mat
    if o.type == 'MESH' and o.name.startswith('Skeleton_Limbs_R'): o.name = 'Skeleton_Limbs_R'

PALETTES = {
    'skeleton': PAL,
    # The archer's: weathered blue-grey bone, as the Classic Duskwood skeletons are, with grey rags.
    'skeleton-blue': dict(PAL, BONE_D=rgb(22, 46, 108), BONE=rgb(72, 132, 212), BONE_L=rgb(160, 206, 250), RAG_D=rgb(20, 22, 28), RAG=rgb(52, 56, 66), RAG_L=rgb(92, 98, 110)),
}
base_px = px.copy()
for name, P in PALETTES.items():
    if name == 'skeleton': continue
    K.px[:] = base_px; paint_all(P); K.save(f'{name}_atlas', f'{OUT}/{name}_texture.png')
K.px[:] = base_px
paint_all(PAL)
im = K.save('skeleton_texture', f'{OUT}/skeleton_texture.png'); im.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = im

K.keep_rest(['hips', 'spine', 'chest', 'head', 'upperarm.l', 'upperarm.r', 'hand.l', 'hand.r', 'handslot.l', 'handslot.r'])
K.export('Skeleton', OUT, 'skeleton')
