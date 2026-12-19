// Loads the GLB models once, then hands out animated copies: each with its own mixer, clip actions and materials
// (so one enemy can flash white without the others).
import * as THREE from 'three';
import { isCaster, type ClassId } from '../engine/loot';
import type { RaceId } from './races';
import { GLTFLoader, type GLTF } from 'three/addons/loaders/GLTFLoader.js';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { tessellateScene } from './tessellate';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { figureHeights, paintFigure } from './paint';
import { asset } from './asset';

export type ModelKey = FolkKey | 'sailback' | 'blackwyrm' | 'deadfurbolg' | 'frostsaber' | 'blackflamecaller' | 'blackdrakonid' | 'blackdrake' | 'blackwhelp' | 'shadowmage' | 'footpad' | 'jadeooze' | 'fencreeper' | 'crusader' | 'inquisitor' | 'buccaneer' | 'magus' | 'cryptfiend' | 'mossflayer' | 'plaguehound' | 'trogg' | 'troggcaster' | 'dreadlord' | 'grub' | 'grubdevourer' | 'abomination' | 'abomspewer' | 'imp' | 'infernal' | 'imp' | 'voidwalker' | 'gargoyle' | 'felguard' | 'pactwarlock' | 'pactenforcer' | 'succubus' | 'chimaera' | HeroKey | 'treant' | 'tarbeast' | 'bogbeast' | 'treantcaster' | 'faerie' | 'shredder' | 'banshee' | 'apparition' | 'pterrordax' | 'owl' | 'chimaera' | 'kodo' | 'thunderlizard' | 'lion' | 'lioness' | 'hyena' | 'chimaera' | 'dryad' | 'dryadthorn' | 'harvestgolem' | 'harvestwatcher' | 'moonkin' | 'moonkincaster' | 'owlbeast' | 'nightwing' | 'windserpent' | 'skycoil' | 'vulture' | 'roc' | 'gravewarden' | 'plaguebrewer' | 'necromancer' | 'deathstalker' | 'tauren' | 'taurencaster' | 'furbolg' | 'furbolgshaman' | 'bear' | 'plaguebear' | 'plagueboar' | 'gryphon' | 'tiger' | 'panther' | 'hippogryph' | 'worg' | 'worgen' | 'worgencaster' | 'felhound' | 'scorpid' | 'serpent' | 'silithid' | 'silithidreaver' | 'silithidwasp' | 'crab' | 'turtle' | 'makrura' | 'makrurabrute' | 'crocolisk' | 'basilisk' | 'gorilla' | 'silverback' | 'satyr' | 'satyrcaster' | 'satyrrogue' | 'nightelf' | 'nightelfdruid' | 'whelp' | 'drake' | 'golemling' | 'golem' | 'airelemental' | 'waterelemental' | 'rockelemental' | 'giant' | 'witch' | 'bull' | 'boar' | 'strider' | 'armabee' | 'tribal' | 'monkroose' | 'birb' | 'orc' | 'stag' | 'fox' | 'raptor' | 'ooze' | 'spikeooze' | 'tarooze' | 'mushnub' | 'mushbrute' | 'mirefin' | 'ghost' | 'wraith' | 'knight' | 'rogue' | 'mage' | 'horse' | 'goblin' | 'wolf' | 'rat' | 'spider' | 'spiderlurker' | 'wasp' | 'snake' | 'frog' | 'zombie' | 'bandit' | 'woodbandit' | 'banditmage' | 'ogre' | 'ogremage' | 'bat' | 'thornhulk' | 'prickling' | 'snowling' | 'canyonwolf' | 'silvermane' | 'raider' | 'yeti' | 'sporeking' | 'bogtyrant' | 'sandreaver' | 'rimefiend' | 'minion' | 'brute' | 'archer' | 'skelmage' | 'blade' | 'axe' | 'crossbow' | 'staff' | 'arrow' | 'harpy' | 'velociraptor' | 'trex' | 'triceratops' | 'stegosaurus' | 'parasaurolophus' | 'apatosaurus' | 'corsair' | 'finback' | 'jawbrute' | 'drowned' | 'gunner' | 'tentacle' | 'redgale' | 'naga' | 'kobold' | 'murloc' | 'tideseer' | 'nagacaster' | 'rockcaller' | 'quilboar' | 'earthcaller' | 'harpycaster' | 'drakonid' | 'drakonidcaster' | 'ironguard' | 'firebinder' | 'centaur' | 'centaurcaster' | 'centaurbrute' | 'wyrm' | 'gnoll' | 'gnollmystic' | 'gnollbrute' | 'gnome' | 'sparkwright' | 'radguard' | 'ghoul' | 'orccaster' | 'goblincaster' | 'hobgoblin' | TrollKey;
const KEYS: ModelKey[] = ['sailback', 'crusader', 'inquisitor', 'buccaneer', 'magus', 'bogbeast', 'tarbeast', 'cryptfiend', 'mossflayer', 'plaguehound', 'trogg', 'troggcaster', 'dreadlord', 'grub', 'abomination', 'abomspewer', 'imp', 'infernal', 'imp', 'voidwalker', 'gargoyle', 'tarbeast', 'felguard', 'pactwarlock', 'pactenforcer', 'hyena', 'succubus', 'lioness', 'apparition', 'chimaera', 'treant', 'treantcaster', 'faerie', 'shredder', 'banshee', 'pterrordax', 'owl', 'chimaera', 'kodo', 'thunderlizard', 'serpent', 'lion', 'chimaera', 'silithid', 'silithidreaver', 'silithidwasp', 'dryad', 'harvestgolem', 'harvestwatcher', 'moonkin', 'moonkincaster', 'makrura', 'makrurabrute', 'gryphon', 'windserpent', 'crab', 'crocolisk', 'vulture', 'bear', 'tiger', 'hippogryph', 'worg', 'felhound', 'worgen', 'worgencaster', 'satyr', 'satyrcaster', 'satyrrogue', 'furbolg', 'furbolgshaman', 'gravewarden', 'plaguebrewer', 'necromancer', 'deathstalker', 'tauren', 'taurencaster', 'nightelf', 'nightelfdruid', 'whelp', 'drake', 'golemling', 'golem', 'airelemental', 'waterelemental', 'rockelemental', 'giant', 'witch', 'bull', 'boar', 'strider', 'armabee', 'tribal', 'monkroose', 'birb', 'orc', 'stag', 'fox', 'raptor', 'ooze', 'spikeooze', 'mushnub', 'mushbrute', 'mirefin', 'ghost', 'wraith', 'knight', 'rogue', 'mage', 'horse', 'goblin', 'wolf', 'rat', 'spider', 'spiderlurker', 'wasp', 'snake', 'frog', 'zombie', 'woodbandit', 'banditmage', 'ogre', 'ogremage', 'bat', 'thornhulk', 'prickling', 'snowling', 'raider', 'yeti', 'sporeking', 'bogtyrant', 'sandreaver', 'rimefiend', 'minion', 'brute', 'archer', 'skelmage', 'blade', 'axe', 'crossbow', 'staff', 'arrow', 'harpy', 'trex', 'triceratops', 'stegosaurus', 'parasaurolophus', 'apatosaurus', 'corsair', 'finback', 'jawbrute', 'drowned', 'gunner', 'tentacle', 'redgale', 'naga', 'kobold', 'murloc', 'tideseer', 'nagacaster', 'rockcaller', 'quilboar', 'earthcaller', 'harpycaster', 'drakonid', 'drakonidcaster', 'ironguard', 'firebinder', 'centaur', 'centaurcaster', 'centaurbrute', 'wyrm', 'gnoll', 'gnollmystic', 'gnollbrute', 'gnome', 'sparkwright', 'radguard', 'ghoul', 'orccaster', 'troll', 'trollaxe', 'trollhexer', 'goblincaster', 'hobgoblin', 'scorpid', 'basilisk', 'turtle', 'gorilla', 'silverback'];
/** The heroes of the other races: each class's model rebuilt as that race (scripts/blender/race.py), loaded only for
 *  the character being played (loadModels' `extra`). */
