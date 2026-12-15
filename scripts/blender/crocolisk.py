# Builds the Crocolisk (models/crocolisk source GLB) in Blender, headless, on scripts/blender/dragonkit.py's lofting,
# baking and painting: none of our packs has a crocodile (KayKit has no beasts, Quaternius's animals are mammals and
# dinosaurs, its snake has no legs), so, as for the dragons, the rig and clips are made here.
#
# The old world's crocolisk (Wetlands, Stranglethorn, Dustwallow, Loch Modan): long, low and sprawling on SIX short
# legs, a broad flat head with a long snout widening at the tip, fangs jutting up past the lip, whisker-like barbels
# trailing from the jaw, eyes on raised knobs under heavy brows; a broad ribbed stripe down the back flanked by two
# rows of pale bony spikes running on down the banded tail; golden scaled flanks, a pale banded belly, a steel-blue
# head and legs. One smooth body from the tail's tip to the end of the snout (so the head is never a separate piece
# stuck on), the lower jaw its own smooth piece on the jaw bone, all painted with the same masks.
#
#   python scripts/blender/crocolisk.py <out dir> [variant]      (variant: ripscale (default), green, wetlands, saltwater, drywallow)
#
# Writes <out>/crocolisk.glb (Idle, Run, Bite, Hit, Death), <out>/crocolisk.blend and <out>/Crocolisk_texture.png.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
from dragonkit import (Part, loft, cone, resample, keyed, build_part, join, eyes, bake_maps, blotch, rgb, ss,
                       finish_material, glow_material, Poser, key_clip, merge, export, sm, V, TAU,
                       R_TRUNK, R_LIMB, R_JAW, R_TOOTH, R_SPIKE, R_HORN, R_MOUTH, R_CLUB)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]; VARIANT = args[1] if len(args) > 1 else 'ripscale'
NAME = 'Crocolisk'
rad = math.radians
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# ---------------------------------------------------------------- the joints (front is -Y, up Z, metres)
SPINE = [(0, 2.85, 0.13), (0, 2.35, 0.2), (0, 1.8, 0.28), (0, 1.25, 0.37), (0, 0.85, 0.45), (0, 0.5, 0.5),
         (0, 0.0, 0.53), (0, -0.55, 0.52), (0, -0.95, 0.53), (0, -1.15, 0.54), (0, -1.4, 0.49), (0, -1.7, 0.46),
         (0, -1.95, 0.45), (0, -2.09, 0.43)]
DZ = 0.1                                             # (the whole body set this much lower: a low sprawl)
SPINE = [(x, y, max(0.05, z - DZ)) for x, y, z in SPINE]
TAIL = [SPINE[5], SPINE[4], SPINE[3], SPINE[2], SPINE[1], SPINE[0]]    # hips back to the tip
HIPS, MID, CHEST, NECK = V(SPINE[5]), V(SPINE[6]), V(SPINE[7]), V(SPINE[8])
HEAD_TIP = V(0, -2.07, 0.45 - DZ)
JAW = (V(0, -0.98, 0.39 - DZ), V(0, -2.06, 0.35 - DZ))
MOUTH_Z = 0.385 - DZ                                    # the head's flat underside (the mouth line)
# legs (left side): shoulder, elbow, wrist, ball, toe: sprawled, the upper limb out sideways, the forearm down
LEGS = {
    'front': ('chest', ['upperarm', 'forearm', 'hand', 'fingers'],
              [(0.2, -0.56, 0.44), (0.5, -0.52, 0.37), (0.57, -0.6, 0.08), (0.6, -0.68, 0.035), (0.63, -0.82, 0.03)], 1.0),
    'mid': ('chest', ['midarm', 'midfore', 'midhand', 'midfingers'],
            [(0.24, -0.04, 0.45), (0.55, 0.0, 0.37), (0.62, -0.06, 0.08), (0.65, -0.14, 0.035), (0.68, -0.28, 0.03)], 1.05),
    'back': ('hips', ['thigh', 'shin', 'foot', 'toe'],
             [(0.22, 0.5, 0.46), (0.55, 0.6, 0.38), (0.62, 0.6, 0.08), (0.65, 0.5, 0.035), (0.69, 0.33, 0.03)], 1.18),
}
# (lowered with the body: the shoulder and elbow drop, the elbow a little further out, the foot stays on the ground)
LEGS = {k: (pa, n, [(J[0][0], J[0][1], J[0][2] - DZ), (J[1][0] + 0.04, J[1][1], J[1][2] - DZ * 0.8)] + J[2:], kk)
        for k, (pa, n, J, kk) in LEGS.items()}
