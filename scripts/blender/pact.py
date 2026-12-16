# Builds the Ebonpact, our cult of human demon-summoners (Classic WoW's Shadow Council: the Shadowsworn of the Blasted
# Lands, Jaedenar's cultists and adepts in Felwood, the Dark Strand; reference brief: mobs/pact/reference-brief.md on the
# models branch), on top of the Redmask Cutthroat: it opens the human.blend that scripts/blender/human.py writes (so
# any change to his body, face and head carries over) and dresses him as one of two forms:
#
#   warlock   the Ebonpact Warlock (mobs/pact_warlock): a long violet-black robe to the ground with a ragged, pointed
#             hem and a band of fel-green runes, a black tabard down his front with a green eye sigil, a high fan of
#             black spikes standing behind his neck, black iron pauldrons with curved horns, a pointed black goatee,
#             glowing fel-green eyes, a tall black staff whose two horns cradle a burning green orb, and fel fire in
#             his left hand. He keeps back and hurls shadow bolts.
#   enforcer  the Ebonpact Enforcer (mobs/pact_enforcer): the cult's heavy, in charcoal leather, the brotherhood's
#             mask dyed violet, the stepped pauldrons iron and spiked, a violet tabard with the green eye from the belt
#             to his knees, glowing green eyes over the mask, and a flanged, spiked mace.
#
#   python scripts/blender/pact.py <dir holding human.blend> <out dir> warlock|enforcer
#
# Writes <out>/pact_<form>.glb (every clip), .blend and _texture.png.
import bpy, math, sys, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gnollkit as K
from gnollkit import V, Part, rgb, ss, mix, paint, recolour, blade_geo, tube, ball, slab, swatch_uv

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SRC, OUT, FORM = args[0], args[1], args[2]
assert FORM in ('warlock', 'enforcer')
NAME = f'pact_{FORM}'
os.makedirs(OUT, exist_ok=True)
hide = ['Human_Sword', 'Human_Pauldron_L', 'Human_Pauldron_R', 'Human_Mask', 'Human_MaskTie'] if FORM == 'warlock' else ['Human_Sword']
mat = K.open_parent(f'{SRC}/human.blend', NAME, hide=hide, rig_name='Human_Rig', base_mat='human')
rig = K.rig
handslot_mw = rig.matrix_world @ rig.data.bones['handslot.r'].matrix_local
HEADOB = bpy.data.objects['Human_Head']
neck = rig.matrix_world @ rig.data.bones['head'].head_local

# ---- The palette (the census's Shadowsworn, Jaedenar and Dark Strand robes): violet (main), black (supporting), fel
# green (accent), the iron blackened ----
VIO_D, VIO, VIO_L = rgb(34, 14, 52), rgb(84, 38, 120), rgb(150, 92, 200)
BLK_D, BLK, BLK_L = rgb(12, 10, 16), rgb(44, 38, 52), rgb(96, 88, 110)
FEL_D, FEL, FEL_L = rgb(40, 120, 20), rgb(110, 230, 40), rgb(210, 255, 150)
IRON_D, IRON, IRON_L = rgb(24, 24, 30), rgb(70, 70, 82), rgb(178, 178, 196)
HAIR_D, HAIR = rgb(10, 8, 10), rgb(46, 36, 40)
blot = lambda a=0.06: K.blotch(K.SH, K.SW, amt=a)
S_EYES, S_IRON, S_GRIP = (0, 2), (3, 3), (3, 5)
S_ROBE, S_TABARD, S_SPIKE, S_FEL, S_WOOD, S_HORN = (3, 6), (3, 7), (1, 4), (1, 5), (1, 3), (1, 2)

