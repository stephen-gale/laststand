# The elementals, built in Blender, headless, on KayKit's Barbarian rig (scripts/blender/elemkit.py does the rig, the
# part builders, the bake and the export). One script, one function per kind:
#
#   fire    the Ember Elemental: a great broad chest of living flame, sunk head with a scowling brow and white-hot eyes
#           low on the chest, long arms with clawed hands and black-bronze bracers set with a red gem, flames licking up
#           off the head, shoulders and back, the body tapering into a tail of fire above the ground (the dragon peaks)
#   magma   the Magma Behemoth: the fire's kin in stone, floating slabs of black basalt veined with lava, a molten band
#           round each great forearm, a small head with a flame for a crown (the dragon peaks, further in)
#   earth   the rock elemental (see the brief)
#   water   the water elemental
#   air     the air elemental
# (Reference briefs: mobs/<kind>/reference-brief.md on the models branch.)
#
#   python scripts/blender/elemental.py <KayKit Adventurers dir> <out dir> <kind>
# writes <out>/<glb name>.glb, .blend and _texture.png.
import bpy, math, sys, os
import numpy as np
from mathutils import Vector, Quaternion, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elemkit as K
from elemkit import V, Part, BODY, FLAME, BRACER, GEM, EYE, ROCK, BAND, CORE, CLAW, rgb, mix, ss, fbm

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
KK, OUT, KIND = args[0], args[1], args[2]

SOFT_BONES = ['hips', 'spine', 'chest', 'head', 'upperarm.l', 'lowerarm.l', 'hand.l', 'upperarm.r', 'lowerarm.r', 'hand.r']
T0 = {'upperarm.l': 0.25, 'upperarm.r': 0.25}  # (the shoulders' mass stays with the chest)


def arm(s):
    side = 'l' if s > 0 else 'r'
    ua, ue = K.seg(f'upperarm.{side}'); la, le = K.seg(f'lowerarm.{side}'); ha, he = K.seg(f'hand.{side}')
    return side, ua, la, le, ha, he


def bracer(part, s, x0, x1, r, flare=1.18, spikes=5, bone=None):
    """A heavy cuff round the forearm (the arm runs along X in the rest pose), its upper rim flared into points, a
    gem set in front."""
    side = 'l' if s > 0 else 'r'
    z = K.seg(f'lowerarm.{side}')[0].z
    o = V((x0 * s, 0, z)); ax = V((s, 0, 0)); L = x1 - x0
    prof = [(0, r * 0.92), (0, r * 1.06), (L * 0.08, r * 1.12), (L * 0.5, r * 1.08), (L * 0.86, r * 1.14),
            (L, r * flare), (L, r * flare * 0.9), (L * 0.9, r * 0.92)]
    def wob(a, j):  # points on the rim toward the hand
        if j in (5, 6):
            k = (math.cos(a * spikes) + 1) / 2
            return 1 + 0.12 * k ** 3
        return 1.0
    K.lathe(part, o, ax, prof + [prof[0]], BRACER, bone or f'lowerarm.{side}', sides=20, wob=wob, g=lambda j, k: 1.0 if j in (1, 2, 4, 5) else 0.3)
    # rivets: a ring of studs round the middle
    for k in range(8):
        a = 2 * math.pi * k / 8
        u, w = K.frame(ax)
        c = o + ax * L * 0.5 + (u * math.cos(a) + w * math.sin(a)) * r * 1.1
        K.ellipsoid(part, c, (r * 0.09,) * 3, BRACER, bone or f'lowerarm.{side}', seg=6, rings=4, g=1.0)
    return o + ax * (L * 0.5)


def gem(part, c, n, size, bone):
    """A cut gem: an octahedron, long axis up, facing n."""
    rot = V((0, 0, 1)).rotation_difference(n)
    K.ellipsoid(part, c + n * size * 0.3, (size * 0.75, size * 1.1, size * 0.5), GEM, bone, rot=rot @ Quaternion(V((1, 0, 0)), math.pi / 2), seg=4, rings=2, g=0.8)