# the trunk's section (half-width, half-height) by y, from the snout's tip to the tail's
TRUNK_R = [(-2.1, (0.02, 0.015)), (-2.07, (0.09, 0.045)), (-1.98, (0.145, 0.07)), (-1.86, (0.135, 0.068)),
           (-1.72, (0.122, 0.07)), (-1.55, (0.135, 0.082)), (-1.38, (0.175, 0.105)), (-1.22, (0.235, 0.145)),
           (-1.06, (0.27, 0.17)), (-0.9, (0.285, 0.19)), (-0.55, (0.34, 0.235)), (0.0, (0.39, 0.255)),
           (0.5, (0.33, 0.245)), (0.85, (0.25, 0.225)), (1.25, (0.165, 0.19)), (1.8, (0.105, 0.145)),
           (2.35, (0.06, 0.09)), (2.87, (0.015, 0.02))]
JAW_R = [(-2.09, (0.02, 0.015)), (-2.05, (0.085, 0.035)), (-1.96, (0.135, 0.045)), (-1.84, (0.125, 0.044)),
         (-1.7, (0.115, 0.046)), (-1.5, (0.13, 0.055)), (-1.3, (0.17, 0.068)), (-1.12, (0.22, 0.085)),
         (-0.98, (0.24, 0.095))]
def rwide(y):
    rx, rz = keyed(TRUNK_R, y)
    return (rx * (1 + 0.12 * sm((-0.95 - y) / 0.3)), rz)
HEAD_FLAT = 0.3                                      # (the skull and snout flat on top)
HEAD_Y = -0.98                                       # where the head begins (for painting and weights)

def make_rig(name):
    arm = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, arm)
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def bone(n, h, t, parent=None):
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if parent: b.parent = eb[parent]
    bone('root', (0, 0, 0), (0, 0.3, 0))
    bone('hips', HIPS, MID, 'root')
    bone('chest', MID, CHEST, 'hips')
    bone('neck', CHEST, NECK, 'chest')
    bone('head', NECK, HEAD_TIP, 'neck')
    bone('jaw', JAW[0], JAW[1], 'head')
    prev = 'hips'
    for i in range(len(TAIL) - 1):
        bone(f'tail_{i}', TAIL[i], TAIL[i + 1], prev); prev = f'tail_{i}'
    for s, X in (('L', 1), ('R', -1)):
        for key, (parent, names, J, _) in LEGS.items():
            m = [(p[0] * X, p[1], p[2]) for p in J]
            prev = parent
            for i, n in enumerate(names):
                bone(f'{n}.{s}', m[i], m[i + 1], prev); prev = f'{n}.{s}'
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.data.display_type = 'STICK'
    return rig

# ---------------------------------------------------------------- the body
def superellipse(th, n=2.6, flat_bottom=0.0, flat_top=0.0):
    c, s_ = math.cos(th), math.sin(th)
    k = (abs(c) ** n + abs(s_) ** n) ** (-1 / n)
    if c < 0: k *= 1 - flat_bottom * abs(c) ** 2
    else: k *= 1 - flat_top * c ** 2
    return k

TAIL_B = [f'tail_{i}' for i in range(len(TAIL) - 1)]

