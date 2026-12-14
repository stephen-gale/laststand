# Builds the swamp's oozes (models/ooze source GLB) in Blender, headless: an ooze the old world's way.
#
# Neither pack has one: KayKit has no blob, and Quaternius's Green Blob (Ultimate Monsters) is a round chibi jelly with
# a face, hopping, nothing like the old world's slumped, skull-crowned mound. So this is new geometry on a small rig of
# its own (root, the puddle and its front and back lips, three body bones and the skull), with its own five clips,
# using the elementals' kit (scripts/blender/elemkit.py) for the metaball body, the bake and the materials.
#
# What makes it read as the old world's ooze at phone distance (reference brief: mobs/ooze/reference-brief.md on the
# models branch):
#   - a slumped glossy mound, leaning forward like a slug's head, spreading into a wide puddle with a wavy, lobed rim
#     and terraced ripples, trailing out behind;
#   - a big fanged skull half-sunk in the front of the top, the goo draping over its crown;
#   - a row of yellowed bone spines (vertebrae) down its back, two rising from the crown;
#   - the gear of those it ate stuck in it: a sword's hilt, arrows;
#   - glassy bubbles on the body and the puddle, bright painted highlight bands (it's wet and shiny).
#
#   python scripts/blender/ooze.py <out dir>
#
# Writes <out>/ooze.glb (Idle, Walk, Slam, Hit, Death), <out>/ooze.blend, <out>/ooze_texture.png (Bog Ooze, green) and
# the other palettes on the same layout: <out>/ooze-tar_texture.png (the Tar Ooze, black and silver, swapped in by the
# game), <out>/ooze-variant-a_texture.png (crimson) and <out>/ooze-variant-b_texture.png (violet).
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh, numpy as np
from mathutils import Vector, Matrix, Quaternion
import elemkit as ek
from elemkit import Part, tongue, lathe, ellipsoid, family, blob, to_mesh, bake, materials, save_tex, fbm, rgb, mix, ss, tris
from dragonkit import Poser

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
os.makedirs(OUT, exist_ok=True)
V = lambda *a: Vector(a[0]) if len(a) == 1 else Vector(a)
rad = math.radians
R = random.Random(11)

# Part ids (elemkit's BODY = 1), the mask's R channel.
GOO, BONE, SOCKET, BUBBLE, STEEL, BRASS, LEATHER, WOOD, FLETCH, TOOTH = 1, 2, 3, 4, 5, 6, 7, 8, 9, 10

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
ek.scene = scene; ek.OUT = OUT

# ---------------------------------------------------------------- the rig (front -Y, up Z, origin on the ground)
SKULL = V(0, -0.43, 1.02)     # the skull's centre
J = dict(root=((0, 0, 0), (0, 0.3, 0)), base=((0, 0.08, 0.0), (0, 0.08, 0.2)),
         front=((0, -0.3, 0.03), (0, -0.75, 0.03)), back=((0, 0.35, 0.03), (0, 0.95, 0.03)),
         body0=((0, 0.06, 0.12), (0, 0.0, 0.46)), body1=((0, 0.0, 0.46), (0, -0.08, 0.74)),
         body2=((0, -0.08, 0.74), (0, -0.2, 0.92)), head=((0, -0.2, 0.92), (0, -0.46, 1.06)))
PARENT = dict(base='root', front='base', back='base', body0='base', body1='body0', body2='body1', head='body2')


def make_rig():
    arm = bpy.data.armatures.new('Ooze_Rig'); rig = bpy.data.objects.new('Ooze_Rig', arm)
    scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT'); eb = arm.edit_bones
    for n, (h, t) in J.items():
        b = eb.new(n); b.head = V(h); b.tail = V(t); b.use_connect = False
        if n in PARENT: b.parent = eb[PARENT[n]]
    bpy.ops.object.mode_set(mode='OBJECT'); rig.data.display_type = 'STICK'
    return rig


