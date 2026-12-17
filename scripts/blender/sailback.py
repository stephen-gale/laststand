# Builds the Ridgesail Basker (models/sailback source GLB) in Blender, headless, on scripts/blender/dragonkit.py's
# lofting, baking and painting, the crocolisk's road (crocolisk.py): no pack has a sail-backed lizard, so the rig and
# clips are made here.
#
# Un'Goro's sail-backed lizards (Classic's Young, plain and Elder Diemetradons; the Searing Gorge's red Incendosaurs
# on the same model): a squat, heavy lizard low on four short sprawled legs, a broad blunt head with small beady eyes
# under heavy brows and two pale tusks jutting up from the lower jaw, a frill of short spikes back from the cheeks, and
# the great sail: a tall red-brown membrane strung on stiff spines from the shoulders to the hips, running on low down
# the tail. Yellow-green skin blotched darker green on the back, a pale belly. One smooth body from the tail's tip to
# the snout, the lower jaw its own piece on the jaw bone, the sail a thick slab (never paper-thin) on the spine bones.
#
#   python scripts/blender/sailback.py <out dir> [variant]      (variant: ungoro (default), elder, incendo)
#
# Writes <out>/sailback.glb (Idle, Run, Bite, Hit, Death), <out>/sailback.blend and <out>/Sailback_texture.png.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
from dragonkit import (Part, loft, cone, resample, keyed, build_part, join, eyes, bake_maps, blotch, rgb, ss,
                       finish_material, glow_material, Poser, key_clip, merge, export, sm, V, TAU,
                       R_TRUNK, R_LIMB, R_JAW, R_TOOTH, R_SPIKE, R_HORN, R_MOUTH, R_CLUB, R_MEMBRANE, R_SPAR)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]; VARIANT = args[1] if len(args) > 1 else 'ungoro'
NAME = 'Sailback'
rad = math.radians
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)

# ---------------------------------------------------------------- the joints (front is -Y, up Z, metres)
SPINE = [(0, 2.7, 0.12), (0, 2.2, 0.2), (0, 1.65, 0.3), (0, 1.15, 0.42), (0, 0.75, 0.52), (0, 0.42, 0.58),
         (0, 0.0, 0.62), (0, -0.5, 0.62), (0, -0.82, 0.6), (0, -1.0, 0.58), (0, -1.2, 0.54), (0, -1.4, 0.5),
         (0, -1.55, 0.47), (0, -1.64, 0.45)]
DZ = 0.08
SPINE = [(x, y, max(0.05, z - DZ)) for x, y, z in SPINE]
TAIL = [SPINE[5], SPINE[4], SPINE[3], SPINE[2], SPINE[1], SPINE[0]]
HIPS, MID, CHEST, NECK = V(SPINE[5]), V(SPINE[6]), V(SPINE[7]), V(SPINE[8])
HEAD_TIP = V(0, -1.64, 0.45 - DZ)
MOUTH_Z = 0.4 - DZ
JAW = (V(0, -0.86, 0.36 - DZ), V(0, -1.62, 0.32 - DZ))
LEGS = {
    'front': ('chest', ['upperarm', 'forearm', 'hand', 'fingers'],
              [(0.26, -0.5, 0.5), (0.52, -0.48, 0.38), (0.57, -0.56, 0.08), (0.6, -0.64, 0.035), (0.62, -0.78, 0.03)], 1.3),
    'back': ('hips', ['thigh', 'shin', 'foot', 'toe'],
             [(0.26, 0.42, 0.52), (0.55, 0.56, 0.4), (0.6, 0.55, 0.08), (0.62, 0.45, 0.035), (0.65, 0.29, 0.03)], 1.42),
}
LEGS = {k: (pa, n, [(J[0][0], J[0][1], J[0][2] - DZ), (J[1][0] + 0.03, J[1][1], J[1][2] - DZ * 0.8)] + J[2:], kk)
        for k, (pa, n, J, kk) in LEGS.items()}
TRUNK_R = [(-1.66, (0.03, 0.02)), (-1.63, (0.13, 0.07)), (-1.56, (0.19, 0.1)), (-1.45, (0.21, 0.115)),
           (-1.3, (0.22, 0.125)), (-1.15, (0.24, 0.14)), (-1.0, (0.28, 0.17)), (-0.86, (0.31, 0.2)),
           (-0.6, (0.4, 0.26)), (0.0, (0.45, 0.3)), (0.42, (0.39, 0.28)), (0.8, (0.28, 0.24)), (1.15, (0.2, 0.19)),
           (1.65, (0.13, 0.14)), (2.2, (0.07, 0.08)), (2.72, (0.015, 0.02))]
