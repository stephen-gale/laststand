# Builds the ogres (mobs/ogre source GLBs) in Blender, headless, from KayKit's Barbarian: his rig, body, arms and legs,
# and every one of the Adventurers' animations, kept; his head, bear hat, cape, shield, mug and axes set aside.
# A Classic ogre: the Barbarian's own body blown up (torso, arms, legs and hands pushed out from their bones, so the
# joints still bend cleanly) and new low-poly bulk weighted to the same bones: a great pot belly hanging over the
# belt, a broad chest, a hump of trapezius rising behind the head, round shoulders with painted swirl tattoos, huge
# forearms and fists, thick legs and big flat three-toed feet. A small head of his own sunk low and forward between
# the shoulders (a heavy brow, a broad pug nose, small eyes in a band of war paint, a wide underbite with two short
# tusks, little ears, a single bone horn from the forehead), striped cloth bracers and a loincloth with a long front
# flap on a rope belt. Then he's hunched (spine and chest bent forward, the head tipped back up), made the rest pose,
# so every clip plays hunched. (Reference brief: mobs/ogre/reference-brief.md on the models branch.)
#
# One body, two roles, as the trolls: the script builds the body once and writes a GLB for each role, each with only
# its own kit shown, so a change to the body carries to both.
#   ogre.glb       the Ogre Bruiser: one head, a great iron-bound wooden maul in one fist
#   ogremage.glb   the Ogre Twinmage: two heads side by side, a robe's mantle over one shoulder and a sash across the
#                  belly, a long robe flap, a gnarled staff with a glowing ember; blue-skinned, as ogre magi are
# The heads are pieces of their own, not the shared humanoid head: an ogre's face is a brute's, not a person's.
# The body is not slimmed (scripts/blender/body.py): the bulk is the point.
#
# Palettes (material only, the same meshes), each a whole atlas: ogre_texture.png (The Highbough Wilds' ogres: tan-gold skin,
# royal blue bands and loincloth with white stripes, blue tattoos and war paint), ogremage_texture.png (the magi: blue
# skin, a crimson robe with gold trim), and two colour variants for later: ogre-variant-a (bone-white skin, red bands,
# as the desert clans) and ogre-variant-b (red skin, charcoal bands, as the fire clans).
#
#   pip install bpy   (Python 3.11; Blender 5.0 as a module, renders with Cycles on the CPU)
#   python scripts/blender/ogre.py <KayKit Adventurers dir> <out dir>
#
# Writes <out>/ogre.glb and ogremage.glb (every clip; scripts/build-models.mjs keeps the game's), <out>/ogre.blend and
# the atlases. scripts/blender/render.py renders each for checking.
import bpy, bmesh, math, sys, os
import numpy as np
from mathutils import Vector, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']
rig.name = 'Ogre_Rig'
if rig.animation_data: rig.animation_data.action = None  # (the importer leaves a clip on the rig)
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()

# ---- Set aside what an ogre doesn't have (kept, hidden, in their own collection) ----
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
for a, b in [('Barbarian_Body', 'Ogre_Body'), ('Barbarian_ArmLeft', 'Ogre_ArmLeft'), ('Barbarian_ArmRight', 'Ogre_ArmRight'),
             ('Barbarian_LegLeft', 'Ogre_LegLeft'), ('Barbarian_LegRight', 'Ogre_LegRight')]:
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

# Swatches. The Barbarian's own, kept on his body: the tunic and sleeves (bare skin now), hands and boots (bare skin),
# the leather straps, belt and bracers (skin: an ogre goes bare), the trousers (skin: bare legs), the fur trims (skin), the
# buckles (bone). New ones for the new parts:
S_TORSO, S_SLEEVE, S_HAND, S_FOOT = (1, 0), (1, 1), (2, 7), (2, 3)
S_STRAP, S_STRAP2, S_TROUSER, S_TRIM, S_BUCKLE = (0, 6), (0, 7), (1, 7), (1, 2), (0, 3)
S_HEAD, S_HORN, S_TUSK, S_EYE, S_SKIN = (0, 0), (0, 1), (0, 2), (0, 4), (0, 5)
S_LOIN, S_WOOD, S_IRON, S_BAND, S_TATTOO = (1, 3), (1, 4), (1, 5), (1, 6), (2, 0)
S_NOSE, S_GUM, S_ROPE, S_ROBE, S_NAIL = (2, 1), (2, 2), (2, 4), (2, 5), (2, 6)
S_BELLY, S_TRIMG, S_WOOD2, S_DARK = (3, 0), (3, 1), (3, 2), (3, 3)