type HeroKey = `${'knight' | 'rogue' | 'mage'}_${Exclude<RaceId, 'human'>}`;
/** Height in metres each model is scaled to. */
const HEIGHT: Partial<Record<ModelKey, number>> = { sailback: 2.2, deadfurbolg: 2.3, frostsaber: 1.5, blackflamecaller: 2.6, blackdrakonid: 2.6, blackdrake: 4.0, blackwhelp: 1.5, shadowmage: 1.85, footpad: 1.85, jadeooze: 1.45, fencreeper: 3.0, icetroll: 2.5, icetrollhexer: 2.6, crusader: 1.88, inquisitor: 1.88, buccaneer: 1.85, magus: 1.85, cryptfiend: 1.9, mossflayer: 2.4, mosscannibal: 2.6, plaguehound: 1.4, trogg: 1.75, troggcaster: 1.75, dreadlord: 3.7, grub: 0.6, grubdevourer: 0.9, abomination: 3.0, abomspewer: 3.0, imp: 0.9, voidwalker: 2.5, gargoyle: 2.6, pactwarlock: 1.88, pactenforcer: 1.9, knight_dwarf: 1.6, rogue_dwarf: 1.55, mage_dwarf: 1.6, knight_nightelf: 2.1, rogue_nightelf: 2.0, mage_nightelf: 2.05, knight_deathless: 1.88, rogue_deathless: 1.8, mage_deathless: 1.88, knight_orc: 2.0, rogue_orc: 1.85, mage_orc: 1.88, knight_troll: 2.15, rogue_troll: 2.0, mage_troll: 2.0, knight_gnome: 1.45, rogue_gnome: 1.4, mage_gnome: 1.45, knight_tauren: 2.4, rogue_tauren: 2.25, mage_tauren: 2.3, tarbeast: 3.0, bogbeast: 2.4, treant: 2.5, treantcaster: 3.4, faerie: 1.25, shredder: 2.9, banshee: 2.3, apparition: 2.5, pterrordax: 1.7, owl: 1.5, chimaera: 2.6, kodo: 3.2, thunderlizard: 2.7, lion: 1.25, lioness: 1.1, hyena: 1.3, silithid: 0.85, silithidreaver: 1.15, silithidwasp: 2.4, dryad: 2.5, dryadthorn: 2.5, harvestgolem: 2.6, harvestwatcher: 2.9, moonkin: 2.9, moonkincaster: 2.9, owlbeast: 3.4, makrura: 1.5, makrurabrute: 2.35, windserpent: 3.3, skycoil: 4.4, crab: 0.5, vulture: 2.0, roc: 3.1, bear: 1.75, plaguebear: 1.75, plagueboar: 1.6, gryphon: 2.5, tiger: 1.5, panther: 1.45, hippogryph: 2.9, worg: 1.95, felhound: 2.8, worgen: 2.45, worgencaster: 2.45, gnome: 1.2, sparkwright: 1.2, radguard: 1.35, gravewarden: 1.85, plaguebrewer: 1.85, necromancer: 2.4, deathstalker: 1.8, tauren: 2.7, taurencaster: 2.7, satyr: 2.3, satyrcaster: 2.3, satyrrogue: 2.25, succubus: 2.3, felguard: 2.8, furbolg: 2.3, furbolgshaman: 2.6, ghoul: 1.85, nightelf: 1.9, nightelfdruid: 1.9, troll: 2.5, trollaxe: 2.5, trollhexer: 2.6, foresttroll: 2.5, foresttrollaxe: 2.5, sandtroll: 2.5, sandtrollhexer: 2.6, gnoll: 1.7, gnollmystic: 2.18, gnollbrute: 1.95, whelp: 1.5, drake: 4.0, drakonid: 2.6, drakonidcaster: 2.6, ironguard: 1.55, firebinder: 1.75, centaur: 2.6, centaurcaster: 2.5, centaurbrute: 2.75, wyrm: 3.4, golemling: 2.3, golem: 3.0, infernal: 4.4, airelemental: 2.5, waterelemental: 2.5, rockelemental: 2.7, giant: 4.2, witch: 1.85, bull: 2.0, boar: 1.6, strider: 2.3, armabee: 1.2, tribal: 1.9, monkroose: 2.5, birb: 1.2, orc: 2.3, orccaster: 2.3, stag: 2.4, fox: 0.75, raptor: 2.1, ooze: 1.45, tarooze: 1.6, spikeooze: 1.0, mushnub: 0.9, mushbrute: 2.0, mirefin: 1.85, ghost: 1.6, wraith: 1.4, wolf: 1.45, rat: 0.75, spider: 0.95, basilisk: 1.6, scorpid: 1.15, turtle: 1.6, crocolisk: 0.8, spiderlurker: 0.85, wasp: 1.1, snake: 0.62, serpent: 2.6, frog: 0.8, zombie: 2.35, bandit: 1.85, woodbandit: 1.85, banditmage: 1.85, ogre: 3.4, ogremage: 3.4, bat: 1.75, nightwing: 2.5, thornhulk: 2.5, prickling: 0.95, snowling: 0.95, canyonwolf: 1.45, silvermane: 1.5, raider: 1.9, yeti: 2.8, gorilla: 1.3, silverback: 1.6, archer: 1.91, skelmage: 2.43, knight: 1.9, rogue: 1.82, mage: 1.9, horse: 2.0, goblin: 1.6, goblincaster: 1.6, hobgoblin: 2.05, minion: 1.91, brute: 2.4, harpy: 2.45, harpycaster: 2.94, naga: 2.75, nagacaster: 2.45, kobold: 1.75, murloc: 1.8, tideseer: 1.8, rockcaller: 1.75, quilboar: 2.2, earthcaller: 2.6,
  velociraptor: 1.95, trex: 4.2, triceratops: 1.9, stegosaurus: 2.3, parasaurolophus: 2.4, apatosaurus: 4.6, corsair: 1.85, finback: 1.85, jawbrute: 2.5, drowned: 1.8, gunner: 1.55, tentacle: 3.6 };

