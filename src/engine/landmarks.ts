// The wild zones' landmarks, as the Highbough Wilds has its mill, tower, farmstead and stones: one or two great set pieces in each
// zone (the bones of a dragon on the peaks, a wreck on the cove's sand, a ruined chapel in the haunted woods...), each
// standing behind one of the zone's camps (that camp's mobs guarding it), dressed round with its own clutter. The
// models are built in headless Blender (scripts/blender/lm_*.py) as `lm_*` scenery.
import { rand } from './rng';
import { TOWN_SCALE } from './town';
import type { EnemyType } from './tuning';
import type { Vec } from './types';
import type { CampDef, Cave, DungeonKind, Prop } from './world';

export type MarkKind = 'dragon' | 'forge' | 'emberaltar' | 'wreck' | 'nagashrine' | 'lookout' | 'chapel' | 'plaguecamp' | 'witchhut' | 'moonwell' | 'furbolgden' | 'webnest'
  | 'centaurcamp' | 'beastbones' | 'waterhole' | 'wolfden' | 'minehead' | 'shrooms' | 'spidernest' | 'mausoleum' | 'bonepit' | 'ritual' | 'sunken' | 'warcamp' | 'stilthut'
  | 'gnomewreck' | 'snowden' | 'yeticave' | 'ziggurat' | 'dinonest' | 'statue' | 'banditcamp' | 'trollaltar' | 'roost' | 'greattotem' | 'brambleden' | 'graveyard'
  | 'eggclutch' | 'dwarfgate' | 'jetty' | 'treasure' | 'barn' | 'wraithstones' | 'felcircle' | 'sentineltower' | 'caravan' | 'barrow' | 'crystals' | 'koboldcamp'
  | 'mangrove' | 'oozepit' | 'icespire' | 'gnomedrill' | 'idolhead' | 'tarpit' | 'oasis' | 'ruins' | 'raptornest'
  | 'hive' | 'twilightcamp' | 'highkeep' | 'stonecircle' | 'trollterrace' | 'kodograve' | 'farmstead' | 'fireplume' | 'pylon' | 'aerie' | 'trollcamp'
  | 'demonportal' | 'corruptwell' | 'infernalcrater' | 'jadesprings'
  | 'windmill' | 'burntvillage' | 'gnollcamp' | 'lakekeep' | 'orchard' | 'abbey' | 'magetower' | 'greatruin' | 'ogrecamp' | 'colossi' | 'dreamgate'
  | 'scourgespire' | 'cauldron' | 'towngate' | 'herotomb' | 'necropolis' | 'arena' | 'huntcamp' | 'darkkeep' | 'darkspire' | 'starfallruins' | 'glaive'
  | 'moontree' | 'scarabgate' | 'hourglass' | 'watchpost' | 'hotsprings' | 'burntinn' | 'dragoncave' | 'mountaingate' | 'snowruins' | 'frozenlake'
  | 'slagpit' | 'blackcrag' | 'ashpillar' | 'searuins' | 'lighthouse' | 'sharkarch' | 'shadowhold' | 'violetdome' | 'loggingcamp' | 'digsite'
  | 'greatlift' | 'racetrack' // (the WoW zone census's, 2026-12-16)
  | 'icetrolls' | 'crusade' | 'piratelanding' // (the census's, built with their people, 2026-12-16)
  | 'mill' | 'tower' | 'stones'; // (The Highbough Wilds')
export interface Mark { kind: MarkKind; x: number; z: number; r: number; rot: number }

/** Each zone's landmarks, in the order they're placed (each once). Every wild zone has at least three (Steve's rule, for
 *  new zones too: landmarks.test.ts). */
export const ZONE_MARKS: Partial<Record<DungeonKind, MarkKind[]>> = {
  forest: ['tower', 'stones', 'greatruin', 'ogrecamp', 'colossi', 'dreamgate'], // (its lumber mill went to the starting zone with the Redmask outlaws, 2026-12-15; the widows' nest from the cave, 2026-12-16, its mine and kobold camp on to the starting zone)
  peaks: ['dragon', 'forge', 'emberaltar', 'dwarfgate', 'eggclutch', 'slagpit', 'blackcrag', 'ashpillar'], cove: ['wreck', 'nagashrine', 'lookout', 'jetty', 'treasure', 'searuins', 'lighthouse', 'sharkarch', 'piratelanding'], haunted: ['chapel', 'witchhut', 'graveyard', 'wraithstones', 'barn', 'darkkeep', 'darkspire', 'spidernest'], plague: ['plaguecamp', 'bonepit', 'ritual', 'scourgespire', 'cauldron', 'towngate', 'herotomb', 'necropolis', 'crusade'], // (the graveyard's, with its dead, since the crypt was folded in: Steve, 2026-12-14)
  hinterlands: ['aerie', 'highkeep', 'stonecircle', 'trollterrace', 'trollcamp', 'violetdome'], // (the Hinterlands': the plains' highland three moved here, 2026-12-16)
  moonwood: ['moonwell', 'furbolgden', 'webnest', 'sentineltower', 'starfallruins', 'glaive', 'moontree'], felwood: ['felcircle', 'demonportal', 'corruptwell', 'infernalcrater', 'jadesprings', 'shadowhold'], // (the fel circle moved to the Jadeblight Weald with its satyrs, 2026-12-16)
  plains: ['farmstead', 'mill', 'minehead', 'koboldcamp', 'windmill', 'burntvillage', 'gnollcamp', 'lakekeep', 'orchard', 'abbey', 'magetower'], barrens: ['oasis', 'centaurcamp', 'beastbones', 'waterhole', 'caravan', 'barrow', 'brambleden', 'raptornest', 'watchpost'], cave: ['minehead', 'shrooms', 'spidernest', 'crystals', 'koboldcamp'],
  crypt: ['mausoleum', 'bonepit', 'ritual'], swamp: ['sunken', 'warcamp', 'stilthut', 'mangrove', 'oozepit', 'burntinn', 'dragoncave'], snow: ['gnomewreck', 'snowden', 'yeticave', 'gnomedrill', 'icespire', 'mountaingate', 'snowruins', 'frozenlake', 'icetrolls'],
  jungle: ['ziggurat', 'loggingcamp', 'idolhead', 'arena', 'huntcamp'], crater: ['fireplume', 'tarpit', 'dinonest', 'pylon', 'hotsprings', 'shrooms'], // (the tar pits and the great nest went with the dinosaurs to the crater, 2026-12-16)
  desert: ['statue', 'banditcamp', 'trollaltar', 'ruins', 'hive', 'twilightcamp', 'scarabgate', 'hourglass'], canyons: ['roost', 'greattotem', 'wolfden', 'kodograve', 'crystals', 'digsite', 'greatlift', 'racetrack'],
  // (The landmark fit review, 2026-12-17 (Steve: "a review of other landmarks that need repositioning or swapping"): the
  // Highbough's farmstead went with its orcs, the canyons' logging camp to the jungle with the goblin crews in the Jungle Huts'
  // place, the canyons' oil derrick went, the Fen's wasp hive and Dun Khaldar's longhouse gave way to an orc war camp and a furbolg den.)
  // (The WoW zone census, 2026-12-16: every named place outside a dungeon in Classic's outdoor zones, each zone's best-known
  // sights given a set piece of our own design: scripts/blender/lm_census*.py. Steve: "all 22, polish too", then "ensure all
  // WoW landmarks outside of dungeons are considered".)
};
/** Each landmark's name, as it comes up when you find it (discovery XP, DISCOVER in tuning.ts). */
export const MARK_NAMES: Record<MarkKind, string> = {
  mill: 'The Lumber Mill', tower: 'The Old Tower', stones: 'The Standing Stones',
  dragon: "The Dragon's Bones", forge: 'The Embervein Forge', emberaltar: 'The Ember Altar', dwarfgate: 'The Dwarven Gate', eggclutch: 'The Egg Clutch',
  wreck: 'The Shipwreck', nagashrine: 'The Naga Shrine', lookout: "The Smugglers' Lookout", jetty: 'The Old Jetty', treasure: 'The Buried Hoard',
  chapel: 'The Ruined Chapel', plaguecamp: 'The Plague Camp', witchhut: "The Witch's Hut", graveyard: 'The Graveyard', bonepit: 'The Bone Pit', ritual: 'The Ritual Circle', wraithstones: 'The Wraith Stones', barn: 'The Abandoned Barn',
  moonwell: 'The Moonwell', furbolgden: 'The Furbolg Den', webnest: 'The Web Nest', sentineltower: "The Sentinels' Tower",
  felcircle: 'The Fel Circle', demonportal: 'The Demon Gate', corruptwell: 'The Tainted Moonwell', infernalcrater: 'The Infernal Crater', jadesprings: 'The Jadefire Springs',
  farmstead: 'The Farmstead', centaurcamp: 'The Centaur Camp', beastbones: 'The Great Bones', waterhole: 'The Waterhole', barrow: 'The Barrow', caravan: 'The Wrecked Caravan', highkeep: 'The Highland Keep', stonecircle: 'The Stone Circle', trollterrace: 'The Troll Terraces', aerie: 'The Aerie', trollcamp: 'The Troll Village',
  minehead: 'The Mine Head', shrooms: 'The Glowcap Grotto', spidernest: "The Widows' Nest", crystals: 'The Crystal Field', koboldcamp: 'The Kobold Camp',
  mausoleum: 'The Mausoleum',
  sunken: 'The Sunken Temple', warcamp: 'The Orc War Camp', stilthut: 'The Stilt Huts', mangrove: 'The Great Mangrove', oozepit: 'The Ooze Pit',
  gnomewreck: 'The Gnomish Wreck', snowden: 'The Frostfur Den', yeticave: 'The Yeti Cave', gnomedrill: 'The Gnomish Drill', icespire: 'The Ice Spire',
  fireplume: 'The Fire Plume', pylon: 'The Crystal Pylon',
  ziggurat: 'The Troll Ziggurat', dinonest: 'The Great Nest', idolhead: 'The Idol Head', tarpit: 'The Tar Pits',
  statue: 'The Fallen Statue', banditcamp: 'The Bandit Camp', trollaltar: 'The Troll Altar', ruins: 'The Sand-Swept Ruins', oasis: 'The Oasis', hive: 'The Hive', twilightcamp: 'The Twilight Camp',
  windmill: 'The Old Windmill', burntvillage: 'The Burnt Village', gnollcamp: 'The Gnoll Camp', lakekeep: 'The Lakeside Keep', orchard: 'The Old Orchard', abbey: 'The Abbey', magetower: "The Mage's Tower",
  greatruin: 'The Fallen Citadel', ogrecamp: 'The Ogre Camp', colossi: 'The Twin Colossi', dreamgate: 'The Dream Gate',
  scourgespire: 'The Scourge Ziggurat', cauldron: 'The Plague Cauldron', towngate: 'The Fallen Gate', herotomb: "The Hero's Tomb", necropolis: 'The Necropolis',
  arena: 'The Blood Arena', huntcamp: "The Hunters' Camp", darkkeep: 'The Dark Keep', darkspire: 'The Dark Spire',
  starfallruins: 'The Starfallen Ruins', glaive: 'The Great Glaive', moontree: 'The Moon Tree', scarabgate: 'The Scarab Gate', hourglass: 'The Hourglass Cave',
  watchpost: 'The Watch Post', hotsprings: 'The Hot Springs', burntinn: 'The Burnt Inn', dragoncave: "The Dragon's Cave",
  mountaingate: 'The Mountain Gate', snowruins: 'The Snowbound Ruins', frozenlake: 'The Frozen Lake', icetrolls: 'Icetusk Hollow', crusade: 'The Crimson Bastion', piratelanding: 'Redwake Landing', slagpit: 'The Slag Pit', blackcrag: 'The Black Crag', ashpillar: 'The Ash Pillar',
  searuins: 'The Drowned Ruins', lighthouse: 'The Lighthouse', sharkarch: "The Shark's Maw", shadowhold: 'The Shadow Hold', violetdome: 'The Violet Dome',
  loggingcamp: 'The Logging Camp', digsite: 'The Dig Site', greatlift: 'The Great Lift', racetrack: 'The Salt Flats Track',
  roost: 'The Harpy Roost', greattotem: 'The Great Totem', brambleden: 'The Bramble Den', wolfden: 'The Wolf Den', raptornest: 'The Raptor Nest', kodograve: 'The Kodo Graveyard',
};
/** Each landmark's ground (m: kept clear of the zone's own scenery), how far behind its camp it stands, and the mobs
 *  whose camp it would rather stand behind (any camp will do if none of theirs has room). */
