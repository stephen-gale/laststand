# Builds the carrion grubs (models/grub source GLB) in Blender, headless: the old world's fat, segmented carrion maggot.
#
# Neither pack has one: KayKit has no worm, and Quaternius's snake and rat bodies are a thin tube and a furry
# quadruped, nothing like a grub's fat, blunt-ended, ridged sack. So this is new geometry on a small rig of its own
# (the body bone in the middle, a chain of three forward to the head and two back to the tail, and two mandibles), with
# its own five clips, using the elementals' kit (scripts/blender/elemkit.py) for the parts, the bake and the materials.
#
# What makes it read as the old world's carrion grub at phone distance (reference brief: mobs/grub/reference-brief.md on
# the models branch; 17 of the census's images share this one look):
#   - a fat maggot lying flat on its belly, highest just behind the middle, tapering to a soft point at the tail;
#   - a blunt, rounded head end, smaller than the body, with no eyes;
#   - deep ring creases all the way down: ten or so rolled segments, each overlapping the next like telescoping bands;
#   - a round pink sucker of a mouth at the very front, a dark throat ringed with little teeth, and two hooked
#     mandibles at its sides that spread wide when it bites;
#   - waxy golden yellow (the Classic grub), ochre-brown in the creases, pale cream along the tops of the rolls, glossy;
#   - dark breathing holes (spiracles) in a row along each flank, one per segment.
#
#   python scripts/blender/grub.py <out dir>
#
# Writes <out>/grub.glb (Idle, Crawl, Bite, Hit, Death), <out>/grub.blend, <out>/grub_texture.png (the Rotbelly Grub,
# gold) and the other palettes on the same layout: <out>/grub-devourer_texture.png (the Rotbelly Devourer, deeper
# amber and blood-brown, swapped in by the game and drawn bigger), <out>/grub-variant-a_texture.png (the pink rot
# worm) and <out>/grub-variant-b_texture.png (the pale ravager grub).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion
import elemkit as ek
from elemkit import Part, tongue, lathe, ellipsoid, bake, materials, save_tex, fbm, rgb, mix, ss, tris
from dragonkit import Poser

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(5)

# Part ids (the mask's R channel).
HIDE, LIP, THROAT, TOOTH, MANDIBLE = 1, 2, 3, 4, 5

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ek.scene = scene; ek.OUT = OUT

# ---------------------------------------------------------------- the body's shape (front -Y, up Z, origin on the ground)
FRONT, BACK = -1.08, 1.12       # the head's tip and the tail's tip, along Y
LEN = BACK - FRONT
RMAX_W, RMAX_H = 0.5, 0.46      # its widest half-width and tallest half-height
NSEG = 11                       # the rolled segments
SEG0, SEG1 = 0.07, 0.97         # where the creases run, along u (0 head, 1 tail)


def u_of(y): return (y - FRONT) / LEN
def y_of(u): return FRONT + u * LEN


def girth(u):
    """The body's radius (0..1 of the widest) along u: a blunt round head, fattest behind the middle, a pointed tail."""
    if u < 0.09:                                          # the head's dome
        t = u / 0.09
        return 0.74 * math.sqrt(max(0.0, 1 - (1 - t) ** 2))
    pts = [(0.09, 0.74), (0.17, 0.79), (0.3, 0.88), (0.45, 0.96), (0.58, 1.0), (0.7, 0.94), (0.8, 0.78), (0.88, 0.56),
           (0.94, 0.34), (1.0, 0.0)]
    for (u0, r0), (u1, r1) in zip(pts, pts[1:]):
        if u <= u1:
            t = (u - u0) / (u1 - u0); t = t * t * (3 - 2 * t)
            r = r0 + (r1 - r0) * t
            if u > 0.94: r = 0.34 * math.sqrt(max(0.0, (1 - u) / 0.06))   # (a soft round point)
            return r
    return 0.0


def seg_frac(u):
    """Where along its segment u lies: 0 at the crease in front of it, 1 at the crease behind (None outside)."""
    if u < SEG0 or u > SEG1: return None
    x = (u - SEG0) / (SEG1 - SEG0) * NSEG
    return x - math.floor(x)


