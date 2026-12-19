// The world: zones, each its own map. The town is a zone of its own, kept from run to run (its seed changes only with
// "Go to new town"); every other zone is laid out afresh each time you fly there. The Highbough Wilds is the forest: a path winds
// north from its flight point past camps to old ruins, side trails lead to more camps for grinding. Each biome (the cave,
// the crypt, the swamp, the desert, the snowfields, the dragon peaks, the haunted woods, the wild plains, the jungle and
// the pirate cove) is a zone as big as the forest. Only the zone you're in is laid out and drawn. Scenery is worked out cell by cell (a pure function of the zone's seed and the cell),
// which is what lets the game load it lazily as you move.
import { rand } from './rng';
import { ROAD, SPREAD, WAY_IN, ZONE_LEVEL, type EnemyType } from './tuning';
import type { Vec } from './types';
import { GRAND, SETTLEMENT, SIDE_OUT, TOWN, WALLED, gateAt, inTown, layTown, type Side, type Town } from './town';
import { giverOf } from './story';
import { QUESTS, killQuest } from './talents';
import { BIOME_LABEL, SETTLEMENT_NAME } from './names';
import { farmFields, markMobs, markRadius, placeMarks, placeMarksAt, type Mark, type MarkKind } from './landmarks';
import { CHUNK_CELLS, CHUNK_GRID, layChunks, type ChunkDef, type ChunkExit } from './chunks';
import { ZONE_PLANS, LONE, type ZonePlan } from './plans';
import { CANYON_CHUNKS } from './chunks/canyons';
import { FOREST_CHUNKS } from './chunks/forest';
import { CAVE_CHUNKS } from './chunks/cave';
import { SWAMP_CHUNKS } from './chunks/swamp';
import { SNOW_CHUNKS } from './chunks/snow';
import { JUNGLE_CHUNKS } from './chunks/jungle';
import { DESERT_CHUNKS } from './chunks/desert';
import { PEAKS_CHUNKS } from './chunks/peaks';
import { HAUNTED_CHUNKS } from './chunks/haunted';
import { PLAGUE_CHUNKS } from './chunks/plague';
import { PLAINS_CHUNKS } from './chunks/plains';
import { MOONWOOD_CHUNKS } from './chunks/moonwood';
import { FELWOOD_CHUNKS } from './chunks/felwood';
import { BARRENS_CHUNKS } from './chunks/barrens';
import { HINTERLANDS_CHUNKS } from './chunks/hinterlands';
import { COVE_CHUNKS } from './chunks/cove';
import { CRATER_CHUNKS } from './chunks/crater';

/** Which stretch of forest a point is in (its index in zone.woods), by its chunk. */
export function woodAt(z: Zone, p: Vec): number {
  const i = Math.floor((p.x + WORLD.hw) / CHUNKS.size), j = Math.floor((p.z + WORLD.hh) / CHUNKS.size);
  return z.woodOf.get(`${Math.max(0, Math.min(CHUNKS.w - 1, i))},${Math.max(0, Math.min(CHUNKS.h - 1, j))}`) ?? 0;
}
/** The default world seed (tests use it); each run in the game picks its own, so the map is new every time. */
export const WORLD_SEED = 7;
/** Size of one scenery cell in metres. */
export const CELL = 4;
/** Each zone is a grid of chunks, as Torchlight II builds its overworlds: CHUNKS.w wide by CHUNKS.h tall, each
 *  CHUNKS.size m (16 cells) square, centred on the origin, north being −z. Each run lays them out afresh. In the forest
 *  the chunks are joined by open, part-open or closed edges; chunks are big (each holds two or three camps, or a
 *  landmark), and the paths bend and the ridges wander, so the grid doesn't show. In the other zones each chunk holds a
 *  room (or, on open ground, a stretch of it) with a camp or two. */
export const CHUNKS = { w: 7, h: 6, size: 64 }; // (half the world must be whole cells: 7 × 64 / 2 = 224 m = 56 cells)
/** Cells to a chunk's side. */
const CC = CHUNKS.size / CELL;
export const WORLD = { hw: CHUNKS.w * CHUNKS.size / 2, hh: CHUNKS.h * CHUNKS.size / 2 };
/** You can't go further south than this in the forest: the camera looks north from behind you, so the world's southern
 *  edge stays out of sight. */
export const SOUTH = WORLD.hh - 16;

/** The folk who keep a fire in the middle of their camp (Steve 2026-12-15: "campfires for mobs to sit around"); beasts,
 *  the dead and spirits don't. */
const FIRE_KIN = new Set<EnemyType>(['orc', 'orccaster', 'ogre', 'ogremage', 'hobgoblin', 'gnoll', 'gnollbrute', 'gnollmystic', 'quilboar', 'troll',
  'trollaxe', 'trollhexer', 'foresttroll', 'foresttrollaxe', 'sandtroll', 'sandtrollhexer', 'bandit', 'banditmage', 'woodbandit', 'kobold', 'goblin',
  'goblincaster', 'tauren', 'taurencaster', 'trogg', 'troggcaster', 'mosscannibal', 'mossflayer', 'ironguard', 'firebinder', 'corsair', 'gunner',
  'tribal', 'raider', 'pactwarlock', 'pactenforcer', 'centaur', 'centaurbrute', 'centaurcaster', 'witchdoctor', 'icetroll', 'icetrollhexer', 'crusader', 'inquisitor', 'buccaneer', 'magus'] as EnemyType[]);
/** Whether a camp has a fire in its middle (a fire pit the view lights and the sound crackles round). */
export const campFire = (c: CampDef) => !c.boss && !c.cave && c.area === undefined && c.enemies.some(t => FIRE_KIN.has(t));

export interface CampDef { id: number; x: number; z: number; enemies: EnemyType[]; tier: number; boss?: boolean; side?: boolean; cave?: boolean; area?: number; lone?: boolean } // lone: a quiet slot's few wanderers (plans.ts LONE, not SPREAD.count); area: one of a mob area's lone wanderers (spreadCamps), its chunk


/** A piece of scenery. `r` is its collision radius (0 = walk through). `kind` names a model in public/models/props. */
export interface Prop { kind: string; x: number; z: number; rot: number; scale: number; r: number; sy?: number } // sy: squash the height (low walls)

export interface Zone {
  /** Which zone this is (the forest, the Highbough Wilds, or a biome), and its name for this run. */
  kind: ZoneKind; name: string;
  /** Where you arrive: the forest's town gate, or a biome's flight point. */
  start: Vec;
  /** The flight master: where he stands and faces (in the forest's town, or by a biome's flight point). Speak to him to
   *  fly to another zone; flying in, you land beside him. */
  flight: { at: Vec; face: number; land: Vec; roost?: { at: Vec; face: number } };
  paths: Vec[][]; // the paths between the forest's chunks, then the trails to the areas' mouths
  camps: CampDef[];
  ruins: { x: number; z: number; r: number };
  dungeons: Cave[]; // the cave, the crypt, the swamp, the desert, the snowfields, the peaks, the haunted woods, the plains and the jungle
  /** Where the adventure starts: the town's main gate opens onto the forest, or onto the way into one of the areas. */
  startIn: DungeonKind | 'forest';
  /** Your city (in its own zone), or the settlement where you land in a wild one (and its pieces by cell). */
  town: Town | null;
  /** How much of the grid the zone really is (the city: its walls and the forest round them), for the maps; none: all of it. */
  bounds?: { x0: number; z0: number; x1: number; z1: number };
  townCells: Map<string, Prop[]>;
  /** The separate stretches of forest (chunks touching side to side, the town's chunk with the one its main gate opens
   *  onto), each with its own name; `woodOf` is each forest chunk's (`i,j`) stretch. */
  woods: { name: string }[];
  /** Where each boss waits for his quest: the forest's in the ruins, each area's in its far room. */
  lairs: Partial<Record<ZoneKind, Vec>>;
  woodOf: Map<string, number>;
  /** Which chunk is which ('forest' or an area), [column][row], and the borders between forest chunks that aren't
   *  open: ridges of rock (with a gap in the middle when `gap`). */
  chunks: (DungeonKind | 'forest')[][];
  ridges: { a: Vec; b: Vec; pts: Vec[]; gap: boolean }[]; // pts: the ridge as it wanders (a to b)
  siteCells: Map<string, Prop[]>;
  /** A wild zone's landmarks (landmarks.ts), and the cells of their ground, which its own scattered scenery leaves to them. */
  marks?: Mark[]; siteClear?: Set<string>;
  /** A planned zone's ways out on foot to its neighbours (plans.ts): walk into `at` and you're off to `to`. */
  exits?: ChunkExit[];
}

/** The areas (the cave, the crypt, the swamp, the desert, the snowfields, the dragon peaks, the haunted woods, the wild
 *  plains and the jungle): each fills a 2 × 2 block of chunks, walled in, with two
 *  mouths on its edges where it meets the forest (`entrance` the one nearer the start). A trail leaves the forest's
 *  paths for each mouth, and a passage carries on from it to the rooms inside, joined by tunnels. */
export type DungeonKind = 'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood';
/** The zones: the forest (The Highbough Wilds, with the town) and each biome, in the order the flight master lists them. */
export type WildKind = DungeonKind; // (The Highbough Wilds, 'forest', a zone like the rest since 2026-12-16)
export type ZoneKind = WildKind | 'town';
/** The zones out in the wild (the town's flight master lists these). */
const SEED_ORDER: WildKind[] = ['forest', 'plains', 'cave', 'swamp', 'crypt', 'desert', 'haunted', 'jungle', 'snow', 'peaks', 'cove', 'canyons', 'moonwood', 'crater', 'plague', 'hinterlands', 'barrens', 'felwood'];
/** The zones you can fly to. (The crypt, a graveyard last, is folded into the haunted woods (Steve, 2026-12-14): its
 *  dead live there and its graveyard is one of their landmarks. The cave went too (Steve, 2026-12-16): its mobs and
 *  landmarks live in Highbough, the red canyons and the haunted woods. Both keep their places in SEED_ORDER so every
 *  other zone's, and your city's, seed stays put.) */
export const ZONES: WildKind[] = SEED_ORDER.filter(k => k !== 'crypt' && k !== 'cave'); // (a new zone goes on the end: each zone's seed comes from its place here)
/** A zone's seed is the run's seed plus its place in ZONES times this (the run's seeds stay under it), so everything
 *  that takes a world seed (scenery, collisions, the view) works on whichever zone you're in. */
export const ZONE_STRIDE = 1 << 24;
export const zoneSeed = (seed: number, kind: ZoneKind) => runSeed(seed) + KINDS.indexOf(kind) * ZONE_STRIDE;
export const zoneKind = (seed: number): ZoneKind => KINDS[Math.floor(seed / ZONE_STRIDE)] ?? 'forest';
const KINDS: ZoneKind[] = [...SEED_ORDER, 'town']; // (every zone, for their seeds)
/** A seed's own part (under ZONE_STRIDE), whichever zone it's for. */
export const runSeed = (seed: number) => (seed >= ZONE_STRIDE ? seed % ZONE_STRIDE : seed);
export interface Cave {
  kind: DungeonKind; name: string;
  box: Box; // its cells
  mouths: { at: Vec; dir: Vec }[]; // on its edge (just outside), and the way in (a unit step)
  entrance: Vec; exit: Vec; // (the two mouths)
  start: Vec; end: Vec; // the passages' first cells inside
  rooms: { x: number; z: number; w: number; h: number }[]; // in cells (x, z the top-left cell)
  open: Set<string>; // open cells, as "cx,cz"
  torches: Vec[];
  water: Set<string>; // the swamp's open cells that are shallow water, and the cove's shallows (walkable; the others are mud, grass or sand)
  lava: Set<string>; // the dragon peaks' pools of lava, and the cove's sea: cells inside that aren't open (you can't walk on them)
  sea?: ('n' | 's' | 'e' | 'w')[]; // the sides the cove's sea lies along, on out to the horizon
  built: Set<string>; // the cove's shacks: cells taken by a building (solid, left bare of wall scenery)
  /** The zone's second country, by cell (Steve, 2026-12-14): the wild plains' highlands (Arathi, the Hinterlands), the
   *  red canyons' Desolace. Big soft patches over about two fifths of the ground: `altCountry`. */
  alt?: Set<string>;
  /** A wooded zone's woods (`WOODED`; Steve, 2026-12-18: "the character should be able to run through the trees"): rock
   *  cells that are woods, not the rim round the zone or the highlands' crags, walked through as open ground. */
  woods?: Set<string>;
  /** The wild plains' farmland (Steve, 2026-12-15: "its own chunk, that gracefully changes to the rest of the zone"):
   *  one big lowland stretch round (x, z), r m across to where it starts to fray, its cells (the edge dithered into the
   *  grass), holding every harvest golem camp and the farmstead: `farmCountry`. */
  farm?: { cells: Set<string>; x: number; z: number; r: number };
  /** A zone laid out from hand-built chunks (chunks.ts): its roads (cells drawn as road), its chasms (also in `lava`, so
   *  not walkable: drawn as deep gorges by the view), the bridges over them, and which chunk is where. */
  road?: Set<string>; chasm?: Set<string>;
  bridges?: { x: number; z: number; rot: number; len: number; cells: string[] }[];
  chunks?: { origin: { cx: number; cz: number }; placed: { id: string; name: string; i: number; j: number; named?: boolean }[] };
  /** The Hinterlands' great crag behind the gryphons' aerie (round the aerie landmark, m): its solid cells drawn as grey
   *  pinnacles rather than the pines of the zone's other crags. */
  peak?: { x: number; z: number; r: number };
}
/** The zones whose woods you run through (Steve, 2026-12-18: the Goldmeadows first, then every forested zone): the
 *  Goldmeadows, the Highbough Wilds, Moonwood (Mistvale), the haunted woods (Duskpine), the jungle and the Jadeblight Weald. */
export const WOODED: DungeonKind[] = ['plains', 'forest', 'moonwood', 'haunted', 'jungle', 'felwood'];
/** Trees (not rocks, columns or ruins): in a wooded zone, they never block you. */
const TREE_KIND = /^(un_(oak|birch|pine|dead|willow)|mw_(oak|pine|willow)|hw_(dead|pine)|fw_dead|lm_feltree|sw_(palm|bamboo)|f_tree|tree_)/;
/** How much bigger each wild zone's trees are drawn than the packs make them, to match the WoW zone it stands for
 *  (Steve, 2026-12-19: "match every one of our zones to the equivalent WoW zone in terms of environment"): WoW's trees
 *  stand many times a player's height, crowns over the camera, trunks thick, and far fewer of them, so a wood reads as
 *  trunks and floor under a high canopy rather than a wall of crowns at eye level. Each zone's own, from its WoW
 *  screenshots (docs/environment.md). */
export const TREE_GROW: Partial<Record<DungeonKind, number>> = {
  plains: 2.4, haunted: 2.6, barrens: 2.2, moonwood: 2.8, canyons: 2, swamp: 2.4, jungle: 2.6, cove: 1.3, hinterlands: 2.4,
  forest: 1.6, desert: 1.6, crater: 1.9, peaks: 1.5, felwood: 1.6, snow: 2.4, plague: 2.2,
};
/** The scenery that grows with `TREE_GROW`: the trees, palms, tree ferns and big cacti. */
const GROWN = /^(un_(oak|birch|pine|dead|willow)|mw_(oak|pine|willow)|hw_(dead_[lm]|pine)|fw_dead_l|lm_feltree|lm_tree_fern|sw_(palm|bamboo)|f_tree|tree_|sv_(acacia|dead)|dl_dead|pl_(dead|orchard)(_b)?$|fe_(oak|willow)|sn_pine|pk_palm|ds_cactus)/;
/** A cell's scenery with its zone's trees grown (`TREE_GROW`). Where you walk among them (a wooded zone's woods and
 *  glades, or a lone tree out on open ground) each grows the whole way and they thin by the square of it (dropped by a
 *  hash of where each stands, so the same ones every time), so the canopy covers about as much, high over you; the
 *  walls of a zone you can't walk through are left as they were (grown, they hung over the camera as it swung round,
 *  and thinned, they'd open gaps onto ground you can't reach). A lone tree's trunk widens to walk round, and one you walk among is drawn with its trunk drawn out too
 *  (`tall_<kind>`: ui/world.ts lifts its crown clear of the camera, as WoW's). */
/** Grass, flowers and low ferns sized to the hero (about 1.65 m, short in the leg) as WoW's are to theirs: grass to his
 *  knee or shin, flowers about his ankle, a fern to his waist (Steve 2026-12-19: "the grass looks quite tall compared to
 *  our character"). The ground cover is sized the same way (ui/cover.ts SIZE). */
const LOW_FIT: [RegExp, number][] = [[/(^|_)(grass|flower)(_|$)/, 0.55], [/^lm_fern_low$/, 0.65], [/^sw_mush_[34]$/, 0.6], [/^sw_reed_[23]$/, 0.7]];
const fitLow = (props: Prop[]): Prop[] => props.map(q => { const f = LOW_FIT.find(([re]) => re.test(q.kind)); return f ? { ...q, scale: q.scale * f[1] } : q; });
function grow(z: Zone, dg: Cave | undefined, cx: number, cz: number, props: Prop[]): Prop[] {
  const g = TREE_GROW[z.kind as DungeonKind];
  if (!g || !dg) return props;
  const wall = !dg.open.has(`${cx},${cz}`) && !dg.woods?.has(`${cx},${cz}`), k = wall ? 1 : g, keep = wall ? 1 : 2.2 / (g * g);
  return props.flatMap(q => {
    if (!GROWN.test(q.kind)) return [q];
    const h = Math.abs(Math.sin(q.x * 12.9898 + q.z * 78.233) * 43758.5453) % 1;
    return h < keep ? [{ ...q, kind: wall || /^(ds_cactus|lm_tree_fern|sw_|pk_palm|lm_feltree)/.test(q.kind) ? q.kind : `tall_${q.kind}`, scale: q.scale * k * (0.85 + (h / keep) * 0.3), r: q.r ? q.r * Math.sqrt(k) : 0 }] : [];
  });
}
/** The zones laid out from hand-built chunks (Steve, 2026-12-16: every wild zone), and their decks; the crypt (no longer flown to) is still `layCave`'s. */
const CHUNK_DECKS: Partial<Record<DungeonKind, ChunkDef[]>> = { forest: FOREST_CHUNKS, canyons: CANYON_CHUNKS, cave: CAVE_CHUNKS, swamp: SWAMP_CHUNKS, snow: SNOW_CHUNKS, jungle: JUNGLE_CHUNKS, desert: DESERT_CHUNKS, peaks: PEAKS_CHUNKS, haunted: HAUNTED_CHUNKS, plains: PLAINS_CHUNKS, moonwood: MOONWOOD_CHUNKS, felwood: FELWOOD_CHUNKS, cove: COVE_CHUNKS, crater: CRATER_CHUNKS, plague: PLAGUE_CHUNKS, hinterlands: HINTERLANDS_CHUNKS, barrens: BARRENS_CHUNKS };
/** A box of scenery cells (inclusive). */
export interface Box { cx0: number; cx1: number; cz0: number; cz1: number }
const inBox = (b: Box, p: Vec) => p.x >= b.cx0 * CELL && p.x < (b.cx1 + 1) * CELL && p.z >= b.cz0 * CELL && p.z < (b.cz1 + 1) * CELL;
export const cellInBox = (b: Box, cx: number, cz: number) => cx >= b.cx0 && cx <= b.cx1 && cz >= b.cz0 && cz <= b.cz1;
/** Which area a point is in (if any). */
export const dungeonAt = (z: Zone, p: Vec) => z.dungeons.find(d => inBox(d.box, p));
/** How far into its area a point is (0 at its edge): the light and haze change over the first few metres in. */
export const depthIn = (d: Cave, p: Vec) => Math.max(0, Math.min(p.x - d.box.cx0 * CELL, (d.box.cx1 + 1) * CELL - p.x, p.z - d.box.cz0 * CELL, (d.box.cz1 + 1) * CELL - p.z));
/** How far a point is from an area's box (0 inside it). */
const boxDist = (b: Box, p: Vec) => Math.hypot(Math.max(b.cx0 * CELL - p.x, 0, p.x - (b.cx1 + 1) * CELL), Math.max(b.cz0 * CELL - p.z, 0, p.z - (b.cz1 + 1) * CELL));

/** The zones laid out lately (the town and the last few flown to: older ones are forgotten, scenery and all). */
const cached = new Map<number, Zone>();
const KEEP_ZONES = 4;
let lastSeed = -1, lastZone: Zone | null = null;

/** What camps hold, by how far along the zone they are (0 near the start, 1 by the ruins). Highbough is Feralas now
 *  (Steve, 2026-12-15): Oldbough treant groves, Gordunni-style ogre camps (a twinmage among the bigger ones), Woodpaw-style gnoll
 *  packs (scavengers, then spirithowlers and maulers), orc warbands (grunts and a doomcaller) with the wolves they keep,
 *  Mossjaw troll war bands (headhunters and axe throwers) from the second tier on, flocks of Duskplume hippogryphs
 *  (Feralas's Frayfeathers) and Glimmerwing faerie dragons (its sprite darters), both moved from Mistvale, and its wolf
 *  packs on their own. the Redmask outlaws went to the starting zone; the goblin crews and their shredders went
 *  to the red canyons (Venture Co.). (Each mob kind keeps to one zone unless it'd be odd missing from more: Steve, 2026-12-14.) */
