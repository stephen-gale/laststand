# The gorilla (Classic's great apes of Stranglethorn's jungles, Feralas's Groddoc apes, Un'Goro's thunderers and the
# silverback elders), built in the broad Vanilla WoW style on KayKit's Barbarian rig: his armature and every one of the
# Adventurers' animations kept, all his meshes set aside, and a new body grown round the bones from soft blobs
# (metaballs, as the yeti's, the bear's and the worgen's), skinned with bone-heat weights and smooth-shaded.
# What sells a WoW gorilla at phone distance: a colossal hump of shoulders with the small head sunk low in front of it,
# a tall crest of fur standing up off the crown; huge long arms, the forearms thicker than the upper arms, shaggy fur
# hanging from them, ending in great pale knuckled hands; short bowed legs; a bare dark face of heavy brow ridge, a broad
# flat nose with flaring nostrils, a jutting muzzle and an underbite of two big lower tusks; a bare chest. The
# Silverback (the elders and patriarchs) adds a white beard and sideburns and a silver saddle down his back.
# (Reference brief: mobs/gorilla/reference-brief.md on the models branch.)
#
#   python scripts/blender/gorilla.py <KayKit Adventurers dir> <out dir>
# writes <out>/gorilla.glb (Mosscrest Gorilla), silverback.glb (Mosscrest Silverback), gorilla.blend, the textures,
# and the variants' textures (gorilla-variant-a: Un'Goro's slate teal, gorilla-variant-b: Feralas's Groddoc rust).
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(53)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Gorilla_Rig'
if rig.animation_data: rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1); pb.custom_shape = None
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
removed = bpy.data.collections.new('removed-original-parts'); scene.collection.children.link(removed)
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        for c in o.users_collection: c.objects.unlink(o)
        removed.objects.link(o)
removed.hide_render = removed.hide_viewport = True

# ---- 1. Metaballs ---------------------------------------------------------------------------------------------------
def family(name, res=0.018):
    mb = bpy.data.metaballs.new(name); mb.resolution = res; mb.render_resolution = res; mb.threshold = 0.6
    o = bpy.data.objects.new(name, mb); scene.collection.objects.link(o); return mb, o
def blob(mb, c, r, sx=1, sy=1, sz=1, rot=None, stiff=2.0):
    e = mb.elements.new(type='ELLIPSOID'); e.co = c; e.radius = r / 0.58; e.size_x, e.size_y, e.size_z = sx, sy, sz
    e.stiffness = stiff
    if rot is not None: e.rotation = rot
    return e
def tube(mb, a, b, ra, rb, n=5):
    for i in range(n):
        t = i / (n - 1); blob(mb, a.lerp(b, t), ra + (rb - ra) * t)
def along(d): return V((0, 1, 0)).rotation_difference(d)
def lock(mb, a, d, L, r0, n=4, curl=V((0, 0, 0)), flat=0.8):
    d = d.normalized(); p = a.copy()
    for i in range(n):
        t = i / (n - 1); dd = (d + curl * t).normalized()
        blob(mb, p, r0 * (1 - 0.72 * t), flat, 1.35, flat, rot=along(dd))
        p = p + dd * (L / (n - 1))