JAW_R = [(-1.65, (0.03, 0.015)), (-1.6, (0.13, 0.04)), (-1.5, (0.18, 0.05)), (-1.3, (0.2, 0.06)), (-1.1, (0.23, 0.075)),
         (-0.86, (0.27, 0.09))]
def rwide(y):
    rx, rz = keyed(TRUNK_R, y)
    return (rx * (1 + 0.1 * sm((-0.85 - y) / 0.3)), rz)
HEAD_FLAT = 0.22
HEAD_Y = -0.86
EYE_C = V(0.2, -1.02, 0.66 - DZ)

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

def superellipse(th, n=2.6, flat_bottom=0.0, flat_top=0.0):
    c, s_ = math.cos(th), math.sin(th)
    k = (abs(c) ** n + abs(s_) ** n) ** (-1 / n)
    if c < 0: k *= 1 - flat_bottom * abs(c) ** 2
    else: k *= 1 - flat_top * c ** 2
    return k

TAIL_B = [f'tail_{i}' for i in range(len(TAIL) - 1)]
# the sail's height over the back by y: tall and arched over the shoulders and middle, dropping at the hips, then a
# low fin on down the tail
SAIL_Y = [-0.78, -0.6, -0.35, -0.05, 0.25, 0.5, 0.72, 0.92, 1.3, 1.8, 2.3, 2.6]
SAIL_H = [0.06, 0.5, 0.8, 0.88, 0.78, 0.55, 0.32, 0.3, 0.26, 0.17, 0.08, 0.02]
SPINE_STEP = 0.16