const MARK: Record<MarkKind, { r: number; back: number; mobs: EnemyType[]; wet?: boolean; alt?: boolean }> = {
  // The Highbough Wilds': the mill the Redmask outlaws have taken, the abandoned tower with an ogre's camp in its ruins (goblins
  // serving him), the ruined farmstead's squatters (goblins, then an orc warband), and the stones where wolves den.
  mill: { r: 13, back: 7, mobs: ['woodbandit', 'banditmage', 'footpad', 'shadowmage'] },
  tower: { r: 11, back: 6.5, mobs: ['ogre', 'ogremage'] },
  stones: { r: 11, back: 0, mobs: ['wolf'] },
  dragon: { r: 13, back: 10, mobs: ['drake', 'drakonid', 'drakonidcaster', 'whelp', 'blackwhelp', 'blackdrake', 'blackdrakonid', 'blackflamecaller'] },
  forge: { r: 8, back: 6.5, mobs: ['ironguard', 'firebinder'] },
  wreck: { r: 12, back: 9, mobs: ['buccaneer', 'magus', 'crab'] }, // (the Redwake's since the old pirates went, 2026-12-17)
  chapel: { r: 11, back: 8.5, mobs: ['gravewarden', 'plaguebrewer', 'deathstalker'] }, // (the Deathless keep it since the ghosts went, 2026-12-17)
  plaguecamp: { r: 9, back: 5, mobs: ['necromancer', 'zombie', 'ghoul'] }, // (the Plaguelands': the Cult of the Damned's, its dead about it)
  moonwell: { r: 9, back: 6.5, mobs: ['nightelfdruid', 'nightelf'] },
  centaurcamp: { r: 10, back: 4, mobs: ['centaur', 'centaurcaster', 'centaurbrute'] },
  minehead: { r: 9, back: 6.5, mobs: ['kobold', 'rockcaller', 'goblin'] },
  mausoleum: { r: 9, back: 7, mobs: ['skelmage', 'brute', 'minion', 'archer'] },
  graveyard: { r: 14, back: 10, mobs: ['zombie', 'minion', 'archer', 'skelmage', 'brute', 'ghoul'] },
  sunken: { r: 10, back: 7, mobs: ['murloc', 'tideseer', 'mirefin'], wet: true }, // (half sunk: in the shallows will do)
  gnomewreck: { r: 9, back: 6.5, mobs: ['gnome', 'radguard', 'sparkwright'] },
  ziggurat: { r: 12, back: 9, mobs: ['troll', 'trollaxe', 'trollhexer'] },
  emberaltar: { r: 8, back: 6, mobs: ['golem', 'golemling'] },
  nagashrine: { r: 8, back: 6, mobs: ['naga', 'nagacaster', 'tentacle'], wet: true },
  lookout: { r: 7, back: 5.5, mobs: ['buccaneer', 'magus'] },
  witchhut: { r: 7, back: 5.5, mobs: ['banshee', 'plaguebrewer'] }, // (the banshees haunt it since the witches went, 2026-12-17)
  furbolgden: { r: 8, back: 6.5, mobs: ['furbolg', 'furbolgshaman', 'deadfurbolg'] },
  webnest: { r: 7, back: 5.5, mobs: ['spiderlurker'] },
  beastbones: { r: 9, back: 6.5, mobs: ['kodo', 'thunderlizard', 'strider'] },
  waterhole: { r: 9, back: 6.5, mobs: ['strider', 'kodo', 'lion', 'lioness', 'hyena'] },
  wolfden: { r: 8, back: 6.5, mobs: ['wolf', 'canyonwolf'] }, // (the red canyons': in their red stone)
  shrooms: { r: 8, back: 6, mobs: ['mushnub', 'mushbrute', 'tarooze'] }, // (the crater's fungal rock since 2026-12-16)
  spidernest: { r: 7, back: 5.5, mobs: ['spider'] },
  bonepit: { r: 7, back: 5.5, mobs: ['ghoul'] },
  ritual: { r: 8, back: 6, mobs: ['skelmage', 'minion', 'brute'] },
  warcamp: { r: 10, back: 7, mobs: ['orc', 'orccaster', 'whelp', 'drake'] }, // (the Wetlands' Dragonmaw: the orcs and the red whelps they keep, 2026-12-17)
  stilthut: { r: 7, back: 5.5, mobs: ['murloc', 'tideseer', 'frog', 'snake'], wet: true },
  snowden: { r: 9, back: 7, mobs: ['furbolg', 'furbolgshaman'] }, // (Winterspring's Winterfall furbolgs, 2026-12-17)
  yeticave: { r: 8, back: 6.5, mobs: ['yeti'] },
  dinonest: { r: 7, back: 5.5, mobs: ['velociraptor', 'trex', 'pterrordax'] },
  fireplume: { r: 12.5, back: 11, mobs: ['golem', 'golemling'] }, // (the crater's volcano: its fire elementals' ground)
  pylon: { r: 7.5, back: 6, mobs: ['pterrordax', 'velociraptor', 'trex'] },
  statue: { r: 10, back: 7.5, mobs: ['ogre', 'ogremage'] }, // (Tanaris's Dunemaul ogres camp by it, 2026-12-17)
  banditcamp: { r: 9, back: 4, mobs: ['bandit'] },
  trollaltar: { r: 8, back: 6, mobs: ['sandtroll', 'sandtrollhexer'] },
  roost: { r: 8, back: 6, mobs: ['harpy', 'harpycaster'] },
  greattotem: { r: 8, back: 4.5, mobs: ['tauren', 'taurencaster'] },
  brambleden: { r: 8, back: 6.5, mobs: ['quilboar', 'earthcaller'] },
  eggclutch: { r: 7, back: 5.5, mobs: ['whelp', 'drake', 'blackwhelp', 'blackdrake'] },
  dwarfgate: { r: 9, back: 7, mobs: ['ironguard', 'firebinder'] },
  jetty: { r: 8, back: 6, mobs: ['crab', 'corsair', 'gunner'], wet: true },
  treasure: { r: 7, back: 5.5, mobs: ['buccaneer', 'crab'] },
  barn: { r: 9, back: 7, mobs: ['worgen', 'worg'] }, // (Duskwood's: the worgen's)
  wraithstones: { r: 7.5, back: 6, mobs: ['banshee', 'bat', 'nightwing'] },
  felcircle: { r: 8, back: 6, mobs: ['dreadlord', 'infernal', 'voidwalker', 'felguard', 'succubus', 'satyr', 'satyrcaster', 'satyrrogue', 'felhound', 'pactwarlock', 'pactenforcer', 'imp'] },
  sentineltower: { r: 7, back: 5.5, mobs: ['nightelf', 'nightelfdruid'] },
  caravan: { r: 8, back: 6, mobs: ['centaur', 'centaurcaster', 'centaurbrute'] },
  barrow: { r: 9.5, back: 7, mobs: ['centaurcaster', 'centaur', 'centaurbrute'] },
  crystals: { r: 7, back: 5.5, mobs: ['troggcaster', 'trogg', 'rockelemental'] }, // (the red canyons' since the cave went: the troggs' crystal field)
  koboldcamp: { r: 7, back: 5.5, mobs: ['kobold'] },
  mangrove: { r: 7, back: 5.5, mobs: ['crocolisk', 'serpent', 'snake', 'frog'], wet: true },
  oozepit: { r: 7, back: 5.5, mobs: ['crocolisk', 'ooze', 'tarooze', 'jadeooze'], wet: true },
  icespire: { r: 7, back: 5.5, mobs: ['frostsaber', 'chimaera'] }, // (Winterspring's Frostsaber Rock, 2026-12-17)
  gnomedrill: { r: 7, back: 5.5, mobs: ['gnome', 'radguard', 'sparkwright'] },
  idolhead: { r: 7, back: 5.5, mobs: ['troll', 'trollaxe', 'trollhexer'] },
  tarpit: { r: 7, back: 5.5, mobs: ['tarbeast', 'tarooze', 'fencreeper'] },
  oasis: { r: 7.5, back: 6, mobs: ['centaur', 'centaurcaster', 'centaurbrute'] }, // (the Barrens' centaur oasis, moved from the desert, 2026-12-15)
  ruins: { r: 9, back: 6.5, mobs: ['sandtroll', 'sandtrollhexer'] },
  raptornest: { r: 7.5, back: 6, mobs: ['raptor'] },
  hive: { r: 9, back: 7, mobs: ['silithid', 'silithidwasp', 'silithidreaver'] }, // (Silithus's hive: the Sandhive's silithids keep it)
  twilightcamp: { r: 8, back: 5, mobs: ['bandit'] },
  highkeep: { r: 10, back: 7.5, mobs: ['silvermane', 'owlbeast'] }, // (the Hinterlands' ruined keep, Quel'Danil's or Stromgarde's)
  stonecircle: { r: 8, back: 6, mobs: ['gryphon', 'silvermane'] }, // (the gryphons' and the silvermanes' standing stones)
  trollterrace: { r: 9, back: 7, mobs: ['foresttroll', 'foresttrollaxe', 'foresttrollhexer'] }, // (Jintha'Alor's and Shadra'Alor's)
  aerie: { r: 10, back: 7, mobs: ['gryphon'] }, // (Aerie Peak's: the gryphons' nests at the foot of a great crag)
  trollcamp: { r: 9, back: 6.5, mobs: ['foresttroll', 'foresttrollaxe', 'foresttrollhexer'] }, // (a forest troll village, as the Hinterlands' Vilebranch and Witherbark camps)
  farmstead: { r: 9, back: 7, mobs: ['harvestgolem', 'harvestwatcher'] }, // (Westfall's: the harvest golems' farm, Steve 2026-12-15)
  demonportal: { r: 9, back: 7, mobs: ['dreadlord', 'felguard', 'imp', 'pactwarlock', 'pactenforcer'] }, // (the Legion's way in: its lords and the warlocks who opened it)
  corruptwell: { r: 8.5, back: 6.5, mobs: ['satyrcaster', 'satyr', 'satyrrogue', 'bogbeast'] }, // (a moonwell the satyrs fouled)
  infernalcrater: { r: 9, back: 6.5, mobs: ['infernal', 'felhound'] },
  jadesprings: { r: 8, back: 6, mobs: ['bogbeast', 'felhound', 'succubus'] },
  kodograve: { r: 9, back: 7, mobs: ['kodo', 'raptor', 'canyonwolf'], alt: true }, // (the canyons' Desolace)
  // The WoW zone census's (2026-12-16), each after the Classic place named beside it:
  windmill: { r: 9, back: 7, mobs: ['harvestgolem', 'harvestwatcher'] }, // (Westfall's mills)
  burntvillage: { r: 12, back: 8, mobs: ['woodbandit', 'banditmage', 'footpad', 'shadowmage'] }, // (Moonbrook)
  gnollcamp: { r: 9, back: 5, mobs: ['gnoll', 'gnollmystic', 'gnollbrute'] }, // (the Riverpaw's, Redridge's)
  lakekeep: { r: 10, back: 7, mobs: ['gnoll', 'gnollbrute', 'gnollmystic'] }, // (Lakeshire and Stonewatch, Redridge folded in)
  orchard: { r: 11, back: 7, mobs: ['boar'] }, // (Elwynn's vineyards, Westfall's orchards: the boars among the windfalls; in the Old Dam's place, Steve 2026-12-17)
  abbey: { r: 11, back: 8, mobs: ['wolf', 'boar'] }, // (Northshire)
  magetower: { r: 8, back: 6, mobs: ['banditmage', 'woodbandit', 'footpad', 'shadowmage'] }, // (Azora, Ilgalar's tower)
  greatruin: { r: 13, back: 9, mobs: ['ogre', 'ogremage'] }, // (Dire Maul's broken gate)
  ogrecamp: { r: 9, back: 6, mobs: ['ogre', 'ogremage'] }, // (the Gordunni's)
  colossi: { r: 11, back: 8, mobs: ['hippogryph', 'treant', 'treantcaster'] }, // (the Twin Colossals)
  dreamgate: { r: 10, back: 7, mobs: ['faerie', 'treant', 'treantcaster'] }, // (the Emerald portal trees)
  scourgespire: { r: 11, back: 8, mobs: ['necromancer', 'abomination', 'abomspewer', 'gargoyle'] }, // (the Scourge's ziggurats)
  cauldron: { r: 8, back: 6, mobs: ['zombie', 'ghoul', 'necromancer'] }, // (the plague cauldrons)
  towngate: { r: 11, back: 8, mobs: ['ghoul', 'zombie', 'banshee'] }, // (Stratholme's and Andorhal's gates)
  herotomb: { r: 9, back: 7, mobs: ['banshee', 'zombie'] }, // (Uther's tomb)
  necropolis: { r: 9, back: 7, mobs: ['gargoyle', 'cryptfiend', 'necromancer'] }, // (Naxxramas overhead)
  arena: { r: 13, back: 9, mobs: ['troll', 'trollaxe', 'trollhexer'] }, // (the Gurubashi Arena)
  huntcamp: { r: 9, back: 5, mobs: ['tiger', 'panther', 'gorilla', 'frostsaber'] }, // (Nesingwary's)
  darkkeep: { r: 13, back: 9, mobs: ['worgen', 'worgencaster', 'worg'] }, // (Shadowfang Keep from outside)
  darkspire: { r: 11, back: 8, mobs: ['skelmage', 'archer', 'minion', 'brute'] }, // (Karazhan from outside)
  starfallruins: { r: 10, back: 7, mobs: ['apparition'] }, // (Bashal'Aran, Ameth'Aran)
  glaive: { r: 8, back: 6, mobs: ['moonkin', 'moonkincaster'] }, // (the Master's Glaive)
  moontree: { r: 10, back: 7, mobs: ['dryad', 'nightelfdruid'] }, // (Raynewood, Aessina's tree)
  scarabgate: { r: 12, back: 8, mobs: ['silithid', 'silithidreaver', 'silithidwasp'] }, // (the Scarab Wall and gong)
  hourglass: { r: 10, back: 7, mobs: ['scorpid', 'airelemental'] }, // (the Caverns of Time's mouth)
  watchpost: { r: 8, back: 6, mobs: ['centaur', 'centaurcaster', 'centaurbrute'] }, // (the Far Watch)
  hotsprings: { r: 8, back: 6, mobs: ['gorilla', 'silverback', 'pterrordax', 'sailback'] }, // (Golakka)
  burntinn: { r: 10, back: 7, mobs: ['crocolisk', 'snake', 'serpent'] }, // (Shady Rest)
  dragoncave: { r: 9, back: 7, mobs: ['whelp', 'drake'] }, // (Onyxia's lair, Grim Batol: the Wetlands folded in)
  mountaingate: { r: 12, back: 9, mobs: ['gnome', 'radguard', 'sparkwright'] }, // (the Gates of Ironforge)
  snowruins: { r: 10, back: 7, mobs: ['bear', 'yeti'] }, // (the Ruins of Alterac)
  frozenlake: { r: 10, back: 7, mobs: ['yeti', 'bear'] }, // (Lake Kel'Theril)
  icetrolls: { r: 9, back: 7, mobs: ['icetroll', 'icetrollhexer'] }, // (Frostmane Hold: the ice trolls' cave)
  crusade: { r: 9, back: 7, mobs: ['crusader', 'inquisitor'] }, // (the Scarlet Crusade's towers, Hearthglen, Tyr's Hand)
  piratelanding: { r: 9, back: 6.5, mobs: ['buccaneer', 'magus'] }, // (Lost Rigger Cove, the Bloodsail camps)
  slagpit: { r: 9, back: 7, mobs: ['ironguard', 'firebinder', 'golem', 'golemling'] }, // (Searing Gorge's Cauldron)
  blackcrag: { r: 10, back: 8, mobs: ['ironguard', 'firebinder'] }, // (Blackrock Mountain's chain bridge)
  ashpillar: { r: 8, back: 6, mobs: ['golem', 'golemling'] }, // (the Pillar of Ash)
  searuins: { r: 9, back: 7, mobs: ['naga', 'nagacaster'], wet: true }, // (the Ruins of Eldarath)
  lighthouse: { r: 9, back: 7, mobs: ['naga', 'nagacaster', 'crab'] }, // (Westfall's lighthouse, Sentry Point)
  sharkarch: { r: 9, back: 7, mobs: ['makrura', 'crab'] }, // (Booty Bay's jaws)
  shadowhold: { r: 10, back: 8, mobs: ['pactwarlock', 'pactenforcer', 'voidwalker'] }, // (Jaedenar)
  violetdome: { r: 11, back: 8, mobs: ['shadowmage', 'footpad'] }, // (Dalaran under its dome)
  loggingcamp: { r: 11, back: 7, mobs: ['goblin', 'goblincaster', 'shredder', 'hobgoblin'] }, // (Windshear Crag's; the jungle's since the goblin crews moved there, as Stranglethorn's Venture Co., 2026-12-17)
  digsite: { r: 10, back: 7, mobs: ['trogg', 'troggcaster'] }, // (Uldaman's and Bael Modan's digs)
  greatlift: { r: 10, back: 7, mobs: ['windserpent', 'basilisk'] }, // (the Great Lift)
  racetrack: { r: 10, back: 7, mobs: ['basilisk', 'kodo'] }, // (the Shimmering Flats)
};

