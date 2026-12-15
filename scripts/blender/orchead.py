# The orc's head, shared by the Orc Grunt (orc.py, and so orc_caster.py, which opens orc.blend) and the playable orcs
# (race.py): a brute's face, not a man's, so built of its own rather than the shared head (head.py) reshaped.
#
# The Classic orc face (reference brief: mobs/orc/reference-brief.md on the models branch): a low, flat-topped skull,
# a heavy scowling brow ridge over small eyes, a broad flat nose, a great jutting underbite with two ivory tusks
# curving up past the upper lip, small pointed ears swept back. The men: a short black mohawk ending in a topknot with
# a tail down the back. The women (`female`): a finer jaw, a smaller underbite and short tusks, a lighter brow, and
# their hair drawn back into a high ponytail.
#
#   import orchead
#   orchead.build(neck, sw, female=False, k=1.0, prefix='Orc')
#     neck: the head bone's root (the rig in its rest pose, facing -Y); k: the head's size about the neck (1 = the
#     Orc Grunt's); sw: the atlas swatches {'head', 'skin', 'eye', 'gum', 'tusk', 'earin', 'hair', 'band'} of the
#     gnollkit atlas set up with K.setup(). The head's own swatch is painted by u from the back of the skull (0) to the
#     face (1) and v from under the jaw (0) to the crown (1).
#   Returns the objects: <prefix>_Head, _Face, _Ears_L, _Ears_R, _Hair.
import math
from mathutils import Vector
import gnollkit as K
from gnollkit import V, Part, tube, ball, blade_geo, loft

HB = {'head': 1.0}
CB = {'chest': 1.0}