def roll(u):
    """The ridges: each segment a roll, its front edge proud of the one before (telescoping toward the tail), and a
    deep crease between. Returns (radius scale, gradient 0 in a crease to 1 on a roll's top)."""
    f = seg_frac(u)
    if f is None: return 1.0, 0.7
    bump = math.sin(math.pi * f) ** 0.45                     # round rolls, sharp creases
    over = 0.025 * (1 - f) ** 2                              # the front lip of each band a little proud
    return 0.925 + 0.075 * bump + over, bump


def centre_z(u):
    """The spine's height: the belly on the ground; the head end raised a little (it rears to look about)."""
    h = RMAX_H * girth(u)
    lift = 0.06 * ss(0.25, 0.0, np.float32(u)) if u < 0.25 else 0.0
    return h * 0.55 + 0.01 + float(lift)


U_M = 0.012                                       # the open front ring's u (the mouth)
SIDES = 28
RINGS = 112


def section(u, a):
    """A point of the cross-section at angle a (0 = +X, pi/2 up): an oval, its belly flattened."""
    g = girth(u); k, gr = roll(u)
    belly = 1.0 if math.sin(a) >= 0 else 0.55               # the belly squashed flat
    crease_k = 1.0 if math.sin(a) >= -0.3 else 0.5 + 0.5 * (1 + math.sin(a)) / 0.7   # the creases shallower underneath
    kk = 1 + (k - 1) * crease_k
    x = math.cos(a) * RMAX_W * g * kk
    z = math.sin(a) * RMAX_H * g * kk * belly
    return V(x, y_of(u), centre_z(u) + z), gr


def build_body():
    p = Part('Grub_Body')
    us = []
    for i in range(RINGS + 1):                               # denser at the ends (the head's dome, the tail's point)
        t = i / RINGS
        us.append(0.5 - 0.5 * math.cos(math.pi * t) if t < 0.08 or t > 0.94 else t)
    us = [U_M] + sorted(set([round(x, 5) for x in us if x > U_M + 0.003]))
    us[-1] = 1.0
    verts, faces, gs = [], [], []
    rows = []
    for u in us[:-1]:
        row = []
        for k in range(SIDES):
            a = 2 * math.pi * k / SIDES
            v, gr = section(u, a)
            row.append(len(verts)); verts.append(v); gs.append(gr)
        rows.append(row)
    for r0, r1 in zip(rows, rows[1:]):
        for k in range(SIDES):
            faces.append((r0[k], r0[(k + 1) % SIDES], r1[(k + 1) % SIDES], r1[k]))
    # The tail's tip closes on a point; the head's front is left open for the mouth (closed by the lips).
    tip = len(verts); verts.append(V(0, BACK, centre_z(0.995))); gs.append(0.6)
    for k in range(SIDES):
        faces.append((rows[-1][k], rows[-1][(k + 1) % SIDES], tip))
    p.add(verts, faces, HIDE, gs, None)
    return p.build(), rows[0], verts


body, front_row, body_verts = build_body()
print('body triangles', tris(body))

# ---------------------------------------------------------------- the mouth: lips, throat, teeth, mandibles
MZ = centre_z(U_M)
MC = V(0, y_of(U_M) - 0.005, MZ)                  # the mouth's centre
mouth_r = (body_verts[front_row[0]] - V(0, body_verts[front_row[0]].y, MZ)).length

mo = Part('Grub_Mouth')
# The lips: a thick pink ring round the open front, swelling out over the edge of the hide.
lathe(mo, MC + V(0, 0.07, 0), V(0, -1, 0),
      [(0.0, mouth_r * 1.0), (0.04, mouth_r * 1.08), (0.075, mouth_r * 1.02), (0.095, mouth_r * 0.82), (0.098, mouth_r * 0.6),
       (0.085, mouth_r * 0.46), (0.06, mouth_r * 0.4)], LIP, 'head', sides=SIDES,
      g=lambda j, k: [0.2, 0.5, 0.9, 1.0, 0.8, 0.5, 0.3][j])
# The throat: a dark funnel inside the lips.
lathe(mo, MC + V(0, 0.07, 0), V(0, -1, 0), [(0.06, mouth_r * 0.4), (0.03, mouth_r * 0.36), (-0.06, mouth_r * 0.22), (-0.12, 0.0)],
      THROAT, 'head', sides=16)
