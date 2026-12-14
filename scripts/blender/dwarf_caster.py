# Builds the Embervein Firebinder (models/firebinder source GLB), the dwarves' fire caster, in Blender, headless, on
# the Ironguard's build: it opens dwarf.blend (scripts/blender/dwarf.py) so a rebuild of the warrior's body, head and
# beard carries over, sets the warrior's kit aside (helm, pauldrons, breastplate, tassets, mail skirt, hammer, shield)
# and dresses him as a fire priest: a long crimson robe to the ankles with a hem of molten-orange flame, a mantle and
# cloth pauldrons edged in brass, an iron circlet with a glowing ember stone, a black topknot, and a tall iron staff
# crowned with a cage of bent bars round a glowing ember. His beard is coal-black (the atlas copy repainted), the
# same coal-grey skin and ember eyes. (Reference brief: mobs/dwarf/reference-brief.md on the models branch.)
#
#   python scripts/blender/dwarf_caster.py <dwarf.blend> <out dir>
#
# Writes <out>/firebinder.glb (every clip), <out>/firebinder.blend and <out>/firebinder_texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, rgb, ss, mix, tube, ball, blade_geo, slab

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
BLEND, OUT = args[0], args[1]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BLEND)
rig = bpy.data.objects['Dwarf_Rig']
rig.data.pose_position = 'REST'
if rig.animation_data: rig.animation_data.action = None
bpy.context.view_layer.update()
removed = bpy.data.collections['removed-original-parts']
for n in rig['ironguard_kit']:
    o = bpy.data.objects[n]
    for c in o.users_collection: c.objects.unlink(o)
    removed.objects.link(o); o.hide_render = o.hide_viewport = True
base = bpy.data.materials['dwarf']
tex = next(n.image for n in base.node_tree.nodes if n.type == 'TEX_IMAGE')
mat = base.copy(); mat.name = 'firebinder'
for o in bpy.data.objects:
    if o.type == 'MESH':
        for i, sl in enumerate(o.data.materials):
            if sl == base: o.data.materials[i] = mat
K.setup(rig, tex, mat)
glow = bpy.data.materials['dwarf_glow']

# ---- The atlas, repainted: black beard, crimson robes, dark leather ----
S_SKIN, S_HAIR, S_EYE, S_BUCKLE = (0, 0), (0, 1), (0, 2), (0, 3)
S_STRAP, S_BELT, S_SHIRT, S_SLEEVE, S_FUR, S_TROUSER, S_GLOVE, S_BOOT = (0, 6), (0, 7), (1, 0), (1, 1), (1, 2), (1, 7), (2, 7), (2, 3)
S_IRON, S_TRIM, S_BRASS, S_MAIL, S_BEARD, S_BRAID, S_WOOD = (0, 4), (0, 5), (1, 5), (2, 1), (2, 4), (2, 5), (2, 6)
S_STEEL, S_HELM, S_ROBE, S_ROBE2, S_CAGE, S_LEATHER, S_HAIRK = (3, 0), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (3, 6)
BD, BM, BL = rgb(14, 12, 14), rgb(58, 52, 58), rgb(140, 132, 140)
RD, RM, RL = rgb(70, 8, 10), rgb(164, 28, 24), rgb(226, 80, 50)
FL0, FL1 = rgb(230, 80, 10), rgb(255, 200, 70)
LD, LL = rgb(30, 22, 20), rgb(86, 62, 48)
def mot(a=0.06): return K.blotch(K.SH, K.SW, amt=a)
K.recolour(*S_HAIR, BD, BM * 1.1)
def beard(u, v):
    strands = 0.5 + 0.5 * np.sin(u * 2 * np.pi * 7 + np.sin(v * 9) * 0.8)
    return mix(BD, BM, ss(0.0, 0.6, v) * 0.6 + 0.4 * strands) + (BL - BM)[None, None] * (strands > 0.85) * ss(0.4, 1.0, v) * 0.4