# Fixed colours (the same for every palette).
TUSK_D, TUSK, TUSK_L = rgb(150, 128, 92), rgb(232, 220, 186), rgb(255, 250, 232)
HORN_D, HORN, HORN_L = rgb(96, 70, 44), rgb(214, 196, 158), rgb(252, 244, 220)
WOOD_D, WOOD, WOOD_L = rgb(70, 40, 22), rgb(150, 98, 60), rgb(204, 150, 100)
IRON_D, IRON, IRON_L = rgb(48, 50, 58), rgb(126, 130, 140), rgb(220, 224, 232)
ROPE_D, ROPE = rgb(110, 84, 44), rgb(214, 182, 112)

# The palettes: skin (dark, mid, light), cloth (dark, mid), stripe, tattoo/war paint, eye, robe (dark, mid), trim.
# Picked from the reference sheet: the commonest Classic ogre is tan-gold with royal blue bands and loincloth (white
# stripes) and blue tattoos; the magi are blue; the desert clans bone-white with red; the fire clans red.
PALETTES = {
    'ogre': dict(skin=(rgb(104, 66, 26), rgb(200, 150, 74), rgb(246, 210, 136)), cloth=(rgb(18, 28, 86), rgb(44, 70, 170)), stripe=rgb(236, 236, 244),
                 paint=rgb(40, 84, 176), eye=rgb(255, 210, 60), robe=(rgb(110, 18, 20), rgb(196, 50, 38)), trim=rgb(236, 190, 80)),
    'ogremage': dict(skin=(rgb(26, 50, 110), rgb(70, 118, 196), rgb(150, 192, 240)), cloth=(rgb(110, 18, 20), rgb(196, 50, 38)), stripe=rgb(236, 190, 80),
                     paint=rgb(236, 150, 40), eye=rgb(255, 230, 120), robe=(rgb(110, 18, 20), rgb(200, 54, 40)), trim=rgb(240, 196, 84)),
    'ogre-variant-a': dict(skin=(rgb(150, 134, 108), rgb(222, 210, 184), rgb(250, 244, 226)), cloth=(rgb(100, 18, 14), rgb(196, 52, 34)), stripe=rgb(240, 160, 70),
                           paint=rgb(190, 50, 34), eye=rgb(255, 120, 40), robe=(rgb(30, 40, 90), rgb(60, 80, 170)), trim=rgb(236, 190, 80)),
    'ogre-variant-b': dict(skin=(rgb(120, 26, 14), rgb(206, 70, 42), rgb(246, 142, 96)), cloth=(rgb(24, 22, 24), rgb(70, 64, 66)), stripe=rgb(220, 170, 70),
                           paint=rgb(30, 24, 24), eye=rgb(255, 240, 140), robe=(rgb(40, 30, 20), rgb(100, 80, 50)), trim=rgb(220, 170, 70)),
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
    SD, SM, SL = T['skin']; CD, CM = T['cloth']; ST, P, RD, RM, TR = T['stripe'], T['paint'], *T['robe'], T['trim']
    # Bare skin (a ball's swatch: v from its bottom (0) to its top (1)): darker underneath, lit on top, painted
    # occlusion at the very bottom, a soft highlight high up.
    skin = lambda u, v: (mix(SD, SM, ss(0.05, 0.7, v)) + (SL - SM)[None, None] * ss(0.68, 0.95, v) * 0.6) * mot(0.06)
    recolour(S_TORSO, SD, SL * 0.95, 0.06); recolour(S_SLEEVE, SD, SL * 0.95, 0.06); recolour(S_TROUSER, SD, SM, 0.06)
    recolour(S_HAND, SD * 0.9, SM * 1.02, 0.05); recolour(S_FOOT, SD * 0.85, SM * 0.95, 0.05); recolour(S_TRIM, SD, SM, 0.05)
    recolour(S_STRAP, SD, SM, 0.05); recolour(S_STRAP2, SD, SM, 0.05); recolour(S_BUCKLE, HORN_D, HORN)
    paint(S_SKIN, skin)
    # The belly: the same skin, a navel and a dark crease where it hangs over the belt (its bottom).
    paint(S_BELLY, lambda u, v: skin(u, v) * (1 - 0.35 * (1 - ss(0.12, 0.3, v))) * (1 - 0.5 * (1 - ss(0.0, 0.03, np.hypot((u - 0.25) * 2.2, (v - 0.36))))))
    # Shoulders: skin with a swirl tattoo on the outside (u = 0.5 faces out, v = 0.5 its middle).
    def tattoo(u, v):
        col = skin(u, v)
        x, y = (u - 0.5) * 4.0, (v - 0.55) * 2.2
        r, a = np.hypot(x, y), np.arctan2(y, x)
        spiral = np.abs(((r * 3.2 - a / (2 * np.pi)) % 1.0) - 0.5) < 0.17
        return mix(col, P, (spiral * (r < 0.95) * (r > 0.08)) * 0.9)
    paint(S_TATTOO, tattoo)
    # The head (a ball's wrap: u = 0.25 faces forward, v up): skin, a darker crown, a band of war paint across the eyes.
    def head_fn(u, v):
        col = skin(u, v) * (0.85 + 0.15 * ss(0.1, 0.5, v))
        band = (1 - ss(0.16, 0.2, np.abs(u - 0.25))) * ss(0.4, 0.44, v) * (1 - ss(0.62, 0.66, v))
        stripe = (1 - ss(0.025, 0.045, np.abs(u - 0.25))) * ss(0.6, 0.62, v) * (1 - ss(0.86, 0.9, v))  # (up the brow)
        return mix(col, P, np.maximum(band, stripe) * 0.9)
    paint(S_HEAD, head_fn)
    paint(S_NOSE, lambda u, v: mix(SD * 0.9, SM, ss(0, 0.7, v)) * mot(0.04) + 0.06 * ss(0.8, 1, v))
    paint(S_HORN, lambda u, v: mix(HORN_D, HORN, ss(0.05, 0.45, v)) + (HORN_L - HORN)[None, None] * ss(0.7, 1, v) * 0.8
          - 0.12 * ((np.abs(((v * 6) % 1) - 0.5) < 0.06) * (v < 0.7)))
    paint(S_TUSK, lambda u, v: mix(TUSK_D, TUSK, ss(0, 0.5, v)) + (TUSK_L - TUSK)[None, None] * ss(0.75, 1, v) + 0.1 * (np.abs(u - 0.3) < 0.06))
    E = T['eye']
    def eye_fn(u, v):
        d = np.hypot(u - 0.5, v - 0.5) * 2
        col = mix(E, E * 0.6, ss(0.35, 0.85, d)); col = mix(col, rgb(20, 6, 2), 1 - ss(0.14, 0.22, d))
        return mix(col, rgb(255, 255, 240), 1 - ss(0.05, 0.1, np.hypot(u - 0.42, v - 0.62) * 2))
    paint(S_EYE, eye_fn)
    paint(S_GUM, lambda u, v: mix(rgb(40, 8, 14), rgb(120, 40, 50), ss(0, 0.9, v)))
    # Cloth bands (bracers; a tube's swatch: v along it, u round it): the clan's colour with two pale stripes.
    def band(u, v):
        col = mix(CD, CM, 0.6 + 0.4 * np.cos((u - 0.5) * 2 * np.pi)) * mot(0.04)
        stripes = (np.abs(v - 0.3) < 0.07) | (np.abs(v - 0.7) < 0.07)
        return mix(col, ST, stripes * 0.9) * (0.75 + 0.25 * ss(0.0, 0.12, v) * (1 - ss(0.88, 1.0, v)))
    paint(S_BAND, band)
    # The loincloth flap (root v = 0 at the belt, down to its hem): cloth, a pale stripe up each edge, a dark hem.
    def loin(u, v):
        col = mix(CM, CD, ss(0.0, 0.9, v)) * mot(0.06)
        col = mix(col, ST, ((np.abs(u - 0.5) > 0.3) & (np.abs(u - 0.5) < 0.4)) * 0.85)
        return col * (1 - 0.35 * ss(0.85, 1.0, v))
    paint(S_LOIN, loin)
    def robe(u, v):
        col = mix(RM, RD, ss(0.0, 1.0, v)) * mot(0.07)
        col = mix(col, TR, ((np.abs(u - 0.5) > 0.36) | (v > 0.9)) * 0.9)  # (gold trim at the edges and hem)
        return col
    paint(S_ROBE, robe)
    paint(S_TRIMG, lambda u, v: mix(TR * 0.6, TR, ss(0, 0.7, v)) + 0.15 * ss(0.85, 1, v))
    paint(S_WOOD, lambda u, v: mix(WOOD_D, WOOD, 0.5 + 0.5 * np.sin(u * 12 + np.sin(v * 9) * 1.5)) * (0.75 + 0.25 * ss(0, 0.6, v)))
    paint(S_WOOD2, lambda u, v: (mix(WOOD_D, WOOD_L, 0.45 + 0.4 * np.sin(v * 22 + np.sin(u * 7) * 2)) * mot(0.06)))  # (end grain, the maul's faces)
    paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * mot(0.05) + (IRON_L - IRON)[None, None] * ss(0.8, 0.95, v))
    paint(S_ROPE, lambda u, v: mix(ROPE_D, ROPE, 0.5 + 0.5 * np.sin((u * 2 + v * 14) * math.pi * 2)))
    paint(S_NAIL, lambda u, v: mix(rgb(60, 46, 40), rgb(200, 186, 160), ss(0.1, 0.9, v)))
    paint(S_DARK, lambda u, v: mix(rgb(14, 10, 10), rgb(46, 34, 30), ss(0, 1, v)))
    return px