# A ring of little hooked teeth round the throat, pointing in.
for k in range(6):
    a = 2 * math.pi * k / 6 + 0.3
    out = V(math.cos(a), 0, math.sin(a))
    base = MC + V(0, 0.04, 0) + out * mouth_r * 0.38
    tongue(mo, base, (-out * 0.7 + V(0, -0.3, 0)).normalized(), 0.05, 0.018, TOOTH, 'head', sides=6, rings=5,
           bend=V(0, 1, 0), bendk=0.4)
mouth = mo.build()

# The mandibles: two hooked pincers at the mouth's sides, each on a bone of its own (they spread to bite).
JAW = {}
mandibles = []
for X, nm in ((1, 'jaw_L'), (-1, 'jaw_R')):
    root = MC + V(X * mouth_r * 0.78, 0.04, -mouth_r * 0.12)
    JAW[nm] = root
    md = Part('Grub_Mandible' + ('L' if X > 0 else 'R'))
    tongue(md, root, V(X * 0.3, -1, -0.12).normalized(), 0.24, 0.05, MANDIBLE, nm, sides=8, rings=8,
           bend=V(-X, 0, 0), bendk=1.5, g0=0.0, g1=1.0)
    ellipsoid(md, root + V(0, 0.01, 0), (0.055, 0.055, 0.05), MANDIBLE, nm, seg=10, rings=7, g=0.0)    # its socket's knuckle
    mandibles.append(md.build())

# ---------------------------------------------------------------- the rig (chain along the spine; front -Y)
def sp(u): return (0.0, y_of(u), centre_z(u))
J = dict(root=((0, 0, 0), (0, 0.3, 0)),
         body=(sp(0.55), sp(0.4)), chest=(sp(0.4), sp(0.25)), neck=(sp(0.25), sp(0.1)), head=(sp(0.1), sp(0.0)),
         tail0=(sp(0.55), sp(0.74)), tail1=(sp(0.74), sp(0.95)),
         jaw_L=(tuple(JAW['jaw_L']), tuple(JAW['jaw_L'] + V(0.05, -0.15, 0))),
         jaw_R=(tuple(JAW['jaw_R']), tuple(JAW['jaw_R'] + V(-0.05, -0.15, 0))))
PARENT = dict(body='root', chest='body', neck='chest', head='neck', tail0='body', tail1='tail0', jaw_L='head', jaw_R='head')


def make_rig():
    arm = bpy.data.armatures.new('Grub_Rig'); rig = bpy.data.objects.new('Grub_Rig', arm)
    scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    for n, (h, t) in J.items():
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if n in PARENT: b.parent = eb[PARENT[n]]
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig


rig = make_rig(); ek.rig = rig

# Weights along the spine: each vertex shares between the two nearest bones by its u (smooth, so the rolls bend).
CHAIN = [('head', 0.05), ('neck', 0.17), ('chest', 0.32), ('body', 0.48), ('tail0', 0.65), ('tail1', 0.85)]


def spine_weights(o):
    for n, _ in CHAIN: o.vertex_groups.get(n) or o.vertex_groups.new(name=n)
    for v in o.data.vertices:
        u = u_of(v.co.y)
        ws = []
        for n, c in CHAIN:
            d = abs(u - c)
            ws.append((1.0 / (d ** 3 + 2e-4), n))
        ws.sort(reverse=True); ws = ws[:2]; tot = sum(w for w, _ in ws)
        for w, n in ws:
            if w / tot > 0.01: o.vertex_groups[n].add([v.index], w / tot, 'REPLACE')


spine_weights(body)

parts = [body, mouth] + mandibles
print('triangles', {o.name: tris(o) for o in parts}, sum(tris(o) for o in parts))