# =====================================================================================================================
def build_fire():
    K.load(KK, OUT, 'Ember_Rig')
    mb, mbo = K.family('fire_body', 0.02)
    B = K.blob
    # The chest: broad and top-heavy, a V down to the waist, the head sunk into it, a hump of shoulders behind.
    B(mb, V((0, 0.03, 1.13)), 0.34, 1.55, 0.82, 0.78)
    B(mb, V((0, 0.0, 0.95)), 0.24, 1.3, 0.85, 0.9)
    B(mb, V((0, -0.1, 1.2)), 0.18, 1.15, 0.9, 0.95)   # the face's mass, forward
    B(mb, V((0, -0.17, 1.245)), 0.09, 2.0, 0.7, 0.5)  # the brow ridge
    B(mb, V((0, 0.12, 1.29)), 0.2, 1.5, 0.9, 0.65)    # the hump behind the head
    for s in (1, -1):
        B(mb, V((0.42 * s, 0.03, 1.17)), 0.21, 1.05, 1.0, 0.95)   # shoulders (deltoids)
        B(mb, V((0.25 * s, 0.06, 1.27)), 0.16, 1.3, 0.9, 0.7)     # trapezius
        B(mb, V((0.17 * s, -0.16, 1.05)), 0.15, 1.15, 0.65, 0.85)  # the pecs
    # The waist narrowing into the tail of flame.
    B(mb, V((0, -0.02, 0.8)), 0.17, 1.1, 0.9, 1.0)
    B(mb, V((0, -0.01, 0.66)), 0.12, 1.0, 0.95, 1.2)
    K.tube(mb, V((0, 0, 0.58)), V((0, 0.05, 0.14)), 0.1, 0.022, 8)
    # Arms: thick, long, a heavy forearm and a big hand.
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        K.tube(mb, V((0.46 * s, 0.02, 1.15)), la, 0.15, 0.12, 5)
        K.tube(mb, la, le + V((0.02 * s, 0, 0)), 0.125, 0.15, 5)
        B(mb, le + V((0.07 * s, 0, -0.01)), 0.1, 1.05, 1.1, 0.7)  # the hand's back
    body = K.to_mesh(mbo, 'ember_body', voxel=0.018, ratio=0.16)
    K.soft_weights(body, SOFT_BONES, t0=T0)
    print('BODY tris', K.tris(body))
    tree = K.surface([body])

    bits = Part('ember_bits')
    # Flames: a billowing crown of fire off the head, shoulders and back (Classic's fire elemental is wreathed, not
    # spiked): soft columns of flame drawn as metaballs, rising and swaying, a pointed tongue at the top of each.
    fm, fmo = K.family('ember_fire', 0.02)
    tips = []
    def column(root, H, r0, sway, ph, lean=0.08):
        n = 7
        for i in range(n):
            t = i / (n - 1)
            c = root + V((0, lean * t, H * t)) + sway * (math.sin(ph + t * math.pi * 1.4) * 0.06 * t)
            K.blob(fm, c, r0 * (1 - 0.68 * t), 1.0, 0.85, 1.1)
        tips.append((c, r0 * 0.5, sway, ph))
    X = V((1, 0, 0))
    for x, y, H, r0, ph in ((0, 0.06, 0.6, 0.12, 0.0), (-0.13, 0.08, 0.44, 0.1, 1.3), (0.13, 0.08, 0.5, 0.1, 2.4),
                            (0.0, 0.18, 0.42, 0.1, 3.1)):
        column(V((x, y, 1.24)), H, r0, X, ph)
    for s in (1, -1):
        column(V((0.4 * s, 0.03, 1.24)), 0.44, 0.11, X * s, 0.6 * s)
        column(V((0.26 * s, 0.1, 1.27)), 0.34, 0.09, X * s, 2.0 + s)
        column(V((0.52 * s, 0.06, 1.16)), 0.26, 0.08, X * s, 1.1)
    for x in (-0.15, 0.15):
        column(V((x, 0.22, 1.12)), 0.3, 0.09, X, 0.3 + x * 9, lean=0.16)
    fire = K.to_mesh(fmo, 'ember_fire', voxel=0.018, ratio=0.18)
    pa = fire.data.attributes['pid'].data; ga = fire.data.attributes['grad'].data
    for i, v in enumerate(fire.data.vertices):
        pa[i].value = FLAME; ga[i].value = max(0.0, min(1.0, (v.co.z - 1.22) / 0.6))
    K.soft_weights(fire, ['head', 'chest', 'upperarm.l', 'upperarm.r'], t0={'upperarm.l': 0.3, 'upperarm.r': 0.3})
    def lick(t): return math.sin(math.pi * (0.1 + 0.9 * t)) ** 0.7 * (1 - t) ** 0.5
    for c, w, sway, ph in tips:  # the tongue at the top of each column, licking up and swaying
        bone = min(['head', 'chest', 'upperarm.l', 'upperarm.r'], key=lambda nm: K.dist_seg(c, *K.seg(nm)))
        K.tongue(bits, c - V((0, 0, w * 0.8)), V((0, 0.15, 1)) + sway * math.cos(ph) * 0.4, w * 6.0, w * 1.25, K.FLAME, bone,
                 bend=-sway * math.cos(ph) + V((0, 0.4, 0)), bendk=1.2, sides=9, rings=9, flat=0.6, g0=0.75, g1=1.0, profile=lick)
    # Hands: four long claws of flame and a thumb, curling down toward the palm.
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        hc = le + V((0.09 * s, 0, -0.01))
        for k, dy in enumerate((-0.07, -0.022, 0.025, 0.07)):
            K.tongue(bits, hc + V((0.06 * s, dy, 0.0)), V((s, dy * 1.2, -0.15)), 0.3 - abs(dy) * 0.6, 0.042, K.CLAW, f'hand.{side}',
                     bend=V((0, 0, -1)), bendk=1.4, sides=7, rings=7, flat=0.8, g0=0.0, g1=1.0)
        K.tongue(bits, hc + V((0.0, -0.08, -0.02)), V((0.5 * s, -1, -0.3)), 0.14, 0.04, K.CLAW, f'hand.{side}',
                 bend=V((s, 0, -0.5)), bendk=1.2, sides=7, rings=6, flat=0.8)
        # The bracer, black bronze, with a gem in front.
        la, le = K.seg(f'lowerarm.{side}')
        x0 = abs(la.x) + (abs(le.x) - abs(la.x)) * 0.42
        c = bracer(bits, s, x0, abs(le.x) - 0.01, 0.145)
        gem(bits, c + V((0, -0.165, 0.0)), V((0, -1, 0)), 0.05, f'lowerarm.{side}')
    # Eyes: small white-hot slits deep under the brow, slanted in a scowl.
    for s in (1, -1):
        loc, n = K.hit(tree, V((0.075 * s, -1, 1.18)), V((0, 1, 0)))
        K.ellipsoid(bits, loc - n * 0.004, (0.03, 0.012, 0.01), EYE, 'head', rot=Quaternion(V((0, 1, 0)), math.radians(-24 * s)), seg=10, rings=6, g=1.0)
    bits = bits.build()
    parts = [body, fire, bits]
    paint = K.bake(parts, ao=True)
    col = paint_fire(paint)
    K.save_tex(col, f'{OUT}/ember_texture.png')
    for o in parts: o.data.materials.clear()
    K.materials('ember', parts, f'{OUT}/ember_texture.png', {
        '': ([BRACER], 0, None),
        '_lit': ([BODY, FLAME, CLAW, GEM, EYE], 0.55, None),
    })
    K.strip_attrs(parts)
    obj = K.join(parts, 'Ember_Elemental')
    K.export([obj], 'ember')