def make_parts():
    skin = Part('Trunk', smooth=True, subdiv=True)
    path, fr = resample(SPINE, 40)
    rads = [rwide(p.y) for p in path]
    for i, p in enumerate(path):
        if p.y < -0.95:
            k = sm((-0.95 - p.y) / 0.25)
            path[i] = V(0, p.y, p.z * (1 - k) + (MOUTH_Z + rads[i][1] * 0.92) * k)
    def shape(i, th):
        y = path[i].y
        if y < -0.82:
            h = sm((-0.82 - y) / 0.3)
            return 1 + (superellipse(th, 2.6, 0.35, HEAD_FLAT) - 1) * h
        if y > 0.9:
            return superellipse(th, 2.2, 0.0, -0.08)
        return superellipse(th, 2.3, 0.3, 0.0)
    loft(skin, path, rads, R_TRUNK, ['hips', 'chest', 'neck', 'head'] + TAIL_B, sides=14, bulge=shape)
    def top_at(y):
        i = min(range(len(path)), key=lambda k: abs(path[k].y - y))
        return path[i].z + rads[i][1] * (superellipse(0.0, 2.2, 0.0, -0.08) if y > 0.9 else 1.0)
    # the eyes: small and beady, set in a low knob under a heavy scowling brow
    head = Part('Head', smooth=True, subdiv=True)
    eye_c = EYE_C
    en = V(0.85, -0.35, 0.38).normalized()
    knob = eye_c - en * 0.03
    loft(head, [knob + V(-0.02, 0.08, -0.05), knob + V(0, 0.03, -0.005), knob + V(0, -0.035, -0.01), knob + V(-0.02, -0.08, -0.05)],
         [(0.04, 0.028), (0.055, 0.042), (0.05, 0.038), (0.026, 0.018)], R_TRUNK, ['head'], sides=10)
    brow = [eye_c + V(-0.05, -0.09, 0.0), eye_c + V(-0.02, -0.035, 0.035), eye_c + V(-0.01, 0.03, 0.048),
            eye_c + V(-0.025, 0.09, 0.045)]
    loft(head, brow, [(0.02, 0.016), (0.04, 0.03), (0.044, 0.032), (0.036, 0.026)], R_TRUNK, ['head'], sides=8)
    # the frill: a fan of short spikes back from each cheek, and a pair of knobs on the skull behind the eyes
    knobs = Part('Knobs', smooth=True)
    for X in (1, -1):
        for y0, dz, ln, out in ((-0.9, 0.12, 0.2, 0.08), (-0.94, 0.05, 0.18, 0.1), (-0.98, -0.02, 0.15, 0.1),
                                (-1.02, -0.08, 0.11, 0.08)):
            rx = rwide(y0)[0] * 0.95
            r = V(X * rx, y0, MOUTH_Z + 0.06 + dz)
            cone(knobs, r, r + V(X * out, ln, 0.04 + dz * 0.5), 0.036, ['head'], region=R_SPIKE, sides=4, n=4, flat=0.45,
                 up=(0, 1, 0))
        r = V(X * 0.1, -0.9, top_at(-0.9) - 0.02)
        cone(knobs, r, r + V(X * 0.03, 0.1, 0.07), 0.04, ['head'], region=R_SPIKE, sides=5, n=4, flat=0.7)
    knobs.fixed = [{'head': 1.0}] * len(knobs.verts)
    ax_l = V(0, -1, -0.2).normalized(); ax_h = en.cross(ax_l).normalized()
    if ax_h.z < 0: ax_h = -ax_h
    ax_l = ax_h.cross(en).normalized()
    M = Matrix((en, ax_l, ax_h)).transposed()
    eye = (tuple(eye_c), (0.026, 0.04, 0.024), 0.0, M)
    # the lower jaw: deep and heavy, a little underslung
    jaw = Part('Jaw', smooth=True, subdiv=True)
    jy = [-0.86, -1.0, -1.15, -1.3, -1.45, -1.55, -1.62, -1.65]
    jp, jr = [], []
    for y in jy:
        rx, rz = keyed(JAW_R, y)
        rx *= 1 + 0.1 * sm((-0.85 - y) / 0.3)
        jp.append(V(0, y, MOUTH_Z + 0.008 - rz)); jr.append((rx, rz))
    loft(jaw, jp, jr, R_JAW, ['jaw'], sides=14, bulge=lambda i, th: superellipse(th, 2.6, 0.0, 0.45))
    jaw.fixed = [{'jaw': 1.0}] * len(jaw.verts)
    # teeth: short uneven pegs down both jaws; two great pale tusks jutting up from the lower jaw's tip, curving out
    sharp = Part('Teeth')
    def head_rx(y): return rwide(y)[0] * superellipse(math.pi / 2, 2.6, 0.35, HEAD_FLAT)
    def jaw_rx(y): return keyed(JAW_R, y)[0] * (1 + 0.1 * sm((-0.85 - y) / 0.3)) * superellipse(math.pi / 2, 2.6, 0.0, 0.45)
    y = -1.05
    while y > -1.52:
        j = 1 + 0.25 * math.sin(y * 41.0)
        for X in (1, -1):
            r = V(X * head_rx(y) * 0.9, y, MOUTH_Z + 0.012)
            cone(sharp, r, r + V(X * 0.008, 0.005, -0.05 * j), 0.017 * j, ['head'], region=R_TOOTH, sides=5, n=3)
            r = V(X * jaw_rx(y - 0.04) * 0.88, y - 0.04, MOUTH_Z - 0.004)
            cone(sharp, r, r + V(X * 0.006, 0.004, 0.045 * (2 - j)), 0.016 * (2 - j), ['jaw'], region=R_TOOTH, sides=5, n=3)
        y -= 0.085
    for X in (1, -1):
        r = V(X * 0.135, -1.5, MOUTH_Z - 0.03)
        cone(sharp, r, r + V(X * 0.09, -0.06, 0.24), 0.05, ['jaw'], region=R_TOOTH, sides=7, n=6,
             bend=V(X * 0.03, 0.02, 0.0))
    # the sail: a thick membrane slab on stiff spines from the shoulders, on down the tail, its top edge scalloped
    # between the spines, which stand a little proud of it; leaning back a touch
    sail = Part('Sail', smooth=True)
    spars = Part('Spars', smooth=True)
    tb = ['chest', 'hips', 'neck'] + TAIL_B
    y0, y1 = SAIL_Y[0], SAIL_Y[-1]
    NU, NV, TH = 96, 6, 0.022
    def H(y): return float(np.interp(y, SAIL_Y, SAIL_H))
    def spt(y, v):
        frac = ((y - y0) / SPINE_STEP) % 1.0
        h = H(y) * (1 - 0.16 * math.sin(math.pi * frac) * ss(0.5, 1.0, v))
        b = top_at(y) - 0.03
        return V(0, y + 0.18 * h * v, b + h * v)
    verts, faces, par = [], [], []
    ys = [y0 + (y1 - y0) * i / (NU - 1) for i in range(NU)]
    idx = {}
    for side, X in enumerate((1, -1)):
        for i, y in enumerate(ys):
            for k in range(NV + 1):
                v = k / NV
                p = spt(y, v); thick = TH * (1 - 0.5 * v)
                idx[(side, i, k)] = len(verts); verts.append(V(X * thick, p.y, p.z))
    def q(a, b, c, d, pa):
        faces.append((a, b, c, d)); par.append(pa)
    for i in range(NU - 1):
        u0, u1 = i / (NU - 1), (i + 1) / (NU - 1)
        for k in range(NV):
            v0, v1 = k / NV, (k + 1) / NV
            pa = [(v0, u0), (v0, u1), (v1, u1), (v1, u0)]
            q(idx[(0, i, k)], idx[(0, i + 1, k)], idx[(0, i + 1, k + 1)], idx[(0, i, k + 1)], pa)
            q(idx[(1, i, k + 1)], idx[(1, i + 1, k + 1)], idx[(1, i + 1, k)], idx[(1, i, k)], pa[::-1])
        q(idx[(0, i, NV)], idx[(0, i + 1, NV)], idx[(1, i + 1, NV)], idx[(1, i, NV)], [(1.0, u0), (1.0, u1), (1.0, u1), (1.0, u0)])
        q(idx[(1, i, 0)], idx[(1, i + 1, 0)], idx[(0, i + 1, 0)], idx[(0, i, 0)], [(0.0, u0)] * 4)
    for i in (0, NU - 1):
        for k in range(NV):
            q(idx[(0, i, k)], idx[(0, i, k + 1)], idx[(1, i, k + 1)], idx[(1, i, k)], [(k / NV, i / (NU - 1))] * 4)
    sail.add(verts, faces, par, R_MEMBRANE, tb)
    y = y0 + SPINE_STEP * 0.5
    while y < y1 - 0.1:
        h = H(y)
        if h > 0.05:
            root = spt(y, 0.0) - V(0, 0, 0.04); tip = spt(y, 1.0) + V(0, 0.02 * h, 0.06 + 0.06 * h)
            cone(spars, root, tip, 0.032 + 0.02 * h, tb, region=R_SPAR, sides=6, n=6, bend=V(0, 0.03 * h, 0))
        y += SPINE_STEP
    # the legs: short, thick and sprawled; broad feet, four pale hooked claws
    limbs = Part('Limbs', smooth=True, subdiv=True)
    claws = Part('Claws')
    for key, (parent, names, J, k) in LEGS.items():
        bones = [parent] + [f'{n}.L' for n in names]
        loft(limbs, [V(J[0]) - V(0.08, 0, 0)] + [V(p) for p in J],
             [(0.13 * k, 0.15 * k), (0.12 * k, 0.13 * k), (0.085 * k, 0.09 * k), (0.06 * k, 0.065 * k),
              (0.075 * k, 0.04), (0.07 * k, 0.025)], R_LIMB, bones, sides=8, up=(0, -1, 0))
        toe = V(J[4]); ball = V(J[3])
        fwd = toe - ball; fwd.z = 0; fwd.normalize()
        side = V(-fwd.y, fwd.x, 0)
        if side.x < 0: side = -side
        cl = 0.065 * k
        for j, kk in enumerate((-1.5, -0.5, 0.5, 1.5)):
            root = toe - fwd * 0.03 + side * kk * 0.033 * k + V(0, 0, 0.02)
            spread = fwd.lerp(side * (1 if kk > 0 else -1), abs(kk) * 0.15).normalized()
            cone(claws, root, root + spread * cl - V(0, 0, 0.035), cl * 0.3, [bones[-1]], region=R_HORN, sides=5, n=4,
                 bend=V(0, 0, 0.02))
    claws.fixed = [{c[0]: 1.0} for c in claws.cand]
    fixed = lambda part: setattr(part, 'fixed', [({'head': 1.0} if c == ['head'] else ({'jaw': 1.0} if c == ['jaw'] else None)) for c in part.cand])
    fixed(head); fixed(sharp)
    return [(skin, False), (head, True), (knobs, False), (jaw, False), (sharp, False), (sail, False), (spars, False),
            (limbs, True), (claws, True)], eye, path