# ---------------------------------------------------------------- paint
maps = bake(parts, ao=True, ao_samples=48)
pid, grad, pos, nrm, ao = maps['pid'], maps['grad'], maps['pos'], maps['nrm'], maps['ao']
H, W = pid.shape
mott = fbm(pos, 4.0, 3, seed=5)
fine = fbm(pos, 11.0, 2, seed=9)
U = (pos[..., 1] - FRONT) / LEN
SEGX = np.clip((U - SEG0) / (SEG1 - SEG0), 0, 1) * NSEG
FR = SEGX - np.floor(SEGX)                        # where along its segment each texel is
inseg = (U > SEG0) & (U < SEG1)
CZ = np.array([centre_z(float(u)) for u in np.linspace(0, 1, 256)], np.float32)
cz = np.interp(np.clip(U, 0, 1), np.linspace(0, 1, 256), CZ)
side = np.arctan2(pos[..., 2] - cz, np.abs(pos[..., 0]))      # 0 on the flank, + up, - down


def paint(P):
    """P: hide (dark crease, mid, light roll top, shine), belly, lip (dark, light), throat."""
    col = np.zeros((H, W, 3), np.float32)
    up = np.clip(nrm[..., 2], -1, 1)
    # Hide: dark in the creases, mid down the rolls, pale along the rolls' tops; lighter on the back, darker below.
    t = np.clip(0.15 + 0.55 * grad + 0.3 * up + 0.2 * (mott - 0.5), 0, 1)
    h = mix(P['dark'], P['mid'], ss(0.05, 0.5, t)[..., None])
    h = mix(h, P['light'], (ss(0.72, 1.0, t) * 0.8)[..., None])
    # The crease itself, a crisp dark line (the bands read at phone distance).
    crease = ss(0.3, 0.0, grad) * inseg
    h = mix(h, P['dark'] * 0.7, (crease * 0.75)[..., None])
    # Fine wrinkles along each roll, faint.
    wr = ss(0.6, 0.9, np.abs(np.sin(FR * math.pi * 5 + fine * 4))) * inseg * 0.12
    h = mix(h, P['dark'], wr[..., None])
    # The belly: paler and flatter in colour.
    bel = ss(-0.25, -0.75, side)
    h = mix(h, P['belly'], (bel * 0.7)[..., None])
    # Gloss: a highlight streak along the top of each roll, where it faces the sky.
    sh = ss(0.55, 0.95, up) * ss(0.65, 0.95, grad) * ss(0.35, 0.7, mott + 0.2)
    h = mix(h, P['shine'], np.clip(sh * 0.55, 0, 1)[..., None])
    # Spiracles: a dark oval on each flank in the middle of every segment.
    spir = ss(0.12, 0.06, np.hypot((FR - 0.5) * 1.4, (side - 0.05) * 0.9)) * inseg * (U > 0.14) * (U < 0.9)
    ring = ss(0.27, 0.19, np.hypot((FR - 0.5) * 1.4, (side - 0.05) * 0.9)) * inseg * (U > 0.14) * (U < 0.9)
    h = mix(h, P['dark'] * 0.6, (spir * 0.6)[..., None])
    # The head end blushes toward the lips.
    blush = ss(0.1, 0.02, U) * 0.5
    h = mix(h, P['lip_light'], blush[..., None])
    col[:] = h
    m = pid == LIP
    lip = mix(P['lip_dark'], P['lip_light'], ss(0.2, 0.95, grad * 0.8 + 0.25 * (mott - 0.5) + 0.15)[..., None])
    col[m] = lip[m]
    col[pid == THROAT] = P['throat']
    # Teeth and mandibles: yellowed ivory, darkening to brown-black hooked tips.
    m = (pid == TOOTH) | (pid == MANDIBLE)
    tooth = mix(rgb(196, 160, 110), rgb(96, 50, 26), ss(0.3, 0.9, grad)[..., None])
    tooth = mix(tooth, rgb(40, 22, 14), ss(0.85, 1.0, grad)[..., None])
    tooth = mix(tooth, rgb(255, 250, 230), (ss(0.5, 0.9, up) * 0.35)[..., None])
    col[m] = tooth[m]
    col *= (0.55 + 0.45 * ao)[..., None]
    return col