ATLASES = {k: paint_atlas(T, seed) for seed, (k, T) in enumerate(PALETTES.items())}
for k, px in ATLASES.items():
    im = bpy.data.images.new(f'{k}_texture', W_, H_); im.pixels[:] = px.ravel()
    im.filepath_raw = f'{OUT}/{k}_texture.png'; im.file_format = 'PNG'; im.save()
img = bpy.data.images['ogre_texture']; img.pack()
bpy.data.images['ogremage_texture'].pack()
mat = bpy.data.materials['barbarian_texture']; mat.name = 'ogre'
TEX = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE'); TEX.image = img
# The twinmage's ember: a material of its own, glowing (its name ends _glow, so the game keeps its light).
glow = bpy.data.materials.new('ogre_glow'); glow.use_nodes = True
bsdf = glow.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (1.0, 0.55, 0.15, 1)
bsdf.inputs['Emission Color'].default_value = (1.0, 0.45, 0.1, 1)
bsdf.inputs['Emission Strength'].default_value = 3.0
bsdf.inputs['Roughness'].default_value = 1.0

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
def swatch_uv(sw, u, v):
    r, c = sw
    return ((c + 0.04 + 0.92 * u) / 8, (3 - r + 0.02 + 0.96 * v) / 4)

ROLE_PARTS = {'ogre': [], 'ogremage': []}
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