# ---------------------------------------------------------------- the paint
PALETTES = {
    # Un'Goro's (the Diemetradon's): yellow-green skin blotched darker green over the back, a pale yellow belly, a
    # red-brown sail darkening to its base, olive spines, cream tusks
    'ungoro': dict(skin=rgb(176, 170, 64), skin_d=rgb(96, 112, 42), belly=rgb(208, 198, 120), belly_d=rgb(140, 130, 70),
                   sail=rgb(168, 72, 44), sail_d=rgb(86, 34, 26), spar=rgb(112, 120, 58), spar_d=rgb(58, 64, 30),
                   spike=rgb(196, 176, 110), spike_d=rgb(110, 96, 54), claw=rgb(232, 224, 200), claw_d=rgb(66, 58, 44),
                   tooth=rgb(246, 238, 212), tooth_d=rgb(176, 156, 104), mouth=rgb(150, 54, 52), eye=(0.95, 0.75, 0.2)),
    # the elders: duskier, olive-brown, the sail darker
    'elder': dict(skin=rgb(128, 128, 64), skin_d=rgb(70, 76, 40), belly=rgb(190, 176, 116), belly_d=rgb(120, 108, 66),
                  sail=rgb(132, 58, 40), sail_d=rgb(66, 28, 22), spar=rgb(96, 96, 52), spar_d=rgb(48, 48, 28),
                  spike=rgb(186, 166, 110), spike_d=rgb(100, 86, 52), claw=rgb(232, 224, 200), claw_d=rgb(66, 58, 44),
                  tooth=rgb(246, 238, 212), tooth_d=rgb(176, 156, 104), mouth=rgb(150, 54, 52), eye=(0.95, 0.6, 0.15)),
    # the Searing Gorge's fire lizards: red all over, a crimson sail
    'incendo': dict(skin=rgb(196, 64, 44), skin_d=rgb(110, 30, 26), belly=rgb(232, 150, 96), belly_d=rgb(160, 80, 50),
                    sail=rgb(210, 48, 60), sail_d=rgb(96, 18, 28), spar=rgb(150, 40, 36), spar_d=rgb(70, 20, 18),
                    spike=rgb(240, 170, 110), spike_d=rgb(130, 60, 40), claw=rgb(240, 220, 200), claw_d=rgb(60, 40, 30),
                    tooth=rgb(250, 238, 212), tooth_d=rgb(180, 150, 100), mouth=rgb(120, 30, 30), eye=(1.0, 0.8, 0.2)),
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
    rng = np.random.default_rng(7)
    side = np.abs(px)
    round_ = np.clip((1 - nz) / 2, 0, 1)
    # the skin: yellow-green, big dark green blotches over the back and down the flanks (on top, never the belly),
    # small pebbled scales everywhere
    n1 = np.sin(py * 7.3 + np.sin(side * 9.0) * 1.6) * np.sin(side * 8.1 + pz * 5.0 + np.sin(py * 3.1) * 2.0)
    n2 = np.sin(py * 13.0 + side * 4.0) * np.sin(pz * 11.0 - py * 2.0)
    blot = ss(0.15, 0.35, n1 * 0.8 + n2 * 0.35) * ss(-0.2, 0.4, nz)
    pebble = np.sin(py * 60.0) * np.sin(pz * 60.0 + px * 40.0)
    skin = mx(C['skin'], C['skin_d'], blot * 0.85 + ss(0.2, -0.6, nz) * 0.15)
    skin = skin * (1 + 0.06 * pebble)[..., None]
    # a darker ridge down the spine under the sail
    skin = mx(skin, C['skin_d'], (1 - ss(0.04, 0.12, side)) * ss(0.6, 0.9, nz) * 0.7)
    plates = mx(C['belly'], C['belly_d'], ss(0.7, 1.0, (py * 7.0) % 1.0) * 0.5)
    skin = mx(skin, plates, ss(0.64, 0.82, round_))
    leg = mx(mx(C['skin'], C['skin_d'], 0.35 + 0.3 * ss(0.25, 0.0, pz)), plates, ss(0.75, 0.95, round_) * 0.5)
    leg = mx(leg, C['skin_d'], blot * 0.6)
    col = np.broadcast_to(C['skin'], (H, W, 3)).copy()
    col = np.where((reg == R_TRUNK)[..., None], skin, col)
    col = np.where((reg == R_LIMB)[..., None], leg, col)
    # the lower jaw: the skin on the sides, the pale throat beneath, the mouth's red on top inside the lip
    jawc = mx(mx(C['skin'], C['skin_d'], blot * 0.5), plates, ss(0.55, 0.8, round_))
    jrx = np.interp(py, [y for y, _ in JAW_R], [r[0] for _, r in JAW_R]) * (1 + 0.1 * ss(-0.85, -1.15, py))
    inner = 1 - ss(0.62, 0.78, side / np.maximum(jrx, 1e-3))
    jawc = mx(jawc, C['mouth'], ss(0.4, 0.75, nz) * inner * (1 - ss(-0.88, -0.8, py)))
    col = np.where((reg == R_JAW)[..., None], jawc, col)
    is_head = py < HEAD_Y + 0.05
    palate = is_head & (nz < -0.6) & (pz < MOUTH_Z + 0.05) & (reg == R_TRUNK)
    col = np.where(palate[..., None], mx(col, C['mouth'] * 0.85, 0.9 * np.ones_like(nz)), col)
    P3 = pos[..., :3]
    for X in (1, -1):
        e = np.array([EYE_C.x * X, EYE_C.y, EYE_C.z], np.float32)
        dd = np.linalg.norm(P3 - e, axis=2)
        col = mx(col, C['skin_d'] * 0.45, (1 - ss(0.045, 0.075, dd)) * 0.75 * (reg == R_TRUNK))
        n_ = np.array([0.06 * X, -1.6, 0.5 - DZ], np.float32)
        dd = np.linalg.norm(P3 - n_, axis=2)
        col = mx(col, C['skin_d'] * 0.3, (1 - ss(0.012, 0.022, dd)) * (reg == R_TRUNK))
    # the sail: red-brown, darkest at its base, lighter toward the edge, veined between the spines, a dark rim
    frac = ((py - SAIL_Y[0]) / SPINE_STEP) % 1.0
    vein = np.exp(-((frac - 0.5) / 0.12) ** 2) * 0.0 + (1 - ss(0.0, 0.12, np.minimum(frac, 1 - frac))) * 0.55
    sailc = mx(C['sail_d'], C['sail'], ss(0.0, 0.55, s))
    sailc = mx(sailc, C['sail_d'] * 0.8, vein * 0.6)
    sailc = mx(sailc, C['sail'] * 1.15, ss(0.8, 0.97, s) * 0.5)
    sailc = mx(sailc, C['sail_d'] * 0.7, ss(0.97, 1.0, s) * 0.8)
    sailc = sailc * (1 + 0.08 * np.sin(s * 30 + py * 20))[..., None]
    col = np.where((reg == R_MEMBRANE)[..., None], sailc, col)
    col = np.where((reg == R_SPAR)[..., None], mx(C['spar_d'], C['spar'], ss(0.0, 0.6, s)), col)
    col = np.where((reg == R_SPIKE)[..., None], mx(C['spike_d'], C['spike'], ss(0.0, 0.7, s)), col)
    col = np.where((reg == R_HORN)[..., None], mx(C['claw_d'], C['claw'], ss(0.1, 0.6, s)), col)
    col = np.where((reg == R_TOOTH)[..., None], mx(C['tooth_d'], C['tooth'], ss(0.0, 0.5, s)), col)
    light = 0.8 + 0.28 * np.clip(nz, -1, 1)
    light = np.where(reg == R_MEMBRANE, 0.95, light)
    occ = 0.45 + 0.55 * np.clip(ao[..., 0], 0, 1) ** 1.2
    col = col * (light * occ)[..., None]
    col = col * blotch(H, W, rng, cells=(16, 16), amt=0.05)[..., None]
    return np.clip(col, 0, 1)

# ---------------------------------------------------------------- the clips
LEG_PHASE = {('front', 'L'): 0.0, ('back', 'R'): 0.0, ('front', 'R'): math.pi, ('back', 'L'): math.pi}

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
    # Run: a sprawling diagonal trot (each front leg with the opposite back one), the spine
    # snaking from side to side, the head held steady against it, the tail whipping
    def run(t):
        ph = TAU * t
        def leg(key, X, ph0, names):
            p = ph + ph0
            swing = math.sin(p); lift = max(0.0, math.cos(p))
            amp = {'front': 30, 'back': 32}[key]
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
    bpy.ops.wm.save_as_mainfile(filepath=f'{out_dir}/sailback.blend')
    export(rig, [body, eyes_ob], f'{out_dir}/sailback.glb')

if __name__ == '__main__':
    build(OUT, PALETTES[VARIANT])