recolour(0, 1, HAIR_D, HAIR)                          # black hair
paint(S_EYES, lambda u, v: mix(FEL_D, FEL_L, ss(0, 1, v)))
paint(S_IRON, lambda u, v: mix(IRON_D, IRON, ss(0, 0.7, v)) * blot(0.04) + (IRON_L - IRON)[None, None] * ss(0.85, 0.97, np.abs(u - 0.5) * 2))
paint(S_GRIP, lambda u, v: mix(BLK_D, VIO_D, 0.5 + 0.5 * np.sin(v * 40 + u * 6)))
paint(S_SPIKE, lambda u, v: mix(BLK_D, BLK_L, ss(0.0, 1.0, v)) * blot(0.03) + (VIO_L - BLK)[None, None] * 0.25 * ss(0.8, 1.0, v))
paint(S_FEL, lambda u, v: mix(FEL, FEL_L, ss(0.2, 1.0, v)))
paint(S_WOOD, lambda u, v: mix(rgb(14, 10, 14), rgb(58, 44, 56), 0.5 + 0.5 * np.sin(u * 9 + np.sin(v * 7) * 2)) * (0.75 + 0.25 * ss(0, 0.6, v)))
paint(S_HORN, lambda u, v: mix(rgb(30, 24, 22), rgb(196, 180, 150), ss(0.0, 1.0, v)) * blot(0.04))

def eye_sigil(u, v, cu, cv, s):
    """A green eye: an almond outline round a round pupil, centred (cu, cv), size s (in swatch units)."""
    x, y = (u - cu) / s, (v - cv) / (s * 1.6)
    lid = np.abs(np.abs(y) - 0.42 * (1 - x * x)) < 0.07
    lid &= np.abs(x) < 1.0
    pupil = (x * x + (y * 1.4) ** 2) < 0.07
    rays = (np.abs(x) < 0.06) & (np.abs(y) > 0.55) & (np.abs(y) < 0.95)
    return (lid | pupil | rays) * 1.0

if FORM == 'warlock':
    recolour(1, 0, VIO_D, VIO_L, 0.06)                # the jerkin: the robe's body and upper sleeves
    recolour(0, 4, BLK_D, BLK, 0.03)                  # its hems and cuffs: black
    recolour(0, 3, FEL_D, FEL)                        # buttons and buckle: fel-green stones
    recolour(0, 5, BLK_D, BLK, 0.04)                  # a black sash
    recolour(2, 2, BLK_D, BLK, 0.04)                  # the pouch
    recolour(1, 7, BLK_D, BLK, 0.04)                  # trousers (under the robe)
    recolour(2, 3, BLK_D, BLK, 0.04)                  # boots
    paint((3, 1), lambda u, v: mix(BLK_D, BLK, ss(0.0, 0.9, v)) * blot(0.05) + (VIO - BLK)[None, None] * (np.abs(v - 0.15) < 0.04))
    # The skirt: u round it from the front (0 and 1) to the back (0.5), v up it. Violet, darker down the folds and at
    # the ragged hem, a band of green runes above the hem.
    def robe(u, v):
        col = mix(VIO_D, VIO, ss(0.0, 0.85, v)) * blot(0.07) * (1 - 0.25 * (0.5 + 0.5 * np.cos(u * math.pi * 32)) * ss(0.7, 0.2, v))
        col = mix(col, BLK_D * np.ones_like(col), 1 - ss(0.12, 0.22, v))
        band = (np.abs(v - 0.27) < 0.035) * ((np.abs(((u * 24) % 1) - 0.5) < 0.28) | (np.abs(v - 0.27) < 0.008))
        return mix(col, FEL * np.ones_like(col), band * 0.95)
    paint(S_ROBE, robe)
    def tabard(u, v):
        col = mix(BLK_D, BLK, ss(0.0, 1.0, v)) * blot(0.04)
        edge = ss(0.38, 0.44, np.abs(u - 0.5))
        col = mix(col, VIO * np.ones_like(col), edge)
        return mix(col, FEL_L * np.ones_like(col), eye_sigil(u, v, 0.5, 0.72, 0.28))
    paint(S_TABARD, tabard)
