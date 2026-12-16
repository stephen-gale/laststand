# The crater (Steve, 2026-12-15: an Un'Goro-type zone split off the jungle): its scenery and landmarks, original
# designs in the landmarks' hand-painted vertex colours (propkit.py).
#   - lm_tree_fern, lm_fern_low: giant tree ferns (a shaggy trunk under a crown of arching fronds) and ground ferns
#   - lm_shards_a, lm_shards_b: clusters of glowing crystal shards (red and gold; blue and green)
#   - lm_steam_vent: a cracked mound of rock breathing a column of steam
#   - lm_fire_plume: the Fire Plume, a volcano on the crater floor, lava welling in its mouth and running down its sides
#   - lm_crystal_pylon: an old carved stone pylon on a round dais, a great crystal held glowing at its top
#
#   python scripts/blender/lm_crater.py <out dir> [names...]
import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from propkit import Kit, Paint
from mathutils import Vector, noise
import bmesh

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = ARGS[0]

TRUNK = Paint('#3a2a1c', top='#5a4430', dark=0.55, blotch=0.45, var='#4a3a20', freq=2.4)
FROND = Paint('#3a6e1e', top='#6aa030', dark=0.45, blotch=0.35, var='#5a8a1a', freq=1.6, smooth=True)
FROND_D = Paint('#2a5a1a', top='#4e8a26', dark=0.45, blotch=0.35, var='#3e6a14', freq=1.6, smooth=True)
FROND_Y = Paint('#5a7a1e', top='#9ab83a', dark=0.45, blotch=0.35, var='#7a8a20', freq=1.6, smooth=True)
SOIL = Paint('#5a3a26', top='#7a5032', dark=0.55, blotch=0.4, var='#6a4428')
ROCK = Paint('#4a3a34', top='#6e5a4e', dark=0.5, blotch=0.4, var='#3e3a3a', freq=0.9)
ROCK_D = Paint('#2a2220', top='#4a3a34', dark=0.55, blotch=0.4, var='#3a2a26', freq=1.1)
CRUST = Paint('#1e1614', top='#3a2a24', dark=0.6, blotch=0.5, var='#2a1a14', freq=1.6)
LAVA = Paint('#ffb040', dark=1.0, glow=('#ff7a20', 2.4))
LAVA_D = Paint('#ff7a20', dark=1.0, glow=('#ff4a10', 1.8))
STEAM = Paint('#d8dcd8', top='#f4f6f4', dark=0.85, blotch=0.15, smooth=True)
STONE = Paint('#8a8270', top='#b0a890', dark=0.45, blotch=0.35, var='#7a8068', freq=0.8)
STONE_D = Paint('#5e5848', top='#7e7862', dark=0.45, blotch=0.35, var='#566050', freq=0.8)
MOSS = Paint('#4a6a2a', top='#6a8a34', dark=0.55, blotch=0.4, smooth=True)
GEMS = {
    'red': Paint('#ff6a50', dark=0.9, glow=('#ff3a30', 1.4), smooth=True),
    'gold': Paint('#ffd060', dark=0.9, glow=('#ffb020', 1.4), smooth=True),
    'blue': Paint('#70b8ff', dark=0.9, glow=('#3a8aff', 1.4), smooth=True),
    'green': Paint('#80ff90', dark=0.9, glow=('#30d060', 1.4), smooth=True),
}

def at(a, d, z=0.0): return (math.cos(a) * d, math.sin(a) * d, z)

def frond(k, base, yaw, length, lift, droop, paint, leaflets=9):
    """One arching fern frond from `base`: a stem rising out at `lift`, curving down `droop` by its tip, flat leaflets
    either side (longest a third of the way out), a little curl at the end."""
    ca, sa = math.cos(yaw), math.sin(yaw)
    pts = []
    for i in range(7):
        t = i / 6
        r = length * t
        h = length * (lift * t - droop * t * t)
        pts.append(Vector((base[0] + ca * r, base[1] + sa * r, base[2] + h)))
    k.tube(pts, [0.06, 0.055, 0.05, 0.04, 0.03, 0.02, 0.01], paint, n=4)
    side = Vector((-sa, ca, 0))
    for j in range(1, leaflets + 1):
        t = j / (leaflets + 1)
        f = t * 6; i = min(5, int(f)); u = f - i
        p = pts[i].lerp(pts[i + 1], u)
        d = (pts[i + 1] - pts[i]).normalized()
        w = length * 0.22 * math.sin(math.pi * (0.15 + 0.85 * t)) * (1.15 - t * 0.5)
        for s in (-1, 1):
            tip = p + side * s * w + d * w * 0.45 + Vector((0, 0, -w * 0.25))
            mid = p.lerp(tip, 0.5) + Vector((0, 0, w * 0.08))
            k.tube([p, mid, tip], [w * 0.16, w * 0.13, 0.01], paint, n=3, flat=(1, 0.18))

