# NOT IN THE GAME (Steve rolled it back, 2026-12-16: the kit's textures clash with the flat KayKit towns). Kept in case
# a flat-coloured version is tried. The towns' houses, inns and towers, put together from Quaternius's Medieval Village MegaKit (CC0; the glTF is on this
# repo's `models` branch as medieval_village/glTF): the kit is modular (2 m wall panels a storey (3.12 m) high, corner
# posts, gable ends, tiled roofs sized to the walls, doors, windows, shutters, balconies, chimneys), so each building
# here is laid out panel by panel and joined into one model. Each stands on the ground at the origin, its door toward
# -Y (the game's south, toward the camera), in metres as the kit has them (a door 2.1 m high).
#
# Materials keep only the kit's base colour maps (its normal and roughness maps are too heavy for a phone), matte.
#
#   python scripts/blender/village.py <medieval_village/glTF dir> <out dir> [names...]
import sys, os, math
import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = ARGS[0], ARGS[1]
ONLY = ARGS[2:]
os.makedirs(OUT, exist_ok=True)

H = 3.12  # a storey
LIB = {}


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    LIB.clear(); MATS.clear()


MATS = {}


def piece(name):
    """The kit's piece `name`, imported once (hidden), its materials swapped for plain matte ones."""
    if name in LIB: return LIB[name]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{SRC}/{name}.gltf')
    objs = [o for o in bpy.data.objects if o not in before and o.type == 'MESH']
    assert objs, name
    for o in objs:
        o.data.transform(o.matrix_world)
        o.matrix_world = Matrix()
    if len(objs) > 1:
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.join()
    o = objs[0]
    for e in [x for x in bpy.data.objects if x not in before and x is not o]: bpy.data.objects.remove(e)
    for i, slot in enumerate(o.material_slots):
        m = slot.material
        o.material_slots[i].material = matte(m)
    # (The kit is dense for a phone: a stone corner post is 3,100 triangles, a studded door 6,000. Anything over 1,000 is
    # pared down, most of what's over cut away.)
    tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
    if tris > 1000:
        bpy.context.view_layer.objects.active = o
        d = o.modifiers.new('d', 'DECIMATE'); d.ratio = (500 if name.startswith('Corner_') else 1000 + (tris - 1000) * 0.25) / tris
        bpy.ops.object.modifier_apply(modifier='d')
    for c in o.users_collection: c.objects.unlink(o)
    LIB[name] = o.data
    return o.data


def matte(m):
    """One plain material per kit material: its base colour map, no normal or roughness maps, rough, not metal."""
    key = m.name.split('.')[0]
    if key in MATS: return MATS[key]
    img = None
    if m.use_nodes:
        bsdf = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf and bsdf.inputs['Base Color'].is_linked:
            src = bsdf.inputs['Base Color'].links[0].from_node
            img = getattr(src, 'image', None)
    m.name = key + '_kit'  # (so the new one gets the kit's own name, which the game looks for)
    n = bpy.data.materials.new(key); n.use_nodes = True
    nt = n.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.9; b.inputs['Metallic'].default_value = 0.0
    if img:
        if max(img.size) > 1024: img.scale(1024, 1024)
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
        nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
        if key in ('MI_Vine', 'MI_WindowGlass'):
            nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
    if key == 'MI_Vine':
        n.blend_method = 'CLIP' if hasattr(n, 'blend_method') else None
    if key == 'MI_WindowGlass':
        b.inputs['Base Color'].default_value = (0.95, 0.75, 0.35, 1)
        b.inputs['Emission Color'].default_value = (1.0, 0.7, 0.3, 1); b.inputs['Emission Strength'].default_value = 0.4
    n.use_backface_culling = False
    MATS[key] = n
    return n