def build(neck, sw, female=False, k=1.0, prefix='Orc'):
    NECK = Vector(neck)
    H0 = NECK + V(0, -0.02, 0.17)
    f = 0.76 if female else 1.0   # (the jaw, brow and tusks of the women, as a share of the men's)
    objs = []

    def done(part, **kw):
        if k == 1.0: return part.build(**kw)
        was = part.verts
        part.verts = [NECK + (p - NECK) * k for p in was]
        try: return part.build(**kw)
        finally: part.verts = was

    # The head: a loft along the facing, from the back of the skull to the face. Rings (forward f, height z,
    # half-width, top half-height, bottom half-height) about H0: a low, flat-topped skull, wide at the cheeks, the jaw
    # broad and deep (narrower and shallower in the women).
    HR = [(-0.15, 0.02, 0.07, 0.06, 0.06), (-0.12, 0.03, 0.13, 0.12, 0.12), (-0.05, 0.03, 0.165, 0.135, 0.15),
          (0.03, 0.02, 0.17, 0.12, 0.17), (0.1, 0.0, 0.155, 0.1, 0.175), (0.15, -0.02, 0.125, 0.075, 0.16)]
    if female:
        HR = [(fw, z, rx * (0.96 if fw < 0 else 0.88), rt, rb * (0.92 if fw < 0 else 0.78)) for fw, z, rx, rt, rb in HR]
    TIP = 0.165
    head = Part(f'{prefix}_Head')
    loft(head, sw['head'], HR, H0, HB, ns=14, back=(0, 0.16, 0.02), tip=(0, -TIP, -0.04),
         uv_fn=lambda p: (min(1, max(0, (-(p.y - H0.y) + 0.16) / (TIP + 0.16))), min(1, max(0, (p.z - (H0.z - 0.2)) / 0.36))))
    # The neck: thick, down into the shoulders, so the head never floats when it tips.
    tube(head, sw['skin'], [tuple(NECK + V(0, 0.04, -0.12)), tuple(NECK + V(0, 0.02, 0.0)), tuple(H0 + V(0, 0.03, -0.08))],
         [0.14 * (0.85 if female else 1), 0.13 * (0.85 if female else 1), 0.12 * (0.9 if female else 1)],
         [CB, {'chest': 0.5, 'head': 0.5}, HB], sides=10)
    objs.append(done(head, smooth=True))

    face = Part(f'{prefix}_Face')
    def hp(x, fw, z): return tuple(H0 + V(x, -fw, z))
    # A heavy brow ridge in a scowl, the inner ends lower, overhanging small eyes.
    for s in (1, -1):
        tube(face, sw['skin'], [hp(s * 0.015, 0.165, 0.045 + 0.008 * (1 - f)), hp(s * 0.07, 0.165, 0.07), hp(s * 0.13, 0.13, 0.08)],
             [0.035 * f, 0.04 * f, 0.025 * f], HB, sides=7)
        ball(face, sw['eye'], hp(s * 0.065, 0.145, 0.035), (0.028 * (1.08 if female else 1), 0.02, 0.02 * (1.12 if female else 1)), HB,
             rings=4, sides=8, front=(s * 0.4, -1, 0))
    # A broad, flat nose: short, wide, the nostrils flared.
    nw = 0.75 if female else 1.0
    tube(face, sw['skin'], [hp(0, 0.16, 0.04), hp(0, 0.19, 0.0), hp(0, 0.205, -0.035)], [0.03 * nw, 0.036 * nw, 0.03 * nw], HB, sides=8, squash=(1.3, 0.8))
    for s in (1, -1): ball(face, sw['skin'], hp(s * 0.035 * nw, 0.19, -0.035), (0.026 * nw, 0.026 * nw, 0.022 * nw), HB, rings=4, sides=6)
    # The jaw: a great underbite, broad and square, jutting past the upper lip; a dark mouth line above it.
    jf = 0.205 if female else 0.225
    tube(face, sw['skin'], [hp(0, 0.0, -0.13), hp(0, 0.1, -0.15), hp(0, 0.19 * (0.97 if female else 1), -0.13), hp(0, jf, -0.105)],
         [0.13 * f, 0.12 * f, 0.1 * f, 0.0], HB, sides=10, squash=(1.15, 0.75))
    ball(face, sw['gum'], hp(0, 0.17, -0.075), (0.08 * f, 0.045 * f, 0.018), HB, rings=3, sides=8)
    # The tusks: ivory, up from the corners of the jaw, out and up past the upper lip toward the cheeks (the women's
    # short, just showing past the lip).
    for s in (1, -1):
        if female:
            tube(face, sw['tusk'], [hp(s * 0.062, 0.175, -0.11), hp(s * 0.072, 0.19, -0.075), hp(s * 0.082, 0.185, -0.04)],
                 [0.02, 0.016, 0.0], HB, sides=7)
        else:
            tube(face, sw['tusk'], [hp(s * 0.075, 0.18, -0.12), hp(s * 0.09, 0.205, -0.07), hp(s * 0.11, 0.205, -0.02), hp(s * 0.13, 0.18, 0.02)],
                 [0.028, 0.024, 0.016, 0.0], HB, sides=7)
    # A few lower teeth along the jaw's lip.
    if not female:
        for i in range(4):
            x = (i - 1.5) * 0.028
            tube(face, sw['tusk'], [hp(x, 0.205, -0.1), hp(x, 0.21, -0.08)], [0.011, 0.0], HB, sides=4)
    objs.append(done(face))

    # Ears: small, pointed, swept back from the sides of the head; thick, the inside darker.
    ears = Part(f'{prefix}_Ears_L')
    ER = H0 + V(0.155 * (0.95 if female else 1), 0.0, 0.02)
    blade_geo(ears, sw['skin'], tuple(ER), V(0.55, 0.8, 0.3), V(0, -0.3, 1), 0.16, 0.085, t=0.04, bones=HB, bend=V(0.01, 0.02, 0.02),
              profile=(1.0, 1.0, 0.75, 0.42, 0.0))
    blade_geo(ears, sw['earin'], tuple(ER + V(0.006, -0.012, 0.0)), V(0.55, 0.8, 0.3), V(0, -0.3, 1), 0.12, 0.05, t=0.025, bones=HB,
              bend=V(0.01, 0.02, 0.02), profile=(1.0, 1.0, 0.7, 0.35, 0.0))
    objs.append(done(ears)); objs.append(done(ears, mirror=True))

    hair = Part(f'{prefix}_Hair')
    if not female:
        # A short black mohawk from the brow back over the crown, ending in a topknot bound with a band, its tail
        # down the back.
        for i in range(7):
            t = i / 6
            fw = 0.11 - 0.2 * t
            z = 0.12 + 0.02 * math.sin(math.pi * t)
            blade_geo(hair, sw['hair'], hp(0, fw, z), V(0, 0.4 + 0.6 * t, 1.0 - 0.3 * t), V(0, 1, 0), 0.1 + 0.03 * math.sin(math.pi * t), 0.1, t=0.07,
                      bones=HB, bend=V(0, 0.04, -0.01), profile=(0.9, 1.0, 0.9, 0.6, 0.0))
        TK = H0 + V(0, 0.13, 0.15)
        ball(hair, sw['hair'], tuple(TK), (0.05, 0.055, 0.05), HB, rings=4, sides=8)
        tube(hair, sw['band'], [tuple(TK + V(0, -0.01, 0.03)), tuple(TK + V(0, 0.01, 0.07))], [0.035, 0.035], HB, sides=7)
        tube(hair, sw['hair'], [tuple(TK + V(0, 0.01, 0.07)), tuple(TK + V(0, 0.08, 0.1)), tuple(TK + V(0, 0.15, 0.0)), tuple(TK + V(0, 0.16, -0.14)), tuple(TK + V(0, 0.14, -0.26))],
             [0.035, 0.04, 0.035, 0.025, 0.0], [HB, HB, HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.3, 'chest': 0.7}], sides=7)
    else:
        # Hair drawn back over the skull from a low hairline, gathered high on the crown in a band, and a long
        # ponytail from it down the back.
        ball(hair, sw['hair'], tuple(H0 + V(0, 0.035, 0.045)), (0.178, 0.168, 0.135), HB, rings=6, sides=12)
        TK = H0 + V(0, 0.1, 0.17)
        ball(hair, sw['hair'], tuple(TK), (0.055, 0.06, 0.055), HB, rings=4, sides=8)
        tube(hair, sw['band'], [tuple(TK + V(0, 0.02, 0.03)), tuple(TK + V(0, 0.04, 0.07))], [0.04, 0.04], HB, sides=8)
        tube(hair, sw['hair'], [tuple(TK + V(0, 0.04, 0.07)), tuple(TK + V(0, 0.12, 0.09)), tuple(TK + V(0, 0.2, 0.0)), tuple(TK + V(0, 0.22, -0.16)),
                                tuple(TK + V(0, 0.2, -0.32)), tuple(TK + V(0, 0.16, -0.46))],
             [0.045, 0.055, 0.05, 0.042, 0.03, 0.0],
             [HB, HB, HB, {'head': 0.6, 'chest': 0.4}, {'head': 0.3, 'chest': 0.7}, CB], sides=8)
    objs.append(done(hair, smooth=True))
    return objs
