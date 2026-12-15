# The yeti (Classic's great horned apes of the snows: Alterac's and Hillsbrad's yetis, Winterspring's Ice Thistles,
# Feralas's Rage Scar and Feral Scar, Dun Morogh's wendigo), built in the broad Vanilla WoW style on KayKit's Barbarian
# rig: his armature and every one of the Adventurers' animations kept, all his meshes set aside, and a new body grown
# round the bones from soft blobs (metaballs, so the forms run smoothly into one another, as the bear's and the
# worgen's), skinned with bone-heat weights and smooth-shaded.
# What sells a yeti at phone distance: a hulking barrel of a body, great humped shoulders rising either side of a small
# head set low with no neck; two long ridged horns sweeping straight out sideways and turning up at the tips; a bare
# blue ape's face, all heavy brow and flat nose, the mouth gaping on rows of teeth; a white beard and ruff; a bare blue
# chest and pot belly with a long white tuft of fur hanging down the middle; huge long arms ending in big blue hands
# with dark claws, short bowed legs on great blue clawed feet; shaggy white fur hanging from the forearms, flanks and
# shins. (Reference brief: mobs/yeti/reference-brief.md on the models branch.)
#
# The face, the beard and the body share one atlas and one palette, painted from the same masks, so the face reads as
# part of the beast and not a mask stuck on it.
#
#   python scripts/blender/yeti.py <KayKit Adventurers dir> <out dir>
# writes <out>/yeti.glb, yeti.blend, yeti_texture.png and the variants' textures (yeti-variant-a/b_texture.png).
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
ADV, OUT = args[0], os.path.abspath(args[1])
os.makedirs(OUT, exist_ok=True)
SRC = f'{ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/Barbarian.glb'
R = random.Random(41)
V = Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=SRC)
rig = bpy.data.objects['Rig']; rig.name = 'Yeti_Rig'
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
B = {b.name: (rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones}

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

mb, mbo = family('YetiBody', 0.02)
# Trunk: a deep barrel of a chest over a pot belly, a great hump across the back, the traps rising high either side of
# the head so it sits sunk between the shoulders.
blob(mb, V((0, 0.02, 0.55)), 0.2, 1.25, 1.0, 0.9)        # the pelvis
blob(mb, V((0, -0.06, 0.76)), 0.24, 1.15, 1.05, 1.0)     # the belly
blob(mb, V((0, -0.02, 0.98)), 0.27, 1.35, 1.0, 1.0)      # the chest
blob(mb, V((0, 0.08, 1.12)), 0.26, 1.5, 0.95, 0.85)      # the hump
for s in (1, -1):
    blob(mb, V((0.14 * s, 0.05, 1.26)), 0.13, 1.0, 1.0, 1.0)      # the traps, up beside the head
    blob(mb, V((0.13 * s, -0.17, 1.06)), 0.12, 1.2, 0.7, 0.9)     # pectorals
    blob(mb, V((0.33 * s, 0.02, 1.13)), 0.18, 1.0, 1.0, 1.05)     # great rounded shoulders
    blob(mb, V((0.42 * s, 0.0, 1.11)), 0.14)
    # Arms: thick upper arms, thicker shaggy forearms, big hands with knuckles.
    tube(mb, V((0.42 * s, 0, 1.107)), V((0.6 * s, 0, 1.107)), 0.115, 0.1, 5)
    tube(mb, V((0.6 * s, 0, 1.107)), V((0.76 * s, 0, 1.105)), 0.12, 0.1, 5)
    blob(mb, V((0.86 * s, -0.01, 1.1)), 0.08, 1.45, 1.3, 0.85)    # the hand
    for k in range(4):
        blob(mb, V((0.925 * s, -0.045 + 0.03 * k, 1.085)), 0.03, 1.2, 0.9, 1.0)   # knuckles
    blob(mb, V((0.84 * s, -0.08, 1.09)), 0.03, 1.4, 1.0, 0.9)    # the thumb
    # Legs: heavy thighs, short thick shins, great flat feet.
    blob(mb, V((0.17 * s, 0.0, 0.42)), 0.17, 1.05, 1.05, 1.2)
    tube(mb, V((0.17 * s, -0.005, 0.3)), V((0.17 * s, 0.01, 0.13)), 0.13, 0.11, 4)
    blob(mb, V((0.17 * s, -0.09, 0.05)), 0.09, 1.45, 1.9, 0.6)    # the foot
    blob(mb, V((0.17 * s, 0.02, 0.06)), 0.08, 1.1, 1.0, 0.8)      # the heel
    for k in range(4):
        blob(mb, V((0.17 * s + (k - 1.5) * 0.045, -0.235, 0.045)), 0.032, 1.0, 1.3, 0.85)  # toes
    # Shaggy white fur: hanging from the forearms and elbows, the shoulders' fringe, the flanks and round the shins.
    for k in range(4):
        lock(mb, V((0.5 * s + 0.07 * k * s, 0.03, 1.04)), V((0.15 * s, 0.35, -1)), 0.15, 0.06, n=4)
    for k in range(3):
        lock(mb, V((0.33 * s + 0.05 * k * s, 0.08 - 0.07 * k, 1.0)), V((0.25 * s, 0.1, -1)), 0.13, 0.065, n=4)
    for k in range(3):
        lock(mb, V((0.28 * s, -0.08 + 0.09 * k, 0.78)), V((0.35 * s, 0.1, -1)), 0.18, 0.07, n=4)
    for k in range(5):
        a = math.radians(-70 + 140 * k / 4)
        lock(mb, V((0.17 * s + math.sin(a) * 0.12 * s, math.cos(a) * 0.1, 0.3)), V((math.sin(a) * 0.4 * s, 0.25, -1)), 0.14, 0.06, n=4)
# Shag down the back of the hump.
for k in range(4):
    for s in (-1, 0, 1):
        lock(mb, V((0.12 * s + R.uniform(-0.02, 0.02), 0.26, 1.2 - k * 0.12)), V((0.3 * s, 0.5, -1)), 0.13, 0.065, n=4)
bpy.context.view_layer.update()

# The tuft: a long white V of fur hanging down the middle of the bare chest and belly to the groin.
tf, tfo = family('YetiTuft', 0.012)
for s in (-1, 0, 1):
    pts = [V((0.012 * s, -0.26, 1.17)), V((0.03 * s, -0.31, 1.0)), V((0.03 * s, -0.315, 0.8)), V((0.015 * s, -0.295, 0.62)), V((0.0, -0.25, 0.47))]
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        for j in range(3):
            t = (i * 3 + j) / (3 * (len(pts) - 1))
            blob(tf, a.lerp(b, j / 3), (0.05 if s == 0 else 0.038) * (0.55 + 1.6 * t * (1 - t) * 1.2 - 0.3 * t), 1.0, 1.0, 0.55, rot=along((b - a).normalized()))

# The head: small, broad and low, an ape's face under a heavy brow (built upright, facing -Y).
HC = V((0, -0.1, 1.38))
F = V((0, -1, 0)); UP = V((0, 0, 1)); X = V((1, 0, 0))
def hp(f, x, u): return HC + F * f + X * x + UP * u
hb, hbo = family('YetiHead', 0.0065)
# (Checked against the Classic yetis' faces: a long ape's face, narrower than it is tall; a scowling brow; a long nose
# ridge down to a big upturned snout with flaring nostrils; a huge, tall gape; small slanted eyes; big pointed ears.)
blob(hb, hp(-0.02, 0, 0.02), 0.1, 0.95, 1.0, 0.92)         # the skull: narrow, the horns on its top
blob(hb, hp(-0.07, 0, 0.0), 0.085, 1.0, 1.0, 0.9)
blob(hb, hp(0.08, 0, 0.044), 0.044, 1.95, 1.0, 0.6)       # the heavy brow ridge, jutting out over the eyes, low in the middle (a scowl)
for s in (1, -1):
    blob(hb, hp(0.08, 0.042 * s, 0.054), 0.036, 1.3, 1.0, 0.65, rot=along((F - X * 0.3 * s + UP * 0.45).normalized()))   # rising outwards
    blob(hb, hp(0.055, 0.052 * s, -0.015), 0.036, 1.0, 1.0, 1.15)    # cheekbones
    blob(hb, hp(0.07, 0.05 * s, -0.065), 0.03, 1.0, 1.0, 1.1)        # the corners of the mouth
    blob(hb, hp(0.142, 0.026 * s, -0.022), 0.021, 1.0, 1.0, 0.9)     # the nostrils' flared wings
blob(hb, hp(0.1, 0, 0.02), 0.022, 1.15, 1.0, 1.5)          # the long ridge of the nose, from the brow
blob(hb, hp(0.138, 0, -0.024), 0.036, 1.45, 0.95, 0.95, rot=along((F + UP * 0.35).normalized()))   # the big upturned snout
blob(hb, hp(0.11, 0, -0.064), 0.04, 1.75, 0.9, 0.55)       # the upper lip, curled up over the teeth
for s in (1, -1):  # big pointed ears, out and up from the sides of the head
    root = hp(-0.01, 0.092 * s, 0.01); d = (X * s + UP * 0.55 - F * 0.25).normalized()
    for i in range(6):
        t = i / 5; blob(hb, root + d * (0.13 * t), 0.042 * (1 - 0.78 * t), 0.38, 1.0, 1.2, rot=along(d), stiff=3.0)
JAW_OPEN = math.radians(66)
hinge = hp(0.01, 0, -0.07)
jd = Matrix.Rotation(JAW_OPEN, 3, 'X') @ F   # (F is -Y: a rotation about X by +a tips it down)
jup = Matrix.Rotation(JAW_OPEN, 3, 'X') @ UP
jb, jbo = family('YetiJaw', 0.0065)
for s in (1, -1):
    blob(jb, hinge + jd * 0.06 + X * 0.05 * s, 0.032, 0.9, 1.7, 0.6, rot=along((jd + X * 0.25 * s).normalized()))   # the jaw's two sides
blob(jb, hinge + jd * 0.12 - jup * 0.008, 0.044, 1.55, 1.0, 0.95, rot=along(jd))                     # the chin, a wide U
blob(jb, hinge + jd * 0.128 + jup * 0.02, 0.026, 2.0, 0.9, 0.75, rot=along(jd))          # the lower lip
mi, mio = family('YetiMouth', 0.007)
md = Matrix.Rotation(JAW_OPEN * 0.5, 3, 'X') @ F
blob(mi, hinge + md * 0.03, 0.06, 1.2, 1.1, 1.1, rot=along(md))   # the gape's dark depths, well back
blob(mi, hp(0.055, 0, -0.125), 0.05, 1.15, 1.0, 1.35)   # the throat, closing the gape behind the teeth
blob(mi, hinge + jd * 0.07 + jup * 0.012, 0.03, 1.5, 1.5, 0.5, rot=along(jd))   # the tongue, lying in the jaw
# The ruff and beard: white fur from the cheeks back round the jaw, and a beard spilling from the chin onto the chest.
rf, rfo = family('YetiRuff', 0.009)
for s in (1, -1):
    for k in range(4):
        a = math.radians(-20 + 30 * k)
        p = hp(0.04 - 0.035 * k, 0.075 * s, -0.06 - 0.01 * k)
        lock(rf, p, X * 0.5 * s + UP * -1.0 + F * -0.2, 0.11, 0.036, n=4, flat=1.0)
chin = hinge + jd * 0.12 - jup * 0.03
blob(rf, chin - UP * 0.06 + F * 0.03, 0.045, 1.7, 0.9, 1.0)   # the beard's root, under the chin (clear of the gape)
for k in range(7):
    x = (k - 3) * 0.025
    lock(rf, chin + X * x + jd * -0.02 * abs(k - 3) + F * 0.035 - UP * 0.03, V((x * 2.0, -1.0, -1)), 0.22 - 0.025 * abs(k - 3), 0.048, n=5, flat=0.8)
for s in (1, -1):
    lock(rf, hinge + X * 0.075 * s - UP * 0.03 + F * 0.03, V((0.4 * s, -0.2, -1)), 0.14, 0.04, n=4, flat=0.7)
bpy.context.view_layer.update()

body = to_mesh(mbo, 'Yeti_Body'); tuft = to_mesh(tfo, 'Yeti_Tuft'); head = to_mesh(hbo, 'Yeti_Head'); jaw = to_mesh(jbo, 'Yeti_Jaw')
mouth = to_mesh(mio, 'Yeti_Mouth'); ruff = to_mesh(rfo, 'Yeti_Ruff')
for o in (mbo, tfo, hbo, jbo, mio, rfo): bpy.data.objects.remove(o)
tidy(body, 0.012, 0.065); tidy(tuft, 0.008, 0.12); tidy(head, 0.0065, 0.1); tidy(jaw, 0.006, 0.16); tidy(mouth, 0.008, 0.2); tidy(ruff, 0.007, 0.09)
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
print('TRIS body', tris(body), 'tuft', tris(tuft), 'head', tris(head), 'jaw', tris(jaw), 'ruff', tris(ruff), 'mouth', tris(mouth))

# Where the bare blue skin shows (worked out now, in the upright build, and kept as an attribute through the posing):
# the chest and belly between the shaggy flanks, the hands, the feet, and the face up to the brow.
def skin_body(co):
    half = 0.1 + 0.15 * ss(0.58, 1.0, co.z)   # a shield of bare chest and belly, broad across the pecs, narrowing to the groin
    chest = ss(-0.13, -0.22, co.y + 0.012 * jag(co)) * ss(0.56, 0.64, co.z) * (1 - ss(1.1, 1.15, co.z + 0.012 * jag(co))) * (1 - ss(half - 0.03, half + 0.02, abs(co.x) + 0.014 * jag(co, 1.3)))
    hand = ss(0.75, 0.79, abs(co.x) + 0.008 * jag(co)) * ss(0.95, 1.0, co.z)
    foot = (1 - ss(0.085, 0.12, co.z + 0.01 * jag(co, 1.7))) * (1 - ss(0.95, 1.0, co.z))
    return max(chest, hand, foot)
def dark_body(co):  # the face's darker blue: on the hands and feet too (the chest is paler, with a cyan sheen)
    return max(ss(0.72, 0.78, abs(co.x)) * ss(0.95, 1.0, co.z), 1 - ss(0.12, 0.2, co.z))
def skin_head(co):
    f = (co - HC).dot(F); u = (co - HC).dot(UP); x = abs((co - HC).dot(X))
    return 1.0 - 0.6 * ss(-0.02, -0.1, f) * ss(0.0, 0.08, u)   # bare blue all over (as Classic's), a little fur on the back of the crown
def shade_head(co):  # 1 + the painted shadow round the eyes and under the brow (carried above 1 in the mask's dark channel)
    f = (co - HC).dot(F); u = (co - HC).dot(UP); x = abs((co - HC).dot(X))
    d = math.sqrt(((x - 0.038) / 0.058) ** 2 + ((u - 0.03) / 0.05) ** 2)
    eyes = 1 - ss(0.5, 1.0, d)
    band = ss(-0.014, 0.004, u) * (1 - ss(0.062, 0.082, u)) * (1 - ss(0.085, 0.105, x)) * ss(0.0, 0.04, f)   # up the brow's underside and lower face
    return 1.0 + max(eyes, band * 0.8)
def set_attr(o, name, fn):
    a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', [float(fn(v.co)) for v in o.data.vertices])
set_attr(body, 'skin', skin_body); set_attr(body, 'dark', dark_body); set_attr(tuft, 'dark', lambda co: 0.0); set_attr(tuft, 'skin', lambda co: 0.0); set_attr(head, 'skin', skin_head); set_attr(head, 'dark', shade_head); set_attr(jaw, 'skin', lambda co: 1.0)

for o in bpy.data.objects: o.select_set(o in (body, tuft))
bpy.context.view_layer.objects.active = body; bpy.ops.object.join()
# ---- 2. Skin: bone heat on the body and the tuft (the IK and control bones kept out); the head's pieces ride the head bone
DEFORM = {'hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'wrist.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'wrist.r', 'hand.r',
          'upperleg.l', 'lowerleg.l', 'foot.l', 'toes.l', 'upperleg.r', 'lowerleg.r', 'foot.r', 'toes.r'}
was = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in DEFORM
for o in bpy.data.objects: o.select_set(False)
body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = was[b.name]
for o in (body,):
    if not o.vertex_groups: raise SystemExit('bone heat failed on ' + o.name)
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL', limit=4)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL', lock_active=False)
def rigid(o, bone):
    vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
    o.modifiers.new('Armature', 'ARMATURE').object = rig; o.parent = rig
