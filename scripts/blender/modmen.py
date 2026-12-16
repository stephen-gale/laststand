# Builds townsfolk from Quaternius's Ultimate Modular Men (CC0; the eleven characters' glTFs are on the models branch
# under modular_men/). Every character in the pack shares one rig, so any head, body, legs and feet go together: each
# outfit below takes its parts from the characters named, drops the modern bits (the hard hat, the crown), and is
# recoloured into a medieval palette (linen, wool, leather and steel; no denim or trainers). The rig and its 24 clips
# come from the Adventurer; build-models keeps Idle and Walk. Materials keep the pack's names, so the game still finds
# 'Skin' to give each one a skin tone.
#
#   python scripts/blender/modmen.py <modular_men dir> <out dir> [outfit ...]
#
# Writes <out>/<outfit>.glb (all clips) for each outfit (default: all).
import bpy, bmesh, sys, os

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)

def rgb(r, g, b):
    """An sRGB colour as Blender's linear RGBA."""
    lin = lambda c: (c / 255) ** 2.2
    return (lin(r), lin(g), lin(b), 1.0)

LINEN, LINEN_D = rgb(222, 208, 176), rgb(176, 160, 128)
WOOL_BROWN, WOOL_GREEN, WOOL_RED, WOOL_BLUE = rgb(112, 78, 50), rgb(84, 102, 58), rgb(140, 46, 38), rgb(52, 74, 128)
WOOL_GREY, WOOL_PLUM, WOOL_OCHRE = rgb(96, 92, 86), rgb(96, 48, 78), rgb(176, 128, 54)
LEATHER, LEATHER_D = rgb(104, 64, 36), rgb(58, 36, 22)
STEEL, STEEL_D, GOLD = rgb(176, 182, 192), rgb(96, 100, 112), rgb(222, 176, 64)
STORM_BLUE = rgb(34, 62, 150)  # (the city's colour: blue tunics under the guards' plate, as Stormwind's)
STRAW, STRAW_BAND = rgb(214, 182, 108), rgb(120, 60, 40)
HAIR_BROWN, HAIR_BLACK, HAIR_AUBURN, HAIR_BLOND = rgb(78, 50, 30), rgb(34, 28, 26), rgb(132, 62, 30), rgb(196, 160, 92)

# Each outfit: its parts (mesh names in their characters' files: <Character>_Head, _Body, _Legs (the Farmer's are
# _Pants), _Feet, or the Backpack), the colours (by role/material, the role being the part name's last word, so the
# same pack material can differ between head and feet) and the materials whose faces are cut away (hats, earrings).
OUTFITS = {
    # A farmer: the straw hat and dungarees, the dungarees a dull green wool over a linen shirt, leather gloves.
    'mm_farmer': dict(parts=['Farmer_Head', 'Farmer_Body', 'Farmer_Pants', 'Farmer_Feet'],
                      colours={'Head/Beige': STRAW, 'Head/Red': STRAW_BAND, 'Body/LightBlue': WOOL_GREEN, 'Body/Brown': LINEN_D,
                               'Body/Beige': LEATHER, 'Pants/LightBlue': WOOL_GREEN, 'Feet/Brown': LEATHER, 'Feet/Brown2': LEATHER_D}),
    # A labourer: the workman's cropped hair and moustache (his hard hat taken off), a linen shirt, brown breeches, boots.
    'mm_labourer': dict(parts=['Worker_Head', 'Adventurer_Body', 'Worker_Legs', 'Farmer_Feet'], drop=['Head/Worker_Yellow'],
                        colours={'Body/Green': LINEN, 'Body/LightGreen': LINEN_D, 'Legs/Brown': WOOL_BROWN, 'Legs/Brown2': LEATHER_D,
                                 'Feet/Brown': LEATHER, 'Feet/Brown2': LEATHER_D}),
    # A traveller with his bedroll and pack: russet shirt, brown breeches.
    'mm_traveller': dict(parts=['Adventurer_Head', 'Adventurer_Body', 'Adventurer_Legs', 'Adventurer_Feet', 'Backpack'],
                         colours={'Head/Hair': HAIR_AUBURN, 'Body/Green': WOOL_RED, 'Body/LightGreen': LINEN_D, 'Legs/Brown': WOOL_BROWN,
                                  'Legs/Brown2': LEATHER_D, 'Feet/Grey': LEATHER, 'Feet/Black': LEATHER_D, 'Backpack/Brown': LEATHER,
                                  'Backpack/LightGreen': LINEN_D, 'Backpack/Green': WOOL_GREEN, 'Backpack/Gold': GOLD}),
    # An elder: the old king's white hair and beard (no crown), a plum shirt, grey breeches.
    'mm_elder': dict(parts=['King_Head', 'Adventurer_Body', 'Adventurer_Legs', 'Farmer_Feet'], drop=['Head/Gold'],
                     colours={'Body/Green': WOOL_PLUM, 'Body/LightGreen': LINEN_D, 'Legs/Brown': WOOL_GREY, 'Legs/Brown2': LEATHER_D,
                              'Feet/Brown': LEATHER, 'Feet/Brown2': LEATHER_D}),
    # A townsman: a blue tunic, brown breeches, boots.
    'mm_townsman': dict(parts=['Casual2_Head', 'Casual2_Body', 'Casual2_Legs', 'Adventurer_Feet'],
                        colours={'Head/Hair': HAIR_BLACK, 'Head/Skin_Darker': rgb(70, 52, 40), 'Body/LightBrown': WOOL_BLUE, 'Legs/LightBlue': WOOL_BROWN,
                                 'Feet/Grey': LEATHER, 'Feet/Black': LEATHER_D}),
    # A lad: the hooded top as a green wool jerkin with its hood down, worn breeches, boots.
    'mm_lad': dict(parts=['Beach_Head', 'Casual_Body', 'Punk_Legs', 'Farmer_Feet'], drop=['Head/Earrings'],
                   colours={'Head/Hair': HAIR_BLOND, 'Body/Purple': WOOL_GREEN, 'Legs/LightBlue': WOOL_OCHRE,
                            'Feet/Brown': LEATHER, 'Feet/Brown2': LEATHER_D}),
    # A smith: bare-armed in a leather jerkin, dark breeches, boots.
    'mm_smith': dict(parts=['Worker_Head', 'Beach_Body', 'Adventurer_Legs', 'Farmer_Feet'], drop=['Head/Worker_Yellow'],
                     colours={'Body/LightBrown': LEATHER, 'Legs/Brown': WOOL_GREY, 'Legs/Brown2': LEATHER_D,
                              'Feet/Brown': LEATHER_D, 'Feet/Brown2': LEATHER_D}),
    # The city guard: the king's plate over a blue tunic, steel greaves (bare-headed, his hair cropped).
    'mm_guard': dict(parts=['Suit_Head', 'King_Body', 'King_Legs', 'King_Feet'],
                     colours={'Head/Hair': HAIR_BROWN, 'Body/Blue': STORM_BLUE, 'Body/Metal': STEEL, 'Body/Metal_Dark': STEEL_D,
                              'Body/Beige': LINEN_D, 'Legs/DarkBrown': LEATHER_D, 'Legs/Metal': STEEL, 'Legs/Metal_Dark': STEEL_D,
                              'Feet/Metal': STEEL}),
}
BASE = 'Adventurer'  # (whose rig and clips every outfit keeps)
WANT = args[2:] or list(OUTFITS)