/** The trolls: three models (the headhunter, the axe thrower, the witch doctor) and the forest and sand tribes, drawn
 *  as those models with their atlas swapped for the tribe's (TINTS). */
type TrollKey = 'icetroll' | 'icetrollhexer' | 'troll' | 'trollaxe' | 'trollhexer' | 'foresttroll' | 'foresttrollaxe' | 'foresttrollhexer' | 'sandtroll' | 'sandtrollhexer' | 'mosscannibal';
/** Models that are another model in other colours: its GLB, its atlas swapped for models/<tex>.webp (painted on the
 *  same layout: scripts/blender/troll.py writes them, scripts/build-models.mjs converts them). */
const TINTS: Partial<Record<ModelKey, { from: ModelKey; tex: string }>> = {
  grubdevourer: { from: 'grub', tex: 'grub-devourer' }, // (the haunted woods' Charnel Devourer: the grub in amber and blood-brown, drawn bigger)
  owlbeast: { from: 'moonkin', tex: 'moonkin-owlbeast' }, // (the plains highlands' Highland Owlbeast: the moonkin in the Hinterlands' red and black, drawn bigger)
  plaguebear: { from: 'bear', tex: 'bear-plagued' }, // (the haunted woods' Blightfur Grizzly: the grizzly sickly mauve, sores, gashes)
  plagueboar: { from: 'boar', tex: 'boar-plagued' }, // (the haunted woods' Blightback Swine: the boar corpse-grey, ribs bare, sores)
  panther: { from: 'tiger', tex: 'panther' }, // (the jungle's Duskclaw Panther: the big cat in its panther coat)
  foresttroll: { from: 'troll', tex: 'troll-forest' }, foresttrollaxe: { from: 'trollaxe', tex: 'troll-forest' }, foresttrollhexer: { from: 'trollhexer', tex: 'troll-forest' },
  bandit: { from: 'woodbandit', tex: 'human-sand' }, // (the desert's Dune Bandits: the Redmask Cutthroat in sand colours)
  canyonwolf: { from: 'wolf', tex: 'wolf-canyon' }, // (the red canyons' Canyon Wolf: the Timber Wolf in light brown)
  silvermane: { from: 'wolf', tex: 'wolf-silvermane' }, // (the Hinterlands' Silvermane Wolf, in the plains' highlands for now: the Timber Wolf in silver-white)
  velociraptor: { from: 'raptor', tex: 'raptor-jungle' }, // (the jungle's: the raptor in green, rust stripes)
  mosscannibal: { from: 'trollhexer', tex: 'troll-moss' }, // (the haunted woods' Mossrot Cannibal: the witch doctor yellow-green, crimson crest, rust cloth)
  sandtroll: { from: 'troll', tex: 'troll-sand' }, sandtrollhexer: { from: 'trollhexer', tex: 'troll-sand' },
  icetroll: { from: 'troll', tex: 'troll-ice' }, icetrollhexer: { from: 'trollhexer', tex: 'troll-ice' }, // (Dun Khaldar's Icetusk tribe: the trolls in deep cobalt, navy crests, plum cloth, frost-white trim)
  tarooze: { from: 'ooze', tex: 'ooze-tar' }, // (the swamp's Tar Ooze: the Bog Ooze black, banded silver)
  nightwing: { from: 'bat', tex: 'bat-pallid' }, // (the cave's Pallid Nightwings: the bat in ash grey and pale pink, drawn bigger)
  roc: { from: 'vulture', tex: 'vulture-roc' },
  dryadthorn: { from: 'dryad', tex: 'dryad-moss' }, // (Moonwood's Grovewild Thornguard: the Spearmaiden in moss green, as Maraudon's dryads)
  skycoil: { from: 'windserpent', tex: 'windserpent-cloud' }, // (the red canyons' elder wind serpents: lilac and white, drawn bigger) // (the desert's rocs: the vulture in crimson, drawn bigger)
  fencreeper: { from: 'tarbeast', tex: 'tarbeast-fen' }, // (Sludgeroot Creeper: the tarbeast re-coloured, 2026-12-17)
  jadeooze: { from: 'ooze', tex: 'ooze-jade' }, // (Emerald Ooze: the ooze re-coloured, 2026-12-17)
  footpad: { from: 'woodbandit', tex: 'human-syndicate' }, // (Blackveil Footpad: the woodbandit re-coloured, 2026-12-17)
  shadowmage: { from: 'banditmage', tex: 'human-syndicate-mage' }, // (Blackveil Mystic: the banditmage re-coloured, 2026-12-17)
  blackwhelp: { from: 'whelp', tex: 'whelp-black' }, // (Blackscale Whelp: the whelp re-coloured, 2026-12-17)
  blackdrake: { from: 'drake', tex: 'drake-black' }, // (Blackscale Drake: the drake re-coloured, 2026-12-17)
  blackdrakonid: { from: 'drakonid', tex: 'drakonid-black' }, // (Blackscale Broodguard: the drakonid re-coloured, 2026-12-17)
  blackflamecaller: { from: 'drakonidcaster', tex: 'drakonidcaster-black' }, // (Blackscale Flamecaller: the drakonidcaster re-coloured, 2026-12-17)
  frostsaber: { from: 'tiger', tex: 'bigcat-frost' }, // (Icepelt Sabercat: the tiger re-coloured, 2026-12-17)
  deadfurbolg: { from: 'furbolg', tex: 'furbolg-deadwood' }, // (Rotpelt Furbolg: the furbolg re-coloured, 2026-12-17)
  blackwyrm: { from: 'wyrm', tex: 'wyrm-black' }, // (the Ashen Steppes' Ember Wyrm black, to match his brood: Steve 2026-12-17)
};