for o in (head, jaw, mouth, ruff): rigid(o, 'head')
me = body.data; gname = {g.index: g.name for g in body.vertex_groups}

# ---- 3. Parts: the horns, teeth and tusks, eyes, claws -----------------------------------------------------------------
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
kit = Part('Yeti_Kit')
# Horns: from the top of the skull straight out sideways, sweeping a little back, the tips turning up and forward;
# thick at the root, ridged all along (the Classic yeti's ram-like horns, drawn out wide like handlebars).
for s in (1, -1):
    pts, radii = [], []
    N = 28
    for i in range(N + 1):
        t = i / N
        x = s * (0.085 + 0.47 * t)
        up = 0.085 + 0.05 * t - 0.06 * t * t + 0.55 * max(0.0, t - 0.68) ** 2
        back = 0.07 * math.sin(math.pi * min(t, 0.85) / 0.85) - 0.09 * max(0.0, t - 0.75)
        pts.append(HC + X * x + UP * up - F * (back - 0.005))
        r = 0.039 * (1 - 0.8 * t ** 0.9)
        radii.append(r * (1 + 0.1 * (0.5 + 0.5 * math.cos(2 * math.pi * 10 * t)) * (1 - t)))
    sweep(kit, pts, radii, HORN, HW, sides=10)