K.paint(S_BEARD, beard)
K.paint(S_BRAID, lambda u, v: mix(BD, BM, 0.4 + 0.6 * (0.5 + 0.5 * np.sin(v * 2 * np.pi * 6 + u * 6))) + (BL - BM)[None, None] * 0.1)
K.paint(S_HAIRK, lambda u, v: mix(BD, BM, 0.4 + 0.6 * (0.5 + 0.5 * np.sin(u * 2 * np.pi * 5))))
K.recolour(*S_SHIRT, RD, RL * 0.9, 0.06)
K.recolour(*S_SLEEVE, RD, RL * 0.9, 0.06)
K.recolour(*S_GLOVE, LD, LL); K.recolour(*S_BOOT, LD, LL)
K.recolour(*S_TROUSER, rgb(20, 16, 18), rgb(60, 50, 54))
# the robe: crimson, darker in its folds (vertical bands), a black band then a hem of flame tongues licking up it
def robe(u, v):
    folds = 0.85 + 0.15 * np.sin(u * 2 * np.pi * 8)
    col = mix(RD, RM, ss(0.0, 0.9, 1 - v) * 0.7 + 0.3) * folds * mot(0.05)
    flame = ss(0.0, 0.05, (0.2 + 0.12 * np.abs(np.sin(u * np.pi * 10))) - v)  # (v = 1 at the waist, 0 at the hem)
    col = mix(col, mix(FL0, FL1, ss(0.0, 0.15, 0.2 - v)), flame)
    col = mix(col, rgb(18, 12, 12), (np.abs(v - 0.3) < 0.025) * 1.0)
    return col
K.paint(S_ROBE, robe)
K.paint(S_ROBE2, lambda u, v: mix(RD * 0.8, RM, ss(0, 0.9, v)) * mot(0.05) + (FL1 - RM)[None, None] * ss(0.9, 0.98, v) * 0.6)
K.paint(S_CAGE, lambda u, v: mix(rgb(22, 22, 26), rgb(96, 92, 100), ss(0, 0.8, v)) + rgb(120, 110, 110)[None, None] * ss(0.88, 0.97, v) * 0.5)
img = K.save('firebinder_texture', f'{OUT}/firebinder_texture.png'); img.pack()
for n in mat.node_tree.nodes:
    if n.type == 'TEX_IMAGE': n.image = img

# ---- Measured, as in dwarf.py ----
def bh(n): return rig.matrix_world @ rig.data.bones[n].head_local
headm = bpy.data.objects['Dwarf_Head']
hv = [headm.matrix_world @ v.co for v in headm.data.vertices]
HTOP = max(p.z for p in hv)
CY = sum(p.y for p in hv) / len(hv)
eyes = [headm.matrix_world @ p.center for p in headm.data.polygons if p.material_index == 1]
EYE_Z = sum(p.z for p in eyes) / len(eyes)
def head_r(z, a):
    d = V(math.sin(a), -math.cos(a), 0)
    near = [p for p in hv if abs(p.z - z) < 0.035]
    return max([(p - V(0, CY, p.z)).dot(d) for p in near if (p - V(0, CY, p.z)).normalized().dot(d) > 0.85] or [0.2])
bv = [bpy.data.objects['Dwarf_Body'].matrix_world @ v.co for v in bpy.data.objects['Dwarf_Body'].data.vertices]
def body_r(z, a):
    d = V(math.sin(a), -math.cos(a), 0)
    near = [p for p in bv if abs(p.z - z) < 0.04]
    return max([(p - V(0, 0, p.z)).dot(d) for p in near if (p - V(0, 0, p.z)).normalized().dot(d) > 0.9] or [0.2])