def paint_fire(P):
    pid, g, pos, nrm, ao = P['pid'], P['grad'][..., None], P['pos'], P['nrm'], P['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    n1 = fbm(pos, 5.0, 3, 1)[..., None]; n2 = fbm(pos * np.array([1, 1, 0.3], np.float32), 7.0, 3, 2)[..., None]
    white, yellow, orange, red, ember = rgb(255, 246, 196), rgb(255, 214, 72), rgb(255, 134, 26), rgb(222, 58, 12), rgb(120, 22, 6)
    # Body: hottest at the chest's heart, through orange to red at the shoulders, arms and tail; the tail cools to ember.
    r = np.sqrt((x / 1.25) ** 2 + ((y + 0.15) / 0.9) ** 2 + ((z - 1.06) / 0.7) ** 2)
    heat = np.clip(1.15 - r * 1.15 + (n1 - 0.5) * 0.5, 0, 1)
    body = mix(red, orange, ss(0.0, 0.35, heat)); body = mix(body, yellow, ss(0.5, 0.95, heat) * 0.85); body = mix(body, white, ss(0.92, 1.0, heat) * 0.3)
    front = np.clip(-nrm[..., 1:2], 0, 1)
    body = mix(body, mix(body, yellow, 0.5), front * 0.25)
    tail = ss(0.7, 0.25, z)
    body = mix(body, mix(red, ember, ss(0.5, 0.25, z)), tail)
    body = mix(body, rgb(40, 16, 10), ss(0.3, 0.15, z))  # (the tail's point smoulders out to smoke)
    # Streaks of flame rising through it (brushed upward), and the muscle read in deeper orange where it folds.
    body = body * (0.9 + 0.25 * (n2 - 0.5) * 2)[..., :1]
    body = mix(body, red, np.clip(1 - ao, 0, 1) * 0.9)
    # The face: a dark furrowed brow over the eye slits, a grim dark mouth line below.
    fx = np.abs(x); face = (y < -0.12)
    brow = np.exp(-((z - 1.205 - fx * 0.32) / 0.02) ** 2) * ss(0.19, 0.03, fx) * face  # (a V: low over the nose)
    sock = np.exp(-((z - 1.185) / 0.03) ** 2 - ((fx - 0.085) / 0.055) ** 2) * face
    mcur = z - 1.075 + fx * fx * 4.0  # (a wide grimace, its corners turned down)
    mouth = np.exp(-(mcur / 0.02) ** 2) * ss(0.15, 0.08, fx) * face
    cheek = np.exp(-((z - 1.13 + (fx - 0.12) * 0.8) / 0.014) ** 2) * ss(0.06, 0.1, fx) * ss(0.2, 0.15, fx) * face
    # The muscle read in deep orange: the line between the pecs, under them, and the belly's furrows.
    mus = np.exp(-(fx / 0.014) ** 2) * ss(1.12, 1.0, z) * ss(0.75, 0.85, z) + np.exp(-((z - 0.97 + fx * 0.5) / 0.016) ** 2) * ss(0.3, 0.1, fx)
    mus += np.exp(-((z - 0.88) / 0.012) ** 2) * ss(0.1, 0.03, fx) * 0.6
    body = mix(body, rgb(214, 74, 14), np.clip(mus * (y < -0.05), 0, 1) * 0.4)
    body = mix(body, rgb(150, 30, 6), np.clip(brow * 0.9 + sock * 0.45 + mouth + cheek * 0.35, 0, 1))
    # Flames: yellow at the root, orange, then red tips.
    fl = mix(yellow, orange, ss(0.0, 0.5, g)); fl = mix(fl, red, ss(0.5, 0.95, g))
    fl = fl * (0.92 + 0.2 * (n1 - 0.5))
    claw = mix(orange, red, ss(0.3, 1.0, g)); claw = mix(claw, yellow, ss(0.2, 0.0, g) * 0.6)
    bro = mix(rgb(84, 46, 26), rgb(184, 118, 56), g); bro = mix(bro, rgb(226, 170, 96), np.clip(nrm[..., 2:3], 0, 1) * g * 0.6)
    bro = bro * (0.55 + 0.45 * ao)
    gm = rgb(255, 90, 40) * (0.8 + 0.4 * np.clip(nrm[..., 2:3] + 0.3, 0, 1))
    col = np.zeros(pos.shape, np.float32)
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(BODY), body, col); col = np.where(S(FLAME), fl, col); col = np.where(S(CLAW), claw, col)
    col = np.where(S(BRACER), bro, col); col = np.where(S(GEM), gm, col); col = np.where(S(EYE), white * np.ones_like(col), col)
    return col