def to_mesh(o, name):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.name = name; ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob); return ob
def tidy(o, voxel, ratio):
    bpy.context.view_layer.objects.active = o
    m = o.modifiers.new('Remesh', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Smooth', 'SMOOTH'); m.factor = 0.5; m.iterations = 3; bpy.ops.object.modifier_apply(modifier=m.name)
    m = o.modifiers.new('Decimate', 'DECIMATE'); m.ratio = ratio; bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons: p.use_smooth = True

def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def jag(p, k=1.0):  # a ragged fur edge: a smooth wobble in space, -1..1
    return math.sin(p.x * 61 * k + p.z * 23) * 0.6 + math.sin(p.z * 47 * k - p.x * 17 + p.y * 31) * 0.4

mb, mbo = family('GorillaBody', 0.02)
# Trunk: a deep chest and belly over a narrow pelvis; a colossal hump across the shoulders, the traps rising high
# either side of the head so it sits sunk in front of them, no neck at all.
blob(mb, V((0, 0.03, 0.56)), 0.19, 1.2, 1.0, 0.9)        # the pelvis
blob(mb, V((0, -0.04, 0.76)), 0.23, 1.15, 1.05, 1.0)     # the belly
blob(mb, V((0, -0.02, 0.98)), 0.28, 1.4, 1.0, 1.0)       # the chest
blob(mb, V((0, 0.1, 1.14)), 0.3, 1.65, 0.95, 0.9)        # the hump
blob(mb, V((0, 0.16, 1.27)), 0.17, 1.4, 1.0, 0.9)        # its crown, behind and above the head
for s in (1, -1):
    blob(mb, V((0.16 * s, 0.06, 1.29)), 0.15, 1.0, 1.0, 1.0)      # the traps, up beside the head
    blob(mb, V((0.13 * s, -0.18, 1.05)), 0.13, 1.25, 0.7, 0.9)    # pectorals
    blob(mb, V((0.35 * s, 0.02, 1.14)), 0.2, 1.0, 1.0, 1.05)      # great rounded shoulders
    blob(mb, V((0.45 * s, 0.0, 1.11)), 0.15)
    # Arms: thick upper arms, thicker forearms (the gorilla's), huge hands with fat knuckled fingers.
    tube(mb, V((0.45 * s, 0, 1.107)), V((0.6 * s, 0, 1.107)), 0.12, 0.11, 5)
    tube(mb, V((0.6 * s, 0, 1.107)), V((0.8 * s, 0, 1.104)), 0.15, 0.115, 6)
    blob(mb, V((0.66 * s, 0.0, 1.12)), 0.15, 1.0, 1.05, 1.0)       # the forearm's swell
    blob(mb, V((0.88 * s, -0.01, 1.1)), 0.085, 1.35, 1.35, 0.9)    # the palm
    for k in range(4):   # fingers, fat and curling down
        y = -0.05 + 0.034 * k
        tube(mb, V((0.93 * s, y, 1.1)), V((0.99 * s, y, 1.07)), 0.036, 0.032, 3)
        blob(mb, V((1.0 * s, y, 1.045)), 0.03, 1.0, 0.95, 1.0)
    tube(mb, V((0.87 * s, -0.08, 1.09)), V((0.92 * s, -0.12, 1.07)), 0.032, 0.028, 3)   # the thumb
    # Legs: heavy thighs, short thick shins, broad flat feet.
    blob(mb, V((0.17 * s, 0.0, 0.42)), 0.165, 1.05, 1.05, 1.2)
    tube(mb, V((0.17 * s, -0.005, 0.3)), V((0.17 * s, 0.01, 0.13)), 0.125, 0.105, 4)
    blob(mb, V((0.17 * s, -0.08, 0.05)), 0.09, 1.45, 1.9, 0.6)    # the foot
    blob(mb, V((0.17 * s, 0.02, 0.06)), 0.08, 1.1, 1.0, 0.8)      # the heel
    for k in range(4):
        blob(mb, V((0.17 * s + (k - 1.5) * 0.045, -0.22, 0.045)), 0.033, 1.0, 1.3, 0.85)  # toes
    blob(mb, V((0.07 * s, -0.16, 0.05)), 0.035, 1.0, 1.3, 0.85)   # the big toe, set apart (an ape's)
    # Shaggy fur: long locks hanging from the forearms (WoW's gorillas' signature), a fringe off the shoulders,
    # a little round the flanks and the shins.
    for k in range(4):
        lock(mb, V((0.58 * s + 0.06 * k * s, 0.04, 1.03)), V((0.1 * s, 0.35, -1)), 0.25 - 0.02 * k, 0.085, n=5, flat=0.9)
    for k in range(2):
        lock(mb, V((0.62 * s + 0.08 * k * s, -0.07, 1.04)), V((0.1 * s, -0.3, -1)), 0.16, 0.07, n=4, flat=0.9)
    for k in range(3):
        lock(mb, V((0.36 * s + 0.05 * k * s, 0.08 - 0.06 * k, 1.0)), V((0.25 * s, 0.1, -1)), 0.12, 0.065, n=4)
    for k in range(2):
        lock(mb, V((0.27 * s, 0.0 + 0.08 * k, 0.78)), V((0.35 * s, 0.1, -1)), 0.13, 0.06, n=4)
    for k in range(4):
        a = math.radians(-40 + 120 * k / 3)
        lock(mb, V((0.17 * s + math.sin(a) * 0.11 * s, math.cos(a) * 0.09, 0.27)), V((math.sin(a) * 0.4 * s, 0.25, -1)), 0.1, 0.05, n=4)
# Shag down the back of the hump.
for k in range(3):
    for s in (-1, 0, 1):
        lock(mb, V((0.13 * s + R.uniform(-0.02, 0.02), 0.3, 1.18 - k * 0.14)), V((0.3 * s, 0.5, -1)), 0.11, 0.06, n=4)
bpy.context.view_layer.update()

# The head: small and low, sunk in front of the hump; an ape's face under a great straight brow ridge (built upright, facing -Y).
HC = V((0, -0.12, 1.33))
F = V((0, -1, 0)); UP = V((0, 0, 1)); X = V((1, 0, 0))
def hp(f, x, u): return HC + F * f + X * x + UP * u
hb, hbo = family('GorillaHead', 0.0065)
blob(hb, hp(-0.03, 0, 0.02), 0.098, 1.0, 1.05, 0.95)       # the skull
blob(hb, hp(-0.06, 0, 0.075), 0.06, 0.55, 1.5, 1.1)       # the sagittal crest, a ridge along the crown
blob(hb, hp(0.075, 0, 0.045), 0.048, 2.15, 1.0, 0.62)      # the heavy brow ridge, straight across, jutting over the eyes
for s in (1, -1):
    blob(hb, hp(0.06, 0.06 * s, -0.02), 0.04, 1.0, 1.0, 1.1)       # cheekbones
    blob(hb, hp(0.07, 0.055 * s, -0.07), 0.034, 1.0, 1.0, 1.1)     # the corners of the mouth
    blob(hb, hp(0.135, 0.042 * s, -0.016), 0.03, 1.1, 1.0, 0.9)    # the nostrils' broad flared wings
    blob(hb, hp(-0.02, 0.098 * s, -0.005), 0.026, 0.45, 1.0, 1.15)  # small ears, close to the head
blob(hb, hp(0.1, 0, 0.0), 0.028, 1.4, 1.0, 1.4)            # the nose's flat bridge
blob(hb, hp(0.138, 0, -0.016), 0.044, 1.75, 0.9, 0.85)      # the broad flat nose, a great pad
blob(hb, hp(0.11, 0, -0.06), 0.055, 1.55, 1.0, 0.85)       # the muzzle, jutting out under the nose
JAW_OPEN = math.radians(30)
hinge = hp(0.0, 0, -0.085)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ F
jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ UP
jb, jbo = family('GorillaJaw', 0.0065)
for s in (1, -1):
    blob(jb, hinge + jd * 0.06 + X * 0.06 * s, 0.036, 0.9, 1.7, 0.65, rot=along((jd + X * 0.2 * s).normalized()))   # the jaw's two sides
blob(jb, hinge + jd * 0.13 - jup * 0.01, 0.052, 1.6, 1.0, 0.95, rot=along(jd))     # the great jutting chin
blob(jb, hinge + jd * 0.14 + jup * 0.022, 0.03, 2.1, 0.9, 0.75, rot=along(jd))      # the lower lip, pushed out (the underbite)
mi, mio = family('GorillaMouth', 0.007)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ F
blob(mi, hinge + md * 0.04, 0.06, 1.3, 1.1, 1.0, rot=along(md))   # the gape's dark depths
blob(mi, hp(0.05, 0, -0.13), 0.05, 1.2, 1.0, 1.2)
blob(mi, hinge + jd * 0.08 + jup * 0.012, 0.032, 1.5, 1.5, 0.5, rot=along(jd))   # the tongue
# The crest of fur: a tall tuft standing up off the crown and sweeping back (the WoW gorilla's mohawk).
cr, cro = family('GorillaCrest', 0.008)
for k in range(8):
    t = k / 7
    for x in (-0.014, 0.014):
        root = hp(0.05 - 0.16 * t, x, 0.085 - 0.025 * t)
        lock(cr, root, V((x * 4, 0.2 + 0.9 * t, 1.0 - 0.3 * t)), 0.2 - 0.06 * abs(t - 0.3), 0.05, n=5, flat=0.7, curl=V((0, 0.4, 0)))
# The silverback's beard and sideburns: white fur from the cheeks down round the jaw and a beard off the chin.
rf, rfo = family('GorillaBeard', 0.009)
for s in (1, -1):
    for k in range(4):
        p = hp(0.05 - 0.03 * k, 0.085 * s, -0.04 - 0.012 * k)
        lock(rf, p, X * 0.45 * s + UP * -1.0 + F * -0.15, 0.12, 0.034, n=4, flat=1.0)
chin = hinge + jd * 0.13 - jup * 0.04
blob(rf, chin - UP * 0.045 + F * 0.01, 0.045, 1.7, 0.9, 1.0)
for k in range(5):
    x = (k - 2) * 0.03
    lock(rf, chin + X * x + F * 0.02 - UP * 0.03, V((x * 2.0, -0.7, -1)), 0.15 - 0.02 * abs(k - 2), 0.055, n=5, flat=1.0)
bpy.context.view_layer.update()

body = to_mesh(mbo, 'Gorilla_Body'); head = to_mesh(hbo, 'Gorilla_Head'); jaw = to_mesh(jbo, 'Gorilla_Jaw')
mouth = to_mesh(mio, 'Gorilla_Mouth'); crest = to_mesh(cro, 'Gorilla_Crest'); beard = to_mesh(rfo, 'Gorilla_Beard')
for o in (mbo, hbo, jbo, mio, cro, rfo): bpy.data.objects.remove(o)
tidy(body, 0.012, 0.055); tidy(head, 0.0065, 0.1); tidy(jaw, 0.006, 0.16); tidy(mouth, 0.008, 0.2); tidy(crest, 0.007, 0.1); tidy(beard, 0.007, 0.09)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
# The head drawn a little bigger than it was laid out, so the face reads at phone distance (scaled about its centre).
HS = 1.12
for o in (head, jaw, mouth, crest, beard):
    for v in o.data.vertices: v.co = HC + (v.co - HC) * HS
def hp(f, x, u): return HC + (F * f + X * x + UP * u) * HS
hinge = HC + (hinge - HC) * HS
print('TRIS body', tris(body), 'head', tris(head), 'jaw', tris(jaw), 'crest', tris(crest), 'beard', tris(beard), 'mouth', tris(mouth))

# Where the bare skin shows (worked out in the upright build, kept as an attribute through the posing): the chest
# (a gorilla's bare leathery pecs), the hands and the feet; the face is bare to the brow. 'silver': the silverback's saddle.
def skin_body(co):
    d = math.sqrt(((abs(co.x) - 0.12) / 0.13) ** 2 + ((co.z - 1.03) / 0.1) ** 2)
    chest = ss(-0.15, -0.22, co.y) * (1 - ss(0.85, 1.0, d + 0.06 * jag(co, 1.3)))   # two broad bare pecs
    hand = ss(0.83, 0.87, abs(co.x) + 0.008 * jag(co)) * ss(0.95, 1.0, co.z)
    foot = (1 - ss(0.085, 0.12, co.z + 0.01 * jag(co, 1.7))) * (1 - ss(0.95, 1.0, co.z))
    return max(chest, hand, foot)
def dark_body(co):
    return 0.0
def silver_body(co):  # the saddle: the back from the hump down to the hips, frayed at its edges
    back = ss(0.02, 0.12, co.y + 0.02 * jag(co)) * ss(0.5, 0.62, co.z + 0.03 * jag(co, 1.4)) * (1 - ss(0.3, 0.4, abs(co.x) + 0.03 * jag(co, 1.2)))
    top = ss(-0.12, 0.0, co.y + 0.03 * jag(co)) * ss(1.2, 1.3, co.z + 0.03 * jag(co, 1.4)) * (1 - ss(0.55, 0.7, abs(co.x)))   # over the hump and the shoulders' tops
    return max(back, top)
def skin_head(co):
    f = ((co - HC) / HS).dot(F); u = ((co - HC) / HS).dot(UP)
    return 1.0 - ss(-0.0, -0.06, f + 0.01 * jag(co, 2)) * ss(-0.02, 0.04, u)   # bare face, fur over the crown and the back of the head
def shade_head(co):  # 1 + the painted shadow round the eyes and under the brow
    f = ((co - HC) / HS).dot(F); u = ((co - HC) / HS).dot(UP); x = abs(((co - HC) / HS).dot(X))
    d = math.sqrt(((x - 0.04) / 0.06) ** 2 + ((u - 0.02) / 0.045) ** 2)
    eyes = 1 - ss(0.5, 1.0, d)
    band = ss(-0.014, 0.004, u) * (1 - ss(0.055, 0.075, u)) * (1 - ss(0.09, 0.11, x)) * ss(0.0, 0.04, f)
    return 1.0 + max(eyes, band * 0.75)
def set_attr(o, name, fn):
    a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(fn(v.co)) for v in o.data.vertices])