class Building:
    def __init__(self, name):
        self.name = name
        self.objs = []

    def put(self, kind, x, y, z=0.0, rot=0.0, sx=1.0, sy=1.0, sz=1.0):
        """A piece at (x, y, z), turned `rot` degrees about the vertical (0: its face toward -Y)."""
        o = bpy.data.objects.new(kind, piece(kind))
        bpy.context.scene.collection.objects.link(o)
        o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Diagonal((sx, sy, sz, 1))
        self.objs.append(o)
        return o

    def walls(self, w, d, z, front, back=None, left=None, right=None, corner='Corner_Exterior_Wood'):
        """A storey of walls round a w × d footprint (centred on the origin) at height z. front/back/left/right: a list of
        panel kinds, one per 2 m (front and back run left to right seen from outside), or a single kind for all."""
        def row(spec, n):
            return spec if isinstance(spec, list) else [spec] * n
        nw, nd = int(w / 2), int(d / 2)
        back = back if back is not None else front
        left = left if left is not None else front
        right = right if right is not None else left
        for i, k in enumerate(row(front, nw)): self.put(k, -w / 2 + 1 + i * 2, -d / 2, z, 0)
        for i, k in enumerate(row(back, nw)): self.put(k, w / 2 - 1 - i * 2, d / 2, z, 180)
        for i, k in enumerate(row(left, nd)): self.put(k, -w / 2, d / 2 - 1 - i * 2, z, -90)
        for i, k in enumerate(row(right, nd)): self.put(k, w / 2, -d / 2 + 1 + i * 2, z, 90)
        if corner:
            for (cx, cy, r) in ((-w / 2, -d / 2, 0), (w / 2, -d / 2, 90), (w / 2, d / 2, 180), (-w / 2, d / 2, -90)):
                self.put(corner, cx, cy, z, r)

    def finish(self):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.objs:
            o.data = o.data.copy()
            o.select_set(True)
        bpy.context.view_layer.objects.active = self.objs[0]
        bpy.ops.object.make_single_user(object=True, obdata=True)
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = self.name
        zs = [v.co.z for v in o.data.vertices]; xs = [v.co.x for v in o.data.vertices]; ys = [v.co.y for v in o.data.vertices]
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        path = f'{OUT}/{self.name}.glb'
        bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_yup=True, export_apply=True, use_selection=True, export_image_format='WEBP' if False else 'AUTO')
        print('EXPORTED', path, 'tris', tris, 'size', round(max(xs) - min(xs), 2), round(max(ys) - min(ys), 2), round(max(zs), 2))
        return o


# ---- The buildings ----------------------------------------------------------------------------------------------------

def cottage():
    """A one-storey cottage, 4 × 6 m: a brick plinth under plaster and timber, a round door with a window either side of
    it... (the door's own panel), shuttered windows down the sides, a chimney, a tiled roof."""
    b = Building('v_cottage')
    W, D = 4, 6
    b.walls(W, D, 0, ['Wall_Plaster_Door_Round', 'Wall_Plaster_Window_Wide_Round'],
            back='Wall_Plaster_Straight_Base', left=['Wall_Plaster_Straight_Base', 'Wall_Plaster_Window_Thin_Round', 'Wall_Plaster_Straight_Base'])
    b.put('Door_2_Round', -W / 2 + 1 - 0.53, -D / 2 - 0.05, 0, 0)
    b.put('Window_Wide_Round1', W / 2 - 1, -D / 2, 0, 0)
    b.put('WindowShutters_Wide_Round_Open', W / 2 - 1, -D / 2, 0, 0)
    for s, r in ((-1, -90), (1, 90)):
        b.put('Window_Thin_Round1', s * W / 2, 0, 0, r)
        b.put('WindowShutters_Thin_Round_Open', s * W / 2, 0, 0, r)
    b.put('Roof_RoundTiles_4x6', 0, 0, H, 0)
    b.put('Roof_Front_Brick4', 0, -D / 2, H, 0)
    b.put('Roof_Front_Brick4', 0, D / 2, H, 180)
    b.put('Prop_Chimney', 1.2, 1.6, H + 0.6, 0)
    return b.finish()