# =====================================================================================================================
def build_water():
    K.load(KK, OUT, 'Water_Rig')
    mb, mbo = K.family('water_body', 0.02)
    B = K.blob
    # A rounded, heavy-shouldered body of water, the head a low mound between the shoulders, tapering to a spout.
    B(mb, V((0, 0.02, 1.1)), 0.34, 1.45, 0.88, 0.85)
    B(mb, V((0, 0.0, 0.92)), 0.24, 1.2, 0.9, 0.95)
    B(mb, V((0, -0.06, 1.3)), 0.15, 1.0, 1.0, 1.0)    # the head
    B(mb, V((0, 0.1, 1.28)), 0.2, 1.4, 0.9, 0.7)
    for s in (1, -1):
        B(mb, V((0.42 * s, 0.03, 1.18)), 0.23, 1.05, 1.05, 1.0)   # great round shoulders
        B(mb, V((0.24 * s, 0.05, 1.27)), 0.15, 1.2, 0.9, 0.7)
    B(mb, V((0, -0.02, 0.78)), 0.16, 1.1, 0.95, 1.0)
    B(mb, V((0, -0.01, 0.64)), 0.11, 1.0, 1.0, 1.2)
    K.tube(mb, V((0, 0, 0.56)), V((0, 0.02, 0.1)), 0.085, 0.05, 7)   # the spout down to the ground
    B(mb, V((0, 0.02, 0.05)), 0.12, 1.6, 1.6, 0.45)                   # where it meets the ground
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        K.tube(mb, V((0.46 * s, 0.02, 1.15)), la, 0.14, 0.115, 5)
        K.tube(mb, la, le + V((0.03 * s, 0, 0)), 0.12, 0.15, 5)
        B(mb, le + V((0.08 * s, 0, -0.01)), 0.12, 1.1, 1.15, 0.8)
    body = K.to_mesh(mbo, 'water_body', voxel=0.018, ratio=0.16)
    # the spout's foot stays on the ground (root), the rest rides the body
    K.soft_weights(body, SOFT_BONES + ['root'], t0=T0, bias={'root': 2.5})
    print('BODY tris', K.tris(body))
    tree = K.surface([body])
    bits = Part('water_bits')
    def wave(t): return math.sin(math.pi * (0.1 + 0.9 * t)) ** 0.7 * (1 - t) ** 0.3
    def crest(at_dir, origin, d, L, w, bone, curl=1.4, back=0.8, flat=0.45, bend=V((0, 1, -0.6))):
        loc, n = K.hit(tree, origin + at_dir * 2, -at_dir)
        if loc is None: return
        K.tongue(bits, loc - n * w * 0.9, (d + V((0, back, 0))).normalized(), L, w, K.SPRAY, bone,
                 bend=bend, bendk=curl, sides=10, rings=10, flat=flat, profile=wave)
    # The crest on the head: a fin swept back over the crown.
    crest(V((0, -0.3, 1)).normalized(), V((0, -0.06, 1.38)), V((0, -0.1, 1)), 0.5, 0.13, 'head', curl=1.6, back=0.5, flat=0.35, bend=V((0, 1, -0.1)))
    # Breaking waves off the shoulders and back, curling over.
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        for dx, dy, L, w in ((0.02, -0.02, 0.55, 0.16), (0.16, 0.08, 0.4, 0.12), (-0.12, 0.12, 0.38, 0.12)):
            crest(V((0.3 * s, 0, 1)).normalized(), V(((0.42 + dx) * s, dy, 1.3)), V((0.35 * s, -0.1, 1)), L, w,
                  f'upperarm.{side}' if dx > 0.05 else 'chest', curl=1.7, back=0.35, bend=V((s * 0.5, 1, -0.2)))
        # spray at the elbow's back
        la, le = K.seg(f'lowerarm.{side}')
        crest(V((0, 0.6, 0.8)).normalized(), la.lerp(le, 0.3), V((0.2 * s, 0.5, 1)), 0.2, 0.06, f'lowerarm.{side}', curl=1.0, back=0.4)
    # Hands: curling claws of water.
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        hc = le + V((0.08 * s, 0, -0.01))
        for k, dy in enumerate((-0.075, -0.025, 0.025, 0.075)):
            K.tongue(bits, hc + V((0.06 * s, dy, 0.0)), V((s, dy * 1.4, -0.1)), 0.27 - abs(dy) * 0.6, 0.045, K.CLAW, f'hand.{side}',
                     bend=V((0, 0, -1)), bendk=1.5, sides=7, rings=7, flat=0.8)
        K.tongue(bits, hc + V((0.0, -0.09, -0.02)), V((0.5 * s, -1, -0.3)), 0.15, 0.045, K.CLAW, f'hand.{side}',
                 bend=V((s, 0, -0.5)), bendk=1.2, sides=7, rings=6, flat=0.8)
        # A broad gold bracer with an aqua gem.
        la, le = K.seg(f'lowerarm.{side}')
        x0 = abs(la.x) + (abs(le.x) - abs(la.x)) * 0.38
        c = bracer(bits, s, x0, abs(le.x) - 0.0, 0.145, flare=1.12, spikes=4)
        gem(bits, c + V((0, -0.168, 0.0)), V((0, -1, 0)), 0.06, f'lowerarm.{side}')
    # Eyes: two pale points in the head's face.
    for s in (1, -1):
        loc, n = K.hit(tree, V((0.06 * s, -1, 1.3)), V((0, 1, 0)))
        K.ellipsoid(bits, loc + n * 0.002, (0.032, 0.016, 0.02), EYE, 'head', rot=Quaternion(V((0, 1, 0)), math.radians(-15 * s)), seg=10, rings=6, g=1.0)
    # A ripple ring on the ground round the spout's foot.
    K.lathe(bits, V((0, 0.02, 0.0)), V((0, 0, 1)), [(0.0, 0.2), (0.025, 0.22), (0.03, 0.27), (0.0, 0.3), (0.0, 0.2)], K.SPRAY, 'root', sides=28)
    bits = bits.build()
    parts = [body, bits]
    paint = K.bake(parts, ao=True)
    col = paint_water(paint)
    K.save_tex(col, f'{OUT}/waterelemental_texture.png')
    K.materials('waterelemental', parts, f'{OUT}/waterelemental_texture.png', {
        '': ([BRACER], 0, None),
        '_lit': ([BODY, K.SPRAY, CLAW, EYE, GEM], 0.1, None),  # (opaque: a see-through body vanished in game)
    })
    K.strip_attrs(parts)
    obj = K.join(parts, 'Water_Elemental')
    K.export([obj], 'waterelemental')