# Eyes: small and dark, deep under the brow, each with a catchlight.
for s in (1, -1):
    dv = (F + X * 0.25 * s).normalized()
    h = cast(hp(0.0, 0.034 * s, 0.012) + dv * 0.3, -dv, hbvh)
    if h:
        kit.ball(h[0] - dv * 0.007, 0.028, SOCKET, HW, sq=(1.3, 0.6, 0.8), seg=10, ring=6)   # a deep shadowed socket under the brow
        kit.ball(h[0] - dv * 0.002, 0.0135, EYE, HW, sq=(1.15, 1.0, 0.75), seg=10, ring=6)   # sunk deep under the brow
        kit.ball(h[0] + dv * 0.006 + UP * 0.004 + X * 0.004 * s, 0.0025, GLINT, HW, seg=6, ring=4)
# Teeth: a row of blunt teeth along the upper lip, a row in the open jaw, and two stout tusks at its corners.
for k in range(7):
    x = (k - 3) * 0.019; f = 0.128 - 7.0 * x * x
    h = cast(hp(f, x, -0.3), UP, hbvh)
    if h: kit.ball(h[0] - UP * 0.012, 0.0115, TOOTH, HW, sq=(0.95, 0.75, 1.7 - 0.12 * abs(k - 3)), seg=8, ring=6)   # blunt and blocky, as Classic's
