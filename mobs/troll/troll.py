# Builds the trolls (mobs/troll source GLBs) in Blender, headless, from KayKit's Barbarian: his rig, body, arms and
# legs, and every one of the Adventurers' animations, kept; his head, bear hat, cape, shield, mug and axes set aside.
# A lanky, hunched troll: the shared slim body (scripts/blender/body.py), arms made much longer and hands bigger, the
# spine and chest bent well forward and the head tipped back up to look ahead (made the rig's rest pose, so every clip
# plays that way), bare skin, bare two-toed feet. New low-poly parts weighted to the same bones: a head of his own (a
# long hooked nose, a jutting jaw with great tusks curving up from it, small fierce eyes under a heavy brow, tall
# pointed ears swept up and out like horns, a tall crested mohawk, war paint), a bone and tooth necklace, a loincloth
# over the trousers, claws on the hands, and his weapons. (Reference brief: mobs/troll/reference-brief.md on the
# models branch.)
#
# One body, three roles, one atlas: the script builds the body once and writes a GLB for each role, each with only
# its own kit shown, so a change to the body carries to all three.
#   troll.glb        the headhunter: a long spear with a leaf blade, a feathered tassel, a bone pauldron
#   trollaxe.glb     the axe thrower: a throwing axe in his hand and more on his back
#   trollhexer.glb   the witch doctor: a tall carved mask, a grass skirt, a staff with a shrunken head and a glowing
#                    green charm
# The head is a piece of its own (Troll_Head), not the KayKit head reshaped (no ground_head: his isn't a human face).
#
# Palettes (material only, the same meshes): the atlas is painted three times, for the jungle trolls (sky-blue skin,
# red mohawk, crimson cloth), the forest trolls (moss green, rust-orange mohawk, ochre and dark leather) and the sand
# trolls (pale dun skin, blue-black mohawk, purple and black); troll_texture.png is the jungle's, and
# troll-forest_texture.png and troll-sand_texture.png are swapped in by the game (TINTS in src/ui/models.ts).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/troll.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/troll.glb, trollaxe.glb, trollhexer.glb (every clip; scripts/build-models.mjs keeps the game's),
# <out>/troll.blend and the three textures. scripts/blender/render.py renders each for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import slim_body, BODY

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Troll_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what a troll doesn't have (kept, hidden, in their own collection) ----
removed = bpy.data.collections.new('removed-original-parts')
bpy.context.scene.collection.children.link(removed)
def set_aside(o):
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o)
    o.hide_render = o.hide_viewport = True
for n in ['Barbarian_Head', 'Barbarian_Hat', 'Barbarian_Cape', 'Barbarian_Round_Shield', 'Mug', '1H_Axe', '1H_Axe_Offhand', '2H_Axe', 'Icosphere']:
    set_aside(bpy.data.objects[n])
removed.hide_render = removed.hide_viewport = True
for pb in rig.pose.bones: pb.custom_shape = None
BASE = []
for a, b in [('Barbarian_Body', 'Troll_Body'), ('Barbarian_ArmLeft', 'Troll_ArmLeft'), ('Barbarian_ArmRight', 'Troll_ArmRight'),
             ('Barbarian_LegLeft', 'Troll_LegLeft'), ('Barbarian_LegRight', 'Troll_LegRight')]:
    bpy.data.objects[a].name = b; BASE.append(bpy.data.objects[b])

# ---- The texture: the Barbarian's atlas (8 x 4 swatches, 128 x 256 px each at 1024), repainted per palette ----
src_img = bpy.data.images['barbarian_texture']
W_, H_ = src_img.size
SRC_PX = np.array(src_img.pixels[:], dtype=np.float32).reshape(H_, W_, 4)  # (row 0 at the bottom; sRGB values)
SW, SH = W_ // 8, H_ // 4
def rect(r, c):  # the swatch's slice (row 0 = the top row of swatches)
    y0 = (3 - r) * SH
    return slice(y0, y0 + SH), slice(c * SW, (c + 1) * SW)
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def ss(e0, e1, x): t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a[None, None] * (1 - t) + b[None, None] * t if np.ndim(a) == 1 else a * (1 - t) + b * t
def blotch(h, w, cells=(6, 12), amt=0.06, seed=0):
    """Low-frequency brush mottling (big soft blotches, nothing that shimmers at a distance)."""
    g = np.random.default_rng(seed).random((cells[1] + 1, cells[0] + 1)).astype(np.float32)
    yi = np.linspace(0, cells[1], h); xi = np.linspace(0, cells[0], w)
    y0 = np.floor(yi).astype(int).clip(0, cells[1] - 1); x0 = np.floor(xi).astype(int).clip(0, cells[0] - 1)
    fy = (yi - y0)[:, None]; fx = (xi - x0)[None, :]
    fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
    a = g[y0][:, x0]; b = g[y0][:, x0 + 1]; c = g[y0 + 1][:, x0]; d = g[y0 + 1][:, x0 + 1]
    n = (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy
    return 1 + (n - 0.5) * 2 * amt

# Swatches. The Barbarian's own, kept on his body: the tunic and sleeves (bare skin now), hands and boots (bare skin:
# hands and two-toed feet), straps, bracers and belt (leather), the trousers (tribal cloth), the fur trims (bone-pale
# wraps), the buckles (bone). New ones for the new parts:
S_TORSO, S_SLEEVE, S_HAND, S_FOOT = (1, 0), (1, 1), (2, 7), (2, 3)
S_STRAP, S_STRAP2, S_TROUSER, S_TRIM, S_BUCKLE = (0, 6), (0, 7), (1, 7), (1, 2), (0, 3)
S_HEAD, S_HAIR, S_TUSK, S_EYE, S_SKIN = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5)
S_LOIN, S_WOOD, S_IRON, S_FEATHER, S_MASK = (1, 3), (1, 4), (1, 5), (1, 6), (2, 0)
S_BONE, S_GUM, S_EARIN, S_SKIRT, S_CLAW = (2, 1), (2, 2), (2, 4), (2, 5), (2, 6)
S_NOSE, S_SHRUNK, S_BEAD, S_PAINTED = (3, 0), (3, 1), (3, 2), (3, 3)