const loaded = new Map<ModelKey, GLTF>();
/** The townsfolk: loaded when a run starts (not with the rest, to keep the first load short). */
export type FolkKey = RaceFolk | DressedFolk;
/** The other Alliance races' heroes as quest givers (the races' figures without weapons: scripts/build-models.mjs). */
type RaceFolk = `folk_${'knight' | 'rogue' | 'mage'}_${'dwarf' | 'gnome' | 'nightelf'}` | 'folk_mage_human';
/** The townsfolk in medieval clothes (scripts/blender/townsfolk.py): an outfit on a race's figure. */
type DressedFolk = `folk_${'man' | 'worker' | 'cook' | 'elder' | 'guard' | 'goodwife' | 'woman' | 'lady' | 'lass'}_${'human' | 'dwarf' | 'gnome' | 'nightelf'}`;
/** How tall each race's townsfolk stand (m): their heroes' heights. */
export const FOLK_HEIGHT: Record<string, number> = { dwarf: 1.6, gnome: 1.45, nightelf: 2.0 };
const folkLoads = new Map<FolkKey, Promise<void>>();
/** Load the townsfolk models a town needs (each once). */
export function loadFolk(_base: string, keys: FolkKey[]): Promise<void> {
  return Promise.all([...new Set(keys)].map(k => {
    let p = folkLoads.get(k);
    if (!p) {
      p = gltfLoader.loadAsync(asset(`models/${k}.glb`)).then(g => {
        for (const clip of g.animations) clip.tracks = clip.tracks.filter(tr => !/^head\.scale$/i.test(tr.name)); // (as the heroes')
        figureHeights(g.scene);
        loaded.set(k, g);
      }).catch(() => { folkLoads.delete(k); });
      folkLoads.set(k, p);
    }
    return p;
  })).then(() => undefined);
}