# ---- The Barbarian's own body, blown up round its bones (so it still bends at the joints as before) ----
def inflate(objs, torso=(1.0, 1.0), limbs=1.0, hands=1.0):
    rw = rig.matrix_world
    bones = {bn.name: (rw @ bn.head_local, rw @ bn.tail_local) for bn in rig.data.bones}
    axis = bones['hips'][0]
    def tf(p): return Vector((axis.x + (p.x - axis.x) * torso[0], axis.y + (p.y - axis.y) * torso[1], p.z))
    def limb(name, k):
        a, t = bones[name]; d = t - a; L = d.length_squared
        def f(p):
            s = max(0.0, min(1.0, (p - a).dot(d) / L)) if L > 1e-9 else 0.0
            c = a + d * s
            return c + (p - c) * k
        return f
    def shaper(name):
        base = name.split('.')[0]
        if base in ('hips', 'spine', 'chest'): return tf
        if base in ('upperarm', 'lowerarm', 'upperleg', 'lowerleg'): return limb(name, limbs)
        if base in ('wrist', 'hand', 'foot', 'toes'): return limb(name, hands)
        return None
    for o in objs:
        mw, mi = o.matrix_world.copy(), o.matrix_world.inverted()
        groups = {g.index: shaper(g.name) for g in o.vertex_groups}
        for v in o.data.vertices:
            p = mw @ v.co; out = Vector(p)
            for g in v.groups:
                f = groups.get(g.group)
                if f and g.weight > 0: out += (f(p) - p) * g.weight
            v.co = mi @ out
        o.data.update()
