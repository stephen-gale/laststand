# The biome zones' chunk decks (docs/zone-chunks.md), drawn with a few primitives onto 22x22 maps: `python3 scripts/chunk-decks.py` (from the repo root) writes src/engine/chunks/<zone>.ts for each. The red canyons' deck (canyons.ts) is hand-drawn.
import math, sys, json
N = 22

class M:
    def __init__(s, fill='.'):
        s.g = [[fill] * N for _ in range(N)]
    def set(s, x, y, ch):
        if 0 <= x < N and 0 <= y < N: s.g[y][x] = ch
    def blob(s, cx, cy, rx, ry=None, ch='#', wob=0.0, ph=0.0):
        ry = rx if ry is None else ry
        for y in range(N):
            for x in range(N):
                a = math.atan2(y - cy, x - cx)
                k = 1 + wob * math.sin(3 * a + ph) + wob * 0.6 * math.sin(5 * a + ph * 2)
                if ((x - cx) / (rx * k)) ** 2 + ((y - cy) / (ry * k)) ** 2 <= 1: s.g[y][x] = ch
        return s
    def line(s, x0, y0, x1, y1, w=1.0, ch='#'):
        L = max(1, math.hypot(x1 - x0, y1 - y0))
        for y in range(N):
            for x in range(N):
                t = max(0, min(1, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / (L * L)))
                if math.hypot(x - (x0 + t * (x1 - x0)), y - (y0 + t * (y1 - y0))) <= w: s.g[y][x] = ch
        return s
    def spire(s, x, y, ch='#'):
        for dx, dy in [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]: s.set(x + dx, y + dy, ch)
        return s
    def rect(s, x0, y0, x1, y1, ch):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1): s.set(x, y, ch)
        return s
    def at(s, pts, ch):
        for x, y in pts: s.set(x, y, ch)
        return s
    def rows(s): return [''.join(r) for r in s.g]