set_attr(body, 'skin', skin_body); set_attr(body, 'dark', dark_body); set_attr(body, 'silver', silver_body)
set_attr(head, 'skin', skin_head); set_attr(head, 'dark', shade_head); set_attr(jaw, 'skin', lambda co: 1.0)

# ---- 2. Skin: bone heat on the body (the IK and control bones kept out); the head's pieces ride the head bone
DEFORM = {'hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'wrist.r', 'hand.r',
          'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperleg.r', 'lowerleg.r', 'foot.r', 'toes.r'}
was = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in DEFORM
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = was[b.name]
if not body.vertex_groups: raise SystemExit('bone heat failed on body')
for x in bpy.data.objects: x.select_set(x == body)
bpy.context.view_layer.objects.active = body
bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
for o in (head, jaw, mouth, crest, beard): rigid(o, 'head')
me = body.data

# ---- 3. Parts: the tusks and teeth, eyes, nostrils, nails ----------------------------------------------------------
bm0 = bmesh.new(); bm0.from_mesh(me); bm0.verts.ensure_lookup_table(); bm0.faces.ensure_lookup_table(); bvh = BVHTree.FromBMesh(bm0)
hbm = bmesh.new(); hbm.from_mesh(head.data); hbvh = BVHTree.FromBMesh(hbm)
jbm = bmesh.new(); jbm.from_mesh(jaw.data); jbvh = BVHTree.FromBMesh(jbm)
def cast(o, d, tree=None):
    hit, n, fi, _ = (tree or bvh).ray_cast(o, d.normalized())
    return (hit, n, fi) if hit is not None else None