else:
    recolour(1, 0, rgb(26, 22, 30), rgb(100, 90, 108), 0.06)  # the jerkin: charcoal leather
    recolour(0, 4, VIO_D, VIO, 0.04)                  # its hem and cuffs: violet
    recolour(0, 3, IRON_D, IRON_L)                    # studs
    recolour(0, 5, rgb(30, 20, 18), rgb(70, 50, 40), 0.04)  # a dark belt
    recolour(2, 2, BLK_D, BLK, 0.04)                  # the pouch
    recolour(1, 7, rgb(30, 28, 36), rgb(74, 70, 86), 0.06)  # slate trousers
    recolour(2, 3, BLK_D, BLK, 0.05)                  # boots
    paint((3, 1), lambda u, v: mix(VIO_D, VIO, ss(0.0, 0.9, v)) * blot(0.05) + (BLK_L - VIO)[None, None] * 0.5 * (np.abs(((v * 4) % 1) - 0.5) < 0.05))
    # The mask: violet cloth, a violet sheen where it's drawn tight.
    paint((3, 2), lambda u, v: mix(VIO_D, VIO, ss(0.0, 0.6, v)) * blot(0.05) * (1 - 0.18 * ss(0.35, 0.5, np.abs(((u * 5 + v * 0.6) % 1) - 0.5)))
          + (VIO_L - VIO)[None, None] * 0.35 * ss(0.7, 1.0, v))
    paint((2, 4), lambda u, v: mix(IRON_D, IRON * 1.5, ss(0.1, 1.0, v)) * blot(0.04))   # the pauldrons: blackened iron, lit on top
    paint((3, 4), lambda u, v: mix(VIO_D, VIO_L, ss(0, 0.8, v)) + 0.1 * (np.abs(u - 0.5) < 0.06))  # their rims: violet
    def tabard(u, v):
        col = mix(VIO_D, VIO, ss(0.0, 1.0, v)) * blot(0.05)
        col = mix(col, BLK_D * np.ones_like(col), ss(0.4, 0.45, np.abs(u - 0.5)) + (1 - ss(0.04, 0.07, v)))
        return mix(col, FEL_L * np.ones_like(col), eye_sigil(u, v, 0.5, 0.6, 0.3))
    paint(S_TABARD, tabard)
K.finish_atlas(f'{NAME}_texture', f'{OUT}/{NAME}_texture.png')
GLOW = K.glow(f'{NAME}_glow', (0.45, 1.0, 0.15), 0.8)

# ---- The eyes: their faces (on the eye swatch, at the front of the head: the hair's tie at the back shares it) moved
# onto the glow material: fel-touched ----
HEADOB.data.materials.append(GLOW)
uv = HEADOB.data.uv_layers.active.data
for p in HEADOB.data.polygons:
    u = sum(uv[i].uv.x for i in p.loop_indices) / p.loop_total; v = sum(uv[i].uv.y for i in p.loop_indices) / p.loop_total
    if (3 - int(v * 4), int(u * 8)) == S_EYES and p.center.y < -0.1: p.material_index = len(HEADOB.data.materials) - 1

def hl(x, y, z): return tuple(handslot_mw @ V(x, y, z))
RH = {'hand.r': 1.0}