def make_parts():
    skin = Part('Trunk', smooth=True, subdiv=True)
    path, fr = resample(SPINE, 40)
    # the head's underside held flat at the mouth line: each head section's centre set so its bottom sits there
    rads = [rwide(p.y) for p in path]
    for i, p in enumerate(path):
        if p.y < -1.08:
            k = sm((-1.08 - p.y) / 0.25)
            path[i] = V(0, p.y, p.z * (1 - k) + (MOUTH_Z + rads[i][1] * 0.92) * k)
    def shape(i, th):
        y = path[i].y
        if y < -0.95:   # the head: boxy, flat underneath, a little flat on top
            h = sm((-0.95 - y) / 0.3)
            return 1 + (superellipse(th, 2.8, 0.35, HEAD_FLAT) - 1) * h
        if y > 0.95:    # the tail: deeper than wide, a keel on top
            return superellipse(th, 2.2, 0.0, -0.08)
        return superellipse(th, 2.3, 0.25, 0.0)     # the body: a flattish belly
    loft(skin, path, rads, R_TRUNK, ['hips', 'chest', 'neck', 'head'] + TAIL_B, sides=14, bulge=shape)
    # The eyes' knobs: a raised turret each side at the back of the skull, a heavy brow arching over it.
    head = Part('Head', smooth=True, subdiv=True)
    eye_c = V(0.16, -1.12, 0.65 - DZ)
    en = V(0.8, -0.3, 0.52).normalized()         # the eye looks out, forward and up
    knob = eye_c - en * 0.035
    loft(head, [knob + V(-0.02, 0.1, -0.06), knob + V(0, 0.035, -0.005), knob + V(0, -0.04, -0.01), knob + V(-0.02, -0.1, -0.06)],
         [(0.045, 0.03), (0.065, 0.05), (0.06, 0.045), (0.03, 0.02)], R_TRUNK, ['head'], sides=10)
    # the brow: a hard bony ridge slanting down over the front of the eye (a scowl), running back and up past it into
    # a short backward spike
    brow = [eye_c + V(-0.045, -0.1, 0.0), eye_c + V(-0.02, -0.04, 0.035), eye_c + V(-0.01, 0.03, 0.05),
            eye_c + V(-0.02, 0.09, 0.05)]
    loft(head, brow, [(0.018, 0.014), (0.036, 0.026), (0.04, 0.03), (0.034, 0.026)], R_TRUNK, ['head'], sides=8)
    cone(head, eye_c + V(-0.02, 0.07, 0.045), eye_c + V(0.0, 0.2, 0.09), 0.03, ['head'], region=R_TRUNK, sides=6, n=4,
         flat=0.7, bend=V(0, 0, -0.015))
    def top_z(y):
        i = min(range(len(path)), key=lambda k: abs(path[k].y - y))
        return path[i].z + rads[i][1] * superellipse(0.0, 2.8, 0.35, HEAD_FLAT)
    # a fan of spikes back from each cheek
    knobs = Part('Knobs', smooth=True)
    for X in (1, -1):
        for y0, dz, ln, out in ((-1.02, 0.07, 0.17, 0.06), (-1.09, 0.02, 0.14, 0.07), (-1.14, -0.03, 0.1, 0.06)):
            rx = rwide(y0)[0] * 0.95
            r = V(X * rx, y0, MOUTH_Z + 0.05 + dz)
            cone(knobs, r, r + V(X * out, ln, 0.035 + dz * 0.4), 0.032, ['head'], region=R_SPIKE, sides=4, n=4, flat=0.45,
                 up=(0, 1, 0))
    knobs.fixed = [{'head': 1.0}] * len(knobs.verts)
    ax_l = V(0, -1, -0.28).normalized(); ax_h = en.cross(ax_l).normalized()   # (slanted down to the front: a glare)
    if ax_h.z < 0: ax_h = -ax_h
    ax_l = ax_h.cross(en).normalized()
    M = Matrix((en, ax_l, ax_h)).transposed()
    eye = (tuple(eye_c), (0.03, 0.05, 0.028), 0.0, M)
    # the lower jaw: its own smooth piece, flat on top under the head's underside, deep at the hinge
    jaw = Part('Jaw', smooth=True, subdiv=True)
    jy = [-0.98, -1.12, -1.3, -1.5, -1.7, -1.84, -1.96, -2.05, -2.09]
    jp, jr = [], []
    for y in jy:
        rx, rz = keyed(JAW_R, y)
        rx *= 1 + 0.12 * sm((-0.95 - y) / 0.3)
        jp.append(V(0, y, MOUTH_Z + 0.008 - rz)); jr.append((rx, rz))
    loft(jaw, jp, jr, R_JAW, ['jaw'], sides=14, bulge=lambda i, th: superellipse(th, 2.6, 0.0, 0.45))
    jaw.fixed = [{'jaw': 1.0}] * len(jaw.verts)
    # teeth: a row down each side of the upper jaw pointing down and the lower jaw's set between them pointing up,
    # the biggest at the snout's widening; two great lower fangs jut up past the lip at the tip, and two upper ones
    # hang outside the jaw just behind them.
    sharp = Part('Teeth')
    def head_rx(y): return rwide(y)[0] * superellipse(math.pi / 2, 2.8, 0.35, HEAD_FLAT)
    def jaw_rx(y): return keyed(JAW_R, y)[0] * (1 + 0.12 * sm((-0.95 - y) / 0.3)) * superellipse(math.pi / 2, 2.6, 0.0, 0.45)
    ups, downs = [], []
    y = -1.28
    while y > -2.02:
        big = 1.0 + 0.7 * math.exp(-((y + 1.93) / 0.05) ** 2) + 0.35 * math.exp(-((y + 1.62) / 0.06) ** 2)
        j = 1 + 0.18 * math.sin(y * 37.0)
        downs.append((y, 0.05 * big * j)); ups.append((y - 0.045, 0.044 * big * (2 - j))); y -= 0.09
    for X in (1, -1):
        for y, w in downs:
            r = V(X * head_rx(y) * 0.9, y, MOUTH_Z + 0.012)
            cone(sharp, r, r + V(X * 0.008, 0.005, -w), w * 0.32, ['head'], region=R_TOOTH, sides=5, n=3)
        for y, w in ups:
            r = V(X * jaw_rx(y) * 0.88, y, MOUTH_Z - 0.004)
            cone(sharp, r, r + V(X * 0.006, 0.004, w), w * 0.3, ['jaw'], region=R_TOOTH, sides=5, n=3)
        r = V(X * 0.118, -1.875, MOUTH_Z - 0.01)
        cone(sharp, r, r + V(X * 0.03, -0.015, 0.12), 0.024, ['jaw'], region=R_TOOTH, sides=6, n=4, bend=V(X * 0.01, 0, 0))
        r = V(X * 0.112, -1.66, MOUTH_Z + 0.01)
        cone(sharp, r, r + V(X * 0.022, 0.01, -0.1), 0.021, ['head'], region=R_TOOTH, sides=6, n=4)
    # the barbels: three whisker-like tendrils a side, hanging from the jaw and trailing back, thick enough to read
    for X in (1, -1):
        for y0, ln, drop in ((-1.92, 0.42, 0.24), (-1.72, 0.36, 0.2), (-1.5, 0.3, 0.16)):
            jr_ = jaw_rx(y0)
            root = V(X * jr_ * 0.85, y0, MOUTH_Z - keyed(JAW_R, y0)[1] * 1.2)
            tip = root + V(X * 0.1, ln, -drop)
            tip.z = max(tip.z, 0.08)
            cone(sharp, root, tip, 0.017, ['jaw'], region=R_CLUB, sides=6, n=7, bend=V(X * 0.05, -0.08, -0.05),
                 r_end=0.006)
    # spikes: two rows of pale bony scutes flanking the back's stripe from the neck to the tail, meeting in a crest
    # down the tail, the biggest over the shoulders and hips
    spikes = Part('Spikes')
    tb = ['hips', 'chest', 'neck'] + TAIL_B
    def frame(y):
        i = min(range(len(path)), key=lambda k: abs(path[k].y - y))
        c = path[i]; d = (path[max(i - 1, 0)] - path[min(i + 1, len(path) - 1)]).normalized()  # toward the tail
        a = V(1, 0, 0); b = d.cross(a).normalized()
        if b.z < 0: b = -b
        return c, rads[i], d, a, b
    y = -0.86
    while y < 2.6:
        c, (rx, rz), d, a, b = frame(y)
        u = (y + 0.86) / 3.4
        h = 0.06 + 0.07 * math.exp(-((y + 0.4) / 0.5) ** 2) + 0.06 * math.exp(-((y - 0.45) / 0.45) ** 2)
        h *= 1 - 0.45 * ss(0.6, 1.0, u)
        spread = 0.42 * (1 - ss(0.62, 0.92, u))     # the rows close up into one crest down the tail
        for X in ((1, -1) if spread > 0.05 else (0,)):
            th = spread * X
            k = superellipse(th, 2.3 if y < 0.95 else 2.2, 0.0, 0.0 if y < 0.95 else -0.08)
            root = c + (b * math.cos(th) * rz + a * math.sin(th) * rx) * k * 0.93
            nrm = (b * math.cos(th) * 1.0 + a * math.sin(th) * 0.6).normalized()
            tip = root + nrm * h + d * h * 0.55
            cone(spikes, root, tip, h * 0.42, tb, region=R_SPIKE, sides=4, n=4, flat=0.4, up=tuple(d))
        y += 0.15 if y < 0.9 else 0.13
    # small knobs along the upper flank: a row of low pale studs, as the old crocolisks' side scutes
    y = -0.7
    while y < 1.3:
        c, (rx, rz), d, a, b = frame(y)
        th = 1.05
        root = c + (b * math.cos(th) * rz + a * math.sin(th) * rx) * superellipse(th, 2.3, 0.25) * 0.97
        for X in (1, -1):
            r = V(root.x * X, root.y, root.z)
            nrm = (b * math.cos(th) + a * math.sin(th) * X).normalized()
            cone(spikes, r, r + nrm * 0.045 + d * 0.025, 0.03, tb, region=R_SPIKE, sides=4, n=3, flat=0.6, up=tuple(d))
        y += 0.22
    # the legs: short and thick, sprawled; a broad flat foot, four pale hooked claws
    limbs = Part('Limbs', smooth=True, subdiv=True)
    claws = Part('Claws')
    for key, (parent, names, J, k) in LEGS.items():
        bones = [parent] + [f'{n}.L' for n in names]
        loft(limbs, [V(J[0]) - V(0.08, 0, 0)] + [V(p) for p in J],
             [(0.13 * k, 0.15 * k), (0.12 * k, 0.13 * k), (0.085 * k, 0.09 * k), (0.06 * k, 0.065 * k),
              (0.08 * k, 0.04), (0.075 * k, 0.025)], R_LIMB, bones, sides=8, up=(0, -1, 0))
        toe = V(J[4]); ball = V(J[3])
        fwd = toe - ball; fwd.z = 0; fwd.normalize()
        side = V(-fwd.y, fwd.x, 0)
        if side.x < 0: side = -side
        cl = 0.07 * k
        for j, kk in enumerate((-1.5, -0.5, 0.5, 1.5)):
            root = toe - fwd * 0.03 + side * kk * 0.035 * k + V(0, 0, 0.02)
            spread = fwd.lerp(side * (1 if kk > 0 else -1), abs(kk) * 0.15).normalized()
            cone(claws, root, root + spread * cl - V(0, 0, 0.035), cl * 0.3, [bones[-1]], region=R_HORN, sides=5, n=4,
                 bend=V(0, 0, 0.02))
    claws.fixed = [{c[0]: 1.0} for c in claws.cand]
    fixed = lambda part: setattr(part, 'fixed', [({'head': 1.0} if c == ['head'] else ({'jaw': 1.0} if c == ['jaw'] else None)) for c in part.cand])
    fixed(head); fixed(sharp)
    return [(skin, False), (head, True), (knobs, False), (jaw, False), (sharp, False), (spikes, False), (limbs, True), (claws, True)], eye, path