# The tunic's fur hem would poke out under the belly: its faces go (the belly and loincloth cover the gap).
def drop_faces(ob, keep):
    me = ob.data; uv = me.uv_layers.active.data; mw = ob.matrix_world
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); uvl = bm.loops.layers.uv.active
    gone = []
    for f in bm.faces:
        u = sum(l[uvl].uv.x for l in f.loops) / len(f.loops); v = sum(l[uvl].uv.y for l in f.loops) / len(f.loops)
        z = (mw @ f.calc_center_median()).z
        if not keep((3 - int(v * 4), int(u * 8)), z): gone.append(f)
    bmesh.ops.delete(bm, geom=gone, context='FACES'); bm.to_mesh(me); bm.free()
drop_faces(bpy.data.objects['Ogre_Body'], lambda sw, z: not (sw == S_TRIM and z < 0.95))
inflate(BASE[:1], torso=(1.04, 1.08))
inflate(BASE[1:3], limbs=1.35, hands=1.6)
inflate(BASE[3:], limbs=1.15, hands=1.2)
def bone_head(n): return rig.matrix_world @ rig.data.bones[n].head_local
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
def hl(M, x, y, z): return tuple(M @ V(x, y, z))  # (in a hand's weapon slot: +Y out of the fist)

# ---- New parts, in the rig's rest pose (T-pose; Blender Z up, facing -Y; +X is his left) ----
# The bulk: belly, chest, the hump behind the head, shoulders, forearms, fists, thighs, calves, feet.
torso = Part('Ogre_Torso')
ball(torso, S_BELLY, (0, -0.13, 0.74), (0.42, 0.36, 0.33), {'spine': 0.6, 'hips': 0.4}, rings=8, sides=16)
ball(torso, S_SKIN, (0, 0.03, 1.08), (0.44, 0.31, 0.25), {'chest': 1.0}, rings=7, sides=14)
for s in (1, -1): ball(torso, S_SKIN, (s * 0.17, -0.17, 1.06), (0.2, 0.13, 0.15), {'chest': 1.0}, rings=6, sides=10)  # (pecs)
ball(torso, S_SKIN, (0, 0.08, 1.26), (0.36, 0.24, 0.18), {'chest': 1.0}, rings=6, sides=12)  # (the hump)
torso.build(smooth=True)

limbs = Part('Ogre_Limbs_L')
ball(limbs, S_TATTOO, (0.39, 0.0, 1.14), (0.2, 0.2, 0.2), {'upperarm.l': 0.7, 'chest': 0.3}, rings=7, sides=12)
tube(limbs, S_SKIN, [(0.3, 0, 1.11), (0.4, 0.005, 1.105), (0.47, 0.01, 1.105)], [0.13, 0.14, 0.13], {'upperarm.l': 1.0}, sides=10)
tube(limbs, S_SKIN, [(0.47, 0.01, 1.105), (0.56, 0.0, 1.105), (0.66, 0.0, 1.105), (0.76, 0.0, 1.105)], [0.13, 0.16, 0.165, 0.13], {'lowerarm.l': 1.0}, sides=10)
tube(limbs, S_BAND, [(0.58, 0, 1.105), (0.67, 0, 1.105), (0.76, 0, 1.105)], [0.205, 0.215, 0.2], {'lowerarm.l': 1.0}, sides=10)
# the fist: a big knuckled lump, four knuckles, a thumb along the front
ball(limbs, S_SKIN, (0.86, -0.01, 1.09), (0.13, 0.14, 0.13), {'hand.l': 1.0}, rings=6, sides=10)
for k in range(4):
    ball(limbs, S_SKIN, (0.96, -0.09 + 0.06 * k, 1.1), (0.05, 0.035, 0.055), {'hand.l': 1.0}, rings=4, sides=6)