def house():
    """A two-storey house, 4 × 6 m: the ground floor of rough stone, a plaster-and-timber storey above with a balcony
    over the door, a tiled roof and a chimney."""
    b = Building('v_house')
    W, D = 4, 6
    b.walls(W, D, 0, ['Wall_UnevenBrick_Door_Round', 'Wall_UnevenBrick_Window_Wide_Round'],
            back='Wall_UnevenBrick_Straight', left=['Wall_UnevenBrick_Straight', 'Wall_UnevenBrick_Window_Thin_Round', 'Wall_UnevenBrick_Straight'],
            corner='Corner_Exterior_Brick')
    b.put('Door_4_Round', -W / 2 + 1 - 0.53, -D / 2 - 0.05, 0, 0)
    b.put('Window_Wide_Round1', W / 2 - 1, -D / 2, 0, 0)
    b.walls(W, D, H, ['Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_Window_Wide_Flat'],
            back='Wall_Plaster_WoodGrid', left=['Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Thin_Round', 'Wall_Plaster_WoodGrid'])
    for x in (-1, 1): b.put('Window_Wide_Flat1', x, -D / 2, H, 0)
    for s, r in ((-1, -90), (1, 90)):
        b.put('Window_Thin_Round1', s * W / 2, 0, H, r)
    for x in (-1, 1): b.put('Balcony_Simple_Straight', x, -D / 2 - 1.1 + 0.0, H, 0)
    b.put('Roof_RoundTiles_4x6', 0, 0, 2 * H, 0)
    b.put('Roof_Front_Brick4', 0, -D / 2, 2 * H, 0)
    b.put('Roof_Front_Brick4', 0, D / 2, 2 * H, 180)
    b.put('Prop_Chimney2', -1.2, 1.8, 2 * H + 0.6, 0)
    return b.finish()


def tower():
    """A watchtower: 4 × 4 m of rough stone, three storeys, narrow round windows, a pointed tiled roof."""
    b = Building('v_tower')
    W = 4
    b.walls(W, W, 0, ['Wall_UnevenBrick_Door_Round', 'Wall_UnevenBrick_Straight'], back='Wall_UnevenBrick_Straight', left='Wall_UnevenBrick_Straight', corner='Corner_Exterior_Brick')
    b.put('Door_8_Round', -1 - 0.53, -W / 2 - 0.05, 0, 0)
    for z in (H, 2 * H):
        b.walls(W, W, z, ['Wall_UnevenBrick_Window_Thin_Round', 'Wall_UnevenBrick_Straight'], back=['Wall_UnevenBrick_Straight', 'Wall_UnevenBrick_Window_Thin_Round'],
                left=['Wall_UnevenBrick_Window_Thin_Round', 'Wall_UnevenBrick_Straight'], corner='Corner_Exterior_Brick')
    b.put('Roof_Tower_RoundTiles', 0, 0, 3 * H, 0)
    return b.finish()


def house_b():
    """A two-storey house turned broadside to the street, 6 × 4 m: plaster and timber on a brick plinth, the door in the
    middle, shuttered windows either side and above, the gables at the ends, a chimney at one."""
    b = Building('v_house_b')
    W, D = 6, 4
    b.walls(W, D, 0, ['Wall_Plaster_Window_Wide_Round', 'Wall_Plaster_Door_Round', 'Wall_Plaster_Window_Wide_Round'],
            back='Wall_Plaster_Straight_Base', left=['Wall_Plaster_Straight_Base', 'Wall_Plaster_Window_Thin_Round'])
    b.put('Door_1_Round', -0.53, -D / 2 - 0.05, 0, 0)
    for x in (-2, 2):
        b.put('Window_Wide_Round1', x, -D / 2, 0, 0)
        b.put('WindowShutters_Wide_Round_Open', x, -D / 2, 0, 0)
    b.walls(W, D, H, ['Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat'],
            back=['Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid'], left='Wall_Plaster_WoodGrid')
    for x in (-2, 2):
        b.put('Window_Wide_Flat1', x, -D / 2, H, 0)
        b.put('WindowShutters_Wide_Flat_Open', x, -D / 2, H, 0)
    b.put('Window_Wide_Flat1', 0, D / 2, H, 180)
    b.put('Roof_RoundTiles_4x6', 0, 0, 2 * H, 90)
    b.put('Roof_Front_Brick4', -W / 2, 0, 2 * H, -90)
    b.put('Roof_Front_Brick4', W / 2, 0, 2 * H, 90)
    b.put('Prop_Chimney', W / 2 - 1.0, 0.6, 2 * H + 0.4, 0)
    return b.finish()


