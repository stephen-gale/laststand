# The gear's weapons and shields, each after one of World of Warcraft Classic's best-remembered weapons (our own names
# and models; docs/mechanics.md, Weapon looks): a sword, axe, mace, dagger, two-handed sword, axe and mace, polearm,
# staff, wand and bow for each class of gear (Iron … Champion's: brackets 1-5), a shield for each, and the classes'
# own epics. Hand-slot frame, as Fantasy Weapons' models: the grip at the origin, the weapon up +Z (glTF +Y), its
# flat across X; a bow's limbs along X curving back (+Y, glTF -Z) to the string; a shield's face toward -Y.
#
#   python scripts/blender/weapons.py <out dir> [name ...]
#
# Writes <out dir>/gw_<name>.glb (props, built into public/models/props by build-models' `gw` step) and gw_<name>.png
# (a render, when RENDER=1).
import bpy, bmesh, math, os, sys
from mathutils import Vector as V, Matrix

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
OUT = args[0]
ONLY = set(args[1:])

# ── Colours ───────────────────────────────────────────────────────────────────────────────────────────────────────────
# name: (colour, metallic, roughness, glow)
COL = {
    'steel': (0xb8bec8, 0.7, 0.35, 0), 'darksteel': (0x4a4e58, 0.7, 0.4, 0), 'iron': (0x7a7c82, 0.6, 0.5, 0),
    'gold': (0xe0b04a, 0.8, 0.3, 0), 'bronze': (0xb07a3a, 0.7, 0.4, 0), 'silver': (0xdce2ec, 0.8, 0.25, 0),
    'black': (0x1e1c22, 0.5, 0.45, 0), 'red': (0xa82020, 0.1, 0.6, 0), 'crimson': (0x7a1018, 0.1, 0.6, 0),
    'leather': (0x6a4428, 0.0, 0.85, 0), 'darkleather': (0x3a2618, 0.0, 0.85, 0), 'wood': (0x8a5e34, 0.0, 0.8, 0),
    'darkwood': (0x4a3020, 0.0, 0.8, 0), 'ash': (0xc8a878, 0.0, 0.8, 0), 'bone': (0xe6dcc0, 0.0, 0.7, 0),
    'tan': (0xc8a46a, 0.1, 0.7, 0), 'blue': (0x2a4ab0, 0.2, 0.5, 0), 'white': (0xeeeae0, 0.2, 0.5, 0),
    'violet': (0x5a2a8a, 0.1, 0.6, 0), 'green': (0x3a7a2a, 0.1, 0.6, 0), 'obsidian': (0x2a1e28, 0.4, 0.3, 0),
    'copper': (0xc0703a, 0.8, 0.35, 0), 'stone': (0x8a8680, 0.0, 0.9, 0), 'teal': (0x2a8a88, 0.2, 0.5, 0),
    'glow_blue': (0x6ad8ff, 0.0, 0.4, 1.5), 'glow_green': (0x6aff5a, 0.0, 0.4, 1.2), 'glow_red': (0xff3a2a, 0.0, 0.4, 1.2),
    'glow_fire': (0xff8a2a, 0.0, 0.4, 1.6), 'glow_violet': (0xc07aff, 0.0, 0.4, 1.3), 'glow_gold': (0xffe08a, 0.0, 0.4, 1.2),
    'glow_frost': (0xbaf0ff, 0.0, 0.3, 1.0), 'crystal': (0x9ad8ff, 0.2, 0.15, 0.4),
}
MATS = {}
def mat(name):
    if name in MATS: return MATS[name]
    c, metal, rough, glow = COL[name]
    m = bpy.data.materials.new(name + ('_glow' if glow else ''))
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    rgb = (((c >> 16) & 255) / 255, ((c >> 8) & 255) / 255, (c & 255) / 255, 1)
    b.inputs['Base Color'].default_value = rgb
    b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    if glow: b.inputs['Emission Color'].default_value = rgb; b.inputs['Emission Strength'].default_value = glow
    MATS[name] = m
    return m


# ── Shape builders: each adds faces to the current weapon, in one material ────────────────────────────────────────────
class W:
    def __init__(self): self.parts = {}
    def add(self, colour, verts, faces):
        bm = self.parts.setdefault(colour, bmesh.new())
        vs = [bm.verts.new(v) for v in verts]
        for f in faces:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass

    def loft(self, colour, rings, cap0=True, cap1=True):
        """Rings of equal length (lists of points), joined in order."""
        n = len(rings[0]); verts = [p for r in rings for p in r]; faces = []
        for i in range(len(rings) - 1):
            for k in range(n):
                k2 = (k + 1) % n
                faces.append((i * n + k, i * n + k2, (i + 1) * n + k2, (i + 1) * n + k))
        if cap0: faces.append(tuple(reversed(range(n))))
        if cap1: faces.append(tuple((len(rings) - 1) * n + k for k in range(n)))
        self.add(colour, verts, faces)

    def blade(self, colour, prof, thick=0.035, edge=0.004, bend=None, ridge=True, serr=0, edge_col=None):
        """A blade up Z: prof = [(z, left half-width, right half-width)] (a width 0 is a point); flattened diamond
        section (ridge down the middle). bend(z) -> x offset curves it. serr notches the right edge every serr."""
        rings = []
        for j, (z, wl, wr) in enumerate(prof):
            x0 = bend(z) if bend else 0.0
            if serr and 0 < j < len(prof) - 1 and j % 2: wr *= 0.78
            t = thick if (wl + wr) > 0.01 else edge
            rings.append([V((x0 + wr, 0, z)), V((x0 + (wr - wl) * 0.5, -t, z)) if ridge else V((x0 + wr * 0.5, -t, z)),
                          V((x0 - wl, 0, z)), V((x0 + (wr - wl) * 0.5, t, z)) if ridge else V((x0 + wr * 0.5, t, z))])
        self.loft(colour, rings)

    def tube(self, colour, pts, radii, sides=8, squash=1.0):
        pts = [V(p) for p in pts]; rings = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = V((0, 1, 0)) if abs(d.y) < 0.9 else V((1, 0, 0))
            u = d.cross(a).normalized(); w = d.cross(u).normalized()
            r = max(radii[i], 0.0005)
            rings.append([p + (u * math.cos(2 * math.pi * k / sides) * squash + w * math.sin(2 * math.pi * k / sides)) * r for k in range(sides)])
        self.loft(colour, rings)

    def ball(self, colour, c, r, sides=8, rings=5):
        c = V(c); r = (r, r, r) if isinstance(r, (int, float)) else r
        rs = []
        for i in range(1, rings):
            t = math.pi * i / rings
            rs.append([c + V((math.sin(t) * math.cos(2 * math.pi * k / sides) * r[0], math.sin(t) * math.sin(2 * math.pi * k / sides) * r[1], math.cos(t) * r[2])) for k in range(sides)])
        verts = [c + V((0, 0, r[2]))] + [p for ring in rs for p in ring] + [c - V((0, 0, r[2]))]
        faces = []
        for k in range(sides): faces.append((0, 1 + (k + 1) % sides, 1 + k))
        for i in range(len(rs) - 1):
            for k in range(sides):
                k2 = (k + 1) % sides; a = 1 + i * sides
                faces.append((a + k, a + k2, a + sides + k2, a + sides + k))
        last = len(verts) - 1; a = 1 + (len(rs) - 1) * sides
        for k in range(sides): faces.append((last, a + k, a + (k + 1) % sides))
        self.add(colour, verts, faces)

    def slab(self, colour, outline, y0, y1, bevel=0.0):
        """A flat outline (x, z) extruded across Y from y0 to y1; bevel shrinks the faces (a chamfered edge)."""
        c = sum((V((x, 0, z)) for x, z in outline), V()) / len(outline)
        def ring(y, s): return [V((c.x + (x - c.x) * s, y, c.z + (z - c.z) * s)) for x, z in outline]
        if bevel:
            ym = (y0 + y1) / 2
            self.loft(colour, [ring(y0, 1 - bevel), ring(ym, 1.0), ring(y1, 1 - bevel)])
        else:
            self.loft(colour, [ring(y0, 1.0), ring(y1, 1.0)])

    def box(self, colour, c, h, rot=None):
        c = V(c); R = rot or Matrix.Identity(3)
        corners = [c + R @ V((sx * h[0], sy * h[1], sz * h[2])) for sz in (-1, 1) for sy in (-1, 1) for sx in (-1, 1)]
        self.add(colour, corners, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])

    def spike(self, colour, at, d, length, r, sides=5):
        at = V(at); d = V(d).normalized()
        self.tube(colour, [at, at + d * length], [r, 0.0], sides=sides)

    def ring(self, colour, c, r, h, sides=12, axis='z'):
        c = V(c)
        def pt(k, dz, rr):
            a = 2 * math.pi * k / sides
            if axis == 'z': return c + V((math.cos(a) * rr, math.sin(a) * rr, dz))
            return c + V((math.cos(a) * rr, dz, math.sin(a) * rr))
        rings = [[pt(k, -h / 2, r) for k in range(sides)], [pt(k, -h / 2, r * 1.08) for k in range(sides)],
                 [pt(k, h / 2, r * 1.08) for k in range(sides)], [pt(k, h / 2, r) for k in range(sides)]]
        self.loft(colour, rings, cap0=False, cap1=False)

    def build(self, name):
        objs = []
        for colour, bm in self.parts.items():
            me = bpy.data.meshes.new(f'{name}_{colour}')
            bm.normal_update(); bm.to_mesh(me); bm.free()
            me.materials.append(mat(colour))
            o = bpy.data.objects.new(f'{name}_{colour}', me); bpy.context.scene.collection.objects.link(o)
            objs.append(o)
        return objs