def paint_water(P):
    pid, g, pos, nrm, ao = P['pid'], P['grad'][..., None], P['pos'], P['nrm'], P['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    deep, sea, aqua, foam = rgb(6, 50, 80), rgb(16, 116, 140), rgb(80, 196, 190), rgb(226, 248, 246)
    up = np.clip(nrm[..., 2:3], 0, 1); front = np.clip(-nrm[..., 1:2], 0, 1)
    n1 = fbm(pos, 4.0, 3, 11)[..., None]
    w = mix(deep, sea, ss(0.0, 0.6, up * 0.7 + front * 0.4 + (n1 - 0.5) * 0.6))
    w = mix(w, aqua, ss(0.55, 0.95, up) * 0.6)
    # Caustic ripples: bright wavy lines laid over it.
    warp = fbm(pos * np.array([1, 1, 0.5], np.float32), 3.0, 2, 12)[..., None]
    rip = np.abs(np.sin((x * 5 + z * 8 + warp * 6) * 2.0)); rip2 = np.abs(np.sin((y * 6 - z * 5 + warp * 5) * 1.8))
    w = mix(w, aqua, ss(0.95, 0.995, np.maximum(rip, rip2)) * 0.3)
    w = mix(w, deep, ss(1.0, 0.6, z) * 0.45 + np.clip(nrm[..., 1:2], 0, 1) * 0.25)  # (deeper low down and behind)
    w = mix(w, deep * 0.7, np.clip(1 - ao, 0, 1) * 0.8)
    # The spout lighter toward the ground (spray), foam at the foot.
    w = mix(w, mix(aqua, foam, 0.3), ss(0.35, 0.08, z) * 0.6)
    # The face: a darker brow band over the eyes.
    fx = np.abs(x)
    brow = np.exp(-((z - 1.335 - fx * 0.25) / 0.016) ** 2) * ss(0.13, 0.03, fx) * (y < -0.12)
    w = mix(w, deep * 0.6, np.clip(brow, 0, 1) * 0.8)
    sp = mix(sea, aqua, ss(0.1, 0.55, g)); sp = mix(sp, foam, ss(0.55, 0.9, g))
    sp = mix(sp, deep, np.clip(1 - ao, 0, 1) * 0.5)
    claw = mix(sea, aqua, ss(0.2, 0.8, g)); claw = mix(claw, foam, ss(0.8, 1.0, g))
    gold = mix(rgb(120, 76, 22), rgb(236, 186, 76), g); gold = mix(gold, rgb(255, 234, 150), up * g * 0.5) * (0.55 + 0.45 * ao)
    gm = rgb(90, 240, 230) * (0.8 + 0.3 * up)
    col = np.zeros(pos.shape, np.float32)
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(BODY), w, col); col = np.where(S(K.SPRAY), sp, col); col = np.where(S(CLAW), claw, col)
    col = np.where(S(BRACER), gold, col); col = np.where(S(GEM), gm, col); col = np.where(S(EYE), rgb(220, 255, 255) * np.ones_like(col), col)
    return col