# ---------------------------------------------------------------- the paint
PALETTES = {
    # Ripscale's skin (Steve 2026-12-15: "use Ripscale's colour"): green-grey down the sides, greener but still dull on
    # top, the head and legs the sides' grey-green, a dull cream belly, tan spikes.
    'ripscale': dict(stripe=rgb(98, 120, 78), stripe_d=rgb(58, 74, 48), flank=rgb(126, 134, 110), flank_d=rgb(92, 92, 66),
                     blue=rgb(114, 122, 100), blue_d=rgb(64, 70, 56), belly=rgb(184, 176, 140), belly_d=rgb(126, 118, 88),
                     spike=rgb(206, 184, 126), spike_d=rgb(118, 100, 64), claw=rgb(230, 224, 204), claw_d=rgb(66, 60, 48),
                     tooth=rgb(244, 236, 208), tooth_d=rgb(186, 166, 110), mouth=rgb(156, 62, 58), barbel=rgb(94, 102, 82),
                     eye=(0.95, 0.85, 0.3)),
    # The standard crocolisk (Young Wetlands, Sawtooth, Swamp of Sorrows; Steve: "the standard green one"): green all
    # over, the ribbed back a darker green, the flanks and legs yellower, a pale yellow-green belly, the head the body's
    # green, cream spikes, a tail ringed dark and light green.
    'green': dict(stripe=rgb(58, 96, 40), stripe_d=rgb(32, 54, 26), flank=rgb(124, 132, 64), flank_d=rgb(64, 84, 32),
                  blue=rgb(80, 106, 52), blue_d=rgb(40, 58, 30), belly=rgb(194, 188, 118), belly_d=rgb(130, 126, 60),
                  spike=rgb(228, 216, 140), spike_d=rgb(120, 110, 56), claw=rgb(236, 230, 206), claw_d=rgb(66, 60, 44),
                  tooth=rgb(248, 240, 210), tooth_d=rgb(190, 170, 110), mouth=rgb(160, 58, 56), barbel=rgb(70, 96, 42),
                  eye=(0.95, 0.85, 0.3)),
    # The Wetlands' and Stranglethorn's crocolisks: a teal-green ribbed back, golden scaled flanks, steel-blue head and
    # legs, a pale belly, cream spikes.
    'wetlands': dict(stripe=rgb(46, 150, 120), stripe_d=rgb(20, 84, 74), flank=rgb(196, 162, 70), flank_d=rgb(96, 92, 46),
                     blue=rgb(58, 104, 132), blue_d=rgb(28, 52, 74), belly=rgb(226, 212, 150), belly_d=rgb(160, 140, 84),
                     spike=rgb(244, 226, 160), spike_d=rgb(150, 120, 60), claw=rgb(240, 236, 220), claw_d=rgb(70, 64, 56),
                     tooth=rgb(250, 244, 220), tooth_d=rgb(196, 176, 120), mouth=rgb(176, 62, 70), barbel=rgb(40, 110, 130),
                     eye=(0.85, 0.95, 0.25)),
    # The saltwater crocolisks of the coasts: bluer all over, the flanks dull olive.
    'saltwater': dict(stripe=rgb(52, 128, 150), stripe_d=rgb(22, 62, 90), flank=rgb(150, 150, 96), flank_d=rgb(64, 80, 70),
                      blue=rgb(50, 88, 140), blue_d=rgb(22, 40, 76), belly=rgb(210, 214, 190), belly_d=rgb(130, 140, 120),
                      spike=rgb(230, 230, 200), spike_d=rgb(110, 120, 110), claw=rgb(240, 236, 220), claw_d=rgb(70, 64, 56),
                      tooth=rgb(250, 244, 220), tooth_d=rgb(196, 176, 120), mouth=rgb(170, 60, 80), barbel=rgb(36, 80, 130),
                      eye=(0.6, 0.95, 0.4)),
    # Dustwallow's drywallow crocolisks: pale bone and tan.
    'drywallow': dict(stripe=rgb(196, 170, 120), stripe_d=rgb(120, 96, 64), flank=rgb(222, 206, 160), flank_d=rgb(140, 120, 84),
                      blue=rgb(170, 150, 112), blue_d=rgb(96, 80, 58), belly=rgb(240, 232, 206), belly_d=rgb(170, 156, 120),
                      spike=rgb(250, 240, 210), spike_d=rgb(150, 130, 96), claw=rgb(60, 50, 44), claw_d=rgb(30, 26, 22),
                      tooth=rgb(250, 244, 220), tooth_d=rgb(196, 176, 120), mouth=rgb(176, 70, 70), barbel=rgb(140, 110, 80),
                      eye=(0.95, 0.75, 0.2)),
}