jdn = Matrix.Rotation(JAW_OPEN, 3, 'X') @ -UP
for k in range(6):
    x = (k - 2.5) * 0.018; f = 0.12 - 7.0 * x * x
    h = cast(hinge + jd * f + X * x - jdn * 0.3, jdn, jbvh)
    if h: kit.ball(h[0] - jdn * 0.008, 0.0105, TOOTH, HW, sq=(0.95, 0.75, 1.4), seg=8, ring=6)
for s in (1, -1):
    x = 0.05 * s; f = 0.105
    h = cast(hinge + jd * f + X * x - jdn * 0.3, jdn, jbvh)
    if h: kit.spike(h[0] + jdn * 0.01, -jdn + jd * 0.25 + X * 0.15 * s, 0.06, 0.016, 0.015, X, TOOTH, HW, bend=-jd, bendk=0.3, sides=7)
# Nostrils: two dark pits flaring on the front of the upturned snout.
for s in (1, -1):
    dv = (F + UP * 0.5 + X * 0.35 * s).normalized()
    h = cast(hp(0.14, 0.018 * s, -0.03) + dv * 0.3, -dv, hbvh)
    if h: kit.ball(h[0] - dv * 0.004, 0.0105, SOCKET, HW, sq=(1.0, 0.8, 1.0), seg=8, ring=5)