/** Less chunky than the packs' own proportions: smaller heads, and bodies a little taller and slimmer. */
export const PROPORTIONS = { head: 0.65, tall: 1.06, slim: 0.9 };
const CHARACTERS: ModelKey[] = ['crusader', 'inquisitor', 'buccaneer', 'magus', 'dreadlord', 'pactwarlock', 'pactenforcer', 'knight_dwarf', 'rogue_dwarf', 'mage_dwarf', 'knight_nightelf', 'rogue_nightelf', 'mage_nightelf', 'knight_deathless', 'rogue_deathless', 'mage_deathless', 'knight_orc', 'rogue_orc', 'mage_orc', 'knight_troll', 'rogue_troll', 'mage_troll', 'knight_gnome', 'rogue_gnome', 'mage_gnome', 'knight_tauren', 'rogue_tauren', 'mage_tauren', 'banshee', 'dryad', 'dryadthorn', 'satyr', 'satyrcaster', 'satyrrogue', 'succubus', 'gravewarden', 'plaguebrewer', 'necromancer', 'deathstalker', 'knight', 'rogue', 'mage', 'harpy', 'harpycaster', 'nagacaster', 'zombie', 'centaur', 'woodbandit', 'banditmage', 'bandit', 'nightelf', 'nightelfdruid', 'centaurcaster', 'centaurbrute', 'footpad', 'shadowmage']; // (the naga has a reptile's head of his own, not one to rescale; his caster, a siren, has the Rogue's)

