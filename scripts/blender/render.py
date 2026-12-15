# Renders a mob GLB for checking: re-imported into an empty scene (so it checks the export, not the working file),
# from the front, side, back and three-quarter view in its rest pose, then posed at chosen frames of chosen clips,
# against a bright outdoor sky and a dark dungeon, each strip saved as one PNG.
#
#   python scripts/blender/render.py <mob.glb> <out dir> [clip:frame ...]
import bpy, math, sys, os
from mathutils import Vector

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
GLB, OUT, POSES = args[0], args[1], args[2:]
LONG = os.environ.get('LONG') == '1'  # quadrupeds: frame their length too (they face -Y)
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
s = bpy.context.scene
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 24; s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 420, 520
s.view_settings.view_transform = 'Standard'
s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True
bg = s.world.node_tree.nodes['Background']
sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.collection.objects.link(sun)
sun.rotation_euler = (math.radians(50), 0, math.radians(35))
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam
cam.data.type = 'ORTHO'
rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and not o.name.startswith('Icosphere')]  # (the importer's own bone widget)
import re
if os.environ.get('HIDE'):  # (a regex of mesh names left out, e.g. a hero's spare weapons and helm)
    for o in [o for o in meshes if re.search(os.environ['HIDE'], o.name)]: bpy.data.objects.remove(o)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH' and o.users_collection and not o.name.startswith('Icosphere')]
print('REIMPORT meshes', [o.name for o in meshes], 'bones', len(rig.data.bones), 'clips', len(bpy.data.actions),
      'materials', len({m.name for o in meshes for m in o.data.materials}),
      'triangles', sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes))

def bounds():
    dg = bpy.context.evaluated_depsgraph_get(); lo, hi = Vector((9, 9, 9)), Vector((-9, -9, -9))
    for o in meshes:
        e = o.evaluated_get(dg)
        for v in e.to_mesh().vertices:
            w = o.matrix_world @ v.co
            lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
        e.to_mesh_clear()
    return lo, hi

def shot(path_list, yaw, lo, hi, dark):
    bg.inputs[0].default_value = (0.03, 0.03, 0.05, 1) if dark else (0.55, 0.72, 0.9, 1)
    bg.inputs[1].default_value = 0.5 if dark else 0.9
    sun.data.energy = 2.2 if dark else 3.5
    c = (lo + hi) / 2; size = max(hi.z - lo.z, (hi.x - lo.x) * 0.85, (hi.y - lo.y) * 0.85 if LONG else 0, 1.0) * 1.15
    a, el, d = math.radians(yaw), math.radians(10), 8
    cam.location = (c.x + d * math.sin(a) * math.cos(el), c.y - d * math.cos(a) * math.cos(el), c.z + d * math.sin(el))
    cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = size
    p = f'{OUT}/_{len(path_list)}.png'; s.render.filepath = p
    bpy.ops.render.render(write_still=True); path_list.append(p)

def strip(name, frames):
    imgs = [bpy.data.images.load(p) for p in frames]
    w, h = imgs[0].size; out = bpy.data.images.new(name, w * len(imgs), h)
    import numpy as np
    big = np.zeros((h, w * len(imgs), 4), dtype=np.float32)
    for i, im in enumerate(imgs): big[:, i * w:(i + 1) * w] = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)
    out.pixels[:] = big.ravel(); out.filepath_raw = f'{OUT}/{name}.png'; out.file_format = 'PNG'; out.save()
    for p in frames: os.remove(p)
    print('RENDERED', f'{OUT}/{name}.png')

rig.animation_data_create(); rig.animation_data.action = None
rig.data.pose_position = 'REST'
lo, hi = bounds(); print('REST bounds', tuple(round(x, 2) for x in lo), tuple(round(x, 2) for x in hi))
for dark in (False, True):
    fs = []
    for yaw in (0, 45, 90, 180): shot(fs, yaw, lo, hi, dark)
    strip('turnaround_dark' if dark else 'turnaround', fs)
rig.data.pose_position = 'POSE'
if POSES:
    for dark in (False, True):
        fs = []
        for p in POSES:
            clip, fr = p.rsplit(':', 1)
            act = bpy.data.actions[clip]
            rig.animation_data.action = act
            if hasattr(rig.animation_data, 'action_slot') and act.slots: rig.animation_data.action_slot = act.slots[0]
            s.frame_set(int(float(fr)))
            l2, h2 = bounds()
            shot(fs, float(os.environ.get('YAW', 30)), Vector((min(lo.x, l2.x), min(lo.y, l2.y), min(lo.z, l2.z))), Vector((max(hi.x, h2.x), max(hi.y, h2.y), max(hi.z, h2.z))), dark)
        strip('poses_dark' if dark else 'poses', fs)