# Fixed colours (the same for every tribe).
TUSK_D, TUSK, TUSK_L = rgb(150, 128, 92), rgb(226, 214, 180), rgb(255, 250, 232)
BONE_D, BONE = rgb(130, 112, 84), rgb(236, 224, 194)
WOOD_D, WOOD = rgb(58, 34, 18), rgb(138, 92, 52)
IRON_D, IRON, IRON_L = rgb(54, 56, 62), rgb(140, 144, 150), rgb(226, 230, 236)
EYE, EYE_D = rgb(255, 214, 70), rgb(210, 90, 10)

# The tribes: skin (dark, mid, light), war paint, mohawk (dark, light), cloth (dark, light), loincloth trim, leather,
# feathers. Picked from the reference sheet: jungle trolls sky-blue with red or blue crests and crimson or indigo
# cloth; forest trolls sage-to-moss green with orange, teal or red crests and ochre or red cloth; sand trolls a pale
# dun with blue-black crests and purple and black cloth.
TRIBES = {
    'jungle': dict(skin=(rgb(46, 98, 128), rgb(104, 172, 204), rgb(176, 226, 240)), paint=rgb(236, 236, 240), paint2=rgb(150, 30, 40),
                   hair=(rgb(110, 14, 10), rgb(236, 64, 38)), cloth=(rgb(76, 14, 18), rgb(170, 42, 40)), trim=rgb(236, 196, 92),
                   leather=(rgb(54, 30, 22), rgb(124, 74, 48)), feather=(rgb(150, 30, 20), rgb(250, 190, 60))),
    'forest': dict(skin=(rgb(60, 84, 40), rgb(126, 156, 84), rgb(196, 214, 150)), paint=rgb(250, 236, 200), paint2=rgb(40, 60, 90),
                   hair=(rgb(120, 40, 8), rgb(240, 126, 36)), cloth=(rgb(70, 52, 20), rgb(158, 128, 52)), trim=rgb(150, 40, 30),
                   leather=(rgb(34, 30, 26), rgb(88, 78, 64)), feather=(rgb(30, 70, 60), rgb(120, 200, 170))),
    'sand': dict(skin=(rgb(120, 98, 70), rgb(200, 172, 128), rgb(240, 220, 178)), paint=rgb(40, 48, 110), paint2=rgb(200, 70, 40),
                 hair=(rgb(14, 18, 50), rgb(60, 90, 190)), cloth=(rgb(44, 22, 60), rgb(118, 68, 150)), trim=rgb(220, 176, 70),
                 leather=(rgb(30, 24, 22), rgb(84, 62, 46)), feather=(rgb(40, 30, 80), rgb(220, 200, 120))),
}