const CELL = 4; // (world.ts's: scenery cells, in metres)

/** The plains' farmland's fields (Cave.farm, Steve 2026-12-15): Westfall's patchwork. The farmland is cut into plots
 *  (PLOT cells by PLOT_Z, the last row and column of each left as a grassy track between them), each plot one crop
 *  turned one way; plots thin out toward the farmland's fraying edge (a patch here and there, then none) so it fades
 *  into the plains. Broken fences along some of the fields' edges, hay, barrels, crates and sacks about them and on the
 *  fallow ground. Flat props, no collision; field cells join `clear`, so the zone's own scenery and ground cover leave
 *  them be (the fallow cells keep the farmland's own: `WILD_FARM`, `plains_farm` cover). A random stream of its own. */
const PLOT = 5, PLOT_Z = 4;
const FIELDS: [string, number][] = [['lm_field_wheat', 0.45], ['lm_field_furrow', 0.2], ['lm_field_cabbage', 0.15], ['lm_field_pumpkin', 0.2]];
export function farmFields(seed: number, cave: Cave, avoid: Vec[], cells: Map<string, Prop[]>, clear: Set<string>): void {
  const farm = cave.farm;
  if (!farm) return;
  let s = (seed ^ 0x5f1e1d5) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const key = (cx: number, cz: number) => `${cx},${cz}`;
  const ox = Math.floor(r() * PLOT), oz = Math.floor(r() * PLOT_Z), plots = new Map<string, { crop: string; turn: number; on: boolean }>();
  const plotOf = (cx: number, cz: number) => {
    const px = Math.floor((cx + ox) / PLOT), pz = Math.floor((cz + oz) / PLOT_Z), k = key(px, pz);
    if (!plots.has(k)) {
      // (Whether the plot's sown at all: all of them in the middle, fewer and fewer out toward the edge.)
      const mx = (px * PLOT - ox + PLOT / 2) * CELL, mz = (pz * PLOT_Z - oz + PLOT_Z / 2) * CELL, d = Math.hypot(mx - farm.x, mz - farm.z);
      let t = r(), crop = FIELDS[0][0];
      for (const [f, w] of FIELDS) { if (t < w) { crop = f; break; } t -= w; }
      plots.set(k, { crop, turn: r() < 0.5 ? 0 : Math.PI / 2, on: r() < 1.05 - Math.max(0, d - farm.r * 0.45) / (farm.r * 0.6) });
    }
    return plots.get(k)!;
  };
  const mod = (n: number, m: number) => ((n % m) + m) % m, track = (cx: number, cz: number) => mod(cx + ox, PLOT) === PLOT - 1 || mod(cz + oz, PLOT_Z) === PLOT_Z - 1;
  const sown = new Set<string>(), fallow: [number, number][] = [];
  for (const k of [...farm.cells].sort()) {
    const [cx, cz] = k.split(',').map(Number), x = (cx + 0.5) * CELL, z = (cz + 0.5) * CELL;
    if (!cave.open.has(k) || cave.water.has(k) || cave.lava.has(k) || cave.built.has(k) || clear.has(k) || cells.has(k)) continue;
    if (avoid.some(a => Math.hypot(a.x - x, a.z - z) < 6)) continue;
    const p = plotOf(cx, cz);
    // (No field right up against the farmland's edge: a cell of its own grass first, so the fields never stop dead at the plains.)
    const rim = [-1, 0, 1].some(i => [-1, 0, 1].some(j => !farm.cells.has(key(cx + i, cz + j))));
    if (track(cx, cz) || !p.on || rim) { fallow.push([cx, cz]); continue; }
    cells.set(k, [{ kind: p.crop, x, z, rot: p.turn + (r() < 0.5 ? 0 : Math.PI), scale: 1, r: 0 }]);
    clear.add(k); sown.add(k);
  }
  // (Steve, 2026-12-15: "a few broken fences and other props like barrels, hay bales": a broken split-rail fence
  // along some of the fields' edges, and hay, barrels, crates and sacks left about the fields and the fallow ground.)
  const bits = (cx: number, cz: number, here: Prop[], odds: number) => {
    if (r() > odds) return;
    const x = (cx + 0.5) * CELL, z = (cz + 0.5) * CELL, [kind, scale, rad] = pick(r(), FARM_BITS), dx = (r() - 0.5) * 2.4, dz = (r() - 0.5) * 2.4;
    here.push({ kind, x: x + dx, z: z + dz, rot: r() * 6.28, scale: scale * (0.9 + r() * 0.2), r: rad });
    if (kind === 'mk_barrel' && r() < 0.6) here.push({ kind: 'mk_barrel', x: x + dx + 0.75, z: z + dz + 0.2, rot: r() * 6.28, scale, r: rad });
  };
  for (const k of sown) {
    const [cx, cz] = k.split(',').map(Number), x = (cx + 0.5) * CELL, z = (cz + 0.5) * CELL, here = cells.get(k)!;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      if (sown.has(key(cx + dx, cz + dz)) || r() > 0.3) continue;
      here.push({ kind: 'lm_fence_broken', x: x + dx * (CELL / 2 - 0.1), z: z + dz * (CELL / 2 - 0.1), rot: (dx ? Math.PI / 2 : 0) + (r() < 0.5 ? 0 : Math.PI), scale: 1, r: 0 });
    }
    bits(cx, cz, here, 0.07);
  }
  // (On the fallow ground and the tracks: the props only, the farmland's own grass and scenery left round them.)
  for (const [cx, cz] of fallow) {
    const here: Prop[] = [];
    bits(cx, cz, here, 0.05);
    if (here.length) cells.set(key(cx, cz), here);
  }
}

/** Place a zone's landmarks behind some of its camps, and put their pieces in `cells` (by scenery cell); the cells of
 *  their ground go in `clear`, so the zone's own scattered scenery leaves them to the landmark. Uses a random stream of
 *  its own, so the rest of the zone lays out as it did before. */
export function placeMarks(seed: number, kind: DungeonKind, cave: Cave, camps: CampDef[], avoid: Vec[], cells: Map<string, Prop[]>, clear: Set<string>): Mark[] {
  const kinds = ZONE_MARKS[kind];
  if (!kinds) return [];
  let s = (seed ^ 0x2c1b3c6d) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const key = (cx: number, cz: number) => `${cx},${cz}`, marks: Mark[] = [];
  let wet = false;
  const ground = (cx: number, cz: number) => cave.open.has(key(cx, cz)) && (wet || !cave.water.has(key(cx, cz))) && !cave.lava.has(key(cx, cz)) && !cave.built.has(key(cx, cz));
  const roomFor = (p: Vec, rad: number) => {
    for (let cx = Math.floor((p.x - rad) / CELL); cx <= Math.floor((p.x + rad) / CELL); cx++) for (let cz = Math.floor((p.z - rad) / CELL); cz <= Math.floor((p.z + rad) / CELL); cz++) {
      const nx = Math.max(cx * CELL, Math.min((cx + 1) * CELL, p.x)), nz = Math.max(cz * CELL, Math.min((cz + 1) * CELL, p.z));
      if (Math.hypot(nx - p.x, nz - p.z) < rad - 1.5 && !ground(cx, cz)) return false;
    }
    return true;
  };
  for (const mk of kinds) {
    const M = MARK[mk], start = cave.start;
    wet = !!M.wet;
    // (In the zone's second country if it's one of its landmarks, out of it if not: the camps' own side first, then theirs.)
    const country = (c: CampDef) => {
      if (!cave.alt) return 0;
      const d = Math.hypot(cave.start.x - c.x, cave.start.z - c.z) || 1, x = c.x - (cave.start.x - c.x) / d * M.back, z = c.z - (cave.start.z - c.z) / d * M.back;
      const k = key(Math.floor(x / CELL), Math.floor(z / CELL));
      if (cave.farm && (mk === 'farmstead') !== cave.farm.cells.has(k)) return 3;
      return cave.alt.has(k) === !!M.alt ? 0 : 2;
    };
    const order = camps.filter(c => !c.boss).map(c => ({ c, w: country(c) + (c.enemies.some(e => M.mobs.includes(e)) ? 0 : 1) + r() * 0.9 })).sort((a, b) => a.w - b.w).map(o => o.c);
    for (const c of order) {
      const d = Math.hypot(start.x - c.x, start.z - c.z);
      if (d < 40) continue;
      const dir = { x: (start.x - c.x) / d, z: (start.z - c.z) / d }, at = { x: c.x - dir.x * M.back, z: c.z - dir.z * M.back };
      if (!roomFor(at, M.r) || avoid.some(a => Math.hypot(a.x - at.x, a.z - at.z) < M.r + 4)) continue;
      // (The plains' farmland: the farmstead in it, every other landmark out of it.)
      if (cave.farm && mk !== 'farmstead' && cave.farm.cells.has(key(Math.floor(at.x / CELL), Math.floor(at.z / CELL)))) continue;
      if (camps.some(o => o !== c && Math.hypot(o.x - at.x, o.z - at.z) < M.r + 5) || marks.some(m => Math.hypot(m.x - at.x, m.z - at.z) < m.r + M.r + 8)) continue;
      // (Its camp's mobs as they were: a camp of the landmark's own people if one had room, any other if not.)
      const m: Mark = { kind: mk, x: at.x, z: at.z, r: M.r, rot: Math.atan2(dir.x, dir.z) };
      marks.push(m);
      for (const p of markProps(m, r)) { const k = key(Math.floor(p.x / CELL), Math.floor(p.z / CELL)); cells.set(k, [...(cells.get(k) ?? []), p]); }
      for (let cx = Math.floor((at.x - M.r) / CELL); cx <= Math.floor((at.x + M.r) / CELL); cx++) for (let cz = Math.floor((at.z - M.r) / CELL); cz <= Math.floor((at.z + M.r) / CELL); cz++) {
        if (Math.hypot((cx + 0.5) * CELL - at.x, (cz + 0.5) * CELL - at.z) < M.r) clear.add(key(cx, cz));
      }
      break;
    }
  }
  return marks;
}