FUR, CLAW, TOOTH, HORN, GUM, EYE, HAIR, GLINT, TOENAIL, SOCKET = range(10)
NPART = 15.0
class Part:
    def __init__(self, name):
        self.name = name; self.verts = []; self.faces = []; self.wts = []; self.pid = []; self.g = []
    def _add(self, p, w, pid, g):
        self.verts.append(p); self.wts.append(w); self.pid.append(pid); self.g.append(g); return len(self.verts) - 1
    def spike(self, base, direction, length, width, thick, side, pid, w, bend=V((0, 0, -1)), bendk=0.0, sides=7):
        direction = direction.normalized(); side = (side - direction * side.dot(direction)).normalized(); n = direction.cross(side).normalized()
        idx = []
        for t, k in ((0.0, 1.0), (0.3, 0.88), (0.6, 0.62), (0.85, 0.32)):
            dd = (direction + bend * bendk * t * t).normalized(); p = base + dd * (length * t)
            idx.append([self._add(p + side * math.cos(a * 2 * math.pi / sides) * width * k + n * math.sin(a * 2 * math.pi / sides) * thick * k, w, pid, t) for a in range(sides)])
        tip = self._add(base + (direction + bend * bendk).normalized() * length, w, pid, 1.0)
        for a, b in zip(idx, idx[1:]):
            for i in range(sides): j = (i + 1) % sides; self.faces.append((a[i], a[j], b[j], b[i]))
        for i in range(sides): self.faces.append((idx[-1][i], idx[-1][(i + 1) % sides], tip))
        self.faces.append(tuple(reversed(idx[0])))
    def ball(self, c, r, pid, w, sq=(1, 1, 1), seg=12, ring=8):
        st = len(self.verts)
        for i in range(1, ring):
            th = math.pi * i / ring
            for j in range(seg):
                ph = 2 * math.pi * j / seg
                self._add(c + V((math.sin(th) * math.cos(ph) * r * sq[0], math.sin(th) * math.sin(ph) * r * sq[1], math.cos(th) * r * sq[2])), w, pid, i / ring)
        top = self._add(c + V((0, 0, r * sq[2])), w, pid, 0.0); bot = self._add(c - V((0, 0, r * sq[2])), w, pid, 1.0)
        for i in range(ring - 2):
            for j in range(seg):
                a = st + i * seg + j; b = st + i * seg + (j + 1) % seg; self.faces.append((a, b, b + seg, a + seg))
        for j in range(seg):
            self.faces.append((top, st + (j + 1) % seg, st + j)); l = st + (ring - 2) * seg; self.faces.append((bot, l + j, l + (j + 1) % seg))
    def ring(self, c, axis, r, h, pid, w, seg=16, thick=0.012, sq=1.0):
        """A band: a short thick-walled cylinder round axis (a bracer)."""
        axis = axis.normalized(); a = axis.cross(V((0, 0, 1)) if abs(axis.z) < 0.9 else V((1, 0, 0))).normalized(); b = axis.cross(a)
        rows = []
        for k, (dh, rr) in enumerate(((-h / 2, r), (-h / 2 + 0.008, r + thick), (h / 2 - 0.008, r + thick), (h / 2, r))):
            rows.append([self._add(c + axis * dh + (a * math.cos(2 * math.pi * j / seg) * (sq if abs(a.y) > 0.5 else 1) + b * math.sin(2 * math.pi * j / seg) * (sq if abs(b.y) > 0.5 else 1)) * rr, w, pid, k / 3) for j in range(seg)])
        for r0, r1 in zip(rows, rows[1:]):
            for j in range(seg): j2 = (j + 1) % seg; self.faces.append((r0[j], r0[j2], r1[j2], r1[j]))
    def flap(self, top_c, down, across, L, W, T, pid, w, curve=V((0, 0, 0)), point=0.5, rows=5, cols=5):
        """A flap of cloth hanging from top_c: W wide, L long, T thick, narrowing to a point; curve bows it."""
        down = down.normalized(); across = across.normalized(); n = down.cross(across).normalized()
        grid = {}
        for i in range(rows + 1):
            t = i / rows; half = W / 2 * (1 - point * t * t)
            for j in range(cols + 1):
                u = j / cols - 0.5
                p = top_c + down * (L * t) + across * (u * 2 * half) + curve * (t * t) + n * (0.012 * (1 - abs(2 * u)))
                for sd in (0, 1): grid[(i, j, sd)] = self._add(p + n * (T / 2 if sd == 0 else -T / 2), w, pid, t)
        for i in range(rows):
            for j in range(cols):
                a, b, c, d = (i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)
                self.faces.append(tuple(grid[k + (0,)] for k in (a, b, c, d)))
                self.faces.append(tuple(grid[k + (1,)] for k in (d, c, b, a)))
        for i in range(rows):
            for j in (0, cols):
                a, d = (i, j), (i + 1, j)
                q = (grid[a + (0,)], grid[d + (0,)], grid[d + (1,)], grid[a + (1,)])
                self.faces.append(q if j == 0 else tuple(reversed(q)))
        for j in range(cols):
            a, b = (rows, j), (rows, j + 1)
            self.faces.append((grid[a + (0,)], grid[b + (0,)], grid[b + (1,)], grid[a + (1,)]))
    def build(self):
        m = bpy.data.meshes.new(self.name); m.from_pydata([tuple(v) for v in self.verts], [], self.faces); m.validate()
        o = bpy.data.objects.new(self.name, m); scene.collection.objects.link(o)
        for vi, ws in enumerate(self.wts):
            for g, wt in ws:
                vg = o.vertex_groups.get(g) or o.vertex_groups.new(name=g); vg.add([vi], wt, 'REPLACE')
        a = m.attributes.new('pid', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.pid])
        a = m.attributes.new('grad', 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(x) for x in self.g])
        o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
        bmx = bmesh.new(); bmx.from_mesh(m); bmesh.ops.recalc_face_normals(bmx, faces=bmx.faces); bmx.to_mesh(m); bmx.free()
        for p in m.polygons: p.use_smooth = True
        return o