def paint_atlas(T, seed):
    px = SRC_PX.copy()
    rng = np.random.default_rng(seed)
    def recolour(sw, dark, light, mottle=0.0):
        """Keep the swatch's own shading (its gradient and highlight strip), in new colours."""
        ys, xs = rect(*sw); s = SRC_PX[ys, xs, :3]
        lum = s @ np.array([0.3, 0.59, 0.11], dtype=np.float32)
        t = (lum - lum.min()) / max(1e-4, lum.max() - lum.min())
        col = dark[None, None] * (1 - t[..., None]) + light[None, None] * t[..., None]
        if mottle: col = col * blotch(SH, SW, amt=mottle, seed=int(rng.integers(1e6)))[..., None]
        px[ys, xs, :3] = np.clip(col, 0, 1)
    def paint(sw, fn):
        ys, xs = rect(*sw)
        v = np.linspace(0, 1, SH)[:, None, None] * np.ones((1, SW, 1)); u = np.linspace(0, 1, SW)[None, :, None] * np.ones((SH, 1, 1))
        px[ys, xs, :3] = np.clip(np.broadcast_to(fn(u, v), (SH, SW, 3)), 0, 1)
    def mot(a=0.06): return blotch(SH, SW, amt=a, seed=int(rng.integers(1e6)))[..., None]
    SD, SM, SL = T['skin']
    skin = lambda u, v: (mix(SD, SM, ss(0.0, 0.65, v)) + (SL - SM)[None, None] * ss(0.7, 1.0, v) * 0.7) * mot(0.06)
    # Bare skin: the torso and sleeves keep the Barbarian's shading (a lit front and a highlight strip), in skin colours;
    # the torso a little darker down its sides and belly, painted occlusion under the pecs.
    recolour(S_TORSO, SD, SL * 0.95, 0.06); recolour(S_SLEEVE, SD, SL * 0.95, 0.06)
    recolour(S_HAND, SD * 0.9, SM * 1.05, 0.05); recolour(S_FOOT, SD * 0.9, SM, 0.05)
    LD, LL = T['leather']
    recolour(S_STRAP, LD, LL, 0.06); recolour(S_STRAP2, LD * 0.8, LL * 0.85, 0.06)
    CD, CL = T['cloth']
    recolour(S_TROUSER, CD, CL, 0.08)
    recolour(S_TRIM, BONE_D, BONE); recolour(S_BUCKLE, BONE_D, BONE)
    paint(S_SKIN, skin)
    # The head: u from the back of the skull (0) to the brow and muzzle (1), v from under the jaw (0) to the crown (1).
    # Skin, a darker brow band, and war paint: a pale band across the eyes and stripes down the cheeks and muzzle.
    P, P2 = T['paint'], T['paint2']
    def head_fn(u, v):
        col = mix(SD, SM, ss(0.0, 0.55, v)); col = mix(col, SL, ss(0.6, 0.95, v) * 0.35)
        col = col * (0.82 + 0.18 * ss(0.0, 0.4, v)) * mot(0.05)
        band = ss(0.66, 0.72, u) * ss(0.5, 0.55, v) * (1 - ss(0.68, 0.73, v))  # (the band across the eyes)
        col = mix(col, P, band * 0.9)
        stripe = ss(0.74, 0.78, u) * ss(0.12, 0.2, v) * (1 - ss(0.48, 0.52, v)) * ss(0.6, 0.8, np.abs(np.sin(u * 60)))
        col = mix(col, P2, stripe * 0.85)
        return col
    paint(S_HEAD, head_fn)
    paint(S_NOSE, lambda u, v: mix(SD, SM, ss(0, 0.7, v)) * mot(0.04) + (P - SM)[None, None] * 0.0 + 0.08 * ss(0.85, 1, v))
    HD, HL = T['hair']
    # Mohawk: a blade root to tip, dark at the root, a lighter streak and a lit tip, the edges in shadow.
    paint(S_HAIR, lambda u, v: mix(HD, HL, ss(0.05, 0.75, v)) * (1 - 0.35 * ss(0.4, 1, np.abs(u - 0.5) * 2)) + 0.12 * (np.abs(u - 0.42) < 0.05) * ss(0.3, 1, v))
    paint(S_TUSK, lambda u, v: mix(TUSK_D, TUSK, ss(0, 0.5, v)) + (TUSK_L - TUSK)[None, None] * ss(0.75, 1, v) + 0.1 * (np.abs(u - 0.3) < 0.06))
    def eye_fn(u, v):
        d = np.hypot(u - 0.5, v - 0.5) * 2
        col = mix(EYE, EYE_D, ss(0.35, 0.85, d)); col = mix(col, rgb(20, 6, 2), 1 - ss(0.14, 0.22, d))
        return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.62) * 2))
    paint(S_EYE, eye_fn)
    paint(S_GUM, lambda u, v: mix(rgb(40, 8, 14), rgb(120, 40, 50), ss(0, 0.9, v)))
    paint(S_EARIN, lambda u, v: mix(SD * 0.7, SM * 0.9, ss(0, 0.8, v)))
    # The loincloth: the tribe's cloth, a trim band at the hem and a stepped zigzag up the middle.
    TR = T['trim']
    def loin(u, v):
        col = mix(CD, CL, ss(0.0, 0.9, v)) * mot(0.06)
        col = mix(col, TR, (1 - ss(0.08, 0.12, v)) * ss(0.02, 0.04, v))
        zig = np.abs(((v * 6) % 1) - 0.5) * 0.4 + 0.3
        col = mix(col, TR, (np.abs(u - 0.5) < 0.07) * (np.abs(np.abs(u - 0.5) - zig * 0.2) < 0.05) * ss(0.2, 0.3, v))
        return col
    paint(S_LOIN, loin)
    paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 12 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
    paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * mot(0.05) + (IRON_L - IRON)[None, None] * ss(0.8, 0.95, v))
    FD, FL = T['feather']
    paint(S_FEATHER, lambda u, v: mix(FD, FL, ss(0.3, 0.95, v)) * (1 - 0.3 * ss(0.5, 1, np.abs(u - 0.5) * 2)) + 0.1 * (np.abs(u - 0.5) < 0.04))
    # The witch doctor's mask: carved wood, a long face, two big eye holes ringed in paint, a red-painted grin, ridges.
    def mask_fn(u, v):
        col = mix(WOOD_D, rgb(186, 140, 90), ss(0, 0.8, v)) * (0.85 + 0.15 * np.sin(v * 30)) * mot(0.05)
        eyes = 1 - ss(0.08, 0.11, np.hypot((np.abs(u - 0.5) - 0.2) * 1.0, (v - 0.68) * 0.6))
        col = mix(col, P, (1 - ss(0.12, 0.15, np.hypot((np.abs(u - 0.5) - 0.2), (v - 0.68) * 0.6))) * 0.9)
        col = mix(col, rgb(10, 6, 4), eyes)
        grin = (np.abs(v - 0.3 - 0.08 * ((u - 0.5) * 2) ** 2) < 0.035) * (np.abs(u - 0.5) < 0.3)
        col = mix(col, P2, grin * 1.0)
        col = mix(col, rgb(250, 246, 230), ((np.abs(u - 0.5) < 0.025) * ss(0.78, 0.8, v)) * 0.9)
        return col
    paint(S_MASK, mask_fn)
    paint(S_BONE, lambda u, v: mix(BONE_D, BONE, ss(0, 0.6, v)) + 0.08 * ss(0.85, 1, v))
    # The grass skirt: straw blades, dark at the root, lighter streaks, the tribe's trim at the waist.
    paint(S_SKIRT, lambda u, v: mix(rgb(90, 70, 30), rgb(212, 182, 104), ss(0.0, 0.9, 1 - v)) * (0.8 + 0.2 * (np.sin(u * 70) > 0)) * mot(0.05)
          + (TR - rgb(200, 170, 100))[None, None] * ss(0.88, 0.92, v) * 0.8)
    paint(S_CLAW, lambda u, v: mix(rgb(40, 32, 28), rgb(232, 220, 196), ss(0.1, 0.9, v)))
    paint(S_SHRUNK, lambda u, v: mix(rgb(60, 46, 30), rgb(150, 122, 80), ss(0, 0.8, v)) * mot(0.08))
    paint(S_BEAD, lambda u, v: mix(TR * 0.6, TR, ss(0, 0.7, v)) + 0.15 * ss(0.85, 1, v))
    paint(S_PAINTED, lambda u, v: mix(WOOD_D, WOOD, ss(0, 0.8, v)) * (1 - (np.abs(((v * 5) % 1) - 0.5) < 0.12) * 0.0)
          + (P2 - WOOD)[None, None] * (np.abs(((v * 5) % 1) - 0.5) < 0.12))
    return px

ATLASES = {k: paint_atlas(T, seed) for seed, (k, T) in enumerate(TRIBES.items())}
for k, px in ATLASES.items():
    name = 'troll' if k == 'jungle' else f'troll-{k}'
    im = bpy.data.images.new(f'{name}_texture', W_, H_); im.pixels[:] = px.ravel()
    im.filepath_raw = f'{OUT}/{name}_texture.png'; im.file_format = 'PNG'; im.save()