ball(limbs, S_SKIN, (0.88, -0.13, 1.08), (0.07, 0.05, 0.05), {'hand.l': 1.0}, rings=4, sides=6)
ball(limbs, S_SKIN, (0.19, -0.02, 0.42), (0.18, 0.19, 0.17), {'upperleg.l': 1.0}, rings=6, sides=10)  # (thighs)
tube(limbs, S_SKIN, [(0.18, 0.0, 0.31), (0.18, 0.02, 0.21), (0.18, 0.01, 0.12)], [0.13, 0.14, 0.1], {'lowerleg.l': 1.0}, sides=10)
# big flat feet, three stubby toes, dark nails
ball(limbs, S_SKIN, (0.18, -0.06, 0.065), (0.13, 0.19, 0.075), {'foot.l': 0.6, 'toes.l': 0.4}, rings=5, sides=10)
for dx in (-0.075, 0.0, 0.075):
    ball(limbs, S_SKIN, (0.18 + dx, -0.22, 0.045), (0.05, 0.065, 0.045), {'toes.l': 1.0}, rings=4, sides=7)
    ball(limbs, S_NAIL, (0.18 + dx, -0.275, 0.05), (0.03, 0.02, 0.022), {'toes.l': 1.0}, rings=3, sides=6)
limbs.build(smooth=True); limbs.build(mirror=True, smooth=True)

# The loincloth: a rope belt round the hips under the belly, a long front flap, a shorter back flap.
loin = Part('Ogre_Loincloth')
ring = [(math.sin(2 * math.pi * k / 18) * 0.42, -0.08 - math.cos(2 * math.pi * k / 18) * 0.38, 0.52) for k in range(19)]
tube(loin, S_ROPE, ring, [0.04] * 19, {'hips': 1.0}, sides=6)
blade_geo(loin, S_LOIN, (0, -0.45, 0.53), V(0, -0.15, -1), V(1, 0, 0), 0.42, 0.32, t=0.04, bones={'hips': 1.0}, bend=V(0, -0.05, 0),
          profile=(0.95, 1.0, 1.0, 0.95, 0.9))
blade_geo(loin, S_LOIN, (0, 0.3, 0.53), V(0, 0.15, -1), V(1, 0, 0), 0.34, 0.3, t=0.04, bones={'hips': 1.0}, bend=V(0, 0.05, 0),
          profile=(0.95, 1.0, 1.0, 0.95, 0.9))
loin.build()