rig = make_rig(); ek.rig = rig

# ---------------------------------------------------------------- the goo: one metaball family
mb, mo = family('OozeGoo', res=0.024)
PC = V(0, 0.12, 0)           # the puddle's centre (it trails out behind)
PR = (0.86, 1.02)            # its radii across and along


def rim(a):
    """The puddle's lobed edge: its radius at angle a (0 = +X, counter-clockwise seen from above)."""
    return 1.0 + 0.09 * math.sin(7 * a + 0.6) + 0.05 * math.sin(11 * a + 2.1) + 0.04 * math.sin(3 * a)


# The puddle, in terraces: a thin wide sheet, then a step, then the mound's skirt.
blob(mb, PC, 0.8, 1.0, PR[1] / PR[0], 0.075)
for k in range(22):                                        # the lobed edge
    a = 2 * math.pi * k / 22 + R.uniform(-0.08, 0.08)
    rr = rim(a)
    p = PC + V(math.cos(a) * PR[0] * rr * 0.84, math.sin(a) * PR[1] * rr * 0.84, 0.0)
    blob(mb, p, 0.2 + 0.05 * R.random(), 1.3, 1.0, 0.24, rot=Quaternion((0, 0, 1), a))
blob(mb, PC + V(0, -0.02, 0.02), 0.62, 1.0, 1.12, 0.16)       # the first terrace
blob(mb, V(0, 0.08, 0.05), 0.5, 1.0, 1.12, 0.32)             # the second
# The mound: up the body bones, leaning forward, a slug's back trailing behind.
for c, r, sx, sy, sz in [((0, 0.06, 0.2), 0.52, 1.0, 1.1, 0.7), ((0, 0.0, 0.44), 0.41, 1.0, 1.05, 0.9),
                         ((0, -0.1, 0.66), 0.32, 1.0, 1.05, 1.0), ((0, -0.2, 0.85), 0.27, 0.95, 1.0, 1.0),
                         ((0, -0.29, 0.99), 0.235, 0.95, 1.0, 0.95), ((0, 0.3, 0.3), 0.36, 0.95, 1.2, 0.75),
                         ((0, 0.12, 0.62), 0.26, 0.9, 1.1, 0.9), ((0, 0.58, 0.12), 0.24, 0.9, 1.4, 0.5)]:
    blob(mb, V(c), r, sx, sy, sz)
# The hood over the skull's crown, and drips hanging down the face and sides.
blob(mb, SKULL + V(0, 0.07, 0.11), 0.17, 1.15, 1.0, 0.7)
for c, r, sz in [((0.17, -0.4, 0.84), 0.07, 2.4), ((-0.2, -0.33, 0.7), 0.075, 2.6), ((0.08, -0.47, 0.76), 0.05, 2.2),
                 ((0.33, -0.16, 0.48), 0.08, 2.2), ((-0.36, -0.06, 0.42), 0.08, 2.0), ((-0.12, -0.5, 0.86), 0.04, 2.0)]:
    blob(mb, V(c), r, 1.0, 1.0, sz)
goo = to_mesh(mo, 'Ooze_Body', voxel=0.022, ratio=0.16, smooth_it=4)
# Flatten what's under the ground (a flat sole), and drop the sole's faces: nobody sees them.
bm = bmesh.new(); bm.from_mesh(goo.data)
for v in bm.verts:
    if v.co.z < 0.004: v.co.z = 0.004
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v.co.z < 0.006 for v in f.verts) and f.normal.z < -0.5], context='FACES')
bm.to_mesh(goo.data); bm.free()
for p in goo.data.polygons: p.use_smooth = True
# The goo's gradient: 0 at the rim, 1 at the crown (paint reads it).
ga = goo.data.attributes['grad'].data; pa = goo.data.attributes['pid'].data
for i, v in enumerate(goo.data.vertices):
    ga[i].value = min(1.0, v.co.z / 1.2); pa[i].value = GOO
print('goo triangles', tris(goo))

