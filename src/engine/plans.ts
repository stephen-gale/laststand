// Hand-designed zone plans (Steve, 2026-12-17: "the zones and mobs still feel so randomly placed. It's chaotic to walk
// around"; then "build all the zones", keeping "the essence and feel of each zone as closely as you can"). Each wild zone
// is one fixed map, the same every visit: which of its deck's chunks (chunks/<zone>.ts) sits in each of the 5 × 4 slots,
// north row first, and what lives there. The maps are our own, not traced from WoW's: each keeps the mood, ground and
// kinds of places of the WoW zone it stands for, and is laid out on the principles that make WoW's zones easy to read
// (docs/zone-plans.md): a road out from the settlement to every pocket and on to the exits, each mob kind in a pocket of
// its own round its landmark, quiet ground between pockets, danger rising with the walk from the settlement, the boss
// at the far end, and passes at the zone's edge to its neighbours.
//
// A slot is written `chunk[:mob][@tier][~lone][=Name]`:
//   chunk   the deck's chunk id (`settle`, `lair`, a set piece's id, or a link's)
//   :mob    a pocket: about a dozen of that kind (and the group they come in at that tier: casters, leaders) round the slot
//   @tier   how tough the pocket is, 0 (by the settlement) to 3 (far out; the lair is always 3)
//   ~lone   quiet ground with a few of that kind wandering alone (wildlife), no pocket
//   =Name   the slot's name on screen, when it isn't the chunk's own
// A slot with neither :mob nor ~lone is quiet ground with nobody in it (the landmark on its own, or open country).
import type { EnemyType } from './tuning';
import type { DungeonKind, ZoneKind } from './world';

export type Side = 'n' | 's' | 'e' | 'w';
export interface PlanSlot { id: string; mob?: EnemyType; tier?: number; lone?: EnemyType; name?: string }
/** A walkable way out of the zone: through the edge of `slot` on its `side`, to the zone `to`. */
export interface PlanExit { to: ZoneKind; slot: number; side: Side }
/** `sea`: the sides the zone's sea lies along (the cove's), its shore chunks turned to face it. */
export interface ZonePlan { slots: PlanSlot[]; exits: PlanExit[]; sea?: Side[] }

/** How many lone wanderers a quiet slot's wildlife has (a pocket has SPREAD.count). */
export const LONE = 3;

const SLOT = /^([a-z0-9_]+)(?::([a-z]+))?(?:@([0-3]))?(?:~([a-z]+))?(?:=(.+))?$/;
export function parseSlot(t: string): PlanSlot {
  const m = SLOT.exec(t.trim());
  if (!m) throw new Error(`bad plan slot "${t}"`);
  const [, id, mob, tier, lone, name] = m;
  return { id, ...(mob ? { mob: mob as EnemyType } : {}), ...(tier ? { tier: Number(tier) } : {}), ...(lone ? { lone: lone as EnemyType } : {}), ...(name ? { name } : {}) };
}
/** A plan from its rows (north first, five slots each, split by `|`) and its exits (`side slot zone`, slot 0–19). */
function plan(rows: string[], exits: string[], sea?: Side[]): ZonePlan {
  const slots = rows.flatMap(r => r.split('|').map(parseSlot));
  if (slots.length !== 20) throw new Error(`a plan needs 20 slots, not ${slots.length}`);
  return { slots, exits: exits.map(e => { const [side, slot, to] = e.split(' '); return { side: side as Side, slot: Number(slot), to: to as ZoneKind }; }), ...(sea ? { sea } : {}) };
}

/** The zones' plans. Slots count 0–4 along the north row, 15–19 along the south; the settlement where the WoW zone's
 *  best-known town is (Steve 2026-12-17: "for barrens it is iconic for the settlement to be in the centre"), danger
 *  rising with distance from it. Exits pair up: a zone's way west is its neighbour's way east, and so on, the zones
 *  joined as their WoW zones are (docs/zone-plans.md). */
