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
export interface ZonePlan { slots: PlanSlot[]; exits: PlanExit[] }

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
function plan(rows: string[], exits: string[]): ZonePlan {
  const slots = rows.flatMap(r => r.split('|').map(parseSlot));
  if (slots.length !== 20) throw new Error(`a plan needs 20 slots, not ${slots.length}`);
  return { slots, exits: exits.map(e => { const [side, slot, to] = e.split(' '); return { side: side as Side, slot: Number(slot), to: to as ZoneKind }; }) };
}

/** The zones' plans. Slots count 0–4 along the north row, 15–19 along the south; the settlement is always in the south
 *  row. Exits pair up: a zone's way west is its neighbour's way east, and so on. */
export const ZONE_PLANS: Partial<Record<DungeonKind, ZonePlan>> = {
  // The Goldmeadows (Elwynn, Westfall): sunny farmland. Boars in the orchard by the gate and wolves in the wood, golems
  // in the farm's fields beside the east road, outlaws at the mill up the north road to their hideout, murlocs round the
  // lake, kobolds in the north-east mine, the gnolls' hollow and the village they burnt across the north-west.
  plains: plan([
    'gnollcamp:gnoll@3=Gnoll Hollow | burntvillage:gnoll@3 | lair@3=Redmask Hideout | koboldcamp:kobold@2 | magetower~wolf',
    'lakekeep:murloc@2=The Crystal Mere | woods~boar=Greenhill | mill:woodbandit@2 | windmill=Windmill Rise | minehead:kobold@2=Stonedeep Mine',
    'wood~wolf=Westbrook | grass~boar=The Long Meadow | grass=The Crossroads | farmstead:harvestgolem@1=Hollin\'s Farm | copses=Eastfield',
    'woods:wolf@1=Wolfholt Wood | orchard:boar@0 | settle | abbey~boar=Abbey Fields | grass~wolf=Southdowns',
  ], ['w 10 haunted', 'e 14 barrens', 's 16 town']),
  // The Sunparched Reach (the Barrens): huge flat golden savanna and a trade road across it. Hyenas and striders by the
  // road, lions at the waterhole and thunder lizards at the great bones out wide, raptors and harpies further, centaurs
  // holding the oasis and their camps and quillboars in their bramble den far to the north.
  barrens: plan([
    'centaurcamp:centaur@3 | flats~kodo | lair@3 | barrow:centaur@3 | brambleden:quilboar@3',
    'raptornest:raptor@2 | bluffs:harpy@2 | oasis:centaur@2 | scrub~lioness | caravan:hyena@2',
    'flats=The Long Road | beastbones:thunderlizard@1 | flats~strider | waterhole:lion@1 | scrub~kodo',
    'scrub:hyena@0 | watchpost~strider | settle | flats:strider@0 | bluffs',
  ], ['w 10 plains', 'n 1 moonwood', 's 19 canyons']),
  // Duskpine Forest (Silverpine, Duskwood): dark pines under fog. Worgs at the forest's edge, the Deathless at their
  // chapel, the dead walking at the farm, spiders and banshees deeper in, worgen in their keep and the risen dead in the
  // graveyard and spire at the far end.
  haunted: plan([
    'graveyard:minion@3 | darkspire:skelmage@3 | lair@3 | darkkeep:worgen@3 | deadwood~worg',
    'misty~bat | wraithstones:banshee@2 | hollowroad | barn:zombie@2 | spidernest:spider@2',
    'deadwood~worg | chapel:gravewarden@1 | hollowroad | witchhut:bat@2 | misty',
    'misty~bat | deadwood:worg@0 | settle | misty~bat | deadwood~spider',
  ], ['w 5 swamp', 'e 14 plains', 's 15 jungle']),
  // The Skyspire Canyons (Stonetalon, Thousand Needles, Desolace): red mesas and spires. Harpies near the landing and
  // wolves in their den, wind serpents and the tauren's totem ground among the spires, centaurs on the grey Desolace
  // flats, troggs and earth elementals in the far crags, the harpies' great roost beside their matriarch.
  canyons: plan([
    'roost:harpy@3 | crystals:rockelemental@3 | twinmesa | lair@3 | digsite:trogg@3',
    'bigmesa~canyonwolf | greattotem:tauren@2 | spires:windserpent@2 | kodograve:centaur@2 | ridge~kodo',
    'flats | wolfden:canyonwolf@1 | gorge | greatlift:kodo@1 | spires',
    'racetrack~kodo | flats:harpy@0 | settle | twinmesa | spires',
  ], ['n 2 barrens', 'e 14 forest', 's 19 desert']),
  // Mistvale (Ashenvale, Darkshore): a violet night forest. Stags by the landing, the night elves at their moonwell
  // and tower, owls in the glades, furbolgs in their den and an orc logging camp beyond, dryads at the moon tree, moonkin
  // at the great glaive, spirits in the Highborne ruins and spiders in their web nest far to the north.
  moonwood: plan([
    'starfallruins:apparition@3 | glaive:moonkin@3 | lair@3 | groves | webnest:spiderlurker@3',
    'elder:orc@2=Warsong Lumber Camp | furbolgden:furbolg@2 | aisles | moontree:dryad@2 | glades~owl',
    'glades~stag | sentineltower:nightelf@1 | groves | glades:owl@1 | aisles',
    'glades:stag@0 | groves | settle | moonwell:nightelfdruid@0 | aisles~stag',
  ], ['s 16 barrens', 'n 3 felwood', 'e 14 cove']),
  // Thornmaw Jungle (Stranglethorn): thick jungle and troll ruins on the hills. Tigers and raptors in the brush near the
  // clearing, panthers round the hunters' camp, gorillas and basilisks further in, goblins at their logging camp and
  // pirates on the river shore, the trolls holding their temples, arena and ziggurat at the far end.
  jungle: plan([
    'ziggurat:troll@3 | thickets | lair@3 | arena:trollaxe@3 | wall~panther',
    'idolhead:trollhexer@2 | glades:gorilla@2 | runs | loggingcamp:goblin@2 | thickets:basilisk@2',
    'wall~tiger | runs:raptor@1 | glades | huntcamp:panther@1 | round:buccaneer@1=Smugglers\' Shore',
    'thickets:tiger@0 | glades~raptor | settle | runs~gorilla | wall',
  ], ['n 1 haunted']),
  // The Weeping Fen (Swamp of Sorrows, Wetlands, Dustwallow): dark channels and reed beds. Crocolisks and fen creepers
  // in the shallows by the landing, snakes at the stilt village and raptors round the burnt inn, murlocs at the sunken
  // temple, oozes in their pit, the orcs' war camp, serpents in the great mangrove and the red dragons at the far end.
  swamp: plan([
    'dragoncave:whelp@3 | channels | lair@3 | islands:drake@3 | mangrove:serpent@3',
    'drowned~snake | warcamp:orc@2 | mere | sunken:murloc@2 | oozepit:ooze@2',
    'mere~crocolisk | stilthut:snake@1 | channels | burntinn:raptor@1 | islands',
    'mere:crocolisk@0 | channels~fencreeper | settle | drowned:fencreeper@0 | mere',
  ], ['w 5 peaks', 'n 1 hinterlands', 'e 14 haunted']),
  // The Highwold (Hinterlands, Arathi): green rolling highlands. Silvermanes on the moor and owlbeasts at the highland
  // keep, the gryphons' aerie on its crag, raptors and oozes in the vales, the Syndicate at the violet dome, ogres in the
  // crags and the forest trolls' terraces and village up in the north.
  hinterlands: plan([
    'fells | trollcamp:foresttroll@3 | lair@3 | trollterrace:foresttrollhexer@3 | crags:ogre@3',
    'violetdome:footpad@2 | moor:raptor@2 | aerie:gryphon@2 | pinewoods~owlbeast | ridges:jadeooze@2',
    'pinewoods~silvermane | stonecircle~silvermane | fells | highkeep:owlbeast@1 | gorge',
    'moor~gryphon | fells:silvermane@0 | settle | pinewoods | crags~owlbeast',
  ], ['n 0 plague', 's 18 swamp']),
  // The Highbough Wilds (Feralas): giant trees and deep green woods. Wolves near the gate, gnolls and hippogryphs in the
  // glades, faerie dragons and treants at the dream gate, ogres in their camp and the fallen citadel, yetis and gorillas
  // in the deep woods by the old ruins.
  forest: plan([
    'colossi:hippogryph@3 | deep:yeti@3 | lair@3 | greatruin:ogre@3 | deep:gorilla@3',
    'dreamgate:treant@2 | glades:faerie@2 | meadow | ogrecamp:ogremage@2 | twin~wolf',
    'rides~wolf | tower:gnoll@2=Woodpaw Hill | glades | stones:hippogryph@1 | meadow',
    'twin~faerie | meadow:wolf@0 | settle | glades~wolf | round',
  ], ['w 10 canyons']),
  // The Sunscorch Expanse (Tanaris, Silithus): open dunes and a caravan trail. Scorpids and vultures by the gate, hyenas
  // and bandits in their bluff, sand trolls at their ruins and altar, ogres at the buried colossus, air elementals at the
  // hourglass, rocs on the pinnacles, and the silithid hives and their scarab gate far out to the north.
  desert: plan([
    'hive:silithid@3 | dunes | lair@3 | scarabgate:silithidreaver@3 | pinnacles:roc@3',
    'statue:ogre@2 | ruins:sandtroll@2 | dunes | trollaltar:sandtrollhexer@2 | hourglass:airelemental@2',
    'dunes~vulture | outcrops:hyena@1 | dunes | banditcamp:bandit@1 | escarp~scorpid',
    'twilightcamp~scorpid | dunes:scorpid@0 | settle | outcrops:vulture@0 | dunes~hyena',
  ], ['n 1 canyons', 'w 10 crater']),
  // The Sorrowtide Coast (Azshara, pirate coasts): grey cliffs over the sea along the north. Crabs and turtles on the
  // beaches by the landing, satyrs in the rocks, pirates at their landing and wreck, makrura at the shark's maw and the
  // jetty, the naga holding the lighthouse, their shrine and the drowned ruins, giants wading the inlet.
  cove: plan([
    'searuins:naga@3 | nagashrine:waterelemental@3 | inlet:giant@3 | wreck:crab@2 | jetty:makrura@2',
    'sharkarch:makrurabrute@2 | lair@3 | rocks:satyr@2 | lighthouse:nagacaster@2 | piratelanding:buccaneer@2',
    'palms | treasure:crab@1 | lagoon:turtle@1 | lookout~crab | dunes~turtle',
    'dunes~crab | palms:turtle@0 | settle | rocks:crab@0 | palms',
  ], ['w 10 moonwood']),
  // Emberfern Crater (Un'Goro): a sunken bowl of ferns and steam. Sailbacks and small raptors on the rim by the landing,
  // gorillas at the hot springs, tar oozes and tar beasts in the pits, pterrordax at the pylon, fire elementals at the
  // fire plume, silithids in the crater wall and the devilsaurs at their nesting ground at the bottom of the bowl.
  crater: plan([
    'dinonest:trex@3 | crags:silithid@3 | lair@3 | fireplume:golem@3 | wall:silithidreaver@3',
    'pylon:pterrordax@2 | brakes:velociraptor@2 | tarflats | tarpit:tarbeast@2 | steam:golemling@2',
    'brakes~velociraptor | hotsprings:gorilla@1 | steam | shrooms:tarooze@1 | tarflats',
    'brakes:sailback@0 | wall~pterrordax | settle | brakes:velociraptor@0 | crags~sailback',
  ], ['e 14 desert']),
  // The Jadeblight Weald (Felwood): a sick green forest and jadefire pools. Imps and felhounds near the glade, rotten
  // furbolgs, satyrs at the tainted moonwell and bog beasts in the jadefire springs, the warlocks' shadow hold and their
  // voidwalkers, succubi in the rotwood, then the demons' gate, the infernal crater and the fel circle far to the north.
  felwood: plan([
    'demonportal:felguard@3 | infernalcrater:infernal@3 | lair@3 | felcircle:dreadlord@3 | stands',
    'rotwood:succubus@2 | shadowhold:pactwarlock@2 | pools | corruptwell:satyr@2 | twin:voidwalker@2',
    'aisles~imp | jadesprings:bogbeast@1 | pools | rotwood:satyrrogue@1 | stands:deadfurbolg@1',
    'twin:imp@0 | stands | settle | aisles:felhound@0 | rotwood~imp',
  ], ['s 16 moonwood', 'n 4 snow']),
  // The Ashen Steppes (the Burning Steppes): black ash and lava. Cinder golems on the plain round the landing, black
  // whelps at the ember altar, the Embervein dwarves at their forge, slag pit and gate, orcs and ogres in the crags, and
  // the black dragonflight on its peak, its eggs and its bones far to the north.
  peaks: plan([
    'dragon:blackdrakonid@3 | eggclutch:blackdrake@3 | lair@3 | blackcrag:blackflamecaller@3 | mount:ogre@3',
    'dwarfgate:ironguard@2 | twin:orc@2 | lavafield | forge:firebinder@2 | spires:ogremage@2',
    'flow~golemling | slagpit:golem@1 | lavafield | emberaltar:blackwhelp@1 | twin',
    'spires:golemling@0 | flow~blackwhelp | settle | ashpillar~golemling | mount~golemling',
  ], ['e 14 swamp']),
  // The Blighted Marches (the Plaguelands): grey dead orchards. Plagued beasts in the fields round the vigil, grubs at
  // the bone pit and plaguehounds in the woods, the Scourge's plague camp, cauldron, ritual circle and hero's tomb, then
  // the Crimson Oath's bastion, the ziggurat, the necropolis and the fallen gate in the far north.
  plague: plan([
    'necropolis:cryptfiend@3 | scourgespire:abomination@3 | lair@3 | crusade:crusader@3 | towngate:gargoyle@3',
    'ritual:skelmage@2 | plaguecamp:zombie@2 | fields | cauldron:ghoul@2 | herotomb:minion@2',
    'orchards~plagueboar | bonepit:grub@1 | copses | twin:plaguehound@1 | orchards:plaguebear@1',
    'fields:plagueboar@0 | orchards~plaguehound | settle | rides | copses~plaguebear',
  ], ['s 18 hinterlands']),
  // Dun Khaldar (Winterspring, Dun Morogh): snowfields and frozen lakes. Bears and frostsabers by the landing, the
  // leper gnomes in their wreck and drill, bears at the frozen lake, the furbolgs' den, moonkin in the ruins, then the
  // ice trolls' hollow, the chimaeras' ice spire, the yetis' crag and the mountain gate far to the north.
  snow: plan([
    'icetrolls:icetroll@3 | icespire:chimaera@3 | lair@3 | yeticave:yeti@3 | mountaingate:radguard@3',
    'snowruins:moonkin@2 | snowden:furbolg@2 | field | gnomedrill:gnome@2 | crags~yeti',
    'wood~bear | frozenlake:bear@1 | field | gnomewreck:sparkwright@1 | stands~frostsaber',
    'copses~bear | stands:frostsaber@0 | settle | wood | field~frostsaber',
  ], ['s 18 felwood']),
};

/** Which way a side faces, as a step in cells. */
export const SIDE_STEP: Record<Side, [number, number]> = { n: [0, -1], s: [0, 1], e: [1, 0], w: [-1, 0] };
export const OPPOSITE: Record<Side, Side> = { n: 's', s: 'n', e: 'w', w: 'e' };