tree = ek.surface([goo])


def on_body(origin, d):
    loc, nrm = ek.hit(tree, V(origin), V(d))
    return loc, nrm


# ---------------------------------------------------------------- the skull
sk = Part('Ooze_Skull')
ellipsoid(sk, SKULL, (0.15, 0.17, 0.14), BONE, 'head', seg=16, rings=12, g=0.7)                      # the cranium
ellipsoid(sk, SKULL + V(0, -0.1, -0.07), (0.135, 0.1, 0.1), BONE, 'head', seg=14, rings=10, g=0.6)   # the face
for X in (1, -1):
    ellipsoid(sk, SKULL + V(0.064 * X, -0.172, -0.035), (0.042, 0.03, 0.034), SOCKET, 'head', seg=12, rings=8, g=0.0,
              rot=Quaternion((0, 1, 0), rad(-22 * X)))                                                   # eye, slanted
    ellipsoid(sk, SKULL + V(0.07 * X, -0.168, 0.012), (0.065, 0.035, 0.022), BONE, 'head', seg=10, rings=6, g=0.8,
              rot=Quaternion((0, 1, 0), rad(-18 * X)))                                                   # brow, scowling
    ellipsoid(sk, SKULL + V(0.12 * X, -0.13, -0.09), (0.04, 0.06, 0.03), BONE, 'head', seg=10, rings=6, g=0.6)      # cheek
ellipsoid(sk, SKULL + V(0, -0.188, -0.08), (0.022, 0.025, 0.035), SOCKET, 'head', seg=8, rings=6, g=0.0)           # nose
ellipsoid(sk, SKULL + V(0, -0.15, -0.165), (0.11, 0.08, 0.035), BONE, 'head', seg=12, rings=8, g=0.5)               # upper jaw
ellipsoid(sk, SKULL + V(0, -0.16, -0.26), (0.1, 0.075, 0.035), BONE, 'head', seg=12, rings=8, g=0.4)                # lower jaw
ellipsoid(sk, SKULL + V(0, -0.12, -0.215), (0.085, 0.06, 0.04), SOCKET, 'head', seg=12, rings=8, g=0.0)             # the mouth's dark
for k in range(7):                                    # teeth, fangs at the corners
    x = (k - 3) * 0.028
    long = k in (1, 5)
    top = SKULL + V(x, -0.2 + abs(x) * 0.45, -0.18)
    tongue(sk, top, V(0, -0.1, -1), 0.075 if long else 0.042, 0.016 if long else 0.013, TOOTH, 'head', sides=6, rings=4)
    if k % 2 == 0:
        bot = SKULL + V(x * 0.9, -0.2 + abs(x) * 0.45, -0.245)
        tongue(sk, bot, V(0, -0.1, 1), 0.035, 0.011, TOOTH, 'head', sides=6, rings=3)
# Two spines rising from the crown, swept back (the old world's skulls wear them like horns).
for X in (1, -1):
    tongue(sk, SKULL + V(0.06 * X, 0.04, 0.1), V(0.25 * X, 0.35, 1), 0.36, 0.045, BONE, 'head',
           bend=V(0, 1, 0), bendk=0.7, sides=7, rings=7, g0=0.4, g1=1.0)
tongue(sk, SKULL + V(0, 0.09, 0.08), V(0, 0.55, 1), 0.27, 0.04, BONE, 'head', bend=V(0, 1, 0), bendk=0.7, sides=7, rings=6, g0=0.4, g1=1.0)
skull = sk.build()