def tree_fern():
    """A giant tree fern, 4.5 m: a leaning shaggy trunk, the stubs of old fronds up it, a crown of arching fronds."""
    k = Kit('lm_tree_fern', seed=601)
    trunk = [Vector((0, 0, -0.2)), Vector((0.05, 0, 1.2)), Vector((0.18, 0.05, 2.4)), Vector((0.32, 0.08, 3.4)), Vector((0.4, 0.1, 3.9))]
    k.tube(trunk, [0.42, 0.34, 0.3, 0.3, 0.36], TRUNK, n=8)
    for i in range(14):
        z = 0.5 + i * 0.24; a = i * 2.4
        p = Vector((0.03 * z, 0, z))
        k.tube([p + Vector(at(a, 0.25)), p + Vector(at(a, 0.48, 0.22))], [0.1, 0.03], TRUNK, n=4)
    top = trunk[-1]
    for i in range(11):
        yaw = i / 11 * math.tau + k.r.uniform(-0.2, 0.2)
        frond(k, top, yaw, k.r.uniform(2.6, 3.3), k.r.uniform(0.55, 0.85), k.r.uniform(0.9, 1.25), [FROND, FROND_D, FROND_Y][i % 3], leaflets=7)
    for i in range(4):  # (young fronds still curled, standing up out of the crown)
        yaw = i / 4 * math.tau + 0.4
        base = top + Vector((0, 0, 0.1))
        tip = base + Vector((math.cos(yaw) * 0.35, math.sin(yaw) * 0.35, 1.1))
        k.tube([base, base.lerp(tip, 0.5) + Vector((0, 0, 0.1)), tip], [0.05, 0.04, 0.03], FROND_Y, n=4)
        k.ball(0.12, tip, paint=FROND_Y, sub=1)
    k.ball(0.55, (0, 0, -0.05), scale=(1.5, 1.5, 0.35), paint=SOIL, sub=2)
    k.export(OUT)

def fern_low():
    """A ground fern, about knee to waist high: a rosette of arching fronds out of a mossy hummock."""
    k = Kit('lm_fern_low', seed=602)
    k.ball(0.35, (0, 0, -0.05), scale=(1.4, 1.4, 0.5), paint=MOSS, sub=2)
    for i in range(9):
        yaw = i / 9 * math.tau + k.r.uniform(-0.25, 0.25)
        frond(k, (0, 0, 0.1), yaw, k.r.uniform(1.0, 1.4), k.r.uniform(2.2, 2.8), k.r.uniform(2.0, 2.6), [FROND, FROND_D, FROND_Y][i % 3], leaflets=6)
    k.export(OUT)

def shard(k, base, yaw, tilt, length, r, paint):
    """A crystal: a six-sided prism with a pointed tip, standing out of the ground at a tilt."""
    d = Vector((math.cos(yaw) * math.sin(math.radians(tilt)), math.sin(yaw) * math.sin(math.radians(tilt)), math.cos(math.radians(tilt))))
    b = Vector(base) - d * 0.3
    k.tube([b, b + d * length * 0.78, b + d * length], [r, r * 0.92, 0.0], paint, n=6)

def shards(name, cols, seed):
    """A cluster of glowing crystal shards in two colours, one tall in the middle, smaller ones leaning out round it,
    their foot in a heap of dark rock."""
    k = Kit(name, seed=seed)
    k.rock(0.8, (0, 0, 0), scale=(1.3, 1.1, 0.55), paint=ROCK_D)
    shard(k, (0, 0, 0.2), 0, 6, 2.6, 0.32, GEMS[cols[0]])
    for i in range(7):
        a = i / 7 * math.tau + k.r.uniform(-0.3, 0.3)
        shard(k, at(a, 0.45 + k.r.random() * 0.35, 0.1), a, 22 + k.r.random() * 30, 0.8 + k.r.random() * 1.1, 0.12 + k.r.random() * 0.12, GEMS[cols[i % 2]])
    for i in range(4):
        a = k.r.random() * math.tau
        k.rock(0.25 + k.r.random() * 0.2, at(a, 1.1 + k.r.random() * 0.4), paint=ROCK, sub=1)
    k.export(OUT)