PALS = {
    'grub': dict(dark=rgb(116, 58, 8), mid=rgb(232, 168, 18), light=rgb(255, 214, 70), shine=rgb(255, 240, 160),
                 belly=rgb(214, 160, 70), lip_dark=rgb(150, 60, 62), lip_light=rgb(236, 150, 140), throat=rgb(40, 8, 10)),
    'grub-devourer': dict(dark=rgb(92, 34, 10), mid=rgb(206, 112, 22), light=rgb(250, 186, 64), shine=rgb(255, 228, 160),
                          belly=rgb(214, 150, 84), lip_dark=rgb(120, 24, 24), lip_light=rgb(214, 92, 74), throat=rgb(34, 4, 4)),
    'grub-variant-a': dict(dark=rgb(120, 46, 64), mid=rgb(214, 128, 140), light=rgb(250, 200, 200), shine=rgb(255, 236, 236),
                           belly=rgb(236, 186, 180), lip_dark=rgb(140, 40, 60), lip_light=rgb(240, 150, 160), throat=rgb(40, 6, 14)),
    'grub-variant-b': dict(dark=rgb(116, 110, 96), mid=rgb(212, 208, 190), light=rgb(248, 246, 232), shine=rgb(255, 255, 250),
                           belly=rgb(226, 220, 200), lip_dark=rgb(150, 92, 90), lip_light=rgb(226, 170, 160), throat=rgb(36, 20, 18)),
}
for name, P in PALS.items():
    save_tex(paint(P), f'{OUT}/{name}_texture.png')

# One material on the one atlas: waxy and wet (a little gloss).
mats = materials('grub', parts, f'{OUT}/grub_texture.png', {'': ([HIDE, LIP, THROAT, TOOTH, MANDIBLE], 0, None)})
for m in mats:
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = 0.45; b.inputs['Specular IOR Level'].default_value = 0.4
ek.strip_attrs(parts)
whole = ek.join(parts, 'Grub')

# ---------------------------------------------------------------- clips
poser = Poser(rig)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)   # (rotation about +X pitches the front up for a bone pointing -Y)


def key(name, frames, fn):
    """fn(t) -> {bone: (rots [(world axis, deg)], offset (world) or None, scale (along, across) or None)}."""
    act = bpy.data.actions.new(name); act.use_fake_user = True
    rig.animation_data_create(); rig.animation_data.action = act
    for f in range(frames + 1):
        pose = fn(f / frames)
        for pb in rig.pose.bones:
            pb.rotation_mode = 'QUATERNION'
            rots, off, sc = pose.get(pb.name, ([], None, None))
            pb.rotation_quaternion = poser.q(pb.name, [(a, rad(d)) for a, d in rots]) if rots else Quaternion()
            pb.location = poser.loc(pb.name, off) if off is not None else V(0, 0, 0)
            pb.scale = (sc[1], sc[0], sc[1]) if sc else (1, 1, 1)      # (a bone's own Y runs along it)
            pb.keyframe_insert('rotation_quaternion', frame=f); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('scale', frame=f)
    return act


S = math.sin; TAU = 2 * math.pi
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def jaws(open_deg):
    """The mandibles spread (+) or clench (-), about the up axis, mirrored."""
    return dict(jaw_L=([(Z_, open_deg)], None, None), jaw_R=([(Z_, -open_deg)], None, None))


def idle(t):
    # Breathing pulses down the body; the blind head lifts and sways, feeling about; the mandibles twitch.
    a = TAU * t
    p = dict(body=([], None, (1 + 0.03 * S(a), 1 + 0.035 * S(a))),
             chest=([(Z_, 3 * S(a + 0.4))], None, (1, 1 + 0.025 * S(a + 0.8))),
             neck=([(Z_, 5 * S(a + 0.9)), (X_, 4 + 3 * S(2 * a))], None, None),
             head=([(Z_, 6 * S(a + 1.4)), (X_, 3 * S(2 * a + 0.6))], None, None),
             tail0=([(Z_, -3 * S(a + 0.3))], None, (1, 1 + 0.03 * S(a - 0.8))),
             tail1=([(Z_, -5 * S(a + 0.8)), (X_, -2 * S(2 * a))], None, None))
    p.update(jaws(6 + 6 * S(3 * a)))
    return p