def sweep(part, pts, radii, pid, w, sides=12):
    """A tube along pts (a horn): rings of radii, closed at the root, a point at the tip; grad runs 0..1 root to tip."""
    n = len(pts); rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        a = d.cross(UP if abs(d.dot(UP)) < 0.9 else X).normalized(); b = d.cross(a)
        rings.append([part._add(p + (a * math.cos(2 * math.pi * j / sides) + b * math.sin(2 * math.pi * j / sides)) * radii[i], w, pid, i / (n - 1)) for j in range(sides)])
    tip = part._add(pts[-1] + (pts[-1] - pts[-2]).normalized() * radii[-1] * 2.5, w, pid, 1.0)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides): j2 = (j + 1) % sides; part.faces.append((r0[j], r0[j2], r1[j2], r1[j]))
    for j in range(sides): part.faces.append((rings[-1][j], rings[-1][(j + 1) % sides], tip))
    part.faces.append(tuple(reversed(rings[0])))

HW = [('head', 1.0)]
def Wt(**k): return list(k.items())
kit = Part('Gorilla_Kit')
# Eyes: small and dark amber, deep under the brow, each with a catchlight.
for s in (1, -1):
    dv = (F + X * 0.2 * s).normalized()
    h = cast(hp(0.0, 0.038 * s, 0.012) + dv * 0.3, -dv, hbvh)
    if h:
        kit.ball(h[0] - dv * 0.006, 0.026, SOCKET, HW, sq=(1.3, 0.6, 0.75), seg=10, ring=6)
        kit.ball(h[0] - dv * 0.001, 0.0125, EYE, HW, sq=(1.15, 1.0, 0.8), seg=10, ring=6)
        kit.ball(h[0] + dv * 0.0065 + UP * 0.004 + X * 0.004 * s, 0.0025, GLINT, HW, seg=6, ring=4)
# Teeth: blunt teeth along the upper lip with two short fangs at its corners; in the jaw, two great tusks jutting up
# outside the upper lip (the WoW gorilla's underbite).
for k in range(6):
    x = (k - 2.5) * 0.019; f = 0.135 - 6.0 * x * x
    h = cast(hp(f, x, -0.3), UP, hbvh)
    if h: kit.ball(h[0] - UP * 0.01, 0.011, TOOTH, HW, sq=(0.95, 0.75, 1.5), seg=8, ring=6)
for s in (1, -1):
    h = cast(hp(0.115, 0.05 * s, -0.3), UP, hbvh)
    if h: kit.spike(h[0] + UP * 0.01, -UP + F * 0.15, 0.04, 0.012, 0.011, X, TOOTH, HW, sides=6)
jdn = Matrix.Rotation(JAW_OPEN, 3, 'X') @ -UP
for k in range(4):
    x = (k - 1.5) * 0.02; f = 0.13 - 6.0 * x * x
    h = cast(hinge + (jd * f + X * x) * HS - jdn * 0.3, jdn, jbvh)
    if h: kit.ball(h[0] - jdn * 0.008, 0.0105, TOOTH, HW, sq=(0.95, 0.75, 1.3), seg=8, ring=6)
for s in (1, -1):
    h = cast(hinge + (jd * 0.115 + X * 0.058 * s) * HS - jdn * 0.3, jdn, jbvh)
    if h: kit.spike(h[0] + jdn * 0.012, -jdn + jd * 0.12 + X * 0.18 * s, 0.085, 0.019, 0.017, X, TOOTH, HW, bend=-jd, bendk=0.25, sides=7)