# Claws: four dark hooked claws from each hand, curving down; four stout toenails on each foot.
for s, sd in ((1, 'l'), (-1, 'r')):
    for k in range(4):
        y = -0.045 + k * 0.03
        h = cast(V((1.2 * s, y, 1.085)), V((-s, 0, 0)))
        if not h: continue
        kit.spike(h[0] - X * s * 0.012, V((s, -0.1, -0.35)), 0.09, 0.016, 0.014, V((0, 1, 0)), CLAW, Wt(**{f'hand.{sd}': 1.0}), bend=V((0, 0, -1)), bendk=0.8, sides=6)
    for k in range(4):
        x = 0.17 * s + (k - 1.5) * 0.045
        h = cast(V((x, -0.6, 0.035)), V((0, 1, 0)))
        if h: kit.spike(h[0] + V((0, 0.012, 0)), V((0, -1, -0.45)), 0.055, 0.017, 0.014, X, TOENAIL, Wt(**{f'toes.{sd}': 1.0}), bendk=0.8, sides=6)
ko = kit.build()

# ---- 4. A heavy stoop (the shoulders rolled forward, the head lifted to look ahead); long arms and big hands; short
# legs on big feet; baked into the rest pose so every clip plays on the yeti's own build --------------------------------
rig.data.pose_position = 'POSE'
def bend(bone, deg):
    M = rig.data.bones[bone].matrix_local.to_3x3(); Rm = Matrix.Rotation(math.radians(deg), 3, 'X')
    rig.pose.bones[bone].rotation_quaternion = (M.inverted() @ Rm @ M).to_quaternion()