HIPS, CHEST, NECK = bh('hips'), bh('chest'), bh('head')
BZ = HIPS.z + 0.14
HB = {'head': 1.0}
def wmix(a, b, t):
    out = {}
    for k, x in a.items(): out[k] = out.get(k, 0) + x * (1 - t)
    for k, x in b.items(): out[k] = out.get(k, 0) + x * t
    return {k: x for k, x in out.items() if x > 1e-3}

# ---- The robe: from the belt to the ankles, flaring; each side follows its leg more toward the hem ----
robe_p = K.Part('Dwarf_Robe')
NS, NZ = 18, 5
FOOT_Z = 0.06
r0 = {k: body_r(BZ, 2 * math.pi * k / NS) + 0.035 for k in range(NS)}
verts, faces, fuv, wts = [], [], [], []
for i in range(NZ + 1):
    t = i / NZ
    z = BZ + 0.04 + (FOOT_Z - BZ - 0.04) * t
    for k in range(NS):
        a = 2 * math.pi * k / NS
        r = r0[k] + 0.1 * t ** 1.2 * (1.15 if math.cos(a) < 0 else 1.0)
        verts.append(V(math.sin(a) * r, -math.cos(a) * r, z))
        sx = math.sin(a)
        legw = 0.65 * ss(0.15, 0.9, t) * min(1, abs(sx) * 1.6 + 0.3)
        side = 'l' if sx > 0 else 'r'
        w = {'hips': 1 - legw}
        if legw > 0: w[f'upperleg.{side}'] = legw
        wts.append(w)
for i in range(NZ):
    for k in range(NS):
        k2 = (k + 1) % NS
        faces.append((i * NS + k, (i + 1) * NS + k, (i + 1) * NS + k2, i * NS + k2))
        fuv.append([K.swatch_uv(S_ROBE, k / NS, 1 - i / NZ), K.swatch_uv(S_ROBE, k / NS, 1 - (i + 1) / NZ),
                    K.swatch_uv(S_ROBE, (k + 1) / NS, 1 - (i + 1) / NZ), K.swatch_uv(S_ROBE, (k + 1) / NS, 1 - i / NZ)])
# an inner wall, a little in, so the hem has thickness seen from below
o = len(verts)
for i in range(NZ + 1):
    for k in range(NS):
        p = verts[i * NS + k]; verts.append(V(p.x * 0.93, p.y * 0.93, p.z)); wts.append(wts[i * NS + k])
for i in range(NZ):
    for k in range(NS):
        k2 = (k + 1) % NS
        faces.append((o + i * NS + k, o + i * NS + k2, o + (i + 1) * NS + k2, o + (i + 1) * NS + k)); fuv.append([K.swatch_uv(S_ROBE2, 0.5, 0.3)] * 4)
for k in range(NS):  # (the hem's edge)
    k2 = (k + 1) % NS; b = NZ * NS
    faces.append((b + k, o + b + k, o + b + k2, b + k2)); fuv.append([K.swatch_uv(S_ROBE, 0.5, 0.02)] * 4)
robe_p.add(verts, faces, fuv, wts)
robe_p.build()

# ---- The mantle: a crimson collar over the chest and back, with cloth pauldrons edged in brass ----
mantle = K.Part('Dwarf_Mantle')
for k in range(14):
    a = 2 * math.pi * (k + 0.5) / 14
    r = body_r(CHEST.z + 0.12, a) + 0.03
    out = V(math.sin(a), -math.cos(a), 0)
    blade_geo(mantle, S_ROBE2, (out.x * r * 0.8, out.y * r * 0.8, CHEST.z + 0.22), out * 0.7 + V(0, 0, -1), out.cross(V(0, 0, 1)), 0.32, 0.26, t=0.04,
              bones={'chest': 1.0}, bend=out * 0.05, profile=(0.9, 1.0, 1.0, 0.9, 0.5))