/** Every model's GLB, loaded once (and its tinted copies made once their source and atlas are in). */
const gltfLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const loads = new Map<ModelKey, Promise<void>>();
const tintTextures = new Map<string, Promise<THREE.Texture>>();
function loadOne(k: ModelKey): Promise<void> {
  let p = loads.get(k);
  if (p) return p;
  const t = TINTS[k];
  p = t ? loadOne(t.from).then(async () => {
    // The tinted ones: the source's scene copied, each textured material given the tribe's atlas.
    if (!tintTextures.has(t.tex)) tintTextures.set(t.tex, new THREE.TextureLoader().loadAsync(asset(`models/${t.tex}.webp`)));
    const tex = await tintTextures.get(t.tex)!, src = loaded.get(t.from)!, scene = cloneSkinned(src.scene);
    scene.traverse(o => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      const swap = (x: THREE.Material) => {
        const c = (x as THREE.MeshStandardMaterial).clone(), map = c.map;
        if (map) { const tx = tex.clone(); tx.flipY = map.flipY; tx.colorSpace = map.colorSpace; tx.wrapS = map.wrapS; tx.wrapT = map.wrapT; tx.channel = map.channel; tx.needsUpdate = true; c.map = tx; }
        return c;
      };
      m.material = Array.isArray(m.material) ? m.material.map(swap) : swap(m.material);
    });
    loaded.set(k, { ...src, scene: scene as THREE.Group });
  }) : gltfLoader.loadAsync(asset(`models/${k}.glb`)).then(g => {
    // The head's size is ours to set (PROPORTIONS), so drop the clips' scale keys for the head bone.
    for (const clip of g.animations) clip.tracks = clip.tracks.filter(tr => !/^head\.scale$/i.test(tr.name));
    // (The Warrior's plate sets, the Hunter's leather and the Mage's cloth, every class's in the model: hidden until worn, src/ui/gearLook.ts.)
    g.scene.traverse(o => { if (/^(plate|leather|cloth)\d_/.test(o.name)) o.visible = false; });
    figureHeights(g.scene); // (for the painted grain and shading: paint.ts)
    loaded.set(k, g);
  });
  p = p.catch(() => { loads.delete(k); }); // (offline or a bad fetch: asked for again next time it's wanted)
  loads.set(k, p);
  return p;
}

/** What has to be in before anything's drawn: the heroes, their weapons, the horse and the gryphon. */
const CORE: ModelKey[] = ['knight', 'rogue', 'mage', 'horse', 'gryphon', 'blade', 'axe', 'crossbow', 'staff', 'arrow'];
/** Is this model in, to draw now? */
export const ready = (k: ModelKey) => loaded.has(k);
/** Ask for models (each once): those not in yet are fetched ahead of the rest. */
export const request = (keys: ModelKey[]) => Promise.all([...new Set(keys)].map(loadOne)).then(() => undefined);

/** Load the models. With `need` (the game's own start: Steve 2026-12-18, the loading screen took too long) only the core,
 *  the heroes in `extra` and the `need`ed ones (the mobs where he is) are waited for; every other model follows in the
 *  background, a few at a time, and one wanted before then (a mob coming into view) is fetched at once (`request`):
 *  until it's in, it isn't drawn. Without `need` (the showcase, the clip checker) everything's waited for. */
export async function loadModels(_base: string, onProgress?: (done: number, total: number) => void, extra: ModelKey[] = [], need?: ModelKey[]) {
  const all = [...new Set([...KEYS, ...(Object.keys(TINTS) as ModelKey[])])];
  const first = need ? [...new Set([...CORE, ...extra, ...need])] : [...new Set([...all, ...extra])];
  let done = 0;
  await Promise.all(first.map(k => loadOne(k).then(() => onProgress?.(++done, first.length))));
  if (!need) return;
  // The rest, a few at a time, so they don't hold up the frames.
  const rest = all.filter(k => !loads.has(k));
  const next = (): Promise<void> => { const k = rest.shift(); return k ? loadOne(k).then(() => new Promise<void>(r => setTimeout(r, 30))).then(next) : Promise.resolve(); };
  setTimeout(() => { for (let i = 0; i < 3; i++) void next(); }, 1500);
}

/** The model a class's character is drawn with: the Knight, the Rogue for the Archer (and the Rogue), KayKit's Mage for the Mage; as
 *  their race (scripts/blender/race.py) for any race but Human. */
export const figureOf = (cls: ClassId, race: RaceId = 'human'): ModelKey => {
  const base = cls === 'archer' || cls === 'rogue' || cls === 'druid' ? 'rogue' : isCaster(cls) ? 'mage' : 'knight'; // (Priests, Warlocks and Shamans in the Mage's robes for now; the Paladin the Knight)
  return race === 'human' ? base : `${base}_${race}`;
};