# ---- The heads: small, sunk low and forward between the shoulders ----
HB = {'head': 1.0}
NECK = bone_head('head')
def ogre_head(name, at, k=1.0, tilt=0.0, roles=None):
    """An ogre's head centred at `at`, scaled by k, turned `tilt` radians (outward, for the twinmage's pair)."""
    R = Matrix.Rotation(tilt, 3, 'Z') @ Matrix.Rotation(tilt * 0.6, 3, 'Y')
    def P_(x, y, z): return tuple(V(*at) + R @ (V(x, y, z) * k))
    h = Part(name, roles=roles)
    ball(h, S_HEAD, P_(0, 0.01, 0.03), (0.15 * k, 0.15 * k, 0.16 * k), HB, rings=8, sides=14)            # the skull
    ball(h, S_HEAD, P_(0, -0.05, -0.09), (0.165 * k, 0.13 * k, 0.09 * k), HB, rings=6, sides=12)          # the jaw, wide
    ball(h, S_HEAD, P_(0, -0.13, -0.085), (0.13 * k, 0.06 * k, 0.055 * k), HB, rings=5, sides=10)         # the underbite
    ball(h, S_GUM, P_(0, -0.155, -0.05), (0.09 * k, 0.03 * k, 0.018 * k), HB, rings=3, sides=8)           # the mouth's line
    tube(h, S_HEAD, [P_(-0.13, -0.1, 0.055), P_(-0.06, -0.145, 0.075), P_(0, -0.15, 0.07), P_(0.06, -0.145, 0.075), P_(0.13, -0.1, 0.055)],
         [0.035 * k, 0.045 * k, 0.04 * k, 0.045 * k, 0.035 * k], HB, sides=7)                               # the heavy brow
    ball(h, S_NOSE, P_(0, -0.165, 0.005), (0.055 * k, 0.045 * k, 0.045 * k), HB, rings=4, sides=8)        # a broad pug nose
    for s in (1, -1):
        ball(h, S_EYE, P_(s * 0.06, -0.135, 0.03), 0.026 * k, HB, rings=5, sides=8, front=(s * 0.4, -1, 0.1))
        tube(h, S_TUSK, [P_(s * 0.085, -0.15, -0.07), P_(s * 0.095, -0.165, -0.02), P_(s * 0.105, -0.16, 0.025)], [0.024 * k, 0.018 * k, 0.0], HB, sides=6)
        blade_geo(h, S_HEAD, P_(s * 0.14, 0.0, 0.01), V(s, 0.25, 0.2), V(0, -0.2, 1), 0.08 * k, 0.08 * k, t=0.03 * k, bones=HB,
                  bend=V(0, 0.01, 0), profile=(0.9, 1.0, 0.85, 0.5, 0.0))                                   # little ears
    # the single horn, from the top of the forehead, up and back
    tube(h, S_HORN, [P_(0, -0.07, 0.13), P_(0, -0.06, 0.2), P_(0, -0.03, 0.27), P_(0, 0.01, 0.32)], [0.045 * k, 0.035 * k, 0.02 * k, 0.0], HB, sides=7)
    return h.build(smooth=True)
H0 = NECK + V(0, -0.12, 0.14)
ogre_head('Ogre_Head', H0, k=1.2, roles=['ogre'])
for s, nm in ((1, 'Ogre_HeadLeft'), (-1, 'Ogre_HeadRight')):
    ogre_head(nm, H0 + V(s * 0.19, 0.02, -0.01), k=1.08, tilt=s * 0.22, roles=['ogremage'])

# ---- The Bruiser's maul: a great block of wood bound in iron on a thick haft, in his right fist ----
M = handslot_mw
maul = Part('Ogre_Maul', roles=['ogre'])
RH = {'hand.r': 1.0}
tube(maul, S_WOOD, [hl(M, 0, -0.2, 0), hl(M, 0, 0.2, 0), hl(M, 0, 0.6, 0), hl(M, 0, 0.86, 0)], [0.045, 0.045, 0.05, 0.05], RH, sides=7)
tube(maul, S_ROPE, [hl(M, 0, -0.1, 0), hl(M, 0, 0.02, 0), hl(M, 0, 0.14, 0)], [0.055] * 3, RH, sides=7)
tube(maul, S_WOOD2, [hl(M, 0, 0.85, -0.24), hl(M, 0, 0.85, 0), hl(M, 0, 0.85, 0.24)], [0.16, 0.17, 0.16], RH, sides=6)
for z in (-0.17, 0.17): tube(maul, S_IRON, [hl(M, 0, 0.85, z - 0.03), hl(M, 0, 0.85, z + 0.03)], [0.18, 0.18], RH, sides=6)
for z in (-0.25, 0.25): ball(maul, S_IRON, hl(M, 0, 0.85, z), (0.05, 0.05, 0.05), RH, rings=3, sides=6)
maul.build()

