# The troll's head, shared by the trolls (troll.py: the headhunter, axe thrower and witch doctor, every tribe) and the
# playable trolls (race.py): not a man's face, so built of its own rather than the shared head (head.py) reshaped.
#
# The Classic troll face (reference brief: mobs/troll/reference-brief.md on the models branch): small for the body and
# long from back to front, a long hooked nose falling over the mouth like a beak, small fierce eyes deep under a heavy
# scowling brow, a jutting jaw with great ivory tusks curving up from it past the nose, tall pointed ears swept up and
# out like horns, and a tall crested mohawk from brow to nape. The women (`female`): a finer jaw, a shorter nose,
# small tusks, a lighter brow, and the crest drawn back into a long tail of hair down the back.
#
#   import trollhead
#   trollhead.build(neck, sw, female=False, k=1.0, prefix='Troll', material=None)
#     neck: the head bone's root (the rig in its rest pose, facing -Y); k: the head's size about the neck (1 = the
#     mobs'); sw: the atlas swatches {'head', 'nose', 'skin', 'eye', 'gum', 'tusk', 'earin', 'hair'} of the gnollkit
#     atlas (K.rig must be set; material, or K.mat). The head's own swatch is painted by u from the back of the skull
#     (0) to the brow and muzzle (1) and v from under the jaw (0) to the crown (1).
#   Returns the objects: <prefix>_Head, _Face, _Ears_L, _Ears_R, _Mohawk.
import math
from mathutils import Vector
from gnollkit import V, Part, tube, ball, blade_geo, swatch_uv

HB = {'head': 1.0}
CB = {'chest': 1.0}