bend('spine', 8); bend('chest', 14); bend('head', -18)
STRETCH = {'upperarm': (1, 1.12, 1), 'lowerarm': (1, 1.28, 1), 'hand': (1.35, 1.35, 1.35), 'upperleg': (1, 0.88, 1), 'lowerleg': (1, 0.82, 1), 'foot': (1.15, 1.15, 1.15)}
for side in ('l', 'r'):
    for b_, sc in STRETCH.items():
        rig.data.bones[f'{b_}.{side}'].inherit_scale = 'FULL' if b_ in ('upperarm', 'upperleg') else 'NONE'
        rig.pose.bones[f'{b_}.{side}'].scale = sc
foot0 = (rig.matrix_world @ rig.data.bones['foot.l'].head_local).z
bpy.context.view_layer.update()
lift = foot0 - (rig.matrix_world @ rig.pose.bones['foot.l'].head).z
rig.pose.bones['hips'].location = (0, lift, 0)
bpy.context.view_layer.update()
print('LEGS lifted', round(lift, 3), 'foot now', round((rig.matrix_world @ rig.pose.bones['foot.l'].head).z, 3))
MESHES = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Yeti') and o.users_collection[0] != removed]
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
print('LOWEST point', round(lowest, 3))

# ---- 5. Paint: masks baked in Cycles, the palettes laid on them in numpy ------------------------------------------
# mask: R = part, G = bare skin, B = a part's own gradient.
rig.data.pose_position = 'REST'; bpy.context.view_layer.update()
def set_mask(o, fn):
    a = o.data.color_attributes.new('mask', 'FLOAT_COLOR', 'CORNER')
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.vertices[o.data.loops[li].vertex_index]; a.data[li].color = (*fn(o, v, p), 1)
def skin_of(o):
    sk = o.data.attributes['skin'].data; dk = o.data.attributes['dark'].data if 'dark' in o.data.attributes else None
    return lambda o_, v, p: (FUR / NPART, sk[v.index].value, dk[v.index].value if dk else 1.0)