mantle.build()
pad = K.Part('Dwarf_ClothPad_L')
SH_L = bh('upperarm.l')
PW = {'upperarm.l': 0.75, 'chest': 0.25}
PC = SH_L + V(0.07, 0, 0.08)
ball(pad, S_ROBE2, tuple(PC), (0.2, 0.2, 0.13), PW, rings=5, sides=10)
for k in range(10):
    a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
    tube(pad, S_BRASS, [tuple(PC + V(math.cos(a0) * 0.195, math.sin(a0) * 0.195, -0.03)), tuple(PC + V(math.cos(a1) * 0.195, math.sin(a1) * 0.195, -0.03))], [0.025, 0.025], PW, sides=5)
ball(pad, S_BRASS, tuple(PC + V(0.05, 0, 0.12)), (0.05, 0.05, 0.035), PW, rings=3, sides=8)
pad.build(); pad.build(mirror=True)

# ---- The head: an iron circlet round the brow with a glowing ember stone, a black topknot ----
circ = K.Part('Dwarf_Circlet')
CZ = EYE_Z + 0.09
NC = 14
ring = [V(math.sin(2 * math.pi * k / NC) * (head_r(CZ, 2 * math.pi * k / NC) + 0.015), CY - math.cos(2 * math.pi * k / NC) * (head_r(CZ, 2 * math.pi * k / NC) + 0.015), CZ) for k in range(NC)]
for k in range(NC): tube(circ, S_BRASS, [tuple(ring[k]), tuple(ring[(k + 1) % NC])], [0.025, 0.025], HB, sides=5)
slab(circ, S_CAGE, [ring[0] + V(-0.06, 0.0, -0.05), ring[0] + V(0.06, 0.0, -0.05), ring[0] + V(0.06, 0.03, -0.05), ring[0] + V(-0.06, 0.03, -0.05),
                    ring[0] + V(-0.06, 0.0, 0.07), ring[0] + V(0.06, 0.0, 0.07), ring[0] + V(0.06, 0.03, 0.07), ring[0] + V(-0.06, 0.03, 0.07)], HB)
circ.build()
gem = K.Part('Dwarf_EmberStone', glow)
ball(gem, S_EYE, tuple(ring[0] + V(0, -0.02, 0.01)), (0.045, 0.03, 0.05), HB, rings=4, sides=6)
gem.build(smooth=True)
knot = K.Part('Dwarf_Topknot')
c0 = V(0, CY + 0.08, HTOP - 0.03)
pts = [c0, c0 + V(0, 0.03, 0.1), c0 + V(0, 0.12, 0.16), c0 + V(0, 0.24, 0.1), c0 + V(0, 0.3, -0.04), c0 + V(0, 0.32, -0.18)]
tube(knot, S_HAIRK, [tuple(p) for p in pts], [0.08, 0.075, 0.07, 0.065, 0.055, 0.0], HB, sides=8)
tube(knot, S_BRASS, [tuple(c0 + V(0, 0.02, 0.06)), tuple(c0 + V(0, 0.035, 0.11))], [0.085, 0.085], HB, sides=8)
knot.build(smooth=True)
# black hair over the crown, behind the circlet (a bald grey dome read as a helm)
cap = K.Part('Dwarf_HairCap')
NH, NR = 14, 4
hverts, hfaces, huv = [], [], []
RIM = [head_r(CZ + 0.01, 2 * math.pi * k / NH) + 0.012 for k in range(NH)]
for i in range(NR + 1):
    th = (math.pi / 2) * i / NR
    for k in range(NH):
        a = 2 * math.pi * k / NH
        r = RIM[k] * math.cos(th)
        hverts.append(V(math.sin(a) * r, CY - math.cos(a) * r, CZ + 0.01 + (HTOP + 0.015 - CZ - 0.01) * math.sin(th)))