# Nostrils: two big dark pits flaring on the front of the broad nose.
for s in (1, -1):
    dv = (F + UP * 0.15 + X * 0.3 * s).normalized()
    h = cast(hp(0.14, 0.026 * s, -0.028) + dv * 0.3, -dv, hbvh)
    if h: kit.ball(h[0] - dv * 0.004, 0.0165, SOCKET, HW, sq=(1.1, 0.8, 0.9), seg=8, ring=5)
# Nails: a stubby pale nail on each fingertip and toe (an ape's, not a beast's claw).
for s, sd in ((1, 'l'), (-1, 'r')):
    for k in range(4):
        y = -0.05 + 0.034 * k
        h = cast(V((1.0 * s, y, 1.3)), V((0, 0, -1)))
        if h: kit.ball(h[0] + V((0, 0, 0.004)), 0.019, TOENAIL, Wt(**{f'hand.{sd}': 1.0}), sq=(1.0, 1.0, 0.5), seg=8, ring=5)
    for k in range(4):
        x = 0.17 * s + (k - 1.5) * 0.045
        h = cast(V((x, -0.6, 0.06)), V((0, 1, 0)))
        if h: kit.ball(h[0] + V((0, 0.008, 0.006)), 0.018, TOENAIL, Wt(**{f'toes.{sd}': 1.0}), sq=(1.0, 0.8, 0.55), seg=8, ring=5)
ko = kit.build()

# ---- 4. The stoop: shoulders rolled well forward, the head lifted to look ahead; very long arms and huge hands; short
# legs; baked into the rest pose so every clip plays on the gorilla's own build ----------------------------------------
rig.data.pose_position = 'POSE'
# (Steve, 2026-12-16: "almost round in shape", and if they can't run on all fours they must look as if they do: the
# trunk pitched far forward so the back is a round hump, the head lifted to look ahead, the arms long enough that the
# knuckles come down by the feet.)
SPINE, CHEST, HEAD = float(os.environ.get('G_SPINE', 26)), float(os.environ.get('G_CHEST', 34)), float(os.environ.get('G_HEAD', -56))
ARM = tuple(float(x) for x in os.environ.get('G_ARM', '1.25,1.5').split(','))
LEG = tuple(float(x) for x in os.environ.get('G_LEG', '0.78,0.72').split(','))
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
bend('spine', SPINE); bend('chest', CHEST); bend('head', HEAD)
STRETCH = {'upperarm': (1, ARM[0], 1), 'lowerarm': (1, ARM[1], 1), 'hand': (1.4, 1.4, 1.4), 'upperleg': (1, LEG[0], 1), 'lowerleg': (1, LEG[1], 1), 'foot': (1.15, 1.15, 1.15)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL' if b_ in ('upperarm', 'upperleg') else 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
foot0 = (rig.matrix_world @ rig.data.bones['foot.l'].head_local).z
bpy.context.view_layer.update()
lift = foot0 - (rig.matrix_world @ rig.pose.bones['foot.l'].head).z
rig.pose.bones['hips'].location = (0, lift + 0.036, 0)
bpy.context.view_layer.update()
print('LEGS lifted', round(lift, 3))
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Gorilla') and o.users_collection[0] != removed]
for ob in MESHES:
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob]):
        bpy.ops.object.modifier_apply(modifier='Armature')
bpy.context.view_layer.objects.active = rig; rig.select_set(True)
bpy.ops.object.mode_set(mode='POSE'); bpy.ops.pose.select_all(action='SELECT'); bpy.ops.pose.armature_apply(selected=False); bpy.ops.object.mode_set(mode='OBJECT')
for ob in MESHES: ob.modifiers.new('Armature', 'ARMATURE').object = rig
for side in ('l', 'r'):
    for b_ in STRETCH: rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL'
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
lowest = min((o.matrix_world @ v.co).z for o in MESHES for v in o.data.vertices)

# A knuckle-walk for the run (Steve, 2026-12-16): KayKit's Running_A pumps the arms up like a sprinter's, so its arm keys
# are replaced: the arms hang to the ground as in the idle and swing fore and aft from the shoulder, each with the
# opposite leg, the hands planted low, so the gorilla reads as running on all fours.
def knuckle_run(name, amp=22.0, back=16.0):
    act = bpy.data.actions[name]; cb = act.layers[0].strips[0].channelbags[0]
    idle = bpy.data.actions['Unarmed_Idle'].layers[0].strips[0].channelbags[0]
    def idle_q(bone):
        fc = {f.array_index: f for f in idle.fcurves if f.data_path == f'pose.bones["{bone}"].rotation_quaternion'}
        return Quaternion([fc[i].evaluate(10) for i in range(4)]) if fc else Quaternion()
    L = int(act.frame_range[1])
    # The leg's phase: where the left foot is furthest forward (-Y), read off the clip itself.
    rig.animation_data_create(); rig.animation_data.action = act
    if act.slots: rig.animation_data.action_slot = act.slots[0]
    fwd = []
    for f in range(L + 1):
        scene.frame_set(f); fwd.append(-(rig.matrix_world @ rig.pose.bones['foot.l'].head).y)
    fl = max(range(L + 1), key=lambda f: fwd[f])
    rig.animation_data.action = None
    for side, sgn in (('l', -1.0), ('r', 1.0)):   # the left arm swings back as the left foot comes forward
        for bone in (f'upperarm.{side}', f'lowerarm.{side}', f'wrist.{side}', f'hand.{side}'):
            q0 = idle_q(bone); M = rig.data.bones[bone].matrix_local.to_3x3()
            fcs = {f.array_index: f for f in cb.fcurves if f.data_path == f'pose.bones["{bone}"].rotation_quaternion'}
            for i in range(4):
                if i not in fcs: fcs[i] = cb.fcurves.new(f'pose.bones["{bone}"].rotation_quaternion', index=i)
                fcs[i].keyframe_points.clear()
            for f in range(0, L + 1):
                ph = math.cos(2 * math.pi * (f - fl) / L)
                if bone.startswith('upperarm'):
                    k = sgn * ph   # (+ swings the hanging arm back, - forward: reaching far forward, only a little behind)
                    Rm = Matrix.Rotation(-math.radians(back * k if k > 0 else amp * k), 3, 'X')   # (+X lifts a hanging arm forward on this rig)
                    q = (M.inverted() @ Rm @ M).to_quaternion() @ q0
                elif bone.startswith('lowerarm'):   # the elbow gives a little as the hand comes forward to plant
                    Rm = Matrix.Rotation(math.radians(-10 * max(0.0, -sgn * ph)), 3, 'X')
                    q = (M.inverted() @ Rm @ M).to_quaternion() @ q0
                else: q = q0
                for i in range(4): fcs[i].keyframe_points.insert(f, q[i], options={'FAST'})
            for i in range(4): fcs[i].update()
    print('KNUCKLE RUN', name, 'frames', L, 'left foot forward at', fl)