export interface Figure {
  root: THREE.Group; // positioned and turned by the game
  body: THREE.Object3D; // the model, scaled
  mixer: THREE.AnimationMixer;
  actions: Record<string, THREE.AnimationAction>;
  current: THREE.AnimationAction | null;
  materials: THREE.MeshStandardMaterial[];
  /** A clip on the upper body only, over `current` on the legs (swinging on the run: `runAndScrub`). */
  upper?: THREE.AnimationAction | null;
}

/** The box round what's shown of a model: the hidden gear it carries (every plate, leather and cloth set, a helm with a tall
 *  plume among them) is left out, or a bare hero would be shrunk to fit his tallest helmet. */
function shownBox(o: THREE.Object3D): THREE.Box3 {
  const box = new THREE.Box3();
  const walk = (x: THREE.Object3D) => {
    if (!x.visible) return;
    if ((x as THREE.Mesh).isMesh) box.union(new THREE.Box3().setFromObject(x, true)); // (a mesh's own children come in with it: KayKit's are bare)
    else x.children.forEach(walk);
  };
  walk(o);
  return box.isEmpty() ? new THREE.Box3().setFromObject(o, true) : box;
}

/** The heroes (every class and race, wherever they're drawn: in the world, on the character select's dais, on the paper
 *  doll and in the portraits) are seen closest, so their outlines are rounded out (tessellate.ts), once, on first use. */
const HERO = /^(knight|rogue|mage)(_[a-z]+)?$/, rounded = new Set<ModelKey>();

export function makeFigure(key: ModelKey, height?: number): Figure {
  const g = loaded.get(key)!;
  if (HERO.test(key) && !rounded.has(key)) { tessellateScene(g.scene); rounded.add(key); }
  const body = cloneSkinned(g.scene);
  const materials: THREE.MeshStandardMaterial[] = [];
  body.traverse(o => {
    const m = o as THREE.Mesh;
    if (!m.isMesh) return;
    m.frustumCulled = false;
    m.castShadow = true;
    const list = (Array.isArray(m.material) ? m.material : [m.material]).map(x => {
      const c = (x as THREE.MeshStandardMaterial).clone();
      if (/_glow$/.test(c.name)) return c; // (a glowing part, such as a caster's orb: keeps its light, and stays out of the hit flash)
      if (/_energy_lit$/.test(c.name)) { c.transparent = true; c.opacity = 0.85; } // (a body of light, such as the Starfallen Apparition's: self-lit (the _lit rule below) and a little see-through)
      if (/_energy_lit$/.test(c.name)) { c.transparent = true; c.opacity = 0.85; } // (a body of light, such as the Starfallen Apparition's: self-lit (the _lit rule below) and a little see-through)
      if (/_ghost$/.test(c.name)) { c.transparent = true; c.opacity = 0.82; } // (a ghost's body, such as a banshee's: drawn a little see-through)
      if (/_lit$/.test(c.name)) { c.userData.lit = c.emissiveIntensity; c.emissive = new THREE.Color(1, 1, 1); materials.push(c); return c; } // (a body that is its own light, such as a fire elemental's: keeps it, and still flashes brighter when hit)
      c.emissive = new THREE.Color(0, 0, 0);
      if (m.geometry.getAttribute('paintY')) paintFigure(c);
      materials.push(c);
      return c;
    });
    m.material = Array.isArray(m.material) ? list : list[0];
  });
  // Scale to height and stand on the floor (measured on this copy, the same way the healer game does). Characters are
  // measured before their head is shrunk, so the body keeps its size rather than growing to fill the height, then
  // stretched a little taller and slimmer (PROPORTIONS): athletic, not chunky.
  const shape = CHARACTERS.includes(key) || key.startsWith('folk_'); // (the races' townsfolk are their heroes' figures: drawn the same way)
  const want = height ?? HEIGHT[key];
  const root = new THREE.Group();
  if (want) {
    body.updateMatrixWorld(true); // (so a skinned mesh is measured posed by its bones: the FBX-converted vermin's skeletons carry a ×0.01 scale)
    const box = shownBox(body), tall = box.getSize(new THREE.Vector3()).y || 1;
    const k = want / tall, ky = k * (shape ? PROPORTIONS.tall : 1), kxz = k * (shape ? PROPORTIONS.slim : 1);
    body.scale.set(body.scale.x * kxz, body.scale.y * ky, body.scale.z * kxz);
    body.position.y = -box.min.y * ky;
  }
  if (shape) body.traverse(o => { if ((o as THREE.Bone).isBone && /^head$/i.test(o.name)) o.scale.multiplyScalar(PROPORTIONS.head); });
  root.add(body);
  const mixer = new THREE.AnimationMixer(body);
  const actions: Record<string, THREE.AnimationAction> = {};
  for (const clip of g.animations) actions[clip.name] = mixer.clipAction(clip);
  return { root, body, mixer, actions, current: null, materials };
}