def paint(maps, C):
    pos, nor, par, ao = (maps[k] for k in ('pos', 'nor', 'par', 'ao'))
    H, W = pos.shape[:2]
    reg = np.floor(par[..., 2] * 16).astype(int)
    s, t = par[..., 0], par[..., 1]
    px, py, pz = pos[..., 0], pos[..., 1], pos[..., 2]
    nz = nor[..., 2]
    def mx(a, b, k):
        k = np.asarray(k, dtype=np.float32)
        return a * (1 - k[..., None]) + b * k[..., None]
    rng = np.random.default_rng(5)
    col = np.broadcast_to(C['flank'], (H, W, 3)).copy()
    # The skin, by where a texel is on the body (its baked position) so the head, trunk, legs and jaw all take the
    # same masks: the head is painted as the body is, never a different-looking piece.
    side = np.abs(px)
    # how far round from the top (0) to the bottom (1), from the normal: the stripe on top, the belly underneath
    round_ = np.clip((1 - nz) / 2, 0, 1)
    is_head = py < HEAD_Y + 0.05
    is_tail = py > 0.75
    # the back's stripe: ribbed across (dark grooves between broad plates), narrowing down the tail
    width = np.interp(py, [-1.3, -0.9, 0.0, 1.0, 2.0, 2.9], [0.1, 0.2, 0.26, 0.2, 0.08, 0.03])
    stripe_k = (1 - ss(width * 0.85, width * 1.1, side)) * ss(0.25, 0.5, nz)
    ribs = (py * 9.0) % 1.0
    stripe = mx(C['stripe'], C['stripe_d'], (1 - ss(0.0, 0.18, ribs)) * 0.7 + ss(0.82, 1.0, ribs) * 0.5)
    stripe = stripe * (0.9 + 0.2 * ss(0.3, 0.6, ribs) * (1 - ss(0.6, 0.85, ribs)))[..., None]
    # the flanks: golden scales, each a rounded plate with a dark edge (staggered rows; big enough to read)
    rows = 14.0
    rv = pz * rows; row = np.floor(rv); fv = rv - row
    cu = py * 8.0 + 0.5 * (row % 2); fu = cu - np.floor(cu)
    d = np.sqrt(((fu - 0.5) * 1.6) ** 2 + ((fv - 0.5) * 1.6) ** 2)
    scale = mx(C['flank'], C['flank_d'], ss(0.45, 0.8, d) * 0.85)
    scale = scale * (1.08 - 0.25 * fv)[..., None]
    # blue towards the head and down the legs, the flank scales fading into it
    blue = mx(C['blue'], C['blue_d'], ss(0.3, -0.6, nz) * 0.6)
    blue_k = ss(-0.75, -1.35, py) * 0.85
    skin = mx(scale, blue, blue_k)
    # the belly: pale banded plates
    plates = mx(C['belly'], C['belly_d'], ss(0.7, 1.0, (py * 7.0) % 1.0) * 0.55)
    skin = mx(skin, plates, ss(0.62, 0.8, round_))
    skin = mx(skin, stripe, stripe_k * (1 - ss(-1.25, -1.45, -py) * 0) * (1 - ss(-1.1, -1.4, py) * 0.85))
    # the head: blue-steel on top fading from the back's stripe, darker toward the snout, the pale throat below
    head_top = mx(C['blue'], C['blue_d'], ss(-1.4, -2.05, py) * 0.5 + ss(0.4, 0.1, nz) * 0.3)
    head_top = head_top * (1 - 0.13 * ss(0.45, 0.8, d))[..., None]          # (the body's scales, faint, on the head too)
    skin = mx(skin, mx(head_top, plates, ss(0.62, 0.8, round_)), ss(-1.1, -1.3, py))
    # the tail: rings, dark teal and gold
    band = ss(0.35, 0.5, (py * 3.2) % 1.0) * (1 - ss(0.85, 1.0, (py * 3.2) % 1.0))
    tail_col = mx(mx(scale, C['blue_d'], 0.35), C['stripe_d'], band * 0.75)
    tail_col = mx(tail_col, stripe, stripe_k)
    tail_col = mx(tail_col, plates, ss(0.62, 0.8, round_))
    skin = mx(skin, tail_col, ss(0.75, 1.1, py))
    # the legs: gold scaled where they leave the body, blue-steel to the feet
    leg = mx(mx(C['blue'], C['blue_d'], ss(0.2, 0.0, pz)), scale, ss(0.22, 0.36, pz) * 0.85)
    leg = mx(leg, plates, ss(0.75, 0.95, round_) * 0.6)
    col = np.where((reg == R_TRUNK)[..., None], skin, col)
    col = np.where((reg == R_LIMB)[..., None], leg, col)
    # the lower jaw: the head's blue on the sides, the pale throat underneath, the mouth's red on top
    jawc = mx(head_top if False else mx(C['blue'], C['blue_d'], ss(-1.4, -2.05, py) * 0.5), plates, ss(0.55, 0.8, round_))
    jrx = np.interp(py, [y for y, _ in JAW_R], [r[0] for _, r in JAW_R]) * (1 + 0.12 * ss(-0.95, -1.25, py))
    inner = 1 - ss(0.62, 0.78, side / np.maximum(jrx, 1e-3))
    jawc = mx(jawc, C['mouth'], ss(0.4, 0.75, nz) * inner * (1 - ss(-0.98, -0.9, py)))
    jawc = mx(jawc, C['blue_d'] * 0.45, ss(0.3, 0.6, nz) * (1 - inner) * ss(0.55, 0.75, side / np.maximum(jrx, 1e-3)) * 0.8)
    # a dark lip line along the mouth
    col = np.where((reg == R_JAW)[..., None], jawc, col)
    # the head's underside (the palate, seen when the jaw opens): the mouth's red
    palate = is_head & (nz < -0.6) & (pz < MOUTH_Z + 0.05) & (reg == R_TRUNK)
    col = np.where(palate[..., None], mx(col, C['mouth'] * 0.85, 0.9 * np.ones_like(nz)), col)
    # dark sockets round the eyes and the nostrils' holes
    P3 = pos[..., :3]
    for X in (1, -1):
        e = np.array([0.16 * X, -1.12, 0.65 - DZ], np.float32)
        dd = np.linalg.norm(P3 - e, axis=2)
        col = mx(col, C['blue_d'] * 0.5, (1 - ss(0.05, 0.085, dd)) * 0.75 * (reg == R_TRUNK))
        n_ = np.array([0.045 * X, -2.0, 0.52 - DZ], np.float32)
        dd = np.linalg.norm(P3 - n_, axis=2)
        col = mx(col, C['blue_d'] * 0.3, (1 - ss(0.012, 0.022, dd)) * (reg == R_TRUNK))
    # spikes, claws, teeth, barbels
    col = np.where((reg == R_SPIKE)[..., None], mx(C['spike_d'], C['spike'], ss(0.0, 0.7, s)), col)
    col = np.where((reg == R_HORN)[..., None], mx(C['claw_d'], C['claw'], ss(0.1, 0.6, s)), col)
    col = np.where((reg == R_TOOTH)[..., None], mx(C['tooth_d'], C['tooth'], ss(0.0, 0.5, s)), col)
    col = np.where((reg == R_CLUB)[..., None], mx(C['barbel'], C['blue_d'] * 0.8, ss(0.3, 1.0, s)), col)
    # painted light: tops lit, undersides shaded; occlusion in the creases
    light = 0.8 + 0.28 * np.clip(nz, -1, 1)
    occ = 0.45 + 0.55 * np.clip(ao[..., 0], 0, 1) ** 1.2
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