for i in range(NR):
    for k in range(NH):
        k2 = (k + 1) % NH
        hfaces.append((i * NH + k, i * NH + k2, (i + 1) * NH + k2, (i + 1) * NH + k))
        huv.append([K.swatch_uv(S_HAIRK, k / NH, i / NR), K.swatch_uv(S_HAIRK, (k + 1) / NH, i / NR), K.swatch_uv(S_HAIRK, (k + 1) / NH, (i + 1) / NR), K.swatch_uv(S_HAIRK, k / NH, (i + 1) / NR)])
cap.add(hverts, hfaces, huv, HB)
cap.build(smooth=True)
# a fringe of black hair round the back and sides of the skull, below the circlet, so the bald crown doesn't read as a helm
fringe = K.Part('Dwarf_Fringe')
for k in range(11):
    a = math.radians(70 + 220 * k / 10)
    zr = CZ - 0.05
    r = head_r(zr, a) - 0.01
    out = V(math.sin(a), -math.cos(a), 0)
    blade_geo(fringe, S_HAIRK, (out.x * r, CY + out.y * r, zr), out * 0.35 + V(0, 0, -1), out.cross(V(0, 0, 1)), 0.2 + 0.03 * (k % 2), 0.13, t=0.05,
              bones=HB, bend=out * 0.04, profile=(1.0, 1.0, 0.9, 0.6, 0.0))
fringe.build()

# ---- The staff: tall iron, held upright, a cage of four bent bars round a glowing ember at its head ----
handslot = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
# Held upright in the idle: the slot's direction that points up (leaning a little forward) at Idle's frame 10, so the
# staff stands as a staff does through the idle, the run and the cast (KayKit's hands turn the slot sideways).
rig.data.pose_position = 'POSE'
rig.animation_data_create()
act = bpy.data.actions['Idle']; rig.animation_data.action = act
if act.slots: rig.animation_data.action_slot = act.slots[0]
bpy.context.scene.frame_set(10)
Mp = rig.matrix_world @ rig.pose.bones['handslot.r'].matrix
d_local = (Mp.to_3x3().inverted() @ V(0.1, -0.3, 1).normalized()).normalized()
rig.animation_data.action = None
for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
rig.data.pose_position = 'REST'
bpy.context.view_layer.update()
SM = handslot @ V(0, 1, 0).rotation_difference(d_local).to_matrix().to_4x4()
def sp(y, x=0.0, z=0.0): return tuple(SM @ V(x, y, z))
RH = {'hand.r': 1.0}
staff = K.Part('Dwarf_Staff')
tube(staff, S_CAGE, [sp(-0.5), sp(0.3), sp(0.95)], [0.03, 0.033, 0.035], RH, sides=6)
for y in (-0.48, 0.0, 0.5): tube(staff, S_BRASS, [sp(y - 0.025), sp(y + 0.025)], [0.045, 0.045], RH, sides=6)
tube(staff, S_LEATHER, [sp(-0.1), sp(0.12)], [0.04, 0.04], RH, sides=6)
tube(staff, S_BRASS, [sp(0.9), sp(0.97)], [0.06, 0.07], RH, sides=8)
for k in range(4):
    a = math.pi / 2 * k + math.pi / 4
    c, s = math.cos(a), math.sin(a)
    tube(staff, S_CAGE, [sp(0.96, 0.06 * c, 0.06 * s), sp(1.06, 0.15 * c, 0.15 * s), sp(1.2, 0.15 * c, 0.15 * s), sp(1.3, 0.05 * c, 0.05 * s), sp(1.36, 0.0, 0.0)],
         [0.022, 0.022, 0.022, 0.02, 0.0], RH, sides=5)
tube(staff, S_IRON, [sp(-0.5), sp(-0.62)], [0.03, 0.0], RH, sides=5)
staff.build()
ember = K.Part('Dwarf_Ember', glow)
ball(ember, S_EYE, sp(1.13), (0.1, 0.1, 0.1), RH, rings=5, sides=8)
ember.build(smooth=True)

K.export('Dwarf', OUT, 'firebinder')