img = bpy.data.images['troll_texture']; img.pack()
mat = bpy.data.materials['barbarian_texture']; mat.name = 'troll'
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img
# The witch doctor's charm: a material of its own, glowing green (its name ends _glow, so the game keeps its light).
glow = bpy.data.materials.new('troll_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.45, 1.0, 0.35, 1)
bsdf.inputs['Emission Color'].default_value = (0.35, 1.0, 0.25, 1)
bsdf.inputs['Emission Strength'].default_value = 3.0
bsdf.inputs['Roughness'].default_value = 1.0

# ---- Faces moved onto other swatches by the bone they follow ----
def move_faces(ob, pick):
    """pick(bone, swatch) -> swatch or None; each face moves (its UVs shifted whole) onto the swatch for its main bone."""
    me = ob.data; uv = me.uv_layers.active.data
    names = {g.index: g.name for g in ob.vertex_groups}
    for p in me.polygons:
        tot = {}
        for vi in p.vertices:
            for g in me.vertices[vi].groups: tot[names[g.group]] = tot.get(names[g.group], 0) + g.weight
        if not tot: continue
        u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
        r, c = 3 - int(v * 4), int(u * 8)
        to = pick(max(tot, key=tot.get), (r, c))
        if not to: continue
        for i in p.loop_indices: uv[i].uv.x += (to[1] - c) / 8; uv[i].uv.y -= (to[0] - r) / 4
# The boots' fur tops are bare shin now (skin), the boots themselves bare feet; the fur cuffs on the forearms become
# bone-pale wraps (left as they are); the right leg's tunic flap (on the leather swatch) stays leather.
for side in ('Left', 'Right'):
    move_faces(bpy.data.objects[f'Troll_Leg{side}'], lambda b, sw: S_SLEEVE if (sw == S_TRIM and b.startswith('lowerleg')) else None)

# ---- The shared slim body, then lankier: longer arms, bigger hands ----
slim_body(rig, BASE, dict(BODY, torso=(0.56, 0.64), limbs=0.62, hands=1.0))
def apply_pose(objs):
    """Bake the rig's current pose into the meshes and make it the rest pose (clearing the pose after)."""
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
STRETCH = {'upperarm': (1, 1.32, 1), 'lowerarm': (1, 1.36, 1), 'wrist': (1.15, 1.15, 1.15), 'hand': (1.4, 1.4, 1.4), 'handslot': (1, 1, 1)}
for side in ('l', 'r'):
    for b, sc in STRETCH.items():
        n = f'{b}.{side}'
        if b != 'upperarm': rig.data.bones[n].inherit_scale = 'NONE'
        rig.pose.bones[n].scale = sc
apply_pose(BASE)
for side in ('l', 'r'):
    for b in STRETCH:
        rig.data.bones[f'{b}.{side}'].inherit_scale = 'FULL'
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local
def bone_tail(n): return rig.matrix_world @ rig.data.bones[n].tail_local
print('TROLL hand.l', tuple(round(x, 3) for x in bone_head('hand.l')), 'tail', tuple(round(x, 3) for x in bone_tail('hand.l')))
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
handslot_l = rig.matrix_world @ rig.data.bones['handslot.l'].matrix_local

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

ROLE_PARTS = {'troll': [], 'trollaxe': [], 'trollhexer': []}
class Part:
    def __init__(self, name, material=None, roles=None):
        self.name, self.verts, self.faces, self.uvs, self.weights = name, [], [], [], []
        self.mat = material or mat; self.roles = roles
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
        for r in (self.roles or ROLE_PARTS): ROLE_PARTS[r].append(ob)
        return ob

def V(*a): return Vector(a)
def blade_geo(part, sw, root, D, Wd, L, w, t=0.03, bend=None, bones=None, profile=(0.4, 0.9, 1.0, 0.72, 0.0)):
    """A blade with thickness (a lock of hair, an ear, a feather, a cloth flap): a diamond section at stations down its
    length, narrowing to a point; `bend` curves it, growing with the square of the distance along."""
    D = D.normalized(); Wd = (Wd - D * Wd.dot(D)).normalized(); N = D.cross(Wd)
    bend = bend if bend is not None else N * -0.08
    st = [0, 0.18, 0.48, 0.8]
    verts = []
    for i, s in enumerate(st):
        C = V(*root) + D * (L * s) + bend * (L * s * s)
        hw, th = w / 2 * profile[i], t / 2 * (1 - 0.6 * s)
        verts += [C - Wd * hw, C + N * th, C + Wd * hw, C - N * th]
    verts.append(V(*root) + D * L + bend * L + Wd * (w / 2 * profile[4])); ti = len(verts) - 1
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

def tube(part, sw, pts, radii, bones, sides=8, v0=0.0, v1=1.0, flat=1.0):
    """A tapered tube through `pts` (a radius may be 0: a point), its UVs wrapped round and down the swatch. `flat`
    squashes its section (1 round, less flatter, across the bend's plane)."""
    verts, faces, fuv, rings = [], [], [], []
    for i, (p, r) in enumerate(zip(pts, radii)):
        p = V(*p)
        d = (V(*pts[min(i + 1, len(pts) - 1)]) - V(*pts[max(i - 1, 0)])).normalized()
        a = d.cross(V(0, 0, 1)) if abs(d.z) < 0.9 else d.cross(V(1, 0, 0)); a.normalize(); b = d.cross(a)
        if r == 0: verts.append(p); rings.append([len(verts) - 1] * sides); continue
        ring = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang) * flat) * r); ring.append(len(verts) - 1)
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

HB = {'head': 1.0}
NECK = bone_head('head')
# The head: a loft of rings along his facing (-Y), from the back of the skull to a jutting muzzle. Each ring (forward
# f, height z above H0, half-width, half-height). Small for his body (a troll's head is narrow), long from back to
# front, the muzzle low and forward.
H0 = NECK + V(0, 0.0, 0.2)
RINGS = [(-0.16, 0.03, 0.06, 0.06), (-0.13, 0.03, 0.115, 0.125), (-0.06, 0.03, 0.145, 0.15), (0.02, 0.01, 0.145, 0.15),
         (0.09, -0.03, 0.125, 0.135), (0.15, -0.07, 0.1, 0.11), (0.2, -0.1, 0.08, 0.085), (0.23, -0.11, 0.06, 0.06)]
TIP = 0.25
head = Part('Troll_Head')
NS = 14
hv, hf = [], []
def h_uv(p):
    f = -(p.y - H0.y); return swatch_uv(S_HEAD, min(1, max(0, (f + 0.16) / (TIP + 0.16))), min(1, max(0, (p.z - (H0.z - 0.26)) / 0.45)))
hv.append(H0 + V(0, 0.18, 0.03))
for f, z, rx, rz in RINGS:
    for k in range(NS):
        a = 2 * math.pi * k / NS
        zz = math.sin(a) * rz * (0.85 if math.sin(a) < 0 else 1.0)
        hv.append(H0 + V(math.cos(a) * rx, -f, z + zz))