# ---------------------------------------------------------------- the spines down the back (vertebrae poking through)
sp = Part('Ooze_Spines')
for k, (z, ln, w) in enumerate([(0.86, 0.3, 0.05), (0.68, 0.3, 0.052), (0.5, 0.27, 0.05), (0.33, 0.22, 0.045), (0.19, 0.17, 0.04)]):
    loc, nrm = on_body((0, 1.5, z + 0.1), (0, -1, -0.12))
    if loc is None: continue
    d = (nrm + V(0, 0, 0.9)).normalized()
    bone = 'body2' if z > 0.78 else 'body1' if z > 0.55 else 'body0'
    tongue(sp, loc - nrm * 0.05, d, ln, w, BONE, bone, bend=V(0, 1, 0.2), bendk=0.5, sides=7, rings=6, g0=0.35, g1=1.0)
    # The knuckle of the vertebra at its root.
    ellipsoid(sp, loc + nrm * 0.005, (w * 1.6, w * 1.2, w * 1.0), BONE, bone, seg=10, rings=6, g=0.3)
spines = sp.build()

# ---------------------------------------------------------------- the eaten gear: a sword, arrows
gear = Part('Ooze_Gear')
loc, nrm = on_body((1.5, 0.2, 0.62), (-1, 0, 0))     # the sword, in the left flank, pointing out and up
d = (nrm * 0.6 + V(0, 0.45, 0.75)).normalized()
base = loc - d * 0.05
u, w = ek.frame(d)
lathe(gear, base, d, [(0.0, 0.035), (0.14, 0.03), (0.15, 0.0)], STEEL, 'body1', sides=4)                   # the blade's stub
ellipsoid(gear, base + d * 0.16, (0.15, 0.03, 0.03), BRASS, 'body1', rot=d.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), 0), seg=8, rings=6)  # guard
lathe(gear, base + d * 0.16, d, [(0, 0.022), (0.2, 0.022), (0.21, 0.0)], LEATHER, 'body1', sides=6)         # grip
ellipsoid(gear, base + d * 0.38, (0.035, 0.035, 0.035), BRASS, 'body1', seg=8, rings=6)                      # pommel
for src, dirn, bone in [((-1.5, 0.0, 0.85), (1, 0, -0.15), 'body2'), ((-1.5, 0.45, 0.42), (1, 0, 0), 'body0'),
                        ((0.9, -1.2, 0.55), (-0.6, 1, 0), 'body1')]:
    loc, nrm = on_body(src, dirn)
    if loc is None: continue
    d = (nrm + V(0, 0.4, 0.5)).normalized()
    lathe(gear, loc - d * 0.06, d, [(0, 0.012), (0.42, 0.012), (0.43, 0.0)], WOOD, bone, sides=5)
    for j in range(3):                                   # fletching: three thick vanes
        a = 2 * math.pi * j / 3
        uu, ww = ek.frame(d); out = uu * math.cos(a) + ww * math.sin(a)
        c = loc - d * 0.06 + d * 0.36
        tongue(gear, c, d * 0.35 + out, 0.06, 0.018, FLETCH, bone, sides=4, rings=3, flat=0.35)
gearo = gear.build(smooth=False)

# ---------------------------------------------------------------- bubbles
bb = Part('Ooze_Bubbles')
for k in range(10):
    if k < 6:   # on the puddle's terraces
        a = 2 * math.pi * k / 6 + 0.5
        rr = R.uniform(0.45, 0.75)
        origin = PC + V(math.cos(a) * PR[0] * rr, math.sin(a) * PR[1] * rr, 1.0); d = V(0, 0, -1)
        r = R.uniform(0.06, 0.09)
    else:       # on the mound
        a = R.uniform(0, 2 * math.pi); origin = V(math.cos(a) * 1.5, 0.05 + math.sin(a) * 1.5, R.uniform(0.25, 0.75))
        d = V(-origin.x, -origin.y + 0.05, 0); r = R.uniform(0.045, 0.065)
    loc, nrm = on_body(origin, d)
    if loc is None: continue
    bone = 'body1' if loc.z > 0.5 else 'body0' if loc.z > 0.22 else 'base'
    ellipsoid(bb, loc + nrm * r * 0.35, (r, r, r), BUBBLE, bone, seg=12, rings=8, g=0.5)
bubbles = bb.build()