/** The mobs whose camps a landmark would rather stand behind. */
export const markMobs = (k: MarkKind): EnemyType[] => MARK[k].mobs;
/** How much ground a landmark keeps clear round it (m). */
export const markRadius = (k: MarkKind): number => MARK[k].r;

/** A hand-built chunk's landmarks (chunks.ts), each where its chunk put it, facing its camp: their pieces and their
 *  cleared ground, as `placeMarks` lays them. */
export function placeMarksAt(seed: number, anchors: { kind: MarkKind; x: number; z: number; rot: number }[], cells: Map<string, Prop[]>, clear: Set<string>): Mark[] {
  let s = (seed ^ 0x2c1b3c6d) >>> 0;
  const r = () => { let v: number; [v, s] = rand(s); return v; };
  const key = (cx: number, cz: number) => `${cx},${cz}`;
  return anchors.map(a => {
    const M = MARK[a.kind], m: Mark = { kind: a.kind, x: a.x, z: a.z, r: M.r, rot: a.rot };
    for (const p of markProps(m, r)) { const k = key(Math.floor(p.x / CELL), Math.floor(p.z / CELL)); cells.set(k, [...(cells.get(k) ?? []), p]); }
    for (let cx = Math.floor((a.x - M.r) / CELL); cx <= Math.floor((a.x + M.r) / CELL); cx++) for (let cz = Math.floor((a.z - M.r) / CELL); cz <= Math.floor((a.z + M.r) / CELL); cz++) {
      if (Math.hypot((cx + 0.5) * CELL - a.x, (cz + 0.5) * CELL - a.z) < M.r) clear.add(key(cx, cz));
    }
    return m;
  });
}

const pick = <T,>(r: number, list: T[]) => list[Math.min(list.length - 1, Math.floor(r * list.length))];
const HW = 0.9, MK = 1.1, FOREST_K = 0.73; // (the Halloween Bits' and the Props MegaKit's sizes, as world.ts draws them)
/** What's left lying about the golems' fields: kind, size, collision radius. */
const FARM_BITS: [string, number, number][] = [['lm_haybale', 1, 0.6], ['lm_haybale', 1, 0.6], ['lm_haystack', 1, 0.9], ['mk_barrel', MK, 0.4], ['mk_crate', MK, 0.45], ['sack', 1, 0]];