// (2026-12-16, from the cave: Shadeweb Widows in twos to fives at the Widows' Hollow; its kobolds went on to the starting zone.)
// (2026-12-17, mobs checked against WoW: its orcs went to the swamp and the dragon peaks and its Mossjaw trolls to the
// Hinterlands alone, Feralas having neither; Rimehorn Yetis came in, as Feralas's Feral Scar yetis; its widows went to the haunted woods.)
const TIERS: EnemyType[][][] = [
  [['treant', 'treant'], ['ogre'], ['wolf', 'wolf', 'wolf'], ['gnoll', 'gnoll', 'gnoll'], ['hippogryph', 'hippogryph'], ['faerie', 'faerie'], ['treant', 'treant'], ['yeti'], ['gorilla', 'gorilla']],
  [['treant', 'treant', 'treantcaster'], ['wolf', 'wolf', 'wolf'], ['ogre', 'ogre'], ['ogre', 'ogremage'], ['gnoll', 'gnoll', 'gnoll', 'gnollmystic'], ['hippogryph', 'hippogryph', 'hippogryph'], ['faerie', 'faerie', 'faerie'], ['yeti', 'yeti'], ['gorilla', 'gorilla', 'gorilla'], ['silverback', 'gorilla']],
  [['treant', 'treant', 'treantcaster'], ['treant', 'treantcaster', 'treantcaster'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre'], ['wolf', 'wolf', 'wolf', 'wolf'], ['gnollbrute', 'gnoll', 'gnoll', 'gnollmystic'], ['hippogryph', 'hippogryph', 'hippogryph'], ['faerie', 'faerie', 'faerie'], ['yeti', 'yeti'], ['silverback', 'gorilla', 'gorilla'], ['gorilla', 'gorilla', 'gorilla']],
  [['treant', 'treant', 'treantcaster', 'treantcaster'], ['treant', 'treant', 'treant', 'treantcaster'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre', 'ogre', 'ogremage'], ['wolf', 'wolf', 'wolf', 'wolf', 'wolf'], ['gnollbrute', 'gnoll', 'gnoll', 'gnoll', 'gnollmystic', 'gnollmystic'], ['hippogryph', 'hippogryph', 'hippogryph', 'hippogryph'], ['faerie', 'faerie', 'faerie', 'faerie'], ['yeti', 'yeti', 'yeti'], ['silverback', 'gorilla', 'gorilla', 'gorilla'], ['silverback', 'silverback']],
];
// (Steve, 2026-12-14: only mobs rebuilt WoW-style go in camps; the tables below hold just those. The older mobs the comments
// still name (rats, frogs, pirates, snowlings...) are out until rebuilt: docs/mechanics.md lists them.)
// The cave (no longer flown to, Steve, 2026-12-16: a whole zone of cave with a settlement in it was odd; its kobolds,
// rockcallers and spiders went to Highbough, its troggs and Cragfist Elementals to the red canyons, its bats to the haunted woods): rats, spiders and bat flocks (Gloomfang Bats, Pallid Nightwings among the later ones) in the dark, mushnubs and spiked oozes in the damp, and kobold diggers (candles on their heads, pickaxes in hand) in gangs among the rocks, rockcallers among the later ones, and Cragfist Elementals (living stone) in ones, twos and threes further in, and trogg bands (Gravelback Skullbashers, geomancers among the later ones; two bands in the later tiers).
const MINE_TIERS: EnemyType[][][] = [
  [['kobold', 'kobold', 'kobold'], ['spider', 'spider'], ['bat', 'bat', 'bat'], ['kobold', 'kobold', 'kobold', 'kobold'], ['spider', 'spider', 'spider'], ['kobold', 'kobold', 'kobold'], ['trogg', 'trogg', 'trogg']],
  [['kobold', 'kobold', 'rockcaller'], ['spider', 'spider', 'spider'], ['bat', 'bat', 'bat', 'bat'], ['kobold', 'kobold', 'kobold', 'rockcaller'], ['rockelemental'], ['spider', 'spider', 'spider', 'spider'], ['kobold', 'kobold', 'kobold', 'kobold'], ['trogg', 'trogg', 'trogg', 'troggcaster']],
  [['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller'], ['spider', 'spider', 'spider', 'spider'], ['nightwing', 'bat', 'bat', 'bat'], ['kobold', 'kobold', 'kobold', 'rockcaller', 'rockcaller'], ['rockelemental', 'rockelemental'], ['spider', 'spider', 'spider', 'spider', 'spider'], ['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller'], ['trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster']],
  [['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller', 'rockcaller'], ['spider', 'spider', 'spider', 'spider', 'spider'], ['nightwing', 'bat', 'bat', 'bat', 'bat'], ['nightwing', 'nightwing'], ['spider', 'spider', 'spider', 'spider'], ['rockelemental', 'rockelemental'], ['rockelemental', 'rockelemental', 'rockelemental'], ['kobold', 'kobold', 'kobold', 'kobold', 'kobold', 'rockcaller'], ['kobold', 'kobold', 'kobold', 'rockcaller', 'rockelemental'], ['trogg', 'trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['trogg', 'trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster']],
];
// The swamp (Mirejaw Crocolisks in twos and threes in every tier; Bogscale Adders in twos and threes, a hooded Bogscale Serpent
// with them, in every tier): frogs in the reeds, wasps over the water, snakes in the mud, Bog Oozes in twos and threes in every tier (its Tar Oozes moved to the crater, 2026-12-16), mirefin shoals, and
// murloc shoals (shorerunners with spears, a tideseer or two among the later ones).
// (2026-12-17: orc war bands, grunts and doomcallers, as the Wetlands' Dragonmaw.)
const SWAMP_TIERS: EnemyType[][][] = [
  [['murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'tideseer'], ['murloc', 'murloc', 'murloc'], ['crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk'], ['ooze', 'ooze'], ['ooze', 'ooze'], ['snake', 'snake'], ['serpent', 'snake'], ['orc', 'orc'], ['fencreeper'], ['whelp', 'whelp', 'whelp'], ['raptor', 'raptor', 'raptor']],
  [['murloc', 'murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'murloc', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'tideseer', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc', 'murloc'], ['crocolisk', 'crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk'], ['ooze', 'ooze', 'ooze'], ['snake', 'snake', 'snake'], ['serpent', 'snake', 'snake'], ['orc', 'orc', 'orccaster'], ['fencreeper', 'fencreeper'], ['drake', 'whelp', 'whelp'], ['whelp', 'whelp', 'whelp', 'whelp'], ['raptor', 'raptor', 'raptor']],
  [['murloc', 'murloc', 'murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'murloc', 'murloc', 'tideseer'], ['murloc', 'murloc', 'murloc', 'tideseer', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc', 'murloc', 'tideseer'], ['crocolisk', 'crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk', 'crocolisk'], ['ooze', 'ooze', 'ooze'], ['snake', 'snake', 'snake'], ['serpent', 'serpent'], ['serpent', 'snake', 'snake'], ['orc', 'orc', 'orc', 'orccaster'], ['fencreeper', 'fencreeper'], ['drake', 'whelp', 'whelp', 'whelp'], ['raptor', 'raptor', 'raptor', 'raptor']],
  [['murloc', 'murloc', 'murloc', 'murloc', 'murloc', 'murloc'], ['murloc', 'murloc', 'murloc', 'murloc', 'tideseer', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc', 'murloc', 'tideseer'], ['murloc', 'murloc', 'murloc', 'tideseer', 'tideseer', 'tideseer'], ['murloc', 'murloc', 'murloc', 'murloc', 'murloc', 'murloc', 'tideseer'], ['crocolisk', 'crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk', 'crocolisk'], ['crocolisk', 'crocolisk', 'crocolisk'], ['snake', 'snake', 'snake'], ['serpent', 'serpent', 'snake'], ['serpent', 'snake', 'snake'], ['orc', 'orc', 'orc', 'orccaster', 'orccaster'], ['fencreeper', 'fencreeper'], ['drake', 'drake', 'whelp', 'whelp'], ['raptor', 'raptor', 'raptor', 'raptor']],
];
// The crypt: the dead, bare bones and gnawing (skeletons of every kind and ghoul packs; its zombies and spirits are the haunted woods').
const CRYPT_TIERS: EnemyType[][][] = [
  [['minion', 'minion', 'minion'], ['minion', 'minion', 'archer'], ['ghoul', 'ghoul', 'minion'], ['minion', 'minion', 'minion', 'minion'], ['ghoul', 'ghoul', 'ghoul']],
  [['minion', 'minion', 'archer', 'skelmage'], ['ghoul', 'ghoul', 'minion', 'archer'], ['brute', 'minion', 'minion'], ['archer', 'archer', 'minion', 'minion'], ['ghoul', 'ghoul', 'ghoul', 'ghoul'], ['skelmage', 'minion', 'minion', 'minion']],
  [['brute', 'minion', 'minion', 'archer'], ['ghoul', 'ghoul', 'skelmage', 'skelmage'], ['archer', 'archer', 'archer', 'brute'], ['minion', 'minion', 'minion', 'archer', 'skelmage'], ['ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul'], ['brute', 'ghoul', 'ghoul', 'ghoul']],
  [['brute', 'brute', 'skelmage'], ['ghoul', 'ghoul', 'archer', 'skelmage', 'brute'], ['skelmage', 'skelmage', 'archer', 'archer'], ['brute', 'ghoul', 'ghoul', 'ghoul'], ['ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul', 'brute']],
];
// The snowfields: leper gnome gangs (spanner-swinging scrappers, then radguards in rad suits and a sparkwright or two),
// grizzlies in pairs and threes, and Rimehorn Yetis in twos and threes (a lone one at first).
// (2026-12-17: furbolg dens, as Winterspring's Winterfall, and Cliffwing Chimaeras from the red canyons, as Winterspring's.)
const SNOW_TIERS: EnemyType[][][] = [
  [['gnome', 'gnome', 'gnome'], ['bear', 'bear'], ['yeti'], ['gnome', 'gnome', 'gnome', 'gnome'], ['gnome', 'gnome', 'sparkwright'], ['yeti', 'yeti'], ['bear', 'bear'], ['icetroll', 'icetroll', 'icetrollhexer'], ['furbolg', 'furbolg'], ['chimaera'], ['frostsaber', 'frostsaber'], ['moonkin', 'moonkin']],
  [['gnome', 'gnome', 'radguard', 'sparkwright'], ['bear', 'bear'], ['yeti', 'yeti'], ['yeti', 'yeti'], ['gnome', 'gnome', 'gnome', 'gnome'], ['gnome', 'gnome', 'gnome', 'sparkwright'], ['bear', 'bear', 'bear'], ['gnome', 'gnome', 'radguard'], ['icetroll', 'icetroll', 'icetroll', 'icetrollhexer'], ['furbolg', 'furbolg', 'furbolgshaman'], ['chimaera', 'chimaera'], ['frostsaber', 'frostsaber'], ['frostsaber', 'frostsaber', 'frostsaber'], ['moonkin', 'moonkin', 'moonkincaster']],
  [['gnome', 'gnome', 'radguard', 'sparkwright', 'sparkwright'], ['bear', 'bear', 'bear'], ['yeti', 'yeti', 'yeti'], ['yeti', 'yeti'], ['gnome', 'gnome', 'gnome', 'gnome', 'radguard'], ['radguard', 'radguard', 'gnome', 'gnome'], ['bear', 'bear', 'bear'], ['gnome', 'gnome', 'gnome', 'sparkwright', 'sparkwright'], ['icetroll', 'icetroll', 'icetroll', 'icetrollhexer', 'icetrollhexer'], ['furbolg', 'furbolg', 'furbolg', 'furbolgshaman'], ['chimaera', 'chimaera'], ['frostsaber', 'frostsaber', 'frostsaber'], ['frostsaber', 'frostsaber'], ['moonkin', 'moonkin', 'moonkin', 'moonkincaster']],
  [['gnome', 'gnome', 'radguard', 'radguard', 'sparkwright', 'sparkwright'], ['bear', 'bear', 'bear'], ['yeti', 'yeti', 'yeti'], ['yeti', 'yeti', 'yeti'], ['bear', 'bear', 'bear', 'bear'], ['gnome', 'gnome', 'gnome', 'gnome', 'gnome', 'radguard'], ['radguard', 'radguard', 'radguard', 'sparkwright'], ['gnome', 'gnome', 'gnome', 'gnome', 'sparkwright', 'sparkwright'], ['icetroll', 'icetroll', 'icetroll', 'icetroll', 'icetrollhexer', 'icetrollhexer'], ['furbolg', 'furbolg', 'furbolg', 'furbolgshaman', 'furbolgshaman'], ['chimaera', 'chimaera', 'chimaera'], ['frostsaber', 'frostsaber', 'frostsaber'], ['moonkin', 'moonkin', 'moonkin', 'moonkincaster', 'moonkincaster']],
];
// The desert: vulture flocks (rocs among them further in), bandit gangs, pricklings among the cacti, thornhulks, Dustmane troll
// war parties (headhunters with a hexer or two), and Sandsting Scorpids in twos, threes and fours; Sandhive silithid swarms (drones, stingers over them, a reaver leading the bigger ones from the second tier on); Dustwhirl air elementals in twos and threes from the second tier on.
// (2026-12-17, Steve: ogre camps, as Tanaris's Dunemaul ogres round their ruins.)
const DESERT_TIERS: EnemyType[][][] = [
  [['bandit', 'bandit', 'bandit'], ['scorpid', 'scorpid'], ['vulture', 'vulture', 'vulture'], ['bandit', 'bandit', 'bandit', 'bandit'], ['scorpid', 'scorpid', 'scorpid'], ['silithid', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithid'], ['ogre'], ['hyena', 'hyena', 'hyena']],
  [['bandit', 'bandit', 'bandit', 'bandit'], ['sandtroll', 'sandtroll', 'sandtroll'], ['sandtroll', 'sandtroll', 'sandtrollhexer'], ['scorpid', 'scorpid', 'scorpid'], ['vulture', 'vulture', 'vulture', 'vulture'], ['airelemental', 'airelemental'], ['bandit', 'bandit', 'bandit', 'bandit', 'bandit'], ['silithid', 'silithid', 'silithid', 'silithidwasp'], ['silithidreaver', 'silithid', 'silithid'], ['ogre', 'ogre'], ['ogre', 'ogremage'], ['hyena', 'hyena', 'hyena', 'hyena']],
  [['bandit', 'bandit', 'bandit', 'bandit', 'bandit'], ['sandtroll', 'sandtroll', 'sandtroll', 'sandtrollhexer'], ['scorpid', 'scorpid', 'scorpid', 'scorpid'], ['vulture', 'vulture', 'vulture', 'vulture'], ['roc', 'vulture', 'vulture'], ['airelemental', 'airelemental', 'airelemental'], ['sandtroll', 'sandtroll', 'sandtroll', 'sandtroll'], ['bandit', 'bandit', 'bandit', 'bandit'], ['silithidreaver', 'silithid', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithidwasp'], ['silithid', 'silithid', 'silithid', 'silithidwasp'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre'], ['hyena', 'hyena', 'hyena', 'hyena', 'hyena']],
  [['bandit', 'bandit', 'bandit', 'bandit', 'bandit'], ['sandtroll', 'sandtroll', 'sandtroll', 'sandtrollhexer'], ['bandit', 'bandit', 'bandit', 'bandit', 'bandit', 'bandit'], ['sandtroll', 'sandtroll', 'sandtroll', 'sandtrollhexer', 'sandtrollhexer'], ['scorpid', 'scorpid', 'scorpid', 'scorpid'], ['roc', 'vulture', 'vulture', 'vulture'], ['roc', 'roc'], ['airelemental', 'airelemental', 'airelemental'], ['silithidreaver', 'silithidreaver', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithidwasp', 'silithid'], ['silithidreaver', 'silithid', 'silithid', 'silithidwasp'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre', 'ogre', 'ogremage'], ['hyena', 'hyena', 'hyena', 'hyena', 'hyena']],
];

// The dragon peaks: whelps, drakes and fire elementals (Ember Elementals, Magma Behemoths further in) among the lava, drakonid broodguards with the drakes further
// in, and Embervein dwarves (ironguards, firebinders among them, a Magma Behemoth at their side further in). (Their harpies moved to the canyons, 2026-12-14.)
// (2026-12-17: orc war bands, as the Burning Steppes' Blackrock orcs.)
const PEAKS_TIERS: EnemyType[][][] = [
  [['blackwhelp', 'blackwhelp', 'blackwhelp'], ['golemling', 'golemling'], ['blackwhelp', 'blackwhelp', 'golemling'], ['ironguard', 'ironguard'], ['orc', 'orc'], ['ogre']],
  [['blackdrake', 'blackwhelp', 'blackwhelp'], ['golemling', 'golemling', 'golemling'], ['blackwhelp', 'blackwhelp', 'blackwhelp', 'blackwhelp'], ['ironguard', 'ironguard', 'firebinder'], ['orc', 'orc', 'orccaster'], ['ogre', 'ogre'], ['ogre', 'ogremage']],
  [['blackdrake', 'blackwhelp', 'blackwhelp', 'blackwhelp'], ['golem', 'golemling', 'golemling'], ['blackdrakonid', 'blackdrakonid', 'blackflamecaller', 'blackwhelp'], ['ironguard', 'ironguard', 'ironguard', 'firebinder'], ['golem', 'ironguard', 'firebinder'], ['orc', 'orc', 'orc', 'orccaster'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre']],
  [['blackdrake', 'blackdrake', 'blackwhelp', 'blackwhelp'], ['golem', 'golemling', 'golemling'], ['blackdrake', 'blackdrakonid', 'blackdrakonid', 'blackflamecaller'], ['blackdrakonid', 'blackdrakonid', 'blackflamecaller', 'blackflamecaller'], ['ironguard', 'ironguard', 'firebinder', 'firebinder'], ['golem', 'ironguard', 'ironguard', 'firebinder'], ['orc', 'orc', 'orc', 'orccaster', 'orccaster'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre', 'ogre', 'ogremage']],
];
// The haunted woods (Duskwood and Silverpine since the Plaguelands took the Scourge, Steve 2026-12-15): skeleton bands
// (Raven Hill's, shared with the Plaguelands) and the deathless (the free risen dead: wardens with cleavers,
// deathstalkers with daggers, a plaguebrewer or two among the later ones); worg packs and Grimhowl worgen bands
// (rippers, a nightcaller or two among the later ones) in every tier, as Silverpine's and Duskwood's. (Its zombies,
// ghouls, banshees, necromancers, abominations, gargoyles, crypt fiends, grubs, plague beasts and Mossrot trolls went to the
// Plaguelands with the Scourge; its ghosts and witches wait to be rebuilt.)
// Gloomfang Bat flocks (Pallid Nightwings among the later ones) in every tier (2026-12-16, from the cave: as Duskwood's and Tirisfal's bats).
// (2026-12-17: Shadeweb Widows, as Duskwood's spiders, at the Widows' Hollow; the bat flocks put back in its camps.)
// (2026-12-17, Steve: the Mournveil banshees moved here from the Plaguelands, as Silverpine's.)
const HAUNTED_TIERS: EnemyType[][][] = [
  [['minion', 'minion', 'minion'], ['archer', 'archer', 'minion'], ['gravewarden', 'gravewarden', 'deathstalker'], ['worg', 'worg'], ['worgen', 'worgen'], ['spider', 'spider'], ['bat', 'bat', 'bat'], ['banshee', 'banshee'], ['zombie', 'zombie', 'zombie']],
  [['minion', 'minion', 'archer', 'skelmage'], ['brute', 'archer', 'archer'], ['gravewarden', 'deathstalker', 'plaguebrewer'], ['worg', 'worg', 'worg'], ['worgen', 'worgen', 'worgencaster'], ['spider', 'spider', 'spider'], ['bat', 'bat', 'bat', 'bat'], ['banshee', 'banshee', 'banshee'], ['zombie', 'zombie', 'zombie', 'zombie']],
  [['brute', 'minion', 'minion', 'archer'], ['archer', 'archer', 'skelmage', 'minion'], ['gravewarden', 'gravewarden', 'gravewarden', 'plaguebrewer'], ['gravewarden', 'gravewarden', 'deathstalker', 'deathstalker', 'plaguebrewer'], ['worg', 'worg', 'worgen'], ['worgen', 'worgen', 'worgen', 'worgencaster'], ['spider', 'spider', 'spider', 'spider'], ['nightwing', 'bat', 'bat', 'bat'], ['banshee', 'banshee', 'banshee', 'banshee'], ['zombie', 'zombie', 'zombie', 'zombie', 'zombie']],
  [['brute', 'brute', 'skelmage'], ['skelmage', 'skelmage', 'archer', 'archer', 'brute'], ['gravewarden', 'gravewarden', 'deathstalker', 'deathstalker', 'plaguebrewer', 'plaguebrewer'], ['worg', 'worg', 'worg', 'worg'], ['worgen', 'worgen', 'worgencaster', 'worgencaster', 'worg'], ['spider', 'spider', 'spider', 'spider', 'spider'], ['nightwing', 'bat', 'bat', 'bat', 'bat'], ['nightwing', 'nightwing'], ['banshee', 'banshee', 'banshee', 'banshee'], ['zombie', 'zombie', 'zombie', 'zombie', 'zombie']],
];
// The Plaguelands (Steve, 2026-12-15: "quintessential WoW"; the Eastern and Western Plaguelands, Tirisfal's edge): the
// Scourge in the blight. The Mouldering Dead, Gravegnaw ghouls, Mournveil banshees, skeletons (shared with the haunted
// woods), Blightsworn Necromancers (the Cult of the Damned) among the dead they raised, Gutstitch abominations (a
// Butcher with his zombies, a Spewer among the later ones), Blightwing gargoyles, Gravespinner crypt fiends, Charnel
// grubs (a Devourer among the later ones), and the plague's beasts: Blightfur Grizzlies, Blightback Swine, Runescar
// Plaguehounds; and the Mossrot trolls (Zul'Mashar's: risen Shamblers, a living Cannibal or two hexing behind them).
// (2026-12-17, Steve: no necromancers or Mossrot trolls in the Plaguelands, its banshees to the haunted woods (Silverpine), no Charnel Devourers (the grubs alone); the necromancers' camps keep the dead they raised.)
const PLAGUE_TIERS: EnemyType[][][] = [
  [['zombie', 'zombie', 'zombie'], ['minion', 'minion', 'minion'], ['ghoul', 'ghoul', 'ghoul'], ['archer', 'archer', 'minion'], ['minion', 'minion'], ['plaguebear', 'plaguebear'], ['plagueboar', 'plagueboar', 'plagueboar'], ['plaguehound', 'plaguehound'], ['gargoyle', 'gargoyle'], ['abomination', 'zombie', 'zombie'], ['grub', 'grub', 'grub'], ['cryptfiend'], ['crusader', 'crusader', 'inquisitor']],
  [['zombie', 'zombie', 'zombie', 'zombie'], ['minion', 'minion', 'archer', 'skelmage'], ['ghoul', 'ghoul', 'ghoul', 'ghoul'], ['brute', 'archer', 'archer'], ['zombie', 'zombie', 'zombie', 'ghoul'], ['zombie', 'zombie', 'minion'], ['plaguebear', 'plaguebear'], ['plagueboar', 'plagueboar', 'plagueboar', 'plagueboar'], ['plaguehound', 'plaguehound', 'plaguehound'], ['gargoyle', 'gargoyle', 'gargoyle'], ['abomination', 'abomspewer', 'zombie'], ['grub', 'grub', 'grub', 'grub'], ['cryptfiend', 'cryptfiend'], ['crusader', 'crusader', 'crusader', 'inquisitor']],
  [['zombie', 'zombie', 'zombie', 'zombie', 'zombie'], ['brute', 'minion', 'minion', 'archer'], ['archer', 'archer', 'skelmage', 'minion'], ['ghoul', 'ghoul', 'ghoul', 'ghoul', 'ghoul'], ['minion', 'minion', 'archer'], ['plaguebear', 'plaguebear', 'plaguebear'], ['plagueboar', 'plagueboar', 'plagueboar', 'plagueboar'], ['plaguehound', 'plaguehound', 'plaguehound'], ['gargoyle', 'gargoyle', 'gargoyle'], ['abomination', 'abomspewer', 'zombie', 'zombie'], ['grub', 'grub', 'grub', 'grub'], ['grub', 'grub', 'grub'], ['cryptfiend', 'cryptfiend', 'ghoul', 'ghoul'], ['crusader', 'crusader', 'crusader', 'inquisitor', 'inquisitor']],
  [['zombie', 'zombie', 'zombie', 'zombie', 'zombie'], ['brute', 'brute', 'skelmage'], ['skelmage', 'skelmage', 'archer', 'archer', 'brute'], ['brute', 'ghoul', 'ghoul', 'ghoul', 'ghoul'], ['brute', 'zombie', 'zombie'], ['plaguebear', 'plaguebear', 'plaguebear'], ['plagueboar', 'plagueboar', 'plagueboar', 'plagueboar', 'plagueboar'], ['plaguehound', 'plaguehound', 'plaguehound', 'plaguehound'], ['gargoyle', 'gargoyle', 'gargoyle', 'gargoyle'], ['abomination', 'abomination', 'abomspewer'], ['grub', 'grub', 'grub', 'grub'], ['grub', 'grub', 'grub'], ['cryptfiend', 'cryptfiend', 'cryptfiend'], ['crusader', 'crusader', 'crusader', 'crusader', 'inquisitor', 'inquisitor']],
];
// The starting zone (code name `plains`, once the wild plains; Steve, 2026-12-15: the plains split in two, this the green
// STARTING zone, Elwynn Forest and Westfall): sounders of ridgeback boars and timber wolf packs in the meadows, Redmask
// outlaw gangs (cutthroats, firebrands with them later: our Defias, moved from the Highbough Wilds with their lumber mill), gnoll
// packs (scavengers, then spirithowlers and maulers: Westfall's Riverpaw, shared with the Highbough Wilds), kobold diggers by the
// mine and their camp (rockcallers among the later ones: Elwynn's, from the cave by way of Highbough), and rogue harvest golems (Haybound Threshers, a
// Scarewatch among the later ones) in the farmland (`Cave.farm`, farmCountry).
// (Its highlands, the gryphons, owlbeasts and Silvermane Wolves among them, became the Hinterlands, 2026-12-16.)
// (2026-12-17: murloc shoals, shorerunners and tideseers, as Elwynn's and Westfall's coasts'.)
// (2026-12-17: its mine spiders taken out, too menacing for the starting zone (Steve); a second kobold gang in their place.)
const PLAINS_TIERS: EnemyType[][][] = [
  [['boar', 'boar', 'boar'], ['wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit'], ['gnoll', 'gnoll', 'gnoll'], ['kobold', 'kobold', 'kobold'], ['harvestgolem', 'harvestgolem'], ['boar', 'boar'], ['wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit'], ['murloc', 'murloc', 'murloc'], ['kobold', 'kobold']],
  [['boar', 'boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit', 'banditmage'], ['gnoll', 'gnoll', 'gnoll', 'gnollmystic'], ['kobold', 'kobold', 'kobold', 'rockcaller'], ['harvestgolem', 'harvestgolem', 'harvestgolem'], ['harvestgolem', 'harvestwatcher'], ['boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit', 'woodbandit'], ['murloc', 'murloc', 'tideseer'], ['kobold', 'kobold', 'kobold', 'rockcaller']],
  [['boar', 'boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit', 'woodbandit', 'banditmage'], ['gnollbrute', 'gnoll', 'gnoll', 'gnollmystic'], ['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller'], ['harvestgolem', 'harvestgolem', 'harvestwatcher'], ['harvestwatcher', 'harvestgolem', 'harvestgolem'], ['boar', 'boar', 'boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit', 'banditmage', 'banditmage'], ['murloc', 'murloc', 'murloc', 'tideseer'], ['kobold', 'kobold', 'kobold', 'rockcaller']],
  [['boar', 'boar', 'boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf', 'wolf', 'wolf'], ['woodbandit', 'woodbandit', 'woodbandit', 'woodbandit', 'banditmage', 'banditmage'], ['gnollbrute', 'gnoll', 'gnoll', 'gnoll', 'gnollmystic', 'gnollmystic'], ['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller', 'rockcaller'], ['harvestwatcher', 'harvestwatcher', 'harvestgolem'], ['harvestgolem', 'harvestgolem', 'harvestgolem', 'harvestwatcher'], ['boar', 'boar', 'boar', 'boar', 'boar', 'boar'], ['wolf', 'wolf', 'wolf', 'wolf', 'wolf', 'wolf'], ['gnollbrute', 'gnollbrute', 'gnollmystic'], ['murloc', 'murloc', 'murloc', 'tideseer', 'tideseer'], ['kobold', 'kobold', 'kobold', 'kobold', 'rockcaller']],
];
// The Barrens (code name `barrens`; Steve, 2026-12-15: the savanna half of the old wild plains): centaur war bands (a
// windseer or two, an ironhoof among the later ones) round their oasis, Sunhide lion prides (huntresses in twos, a maned
// lion leading them further out), Stormback Thunder Lizards in twos and threes, flocks of tallgrass striders, Ashback Kodo
// herds (shared with the red canyons, as the Barrens' and Desolace's), quillback war bands (tuskers, earthcallers among
// the later ones: Razorfen's) and raptor packs (both moved from the canyons), and Sniggerjaw Hyena packs (moved in from
// the old plains, where they waited for this zone).
const BARRENS_TIERS: EnemyType[][][] = [
  [['centaur', 'centaur'], ['centaur', 'centaur', 'centaurcaster'], ['strider', 'strider', 'strider'], ['lioness', 'lioness'], ['thunderlizard', 'thunderlizard'], ['kodo', 'kodo'], ['quilboar', 'quilboar', 'quilboar'], ['raptor', 'raptor', 'raptor'], ['hyena', 'hyena', 'hyena'], ['strider', 'strider', 'strider'], ['quilboar', 'quilboar'], ['harpy', 'harpy', 'harpycaster'], ['harpy', 'harpy', 'harpy']],
  [['centaur', 'centaur', 'centaur'], ['centaur', 'centaur', 'centaurcaster'], ['centaur', 'centaur', 'centaur', 'centaurcaster'], ['strider', 'strider', 'strider'], ['strider', 'strider', 'strider', 'strider'], ['lion', 'lioness', 'lioness'], ['thunderlizard', 'thunderlizard'], ['kodo', 'kodo', 'kodo'], ['quilboar', 'quilboar', 'quilboar', 'earthcaller'], ['quilboar', 'quilboar', 'quilboar', 'quilboar'], ['raptor', 'raptor', 'raptor', 'raptor'], ['raptor', 'raptor', 'raptor'], ['hyena', 'hyena', 'hyena', 'hyena'], ['harpy', 'harpy', 'harpy', 'harpycaster']],
  [['centaur', 'centaur', 'centaur', 'centaurcaster'], ['centaur', 'centaur', 'centaurcaster', 'centaurcaster'], ['centaurbrute', 'centaur', 'centaur', 'centaurcaster'], ['strider', 'strider', 'strider', 'strider'], ['strider', 'strider'], ['lion', 'lioness', 'lioness', 'lioness'], ['thunderlizard', 'thunderlizard', 'thunderlizard'], ['kodo', 'kodo', 'kodo'], ['quilboar', 'quilboar', 'quilboar', 'earthcaller', 'earthcaller'], ['quilboar', 'quilboar', 'quilboar', 'quilboar'], ['raptor', 'raptor', 'raptor', 'raptor', 'raptor'], ['raptor', 'raptor', 'raptor', 'raptor'], ['hyena', 'hyena', 'hyena', 'hyena', 'hyena'], ['harpy', 'harpy', 'harpy', 'harpycaster', 'harpycaster'], ['harpy', 'harpy', 'harpycaster', 'harpycaster']],
  [['centaurbrute', 'centaur', 'centaur', 'centaur', 'centaurcaster'], ['centaurbrute', 'centaurbrute', 'centaur', 'centaurcaster'], ['centaurbrute', 'centaurbrute', 'centaur', 'centaur', 'centaurcaster', 'centaurcaster'], ['strider', 'strider', 'strider', 'strider', 'strider'], ['strider', 'strider', 'strider'], ['lion', 'lion', 'lioness', 'lioness'], ['thunderlizard', 'thunderlizard', 'thunderlizard'], ['kodo', 'kodo', 'kodo', 'kodo'], ['quilboar', 'quilboar', 'quilboar', 'quilboar', 'earthcaller', 'earthcaller'], ['quilboar', 'quilboar', 'quilboar', 'quilboar', 'quilboar', 'earthcaller'], ['raptor', 'raptor', 'raptor', 'raptor', 'raptor', 'raptor'], ['raptor', 'raptor', 'raptor', 'raptor', 'raptor'], ['hyena', 'hyena', 'hyena', 'hyena', 'hyena'], ['harpy', 'harpy', 'harpy', 'harpy', 'harpycaster', 'harpycaster'], ['harpycaster', 'harpycaster', 'harpy', 'harpy', 'harpy']],
];
// The jungle (Stranglethorn): tribesmen's war parties, Vinefang troll war bands (headhunters, axe throwers, witch
// doctors), shrikebills, armabees and monkrooses, Thornstripe tigers in pairs and threes, and Duskclaw Panthers prowling
// in pairs and threes. (Its dinosaurs and tar beasts went to the crater, 2026-12-15.)
// Mosscrest gorillas (2026-12-15, Steve: WoW-style gorillas, as Stranglethorn's): troops of two or three, a Silverback
// leading the later ones, two Silverbacks together deepest in.
// (2026-12-17: Crystalback Basilisks from the red canyons, as Stranglethorn's, and Dune Raptor packs, as its raptors.)
// (2026-12-17, Steve: the Venture Co. crews, goblin prospectors, fireslingers, bruisers and their Timbergrinder Shredders, moved
// here from the red canyons, as Stranglethorn's Venture Co.)
const JUNGLE_TIERS: EnemyType[][][] = [
  [['troll', 'troll', 'trollaxe'], ['troll', 'troll', 'troll'], ['troll', 'trollaxe', 'trollaxe'], ['tiger', 'tiger'], ['panther', 'panther'], ['gorilla', 'gorilla'], ['basilisk', 'basilisk'], ['raptor', 'raptor', 'raptor'], ['goblin', 'goblin', 'goblin'], ['shredder', 'goblin', 'goblin'], ['buccaneer', 'buccaneer', 'magus']],
  [['troll', 'troll', 'trollaxe', 'trollhexer'], ['troll', 'troll', 'troll', 'trollaxe'], ['troll', 'troll', 'trollhexer'], ['trollaxe', 'trollaxe', 'trollaxe'], ['tiger', 'tiger'], ['tiger', 'tiger', 'tiger'], ['panther', 'panther'], ['panther', 'panther', 'panther'], ['gorilla', 'gorilla', 'gorilla'], ['silverback', 'gorilla'], ['basilisk', 'basilisk', 'basilisk'], ['raptor', 'raptor', 'raptor', 'raptor'], ['goblin', 'goblin', 'goblin', 'goblincaster'], ['shredder', 'goblin', 'goblin'], ['hobgoblin', 'goblin', 'goblin'], ['buccaneer', 'buccaneer', 'buccaneer', 'magus']],
  [['troll', 'troll', 'trollaxe', 'trollaxe', 'trollhexer'], ['troll', 'troll', 'troll', 'troll', 'trollhexer'], ['trollaxe', 'trollaxe', 'trollaxe', 'trollhexer'], ['tiger', 'tiger', 'tiger'], ['tiger', 'tiger'], ['panther', 'panther', 'panther'], ['silverback', 'gorilla', 'gorilla'], ['gorilla', 'gorilla', 'gorilla'], ['basilisk', 'basilisk', 'basilisk'], ['raptor', 'raptor', 'raptor', 'raptor'], ['shredder', 'goblin', 'goblin', 'goblincaster'], ['hobgoblin', 'goblin', 'goblin', 'goblin'], ['goblin', 'goblin', 'goblin', 'goblin', 'goblincaster'], ['buccaneer', 'buccaneer', 'buccaneer', 'magus', 'magus']],
  [['troll', 'troll', 'troll', 'trollaxe', 'trollhexer', 'trollhexer'], ['troll', 'troll', 'troll', 'troll', 'trollaxe', 'trollhexer'], ['trollaxe', 'trollaxe', 'trollaxe', 'trollhexer', 'trollhexer'], ['tiger', 'tiger', 'tiger'], ['tiger', 'tiger', 'tiger'], ['panther', 'panther', 'panther'], ['panther', 'panther', 'panther', 'panther'], ['silverback', 'gorilla', 'gorilla', 'gorilla'], ['silverback', 'silverback'], ['basilisk', 'basilisk', 'basilisk', 'basilisk'], ['raptor', 'raptor', 'raptor', 'raptor', 'raptor'], ['shredder', 'shredder', 'goblin', 'goblin'], ['hobgoblin', 'hobgoblin', 'goblin', 'goblincaster'], ['shredder', 'goblin', 'goblin', 'goblincaster'], ['buccaneer', 'buccaneer', 'buccaneer', 'buccaneer', 'magus', 'magus']],
];
// The crater (Steve, 2026-12-15: Un'Goro, split off the jungle, which keeps Stranglethorn): its dinosaurs (velociraptor
// packs, pterrordaxes on the wing, Tyrant Devilsaurs hunting with the raptors further in), Tar Oozes (moved from the
// swamp, whose Bog Oozes stay) and Blackpitch Lurkers (tar beasts) by the tar pits, fire elementals (Ember Elementals, a
// Magma Behemoth further in) round the Fire Plume (shared with the dragon peaks), and Mosscrest gorilla troops (shared
// with the jungle, as Un'Goro's).
const CRATER_TIERS: EnemyType[][][] = [
  [['velociraptor', 'velociraptor', 'velociraptor'], ['pterrordax', 'pterrordax'], ['tarooze', 'tarooze'], ['tarbeast'], ['sailback', 'sailback'], ['golemling', 'golemling'], ['gorilla', 'gorilla'], ['silithid', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithid']],
  [['velociraptor', 'velociraptor', 'velociraptor', 'velociraptor'], ['pterrordax', 'pterrordax', 'pterrordax'], ['tarooze', 'tarooze', 'tarooze'], ['tarbeast', 'tarbeast'], ['sailback', 'sailback'], ['golemling', 'golemling', 'golemling'], ['silverback', 'gorilla', 'gorilla'], ['trex', 'velociraptor', 'velociraptor'], ['silithid', 'silithid', 'silithid', 'silithidwasp'], ['silithidreaver', 'silithid', 'silithid']],
  [['trex', 'velociraptor', 'velociraptor'], ['velociraptor', 'velociraptor', 'velociraptor', 'velociraptor', 'velociraptor'], ['pterrordax', 'pterrordax', 'pterrordax'], ['tarooze', 'tarooze', 'tarooze'], ['tarbeast', 'tarbeast'], ['sailback', 'sailback', 'sailback'], ['golem', 'golemling', 'golemling'], ['silverback', 'gorilla', 'gorilla'], ['silithidreaver', 'silithid', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithidwasp'], ['silithid', 'silithid', 'silithid', 'silithidwasp']],
  [['trex', 'velociraptor', 'velociraptor', 'velociraptor'], ['trex', 'trex'], ['pterrordax', 'pterrordax', 'pterrordax', 'pterrordax'], ['tarooze', 'tarooze', 'tarooze'], ['tarbeast', 'tarbeast'], ['sailback', 'sailback', 'sailback'], ['golem', 'golemling', 'golemling'], ['golem', 'golem'], ['silverback', 'gorilla', 'gorilla', 'gorilla'], ['silithidreaver', 'silithidreaver', 'silithid', 'silithid'], ['silithidwasp', 'silithidwasp', 'silithidwasp', 'silithid'], ['silithidreaver', 'silithid', 'silithid', 'silithidwasp']],
];

// The red canyons (code name `canyons`, once `savanna`: rugged rock, little growing): (its raptor packs and quillback war
// bands went to the Barrens, 2026-12-15) harpy flocks (raiders, a stormcaller or two among them) up
// among the crags, and Blackmane tauren (hornbreakers, a spiritcaller among the later ones, as Classic's Grimtotem), and packs of light brown
// canyon wolves (Steve, 2026-12-14: as the Barrens' prairie wolves), and Crystalback Basilisks in twos to fours (as the basilisks of
// the Badlands, Blasted Lands and Desolace), Cliffwing Chimaeras on the wing (one, then two or three, as Stonetalon's), and wind serpents in twos and threes (Windfang Serpents, an Elder Skycoil among
// the later ones, as the cloud serpents of Thousand Needles and Stonetalon), more and bigger further in. (The grazers and the centaurs keep to the Barrens.)
// Gravelback trogg bands (skullbashers, geomancers among the later ones) and Cragfist Elementals (living stone) in ones to threes
// (2026-12-16, from the cave: as the Badlands' troggs and rock elementals).
// Ashback Kodo herds (2026-12-14, Steve: WoW-style kodos; the Barrens' and Desolace's kodos): two to four, placid until hit.
// Venture Co. logging crews (moved from Highbough, 2026-12-15, as Stonetalon's): goblin prospectors, a fireslinger and
// bruisers among the bigger ones, and Timbergrinder Shredders working with them from the first tier on.
// (2026-12-17: its basilisks went to the jungle, its chimaeras to Dun Khaldar, its kodos left to the Barrens, its Rimrock Giants to the cove, its goblin crews to the jungle; the troggs and
// Cragfist Elementals the comment above names put back in its camps.)
const CANYON_TIERS: EnemyType[][][] = [
  [['harpy', 'harpy', 'harpycaster'], ['harpy', 'harpy', 'harpy'], ['tauren', 'tauren'], ['canyonwolf', 'canyonwolf', 'canyonwolf'], ['windserpent', 'windserpent'], ['trogg', 'trogg', 'trogg'], ['centaur', 'centaur'], ['centaur', 'centaur', 'centaurcaster'], ['kodo', 'kodo']],
  [['harpy', 'harpy', 'harpy', 'harpycaster'], ['tauren', 'tauren', 'taurencaster'], ['canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf'], ['windserpent', 'windserpent', 'windserpent'], ['rockelemental'], ['trogg', 'trogg', 'trogg', 'troggcaster'], ['centaur', 'centaur', 'centaur'], ['centaur', 'centaur', 'centaurcaster'], ['centaur', 'centaur', 'centaur', 'centaurcaster'], ['kodo', 'kodo', 'kodo']],
  [['harpy', 'harpy', 'harpy', 'harpycaster', 'harpycaster'], ['harpy', 'harpy', 'harpycaster', 'harpycaster'], ['tauren', 'tauren', 'tauren', 'taurencaster'], ['canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf'], ['windserpent', 'windserpent', 'skycoil'], ['windserpent', 'windserpent', 'windserpent'], ['rockelemental', 'rockelemental'], ['trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['centaur', 'centaur', 'centaur', 'centaurcaster'], ['centaur', 'centaur', 'centaurcaster', 'centaurcaster'], ['centaurbrute', 'centaur', 'centaur', 'centaurcaster'], ['kodo', 'kodo', 'kodo']],
  [['harpy', 'harpy', 'harpy', 'harpy', 'harpycaster', 'harpycaster'], ['harpycaster', 'harpycaster', 'harpy', 'harpy', 'harpy'], ['tauren', 'tauren', 'tauren', 'taurencaster', 'taurencaster'], ['canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf', 'canyonwolf'], ['skycoil', 'windserpent', 'windserpent', 'windserpent'], ['skycoil', 'skycoil'], ['rockelemental', 'rockelemental'], ['rockelemental', 'rockelemental', 'rockelemental'], ['trogg', 'trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['trogg', 'trogg', 'trogg', 'trogg', 'troggcaster', 'troggcaster'], ['centaurbrute', 'centaur', 'centaur', 'centaur', 'centaurcaster'], ['centaurbrute', 'centaurbrute', 'centaur', 'centaurcaster'], ['centaurbrute', 'centaurbrute', 'centaur', 'centaur', 'centaurcaster', 'centaurcaster'], ['kodo', 'kodo', 'kodo', 'kodo']],
];

// Moonwood (Steve, 2026-12-14: a zone of its own for the night elves, after WoW's Ashenvale and Darkshore): Nightwood
// sentinel patrols, druid circles, and war bands of both, more and bigger further in; and its wildlife, each kind
// on its own: Duskhorn Stags in herds (rebuilt WoW-style, 2026-12-14: three at first, up to five further in) that leave
// you be until hit; and furbolg dens (ravagers, a totemcaller among the later ones), as the bear-folk of Classic
// Ashenvale; and flocks of Duskplume hippogryphs, two at first, up to four further in.
// And Grovewild dryad glades (spearmaidens, then thornguards among them), as the dryads of Classic Ashenvale and Maraudon.
// Glimmerwing faerie dragons (2026-12-14) in flights of darters, as Classic Feralas's sprite darters (passive until hit).
// Gloamfeather owls (2026-12-14; one snowy type since 2026-12-15) in parliaments: two at first, three later, four and a
// pair further in, as Classic Teldrassil's strigid owls.
// Starfallen Apparitions (2026-12-15): hooded Highborne ghosts of light haunting the ruins, two at first, up to five
// further in, as Classic's Highborne apparitions of Darkshore and Dire Maul.
// (Its Shadehorn satyrs, and the demons parked here while they were built, moved out to the Jadeblight Weald when it
// was built, 2026-12-16.)
// (2026-12-17, Steve: orc war bands, as Ashenvale's Warsong loggers, hostile to the Alliance.)
const MOONWOOD_TIERS: EnemyType[][][] = [
  [['nightelf', 'nightelf'], ['nightelf', 'nightelf', 'nightelfdruid'], ['nightelfdruid', 'nightelfdruid'], ['nightelf', 'nightelf', 'nightelf'], ['furbolg', 'furbolg'], ['spiderlurker', 'spiderlurker'], ['moonkin', 'moonkin'], ['dryad', 'dryad'], ['owl', 'owl'], ['stag', 'stag', 'stag'], ['apparition', 'apparition'], ['orc', 'orc']],
  [['nightelf', 'nightelf', 'nightelf'], ['nightelf', 'nightelf', 'nightelfdruid'], ['nightelfdruid', 'nightelfdruid', 'nightelf'], ['nightelfdruid', 'nightelfdruid', 'nightelfdruid'], ['furbolg', 'furbolg', 'furbolgshaman'], ['spiderlurker', 'spiderlurker', 'spiderlurker'], ['moonkin', 'moonkin', 'moonkincaster'], ['dryad', 'dryad', 'dryadthorn'], ['owl', 'owl', 'owl'], ['stag', 'stag', 'stag'], ['stag', 'stag'], ['apparition', 'apparition', 'apparition'], ['orc', 'orc', 'orccaster']],
  [['nightelf', 'nightelf', 'nightelf', 'nightelfdruid'], ['nightelf', 'nightelf', 'nightelf', 'nightelf'], ['nightelfdruid', 'nightelfdruid', 'nightelfdruid', 'nightelf'], ['furbolg', 'furbolg', 'furbolg', 'furbolgshaman'], ['spiderlurker', 'spiderlurker', 'spiderlurker', 'spiderlurker'], ['moonkin', 'moonkin', 'moonkin', 'moonkincaster'], ['dryadthorn', 'dryad', 'dryad', 'dryad'], ['owl', 'owl', 'owl'], ['stag', 'stag', 'stag', 'stag'], ['stag', 'stag', 'stag'], ['apparition', 'apparition', 'apparition'], ['apparition', 'apparition', 'apparition'], ['orc', 'orc', 'orc', 'orccaster']],
  [['nightelf', 'nightelf', 'nightelf', 'nightelfdruid', 'nightelfdruid'], ['nightelf', 'nightelf', 'nightelf', 'nightelf', 'nightelf'], ['nightelfdruid', 'nightelfdruid', 'nightelfdruid', 'nightelf', 'nightelf'], ['nightelf', 'nightelf', 'nightelf', 'nightelfdruid'], ['furbolg', 'furbolg', 'furbolg', 'furbolgshaman', 'furbolgshaman'], ['spiderlurker', 'spiderlurker', 'spiderlurker', 'spiderlurker', 'spiderlurker'], ['moonkin', 'moonkin', 'moonkin', 'moonkincaster', 'moonkincaster'], ['dryadthorn', 'dryadthorn', 'dryad', 'dryad', 'dryad'], ['owl', 'owl', 'owl', 'owl'], ['owl', 'owl'], ['stag', 'stag', 'stag', 'stag', 'stag'], ['stag', 'stag', 'stag'], ['apparition', 'apparition', 'apparition', 'apparition', 'apparition'], ['apparition', 'apparition', 'apparition'], ['orc', 'orc', 'orc', 'orccaster', 'orccaster']],
];

// The Jadeblight Weald (2026-12-16, Steve's zone plan: Felwood, with the Blasted Lands' infernals): a corrupted wood of
// black dead trees and jadefire pools, holding only the Burning Legion and those who serve it, all moved out of Moonwood
// where they were parked: Shadehorn satyrs (ravagers, nightstalkers, hellcallers with the voidwalkers and imps they call
// up), as Classic Felwood's Jadefire and Deadwood satyrs; Shadowlash succubi; Spellmaw felhounds; felguards; Shardfall
// infernals, as the Blasted Lands'; Duskmantle dreadlords with their felguards; the Ebonpact's warlocks and enforcers (the
// Shadow Council, as Jaedenar's); and Rotroot Flayers, Felwood's corrupted bog beasts.
const FELWOOD_TIERS: EnemyType[][][] = [
  [['satyrcaster', 'voidwalker'], ['satyr', 'satyr'], ['pactenforcer', 'pactwarlock'], ['succubus', 'succubus'], ['felguard', 'succubus'], ['felhound', 'felhound'], ['infernal'], ['bogbeast'], ['deadfurbolg', 'deadfurbolg']],
  [['satyrcaster', 'voidwalker', 'satyr'], ['satyr', 'satyr', 'satyrcaster'], ['pactenforcer', 'pactwarlock', 'pactwarlock'], ['succubus', 'succubus', 'satyr'], ['felguard', 'satyr', 'satyr'], ['dreadlord', 'felguard'], ['felhound', 'felhound'], ['satyrcaster', 'imp', 'imp'], ['infernal'], ['satyrcaster', 'infernal'], ['bogbeast'], ['deadfurbolg', 'deadfurbolg', 'deadfurbolg']],
  [['satyrcaster', 'satyrcaster', 'voidwalker', 'voidwalker'], ['satyr', 'satyrrogue', 'satyrrogue', 'satyrcaster'], ['pactenforcer', 'pactenforcer', 'pactwarlock', 'pactwarlock'], ['succubus', 'succubus', 'succubus'], ['felguard', 'felguard', 'succubus'], ['dreadlord', 'felguard', 'felguard'], ['felhound', 'felhound', 'felhound'], ['satyrcaster', 'imp', 'imp', 'imp'], ['imp', 'imp', 'imp'], ['infernal', 'infernal'], ['satyrcaster', 'satyrcaster', 'infernal'], ['bogbeast', 'bogbeast'], ['deadfurbolg', 'deadfurbolg', 'deadfurbolg', 'deadfurbolg']],
  [['satyrcaster', 'satyrcaster', 'voidwalker', 'voidwalker', 'satyrrogue'], ['satyr', 'satyr', 'satyrrogue', 'satyrcaster', 'satyrcaster'], ['pactenforcer', 'pactenforcer', 'pactwarlock', 'pactwarlock', 'pactwarlock'], ['succubus', 'succubus', 'succubus', 'satyrcaster'], ['felguard', 'felguard', 'succubus', 'satyrcaster'], ['dreadlord', 'felguard', 'felguard', 'succubus'], ['felhound', 'felhound', 'felhound'], ['satyrcaster', 'satyrcaster', 'imp', 'imp', 'imp'], ['imp', 'imp', 'imp', 'imp'], ['satyrcaster', 'infernal', 'infernal'], ['infernal', 'infernal'], ['bogbeast', 'bogbeast'], ['deadfurbolg', 'deadfurbolg', 'deadfurbolg', 'deadfurbolg', 'deadfurbolg']],
];

// The pirate cove: corsair crews and finback gangs (a reef brute leading the later ones), the drowned (sailors and
// headless gunners), and sea tentacles and naga (tidewardens, their tidecallers among them) in the shallows, with Brinecrest water elementals (their camps are moved into the water: coveDressing), and Shoalback Snapjaws and Saltshell Crawlers (crabs) in twos and threes on the sand.
// Reefclaw makrura (pinchers, a shellback among the later ones) on the sand in every tier, as the makrura of Classic's coasts.
// (2026-12-17, Steve: the Rimrock Giants moved here from the red canyons, one to a camp, as Azshara's grey, moss-grown cliff giants.)
const COVE_TIERS: EnemyType[][][] = [
  [['naga', 'naga', 'nagacaster'], ['naga', 'naga', 'naga'], ['waterelemental', 'waterelemental'], ['naga', 'naga'], ['naga', 'naga', 'nagacaster'], ['turtle', 'turtle'], ['crab', 'crab'], ['crab', 'crab', 'crab'], ['makrura', 'makrura'], ['buccaneer', 'buccaneer', 'magus'], ['giant'], ['satyr', 'satyr']],
  [['naga', 'naga', 'naga', 'nagacaster'], ['naga', 'naga', 'nagacaster'], ['waterelemental', 'waterelemental'], ['naga', 'naga', 'naga', 'naga'], ['waterelemental', 'naga', 'naga'], ['naga', 'nagacaster', 'nagacaster'], ['turtle', 'turtle'], ['turtle', 'turtle', 'turtle'], ['crab', 'crab', 'crab'], ['crab', 'crab'], ['makrura', 'makrura', 'makrura'], ['makrura', 'makrurabrute'], ['buccaneer', 'buccaneer', 'buccaneer', 'magus'], ['giant'], ['satyr', 'satyr', 'satyrcaster']],
  [['naga', 'naga', 'naga', 'naga', 'nagacaster'], ['naga', 'naga', 'naga', 'nagacaster'], ['waterelemental', 'waterelemental', 'waterelemental'], ['naga', 'naga', 'nagacaster', 'nagacaster'], ['waterelemental', 'waterelemental', 'naga'], ['naga', 'naga', 'naga', 'naga', 'naga'], ['turtle', 'turtle', 'turtle'], ['turtle', 'turtle'], ['crab', 'crab', 'crab'], ['crab', 'crab', 'crab'], ['makrura', 'makrura', 'makrurabrute'], ['makrura', 'makrura', 'makrura'], ['buccaneer', 'buccaneer', 'buccaneer', 'magus', 'magus'], ['giant']],
  [['naga', 'naga', 'naga', 'nagacaster', 'nagacaster'], ['naga', 'naga', 'naga', 'naga', 'naga', 'nagacaster'], ['waterelemental', 'waterelemental', 'waterelemental'], ['waterelemental', 'waterelemental', 'naga', 'naga'], ['naga', 'naga', 'naga', 'naga', 'nagacaster'], ['naga', 'naga', 'nagacaster', 'nagacaster', 'nagacaster'], ['turtle', 'turtle', 'turtle'], ['turtle', 'turtle', 'turtle'], ['crab', 'crab', 'crab', 'crab'], ['crab', 'crab', 'crab'], ['makrura', 'makrura', 'makrurabrute', 'makrurabrute'], ['makrurabrute', 'makrura', 'makrura', 'makrura'], ['buccaneer', 'buccaneer', 'buccaneer', 'buccaneer', 'magus', 'magus'], ['giant']],
];

// The Hinterlands (2026-12-16, Steve: a zone of its own, after Classic's Hinterlands and Arathi's hills): Mossjaw forest
// trolls (headhunters with spears, axe throwers, witch doctors further in), as the Witherbark and Vilebranch trolls;
// Wildcrest Gryphons round the crags, as Aerie Peak's wild gryphons; Highland Owlbeasts; and Silvermane Wolves.
// (2026-12-17: ogre camps, as Arathi's Boulderfist ogres.)
const HINTERLANDS_TIERS: EnemyType[][][] = [
  [['foresttroll', 'foresttroll', 'foresttrollaxe'], ['foresttrollaxe', 'foresttrollaxe'], ['gryphon', 'gryphon'], ['owlbeast'], ['silvermane', 'silvermane', 'silvermane'], ['ogre'], ['jadeooze', 'jadeooze'], ['footpad', 'footpad', 'footpad'], ['footpad', 'footpad'], ['raptor', 'raptor', 'raptor']],
  [['foresttroll', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer'], ['foresttrollaxe', 'foresttrollaxe', 'foresttrollhexer'], ['gryphon', 'gryphon', 'gryphon'], ['owlbeast', 'owlbeast'], ['silvermane', 'silvermane', 'silvermane', 'silvermane'], ['ogre', 'ogre'], ['ogre', 'ogremage'], ['jadeooze', 'jadeooze', 'jadeooze'], ['footpad', 'footpad', 'footpad', 'shadowmage'], ['footpad', 'footpad', 'footpad', 'footpad'], ['raptor', 'raptor', 'raptor']],
  [['foresttroll', 'foresttroll', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer'], ['foresttrollhexer', 'foresttrollhexer', 'foresttroll', 'foresttroll'], ['gryphon', 'gryphon', 'gryphon'], ['owlbeast', 'owlbeast', 'owlbeast'], ['silvermane', 'silvermane', 'silvermane', 'silvermane', 'silvermane'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre'], ['jadeooze', 'jadeooze', 'jadeooze'], ['footpad', 'footpad', 'footpad', 'footpad', 'shadowmage'], ['footpad', 'footpad', 'footpad', 'shadowmage', 'shadowmage'], ['raptor', 'raptor', 'raptor', 'raptor']],
  [['foresttroll', 'foresttroll', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'foresttrollhexer'], ['foresttrollaxe', 'foresttrollaxe', 'foresttrollaxe', 'foresttrollhexer'], ['gryphon', 'gryphon', 'gryphon', 'gryphon'], ['owlbeast', 'owlbeast', 'owlbeast'], ['silvermane', 'silvermane', 'silvermane', 'silvermane', 'silvermane', 'silvermane'], ['ogre', 'ogre', 'ogremage'], ['ogre', 'ogre', 'ogre', 'ogremage'], ['footpad', 'footpad', 'footpad', 'footpad', 'shadowmage', 'shadowmage'], ['raptor', 'raptor', 'raptor', 'raptor']],
];

/** Every mob type a wild zone's camps can hold, in the order its tables first name them (the forest's landmarks' camps
 *  too); used by the zone showcase images (scripts/showcase.py). */
/** Each wild zone's camps, by tier (`TIERS` is the Highbough Wilds'). */
export const TIER_TABLES: Record<DungeonKind, EnemyType[][][]> = { forest: TIERS, cave: MINE_TIERS, crypt: CRYPT_TIERS, swamp: SWAMP_TIERS, desert: DESERT_TIERS, snow: SNOW_TIERS, peaks: PEAKS_TIERS, haunted: HAUNTED_TIERS, plains: PLAINS_TIERS, jungle: JUNGLE_TIERS, cove: COVE_TIERS, canyons: CANYON_TIERS, moonwood: MOONWOOD_TIERS, crater: CRATER_TIERS, plague: PLAGUE_TIERS, hinterlands: HINTERLANDS_TIERS, barrens: BARRENS_TIERS, felwood: FELWOOD_TIERS };
export function campTypes(kind: WildKind): EnemyType[] {
  const tables: EnemyType[][][][] = [TIER_TABLES[kind]];
  return [...new Set(tables.flat(3))];
}

/** Lay out a biome's zone in its box from the zone's random stream: open ground, as the forest is (Steve, 2026-12-14: no
 *  more rooms and tunnels, so every zone has room for landmarks), the whole box inside a wavy rim, with its own stands,
 *  thickets, rock masses or stone blocks to walk round; a yard for the settlement where you land (`land`, near the middle
 *  of its south edge); two camps to each chunk. */
function layCave(r: () => number, kind: DungeonKind, box: Box, land: { cx: number; cz: number }): { cave: Cave; camps: (Omit<CampDef, 'id' | 'enemies' | 'tier'> & { mark?: MarkKind })[]; yard: Vec; gateTo: Vec; lair?: Vec; anchors?: { kind: MarkKind; x: number; z: number; rot: number }[] } {
  const open = new Set<string>(), key = (cx: number, cz: number) => `${cx},${cz}`, carve = (cx: number, cz: number) => open.add(key(cx, cz));
  const nW = (box.cx1 - box.cx0 + 1) / CC, nH = (box.cz1 - box.cz0 + 1) / CC, rooms: Cave['rooms'] = [];
  const roomOf = (cx: number, cz: number) => Math.floor((cz - box.cz0) / CC) * nW + Math.floor((cx - box.cx0) / CC);
  // The whole box open inside a wavy rim (1–3 cells deep); its "rooms" are just its chunks (for the camps and the lair).
  {
    for (let qz = 0; qz < nH; qz++) for (let qx = 0; qx < nW; qx++) rooms.push({ x: box.cx0 + qx * CC + 3, z: box.cz0 + qz * CC + 3, w: CC - 6, h: CC - 6 });
    const ph = [0, 1, 2, 3, 4, 5, 6, 7].map(() => r() * 6.28);
    const rim = (i: number, e: number) => Math.max(1, Math.min(3, Math.floor(1.6 + 1.1 * Math.sin(i * 0.55 + ph[e]) + 0.7 * Math.sin(i * 0.23 + ph[e + 4]))));
    for (let cx = box.cx0; cx <= box.cx1; cx++) for (let cz = box.cz0; cz <= box.cz1; cz++) {
      if (cx - box.cx0 >= rim(cz, 0) && box.cx1 - cx >= rim(cz, 1) && cz - box.cz0 >= rim(cx, 2) && box.cz1 - cz >= rim(cx, 3)) carve(cx, cz);
    }
  }
  const mid = (rm: Cave['rooms'][number]) => ({ cx: rm.x + Math.floor(rm.w / 2), cz: rm.z + Math.floor(rm.h / 2) });
  // A passage (the settlement's gate to its chunk): along one axis, then the other; two cells (8 m) wide.
  const wide = (cx: number, cz: number, alongX: boolean) => { carve(cx, cz); const nx = alongX ? cx : cx + 1, nz = alongX ? cz + 1 : cz; if (nx > box.cx0 && nx < box.cx1 && nz > box.cz0 && nz < box.cz1) carve(nx, nz); };
  const tunnel = (a: { cx: number; cz: number }, b: { cx: number; cz: number }, xFirst: boolean) => {
    let { cx, cz } = a;
    const stepX = () => { while (cx !== b.cx) { wide(cx, cz, true); cx += Math.sign(b.cx - cx); } };
    const stepZ = () => { while (cz !== b.cz) { wide(cx, cz, false); cz += Math.sign(b.cz - cz); } };
    if (xFirst) { stepX(); stepZ(); } else { stepZ(); stepX(); }
    carve(b.cx, b.cz);
  };
  // The settlement's yard: its walls (SETTLEMENT, on cell edges) and a cell all round, and a passage from its north gate
  // to its chunk's room.
  const yard = { x: land.cx * CELL, z: (box.cz1 - 6) * CELL }, hw = SETTLEMENT.wide / 2 / CELL, hd = SETTLEMENT.deep / 2 / CELL;
  for (let i = -hw - 1; i < hw + 1; i++) for (let j = -hd - 1; j < hd + 1; j++) carve(land.cx + i, box.cz1 - 6 + j);
  const home = mid(rooms[roomOf(land.cx, land.cz)]), gateTo = { x: (home.cx + 0.5) * CELL, z: (home.cz + 0.5) * CELL }, gate = gateAt(yard, 'n', gateTo, SETTLEMENT.wide, SETTLEMENT.deep);
  tunnel({ cx: Math.floor(gate.x / CELL), cz: box.cz1 - 6 - hd - 1 }, home, false);
  // (What's kept clear round it: its middle, corners and the middles of its walls.)
  const inner: Vec[] = [yard, ...[-1, 0, 1].flatMap(i => [-1, 0, 1].map(j => ({ x: yard.x + i * SETTLEMENT.wide / 2, z: yard.z + j * SETTLEMENT.deep / 2 })))].filter((q, k) => k === 0 || q.x !== yard.x || q.z !== yard.z);
  // Torches: on open cells against a wall, now and then (the cave's and crypt's; the swamp's become glowing toadstools).
  const torches: Vec[] = [];
  for (const k of [...open].sort()) {
    const [cx, cz] = k.split(',').map(Number);
    const walls = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dz]) => !open.has(key(cx + dx, cz + dz)) && cellInBox(box, cx + dx, cz + dz));
    if (walls.length && r() < 0.3 && !['desert', 'snow', 'peaks', 'plains', 'cove', 'canyons', 'moonwood', 'hinterlands', 'crypt', 'barrens'].includes(kind)) { // (the desert, snowfields, peaks, plains, cove and canyons are light enough: no torches)
      const [dx, dz] = walls[0];
      torches.push({ x: (cx + 0.5 + dx * 0.38) * CELL, z: (cz + 0.5 + dz * 0.38) * CELL });
    }
  }
  // The dragon peaks' lava: pools of a few cells out on the open ground, away from the flight point; whatever they'd cut
  // off is filled in too.
  const lava = new Set<string>();
  if (kind === 'peaks') {
    const cells = [...open].sort();
    for (let n = 0; n < Math.round(3.5 * nW * nH); n++) {
      let [cx, cz] = cells[Math.floor(r() * cells.length)].split(',').map(Number);
      for (let k = 0, size = 3 + Math.floor(r() * 5); k < size; k++) {
        const c = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
        if (open.has(key(cx, cz)) && inner.every(q => Math.hypot(q.x - c.x, q.z - c.z) > 14)) lava.add(key(cx, cz));
        const [dx, dz] = DIRS[Math.floor(r() * 4)]; cx += dx; cz += dz;
      }
    }
    for (const k of lava) open.delete(k);
    const seen = reach(open, inner[0]);
    for (const k of [...open]) if (!seen.has(k)) { open.delete(k); lava.add(k); }
  }
  // The cove's sea: all along the north (a wavy shore 5–9 cells deep, the camera looking out over it), and inlets and
  // lagoons reaching in, away from the flight point; whatever they'd cut off is sea too. The sand along the water is
  // the shallows (walkable).
  const water = new Set<string>();
  if (kind === 'cove') {
    const ph = [r() * 6.28, r() * 6.28];
    for (let cx = box.cx0; cx <= box.cx1; cx++) {
      const deep = Math.round(7 + 1.6 * Math.sin(cx * 0.21 + ph[0]) + 1.2 * Math.sin(cx * 0.53 + ph[1]));
      for (let cz = box.cz0; cz < box.cz0 + deep; cz++) { open.delete(key(cx, cz)); lava.add(key(cx, cz)); }
    }
    const cells = [...open].sort();
    for (let n = 0; n < Math.round(1.2 * nW * nH); n++) {
      let [cx, cz] = cells[Math.floor(r() * cells.length)].split(',').map(Number);
      for (let k = 0, size = 8 + Math.floor(r() * 12); k < size; k++) {
        const c = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
        if (open.has(key(cx, cz)) && inner.every(q => Math.hypot(q.x - c.x, q.z - c.z) > 18)) { lava.add(key(cx, cz)); open.delete(key(cx, cz)); }
        const [dx, dz] = DIRS[Math.floor(r() * 4)]; cx += dx; cz += dz;
      }
    }
    const seen = reach(open, inner[0]);
    for (const k of [...open]) if (!seen.has(k)) { open.delete(k); lava.add(k); }
    for (const k of open) { const [cx, cz] = k.split(',').map(Number); if (DIRS.some(([dx, dz]) => lava.has(key(cx + dx, cz + dz)))) water.add(k); }
  }
  // The red canyons' mesas and crags: red rock standing up out of the dirt all over, broad mesas and long ridges with
  // canyons winding between them, a little thinner by the flight point in the south (none within 20 m of it); whatever
  // they'd cut off is rock too. (Solid cells: their scenery stacks the rock up.)
  if (kind === 'canyons') {
    const cells = [...open].sort(), z0 = box.cz0, depth = box.cz1 - box.cz0 + 1;
    const north = (cz: number) => 1 - (cz - z0) / depth; // (1 at the north edge, 0 at the south)
    for (let n = 0; n < Math.round(4.6 * nW * nH); n++) {
      let [cx, cz] = cells[Math.floor(r() * cells.length)].split(',').map(Number);
      const nth = north(cz), brush = r() < 0.35 + 0.5 * nth ? 2 : 1; // (broad mesas, and narrower ridges)
      if (r() > 0.55 + 0.45 * nth) continue; // (a little thinner to the south)
      for (let k = 0, size = 4 + Math.floor(r() * (10 + 14 * nth)); k < size; k++) {
        for (let i = 0; i < brush; i++) for (let j = 0; j < brush; j++) {
          const c = { x: (cx + i + 0.5) * CELL, z: (cz + j + 0.5) * CELL };
          if (open.has(key(cx + i, cz + j)) && inner.every(q => Math.hypot(q.x - c.x, q.z - c.z) > 20)) open.delete(key(cx + i, cz + j));
        }
        const [dx, dz] = DIRS[Math.floor(r() * 4)]; cx += dx; cz += dz;
      }
    }
    // (Lone cells of grass shut in by rock, and slivers one cell wide, filled in: a canyon is two cells wide at least.)
    for (const k of [...open]) { const [cx, cz] = k.split(',').map(Number); if ((!open.has(key(cx - 1, cz)) && !open.has(key(cx + 1, cz))) || (!open.has(key(cx, cz - 1)) && !open.has(key(cx, cz + 1)))) open.delete(k); }
    const seen = reach(open, inner[0]);
    for (const k of [...open]) if (!seen.has(k)) open.delete(k);
  }
  // Stands of growth and masses of rock all through the open ground, the glades and paths winding between them, none
  // within 20 m of the flight point; whatever they'd cut off is filled in too (solid cells: their scenery packs them).
  // Moonwood's groves of great violet trees; the cave's rock masses (its caverns between); the swamp's and jungle's
  // thickets; the snowfields' pine stands and outcrops. The crypt is a walled graveyard instead (below).
  const CLUMPS: Partial<Record<DungeonKind, { n: number; size: number; brush: number }>> = {
    moonwood: { n: 5.5, size: 12, brush: 0 }, cave: { n: 3.2, size: 10, brush: 0.5 }, swamp: { n: 3.5, size: 10, brush: 0 },
    jungle: { n: 5, size: 12, brush: 0.2 }, snow: { n: 3, size: 10, brush: 0.3 },
  };
  const clear = (cx: number, cz: number) => { const c = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL }; return inner.every(q => Math.hypot(q.x - c.x, q.z - c.z) > 20); };
  const cl = CLUMPS[kind];
  if (cl || kind === 'crypt') {
    const cells = [...open].sort();
    if (cl) for (let n = 0; n < Math.round(cl.n * nW * nH); n++) {
      let [cx, cz] = cells[Math.floor(r() * cells.length)].split(',').map(Number);
      const brush = r() < cl.brush ? 2 : 1;
      for (let k = 0, size = 4 + Math.floor(r() * cl.size); k < size; k++) {
        for (let i = 0; i < brush; i++) for (let j = 0; j < brush; j++) if (open.has(key(cx + i, cz + j)) && clear(cx + i, cz + j)) open.delete(key(cx + i, cz + j));
        const [dx, dz] = DIRS[Math.floor(r() * 4)]; cx += dx; cz += dz;
      }
    }
    else {
      // The graveyard (Steve, 2026-12-14): smaller than the other zones, walled square, laid out in plots between
      // flagstone paths (GRAVEYARD_PLOT cells apart); a vault plot is a walled court round a mausoleum, solid.
      const g = graveBox(box);
      for (const k of cells) { const [cx, cz] = k.split(',').map(Number); if (cx < g.cx0 || cx > g.cx1 || cz < g.cz0) open.delete(k); }
      for (const k of [...open]) {
        const [cx, cz] = k.split(',').map(Number), pl = gravePlot(g, cx, cz);
        if (pl.kind === 'vault' && pl.ox >= 2 && pl.ox <= GRAVEYARD_PLOT - 2 && pl.oz >= 2 && pl.oz <= GRAVEYARD_PLOT - 2 && pl.cx1 <= g.cx1 && clear(pl.mx, pl.mz) && clear(cx, cz)) open.delete(k);
      }
      // Ghostly green lamps where the paths cross.
      for (let cx = g.cx0; cx <= g.cx1; cx += GRAVEYARD_PLOT) for (let cz = g.cz0; cz <= box.cz1; cz += GRAVEYARD_PLOT) if (open.has(key(cx, cz))) torches.push({ x: cx * CELL + 0.6, z: cz * CELL + 0.6 });
    }
    // (Slivers one cell wide filled in: a way through is two cells wide at least.)
    for (const k of [...open]) { const [cx, cz] = k.split(',').map(Number); if ((!open.has(key(cx - 1, cz)) && !open.has(key(cx + 1, cz))) || (!open.has(key(cx, cz - 1)) && !open.has(key(cx, cz + 1)))) open.delete(k); }
    const seen = reach(open, inner[0]);
    for (const k of [...open]) if (!seen.has(k)) open.delete(k);
  }
  // Two camps in each chunk, apart and away from the flight point.
  const camps = openCamps(r, rooms, inner, open).filter(c => Math.hypot(c.x - yard.x, c.z - yard.z) > 26 && inner.every(q => Math.hypot(c.x - q.x, c.z - q.z) > 14));
  // The swamp's water: pools all over its open ground, kept clear of the flight point and of the camps
  // (so fights happen on firmer ground).
  if (kind === 'swamp') {
    const near = (cx: number, cz: number, p: Vec, d: number) => Math.hypot((cx + 0.5) * CELL - p.x, (cz + 0.5) * CELL - p.z) < d;
    for (const k of [...open].sort()) {
      const [cx, cz] = k.split(',').map(Number);
      if (inner.some(c => near(cx, cz, c, 12)) || camps.some(c => near(cx, cz, c, 6.5))) continue;
      if (r() < 0.45) water.add(k);
    }
  }
  const at = yard, lit = torches.filter(t => Math.abs(t.x - yard.x) > SETTLEMENT.wide / 2 + CELL || Math.abs(t.z - yard.z) > SETTLEMENT.deep / 2 + CELL); // (none in the yard: its own pieces only)
  torches.length = 0; torches.push(...lit);
  return { cave: { kind, name: '' /* (named in zone) */, box, mouths: [], entrance: at, exit: at, start: at, end: at, rooms, open, torches, water, lava, built: new Set() }, camps, yard, gateTo };
}

/** The graveyard (the crypt's zone): its walled square inside the zone's box (GRAVE_MARGIN cells in from the west, east
 *  and north edges), and its plots: GRAVEYARD_PLOT cells apart, a path along the first row and column of each; what's in
 *  each plot (rows of graves, a lawn, or a vault round a mausoleum) from a hash of where it is, the same for the layout
 *  and its scenery. */
const GRAVE_MARGIN = { side: 3, north: 3 }, GRAVEYARD_PLOT = 8; // (as big as every other zone, Steve: only a band of yews inside its edge)
const graveBox = (b: Box) => ({ cx0: b.cx0 + GRAVE_MARGIN.side, cx1: b.cx1 - GRAVE_MARGIN.side, cz0: b.cz0 + GRAVE_MARGIN.north, cz1: b.cz1 });
function gravePlot(g: { cx0: number; cz0: number }, cx: number, cz: number) {
  const px = Math.floor((cx - g.cx0) / GRAVEYARD_PLOT), pz = Math.floor((cz - g.cz0) / GRAVEYARD_PLOT), ox = cx - g.cx0 - px * GRAVEYARD_PLOT, oz = cz - g.cz0 - pz * GRAVEYARD_PLOT;
  const h = ((Math.imul(px + 101, 73856093) ^ Math.imul(pz + 307, 19349663)) >>> 0) % 1000 / 1000;
  const kind: 'vault' | 'graves' | 'lawn' = h < 0.24 ? 'vault' : h < 0.78 ? 'graves' : 'lawn';
  const mx = g.cx0 + px * GRAVEYARD_PLOT + GRAVEYARD_PLOT / 2, mz = g.cz0 + pz * GRAVEYARD_PLOT + GRAVEYARD_PLOT / 2;
  return { kind, ox, oz, mx, mz, cx1: g.cx0 + (px + 1) * GRAVEYARD_PLOT, path: ox === 0 || oz === 0 };
}

/** The open cells reachable from a point. */
function reach(open: Set<string>, from: Vec): Set<string> {
  const start = `${Math.floor(from.x / CELL)},${Math.floor(from.z / CELL)}`, seen = new Set([start]), todo = [start];
  while (todo.length) { const [x, y] = todo.pop()!.split(',').map(Number); for (const [dx, dz] of DIRS) { const k = `${x + dx},${y + dz}`; if (open.has(k) && !seen.has(k)) { seen.add(k); todo.push(k); } } }
  return seen;
}
/** How far each open cell is from a point, walking (m). */
function walkDist(open: Set<string>, from: Vec): Map<string, number> {
  const start = `${Math.floor(from.x / CELL)},${Math.floor(from.z / CELL)}`, d = new Map([[start, 0]]), todo = [start];
  for (let i = 0; i < todo.length; i++) {
    const [x, y] = todo[i].split(',').map(Number), here = d.get(todo[i])!;
    for (const [dx, dz] of DIRS) { const k = `${x + dx},${y + dz}`; if (open.has(k) && !d.has(k)) { d.set(k, here + CELL); todo.push(k); } }
  }
  return d;
}

/** The open desert's camps: two in each quadrant, at least 16 m apart and 14 m from the ways in, on open sand. */
function openCamps(r: () => number, rooms: Cave['rooms'], inner: Vec[], open: Set<string>): { x: number; z: number; cave: boolean }[] {
  const out: { x: number; z: number; cave: boolean }[] = [];
  for (const rm of rooms) for (let n = 0, tries = 0; n < 2 && tries < 40; tries++) {
    const cx = rm.x + Math.floor(r() * rm.w), cz = rm.z + Math.floor(r() * rm.h), p = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
    if (!open.has(`${cx},${cz}`) || out.some(c => Math.hypot(c.x - p.x, c.z - p.z) < 16) || inner.some(c => Math.hypot(c.x - p.x, c.z - p.z) < 14)) continue;
    out.push({ ...p, cave: true }); n++;
  }
  return out;
}

/** Whether a point is open ground in an area (on an open cell). */
export const caveOpenAt = (z: Zone, p: Vec) => !!dungeonAt(z, p)?.open.has(`${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`);
/** Whether a body could stand here: open ground in the forest, or an open cell in an area. */
/** Within `clear` m of a chunked zone's roads as they're drawn (ROAD, `Cave.road`): kept clear of mobs. */
export function nearRoad(road: Set<string> | undefined, p: Vec, clear = ROAD.clear): boolean {
  if (!road?.size) return false;
  const reach = ROAD.r * CELL + clear, cx = Math.floor(p.x / CELL), cz = Math.floor(p.z / CELL), n = Math.ceil(reach / CELL);
  for (let i = cx - n; i <= cx + n; i++) for (let j = cz - n; j <= cz + n; j++)
    if (road.has(`${i},${j}`) && Math.hypot((i + 0.5) * CELL - p.x, (j + 0.5) * CELL - p.z) < reach) return true;
  return false;
}
/** Whether a zone opens below another (the city below them all): its pass is the way new arrivals come in. */
export const easierThan = (a: ZoneKind, b: ZoneKind) => (a === 'town' ? 0 : ZONE_LEVEL[a as keyof typeof ZONE_LEVEL] ?? 0) < (b === 'town' ? 0 : ZONE_LEVEL[b as keyof typeof ZONE_LEVEL] ?? 0);
/** The roads' cells from each pass in to the settlement's gates: the way through the zone from one neighbour to the
 *  next (walked back over the road from each pass's landing to the nearest gate). */
export function wayIn(road: Set<string> | undefined, exits: { land: Vec; cells: string[] }[], gates: { at: Vec }[]): Set<string> {
  const way = new Set<string>();
  if (!road?.size) return way;
  const cell = (p: Vec) => [Math.floor(p.x / CELL), Math.floor(p.z / CELL)] as const, back = new Map<string, string | null>(), queue: string[] = [];
  for (const k of road) {
    const [i, j] = k.split(',').map(Number);
    if (gates.some(g => { const [gi, gj] = cell(g.at); return Math.max(Math.abs(gi - i), Math.abs(gj - j)) <= 3; })) { back.set(k, null); queue.push(k); }
  }
  for (let q = 0; q < queue.length; q++) {
    const [i, j] = queue[q].split(',').map(Number);
    for (let di = -1; di <= 1; di++) for (let dj = -1; dj <= 1; dj++) {
      const n = `${i + di},${j + dj}`;
      if (road.has(n) && !back.has(n)) { back.set(n, queue[q]); queue.push(n); }
    }
  }
  for (const e of exits) {
    const [i, j] = cell(e.land);
    let best: string | undefined, d = Infinity;
    for (const k of back.keys()) { const [a, b] = k.split(',').map(Number), dd = Math.hypot(a - i, b - j); if (dd < d) { d = dd; best = k; } }
    for (let k: string | null | undefined = best; k; k = back.get(k)) way.add(k);
    for (const k of e.cells) if (road.has(k)) way.add(k);
  }
  return way;
}
/** Whether the walk from `a` to `b` keeps clear of the roads all the way (a mob pacing about its spot). */
export function roadFree(road: Set<string> | undefined, a: Vec, b: Vec, clear = ROAD.clear): boolean {
  if (!road?.size) return true;
  const d = Math.hypot(b.x - a.x, b.z - a.z), n = Math.max(1, Math.ceil(d));
  for (let t = 0; t <= n; t++) if (nearRoad(road, { x: a.x + (b.x - a.x) * t / n, z: a.z + (b.z - a.z) * t / n }, clear)) return false;
  return true;
}
export const standable = (z: Zone, p: Vec) => (dungeonAt(z, p) ? caveOpenAt(z, p) : openness(z, p) <= 0);

const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1]] as const;
/** How open the world is: the chance a border between forest chunks off the spanning tree opens too (the rest are
 *  ridges), and how many mouths an area can have (as many edges as it has facing the forest, apart, up to this). */
export const OPEN_EDGES = 0.65, MOUTHS = 4;

/** The world, laid out afresh from the seed (as Torchlight II lays out an overworld from its chunks):
 *  1. The start is in a chunk on the south edge. The nine areas take a 2 × 2 block of chunks each, anywhere the forest
 *     left over stays in one piece and each area meets the forest on at least two edges (for its two mouths).
 *  2. The forest's chunks are joined like a maze: a random spanning tree from the start gives the open edges (a path
 *     crosses each), a few more open now and then; the rest are ridges of rock, closed or with a gap.
 *  3. Each forest chunk has a node (its middle, nudged); paths join the nodes across the open edges. The ruins sit in
 *     the chunk furthest from the start; most other chunks have a camp beside their node, harder the further from the
 *     start.
 *  4. Each area's mouths go on its edges facing the forest (the furthest-apart pair), with a trail to each from the
 *     node of the forest chunk it faces. */
export function zone(seed: number): Zone {
  if (seed === lastSeed && lastZone) return lastZone; // (asked for over and over: the zone you're in)
  const hit = cached.get(seed);
  if (hit) { cached.delete(seed); cached.set(seed, hit); lastSeed = seed; lastZone = hit; return hit; } // (kept as the newest)
  while (cached.size >= KEEP_ZONES) {
    const old = cached.keys().next().value!;
    cached.delete(old);
    for (const k of [...propCache.keys()]) if (k.startsWith(`${old}:`)) propCache.delete(k);
  }
  const kind = zoneKind(seed), z = kind === 'town' ? townZone(seed) : biomeZone(seed, kind);
  cached.set(seed, z); lastSeed = seed; lastZone = z;
  return z;
}

/** The mobs a zone's camps hold, without keeping the zone laid out (for judging which zones have enough for a quest). */
export function zoneMobs(seed: number): EnemyType[] {
  const hit = mobsCache.get(seed);
  if (hit) return hit;
  if (mobsCache.size > 64) mobsCache.clear();
  const kind = zoneKind(seed), z = cached.get(seed) ?? (kind === 'town' ? townZone(seed) : biomeZone(seed, kind));
  const mobs = z.camps.flatMap(c => c.enemies);
  mobsCache.set(seed, mobs);
  return mobs;
}
const mobsCache = new Map<number, EnemyType[]>();
/** A zone's mobs by area: each mob area's (spreadCamps) together, every other camp on its own. */
export function zoneAreas(seed: number): EnemyType[][] {
  const hit = areasCache.get(seed);
  if (hit) return hit;
  if (areasCache.size > 64) areasCache.clear();
  const kind = zoneKind(seed), z = cached.get(seed) ?? (kind === 'town' ? townZone(seed) : biomeZone(seed, kind));
  const by = new Map<string, EnemyType[]>();
  for (const c of z.camps) { const k = c.area !== undefined ? `a${c.area}` : `c${c.id}`; by.set(k, [...(by.get(k) ?? []), ...c.enemies]); }
  areasCache.set(seed, [...by.values()]);
  return [...by.values()];
}
const areasCache = new Map<number, EnemyType[][]>();
/** The same, each mob with its camp's tier (for how hard a quest on them is: `questTier` in sim.ts). */
export function zoneTiers(seed: number): { type: EnemyType; tier: number }[][] {
  const hit = tiersCache.get(seed);
  if (hit) return hit;
  if (tiersCache.size > 64) tiersCache.clear();
  const kind = zoneKind(seed), z = cached.get(seed) ?? (kind === 'town' ? townZone(seed) : biomeZone(seed, kind));
  const by = new Map<string, { type: EnemyType; tier: number }[]>();
  for (const c of z.camps) { const k = c.area !== undefined ? `a${c.area}` : `c${c.id}`; by.set(k, [...(by.get(k) ?? []), ...c.enemies.map(type => ({ type, tier: c.tier }))]); }
  tiersCache.set(seed, [...by.values()]);
  return [...by.values()];
}
const tiersCache = new Map<number, { type: EnemyType; tier: number }[][]>();

/** A biome's zone: the whole grid one walled-in box of its open ground, the flight point
 *  near the middle of its south edge, camps harder the further you walk from it, the boss's lair in the room furthest
 *  off. */
/** A zone's second country (`Cave.alt`): the cells where soft noise over the zone (a step every 48 m, a finer one at
 *  20 m) runs highest, about two fifths of the open ground, in big patches; walls go with the ground beside them. Its
 *  own hash of the seed, so the rest of the zone lays out as before. */
function altCountry(seed: number, cave: Cave): Set<string> {
  const h = (i: number, j: number, o: number) => {
    let x = (Math.imul(i, 374761393) + Math.imul(j, 668265263) + Math.imul(seed ^ o, 1274126177)) | 0;
    x = Math.imul(x ^ (x >>> 13), 1103515245); x ^= x >>> 16;
    return (x >>> 0) / 4294967296;
  };
  const smooth = (cx: number, cz: number, g: number, o: number) => {
    const fx = cx / g, fz = cz / g, i = Math.floor(fx), j = Math.floor(fz), u = fx - i, w = fz - j, su = u * u * (3 - 2 * u), sw = w * w * (3 - 2 * w);
    const a = h(i, j, o), b = h(i + 1, j, o), c = h(i, j + 1, o), d = h(i + 1, j + 1, o);
    return a + (b - a) * su + (c - a) * sw + (a - b - c + d) * su * sw;
  };
  const b = cave.box, v = new Map<string, number>();
  for (let cx = b.cx0; cx <= b.cx1; cx++) for (let cz = b.cz0; cz <= b.cz1; cz++) v.set(`${cx},${cz}`, smooth(cx, cz, 12, 0x51ed) * 0.75 + smooth(cx, cz, 5, 0x2b7) * 0.25);
  const open = [...cave.open].map(k => v.get(k) ?? 0).sort((x, y) => x - y), cut = open[Math.floor(open.length * 0.6)] ?? 1;
  return new Set([...v].filter(([, x]) => x > cut).map(([k]) => k));
}

/** The wild plains' farmland (Steve, 2026-12-15: the golems' fields ran straight up to the centaurs; "its own chunk,
 *  that gracefully changes to the rest of the zone"), Westfall in the plains: a round stretch of lowland FARM_R m across
 *  (a soft wobble to its edge), then FARM_FRAY m where it frays into the grass cell by cell, never into the highlands,
 *  round the lowland camp with the most lowland camps near it, clear of the flight point. Every harvest golem camp is in
 *  it (any camp in it is the golems'), and none out of it. Its own random stream, so the rest
 *  of the zone lays out as before. */
const FARM_R = 60, FARM_FRAY = 16;
function farmCountry(seed: number, cave: Cave, camps: CampDef[], anchors?: { kind: MarkKind; x: number; z: number }[]): NonNullable<Cave['farm']> {
  let s = (seed ^ 0x3fa2b71) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const key = (x: number, z: number) => `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`, low = (c: Vec) => !cave.alt?.has(key(c.x, c.z));
  const golem = (g: EnemyType[]) => g.some(e => e === 'harvestgolem' || e === 'harvestwatcher');
  const wild = camps.filter(c => !c.boss), start = cave.start;
  const home = anchors?.find(a => a.kind === 'farmstead'), others = anchors?.filter(a => a.kind !== 'farmstead') ?? [];
  const at: Vec = home ? { x: home.x, z: home.z } : wild.filter(c => low(c) && Math.hypot(c.x - start.x, c.z - start.z) > FARM_R + 16)
    .map(c => ({ c, n: wild.filter(o => low(o) && Math.hypot(o.x - c.x, o.z - c.z) < FARM_R).length + r() * 0.5 }))
    .sort((a, b) => b.n - a.n)[0]?.c ?? wild[0];
  const cells = new Set<string>(), b = cave.box, wob = r() * 6.28;
  for (let cx = b.cx0; cx <= b.cx1; cx++) for (let cz = b.cz0; cz <= b.cz1; cz++) {
    const x = (cx + 0.5) * CELL, z = (cz + 0.5) * CELL, k = `${cx},${cz}`;
    if (cave.alt?.has(k) || cave.water.has(k) || others.some(o => Math.hypot(o.x - x, o.z - z) < 16)) continue; // (a chunked zone's farmland round its farmstead, off the other landmarks)
    const a = Math.atan2(z - at.z, x - at.x), d = Math.hypot(x - at.x, z - at.z) + Math.sin(a * 3 + wob) * 6 + Math.sin(a * 5 - wob) * 3;
    // (It frays toward the highlands too, rather than stopping dead at them.)
    let hi = 5;
    if (cave.alt) for (let i = -4; i <= 4; i++) for (let j = -4; j <= 4; j++) if (cave.alt.has(`${cx + i},${cz + j}`)) hi = Math.min(hi, Math.hypot(i, j));
    const fray = Math.max(0, d - FARM_R) / FARM_FRAY + Math.max(0, 4 - hi) / 4;
    if (d < FARM_R + FARM_FRAY && (fray <= 0 || r() < 1 - fray)) cells.add(k);
  }
  for (const c of wild) {
    const inside = cells.has(key(c.x, c.z)), list = PLAINS_TIERS[c.tier] ?? PLAINS_TIERS[0];
    if (inside && !golem(c.enemies)) c.enemies = [...pick(r(), list.filter(golem))];
    else if (!inside && golem(c.enemies)) c.enemies = [...pick(r(), list.filter(g => !golem(g)))];
  }
  return { cells, x: at.x, z: at.z, r: FARM_R };
}

/** How long the rope bridge model is (m), end to end: it's stretched to each bridge's span. */
const BRIDGE_LEN = 16;

/** A zone laid out from its deck of hand-built chunks (chunks.ts) instead of `layCave`: the same open, solid and
 *  chasm cells, camps and settlement yard, plus its roads, bridges, landmarks' places and the boss's lair. */
function chunkCave(r: () => number, kind: DungeonKind, box: Box, deck: ChunkDef[], plan?: ZonePlan) {
  const L = layChunks(r, deck, box, k => markRadius(k as MarkKind), kind === 'forest' ? 5 : 3, plan, WOODED.includes(kind)), yard = L.yard, key = (cx: number, cz: number) => `${cx},${cz}`;
  const lava = new Set([...L.chasm, ...L.lava]), water = new Set(L.water);
  // The cove's sea runs on past the chunks to the zone's edge along its sea sides (the plan's `sea`: the south and west
  // since Steve 2026-12-17; the north before), and the sand along it is the shallows.
  if (kind === 'cove') {
    const sea = plan?.sea ?? ['n'], x1 = L.origin.cx + CHUNK_GRID.w * CHUNK_CELLS, z1 = L.origin.cz + CHUNK_GRID.h * CHUNK_CELLS;
    const wet = (cx: number, cz: number) => (sea.includes('n') && cz < L.origin.cz + 2) || (sea.includes('s') && cz >= z1 - 2) || (sea.includes('w') && cx < L.origin.cx + 2) || (sea.includes('e') && cx >= x1 - 2);
    for (let cx = box.cx0; cx <= box.cx1; cx++) for (let cz = box.cz0; cz <= box.cz1; cz++) if (wet(cx, cz) && !L.open.has(key(cx, cz))) lava.add(key(cx, cz));
    for (const k of L.open) { const [cx, cz] = k.split(',').map(Number); if (DIRS.some(([dx, dz]) => lava.has(key(cx + dx, cz + dz)))) water.add(k); }
  }
  // Torches on open cells against the rock now and then (the cave's, the swamp's toadstools, the haunted woods' wisps, the jungle's), none in the yard.
  const torches: Vec[] = [];
  if (['cave', 'swamp', 'haunted', 'jungle'].includes(kind)) for (const k of [...L.open].sort()) {
    const [cx, cz] = k.split(',').map(Number), walls = DIRS.filter(([dx, dz]) => !L.open.has(key(cx + dx, cz + dz)) && !lava.has(key(cx + dx, cz + dz)) && cellInBox(box, cx + dx, cz + dz));
    if (!walls.length || r() >= 0.12 || L.yardCells.has(k) || L.road.has(k) || water.has(k)) continue;
    const [dx, dz] = walls[0], t = { x: (cx + 0.5 + dx * 0.38) * CELL, z: (cz + 0.5 + dz * 0.38) * CELL };
    if (Math.abs(t.x - yard.x) > SETTLEMENT.wide / 2 + 2 * CELL || Math.abs(t.z - yard.z) > SETTLEMENT.deep / 2 + 2 * CELL) torches.push(t);
  }
  const cave: Cave = { kind, name: '', box, mouths: [], entrance: yard, exit: yard, start: yard, end: yard, rooms: L.rooms, open: L.open, torches, water, lava, built: new Set(),
    alt: L.alt, road: L.road, chasm: L.chasm, bridges: L.bridges, ...(WOODED.includes(kind) ? { woods: new Set([...L.inner].filter(k => !L.alt.has(k))) } : {}), ...(kind === 'cove' ? { sea: plan?.sea ?? ['n'] } : {}),
    chunks: { origin: L.origin, placed: L.placed.map((p, n) => ({ id: p.def.id, i: p.i, j: p.j, ...(p.def.role === 'settle' ? { name: SETTLEMENT_NAME[kind], named: true } : plan?.slots[n].name ? { name: plan.slots[n].name!, named: true } : { name: p.def.name }) })) } };
  const camps: (Omit<CampDef, 'id' | 'enemies' | 'tier'> & { mark?: MarkKind })[] = L.camps.map(c => ({ x: c.x, z: c.z, cave: true, area: c.chunk, ...(c.mark ? { mark: c.mark as MarkKind } : {}) }));
  return { cave, camps, yard, gateTo: { x: yard.x, z: yard.z - SETTLEMENT.deep / 2 - 3 * CELL }, lair: L.lair as Vec | undefined, anchors: L.anchors.map(a => ({ kind: a.kind as MarkKind, x: a.x, z: a.z, rot: a.rot })), exits: L.exits, gates: L.gates };
}

/** The mobs that live only by the water (Steve, 2026-12-17: murlocs keep to a shore, never out on dry ground). */
export const BY_WATER: EnemyType[] = ['murloc', 'tideseer'];
/** How far from the water (cells) a murloc may be: its pool's or the sea's edge and a little way up the bank. */
const SHORE_CELLS = 3;
/** The open cells within SHORE_CELLS of a zone's water (its shallows, pools or sea; the crater's tar pits aren't water). */
export function shoreOf(cave: Cave): Set<string> {
  const wetCells = cave.kind === 'crater' ? [] : [...cave.water, ...(cave.kind === 'cove' ? cave.lava : [])];
  const out = new Set<string>();
  for (const k of wetCells) {
    const [cx, cz] = k.split(',').map(Number);
    for (let dz = -SHORE_CELLS; dz <= SHORE_CELLS; dz++) for (let dx = -SHORE_CELLS; dx <= SHORE_CELLS; dx++) if (dx * dx + dz * dz <= SHORE_CELLS * SHORE_CELLS + 1) {
      const n = `${cx + dx},${cz + dz}`; if (cave.open.has(n)) out.add(n);
    }
  }
  return out;
}

/** Whether a point is in or just outside a settlement whose yard's middle is `yard`. */
const nearYard = (yard: Vec, p: Vec) => Math.hypot(yard.x - p.x, yard.z - p.z) < Math.max(SETTLEMENT.wide, SETTLEMENT.deep) / 2 + 3 * CELL;
const tagOf = (c: CampDef) => [...new Set(c.enemies)].sort().join('+');
/** The kinds an area's lone wanderers are: those of the most of its camps. */
function areaKindOf(camps: CampDef[]): EnemyType[] {
  const count = (t: string) => camps.filter(c => tagOf(c) === t).length;
  return camps.map(tagOf).sort((a, b) => count(b) - count(a))[0].split('+') as EnemyType[];
}
/** WoW's way of peopling the wild (Steve, 2026-12-16): no packs walking together, but each kind in an area of its own,
 *  some `SPREAD.count` of them wandering alone a little way apart, so a quest for their drops is done in the one place.
 *  Each area's camps (a chunk's, all one kind) are the spots they're spread round: every lone one is a camp of its own
 *  (woken, pulled, cleared and back again by itself), on open ground off the roads, the water's edge, the landmarks'
 *  footings, the shrines, the lair and the settlement. A camp that isn't an area's (the boss's) stays as it is. */
export function spreadCamps(seed: number, camps: CampDef[], ok: (p: Vec, home: CampDef) => boolean): CampDef[] {
  let s = (seed ^ 0x5bd1e995) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const out: CampDef[] = [];
  const areas = new Map<number, CampDef[]>(), homesOf = new Map<number, CampDef[]>();
  for (const c of camps) if (c.area === undefined || c.boss) out.push(c); else areas.set(c.area, [...(areas.get(c.area) ?? []), c]);
  for (const [area, all] of [...areas].sort((a, b) => a[0] - b[0])) {
    // (One kind to an area: where the plains' farmland or highlands swapped some of its camps for another, the most of them win.)
    const most = areaKindOf(all).join('+'), homes = all.filter(c => tagOf(c) === most);
    const placed: CampDef[] = [];
    for (let n = 0, many = homes[0].lone ? LONE : SPREAD.count; n < many; n++) {
      const home = homes[n % homes.length];
      // (The furthest apart it can be, within reach of its spot: a few tries each at a closer and closer spacing.)
      for (let gap = SPREAD.gap, done = false; gap > SPREAD.gap * 0.62 && !done; gap *= 0.8) for (let t = 0; t < 14 && !done; t++) {
        const a = r() * Math.PI * 2, d = Math.sqrt(r()) * SPREAD.reach, p = { x: home.x + Math.cos(a) * d, z: home.z + Math.sin(a) * d };
        if (!ok(p, home) || placed.some(o => Math.hypot(o.x - p.x, o.z - p.z) < gap) || out.some(o => o.area !== undefined && o.area !== area && Math.hypot(o.x - p.x, o.z - p.z) < SPREAD.gap)) continue;
        placed.push({ id: 0, x: p.x, z: p.z, enemies: [pick(r(), home.enemies)], tier: home.tier, ...(home.cave ? { cave: true } : {}), ...(home.lone ? { lone: true } : {}), area });
        done = true;
      }
    }
    // (Every kind in the area's mix shows up at least once: the leader or caster among them.)
    for (const e of new Set(homes.flatMap(h => h.enemies))) if (placed.length && !placed.some(c => c.enemies[0] === e)) {
      const twice = placed.filter(c => placed.filter(o => o.enemies[0] === c.enemies[0]).length > 1);
      if (twice.length) twice[Math.floor(r() * twice.length)].enemies = [e];
    }
    out.push(...placed);
    homesOf.set(area, homes);
  }
  // Enough of them for the quests on them in the one area (Steve, 2026-12-18: "ensure there's enough mobs for a quest in
  // 1 area"): each quest's best area (its most of the quest's mobs) topped up with them till clearing it once gives the
  // items with some to spare (SPREAD.quest), the extra ones spread a little wider. Added after the rest, so the others
  // keep their spots and ids.
  for (const q of QUESTS) {
    if (q.off || !killQuest(q)) continue;
    const want = Math.ceil(q.need / q.chance * SPREAD.quest), mine = (c: CampDef) => q.from.includes(c.enemies[0]);
    let best = -1, most = 0;
    for (const [area, homes] of homesOf) {
      if (homes[0].lone) continue;
      const n = out.filter(c => c.area === area && mine(c)).length;
      if (n > most) { most = n; best = area; }
    }
    if (best < 0 || most >= want) continue;
    const homes = homesOf.get(best)!, kinds = [...new Set(homes.flatMap(h => h.enemies))].filter(e => q.from.includes(e));
    const placed = out.filter(c => c.area === best);
    for (let n = most, k = 0, fails = 0; n < want && fails < homes.length * 5; k++) {
      const home = homes[k % homes.length], reach = SPREAD.reach * Math.sqrt((placed.length + 1) / SPREAD.count) * (1 + 0.25 * Math.floor(fails / homes.length));
      let done = false;
      for (let gap = SPREAD.gap; gap > SPREAD.gap * 0.5 && !done; gap *= 0.8) for (let t = 0; t < 14 && !done; t++) {
        const a = r() * Math.PI * 2, d = Math.sqrt(r()) * reach, p = { x: home.x + Math.cos(a) * d, z: home.z + Math.sin(a) * d };
        if (!ok(p, home) || placed.some(o => Math.hypot(o.x - p.x, o.z - p.z) < gap) || out.some(o => o.area !== undefined && o.area !== best && Math.hypot(o.x - p.x, o.z - p.z) < SPREAD.gap)) continue;
        const c: CampDef = { id: 0, x: p.x, z: p.z, enemies: [kinds[n % kinds.length]], tier: home.tier, ...(home.cave ? { cave: true } : {}), area: best };
        placed.push(c); out.push(c); n++; done = true;
      }
      if (!done) fails++;
    }
  }
  return out.map((c, n) => ({ ...c, id: n + 1 }));
}

/** The seed every planned zone is laid out from, whatever the character's: one map for everyone (Steve, 2026-12-17). */
const PLAN_SEED = 1;
/** Who a planned slot's pocket is (plans.ts): every one of the zone's groups at its tier (or the nearest tier that has
 *  them) holding that kind, together, so its casters, leaders and machines come along in their numbers. */
function planGroup(list: EnemyType[][][], tier: number, mob: EnemyType): EnemyType[] {
  for (let d = 0; d < list.length; d++) for (const t of [tier - d, tier + d]) {
    const of = (list[t] ?? []).filter(g => g.includes(mob));
    if (of.length) return of.flat();
  }
  return [mob, mob, mob];
}

function biomeZone(seed: number, kind: DungeonKind): Zone {
  const plan = ZONE_PLANS[kind];
  if (plan) seed = zoneSeed(PLAN_SEED, kind);
  let s = seed;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const box: Box = { cx0: -WORLD.hw / CELL, cx1: WORLD.hw / CELL - 1, cz0: -WORLD.hh / CELL, cz1: WORLD.hh / CELL - 1 };
  const deck = CHUNK_DECKS[kind], land = { cx: Math.floor((box.cx0 + box.cx1) / 2) + Math.floor((r() - 0.5) * 2 * CC), cz: box.cz1 - 5 };
  const laid = deck ? chunkCave(r, kind, box, deck, plan) : layCave(r, kind, box, land), cave = laid.cave;
  const list = TIER_TABLES[kind];
  // Harder the further you walk from the flight point: four tiers over the walk to the furthest camp.
  const dist = walkDist(cave.open, cave.start), far = (p: Vec) => dist.get(`${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`) ?? 0;
  const most = Math.max(1, ...laid.camps.map(far));
  // (A chunked zone's chunk is one mob area: every camp in it the same kind, at the tier of the chunk's middling walk.)
  // (Its kind the one the zone has fewest areas of yet, so with only a score of areas every kind still has its own somewhere.)
  const areaTier = new Map<number, number>(), areaKind = new Map<number, EnemyType[]>(), used = new Map<EnemyType, number>();
  // (Murlocs only by the water (Steve, 2026-12-17): their groups go only to camps, and areas, with water near them.)
  const shore = shoreOf(cave), wet = (p: Vec) => shore.has(`${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`);
  const dryOut = (groups: EnemyType[][], isWet: boolean) => { if (isWet) return groups; const dry = groups.filter(g => !g.some(e => BY_WATER.includes(e))); return dry.length ? dry : groups; };
  const leastUsed = (groups: EnemyType[][]) => {
    const score = (g: EnemyType[]) => Math.max(...g.map(e => used.get(e) ?? 0)), low = Math.min(...groups.map(score));
    return pick(r(), groups.filter(g => score(g) === low));
  };
  for (const c of laid.camps) if (c.area !== undefined && !areaTier.has(c.area)) {
    const of = laid.camps.filter(o => o.area === c.area), mean = of.reduce((t, o) => t + far(o), 0) / of.length;
    areaTier.set(c.area, Math.min(list.length - 1, Math.floor(mean / most * list.length * 0.999)));
  }
  // A planned zone's slots say who lives where (plans.ts): a pocket of one kind at its tier, a few lone wildlife on quiet
  // ground, or nobody.
  const camps: CampDef[] = plan ? laid.camps.flatMap(({ mark: _m, ...c }, n) => {
    const slot = c.area !== undefined ? plan.slots[c.area] : undefined;
    if (!slot || (!slot.mob && !slot.lone)) return [];
    const tier = slot.mob ? Math.min(list.length - 1, slot.tier ?? areaTier.get(c.area!)!) : areaTier.get(c.area!)!;
    return [{ id: n + 1, ...c, enemies: slot.mob ? planGroup(list, tier, slot.mob) : [slot.lone!], tier, ...(slot.mob ? {} : { lone: true }) }];
  }).map((c, n) => ({ ...c, id: n + 1 })) : laid.camps.map(({ mark, ...c }, n) => {
    const tier = c.area !== undefined ? areaTier.get(c.area)! : Math.min(list.length - 1, Math.floor(far(c) / most * list.length * 0.999));
    // (A landmark chunk's camps are its landmark's own people, where the tier has any.)
    const isWet = c.area !== undefined ? laid.camps.some(o => o.area === c.area && wet(o)) : wet(c);
    const own = mark ? dryOut(list[tier], isWet).filter(g => g.some(e => markMobs(mark).includes(e))) : [], from = own.length ? own : dryOut(list[tier], isWet);
    // (The first area by the water goes to the murlocs, where the zone has them and none have an area yet.)
    const shoreFolk = isWet && !BY_WATER.some(e => used.has(e)) ? from.filter(g => g.some(e => BY_WATER.includes(e))) : [];
    const enemies = (c.area !== undefined && areaKind.get(c.area)) || [...(c.area !== undefined ? leastUsed(shoreFolk.length ? shoreFolk : from) : pick(r(), from))];
    if (c.area !== undefined && !areaKind.has(c.area)) for (const e of new Set(enemies)) used.set(e, (used.get(e) ?? 0) + 1);
    if (c.area !== undefined && !areaKind.has(c.area)) areaKind.set(c.area, enemies);
    return { id: n + 1, ...c, enemies: [...enemies], tier };
  });
  // (A planned zone's passes out: nothing stands in the way, from the road's landing out to the mouth.)
  const passes = 'exits' in laid ? laid.exits as ChunkExit[] : [], nearPass = (p: Vec) => passes.some(e => Math.hypot(e.at.x - p.x, e.at.z - p.z) < 26 || Math.hypot(e.land.x - p.x, e.land.z - p.z) < 16);
  // The lair: the room the longest walk from the flight point (or the chunked zone's own lair, in its room).
  const mid = (q: Cave['rooms'][number]) => ({ x: (q.x + q.w / 2) * CELL, z: (q.z + q.h / 2) * CELL });
  const inRoom = (q: Cave['rooms'][number], p: Vec) => p.x >= (q.x - 3) * CELL && p.x < (q.x + q.w + 3) * CELL && p.z >= (q.z - 3) * CELL && p.z < (q.z + q.h + 3) * CELL;
  const lairRoom = laid.lair ? cave.rooms.find(q => inRoom(q, laid.lair!))! : [...cave.rooms].sort((a, b) => far(mid(b)) - far(mid(a)))[0], lair = laid.lair ?? snapOpen(cave, mid(lairRoom));
  const siteCells = new Map<string, Prop[]>();
  if (kind === 'cove') coveDressing(r, cave, camps, lair, siteCells);
  if ((kind === 'plains' || kind === 'canyons') && !deck) cave.alt = altCountry(seed, cave);
  if (kind === 'plains') cave.farm = farmCountry(seed, cave, camps, laid.anchors);
  const siteClear = new Set<string>(), marks = laid.anchors ? placeMarksAt(seed, laid.anchors, siteCells, siteClear) : placeMarks(seed, kind, cave, camps, [lair, cave.start], siteCells, siteClear);
  // (The Hinterlands' great crag, round the gryphons' aerie.)
  const aerie = marks.find(m => m.kind === 'aerie');
  if (aerie) cave.peak = { x: aerie.x, z: aerie.z, r: 46 };
  // (The bridges over a chunked zone's chasms, as scenery of their own.)
  for (const b of cave.bridges ?? []) { const k = `${Math.floor(b.x / CELL)},${Math.floor(b.z / CELL)}`; siteCells.set(k, [...(siteCells.get(k) ?? []), { kind: 'lm_rope_bridge', x: b.x, z: b.z, rot: b.rot, scale: b.len / BRIDGE_LEN, r: 0 }]); }
  if (cave.farm) farmFields(seed, cave, [lair, cave.start], siteCells, siteClear);
  // WoW's way (Steve, 2026-12-16): no packs; each area's camps become its kind's lone wanderers spread over it.
  const key = (p: Vec) => `${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`;
  const spread = deck ? spreadCamps(seed, camps, (p, home) => {
    const k = key(p), h = key(home);
    if (!cave.open.has(k) || cave.lava.has(k) || cave.built.has(k) || nearRoad(cave.road, p) || siteClear.has(k) || nearYard(laid.yard, p) || nearPass(p)) return false;
    // (The same country as its spot: the shallows or dry ground, the highlands or the lowland, the farmland or not, so the
    // naga keep to the water, the owlbeasts to the heights and the harvest golems to the fields.)
    if (cave.water.has(k) !== cave.water.has(h) || !!cave.alt?.has(k) !== !!cave.alt?.has(h) || !!cave.farm?.cells.has(k) !== !!cave.farm?.cells.has(h)) return false;
    if (home.enemies.some(e => BY_WATER.includes(e)) && !wet(p)) return false; // (and the murlocs by the water)
    return Math.hypot(lair.x - p.x, lair.z - p.z) > SPREAD.lair;
  }) : camps;
  // (The roads in are walked by those just come up to the zone's level (Steve, 2026-12-18: "level 16 spiders on the path
  // to the town"; "just roads into the zones city to have easy mobs... roads out can be hard"): whoever stands near the
  // road from a pass from an easier zone (or the city) to the settlement is of the easiest tier.)
  const ways = passes.filter(e => easierThan(e.to, kind));
  const way = 'gates' in laid && ways.length ? wayIn(cave.road, ways, laid.gates as { at: Vec }[]) : undefined;
  // (A quiet stretch's wildlife all of them, where any of it is by the way; a pocket's only those by it.)
  const byWay = (c: CampDef) => !c.boss && !!way?.size && nearRoad(way, c, WAY_IN.reach);
  const wild = new Set(spread.filter(c => c.lone && c.area !== undefined && byWay(c)).map(c => c.area));
  const placedCamps = way?.size ? spread.map(c => c.tier > 0 && (byWay(c) || (c.lone && wild.has(c.area))) ? { ...c, tier: 0 } : c) : spread;
  cave.name = BIOME_LABEL[kind];
  // The settlement where you land (its gates toward its passes: Steve 2026-12-17), the flight master inside.
  const town = layTown(r, laid.yard, (laid as { gates?: { side: Side; toward: Vec }[] }).gates?.map(g => ({ side: g.side, toward: g.toward })) ?? [{ side: 'n' as Side, toward: laid.gateTo }], SETTLEMENT.wide, SETTLEMENT.deep, 'settlement', [0, 1, 2].map(k => giverOf(kind, k).look), !!WALLED[kind]);
  town.name = SETTLEMENT_NAME[kind];
  const chunks = Array.from({ length: CHUNKS.w }, () => Array<DungeonKind | 'forest'>(CHUNKS.h).fill(kind));
  return { kind, name: cave.name, start: { ...town.flight.land }, flight: town.flight, paths: town.streets.map(([a, b]) => [a, b]), camps: placedCamps, ruins: kind === 'forest' ? { x: lair.x, z: lair.z, r: RUINS_R } : { x: 1e5, z: 1e5, r: 0 }, dungeons: [cave], startIn: kind, town,
    townCells: cellsOf(town), woods: [], lairs: { [kind]: lair }, woodOf: new Map(), chunks, ridges: [], siteCells, marks, siteClear, ...('exits' in laid && (laid.exits as ChunkExit[]).length ? { exits: laid.exits as ChunkExit[] } : {}) };
}

/** A town's pieces, by cell. */
function cellsOf(town: Town): Map<string, Prop[]> {
  const cells = new Map<string, Prop[]>();
  for (const p of town.pieces) { const key = `${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`; cells.set(key, [...(cells.get(key) ?? []), p]); }
  return cells;
}

/** How much forest the city's zone shows round its walls on the maps (m); the scenery goes on CITY_SCENERY m further,
 *  as far as the camera sees from inside the walls, and stops there. */
export const CITY_MARGIN = 16, CITY_SCENERY = 40;
/** How far out of the city's north gate the road on to the Goldmeadows begins. */
export const CITY_OUT = 26;

/** Your city: a zone of its own, the big walled town in the middle of the grid with the forest thick all round it (its
 *  south, east and west gates walled up: you leave by the grand north gate or the flight master, near the south wall, where you land; its barracks and archery range by the north wall). */
/** The city's own seed, whatever the character's town seed (its clutter, its townsfolk). */
const CITY_SEED = 4242;
function townZone(_seed: number): Zone {
  let s = CITY_SEED; // (one city for everyone, whatever its seed: Steve, 2026-12-16)
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const c = { x: CELL / 2, z: CELL * 4 };
  // (The grand north gate in the middle of the north wall, at the head of the main avenue (Steve 2026-12-17: "centre
  // top, not top left"): the road on to the Goldmeadows.)
  const town = layTown(r, c, [...(['s', 'e', 'w'] as Side[]).map(side => ({ side, toward: c })), { side: 'n' as Side, toward: { x: c.x + 4, z: c.z } }], TOWN.wide, TOWN.deep, 'city');
  const chunks = Array.from({ length: CHUNKS.w }, () => Array<DungeonKind | 'forest'>(CHUNKS.h).fill('forest'));
  // (Its north gate is the road on to the Goldmeadows, on foot: Steve 2026-12-17, "Have the city lead to the first zone",
  // "Have the gate open north for the city, so you're progressing forwards".)
  const g0 = town.gates.find(g => g.side === 'n')!, out = SIDE_OUT[g0.side];
  const exits: ChunkExit[] = [{ to: 'plains', side: g0.side, at: { x: g0.at.x + out.x * CITY_OUT, z: g0.at.z + out.z * CITY_OUT },
    land: { x: g0.at.x - out.x * 6, z: g0.at.z - out.z * 6 }, face: Math.atan2(-out.x, -out.z), cells: [] }];
  const M = CITY_MARGIN, bounds = { x0: town.x - town.wide / 2 - M, z0: town.z - town.deep / 2 - CITY_OUT - 8, x1: town.x + town.wide / 2 + M, z1: town.z + town.deep / 2 + M };
  return { kind: 'town', name: town.name, start: { ...town.flight.land }, flight: town.flight, startIn: 'forest', town, townCells: cellsOf(town), bounds, woods: [{ name: town.name }], woodOf: new Map(),
    exits, lairs: {}, paths: [...town.streets.map(([a, b]) => [a, b] as [Vec, Vec]), [g0.at, exits[0].at]], camps: [], ruins: { x: 1e5, z: 1e5, r: 0 }, dungeons: [], chunks, ridges: [], siteCells: new Map() };
}

/** The nearest open cell's middle to a point (the point itself if it's on open ground). */
function snapOpen(cave: Cave, p: Vec): Vec {
  const k = `${Math.floor(p.x / CELL)},${Math.floor(p.z / CELL)}`;
  if (cave.open.has(k)) return p;
  let best = p, bd = Infinity;
  for (const o of cave.open) { const [cx, cz] = o.split(',').map(Number), q = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL }, d = Math.hypot(q.x - p.x, q.z - p.z); if (d < bd) { bd = d; best = q; } }
  return best;
}

/** The pirate cove's own: its tentacles' and naga's camps moved out into the shallows; the pirates' shacks behind some of their
 *  camps (each takes its cell: solid), with a cannon, barrels and chests about them; jetties running out from the shore
 *  into the sea, a ship moored off it and a boat drawn up on the sand; and a heap of gold in the captain's lair. */
function coveDressing(r: () => number, cave: Cave, camps: CampDef[], lair: Vec, cells: Map<string, Prop[]>) {
  const key = (cx: number, cz: number) => `${cx},${cz}`, cellOf = (p: Vec) => key(Math.floor(p.x / CELL), Math.floor(p.z / CELL));
  const mid = (k: string) => { const [cx, cz] = k.split(',').map(Number); return { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL }; };
  const put = (p: Prop) => { const k = cellOf(p); cells.set(k, [...(cells.get(k) ?? []), p]); };
  const start = cave.start, clearOf = (p: Vec, d: number) => Math.hypot(p.x - start.x, p.z - start.z) > d && Math.hypot(p.x - lair.x, p.z - lair.z) > 10;
  // The tentacles reach up out of the shallows, and the naga keep to them: each such camp to the nearest stretch of
  // them clear of the other camps.
  const shallows = [...cave.water].sort().map(mid).filter(w => clearOf(w, 26));
  // (Since the pirates left (Steve, 2026-12-14: only mobs rebuilt WoW-style), the naga hold the whole cove: every other
  // naga camp keeps to the sand, so the shore's landmarks still have camps beside them.)
  let ashore = false;
  for (const c of camps) {
    if (!c.enemies.includes('tentacle') && !c.enemies.includes('naga') && !c.enemies.includes('waterelemental')) continue;
    if (!c.enemies.includes('waterelemental') && !c.enemies.includes('tentacle') && (ashore = !ashore)) continue;
    let spot: Vec | null = null, bd = Infinity;
    for (const w of shallows) { const d = Math.hypot(w.x - c.x, w.z - c.z); if (d < bd && camps.every(o => o === c || Math.hypot(o.x - w.x, o.z - w.z) > 14)) { bd = d; spot = w; } }
    if (spot) { c.x = spot.x; c.z = spot.z; }
  }
  // Shacks behind (north of) about half the pirates' camps: a cell of sand, not the shallows, whose open neighbours
  // still join up round it (so taking it cuts nothing off).
  const RING = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];
  const cutsNothing = (cx: number, cz: number) => {
    const on = RING.map(([dx, dz]) => cave.open.has(key(cx + dx, cz + dz))), part = Array<number>(8).fill(-1);
    let n = 0;
    for (let i = 0; i < 8; i++) if (on[i] && part[i] < 0) { for (let j = i; on[j % 8] && part[j % 8] < 0; j++) part[j % 8] = n; for (let j = i + 7; on[j % 8] && part[j % 8] < 0; j--) part[j % 8] = n; n++; }
    return new Set([0, 2, 4, 6].filter(i => on[i]).map(i => part[i])).size <= 1;
  };
  for (const c of camps) {
    if (!c.enemies.some(e => e === 'corsair' || e === 'finback' || e === 'jawbrute') || r() < 0.45) continue;
    const at = { x: c.x + (r() - 0.5) * 6, z: c.z - 8 - r() * 3 }, k = cellOf(at), [cx, cz] = k.split(',').map(Number);
    if (!cave.open.has(k) || cave.water.has(k) || !clearOf(mid(k), 20) || camps.some(o => Math.hypot(o.x - mid(k).x, o.z - mid(k).z) < 6) || !cutsNothing(cx, cz)) continue;
    cave.open.delete(k);
    cave.built.add(k);
    const m = mid(k), face = Math.atan2(c.x - m.x, c.z - m.z), kind = pick(r(), ['pk_house_2', 'pk_house_2', 'pk_house_3']);
    put({ kind, x: m.x, z: m.z, rot: face, scale: kind === 'pk_house_3' ? 0.62 : 0.85, r: 0 });
    const by = (a: number, d: number) => ({ x: m.x + Math.sin(face + a) * d, z: m.z + Math.cos(face + a) * d });
    put({ kind: 'pk_cannon', ...by(0.6, 4), rot: face + (r() - 0.5) * 0.6, scale: 1.3, r: 0 });
    put({ kind: pick(r(), ['pk_barrel', 'pk_chest', 'pk_bucket']), ...by(-0.9, 3.4), rot: r() * 6.28, scale: 1.3, r: 0 });
    put({ kind: 'pk_barrel', ...by(-1.2, 3.9), rot: r() * 6.28, scale: 1.3, r: 0 });
  }
  // Jetties: from shallows with the open sea straight north of them, running out over it.
  const shore = [...cave.water].sort().filter(k => { const [cx, cz] = k.split(',').map(Number); return [1, 2, 3].every(n => cave.lava.has(key(cx, cz - n))) && clearOf(mid(k), 20); });
  for (let n = 0, tries = 0; n < 5 && shore.length && tries < 30; tries++) {
    const k = shore[Math.floor(r() * shore.length)], m = mid(k);
    if ([...cells.values()].flat().some(p => p.kind === 'pk_dock' && Math.abs(p.x - m.x) < 40)) continue;
    for (let j = 0; j < 4; j++) put({ kind: j === 3 && r() < 0.5 ? 'pk_dock_broken' : 'pk_dock', x: m.x, z: m.z - 2.5 - j * 3.4, rot: 0, scale: 1.3, r: 0 });
    put({ kind: 'pk_dock_pole', x: m.x + 1.6, z: m.z - 3, rot: 0, scale: 1.3, r: 0 });
    // A ship moored at the end of the first, and boats drawn up by the others.
    if (n === 0) put({ kind: 'pk_ship_large', x: m.x + 7, z: m.z - 20, rot: Math.PI / 2 + (r() - 0.5) * 0.3, scale: 1.4, r: 0 });
    else put({ kind: 'pk_ship_small', x: m.x - 3.5, z: m.z - 5, rot: r() * 6.28, scale: 1.2, r: 0 });
    n++;
  }
  // The captain's hoard in his lair.
  put({ kind: 'pk_chest_gold', x: lair.x, z: lair.z - 3.5, rot: 0, scale: 1.3, r: 0 });
  put({ kind: 'pk_goldbag', x: lair.x + 1.6, z: lair.z - 3, rot: 0.6, scale: 1.3, r: 0 });
  put({ kind: 'pk_coins', x: lair.x - 1.5, z: lair.z - 3.2, rot: 2, scale: 1.4, r: 0 });
}

function segDist(p: Vec, a: Vec, b: Vec): number {
  const dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz;
  const t = l2 ? Math.max(0, Math.min(1, ((p.x - a.x) * dx + (p.z - a.z) * dz) / l2)) : 0;
  return Math.hypot(p.x - (a.x + dx * t), p.z - (a.z + dz * t));
}

/** How far a point is from open ground (a path, a camp clearing, a landmark or the ruins): 0 means you're on it. Only
 *  the near stretch matters (the forest is as thick as it gets OPEN_REACH m off), so the open ground is bucketed into
 *  16 m squares, each holding what comes within OPEN_REACH of it, and a point only looks at its own square's. */
export function openness(z: Zone, p: Vec): number {
  const ix = openIndex(z), list = ix.get(`${Math.floor(p.x / OPEN_BUCKET)},${Math.floor(p.z / OPEN_BUCKET)}`);
  let d: number = OPEN_REACH;
  if (list) for (const f of list) d = Math.min(d, f.b ? segDist(p, f.a, f.b) - f.r : Math.hypot(p.x - f.a.x, p.z - f.a.z) - f.r);
  return Math.max(0, d);
}
const OPEN_BUCKET = 16, OPEN_REACH = 24;
type OpenBit = { a: Vec; b?: Vec; r: number };
const openIndexes = new WeakMap<Zone, Map<string, OpenBit[]>>();
function openIndex(z: Zone): Map<string, OpenBit[]> {
  const hit = openIndexes.get(z);
  if (hit) return hit;
  const bits: OpenBit[] = [];
  for (const path of z.paths) for (let i = 0; i < path.length - 1; i++) bits.push({ a: path[i], b: path[i + 1], r: 2.5 });
  for (const c of z.camps) if (!c.cave) bits.push({ a: c, r: c.boss ? 10 : 7 });
  if (z.dungeons) for (const g of z.dungeons) for (const m of [g.entrance, g.exit]) bits.push({ a: m, r: g.kind === 'crypt' && m === g.entrance ? GRAVEYARD : 6.5 });
  bits.push({ a: z.ruins, r: z.ruins.r });
  if (z.town) {
    bits.push({ a: z.town, r: z.town.wide > 40 ? 9 : 4.5 }); // (the square)
    if (z.kind !== 'town') for (const [a, b] of z.town.streets) bits.push({ a, b, r: 2.5 }); // (a settlement's streets: the city's are its paths)
    for (const [a, b] of z.town.lanes) bits.push({ a, b, r: 0.9 }); // (the paths to the doors)
  }
  bits.push({ a: z.start, r: 5 }); // a clearing round the start
  const ix = new Map<string, OpenBit[]>();
  for (const f of bits) {
    const e = f.b ?? f.a, R = OPEN_REACH + f.r;
    const i0 = Math.floor((Math.min(f.a.x, e.x) - R) / OPEN_BUCKET), i1 = Math.floor((Math.max(f.a.x, e.x) + R) / OPEN_BUCKET);
    const j0 = Math.floor((Math.min(f.a.z, e.z) - R) / OPEN_BUCKET), j1 = Math.floor((Math.max(f.a.z, e.z) + R) / OPEN_BUCKET);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      // (Only the squares it really comes within reach of.)
      const c = { x: (i + 0.5) * OPEN_BUCKET, z: (j + 0.5) * OPEN_BUCKET }, far = (f.b ? segDist(c, f.a, f.b) : Math.hypot(c.x - f.a.x, c.z - f.a.z)) - f.r;
      if (far > OPEN_REACH + OPEN_BUCKET * 0.71) continue;
      const k = `${i},${j}`, l = ix.get(k);
      if (l) l.push(f); else ix.set(k, [f]);
    }
  }
  openIndexes.set(z, ix);
  return ix;
}

/** A seeded random stream for one cell. */
function cellRng(seed: number, cx: number, cz: number) {
  let s = (seed * 73856093) ^ (cx * 19349663) ^ (cz * 83492791);
  return () => { let r: number; [r, s] = rand(s); return r; };
}

/** How far the graveyard round the crypt's mausoleum reaches. */
export const GRAVEYARD = 12;
const MK = 1.1; // the Props MegaKit's models (real-world metres)
const PROP_SCALE = 5, RUIN_SCALE = 0.75, FOREST = 0.73, RB = 0.9, HW = 0.9, CRYPT_WALL = 1; // RB: Resource Bits (the cave's ore, stone and timber)
// The Forest Nature Pack's models (public/models/props/f_*), made for KayKit's characters at their own size: our knight
// is 0.73 of that, so everything here is scaled to match (FOREST).
const letters = (base: string, n: number) => Array.from({ length: n }, (_, k) => `${base}_${String.fromCharCode(97 + k)}`);
// The trees. Where you'd see them (glades and the edge of the woods): the Ultimate Nature Pack's oaks, birches and pines.
// Deep in the woods (two to a cell, so many more of them): the lighter Forest Nature Pack and Medieval Hexagon pines,
// the tallest now and then. (The pack's blob- and box-topped broadleaves looked like placeholders.) TREE_SCALE sizes
// each to the forest.
const NEAR_TREES = [...Array.from({ length: 5 }, (_, k) => `un_oak_${k + 1}`), ...Array.from({ length: 5 }, (_, k) => `un_birch_${k + 1}`), ...Array.from({ length: 5 }, (_, k) => `un_pine_${k + 1}`)];
const TREES = ['f_tree_4_a', 'f_tree_4_b', 'f_tree_4_a', 'f_tree_4_b', 'f_tree_4_c', 'tree_a', 'tree_b', 'tree_b'];
const TREE_SCALE: Record<string, number> = { tree_a: 3.6 / FOREST, tree_b: 3.6 / FOREST, f_tree_4_c: 0.8 };
const tree = (kind: string, k: number) => (kind.startsWith('un_') ? 2 * k : kind.startsWith('fe_') ? 2.5 * k : FOREST * k * (TREE_SCALE[kind] ?? 1));
// Highbough's (Feralas): tall oaks and willows in deep green with mossy trunks (fe_* in ui/world.ts's ALIAS), and mossy boulders.
const FE_TREES = [...[1, 2, 3, 4, 5].map(k => `fe_oak_${k}`), 'fe_oak_1', 'fe_oak_3', 'fe_willow_1', 'fe_willow_3'];
const FE_ROCKS = ['a', 'b', 'c', 'd', 'e'].map(k => `fe_rock_${k}`);
const FE_BUSHES = ['a', 'b', 'c', 'd', 'e', 'f'].map(k => `fe_bush_${k}`); // (the undergrowth in Feralas's deeper green)
const BARE = ['un_dead_1', 'un_dead_2']; // (dead trees, now and then)
const BUSHES = [...letters('f_bush_1', 7), ...letters('f_bush_2', 6), ...letters('f_bush_3', 3), ...letters('f_bush_4', 6)];
const ROCKS = [...letters('f_rock_1', 17), ...letters('f_rock_3', 18)];
const PEBBLES = letters('f_rock_2', 8);
const GRASS = [...letters('f_grass_1', 2), ...letters('f_grass_2', 2)]; // the lighter tufts only (the denser ones cost ~10× the triangles)
const pick = <T,>(r: number, list: T[]) => list[Math.min(list.length - 1, Math.floor(r * list.length))];

const propCache = new Map<string, Prop[]>();

/** The scenery in one cell: trees thicken with distance from open ground, rocks and bushes scatter, camps get tents
 *  and crates, the ruins get walls and pillars, and mountains ring the edge of the zone. */
export function cellProps(seed: number, cx: number, cz: number): Prop[] {
  const key = `${seed}:${cx}:${cz}`;
  const hit = propCache.get(key);
  if (hit) return hit;
  const z = zone(seed), rnd = cellRng(seed, cx, cz), out: Prop[] = [];
  const x0 = cx * CELL, z0 = cz * CELL;
  // (The city's zone: nothing past what you can see from inside its walls.)
  if (z.bounds && (x0 + CELL < z.bounds.x0 - CITY_SCENERY || x0 > z.bounds.x1 + CITY_SCENERY || z0 + CELL < z.bounds.z0 - CITY_SCENERY || z0 > z.bounds.z1 + CITY_SCENERY)) { propCache.set(key, out); return out; }
  // The city or settlement (and a strip round its walls): its own pieces only.
  // (And the city's road out of its north gate, between the statues: kept clear of the woods.)
  const mid = { x: x0 + CELL / 2, z: z0 + CELL / 2 }, valley = z.kind === 'town' && z.exits?.some(e => segDist(mid, e.land, e.at) < GRAND.across + 4);
  if (z.town && (valley || inTown(z.town, mid, 3))) { const c = z.townCells.get(`${cx},${cz}`) ?? []; propCache.set(key, c); return c; }
  if (dungeonAt(z, { x: x0 + CELL / 2, z: z0 + CELL / 2 })) {
    const k = `${cx},${cz}`, mark = z.siteClear?.has(k) && dungeonAt(z, { x: x0 + 2, z: z0 + 2 })!.open.has(k); // (a landmark's ground: its pieces only)
    const c = [...(mark ? [] : grow(z, dungeonAt(z, { x: x0 + 2, z: z0 + 2 }), cx, cz, fitLow(caveProps(z, cx, cz, rnd)))), ...(z.siteCells.get(k) ?? [])]; propCache.set(key, c); return c;
  }
  const p = { x: x0 + CELL / 2 + (rnd() - 0.5) * CELL * 0.7, z: z0 + CELL / 2 + (rnd() - 0.5) * CELL * 0.7 };
  const rot = rnd() * Math.PI * 2;
  // The world's edge (not the south, behind the camera) and the areas' walls are ringed with mountains.
  const edge = Math.min(p.z < SOUTH ? Math.min(WORLD.hw - Math.abs(p.x), WORLD.hh - Math.abs(p.z)) : 99, ...z.dungeons.map(d => boxDist(d.box, p) + 1));
  const open = openness(z, p);
  const ruin = Math.hypot(p.x - z.ruins.x, p.z - z.ruins.z);
  const ridge = z.ridges.find(rg => { const d = Math.min(...rg.pts.slice(1).map((q, k) => segDist(p, rg.pts[k], q))), l = Math.hypot(rg.b.x - rg.a.x, rg.b.z - rg.a.z), f = ((p.x - rg.a.x) * (rg.b.x - rg.a.x) + (p.z - rg.a.z) * (rg.b.z - rg.a.z)) / (l * l); return d < 2.6 && !(rg.gap && f > 0.38 && f < 0.62); });
  // (A planned zone's ways out on foot: the mountains part round each mouth, so the road runs on out of sight.)
  const pass = z.exits?.some(e => Math.hypot(e.at.x - p.x, e.at.z - p.z) < 26);
  // (Nor out on the cove's sea.)
  const sea = z.dungeons[0]?.sea, b = z.dungeons[0]?.box;
  if (sea && b && sea.some(sd => sd === 'n' ? p.z < b.cz0 * CELL : sd === 's' ? p.z > (b.cz1 + 1) * CELL : sd === 'w' ? p.x < b.cx0 * CELL : p.x > (b.cx1 + 1) * CELL)) { propCache.set(key, out); return out; }
  if (edge < 6 && open > 7 && !pass) {
    // The edge of the world: mountains (not to the south, behind the camera, where they'd block the view, nor where a
    // trail goes through to an area).
    if (z.kind === 'plague') { if (rnd() < 0.6) out.push({ kind: pick(rnd(), ['pl_rock_b', 'pl_rock_c', 'pl_rock_d']), x: p.x, z: p.z, rot, scale: 8 + rnd() * 4, r: 5 }); } // (the Plaguelands: grey blighted crags, no green hills)
    else if (z.kind === 'crater') { if (rnd() < 0.6) out.push({ kind: pick(rnd(), ['cr_rock_a', 'cr_rock_b', 'cr_rock_d']), x: p.x, z: p.z, rot, scale: 8 + rnd() * 4, r: 5 }); } // (the crater's rim: great dark crags)
    else if (z.kind === 'canyons') { if (rnd() < 0.6) out.push({ kind: pick(rnd(), ['sv_rock_b', 'sv_rock_c', 'sv_rock_d']), x: p.x, z: p.z, rot, scale: 8 + rnd() * 4, r: 5 }); } // (the red canyons: great red crags, no green hills)
    else if (z.kind === 'barrens') { if (rnd() < 0.55) out.push({ kind: pick(rnd(), ['bn_rock_b', 'bn_rock_c', 'bn_rock_d']), x: p.x, z: p.z, rot, scale: 7 + rnd() * 3, r: 5 }); } // (the Barrens: dusty tan bluffs, no green hills)
    else if (rnd() < 0.55) out.push({ kind: z.kind === 'town' ? 'mountain' : `${z.kind}${1 + Math.floor(rnd() * 3)}_mountain`, x: p.x, z: p.z, rot, scale: 6 + rnd() * 2, r: 5 }); // (a wild zone's own crags, lm_crag in its rock: ui/world.ts CRAG_ROCK)
  } else if (ridge && open > 1.5) {
    // A ridge between two forest chunks that aren't joined: a wall of rock (with a gap in the middle, sometimes).
    out.push({ kind: pick(rnd(), ['rock_a', 'rock_b', 'rock_c', 'rock_d', 'rock_e']), x: p.x, z: p.z, rot, scale: PROP_SCALE * (0.75 + rnd() * 0.4), r: 1.7 });
    if (rnd() < 0.5) { const kind = pick(rnd(), TREES); out.push({ kind, x: x0 + rnd() * CELL, z: z0 + rnd() * CELL, rot: rnd() * 6.28, scale: tree(kind, 0.9 + rnd() * 0.3), r: 0.7 }); }
  } else if (ruin < z.ruins.r + 3 && ruin > z.ruins.r - 4) {
    // The ruins' broken outer wall, with gaps.
    const a = Math.atan2(p.x - z.ruins.x, p.z - z.ruins.z);
    const gap = Math.abs(Math.sin(a * 2.5)) < 0.3 || Math.abs(a) > 2.9; // the way in faces south
    if (!gap) {
      const k = rnd();
      out.push(k < 0.45 ? { kind: k < 0.2 ? 'wall_broken' : 'wall', x: p.x, z: p.z, rot: -a, scale: RUIN_SCALE, r: 1.5 }
        : k < 0.7 ? { kind: pick(rnd(), ['pillar', 'pillar_dec']), x: p.x, z: p.z, rot, scale: RUIN_SCALE, r: 0.9 }
        : { kind: 'rubble_half', x: p.x, z: p.z, rot, scale: RUIN_SCALE * 0.7, r: 1.2 });
    }
  } else if (ruin < z.ruins.r - 4) {
    // Inside the ruins: an old tiled floor, the odd pillar, banners and torches near the middle.
    out.push({ kind: 'floor_tile', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: 1, r: 0 });
    const k = rnd();
    if (ruin > 6 && k < 0.12) out.push({ kind: 'column', x: p.x, z: p.z, rot, scale: RUIN_SCALE, r: 0.5 });
    else if (ruin > 8 && k < 0.2) out.push({ kind: 'torch', x: p.x, z: p.z, rot, scale: 1, r: 0.3 });
    else if (ruin > 6 && k < 0.26) out.push({ kind: 'bones_sword', x: p.x, z: p.z, rot, scale: 0.6, r: 0 });
  } else if (z.dungeons[1] && Math.hypot(p.x - z.dungeons[1].entrance.x, p.z - z.dungeons[1].entrance.z) < GRAVEYARD + 1.5) {
    // The graveyard round the crypt.
    out.push(...graveyardProps(z, p, rnd));
  } else if (open <= 0) {
    // Open ground: now and then a pebble or a tuft at the edge of the path.
    if (rnd() < 0.08) out.push({ kind: pick(rnd(), PEBBLES), x: p.x, z: p.z, rot, scale: FOREST * 1.4, r: 0 });
  } else {
    // The forest: open glades near the paths and camps (the odd tree), thickening further off (two trees to a cell deep
    // in), with bushes, rocks and the odd dead tree between.
    const density = open < 3 ? 0.04 : Math.min(0.7, 0.04 + (open - 3) * 0.045);
    const k = rnd();
    if (open > 14 && k < 0.014) {
      // Feralas (Steve, 2026-12-14): now and then deep in the wood, one of the ancient giants, its canopy high over the rest.
      out.push({ kind: 'lm_giant_tree', x: p.x, z: p.z, rot, scale: 0.62 + rnd() * 0.12, r: 1.4 });
    } else if (open > 6 && open < 13 && k > 0.994) {
      // And the Highborne's ruins in the wood: a pale arch still standing among broken columns, a stretch of carved wall.
      const lx = (x: number, zz: number, r: number) => out.push({ kind: '_block', x: p.x + x * Math.cos(rot) + zz * Math.sin(rot), z: p.z - x * Math.sin(rot) + zz * Math.cos(rot), rot: 0, scale: 1, r });
      out.push({ kind: 'lm_elf_ruin', x: p.x, z: p.z, rot, scale: 0.9, r: 0 });
      for (const [x, zz, r] of [[-1.45, 0, 0.6], [1.45, 0, 0.6], [-2.8, -2.2, 0.5], [2.8, -2.2, 0.5], [-2.8, 1.1, 0.5], [2.8, 1.1, 0.5], [-0.8, -3.1, 0.6], [0.5, -3.1, 0.6], [1.8, -3.1, 0.6]] as const) lx(x, zz, r);
    } else if (k < density) {
      const bare = rnd() < 0.07;
      const kind = pick(rnd(), bare ? BARE : open < 10 ? NEAR_TREES : TREES);
      out.push({ kind, x: p.x, z: p.z, rot, scale: tree(kind, 0.9 + rnd() * 0.35), r: 0.7 });
      if (open > 14 && rnd() < 0.6) {
        const q = { x: x0 + rnd() * CELL, z: z0 + rnd() * CELL };
        const k2 = pick(rnd(), TREES); out.push({ kind: k2, x: q.x, z: q.z, rot: rnd() * 6.28, scale: tree(k2, 0.85 + rnd() * 0.35), r: 0.7 });
      }
    } else if (k < density + 0.17) {
      out.push({ kind: pick(rnd(), BUSHES), x: p.x, z: p.z, rot, scale: FOREST * (1.3 + rnd() * 0.8), r: 0 });
    } else if (k < density + 0.23) {
      out.push({ kind: pick(rnd(), ROCKS), x: p.x, z: p.z, rot, scale: FOREST * (0.8 + rnd() * 0.9), r: 0.6 });
    } else if (k < density + 0.25) {
      out.push({ kind: pick(rnd(), ['un_stump', 'un_log']), x: p.x, z: p.z, rot, scale: 2 * (0.9 + rnd() * 0.3), r: 0.5 }); // (a mossy stump or a fallen log)
    }
  }
  // Grass tufts everywhere there's grass (not on the path or in the ruins): five to a cell (cheap: drawn instanced, the
  // light tufts only), two at the path's edge.
  if (edge >= 6 && ruin > z.ruins.r + 2) {
    const tufts = open > 0 ? 5 : 2;
    for (let t = 0; t < tufts; t++) {
      const g = { x: x0 + rnd() * CELL, z: z0 + rnd() * CELL };
      if (openness(z, g) < 0.6) continue;
      out.push({ kind: pick(rnd(), GRASS), x: g.x, z: g.z, rot: rnd() * 6.28, scale: FOREST * (0.7 + rnd() * 0.4), r: 0 });
    }
  }
  // Camp dressing: tents, crates, barrels and a weapon rack round the edge of each camp.
  const byMouth = z.dungeons.some(g => [g.entrance, g.exit].some(m => Math.hypot(p.x - m.x, p.z - m.z) < (g.kind === 'crypt' ? GRAVEYARD + 1 : 7)));
  out.push(...(z.siteCells.get(`${cx},${cz}`) ?? [])); // (a landmark's pieces)
  for (const c of z.camps) {
    if (c.boss || c.cave || c.area !== undefined || byMouth) continue; // (a lone wanderer has no camp to dress)
    if (campFire(c) && Math.floor(c.x / CELL) === cx && Math.floor(c.z / CELL) === cz) out.push({ kind: 'lm_firepit', x: c.x, z: c.z, rot: c.id, scale: 1, r: 0 }); // (no collision: the fights' footwork round the middle of a camp stays as it was)
    const d = Math.hypot(p.x - c.x, p.z - c.z);
    if (d > 4.5 && d < 7.5 && rnd() < 0.45) {
      const kind = pick(rnd(), ['tent', 'tent', 'barrel', 'sack', 'weaponrack', 'lumber', 'sack', 'mk_barrel', 'mk_weaponstand']); // no flags or crates: they looked like objectives (crates are the stolen goods, Steve 2026-12-19)
      out.push({ kind, x: p.x, z: p.z, rot: Math.atan2(c.x - p.x, c.z - p.z), scale: kind.startsWith('mk_') ? MK : PROP_SCALE, r: kind === 'tent' ? 1.3 : kind === 'flag' || kind === 'sack' ? 0 : 0.5 });
    }
  }
  // (Round the Jadeblight Weald, the forest beyond its rim is dead too: its trees black and blighted, its hills dark.)
  if (z.kind === 'felwood') for (const q of out) {
    if (q.kind === 'mountain') q.kind = 'fw_mountain';
    else if (/^(f_tree|tree_|un_oak|un_birch|un_pine|un_dead)/.test(q.kind)) { q.kind = FEL_TREES[Math.floor((q.x * 7.3 + q.z * 3.1) & 0xffff) % FEL_TREES.length]; q.scale = 1 + (q.scale % 0.3); }
  }
  propCache.set(key, out);
  return out;
}
const FEL_TREES = ['lm_feltree_giant', 'lm_feltree_twisted', 'lm_feltree_rust', 'lm_feltree_weeping', 'lm_feltree_giant', 'lm_feltree_snag']; // (the Weald's own sickly trees: scripts/blender/lm_feltrees.py)

/** Whether a solid cell is part of an area's outer wall near one of its mouths (dressed, as the rest of the outside of an
 *  area hides behind the mountains round it). */
function edgeWall(dg: Cave, cx: number, cz: number) {
  const b = dg.box;
  if (dg.open.has(`${cx},${cz}`) || !(cx === b.cx0 || cx === b.cx1 || cz === b.cz0 || cz === b.cz1)) return false;
  return dg.mouths.some(m => Math.max(Math.abs(Math.floor((m.at.x + m.dir.x * 2) / CELL) - cx), Math.abs(Math.floor((m.at.z + m.dir.z * 2) / CELL) - cz)) <= 4);
}

/** The cave's scenery for one cell: solid cells beside open ground are heaped with big dark rocks (the cave walls;
 *  the rock itself is solid from the cave grid, so these don't collide); open cells get the odd pebble, bones or rubble;
 *  and torches stand against the walls. Solid cells further from open ground are left empty: just darkness. */
function caveProps(z: Zone, cx: number, cz: number, rnd: () => number): Prop[] {
  const x0 = cx * CELL, z0 = cz * CELL, dg = dungeonAt(z, { x: x0 + 2, z: z0 + 2 });
  if (!dg) return [];
  if (dg.kind === 'forest') return forestProps(z, dg, cx, cz, rnd);
  if (dg.kind === 'crypt') return cryptProps(dg, cx, cz, rnd);
  if (dg.kind === 'swamp') return swampProps(dg, cx, cz, rnd);
  if (dg.kind === 'desert') return desertProps(dg, cx, cz, rnd);
  if (dg.kind === 'snow') return snowProps(dg, cx, cz, rnd);
  if (dg.kind === 'peaks' || dg.kind === 'haunted' || dg.kind === 'plains' || dg.kind === 'jungle' || dg.kind === 'cove' || dg.kind === 'canyons' || dg.kind === 'moonwood' || dg.kind === 'crater' || dg.kind === 'plague' || dg.kind === 'hinterlands' || dg.kind === 'barrens' || dg.kind === 'felwood') return wildProps(dg, cx, cz, rnd);
  const out: Prop[] = [], open = dg.open, has = (i: number, j: number) => open.has(`${i},${j}`);
  if (!has(cx, cz)) {
    let near = false;
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (has(cx + i, cz + j)) near = true;
    if (!near && cellInBox(dg.box, cx, cz)) {
      // (A rock mass's heart: big rock heaped up through it, so it stands as a mass rather than a ring.)
      if (rnd() < 0.6) out.push({ kind: pick(rnd(), ['rock_a', 'rock_b', 'rock_c', 'rock_d']), x: x0 + 1 + rnd() * (CELL - 2), z: z0 + 1 + rnd() * (CELL - 2), rot: rnd() * 6.28, scale: PROP_SCALE * (1.2 + rnd() * 0.6), r: 0 });
      return out;
    }
    if (!near && !edgeWall(dg, cx, cz)) return out;
    // Walls south of open ground stand between it and the camera, so they're kept low; those beside it (east or west)
    // are middling, so a wall never hides you; only walls to the north stand tall.
    const camSide = !dg.chunks && (has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1)), beside = !dg.chunks && (has(cx - 1, cz) || has(cx + 1, cz));
    for (let k = 0; k < 3; k++) {
      out.push({ kind: pick(rnd(), ['rock_a', 'rock_b', 'rock_c', 'rock_d', 'rock_e']), x: x0 + 0.5 + rnd() * (CELL - 1), z: z0 + 0.5 + rnd() * (CELL - 1),
        rot: rnd() * 6.28, scale: PROP_SCALE * (camSide ? 0.55 + rnd() * 0.35 : beside ? 0.6 + rnd() * 0.3 : 1.0 + rnd() * 0.6), r: 0 });
    }
    return out;
  }
  // Against a wall: ore glinting in the rock, a heap of stone chunks, or old mine timber.
  const wall = [[1, 0], [-1, 0], [0, 1], [0, -1]].find(([dx, dz]) => !has(cx + dx, cz + dz));
  if (wall && dg.torches.every(t => Math.floor(t.x / CELL) !== cx || Math.floor(t.z / CELL) !== cz) && rnd() < 0.1) {
    // A lantern hung on the wall, facing into the room.
    const [dx, dz] = wall;
    out.push({ kind: 'mk_lantern', x: x0 + CELL / 2 + dx * 1.9, z: z0 + CELL / 2 + dz * 1.9, rot: Math.atan2(-dx, -dz), scale: MK, r: 0 });
  } else if (wall && rnd() < 0.3) {
    const [dx, dz] = wall, w = rnd();
    const kind = w < 0.45 ? pick(rnd(), ['rb_gold', 'rb_silver', 'rb_iron', 'rb_copper', 'rb_gold_l', 'rb_iron_l']) : w < 0.8 ? pick(rnd(), ['rb_stone_l', 'rb_stone_s']) : pick(rnd(), ['rb_logs', 'rb_planks', 'rb_pallet']);
    out.push({ kind, x: x0 + CELL / 2 + dx * 1.3 + (rnd() - 0.5) * 1.5, z: z0 + CELL / 2 + dz * 1.3 + (rnd() - 0.5) * 1.5, rot: rnd() * 6.28, scale: RB * (0.8 + rnd() * 0.5), r: 0 });
  }
  // The floor: pebbles, loose stone and ore, spilt timber, rubble (the dead are in the crypt now).
  const k = rnd(), at = () => ({ x: x0 + 0.6 + rnd() * (CELL - 1.2), z: z0 + 0.6 + rnd() * (CELL - 1.2) });
  const put = (kind: string, scale: number) => out.push({ kind, ...at(), rot: rnd() * 6.28, scale, r: 0 });
  if (k < 0.14) put(pick(rnd(), PEBBLES), FOREST * 1.6);
  else if (k < 0.22) put('rb_stone_s', RB * 0.7);
  else if (k < 0.26) put(pick(rnd(), ['rb_iron', 'rb_copper', 'rb_silver']), RB * 0.6);
  else if (k < 0.29) put('rb_planks', RB * 0.8);
  else if (k < 0.33) put('rubble_half', RUIN_SCALE * 0.5);
  else if (k < 0.37) put(pick(rnd(), ['mk_barrel', 'mk_barrel', 'mk_anvil']), MK);
  else if (k < 0.39) put(pick(rnd(), ['mk_chain', 'mk_anvil']), MK);
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: 'torch', x: t.x, z: t.z, rot: 0, scale: 1, r: 0 });
  return out;
}

/** The Highbough Wilds' old ruins round the boss's lair (m). */
const RUINS_R = 17;
/** The Highbough Wilds' scenery for one cell (a zone like the rest, from its chunks: glades open, the woods between solid). The
 *  woods thicken with distance from the glades (two trees to a cell deep in: the Ultimate Nature Pack's oaks, birches and
 *  pines near the edge, the lighter Forest Nature Pack and Medieval Hexagon pines further in), with bushes, rocks, stumps
 *  and the odd dead tree between; now and then deep in, one of Feralas's ancient giants or a Highborne ruin. The glades
 *  get the odd lone tree (off the roads and camps) or pebble, grass tufts everywhere but the roads, and the old ruins
 *  round the lair their broken wall and tiled floor. */
function forestProps(z: Zone, dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const out: Prop[] = [], x0 = cx * CELL, z0 = cz * CELL, k0 = `${cx},${cz}`, solid = !dg.open.has(k0);
  const p = { x: x0 + CELL / 2 + (rnd() - 0.5) * CELL * 0.7, z: z0 + CELL / 2 + (rnd() - 0.5) * CELL * 0.7 }, rot = rnd() * Math.PI * 2;
  // (How deep into the woods: the distance to the nearest glade, m.)
  let open = 0;
  if (solid) { open = 6 * CELL; for (let i = -6; i <= 6; i++) for (let j = -6; j <= 6; j++) if (dg.open.has(`${cx + i},${cz + j}`)) open = Math.min(open, Math.hypot(i, j) * CELL - CELL / 2); }
  const ruin = Math.hypot(p.x - z.ruins.x, p.z - z.ruins.z);
  if (!solid && ruin < z.ruins.r + 3 && ruin > z.ruins.r - 4) {
    // The ruins' broken outer wall, with gaps.
    const a = Math.atan2(p.x - z.ruins.x, p.z - z.ruins.z);
    const gap = Math.abs(Math.sin(a * 2.5)) < 0.3 || Math.abs(a) > 2.9; // the way in faces south
    if (!gap) {
      const k = rnd();
      out.push(k < 0.45 ? { kind: k < 0.2 ? 'wall_broken' : 'wall', x: p.x, z: p.z, rot: -a, scale: RUIN_SCALE, r: 1.5 }
        : k < 0.7 ? { kind: pick(rnd(), ['pillar', 'pillar_dec']), x: p.x, z: p.z, rot, scale: RUIN_SCALE, r: 0.9 }
        : { kind: 'rubble_half', x: p.x, z: p.z, rot, scale: RUIN_SCALE * 0.7, r: 1.2 });
    }
  } else if (!solid && ruin < z.ruins.r - 4) {
    // Inside the ruins: an old tiled floor, the odd pillar, banners and torches near the middle.
    out.push({ kind: 'floor_tile', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: 1, r: 0 });
    const k = rnd();
    if (ruin > 6 && k < 0.12) out.push({ kind: 'column', x: p.x, z: p.z, rot, scale: RUIN_SCALE, r: 0.5 });
    else if (ruin > 8 && k < 0.2) out.push({ kind: 'torch', x: p.x, z: p.z, rot, scale: 1, r: 0.3 });
    else if (ruin > 6 && k < 0.26) out.push({ kind: 'bones_sword', x: p.x, z: p.z, rot, scale: 0.6, r: 0 });
    return out;
  } else if (!solid) {
    // A glade: the odd lone tree, off the roads and well clear of the camps, or a pebble.
    const g = rnd();
    if (!dg.road?.has(k0) && g < 0.045 && z.camps.every(c => Math.hypot(c.x - p.x, c.z - p.z) > 6)) { const kind = pick(rnd(), FE_TREES); out.push({ kind, x: p.x, z: p.z, rot, scale: tree(kind, 0.9 + rnd() * 0.35), r: dg.woods ? 0 : 0.7 }); }
    else if (!dg.road?.has(k0) && g < 0.2 && z.camps.every(c => Math.hypot(c.x - p.x, c.z - p.z) > 5)) out.push({ kind: pick(rnd(), FE_BUSHES), x: p.x, z: p.z, rot, scale: FOREST * (1.5 + rnd() * 1.1), r: 0 }); // (Feralas's thick undergrowth, even in the glades)
  } else {
    // Feralas (Steve, 2026-12-15): tall, deep green trees with mossy trunks, and the ancient giants rising over them all
    // through the woods, not only deep in; ferns and mossy boulders between.
    const density = Math.min(0.82, 0.3 + open * 0.1), k = rnd();
    if (open < CELL) {
      // The wood's edge (any cell touching a glade, corners too): the woods are solid, so every cell you can walk up to
      // shows it (Steve, 2026-12-16: invisible walls where the edge cells were left bare): a tree, and a bush or rock in
      // its gaps.
      const kind = pick(rnd(), rnd() < 0.03 ? BARE : FE_TREES);
      out.push({ kind, x: p.x, z: p.z, rot, scale: tree(kind, 0.95 + rnd() * 0.4), r: 0 });
      const q = { x: x0 + 0.6 + rnd() * (CELL - 1.2), z: z0 + 0.6 + rnd() * (CELL - 1.2) };
      if (rnd() < 0.8) out.push({ kind: pick(rnd(), FE_BUSHES), ...q, rot: rnd() * 6.28, scale: FOREST * (1.5 + rnd() * 1.1), r: 0 });
      else out.push({ kind: pick(rnd(), FE_ROCKS), ...q, rot: rnd() * 6.28, scale: FOREST * (1.1 + rnd() * 0.9), r: 0 });
    } else if (open > 5 && k < 0.06) {
      out.push({ kind: 'lm_giant_tree', x: p.x, z: p.z, rot, scale: 0.6 + rnd() * 0.18, r: 1.4 });
    } else if (open > 6 && open < 13 && k > 0.994) {
      // And the Highborne's ruins in the wood: a pale arch still standing among broken columns, a stretch of carved wall.
      out.push({ kind: 'lm_elf_ruin', x: p.x, z: p.z, rot, scale: 0.9, r: 0 });
    } else if (k < density) {
      const kind = pick(rnd(), rnd() < 0.03 ? BARE : FE_TREES);
      out.push({ kind, x: p.x, z: p.z, rot, scale: tree(kind, 0.95 + rnd() * 0.4), r: 0 });
      if (open > 6 && rnd() < 0.6) { const k2 = pick(rnd(), FE_TREES); out.push({ kind: k2, x: x0 + rnd() * CELL, z: z0 + rnd() * CELL, rot: rnd() * 6.28, scale: tree(k2, 0.85 + rnd() * 0.35), r: 0 }); }
    } else if (k < density + 0.17) out.push({ kind: pick(rnd(), FE_BUSHES), x: p.x, z: p.z, rot, scale: FOREST * (1.5 + rnd() * 1.1), r: 0 });
    else if (k < density + 0.23) out.push({ kind: pick(rnd(), FE_ROCKS), x: p.x, z: p.z, rot, scale: FOREST * (0.9 + rnd() * 1.0), r: 0 });
    else if (k < density + 0.26) out.push({ kind: pick(rnd(), ['un_stump', 'un_log']), x: p.x, z: p.z, rot, scale: 2 * (0.9 + rnd() * 0.3), r: 0 });
  }
  // Grass tufts (not on the roads): five to a cell in the woods, two in a glade.
  if (!dg.road?.has(k0)) for (let t = 0, n = solid ? 5 : 2; t < n; t++) out.push({ kind: pick(rnd(), GRASS), x: x0 + rnd() * CELL, z: z0 + rnd() * CELL, rot: rnd() * 6.28, scale: FOREST * (0.7 + rnd() * 0.4), r: 0 });
  return out;
}

/** The graveyard's scenery for one cell (the crypt's zone; Steve, 2026-12-14: a graveyard, kept apart from the haunted
 *  woods' wild dead wood: here everything is laid out and walled). Stone walls along the edges of open ground (its
 *  outer wall and the vaults' courts: low on the side facing the camera), dark yews in rows outside the wall; flagstone
 *  paths between the plots, iron railings along them (a gap in the middle of each side); in a plot, rows of headstones
 *  and markers over their mounds, or a lawn with the odd marker, lamp or yew; in a vault's court, a tiled floor round a
 *  mausoleum, with coffins, pillars and candles. Ghostly green lamps where the paths cross. */
function cryptProps(dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const out: Prop[] = [], has = (i: number, j: number) => dg.open.has(`${i},${j}`);
  const x0 = cx * CELL, z0 = cz * CELL, g = graveBox(dg.box), pl = gravePlot(g, cx, cz);
  const at = (m = 0.7) => ({ x: x0 + m + rnd() * (CELL - 2 * m), z: z0 + m + rnd() * (CELL - 2 * m) });
  const put = (kind: string, scale: number, m?: number, r = 0) => out.push({ kind, ...at(m), rot: rnd() * 6.28, scale, r });
  const YEW = ['gy_yew_1', 'gy_yew_2', 'gy_yew_3'];
  if (!has(cx, cz)) {
    const inside = cx >= g.cx0 && cx <= g.cx1 && cz >= g.cz0;
    if (!inside) {
      // Outside the wall: dark yews in a band round it, then nothing (the zone's dark ground).
      const d = Math.max(g.cx0 - cx, cx - g.cx1, g.cz0 - cz);
      if (cellInBox(dg.box, cx, cz) && d <= 3) { put(pick(rnd(), YEW), 2.1 + rnd() * 0.5, 1); if (rnd() < 0.5) put(pick(rnd(), YEW), 1.8 + rnd() * 0.4, 1); }
      return out;
    }
    // A vault's court: tiled, the mausoleum in the middle, coffins, pillars and candles round it.
    out.push({ kind: 'floor_tile', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: 1, r: 0 });
    if (pl.kind === 'vault' && pl.ox === GRAVEYARD_PLOT / 2 && pl.oz === GRAVEYARD_PLOT / 2) { out.push({ kind: 'gy_mausoleum', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: HW * 1.1, r: 0 }); return out; }
    if (Math.abs(pl.ox - GRAVEYARD_PLOT / 2) <= 1 && Math.abs(pl.oz - GRAVEYARD_PLOT / 2) <= 1) return out; // (the mausoleum's own ground)
    const k = rnd();
    if (k < 0.3) out.push({ kind: 'hw_coffin', ...at(0.9), rot: Math.floor(rnd() * 4) * Math.PI / 2, scale: HW * 0.45, r: 0 });
    else if (k < 0.5) out.push({ kind: 'pillar', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: CRYPT_WALL, r: 0 });
    else if (k < 0.7) put(pick(rnd(), ['hw_skull_candle', 'hw_candles', 'hw_candle_melted']), HW);
    return out;
  }
  // Walls on each side that borders solid ground: full walls north, lower at the sides, broken stubs to the south.
  for (const [dx, dz, rot] of [[0, -1, 0], [1, 0, Math.PI / 2], [-1, 0, Math.PI / 2], [0, 1, 0]] as const) {
    if (has(cx + dx, cz + dz) || !cellInBox(dg.box, cx + dx, cz + dz)) continue;
    const south = dz === 1, side = dx !== 0;
    out.push({ kind: south ? 'wall_broken' : rnd() < 0.1 ? 'wall_broken' : 'wall', x: x0 + CELL / 2 + dx * CELL / 2, z: z0 + CELL / 2 + dz * CELL / 2, rot, scale: CRYPT_WALL, r: 0, sy: south ? 0.35 : side ? 0.5 : 0.8 });
    if (!south && rnd() < 0.3) out.push({ kind: 'pillar', x: x0 + CELL / 2 + dx * CELL / 2 + (dz ? CELL / 2 : 0), z: z0 + CELL / 2 + dz * CELL / 2 + (dx ? CELL / 2 : 0), rot: 0, scale: CRYPT_WALL, r: 0, sy: side ? 0.6 : 0.9 });
  }
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: 'torch', x: t.x, z: t.z, rot: 0, scale: 1, r: 0 });
  if (pl.path) { out.push({ kind: 'floor_tile', x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: 1, r: 0 }); return out; }
  // Iron railings along the paths (a gap in the middle of each side, the way in).
  const mid = Math.abs(pl.ox - GRAVEYARD_PLOT / 2) <= 0 || Math.abs(pl.oz - GRAVEYARD_PLOT / 2) <= 0;
  if (pl.kind !== 'vault') {
    if (pl.ox === 1 && pl.oz !== GRAVEYARD_PLOT / 2) out.push({ kind: 'hw_fence', x: x0 + 0.25, z: z0 + CELL / 2, rot: Math.PI / 2, scale: HW * 1.1, r: 0 });
    if (pl.oz === 1 && pl.ox !== GRAVEYARD_PLOT / 2) out.push({ kind: 'hw_fence', x: x0 + CELL / 2, z: z0 + 0.25, rot: 0, scale: HW * 1.1, r: 0 });
    if (pl.ox === 1 && pl.oz === 1) out.push({ kind: 'hw_fence_pillar', x: x0 + 0.25, z: z0 + 0.25, rot: 0, scale: HW * 1.2, r: 0 });
  }
  if (pl.kind === 'graves' && pl.oz % 2 === 0 && pl.ox >= 2 && pl.ox <= GRAVEYARD_PLOT - 1 && !mid) {
    // A row of graves: a headstone or marker at the head of each mound, all facing the same way, two to a cell.
    for (const f of [0.28, 0.72]) {
      if (rnd() < 0.12) continue;
      const x = x0 + CELL * f + (rnd() - 0.5) * 0.2, k = rnd();
      out.push({ kind: k < 0.4 ? 'hw_gravestone' : k < 0.6 ? 'hw_grave_a' : k < 0.75 ? 'hw_grave_b' : k < 0.9 ? pick(rnd(), ['hw_marker_a', 'hw_marker_b']) : 'hw_grave_broken', x, z: z0 + 0.9, rot: (rnd() - 0.5) * 0.12, scale: HW * 1.2, r: 0 });
      if (rnd() < 0.8) out.push({ kind: 'hw_dirt_grave', x, z: z0 + 2.4, rot: Math.PI / 2, scale: HW * 0.8, r: 0 });
      if (rnd() < 0.08) out.push({ kind: pick(rnd(), ['hw_candles', 'hw_candle_melted']), x: x + 0.5, z: z0 + 1.2, rot: rnd() * 6.28, scale: HW, r: 0 });
    }
  } else if (pl.kind === 'lawn') {
    const k = rnd();
    if (pl.ox === GRAVEYARD_PLOT / 2 && pl.oz === GRAVEYARD_PLOT / 2) out.push({ kind: pick(rnd(), ['pillar_dec', 'column']), x: x0 + CELL / 2, z: z0 + CELL / 2, rot: 0, scale: pl.mx % 2 ? CRYPT_WALL : 1.4, r: 0.5 });
    else if (k < 0.08) put(pick(rnd(), ['hw_marker_a', 'hw_marker_b', 'hw_gravestone']), HW * 1.2);
    else if (k < 0.12) put(pick(rnd(), YEW), 1.6 + rnd() * 0.3, 1, 0.5);
    else if (k < 0.3) put(pick(rnd(), ['f_grass_1_a', 'f_grass_2_a']), FOREST * 1.2);
  } else if (rnd() < 0.15) put(pick(rnd(), ['f_grass_1_a', 'f_grass_2_a']), FOREST * 1.2);
  return out;
}

/** The swamp's scenery for one cell. Solid cells next to open ground are jungle: low berry bushes and reeds on the
 *  side facing the camera, bamboo and bushes at the sides, palms and tall bamboo to the north. Open ground: reeds round
 *  the water, grass, flowers, vines and mushrooms on the mud; glowing toadstools where the cave has torches. */
function swampProps(dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const out: Prop[] = [], has = (i: number, j: number) => dg.open.has(`${i},${j}`);
  const x0 = cx * CELL, z0 = cz * CELL, at = (m = 0.5) => ({ x: x0 + m + rnd() * (CELL - 2 * m), z: z0 + m + rnd() * (CELL - 2 * m) });
  if (!has(cx, cz)) {
    const near = [-1, 0, 1].some(i => [-1, 0, 1].some(j => has(cx + i, cz + j)));
    if (!near && cellInBox(dg.box, cx, cz)) {
      // (A thicket's heart: willows and palms packed close, so it stands as a wood rather than a ring.)
      const kind = pick(rnd(), ['un_willow_1', 'un_willow_2', 'un_willow_4', 'un_willow_dead', 'sw_palm_4']);
      out.push({ kind, ...at(1), rot: rnd() * 6.28, scale: (SWAMP_SCALE[kind] ?? 2.1) * (1 + rnd() * 0.3), r: 0 });
      return out;
    }
    if (!near && !edgeWall(dg, cx, cz)) return out;
    const camSide = !dg.chunks && (has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1)), beside = !dg.chunks && (has(cx - 1, cz) || has(cx + 1, cz));
    for (let k = 0; k < 3; k++) {
      const kind = camSide ? pick(rnd(), ['sw_bush_3', 'sw_bush_4', 'sw_reed_4', 'sw_reed_3'])
        : beside ? pick(rnd(), ['sw_bush_4', 'sw_bamboo_3', 'sw_bush_4', 'sw_palm_3'])
        : dg.chunks ? pick(rnd(), ['sw_reed_4', 'sw_bush_3', 'sw_palm_3', 'sw_bamboo_3', 'sw_reed_3', 'un_willow_dead']) // (the camera swings round in a laid-out zone, so a thicket's rim stays low and its willows stand back in its heart, as the Wetlands' open marsh: rim willows hung their crowns over the camera)
        : pick(rnd(), ['sw_palm_4', 'sw_bamboo_4', 'un_willow_1', 'un_willow_2', 'un_willow_4', 'sw_bush_4', 'un_willow_dead']);
      out.push({ kind, ...at(), rot: rnd() * 6.28, scale: (SWAMP_SCALE[kind] ?? 2.1) * (camSide ? 0.75 : 0.9 + rnd() * 0.3), r: 0 }); // (willows: 2.1)
    }
    return out;
  }
  const wet = dg.water.has(`${cx},${cz}`), k = rnd();
  if (wet) {
    // Reeds at the water's edge, now and then a stand of them out in it.
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) if (!dg.water.has(`${cx + dx},${cz + dz}`) && rnd() < 0.55) {
      const kind = pick(rnd(), ['sw_reed_3', 'sw_reed_4', 'sw_reed_2']);
      out.push({ kind, x: x0 + CELL / 2 + dx * (CELL / 2 - 0.4) + (rnd() - 0.5) * 2, z: z0 + CELL / 2 + dz * (CELL / 2 - 0.4) + (rnd() - 0.5) * 2, rot: rnd() * 6.28, scale: SWAMP_SCALE[kind], r: 0 });
    }
    if (k < 0.2) out.push({ kind: 'sw_reed_4', ...at(1), rot: rnd() * 6.28, scale: SWAMP_SCALE.sw_reed_4, r: 0 });
  } else if (k < 0.3) {
    const kind = pick(rnd(), ['sw_grass_3', 'sw_grass_4', 'sw_grass_4']); out.push({ kind, ...at(), rot: rnd() * 6.28, scale: SWAMP_SCALE[kind], r: 0 });
  } else if (k < 0.4) {
    const kind = pick(rnd(), ['sw_flower_3', 'sw_flower_4']); out.push({ kind, ...at(), rot: rnd() * 6.28, scale: SWAMP_SCALE[kind], r: 0 });
  } else if (k < 0.48) {
    const kind = pick(rnd(), ['sw_mush_3', 'sw_mush_4']); out.push({ kind, ...at(), rot: rnd() * 6.28, scale: SWAMP_SCALE[kind], r: 0 });
  } else if (k < 0.53) out.push({ kind: 'sw_vine', ...at(), rot: rnd() * 6.28, scale: SWAMP_SCALE.sw_vine, r: 0 });
  else if (k < 0.56) out.push({ kind: pick(rnd(), ['mk_cauldron', 'mk_pot', 'mk_pot']), ...at(), rot: rnd() * 6.28, scale: MK, r: 0 }); // (someone lives out here)
  // Glowing toadstools stand where the cave has torches (the swamp's only light besides the sky).
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: 'sw_mush_4', x: t.x, z: t.z, rot: rnd() * 6.28, scale: SWAMP_SCALE.sw_mush_4 * 1.3, r: 0 });
  return out;
}

/** The desert's scenery for one cell. Solid cells next to open ground are sandstone and cactus: low rocks and dry grass
 *  on the side facing the camera, boulders and cacti at the sides, big boulders and tall cacti to the north. Open sand:
 *  dry grass, small cacti, sun-bleached bones and pebbles; braziers where the cave has torches. */
function desertProps(dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const out: Prop[] = [], has = (i: number, j: number) => dg.open.has(`${i},${j}`);
  const x0 = cx * CELL, z0 = cz * CELL, at = (m = 0.5) => ({ x: x0 + m + rnd() * (CELL - 2 * m), z: z0 + m + rnd() * (CELL - 2 * m) });
  const put = (kind: string, scale: number, m?: number) => out.push({ kind, ...at(m), rot: rnd() * 6.28, scale, r: 0 });
  if (!has(cx, cz)) {
    const near = [-1, 0, 1].some(i => [-1, 0, 1].some(j => has(cx + i, cz + j)));
    if (!near && dg.chunks && cellInBox(dg.box, cx, cz)) { if (rnd() < 0.6) put(pick(rnd(), ['rock_a', 'rock_b', 'rock_c', 'rock_d']), PROP_SCALE * (1.2 + rnd() * 0.6), 1); return out; } // (a chunked zone's outcrop: heaped through)
    if (!near && !edgeWall(dg, cx, cz)) return out;
    const camSide = !dg.chunks && (has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1)), beside = !dg.chunks && (has(cx - 1, cz) || has(cx + 1, cz));
    for (let k = 0; k < 3; k++) {
      const w = rnd();
      if (camSide) { if (w < 0.5) put(pick(rnd(), ['rock_a', 'rock_c', 'rock_e']), PROP_SCALE * (0.28 + rnd() * 0.14)); else { const kind = pick(rnd(), ['ds_grass_3', 'ds_grass_4', 'ds_cactus_1']); put(kind, DESERT_SCALE[kind]); } }
      else if (beside) { if (w < 0.55) put(pick(rnd(), ['rock_a', 'rock_b', 'rock_d']), PROP_SCALE * (0.6 + rnd() * 0.3)); else { const kind = pick(rnd(), ['ds_cactus_2', 'ds_cactus_3', 'ds_cactus_5']); put(kind, DESERT_SCALE[kind]); } }
      else if (w < 0.45) put(pick(rnd(), ['rock_a', 'rock_b', 'rock_c', 'rock_d', 'rock_e']), PROP_SCALE * (1.0 + rnd() * 0.6));
      else if (w < 0.7) put('lm_hive_spike', 1.4 + rnd() * 0.8); // (Silithus: the hives' chitin breaking out of the sand)
      else { const kind = pick(rnd(), ['ds_cactus_4', 'ds_cactus_3', 'ds_cactus_4']); put(kind, DESERT_SCALE[kind] * (0.9 + rnd() * 0.3)); }
    }
    return out;
  }
  // Now and then, out on the open sand (away from the ways in), a big boulder or a stand of tall cacti to walk round.
  const c = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
  if (rnd() < 0.035 && dg.mouths.every(m => Math.hypot(m.at.x - c.x, m.at.z - c.z) > 14)) {
    const w = rnd();
    if (w < 0.3) out.push({ kind: pick(rnd(), ['rock_a', 'rock_b', 'rock_d']), x: c.x, z: c.z, rot: rnd() * 6.28, scale: PROP_SCALE * (0.7 + rnd() * 0.3), r: 1.6 });
    else if (w < 0.6) {
      // (A silithid arch bowed over the sand, its feet solid; or a cluster of hive spikes.)
      const rot = rnd() * 6.28, sc = 0.9 + rnd() * 0.3;
      out.push({ kind: 'lm_hive_arch', x: c.x, z: c.z, rot, scale: sc, r: 0 });
      for (const s of [-1, 1]) out.push({ kind: '_block', x: c.x + Math.cos(rot) * 3.1 * sc * s, z: c.z - Math.sin(rot) * 3.1 * sc * s, rot: 0, scale: 1, r: 0.6 });
    } else if (w < 0.75) for (let n = 0; n < 3; n++) out.push({ kind: 'lm_hive_spike', x: c.x + (rnd() - 0.5) * 2.6, z: c.z + (rnd() - 0.5) * 2.6, rot: rnd() * 6.28, scale: 0.9 + rnd() * 0.7, r: 0.5 });
    else for (let n = 0; n < 3; n++) { const kind = pick(rnd(), ['ds_cactus_2', 'ds_cactus_3', 'ds_cactus_4']); out.push({ kind, x: c.x + (rnd() - 0.5) * 2.4, z: c.z + (rnd() - 0.5) * 2.4, rot: rnd() * 6.28, scale: DESERT_SCALE[kind] * 1.1, r: 0.5 }); }
    return out;
  }
  const k = rnd();
  if (k < 0.34) { const kind = pick(rnd(), ['ds_grass_2', 'ds_grass_3', 'ds_grass_4']); put(kind, DESERT_SCALE[kind]); }
  else if (k < 0.3) { const kind = pick(rnd(), ['ds_cactus_1', 'ds_cactus_2', 'ds_cactus_5']); put(kind, DESERT_SCALE[kind], 0.8); }
  else if (k < 0.37) put(pick(rnd(), ['hw_bone_a', 'hw_bone_b', 'hw_ribcage', 'hw_skull']), HW);
  else if (k < 0.4) put('lm_hive_spike', 0.5 + rnd() * 0.4);
  else if (k < 0.45) put(pick(rnd(), PEBBLES), FOREST * 1.6);
  else if (k < 0.5) put(pick(rnd(), ['mk_barrel', 'mk_barrel', 'mk_weaponstand', 'mk_barrel']), MK); // (the bandits' stores; no crates: those are quest things)
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: 'torch', x: t.x, z: t.z, rot: 0, scale: 1, r: 0 });
  return out;
}

/** The snowfields' scenery for one cell: snowbound pines, birches and snowy rocks for walls (low rocks and bushes on the
 *  side facing the camera, rocks and smaller trees at the sides, tall pines to the north); on the open snow, the odd
 *  bush, rock, stump, fallen log or dead tree, and the raiders' stores; torches where the cave has them. */
function snowProps(dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const out: Prop[] = [], has = (i: number, j: number) => dg.open.has(`${i},${j}`);
  const x0 = cx * CELL, z0 = cz * CELL, at = (m = 0.5) => ({ x: x0 + m + rnd() * (CELL - 2 * m), z: z0 + m + rnd() * (CELL - 2 * m) });
  const put = (kind: string, scale: number, m?: number) => out.push({ kind, ...at(m), rot: rnd() * 6.28, scale, r: 0 });
  const ROCK = ['sn_rock_1', 'sn_rock_2', 'sn_rock_3', 'sn_rock_4'], PINE = ['sn_pine_1', 'sn_pine_2', 'sn_pine_3', 'sn_pine_4', 'sn_pine_5'];
  if (!has(cx, cz)) {
    const near = [-1, 0, 1].some(i => [-1, 0, 1].some(j => has(cx + i, cz + j)));
    if (!near && cellInBox(dg.box, cx, cz)) {
      // (A stand's heart: tall snowbound pines packed close, the odd great rock among them.)
      if (rnd() < 0.2) put(pick(rnd(), ROCK), 4 + rnd() * 2, 1); else put(pick(rnd(), PINE), 2 + rnd() * 0.5, 1);
      return out;
    }
    if (!near && !edgeWall(dg, cx, cz)) return out;
    const camSide = !dg.chunks && (has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1)), beside = !dg.chunks && (has(cx - 1, cz) || has(cx + 1, cz));
    for (let k = 0; k < 3; k++) {
      const w = rnd();
      if (camSide) { if (w < 0.55) put(pick(rnd(), ROCK), 1.6 + rnd() * 0.8); else put(pick(rnd(), ['sn_bush_1', 'sn_bush_2']), 1.2 + rnd() * 0.4); }
      else if (beside) { if (w < 0.5) put(pick(rnd(), ROCK), 2.6 + rnd() * 1.2); else put(pick(rnd(), [...PINE, 'sn_birch_1', 'sn_birch_2']), 1.3 + rnd() * 0.3); }
      else if (w < 0.3) put(pick(rnd(), ROCK), 3.5 + rnd() * 2);
      else put(pick(rnd(), [...PINE, ...PINE, 'sn_oak_1', 'sn_oak_3']), 1.8 + rnd() * 0.5);
    }
    return out;
  }
  const k = rnd();
  if (k < 0.12) put(pick(rnd(), ['sn_bush_1', 'sn_bush_2']), 1.1 + rnd() * 0.3);
  else if (k < 0.22) put(pick(rnd(), ROCK), 0.9 + rnd() * 0.7);
  else if (k < 0.27) put(pick(rnd(), ['sn_stump', 'sn_log']), 1.8, 0.8);
  else if (k < 0.3) put(pick(rnd(), ['sn_dead_1', 'sn_dead_3']), 1.7, 0.8);
  else if (k < 0.35) put(pick(rnd(), ['mk_barrel', 'mk_barrel', 'mk_weaponstand', 'mk_chest']), MK); // (the raiders' stores; no crates: those are quest things)
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: 'torch', x: t.x, z: t.z, rot: 0, scale: 1, r: 0 });
  return out;
}

/** The newer areas' scenery for one cell, each from its own lists: walls by how they face the camera (low on the side
 *  facing it, middling at the sides, tall to the north), and out on the open ground the odd solid piece to walk round
 *  (open-ground areas only, away from the ways in) and lighter dressing.
 *  - The dragon peaks: dark rock walls and cooling stone, bones and the odd charred tree; lava pools (lit by the view).
 *  - The haunted woods: dead trees and autumn pines, graves, gravestones, pumpkins and lantern posts.
 *  - The wild plains: oaks, birches and boulders, bushes and grass.
 *  - The jungle: palms, bamboo, willows and bushes for walls; flowers, ferns, mushrooms, skull totems and pots.
 *  - The pirate cove: palms, rocks and sea cliffs for walls; big bones and skull heaps to walk round; barrels, chests,
 *    buckets, bombs, cannonballs, anchors, skulls and small rocks on the sand.
 *  - The red canyons (`canyons`): red sandstone (`sv_*`: the KayKit rocks and Pirate Kit cliffs drawn in the canyons' reds
 *    by the view) for its walls, mesas and crags; little grows: the odd thorny dead tree or lone acacia, dry tufts, pebbles, bones.
 *  - The Barrens: the savanna, yellow-tan and flat; flat-topped acacias (`sv_acacia*`) in stands, thorn scrub, tan
 *    boulders (`bn_rock_*`), dry tufts and the odd bleached bone; far more open than the starting zone's green copses.
 *  - Moonwood: great oaks, willows and pines in violet and teal leaf (`mw_*`, recoloured by the view), blue-green grass,
 *    pale-glowing mushrooms and flowers, and the white stone of old elven ruins (columns, pillars, broken walls).
 *  - The crater (Un'Goro): giant tree ferns and dark crags (`cr_*`: the KayKit rocks in its brown-black) for its rock,
 *    clusters of glowing crystal shards and the odd steam vent to walk round, ground ferns, flowers and bones; its tar
 *    pits (`water`) drawn by the view.
 *  - The Plaguelands: the blight (`pl_*`, recoloured by the view): dead trees bleached grey-brown, the dead orchards'
 *    fruit trees bare and sickly, grey crags, broken fences and farm walls, graves, bones and dead tufts.
 *  - The Jadeblight Weald (`felwood`): sickly trees of its own (`lm_feltree_*`: great pale trunks, twisted and weeping trees, withered olive and rust crowns, dead snags with fel-green fungus) and other `fw_*` scenery (recoloured by the
 *    view), dark rock, fel-green toadstools and flowers glowing, stained elven ruins, bones; jadefire pools (its `lava`). */
const WILD: Record<'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood', { low: [string, number][]; side: [string, number][]; tall: [string, number][]; solid: [string, number][]; dress: [string, number][]; dressing: number }> = {
  peaks: {
    low: [['rock_a', 1.6], ['rock_c', 1.5], ['rock_e', 1.6], ['f_rock_3_a', 0.9]], side: [['rock_a', 3.2], ['rock_b', 3.4], ['rock_d', 3.2]],
    tall: [['rock_a', 5.5], ['rock_b', 6], ['rock_c', 6], ['rock_d', 5.5], ['peaks1_mountain', 2.4], ['lm_basalt', 1.3], ['lm_obsidian_a', 1.2]], solid: [['rock_b', 3.6], ['rock_d', 3.4], ['un_dead_1', 2], ['lm_obsidian_a', 0.8], ['lm_obsidian_b', 0.8], ['lm_basalt', 0.7]],
    dress: [['hw_bone_a', HW], ['hw_ribcage', HW * 1.2], ['hw_skull', HW], ['rb_stone_s', RB * 0.8], ['rb_stone_l', RB * 0.7], ['f_rock_2_a', FOREST * 1.6], ['f_rock_2_c', FOREST * 1.6], ['un_dead_2', 1.5], ['lm_obsidian_b', 0.45]], dressing: 0.3,
  },
  haunted: {
    low: [['hw_dead_s', HW * 1.3], ['hw_fence_broken', HW * 1.2], ['f_bush_1_a', FOREST * 1.3]], side: [['hw_dead_m', HW * 1.5], ['hw_pine_o', HW * 1.6], ['un_dead_1', 2]],
    tall: [['hw_dead_l', HW * 1.8], ['hw_pine_o', HW * 2.1], ['hw_pine_y', HW * 2.1], ['un_dead_2', 2.4], ['un_willow_dead', 2.2]], solid: [['hw_dead_l', HW * 1.6], ['un_dead_1', 2.1], ['hw_pine_o', HW * 1.8]],
    dress: [['hw_grave_a', HW * 1.2], ['hw_grave_b', HW * 1.2], ['hw_gravestone', HW * 1.2], ['hw_pumpkin', HW], ['hw_post_lantern', HW * 1.2], ['hw_candles', HW], ['hw_skull', HW], ['mk_cauldron', MK], ['un_stump', 1.8], ['hw_dead_s', HW * 1.3], ['hw_dead_m', HW * 1.3]], dressing: 0.34,
  },
  plains: {
    low: [['f_rock_3_b', 0.9], ['f_bush_2_a', FOREST * 1.6], ['f_bush_4_a', FOREST * 1.6]], side: [['un_oak_2', 1.8], ['un_birch_3', 1.9], ['rock_b', 2.4]],
    tall: [['un_oak_1', 2.2], ['un_oak_3', 2.2], ['un_oak_4', 2.1], ['un_birch_1', 2.1], ['rock_a', 4]], solid: [['un_oak_5', 2], ['rock_d', 2.6], ['un_birch_2', 2]],
    dress: [['f_grass_1_a', FOREST * 1.2], ['f_grass_2_a', FOREST * 1.2], ['f_grass_1_b', FOREST * 1.2], ['f_bush_3_a', FOREST * 1.3], ['f_rock_2_b', FOREST * 1.6], ['sw_flower_3', 3], ['un_log', 1.8]], dressing: 0.6,
  },
  jungle: {
    low: [['sw_bush_3', 1.6], ['sw_bush_4', 1.3], ['sw_grass_3', 1.8]], side: [['sw_bamboo_3', 2.2], ['sw_palm_3', 2.4], ['sw_bush_4', 1.6]],
    tall: [['sw_palm_4', 2.4], ['sw_bamboo_4', 2.2], ['un_willow_1', 2.2], ['un_willow_3', 2.2], ['sw_palm_3', 2.8]], solid: [],
    dress: [['sw_flower_3', 3], ['sw_flower_4', 3], ['sw_grass_3', 2.4], ['sw_grass_4', 2.2], ['sw_mush_3', 3], ['sw_vine', 2], ['hw_post_skull', HW * 1.2], ['mk_pot', MK]], dressing: 0.34,
  },
  cove: {
    low: [['pk_rock_1', 3], ['pk_rock_3', 3], ['pk_rock_4', 2.6], ['pk_palm_2', 1.4]], side: [['pk_palm_1', 2], ['pk_palm_2', 2.2], ['pk_rock_2', 3.4], ['pk_palm_3', 2.2]],
    tall: [['pk_palm_1', 2.4], ['pk_palm_3', 2.6], ['pk_cliff_2', 0.9], ['pk_cliff_3', 0.9], ['pk_cliff_4', 0.9], ['pk_palm_1', 2.2]], solid: [['pk_bones', 1.1], ['pk_skulls', 0.75], ['pk_rock_2', 3.6], ['pk_palm_1', 2.3]],
    dress: [['pk_barrel', 1.3], ['pk_chest', 1.2], ['pk_bucket', 1.2], ['pk_bomb', 1.3], ['pk_cannonball', 1.3], ['pk_anchor', 1.8], ['pk_skull', 1.2], ['pk_rock_5', 2.2], ['pk_rock_3', 1.6], ['pk_palm_2', 1.2], ['lm_driftwood', 1], ['lm_driftwood', 1.2], ['lm_seaweed', 1], ['lm_crabpot', 1]], dressing: 0.3,
  },
  canyons: {
    low: [['sv_rock_a', 2.8], ['sv_rock_c', 2.4], ['sv_rock_e', 2.6], ['sv_rock_b', 2.4]], side: [['sv_rock_b', 3.4], ['sv_rock_d', 3.4], ['sv_rock_e', 3], ['sv_rock_c', 3.2]],
    tall: [['sv_cliff_2', 1.0], ['sv_cliff_3', 1.0], ['sv_cliff_4', 1.0], ['sv_rock_c', 6.5], ['sv_rock_b', 6]], solid: [['sv_rock_d', 3.2], ['sv_rock_b', 2.8], ['sv_thorn', 2], ['sv_dead', 1.6], ['sv_acacia', 1.9]],
    dress: [['sv_pebble', FOREST * 1.6], ['sv_pebble', FOREST * 1.3], ['sv_rock_e', 0.7], ['sv_tuft', FOREST * 1.2], ['sv_grass_b', 1.8], ['hw_bone_a', HW], ['hw_ribcage', HW * 1.2], ['hw_skull', HW]], dressing: 0.3,
  },
  barrens: {
    low: [['sv_bush', FOREST * 1.6], ['bn_rock_e', 2.2], ['sv_grass_b', 2]], side: [['sv_acacia', 1.9], ['bn_rock_b', 2.8], ['sv_bush', FOREST * 1.8]],
    tall: [['sv_acacia', 2.3], ['sv_acacia_b', 2.3], ['bn_rock_a', 4.6], ['bn_rock_c', 4.2], ['sv_acacia_b', 2.0]], solid: [['sv_acacia', 2.1], ['sv_acacia_b', 2.2], ['sv_acacia', 1.8], ['bn_rock_d', 2.6], ['sv_thorn', 1.8]],
    dress: [['sv_tuft', FOREST * 1.3], ['sv_grass_a', 2], ['sv_grass_b', 2], ['sv_bush', FOREST * 1.3], ['bn_pebble', FOREST * 1.6], ['hw_bone_a', HW], ['sv_dead', 1.3]], dressing: 0.45,
  },
  crater: {
    low: [['lm_fern_low', 1.3], ['cr_rock_c', 2.2], ['lm_fern_low', 1.1], ['sw_bush_4', 1.6]], side: [['lm_tree_fern', 1.0], ['cr_rock_b', 3.2], ['lm_tree_fern', 1.15], ['sw_palm_3', 2.4]],
    tall: [['lm_tree_fern', 1.25], ['lm_tree_fern', 1.4], ['cr_rock_a', 5.5], ['cr_rock_d', 5.5], ['sw_palm_4', 2.6], ['lm_tree_fern', 1.3]], solid: [['lm_shards_a', 1.1], ['lm_shards_b', 1.1], ['lm_steam_vent', 1], ['lm_tree_fern', 1.2], ['cr_rock_d', 2.8]],
    dress: [['lm_fern_low', 1], ['lm_fern_low', 0.8], ['sw_flower_4', 3], ['sw_flower_3', 3], ['cr_pebble', FOREST * 1.6], ['hw_bone_a', HW], ['hw_ribcage', HW * 1.2], ['lm_shards_b', 0.45], ['lm_shards_a', 0.45], ['sw_grass_3', 2.2]], dressing: 0.42,
  },
  moonwood: {
    low: [['mw_bush', FOREST * 1.6], ['mw_rock', 1.6], ['mw_bush_b', FOREST * 1.6]], side: [['mw_oak_2', 2.2], ['mw_willow', 2.2], ['mw_rock', 3]],
    tall: [['mw_oak_1', 2.8], ['mw_oak_3', 2.8], ['mw_oak_4', 2.6], ['mw_willow', 2.6], ['mw_pine', 2.6]], solid: [['mw_oak_5', 2.4], ['mw_column', 1.4], ['mw_pillar', 1.3]],
    dress: [['mw_grass', FOREST * 1.3], ['mw_grass', FOREST * 1.1], ['mw_mush', 3], ['mw_mush_b', 3], ['mw_flower', 3], ['mw_ruin_wall', 0.5], ['mw_column', 1.0], ['mw_mush', 2.4], ['mw_rock', 0.8]], dressing: 0.45,
  },
  felwood: {
    low: [['fw_bush', FOREST * 1.5], ['fw_rock', 1.6], ['fw_dead_s', HW * 1.4]], side: [['fw_dead_m', HW * 1.6], ['lm_feltree_snag', 1.0], ['lm_feltree_rust', 0.9], ['lm_feltree_twisted', 0.85], ['fw_rock', 3]],
    tall: [['lm_feltree_giant', 1.0], ['lm_feltree_twisted', 1.1], ['lm_feltree_weeping', 1.15], ['lm_feltree_rust', 1.15], ['lm_feltree_giant', 0.85], ['fw_dead_l', HW * 2]], solid: [['lm_feltree_snag', 1.1], ['lm_feltree_weeping', 1.0], ['fw_column', 1.3], ['fw_rock', 2.8]],
    dress: [['fw_grass', FOREST * 1.2], ['fw_mush', 3], ['fw_mush_b', 3], ['fw_flower', 3], ['fw_dead_s', HW * 1.2], ['fw_ruin_wall', 0.5], ['un_stump', 1.6], ['hw_bone_a', HW], ['hw_skull', HW], ['fw_mush', 2.4], ['fw_rock', 0.8]], dressing: 0.4,
  },
  plague: {
    low: [['pl_rock_a', 1.8], ['pl_rock_c', 1.6], ['hw_fence_broken', HW * 1.2], ['pl_dead_s', HW * 1.3]], side: [['pl_dead', 2], ['pl_orchard', 1.8], ['pl_rock_b', 3.2]],
    tall: [['pl_dead_b', 2.4], ['pl_orchard_b', 2.2], ['pl_dead', 2.3], ['pl_orchard', 2.1], ['pl_dead_b', 2.2], ['pl_rock_d', 4.6]], solid: [['pl_orchard', 1.9], ['pl_dead', 2.1], ['pl_orchard_b', 2], ['pl_rock_b', 2.6], ['wall_broken', 0.7]],
    dress: [['pl_tuft', FOREST * 1.2], ['pl_tuft', FOREST * 1.0], ['hw_bone_a', HW], ['hw_ribcage', HW * 1.2], ['hw_skull', HW], ['hw_grave_a', HW * 1.2], ['hw_fence_broken', HW * 1.1], ['pl_pebble', FOREST * 1.6], ['un_stump', 1.6], ['pl_dead_s', HW * 1.2], ['rubble_half', 0.5]], dressing: 0.36,
  },
  hinterlands: {
    low: [['f_rock_3_b', 1], ['f_bush_2_a', FOREST * 1.5], ['rock_e', 1.5], ['f_bush_4_a', FOREST * 1.5]], side: [['un_pine_2', 2], ['un_pine_4', 2], ['rock_b', 3], ['un_oak_2', 1.8]],
    tall: [['un_pine_1', 2.5], ['un_pine_3', 2.6], ['un_pine_5', 2.5], ['rock_a', 4.8], ['rock_d', 4.4], ['un_pine_1', 2.3]], solid: [['lm_hillock', 1.1], ['lm_hillock', 1.3], ['lm_drystone', 1], ['rock_d', 2.6], ['un_pine_2', 2], ['un_pine_4', 2.1], ['wall_broken', 0.75], ['un_oak_5', 2]],
    dress: [['f_grass_1_a', FOREST * 1.2], ['f_grass_2_a', FOREST * 1.2], ['f_bush_3_a', FOREST * 1.2], ['f_rock_2_b', FOREST * 1.6], ['f_rock_2_d', FOREST * 1.6], ['lm_drystone', 1], ['sw_flower_3', 3], ['un_stump', 1.6], ['rubble_half', 0.5]], dressing: 0.45,
  },
};
/** The second countries' scenery (`Cave.alt`), in place of the zone's own:
 *  - The plains' highlands (Arathi, the Hinterlands): dark pines and grey crags for walls, grassy knolls, standing stones
 *    and runs of dry-stone wall to walk round, heather and bracken, the odd broken wall of an old fort.
 *  - The red canyons' Desolace: grey dead stone (the canyons' rocks and cliffs in grey), bleached dead trees, bones
 *    everywhere, dust. */
const WILD_ALT: Partial<Record<keyof typeof WILD, (typeof WILD)[keyof typeof WILD]>> = {
  plains: {
    low: [['f_rock_3_b', 0.9], ['f_bush_2_a', FOREST * 1.4], ['rock_e', 1.4]], side: [['un_pine_2', 1.9], ['un_pine_4', 1.9], ['rock_b', 2.8]],
    tall: [['un_pine_1', 2.3], ['un_pine_3', 2.4], ['un_pine_5', 2.3], ['rock_a', 4.6], ['rock_d', 4.2]], solid: [['lm_hillock', 1], ['lm_hillock', 1.2], ['lm_drystone', 1], ['f_rock_1_n', FOREST * 1.2], ['f_rock_1_p', FOREST * 1.2], ['un_pine_2', 1.9], ['wall_broken', 0.75]],
    dress: [['f_grass_1_a', FOREST * 1.1], ['f_bush_3_a', FOREST * 1.2], ['f_rock_2_b', FOREST * 1.6], ['f_rock_2_d', FOREST * 1.6], ['lm_drystone', 1], ['rubble_half', 0.5], ['un_stump', 1.6]], dressing: 0.4,
  },
  canyons: {
    low: [['dl_rock_a', 2.8], ['dl_rock_c', 2.4], ['dl_rock_e', 2.6], ['dl_rock_b', 2.4]], side: [['dl_rock_b', 3.4], ['dl_rock_d', 3.4], ['dl_rock_e', 3], ['dl_dead', 1.8]],
    tall: [['dl_cliff_2', 1.0], ['dl_cliff_3', 1.0], ['dl_cliff_4', 1.0], ['dl_rock_c', 6.5], ['dl_rock_b', 6]], solid: [['dl_rock_d', 3.2], ['dl_rock_b', 2.8], ['dl_dead', 1.7], ['dl_dead_b', 2], ['pk_bones', 1.1]],
    dress: [['dl_pebble', FOREST * 1.6], ['dl_rock_e', 0.7], ['dl_tuft', FOREST * 1.2], ['hw_bone_a', HW], ['hw_bone_b', HW], ['hw_ribcage', HW * 1.2], ['hw_skull', HW], ['dl_dead_b', 1.2]], dressing: 0.34,
  },
};
/** The plains' farmland (`Cave.farm`) between its fields: Westfall's open, tired country, the odd lone oak, hedge
 *  bushes, a haystack, dry grass, stumps and a fallen log, much barer than the plains round it. */
const WILD_FARM: (typeof WILD)[keyof typeof WILD] = {
  low: WILD.plains.low, side: WILD.plains.side, tall: WILD.plains.tall,
  solid: [['un_oak_5', 2], ['lm_haystack', 1], ['un_oak_2', 1.8]],
  dress: [['f_grass_1_a', FOREST * 1.1], ['f_bush_2_a', FOREST * 1.3], ['un_stump', 1.6], ['lm_haybale', 1], ['f_rock_2_b', FOREST * 1.4]], dressing: 0.22,
};
/** What lines each zone's roads, as along its WoW zone's (Steve, 2026-12-19): Elwynn's and Westfall's rough
 *  post-and-rail fences, Duskwood's fences and hanging lanterns, the Plaguelands' broken fences, the Hinterlands' odd
 *  fence. `fence`: how often a straight stretch's edge has a length of it; `post`: how often a lamp post stands there. */
const ROADSIDE: Partial<Record<DungeonKind, { fence?: [string, number]; post?: [string, number, number] }>> = {
  plains: { fence: ['lm_fence_rail', 0.5] },
  haunted: { fence: ['dw_fence_rail', 0.45], post: ['hw_post_lantern', HW * 1.3, 0.16] },
  plague: { fence: ['lm_fence_broken', 0.4] },
  hinterlands: { fence: ['lm_fence_rail', 0.22] },
};
/** A cell beside a straight stretch of road: a length of the zone's fence along the road's edge (the fence runs 4 m, a
 *  cell), now and then a lamp post at its end; gaps between, as WoW's (`ROADSIDE`; the same each visit, by a hash of
 *  the cell). Nothing where the road turns, meets another or opens out. */
function roadside(dg: Cave, cx: number, cz: number): Prop[] {
  const rs = ROADSIDE[dg.kind], road = dg.road;
  if (!rs || !road) return [];
  const on = (i: number, j: number) => road.has(`${i},${j}`), out: Prop[] = [];
  const h = (n: number) => Math.abs(Math.sin(cx * 127.1 + cz * 311.7 + n * 74.7) * 43758.5453) % 1;
  for (const [dx, dz] of DIRS) {
    if (!on(cx + dx, cz + dz)) continue;
    const [ax, az] = [dz, dx]; // (along the road)
    if (!on(cx + dx + ax, cz + dz + az) || !on(cx + dx - ax, cz + dz - az) || on(cx + ax, cz + az) || on(cx - ax, cz - az) || on(cx - dx, cz - dz)) continue;
    if (!dg.open.has(`${cx + ax},${cz + az}`) || !dg.open.has(`${cx - ax},${cz - az}`)) continue;
    const x = (cx + 0.5 + dx * 0.42) * CELL, z = (cz + 0.5 + dz * 0.42) * CELL, rot = dx ? Math.PI / 2 : 0;
    if (rs.fence && h(1) < rs.fence[1]) out.push({ kind: rs.fence[0], x, z, rot: rot + (h(2) < 0.5 ? 0 : Math.PI), scale: 1, r: 0 });
    if (rs.post && h(3) < rs.post[2]) out.push({ kind: rs.post[0], x: x + ax * CELL * 0.5, z: z + az * CELL * 0.5, rot: Math.atan2(-dx, -dz), scale: rs.post[1], r: 0.3 });
    break;
  }
  return out;
}
/** Whether a scenery kind is a rock or crag rather than a tree. */
const isRock = (k: string) => /rock|cliff|mountain|crag/.test(k);
function wildProps(dg: Cave, cx: number, cz: number, rnd: () => number): Prop[] {
  const W = (dg.farm?.cells.has(`${cx},${cz}`) && WILD_FARM) || (dg.alt?.has(`${cx},${cz}`) && WILD_ALT[dg.kind as keyof typeof WILD]) || WILD[dg.kind as keyof typeof WILD], out: Prop[] = [], has = (i: number, j: number) => dg.open.has(`${i},${j}`);
  const x0 = cx * CELL, z0 = cz * CELL, at = (m = 0.5) => ({ x: x0 + m + rnd() * (CELL - 2 * m), z: z0 + m + rnd() * (CELL - 2 * m) });
  const put = ([kind, scale]: [string, number], k = 1, m?: number) => out.push({ kind, ...at(m), rot: rnd() * 6.28, scale: scale * k, r: 0 });
  if (dg.lava.has(`${cx},${cz}`) || dg.built.has(`${cx},${cz}`)) return out; // (the lava's own, and the cove's sea: drawn by the view; a shack's cell: its own)
  if (!has(cx, cz)) {
    const near = [-1, 0, 1].some(i => [-1, 0, 1].some(j => has(cx + i, cz + j)));
    if (!near && dg.kind === 'hinterlands' && cellInBox(dg.box, cx, cz)) {
      // (The Aerie's great crag: grey pinnacles heaped up, tallest toward its heart; any other crag's: dark pines packed
      // close among boulders, so it stands as a wooded crag.)
      const pk = dg.peak, d = pk ? Math.hypot((cx + 0.5) * CELL - pk.x, (cz + 0.5) * CELL - pk.z) : 1e9;
      if (pk && d < pk.r) { const k = rnd(); if (k < 0.3) put(['hinterlands1_mountain', 3], 1 + (1 - d / pk.r) * 0.6 + rnd() * 0.3, 1); else if (k < 0.75) put(pick(rnd(), [['rock_a', 9], ['rock_c', 10], ['rock_b', 10], ['rock_d', 9]] as [string, number][]), 1 + (1 - d / pk.r) * 0.8 + rnd() * 0.3, 1); }
      else put(pick(rnd(), [['un_pine_1', 2.6], ['un_pine_3', 2.7], ['un_pine_5', 2.6], ['rock_a', 4.6], ['un_pine_2', 2.3]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (!near && dg.kind === 'moonwood' && cellInBox(dg.box, cx, cz)) {
      // (A grove's heart: great trees packed close, so it stands as a wood rather than a ring.)
      put(pick(rnd(), [['mw_oak_1', 2.9], ['mw_oak_3', 2.9], ['mw_oak_5', 2.6], ['mw_pine', 2.8]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (!near && dg.kind === 'felwood' && cellInBox(dg.box, cx, cz)) {
      // (A stand's heart: black dead trees and sick oaks packed close.)
      put(pick(rnd(), [['lm_feltree_giant', 1.1], ['lm_feltree_twisted', 1.2], ['lm_feltree_rust', 1.2], ['lm_feltree_weeping', 1.2], ['lm_feltree_giant', 0.95], ['fw_dead_l', HW * 2.1]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (!near && dg.kind === 'jungle' && cellInBox(dg.box, cx, cz)) {
      // (A thicket's heart: palms, willows and bamboo packed close.)
      put(pick(rnd(), [['sw_palm_4', 2.6], ['sw_palm_3', 3], ['un_willow_1', 2.4], ['un_willow_3', 2.4], ['sw_bamboo_4', 2.4]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (!near && dg.kind === 'crater' && cellInBox(dg.box, cx, cz)) {
      // (A brake's heart: tree ferns and crags packed close.)
      put(pick(rnd(), [['lm_tree_fern', 1.4], ['lm_tree_fern', 1.25], ['cr_rock_b', 4.5], ['sw_palm_4', 2.6]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (!near && dg.kind === 'canyons' && cellInBox(dg.box, cx, cz)) {
      // (A mesa's body, behind its faces: rock heaped up all through it, so it stands as a mass rather than a rim.)
      // (Every other cell or so: the cliffs are broad.)
      const g = dg.alt?.has(`${cx},${cz}`) ? 'dl' : 'sv';
      if (rnd() < 0.55) put(pick(rnd(), [[`${g}_cliff_2`, 1.0], [`${g}_cliff_3`, 1.0], [`${g}_cliff_4`, 1.0], [`${g}_rock_c`, 6]] as [string, number][]), 0.9 + rnd() * 0.3, 1);
      return out;
    }
    if (dg.woods?.has(`${cx},${cz}`)) {
      // (A wooded zone's woods, walked through (Steve, 2026-12-18): trees all through them, deep in too, no boulders to
      // pass through; nothing here collides, and the view dithers away whatever stands between the camera and you.)
      const trees = W.tall.filter(([k]) => !isRock(k)), low = W.side.filter(([k]) => !isRock(k));
      const camSide = has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1);
      // (Its edges as thick as any wood's; inside, a tree a cell or so, room to see your way between them.)
      if (near || rnd() < 0.7) put(pick(rnd(), trees), 0.95 + rnd() * 0.3, 0.8);
      if (near && rnd() < 0.7) put(pick(rnd(), camSide ? low : trees), 0.95 + rnd() * 0.3, 0.8);
      return out;
    }
    if (!near && !edgeWall(dg, cx, cz)) return out;
    if (dg.peak && Math.hypot((cx + 0.5) * CELL - dg.peak.x, (cz + 0.5) * CELL - dg.peak.z) < dg.peak.r) {
      // (The Aerie's crag's faces: sheer grey rock, even on the camera's side.)
      put(pick(rnd(), [['rock_a', 7], ['rock_c', 7.5], ['rock_b', 7], ['rock_d', 7]] as [string, number][]), 0.9 + rnd() * 0.3);
      return out;
    }
    const camSide = has(cx, cz - 1) || has(cx - 1, cz - 1) || has(cx + 1, cz - 1), beside = has(cx - 1, cz) || has(cx + 1, cz);
    // (A chunked zone's rock is laid out by hand, spires and all: heaped up high wherever it is, so none of it reads as
    // bare ground; what stands between you and the camera only half as high.)
    if (dg.chunks) { put(pick(rnd(), W.tall), 0.95 + rnd() * 0.3, 0.8); put(pick(rnd(), camSide ? W.side : W.tall), 0.95 + rnd() * 0.3, 0.8); return out; }
    for (let k = 0; k < 3; k++) put(pick(rnd(), camSide ? W.low : beside ? W.side : W.tall), 0.9 + rnd() * 0.3);
    return out;
  }
  const c = { x: (cx + 0.5) * CELL, z: (cz + 0.5) * CELL };
  // (A chunked zone's chasm: broken rock along its lip, and its roads kept clear of anything in the way.)
  if (dg.chasm?.size && DIRS.some(([dx, dz]) => dg.chasm!.has(`${cx + dx},${cz + dz}`)) && !dg.bridges?.some(b => Math.abs(b.x - c.x) < CELL * 1.6 && Math.abs(b.z - c.z) < b.len / 2 + CELL || Math.abs(b.z - c.z) < CELL * 1.6 && Math.abs(b.x - c.x) < b.len / 2 + CELL)) {
    const [dx, dz] = DIRS.find(([dx, dz]) => dg.chasm!.has(`${cx + dx},${cz + dz}`))!;
    for (let k = 0; k < 2; k++) out.push({ kind: pick(rnd(), ['sv_rock_e', 'sv_pebble', 'sv_rock_e']), x: c.x + dx * 1.5 + (rnd() - 0.5) * (dz ? 3 : 0.8), z: c.z + dz * 1.5 + (rnd() - 0.5) * (dx ? 3 : 0.8), rot: rnd() * 6.28, scale: 1.4 + rnd() * 1.2, r: 0 });
    return out;
  }
  if (dg.kind === 'crater' && dg.water.has(`${cx},${cz}`)) return out; // (a tar pit: the view's)
  if (dg.road?.has(`${cx},${cz}`)) { if (rnd() < 0.12) put(pick(rnd(), PEBBLES.map(k => [k, FOREST * 1.3] as [string, number])), 1, 0.8); return out; }
  const side = roadside(dg, cx, cz); if (side.length) return side;
  if (W.solid.length && rnd() < 0.035 && dg.mouths.every(m => Math.hypot(m.at.x - c.x, m.at.z - c.z) > 14)) {
    const [kind, scale] = pick(rnd(), W.solid);
    out.push({ kind, x: c.x, z: c.z, rot: rnd() * 6.28, scale: scale * (0.9 + rnd() * 0.2), r: dg.woods && TREE_KIND.test(kind) ? 0 : kind.startsWith('rock') || kind.startsWith('dl_rock') || kind.startsWith('cr_rock') || kind.startsWith('pl_rock') || kind.startsWith('bn_rock') || kind === 'fw_rock' ? 1.6 : kind === 'lm_hillock' ? 2.6 * scale : kind === 'lm_drystone' ? 0.5 : kind.startsWith('lm_') ? 1.2 : 0.7 });
    return out;
  }
  if (rnd() < W.dressing) put(pick(rnd(), W.dress), 0.9 + rnd() * 0.2, 0.8);
  for (const t of dg.torches) if (Math.floor(t.x / CELL) === cx && Math.floor(t.z / CELL) === cz) out.push({ kind: dg.kind === 'haunted' ? 'hw_post_lantern' : 'torch', x: t.x, z: t.z, rot: 0, scale: dg.kind === 'haunted' ? HW * 1.2 : 1, r: 0 });
  return out;
}

/** Each desert model's size, to match the knight. */
const DESERT_SCALE: Record<string, number> = {
  ds_cactus_1: 3, ds_cactus_2: 2.6, ds_cactus_3: 2.4, ds_cactus_4: 2, ds_cactus_5: 2.6, ds_grass_2: 2.6, ds_grass_3: 2.4, ds_grass_4: 2.2,
};

/** Each swamp model's size, to match the knight (the pack's growth stages are tiny: stage 1 is a sprout). */
const SWAMP_SCALE: Record<string, number> = {
  sw_palm_3: 2.6, sw_palm_4: 2.2, sw_bamboo_3: 2.4, sw_bamboo_4: 2, sw_bush_3: 2.2, sw_bush_4: 1.6, sw_reed_2: 2.4, sw_reed_3: 2.2, sw_reed_4: 1.8,
  sw_grass_3: 2.4, sw_grass_4: 2.2, sw_flower_3: 3, sw_flower_4: 3, sw_mush_3: 3, sw_mush_4: 2.6, sw_vine: 2,
};

/** The graveyard round the crypt's mausoleum: rows of graves and gravestones, a broken fence round the edge, dead trees,
 *  lantern posts and the odd jack-o'-lantern, leaving a clear way to the door from the path. */
function graveyardProps(z: Zone, p: Vec, rnd: () => number): Prop[] {
  const c = z.dungeons.find(g => g.kind === 'crypt')!, { at: m, dir } = c.mouths[0], dx = p.x - m.x, dz = p.z - m.z, d = Math.hypot(dx, dz);
  if (d > GRAVEYARD + 1.5 || d < 3.5 || dungeonAt(z, p)) return [];
  const out1 = -(dx * dir.x + dz * dir.z), across = Math.abs(dx * dir.z - dz * dir.x); // (how far out from the gate, and to the side)
  if (across < 2.6 && out1 > 0) return []; // the way in, along the trail from the forest
  if (d < 7 && out1 > 0) return []; // and clear in front of the gate
  const out: Prop[] = [], rot = (rnd() - 0.5) * 0.4;
  if (d > GRAVEYARD - 1) {
    // The fence round the edge (with gaps), and dead trees outside it.
    if (rnd() < 0.7) out.push({ kind: pick(rnd(), ['hw_fence', 'hw_fence', 'hw_fence_broken', 'hw_fence_pillar']), x: p.x, z: p.z, rot: Math.atan2(dx, dz) + Math.PI / 2, scale: HW * 1.2, r: 0.4 });
    else if (rnd() < 0.5) out.push({ kind: pick(rnd(), ['hw_dead_l', 'hw_dead_m', 'hw_dead_s']), x: p.x, z: p.z, rot: rnd() * 6.28, scale: HW * 1.3, r: 0.5 });
    return out;
  }
  const k = rnd();
  if (k < 0.55) out.push({ kind: pick(rnd(), ['hw_grave_a', 'hw_grave_b', 'hw_grave_broken', 'hw_gravestone', 'hw_marker_a', 'hw_marker_b']), x: p.x, z: p.z, rot, scale: HW * 1.2, r: 0.4 });
  else if (k < 0.72) out.push({ kind: pick(rnd(), ['hw_post_lantern', 'hw_post_skull']), x: p.x, z: p.z, rot: rnd() * 6.28, scale: HW * 1.2, r: 0.25 });
  else if (k < 0.76) out.push({ kind: 'hw_pumpkin', x: p.x, z: p.z, rot: rnd() * 6.28, scale: HW, r: 0 });
  else if (k < 0.8) out.push({ kind: pick(rnd(), ['hw_dead_m', 'hw_dead_s']), x: p.x, z: p.z, rot: rnd() * 6.28, scale: HW * 1.2, r: 0.4 });
  return out;
}

/** Everything solid near a point (3 × 3 cells), for collisions. */
export function obstaclesNear(seed: number, x: number, z: number): Prop[] {
  const cx = Math.floor(x / CELL), cz = Math.floor(z / CELL), out: Prop[] = [];
  for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) for (const p of cellProps(seed, cx + i, cz + j)) if (p.r > 0) out.push(p);
  return out;
}

/** How far the hex mountains round a zone's edge spread, for their scale (the model is 0.96 across its middle; a
 *  little under, as its flat faces lie inside the circle). */
const MOUNTAIN_R = 0.92;
/** The mountains drawn round a wild zone's edge stand outside its box but spread in over its rim, and on a side whose
 *  pass faces east or south the ones drawn are the zone next door's (the view's seam keeps the north or west pass's
 *  zone's), which reach further in again, up to 26 m. Where they come down over open ground you could walk into the
 *  rock (Steve, 2026-12-18: "You shouldn't be able to run through the rocks at the edge of the map"), so a body near
 *  the edge is pushed out of every one that might be drawn there: this zone's own, and the next zone's past each pass
 *  it keeps. */
function edgeMountains(seed: number, z: Zone, dg: Cave, v: Vec, r: number) {
  const b = dg.box, reach = 28, to: Record<Side, number> = { w: v.x - b.cx0 * CELL, e: (b.cx1 + 1) * CELL - v.x, n: v.z - b.cz0 * CELL, s: (b.cz1 + 1) * CELL - v.z };
  if (!z.exits || Math.min(to.w, to.e, to.n, to.s) > reach) return;
  const near: { x: number; z: number; min: number }[] = [];
  const gather = (zs: number, ox: number, oz: number, keep: (p: Prop) => boolean) => {
    const cx = Math.floor((v.x - ox) / CELL), cz = Math.floor((v.z - oz) / CELL);
    for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) for (const p of cellProps(zs, cx + i, cz + j)) {
      if (p.r === 5 && p.kind.endsWith('mountain') && keep(p)) near.push({ x: p.x + ox, z: p.z + oz, min: p.scale * MOUNTAIN_R + r });
    }
  };
  gather(seed, 0, 0, () => true);
  const here = zoneKind(seed);
  for (const e of z.exits) {
    if ((e.side !== 'e' && e.side !== 's') || to[e.side] > reach) continue;
    const ns = zoneSeed(seed, e.to), back = zone(ns).exits?.find(x => x.to === here);
    if (!back) continue;
    const n = SIDE_OUT[back.side];
    // (Only those the view keeps: past the seam's line, on this side of it, by up to 16 m.)
    gather(ns, e.at.x - back.at.x, e.at.z - back.at.z, p => { const d = (p.x - back.at.x) * n.x + (p.z - back.at.z) * n.z; return d > 0 && d < 16; });
  }
  zone(seed); // (the zone you're in kept as the newest)
  // (A few times over: where they crowd, out of one into the next.)
  for (let k = 0; k < 4 && near.length; k++) for (const m of near) {
    const dx = v.x - m.x, dz = v.z - m.z, d = Math.hypot(dx, dz);
    if (d < m.min && d > 1e-6) { v.x = m.x + dx / d * m.min; v.z = m.z + dz / d * m.min; }
  }
}

/** Push a body of radius r out of any scenery it overlaps, and keep it inside the zone (or, underground, out of the
 *  cave's rock). */
export function collide(seed: number, v: Vec, r: number) {
  const z = zone(seed), dg = dungeonAt(z, v);
  if (dg) {
    const woods = dg.woods, open = woods?.size ? { has: (k: string) => dg.open.has(k) || woods.has(k) } : dg.open;
    {
      // (Out of the edge's mountains first, but never pushed by them off open ground into the rock: kept to its cell.)
      const cx = Math.floor(v.x / CELL), cz = Math.floor(v.z / CELL), was = open.has(`${cx},${cz}`);
      edgeMountains(seed, z, dg, v, r);
      if (was && !open.has(`${Math.floor(v.x / CELL)},${Math.floor(v.z / CELL)}`)) { v.x = Math.max(cx * CELL + 0.01, Math.min((cx + 1) * CELL - 0.01, v.x)); v.z = Math.max(cz * CELL + 0.01, Math.min((cz + 1) * CELL - 0.01, v.z)); }
    }
    const cx = Math.floor(v.x / CELL), cz = Math.floor(v.z / CELL);
    if (!open.has(`${cx},${cz}`)) {
      // In the rock (walked into an area's wall from outside, knocked into it, or stepped off a passage): to the
      // nearest open ground next to it if that's close, or back out of the area.
      const b = dg.box, outs = [v.x - b.cx0 * CELL, (b.cx1 + 1) * CELL - v.x, v.z - b.cz0 * CELL, (b.cz1 + 1) * CELL - v.z];
      let bd = Math.max(1.6, Math.min(...outs) + 0.05), best: Vec | null = null; // (open ground up to 1.6 m away wins: a passage's mouth is forgiving)
      for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) if (open.has(`${cx + i},${cz + j}`)) {
        const c = { x: Math.max((cx + i) * CELL + r, Math.min((cx + i + 1) * CELL - r, v.x)), z: Math.max((cz + j) * CELL + r, Math.min((cz + j + 1) * CELL - r, v.z)) };
        const d = Math.hypot(c.x - v.x, c.z - v.z);
        if (d < bd) { bd = d; best = c; }
      }
      if (best) { v.x = best.x; v.z = best.z; }
      else {
        const k = outs.indexOf(Math.min(...outs));
        if (k === 0) v.x = b.cx0 * CELL - 0.05; else if (k === 1) v.x = (b.cx1 + 1) * CELL + 0.05; else if (k === 2) v.z = b.cz0 * CELL - 0.05; else v.z = (b.cz1 + 1) * CELL + 0.05;
        return;
      }
    }
    for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) {
      if (open.has(`${cx + i},${cz + j}`) || !cellInBox(dg.box, cx + i, cz + j)) continue; // (outside the box: the forest, past a passage's mouth)
      // Push out of this solid cell (a square).
      const x0 = (cx + i) * CELL, z0 = (cz + j) * CELL;
      const nx = Math.max(x0, Math.min(x0 + CELL, v.x)), nz = Math.max(z0, Math.min(z0 + CELL, v.z));
      const dx = v.x - nx, dz = v.z - nz, d = Math.hypot(dx, dz);
      if (d < r && d > 1e-6) { v.x = nx + dx / d * r; v.z = nz + dz / d * r; }
    }
    return;
  }
  for (const o of obstaclesNear(seed, v.x, v.z)) {
    const dx = v.x - o.x, dz = v.z - o.z, d = Math.hypot(dx, dz), min = o.r + r;
    if (d < min && d > 1e-6) { v.x = o.x + dx / d * min; v.z = o.z + dz / d * min; }
  }
  // The world's edge holds you in, 4 m short of it (and in the south, short of where the camera would see past it).
  v.x = Math.max(-(WORLD.hw - 4), Math.min(WORLD.hw - 4, v.x));
  v.z = Math.max(-(WORLD.hh - 4), Math.min(SOUTH, v.z));
}