hv.append(H0 + V(0, -TIP, -0.11)); tip = len(hv) - 1
rid = lambda i, k: 1 + i * NS + k % NS
for k in range(NS):
    hf.append((0, rid(0, k + 1), rid(0, k)))
    for i in range(len(RINGS) - 1): hf.append((rid(i, k), rid(i, k + 1), rid(i + 1, k + 1), rid(i + 1, k)))
    hf.append((rid(len(RINGS) - 1, k), rid(len(RINGS) - 1, k + 1), tip))
head.add(hv, hf, [[h_uv(hv[x]) for x in f] for f in hf], HB)
# The neck: a thick column down into the shoulders, so the head never floats when it tips.
tube(head, S_SKIN, [tuple(NECK + V(0, 0.04, -0.12)), tuple(NECK + V(0, 0.02, 0.0)), tuple(H0 + V(0, 0.04, -0.06))], [0.12, 0.1, 0.1], {'head': 1.0}, sides=10)
head.build(smooth=True)

face = Part('Troll_Face')
def hp(x, f, z): return tuple(H0 + V(x, -f, z))
# The nose: long and hooked, out from between the brows and down over the mouth like a beak.
tube(face, S_NOSE, [hp(0, 0.13, 0.04), hp(0, 0.22, 0.0), hp(0, 0.3, -0.06), hp(0, 0.33, -0.11), hp(0, 0.31, -0.15)],
     [0.042, 0.045, 0.038, 0.028, 0.0], HB, sides=8, flat=0.8)
for s in (1, -1): ball(face, S_NOSE, hp(s * 0.03, 0.29, -0.1), (0.028, 0.03, 0.026), HB, rings=4, sides=6)  # (nostril wings)
# A heavy brow ridge in a scowl, the inner ends lower; small fierce eyes deep under it.
for s in (1, -1):
    tube(face, S_SKIN, [hp(s * 0.02, 0.15, 0.05), hp(s * 0.08, 0.14, 0.085), hp(s * 0.14, 0.09, 0.09)], [0.03, 0.036, 0.02], HB, sides=6)
    ball(face, S_EYE, hp(s * 0.07, 0.125, 0.04), (0.03, 0.02, 0.022), HB, rings=4, sides=8, front=(s * 0.4, -1, 0))
# The jaw: jutting forward under the nose, the lower lip thrust up over the tusks' roots; a dark mouth between.
tube(face, S_SKIN, [hp(0, 0.02, -0.12), hp(0, 0.14, -0.17), hp(0, 0.25, -0.18), hp(0, 0.29, -0.17)], [0.11, 0.095, 0.07, 0.0], HB, sides=10, flat=0.8)
ball(face, S_GUM, hp(0, 0.22, -0.145), (0.07, 0.05, 0.02), HB, rings=3, sides=8)
# The tusks: great ivory hooks up from the corners of the jaw, curving out and up past the nose.
for s in (1, -1):
    tube(face, S_TUSK, [hp(s * 0.07, 0.21, -0.17), hp(s * 0.1, 0.26, -0.12), hp(s * 0.14, 0.27, -0.04), hp(s * 0.16, 0.24, 0.03)],
         [0.03, 0.026, 0.018, 0.0], HB, sides=7)
# A few teeth along the lower lip.
for k in range(4):
    x = (k - 1.5) * 0.025
    tube(face, S_TUSK, [hp(x, 0.255, -0.165), hp(x, 0.26, -0.14)], [0.01, 0.0], HB, sides=4)
face.build()

# Ears: long and pointed, swept up and out from the sides of the head like horns; thick, the inside darker.
ears = Part('Troll_Ears_L')
ER = H0 + V(0.12, 0.03, 0.02)
blade_geo(ears, S_SKIN, tuple(ER), V(0.75, 0.25, 0.7), V(0, -0.6, 0.6), 0.42, 0.15, t=0.05, bones=HB, bend=V(0.04, 0.04, 0.06),
          profile=(1.0, 1.0, 0.75, 0.42, 0.0))
blade_geo(ears, S_EARIN, tuple(ER + V(0.01, -0.02, 0.01)), V(0.75, 0.22, 0.7), V(0, -0.6, 0.6), 0.32, 0.08, t=0.03, bones=HB, bend=V(0.04, 0.02, 0.06),
          profile=(1.0, 1.0, 0.7, 0.35, 0.0))
ears.build(); ears.build(mirror=True)

# The mohawk: a tall crest of thick locks along the middle of the skull, brow to nape, swept up and back.
hair = Part('Troll_Mohawk')
for k in range(9):
    t = k / 8
    f = 0.11 - 0.27 * t
    z = 0.1 + 0.08 * math.sin(math.pi * min(1, t * 1.25)) - 0.08 * t
    L = 0.26 + 0.2 * math.sin(math.pi * min(1, t * 1.15)) + 0.02 * ((k * 5) % 3)
    D = V(0, 0.2 + 0.9 * t, 1.0 - 0.45 * t)
    blade_geo(hair, S_HAIR, hp(0, f, z + 0.03), D, V(0, 1, 0), L, 0.14, t=0.07, bones=HB, bend=V(0, 0.12 + 0.1 * t, -0.03),
              profile=(0.9, 1.0, 0.9, 0.6, 0.0))
    for s in (1, -1):  # (flanking locks, so it's thick from the front)
        blade_geo(hair, S_HAIR, hp(s * 0.03, f, z), D + V(s * 0.25, 0, 0), V(0, 1, 0), L * 0.8, 0.1, t=0.05, bones=HB, bend=V(s * 0.03, 0.12, -0.03),
                  profile=(0.9, 1.0, 0.85, 0.5, 0.0))
hair.build()

# A necklace of bone beads and big fangs, slung low on the chest.
neck = Part('Troll_Necklace')
for i in range(11):
    a = math.radians(-75 + 150 * i / 10)
    p = V(math.sin(a) * 0.2, -math.cos(a) * 0.17 - 0.03, 1.12 - 0.1 * math.cos(a))
    if i % 2 == 0:
        tube(neck, S_TUSK, [tuple(p), tuple(p + V(0, -0.02, -0.06)), tuple(p + V(0, -0.01, -0.12))], [0.022, 0.017, 0.0], {'chest': 1.0}, sides=5)
    else:
        ball(neck, S_BEAD, tuple(p), 0.026, {'chest': 1.0}, rings=3, sides=6)