# ── Weapon kinds ──────────────────────────────────────────────────────────────────────────────────────────────────────
def grip(w, colour, z0, z1, r=0.035, pommel=None, prad=0.055, wrap=None):
    w.tube(colour, [(0, 0, z0), (0, 0, z1)], [r, r], sides=8)
    if wrap:
        for k in range(int((z1 - z0) / 0.07)): w.ring(wrap, (0, 0, z0 + 0.04 + k * 0.07), r * 1.02, 0.018, sides=8)
    if pommel: w.ball(pommel, (0, 0, z0 - prad * 0.6), prad, sides=8, rings=4)

def crossguard(w, colour, z, half, h=0.04, d=0.05, sweep=0.0, tips=None):
    pts = [(-half, 0, z + sweep), (-half * 0.5, 0, z), (0, 0, z), (half * 0.5, 0, z), (half, 0, z + sweep)]
    w.tube(colour, pts, [h * 0.7, h, h * 1.2, h, h * 0.7], sides=6, squash=d / h)
    if tips:
        for sx in (1, -1): w.ball(tips, (half * sx, 0, z + sweep), h * 1.1, sides=6, rings=4)

def gem(w, colour, c, r):
    w.ball(colour, c, (r, r * 0.6, r * 1.2), sides=6, rings=4)


def haft(w, colour, z0, z1, r=0.035, butt=None):
    w.tube(colour, [(0, 0, z0), (0, 0, z1)], [r, r * 0.9], sides=8)
    if butt: w.ball(butt, (0, 0, z0), r * 1.5, sides=6, rings=4)


def axehead(w, colour, z, reach, top, bottom, back=0.06, beard=0.0, double=False, edge=None, t=0.05):
    """An axe's head on the haft at z: the blade out along +X to `reach`, its edge from z+top to z-bottom."""
    for sx in ((1, -1) if double else (1,)):
        o = [(0.0, z + 0.08), (0.06, z + 0.07), (reach * 0.55, z + top * 0.55), (reach, z + top), (reach * 1.04, z + (top - bottom) * 0.5),
             (reach, z - bottom - beard), (reach * 0.6, z - bottom * 0.6 - beard * 0.8), (0.06, z - 0.07), (0.0, z - 0.08)]
        w.slab(colour, [(x * sx, zz) for x, zz in o], -t, t, bevel=0.5)
        if edge: w.slab(edge, [(x * sx, zz) for x, zz in [(reach * 0.9, z + top * 0.95), (reach * 1.05, z + (top - bottom) * 0.5), (reach * 0.95, z - bottom - beard), (reach * 0.88, z - bottom * 0.9 - beard), (reach * 0.94, z + (top - bottom) * 0.5), (reach * 0.84, z + top * 0.85)]], -t * 0.4, t * 0.4)
    if not double and back:
        w.slab(colour, [(0, z + 0.05), (-back, z + 0.03), (-back * 1.3, z), (-back, z - 0.03), (0, z - 0.05)], -t * 0.9, t * 0.9)


def bow(w, limb, grip_col, half=0.95, draw=0.3, r=0.04, string='bone', tips=None, recurve=0.0, fins=None):
    for sx in (1, -1):
        pts = []; radii = []
        for i in range(7):
            t = i / 6; x = sx * (0.08 + (half - 0.08) * t)
            y = draw * (t ** 1.6) - (recurve * math.sin(t * math.pi) * 0.4 if recurve else 0)
            if recurve and t > 0.8: y -= recurve * (t - 0.8) * 3
            pts.append((x, y, 0)); radii.append(r * (1.1 - 0.6 * t))
        w.tube(limb, pts, radii, sides=6, squash=0.8)
        if tips: w.spike(tips, pts[-1], (sx * 0.4, 0.8, 0), 0.12, r * 0.6)
        if fins: w.spike(fins, pts[3], (sx * 0.3, -1, 0), 0.16, r * 0.8, sides=4)
    w.tube(grip_col, [(-0.1, 0, 0), (0.1, 0, 0)], [r * 1.25, r * 1.25], sides=8)
    tip_y = draw - (recurve * 0.6 if recurve else 0)
    w.tube(string, [(-half, tip_y, 0), (half, tip_y, 0)], [0.006, 0.006], sides=4)


def staff(w, colour, top=1.3, bottom=-0.85, r=0.035, ferrule=None):
    w.tube(colour, [(0, 0, bottom), (0.01, 0, (top + bottom) / 2), (0, 0, top)], [r * 0.9, r, r], sides=8)
    if ferrule: w.tube(ferrule, [(0, 0, bottom - 0.06), (0, 0, bottom + 0.05)], [r * 0.4, r * 1.2], sides=6)


def shield_heater(w, face, rim, w_=0.42, top=0.5, bottom=-0.55, curve=0.12):
    o = [(-w_, top), (w_, top), (w_, top - 0.35), (w_ * 0.75, bottom * 0.45), (0, bottom), (-w_ * 0.75, bottom * 0.45), (-w_, top - 0.35)]
    w.slab(face, o, -0.1, 0.0, bevel=0.12)
    w.slab(rim, [(x * 1.06, z * 1.05 + 0.0) for x, z in o], -0.06, 0.02, bevel=0.0)
    return o