def inn():
    """The inn (the tavern): 10 × 6 m, broadside to the street, two storeys: a stone ground floor with its studded door
    in the middle and windows either side, plaster and timber above with a balcony over the door, dormers in the roof,
    chimneys at both ends."""
    b = Building('v_inn')
    W, D = 10, 6
    b.walls(W, D, 0, ['Wall_UnevenBrick_Window_Wide_Round', 'Wall_UnevenBrick_Window_Wide_Round', 'Wall_UnevenBrick_Door_Round', 'Wall_UnevenBrick_Window_Wide_Round', 'Wall_UnevenBrick_Window_Wide_Round'],
            back=['Wall_UnevenBrick_Straight', 'Wall_UnevenBrick_Window_Thin_Round', 'Wall_UnevenBrick_Door_Flat', 'Wall_UnevenBrick_Window_Thin_Round', 'Wall_UnevenBrick_Straight'],
            left=['Wall_UnevenBrick_Straight', 'Wall_UnevenBrick_Window_Wide_Round', 'Wall_UnevenBrick_Straight'], corner='Corner_Exterior_Brick')
    b.put('Door_2_Round', -0.53, -D / 2 - 0.05, 0, 0)
    for x in (-4, -2, 2, 4): b.put('Window_Wide_Round1', x, -D / 2, 0, 0)
    b.walls(W, D, H, ['Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat'],
            back=['Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Wide_Flat', 'Wall_Plaster_WoodGrid'],
            left=['Wall_Plaster_WoodGrid', 'Wall_Plaster_Window_Thin_Round', 'Wall_Plaster_WoodGrid'])
    for x in (-4, 0, 4):
        b.put('Window_Wide_Flat1', x, -D / 2, H, 0)
        if x: b.put('WindowShutters_Wide_Flat_Open', x, -D / 2, H, 0)
    for x in (-1, 1): b.put('Balcony_Cross_Straight', x, -D / 2 - 1.1, H, 0)
    b.put('Roof_RoundTiles_6x10', 0, 0, 2 * H, 90)
    b.put('Roof_Front_Brick6', -W / 2, 0, 2 * H, -90)
    b.put('Roof_Front_Brick6', W / 2, 0, 2 * H, 90)
    for x in (-2.6, 2.6): b.put('Roof_Dormer_RoundTile', x, -1.2, 2 * H + 0.9, -90)
    for x in (-W / 2 + 1.2, W / 2 - 1.2): b.put('Prop_Chimney', x, 1.4, 2 * H + 1.2, 0)
    return b.finish()


def roofs():
    """The roof tiles in the towns' other colours (the kit's are terracotta): slate blue, moss green and ochre, swapped in
    by the game for a town of that colour (`maps` in src/ui/world.ts)."""
    import numpy as np, colorsys
    img = bpy.data.images.load(f'{SRC}/T_RoundTiles_BaseColor.png')
    img.scale(512, 512)
    px = np.array(img.pixels[:], dtype=np.float32).reshape(-1, 4)
    for name, hue, sat, val in (('blue', 0.6, 0.55, 0.85), ('green', 0.3, 0.5, 0.7), ('yellow', 0.12, 0.7, 1.0)):
        rgb = px[:, :3]
        mx, mn = rgb.max(1), rgb.min(1)
        v = mx; s_ = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
        # (Every tile the one hue, its shading kept; the moss left green.)
        moss = (rgb[:, 1] > rgb[:, 0] * 1.05)
        h = np.full_like(v, hue)
        s2 = np.clip(s_ * sat, 0, 1); v2 = np.clip(v * val, 0, 1)
        i = np.floor(h * 6).astype(int) % 6; f = h * 6 - np.floor(h * 6)
        p_, q, t = v2 * (1 - s2), v2 * (1 - f * s2), v2 * (1 - (1 - f) * s2)
        out = np.stack([np.choose(i, [v2, q, p_, p_, t, v2]), np.choose(i, [t, v2, v2, q, p_, p_]), np.choose(i, [p_, p_, t, v2, v2, q])], 1)
        out = np.where(moss[:, None], rgb, out)
        new = bpy.data.images.new(f'v_roof_{name}', 512, 512, alpha=False)
        new.pixels[:] = np.concatenate([out, np.ones((len(out), 1), np.float32)], 1).ravel()
        new.filepath_raw = f'{OUT}/v_roof_{name}.png'; new.file_format = 'PNG'; new.save()
        print('EXPORTED', new.filepath_raw)


BUILD = {'v_roofs': roofs, 'v_house_b': house_b, 'v_inn': inn, 'v_cottage': cottage, 'v_house': house, 'v_tower': tower}

for name, fn in BUILD.items():
    if ONLY and name not in ONLY: continue
    clear()
    fn()