neck.build()

# A loincloth: front and back flaps of the tribe's cloth hung from the belt, with a trim at the hem.
loin = Part('Troll_Loincloth')
blade_geo(loin, S_LOIN, (0, -0.2, 0.66), V(0, -0.08, -1), V(1, 0, 0), 0.4, 0.3, t=0.04, bones={'hips': 1.0}, bend=V(0, -0.04, 0),
          profile=(1.0, 1.0, 0.95, 0.85, 0.6))
blade_geo(loin, S_LOIN, (0, 0.2, 0.66), V(0, 0.08, -1), V(1, 0, 0), 0.36, 0.3, t=0.04, bones={'hips': 1.0}, bend=V(0, 0.04, 0),
          profile=(1.0, 1.0, 0.95, 0.85, 0.6))
loin.build()

# Hands: KayKit's round mitts cut away (every face that follows the hand bone), and a troll's hand built in their
# place: a broad, flat palm, three long thick fingers curled into a loose grip with a claw on each, and a thumb across
# the front, so they read as big clawed hands, not balls. (Measured from the mitt: HAND_DBG prints its extent.)
import bmesh as _bm
HL0, HL1 = bone_head('hand.l'), bone_tail('hand.l')
for side in ('Left', 'Right'):
    ob = bpy.data.objects[f'Troll_Arm{side}']; me = ob.data
    names = {g.index: g.name for g in ob.vertex_groups}
    if os.environ.get('HAND_DBG') and side == 'Left':
        hv = [ob.matrix_world @ v.co for v in me.vertices if any(names[g.group].startswith('hand') and g.weight > 0.5 for g in v.groups)]
        print('HAND extent', [round(min(p[i] for p in hv), 3) for i in range(3)], [round(max(p[i] for p in hv), 3) for i in range(3)])
    bm = _bm.new(); bm.from_mesh(me); dl = bm.verts.layers.deform.active
    cut = []
    for f in bm.faces:
        tot = {}
        for v in f.verts:
            for gi, w in v[dl].items(): tot[names[gi]] = tot.get(names[gi], 0) + w
        if tot and max(tot, key=tot.get).startswith('hand'): cut.append(f)
    _bm.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(me); bm.free()
hand = Part('Troll_Hand_L')
HB_L = {'hand.l': 1.0}
W0 = HL0 + V(-0.03, 0, 0)  # (the wrist, inside the bracer's cuff)
# the palm: a thick, broad slab from the wrist out, wider than the wrist, flat top to bottom
tube(hand, S_HAND, [tuple(W0), tuple(W0 + V(0.06, 0, 0)), tuple(W0 + V(0.13, 0, -0.005)), tuple(W0 + V(0.17, 0, -0.01))], [0.055, 0.075, 0.085, 0.07], HB_L, sides=8, flat=0.55)
# three fingers out from the knuckles, curling down and back into a loose fist, a claw on each
for k, dy in enumerate((-0.055, 0.0, 0.055)):
    L = 1.0 if k == 1 else 0.9
    k0 = W0 + V(0.16, dy, -0.005)
    pts = [k0, k0 + V(0.07 * L, dy * 0.15, -0.015), k0 + V(0.11 * L, dy * 0.2, -0.07), k0 + V(0.08 * L, dy * 0.2, -0.13)]
    tube(hand, S_HAND, [tuple(p) for p in pts], [0.032, 0.03, 0.027, 0.024], HB_L, sides=6)
    c0 = pts[-1]
    tube(hand, S_CLAW, [tuple(c0 + V(0.01, 0, 0)), tuple(c0 + V(-0.03, 0, -0.04)), tuple(c0 + V(-0.08, 0, -0.05))], [0.021, 0.015, 0.0], HB_L, sides=5)
# the thumb: from the palm's front edge, forward and in, across the fingers
t0 = W0 + V(0.05, -0.06, -0.01)
tpts = [t0, t0 + V(0.05, -0.05, -0.03), t0 + V(0.1, -0.05, -0.07)]
tube(hand, S_HAND, [tuple(p) for p in tpts], [0.032, 0.028, 0.024], HB_L, sides=6)
tube(hand, S_CLAW, [tuple(tpts[-1] + V(0.01, 0, 0)), tuple(tpts[-1] + V(0.03, 0.02, -0.04)), tuple(tpts[-1] + V(0.03, 0.05, -0.07))], [0.019, 0.013, 0.0], HB_L, sides=5)
hand.verts = [W0 + (p - W0) * 1.3 for p in hand.verts]  # (big hands: a troll's are huge)
hand.build(smooth=True); hand.build(mirror=True, smooth=True)
# Claws on each foot's two big toes.
claws = Part('Troll_Claws_L')
TOE = bone_tail('toes.l')
for dx in (-0.045, 0.045):
    p0 = V(TOE.x + dx, TOE.y + 0.02, 0.05)
    tube(claws, S_CLAW, [tuple(p0), tuple(p0 + V(dx * 0.2, -0.06, -0.005)), tuple(p0 + V(dx * 0.3, -0.1, -0.04))], [0.026, 0.02, 0.0], {'toes.l': 1.0}, sides=5)
claws.build(); claws.build(mirror=True)