# ---------------------------------------------------------------- the clips
LEG_PHASE = {('front', 'L'): 0.0, ('mid', 'R'): 0.0, ('back', 'L'): 0.0,
             ('front', 'R'): math.pi, ('mid', 'L'): math.pi, ('back', 'R'): math.pi}

def clips(rig):
    poser = Poser(rig)
    nT = len(TAIL) - 1
    def tail(amp, ph, lift=0.0, curl=0.0):
        return {f'tail_{i}': ([(Z_, rad(amp) * (0.5 + 0.2 * i) * math.sin(ph - i * 0.8) + rad(curl)), (X_, rad(lift))], None)
                for i in range(nT)}
    def legs(fn):
        d = {}
        for (key, s), ph0 in LEG_PHASE.items():
            names = LEGS[key][1]; X = 1 if s == 'L' else -1
            for b, rots in fn(key, X, ph0, names).items():
                d[f'{b}.{s}'] = (rots, None)
        return d
    # Idle: slow breathing, the tail easing from side to side, the head lifting a little, the jaw gaping now and then
    def idle(t):
        ph = TAU * t
        gape = sm((t - 0.35) / 0.15) * (1 - sm((t - 0.7) / 0.15))
        return merge(tail(4, ph), {'chest': ([(X_, rad(-1.2 * math.sin(ph)))], None),
                                   'hips': ([], (0, 0, 0.008 * math.sin(ph)))},
                     {'neck': ([(X_, rad(-8 * gape - 1.5 * math.sin(ph))), (Z_, rad(3 * math.sin(ph)))], None)},
                     {'jaw': ([(X_, rad(1 + 13 * gape))], None)})
    key_clip(rig, 'Idle', 48, idle, poser)
    # Run: a sprawling trot on a tripod gait (front and back on one side with the middle on the other), the spine
    # snaking from side to side, the head held steady against it, the tail whipping
    def run(t):
        ph = TAU * t
        def leg(key, X, ph0, names):
            p = ph + ph0
            swing = math.sin(p); lift = max(0.0, math.cos(p))
            amp = {'front': 30, 'mid': 26, 'back': 30}[key]
            return {names[0]: [(Z_, -X * rad(amp) * swing), (Y_, -X * rad(22) * lift)],
                    names[1]: [(Y_, X * rad(14) * lift)]}
        yaw = math.sin(ph)
        return merge(legs(leg), {'chest': ([(Z_, rad(9) * yaw)], None), 'hips': ([(Z_, rad(-7) * yaw)], (0, 0, 0.015 * abs(math.cos(ph))))},
                     {'neck': ([(Z_, rad(-10) * yaw), (X_, rad(-3))], None)}, tail(14, ph + 0.6),
                     {'jaw': ([(X_, rad(2))], None)})
    key_clip(rig, 'Run', 20, run, poser)
    # Bite: the head rises and the jaws gape wide (to 45%), the lunge and snap (50%), a shake of the head, back
    def bite(t):
        wind = sm(t / 0.42) * (1 - sm((t - 0.44) / 0.08))
        strike = sm((t - 0.44) / 0.08) * (1 - sm((t - 0.7) / 0.3))
        shake = math.sin(TAU * 2 * max(0, t - 0.52)) * strike
        jaw = rad(42) * sm(t / 0.4) * (1 - sm((t - 0.46) / 0.05)) + rad(4) * strike
        return merge({'neck': ([(X_, rad(-24 * wind + 4 * strike)), (Y_, rad(14 * shake))], None),
                      'head': ([(X_, rad(-10 * wind + 2 * strike))], None),
                      'chest': ([(X_, rad(-6 * wind + 3 * strike))], None),
                      'hips': ([], (0, 0.12 * wind - 0.32 * strike, 0.03 * wind))},
                     {'jaw': ([(X_, jaw)], None)}, tail(10, TAU * t, 0, 0))
    key_clip(rig, 'Bite', 24, bite, poser)
    # Hit: a flinch, the head thrown up and aside, the jaw opening
    def hit(t):
        e = math.sin(math.pi * sm(t)) * (1 - 0.3 * t)
        return merge({'neck': ([(X_, rad(-16 * e)), (Z_, rad(12 * e))], None), 'chest': ([(Z_, rad(-6 * e))], None),
                      'hips': ([], (0, 0.1 * e, 0))}, {'jaw': ([(X_, rad(14 * e))], None)}, tail(16 * e, 1.0))
    key_clip(rig, 'Hit', 12, hit, poser)
    # Death: the legs give way and splay flat, the body slumps to the ground and rolls a little onto its side, the
    # head lolls with the jaws agape, the tail goes limp in a curve
    def death(t):
        k = sm(t / 0.55); k2 = sm((t - 0.2) / 0.6)
        def leg(key, X, ph0, names):
            low = X > 0     # (the roll lays the left side down: its legs splay flat, the right side's hang)
            return {names[0]: [(Y_, -X * rad(30 if low else -8) * k), (Z_, -X * rad(10) * k)],
                    names[1]: [(Y_, -X * rad(50 if low else 10) * k)]}
        return merge(legs(leg), {'hips': ([(Y_, rad(18) * k2)], (0, 0, -0.13 * k))},
                     {'neck': ([(Y_, rad(-18) * k2), (Z_, rad(14) * k2), (X_, rad(-14) * k2)], None)},
                     {'jaw': ([(X_, rad(16) * k2)], None)},
                     {f'tail_{i}': ([(Z_, rad(10) * k2)], None) for i in range(nT)})
    key_clip(rig, 'Death', 30, death, poser)
    rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)