def check(name, m):
    g = m.rows()
    for y, r in enumerate(g):
        for x, ch in enumerate(r):
            if ch in 'CLB':
                bad = [(x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if 0 <= x + dx < N and 0 <= y + dy < N and g[y + dy][x + dx] in '#v_']
                if bad: print('WARN', name, ch, (x, y), 'next to solid', file=sys.stderr)

YARD = (4, 10, 17, 19)  # (the settlement's 48 x 32 m walls and a cell all round: SETTLEMENT in town.ts)

# ---- shared layouts: each takes a fill char F and returns a map ----
def settle(F, extra=None):
    m = M()
    m.blob(2, 4, 2.5, 2, F, 0.2).blob(19, 3, 2.5, 2.5, F, 0.2, 1).blob(1, 15, 1.5, 3, F, 0.15).blob(20, 16, 1.5, 2.5, F, 0.2, 2)
    if extra: extra(m)
    m.rect(*YARD[:2], *YARD[2:], 'T') if False else m.rect(YARD[0], YARD[1], YARD[2], YARD[3], 'T')
    m.at([(8, 5), (14, 4)], 'C')
    return m

def lair(F, extra=None):
    m = M()
    m.blob(11, 6, 8, 5.5, F, 0.08).blob(11, 8, 5, 3.5, '.')
    m.rect(8, 8, 14, 13, '.')
    m.blob(4, 17, 2, 1.5, F, 0.2)
    if extra: extra(m)
    m.at([(11, 7)], 'B'); m.at([(8, 11), (14, 11), (4, 13), (18, 16)], 'C')
    return m

def hollow(F, extra=None):  # landmark in the lee of a crescent
    m = M()
    m.blob(11, 4, 7, 3.5, F, 0.15).blob(11, 7, 4, 2.5, '.')
    m.blob(3, 17, 2, 2, F, 0.2).blob(18, 18, 2.5, 1.5, F, 0.2, 1)
    if extra: extra(m)
    m.at([(11, 9)], 'L'); m.at([(11, 13), (4, 11), (17, 11), (10, 18)], 'C')
    return m

def ring(F, extra=None):  # landmark in open ground ringed by small masses
    m = M()
    for i in range(7):
        a = i / 7 * 6.283 + 0.3
        m.blob(11 + 8.3 * math.cos(a), 11 + 8.3 * math.sin(a), 1.6, 1.6, F, 0.2, i)
    if extra: extra(m)
    m.at([(11, 10)], 'L'); m.at([(11, 15), (5, 6), (17, 6), (4, 16)], 'C')
    return m

def ridge(F, extra=None):  # landmark beside a long broken ridge
    m = M()
    m.line(3, 18, 17, 4, 1.4, F).line(9, 12, 11, 10, 1.6, '.')
    m.blob(18, 17, 2, 1.5, F, 0.2)
    if extra: extra(m)
    m.at([(13, 12)], 'L'); m.at([(16, 10), (5, 6), (9, 18), (17, 20)], 'C')
    return m

def side(F, extra=None):  # landmark against a big mass on one side
    m = M()
    m.blob(3, 9, 4, 7, F, 0.12).blob(19, 18, 2.5, 2, F, 0.2)
    if extra: extra(m)
    m.at([(10, 10)], 'L'); m.at([(14, 7), (15, 14), (9, 17), (17, 3)], 'C')
    return m

def open_piece(F, extra=None):  # landmark out in the open, a few masses at the corners
    m = M()
    m.blob(3, 3, 2.5, 2, F, 0.2).blob(19, 4, 2, 2.5, F, 0.2, 1).blob(18, 19, 2.5, 2, F, 0.2, 2).blob(2, 19, 1.5, 1.5, F, 0.2)
    if extra: extra(m)
    m.at([(11, 11)], 'L'); m.at([(11, 16), (6, 8), (16, 9), (6, 16)], 'C')
    return m

def twin(F, extra=None):
    m = M(); m.blob(6, 6, 4.5, 3.5, F, 0.12).blob(15, 16, 4.5, 3.5, F, 0.12, 2)
    if extra: extra(m)
    m.at([(15, 6), (6, 15), (11, 11), (19, 10)], 'C'); return m

def scatter(F, extra=None):
    m = M()
    for x, y in [(3, 4), (9, 2), (17, 3), (6, 10), (14, 8), (19, 12), (3, 17), (10, 15), (16, 19)]: m.spire(x, y, F)
    if extra: extra(m)
    m.at([(5, 6), (12, 11), (17, 15), (7, 19)], 'C'); return m

def big(F, extra=None):
    m = M(); m.blob(11, 7, 8, 4.5, F, 0.1).blob(5, 17, 1.5, 1.5, F, 0.2)
    if extra: extra(m)
    m.at([(4, 14), (11, 15), (17, 14), (12, 19)], 'C'); return m

def broken(F, extra=None):
    m = M(); m.line(0, 5, 9, 7, 1.3, F).line(12, 14, 21, 16, 1.3, F)
    if extra: extra(m)
    m.at([(5, 2), (17, 3), (5, 15), (14, 19)], 'C'); return m

def flats(F, extra=None):
    m = M()
    for x, y in [(8, 3), (16, 9), (5, 12), (15, 18)]: m.blob(x, y, 1.3, 1.1, F, 0.2)
    if extra: extra(m)
    m.at([(4, 4), (16, 4), (10, 13), (5, 18)], 'C'); return m

def ring_link(F, extra=None):  # a big ring of rock round a hollow, a gap each side
    m = M(); m.blob(11, 11, 8.5, 8.5, F, 0.05).blob(11, 11, 6, 6, '.')
    m.rect(9, 0, 13, 21, '.').rect(0, 9, 21, 13, '.')
    if extra: extra(m)
    m.at([(11, 11), (4, 4), (17, 17), (17, 4)], 'C'); return m

DECKS = {}

def thicken(m):
    g = m.rows()
    near = lambda x, y: any(g[y + dy][x + dx] in 'CLBT' for dx in range(-2, 3) for dy in range(-2, 3) if 0 <= x + dx < N and 0 <= y + dy < N)
    for y in range(N):
        for x in range(N):
            if g[y][x] == '.' and not near(x, y) and any(g[y + dy][x + dx] == '#' for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= x + dx < N and 0 <= y + dy < N): m.g[y][x] = '#'
DENSE = {'jungle', 'moonwood'}
def deck(zone, entries):
    out = []
    for e in entries:
        id_, role, name, note, layout, F, extra = e[:7]
        opts = e[7] if len(e) > 7 else {}
        m = layout(F, extra)
        if zone in DENSE and role != 'lair': thicken(m)
        if zone == 'forest' and role != 'lair': thicken(m)  # (The Highbough Wilds: the deepest woods; never the lair's way in)
        check(f'{zone}.{id_}', m)
        d = {'id': id_, 'name': name, 'role': role, 'note': note, 'map': m.rows()}
        d.update(opts)
        out.append(d)
    DECKS[zone] = out

def pools(*ps):
    def f(m):
        for x, y, rx, ry in ps: m.blob(x, y, rx, ry, '~', 0.2, x)
    return f
def lavas(*ps):
    def f(m):
        for x, y, rx, ry in ps: m.blob(x, y, rx * 1.4, ry * 1.4, 'v', 0.2, y)
    return f
def both(*fs):
    def f(m):
        for g in fs: g(m)
    return f

# ---------------- the cave ----------------
R = '#'
deck('cave', [
    ('settle', 'settle', 'The Pithead', 'the landing in a wide cavern mouth, rock masses round it', settle, R, None),
    ('lair', 'lair', 'The Deep Throne', 'a horseshoe of black rock, the boss in its hollow', lair, R, None),
    ('minehead', 'piece', 'The Old Workings', 'the mine head against a great rock face', side, R, None, {'mark': 'minehead'}),
    ('shrooms', 'piece', 'Glowcap Hollow', 'glowcaps in a hollow under an overhang', hollow, R, None, {'mark': 'shrooms'}),
    ('spidernest', 'piece', "The Widows' Gallery", 'the nest in a ring of pillars', ring, R, None, {'mark': 'spidernest'}),
    ('crystals', 'piece', 'The Crystal Vein', 'the crystal field along a broken rib of rock', ridge, R, None, {'mark': 'crystals'}),
    ('koboldcamp', 'piece', 'Candle Hall', 'the kobold camp out in a wide cavern', open_piece, R, None, {'mark': 'koboldcamp'}),
    ('pillars', 'link', 'Pillar Hall', 'a hall of stone pillars', scatter, R, None),
    ('twin', 'link', 'Twin Caverns', 'two great masses with a wide way between', twin, R, None),
    ('great', 'link', 'The Great Rock', 'one huge mass, open ground below it', big, R, None),
    ('ribs', 'link', 'Broken Ribs', 'two long ribs of rock, offset', broken, R, None),
    ('round', 'link', 'Round Cavern', 'a ring of rock round a round cavern, a way in on each side', ring_link, R, None, {'max': 2}),
])

# ---------------- the swamp ----------------
T = '#'
deck('swamp', [
    ('settle', 'settle', 'The Dry Landing', 'the landing on firm ground, a mere to the north-west', settle, T, pools((4, 9, 3, 2))),
    ('lair', 'lair', 'The Drowned Court', 'a horseshoe of black willows round a hollow, pools beside', lair, T, pools((18, 19, 2.5, 1.5))),
    ('sunken', 'piece', 'The Sunken Temple', 'the temple half in a mere, thicket behind', hollow, T, pools((8, 10, 2.5, 1.5), (15, 11, 2, 1.5)), {'mark': 'sunken'}),
    ('warcamp', 'piece', 'The War Camp', "the orcs' war camp on a rise ringed by pools", ring, T, pools((5, 11, 2, 1.5), (17, 13, 2, 1.5)), {'mark': 'warcamp'}),  # (the Wasp Hive's place, 2026-12-17)
    ('stilthut', 'piece', 'The Stilt Village', 'stilt huts over the shallows of a mere', open_piece, T, pools((11, 8, 3, 2), (15, 14, 2, 1.5)), {'mark': 'stilthut'}),
    ('mangrove', 'piece', 'The Great Mangrove', 'the great mangrove at the end of a thicket', side, T, pools((12, 12, 2, 2.5)), {'mark': 'mangrove'}),
    ('oozepit', 'piece', 'The Ooze Pit', 'the pit in the lee of a long thicket, bog all round', ridge, T, pools((7, 5, 2, 1.5), (16, 16, 1.5, 2)), {'mark': 'oozepit'}),
    ('burntinn', 'piece', 'The Burnt Inn', 'the burnt inn out on a rise in the bog', open_piece, T, pools((5, 16, 2, 1.5), (17, 6, 2, 1.5)), {'mark': 'burntinn'}),
    ('dragoncave', 'piece', "The Dragon's Cave", 'the cave mouth in a great crag', side, T, None, {'mark': 'dragoncave'}),
    ('mere', 'link', 'Reed Mere', 'a wide mere, thickets at its ends', flats, T, pools((11, 8, 5, 3), (14, 15, 2.5, 1.5))),
    ('drowned', 'link', 'Drowned Wood', 'two thickets and pools between', twin, T, pools((11, 6, 2, 1.5), (9, 16, 2, 2))),
    ('channels', 'link', 'Bog Channels', 'two long thickets, a channel of water beside each', broken, T, both(pools((5, 9, 3, 1.2), (16, 12, 3, 1.2)))),
    ('islands', 'link', 'Fen Islands', 'small thickets standing in the bog', scatter, T, pools((12, 5, 2, 1.5), (5, 13, 1.5, 1.5), (14, 15, 2, 1.2))),
])

# ---------------- the snowfields ----------------
P = '#'
deck('snow', [
    ('settle', 'settle', 'The Snowbound Landing', 'the landing in a snowy clearing, pine stands round it', settle, P, None),
    ('lair', 'lair', 'The Frozen Hollow', 'a horseshoe of pines and rock, the boss in its hollow', lair, P, None),
    ('gnomewreck', 'piece', 'The Crashed Flier', 'the gnomish wreck out on open snow', open_piece, P, None, {'mark': 'gnomewreck'}),
    ('snowden', 'piece', 'The Frostfur Den', "the furbolgs' den in a clearing backed by pines", hollow, P, None, {'mark': 'snowden'}),  # (the Longhouse's place, 2026-12-17)
    ('yeticave', 'piece', 'Yeti Crag', 'the cave mouth in a great crag', side, P, None, {'mark': 'yeticave'}),
    ('gnomedrill', 'piece', 'The Drill Site', 'the drill beside a long ridge', ridge, P, None, {'mark': 'gnomedrill'}),
    ('icespire', 'piece', 'The Ice Spire', 'the spire in a ring of stones and pines', ring, P, None, {'mark': 'icespire'}),
    ('mountaingate', 'piece', 'The Mountain Gate', 'the gate cut into a great mountain side', side, P, None, {'mark': 'mountaingate'}),
    ('snowruins', 'piece', 'The Snowbound Ruins', 'the ruined town in the lee of a crescent of pines', hollow, P, None, {'mark': 'snowruins'}),
    ('frozenlake', 'piece', 'The Frozen Lake', 'the frozen lake and its ruins out on open snow', open_piece, P, None, {'mark': 'frozenlake'}),
    ('icetrolls', 'piece', 'Icetusk Hollow', 'the ice trolls\' den under a crag, in a ring of stones and pines', ring, P, None, {'mark': 'icetrolls'}),
    ('stands', 'link', 'Pine Stands', 'two big stands of pines', twin, P, None),
    ('field', 'link', 'Open Snowfield', 'wide open snow, a few copses', flats, P, None),
    ('wood', 'link', 'The Snowwood', 'one big wood, a clearing below', big, P, None),
    ('copses', 'link', 'Scattered Copses', 'small copses all over', scatter, P, None),
    ('crags', 'link', 'Broken Crags', 'two long crags, offset', broken, P, None),
])

# ---------------- the jungle ----------------
J = '#'
deck('jungle', [
    ('settle', 'settle', 'The Clearing', 'the landing in a cut clearing, jungle walls round it', settle, J, None),
    ('lair', 'lair', 'The Overgrown Court', 'a horseshoe of thicket round the boss', lair, J, None),
    ('ziggurat', 'piece', 'The Ziggurat', 'the ziggurat in a wide clearing', open_piece, J, None, {'mark': 'ziggurat'}),
    ('loggingcamp', 'piece', 'The Logging Camp', "the goblins' logging camp against a wall of jungle", side, J, None, {'mark': 'loggingcamp'}),  # (from the red canyons with the goblin crews, 2026-12-17)
    ('idolhead', 'piece', 'The Fallen Idol', 'the idol head in a ring of trees', ring, J, None, {'mark': 'idolhead'}),
    ('arena', 'piece', 'The Blood Arena', 'the arena in a wide clearing', open_piece, J, None, {'mark': 'arena'}),
    ('huntcamp', 'piece', "The Hunters' Camp", "the hunters' camp against a wall of jungle", side, J, None, {'mark': 'huntcamp'}),
    ('thickets', 'link', 'Twin Thickets', 'two great thickets', twin, J, None),
    ('wall', 'link', 'The Green Wall', 'one huge thicket, open ground below', big, J, None),
    ('glades', 'link', 'The Glades', 'small stands everywhere', scatter, J, None),
    ('runs', 'link', 'Game Runs', 'two long thickets, offset', broken, J, None),
    ('round', 'link', 'The Round Glade', 'a ring of thicket round a glade', ring_link, J, None, {'max': 2}),
])

# ---------------- the crater (Un'Goro: an open crater floor, fern brakes and crags, tar pits, the Fire Plume) ----------------
X = '#'
deck('crater', [
    ('settle', 'settle', 'The Landing Ledge', 'the landing on firm ground, fern brakes round it', settle, X, None),
    ('lair', 'lair', "The Tyrant's Hollow", 'a horseshoe of crags and ferns, the boss in its hollow, tar beside', lair, X, pools((18, 19, 2.5, 1.5))),
    ('fireplume', 'piece', 'The Fire Plume', 'the volcano out on open ground, lava pools at its corners', open_piece, X, lavas((17, 16, 1.4, 1.1), (4, 5, 1.2, 1.2)), {'mark': 'fireplume'}),
    ('tarpit', 'piece', 'The Tar Pits', 'the pits beside a long ridge, tar pools all round', ridge, X, pools((6, 9, 2, 1.5), (17, 16, 2, 1.5)), {'mark': 'tarpit'}),
    ('dinonest', 'piece', 'The Nesting Ground', 'the great nest in the lee of a crescent of crags', hollow, X, None, {'mark': 'dinonest'}),
    ('pylon', 'piece', 'The Crystal Pylon', 'the pylon in a ring of crags and ferns', ring, X, None, {'mark': 'pylon'}),
    ('hotsprings', 'piece', 'The Hot Springs', 'the springs in the lee of a crescent of crags', hollow, X, None, {'mark': 'hotsprings'}),
    ('shrooms', 'piece', 'The Fungal Rock', 'the giant mushrooms in a ring of crags', ring, X, None, {'mark': 'shrooms'}),
    ('tarflats', 'link', 'The Tar Flats', 'open ground, tar pools all over', flats, X, pools((11, 8, 3, 2), (14, 15, 2, 1.5), (4, 13, 1.5, 1.5))),
    ('brakes', 'link', 'Fern Brakes', 'two great brakes of tree ferns', twin, X, None),
    ('crags', 'link', 'Crystal Crags', 'crags scattered over the floor', scatter, X, None),
    ('wall', 'link', 'The Crater Wall', 'one great crag, open ground below', big, X, pools((5, 19, 1.5, 1.2))),
    ('steam', 'link', 'Steam Fields', 'two long ridges, offset, a tar pool between', broken, X, pools((11, 11, 2.5, 1.5))),
])

# ---------------- the desert ----------------
S = '#'
deck('desert', [
    ('settle', 'settle', 'The Sand Gate', 'the landing among low outcrops', settle, S, None),
    ('lair', 'lair', 'The Sunken Court', 'a horseshoe of sandstone, the boss in its hollow', lair, S, None),
    ('statue', 'piece', 'The Buried Colossus', 'the statue out on open sand', open_piece, S, None, {'mark': 'statue'}),
    ('banditcamp', 'piece', 'Bandit Bluff', 'the camp against a bluff', side, S, None, {'mark': 'banditcamp'}),
    ('trollaltar', 'piece', 'The Troll Altar', 'the altar in a ring of stones', ring, S, None, {'mark': 'trollaltar'}),
    ('ruins', 'piece', 'The Sand Ruins', 'ruins in the lee of a crescent of rock', hollow, S, None, {'mark': 'ruins'}),
    ('hive', 'piece', 'The Hive Mound', 'the hive along a broken ridge', ridge, S, None, {'mark': 'hive'}),
    ('twilightcamp', 'piece', 'The Twilight Camp', 'the cult camp in a ring of stones', ring, S, None, {'mark': 'twilightcamp'}),
    ('scarabgate', 'piece', 'The Scarab Gate', 'the scarab wall against a great dune of rock', side, S, None, {'mark': 'scarabgate'}),
    ('hourglass', 'piece', 'The Hourglass Cave', 'the cave mouth in the lee of a crescent of rock', hollow, S, None, {'mark': 'hourglass'}),
    ('dunes', 'link', 'The Dune Sea', 'wide sand, a few rocks', flats, S, None),
    ('outcrops', 'link', 'Twin Outcrops', 'two sandstone outcrops', twin, S, None),
    ('pinnacles', 'link', 'The Pinnacles', 'pinnacles scattered over the sand', scatter, S, None),
    ('escarp', 'link', 'Broken Escarpment', 'two long rock shelves, offset', broken, S, None),
])

# ---------------- the dragon peaks ----------------
K = '#'
deck('peaks', [
    ('settle', 'settle', 'The Ashen Landing', 'the landing on cool ground, dark rock round it', settle, K, None),
    ('lair', 'lair', 'The Molten Throne', 'a horseshoe of black rock, lava in front of it', lair, K, lavas((4, 9, 1.5, 2), (18, 7, 1.5, 1.5))),
    ('dragon', 'piece', "The Dragon's Bones", 'the bones out in a wide ash field, lava pools at the side', open_piece, K, lavas((16, 15, 2, 1.5)), {'mark': 'dragon'}),
    ('forge', 'piece', 'The Embervein Forge', 'the forge against the mountain, a lava channel by it', side, K, lavas((15, 18, 2.5, 1.2)), {'mark': 'forge'}),
    ('emberaltar', 'piece', 'The Ember Altar', 'the altar in a ring of black stones, lava between', ring, K, lavas((11, 5, 1.5, 1.2)), {'mark': 'emberaltar'}),
    ('dwarfgate', 'piece', 'The Dwarven Gate', 'the gate cut into a crescent of rock', hollow, K, lavas((17, 17, 1.5, 1.5)), {'mark': 'dwarfgate'}),
    ('eggclutch', 'piece', 'The Egg Clutch', 'the clutch in the lee of a ridge, warm from the lava', ridge, K, lavas((6, 13, 1.5, 1.5)), {'mark': 'eggclutch'}),
    ('slagpit', 'piece', 'The Slag Pit', 'the pit out in a wide ash field', open_piece, K, lavas((17, 16, 1.5, 1.2)), {'mark': 'slagpit'}),
    ('blackcrag', 'piece', 'The Black Crag', 'the crag and its chain bridge against the mountain', side, K, None, {'mark': 'blackcrag'}),
    ('ashpillar', 'piece', 'The Ash Pillar', 'the pillar in a ring of black stones', ring, K, lavas((5, 16, 1.2, 1.2)), {'mark': 'ashpillar'}),
    ('lavafield', 'link', 'The Lava Field', 'open ash, lava pools all over', flats, K, lavas((10, 6, 2, 1.5), (14, 13, 2.5, 1.5), (6, 15, 1.5, 1.2))),
    ('twin', 'link', 'Twin Crags', 'two black crags, a lava pool between', twin, K, lavas((12, 6, 1.5, 1.2))),
    ('spires', 'link', 'Cinder Spires', 'spires of black rock', scatter, K, lavas((12, 4, 1.2, 1.2))),
    ('flow', 'link', 'The Lava Flow', 'two long ridges, a lava river between', broken, K, lavas((11, 11, 4, 1.4))),
    ('mount', 'link', 'The Black Mount', 'one great crag, open ash below', big, K, None),
])

# ---------------- the haunted woods ----------------
H = '#'
deck('haunted', [
    ('settle', 'settle', 'The Lantern Gate', 'the landing in a clearing, dead wood round it', settle, H, None),
    ('lair', 'lair', 'The Black Hollow', 'a horseshoe of dead wood round the boss', lair, H, None),
    ('chapel', 'piece', 'The Ruined Chapel', 'the chapel against the wood', side, H, None, {'mark': 'chapel'}),
    ('witchhut', 'piece', "The Witch's Hollow", 'the hut in the lee of a crescent of dead trees', hollow, H, None, {'mark': 'witchhut'}),
    ('graveyard', 'piece', 'The Graveyard', 'the walled graveyard in a wide clearing', open_piece, H, None, {'mark': 'graveyard'}),
    ('wraithstones', 'piece', 'The Wraith Stones', 'the stones ringed by dead trees', ring, H, None, {'mark': 'wraithstones'}),
    ('barn', 'piece', 'The Abandoned Farm', 'the barn against the wood', side, H, None, {'mark': 'barn'}),
    ('darkkeep', 'piece', 'The Dark Keep', 'the keep against the wood', side, H, None, {'mark': 'darkkeep'}),
    ('spidernest', 'piece', "The Widows' Hollow", 'the widows\' nest in the lee of a crescent of dead wood', hollow, H, None, {'mark': 'spidernest'}),  # (Duskwood's spiders, from the Highbough Wilds, 2026-12-17)
    ('darkspire', 'piece', 'The Dark Spire', 'the spire beside a long stand of dead wood', ridge, H, None, {'mark': 'darkspire'}),
    ('deadwood', 'link', 'The Dead Wood', 'two big stands of dead wood', twin, H, None),
    ('misty', 'link', 'Misty Glades', 'small stands everywhere', scatter, H, None),
    ('hollowroad', 'link', 'The Hollow Road', 'two long woods, offset', broken, H, None),
])

# ---------------- the Plaguelands ----------------
# (Its plague camp, bone pit and ritual circle came from the haunted woods with the Scourge, 2026-12-15.) Open blighted
# country: the masses are stands of dead wood and the dead orchards' rows.
def orchard(F, extra=None):  # the dead orchards: rows of small stands, the rides open between them
    m = M()
    for y in (4, 10, 16):
        for x in (3, 8, 13, 18): m.blob(x + (y % 4), y, 1.3, 1.0, F, 0.15, x)
    if extra: extra(m)
    m.at([(6, 7), (15, 13), (10, 19), (19, 7)], 'C'); return m
P = '#'
deck('plague', [
    ('settle', 'settle', "Dawn's Vigil", 'the landing on a rise of blighted grass, dead wood round it', settle, P, None),
    ('lair', 'lair', "The Lich's Barrow", 'a horseshoe of dead wood round the boss', lair, P, None),
    ('plaguecamp', 'piece', 'The Plague Camp', 'the camp out in the blight', open_piece, P, None, {'mark': 'plaguecamp'}),
    ('bonepit', 'piece', 'The Bone Pit', 'the pit beside a long stand of dead wood', ridge, P, None, {'mark': 'bonepit'}),
    ('ritual', 'piece', 'The Ritual Circle', 'the circle ringed by dead trees', ring, P, None, {'mark': 'ritual'}),
    # (The WoW zone census's, 2026-12-16: the Plaguelands' ziggurats, cauldrons, Stratholme's and Andorhal's gates, Uther's tomb, Naxxramas.)
    ('scourgespire', 'piece', 'The Scourge Ziggurat', 'the ziggurat out in the blight', open_piece, P, None, {'mark': 'scourgespire'}),
    ('cauldron', 'piece', 'The Plague Cauldron', 'the cauldron ringed by dead trees', ring, P, None, {'mark': 'cauldron'}),
    ('towngate', 'piece', 'The Fallen Gate', "a dead town's gate out on open ground", open_piece, P, None, {'mark': 'towngate'}),
    ('herotomb', 'piece', "The Hero's Tomb", 'the tomb in a ring of dead trees', ring, P, None, {'mark': 'herotomb'}),
    ('necropolis', 'piece', 'The Necropolis', 'the necropolis hanging over open ground', open_piece, P, None, {'mark': 'necropolis'}),
    ('crusade', 'piece', 'The Crimson Bastion', 'the crusade\'s walled tower on open ground', open_piece, P, None, {'mark': 'crusade'}),
    ('orchards', 'link', 'The Dead Orchards', 'rows of dead fruit trees', orchard, P, None),
    ('fields', 'link', 'The Blighted Fields', 'open blight, a few dead stands', flats, P, None),
    ('copses', 'link', 'Rotting Copses', 'small stands of dead wood everywhere', scatter, P, None),
    ('twin', 'link', 'The Two Woods', 'two big stands of dead wood', twin, P, None),
    ('rides', 'link', 'The Long Hedges', 'two long dead woods, offset', broken, P, None),
])

# ---------------- the starting zone (code name plains: Elwynn and Westfall) ----------------
G = '#'
deck('plains', [
    ('settle', 'settle', 'The Crossroads', 'the landing on open grass, copses round it', settle, G, None),
    ('lair', 'lair', 'The Barrow Hill', 'a horseshoe of rock and trees round the boss', lair, G, None),
    ('farmstead', 'piece', 'The Farmstead', 'the farmstead out on open ground (its fields round it)', open_piece, G, None, {'mark': 'farmstead'}),
    ('mill', 'piece', 'The Lumber Mill', "the outlaws' mill against the copse it cuts", side, G, None, {'mark': 'mill'}),
    ('minehead', 'piece', 'The Mine Head', "the kobolds' mine in the lee of a crescent of rock", hollow, G, None, {'mark': 'minehead'}),
    ('koboldcamp', 'piece', 'Candle Glade', 'the kobold camp beside a long broken copse', ridge, G, None, {'mark': 'koboldcamp'}),
    # (The WoW zone census's, 2026-12-16: Westfall's mill and Moonbrook, Redridge's sights folded in, Northshire, Azora; the orchard in the Old Dam's place, 2026-12-17.)
    ('windmill', 'piece', 'The Old Windmill', 'the windmill in the lee of a crescent of copse', hollow, G, None, {'mark': 'windmill'}),
    ('burntvillage', 'piece', 'The Burnt Village', 'the burnt village out on open ground', open_piece, G, None, {'mark': 'burntvillage'}),
    ('gnollcamp', 'piece', 'The Gnoll Camp', "the gnolls' camp in a ring of copses", ring, G, None, {'mark': 'gnollcamp'}),
    ('lakekeep', 'piece', 'The Lakeside Keep', 'the keep and its bridge against a rise, its lake beside it', side, G, pools((17, 12, 3, 4)), {'mark': 'lakekeep'}),
    ('orchard', 'piece', 'The Old Orchard', 'the orchard out on open grass, copses at its corners', open_piece, G, None, {'mark': 'orchard'}),
    ('abbey', 'piece', 'The Abbey', 'the abbey in the lee of a crescent of wood', hollow, G, None, {'mark': 'abbey'}),
    ('magetower', 'piece', "The Mage's Tower", 'the tower in a ring of copses', ring, G, None, {'mark': 'magetower'}),
    ('grass', 'link', 'The Long Grass', 'open grass, a few copses', flats, G, None),
    ('copses', 'link', 'Copse Country', 'copses scattered over the grass', scatter, G, None),
    ('woods', 'link', 'Twin Woods', 'two woods', twin, G, None),
    ('wood', 'link', 'The Old Wood', 'one big wood, a meadow below', big, G, None),
    # (Water for the murlocs, who keep to it (Steve, 2026-12-17): a mere in open grass, as Elwynn's Crystal Lake.)
    ('mere', 'link', 'The Crystal Mere', 'a mere in the open grass, copses about it', flats, G, pools((11, 9, 5, 3.5), (16, 12, 2.5, 2))),
])

# ---------------- the Barrens (savanna) ----------------
V = '#'
deck('barrens', [
    ('settle', 'settle', 'The Crossroads', 'the landing on the open savanna, acacias round it', settle, V, None),
    ('lair', 'lair', 'Thunder Ridge', 'a horseshoe of bluffs round the boss', lair, V, None),
    ('oasis', 'piece', 'The Oasis', "the centaurs' oasis in a ring of acacias", ring, V, None, {'mark': 'oasis'}),
    ('centaurcamp', 'piece', 'The Centaur Camp', 'the camp out on the grass', open_piece, V, None, {'mark': 'centaurcamp'}),
    ('beastbones', 'piece', 'The Great Bones', 'the bones beside a long ridge', ridge, V, None, {'mark': 'beastbones'}),
    ('waterhole', 'piece', 'The Waterhole', 'the waterhole in the lee of a crescent of bluffs', hollow, V, None, {'mark': 'waterhole'}),
    ('caravan', 'piece', 'The Wrecked Caravan', 'the caravan out on the grass', open_piece, V, None, {'mark': 'caravan'}),
    ('barrow', 'piece', 'The Barrow', 'the barrow against a rise', side, V, None, {'mark': 'barrow'}),
    ('brambleden', 'piece', 'The Bramble Den', "the quillbacks' den against a bluff", side, V, None, {'mark': 'brambleden'}),
    ('raptornest', 'piece', 'The Raptor Nest', 'the nest in a ring of rocks', ring, V, None, {'mark': 'raptornest'}),
    ('watchpost', 'piece', 'The Watch Post', 'the watch post beside a long ridge', ridge, V, None, {'mark': 'watchpost'}),
    ('flats', 'link', 'The Long Flats', 'open savanna, a few acacias', flats, V, None),
    ('scrub', 'link', 'Thornscrub', 'acacias and scrub scattered over the grass', scatter, V, None),
    ('bluffs', 'link', 'The Bluffs', 'two low bluffs, offset', broken, V, None),
])

# ---------------- Moonwood ----------------
W = '#'
deck('moonwood', [
    ('settle', 'settle', 'The Moonlit Landing', 'the landing in a glade, groves round it', settle, W, None),
    ('lair', 'lair', "The Warden's Grove", 'a horseshoe of great trees round the boss', lair, W, None),
    ('moonwell', 'piece', 'The Moonwell', 'the moonwell in a ring of trees', ring, W, None, {'mark': 'moonwell'}),
    ('furbolgden', 'piece', 'The Furbolg Den', 'the den in the lee of a grove', hollow, W, None, {'mark': 'furbolgden'}),
    ('webnest', 'piece', 'The Web Nest', 'the nest against a dark grove', side, W, None, {'mark': 'webnest'}),
    ('sentineltower', 'piece', "The Sentinels' Tower", 'the tower out in a glade', open_piece, W, None, {'mark': 'sentineltower'}),
    ('starfallruins', 'piece', 'The Starfallen Ruins', 'the ruins in a ring of trees', ring, W, None, {'mark': 'starfallruins'}),
    ('glaive', 'piece', 'The Great Glaive', 'the glaive out in a glade', open_piece, W, None, {'mark': 'glaive'}),
    ('moontree', 'piece', 'The Moon Tree', 'the great tree in the lee of a grove', hollow, W, None, {'mark': 'moontree'}),
    ('groves', 'link', 'Twin Groves', 'two great groves', twin, W, None),
    ('glades', 'link', 'Silver Glades', 'small groves everywhere', scatter, W, None),
    ('elder', 'link', 'The Elder Grove', 'one great grove, a glade below', big, W, None),
    ('aisles', 'link', 'The Aisles', 'two long groves, offset', broken, W, None),
    ('round', 'link', 'The Round Glade', 'a ring of trees round a glade', ring_link, W, None, {'max': 2}),
])

# ---------------- the pirate cove (sea to the north) ----------------
def shore(depth=7, inlet=None):
    def f(m):
        for x in range(N):
            d = depth + round(1.5 * math.sin(x * 0.5 + depth) + math.sin(x * 1.3))
            for y in range(d): m.set(x, y, 'v')
        if inlet: m.blob(inlet[0], inlet[1], inlet[2], inlet[3], 'v', 0.2)
    return f
def shore_piece(F, depth, lpos, camps, extra=None):
    def lay(_F, _e):
        m = M(); shore(depth)(m)
        m.blob(3, 17, 2, 1.5, F, 0.2).blob(19, 15, 1.5, 2, F, 0.2)
        if extra: extra(m)
        m.at([lpos], 'L'); m.at(camps, 'C'); return m
    return lay
def shore_link(F, depth, inlet, camps, masses):
    def lay(_F, _e):
        m = M(); shore(depth, inlet)(m)
        for x, y, r in masses: m.blob(x, y, r, r * 0.8, F, 0.2)
        m.at(camps, 'C'); return m
    return lay
C_ = '#'
deck('cove', [
    ('settle', 'settle', 'Smugglers Landing', 'the landing on the sand, palms round it', settle, C_, None),
    ('lair', 'lair', "The Captain's Rock", 'a horseshoe of rock and palms round the captain', lair, C_, None),
    ('wreck', 'piece', 'Wreck Beach', 'the wreck run aground on the shore', shore_piece(C_, 6, (11, 9), [(6, 11), (16, 12), (10, 16), (5, 19)]), C_, None, {'mark': 'wreck', 'edge': 'north'}),
    ('nagashrine', 'piece', 'The Naga Shrine', 'the shrine at the water, a lagoon beside it', shore_piece(C_, 7, (12, 10), [(7, 11), (16, 13), (11, 17)], pools((5, 9, 2, 1))), C_, None, {'mark': 'nagashrine', 'edge': 'north'}),
    ('jetty', 'piece', 'The Old Jetty', 'the jetty running out from the beach', shore_piece(C_, 8, (10, 10), [(5, 12), (15, 12), (11, 17)]), C_, None, {'mark': 'jetty', 'edge': 'north'}),
    ('lookout', 'piece', "The Smugglers' Lookout", 'the lookout on a rise against a rock', side, C_, None, {'mark': 'lookout'}),
    ('treasure', 'piece', 'The Buried Hoard', 'the hoard in the lee of a crescent of rock and palms', hollow, C_, None, {'mark': 'treasure'}),
    ('searuins', 'piece', 'The Drowned Ruins', 'the ruins running down into the sea', shore_piece(C_, 7, (11, 11), [(6, 12), (16, 13), (11, 17)]), C_, None, {'mark': 'searuins', 'edge': 'north'}),
    ('lighthouse', 'piece', 'The Lighthouse', 'the lighthouse on a rise against a rock', side, C_, None, {'mark': 'lighthouse'}),
    ('sharkarch', 'piece', "The Shark's Maw", 'the jaws in the lee of a crescent of rock and palms', hollow, C_, None, {'mark': 'sharkarch'}),
    ('piratelanding', 'piece', 'Redwake Landing', 'the pirates\' camp in the lee of a crescent of rock and palms', hollow, C_, None, {'mark': 'piratelanding'}),
    ('beach', 'link', 'The Long Beach', 'open sand along the sea', shore_link(C_, 7, None, [(5, 12), (16, 11), (10, 17)], [(18, 18, 2)]), C_, None, {'edge': 'north'}),
    ('inlet', 'link', 'The Inlet', 'a narrow inlet reaching in from the sea', shore_link(C_, 6, (11, 9, 2.5, 4), [(4, 11), (18, 11), (11, 18)], [(3, 18, 1.8), (19, 18, 1.5)]), C_, None, {'edge': 'north'}),
    ('cape', 'link', 'Rocky Cape', 'a rocky cape out into the sea', shore_link(C_, 8, None, [(6, 12), (16, 13), (11, 18)], [(11, 7, 2.5), (19, 19, 1.5)]), C_, None, {'edge': 'north'}),
    ('palms', 'link', 'Palm Groves', 'two palm groves', twin, C_, None),
    ('dunes', 'link', 'The Dunes', 'open sand, a few rocks', flats, C_, None),
    ('lagoon', 'link', 'The Lagoon', 'a lagoon among the sand', flats, C_, lambda m: m.blob(12, 8, 3.5, 2.5, 'v', 0.2).blob(12, 8, 5, 3.8, '~', 0.2) if False else (m.blob(12, 9, 4.5, 3.2, '~', 0.2), m.blob(12, 9, 3, 2, 'v', 0.2))),
    ('rocks', 'link', 'Tumbled Rocks', 'rocks scattered over the sand', scatter, C_, None),
])

# ---------------- the Hinterlands (the Verdant Fells: rolling hills, crags and pines, the gryphons' great crag) ----------------
def aerie(F, extra=None):  # the gryphons' aerie at the foot of a great crag filling the chunk's north half
    m = M()
    m.blob(11, 4, 9.5, 5.5, F, 0.12, 0.7).blob(3, 9, 2.5, 2, F, 0.2).blob(19, 8, 2.2, 2.5, F, 0.2, 1)
    m.blob(3, 19, 1.5, 1.5, F, 0.2)
    if extra: extra(m)
    m.at([(11, 12)], 'L'); m.at([(6, 14), (16, 14), (11, 18), (18, 19)], 'C')
    return m
def gorge(F, extra=None):  # a gorge cut across the hills, a rope bridge over it (as the canyons' Rope Bridge Gorge)
    m = M()
    for y, (x0, x1) in zip(range(8, 12), ((2, 20), (1, 20), (1, 20), (2, 20))): m.rect(x0, y, x1, y, '_')
    m.rect(10, 8, 11, 11, 'b')
    m.blob(6, 4, 1.8, 1.4, F, 0.2).blob(15, 15, 2, 1.5, F, 0.2, 1)
    if extra: extra(m)
    m.at([(3, 2), (16, 3), (3, 16), (19, 17)], 'C')
    return m
H_ = '#'
deck('hinterlands', [
    ('settle', 'settle', 'The Gryphon Landing', 'the landing on a green rise, crags and pines round it', settle, H_, None),
    ('lair', 'lair', "The Warlord's Seat", "a horseshoe of crag round the troll warlord's high seat", lair, H_, None),
    ('aerie', 'piece', 'The Aerie', "the gryphons' aerie at the foot of the great crag", aerie, H_, None, {'mark': 'aerie'}),
    ('highkeep', 'piece', 'The Highland Keep', 'the ruined keep against a crag', side, H_, None, {'mark': 'highkeep'}),
    ('stonecircle', 'piece', 'The Stone Circle', 'the circle on a hilltop ringed by crags', ring, H_, None, {'mark': 'stonecircle'}),
    ('trollterrace', 'piece', 'The Troll Terraces', 'the terraces in the lee of a crescent of crag', hollow, H_, None, {'mark': 'trollterrace'}),
    ('trollcamp', 'piece', 'The Troll Village', 'troll huts round a bonfire beside a long ridge', ridge, H_, None, {'mark': 'trollcamp'}),
    ('violetdome', 'piece', 'The Violet Dome', 'the domed ruin out on a hilltop', open_piece, H_, None, {'mark': 'violetdome'}),
    ('fells', 'link', 'The Fells', 'open fells, one big crag', big, H_, None),
    ('crags', 'link', 'Crag Country', 'crags and pines scattered over the hills', scatter, H_, None),
    ('pinewoods', 'link', 'Twin Pinewoods', 'two pinewoods on the slopes', twin, H_, None),
    ('moor', 'link', 'The High Moor', 'open moor, a few crags', flats, H_, None),
    ('ridges', 'link', 'Broken Ridges', 'two long ridges, offset', broken, H_, None),
    ('gorge', 'link', 'Gorge Bridge', 'a gorge cut across the hills, a rope bridge over it', gorge, H_, None, {'max': 2}),
])


# ---------------- The Jadeblight Weald (Felwood: black dead woods, jadefire pools) ----------------
J = '#'
DENSE.add('felwood')
deck('felwood', [
    ('settle', 'settle', 'Thornbough Glade', 'the landing in a glade, dead woods round it', settle, J, None),
    ('lair', 'lair', 'The Jadefire Throne', 'a horseshoe of black trees, jadefire pools before it', lair, J, lavas((4, 9, 1.3, 1.6), (18, 7, 1.3, 1.3))),
    ('felcircle', 'piece', 'The Fel Circle', 'the circle beside a long dead wood', ridge, J, lavas((16, 17, 1.2, 1)), {'mark': 'felcircle'}),
    ('demonportal', 'piece', 'The Demon Gate', 'the gate in the lee of a crescent of dead wood', hollow, J, None, {'mark': 'demonportal'}),
    ('corruptwell', 'piece', 'The Tainted Moonwell', 'the fouled moonwell in a ring of dead trees', ring, J, None, {'mark': 'corruptwell'}),
    ('infernalcrater', 'piece', 'The Infernal Crater', 'the crater out in a burnt clearing', open_piece, J, lavas((16, 16, 1.4, 1.1)), {'mark': 'infernalcrater'}),
    ('jadesprings', 'piece', 'The Jadefire Springs', 'the springs against a black wood, pools spilling out', side, J, lavas((15, 18, 2.2, 1.1)), {'mark': 'jadesprings'}),
    ('shadowhold', 'piece', 'The Shadow Hold', 'the hold against a black wood', side, J, None, {'mark': 'shadowhold'}),
    ('twin', 'link', 'Twin Blights', 'two dead woods, a jadefire pool between', twin, J, lavas((11, 8, 1.1, 0.9))),
    ('stands', 'link', 'The Withered Stands', 'stands of dead trees everywhere', scatter, J, None),
    ('rotwood', 'link', 'The Rotwood', 'one great dead wood, a glade below', big, J, None),
    ('pools', 'link', 'The Jadefire Pools', 'open blight, pools all over', flats, J, lavas((10, 6, 1.6, 1.2), (14, 13, 2, 1.2), (6, 15, 1.2, 1))),
    ('aisles', 'link', 'The Blighted Aisles', 'two long dead woods, offset', broken, J, None),
])

# ---------------- the Highbough Wilds, the forest (Feralas-like: deep woods, glades between) ----------------
def ruins_lair(F, extra=None):  # the ruins (17 m round) in a great glade ringed by wood, open to the south
    m = M()
    m.blob(11, 9, 10.5, 9.5, F, 0.06).blob(11, 10, 7, 6.5, '.')
    m.rect(8, 14, 14, 21, '.')
    if extra: extra(m)
    m.at([(11, 9)], 'B'); m.at([(3, 20), (19, 20), (4, 4)], 'C')
    return m
DENSE.add('forest')
deck('forest', [
    ('settle', 'settle', 'The Woodgate', 'the landing in a glade, the woods round it', settle, '#', None),
    ('lair', 'lair', 'The Old Ruins', 'the ruins in a great glade ringed by deep wood', ruins_lair, '#', None),
    ('tower', 'piece', 'The Old Tower', 'the tower in the lee of a crescent of wood', hollow, '#', None, {'mark': 'tower'}),
    ('stones', 'piece', 'The Standing Stones', 'the stones in a ring of trees', ring, '#', None, {'mark': 'stones'}),
    # (The WoW zone census's, 2026-12-16: Feralas's sights.)
    ('greatruin', 'piece', 'The Fallen Citadel', 'the citadel ruin against the wood', side, '#', None, {'mark': 'greatruin'}),
    ('ogrecamp', 'piece', 'The Ogre Camp', "the ogres' camp in the lee of a crescent of wood", hollow, '#', None, {'mark': 'ogrecamp'}),
    ('colossi', 'piece', 'The Twin Colossi', 'the two great rocks out in a wide clearing', open_piece, '#', None, {'mark': 'colossi'}),
    ('dreamgate', 'piece', 'The Dream Gate', 'the gate of trees in a ring of wood', ring, '#', None, {'mark': 'dreamgate'}),
    ('twin', 'link', 'Twin Woods', 'two great woods, a glade between', twin, '#', None),
    ('glades', 'link', 'The Glades', 'stands of trees all over', scatter, '#', None),
    ('deep', 'link', 'The Deep Wood', 'one great wood, a glade below', big, '#', None),
    ('rides', 'link', 'The Long Rides', 'two long woods, offset', broken, '#', None),
    ('meadow', 'link', 'The Meadow', 'open grass, a few copses', flats, '#', None),
    ('round', 'link', 'The Round Glade', 'a ring of wood round a glade', ring_link, '#', None, {'max': 2}),
])

TITLE = {'forest': 'the Highbough Wilds', 'cave': 'the cave', 'swamp': 'the swamp', 'snow': 'the snowfields', 'jungle': 'the jungle', 'desert': 'the desert', 'peaks': 'the dragon peaks', 'haunted': 'the haunted woods', 'plains': 'the starting zone', 'barrens': 'the Barrens', 'moonwood': 'Moonwood', 'felwood': 'the Jadeblight Weald', 'cove': 'the pirate cove', 'crater': 'the crater', 'plague': 'the Plaguelands', 'hinterlands': 'the Hinterlands'}
for z, ds in DECKS.items():
    var = z.upper() + '_CHUNKS'
    L = [f"// {TITLE[z][0].upper() + TITLE[z][1:]}'s chunks (docs/zone-chunks.md): open country, each map 22 x 22 cells (4 m each), north at the top;",
         "// chunks.ts explains the letters. Edges are open: chunks sit beside anything and the warp bends the seams away.",
         "import type { ChunkDef } from '../chunks';", '', f'export const {var}: ChunkDef[] = [']
    for d in ds:
        extra = ''.join([f", mark: '{d['mark']}'" if d.get('mark') else '', ", alt: true" if d.get('alt') else '', f", edge: '{d['edge']}'" if d.get('edge') else '', f", max: {d['max']}" if d.get('max') else ''])
        nm = d['name'].replace('"', '\\"')
        L.append(f"  {{ id: '{d['id']}', name: \"{nm}\", role: '{d['role']}'{extra}, // {d['note']}")
        L.append('    map: [')
        L += [f"      '{r}'," for r in d['map']]
        L.append('    ] },')
    L.append('];')
    open(f'src/engine/chunks/{z}.ts', 'w').write('\n'.join(L) + '\n')
print('decks', {z: len(d) for z, d in DECKS.items()})