# ---- Each role's kit ----
def hl(M, x, y, z): return tuple(M @ V(x, y, z))  # (in a hand's weapon slot: +Y out of the fist, the way KayKit's axes point)
RH = {'hand.r': 1.0}
# The headhunter: a long spear (a dark shaft, a leather grip, a broad leaf blade of iron bound on with red cloth, a
# tassel of feathers below the blade); a carved bone pauldron with a tusk on his left shoulder.
# (Tilted in the fist, so it's held pointing up and out rather than trailing on the ground as KayKit's 2H weapons do.)
SPEAR_M = handslot_mw @ Matrix.Rotation(math.radians(float(os.environ.get('SPEAR_TILT', '50'))), 4, 'X')
spear = Part('Troll_Spear', roles=['troll'])
tube(spear, S_WOOD, [hl(SPEAR_M, 0, -0.75, 0), hl(SPEAR_M, 0, 0.2, 0), hl(SPEAR_M, 0, 1.15, 0)], [0.028, 0.03, 0.028], RH, sides=6)
tube(spear, S_STRAP, [hl(SPEAR_M, 0, -0.12, 0), hl(SPEAR_M, 0, 0.14, 0)], [0.036, 0.036], RH, sides=6)
tube(spear, S_LOIN, [hl(SPEAR_M, 0, 1.1, 0), hl(SPEAR_M, 0, 1.2, 0)], [0.04, 0.04], RH, sides=6)
blade_geo(spear, S_IRON, hl(SPEAR_M, 0, 1.17, 0), SPEAR_M.to_3x3() @ V(0, 1, 0), SPEAR_M.to_3x3() @ V(1, 0, 0), 0.42, 0.16, t=0.04,
          bones=RH, bend=V(0, 0, 0), profile=(0.5, 0.95, 1.0, 0.6, 0.0))
for k, a in enumerate((0, 2.1, 4.2)):
    o = SPEAR_M.to_3x3() @ V(math.cos(a), 0, math.sin(a))
    blade_geo(spear, S_FEATHER, hl(SPEAR_M, 0, 1.06, 0), SPEAR_M.to_3x3() @ V(0, -1, 0) + o * 0.35, o, 0.24, 0.07, t=0.03, bones=RH,
              bend=V(0, 0, -0.04), profile=(0.6, 1.0, 1.0, 0.7, 0.0))
blade_geo(spear, S_IRON, hl(SPEAR_M, 0, -0.73, 0), SPEAR_M.to_3x3() @ V(0, -1, 0), SPEAR_M.to_3x3() @ V(1, 0, 0), 0.12, 0.06, t=0.04,
          bones=RH, bend=V(0, 0, 0), profile=(1.0, 1.0, 0.8, 0.5, 0.0))
spear.build()
pad = Part('Troll_Pauldron', roles=['troll'])
SH_L = bone_head('upperarm.l')
ball(pad, S_BONE, tuple(SH_L + V(0.05, 0, 0.08)), (0.15, 0.15, 0.07), {'upperarm.l': 1.0}, rings=4, sides=10)
tube(pad, S_TUSK, [tuple(SH_L + V(0.08, 0.02, 0.12)), tuple(SH_L + V(0.12, 0.04, 0.24)), tuple(SH_L + V(0.06, 0.08, 0.34))], [0.035, 0.024, 0.0], {'upperarm.l': 1.0}, sides=6)
pad.build()

# The axe thrower: a throwing axe in his fist (a short wrapped haft, a broad bearded blade, a bone spike behind), and
# three more slung across his back, heads up over his shoulders.
def axe(part, M, bones, s=1.0):
    tube(part, S_WOOD, [hl(M, 0, -0.1 * s, 0), hl(M, 0, 0.2 * s, 0), hl(M, 0, 0.56 * s, 0)], [0.026 * s, 0.028 * s, 0.03 * s], bones, sides=6)
    tube(part, S_STRAP, [hl(M, 0, -0.06 * s, 0), hl(M, 0, 0.12 * s, 0)], [0.034 * s, 0.034 * s], bones, sides=6)
    # the blade: a thick fan out to one side (+X of the slot, as KayKit's axes), its edge a broad curve
    R = M.to_3x3()
    c = V(*hl(M, 0, 0.47 * s, 0))
    edge = [V(0.26, 0.2 * k - 0.0, 0) for k in (-1, -0.5, 0, 0.5, 1)]
    edge = [V(0.2 + 0.06 * math.cos(k * 0.9), 0.17 * k, 0) * s for k in (-1, -0.5, 0, 0.5, 1)]
    root = [V(0.02, -0.05, 0) * s, V(0.02, 0.07, 0) * s]
    verts = []
    for th in (0.025 * s, -0.025 * s):
        for p in root + edge: verts.append(c + R @ (p + V(0, 0, th * (0.3 if p in edge else 1))))
    n = len(root) + len(edge)
    faces, fuv = [], []
    order = [0] + [2, 3, 4, 5, 6] + [1]  # round the outline
    ring = [order[i] for i in range(len(order))]
    for side in (0, 1):
        o = side * n
        for i in range(1, len(ring) - 1):
            f = (o + ring[0], o + ring[i], o + ring[i + 1]) if side == 0 else (o + ring[0], o + ring[i + 1], o + ring[i])
            faces.append(f); fuv.append([swatch_uv(S_IRON, 0.5, 0.3), swatch_uv(S_IRON, 0.2, 0.9), swatch_uv(S_IRON, 0.8, 0.9)])
    for i in range(len(ring)):
        a, b = ring[i], ring[(i + 1) % len(ring)]
        faces.append((a, b, b + n, a + n)); fuv.append([swatch_uv(S_IRON, 0.5, 0.95)] * 4)
    part.add(verts, faces, fuv, bones)
    tube(part, S_BONE, [hl(M, -0.02 * s, 0.47 * s, 0), hl(M, -0.12 * s, 0.5 * s, 0), hl(M, -0.2 * s, 0.56 * s, 0)], [0.03 * s, 0.022 * s, 0.0], bones, sides=5)
