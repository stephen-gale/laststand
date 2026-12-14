# Renders scenery GLBs for checking: each re-imported on a patch of ground beside a 1.9 m figure (the knight's height),
# from three-quarters above (as the game's camera sees it) and from the side, all into one contact sheet.
#
#   python scripts/blender/render_prop.py <out.png> <ground hex> <a.glb> [b.glb ...]
import bpy, math, sys, os
import numpy as np
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT, GROUND, GLBS = args[0], args[1], args[2:]
W, H = 480, 400

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

tiles = []
for glb in GLBS:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 16; s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = W, H
    s.view_settings.view_transform = 'Standard'
    s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True
    bg = s.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.55, 0.68, 0.85, 1); bg.inputs[1].default_value = 0.8
    bpy.ops.import_scene.gltf(filepath=glb)
    meshes = [o for o in s.objects if o.type == 'MESH']
    lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
    for o in meshes:
        for v in o.data.vertices:
            w = o.matrix_world @ v.co; lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
    # (The ground, and the figure for size, just off its left.)
    span = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z, 2.0)
    bpy.ops.mesh.primitive_plane_add(size=span * 4, location=((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    g = s.objects[-1] if s.objects[-1].type == 'MESH' else bpy.context.active_object
    gm = bpy.data.materials.new('G'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*lin(GROUND), 1)
    bpy.context.active_object.data.materials.append(gm)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=1.9, location=(lo.x - 0.8, (lo.y + hi.y) / 2, 0.95))
    fm = bpy.data.materials.new('F'); fm.use_nodes = True; fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.75, 0.15, 0.12, 1)
    bpy.context.active_object.data.materials.append(fm)
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(40), 0, math.radians(30)); sun.data.energy = 3.2
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam
    cam.data.type = 'ORTHO'
    c = (lo + hi) / 2; c.x -= 0.4
    for yaw, el in ((25, 42), (0, 8)):
        a, e, d = math.radians(yaw), math.radians(el), 60
        cam.location = (c.x + d * math.sin(a) * math.cos(e), c.y - d * math.cos(a) * math.cos(e), c.z + d * math.sin(e))
        cam.rotation_euler = (c - Vector(cam.location)).to_track_quat('-Z', 'Y').to_euler()
        cam.data.ortho_scale = max(hi.x - lo.x + 2.2, (hi.z - lo.z) * 1.3, (hi.y - lo.y) * 0.9) * 1.12
        p = f'/tmp/_prop_{os.getpid()}_{len(tiles)}.png'; s.render.filepath = p
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(p); tiles.append(np.array(im.pixels[:], dtype=np.float32).reshape(H, W, 4)); os.remove(p)
    print('RENDERED', os.path.basename(glb))

# (Two tiles per model, side by side, a model to a row, two models to a row of the sheet.)
rows = []
for i in range(0, len(tiles), 4):
    row = tiles[i:i + 4]
    while len(row) < 4: row.append(np.ones((H, W, 4), dtype=np.float32))
    rows.append(np.concatenate(row, axis=1))
sheet = np.concatenate(list(reversed(rows)), axis=0)  # (Blender images run bottom-up)
img = bpy.data.images.new('sheet', sheet.shape[1], sheet.shape[0]); img.pixels[:] = sheet.ravel()
img.filepath_raw = OUT; img.file_format = 'PNG'; img.save()
print('SHEET', OUT)