set_mask(body, skin_of(body)); set_mask(head, skin_of(head)); set_mask(jaw, skin_of(jaw))
set_mask(ruff, lambda o, v, p: (HAIR / NPART, 0.0, 0.0))
set_mask(mouth, lambda o, v, p: (GUM / NPART, 0.0, 0.0))
pa = ko.data.attributes['pid'].data; ga = ko.data.attributes['grad'].data
set_mask(ko, lambda o_, v, p: (pa[v.index].value / NPART, 0.0, ga[v.index].value))
parts = [body, head, jaw, mouth, ruff, ko]
mat = bpy.data.materials.new('yeti'); mat.use_nodes = True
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
imgs = {k: bake_img(k) for k in ('mask', 'detail', 'ao')}
def graph(m, which):
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    em = N('ShaderNodeEmission'); L(em.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
    if which == 'mask':
        a = N('ShaderNodeAttribute'); a.attribute_name = 'mask'; L(a.outputs['Color'], em.inputs[0])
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
for which in ('mask', 'detail'):
    graph(mat, which); bpy.ops.object.bake(type='EMIT')
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = imgs['ao']
scene.cycles.samples = 48
bpy.ops.object.bake(type='AO')
def px(k): return np.array(imgs[k].pixels[:], dtype=np.float32).reshape(RES, RES, 4)
M, D, AO = px('mask'), px('detail'), px('ao')[..., 0]
print('MASK max dark+shade', float(M[..., 2].max()))
def box(x, r=3):
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    x = np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 0, x)
    return np.apply_along_axis(lambda c: np.convolve(c, k, 'same'), 1, x)
AO = box(AO)
pid = np.rint(M[..., 0] * NPART).astype(int); skin = np.clip(M[..., 1:2], 0, 1); grad = M[..., 2:3]
streak = D[..., 0:1]; mottle = D[..., 1:2]; top = D[..., 2:3]
ao = (0.5 + 0.5 * np.clip(AO, 0, 1))[..., None]
def rgb(*c): return np.array(c, dtype=np.float32) / 255
def mix(a, b, t): return a * (1 - t) + b * t
PAL = {
    # The Rimehorn Yeti: white fur shaded blue-grey (Alterac's and Hillsbrad's mountain yetis), bare slate-blue skin
    # with a paler blue chest and belly, tan horns darkening to the tips.
    'yeti': dict(fur=rgb(220, 226, 234), dark=rgb(124, 140, 170), frost=rgb(250, 252, 255), skin=rgb(84, 118, 166), skin_d=rgb(30, 44, 80),
                 skin_l=rgb(116, 192, 214), face=rgb(58, 80, 122), face_l=rgb(110, 136, 172), horn=rgb(196, 160, 112), horn_d=rgb(92, 64, 42)),
    # Variants (material only): an Ice Thistle's lavender fur on violet skin, and a Feral Scar's mossy green.
    'yeti-variant-a': dict(fur=rgb(206, 186, 224), dark=rgb(116, 92, 150), frost=rgb(236, 226, 246), skin=rgb(98, 74, 156), skin_d=rgb(50, 34, 92),
                           skin_l=rgb(146, 116, 206), face=rgb(76, 56, 124), face_l=rgb(124, 98, 170), horn=rgb(150, 100, 96), horn_d=rgb(70, 40, 44)),
    'yeti-variant-b': dict(fur=rgb(96, 140, 66), dark=rgb(40, 66, 30), frost=rgb(150, 190, 104), skin=rgb(52, 84, 46), skin_d=rgb(24, 40, 22),
                           skin_l=rgb(92, 140, 70), face=rgb(40, 66, 36), face_l=rgb(76, 112, 60), horn=rgb(120, 96, 66), horn_d=rgb(48, 36, 26)),
}
COMMON = dict(shadow=rgb(10, 13, 28), claw=rgb(40, 40, 52), claw_l=rgb(196, 170, 120), tooth=rgb(236, 218, 160), tooth_d=rgb(170, 140, 84), gum=rgb(124, 46, 30),
              eye=rgb(214, 232, 72), glint=rgb(255, 255, 255), nail=rgb(214, 192, 150), nail_d=rgb(110, 90, 66))