def build(neck, sw, female=False, k=1.0, prefix='Troll', material=None):
    NECK = Vector(neck)
    H0 = NECK + V(0, 0.0, 0.2)
    f = 0.72 if female else 1.0   # (the women's jaw, brow and tusks, as a share of the men's)
    objs = []

    def done(part, **kw):
        if k == 1.0: return part.build(**kw)
        was = part.verts
        part.verts = [NECK + (p - NECK) * k for p in was]
        try: return part.build(**kw)
        finally: part.verts = was

    # The head: a loft of rings along the facing (-Y), from the back of the skull to a jutting muzzle. Each ring
    # (forward f, height z above H0, half-width, half-height). Narrow, long from back to front, the muzzle low and
    # forward (shorter and finer in the women).
    RINGS = [(-0.16, 0.03, 0.06, 0.06), (-0.13, 0.03, 0.115, 0.125), (-0.06, 0.03, 0.145, 0.15), (0.02, 0.01, 0.145, 0.15),
             (0.09, -0.03, 0.125, 0.135), (0.15, -0.07, 0.1, 0.11), (0.2, -0.1, 0.08, 0.085), (0.23, -0.11, 0.06, 0.06)]
    TIP = 0.25
    if female:
        RINGS = [(fw * (1 if fw < 0.1 else 0.92), z, rx * (1 if fw < 0.05 else 0.88), rz * (1 if fw < 0.05 else 0.86)) for fw, z, rx, rz in RINGS]
        TIP = 0.23
    head = Part(f'{prefix}_Head', material)
    NS = 14
    hv, hf = [], []
    def h_uv(p):
        fw = -(p.y - H0.y); return swatch_uv(sw['head'], min(1, max(0, (fw + 0.16) / (TIP + 0.16))), min(1, max(0, (p.z - (H0.z - 0.26)) / 0.45)))
    hv.append(H0 + V(0, 0.18, 0.03))
    for fw, z, rx, rz in RINGS:
        for i in range(NS):
            a = 2 * math.pi * i / NS
            zz = math.sin(a) * rz * (0.85 if math.sin(a) < 0 else 1.0)
            hv.append(H0 + V(math.cos(a) * rx, -fw, z + zz))
    hv.append(H0 + V(0, -TIP, -0.11)); tip = len(hv) - 1
    rid = lambda i, j: 1 + i * NS + j % NS
    for j in range(NS):
        hf.append((0, rid(0, j + 1), rid(0, j)))
        for i in range(len(RINGS) - 1): hf.append((rid(i, j), rid(i, j + 1), rid(i + 1, j + 1), rid(i + 1, j)))
        hf.append((rid(len(RINGS) - 1, j), rid(len(RINGS) - 1, j + 1), tip))
    head.add(hv, hf, [[h_uv(hv[x]) for x in fc] for fc in hf], HB)
    # The neck: a thick column down into the shoulders, so the head never floats when it tips.
    tube(head, sw['skin'], [tuple(NECK + V(0, 0.04, -0.12)), tuple(NECK + V(0, 0.02, 0.0)), tuple(H0 + V(0, 0.04, -0.06))],
         [0.12 * (0.88 if female else 1), 0.1, 0.1], HB, sides=10)
    objs.append(done(head, smooth=True))

    face = Part(f'{prefix}_Face', material)
    def hp(x, fw, z): return tuple(H0 + V(x, -fw, z))
    # The nose: long and hooked, out from between the brows and down over the mouth like a beak (the women's shorter).
    n = 0.8 if female else 1.0
    tube(face, sw['nose'], [hp(0, 0.13, 0.04), hp(0, 0.13 + 0.09 * n, 0.0), hp(0, 0.13 + 0.17 * n, -0.06 * n), hp(0, 0.13 + 0.2 * n, -0.11 * n),
                            hp(0, 0.13 + 0.18 * n, -0.15 * n)],
         [0.042 * n, 0.045 * n, 0.038 * n, 0.028 * n, 0.0], HB, sides=8, squash=(1, 0.8))
    for s in (1, -1): ball(face, sw['nose'], hp(s * 0.03 * n, 0.13 + 0.16 * n, -0.1 * n), (0.028 * n, 0.03 * n, 0.026 * n), HB, rings=4, sides=6)  # (nostril wings)
    # A heavy brow ridge in a scowl, the inner ends lower; small fierce eyes deep under it.
    for s in (1, -1):
        tube(face, sw['skin'], [hp(s * 0.02, 0.15, 0.05 + 0.01 * (1 - f)), hp(s * 0.08, 0.14, 0.085), hp(s * 0.14, 0.09, 0.09)], [0.03 * f, 0.036 * f, 0.02 * f], HB, sides=6)
        ball(face, sw['eye'], hp(s * 0.07, 0.125, 0.04), (0.03 * (1.1 if female else 1), 0.02, 0.022 * (1.15 if female else 1)), HB, rings=4, sides=8, front=(s * 0.4, -1, 0))
    # The jaw: jutting forward under the nose, the lower lip thrust up over the tusks' roots; a dark mouth between.
    j = 0.86 if female else 1.0
    tube(face, sw['skin'], [hp(0, 0.02, -0.12), hp(0, 0.14 * j, -0.17), hp(0, 0.25 * j, -0.18), hp(0, 0.29 * j, -0.17)], [0.11 * f, 0.095 * f, 0.07 * f, 0.0], HB,
         sides=10, squash=(1, 0.8))
    ball(face, sw['gum'], hp(0, 0.22 * j, -0.145), (0.07 * f, 0.05 * f, 0.02), HB, rings=3, sides=8)
    # The tusks: great ivory hooks up from the corners of the jaw, curving out and up past the nose (the women's small).
    for s in (1, -1):
        if female:
            tube(face, sw['tusk'], [hp(s * 0.055, 0.19, -0.16), hp(s * 0.075, 0.22, -0.12), hp(s * 0.095, 0.22, -0.07)], [0.022, 0.017, 0.0], HB, sides=7)
        else:
            tube(face, sw['tusk'], [hp(s * 0.07, 0.21, -0.17), hp(s * 0.1, 0.26, -0.12), hp(s * 0.14, 0.27, -0.04), hp(s * 0.16, 0.24, 0.03)],
                 [0.03, 0.026, 0.018, 0.0], HB, sides=7)
    # A few teeth along the lower lip.
    if not female:
        for i in range(4):
            x = (i - 1.5) * 0.025
            tube(face, sw['tusk'], [hp(x, 0.255, -0.165), hp(x, 0.26, -0.14)], [0.01, 0.0], HB, sides=4)
    objs.append(done(face))

    # Ears: long and pointed, swept up and out from the sides of the head like horns; thick, the inside darker.
    ears = Part(f'{prefix}_Ears_L', material)
    ER = H0 + V(0.12, 0.03, 0.02)
    L = 0.38 if female else 0.42
    blade_geo(ears, sw['skin'], tuple(ER), V(0.75, 0.25, 0.7), V(0, -0.6, 0.6), L, 0.15, t=0.05, bones=HB, bend=V(0.04, 0.04, 0.06),
              profile=(1.0, 1.0, 0.75, 0.42, 0.0))
    blade_geo(ears, sw['earin'], tuple(ER + V(0.01, -0.02, 0.01)), V(0.75, 0.22, 0.7), V(0, -0.6, 0.6), L * 0.76, 0.08, t=0.03, bones=HB, bend=V(0.04, 0.02, 0.06),
              profile=(1.0, 1.0, 0.7, 0.35, 0.0))
    objs.append(done(ears)); objs.append(done(ears, mirror=True))

    # The mohawk: a tall crest of thick locks along the middle of the skull, brow to nape, swept up and back. The
    # women's lower, flowing back into a long tail of hair down the back.
    hair = Part(f'{prefix}_Mohawk', material)
    for i in range(9):
        t = i / 8
        fw = 0.11 - 0.27 * t
        z = 0.1 + 0.08 * math.sin(math.pi * min(1, t * 1.25)) - 0.08 * t
        Lh = (0.26 + 0.2 * math.sin(math.pi * min(1, t * 1.15)) + 0.02 * ((i * 5) % 3)) * (0.6 if female else 1)
        D = V(0, 0.2 + 0.9 * t, 1.0 - 0.45 * t) if not female else V(0, 0.6 + 0.8 * t, 0.8 - 0.5 * t)
        blade_geo(hair, sw['hair'], hp(0, fw, z + 0.03), D, V(0, 1, 0), Lh, 0.14, t=0.07, bones=HB, bend=V(0, 0.12 + 0.1 * t, -0.03),
                  profile=(0.9, 1.0, 0.9, 0.6, 0.0))
        for s in (1, -1):  # (flanking locks, so it's thick from the front)
            blade_geo(hair, sw['hair'], hp(s * 0.03, fw, z), D + V(s * 0.25, 0, 0), V(0, 1, 0), Lh * 0.8, 0.1, t=0.05, bones=HB, bend=V(s * 0.03, 0.12, -0.03),
                      profile=(0.9, 1.0, 0.85, 0.5, 0.0))
    if female:
        TK = H0 + V(0, 0.17, 0.06)
        tube(hair, sw['hair'], [tuple(TK), tuple(TK + V(0, 0.07, -0.03)), tuple(TK + V(0, 0.1, -0.18)), tuple(TK + V(0, 0.09, -0.36)), tuple(TK + V(0, 0.06, -0.52))],
             [0.06, 0.058, 0.05, 0.036, 0.0], [HB, HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.3, 'chest': 0.7}, CB], sides=8)
    objs.append(done(hair, smooth=female))
    return objs