# ---- The Twinmage's kit: a robe's mantle over the left shoulder, a sash, a long robe flap, a staff with an ember ----
robe = Part('Ogre_Robe', roles=['ogremage'])
ball(robe, S_ROBE, (0.4, 0.0, 1.16), (0.23, 0.23, 0.21), {'upperarm.l': 0.6, 'chest': 0.4}, rings=6, sides=12)
sash = [(0.36, -0.12, 1.3), (0.2, -0.33, 1.12), (0.0, -0.45, 0.92), (-0.2, -0.46, 0.72), (-0.38, -0.3, 0.56), (-0.44, 0.0, 0.5),
        (-0.36, 0.28, 0.6), (-0.1, 0.36, 0.84), (0.16, 0.34, 1.08), (0.36, 0.14, 1.3), (0.36, -0.12, 1.3)]
tube(robe, S_TRIMG, sash, [0.075] * len(sash), {'spine': 0.5, 'chest': 0.5}, sides=6, flat=0.45)
blade_geo(robe, S_ROBE, (0, -0.47, 0.52), V(0, -0.1, -1), V(1, 0, 0), 0.44, 0.4, t=0.045, bones={'hips': 1.0}, bend=V(0, -0.05, 0),
          profile=(0.95, 1.0, 1.0, 0.95, 0.9))
for s in (1, -1):
    blade_geo(robe, S_ROBE, (s * 0.24, -0.38, 0.52), V(s * 0.25, -0.2, -1), V(1, -0.4 * s, 0), 0.34, 0.24, t=0.04, bones={'hips': 1.0},
              bend=V(s * 0.03, -0.03, 0), profile=(0.95, 1.0, 1.0, 0.9, 0.7))
robe.build(smooth=True)
staff = Part('Ogre_Staff', roles=['ogremage'])
tube(staff, S_WOOD, [hl(M, 0, -0.6, 0), hl(M, 0.01, -0.2, 0), hl(M, -0.01, 0.4, 0.01), hl(M, 0.01, 0.9, 0), hl(M, 0, 1.08, 0)],
     [0.035, 0.04, 0.04, 0.045, 0.06], RH, sides=7)
for k in range(4):  # gnarled prongs cupping the ember
    a = k * math.pi / 2
    d = V(math.cos(a), 0, math.sin(a))
    tube(staff, S_WOOD, [hl(M, *(V(0, 1.06, 0) + d * 0.04)), hl(M, *(V(0, 1.18, 0) + d * 0.15)), hl(M, *(V(0, 1.36, 0) + d * 0.08))],
         [0.04, 0.032, 0.0], RH, sides=5)
tube(staff, S_TRIMG, [hl(M, 0, 0.88, 0), hl(M, 0, 0.96, 0)], [0.055, 0.055], RH, sides=7)
staff.build()
ember = Part('Ogre_Ember', glow, roles=['ogremage'])
ball(ember, S_EYE, hl(M, 0, 1.22, 0), 0.12, RH, rings=5, sides=8)
ember.build(smooth=True)

# ---- Hunched: spine and chest bent forward, the head tipped back up to look ahead, made the rest pose ----
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    """Rotate a bone about the world's X axis (positive leans it forward), set in its own frame."""
    Mb = rig.data.bones[bone].matrix_local.to_3x3()
    R = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (Mb.inverted() @ R @ Mb).to_quaternion()
bend('spine', 8); bend('chest', 16); bend('head', -24)
OGRE = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Ogre') and o.users_collection[0] != removed]
apply_pose(OGRE)
rig.data.pose_position = 'POSE'

for role, parts in ROLE_PARTS.items():
    shown = set(BASE) | {o for o in OGRE if not any(o in p for p in ROLE_PARTS.values()) or o in parts}
    print('OGRE', role, 'triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in shown))
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/ogre.blend')

# ---- Export: for each role, the rig, the body and that role's kit, in that role's palette, and every clip ----
for role, parts in ROLE_PARTS.items():
    others = {o for r, p in ROLE_PARTS.items() if r != role for o in p} - set(parts)
    TEX.image = bpy.data.images[f'{role}_texture']
    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in OGRE:
        if o not in others: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{role}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print('OGRE exported', f'{OUT}/{role}.glb', os.path.getsize(f'{OUT}/{role}.glb'))
TEX.image = img