# ---------------------------------------------------------------- weights for the goo
segs = {n: (V(h), V(t)) for n, (h, t) in J.items()}
body_bones = ['body0', 'body1', 'body2', 'head']
for n in ['base', 'front', 'back'] + body_bones: goo.vertex_groups.new(name=n)
for v in goo.data.vertices:
    p = v.co
    g = 1 - ss(0.05, 0.3, np.float32(p.z))                    # how much of it is puddle
    ws = {}
    if g > 0.001:   # the puddle: the lips pull its front and back
        f = float(ss(-0.15, -0.75, np.float32(p.y))); b = float(ss(0.3, 0.95, np.float32(p.y)))
        ws['front'] = g * f; ws['back'] = g * b; ws['base'] = g * (1 - f - b)
    if g < 0.999:
        raw = []
        for n in body_bones:
            a, c = segs[n]; d = ek.dist_seg(p, a, c)
            raw.append((1 / (d ** 4 + 1e-5), n))
        raw.sort(reverse=True); raw = raw[:2]; tot = sum(x for x, _ in raw)
        for x, n in raw: ws[n] = ws.get(n, 0) + (1 - g) * x / tot
    for n, x in ws.items():
        if x > 0.005: goo.vertex_groups[n].add([v.index], float(x), 'REPLACE')

parts = [goo, skull, spines, gearo, bubbles]
print('triangles', {o.name: tris(o) for o in parts}, sum(tris(o) for o in parts))

# ---------------------------------------------------------------- paint
maps = bake(parts, ao=True, ao_samples=48)
pid, grad, pos, nrm, ao = maps['pid'], maps['grad'], maps['pos'], maps['nrm'], maps['ao']
H, W = pid.shape
streak = fbm(pos * np.array([1.0, 1.0, 0.3], np.float32), 3.0, 3, seed=3)
mott = fbm(pos, 5.0, 3, seed=5)
rr = np.hypot(pos[..., 0] / PR[0], (pos[..., 1] - PC.y) / PR[1])