def paint(P):
    P = {**COMMON, **P}
    st = np.clip((streak - 0.5) * 2.4, -1, 1); up_ = np.clip((top - 0.5) * 2, -1, 1)
    fur = mix(P['fur'], P['dark'], np.clip(-up_, 0, 1) * 0.6)
    fur = mix(fur, P['dark'], np.clip(-st, 0, 1) * 0.5)   # strokes of grey-blue through the white, as Classic's coat
    fur = mix(fur, P['frost'], np.clip(up_, 0, 1) * np.clip(0.3 + st, 0, 1) * 0.6)
    fur = fur * (1 + st * 0.08)
    sk = mix(P['skin'], P['skin_l'], np.clip(up_ * 0.6 + 0.3, 0, 1) * np.clip(mottle * 1.3, 0, 1))   # the chest: a cyan sheen
    sk = mix(sk, P['skin_d'], np.clip(-up_, 0, 1) * 0.5)
    fc = mix(P['face'], P['face_l'], np.clip(up_ * 0.8, 0, 1) * 0.7)   # face, hands, feet: darker, lit on the brow and snout
    fc = mix(fc, P['skin_d'], np.clip(-up_, 0, 1) * 0.45)
    sk = mix(sk, fc, np.clip(grad, 0, 1))
    sk = mix(sk, P['shadow'], np.clip(grad - 1, 0, 1) * 0.95)   # the brow's shadow over the eyes
    # Fur thins into the skin along strokes, so the edge reads as hair, not as a seam.
    edge = np.clip(skin * 1.4 - 0.2 + st * 0.35 * (1 - skin), 0, 1)
    body = mix(fur, sk, edge)
    col = np.zeros((RES, RES, 3), np.float32); sel = lambda k: (pid == k)[..., None]
    col = np.where(sel(FUR), body, col)
    col = np.where(sel(HAIR), mix(fur, P['frost'], np.clip(st * 0.6, 0, 1)), col)
    col = np.where(sel(CLAW), mix(P['claw'], P['claw_l'], np.clip((grad - 0.55) * 2.5, 0, 1)), col)
    col = np.where(sel(TOOTH), mix(P['tooth_d'], P['tooth'], np.clip(grad * 1.6, 0, 1)), col)
    col = np.where(sel(GUM), P['gum'] * np.ones_like(col), col)
    col = np.where(sel(EYE), P['eye'] * np.ones_like(col), col)
    col = np.where(sel(GLINT), P['glint'] * np.ones_like(col), col)
    col = np.where(sel(SOCKET), P['skin_d'] * 0.8 * np.ones_like(col), col)
    col = np.where(sel(TOENAIL), mix(P['nail_d'], P['nail'], np.clip(grad * 1.5, 0, 1)), col)
    ridge = 0.5 + 0.5 * np.cos(2 * np.pi * 10 * grad)
    hn = mix(P['horn'], P['horn_d'], np.clip(grad * 1.25, 0, 1) ** 1.3) * (0.78 + 0.22 * ridge)
    hn = mix(hn, hn * 1.25, np.clip(up_, 0, 1) * 0.5)
    col = np.where(sel(HORN), hn, col)
    shade = np.where(sel(EYE) | sel(GLINT), 1.0, ao)
    return np.clip(col * shade, 0, 1)
def save(col, path):
    from PIL import Image
    Image.fromarray((np.flipud(col) * 255 + 0.5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).quantize(192, dither=Image.Dither.NONE).convert('RGB').save(path)
for k, P in PAL.items(): save(paint(P), f'{OUT}/{k}_texture.png')

nt = mat.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
bsdf = N('ShaderNodeBsdfPrincipled'); bsdf.inputs['Roughness'].default_value = 0.85; bsdf.inputs['Specular IOR Level'].default_value = 0.2
TEX = N('ShaderNodeTexImage'); TEX.image = bpy.data.images.load(f'{OUT}/yeti_texture.png'); TEX.image.name = 'yeti_texture'
L(TEX.outputs['Color'], bsdf.inputs['Base Color']); L(bsdf.outputs[0], N('ShaderNodeOutputMaterial').inputs['Surface'])
for o in parts:
    o.data.color_attributes.remove(o.data.color_attributes['mask'])
    for k in ('pid', 'grad', 'skin', 'dark'):
        if k in o.data.attributes: o.data.attributes.remove(o.data.attributes[k])

# ---- 6. Export -------------------------------------------------------------------------------------------------------
rig.data.pose_position = 'POSE'
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/yeti.blend')
print('YETI triangles', sum(tris(o) for o in parts))
for o in bpy.data.objects: o.select_set(o == rig or o in parts)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/yeti.glb', export_format='GLB', use_selection=True, export_animations=True,
                          export_animation_mode='ACTIONS', export_skins=True, export_image_format='AUTO')
print('WROTE', f'{OUT}/yeti.glb')