if FORM == 'warlock':
    # ---- The robe's skirt: from the sash to the ground, flaring, the hem cut in points; its lower rings follow the
    # legs, so it swings ----
    skirt = Part('Human_Robe')
    NS_, ZS = 20, [0.84, 0.62, 0.42, 0.22, 0.05]
    RX = [0.25, 0.33, 0.39, 0.44, 0.48]
    verts, faces, fuv, ws = [], [], [], []
    for i, z in enumerate(ZS):
        t = i / (len(ZS) - 1)
        for k in range(NS_ + 1):
            a = 2 * math.pi * k / NS_
            rx = RX[i]; ry = rx - 0.02
            zz = z + (0.11 if (i == len(ZS) - 1 and k % 2) else 0.0)  # (the ragged points)
            x = math.sin(a) * rx; verts.append((x, -math.cos(a) * ry, zz))
            wl = min(1, max(0, 0.5 + x / 0.3)); leg = 0.6 * t
            ws.append({'hips': 1 - leg, 'upperleg.l': leg * wl, 'upperleg.r': leg * (1 - wl)})
    vv = lambda j: 1 - j / (len(ZS) - 1)
    for i in range(len(ZS) - 1):
        for k in range(NS_):
            a, b2 = i * (NS_ + 1) + k, (i + 1) * (NS_ + 1) + k
            faces.append((a, a + 1, b2 + 1, b2))
            fuv.append([swatch_uv(S_ROBE, k / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i)), swatch_uv(S_ROBE, (k + 1) / NS_, vv(i + 1)), swatch_uv(S_ROBE, k / NS_, vv(i + 1))])
    n0 = len(verts)
    for i, z in enumerate(ZS):
        for k in range(NS_ + 1):
            x, y, zz = verts[i * (NS_ + 1) + k]; verts.append((x * 0.94, y * 0.94, zz)); ws.append(ws[i * (NS_ + 1) + k])
    for i in range(len(ZS) - 1):
        for k in range(NS_):
            a, b2 = n0 + i * (NS_ + 1) + k, n0 + (i + 1) * (NS_ + 1) + k
            faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.3, 0.5)] * 4)
    for k in range(NS_):
        a, b2 = (len(ZS) - 1) * (NS_ + 1) + k, n0 + (len(ZS) - 1) * (NS_ + 1) + k
        faces.append((a, b2, b2 + 1, a + 1)); fuv.append([swatch_uv(S_ROBE, 0.3, 0.03)] * 4)
    skirt.add(verts, faces, fuv, {}); skirt.weights = ws
    skirt.build(smooth=True)

    # ---- The tabard: a black panel from the sash down his front to his shins, a green eye on it ----
    tb = Part('Human_Tabard')
    TZ = [0.9, 0.62, 0.36, 0.14]
    TY = [-0.29, -0.34, -0.4, -0.46]
    TW = [0.13, 0.14, 0.15, 0.16]
    verts, faces, fuv, ws = [], [], [], []
    for j, (z, y, w) in enumerate(zip(TZ, TY, TW)):
        t = j / (len(TZ) - 1)
        for x in (-w, w):
            for d in (0.0, 0.03):
                verts.append((x, y - d, z)); ws.append({'hips': 1 - 0.5 * t, 'upperleg.l': 0.25 * t, 'upperleg.r': 0.25 * t})
    vt = lambda j: 1 - j / (len(TZ) - 1)
    for j in range(len(TZ) - 1):
        a, b2 = j * 4, (j + 1) * 4
        faces.append((a + 1, a + 3, b2 + 3, b2 + 1)); fuv.append([swatch_uv(S_TABARD, 0, vt(j)), swatch_uv(S_TABARD, 1, vt(j)), swatch_uv(S_TABARD, 1, vt(j + 1)), swatch_uv(S_TABARD, 0, vt(j + 1))])
        faces.append((a, b2, b2 + 2, a + 2)); fuv.append([swatch_uv(S_TABARD, 0.5, 0.1)] * 4)
        faces.append((a, a + 1, b2 + 1, b2)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.5)] * 4)
        faces.append((a + 2, b2 + 2, b2 + 3, a + 3)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.5)] * 4)
    e = (len(TZ) - 1) * 4
    faces.append((e, e + 2, e + 3, e + 1)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.05)] * 4)
    tb.add(verts, faces, fuv, {}); tb.weights = ws
    tb.build()

    # ---- The collar: a fan of black spikes standing up behind his neck, from shoulder to shoulder ----
    col = Part('Human_Collar')
    CB = {'chest': 1.0}
    for k, a in enumerate(np.linspace(math.radians(-80), math.radians(80), 7)):
        root = V(math.sin(a) * 0.22, 0.12 + math.cos(a) * 0.1, 1.2)
        out = V(math.sin(a), math.cos(a) * 0.8, 0).normalized()
        L = 0.56 - 0.16 * abs(a) / math.radians(80)
        blade_geo(col, S_SPIKE, tuple(root), V(0, 0, 1) + out * 0.6, V(math.cos(a), -math.sin(a), 0), L, 0.13, t=0.04, bones=CB,
                  bend=out * 0.08, profile=(1.0, 1.0, 0.85, 0.5, 0.0))
    col.build()

    # ---- Pauldrons: black iron domes over each shoulder, a violet-edged rim and two curved horns rising from each ----
    pa = Part('Human_Pauldron_L')
    PB = {'chest': 0.3, 'upperarm.l': 0.7}
    PC = V(0.32, 0.0, 1.2)
    ball(pa, S_IRON, tuple(PC), (0.19, 0.2, 0.1), PB, rings=5, sides=10)
    tube(pa, S_SPIKE, [tuple(PC + V(0.19 * math.cos(a) * 0.98, 0.2 * math.sin(a) * 0.98, -0.02)) for a in np.linspace(-1.4, 1.4, 7)], [0.025] * 7, PB, sides=5)
    for dy, s in ((-0.07, 1.0), (0.08, 0.8)):
        b = PC + V(0.06, dy, 0.07)
        tube(pa, S_HORN, [tuple(b), tuple(b + V(0.09, 0, 0.12) * s), tuple(b + V(0.08, 0, 0.26) * s), tuple(b + V(0.0, 0, 0.34) * s)],
             [0.05, 0.038, 0.022, 0.0], PB, sides=6)
    pa.build(); pa.build(mirror=True)

    # ---- The goatee: a pointed black beard from his chin ----
    hv = [HEADOB.matrix_world @ v.co for v in HEADOB.data.vertices]
    chin = min((p for p in hv if abs(p.x) < 0.08 and p.z < neck.z + 0.12), key=lambda p: p.y)
    gt = Part('Human_Goatee')
    tube(gt, (0, 1), [tuple(chin + V(0, 0.05, 0.03)), tuple(chin + V(0, -0.01, -0.04)), tuple(chin + V(0, -0.01, -0.13)), tuple(chin + V(0, 0.02, -0.22))],
         [0.07, 0.065, 0.04, 0.0], {'head': 1.0}, sides=7, squash=(1.0, 0.75))
    gt.build(smooth=True)

    # ---- The staff, in his right hand's slot (+Y along it): a tall black stave bound in violet, its head two horns
    # curving up and in round a burning green orb ----
    st = Part('Human_Staff')
    tube(st, S_WOOD, [hl(0, -0.75, 0), hl(0.01, -0.3, 0), hl(-0.01, 0.3, 0), hl(0.01, 0.85, 0), hl(0, 1.08, 0)], [0.032, 0.036, 0.034, 0.036, 0.05], RH, sides=6)
    tube(st, S_GRIP, [hl(0, 0.9, 0), hl(0, 1.02, 0)], [0.05, 0.05], RH, sides=6)
    for s in (1, -1):
        tube(st, S_HORN, [hl(s * 0.02, 1.06, 0), hl(s * 0.14, 1.14, 0), hl(s * 0.17, 1.3, 0), hl(s * 0.1, 1.44, 0), hl(s * 0.02, 1.48, 0)],
             [0.045, 0.04, 0.03, 0.018, 0.0], RH, sides=6)
    st.build()
    orb = Part('Human_Orb', GLOW)
    ball(orb, S_FEL, hl(0, 1.27, 0), (0.1, 0.12, 0.1), RH, rings=5, sides=8)
    orb.build(smooth=True)

    # ---- Fel fire in his left hand: a green ball of flame with tongues licking up ----
    fl = Part('Human_Felfire', GLOW)
    HL = rig.matrix_world @ rig.data.bones['hand.l'].head_local + V(0.2, -0.02, 0.0)
    LH = {'hand.l': 1.0}
    ball(fl, S_FEL, tuple(HL), 0.09, LH, rings=4, sides=8)
    for k, (dx, dy) in enumerate([(0.03, 0.0), (-0.03, 0.03), (0.0, -0.035)]):
        tube(fl, S_FEL, [tuple(HL + V(dx, dy, 0.03)), tuple(HL + V(dx * 1.6, dy * 1.6, 0.13)), tuple(HL + V(dx * 0.6, dy * 0.6, 0.23 - 0.04 * k))], [0.045, 0.028, 0.0], LH, sides=5)
    fl.build(smooth=True)