def steam_vent():
    """A steam vent: a low cracked cone of dark rock, a hot glow down its throat, steam rising out of it in a column
    of soft puffs that widens and drifts as it climbs."""
    k = Kit('lm_steam_vent', seed=603)
    k.cyl(1.5, 0.55, 0.9, (0, 0, -0.1), n=12, paint=ROCK, jitter=0.12, rings=3)
    k.disc(0.5, (0, 0, 0.78), n=10, paint=LAVA_D)
    for i in range(5):
        a = k.r.random() * math.tau
        k.rock(0.3 + k.r.random() * 0.25, at(a, 1.4 + k.r.random() * 0.4), paint=ROCK_D, sub=1)
    z, x = 1.0, 0.0
    for i in range(4):
        r = 0.3 + i * 0.12
        k.ball(r, (x, 0, z), scale=(1, 1, 0.8), paint=STEAM, sub=2)
        if i % 2: k.ball(r * 0.7, (x + r * 0.6, r * 0.3, z - r * 0.2), paint=STEAM, sub=1)
        z += r * 1.05; x += 0.08 * i
    k.export(OUT)

def fire_plume():
    """The Fire Plume: a volcano rising out of the crater floor, 18 m across and 8 m high, its slopes black crust and
    red-brown rock, its mouth brimming with lava that spills down its sides in glowing runnels into pools at its
    foot, cooling boulders and obsidian scattered round it, a smoke plume above."""
    k = Kit('lm_fire_plume', seed=604)
    # (Its body: a jagged cone in rings, the mouth a ragged rim round a bowl of lava.)
    bm = bmesh.new()
    n, rows, R, H, mouth = 28, 9, 9.0, 8.0, 2.4
    o = Vector((3.1, 7.7, 1.3))
    grid = []
    for j in range(rows + 1):
        t = j / rows
        r = R + (mouth - R) * (t ** 0.75)
        h = H * (1 - (1 - t) ** 1.6)
        row = []
        for i in range(n):
            a = i / n * math.tau
            p = Vector((math.cos(a) * r, math.sin(a) * r, h))
            w = noise.noise(p * 0.32 + o) * (1.1 - 0.5 * t) + noise.noise(p * 0.9 + o) * 0.35
            p.x += math.cos(a) * w; p.y += math.sin(a) * w; p.z += w * 0.35 * (0.3 + t)
            row.append(bm.verts.new(p))
        grid.append(row)
    for a, b in zip(grid, grid[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bowl = [bm.verts.new((v.co.x * 0.7, v.co.y * 0.7, H - 0.9)) for v in grid[-1]]
    for i in range(n): bm.faces.new((grid[-1][i], grid[-1][(i + 1) % n], bowl[(i + 1) % n], bowl[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    k._add(bm, ROCK)
    k.disc(1.75, (0, 0, H - 0.7), n=16, paint=LAVA)
    # (The black crust streaked down its upper slopes.)
    for i in range(9):
        a = i / 9 * math.tau + 0.3
        pts = [Vector(at(a, mouth + 0.2 + s * (R - mouth) * 0.55, H * (1 - (s * 0.55) ** 1.1) + 0.12)) for s in (0, 0.25, 0.5, 0.75, 1.0)]
        k.tube(pts, [0.7, 0.85, 0.8, 0.6, 0.3], CRUST, n=5, flat=(1, 0.25))
    # (Lava runnels down three sides, each ending in a glowing pool on the floor.)
    for a in (0.5, 2.6, 4.4):
        pts = []
        for s in range(8):
            t = s / 7
            r = mouth + (R + 0.6 - mouth) * t
            h = H * (1 - (1 - (1 - t) * 1.0) ** 1.6) if False else H * (1 - t ** 0.85) * 0.98
            aa = a + 0.15 * math.sin(t * 5 + a)
            pts.append(Vector(at(aa, r, max(0.08, h + 0.2))))
        k.tube(pts, [0.35, 0.42, 0.45, 0.5, 0.5, 0.55, 0.6, 0.5], LAVA, n=5, flat=(1, 0.2))
        foot = pts[-1]
        k.ball(1.4, (foot.x * 1.08, foot.y * 1.08, 0.0), scale=(1.4, 1.1, 0.08), paint=LAVA_D, sub=2)
        k.cyl(1.9, 1.6, 0.18, (foot.x * 1.08, foot.y * 1.08, -0.08), n=12, paint=CRUST, jitter=0.15)
    # (Cooling boulders and obsidian round its foot.)
    for i in range(16):
        a = k.r.random() * math.tau; d = R + 0.4 + k.r.random() * 1.8
        k.rock(0.4 + k.r.random() * 0.6, at(a, d), paint=ROCK_D if i % 3 else CRUST, sub=1)
    k.export(OUT)

def crystal_pylon():
    """A crystal pylon: a tall four-sided column of old carved stone on a round stepped dais, worn and mossy, its top
    a cradle of four claws holding a great glowing crystal; small crystals grown up round its foot."""
    k = Kit('lm_crystal_pylon', seed=605)
    k.cyl(3.6, 3.4, 0.35, (0, 0, -0.1), n=16, paint=STONE_D, jitter=0.05)
    k.cyl(2.7, 2.5, 0.35, (0, 0, 0.25), n=16, paint=STONE, jitter=0.04)
    k.box((1.5, 1.5, 0.6), (0, 0, 0.6), paint=STONE_D, bevel=0.06)
    k.box((1.15, 1.15, 4.6), (0, 0, 1.2), paint=STONE, taper=0.72, bevel=0.05)
    for z in (2.0, 3.4, 4.6):  # (carved bands)
        w = 1.15 - (z - 1.2) / 4.6 * 0.32
        k.box((w + 0.16, w + 0.16, 0.22), (0, 0, z), paint=STONE_D, bevel=0.03)
    for i in range(4):  # (runes down each face, faintly lit)
        a = i * math.pi / 2
        for z in (2.5, 3.0, 3.9):
            w = (1.15 - (z - 1.2) / 4.6 * 0.32) / 2 + 0.03
            k.box((0.22, 0.04, 0.26), (math.cos(a) * w, math.sin(a) * w, z), rot=(0, 0, math.degrees(a) + 90), paint=Paint('#a0ffd0', dark=1.0, glow=('#60e0a0', 1.2)))
    top = 5.8
    k.box((1.0, 1.0, 0.3), (0, 0, top), paint=STONE_D, bevel=0.05)
    for i in range(4):  # (the claws cradling the crystal)
        a = i * math.pi / 2 + math.pi / 4
        k.tube([at(a, 0.42, top + 0.25), at(a, 0.75, top + 0.9), at(a, 0.6, top + 1.6), at(a, 0.3, top + 2.0)], [0.16, 0.14, 0.1, 0.04], STONE, n=5)
    k.ball(0.62, (0, 0, top + 1.25), scale=(0.8, 0.8, 1.45), paint=GEMS['green'], sub=1)
    k.ball(0.9, (0, 0, top + 1.25), scale=(0.8, 0.8, 1.2), paint=Paint('#a0ffc0', dark=1.0, glow=('#40ff90', 0.6), smooth=True), sub=1)
    for i in range(6):
        a = i / 6 * math.tau + 0.5
        shard(k, at(a, 2.9 + k.r.random() * 0.5, 0.05), a, 25 + k.r.random() * 20, 0.6 + k.r.random() * 0.8, 0.12 + k.r.random() * 0.08, GEMS[['green', 'blue', 'gold'][i % 3]])
    for i in range(5):  # (moss on the dais, rubble)
        a = k.r.random() * math.tau
        k.ball(0.45, at(a, 2.2, 0.55), scale=(1.4, 1.0, 0.3), paint=MOSS, sub=1)
        k.rock(0.3, at(a + 1.2, 3.8), paint=STONE_D, sub=1)
    k.export(OUT)

BUILD = {'lm_tree_fern': tree_fern, 'lm_fern_low': fern_low, 'lm_shards_a': lambda: shards('lm_shards_a', ['red', 'gold'], 606),
         'lm_shards_b': lambda: shards('lm_shards_b', ['blue', 'green'], 607), 'lm_steam_vent': steam_vent, 'lm_fire_plume': fire_plume, 'lm_crystal_pylon': crystal_pylon}
for name in (ARGS[1:] or BUILD):
    BUILD[name]()