/** A landmark's pieces, round its middle, its front (rot) toward its camp and the flight point beyond. */
export function markProps(m: Mark, r: () => number): Prop[] {
  const out: Prop[] = [], f = m.rot;
  const at = (a: number, d: number) => ({ x: m.x + Math.sin(f + a) * d, z: m.z + Math.cos(f + a) * d });
  /** A piece `d` m out at angle `a` from the front (0 = toward the camp), turned `rot` (default: facing out). */
  const put = (kind: string, a: number, d: number, scale: number, rad = 0, rot = f + a) => out.push({ kind, ...at(a, d), rot, scale, r: rad });
  /** Somewhere in the model's own frame (x across, z toward its front), for its collision. */
  const local = (rot: number, lx: number, lz: number, rad: number) => out.push({ kind: '_block', x: m.x + lx * Math.cos(rot) + lz * Math.sin(rot), z: m.z - lx * Math.sin(rot) + lz * Math.cos(rot), rot: 0, scale: 1, r: rad });
  const ring = (n: number, d0: number, d1: number, list: [string, number][], rad = 0, gap = 0.7) => {
    for (let k = 0; k < n; k++) {
      const a = gap + r() * (Math.PI * 2 - 2 * gap); // (none in front, where the camp stands)
      const [kind, scale] = pick(r(), list);
      put(kind, a, d0 + r() * (d1 - d0), scale * (0.9 + r() * 0.2), rad, r() * 6.28);
    }
  };
  /** The landmark's model in the middle, facing its camp (turned `turn` more), solid where `blocks` say (its own frame). */
  const model = (kind: string, blocks: [number, number, number][], turn = 0) => {
    out.push({ kind, x: m.x, z: m.z, rot: f + turn, scale: 1, r: 0 });
    for (const [lx, lz, rad] of blocks) local(f + turn, lx, lz, rad);
  };
  if (m.kind === 'mill' || m.kind === 'tower' || m.kind === 'stones') return forestMark(m, r);
  switch (m.kind) {
    case 'dragon': {
      // (Broadside on to the camp, its skull to one side; you can walk among the ribs but not through the skull or spine.)
      const rot = f + Math.PI / 2;
      out.push({ kind: 'lm_dragon_skeleton', x: m.x, z: m.z, rot, scale: 1, r: 0 });
      for (const [lx, lz, rad] of [[-10.6, -0.7, 1.7], [-6, -0.8, 0.7], [-2.5, -0.3, 0.9], [0.5, 0.2, 0.9], [3.2, 0.5, 1.2]] as const) local(rot, lx, lz, rad);
      ring(4, m.r - 2.5, m.r - 0.5, [['lm_obsidian_a', 0.9], ['lm_basalt', 0.8], ['lm_obsidian_b', 0.9]], 1.2, 1.2);
      break;
    }
    case 'forge': {
      out.push({ kind: 'lm_forge', ...at(0, 0), rot: f, scale: 1, r: 0 });
      local(f, 0, -0.4, 1.9); local(f, -1.2, 2.4, 0.5); local(f, 1.6, 2.0, 0.6);
      put('mk_weaponstand', 1.0, 4.5, MK, 0.4, f);
      put('mk_barrel', -1.2, 4.2, MK, 0.4); put('mk_crate', -1.5, 4.8, MK, 0.4);
      put('lm_basalt', Math.PI * 0.8, 6.5, 0.7, 1.4, r() * 6.28);
      put('lm_obsidian_b', -Math.PI * 0.75, 6.8, 0.7, 1.0, r() * 6.28);
      break;
    }
    case 'wreck': {
      const rot = f + Math.PI / 2 + 0.3;
      out.push({ kind: 'lm_shipwreck', x: m.x, z: m.z, rot, scale: 1, r: 0 });
      for (const lx of [-5.5, -2, 1.5, 5]) local(rot, lx, 0, 2.2);
      ring(6, 7, m.r - 1, [['pk_barrel', 1.3], ['pk_chest', 1.2], ['lm_driftwood', 1], ['lm_crabpot', 1], ['pk_cannonball', 1.3], ['lm_seaweed', 1]]);
      put('lm_rowboat', 0.9, 8.5, 1, 1.1, f + 1.2);
      put('lm_net', -1.0, 8.5, 1, 0.6, f - 0.4);
      break;
    }
    case 'chapel': {
      out.push({ kind: 'lm_chapel', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      for (const [lx, lz, rad] of [[-2.6, 0, 1.0], [2.6, 0, 1.0], [-2.6, -3.5, 1.0], [2.6, -3.5, 1.0], [0, -6.4, 2.0], [-2.6, 3.2, 0.9], [2.6, 3.2, 0.9]] as const) local(f, lx, lz, rad);
      put('lm_lychgate', 0, 8.5, 1, 0, f);
      for (const s of [-1, 1]) for (let k = 0; k < 3; k++) put(pick(r(), ['hw_grave_a', 'hw_grave_b', 'hw_gravestone', 'hw_grave_broken']), s * (1.1 + k * 0.35), 6.5 + k * 0.6, HW * 1.2, 0.3, f);
      put('lm_gallows', Math.PI * 0.62, 8.5, 1, 0.8, f + Math.PI / 2);
      put('hw_dead_l', -Math.PI * 0.6, 9, HW * 1.6, 0.4, r() * 6.28);
      put('hw_post_lantern', 0.35, 9.2, HW * 1.2, 0.2, f); put('hw_post_lantern', -0.35, 9.2, HW * 1.2, 0.2, f);
      break;
    }
    case 'plaguecamp': {
      // (Tents in a half ring behind the camp, the vats and the cart between, the brewing fire in the middle.)
      for (const [a, d] of [[Math.PI * 0.55, 6], [Math.PI, 6.5], [-Math.PI * 0.55, 6]] as const) put('lm_dtent', a, d, 1, 1.4, f + a + Math.PI);
      put('lm_plaguevat', 0.6, 2.5, 1, 0.8, r() * 6.28); put('lm_plaguevat', -0.9, 3, 0.85, 0.7, r() * 6.28);
      put('lm_plaguecart', Math.PI * 0.78, 3.5, 1, 1.0, f + 0.6);
      put('mk_cauldron', 0, 0, MK * 1.3, 0.5, r() * 6.28);
      ring(4, 6, 8.5, [['mk_crate', MK], ['mk_barrel', MK], ['hw_post_lantern', HW * 1.2], ['mk_cage', MK]], 0.4, 1.0);
      break;
    }
    case 'moonwell': {
      out.push({ kind: 'lm_moonwell', x: m.x, z: m.z, rot: f, scale: 1, r: 3.2 });
      for (let k = 0; k < 6; k++) { const a = Math.PI / 6 + k * Math.PI / 3; if (Math.cos(a) > 0.9) continue; put(k % 3 === 1 ? 'mw_ruin_wall' : 'mw_column', a, 6.8, k % 3 === 1 ? 0.5 : 1.15, 0.5, f + a); }
      put('lm_moonarch', Math.PI, 5.6, 1, 0, f);
      ring(5, 7, m.r - 0.5, [['mw_mush', 3], ['mw_flower', 3], ['mw_bush', 1.2]], 0, 1.0);
      break;
    }
    case 'centaurcamp': {
      // (Hide tents in a ring round a fire, totems at its mouth, bone fences between the tents.)
      put('lm_firepit', 0, 0, 1, 0.8, r() * 6.28);
      for (let k = 0; k < 5; k++) { const a = Math.PI * 0.45 + k * Math.PI * 0.275; put('lm_hidetent', a, 6.5 + r() * 0.8, 0.95 + r() * 0.15, 1.6, f + a + Math.PI); }
      for (let k = 0; k < 4; k++) { const a = Math.PI * 0.59 + k * Math.PI * 0.275; put('lm_bonefence', a, 8.2, 1, 0, f + a + Math.PI / 2); }
      put('lm_totem', 0.55, 4.5, 1, 0.4, f); put('lm_totem', -0.55, 4.5, 1, 0.4, f);
      break;
    }
    case 'minehead': {
      out.push({ kind: 'lm_minehead', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -1.8, 3.2); local(f, -3.2, -0.5, 1.4); local(f, 3.2, -0.5, 1.4);
      put('lm_minecart', 0.12, 4.2, 1, 0.7, f + 0.05);
      put('rb_iron_l', 0.9, 4.5, 0.9 * 1.4, 0.6); put('rb_gold_l', -0.9, 4.8, 0.9 * 1.4, 0.6); put('rb_logs', -1.4, 5.5, 0.9 * 1.4, 0.6);
      put('mk_lantern', 0.6, 3, MK, 0); put('mk_lantern', -0.6, 3, MK, 0);
      break;
    }
    case 'graveyard': {
      // A walled-in graveyard (the crypt's zone, folded into the haunted woods): the mausoleum in the middle, an iron
      // railing round it (its gate toward the camp, a lamp either side), rows of headstones over their mounds, and dark
      // yews at its corners. (In its own frame: x across, z toward its front.)
      const xy = (lx: number, lz: number) => ({ x: m.x + lx * Math.cos(f) + lz * Math.sin(f), z: m.z - lx * Math.sin(f) + lz * Math.cos(f) });
      const add = (kind: string, lx: number, lz: number, scale: number, rot = f, rad = 0) => out.push({ kind, ...xy(lx, lz), rot, scale, r: rad });
      out.push({ kind: 'lm_mausoleum', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -0.8, 3.0); local(f, -2.2, 1.6, 0.8); local(f, 2.2, 1.6, 0.8);
      const H = 11;
      for (let t = -H + 2; t <= H - 2; t += 4) {
        add('hw_fence', t, -H, HW * 1.1); add('hw_fence', -H, t, HW * 1.1, f + Math.PI / 2); add('hw_fence', H, t, HW * 1.1, f + Math.PI / 2);
        if (Math.abs(t) > 3) add('hw_fence', t, H, HW * 1.1);
      }
      for (const [lx, lz] of [[-H, -H], [H, -H], [-H, H], [H, H], [-3, H], [3, H]]) add('hw_fence_pillar', lx, lz, HW * 1.2);
      add('gy_lamp', -3.2, H + 0.8, HW * 1.2); add('gy_lamp', 3.2, H + 0.8, HW * 1.2);
      const STONES = ['hw_gravestone', 'hw_gravestone', 'hw_grave_a', 'hw_grave_b', 'hw_marker_a', 'hw_marker_b', 'hw_grave_broken'];
      for (const lz of [-8.5, -5.5, -2.5, 0.5, 3.5, 6.5]) for (const lx of [-8.6, -6.4, 6.4, 8.6, ...(lz > 3 ? [-4.2, 4.2] : [])]) {
        if (r() < 0.12) continue;
        add(pick(r(), STONES), lx + (r() - 0.5) * 0.2, lz, HW * 1.2, f + (r() - 0.5) * 0.12);
        if (r() < 0.8) add('hw_dirt_grave', lx, lz + 1.4, HW * 0.8, f + Math.PI / 2);
      }
      for (const [lx, lz] of [[-H - 1.8, -H - 1.5], [H + 1.8, -H - 1.5], [-H - 1.8, H - 2], [H + 1.8, H - 2], [0, -H - 2.2]]) add(pick(r(), ['gy_yew_1', 'gy_yew_2', 'gy_yew_3']), lx, lz, 2 + r() * 0.4, r() * 6.28, 0.5);
      break;
    }
    case 'mausoleum': {
      out.push({ kind: 'lm_mausoleum', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -0.8, 3.0); local(f, -2.2, 1.6, 0.8); local(f, 2.2, 1.6, 0.8);
      for (const s of [-1, 1]) { put('lm_obelisk', s * 0.7, 6, 1, 0.5, f); put('hw_skull_candle', s * 0.35, 4.5, HW, 0, f); }
      ring(5, 6.5, m.r - 0.5, [['hw_grave_a', HW * 1.2], ['hw_grave_b', HW * 1.2], ['hw_gravestone', HW * 1.2], ['hw_grave_broken', HW * 1.2], ['hw_coffin', HW * 0.45]], 0.3, 1.0);
      break;
    }
    case 'sunken': {
      out.push({ kind: 'lm_sunken_ruin', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, -2.8, -1.2, 2.0); local(f, 2.6, -2.2, 1.6); local(f, 4.8, 1.8, 0.7); local(f, -5, 2.2, 0.7);
      put('lm_murloc_hut', Math.PI * 0.6, 8, 1, 1.4, f + 2.4); put('lm_murloc_hut', -Math.PI * 0.62, 8, 0.9, 1.3, f - 2.2);
      ring(4, 6, m.r - 0.5, [['sw_reed_3', 2.6], ['sw_reed_2', 2.6], ['lm_seaweed', 1]], 0, 1.0);
      break;
    }
    case 'gnomewreck': {
      out.push({ kind: 'lm_gnome_wreck', x: m.x, z: m.z, rot: f + 0.4, scale: 1, r: 0 });
      local(f + 0.4, 0, 0, 2.4); local(f + 0.4, -3, -1.5, 1.0); local(f + 0.4, 3.2, 1.2, 0.8);
      ring(5, 5, m.r - 0.5, [['lm_cog', 1], ['lm_cog', 0.7], ['rb_iron', 0.9 * 1.4], ['mk_crate', MK]], 0.4, 0.9);
      break;
    }
    case 'ziggurat': {
      out.push({ kind: 'lm_ziggurat', x: m.x, z: m.z, rot: f, scale: 1, r: 0 });
      local(f, 0, -1.2, 3.6); local(f, -3, 1.4, 1.6); local(f, 3, 1.4, 1.6); local(f, -3, -3.2, 1.6); local(f, 3, -3.2, 1.6);
      for (const s of [-1, 1]) { put('lm_tiki', s * 0.42, 8, 1, 0.6, f); put('torch', s * 0.32, 9.5, 1, 0.2, f); }
      ring(4, 8.5, m.r - 0.5, [['sw_palm_3', 2.4], ['sw_bush_4', 1.6], ['hw_post_skull', HW * 1.2]], 0.4, 1.0);
      break;
    }
    case 'emberaltar': model('lm_ember_altar', [[0, -0.2, 1.2]]); ring(3, 6, m.r - 0.5, [['lm_obsidian_b', 0.7], ['lm_basalt', 0.6]], 1.0, 1.0); break;
    case 'nagashrine': model('lm_naga_shrine', [[0, -1.2, 1.4], [0, 0.6, 1.4]]); ring(5, 5, m.r - 0.5, [['lm_seaweed', 1.2], ['pk_rock_3', 1.6], ['lm_seaweed', 1]], 0, 1.0); break;
    case 'lookout':
      model('lm_lookout', [[1.2, 1.2, 0.3], [-1.2, 1.2, 0.3], [1.2, -1.2, 0.3], [-1.2, -1.2, 0.3], [2.3, 1.6, 0.7]]);
      ring(4, 4.5, m.r - 0.5, [['pk_barrel', 1.3], ['pk_chest', 1.2], ['pk_cannonball', 1.3], ['lm_crabpot', 1]], 0.4, 1.0); break;
    case 'witchhut':
      model('lm_witch_hut', [[0, 0, 1.9], [-1.2, 2.4, 0.6]]);
      ring(5, 4, m.r - 0.5, [['hw_pumpkin', HW], ['hw_dead_s', HW * 1.3], ['hw_skull_candle', HW], ['mk_cauldron', MK], ['hw_post_skull', HW * 1.2]], 0.3, 1.0); break;
    case 'furbolgden': model('lm_furbolg_den', [[0, -0.8, 2.4], [2.6, 1.8, 0.3]]); ring(4, 5.5, m.r - 0.5, [['mw_mush', 3], ['mw_bush', 1.3], ['un_stump', 1.8]], 0.4, 1.2); break;
    case 'webnest': case 'spidernest':
      model('lm_web_nest', [[-2.2, -0.6, 0.4], [2.0, -1.2, 0.4], [0.2, -2.6, 0.4]]);
      if (m.kind === 'spidernest') ring(4, 5, m.r - 0.5, [['rock_c', 1.2], ['hw_bone_a', HW], ['hw_skull', HW], ['rb_stone_l', 0.9]], 0.4, 1.0);
      else ring(4, 5, m.r - 0.5, [['hw_bone_a', HW], ['hw_ribcage', HW * 1.2], ['mw_mush', 2.4]], 0.3, 1.0);
      break;
    case 'beastbones': model('lm_beast_bones', [[-4.2, 0, 1.3], [0, 0, 0.8], [2.5, 0, 0.8]], Math.PI / 2); ring(3, 7, m.r - 0.5, [['f_rock_3_b', 0.9], ['f_bush_2_a', 1.2]], 0.5, 1.0); break;
    case 'waterhole': model('lm_watering_hole', [[-4.2, -1.8, 0.5], [3.6, -2.8, 0.7]]); ring(3, 7, m.r - 0.5, [['f_bush_2_a', 1.2], ['f_rock_3_b', 0.9]], 0.3, 1.0); break;
    case 'wolfden': model('sv_wolf_den', [[0, -1.6, 2.8], [-2.6, -0.8, 1.6], [2.6, -1.0, 1.7]]); ring(3, 5.5, m.r - 0.5, [['hw_bone_a', HW], ['hw_skull', HW], ['sv_rock_e', 2.4]], 0.3, 1.0); break;
    case 'shrooms':
      model('lm_giant_shrooms', [[0, -0.6, 0.7], [-3, 0.4, 0.5], [2.8, 0.6, 0.5], [-1.2, -3.2, 0.5], [2, -2.8, 0.4]]);
      ring(4, 6, m.r - 0.5, [['sw_mush_3', 3], ['sw_mush_1', 3], ['rb_stone_s', 0.8]], 0, 1.0); break;
    case 'bonepit': model('lm_bone_pit', [[3.2, 2.6, 0.7]]); break;
    case 'ritual':
      model('lm_ritual_circle', [[0, 0, 0.9], ...[0, 1, 2, 3, 4, 5].map(i => [Math.cos(i / 6 * Math.PI * 2 + 0.3) * 4.2, -Math.sin(i / 6 * Math.PI * 2 + 0.3) * 4.2, 0.6] as [number, number, number])]);
      break;
    case 'warcamp': {
      // (Three hide tents, the banner, the chained eggs and the fire ring inside a crescent of stakes open to the front.)
      const stakes = [0, 1, 2, 3, 5, 6, 7, 8, 9, 11, 12, 13, 14].map(i => { const a = (200 + i * 10) * Math.PI / 180; return [Math.cos(a) * 7.2, -(Math.sin(a) * 7.2 + 0.4), 0.35] as [number, number, number]; });
      model('lm_orc_warcamp', [[-3.6, -1.6, 1.6], [3.8, -1.2, 1.4], [0.6, -4.4, 1.1], [-1.4, -2.2, 0.25], [2.2, 1.4, 1.1], [3.6, 0.5, 0.4], [-4.2, 1.6, 0.6], [4.6, 1.8, 0.6], ...stakes]);
      ring(3, 8.2, m.r - 0.5, [['sw_reed_3', 2.6], ['sw_bush_3', 1.6], ['mk_crate', MK]], 0.4, 1.0); break;
    }
    case 'stilthut': model('lm_stilt_hut', [[0, 0, 2.0]]); ring(4, 5, m.r - 0.5, [['sw_reed_2', 2.6], ['sw_reed_3', 2.6], ['lm_seaweed', 1]], 0, 1.0); break;
    case 'snowden': model('lm_snow_den', [[0, -0.8, 2.6], [2.8, 1.9, 0.3], [-3.8, 0.2, 1.2]]); ring(4, 6, m.r - 0.5, [['rb_logs', 1.2], ['hw_bone_a', HW], ['rb_stone_l', 0.9]], 0.4, 1.0); break;
    case 'yeticave': model('lm_yeti_cave', [[0, -1.6, 2.8], [-3, -1, 1.8], [3, -1.2, 1.9], [-1.5, -3.4, 2.0], [1.8, -3.6, 1.9]]); ring(3, 6, m.r - 0.5, [['hw_bone_a', HW], ['hw_ribcage', HW * 1.2]], 0, 1.0); break;
    case 'dinonest': model('lm_dino_nest', []); ring(4, 5, m.r - 0.5, [['lm_fern_low', 1.2], ['lm_tree_fern', 1.0], ['hw_bone_a', HW]], 0.3, 1.0); break;
    case 'statue': model('lm_buried_statue', [[0, 0, 2.6], [5, -1.2, 0.8], [-4.6, 1.8, 0.4]]); ring(4, 7, m.r - 0.5, [['ds_cactus_2', 2.6], ['ds_grass_3', 2.4], ['hw_skull', HW]], 0.3, 1.0); break;
    case 'banditcamp':
      // (Three awnings round a fire, their loot between.)
      put('lm_firepit', 0, 0, 1, 0.8, r() * 6.28);
      for (const a of [Math.PI * 0.6, Math.PI, -Math.PI * 0.6]) put('lm_bandit_tent', a, 5.5, 1, 1.6, f + a + Math.PI);
      ring(4, 3.5, 7.5, [['mk_crate', MK], ['mk_barrel', MK], ['mk_chest', MK], ['sack', 1]], 0.4, 1.1); break;
    case 'trollaltar': model('lm_troll_altar', [[0, -0.6, 1.6], [0, 0.6, 1.2]]); ring(4, 5.5, m.r - 0.5, [['hw_post_skull', HW * 1.2], ['ds_cactus_4', 2], ['hw_skull', HW]], 0.3, 1.0); break;
    case 'roost': model('lm_harpy_roost', [[0, 0, 2.8], [-2.2, -0.6, 1.6], [2, 0.6, 1.7], [0.6, -2.0, 1.8]]); ring(3, 5.5, m.r - 0.5, [['sv_rock_e', 2.6], ['hw_bone_a', HW], ['sv_pebble', FOREST_K]], 0.4, 1.0); break;
    case 'greattotem':
      model('lm_great_totem', [[0, 0, 0.8], [-2.4, 1.5, 0.5], [2.4, 1.5, 0.5]]);
      put('lm_firepit', 0, 3, 1, 0.8, r() * 6.28);
      ring(3, 6.5, m.r - 0.5, [['sv_rock_c', 2.4], ['sv_tuft', FOREST_K * 1.2]], 0.3, 1.0); break;
    case 'brambleden': model('lm_bramble_den', [[0, -0.6, 3.4]]); ring(3, 5.5, m.r - 0.5, [['sv_thorn', 2], ['sv_rock_e', 2.6]], 0.4, 1.2); break;
    case 'eggclutch': model('lm_egg_clutch', [[0, 0, 1.8]]); ring(3, 5, m.r - 0.5, [['lm_obsidian_b', 0.6], ['lm_basalt', 0.5]], 0.8, 1.0); break;
    case 'dwarfgate':
      model('lm_dwarf_gate', [[0, -1.6, 3.0], [-3.6, -1.2, 2.0], [3.8, -1.4, 2.2], [-1.6, -3.2, 2.2], [2.0, -3.4, 2.4], [0, 0.4, 1.2], [-3.4, 1.6, 0.8], [3.4, 1.6, 0.8]]);
      put('mk_barrel', 0.9, 6, MK, 0.4); put('mk_crate', -0.9, 6.2, MK, 0.4); put('mk_weaponstand', 1.3, 6.8, MK, 0.4, f); break;
    case 'jetty': model('lm_jetty', [[-1.0, -4.4, 0.8], [1.7, -4.6, 0.5], [2.6, 6.6, 0.8]]); ring(3, 5, m.r - 0.5, [['pk_barrel', 1.3], ['lm_crabpot', 1], ['lm_seaweed', 1]], 0, 1.2); break;
    case 'treasure': model('lm_buried_treasure', [[0.6, -1.0, 1.6], [-0.6, 0.7, 0.7]]); ring(4, 4, m.r - 0.5, [['pk_cannonball', 1.3], ['lm_driftwood', 1], ['pk_barrel', 1.3], ['hw_skull', HW]], 0.3, 1.0); break;
    case 'barn':
      model('lm_ruined_barn', [[0, -1.5, 2.4], [0, 1.5, 2.4], [-3.8, 2.0, 0.9], [-4.2, -0.2, 0.8], [3.9, -1.6, 0.8]]);
      ring(4, 6, m.r - 0.5, [['hw_pumpkin', HW], ['hw_fence', HW], ['hw_dead_s', HW * 1.3]], 0.3, 1.0); break;
    case 'wraithstones':
      model('lm_wraith_stones', [[0, 0, 0.9], ...[0, 1, 2, 3, 4].map(i => [Math.cos(i / 5 * Math.PI * 2 + 0.6) * 4, -Math.sin(i / 5 * Math.PI * 2 + 0.6) * 4, 0.5] as [number, number, number])]);
      ring(3, 5.5, m.r - 0.5, [['hw_grave_broken', HW * 1.2], ['hw_dead_s', HW * 1.3]], 0.3, 1.2); break;
    case 'demonportal':
      model('lm_demon_portal', [[-2.6, 0, 1.0], [2.6, 0, 1.0], [0, 0.6, 0.6]]);
      ring(5, 5.5, m.r - 0.5, [['fw_dead_s', 1.2], ['fw_mush', 2.6], ['hw_skull', 0.9], ['fw_rock', 1.2]], 0, 1.2); break;
    case 'corruptwell': {
      out.push({ kind: 'fw_moonwell', x: m.x, z: m.z, rot: f, scale: 1, r: 3.2 });
      for (let k = 0; k < 6; k++) { const a = Math.PI / 6 + k * Math.PI / 3; if (Math.cos(a) > 0.9) continue; put(k % 3 === 1 ? 'fw_ruin_wall' : 'fw_column', a, 6.8, k % 3 === 1 ? 0.5 : 1.15, 0.5, f + a + (k % 2 ? 0.3 : -0.2)); }
      ring(5, 6.5, m.r - 0.5, [['fw_mush', 3], ['fw_flower', 3], ['fw_dead_s', 1.2]], 0, 1.0);
      break;
    }
    case 'infernalcrater':
      model('lm_infernal_crater', [[0, 0, 1.4], [2.2, -1.2, 0.6], [-2.4, 1.0, 0.6]]);
      ring(5, 6, m.r - 0.5, [['fw_rock', 1.4], ['fw_rock', 0.9], ['fw_dead_s', 1.2], ['hw_bone_a', 0.9]], 0.4, 1.0); break;
    case 'jadesprings':
      model('lm_jade_springs', [[-2.2, 1.6, 0.8], [2.4, 1.2, 0.7]]);
      ring(5, 5.5, m.r - 0.5, [['fw_mush', 3], ['fw_mush_b', 3], ['fw_flower', 3], ['fw_dead_s', 1.1]], 0, 1.0); break;
    case 'felcircle':
      model('lm_fel_circle', [[0, 0, 0.8], [-2.6, -2.2, 0.5], ...[0, 1, 2, 3, 4, 5].map(i => [Math.cos(i / 6 * Math.PI * 2 + 0.4) * 4.2, -Math.sin(i / 6 * Math.PI * 2 + 0.4) * 4.2, 0.5] as [number, number, number])]);
      ring(3, 5.5, m.r - 0.5, [['fw_mush', 2.4], ['fw_bush', 1.2]], 0, 1.2); break;
    case 'sentineltower': model('lm_sentinel_tower', [[0, 0, 2.4]]); ring(4, 4, m.r - 0.5, [['mw_column', 1.0], ['mw_flower', 3], ['mw_bush', 1.2]], 0.3, 1.0); break;
    case 'caravan': model('lm_caravan', [[-0.4, -1.1, 1.1], [0.4, 1.1, 1.1], [2.8, 0.6, 0.5], [3.2, -1.2, 0.5]]); ring(3, 5, m.r - 0.5, [['f_bush_2_a', 1.2], ['sack', 1]], 0.3, 1.0); break;
    case 'barrow':
      model('lm_burial_mound', [[0, -0.8, 3.6], [0, 3.6, 1.6], ...[0, 1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => i / 10 * Math.PI * 2 + 0.3).filter(a => Math.abs(Math.sin(a) + 1) >= 0.25).map(a => [Math.cos(a) * 5, -(0.8 + Math.sin(a) * 5.6), 0.5] as [number, number, number])]);
      break;
    case 'crystals': model('lm_crystals', [[0, -0.8, 2.2]]); ring(3, 4.5, m.r - 0.5, [['rb_stone_l', 0.9], ['rock_c', 1.2]], 0.4, 1.0); break;
    case 'koboldcamp': model('lm_kobold_camp', [[0, -2.7, 2.0], [2.2, 1.4, 1.1], [-3.2, 0.2, 0.4]]); ring(3, 4.5, m.r - 0.5, [['mk_crate', MK], ['mk_barrel', MK], ['rb_iron', 0.9 * 1.4]], 0.4, 1.0); break;
    case 'mangrove': model('lm_mangrove', [[0, 0, 1.0]]); ring(4, 4.5, m.r - 0.5, [['sw_reed_3', 2.6], ['sw_mush_1', 3], ['sw_bush_3', 1.6]], 0, 1.0); break;
    case 'oozepit': model('lm_ooze_pit', [[0, 0, 2.6]]); ring(3, 5, m.r - 0.5, [['sw_reed_2', 2.6], ['hw_skull', HW]], 0, 1.0); break;
    case 'icespire': model('lm_ice_spire', [[0, -0.4, 2.2]]); ring(3, 4.5, m.r - 0.5, [['hw_bone_a', HW], ['rb_stone_l', 0.9]], 0.3, 1.0); break;
    case 'gnomedrill':
      model('lm_gnome_drill', [[0, 0, 0.8], [2.4, -1.6, 1.1], [-2.3, -0.9, 0.9], ...[0, 1, 2].map(i => [Math.cos(0.8 + i * Math.PI * 2 / 3) * 2, -Math.sin(0.8 + i * Math.PI * 2 / 3) * 2, 0.2] as [number, number, number])]);
      ring(4, 4.5, m.r - 0.5, [['lm_cog', 0.8], ['rb_iron', 0.9 * 1.4], ['mk_crate', MK]], 0.4, 1.0); break;
    case 'idolhead': model('lm_idol_head', [[0, 0, 2.3]]); ring(4, 4.5, m.r - 0.5, [['sw_palm_3', 2.2], ['sw_bush_4', 1.6], ['lm_tiki', 0.8]], 0.4, 1.0); break;
    case 'tarpit': model('lm_tar_pit', [[0, 0, 2.6]]); ring(3, 5, m.r - 0.5, [['lm_fern_low', 1.2], ['hw_bone_a', HW]], 0, 1.0); break;
    case 'fireplume':
      // (The volcano: solid across its body, its lava runnels and the pools at its foot its own; cooling rock round it.)
      model('lm_fire_plume', [[0, 0, 6.2], [3.4, 3.4, 3.2], [-3.4, 3.4, 3.2], [3.4, -3.4, 3.2], [-3.4, -3.4, 3.2], [0, 4.8, 3], [0, -4.8, 3], [4.8, 0, 3], [-4.8, 0, 3]]);
      ring(5, 10.5, m.r - 0.3, [['lm_obsidian_a', 0.8], ['lm_basalt', 0.7], ['lm_steam_vent', 0.9], ['cr_rock_c', 1.6]], 0.8, 1.0); break;
    case 'pylon': model('lm_crystal_pylon', [[0, 0, 1.2]]); ring(4, 4.5, m.r - 0.5, [['lm_shards_b', 0.7], ['lm_shards_a', 0.6], ['lm_fern_low', 1.1], ['lm_tree_fern', 1.0]], 0.4, 1.0); break;
    case 'oasis': model('lm_oasis', [[0, 0, 3.0], [-0.4, -4.4, 0.3], [-3.8, 2.2, 0.3], [-0.5, 4.4, 0.3]]); ring(3, 5.5, m.r - 0.5, [['sv_grass_b', 2.4], ['sv_acacia', 1.6], ['sv_bush', 1.2]], 0.3, 1.0); break;
    case 'ruins':
      model('lm_desert_ruins', [[-1.6, 0, 0.7], [1.6, 0, 0.7], [-4.4, -2.4, 0.6], [4.2, -2.6, 0.6], [-4.6, -5.0, 0.6], [4.4, -5.2, 0.6]]);
      ring(3, 6, m.r - 0.5, [['ds_cactus_4', 2], ['hw_skull', HW]], 0.3, 1.2); break;
    case 'hive':
      model('lm_hive', [[0, -0.8, 3.6], ...[0, 1, 2, 3, 4, 5, 6].map(i => [Math.cos(i / 7 * Math.PI * 2 + 0.2) * 5.6, -Math.sin(i / 7 * Math.PI * 2 + 0.2) * 5.6, 0.4] as [number, number, number])]);
      ring(4, 7, m.r - 0.5, [['lm_hive_spike', 1.2], ['lm_hive_spike', 0.8], ['hw_skull', HW]], 0.4, 1.0); break;
    case 'twilightcamp':
      model('lm_twilight_camp', [[Math.cos(Math.PI * 0.25) * 4, -Math.sin(Math.PI * 0.25) * 4, 1.6], [Math.cos(Math.PI * 0.75) * 4, -Math.sin(Math.PI * 0.75) * 4, 1.6], [Math.cos(Math.PI * 1.5 + 0.3) * 4.4, -Math.sin(Math.PI * 1.5 + 0.3) * 4.4, 1.6], [0, -0.4, 0.5]]);
      ring(3, 6, m.r - 0.5, [['mk_crate', MK], ['mk_barrel', MK], ['lm_hive_spike', 0.7]], 0.4, 1.0); break;
    case 'highkeep':
      model('lm_highkeep', [[0, -2.0, 2.6], ...[-1, 1].flatMap(s => [0, 1, 2, 3].map(j => [s * (3 + j * 1.6), -1.6, 0.8] as [number, number, number])), [-1.6, 4.5, 0.6], [1.6, 4.5, 0.6]]);
      ring(4, 7.5, m.r - 0.5, [['un_pine_2', 1.9], ['rubble_half', 0.6], ['lm_drystone', 1]], 0.5, 1.2); break;
    case 'stonecircle':
      model('lm_stone_circle', [[0, 0, 0.9], ...[0, 1, 2, 3, 4, 5, 6, 7, 8].map(i => [Math.cos(i / 9 * Math.PI * 2 + 0.2) * 4, -Math.sin(i / 9 * Math.PI * 2 + 0.2) * 4, 0.5] as [number, number, number])]);
      ring(3, 6.5, m.r - 0.5, [['un_pine_4', 1.8], ['f_rock_3_b', 0.9]], 0.4, 1.2); break;
    case 'trollterrace':
      model('lm_troll_terrace', [[-3, -0.6, 2.2], [3, -0.6, 2.2], [0, -1.6, 2.0], [-4.3, 2.6, 0.4], [4.3, 2.6, 0.4]]);
      ring(4, 7, m.r - 0.5, [['un_pine_1', 2.2], ['un_pine_3', 2.2], ['hw_post_skull', HW * 1.2]], 0.5, 1.2); break;
    case 'aerie':
      // (The aerie built into the foot of the crag: its rock and stairs behind, the nests on its ledges; feed troughs,
      // a hay pile and saddle racks out front.)
      model('lm_aerie', [[0, -5.6, 3.8], [-3.4, -5.0, 2.6], [3.6, -4.8, 2.6], [0.6, 0.2, 1.9], [-2.2, 1.6, 0.6], [3.4, 1.8, 0.8], [-4.2, 0.6, 0.5]]);
      ring(5, 7.5, m.r - 0.5, [['lm_haystack', 0.8], ['mk_barrel', MK], ['mk_crate', MK], ['f_rock_3_b', 1], ['hw_bone_a', HW]], 0.4, 1.1); break;
    case 'trollcamp':
      // (Thatched troll huts round a bonfire, skull posts at its way in, a drying rack and a totem.)
      put('lm_firepit', 0, 0, 1, 0.8, r() * 6.28);
      for (let k = 0; k < 4; k++) { const a = Math.PI * 0.5 + k * Math.PI / 3; put('lm_troll_hut', a, 6 + r() * 0.6, 0.95 + r() * 0.15, 1.7, f + a + Math.PI); }
      put('hw_post_skull', 0.5, 4.6, HW * 1.3, 0.3, f); put('hw_post_skull', -0.5, 4.6, HW * 1.3, 0.3, f);
      put('lm_totem', Math.PI, 3, 1, 0.4, f);
      ring(3, 7.5, m.r - 0.5, [['un_pine_1', 2.2], ['mk_pot', MK], ['hw_skull', HW]], 0.4, 1.4); break;
    case 'kodograve': model('lm_kodo_graveyard', [[0.5, -0.5, 1.6], [-3.2, 2.8, 1.2]]); ring(4, 6.5, m.r - 0.5, [['dl_rock_e', 2.4], ['dl_dead', 1.6], ['hw_ribcage', HW * 1.2]], 0.5, 1.0); break;
    case 'farmstead':
      // (The farmhouse back left, the windmill back right, the fenced wheat in front of it, haystacks and the pumpkin cart.)
      model('lm_farmstead', [[-3.2, -2.4, 2.9], [4.2, -3.2, 1.5], [4.4, 2.6, 1.9], [-6.4, 0.6, 0.9], [-6.0, -1.3, 0.8], [0.9, -4.6, 0.9], [-1.2, 2.8, 0.9]]);
      ring(4, 7.5, m.r - 0.3, [['hw_pumpkin', HW], ['sack', 1], ['f_bush_2_a', 1.2]], 0.3, 1.0); break;
    case 'raptornest': model('lm_raptor_nest', [[-2.4, -1.6, 1.8], [2.4, -1.8, 2.0], [0, -3.0, 2.2]]); ring(3, 5, m.r - 0.5, [['hw_bone_a', HW], ['sv_rock_e', 2.4], ['sv_tuft', FOREST_K * 1.2]], 0.3, 1.0); break;
    // The WoW zone census's (2026-12-16): each its own model (scripts/blender/lm_census*.py), solid where it stands.
    case 'windmill':
      model('lm_windmill', [[0, 0, 2.6], [1.4, 2.4, 0.6]]);
      ring(4, 6, m.r - 0.5, [['lm_haybale', 1], ['sack', 1], ['f_bush_2_a', 1.2], ['mk_barrel', MK]], 0.4, 1.0); break;
    case 'burntvillage':
      model('lm_burnt_village', [[-5, 2, 2.2], [1, 5.6, 2.4], [6, 1.4, 2.0], [0, -0.4, 1.0]]);
      ring(4, 9, m.r - 0.5, [['hw_dead_s', HW * 1.3], ['f_bush_2_a', 1.2], ['rubble_half', 0.6]], 0.4, 1.0); break;
    case 'gnollcamp':
      model('lm_gnoll_camp', [[0, 0, 0.8], [-2.65, -2.43, 1.4], [2.63, -2.46, 1.4], ...[0, 1, 2, 3, 4].map(i => { const a = Math.PI * (0.15 + 0.7 * i / 4); return [Math.cos(a) * 5.4, -Math.sin(a) * 5.4, 0.6] as [number, number, number]; })]);
      ring(3, 6.5, m.r - 0.5, [['f_bush_2_a', 1.2], ['hw_bone_a', HW], ['mk_crate', MK]], 0.4, 1.2); break;
    case 'lakekeep':
      model('lm_lake_keep', [[0, -4.2, 2.5], [-1.0, -1.9, 0.5], [1.0, -1.9, 0.5]]);
      ring(3, 7.5, m.r - 0.5, [['f_bush_2_a', 1.2], ['sw_reed_3', 2.4], ['mk_barrel', MK]], 0.4, 1.2); break;
    case 'orchard': {
      // (The press shed at the back, its yard of crates and the handcart in front; apple trees in rows either side and
      // behind, none in front where the boars root.)
      model('lm_orchard', [[-0.6, -2.6, 1.3], [0, -3.4, 1.6], [1.9, -2.8, 0.7], [-3.6, -0.2, 0.7], [2.2, 1.8, 0.8]]);
      for (const [lx, lz] of [[-6.5, 2.5], [-6.8, -1.5], [-7.0, -5.5], [-3.2, -6.8], [6.5, 2.2], [6.9, -1.8], [6.6, -5.8], [3.4, -7.4], [-10, 0.5], [-9.8, -4], [10, 0], [9.8, -4.2]] as const) {
        const a = Math.atan2(lx, lz), d = Math.hypot(lx, lz);
        put(r() < 0.5 ? 'lm_apple_tree' : 'lm_apple_tree_b', a + (r() - 0.5) * 0.05, d + (r() - 0.5) * 0.6, 0.92 + r() * 0.16, 0.45, r() * 6.28);
      }
      ring(3, 7, m.r - 0.5, [['lm_haybale', 1], ['f_bush_2_a', 1.2], ['sack', 1]], 0.4, 1.3); break;
    }
    case 'abbey':
      model('lm_abbey', [[0, -0.5, 2.6], [0, -3, 2.6], [0, -5.5, 2.6], [3.8, 0.6, 1.7], [-4.2, 2.6, 1.0], ...[-1, 1].flatMap(s => [2, 3.5, 5].map(x => [s * x, 4.8, 0.5] as [number, number, number]))]);
      ring(4, 8, m.r - 0.5, [['f_bush_2_a', 1.2], ['hw_gravestone', HW * 1.2], ['mk_barrel', MK]], 0.4, 1.2); break;
    case 'magetower':
      model('lm_mage_tower', [[0, 0, 2.3]]);
      ring(4, 5, m.r - 0.5, [['f_bush_2_a', 1.2], ['mk_crate', MK], ['rb_stone_l', 0.9]], 0.4, 1.2); break;
    case 'greatruin':
      model('lm_great_ruin', [...[-6, -3, 0, 3, 6].flatMap(x => [[x, -1.6, 1.8], [x, -4.2, 1.8]] as [number, number, number][])]);
      ring(4, 9, m.r - 0.5, [['rubble_half', 0.6], ['un_pine_2', 1.9], ['f_bush_2_a', 1.2]], 0.4, 1.2); break;
    case 'ogrecamp':
      model('lm_ogre_camp', [[0, -3.5, 3.2], [0, 1.4, 1.0]]);
      ring(4, 6.5, m.r - 0.5, [['hw_bone_a', HW], ['mk_barrel', MK], ['rb_logs', 1.2]], 0.4, 1.0); break;
    case 'colossi':
      model('lm_twin_colossi', [[-4.6, 0, 3.2], [4.6, 0, 3.2], [-3.6, -0.4, 2.4], [3.6, 0.4, 2.4]]);
      ring(4, 7.5, m.r - 0.5, [['f_rock_3_b', 1], ['un_pine_2', 1.9], ['f_bush_2_a', 1.2]], 0.4, 1.4); break;
    case 'dreamgate':
      model('lm_dream_gate', [[3.7, 3.7, 1.0], [-3.7, 3.7, 1.0], [3.7, -3.7, 1.0], [-3.7, -3.7, 1.0]]);
      ring(4, 7.5, m.r - 0.5, [['mw_mush', 2.4], ['f_bush_2_a', 1.2], ['mw_flower', 2.6]], 0, 1.2); break;
    case 'scourgespire':
      model('lm_scourge_ziggurat', [[0, 0, 4.6]]);
      ring(4, 7.5, m.r - 0.5, [['hw_skull', HW], ['hw_bone_a', HW], ['hw_post_skull', HW * 1.2]], 0.3, 1.0); break;
    case 'cauldron':
      model('lm_plague_cauldron', [[0, 0, 2.5], [3.5, -0.6, 1.2], [-3.1, 0.8, 0.6]]);
      ring(3, 5.5, m.r - 0.5, [['hw_skull', HW], ['mk_barrel', MK], ['hw_bone_a', HW]], 0.3, 1.0); break;
    case 'towngate':
      model('lm_town_gate', [[-6.8, 0, 1], [-5, 0, 1], [-2.6, -0.2, 1.6], [2.6, -0.2, 1.6], [5, 0, 1], [6.8, 0, 1]]);
      ring(4, 7.5, m.r - 0.5, [['rubble_half', 0.6], ['hw_dead_s', HW * 1.3], ['hw_skull', HW]], 0.3, 1.2); break;
    case 'herotomb':
      model('lm_hero_tomb', [[0, -1, 3.6], [0, 3.6, 0.8], [-3.4, 2.6, 0.4], [3.4, 2.6, 0.4]]);
      ring(4, 6.5, m.r - 0.5, [['f_bush_2_a', 1.2], ['hw_dead_s', HW * 1.3]], 0.3, 1.2); break;
    case 'necropolis':
      // (Overhead on its chains, over a ring of jagged rock round a blight pool nobody can walk into.)
      model('lm_necropolis', [[0, 0, 4.4]]);
      ring(3, 6.5, m.r - 0.5, [['hw_skull', HW], ['hw_bone_a', HW]], 0.3, 1.0); break;
    case 'arena':
      model('lm_troll_arena', [...Array.from({ length: 16 }, (_, i) => i / 16 * Math.PI * 2).filter(a => Math.abs(Math.atan2(Math.sin(a), Math.cos(a)) - Math.PI / 2) > 0.6).map(a => [Math.cos(a) * 8.9, Math.sin(a) * 8.9, 1.9] as [number, number, number])]);
      ring(4, 11, m.r - 0.3, [['sw_palm_3', 2.4], ['sw_bush_4', 1.6], ['lm_tiki', 0.8]], 0.4, 1.0); break;
    case 'huntcamp':
      model('lm_hunt_camp', [[-3, -2, 1.8], [3.2, -2, 1.8]]);
      ring(4, 6, m.r - 0.5, [['sw_palm_3', 2.4], ['sw_bush_4', 1.6], ['mk_crate', MK]], 0.4, 1.0); break;
    case 'loggingcamp':
      model('lm_logging_camp', [[0.2, -0.4, 1.6], [-1.8, -0.4, 1.2], [5.2, 3.1, 1.5], [-0.8, -2.2, 1.6], [3.8, -3.2, 1.8], [-3.8, 2.8, 1.0]]);
      ring(4, 8, m.r - 0.5, [['un_stump', 1.8], ['rb_logs', 1.2], ['sv_rock_e', 2.4]], 0.4, 1.0); break;
    case 'darkkeep':
      model('lm_dark_keep', [[0, -1.2, 5.0], [-3.5, 2, 2.2], [3.5, 2, 2.2]]);
      ring(4, 9, m.r - 0.5, [['hw_dead_s', HW * 1.3], ['hw_dead_l', HW * 1.3], ['hw_grave_broken', HW * 1.2]], 0.4, 1.0); break;
    case 'darkspire':
      model('lm_dark_spire', [[0, 0, 3.5], [-2, 6, 0.9], [2, 6, 0.9], [-5, 5.8, 1.2], [5, 5.8, 1.2], [4.2, 4.2, 0.5], [-4.2, 4.2, 0.5], [4.2, -4.2, 0.5], [-4.2, -4.2, 0.5]]);
      ring(4, 7.5, m.r - 0.5, [['hw_dead_s', HW * 1.3], ['hw_grave_broken', HW * 1.2]], 0.4, 1.2); break;
    case 'starfallruins':
      model('lm_highborne_ruins', [[3.6, -4.2, 2.0], [-3.2, -2.2, 0.9], [-2, -5.3, 0.5], [2, -5.3, 0.5]]);
      ring(4, 7, m.r - 0.5, [['mw_column', 1.0], ['mw_flower', 3], ['mw_bush', 1.2]], 0.3, 1.0); break;
    case 'glaive':
      model('lm_great_glaive', [[0, 0, 1.6]]);
      ring(4, 4.5, m.r - 0.5, [['mw_mush', 3], ['mw_flower', 3], ['mw_bush', 1.2]], 0.3, 1.0); break;
    case 'moontree':
      model('lm_moon_tree', [[0, 0, 2.8], [0, 2.9, 0.6]]);
      ring(4, 7, m.r - 0.5, [['mw_mush', 3], ['mw_flower', 3], ['mw_column', 1.0]], 0, 1.0); break;
    case 'scarabgate':
      model('lm_scarab_gate', [...[-8, -6, -4, -2, 0, 2, 4, 6, 8].map(x => [x, -2, 1.6] as [number, number, number]), [-1.9, 4.2, 0.4], [1.9, 4.2, 0.4]]);
      ring(4, 8, m.r - 0.5, [['lm_hive_spike', 1.0], ['ds_cactus_4', 2], ['hw_skull', HW]], 0.4, 1.0); break;
    case 'hourglass':
      model('lm_hourglass_cave', [[0, -3.6, 4.2], [-3.8, -2.5, 2.5], [3.8, -2.5, 2.5], [-1.9, 0, 0.6], [1.9, 0, 0.6], [0, -0.8, 1.2]]);
      ring(3, 7, m.r - 0.5, [['ds_cactus_4', 2], ['ds_grass_3', 2.4], ['hw_skull', HW]], 0.4, 1.0); break;
    case 'watchpost':
      model('lm_watch_post', [[0, 0, 2.0], ...[0, 1, 2, 3, 4].map(i => { const a = Math.PI * (0.05 + 0.9 * i / 4); return [Math.cos(a) * 4, -Math.sin(a) * 4, 0.4] as [number, number, number]; })]);
      ring(3, 6, m.r - 0.5, [['sv_grass_b', 2.4], ['sv_acacia', 1.4]], 0.4, 1.0); break;
    case 'hotsprings':
      model('lm_hot_springs', [[-0.8, -1.8, 2.2], [1.6, 0, 1.6]]);
      ring(4, 5, m.r - 0.5, [['lm_fern_low', 1.2], ['lm_tree_fern', 1.0], ['lm_steam_vent', 0.9]], 0.3, 1.0); break;
    case 'burntinn':
      model('lm_burnt_inn', [[-2, -1, 2.4], [2, -1, 2.4], [3.9, -1.4, 0.8], [2.6, 3, 0.8]]);
      ring(4, 7, m.r - 0.5, [['sw_reed_3', 2.6], ['sw_bush_3', 1.6], ['hw_dead_s', HW * 1.3]], 0.4, 1.0); break;
    case 'dragoncave':
      model('lm_dragon_cave', [[0, -3.5, 4.5], [-4.5, -2.5, 2.5], [4.5, -2.5, 2.5], [0, -1.2, 2.2]]);
      ring(3, 6.5, m.r - 0.5, [['hw_bone_a', HW], ['hw_skull', HW], ['sw_reed_3', 2.4]], 0.3, 1.0); break;
    case 'mountaingate':
      model('lm_mountain_gate', [...[-8, -6, -4, -2, 0, 2, 4, 6, 8].map(x => [x, -4.2, 2.6] as [number, number, number]), [0, -2.2, 4.5], [-4, 0.6, 1.4], [4, 0.6, 1.4]]);
      ring(3, 8, m.r - 0.5, [['rb_stone_l', 0.9], ['mk_barrel', MK]], 0.4, 1.4); break;
    case 'snowruins':
      model('lm_alterac_ruins', [[-3.2, -2.4, 2.0], [0.6, -3, 0.9], [2.4, -3, 0.9], [4.2, -3, 0.9]]);
      ring(3, 7, m.r - 0.5, [['rb_stone_l', 0.9], ['hw_bone_a', HW]], 0.3, 1.0); break;
    case 'frozenlake':
      model('lm_frozen_lake', [[-3, -3.6, 0.6], [-1, -4.4, 0.6], [1.8, -4.2, 0.6], [3.8, -2, 0.6], [-4.2, -0.6, 0.6], [1.2, 0.2, 0.8]]);
      ring(3, 8, m.r - 0.5, [['rb_stone_l', 0.9]], 0.3, 1.0); break;
    case 'icetrolls':
      // (The crag behind with the cave in it, a hut, the totem and the hide rack before it.)
      model('lm_ice_troll_den', [[0, -3.8, 4.2], [-3.6, -3.4, 2.2], [3.6, -3.4, 2.2], [-4.8, -1.6, 1.6], [4.8, -1.6, 1.6], [-4.6, 1.8, 1.8], [3.4, 2.4, 0.4], [5.4, -0.2, 0.6]]);
      ring(3, 7.5, m.r - 0.5, [['rb_stone_l', 0.9], ['hw_bone_a', HW]], 0.3, 1.0); break;
    case 'crusade':
      // (The tower at the back, the yard's walls round three sides, the gate open at the front, tents in the yard.)
      model('lm_crusade_bastion', [[0, -3.2, 2.5], ...[-3.6, -2, 0, 2].map(z => [-5.4, z, 0.5] as [number, number, number]), ...[-3.6, -2, 0, 2].map(z => [5.4, z, 0.5] as [number, number, number]),
        [-4.5, 2.2, 0.6], [-3.2, 2.2, 0.6], [-1.6, 2.2, 0.6], [1.6, 2.2, 0.6], [3.2, 2.2, 0.6], [4.5, 2.2, 0.6], [-3.4, -0.6, 1.4], [3.4, -0.8, 1.4]]);
      ring(3, 7.5, m.r - 0.5, [['mk_barrel', MK], ['rb_stone_l', 0.9]], 0.3, 1.2); break;
    case 'piratelanding':
      model('lm_pirate_landing', [[0, -2.2, 1.4], [0, -4, 1.4], [-5.6, -0.6, 0.8], [3.4, 1.6, 0.8], [-2.4, -3.6, 0.2], [2.7, -3.3, 0.9], [4.2, -1.6, 0.6]]);
      ring(3, 7, m.r - 0.5, [['pk_barrel', 1.3], ['lm_driftwood', 1], ['pk_rock_3', 1.6]], 0.3, 1.2); break;
    case 'slagpit':
      model('lm_slag_pit', [[0, 0, 5.2]]);
      ring(3, 7, m.r - 0.5, [['lm_obsidian_b', 0.7], ['lm_basalt', 0.6]], 1.0, 1.0); break;
    case 'blackcrag':
      // (The crag behind its lava moat, the chain bridge the only way across to its gate.)
      model('lm_black_crag', [[0, -3.4, 4.2], [0, -5.4, 3.0], ...Array.from({ length: 9 }, (_, i) => Math.PI * (1.1 + 0.8 * i / 8)).filter(a => Math.abs(Math.cos(a)) > 0.3).map(a => [Math.cos(a) * 4, -(2.4 + Math.sin(a) * 4), 1.3] as [number, number, number])]);
      ring(3, 7.5, m.r - 0.5, [['lm_obsidian_a', 0.8], ['lm_basalt', 0.7]], 1.0, 1.2); break;
    case 'ashpillar':
      model('lm_ash_pillar', [[0, 0, 2.6]]);
      ring(4, 5, m.r - 0.5, [['lm_obsidian_b', 0.6], ['lm_basalt', 0.6]], 0.8, 1.0); break;
    case 'searuins':
      model('lm_sea_ruins', [[-3.8, 0, 0.6], [-1.8, -3.2, 0.6], [1.8, -3.2, 0.6], [3.8, 0, 0.6], [3.8, -3.4, 0.6]]);
      ring(4, 7, m.r - 0.5, [['lm_seaweed', 1.2], ['lm_driftwood', 1], ['pk_rock_3', 1.6]], 0, 1.0); break;
    case 'lighthouse':
      model('lm_lighthouse', [[0, 0, 3.0], [3.8, 1.6, 1.6]]);
      ring(3, 6, m.r - 0.5, [['lm_driftwood', 1], ['lm_crabpot', 1], ['pk_rock_3', 1.6]], 0.3, 1.0); break;
    case 'sharkarch':
      model('lm_shark_arch', [[-4.4, -0.4, 1.6], [4.4, -0.4, 1.6]]);
      ring(3, 6.5, m.r - 0.5, [['pk_barrel', 1.3], ['lm_crabpot', 1], ['lm_seaweed', 1]], 0.3, 1.2); break;
    case 'shadowhold':
      model('lm_shadow_hold', [[-2.5, -2.2, 2.6], [2.5, -2.2, 2.6], [-4.2, 0.6, 1.1], [4.2, 0.6, 1.1]]);
      ring(4, 7, m.r - 0.5, [['fw_dead_s', 1.2], ['fw_mush', 2.6], ['hw_skull', HW]], 0.3, 1.0); break;
    case 'violetdome':
      model('lm_violet_dome', [[0, -1.4, 1.0], [-2.6, 0.6, 1.0], [2.8, 0.2, 1.0], ...Array.from({ length: 12 }, (_, i) => i / 12 * Math.PI * 2).filter(a => Math.abs(Math.sin(a) + 1) >= 0.3).map(a => [Math.cos(a) * 7.2, -Math.sin(a) * 7.2, 1.5] as [number, number, number])]);
      ring(3, 9.5, m.r - 0.3, [['un_pine_2', 1.9], ['f_rock_3_b', 0.9]], 0.4, 1.4); break;
    case 'digsite':
      model('lm_dig_site', [[0, -3, 2.0], [2.6, 0.6, 0.6], [-3.4, 2, 1.2], [-1.4, 3.2, 0.6]]);
      ring(3, 7, m.r - 0.5, [['sv_rock_e', 2.4], ['rb_stone_l', 0.9]], 0.4, 1.0); break;
    case 'greatlift':
      model('lm_great_lift', [...[0, 1, 2, 3, 4, 5, 6].map(i => [-7.2 + i * 2.4, -3.6, 2.2] as [number, number, number]), [0, -1.2, 2.0]]);
      ring(3, 7, m.r - 0.5, [['sv_rock_e', 2.4], ['mk_crate', MK]], 0.4, 1.4); break;
    case 'racetrack':
      model('lm_racetrack', [[-1.6, -7, 1.4], [1.6, -7, 1.4], [-4, 0.5, 0.8], [-4, -0.8, 0.8]]);
      ring(3, 9.3, m.r - 0.2, [['sv_rock_e', 2.0], ['mk_barrel', MK]], 0.4, 1.2); break;
  }
  return out;
}

/** The Highbough Wilds' landmarks, built from the town's and the forest's own pieces (no model of their own): `put` as markProps's. */
function forestMark(m: Mark, r: () => number): Prop[] {
  const out: Prop[] = [], S = TOWN_SCALE, f = m.rot;
  const at = (a: number, d: number) => ({ x: m.x + Math.sin(f + a) * d, z: m.z + Math.cos(f + a) * d });
  const put = (kind: string, a: number, d: number, scale: number, rad: number, rot = f + a, sy?: number) => out.push({ kind, ...at(a, d), rot, scale, r: rad, ...(sy ? { sy } : {}) });
  const colour = ['blue', 'red', 'green', 'yellow'][Math.floor(r() * 4)];
  if (m.kind === 'mill') {
    // The lumber mill, with log piles and lumber stacked beside it, a barrow, and the stumps of the trees it felled.
    put(`t_lumbermill_${colour}`, 0, 0, S, 2.6, f);
    for (const a of [1.6, 2.0, -1.7]) { const logs = r() < 0.5; put(logs ? 'rb_logs' : 't_lumber', a, 5 + r(), logs ? 0.9 * 1.4 : S, 0.6, r() * 6.28); }
    put('t_wheelbarrow', -1.1, 5.2, S, 0, r() * 6.28);
    put('lumber', 2.6, 6, 5, 0.5, r() * 6.28);
    for (let k = 0; k < 7; k++) put('un_stump', r() * 6.28, 8 + r() * 4, 2 * (0.9 + r() * 0.3), 0.5, r() * 6.28);
  } else if (m.kind === 'tower') {
    // The abandoned tower: tall and dark among its own fallen stones, a broken wall round it.
    put(`t_tower_${colour}`, 0, 0, S * 1.25, 2.2, r() * 6.28);
    for (let k = 0; k < 9; k++) {
      const a = Math.PI * 0.35 + k / 8 * Math.PI * 1.3; // (open toward the front)
      if (r() < 0.25) continue;
      put(r() < 0.55 ? 'wall_broken' : 'rubble_half', a, 7 + r() * 0.8, k % 2 ? 0.75 : 0.75 * 0.8, 1.2, -(f + a));
    }
    for (let k = 0; k < 4; k++) put('rubble_half', r() * 6.28, 3.5 + r() * 2, 0.5, 0, r() * 6.28);
    put('bones_sword', 0.6, 4, 0.6, 0, r() * 6.28);
  } else {
    // The standing stones: a ring of tall, narrow rocks (the Forest Nature Pack's tallest), open toward the front.
    for (let k = 0; k < 9; k++) {
      const a = k / 9 * Math.PI * 2 + 0.35;
      if (Math.abs(Math.sin(a / 2)) < 0.2) continue; // (the way in)
      put(['f_rock_1_n', 'f_rock_1_o', 'f_rock_1_p', 'f_rock_1_q'][k % 4], a, 7.5, FOREST_K * (1.1 + r() * 0.2), 1.1, r() * 6.28, 1.3);
    }
    for (let k = 0; k < 5; k++) put(`f_rock_2_${'abcdefgh'[Math.floor(r() * 8)]}`, r() * 6.28, r() * 4, FOREST_K * 1.6, 0, r() * 6.28);
  }
  return out;
}
