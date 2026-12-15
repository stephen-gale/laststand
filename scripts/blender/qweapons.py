"""Quaternius's LowPoly Medieval Weapons (CC0) as the game's weapon props.

    python qweapons.py -- <FBX dir> <out dir>

Each FBX becomes <out>/<name>.glb, laid out like KayKit's Fantasy Weapons Bits (which src/ui/gearLook.ts already
knows how to hold): the grip at the origin, the blade up (+Y in glTF), its flat across X, at their size. The pack's
materials come out dark and part metal: they're made matte and given brighter colours (by material name), so the
game's per-class tint (a multiply) reads on them as it does on the KayKit pieces. Bows are turned to lie along X, as
Fantasy Weapons' bows do.
"""
import bpy, sys, os, glob, math
from mathutils import Vector, Matrix

src, out = sys.argv[sys.argv.index('--') + 1:][:2]
os.makedirs(out, exist_ok=True)

# Brighter, matte colours by the pack's material names (its own are ~0.4 steel, near black in game).
COLOURS = {
    'Steel': (0.70, 0.72, 0.76), 'LightSteel': (0.86, 0.88, 0.92), 'DarkSteel': (0.42, 0.42, 0.40),
    'LightWood': (0.55, 0.33, 0.17), 'DarkWood': (0.32, 0.18, 0.09), 'DarkBrown': (0.22, 0.15, 0.11),
    'Gold': (0.92, 0.72, 0.26), 'LightGold': (1.0, 0.84, 0.40), 'White': (0.92, 0.90, 0.86), 'Black': (0.10, 0.08, 0.08),
    'Red': (0.62, 0.08, 0.09), 'LightRed': (0.80, 0.20, 0.17), 'Green': (0.12, 0.70, 0.26), 'LightBlue': (0.36, 0.66, 0.74),
}
SCALE = 0.33          # the pack's sword (5.4 long) to Fantasy Weapons' sword_A (1.8)
SHIELD = 0.42         # its shields (2.0 across) to about shield_C's width

for f in sorted(glob.glob(os.path.join(src, '*.fbx'))):
    name = os.path.splitext(os.path.basename(f))[0]
    if name == 'Arrow': continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=f)
    obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in [o for o in bpy.data.objects if o.type != 'MESH']: bpy.data.objects.remove(o)
    for o in obs:
        o.parent = None
    bpy.context.view_layer.update()
    # Bake each object's transform in, then lay it out.
    for o in obs:
        o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
    s = SHIELD if name.startswith('Shield') else SCALE
    m = Matrix.Scale(s, 4)
    if name.startswith('Bow'):
        # The pack's bows stand along Z, bellied toward +X: laid along X, bellied toward +Y (glTF -Z), as Fantasy Weapons'.
        m = m @ Matrix.Rotation(-math.pi / 2, 4, 'X') @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
    if name.startswith('Shield'):
        # Centred on its middle (the hand holds it there).
        pts = [Vector(c) for o in obs for c in o.bound_box]
        mid = sum(pts, Vector()) / len(pts)
        m = m @ Matrix.Translation(-mid)
    for o in obs: o.data.transform(m)
    for mat in bpy.data.materials:
        bsdf = mat.node_tree.nodes.get('Principled BSDF') if mat.node_tree else None
        if not bsdf: continue
        key = mat.name.split('.')[0]
        c = COLOURS.get(key)
        if c: bsdf.inputs['Base Color'].default_value = (*c, 1)
        bsdf.inputs['Metallic'].default_value = 0
        bsdf.inputs['Alpha'].default_value = 1  # (the importer leaves it 0: drawn invisible in game)
        for l in list(mat.node_tree.links):
            if l.to_socket == bsdf.inputs['Alpha']: mat.node_tree.links.remove(l)
        bsdf.inputs['Roughness'].default_value = 0.55 if 'Steel' in key or 'Gold' in key else 0.85
    pts = [Vector(c) for o in obs for c in o.bound_box]
    print(name, [round(min(p[i] for p in pts), 2) for i in range(3)], [round(max(p[i] for p in pts), 2) for i in range(3)])
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(out, name.lower() + '.glb'), export_format='GLB', use_selection=True,
                              export_apply=True, export_yup=True)