export const ZONE_PLANS: Partial<Record<DungeonKind, ZonePlan>> = {
  // The Goldmeadows (Elwynn, Westfall): sunny farmland, its settlement at the crossroads in the middle (as Goldshire on
  // the road out of Stormwind), roads out of it to all four passes. Boars in the orchard by the King's Road from the city
  // and wolves in the wood, golems in the farm's fields beside the east road, outlaws at the mill up the north road beside their hideout, murlocs round
  // the lake, kobolds in their camp just north of the settlement and the north-east mine, the gnolls' hollow and the village they burnt across the north-west.
  plains: plan([
    'gnollcamp:gnoll@3=Gnoll Hollow | burntvillage:gnoll@3 | lair@3=Redmask Hideout | mill:woodbandit@2 | magetower~wolf',
    'lakekeep:murloc@2=The Crystal Mere | woods~boar=Greenhill | koboldcamp:kobold@1 | windmill=Windmill Rise | minehead:kobold@2=Stonedeep Mine',
    'wood~wolf=Westbrook | grass~boar=The Long Meadow | settle | farmstead:harvestgolem@1=Hollin\'s Farm | copses=Eastfield',
    'woods:wolf@2=Wolfholt Wood | orchard:boar@0 | grass=The King\'s Road | abbey~boar=Abbey Fields | grass~wolf=Southdowns',
  ], ['w 10 swamp', 'n 3 haunted', 'e 14 peaks', 's 17 town']),
  // The Sunparched Reach (the Barrens): huge flat golden savanna, its settlement at the crossroads in the middle. Hyenas
  // and striders along the roads out of it (the long road north to Mistvale and south to the Fen, east to Duskpine by
  // the watch post, west to the canyons, as the Gold Road and the Crossroads' ways), the oasis to the north-west, lions
  // at the waterhole, raptors in their grounds to the south-east and harpies on the north-west bluffs, and far to the
  // south the great bones, the centaurs' camps and barrow and the quillboars' bramble den (Razorfen) round the boss.
  barrens: plan([
    'bluffs:harpy@2 | oasis:centaur@1 | flats=The Long Road | scrub~kodo | scrub~lioness',
    'flats~strider | scrub:hyena@0 | settle | flats:strider@0 | watchpost~strider',
    'caravan:hyena@2 | waterhole:lion@1 | flats~kodo | raptornest:raptor@1 | bluffs',
    'brambleden:quilboar@3 | beastbones:thunderlizard@2 | lair@3 | barrow:centaur@3 | centaurcamp:centaur@3',
  ], ['e 9 haunted', 'n 2 moonwood', 'w 5 canyons', 's 18 swamp']),
  // Duskpine Forest (Silverpine, Duskwood): dark pines under fog, its settlement on the east side, the road in from the
  // Goldmeadows to its south, on west to the Reach and east to the Verdant Fells. Worgs and spiders near it, the Deathless at their chapel, the dead walking at the farm, banshees
  // and the witch's hut deeper in, and out west the worgen keep, the dark spire, the graveyard and the boss.
  haunted: plan([
    'darkkeep:worgen@3 | wraithstones:banshee@2 | deadwood~worg | misty~bat | deadwood:worg@0',
    'darkspire:skelmage@3 | barn:zombie@2 | hollowroad | chapel:gravewarden@1 | settle',
    'lair@3 | witchhut:bat@2 | hollowroad | misty | spidernest:spider@1',
    'graveyard:minion@3 | misty~bat | deadwood~spider | misty~bat | deadwood~worg',
  ], ['s 17 plains', 'w 5 barrens', 'e 19 hinterlands']),
  // The Skyspire Canyons (Stonetalon, Thousand Needles, Desolace): red mesas and spires. Harpies near the landing and
  // wolves in their den, wind serpents and the tauren's totem ground among the spires, centaurs on the grey Desolace
  // flats, troggs and earth elementals in the far crags, the harpies' great roost beside their matriarch.
  canyons: plan([
    'roost:harpy@3 | crystals:rockelemental@3 | twinmesa | lair@3 | digsite:trogg@3',
    'bigmesa~canyonwolf | greattotem:tauren@2 | spires:windserpent@2 | kodograve:centaur@2 | ridge~kodo',
    'flats | wolfden:canyonwolf@1 | gorge | greatlift:kodo@1 | spires',
    'racetrack~kodo | flats:harpy@0 | settle | twinmesa | spires',
  ], ['e 9 barrens', 'w 10 forest', 's 19 desert']),
  // Mistvale (Ashenvale, Darkshore): a violet night forest, its settlement in the middle of the wood. Stags and the night
  // elves' moonwell and tower round it, owls in the glades, dryads at the moon tree, the orcs' lumber camp to the
  // south-east, furbolgs and spiders in the north, the moonkin at the great glaive and spirits in the Highborne ruins
  // out west by the boss.
  moonwood: plan([
    'lair@3 | glaive:moonkin@3 | groves | furbolgden:furbolg@2 | webnest:spiderlurker@3',
    'starfallruins:apparition@3 | sentineltower:nightelf@1 | moonwell:nightelfdruid@0 | glades:owl@1 | aisles',
    'glades:stag@0 | groves | settle | aisles~stag | moontree:dryad@2',
    'glades~owl | glades~stag | groves | aisles | elder:orc@2=Warsong Lumber Camp',
  ], ['s 17 barrens', 'n 2 felwood']),
  // Thornmaw Jungle (Stranglethorn): thick jungle and troll ruins on the hills. Tigers and raptors in the brush near the
  // clearing, panthers round the hunters' camp, gorillas and basilisks further in, goblins at their logging camp and
  // pirates on the river shore, the trolls holding their temples, the arena out west and the ziggurat (Zul'Gurub) in the
  // north-east.
  jungle: plan([
    'arena:trollaxe@3 | thickets | lair@3 | ziggurat:troll@3 | wall~panther',
    'idolhead:trollhexer@2 | glades:gorilla@2 | runs | loggingcamp:goblin@2 | thickets:basilisk@2',
    'wall~tiger | runs:raptor@1 | glades | huntcamp:panther@1 | round:buccaneer@1=Smugglers\' Shore',
    'thickets:tiger@0 | glades~raptor | settle | runs~gorilla | wall',
  ], ['n 1 swamp', 'w 10 cove']),
  // The Weeping Fen (Swamp of Sorrows, Wetlands, Dustwallow): dark channels and reed beds. Crocolisks and fen creepers
  // in the shallows by the landing, snakes at the stilt village and raptors round the burnt inn, murlocs at the sunken
  // temple, oozes in their pit, the orcs' war camp, serpents in the great mangrove and the red dragons at the far end.
  swamp: plan([
    'dragoncave:whelp@3 | channels | lair@3 | islands:drake@3 | mangrove:serpent@3',
    'drowned~snake | warcamp:orc@2 | mere | sunken:murloc@2 | oozepit:ooze@2',
    'mere~crocolisk | stilthut:snake@1 | channels | burntinn:raptor@1 | islands',
    'mere:crocolisk@0 | channels~fencreeper | settle | drowned:fencreeper@0 | mere',
  ], ['n 1 barrens', 'e 14 plains', 's 18 jungle']),
  // The Verdant Fells (the Hinterlands): green rolling highlands, its settlement out west under the gryphons' aerie.
  // Silvermanes on the moor round it, owlbeasts at the highland keep, oozes and raptors in the vales, the Syndicate at
  // the violet dome, ogres in the north-east crags and the forest trolls' terraces and village out east.
  hinterlands: plan([
    'moor~gryphon | aerie:gryphon@1 | fells | violetdome:footpad@2 | crags:ogre@3',
    'pinewoods~silvermane | stonecircle~silvermane | highkeep:owlbeast@1 | ridges:jadeooze@2 | trollterrace:foresttrollhexer@3',
    'settle | fells:silvermane@0 | pinewoods~owlbeast | moor:raptor@2 | lair@3',
    'fells | pinewoods | crags~owlbeast | gorge | trollcamp:foresttroll@3',
  ], ['w 15 haunted', 'n 2 plague']),
  // The Highbough Wilds (Feralas): giant trees and deep green woods, its settlement out on the west side. Wolves round
  // it, hippogryphs at the standing stones and the colossi, treants at the dream gate in the north, gnolls in the
  // south, ogres in their camp and the fallen citadel in the middle beside the boss, yetis and gorillas in the deep
  // woods to the east.
  forest: plan([
    'colossi:hippogryph@2 | dreamgate:treant@2 | glades:faerie@1 | meadow | deep:gorilla@3',
    'rides~wolf | stones:hippogryph@1 | glades | ogrecamp:ogremage@2 | deep:yeti@3',
    'settle | meadow:wolf@0 | greatruin:ogre@2 | lair@3 | twin~wolf',
    'twin~faerie | glades~wolf | tower:gnoll@2=Woodpaw Hill | round | meadow',
  ], ['e 19 canyons']),
  // The Sunscorch Expanse (Tanaris, Silithus): open dunes, its settlement up in the north by the road from the canyons.
  // Scorpids and vultures round it, the sand trolls' ruins and altar to the north-west, ogres at the buried colossus,
  // air elementals at the hourglass to the east, bandits and rocs south-east, and the silithid hives and their scarab
  // gate far out to the south.
  desert: plan([
    'ruins:sandtroll@2 | trollaltar:sandtrollhexer@2 | dunes | outcrops:hyena@1 | dunes~hyena',
    'statue:ogre@2 | dunes~vulture | settle | dunes:scorpid@0 | hourglass:airelemental@2',
    'dunes | outcrops:vulture@0 | escarp~scorpid | banditcamp:bandit@1 | pinnacles:roc@3',
    'hive:silithid@3 | scarabgate:silithidreaver@3 | lair@3 | twilightcamp~scorpid | dunes',
  ], ['n 2 canyons', 'w 10 crater']),
  // The Sorrowtide Coast (Booty Bay and Stranglethorn's cape, once Azshara; west of Thornmaw since Steve 2026-12-17):
  // the sea along its south and west (Steve 2026-12-17), the landing on the south shore near the road east to Thornmaw,
  // as Booty Bay. Crabs and turtles on the beaches by the landing, the makrura at the jetty and the shark's maw, the
  // wreck on the south beach, satyrs in the northern rocks, pirates at their landing in the north-east, the naga
  // holding the drowned ruins, their shrine and the lighthouse up the west shore, giants wading the inlet.
  cove: plan([
    'searuins:naga@3 | lair@3 | sharkarch:makrurabrute@3 | rocks:satyr@2 | piratelanding:buccaneer@2',
    'nagashrine:waterelemental@3 | lighthouse:nagacaster@3 | palms | treasure:crab@1 | lookout~crab',
    'inlet:giant@3 | dunes~turtle | lagoon:turtle@1 | settle | dunes',
    'beach | jetty:makrura@2 | wreck:crab@1 | cape:turtle@0 | beach~crab',
  ], ['e 14 jungle'], ['s', 'w']),
  // Emberfern Crater (Un'Goro): a sunken bowl of ferns and steam, its settlement up on the north rim. Sailbacks and
  // small raptors round it, tar beasts and oozes in the pits to the west, pterrordax at the pylon, gorillas at the hot
  // springs, fire elementals at the fire plume in the middle, and the devilsaurs' nest and the silithids in the south.
  crater: plan([
    'brakes~velociraptor | tarpit:tarbeast@1 | settle | brakes:sailback@0 | crags~sailback',
    'tarflats | shrooms:tarooze@1 | brakes:velociraptor@0 | pylon:pterrordax@1 | steam:golemling@2',
    'hotsprings:gorilla@2 | steam | fireplume:golem@3 | wall~pterrordax | brakes:velociraptor@2',
    'tarflats | dinonest:trex@3 | lair@3 | crags:silithid@3 | wall:silithidreaver@3',
  ], ['e 9 desert']),
  // The Jadeblight Weald (Felwood): a sick green forest and jadefire pools. Imps and felhounds near the glade, rotten
  // furbolgs, satyrs at the tainted moonwell and bog beasts in the jadefire springs, the warlocks' shadow hold and their
  // voidwalkers, succubi in the rotwood, then the demons' gate, the infernal crater and the fel circle far to the north.
  felwood: plan([
    'demonportal:felguard@3 | infernalcrater:infernal@3 | lair@3 | felcircle:dreadlord@3 | stands',
    'rotwood:succubus@2 | shadowhold:pactwarlock@2 | pools | corruptwell:satyr@2 | twin:voidwalker@2',
    'aisles~imp | jadesprings:bogbeast@1 | pools | rotwood:satyrrogue@1 | stands:deadfurbolg@1',
    'twin:imp@0 | stands | settle | aisles:felhound@0 | rotwood~imp',
  ], ['s 16 moonwood', 'n 4 snow']),
  // The Ashen Steppes (the Burning Steppes): black ash and lava, its settlement in the south-west by the pass from the
  // Goldmeadows (as Morgan's Vigil by the road from Redridge). Cinder golems on the plain round it, black whelps at the
  // ember altar and the slag pit, the Embervein dwarves' forge and gate, orcs and ogres across the middle, and the black
  // dragonflight on its peak, its eggs and its crag at the far north-east end, as Blackrock Mountain across the steppes.
  peaks: plan([
    'dwarfgate:ironguard@2 | mount:ogre@3 | blackcrag:blackflamecaller@3 | lair@3 | dragon:blackdrakonid@3',
    'twin:orc@2 | forge:firebinder@2 | lavafield | spires:ogremage@3 | eggclutch:blackdrake@3',
    'slagpit:golem@1 | emberaltar:blackwhelp@1 | lavafield | flow~golemling | mount~golemling',
    'settle | spires:golemling@0 | flow~blackwhelp | ashpillar~golemling | twin',
  ], ['w 10 plains']),
  // The Blighted Marches (the Plaguelands): grey dead orchards, its settlement on the east side, a vigil at the edge.
  // Plagued beasts round it, grubs at the bone pit and plaguehounds in the woods, the Scourge's cauldron, plague camp
  // and ritual circle across the middle, the fallen gate, hero's tomb, spire and necropolis in the north, and the
  // Crimson Oath's bastion and the boss out west.
  plague: plan([
    'necropolis:cryptfiend@3 | scourgespire:abomination@3 | herotomb:minion@2 | towngate:gargoyle@2 | orchards~plagueboar',
    'lair@3 | ritual:skelmage@2 | fields | bonepit:grub@1 | settle',
    'crusade:crusader@3 | plaguecamp:zombie@2 | cauldron:ghoul@2 | twin:plaguehound@1 | fields:plagueboar@0',
    'orchards:plaguebear@1 | copses | rides | orchards~plaguehound | copses~plaguebear',
  ], ['s 18 hinterlands']),
  // Dun Khaldar (Winterspring, Dun Morogh): snowfields and frozen lakes, its settlement east of the middle. Bears at
  // the frozen lake, the leper gnomes' wreck and drill, the furbolgs' den by the south-west road from the Weald,
  // frostsabers, moonkin in the ruins, the yetis' crag, the chimaeras' ice spire and the ice trolls in the north,
  // the mountain gate and the boss out west.
  snow: plan([
    'stands:frostsaber@2 | icespire:chimaera@3 | yeticave:yeti@3 | snowruins:moonkin@2 | icetrolls:icetroll@3',
    'mountaingate:radguard@3 | gnomedrill:gnome@2 | crags~yeti | field | wood~bear',
    'lair@3 | gnomewreck:sparkwright@1 | field | settle | field~frostsaber',
    'snowden:furbolg@1 | copses~bear | frozenlake:bear@1 | wood | stands~frostsaber',
  ], ['s 15 felwood']),
};

/** Which way a side faces, as a step in cells. */
export const SIDE_STEP: Record<Side, [number, number]> = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] };
export const OPPOSITE: Record<Side, Side> = { n: 's', s: 'n', e: 'w', w: 'e' };

/** Where each zone sits on the world map (column west to east, row north to south): the Kalimdor-like zones west, the
 *  Eastern Kingdoms-like east, as WoW's (docs/zone-plans.md, The world grid); the in-game world map (src/ui/worldMap.ts)
 *  is drawn from it, a test checks every pass joins neighbours on it. */
export const WORLD_GRID: Partial<Record<ZoneKind, [number, number]>> = {
  snow: [-1, -4], felwood: [-1, -3], moonwood: [-1, -2], plague: [1, -2],
  forest: [-3, -1], canyons: [-2, -1], barrens: [-1, -1], haunted: [0, -1], hinterlands: [1, -1],
  crater: [-3, 0], desert: [-2, 0], swamp: [-1, 0], plains: [0, 0], peaks: [1, 0],
  cove: [-2, 1], jungle: [-1, 1], town: [0, 1],
};