def paint(P):
    """P: the palette: goo (light, mid, dark, shine), bubble tint."""
    col = np.zeros((H, W, 3), np.float32)
    # Goo: dark low and in the creases, mid on the body, light on the top; bands of shine, the hand-painted way.
    up = np.clip(nrm[..., 2], -1, 1)
    t = np.clip(0.25 + 0.5 * grad + 0.3 * up + 0.25 * (mott - 0.5), 0, 1)
    g = mix(P['dark'], P['mid'], ss(0.1, 0.55, t)[..., None])
    g = mix(g, P['light'], ss(0.55, 0.95, t)[..., None])
    # Vertical drip streaks on the mound and concentric ripple rings on the puddle.
    drip = ss(0.8, 0.95, np.abs(np.sin(np.arctan2(pos[..., 1], pos[..., 0]) * 6 + streak * 14 + pos[..., 2] * 3))) * ss(0.35, 0.6, mott)
    ring = ss(0.7, 0.92, np.abs(np.sin(rr * 19 + streak * 5)))
    body = ss(0.12, 0.3, pos[..., 2])
    band = drip * body * 0.45 + ring * (1 - body) * 0.5
    k = P.get('sheen', 1.0)
    g = mix(g, P['light'], np.clip(band * 0.8 * k, 0, 1)[..., None])
    # Gloss: bright highlight streaks where the surface faces the sky and the viewer's side.
    sh = ss(0.5, 0.9, (up * 0.7 + nrm[..., 1] * -0.25 + nrm[..., 0] * 0.2)) * ss(0.45, 0.75, streak + 0.25 * mott)
    g = mix(g, P['shine'], np.clip(sh * 0.85 * k, 0, 1)[..., None])
    if k > 1:   # (the tar's: thin silver bands round the mound as well, the old world's black oozes' look)
        silver = ss(0.86, 0.97, np.abs(np.sin(pos[..., 2] * 11 + streak * 8))) * ss(0.4, 0.65, mott) * body
        g = mix(g, P['shine'], (silver * 0.7)[..., None])
    rimdark = ss(0.12, 0.0, pos[..., 2]) * ss(0.7, 1.0, rr) * 0.25     # the thin edge a little darker
    g = g * (1 - rimdark[..., None])
    col[:] = g
    m = pid == BUBBLE
    side = 1 - np.abs(up)
    bub = mix(P['mid'], P['light'], ss(0.3, 0.8, side)[..., None])            # a bright rim round a deeper middle
    bub = mix(bub, rgb(255, 255, 255), ss(0.86, 0.95, up * 0.8 + nrm[..., 0] * 0.3 - nrm[..., 1] * 0.2)[..., None])  # the glint
    col[m] = bub[m]
    # Bone: yellowed ivory, darker at the roots, brown in the cracks.
    m = (pid == BONE) | (pid == TOOTH)
    bone = mix(rgb(118, 92, 52), rgb(236, 220, 172), ss(0.2, 0.95, grad * 0.6 + 0.35 + 0.25 * up + 0.2 * (mott - 0.5))[..., None])
    bone = mix(bone, rgb(250, 244, 214), (pid == TOOTH)[..., None] * 0.6)
    bone = mix(bone, P['mid'], (0.22 + 0.3 * ss(0.5, 0.1, grad))[..., None])   # stained by the goo it's sunk in
    col[m] = bone[m]
    col[pid == SOCKET] = mix(P['dark'], rgb(12, 8, 6), 0.7)
    m = pid == STEEL; col[m] = mix(rgb(96, 104, 112), rgb(205, 214, 222), ss(-0.3, 0.8, up)[..., None])[m]
    m = pid == BRASS; col[m] = mix(rgb(120, 78, 26), rgb(232, 182, 76), ss(-0.4, 0.8, up)[..., None])[m]
    col[pid == LEATHER] = rgb(78, 44, 24)
    col[pid == WOOD] = rgb(128, 88, 46)
    m = pid == FLETCH; col[m] = mix(rgb(160, 28, 22), rgb(238, 230, 210), (grad > 0.5)[..., None])[m]
    # Occlusion, a soft paint (no hard black).
    col *= (0.55 + 0.45 * ao)[..., None]
    return col


PALS = {
    'ooze': dict(dark=rgb(22, 78, 14), mid=rgb(86, 186, 34), light=rgb(168, 236, 70), shine=rgb(236, 255, 168)),       # Bog Ooze
    'ooze-tar': dict(dark=rgb(8, 9, 10), mid=rgb(30, 32, 32), light=rgb(110, 114, 108), shine=rgb(232, 236, 222), sheen=1.5),      # Tar Ooze
    'ooze-variant-a': dict(dark=rgb(70, 8, 4), mid=rgb(170, 34, 16), light=rgb(232, 96, 34), shine=rgb(255, 200, 110)),  # crimson
    'ooze-variant-b': dict(dark=rgb(30, 16, 70), mid=rgb(90, 62, 168), light=rgb(150, 128, 232), shine=rgb(220, 210, 255)),  # violet
}
for name, P in PALS.items():
    save_tex(paint(P), f'{OUT}/{name}_texture.png')

# Materials: the goo and its bubbles wet and glossy; bone and gear matte. Both on the one atlas.
mats = materials('ooze', parts, f'{OUT}/ooze_texture.png', {'': ([BONE, SOCKET, STEEL, BRASS, LEATHER, WOOD, FLETCH, TOOTH], 0, None), '_goo': ([GOO, BUBBLE], 0, None)})
for m in mats:
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    if m.name.endswith('_goo'):
        b.inputs['Roughness'].default_value = 0.3; b.inputs['Specular IOR Level'].default_value = 0.5
ek.strip_attrs(parts)
body = ek.join(parts, 'Ooze')