def shield_round(w, face, rim, r=0.45, sides=16):
    o = [(r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    w.slab(face, o, -0.11, 0.0, bevel=0.15)
    w.ring(rim, (0, -0.04, 0), r * 0.98, 0.08, sides=sides, axis='y')


def boss(w, colour, c=(0, -0.11, 0), r=0.1):
    w.ball(colour, c, (r, r * 0.6, r), sides=8, rings=4)


# ── The weapons: name -> builder ──────────────────────────────────────────────────────────────────────────────────────
B = {}
def weapon(fn): B[fn.__name__] = fn; return fn

# One-handed swords
@weapon
def redmask_barb(w):  # Cruel Barb (Deadmines): a serrated cutlass, the back hooked, a red grip
    w.blade('steel', [(0.08, 0.05, 0.06), (0.3, 0.05, 0.075), (0.55, 0.045, 0.085), (0.8, 0.04, 0.09), (1.0, 0.035, 0.085), (1.18, 0.05, 0.03), (1.26, 0.0, 0.0)], serr=1, bend=lambda z: 0.05 * (z / 1.2) ** 2)
    crossguard(w, 'iron', 0.07, 0.14, sweep=0.04)
    grip(w, 'red', -0.26, 0.06, pommel='iron', wrap='darkleather')

@weapon
def silversong(w):  # Mirah's Song: a slender silver blade, a ring guard, a blue gem
    w.blade('silver', [(0.08, 0.045, 0.045), (0.5, 0.04, 0.04), (1.0, 0.035, 0.035), (1.25, 0.02, 0.02), (1.36, 0.0, 0.0)], thick=0.025)
    crossguard(w, 'silver', 0.07, 0.15, sweep=0.06, tips='silver')
    w.ring('silver', (0, 0, 0.07), 0.07, 0.02, sides=10, axis='y')
    gem(w, 'glow_blue', (0, 0, 0.07), 0.035)
    grip(w, 'blue', -0.24, 0.05, pommel='silver')

@weapon
def sandfang(w):  # Jang'thraze the Protector (Zul'Farrak): a broad curved troll blade, bone and tan, teeth notches
    w.blade('tan', [(0.08, 0.06, 0.07), (0.4, 0.07, 0.1), (0.75, 0.08, 0.12), (1.0, 0.05, 0.1), (1.18, 0.0, 0.0)], serr=1, bend=lambda z: -0.12 * (z / 1.18) ** 2)
    crossguard(w, 'bone', 0.07, 0.12)
    for sx in (1, -1): w.spike('bone', (0.1 * sx, 0, 0.08), (sx, 0, -0.6), 0.1, 0.02)
    grip(w, 'leather', -0.24, 0.05, pommel='bone', wrap='tan')

@weapon
def warchiefs_edge(w):  # Dal'Rend's Sacred Charge (Blackrock Spire): a broad dark blade edged red, a spiked guard
    w.blade('darksteel', [(0.08, 0.08, 0.08), (0.5, 0.09, 0.09), (0.95, 0.08, 0.1), (1.2, 0.05, 0.06), (1.32, 0.0, 0.0)], thick=0.04)
    w.blade('red', [(0.2, 0.02, 0.02), (0.9, 0.025, 0.025), (1.15, 0.0, 0.0)], thick=0.042)
    crossguard(w, 'darksteel', 0.07, 0.17, h=0.05, sweep=-0.04)
    for sx in (1, -1): w.spike('darksteel', (0.16 * sx, 0, 0.06), (sx, 0, 0.5), 0.12, 0.03)
    grip(w, 'darkleather', -0.26, 0.05, pommel='darksteel', wrap='red')

@weapon
def moonsong(w):  # Quel'Serrar: a long elven blade, slightly curved, blue-silver, a swept gold guard
    w.blade('silver', [(0.08, 0.05, 0.05), (0.4, 0.06, 0.05), (0.9, 0.055, 0.045), (1.3, 0.04, 0.03), (1.5, 0.0, 0.0)], thick=0.028, bend=lambda z: 0.06 * (z / 1.5) ** 2)
    w.blade('glow_blue', [(0.15, 0.012, 0.012), (1.1, 0.01, 0.01), (1.3, 0.0, 0.0)], thick=0.03, bend=lambda z: 0.06 * (z / 1.5) ** 2)
    for sx in (1, -1): w.tube('gold', [(0, 0, 0.07), (0.1 * sx, 0, 0.08), (0.18 * sx, 0, 0.16), (0.2 * sx, 0, 0.26)], [0.03, 0.03, 0.02, 0.0], sides=6)
    gem(w, 'glow_blue', (0, -0.02, 0.09), 0.03)
    grip(w, 'blue', -0.26, 0.05, pommel='gold', wrap='gold')

@weapon
def kingsbane(w):  # the Warrior's epic, after Thunderfury: a pale blue blade crackling, the guard a pair of wings
    w.blade('silver', [(0.08, 0.07, 0.07), (0.6, 0.07, 0.07), (1.15, 0.06, 0.06), (1.42, 0.0, 0.0)], thick=0.03)
    w.blade('glow_blue', [(0.12, 0.03, 0.03), (0.6, 0.02, 0.035), (0.9, 0.035, 0.015), (1.2, 0.015, 0.03), (1.35, 0.0, 0.0)], thick=0.034)
    for sx in (1, -1):
        for k in range(3): w.tube('gold', [(0.03 * sx, 0, 0.07), (0.14 * sx, 0, 0.1 + 0.05 * k), (0.28 * sx - 0.04 * k * sx, 0, 0.2 + 0.07 * k)], [0.035, 0.025, 0.0], sides=4, squash=0.4)
    gem(w, 'glow_blue', (0, 0, 0.08), 0.05)
    grip(w, 'blue', -0.26, 0.05, pommel='gold', wrap='gold')

# Two-handed swords
@weapon
def ironbound_claymore(w):  # the early greatswords: a plain broad blade, iron-bound grip
    w.blade('steel', [(0.1, 0.08, 0.08), (0.8, 0.075, 0.075), (1.55, 0.06, 0.06), (1.75, 0.0, 0.0)], thick=0.035)
    crossguard(w, 'iron', 0.09, 0.22, h=0.045)
    grip(w, 'leather', -0.5, 0.08, pommel='iron', prad=0.06, wrap='iron')

@weapon
def silverwrought_champion(w):  # Truesilver Champion: a silver greatsword, gold-chased, a ricasso
    w.blade('silver', [(0.1, 0.06, 0.06), (0.3, 0.06, 0.06), (0.32, 0.095, 0.095), (1.2, 0.085, 0.085), (1.65, 0.05, 0.05), (1.85, 0.0, 0.0)], thick=0.035)
    w.blade('gold', [(0.35, 0.015, 0.015), (1.3, 0.012, 0.012), (1.5, 0.0, 0.0)], thick=0.037)
    crossguard(w, 'gold', 0.09, 0.25, h=0.05, sweep=0.08, tips='gold')
    grip(w, 'blue', -0.5, 0.08, pommel='gold', prad=0.07, wrap='gold')

@weapon
def sandlash(w):  # Sul'thraze the Lasher (Zul'Farrak): a long troll blade with a hooked, toothed tip, bone and teal
    w.blade('steel', [(0.1, 0.07, 0.07), (0.7, 0.08, 0.1), (1.3, 0.09, 0.12), (1.55, 0.04, 0.16), (1.7, 0.0, 0.08), (1.75, 0.0, 0.0)], serr=1, bend=lambda z: -0.06 * (z / 1.7) ** 2)
    crossguard(w, 'bone', 0.09, 0.2, h=0.05, sweep=0.1)
    for sx in (1, -1): w.tube('teal', [(0.2 * sx, 0, 0.19), (0.24 * sx, 0, 0.0)], [0.02, 0.0], sides=4)
    gem(w, 'glow_green', (0, 0, 0.1), 0.04)
    grip(w, 'tan', -0.5, 0.08, pommel='bone', prad=0.06, wrap='teal')

@weapon
def gravelords_runeblade(w):  # the Runeblade of Baron Rivendare (Stratholme): a black runed blade, a skull guard
    w.blade('darksteel', [(0.1, 0.09, 0.09), (0.9, 0.1, 0.1), (1.5, 0.08, 0.08), (1.82, 0.0, 0.0)], thick=0.04)
    for k in range(5): w.box('glow_frost', (0, 0, 0.35 + k * 0.25), (0.03, 0.043, 0.04), Matrix.Rotation(math.radians(45 * (k % 2)), 3, 'Y'))
    crossguard(w, 'darksteel', 0.09, 0.26, h=0.05, sweep=0.12)
    w.ball('bone', (0, 0, 0.09), (0.08, 0.06, 0.08), sides=8)
    for sx in (1, -1): gem(w, 'glow_frost', (0.03 * sx, -0.055, 0.1), 0.015)
    grip(w, 'black', -0.5, 0.06, pommel='bone', prad=0.06)

@weapon
def dawnward(w):  # the Ashbringer (before its fall): a broad pale-gold blade, a winged sun guard, a skull pommel
    w.blade('silver', [(0.1, 0.1, 0.1), (0.4, 0.11, 0.11), (1.3, 0.1, 0.1), (1.7, 0.05, 0.05), (1.9, 0.0, 0.0)], thick=0.04)
    w.blade('gold', [(0.12, 0.03, 0.03), (1.2, 0.025, 0.025), (1.45, 0.0, 0.0)], thick=0.042)
    for sx in (1, -1):
        for k in range(3): w.tube('gold', [(0.05 * sx, 0, 0.12), (0.2 * sx, 0, 0.18 + 0.05 * k), (0.34 * sx - 0.05 * k * sx, 0, 0.32 + 0.06 * k)], [0.045, 0.03, 0.0], sides=4, squash=0.4)
    w.ball('gold', (0, 0, 0.12), (0.09, 0.06, 0.09), sides=8)
    gem(w, 'glow_gold', (0, -0.05, 0.12), 0.04)
    grip(w, 'crimson', -0.5, 0.06, pommel='bone', prad=0.07, wrap='gold')

# One-handed axes
@weapon
def foremans_reaver(w):  # Smite's Reaver (Deadmines): a heavy cleaver-like axe, iron, a wooden haft
    haft(w, 'wood', -0.3, 0.85, butt='iron')
    axehead(w, 'iron', 0.72, 0.36, 0.14, 0.16, back=0.08, edge='steel')

@weapon
def crimson_hatchet(w):  # the Scarlet Crusade's: a red-lacquered hatchet, gold-bound
    haft(w, 'darkwood', -0.3, 0.86, butt='gold')
    axehead(w, 'red', 0.72, 0.34, 0.16, 0.12, beard=0.06, edge='steel')
    w.ring('gold', (0, 0, 0.6), 0.04, 0.04, sides=8)

@weapon
def bonecleaver(w):  # Zul'Farrak's troll axes: a crescent of bone lashed to the haft
    haft(w, 'tan', -0.3, 0.9, butt='bone')
    axehead(w, 'bone', 0.7, 0.32, 0.22, 0.22, back=0.0, t=0.04)
    for k in range(3): w.ring('leather', (0, 0, 0.6 + k * 0.06), 0.04, 0.03, sides=8)
    w.spike('bone', (0, 0, 0.88), (0, 0, 1), 0.12, 0.03)

@weapon
def sunderer(w):  # the Annihilator (Blackrock Depths): a black double-bitted axe, cruel spikes
    haft(w, 'black', -0.3, 0.92, butt='darksteel')
    axehead(w, 'darksteel', 0.72, 0.34, 0.2, 0.2, double=True, edge='glow_red', t=0.045)
    w.spike('darksteel', (0, 0, 0.9), (0, 0, 1), 0.16, 0.04)

@weapon
def deepwood_axe(w):  # the Axe of the Deep Woods (Molten Core): a green-gold axe on a living branch
    haft(w, 'wood', -0.3, 0.88, butt='green')
    for k in range(4): w.spike('green', (0.03 * (k % 2 * 2 - 1), 0, 0.1 + k * 0.18), ((k % 2 * 2 - 1), 0, 1), 0.09, 0.02, sides=4)
    axehead(w, 'gold', 0.72, 0.38, 0.2, 0.16, beard=0.04, edge='green')
    gem(w, 'glow_green', (0, -0.04, 0.72), 0.04)

# Two-handed axes
@weapon
def corpsehewer(w):  # Corpsemaker (Razorfen Kraul): a long-hafted axe, a notched iron bit
    haft(w, 'wood', -0.6, 1.4, butt='iron')
    axehead(w, 'iron', 1.22, 0.48, 0.2, 0.22, beard=0.06, edge='steel', t=0.055)

@weapon
def whirling_reaper(w):  # the Ravager (Scarlet Monastery): a great crescent double axe, steel and red
    haft(w, 'darkwood', -0.6, 1.45, butt='steel')
    axehead(w, 'steel', 1.2, 0.5, 0.3, 0.3, double=True, edge='red', t=0.055)
    w.spike('steel', (0, 0, 1.42), (0, 0, 1), 0.2, 0.04)

@weapon
def bonesplitter_greataxe(w):  # Uldaman and Zul'Farrak's great axes: a bronze bearded axe, bound in leather
    haft(w, 'tan', -0.6, 1.42, butt='bronze')
    axehead(w, 'bronze', 1.18, 0.5, 0.18, 0.2, beard=0.22, edge='steel', t=0.055)
    for k in range(4): w.ring('leather', (0, 0, 0.95 + k * 0.05), 0.045, 0.03, sides=8)

@weapon
def headsmans_cleaver(w):  # the Executioner's Cleaver: a huge rectangular blade, dark iron
    haft(w, 'black', -0.6, 1.45, butt='darksteel')
    w.slab('darksteel', [(0, 0.95), (0.5, 0.95), (0.56, 1.05), (0.56, 1.5), (0.5, 1.56), (0, 1.46)], -0.05, 0.05, bevel=0.3)
    w.slab('steel', [(0.48, 0.97), (0.58, 1.05), (0.58, 1.5), (0.48, 1.54), (0.53, 1.25)], -0.02, 0.02)
    w.box('red', (0.25, 0, 1.25), (0.08, 0.055, 0.08))

@weapon
def runeglass_reaper(w):  # the Arcanite Reaper: a wide blue-steel bit that curls back on itself, glowing runes
    haft(w, 'darksteel', -0.6, 1.5, butt='blue')
    axehead(w, 'blue', 1.22, 0.56, 0.36, 0.26, beard=0.1, edge='glow_blue', t=0.055)
    w.slab('blue', [(0, 1.28), (-0.16, 1.4), (-0.22, 1.55), (-0.12, 1.45), (0, 1.36)], -0.04, 0.04)
    for k in range(3): w.box('glow_blue', (0.2 + k * 0.09, 0, 1.22), (0.02, 0.06, 0.04))

# One-handed maces
@weapon
def cooks_mallet(w):  # Cookie's Tenderizer (Deadmines): a kitchen mallet, a studded block head
    haft(w, 'wood', -0.3, 0.75)
    w.box('iron', (0, 0, 0.78), (0.17, 0.09, 0.09))
    for sx in (1, -1):
        for k in range(4): w.spike('steel', (0.17 * sx, -0.045 + 0.03 * k, 0.78 + (0.04 if k % 2 else -0.04)), (sx, 0, 0), 0.04, 0.02, sides=4)

@weapon
def vigil_mace(w):  # the Scarlet Crusade's: a flanged gold-and-red mace
    haft(w, 'red', -0.3, 0.75, butt='gold')
    for k in range(6):
        a = 2 * math.pi * k / 6
        w.box('gold', (math.cos(a) * 0.07, math.sin(a) * 0.07, 0.78), (0.06, 0.012, 0.11), Matrix.Rotation(a, 3, 'Z'))
    w.ball('gold', (0, 0, 0.9), 0.05)

@weapon
def troll_skullcrusher(w):  # Zul'Farrak's: a knotted club, a stone bound on, bone spikes
    w.tube('wood', [(0, 0, -0.3), (0, 0, 0.4), (0.02, 0, 0.75)], [0.035, 0.045, 0.07], sides=8)
    w.ball('stone', (0.01, 0, 0.82), (0.12, 0.1, 0.11), sides=8)
    for k in range(5):
        a = 2 * math.pi * k / 5
        w.spike('bone', (math.cos(a) * 0.1, math.sin(a) * 0.08, 0.84), (math.cos(a), math.sin(a), 0.3), 0.1, 0.025)
    for k in range(2): w.ring('leather', (0.01, 0, 0.7 - k * 0.05), 0.07, 0.03, sides=8)

@weapon
def anvilbreaker(w):  # Ironfoe (Blackrock Depths): a dwarven hammer, an anvil-shaped iron head, bronze bands
    haft(w, 'darkwood', -0.3, 0.78, butt='bronze')
    w.slab('iron', [(-0.2, 0.7), (0.2, 0.7), (0.22, 0.76), (0.15, 0.8), (0.15, 0.86), (0.24, 0.92), (-0.24, 0.92), (-0.15, 0.86), (-0.15, 0.8), (-0.22, 0.76)], -0.08, 0.08, bevel=0.15)
    w.ring('bronze', (0, 0, 0.81), 0.085, 0.05, sides=8, axis='z')
    for k in range(3): w.ring('bronze', (0, 0, 0.2 + k * 0.18), 0.04, 0.03, sides=8)

@weapon
def lightstone_hammer(w):  # the Aurastone Hammer (Molten Core): a white-gold hammer set with a glowing stone
    haft(w, 'white', -0.3, 0.78, butt='gold')
    w.box('gold', (0, 0, 0.8), (0.18, 0.075, 0.08))
    for sx in (1, -1): w.box('white', (0.2 * sx, 0, 0.8), (0.04, 0.09, 0.1))
    gem(w, 'glow_gold', (0, -0.08, 0.8), 0.05)
    w.spike('gold', (0, 0, 0.88), (0, 0, 1), 0.14, 0.03)

@weapon
def dawnmaul(w):  # the Paladin's epic one-hander: a gold winged hammer, a sun on its face
    haft(w, 'white', -0.3, 0.8, butt='gold')
    w.box('gold', (0, 0, 0.82), (0.17, 0.08, 0.09))
    for sx in (1, -1):
        for k in range(3): w.tube('gold', [(0.12 * sx, 0, 0.88), (0.22 * sx, 0, 0.95 + 0.04 * k), (0.32 * sx - 0.04 * k * sx, 0, 1.05 + 0.04 * k)], [0.03, 0.02, 0.0], sides=4, squash=0.4)
    gem(w, 'glow_gold', (0, -0.09, 0.82), 0.05)

@weapon
def thornclaw(w):  # the Druid's epic one-hander: a gnarled root club, thorns and a glowing seed
    w.tube('darkwood', [(0, 0, -0.3), (0.02, 0, 0.3), (-0.02, 0, 0.6), (0, 0, 0.82)], [0.035, 0.04, 0.06, 0.09], sides=7)
    for k in range(7):
        a = 2.4 * k
        w.spike('green', (math.cos(a) * 0.06, math.sin(a) * 0.06, 0.55 + 0.05 * k), (math.cos(a), math.sin(a), 0.5), 0.1, 0.02, sides=4)
    gem(w, 'glow_green', (0, 0, 0.92), 0.06)

# Two-handed maces
@weapon
def foremans_maul(w):  # Smite's Mighty Hammer (Deadmines): a miner's great sledge
    haft(w, 'wood', -0.6, 1.3)
    w.box('iron', (0, 0, 1.32), (0.26, 0.13, 0.13))
    for sx in (1, -1): w.box('darksteel', (0.27 * sx, 0, 1.32), (0.03, 0.14, 0.14))

@weapon
def vigil_maul(w):  # Mograine's Might (Scarlet Monastery): a gold great-hammer, red banded, a spike
    haft(w, 'red', -0.6, 1.3, butt='gold')
    w.tube('gold', [(-0.26, 0, 1.32), (0.26, 0, 1.32)], [0.12, 0.12], sides=8)
    for sx in (1, -1): w.tube('red', [(0.18 * sx, 0, 1.32), (0.22 * sx, 0, 1.32)], [0.13, 0.13], sides=8)
    w.spike('gold', (0, 0, 1.42), (0, 0, 1), 0.2, 0.05)

@weapon
def earthshaker_maul(w):  # the Hammer of the Titans (Stratholme): a huge stone-and-bronze titan's hammer
    haft(w, 'bronze', -0.6, 1.3, butt='bronze')
    w.box('stone', (0, 0, 1.36), (0.3, 0.17, 0.17))
    for sx in (1, -1): w.box('bronze', (0.26 * sx, 0, 1.36), (0.05, 0.185, 0.185))
    w.box('glow_blue', (0, -0.175, 1.36), (0.12, 0.01, 0.04))

@weapon
def emberhand_maul(w):  # the Hand of Ragnaros (Molten Core): a black obsidian maul cracked with fire
    haft(w, 'obsidian', -0.6, 1.3, butt='glow_fire')
    w.slab('obsidian', [(-0.3, 1.2), (0.3, 1.2), (0.36, 1.32), (0.3, 1.46), (-0.3, 1.46), (-0.36, 1.32)], -0.16, 0.16, bevel=0.2)
    for k in range(4): w.box('glow_fire', (-0.22 + k * 0.15, -0.155, 1.33 + (0.04 if k % 2 else -0.04)), (0.03, 0.01, 0.07), Matrix.Rotation(math.radians(30 * (k % 2 * 2 - 1)), 3, 'Y'))
    for sx in (1, -1): w.spike('obsidian', (0.34 * sx, 0, 1.33), (sx, 0, 0.3), 0.14, 0.05)

@weapon
def ashfall(w):  # the Warrior's epic great-hammer, after Thrall's: a dark iron hammer, a spiked back, crimson wraps
    haft(w, 'black', -0.6, 1.32, butt='darksteel')
    w.slab('darksteel', [(-0.1, 1.18), (0.28, 1.2), (0.32, 1.32), (0.28, 1.46), (-0.1, 1.48)], -0.15, 0.15, bevel=0.2)
    w.spike('darksteel', (-0.1, 0, 1.33), (-1, 0, 0.1), 0.3, 0.09, sides=6)
    w.spike('darksteel', (0, 0, 1.48), (0, 0, 1), 0.2, 0.05)
    for k in range(4): w.ring('crimson', (0, 0, 0.0 + k * 0.08), 0.045, 0.04, sides=8)
    gem(w, 'glow_blue', (0.16, -0.15, 1.33), 0.04)

@weapon
def dawnforge(w):  # the Paladin's epic great-hammer: white and gold, a sun-disc on each face, wings
    haft(w, 'white', -0.6, 1.32, butt='gold')
    w.tube('gold', [(-0.28, 0, 1.34), (0.28, 0, 1.34)], [0.14, 0.14], sides=10)
    for sx in (1, -1): w.tube('white', [(0.28 * sx, 0, 1.34), (0.32 * sx, 0, 1.34)], [0.15, 0.1], sides=10)
    for sx in (1, -1):
        for k in range(3): w.tube('gold', [(0.12 * sx, 0, 1.46), (0.24 * sx, 0, 1.56 + 0.05 * k), (0.38 * sx - 0.05 * k * sx, 0, 1.68 + 0.06 * k)], [0.04, 0.03, 0.0], sides=4, squash=0.4)
    gem(w, 'glow_gold', (0, -0.14, 1.34), 0.06)

@weapon
def moonbough(w):  # the Druid's epic great-maul: an antlered branch round a glowing moonstone
    w.tube('wood', [(0, 0, -0.6), (0.02, 0, 0.4), (-0.02, 0, 1.0), (0, 0, 1.3)], [0.04, 0.045, 0.05, 0.08], sides=7)
    for sx in (1, -1):
        w.tube('wood', [(0, 0, 1.25), (0.14 * sx, 0, 1.4), (0.18 * sx, 0, 1.6)], [0.05, 0.035, 0.0], sides=6)
        w.tube('wood', [(0.1 * sx, 0, 1.36), (0.24 * sx, 0, 1.42)], [0.025, 0.0], sides=5)
    w.ball('glow_violet', (0, 0, 1.45), 0.1)
    for k in range(3): w.spike('green', (0.05, 0, 1.15 + k * 0.08), (1, 0, 0.4), 0.12, 0.02, sides=4)

# Daggers
@weapon
def thiefs_knife(w):  # the Redmask's: a plain dark-iron dirk, a leather grip
    w.blade('iron', [(0.05, 0.04, 0.04), (0.3, 0.035, 0.035), (0.48, 0.0, 0.0)], thick=0.025)
    crossguard(w, 'darksteel', 0.045, 0.08, h=0.025)
    grip(w, 'darkleather', -0.17, 0.03, pommel='darksteel', prad=0.035, r=0.028)

@weapon
def scarlet_kris(w):  # the Scarlet Crusade's: a wavy-bladed kris, red and gold
    w.blade('steel', [(0.05, 0.04, 0.04), (0.15, 0.04, 0.03), (0.25, 0.03, 0.04), (0.35, 0.04, 0.03), (0.45, 0.02, 0.02), (0.52, 0.0, 0.0)], thick=0.022, bend=lambda z: 0.02 * math.sin(z * 25))
    crossguard(w, 'gold', 0.045, 0.09, h=0.025, sweep=0.03)
    grip(w, 'red', -0.17, 0.03, pommel='gold', prad=0.035, r=0.028)

@weapon
def crystalfang(w):  # the Fang of the Crystal Spider: a curved crystal fang on a chitin grip
    w.blade('crystal', [(0.05, 0.05, 0.03), (0.25, 0.045, 0.03), (0.45, 0.02, 0.01), (0.55, 0.0, 0.0)], thick=0.03, bend=lambda z: -0.08 * (z / 0.55) ** 2)
    grip(w, 'obsidian', -0.17, 0.05, pommel='crystal', prad=0.03, r=0.03)
    for sx in (1, -1): w.spike('obsidian', (0.03 * sx, 0, 0.05), (sx, 0, -0.4), 0.08, 0.015, sides=4)

@weapon
def emberedge(w):  # Alcor's Sunrazor: a bright blade with a flame-red edge, a sun-gold guard
    w.blade('steel', [(0.05, 0.04, 0.04), (0.35, 0.045, 0.045), (0.55, 0.0, 0.0)], thick=0.024)
    w.blade('glow_fire', [(0.08, 0.0, 0.048), (0.4, 0.0, 0.05), (0.55, 0.0, 0.0)], thick=0.01)
    crossguard(w, 'gold', 0.045, 0.1, h=0.03, sweep=0.04, tips='gold')
    grip(w, 'crimson', -0.17, 0.03, pommel='gold', prad=0.035, r=0.028)

@weapon
def cinderfang(w):  # Perdition's Blade (Molten Core): a black wavy blade burning along its edges
    w.blade('obsidian', [(0.05, 0.05, 0.05), (0.2, 0.06, 0.04), (0.35, 0.04, 0.06), (0.5, 0.03, 0.03), (0.62, 0.0, 0.0)], thick=0.026, bend=lambda z: 0.02 * math.sin(z * 18))
    w.blade('glow_fire', [(0.1, 0.015, 0.015), (0.45, 0.012, 0.012), (0.55, 0.0, 0.0)], thick=0.028, bend=lambda z: 0.02 * math.sin(z * 18))
    crossguard(w, 'obsidian', 0.045, 0.1, h=0.03, sweep=-0.03)
    grip(w, 'black', -0.17, 0.03, pommel='glow_fire', prad=0.03, r=0.028)

@weapon
def nightsting(w):  # the Rogue's epic, after the Nightslayer's: a black-and-red curved fang, a skull pommel
    w.blade('black', [(0.05, 0.05, 0.05), (0.3, 0.055, 0.045), (0.55, 0.03, 0.02), (0.65, 0.0, 0.0)], thick=0.026, bend=lambda z: 0.06 * (z / 0.65) ** 2)
    w.blade('glow_red', [(0.1, 0.012, 0.012), (0.5, 0.01, 0.01), (0.58, 0.0, 0.0)], thick=0.028, bend=lambda z: 0.06 * (z / 0.65) ** 2)
    crossguard(w, 'red', 0.045, 0.1, h=0.03, sweep=0.05)
    grip(w, 'black', -0.17, 0.03, pommel='bone', prad=0.04, r=0.028)

# Polearms
def polehead(w, colour, outline, z, t=0.04):
    w.slab(colour, [(x, z + zz) for x, zz in outline], -t, t, bevel=0.4)

@weapon
def tribal_spear(w):  # the early spears: a leaf-bladed iron head, feathers
    haft(w, 'wood', -1.0, 1.75, butt='iron')
    w.blade('iron', [(1.72, 0.04, 0.04), (1.85, 0.07, 0.07), (2.05, 0.0, 0.0)], thick=0.03)
    for sx in (1, -1): w.spike('red', (0.03 * sx, 0, 1.68), (sx * 0.3, 0, -1), 0.14, 0.015, sides=4)

@weapon
def crimson_halberd(w):  # the Scarlet Crusade's halberds: a crescent axe and a spike, red banners
    haft(w, 'darkwood', -1.0, 1.8, butt='gold')
    polehead(w, 'steel', [(0, -0.1), (0.3, -0.18), (0.36, 0.0), (0.3, 0.18), (0, 0.1)], 1.6)
    w.blade('steel', [(1.72, 0.03, 0.03), (2.05, 0.0, 0.0)], thick=0.03)
    w.slab('red', [(-0.02, 1.45), (-0.2, 1.42), (-0.17, 1.25), (-0.2, 1.08), (-0.02, 1.1)], -0.006, 0.006)

@weapon
def frostbarb_spear(w):  # the Ice Barbed Spear: a pale blue barbed head, frost on it
    haft(w, 'darksteel', -1.0, 1.8, butt='crystal')
    w.blade('crystal', [(1.72, 0.05, 0.05), (1.82, 0.1, 0.1), (1.86, 0.04, 0.04), (1.96, 0.08, 0.08), (2.2, 0.0, 0.0)], thick=0.035)
    w.ring('silver', (0, 0, 1.7), 0.045, 0.05, sides=8)

@weapon
def smiting_halberd(w):  # the Halberd of Smiting (Blackrock Spire): a heavy black halberd, a hooked back
    haft(w, 'black', -1.0, 1.8, butt='darksteel')
    polehead(w, 'darksteel', [(0, -0.16), (0.38, -0.24), (0.42, 0.0), (0.38, 0.22), (0, 0.14)], 1.6, t=0.045)
    polehead(w, 'darksteel', [(0, -0.05), (-0.2, 0.05), (-0.26, 0.15), (-0.16, 0.08), (0, 0.06)], 1.6)
    w.blade('darksteel', [(1.74, 0.035, 0.035), (2.1, 0.0, 0.0)], thick=0.035)
    gem(w, 'glow_red', (0, -0.04, 1.6), 0.03)

@weapon
def dunebarb(w):  # the Barb of the Sand Reaver: a scorpion's sting on a gold haft
    haft(w, 'gold', -1.0, 1.7, butt='bronze')
    w.tube('tan', [(0, 0, 1.68), (0.06, 0, 1.84), (0.02, 0, 2.0), (-0.08, 0, 2.12)], [0.07, 0.06, 0.04, 0.0], sides=7)
    for k in range(3): w.ring('bronze', (0, 0, 1.55 + k * 0.05), 0.045, 0.03, sides=8)
    w.spike('tan', (0.04, 0, 1.8), (1, 0, 0.2), 0.12, 0.03)

# Staves
@weapon
def gnarled_staff(w):  # the starting staves: a crooked branch
    w.tube('wood', [(0, 0, -0.85), (0.02, 0, 0.3), (-0.02, 0, 1.0), (0.06, 0, 1.25), (0.14, 0, 1.3)], [0.03, 0.035, 0.04, 0.045, 0.03], sides=7)

@weapon
def silverspire_staff(w):  # the Staff of Jordan (Shadowfang Keep): a slim silver staff, a crescent and a blue orb
    staff(w, 'silver', top=1.2, ferrule='silver')
    w.tube('silver', [(0, 0, 1.2), (0.12, 0, 1.3), (0.1, 0, 1.45), (0.0, 0, 1.5)], [0.03, 0.025, 0.02, 0.0], sides=6)
    w.tube('silver', [(0, 0, 1.2), (-0.12, 0, 1.3), (-0.1, 0, 1.45), (0.0, 0, 1.5)], [0.03, 0.025, 0.02, 0.0], sides=6)
    w.ball('glow_blue', (0, 0, 1.33), 0.07)

@weapon
def glamour_rod(w):  # the Illusionary Rod (Scarlet Monastery): a red-and-gold rod, a floating gold star
    staff(w, 'crimson', top=1.15, ferrule='gold')
    for k in range(3): w.ring('gold', (0, 0, 0.6 + k * 0.25), 0.04, 0.04, sides=8)
    w.tube('gold', [(0, 0, 1.12), (0, 0, 1.22)], [0.04, 0.07], sides=8)
    for k in range(5):
        a = 2 * math.pi * k / 5
        w.spike('glow_gold', (0, 0, 1.4), (math.cos(a), 0, math.sin(a)), 0.12, 0.03, sides=4)

@weapon
def scholars_charge(w):  # the Headmaster's Charge (Scholomance): a dark staff, a caged green flame and bone wings
    staff(w, 'black', top=1.15, ferrule='bone')
    for k in range(4):
        a = 2 * math.pi * k / 4
        w.tube('bone', [(0, 0, 1.12), (math.cos(a) * 0.1, math.sin(a) * 0.1, 1.28), (0, 0, 1.46)], [0.02, 0.02, 0.01], sides=5)
    w.ball('glow_green', (0, 0, 1.28), 0.07)
    for sx in (1, -1): w.tube('bone', [(0, 0, 1.15), (0.14 * sx, 0, 1.2), (0.22 * sx, 0, 1.36)], [0.03, 0.02, 0.0], sides=4, squash=0.4)

@weapon
def dominion_staff(w):  # the Staff of Dominance (Molten Core): a violet-and-gold staff crowned with a great amethyst
    staff(w, 'violet', top=1.15, ferrule='gold')
    for sx in (1, -1): w.tube('gold', [(0, 0, 1.08), (0.12 * sx, 0, 1.22), (0.08 * sx, 0, 1.42), (0.0, 0, 1.48)], [0.035, 0.03, 0.02, 0.0], sides=6)
    w.ball('glow_violet', (0, 0, 1.3), (0.07, 0.07, 0.1))

@weapon
def astralis(w):  # the Mage's epic staff, after Atiesh: an arc of gold round a starry orb, a raven's wings
    staff(w, 'darkwood', top=1.15, ferrule='gold')
    w.tube('gold', [(0, 0, 1.1), (0.16, 0, 1.26), (0.14, 0, 1.5), (0.0, 0, 1.6), (-0.14, 0, 1.5), (-0.16, 0, 1.26), (0, 0, 1.1)], [0.03] * 7, sides=6)
    w.ball('glow_blue', (0, 0, 1.34), 0.09)
    for sx in (1, -1):
        for k in range(3): w.tube('black', [(0.14 * sx, 0, 1.3), (0.28 * sx, 0, 1.38 + 0.05 * k), (0.4 * sx - 0.05 * k * sx, 0, 1.48 + 0.06 * k)], [0.035, 0.025, 0.0], sides=4, squash=0.4)

@weapon
def lightbinder(w):  # the Priest's epic staff, after Benediction: white and gold, a radiant sun-disc
    staff(w, 'white', top=1.15, ferrule='gold')
    w.tube('gold', [(0, 0, 1.12), (0, 0, 1.2)], [0.04, 0.08], sides=8)
    w.ring('gold', (0, 0, 1.36), 0.14, 0.03, sides=14, axis='y')
    for k in range(8):
        a = 2 * math.pi * k / 8
        w.spike('gold', (math.cos(a) * 0.15, 0, 1.36 + math.sin(a) * 0.15), (math.cos(a), 0, math.sin(a)), 0.08, 0.02, sides=4)
    w.ball('glow_gold', (0, 0, 1.36), 0.08)

@weapon
def soulwick(w):  # the Warlock's epic staff, after Felheart's: a horned black staff, a fel-green flame in a skull
    staff(w, 'obsidian', top=1.15, ferrule='bone')
    w.ball('bone', (0, 0, 1.24), (0.09, 0.08, 0.1))
    for sx in (1, -1): w.tube('bone', [(0.06 * sx, 0, 1.3), (0.18 * sx, 0, 1.38), (0.2 * sx, 0, 1.56)], [0.03, 0.02, 0.0], sides=5)
    w.ball('glow_green', (0, 0, 1.44), (0.06, 0.06, 0.1))
    for sx in (1, -1): gem(w, 'glow_green', (0.035 * sx, -0.075, 1.26), 0.015)

@weapon
def stormroot(w):  # the Shaman's epic staff, after Earthfury's: a root-bound stone crackling with lightning
    w.tube('darkwood', [(0, 0, -0.85), (0.02, 0, 0.3), (-0.02, 0, 1.05), (0, 0, 1.15)], [0.035, 0.04, 0.05, 0.06], sides=7)
    w.ball('stone', (0, 0, 1.28), (0.11, 0.1, 0.13), sides=7)
    for k in range(4):
        a = 2 * math.pi * k / 4
        w.tube('darkwood', [(0, 0, 1.12), (math.cos(a) * 0.12, math.sin(a) * 0.1, 1.24), (math.cos(a) * 0.06, math.sin(a) * 0.05, 1.42)], [0.025, 0.02, 0.0], sides=5)
    w.box('glow_fire', (0, -0.1, 1.28), (0.06, 0.01, 0.02), Matrix.Rotation(math.radians(30), 3, 'Y'))
    w.box('glow_fire', (0.02, -0.1, 1.24), (0.05, 0.01, 0.015), Matrix.Rotation(math.radians(-40), 3, 'Y'))

# Wands
def wand_rod(w, colour, tip, length=0.6, cap=None):
    w.tube(colour, [(0, 0, -0.22), (0, 0, length)], [0.025, 0.02], sides=7)
    if cap: w.tube(cap, [(0, 0, length - 0.06), (0, 0, length + 0.02)], [0.025, 0.04], sides=7)

@weapon
def starshard_wand(w):  # the Lesser Magic Wand: a plain rod, a little crystal
    wand_rod(w, 'wood', None, cap='copper')
    w.ball('crystal', (0, 0, 0.67), (0.035, 0.035, 0.06), sides=6)

@weapon
def gravestone_rod(w):  # the Gravestone Scepter (Razorfen Downs): a bone rod tipped with a little stone skull
    wand_rod(w, 'bone', None, cap='stone')
    w.ball('stone', (0, 0, 0.68), (0.05, 0.045, 0.055), sides=7)
    for sx in (1, -1): gem(w, 'glow_green', (0.018 * sx, -0.04, 0.69), 0.01)

@weapon
def frostsnap_wand(w):  # Cold Snap: a pale rod, ice shards at the tip
    wand_rod(w, 'silver', None, cap='silver')
    for k in range(4):
        a = 2 * math.pi * k / 4
        w.spike('crystal', (0, 0, 0.62), (math.cos(a) * 0.4, math.sin(a) * 0.4, 1), 0.12, 0.022, sides=4)

@weapon
def ghastgrip_wand(w):  # Skul's Ghastly Touch (Stratholme): a black rod, a bony hand clutching a green flame
    wand_rod(w, 'black', None)
    for k in range(4):
        a = math.radians(-60 + 40 * k)
        w.tube('bone', [(0, 0, 0.58), (math.sin(a) * 0.05, -0.02, 0.66), (math.sin(a) * 0.03, -0.04, 0.72)], [0.012, 0.01, 0.0], sides=4)
    w.ball('glow_green', (0, -0.01, 0.68), 0.035)

@weapon
def cinderglass_wand(w):  # the late wands: a dark crystal rod in gold, a fire at its tip
    wand_rod(w, 'obsidian', None, cap='gold')
    w.ball('glow_fire', (0, 0, 0.7), (0.04, 0.04, 0.07), sides=6)
    for k in range(3): w.ring('gold', (0, 0, 0.05 + k * 0.15), 0.026, 0.02, sides=7)

# Bows
@weapon
def ash_shortbow(w):  # the starting bows: a plain ash shortbow
    bow(w, 'ash', 'leather', half=0.78, draw=0.25)

@weapon
def thornbough_longbow(w):  # the leveller's longbows: dark wood, bound in green
    bow(w, 'darkwood', 'green', half=0.95, draw=0.3)

@weapon
def venomspit_bow(w):  # Venomstrike (Wailing Caverns): a green serpent-bodied recurve, fangs at the tips
    bow(w, 'green', 'violet', half=0.92, draw=0.32, recurve=0.12, tips='bone')

@weapon
def bonewing_bow(w):  # the Ancient Bone Bow: limbs of pale bone, spines along them
    bow(w, 'bone', 'darkleather', half=0.95, draw=0.3, recurve=0.08, fins='bone')

@weapon
def strikeshot_bow(w):  # Striker's Mark (Molten Core): a red-gold war bow, blades on its limbs
    bow(w, 'crimson', 'gold', half=1.0, draw=0.32, recurve=0.1, tips='gold', fins='gold')

@weapon
def thunderstring(w):  # the Hunter's epic bow, after Rhok'delar: a demon-horned bow, a glowing string
    bow(w, 'darkwood', 'gold', half=1.05, draw=0.34, recurve=0.14, tips='bone', fins='darksteel', string='glow_blue')
    for sx in (1, -1): w.spike('bone', (0.12 * sx, 0, 0), (sx * 0.3, -1, 0.4), 0.18, 0.03)

# Shields
@weapon
def redmask_buckler(w):  # the Redmask's: a small iron-rimmed wooden buckler, a red sash
    shield_round(w, 'wood', 'iron', r=0.34)
    boss(w, 'iron', r=0.08)
    w.box('red', (0, -0.112, 0), (0.33, 0.006, 0.05), Matrix.Rotation(math.radians(35), 3, 'Y'))

@weapon
def vigil_heater(w):  # the Scarlet Crusade's: a white kite with a red flame and gold rim
    shield_heater(w, 'white', 'gold')
    w.slab('red', [(0, 0.3), (0.08, 0.1), (0.04, 0.12), (0.1, -0.1), (0.0, -0.25), (-0.1, -0.1), (-0.04, 0.12), (-0.08, 0.1)], -0.106, -0.1)

@weapon
def highguard_heater(w):  # Imperial Plate's: a silver heater, a blue field and a gold lion's crest
    shield_heater(w, 'silver', 'gold')
    w.slab('blue', [(-0.3, 0.42), (0.3, 0.42), (0.3, 0.12), (0, -0.4), (-0.3, 0.12)], -0.106, -0.1)
    w.ball('gold', (0, -0.11, 0.18), (0.08, 0.03, 0.1))

@weapon
def skullfire_shield(w):  # the Skullflame Shield (Blackrock Spire): a black shield, a horned skull wreathed in flame
    shield_heater(w, 'black', 'darksteel')
    w.ball('bone', (0, -0.11, 0.08), (0.13, 0.05, 0.14), sides=8)
    for sx in (1, -1): w.spike('bone', (0.1 * sx, -0.12, 0.18), (sx, 0, 0.8), 0.16, 0.03)
    for sx in (1, -1): gem(w, 'glow_fire', (0.045 * sx, -0.16, 0.1), 0.02)
    w.slab('glow_fire', [(-0.2, -0.05), (0.2, -0.05), (0.12, -0.3), (0, -0.4), (-0.12, -0.3)], -0.106, -0.1)

@weapon
def drillspike_disk(w):  # the Drillborer Disk (Molten Core): a round red-gold shield, a great drill spike at its heart
    shield_round(w, 'crimson', 'gold', r=0.46)
    w.ring('gold', (0, -0.11, 0), 0.25, 0.02, sides=14, axis='y')
    w.tube('steel', [(0, -0.1, 0), (0, -0.3, 0), (0, -0.42, 0)], [0.12, 0.06, 0.0], sides=8)
    for k in range(3): w.ring('darksteel', (0, -0.14 - k * 0.06, 0), 0.1 - k * 0.025, 0.02, sides=8, axis='y')


@weapon
def ashen_bulwark(w):  # the Warrior's epic shield, after Might's: a blued-steel tower shield, gold-framed, horned
    shield_heater(w, 'darksteel', 'gold', w_=0.46, top=0.56, bottom=-0.62)
    w.slab('blue', [(-0.3, 0.44), (0.3, 0.44), (0.3, 0.1), (0, -0.45), (-0.3, 0.1)], -0.106, -0.1)
    for sx in (1, -1): w.tube('bone', [(0.38 * sx, -0.06, 0.5), (0.5 * sx, -0.08, 0.66), (0.44 * sx, -0.06, 0.82)], [0.05, 0.03, 0.0], sides=6)
    boss(w, 'gold', c=(0, -0.11, 0.1), r=0.09)
    gem(w, 'glow_blue', (0, -0.17, 0.1), 0.035)

@weapon
def sunward_aegis(w):  # the Paladin's epic shield, after Lawbringer's: a gold-and-white kite, a radiant sun
    shield_heater(w, 'white', 'gold', w_=0.44, top=0.54, bottom=-0.6)
    w.ring('gold', (0, -0.11, 0.12), 0.16, 0.03, sides=14, axis='y')
    for k in range(8):
        a = 2 * math.pi * k / 8
        w.spike('gold', (math.cos(a) * 0.17, -0.11, 0.12 + math.sin(a) * 0.17), (math.cos(a), 0, math.sin(a)), 0.1, 0.025, sides=4)
    gem(w, 'glow_gold', (0, -0.13, 0.12), 0.07)
    for sx in (1, -1): w.tube('gold', [(0.3 * sx, -0.06, 0.5), (0.42 * sx, -0.06, 0.62), (0.56 * sx, -0.06, 0.66)], [0.04, 0.025, 0.0], sides=4, squash=0.4)


# ── Build ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
os.makedirs(OUT, exist_ok=True)
for name, fn in B.items():
    if ONLY and name not in ONLY: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()
    w = W(); fn(w)
    objs = w.build(name)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name
    bpy.ops.object.shade_flat()
    path = os.path.join(OUT, f'gw_{name}.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=False, export_apply=True, export_yup=True)
    print('EXPORTED', name, len(o.data.polygons))
    if os.environ.get('RENDER'):
        s = bpy.context.scene
        s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True
        s.render.resolution_x, s.render.resolution_y = 240, 360
        s.view_settings.view_transform = 'Standard'; s.render.film_transparent = bool(os.environ.get('TRANSPARENT'))
        s.world = bpy.data.worlds.new('W'); s.world.use_nodes = True
        s.world.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.62, 0.7, 1)
        sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 3.5
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'
        lo = V([min(v.co[i] for v in o.data.vertices) for i in range(3)]); hi = V([max(v.co[i] for v in o.data.vertices) for i in range(3)])
        c = (lo + hi) / 2; size = max(hi.x - lo.x, hi.z - lo.z) * 1.1
        y = math.radians(20); cam.location = c + V((math.sin(y) * 5, -math.cos(y) * 5, 0.8))
        cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = size * 1.5 if hi.z - lo.z < hi.x - lo.x else size
        s.render.resolution_x, s.render.resolution_y = (360, 240) if hi.z - lo.z < hi.x - lo.x else (240, 360)
        if hi.z - lo.z < min(hi.x - lo.x, hi.y - lo.y) * 0.5: # (lying flat, as a bow: seen from above)
            size = max(hi.x - lo.x, hi.y - lo.y) * 1.1; cam.location = c + V((0, 0, 5))
            cam.rotation_euler = (c - cam.location).to_track_quat('-Z', 'Y').to_euler()
            wide = hi.x - lo.x > hi.y - lo.y; cam.data.ortho_scale = size * 1.5 if wide else size
            s.render.resolution_x, s.render.resolution_y = (360, 240) if wide else (240, 360)
        s.render.filepath = os.path.join(OUT, f'gw_{name}.png'); bpy.ops.render.render(write_still=True)