thrower = Part('Troll_Axe', roles=['trollaxe'])
axe(thrower, handslot_mw, RH)
thrower.build()
quiver = Part('Troll_AxeSling', roles=['trollaxe'])
CH = bone_head('chest')
tube(quiver, S_STRAP, [tuple(CH + V(-0.18, 0.2, -0.25)), tuple(CH + V(0.0, 0.22, -0.05)), tuple(CH + V(0.2, 0.18, 0.18))], [0.05, 0.05, 0.05], {'chest': 1.0}, sides=6)
for k, (dx, tilt) in enumerate([(-0.12, -0.35), (0.0, 0.0), (0.12, 0.35)]):
    M = Matrix.Translation(CH + V(dx, 0.24, -0.22)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix(((0, -1, 0, 0), (0, 0, 1, 0), (1, 0, 0, 0), (0, 0, 0, 1)))
    M = Matrix.Translation(CH + V(dx, 0.24, -0.3)) @ Matrix.Rotation(tilt, 4, 'Y') @ Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    axe(quiver, M, {'chest': 1.0}, 0.8)
quiver.build()

# The witch doctor: a tall carved mask over his face (the tusks and ears still showing past it, the mohawk over it), a
# grass skirt, and a crooked staff in his right hand with a shrunken head hung from it, feathers, and a glowing charm.
mask = Part('Troll_Mask', roles=['trollhexer'])
MC = H0 + V(0, -0.37, -0.03)
mv, mf, muv = [], [], []
COLS, ROWS = 6, 5
for j in range(ROWS + 1):
    for i in range(COLS + 1):
        u, v = i / COLS, j / ROWS
        x = (u - 0.5) * 0.3 * (1 - 0.25 * (1 - v)); z = -0.24 + v * 0.62
        y = -0.03 * math.cos((u - 0.5) * math.pi) + 0.08 * (u - 0.5) ** 2 * 4 - 0.02 * math.sin(v * math.pi)
        mv.append(MC + V(x, y, z)); muv.append((u, v))
for j in range(ROWS):
    for i in range(COLS):
        a = j * (COLS + 1) + i
        mf.append((a, a + 1, a + COLS + 2, a + COLS + 1))
n0 = len(mv)
mv += [p + V(0, 0.05, 0) for p in mv[:n0]]; muv += muv[:n0]
for j in range(ROWS):
    for i in range(COLS):
        a = n0 + j * (COLS + 1) + i
        mf.append((a, a + COLS + 1, a + COLS + 2, a + 1))
edge = [j * (COLS + 1) for j in range(ROWS + 1)] + [ROWS * (COLS + 1) + i for i in range(1, COLS + 1)] + \
       [j * (COLS + 1) + COLS for j in range(ROWS - 1, -1, -1)] + [i for i in range(COLS - 1, 0, -1)]
for k in range(len(edge)):
    a, b = edge[k], edge[(k + 1) % len(edge)]
    mf.append((a, a + n0, b + n0, b))
mask.add(mv, mf, [[swatch_uv(S_MASK, *muv[x]) for x in f] for f in mf], HB)
# carved horns on top of the mask
for s in (1, -1):
    tube(mask, S_PAINTED, [tuple(MC + V(s * 0.1, 0.0, 0.34)), tuple(MC + V(s * 0.16, 0.02, 0.48)), tuple(MC + V(s * 0.12, 0.05, 0.6))], [0.04, 0.03, 0.0], HB, sides=6)
mask.build()
skirt = Part('Troll_Skirt', roles=['trollhexer'])
for i in range(16):
    a = 2 * math.pi * (i + 0.5) / 16; rad = V(math.sin(a), -math.cos(a), 0)
    L = 0.5 + 0.06 * ((i * 7) % 3)
    blade_geo(skirt, S_SKIRT, tuple(V(0, 0.0, 0.68) + rad * 0.2), rad * 0.3 + V(0, 0, -1), rad.cross(V(0, 0, 1)), L, 0.17, t=0.04,
              bones={'hips': 1.0}, bend=rad * 0.08, profile=(0.95, 1.0, 1.0, 0.8, 0.0))
skirt.build()
staff = Part('Troll_Staff', roles=['trollhexer'])
STAFF_M = handslot_mw @ Matrix.Rotation(math.radians(115), 4, 'X')  # (tilted in the fist to stand upright, as a staff is held)
def sp(y, x=0.0, z=0.0): return hl(STAFF_M, x, y, z)
tube(staff, S_WOOD, [sp(-0.55), sp(-0.1, 0.02), sp(0.4, -0.02), sp(0.9, 0.03), sp(1.2, 0.0), sp(1.3, -0.08), sp(1.32, -0.16)],
     [0.03, 0.034, 0.032, 0.034, 0.036, 0.03, 0.0], RH, sides=6)
for k in range(5):  # beads and feathers bound below the head
    tube(staff, S_BEAD if k % 2 else S_LOIN, [sp(1.0 + 0.04 * k), sp(1.03 + 0.04 * k)], [0.045, 0.045], RH, sides=6)
for k, a in enumerate((0.4, 2.5, 4.6)):
    o = STAFF_M.to_3x3() @ V(math.cos(a), 0, math.sin(a))
    blade_geo(staff, S_FEATHER, sp(1.0), STAFF_M.to_3x3() @ V(0, -1, 0) + o * 0.4, o, 0.26, 0.07, t=0.03, bones=RH,
              bend=V(0, 0, -0.04), profile=(0.6, 1.0, 1.0, 0.7, 0.0))
# the shrunken head, hung on a cord from the crook
hc = V(*sp(1.08, -0.2))
tube(staff, S_STRAP, [sp(1.28, -0.16), sp(1.14, -0.2)], [0.008, 0.008], RH, sides=4)
ball(staff, S_SHRUNK, tuple(hc), (0.065, 0.06, 0.08), RH, rings=5, sides=8)
for s in (1, -1):
    tube(staff, S_HAIR, [tuple(hc + V(s * 0.02, 0, 0.06)), tuple(hc + V(s * 0.05, 0.02, -0.08)), tuple(hc + V(s * 0.06, 0.03, -0.2))], [0.02, 0.016, 0.0], RH, sides=4)
staff.build()
charm = Part('Troll_Charm', glow, roles=['trollhexer'])
ball(charm, S_EYE, sp(1.25, 0.02), 0.075, RH, rings=5, sides=8)
charm.build(smooth=True)

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    """Rotate a bone about the world's X axis (positive leans it forward), set in its own frame."""
    M = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ R @ M).to_quaternion()
bend('spine', 20); bend('chest', 16); bend('head', -30)
TROLL = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Troll')]
apply_pose(TROLL)
rig.data.pose_position = 'POSE'

for role, parts in ROLE_PARTS.items():
    shown = set(BASE) | {o for o in TROLL if not any(o in p for p in ROLE_PARTS.values()) or o in parts}
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in shown)
    print('TROLL', role, 'triangles', tris)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/troll.blend')

# ---- Export: for each role, the rig, the body and that role's kit, and every clip ----
for role, parts in ROLE_PARTS.items():
    others = {o for r, p in ROLE_PARTS.items() if r != role for o in p} - set(parts)
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in TROLL:
        if o not in others: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{role}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('TROLL exported', f'{OUT}/{role}.glb', os.path.getsize(f'{OUT}/{role}.glb'))