else:
    # ---- The tabard: violet, from the belt to his knees front and back, the green eye on the front ----
    tb = Part('Human_Tabard')
    for front in (True, False):
        sgn = -1 if front else 1
        TZ = [0.86, 0.62, 0.36]
        TY = [0.3, 0.31, 0.32] if front else [0.26, 0.27, 0.28]
        TW = [0.15, 0.16, 0.17]
        verts, faces, fuv, ws = [], [], [], []
        for j, (z, y, w) in enumerate(zip(TZ, TY, TW)):
            t = j / (len(TZ) - 1)
            for x in (-w, w):
                for d in (0.0, 0.03):
                    verts.append((x, sgn * (y + d), z)); ws.append({'hips': 1 - 0.6 * t, 'upperleg.l': 0.3 * t, 'upperleg.r': 0.3 * t})
        vt = lambda j: 1 - j / (len(TZ) - 1)
        for j in range(len(TZ) - 1):
            a, b2 = j * 4, (j + 1) * 4
            faces.append((a + 1, a + 3, b2 + 3, b2 + 1)); fuv.append([swatch_uv(S_TABARD, 0, vt(j)), swatch_uv(S_TABARD, 1, vt(j)), swatch_uv(S_TABARD, 1, vt(j + 1)), swatch_uv(S_TABARD, 0, vt(j + 1))] if front else [swatch_uv(S_TABARD, 0.1, 0.3)] * 4)
            faces.append((a, b2, b2 + 2, a + 2)); fuv.append([swatch_uv(S_TABARD, 0.1, 0.3)] * 4)
            faces.append((a, a + 1, b2 + 1, b2)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.5)] * 4)
            faces.append((a + 2, b2 + 2, b2 + 3, a + 3)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.5)] * 4)
        e = (len(TZ) - 1) * 4
        faces.append((e, e + 2, e + 3, e + 1)); fuv.append([swatch_uv(S_TABARD, 0.05, 0.03)] * 4)
        tb.add(verts, faces, fuv, ws)
    tb.build()

    # ---- Spikes on the pauldrons: three iron spikes standing out of each ----
    sp = Part('Human_Spikes_L')
    for c, bones in ((V(0.26, 0.0, 1.235), {'chest': 0.35, 'upperarm.l': 0.65}), (V(0.38, 0.0, 1.18), {'upperarm.l': 1.0})):
        for dy in (-0.08, 0.08):
            b = c + V(0.02, dy, 0.06)
            tube(sp, S_IRON, [tuple(b), tuple(b + V(0.05, dy * 0.4, 0.09)), tuple(b + V(0.1, dy * 0.8, 0.2))], [0.035, 0.024, 0.0], bones, sides=6)
    sp.build(); sp.build(mirror=True)

    # ---- The mace, in his right hand's slot (+Y along it): a black haft, a flanged iron head ringed with spikes ----
    mc = Part('Human_Mace')
    tube(mc, S_GRIP, [hl(0, -0.2, 0), hl(0, 0.2, 0), hl(0, 0.62, 0)], [0.04, 0.038, 0.036], RH, sides=6)
    tube(mc, S_GRIP, [hl(0, 0.6, 0), hl(0, 0.8, 0)], [0.036, 0.036], RH, sides=6)
    ball(mc, S_IRON, hl(0, -0.25, 0), 0.06, RH, rings=4, sides=6)
    H = V(*hl(0, 0.78, 0))
    ball(mc, S_IRON, tuple(H), (0.13, 0.13, 0.13), RH, rings=5, sides=8)
    ax = (V(*hl(0, 1, 0)) - V(*hl(0, 0, 0))).normalized()
    p1 = (V(*hl(1, 0, 0)) - V(*hl(0, 0, 0))).normalized(); p2 = ax.cross(p1)
    for k in range(6):
        a = 2 * math.pi * k / 6
        d = p1 * math.cos(a) + p2 * math.sin(a)
        blade_geo(mc, S_IRON, tuple(H - ax * 0.12 + d * 0.06), ax, d, 0.26, 0.09, t=0.05, bones=RH, bend=d * 0.02, profile=(0.6, 1.0, 1.0, 0.8, 0.2))
        tube(mc, S_IRON, [tuple(H + d * 0.1 + ax * 0.04), tuple(H + d * 0.26 + ax * 0.06)], [0.04, 0.0], RH, sides=5)
    tube(mc, S_IRON, [tuple(H + ax * 0.1), tuple(H + ax * 0.3)], [0.045, 0.0], RH, sides=6)
    mc.build()

K.export('Human', OUT, NAME)