/** A plain prop (a weapon) to hang on a hand bone. */
export function makeProp(key: ModelKey): THREE.Object3D {
  return loaded.get(key)!.scene.clone(true);
}

export function attach(f: Figure, bone: string, prop: THREE.Object3D) {
  const b = f.body.getObjectByName(bone) ?? f.body.getObjectByName(bone.replace('.', '')); // (the loader drops dots from names)
  if (b) b.add(prop);
}

/** The KayKit rig's upper body (the loader drops the dots from bone names: upperarm.l is upperarml). */
const UPPER = /^(spine|chest|head|upperarm|lowerarm|wrist|hand|elbowIK|handIK)/;
/** A clip cut to the upper body's bones, or the rest (the legs and hips), made the first time it's asked for. */
function half(f: Figure, name: string, upper: boolean): THREE.AnimationAction | null {
  const key = `${name}|${upper ? 'upper' : 'legs'}`;
  if (f.actions[key]) return f.actions[key];
  const a = f.actions[name];
  if (!a) return null;
  const c = a.getClip();
  return f.actions[key] = f.mixer.clipAction(new THREE.AnimationClip(key, c.duration, c.tracks.filter(t => UPPER.test(t.name) === upper)));
}
/** Let the upper body go back to whatever the legs play. */
function dropUpper(f: Figure, fade: number) {
  if (f.upper) { f.upper.fadeOut(fade); f.upper = null; }
}

/** Running while a swing plays out: the legs loop `run`, the upper body is scrubbed through `clip` at `time` (as
 *  `scrub`). */
export function runAndScrub(f: Figure, run: string, runScale: number, clip: string, time: number, fade = 0.06) {
  const legs = half(f, run, false), up = half(f, clip, true);
  if (!legs || !up) { scrub(f, clip, time, fade); return; }
  legs.timeScale = runScale;
  if (f.current !== legs) {
    legs.reset().setLoop(THREE.LoopRepeat, Infinity).fadeIn(fade).play();
    const full = f.actions[run];
    if (f.current === full) legs.time = full.time; // (in step with the run it takes over from)
    f.current?.fadeOut(fade);
    f.current = legs;
  }
  if (f.upper !== up) {
    up.reset().setLoop(THREE.LoopOnce, 1);
    up.clampWhenFinished = true;
    up.fadeIn(fade).play();
    f.upper?.fadeOut(fade);
    f.upper = up;
  }
  up.timeScale = 0;
  up.time = Math.min(time, up.getClip().duration - 0.001);
}

/** Crossfade to a looping clip (does nothing if it's already playing). */
export function loop(f: Figure, name: string, fade = 0.15, timeScale = 1) {
  const a = f.actions[name];
  if (!a) return;
  dropUpper(f, fade);
  a.timeScale = timeScale;
  if (f.current === a) return;
  const was = f.current;
  a.reset().setLoop(THREE.LoopRepeat, Infinity).fadeIn(fade).play();
  if (was && was === f.actions[`${name}|legs`]) a.time = was.time; // (the legs kept their stride under a swing)
  f.current?.fadeOut(fade);
  f.current = a;
}

/** Play a clip once and hold its last frame. */
export function once(f: Figure, name: string, fade = 0.08, timeScale = 1) {
  const a = f.actions[name];
  if (!a) return;
  dropUpper(f, fade);
  a.reset().setLoop(THREE.LoopOnce, 1);
  a.clampWhenFinished = true;
  a.timeScale = timeScale;
  a.fadeIn(fade).play();
  if (f.current && f.current !== a) f.current.fadeOut(fade);
  f.current = a;
}

/** Drive a clip by hand: the game sets exactly which frame shows, so animation matches the combat timing. */
export function scrub(f: Figure, name: string, time: number, fade = 0.06) {
  const a = f.actions[name];
  if (!a) return;
  dropUpper(f, fade);
  if (f.current !== a) {
    a.reset().setLoop(THREE.LoopOnce, 1);
    a.clampWhenFinished = true;
    a.fadeIn(fade).play();
    f.current?.fadeOut(fade);
    f.current = a;
  }
  a.timeScale = 0;
  a.time = Math.min(time, a.getClip().duration - 0.001);
}

export function flash(f: Figure, amount: number, colour = 0xffffff) {
  for (const m of f.materials) {
    const lit = m.userData.lit as number | undefined;
    if (lit === undefined) { m.emissive.setHex(colour); m.emissiveIntensity = amount; continue; }
    m.emissive.setHex(amount > 0 ? colour : 0xffffff); m.emissiveIntensity = lit + amount;
  }
}