# ---------------------------------------------------------------- the build
def build(out_dir, C, res=1024):
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = make_rig(f'{NAME}_Rig')
    segs = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in rig.data.bones}
    tmp = bpy.data.materials.new('tmp')
    parts, eye, _ = make_parts()
    obs = []
    for part, both in parts:
        obs.append(build_part(part, rig, segs, tmp, False))
        if both: obs.append(build_part(part, rig, segs, tmp, True))
    body = join(obs, f'{NAME}_Body')
    maps = bake_maps(body, res)
    col = paint(maps, C)
    mat = finish_material(NAME, col, res, out_dir)
    body.data.materials.clear(); body.data.materials.append(mat)
    for n in ('par', 'reg'): body.data.uv_layers.remove(body.data.uv_layers[n])
    eyes_ob = eyes(NAME, {'eye': eye}, rig, glow_material(NAME, C['eye'], 0.6), segs)
    for ob in (body, eyes_ob):
        ob.parent = rig
        ob.modifiers.new('Armature', 'ARMATURE').object = rig
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in (body, eyes_ob))
    print(NAME.upper(), 'triangles', tris, 'bones', len(rig.data.bones))
    clips(rig)
    bpy.ops.wm.save_as_mainfile(filepath=f'{out_dir}/crocolisk.blend')
    export(rig, [body, eyes_ob], f'{out_dir}/crocolisk.glb')

if __name__ == '__main__':
    build(OUT, PALETTES[VARIANT])