def crawl(t):
    # A wave of squeeze runs from the tail to the head: each part stretches long and thin, then bunches short and fat;
    # the hump rises where it bunches. The head pushes forward and down as the wave reaches it.
    a = TAU * t
    def w(ph): return S(a - ph)
    p = dict(root=([], (0, 0, 0.0), None),
             tail1=([(X_, 6 * w(0.0))], None, (1 + 0.12 * w(0.0), 1 - 0.07 * w(0.0))),
             tail0=([(X_, 5 * w(0.9))], None, (1 + 0.12 * w(0.9), 1 - 0.07 * w(0.9))),
             body=([(X_, -4 * w(1.8))], (0, 0, 0.03 * max(0, -w(1.8))), (1 + 0.1 * w(1.8), 1 - 0.07 * w(1.8))),
             chest=([(X_, -4 * w(2.7)), (Z_, 3 * S(a / 1))], None, (1 + 0.1 * w(2.7), 1 - 0.06 * w(2.7))),
             neck=([(X_, -5 * w(3.6)), (Z_, 4 * S(a + 0.5))], None, (1 + 0.08 * w(3.6), 1 - 0.05 * w(3.6))),
             head=([(X_, 6 * w(4.5)), (Z_, 4 * S(a + 1.0))], None, None))
    p.update(jaws(4 + 4 * S(2 * a)))
    return p


def bite(t):
    # Rears its front up and back, mandibles spreading wide (0 to 0.42), then lunges down and forward and snaps them
    # shut (impact at 0.5), holds, and settles.
    up = sm(t / 0.42) * (1 - sm((t - 0.42) / 0.08))
    hit = sm((t - 0.42) / 0.08) * (1 - sm((t - 0.65) / 0.35))
    p = dict(body=([(X_, 6 * up - 3 * hit)], None, (1 - 0.06 * up + 0.05 * hit, 1 + 0.04 * up)),
             chest=([(X_, 16 * up - 10 * hit)], None, (1 - 0.05 * up + 0.08 * hit, 1 + 0.05 * up)),
             neck=([(X_, 18 * up - 14 * hit)], (0, 0.06 * up - 0.12 * hit, 0), (1 + 0.1 * hit, 1)),
             head=([(X_, 10 * up - 18 * hit)], None, None),
             tail0=([(X_, -4 * up)], None, None), tail1=([(X_, -6 * up)], None, None))
    p.update(jaws(38 * up - 14 * hit))
    return p


def hurt(t):
    k = math.exp(-5 * t) * S(t * TAU * 1.5)
    p = dict(body=([], None, (1 - 0.08 * k, 1 + 0.07 * k)), chest=([(X_, 8 * k), (Z_, 6 * k)], None, None),
             neck=([(X_, 8 * k)], None, None), head=([(X_, 6 * k), (Z_, -8 * k)], None, None),
             tail0=([(X_, -6 * k)], None, None), tail1=([(X_, -10 * k), (Z_, 8 * k)], None, None))
    p.update(jaws(20 * abs(k)))
    return p


def death(t):
    # Writhes, then rolls over onto its side and curls, the mandibles splayed.
    wr = S(t * TAU * 3.5) * (1 - sm(t / 0.45)) * 10
    c = sm((t - 0.2) / 0.6)
    p = dict(root=([(Y_, 100 * c)], (0.0, 0, 0.26 * S(math.pi * min(1.0, c)) * 0.6 + 0.08 * c), None),
             body=([], None, (1, 1 - 0.08 * c)),
             chest=([(Z_, wr + 14 * c), (X_, 6 * c)], None, None), neck=([(Z_, -wr + 16 * c)], None, None),
             head=([(Z_, wr * 0.8 + 18 * c), (X_, -10 * c)], None, None),
             tail0=([(Z_, -wr - 14 * c)], None, None), tail1=([(Z_, wr - 20 * c)], None, None))
    p.update(jaws(30 * c))
    return p


for nm, fr, fn in [('Idle', 40, idle), ('Crawl', 24, crawl), ('Bite', 30, bite), ('Hit', 12, hurt), ('Death', 30, death)]:
    key(nm, fr, fn)
rig.animation_data.action = bpy.data.actions['Idle']
for pb in rig.pose.bones:
    pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)

# ---------------------------------------------------------------- export
ek.export([whole], 'grub')