# ---------------------------------------------------------------- clips
poser = Poser(rig)
X_, Y_, Z_ = (1, 0, 0), (0, 1, 0), (0, 0, 1)   # (rotation about +X leans the body forward, toward -Y)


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


def idle(t):
    a = TAU * t
    return dict(body0=([(X_, 2 * S(a))], None, (1 + 0.05 * S(a), 1 - 0.035 * S(a))),
                body1=([(Y_, 4 * S(a + 0.8)), (X_, 2 * S(a + 0.5))], None, None),
                body2=([(Y_, 4 * S(a + 1.6)), (X_, 4 * S(a + 1.2))], None, None),
                head=([(Y_, 5 * S(a + 2.4)), (X_, -4 * S(a + 1.8))], None, None),
                front=([], (0, -0.03 * S(a), 0), None), back=([], (0, 0.02 * S(a + 1), 0), None))


def walk(t):
    a = TAU * t
    return dict(body0=([(X_, 7 + 6 * S(a))], None, (1 + 0.09 * S(a - 0.6), 1 - 0.06 * S(a - 0.6))),
                body1=([(X_, 4 * S(a - 0.7)), (Y_, 3 * S(a / 2 * 2 + 0.3))], None, None),
                body2=([(X_, 5 * S(a - 1.4))], None, None),
                head=([(X_, -6 * S(a - 2.0))], None, None),
                front=([], (0, -0.12 * S(a), 0), (1 + 0.1 * S(a), 1)), back=([], (0, -0.08 * S(a + 2.2), 0), None))


def slam(t):
    # Rears back (0 to 0.38), slams forward and down (impact at 0.45), holds, then oozes back up.
    back = sm(t / 0.38) * (1 - sm((t - 0.38) / 0.07))
    hit = sm((t - 0.38) / 0.07) * (1 - sm((t - 0.6) / 0.4))
    return dict(body0=([(X_, -12 * back + 16 * hit)], None, (1 + 0.12 * back - 0.12 * hit, 1 - 0.06 * back + 0.12 * hit)),
                body1=([(X_, -10 * back + 16 * hit)], None, None),
                body2=([(X_, -8 * back + 12 * hit)], None, None),
                head=([(X_, -18 * back + 10 * hit)], None, None),
                front=([], (0, 0.05 * back - 0.2 * hit, 0), (1 + 0.25 * hit, 1 + 0.1 * hit)),
                back=([], (0, 0.04 * back, 0), None))


def hit(t):
    k = math.exp(-5 * t) * S(t * TAU * 1.5)
    return dict(body0=([(X_, -10 * k)], None, (1 - 0.1 * k, 1 + 0.08 * k)), body1=([(X_, -8 * k)], None, None),
                body2=([(X_, -6 * k), (Y_, 5 * k)], None, None), head=([(X_, -10 * k)], None, None))


def death(t):
    # A shudder, then the mound slumps into its puddle, the skull rolling forward.
    sh = S(t * TAU * 5) * (1 - sm(t / 0.3)) * 4
    c = sm((t - 0.2) / 0.7)
    return dict(base=([], None, (1, 1 + 0.25 * c)),
                body0=([(Y_, sh), (X_, 8 * c)], None, (1 - 0.6 * c, 1 + 0.3 * c)),
                body1=([(X_, 10 * c)], None, (1 - 0.3 * c, 1)), body2=([(X_, 8 * c)], None, None),
                head=([(X_, -24 * c), (Y_, 14 * c)], None, None),
                front=([], (0, -0.2 * c, 0), (1 + 0.3 * c, 1)), back=([], (0, 0.12 * c, 0), None))


for nm, fr, fn in [('Idle', 40, idle), ('Walk', 24, walk), ('Slam', 30, slam), ('Hit', 12, hit), ('Death', 30, death)]:
    key(nm, fr, fn)
rig.animation_data.action = bpy.data.actions['Idle']
for pb in rig.pose.bones:
    pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)

# ---------------------------------------------------------------- export
ek.export([body], 'ooze')