# =====================================================================================================================
def build_air():
    K.load(KK, OUT, 'Air_Rig')
    mb, mbo = K.family('air_body', 0.02)
    B = K.blob
    # A broad-shouldered body of wind, the hooded head low between the shoulders, the waist winding down to a vortex.
    B(mb, V((0, 0.02, 1.1)), 0.33, 1.4, 0.85, 0.85)
    B(mb, V((0, 0.0, 0.92)), 0.22, 1.15, 0.9, 0.95)
    B(mb, V((0, -0.02, 1.32)), 0.15, 1.0, 1.0, 1.05)   # the head under its hood
    for k, (y, z, r) in enumerate(((0.0, 1.43, 0.13), (0.03, 1.52, 0.09), (0.06, 1.59, 0.06), (0.09, 1.64, 0.035))):
        B(mb, V((0, y, z)), r, 1.0, 1.1, 1.0)          # the cowl drawn up to a point
    B(mb, V((0, -0.2, 1.31)), 0.085, 1.2, 1.0, 1.15, neg=True)  # the hood's opening
    for s in (1, -1):
        B(mb, V((0.41 * s, 0.03, 1.17)), 0.21, 1.05, 1.0, 0.95)
        B(mb, V((0.23 * s, 0.05, 1.27)), 0.14, 1.2, 0.9, 0.7)
    B(mb, V((0, -0.01, 0.76)), 0.15, 1.1, 0.95, 1.0)
    K.tube(mb, V((0, 0, 0.66)), V((0, 0.04, 0.24)), 0.11, 0.025, 7)
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        K.tube(mb, V((0.45 * s, 0.02, 1.15)), la, 0.13, 0.11, 5)
        K.tube(mb, la, le + V((0.02 * s, 0, 0)), 0.11, 0.13, 5)
        B(mb, le + V((0.08 * s, 0, -0.01)), 0.11, 1.1, 1.1, 0.85)
    body = K.to_mesh(mbo, 'air_body', voxel=0.018, ratio=0.22)
    # Wind wound round it: shallow helical grooves pressed into the whole body (round the arms on the arms).
    for v in body.data.vertices:
        c = v.co
        st = swirl(c.x, c.y, c.z)
        v.co = c + v.normal * 0.014 * st
    K.soft_weights(body, SOFT_BONES, t0=T0)
    print('BODY tris', K.tris(body))
    tree = K.surface([body])
    bits = Part('air_bits')
    def ribbon_w(t): return math.sin(math.pi * (0.05 + 0.95 * t)) ** 0.6 * (1 - t) ** 0.25
    def band(z0, z1, a0, turns, width, bones, lift_end=0.07, th=0.018, n_pts=26, axis=V((0, 0.01, 0))):
        """A streak of wind laid round the body: a flat lens-section strip following a helix on the surface, its tail
        peeling off the body at the end."""
        pts = []
        for i in range(n_pts):
            t = i / (n_pts - 1); a = a0 + turns * 2 * math.pi * t; z = z0 + (z1 - z0) * t
            d = V((math.cos(a), math.sin(a), 0))
            loc, n = K.hit(tree, axis + d * 2 + V((0, 0, z)), -d)
            if loc is None: continue
            lift = 0.008 + lift_end * ss(0.7, 1.0, t)
            pts.append((t, loc + n * lift, n))
        if len(pts) < 4: return
        verts = []; faces = []; gs = []; bn = []
        for i, (t, c, n) in enumerate(pts):
            tan = (pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1]).normalized()
            side = n.cross(tan).normalized()
            w = width * math.sin(math.pi * (0.04 + 0.92 * t)) ** 0.5 * (1 - 0.5 * t)
            for v in (c + side * w / 2, c + n * th, c - side * w / 2, c - n * th * 0.5):
                verts.append(v); gs.append(t)
            # nearest bone of the set
            bn += [min(bones, key=lambda nm: K.dist_seg(c, *K.seg(nm)))] * 4
        m = len(pts)
        for i in range(m - 1):
            for k in range(4):
                a_, b_ = i * 4 + k, i * 4 + (k + 1) % 4
                faces.append((a_, b_, b_ + 4, a_ + 4))
        faces.append((0, 1, 2, 3)[::-1]); faces.append(tuple((m - 1) * 4 + k for k in range(4)))
        bits.add(verts, faces, K.WIND, gs, bn)
    def ss(e0, e1, x): t = max(0.0, min(1.0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
    import random as _r
    rr = _r.Random(5)
    TB = ['chest', 'spine', 'hips']
    # Streaks of wind wound round the chest and shoulders, the waist and down the vortex.
    for k in range(7):
        z0 = 0.9 + rr.uniform(0, 0.08); a0 = k * 2 * math.pi / 7  # (below the arms: a ray at their height would find them)
        band(z0, z0 - 0.1, a0, 0.32, 0.2, TB, th=0.016)
    for k in range(5):
        z0 = 0.84 - k * 0.04; a0 = k * 2 * math.pi / 5 + 0.5
        band(z0, z0 - 0.18, a0, 0.6, 0.17, TB, th=0.016)
    for k in range(5):
        z0 = 0.62 - k * 0.07; a0 = k * 2.3
        band(z0, z0 - 0.14, a0, 0.75, 0.13 - k * 0.012, TB, lift_end=0.05, th=0.015)
    # (Wisps of wind off the hood and shoulders were tried: they read as spines and knobs. The streaks carry the wind.)
    def wisp(x, y, L, w, up=1.0, back=0.35, curl=1.3, tw=1.5):
        loc, n = K.hit(tree, V((x, y, 3)), V((0, 0, -1)))
        if loc is None: return
        tang = V((-y - 0.05, x, 0)).normalized() if abs(x) + abs(y) > 0.02 else V((1, 0, 0))
        d = (V((0, back, up)) + tang * 0.2 + V((x, 0, 0)) * 0.6).normalized()
        bone = min(['head', 'chest', 'upperarm.l', 'upperarm.r'], key=lambda nm: K.dist_seg(loc, *K.seg(nm)))
        K.tongue(bits, loc - n * 0.03, d, L, w, K.WIND, bone, bend=tang * 0.6 + V((0, 0.8, -0.5)), bendk=curl, sides=8, rings=10,
                 flat=0.3, twist=tw, g0=0.0, g1=1.0, profile=lambda t: (0.55 + 0.45 * math.sin(math.pi * t)) * (1 - t) ** 0.7)
    # Clawed fists, dark iron bracers.
    for s in (1, -1):
        side, ua, la, le, ha, he = arm(s)
        hc = le + V((0.08 * s, 0, -0.01))
        for k, dy in enumerate((-0.07, -0.022, 0.025, 0.07)):
            K.tongue(bits, hc + V((0.06 * s, dy, 0.0)), V((s, dy * 1.2, -0.15)), 0.22 - abs(dy) * 0.5, 0.04, K.CLAW, f'hand.{side}',
                     bend=V((0, 0, -1)), bendk=1.6, sides=7, rings=7, flat=0.8)
        K.tongue(bits, hc + V((0.0, -0.085, -0.02)), V((0.5 * s, -1, -0.3)), 0.13, 0.04, K.CLAW, f'hand.{side}',
                 bend=V((s, 0, -0.5)), bendk=1.2, sides=7, rings=6, flat=0.8)
        la, le = K.seg(f'lowerarm.{side}')
        x0 = abs(la.x) + (abs(le.x) - abs(la.x)) * 0.45
        bracer(bits, s, x0, abs(le.x) - 0.01, 0.13, flare=1.22, spikes=6)
    # Eyes: two yellow slits glowing in the hood's shadow.
    for s in (1, -1):
        loc, n = K.hit(tree, V((0.055 * s, -1, 1.33)), V((0, 1, 0)))
        K.ellipsoid(bits, loc + n * 0.003, (0.034, 0.014, 0.014), EYE, 'head', rot=Quaternion(V((0, 1, 0)), math.radians(-22 * s)), seg=10, rings=6, g=1.0)
    bits = bits.build()
    parts = [body, bits]
    paint = K.bake(parts, ao=True)
    col = paint_air(paint)
    K.save_tex(col, f'{OUT}/airelemental_texture.png')
    K.materials('airelemental', parts, f'{OUT}/airelemental_texture.png', {
        '': ([BODY, K.WIND, CLAW, BRACER], 0, None),
        '_glow': ([EYE], 1.0, None),
    })
    K.strip_attrs(parts)
    obj = K.join(parts, 'Air_Elemental')
    K.export([obj], 'airelemental')


def swirl(x, y, z):
    """The wind's helical streaks, -1..1: round the vertical on the body, round each arm out along it."""
    ax = abs(x)
    a_body = math.atan2(y, x) * 3 - z * 20
    a_arm = math.atan2(y, z - 1.15) * 2 - ax * 22
    k = max(0.0, min(1.0, (ax - 0.4) / 0.12))
    return math.sin(a_body) * (1 - k) + math.sin(a_arm) * k


def paint_air(P):
    pid, g, pos, nrm, ao = P['pid'], P['grad'][..., None], P['pos'], P['nrm'], P['ao'][..., None]
    x, y, z = pos[..., 0:1], pos[..., 1:2], pos[..., 2:3]
    dark, base, light, pale = rgb(34, 38, 50), rgb(84, 92, 110), rgb(160, 170, 186), rgb(216, 222, 230)
    up = np.clip(nrm[..., 2:3], 0, 1)
    # Wind: streaks drawn round the body (noise stretched along the swirl), paler on top, darker inside the folds.
    ang = np.arctan2(y, x)
    st = fbm(np.concatenate([np.cos(ang) * 0.3, np.sin(ang) * 0.3, z * 6 + ang * 0.25], -1), 3.0, 3, 21)[..., None]
    ax = np.abs(x); k = np.clip((ax - 0.4) / 0.12, 0, 1)
    sw = np.sin(ang * 3 - z * 20 + (st - 0.5) * 2.0) * (1 - k) + np.sin(np.arctan2(y, z - 1.15) * 2 - ax * 22 + (st - 0.5) * 2.0) * k
    w = mix(dark, base, ss(-0.9, -0.3, sw) * 0.85 + 0.15); w = mix(w, light, ss(0.6, 0.95, sw) * 0.55)
    w = mix(w, pale, ss(0.85, 1.0, sw) * ss(0.4, 0.7, st) * 0.6)
    w = mix(w, light, up * 0.3)
    w = w * (0.45 + 0.55 * ao)
    # The face: the hood's shadow.
    fx = np.abs(x)
    face = np.exp(-((z - 1.31) / 0.08) ** 2 - (fx / 0.1) ** 2) * (y < -0.1)
    w = mix(w, rgb(30, 22, 20), np.clip(face * 1.3, 0, 1) * 0.9)
    rib = mix(dark, base, ss(0.0, 0.3, g)); rib = mix(rib, light, ss(0.3, 0.95, g) * 0.8)
    rib = mix(rib, light, np.clip(nrm[..., 2:3], 0, 1) * 0.25)
    rib = rib * (0.6 + 0.4 * ao) * (0.9 + 0.2 * (fbm(pos, 9.0, 2, 22)[..., None] - 0.5))
    claw = mix(dark, rgb(110, 100, 98), ss(0.2, 1.0, g))
    iron = mix(rgb(40, 34, 32), rgb(120, 96, 70), g); iron = mix(iron, rgb(170, 140, 100), up * g * 0.5) * (0.55 + 0.45 * ao)
    col = np.zeros(pos.shape, np.float32)
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(BODY), w, col); col = np.where(S(K.WIND), rib, col); col = np.where(S(CLAW), claw, col)
    col = np.where(S(BRACER), iron, col); col = np.where(S(EYE), rgb(255, 220, 70) * np.ones_like(col), col)
    return col


# =====================================================================================================================
# Stone elementals: floating boulders, each riding one bone (chest, the slabs of the waist and tail, shoulders,
# forearms, fists, the head), the classic WoW rock elemental's build of separate hovering segments.
STONE = {
    # The dragon peaks' Magma Behemoth: black basalt split by glowing lava, molten bands, a flame for a crown.
    'magma': dict(name='magma', rig='Magma_Rig', lit=True, rock=rgb(62, 50, 46), light=rgb(124, 100, 88), dark=rgb(18, 14, 14),
                  vein=rgb(255, 120, 24), vein_hot=rgb(255, 214, 90), veins=0.9, band=rgb(255, 150, 40), band_hot=rgb(255, 236, 150),
                  rune=rgb(120, 26, 6), metal=rgb(70, 58, 54), flame=True, eye=rgb(255, 230, 120), strata=0.25),
    # The cave's rock elemental: warm sandstone in layers, an amber band of runes round each forearm.
    'earth': dict(name='rockelemental', rig='Rock_Rig', lit=False, chip=0.4, rock=rgb(166, 140, 112), light=rgb(226, 208, 178), dark=rgb(92, 74, 60),
                  vein=rgb(70, 54, 44), vein_hot=rgb(70, 54, 44), veins=0.85, band=rgb(255, 140, 30), band_hot=rgb(255, 222, 120),
                  rune=rgb(110, 34, 8), metal=rgb(120, 124, 134), flame=True, eye=rgb(255, 210, 90), strata=0.0),
}


def band(part, s, t0, t1, r, bone):
    """A broad glowing band round the forearm, between metal rims."""
    side = 'l' if s > 0 else 'r'
    la, le = K.seg(f'lowerarm.{side}')
    o = la.lerp(le, t0); ax = (le - la).normalized(); L = (le - la).length * (t1 - t0)
    K.lathe(part, o, ax, [(0, r * 0.9), (0, r * 1.04), (L, r * 1.04), (L, r * 0.9), (0, r * 0.9)], BAND, bone, sides=24,
            g=lambda j, k: k / 24)
    for tt in (0.0, L):
        K.lathe(part, o + ax * (tt - 0.02), ax, [(0, r * 1.0), (0, r * 1.1), (0.04, r * 1.1), (0.04, r * 1.0), (0, r * 1.0)], BRACER, bone, sides=24,
                wob=lambda a, j: 1 + 0.04 * (math.cos(a * 8) > 0.7))


def build_stone(kind):
    P = STONE[kind]
    K.load(KK, OUT, P['rig'])
    rocks = []
    CH = P.get('chip', 0.0)
    def rock(name, c, r, bone, seed, chip=0.2, lump=0.16, rot=None):
        o = K.boulder(name, c, r, bone, rot=rot, lump=lump, seed=seed, chip=max(chip, CH)); rocks.append(o); return o
    rock('chest', V((0, 0.03, 1.08)), (0.52, 0.3, 0.27), 'chest', 1, chip=0.25)
    rock('chest_top', V((0, 0.06, 1.3)), (0.36, 0.24, 0.1), 'chest', 2, chip=0.2)
    rock('waist', V((0, 0.01, 0.8)), (0.3, 0.23, 0.12), 'spine', 3)
    rock('tail1', V((0, 0.02, 0.62)), (0.21, 0.18, 0.08), 'hips', 4)
    rock('tail2', V((0.02, 0.03, 0.47)), (0.14, 0.13, 0.065), 'hips', 5)
    rock('tail3', V((-0.01, 0.04, 0.35)), (0.09, 0.09, 0.05), 'hips', 6)
    for i, (x, y) in enumerate(((0.22, -0.12), (-0.24, 0.0), (0.04, 0.24), (-0.1, -0.24))):
        rock(f'pebble{i}', V((x, y, 0.05)), (0.08 + 0.02 * (i % 2), 0.07, 0.05), 'root', 10 + i, chip=0.3)
    rock('head', V((0, -0.04, 1.46)), (0.12, 0.11, 0.1), 'head', 7, chip=0.3, lump=0.1)
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        la, le = K.seg(f'lowerarm.{side}'); ha, he = K.seg(f'hand.{side}')
        rock(f'shoulder.{side}', V((0.5 * s, 0.03, 1.2)), (0.22, 0.21, 0.19), f'upperarm.{side}', 20 + (s > 0), chip=0.25)
        rock(f'upper.{side}', la.lerp(V((0.5 * s, 0, 1.12)), 0.5) + V((0, 0, -0.01)), (0.1, 0.11, 0.1), f'upperarm.{side}', 22 + (s > 0))
        c = la.lerp(le, 0.55)
        rock(f'forearm.{side}', c, (0.27, 0.2, 0.2), f'lowerarm.{side}', 24 + (s > 0), chip=0.15, lump=0.1)
        rock(f'fist.{side}', le + V((0.12 * s, 0, -0.01)), (0.15, 0.16, 0.15), f'hand.{side}', 26 + (s > 0), chip=0.3)
    bits = Part('stone_bits')
    for s in (1, -1):
        side = 'l' if s > 0 else 'r'
        band(bits, s, 0.3, 0.55, 0.205, f'lowerarm.{side}')
    tree = K.surface(rocks)
    # Eyes: two glowing points in the little head; a flame for a crown.
    for s in (1, -1):
        loc, n = K.hit(tree, V((0.045 * s, -1, 1.47)), V((0, 1, 0)))
        K.ellipsoid(bits, loc + n * 0.004, (0.026, 0.014, 0.018), EYE, 'head', seg=10, rings=6, g=1.0)
    if P['flame']:
        def lick(t): return math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.8 * (1 - t) ** 0.35
        top = V((0, -0.03, 1.53))
        K.tongue(bits, top, V((0, 0.25, 1)), 0.26, 0.07, K.FLAME, 'head', bend=V((0, 1, 0.3)), bendk=0.7, sides=10, rings=9, flat=0.6, profile=lick, twist=1.0)
        for f in (1, -1):
            K.tongue(bits, top + V((0.04 * f, 0.02, 0)), V((0.4 * f, 0.3, 1)), 0.16, 0.045, K.FLAME, 'head', bend=V((-f, 1, 0.3)), bendk=0.9, sides=8, rings=7, flat=0.6, profile=lick)
    bits = bits.build()
    parts = rocks + [bits]
    paint = K.bake(parts, ao=True)
    col = paint_stone(paint, P)
    name = P['name']
    K.save_tex(col, f'{OUT}/{name}_texture.png')
    if P['lit']:
        kinds = {'_lit': ([ROCK, BRACER], 0.9, None), '_glow': ([BAND, EYE, K.FLAME], 1.0, None)}
    else:
        kinds = {'': ([ROCK, BRACER], 0, None), '_glow': ([BAND, EYE, K.FLAME], 1.0, None)}
    K.materials(name, parts, f'{OUT}/{name}_texture.png', kinds)
    K.strip_attrs(parts)
    obj = K.join(parts, P['rig'].replace('_Rig', '_Elemental'))
    K.export([obj], name)


def paint_stone(Pt, P):
    pid, g, pos, nrm, ao = Pt['pid'], Pt['grad'][..., None], Pt['pos'], Pt['nrm'], Pt['ao'][..., None]
    z = pos[..., 2:3]
    n1 = fbm(pos, 3.0, 4, 3)[..., None]; n2 = fbm(pos, 9.0, 3, 4)[..., None]
    # Layers of stone: bands warped by noise, lit on top faces and shadowed beneath, the creases dark.
    lay = np.sin((z + (n1 - 0.5) * 0.25) * 70) * 0.5 + 0.5
    rock = mix(P['rock'], P['light'], np.clip(nrm[..., 2:3], 0, 1) * 0.55 + (n2 - 0.5) * 0.5)
    rock = mix(rock, P['dark'], ss(0.65, 0.95, lay) * 0.45 * P['strata'])
    rock = mix(rock, P['light'], ss(0.1, 0.0, lay) * 0.3 * P['strata'])
    rock = mix(rock, P['dark'], np.clip(-nrm[..., 2:3], 0, 1) * 0.4)
    patch = fbm(pos, 6.0, 2, 8)[..., None]
    rock = mix(rock, P['dark'], ss(0.55, 0.75, patch) * 0.3); rock = mix(rock, P['light'], ss(0.35, 0.2, patch) * 0.25)
    rock = rock * (0.4 + 0.6 * ao)
    # Veins: thin ridged lines of lava (magma) or dark cracks (earth).
    rv = 1 - np.abs(fbm(pos, 5.0, 3, 5) * 2 - 1)[..., None]
    v = ss(0.925, 0.98, rv) * P['veins']
    rock = mix(rock, mix(P['vein'], P['vein_hot'], ss(0.96, 0.99, rv)), np.clip(v, 0, 1))
    # The bands: glowing, with dark runes round them.
    a = g * 24; fr = a - np.floor(a)
    run = ((fr > 0.15) & (fr < 0.3)) | ((fr > 0.5) & (fr < 0.85) & ((fbm(pos, 40.0, 1, 6)[..., None]) > 0.55))
    bandc = mix(P['band'], P['band_hot'], 0.35 + 0.3 * n2)
    bandc = np.where(run, P['rune'] * np.ones_like(bandc), bandc)
    metal = mix(P['metal'] * 0.5, P['metal'], np.clip(nrm[..., 2:3] + 0.5, 0, 1)) * (0.6 + 0.4 * ao)
    fl = mix(rgb(255, 224, 110), rgb(255, 130, 30), ss(0.0, 0.5, g)); fl = mix(fl, rgb(220, 60, 14), ss(0.6, 1.0, g))
    col = np.zeros(pos.shape, np.float32)
    S = lambda k: (pid == k)[..., None]
    col = np.where(S(ROCK), rock, col); col = np.where(S(BAND), bandc, col); col = np.where(S(BRACER), metal, col)
    col = np.where(S(EYE), P['eye'] * np.ones_like(col), col); col = np.where(S(K.FLAME), fl, col)
    return col


if __name__ == '__main__':
    {'fire': build_fire, 'water': build_water, 'air': build_air, 'magma': lambda: build_stone('magma'), 'earth': lambda: build_stone('earth')}[KIND]()