def char_of(part):
    return 'Adventurer' if part == 'Backpack' else part.split('_')[0]


def build(name, spec):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=f'{SRC}/{BASE}.gltf')
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    keep_actions = set(bpy.data.actions)
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        bpy.data.objects.remove(o)
    parts = []
    for part in spec['parts']:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f'{SRC}/{char_of(part)}.gltf')
        new = [o for o in bpy.data.objects if o not in before]
        mesh = next(o for o in new if o.type == 'MESH' and o.name.split('.')[0] == part)
        mw = mesh.matrix_world.copy()
        mesh.parent = rig; mesh.matrix_world = mw
        for m in mesh.modifiers:
            if m.type == 'ARMATURE': m.object = rig
        mesh.name = part
        for ca in list(mesh.data.color_attributes): mesh.data.color_attributes.remove(ca)  # (the jeans carry a denim tint)
        parts.append(mesh)
        for o in new:
            if o is not mesh: bpy.data.objects.remove(o)
    for a in [a for a in bpy.data.actions if a not in keep_actions]:
        bpy.data.actions.remove(a)
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o not in parts]:
        bpy.data.objects.remove(o)  # (the importer's bone widgets)

    # Cut away the hats' faces, then give the outfit its own materials (one per pack name) in the new colours.
    drop = set(spec.get('drop', []))
    mats = {}
    for o in parts:
        role = o.name.split('_')[-1]
        if drop:
            idx = {k for k, m in enumerate(o.data.materials) if m and f"{role}/{m.name.split('.')[0]}" in drop}
            if idx:
                bm = bmesh.new(); bm.from_mesh(o.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in idx], context='FACES')
                bm.to_mesh(o.data); bm.free()
        for k, m in enumerate(o.data.materials):
            if not m: continue
            base = m.name.split('.')[0]
            # (Skin stays one material named Skin, for the game's skin tones; the rest are per role.)
            key = base if base == 'Skin' else f'{role}_{base}'
            if key not in mats:
                nm = m.copy(); mats[key] = nm
                bsdf = next((n for n in nm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if nm.use_nodes else None
                if bsdf:
                    bsdf.inputs['Metallic'].default_value = 0.0
                    bsdf.inputs['Roughness'].default_value = 0.9
                    c = spec['colours'].get(f'{role}/{base}')
                    if c:
                        for l in list(bsdf.inputs['Base Color'].links): nm.node_tree.links.remove(l)  # (some are textured denim)
                        bsdf.inputs['Base Color'].default_value = c
                    if base in ('Metal', 'Metal_Dark', 'Gold'):
                        bsdf.inputs['Metallic'].default_value = 0.5; bsdf.inputs['Roughness'].default_value = 0.45
            o.data.materials[k] = mats[key]
    for me in list(bpy.data.meshes):
        if me.users == 0: bpy.data.meshes.remove(me)
    for m in list(bpy.data.materials):
        if m.users == 0: bpy.data.materials.remove(m)
    # Material names must be exact for the game (the importer suffixes clashes): rename the copies last.
    for key, m in mats.items(): m.name = key

    bpy.ops.object.select_all(action='DESELECT')
    rig.select_set(True)
    for o in parts: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_image_format='AUTO')
    print(name.upper(), 'exported', [o.name for o in parts], sorted(mats), len(bpy.data.actions), 'clips')


for n in WANT:
    build(n, OUTFITS[n])