knuckle_run('Running_A')
print('LOWEST point', round(lowest, 3))

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = bare skin, B = a part's own gradient (the face's shade above 1); mask2: R = the silver saddle.
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def set_mask(o, fn, name='mask'):
    a = o.data.color_attributes.new(name, 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p), 1)
def skin_of(o):
    sk = o.data.attributes['skin'].data; dk = o.data.attributes['dark'].data if 'dark' in o.data.attributes else None
    return lambda o_, v, p: (FUR / NPART, sk[v.index].value, dk[v.index].value if dk else 1.0)
set_mask(body, skin_of(body)); set_mask(head, skin_of(head)); set_mask(jaw, skin_of(jaw))
set_mask(crest, lambda o, v, p: (HAIR / NPART, 0.0, 0.0)); set_mask(beard, lambda o, v, p: (CLAW / NPART, 0.0, 0.0))   # (CLAW: the beard's own id)
set_mask(mouth, lambda o, v, p: (GUM / NPART, 0.0, 0.0))
pa = ko.data.attributes['pid'].data; ga = ko.data.attributes['grad'].data
set_mask(ko, lambda o_, v, p: (pa[v.index].value / NPART, 0.0, ga[v.index].value))
sv = body.data.attributes['silver'].data
parts = [body, head, jaw, mouth, crest, beard, ko]
for o in parts:
    if o == body: set_mask(o, lambda o_, v, p: (sv[v.index].value, 0, 0), 'mask2')
    else: set_mask(o, lambda o_, v, p: (1.0 if o_ in (head,) else 0.0, 0, 0), 'mask2')
mat = bpy.data.materials.new('gorilla'); mat.use_nodes = True
for o in parts: o.data.materials.clear(); o.data.materials.append(mat)
for o in bpy.data.objects: o.select_set(False)
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003, area_weight=0.0, scale_to_bounds=False)
bpy.ops.uv.pack_islands(margin=0.003, rotate=True)
bpy.ops.object.mode_set(mode='OBJECT')
RES = 1024
scene.render.engine = 'CYCLES'; scene.cycles.device = 'CPU'; scene.cycles.samples = 4
def bake_img(name):
    im = bpy.data.images.new(name, RES, RES, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; return im
imgs = {k: bake_img(k) for k in ('mask', 'mask2', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which in ('mask', 'mask2'):
        a = N('ShaderNodeAttribute'); a.attribute_name = which; L(a.outputs['Color'], em.inputs[0])
    else:  # fur strokes hanging down (R), a finer mottle (G), facing up (B)
        tc = N('ShaderNodeTexCoord'); comb = N('ShaderNodeCombineColor')
        for ch, sc in ((0, (70, 70, 9)), (1, (30, 30, 30))):
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = sc; L(tc.outputs['Object'], mp.inputs['Vector'])
            nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 4; nz.inputs['Roughness'].default_value = 0.65
            L(mp.outputs['Vector'], nz.inputs['Vector']); L(nz.outputs['Fac'], comb.inputs[ch])
        geo = N('ShaderNodeNewGeometry'); sep = N('ShaderNodeSeparateXYZ'); L(geo.outputs['Normal'], sep.inputs[0])
        ma = N('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
        L(sep.outputs['Z'], ma.inputs[0]); L(ma.outputs[0], comb.inputs[2]); L(comb.outputs[0], em.inputs[0])
    t = N('ShaderNodeTexImage'); t.image = imgs[which]; nt.nodes.active = t
for o in bpy.data.objects: o.select_set(o in parts)
bpy.context.view_layer.objects.active = body
scene.render.bake.margin = 6
for which in ('mask', 'mask2', 'detail'):
    graph(mat, which); bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, M2, D, AO = px('mask'), px('mask2'), px('detail'), px('ao')[..., 0]
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); skin = np.clip(M[..., 1:2], 0, 1); grad = M[..., 2:3]
silver = np.clip(M2[..., 0:1], 0, 1)
streak = D[..., 0:1]; mottle = D[..., 1:2]; top = D[..., 2:3]
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Mosscrest Gorilla: Stranglethorn's jungle apes, blue-black fur shot with slate, a bare dark grey face, chest,
    # hands and feet a shade lighter.
    'gorilla': dict(fur=rgb(38, 42, 62), dark=rgb(13, 14, 22), sheen=rgb(88, 100, 136), skin=rgb(96, 98, 110), skin_d=rgb(40, 42, 52),
                    skin_l=rgb(140, 142, 152), face=rgb(92, 94, 106), face_l=rgb(146, 148, 160), hair=rgb(28, 30, 46), hair_l=rgb(84, 96, 132),
                    saddle=0.0),
    # The Mosscrest Silverback: an elder in charcoal fur with a silver saddle, a white crest, beard and sideburns.
    'silverback': dict(fur=rgb(64, 66, 76), dark=rgb(26, 27, 34), sheen=rgb(126, 130, 146), skin=rgb(84, 84, 92), skin_d=rgb(34, 34, 40),
                       skin_l=rgb(128, 126, 132), face=rgb(60, 60, 68), face_l=rgb(114, 114, 124), hair=rgb(206, 210, 218), hair_l=rgb(246, 248, 252),
                       saddle=1.0, silver=rgb(184, 190, 200), silver_d=rgb(110, 116, 128)),
    # Variants (material only): Un'Goro's slate teal and Feralas's Groddoc rust.
    'gorilla-variant-a': dict(fur=rgb(62, 104, 108), dark=rgb(24, 46, 52), sheen=rgb(130, 180, 176), skin=rgb(80, 96, 106), skin_d=rgb(32, 42, 50),
                              skin_l=rgb(128, 146, 152), face=rgb(66, 82, 96), face_l=rgb(116, 134, 148), hair=rgb(48, 86, 92), hair_l=rgb(130, 186, 180), saddle=0.0),
    'gorilla-variant-b': dict(fur=rgb(150, 76, 34), dark=rgb(70, 30, 14), sheen=rgb(214, 130, 70), skin=rgb(70, 92, 72), skin_d=rgb(30, 42, 32),
                              skin_l=rgb(116, 140, 112), face=rgb(56, 84, 62), face_l=rgb(104, 132, 104), hair=rgb(110, 50, 22), hair_l=rgb(200, 110, 56), saddle=0.0),
}
COMMON = dict(shadow=rgb(8, 9, 14), tooth=rgb(238, 226, 186), tooth_d=rgb(168, 146, 96), gum=rgb(110, 40, 36),
              eye=rgb(214, 150, 40), glint=rgb(255, 255, 255), nail=rgb(196, 190, 176), nail_d=rgb(96, 92, 86))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.4, -1, 1); up_ = np.clip((top - 0.5) * 2, -1, 1)
    fur = mix(P['fur'], P['dark'], np.clip(-up_, 0, 1) * 0.55)
    fur = mix(fur, P['dark'], np.clip(-st, 0, 1) * 0.45)
    fur = mix(fur, P['sheen'], np.clip(up_, 0, 1) * np.clip(0.2 + st, 0, 1) * 0.55)   # a slate sheen on the shoulders and arms
    if P['saddle']:
        sv = mix(P['silver'], P['silver_d'], np.clip(-st, 0, 1) * 0.6 + np.clip(-up_, 0, 1) * 0.3)
        fur = mix(fur, sv, np.clip(silver * 1.2 * (0.75 + 0.5 * np.clip(st + 0.3, 0, 1)), 0, 1) * (pid == FUR)[..., None])
    fur = fur * (1 + st * 0.08)
    sk = mix(P['skin'], P['skin_l'], np.clip(up_ * 0.6 + 0.2, 0, 1) * np.clip(mottle * 1.3, 0, 1))
    sk = mix(sk, P['skin_d'], np.clip(-up_, 0, 1) * 0.5)
    fc = mix(P['face'], P['face_l'], np.clip(up_ * 0.8, 0, 1) * 0.7)
    fc = mix(fc, P['skin_d'], np.clip(-up_, 0, 1) * 0.45)
    face = (pid == FUR)[..., None] * (grad >= 0.999)
    sk = np.where(face, mix(fc, P['shadow'], np.clip(grad - 1, 0, 1) * 0.95), sk)
    edge = np.clip(skin * 1.4 - 0.2 + st * 0.35 * (1 - skin), 0, 1)
    body = mix(fur, sk, edge)
    hair = mix(P['hair'], P['hair_l'], np.clip(st * 0.7 + up_ * 0.3 + 0.2, 0, 1))
    col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR), body, col)
    col = np.where(sel(HAIR) | sel(CLAW), hair, col)
    col = np.where(sel(TOOTH), mix(P['tooth_d'], P['tooth'], np.clip(grad * 1.6, 0, 1)), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(GLINT), P['glint'] * np.ones_like(col), col)
    col = np.where(sel(SOCKET), P['shadow'] * np.ones_like(col), col)
    col = np.where(sel(TOENAIL), mix(P['nail_d'], P['nail'], np.clip(grad * 1.5 + 0.3, 0, 1)), col)
    shade = np.where(sel(EYE) | sel(GLINT), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(192, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PAL.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/gorilla_texture.png'); TEX.image.name = 'gorilla_texture'
L(TEX.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    for c in ('mask', 'mask2'): o.data.color_attributes.remove(o.data.color_attributes[c])
    for k in ('pid', 'grad', 'skin', 'dark', 'silver'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export: the gorilla without the beard; the silverback with it, on his own atlas --------------------------------
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/gorilla.blend')
for name, keep, tex in (('gorilla', [o for o in parts if o != beard], 'gorilla'), ('silverback', parts, 'silverback')):
    TEX.image = bpy.data.images.load(f'{OUT}/{tex}_texture.png'); TEX.image.name = f'{tex}_texture'
    print(name.upper(), 'triangles', sum(tris(o) for o in keep))
    for o in bpy.data.objects: o.select_set(o == rig or o in keep)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb', export_format='GLB', use_selection=True, export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
    print('WROTE', f'{OUT}/{name}.glb')
