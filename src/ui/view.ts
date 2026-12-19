import { baked } from './bake';
import { dress } from './gearLook';
import { isCaster, type ClassId, type GearSlot, type Item, type Style } from '../engine/loot';
// Draws the game: interpolates positions between ticks, picks each model's animation from its state (attacks are
// scrubbed frame-exactly to the combat timings), shows wind-up telegraphs, and turns events into hits you can feel.
import * as THREE from 'three';
import { ABILITY_ICON, ARCHER_GLYPH, PAINTED_ONE } from './layout';
import { bothHands } from './ik';
import { heightAt, prepareTerrain, setSeam, setTerrain, withTerrain } from './terrain';
import type { ChunkExit } from '../engine/chunks';
import { bearing, inbound, zoneRect } from '../engine/sim';
import { FLIGHT, ownMove, type AbilityId, type Weapon } from '../engine/tuning';
import { CLASS_UI } from './classes';
import { AWAKEN, ENEMIES, RARE, WANTED, isBoss, PET_FAMILIES, THUNDERCLAP, type EnemyType, type PetFamily, SWING, STRIKE, SWING_CLIPS, ABILITY_CLIPS, UAL_ATTACKS, type Clip } from '../engine/tuning';
import { CELL, campFire, cellProps, zone, zoneKind, zoneSeed, type Cave, type DungeonKind, type ZoneKind } from '../engine/world';
import { SETTLEMENT } from '../engine/town';
import { QUESTS, con, killQuest, type Con } from '../engine/talents';
import { GAME_ICONS, ICON_TURN, TURN_MATRIX } from './gameIcons';
import type { Rarity } from '../engine/loot';
import type { Enemy, GameEvent, Shot, State, Vec } from '../engine/types';
import { buzz, groundOf, missileOf, sfx } from './audio';
import { Fx } from './fx';
import { clone as cloneSkinned } from 'three/addons/utils/SkeletonUtils.js';
import { attach, figureOf, flash, loop, makeFigure, makeProp, once, ready, request, runAndScrub, scrub, type Figure, type ModelKey } from './models';
import { SwordTrail } from './trail';
import type { RaceId } from './races';
import { Folk, type Contact, type GiverMark } from './folk';
import { QuestThings } from './questThings';
import { Chests } from './chests';
import { Usable, type UsablePiece } from './usable';
import { SEE, SIGHT, WorldView, loadProp, propGroup } from './world';
import { Sky } from './sky';
import { Ambient, BLOB, BLOB_MAT, GFX, RES_RATIO, SHADOW_MAP, SHADOW_REACH, U, applyLook, blobMesh, gradeColour, markMob, outline, outlineFor, showOutlines } from './gfx';

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const lerpAngle = (a: number, b: number, t: number) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * t;

/** Map a combat timeline onto a clip: wind-up plays [from → impact], the rest plays [impact → to]. */
function clipTime(t: number, windup: number, rest: number, from: number, impact: number, to: number) {
  if (t < windup) return lerp(from, impact, t / windup);
  return lerp(impact, to, Math.min(1, (t - windup) / rest));
}

interface EnemyView {
  fig: Figure; type: EnemyType; shadow: THREE.Mesh;
  zone: THREE.Group; zoneFill: THREE.Mesh;
  stars: THREE.Group; bar: THREE.Group; barFill: THREE.Mesh; lvl: THREE.Mesh; lvlKey: string; quest: THREE.Mesh; debuffs: Record<Debuff, THREE.Mesh>; order: Debuff[]; // debuffs: Rend's and Sunder Armour's icons over the bar, in the order they went on // quest: the sword by its level (one of the quest's mobs)
  /** Animation time saved up while it's far off (its animation is stepped less often there). */
  animDt: number;
  flashT: number; last: string; lastPos: THREE.Vector2; deadT: number; spawnT: number; lain: boolean; // lain: was lying on the crypt floor (so it gets up rather than climbing out)
  /** Its own idle and death (its type's, or the Universal Animation Library's: scripts/ual.mjs), and how many blows it
   *  has struck and taken (its attacks and hit reactions take turns), and the attack it's striking with now. */
  idle: string; death: string; blows: number; hits: number; atk: Clip | null;
  /** Gold glints twinkling over its body while there are quest items in it to loot (made the first time). */
  sparkle?: THREE.Group;
}

/** A model's clip, or its type's own if the model hasn't that one. */
const has = (f: Figure, clip: string, or: string) => f.actions[clip] ? clip : or;
/** The hit reactions a figure takes turns through: its own, then the library's two. */
const HURTS = ['UAL_Hit_Chest', 'UAL_Hit_Head'];
const hurtClip = (f: Figure, own: string, n: number) => { const all = [own, ...HURTS.filter(h => f.actions[h])]; return all[n % all.length]; };

/** Loot's colours by rarity: the beam, the gem, the comet's head and its trail in the sky. */
type LootColours = { beam: number; gem: number; head: number; trail: number };
/** Adaptive resolution: pixel ratio bounds, how often to check (s), the frame rates (fps) below which it drops and
 *  above which it may rise, and how many good checks in a row before it rises. */
/** Where the guide arrow may sit: px in from the sides, below the top of the screen (the bars) and above its bottom
 *  (the buttons). */
/** The size of a mob's level by its health bar (m). */
const LEVEL_TAG = 0.75;
/** The Mage's bolts, by the Archer move each spell works as (Shoot: none): glow, core and size. */
type SpellLook = Partial<Record<NonNullable<Shot['ability']> | 'shoot', [number, number, number]>>;
/** The casters' spells: [glow, core, size], by the Hunter's move each works as (and 'shoot', the wand's bolt). */
const SPELL_LOOKS: Partial<Record<ClassId, SpellLook>> = {
  mage: {
    shoot: [0x9a5aff, 0xf0e0ff, 0.6], // Shoot: an arcane bolt from her wand or staff
    arcane: [0xff6a10, 0xfff0a0, 1.1], // Fire Blast
    multishot: [0xb060ff, 0xf4e0ff, 0.7], // Arcane Missiles
    concussive: [0x40a8ff, 0xe8f8ff, 0.9], // Frostbolt
    sting: [0xff4a10, 0xffd080, 0.7], // Ignite
    rapidfire: [0x60c8ff, 0xf0ffff, 1.2], // Ice Lance
    killshot: [0xff4a10, 0xffe0a0, 1.7], // Pyroblast
  },
  priest: { // holy gold and shadow violet
    shoot: [0xffe070, 0xfffff0, 0.6], arcane: [0x8a40e0, 0xf0d8ff, 1.1], multishot: [0xffd040, 0xfffff0, 0.7], concussive: [0x6a28c0, 0xe0c8ff, 0.9],
    sting: [0x5a1aa0, 0xd8b0ff, 0.7], rapidfire: [0xffe060, 0xffffff, 1.2], killshot: [0xff9a20, 0xfff4c0, 1.6],
  },
  warlock: { // fel shadow and hellfire
    shoot: [0x9a40e0, 0xe8c8ff, 0.6], arcane: [0x7020c0, 0xe0b0ff, 1.2], multishot: [0xff6a10, 0xffd080, 0.8], concussive: [0x40a020, 0xd0ffb0, 0.9],
    sting: [0x60a020, 0xd8ffa0, 0.7], rapidfire: [0x5010a0, 0xff9040, 1.2], killshot: [0x8a30e0, 0xf0d0ff, 1.6],
  },
  shaman: { // storm blue, frost and flame
    shoot: [0x5aa0ff, 0xf0f8ff, 0.6], arcane: [0x6a8cff, 0xf8fcff, 1.0], multishot: [0x7ab0ff, 0xffffff, 0.8], concussive: [0x60d0ff, 0xe8ffff, 0.9],
    sting: [0xff6a10, 0xffd080, 0.7], rapidfire: [0xa08040, 0xf0e0a0, 1.1], killshot: [0x4a8cff, 0xffffff, 1.7],
  },
};
const SPELL_LOOK: SpellLook = SPELL_LOOKS.mage!;
/** The four debuffs' places over a bar, by the base classes' moves (Rend, Sunder Armour, Poison Sting, Hunter's Mark):
 *  each class shows its own twin's icon there (the Mage's Ignite for Poison Sting, the Rogue's Garrote for Rend…). */
type Debuff = 'rend' | 'sunder' | 'sting' | 'mark';
const DEBUFFS: Debuff[] = ['rend', 'sunder', 'sting', 'mark'];
/** How far over the warrior's feet his health and rage bars sit (m). */
const VITALS_HEIGHT = 2.25;
const GUIDE = { side: 26, top: 110, bottom: 300 };
/** Auto resolution. A pixel budget, not a fixed ratio, so a tablet (three or four times a phone's screen) draws no
 *  more pixels than a phone does: `max` and `min` are the ratios on Steve's 393 × 744 phone, scaled down on bigger
 *  screens by the square root of how much bigger they are (and never below `floor`). */
const RES = { max: 1.25, min: 1, floor: 0.5, every: 1, slow: 50, fast: 58, calm: 4, phone: 393 * 744 };
/** The largest and smallest pixel ratio Auto uses on a `w` × `h` (CSS px) screen. */
export function resRange(w: number, h: number, dpr = devicePixelRatio): [number, number] {
  const k = Math.min(1, Math.sqrt(RES.phone / Math.max(1, w * h)));
  const hi = Math.min(dpr, Math.max(RES.floor, RES.max * k)), lo = Math.min(hi, Math.max(RES.floor, RES.min * k));
  return [hi, lo];
}
export const LOOT_COLOURS: Record<Rarity, LootColours> = {
  poor: { beam: 0x9d9d9d, gem: 0xc8c8c8, head: 0xe0e0e0, trail: 0xb0b0b0 },
  green: { beam: 0x30ff50, gem: 0x8aff9a, head: 0xb0ffb8, trail: 0x40ff60 },
  blue: { beam: 0x2a7cff, gem: 0x9ac8ff, head: 0xb8d8ff, trail: 0x3a8cff },
  epic: { beam: 0xb040ff, gem: 0xe0a8ff, head: 0xf0d0ff, trail: 0xb850ff }, // (an epic: a purple beam, as Diablo's legendaries)
};

/** The outlaws who now and then carry a lit torch in the off hand (Steve 2026-12-18). */
const TORCHBEARERS = new Set<EnemyType>(['woodbandit', 'bandit', 'footpad']);

/** An enemy's figure, armed. The Chieftain is a brute twice as tall; his guards are brutes a little taller than usual,
 *  with their falchions. The Lich is a skeleton mage grown as tall; the other bosses their own (big) models, at that height
 *  too. The skeletons hold weapons built into their models; the archer is given his crossbow. */
export function enemyFigure(type: EnemyType): Figure {
  const [key, height] = enemyModel(type);
  const fig = makeFigure(key, height);
  if (type === 'raider') attach(fig, 'Fist.R', makeProp('axe'));
  if (type === 'archer') attach(fig, 'handslot.r', makeProp('crossbow'));
  return fig;
}
/** The model an enemy is drawn with, and how tall if not its own height. */
export function enemyModel(type: EnemyType): [ModelKey, number?] {
  return type === 'chieftain' ? ['brute', 3.6] : type === 'guard' ? ['brute', 2.8]
    : type === 'lich' ? ['skelmage', 4.2] : type === 'wyrm' ? ['blackwyrm', 8.0] : type === 'hag' ? ['witch', 3.6] : type === 'thunderhoof' ? ['bull', 3.4] : type === 'witchdoctor' ? ['tribal', 3.6] : type === 'matriarch' ? ['harpycaster', 3.9] : type === 'tyrantking' ? ['trex', 6.2] : type === 'nightwarden' ? ['nightelf', 3.8] : type === 'warlord' ? ['foresttroll', 3.8] : type === 'jadelord' ? ['satyr', 3.8] : isBoss(type) ? [type as ModelKey, 3.6] : [type as ModelKey];
}
/** Is an enemy's model in, to draw it? If not, it's asked for (models.ts `request`), and it's drawn once it's in. */
export function enemyReady(type: EnemyType): boolean {
  const k = enemyModel(type)[0];
  if (ready(k)) return true;
  void request([k]);
  return false;
}
/** The clip an enemy stands about in. */
export const idleClip = (type: EnemyType) => CLIPS[type].idle;
/** A pass's way out (n, from its road inside to its mouth). */
const axes = (e: { at: Vec; land: Vec }) => { const dx = e.at.x - e.land.x, dz = e.at.z - e.land.z, l = Math.hypot(dx, dz) || 1; return { n: { x: dx / l, z: dz / l } }; };
/** A zone's light (View.LIGHT, LOOKS): a wild zone its biome's, the city the forest's. */
const lightOf = (seed: number): DungeonKind => { const z = zone(seed); return z.kind === 'town' ? 'forest' : z.dungeons[0]?.kind ?? 'forest'; };

const CLIPS: Record<EnemyType, { idle: string; run: string; hurt: string; stun: string; death: string; spawn?: string; walk?: string; runScale: number }> = {
  grub: { idle: 'Idle', run: 'Crawl', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.0 },
  grubdevourer: { idle: 'Idle', run: 'Crawl', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  archer: { idle: 'Idle_Combat', run: 'Running_C', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 1 },
  skelmage: { idle: 'Idle_Combat', run: 'Running_C', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 1 },
  plaguehound: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  felhound: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.55 },
  worg: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.55 },
  worgen: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  worgencaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  cryptfiend: { idle: 'Cryptfiend_Idle', run: 'Cryptfiend_Walk', hurt: 'Cryptfiend_Hit', stun: 'Cryptfiend_Idle', death: 'Cryptfiend_Death', runScale: 0.8 },
  gargoyle: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  mossflayer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.05 },
  mosscannibal: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  abomination: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  abomspewer: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  banshee: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  voidwalker: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.8 },
  apparition: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  hippogryph: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.9 }, // (the dragon kit's clips: a trot, the wings beating)
  harvestgolem: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  harvestwatcher: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  lion: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  hyena: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  lioness: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  tiger: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  frostsaber: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  gryphon: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.7 }, // (wings up in a V standing; beating as it lopes)
  panther: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  bear: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.55 },
  plaguebear: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.55 },
  wolf: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  rat: { idle: 'Rat_Idle', run: 'Rat_Run', hurt: 'Rat_Jump', stun: 'Rat_Idle', death: 'Rat_Death', runScale: 0.7 },
  wasp: { idle: 'Wasp_Flying', run: 'Wasp_Flying', hurt: 'Wasp_Flying', stun: 'Wasp_Flying', death: 'Wasp_Death', runScale: 1 },
  snake: { idle: 'Adder_Idle', run: 'Adder_Slither', hurt: 'Adder_Hit', stun: 'Adder_Hit', death: 'Adder_Death', runScale: 0.8 },
  serpent: { idle: 'Serpent_Idle', run: 'Serpent_Slither', hurt: 'Serpent_Hit', stun: 'Serpent_Hit', death: 'Serpent_Death', runScale: 0.8 },
  frog: { idle: 'Frog_Idle', run: 'Frog_Jump', hurt: 'Frog_Jump', stun: 'Frog_Idle', death: 'Frog_Death', runScale: 0.8 },
  zombie: { idle: 'Idle', run: 'Walking_D_Skeletons', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  bandit: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  woodbandit: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  footpad: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  banditmage: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  shadowmage: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  ogre: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  ogremage: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  pterrordax: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.9 }, // (always on the wing)
  bat: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing: hovering, or leaning into its flight)
  nightwing: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.85 },
  prickling: { idle: 'Idle', run: 'Walk', hurt: 'HitRecieve', stun: 'HitRecieve', death: 'Death', runScale: 1.0 },
  thornhulk: { idle: 'Idle', run: 'Walk', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.9 },
  spider: { idle: 'Spider_Idle', run: 'Spider_Walk', hurt: 'Spider_Jump', stun: 'Spider_Idle', death: 'Spider_Death', runScale: 0.9 },
  thunderlizard: { idle: 'Idle', run: 'Walk', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.55 },
  kodo: { idle: 'Idle', run: 'Walk', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.5 },
  basilisk: { idle: 'Basilisk_Idle', run: 'Basilisk_Walk', hurt: 'Basilisk_Hit', stun: 'Basilisk_Idle', death: 'Basilisk_Death', runScale: 0.8 },
  sailback: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.9 },
  crocolisk: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.9 },
  makrura: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  makrurabrute: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.75 },
  turtle: { idle: 'Idle', run: 'Walk', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.8 },
  crab: { idle: 'Crab_Idle', run: 'Crab_Walk', hurt: 'Crab_Hit', stun: 'Crab_Idle', death: 'Crab_Death', runScale: 0.9 },
  silithid: { idle: 'Silithid_Idle', run: 'Silithid_Walk', hurt: 'Silithid_Hit', stun: 'Silithid_Idle', death: 'Silithid_Death', runScale: 0.9 },
  silithidreaver: { idle: 'Reaver_Idle', run: 'Reaver_Walk', hurt: 'Reaver_Hit', stun: 'Reaver_Idle', death: 'Reaver_Death', runScale: 0.85 },
  silithidwasp: { idle: 'Stinger_Fly', run: 'Stinger_Fly', hurt: 'Stinger_Hit', stun: 'Stinger_Hit', death: 'Stinger_Death', runScale: 1 }, // (always on the wing)
  scorpid: { idle: 'Scorpid_Idle', run: 'Scorpid_Walk', hurt: 'Scorpid_Hit', stun: 'Scorpid_Idle', death: 'Scorpid_Death', runScale: 0.9 },
  spiderlurker: { idle: 'Spider_Idle', run: 'Spider_Walk', hurt: 'Spider_Jump', stun: 'Spider_Idle', death: 'Spider_Death', runScale: 0.85 },
  treant: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  treantcaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  shredder: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  hobgoblin: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  goblin: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.2 },
  goblincaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.2 },
  minion: { idle: 'Idle_Combat', run: 'Running_C', hurt: 'Hit_A', stun: 'Hit_B', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 1 },
  guard: { idle: 'Idle_Combat', run: 'Running_C', hurt: 'Block_Hit', stun: 'Block_Hit', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 0.9 },
  chieftain: { idle: 'Idle_Combat', run: 'Walking_D_Skeletons', hurt: 'Block_Hit', stun: 'Block_Hit', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 1 },
  snowling: { idle: 'Idle', run: 'Walk', hurt: 'HitRecieve', stun: 'HitRecieve', death: 'Death', runScale: 1.0 },
  canyonwolf: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  silvermane: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  raider: { idle: 'Idle', run: 'Run', hurt: 'RecieveHit', stun: 'RecieveHit', death: 'Death', runScale: 1.0 },
  gorilla: { idle: 'Unarmed_Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  silverback: { idle: 'Unarmed_Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  yeti: { idle: 'Idle', run: 'Walking_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  sporeking: { idle: 'Idle', run: 'Walk', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.7 },
  lich: { idle: 'Idle_Combat', run: 'Running_C', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 0.7 },
  bogtyrant: { idle: 'Idle', run: 'Walk', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.8 },
  sandreaver: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.8 },
  rimefiend: { idle: 'Idle', run: 'Walk', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.7 },
  orc: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  orccaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  stag: { idle: 'Idle', run: 'Gallop', walk: 'Walk', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 }, // (pacing at a walk: a gallop read as a charge, Steve)
  fox: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  raptor: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  ooze: { idle: 'Idle', run: 'Walk', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.0 },
  jadeooze: { idle: 'Idle', run: 'Walk', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.0 },
  tarooze: { idle: 'Idle', run: 'Walk', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.0 },
  spikeooze: { idle: 'Idle', run: 'Walk', hurt: 'HitRecieve', stun: 'HitRecieve', death: 'Death', runScale: 1.0 },
  mushnub: { idle: 'Idle', run: 'Walk', hurt: 'HitRecieve', stun: 'HitRecieve', death: 'Death', runScale: 1.0 },
  mushbrute: { idle: 'Idle', run: 'Walk', hurt: 'HitRecieve', stun: 'HitRecieve', death: 'Death', runScale: 0.8 },
  mirefin: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  ghost: { idle: 'Flying_Idle', run: 'Fast_Flying', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  wraith: { idle: 'Flying_Idle', run: 'Fast_Flying', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  // (The dragons built in Blender, scripts/blender/dragonkit.py: their own clips.)
  whelp: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.2 },
  blackwhelp: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1.2 },
  drake: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  blackdrake: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  golemling: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.8 },
  bogbeast: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  tarbeast: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  fencreeper: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  giant: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  rockelemental: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.7 },
  waterelemental: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.8 },
  airelemental: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  golem: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.7 },
  infernal: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.75 },
  strider: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.75 },
  armabee: { idle: 'Flying_Idle', run: 'Fast_Flying', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  wyrm: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.6 },
  witch: { idle: 'Idle', run: 'Run', hurt: 'RecieveHit', stun: 'RecieveHit', death: 'Death', runScale: 1.0 },
  hag: { idle: 'Idle', run: 'Run', hurt: 'RecieveHit', stun: 'RecieveHit', death: 'Death', runScale: 0.7 },
  boar: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.75 },
  plagueboar: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.75 },
  bull: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.6 },
  thunderhoof: { idle: 'Idle', run: 'Gallop', hurt: 'Idle_HitReact_Left', stun: 'Idle_HitReact_Left', death: 'Death', runScale: 0.45 },
  tribal: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  monkroose: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.85 },
  birb: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.1 },
  witchdoctor: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.75 },
  drakonid: { idle: '2H_Melee_Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  blackdrakonid: { idle: '2H_Melee_Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  harpy: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  quilboar: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.05 },
  tauren: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  satyr: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  moonkin: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  owlbeast: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.8 },
  moonkincaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  imp: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.3 },
  satyrcaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  dryad: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.75 },
  dryadthorn: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.75 },
  dreadlord: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  felguard: { idle: '2H_Melee_Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  succubus: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  pactwarlock: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  pactenforcer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  satyrrogue: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  furbolg: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  deadfurbolg: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  furbolgshaman: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  taurencaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  earthcaller: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  trogg: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  troggcaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  rockcaller: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.1 },
  murloc: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.2 },
  troll: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  trollaxe: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  trollhexer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  foresttroll: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  foresttrollaxe: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  sandtroll: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.05 },
  sandtrollhexer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  icetroll: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.05 },
  icetrollhexer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  crusader: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  inquisitor: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  buccaneer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  magus: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  tideseer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.1 },
  kobold: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.15 },
  harpycaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  warlord: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  foresttrollhexer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  nightwarden: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  jadelord: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.6 },
  matriarch: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.55 },
  drakonidcaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  blackflamecaller: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.85 },
  ironguard: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.2 },
  firebinder: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.2 },
  nagacaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  gnome: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.25 },
  sparkwright: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.15 },
  radguard: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.15 },
  gnoll: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.1 },
  ghoul: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.15 },
  nightelf: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.05 },
  nightelfdruid: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  gnollmystic: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 1.0 },
  gravewarden: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  necromancer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  deathstalker: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  plaguebrewer: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.95 },
  gnollbrute: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  centaur: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.7 },
  centaurcaster: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.7 },
  centaurbrute: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.75 },
  naga: { idle: 'Idle', run: 'Running_A', hurt: 'Hit_A', stun: 'Hit_A', death: 'Death_A', runScale: 0.9 },
  // (The dinosaurs have no flinch of their own: they hold their idle.)
  chimaera: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing, as the vulture)
  vulture: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing: hovering, or leaning into its flight)
  windserpent: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing)
  skycoil: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  owl: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing, as the vulture)
  faerie: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 1 }, // (always on the wing, fluttering)
  roc: { idle: 'Idle', run: 'Fly', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 },
  velociraptor: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.8 }, // (the raptor's model, jungle colours)
  trex: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.7 },
  tyrantking: { idle: 'Idle', run: 'Run', hurt: 'Hit', stun: 'Hit', death: 'Death', runScale: 0.7 },
  triceratops: { idle: 'Triceratops_Idle', run: 'Triceratops_Run', hurt: 'Triceratops_Idle', stun: 'Triceratops_Idle', death: 'Triceratops_Death', runScale: 0.8 },
  stegosaurus: { idle: 'Stegosaurus_Idle', run: 'Stegosaurus_Run', hurt: 'Stegosaurus_Idle', stun: 'Stegosaurus_Idle', death: 'Stegosaurus_Death', runScale: 0.7 },
  parasaurolophus: { idle: 'Parasaurolophus_Idle', run: 'Parasaurolophus_Run', hurt: 'Parasaurolophus_Idle', stun: 'Parasaurolophus_Idle', death: 'Parasaurolophus_Death', runScale: 0.8 },
  apatosaurus: { idle: 'Apatosaurus_Idle', run: 'Apatosaurus_Walk', hurt: 'Apatosaurus_Idle', stun: 'Apatosaurus_Idle', death: 'Apatosaurus_Death', runScale: 1.6 },
  corsair: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  finback: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.1 },
  jawbrute: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.8 },
  drowned: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  gunner: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 1.0 },
  tentacle: { idle: 'Tentacle_Idle', run: 'Tentacle_Idle', hurt: 'Tentacle_Poke', stun: 'Tentacle_Idle', death: '', runScale: 1.0 }, // (no death: it sinks back under)
  redgale: { idle: 'Idle', run: 'Run', hurt: 'HitReact', stun: 'HitReact', death: 'Death', runScale: 0.7 },
  brute: { idle: 'Idle_Combat', run: 'Walking_D_Skeletons', hurt: 'Hit_A', stun: 'Block_Hit', death: 'Death_C_Skeletons', spawn: 'Spawn_Ground_Skeletons', runScale: 1.2 },
};

/** The behind-the-back camera, as WoW zoomed right out (Steve): 15 m back and 8.5 m up, about 25° down, with a wide
 *  lens (`fov`, vertical degrees: held upright a phone's view is narrow, so it's wider than a landscape game's), looking
 *  at a point `ahead` of him so you see the ground in front and the horizon.
 *  How it swings round behind him, quickly but never jerking (the usual third-person tricks):
 *  - while he runs it follows the way he's running (smoothed), not the way he faces, so turning to an enemy mid-run
 *    never moves it;
 *  - a small dead zone: it starts turning once he's run more than `start` off its line for `wait` s, then keeps on till
 *    it's within `stop` (so small steering never sways it, and it settles squarely behind him);
 *  - a critically damped spring (`spring`, 1/s) with a top speed (`most`, rad/s): it eases into a turn and out of it;
 *  - once he's stood still `settle` s it eases round behind the way he faces (so after stopping, or in a fight, you
 *    look the way he does without swiping), unless you've turned it by hand since he stopped. */
const CAM_BEHIND = { back: 15, up: 8.5, ahead: 4, lookY: 1.4, fov: 56, start: 0.12, stop: 0.03, wait: 0.06, spring: 3.2, most: 3.2, heading: 6, settle: 0.5 };
/** The top-down view's lens (vertical degrees). */
const TOP_FOV = 44;

/** The swamp's water as masks over the box round its wet cells: the cells' squares, lobed and jittered, blurred, then
 *  cut off with a little noise so the shore wanders instead of running along the grid; the mud's mask the same, wider
 *  and softer. White where there's water (alphaMap reads green). */
/** A sheet of water, mud or lava: in 4 m squares, so where it reaches over the hills (terrain.ts) it bends with them
 *  rather than tilting on its corners (its water itself lies on level ground). */
const sheet = (w: number, h: number) => new THREE.PlaneGeometry(w, h, Math.max(1, Math.ceil(w / 4)), Math.max(1, Math.ceil(h / 4)));
function shoreMask(cells: Set<string>) {
  const ks = [...cells].map(k => k.split(',').map(Number));
  const x0 = Math.min(...ks.map(k => k[0])) - 1, z0 = Math.min(...ks.map(k => k[1])) - 1, x1 = Math.max(...ks.map(k => k[0])) + 2, z1 = Math.max(...ks.map(k => k[1])) + 2;
  const PPM = Math.max(1, Math.min(4, Math.floor(1024 / (Math.max(x1 - x0, z1 - z0) * CELL)))), W = (x1 - x0) * CELL * PPM, H = (z1 - z0) * CELL * PPM, C = CELL * PPM;
  let seed = ks.length * 7919 + Math.abs(x0 * 31 + z0) + 1; const r = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const a = document.createElement('canvas'); a.width = W; a.height = H;
  const g = a.getContext('2d')!; g.fillStyle = '#000'; g.fillRect(0, 0, W, H); g.fillStyle = '#fff';
  for (const [cx, cz] of ks) {
    const px = (cx - x0) * C, pz = (cz - z0) * C;
    g.fillRect(px + C * 0.08, pz + C * 0.08, C * 0.84, C * 0.84);
    for (let k = 0; k < 3; k++) { g.beginPath(); g.arc(px + C * (0.2 + r() * 0.6), pz + C * (0.2 + r() * 0.6), C * (0.3 + r() * 0.3), 0, Math.PI * 2); g.fill(); } // (lobes)
  }
  const blurred = (px: number) => { const b = document.createElement('canvas'); b.width = W; b.height = H; const bg = b.getContext('2d')!; bg.filter = `blur(${px}px)`; bg.drawImage(a, 0, 0); return bg.getImageData(0, 0, W, H).data; };
  const sharp = blurred(C * 0.28), soft = blurred(C * 0.5);
  // Value noise on a grid of about 1.5 m, smoothly interpolated.
  const N = 6, gw = Math.ceil(W / N) + 2, gh = Math.ceil(H / N) + 2, grid = Array.from({ length: gw * gh }, r);
  const noise = (x: number, y: number) => { const gx = x / N, gy = y / N, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    const v = (i: number, j: number) => grid[(iy + j) * gw + ix + i]; return (v(0, 0) * (1 - sx) + v(1, 0) * sx) * (1 - sy) + (v(0, 1) * (1 - sx) + v(1, 1) * sx) * sy; };
  const ss = (e0: number, e1: number, v: number) => { const t = Math.min(1, Math.max(0, (v - e0) / (e1 - e0))); return t * t * (3 - 2 * t); };
  const water = new Uint8Array(W * H * 4), mud = new Uint8Array(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    const i = (y * W + x) * 4, n = noise(x, y) - 0.5, j = ((H - 1 - y) * W + x) * 4; // (rows flipped: the plane's v runs up)
    const wv = ss(0.46, 0.56, sharp[i] / 255 + n * 0.22) * 255, mv = ss(0.18, 0.42, soft[i] / 255 + n * 0.25) * 200;
    water[j] = water[j + 1] = water[j + 2] = wv; water[j + 3] = 255;
    mud[j] = mud[j + 1] = mud[j + 2] = mv; mud[j + 3] = 255;
  }
  const tex = (d: Uint8Array) => { const t = new THREE.DataTexture(d, W, H, THREE.RGBAFormat); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; };
  return { x: x0 * CELL, z: z0 * CELL, w: (x1 - x0) * CELL, h: (z1 - z0) * CELL, water: tex(water), mud: tex(mud) };
}

export class View {
  readonly renderer: THREE.WebGLRenderer;
  readonly scene = new THREE.Scene();
  readonly camera = new THREE.PerspectiveCamera(TOP_FOV, 1, 0.3, 140);
  readonly fx: Fx;
  world: WorldView;
  private folk: Folk;
  private things: QuestThings;
  private chests: Chests;
  /** The buildings you can use (your trainer, the smith, the merchant), glowing softly: usable.ts. */
  private usable: Usable;
  private worldSeed: number;
  private arrow: HTMLElement;
  private player: Figure;
  /** The warrior's horse, under him once he's mounted; how high he sits in the saddle. */
  private horse: Figure;
  /** The flight master's gryphon, under him while he flies (Steve 2026-12-17: "have gryphons fly you there in real
   *  time"); how high he's flying (m, eased up and down at each end of the flight). */
  private gryphon: Figure;
  private alt = 0;
  /** The zone ahead, laid out and its ground built before you get there (over the pass you're walking to, or where the
   *  gryphon's taking you), so going there is a swap with no loading screen. */
  private ahead: { seed: number; world: WorldView | null; at: Vec[] } | null = null;
  /** The zone next door drawn in place past the seam at a pass, as you walk up to it (Steve 2026-12-17: "It needs to be
   *  seamless ... the adjacent zone has already started loading as I walk up to it"): through our pass `exit` and its
   *  way back `back`, its ground moved by `off` to meet ours mouth to mouth. */
  private seam: { seed: number; exit: ChunkExit; back: ChunkExit; off: Vec } | null = null;
  /** The sky of the zone next door, faded in over ours as you cross the seam (sky.ts). */
  private sky2 = new Sky(1);
  /** The zone's own haze (set by its light) and how thick the mist is now: thick in a pass between zones and out past a
   *  zone's edge in the air, so one zone gives way to the next unseen. */
  private haze = { near: 48, far: 100, colour: new THREE.Color() };
  private mist = 0;
  private standY = 0;
  private cls: ClassId = 'knight';
  private race: RaceId = 'human';
  private shotAt = -1; // seconds since the Archer's last arrow (for the shooting clip)
  /** The Archer's Frost Trap, set on the ground: a frosted ring with a snowflake. */
  private trapMesh = (() => {
    const g = new THREE.Group();
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.75, 0.95, 24), new THREE.MeshBasicMaterial({ color: 0x9ae0ff, transparent: true, opacity: 0.75, depthWrite: false }));
    ring.rotation.x = -Math.PI / 2; g.add(ring);
    const core = new THREE.Mesh(new THREE.CircleGeometry(0.75, 24), new THREE.MeshBasicMaterial({ color: 0x3a8ab8, transparent: true, opacity: 0.35, depthWrite: false }));
    core.rotation.x = -Math.PI / 2; core.position.y = -0.005; g.add(core);
    for (let k = 0; k < 3; k++) { const bar = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.1), new THREE.MeshBasicMaterial({ color: 0xe0f6ff, transparent: true, opacity: 0.85, depthWrite: false })); bar.rotation.set(-Math.PI / 2, 0, k * Math.PI / 3); g.add(bar); }
    g.visible = false; g.position.y = 0.06;
    return g;
  })();
  private seat = { y: 0.9, z: 0.38 };
  private playerShadow: THREE.Mesh;
  /** The Hunter's pet: its beast's model at a companion's size. biteT: seconds since its last bite (its attack clip plays). */
  /** The Druid's form (Bear in the weapon-and-shield style's place, Cat in two-handed's): drawn as the grizzly or the
   *  tiger in place of her own figure, its own clips for running, idling and every blow. */
  private lastDt = 0;
  private form: { fig: Figure; model: 'bear' | 'tiger' } | null = null;
  private pet: { fig: Figure; family: PetFamily; shadow: THREE.Mesh; lastPos: THREE.Vector2; biteT: number; down: boolean; flashT: number } | null = null;
  private enemies = new Map<number, EnemyView>();
  private camPos = new THREE.Vector3();
  private playerFlash = 0;
  private cheer = false;
  private dead = false;
  /** How the hero fell (its own death or the Universal Animation Library's), so its corpse lies the same way; how many blows
   *  he's taken (his hit reactions take turns). */
  private fall = 'Death_A';
  private hits = 0;
  private corpse: THREE.Object3D | null = null; // (a ghost's body, lying where it fell)
  private ghosted: Map<THREE.Mesh, THREE.Material | THREE.Material[]> | null = null; // (a ghost: its own materials, kept to put back)
  private sun!: THREE.DirectionalLight;
  private beams = new Map<number, THREE.Group>(); // items on the ground
  // Greens on their way down: a glowing comet arcing through the sky from where it dropped, trailing green light.
  private comets: { id: number; from: THREE.Vector3; to: THREE.Vector3; t: number; head: THREE.Sprite; c: LootColours }[] = [];
  private glows: { s: THREE.Sprite; life: number; max: number; size: number }[] = [];
  private glowTex = (() => {
    const c = document.createElement('canvas'); c.width = c.height = 64;
    const g = c.getContext('2d')!, r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    r.addColorStop(0, '#ffffff'); r.addColorStop(0.25, '#d0d0d0'); r.addColorStop(0.6, '#ffffff22'); r.addColorStop(1, '#00000000'); // white: tinted per rarity
    g.fillStyle = r; g.fillRect(0, 0, 64, 64);
    return baked(c);
  })();
  private hearthGlow = 0; // > 0: the Hearthstone being cast (seconds)
  private hemi: THREE.HemisphereLight;
  private sky = new Sky();
  private under: DungeonKind | null = null; // in the cave, crypt or swamp (their own light and haze), and which
  private caveBits = new THREE.Group(); // torch flames and their glow, the cave mouths, the lantern
  private flames: { s: THREE.Sprite; pool: THREE.Mesh; k: number; sz?: number }[] = [];
  private lantern!: THREE.Mesh;
  private lastStep: { x: number; z: number; walked: number } | null = null; // footsteps: where he last was and how far he's walked since
  private shots = new Map<number, THREE.Object3D>();
  private bang: THREE.Sprite;
  private trail: SwordTrail;
  private time = 0;
  /** Frames drawn (far mobs' animations step on some of them). */
  private frameN = 0;

  constructor(canvas: HTMLCanvasElement, popLayer: HTMLElement, seed: number) {
    this.renderer = new THREE.WebGLRenderer({ canvas, antialias: GFX.aa, powerPreference: 'high-performance' }); this.renderer.localClippingEnabled = true; // (each zone's ground cut at the seam to the next: world.ts) // (anti-aliasing: Settings → Graphics, from the next launch)
    this.renderer.setPixelRatio(this.ratio);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.3;
    // Shadows: one 1024 px map from the sun, following the warrior, so everything near you casts one.
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFShadowMap;
    // The forest at midday: bright sky light, a high warm sun with short shadows, and a pale green haze in the distance
    // (it also hides where the world stops loading). A light CSS vignette softens the edges (no post-processing: too
    // slow on phones).
    const mist = 0x9cb8ac;
    this.scene.background = new THREE.Color(mist);
    this.scene.fog = new THREE.Fog(mist, 48 * SIGHT.k, 100 * SIGHT.k);
    this.hemi = new THREE.HemisphereLight(0xe8f0ff, 0x4a5638, 1.45);
    this.scene.add(this.hemi);
    const sun = new THREE.DirectionalLight(0xffe8c4, 2.9);
    sun.castShadow = true;
    sun.shadow.mapSize.set(1024, 1024);
    Object.assign(sun.shadow.camera, { left: -20, right: 20, top: 26, bottom: -14, near: 1, far: 70 });
    sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.05;
    this.scene.add(sun, sun.target);
    this.sun = sun;
    this.scene.add(this.ambient.points);
    this.scene.add(this.sky.group, this.sky2.group); this.sky2.group.visible = false; // (the sky dome and the far skyline: sky.ts)
    setTerrain(this.renderer, seed, zone(seed)); // (the hills: before the world's built on them)
    this.world = new WorldView(this.scene, seed);
    this.worldSeed = seed;
    this.folk = new Folk(this.scene);
    this.folk.reset(zone(seed));
    this.things = new QuestThings(this.scene, this.glowTex);
    this.chests = new Chests(this.scene, this.glowTex);
    this.usable = new Usable(this.scene);
    // The guide arrow: a golden chevron at the edge of the screen, on the side where the target is.
    this.arrow = document.getElementById('guide')!;
    // (level tags drawn before the game's font had loaded are redrawn once it has)
    void document.fonts?.ready.then(() => { this.tags.clear(); for (const v of this.enemies.values()) v.lvlKey = ''; });
    this.fx = new Fx(this.scene, this.camera, popLayer);
    this.fx.warm(this.renderer);
    this.player = makeFigure('knight');
    this.scene.add(this.player.root);
    this.horse = makeFigure('horse');
    this.horse.root.visible = false;
    this.player.root.add(this.horse.root);
    this.standY = this.player.body.position.y;
    loop(this.horse, 'Idle');
    this.gryphon = makeFigure('gryphon', 3.3);
    this.gryphon.root.visible = false;
    this.player.root.add(this.gryphon.root);
    loop(this.gryphon, 'Idle');
    this.playerShadow = this.blob(0.55);
    // The Priest's Power Word: Shield: a faint golden bubble round her while it holds.
    this.bubble = new THREE.Mesh(new THREE.SphereGeometry(1.05, 20, 14), new THREE.MeshBasicMaterial({ color: 0xffe890, transparent: true, opacity: 0.16, blending: THREE.AdditiveBlending, depthWrite: false }));
    this.bubble.position.y = 0.95; this.bubble.visible = false; this.scene.add(this.bubble);
    loop(this.player, 'Idle');
    this.trail = new SwordTrail(this.player.body.getObjectByName('1H_Sword')!); // (still tracks the hand when another weapon is shown)
    this.scene.add(this.trail.mesh);
    this.cls = 'knight';
    this.scene.add(this.trapMesh);
    // The red arrow over the enemy you're attacking, pointing down at it, bobbing slowly.
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const g = c.getContext('2d')!;
    g.beginPath(); g.moveTo(40, 14); g.lineTo(88, 14); g.lineTo(88, 58); g.lineTo(112, 58); g.lineTo(64, 116); g.lineTo(16, 58); g.lineTo(40, 58); g.closePath();
    g.lineJoin = 'round'; g.lineWidth = 12; g.strokeStyle = '#1a0606'; g.stroke(); g.fillStyle = '#ffffff'; g.fill();
    const tex = baked(c); tex.colorSpace = THREE.SRGBColorSpace;
    this.bang = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, color: 0xff5a3c }));
    this.bang.scale.setScalar(0.9); this.bang.renderOrder = 20; this.bang.visible = false;
    this.scene.add(this.bang);
    this.applyGfx();
  }

  /** The zone's drifting particles (gfx.ts). */
  private ambient = new Ambient();
  /** Put the Graphics settings into effect (gfx.ts; Settings → Graphics). Anti-aliasing waits for the next launch. */
  applyGfx() {
    const sun = this.sun, q = GFX.shadows === 'high' && this.lite ? 'low' : GFX.shadows;
    sun.castShadow = q !== 'off';
    if (q !== 'off') {
      const reach = SHADOW_REACH[GFX.shadowDist], size = SHADOW_MAP[q] * (q === 'high' && GFX.shadowDist === 'far' ? 2 : 1);
      this.renderer.shadowMap.type = q === 'low' ? THREE.BasicShadowMap : THREE.PCFShadowMap;
      if (sun.shadow.mapSize.x !== size) { sun.shadow.mapSize.set(size, size); sun.shadow.map?.dispose(); sun.shadow.map = null; }
      Object.assign(sun.shadow.camera, { left: -20 * reach, right: 20 * reach, top: 26 * reach, bottom: -14 * reach, far: 70 + 20 * (reach - 1) });
      sun.shadow.camera.updateProjectionMatrix();
    }
    // With no shadows from the sun, the soft blob under each figure darkens to stand in for them.
    BLOB_MAT.opacity = q === 'off' ? BLOB.off : BLOB.on;
    for (const v of this.enemies.values()) showOutlines(v.fig.root); // (the mobs' outlines: gfx.ts STANDOUT)
    const sz = this.renderer.getSize(new THREE.Vector2()); this.fitRatio(sz.x, sz.y); this.renderer.setSize(sz.x, sz.y, false);
    this.world?.cover.refresh();
  }

  /** Where on screen (px) to put the health and rage bars: just over the warrior's head. */
  /** An enemy's debuffs, in the order they went on (as over its health bar). */
  debuffsOf(id: number): readonly string[] { return this.enemies.get(id)?.order ?? []; }

  /** Which buildings glow as ones you can use. */
  usableBuildings(list: UsablePiece[]) { this.usable.set(list); }
  /** What each quest giver has over their head. */
  giverMarks(marks: GiverMark[]) { this.folk.setMarks(marks); }
  /** The flight master's wing green (a flight path to learn) or gold. */
  flightNew(fresh: boolean) { this.folk.setFlightNew(fresh); }
  /** Who's out in the zone with quests (by its landmarks), and their marks. */
  contacts(list: Contact[]) { this.folk.setContacts(list); }
  /** Someone out in the zone drawn near a point on the screen (their giver's index), if any. */
  contactAt(x: number, y: number) { const c = this.renderer.domElement; return this.folk.contactAt(x, y, this.camera, c.clientWidth, c.clientHeight); }
  /** A quest's thing in the world drawn near a point on the screen (its id), if any. */
  nodeAt(x: number, y: number) { const c = this.renderer.domElement; return this.things.nodeAt(x, y, this.camera, c.clientWidth, c.clientHeight); }
  /** Whether the treasure chest is drawn near a point on the screen, for tapping it. */
  chestAt(x: number, y: number) { const c = this.renderer.domElement; return this.chests.at(x, y, this.camera, c.clientWidth, c.clientHeight); }
  /** The quest giver drawn nearest a point on the screen, if any. */
  giverAt(x: number, y: number) { const c = this.renderer.domElement; return this.folk.giverAt(x, y, this.camera, c.clientWidth, c.clientHeight); }

  /** Whether a point on the screen is on a building of the town (its footprint, drawn bigger than the pack has it, up to
   *  its roof): for tapping the barracks or the archery range. */
  buildingAt(x: number, y: number, b: { x: number; z: number; r: number }): boolean {
    const c = this.renderer.domElement, ray = new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2(x / c.clientWidth * 2 - 1, 1 - y / c.clientHeight * 2), this.camera);
    const half = (b.r || 2) * 1.7, y0 = heightAt(b.x, b.z); // (r 0: a building walled by its footprint's posts (homes, the tavern): its size by hand)
    return ray.ray.intersectsBox(new THREE.Box3(new THREE.Vector3(b.x - half, y0, b.z - half), new THREE.Vector3(b.x + half, y0 + 8, b.z + half)));
  }

  /** The enemy drawn nearest a point on the screen (within 56 px of its body), for tapping one to target it. */
  enemyAt(x: number, y: number): number | null {
    const c = this.renderer.domElement;
    let best: number | null = null, bestD = 56;
    for (const [id, v] of this.enemies) {
      if (!v.bar.visible) continue; // (dead, lying)
      const p = v.fig.root.position.clone(); p.y += v.stars.position.y * 0.5 + heightAt(p.x, p.z); p.project(this.camera);
      if (p.z > 1) continue;
      const d = Math.hypot((p.x + 1) / 2 * c.clientWidth - x, (1 - p.y) / 2 * c.clientHeight - y);
      if (d < bestD) { bestD = d; best = id; }
    }
    return best;
  }

  /** Whether a body with quest items in it (sparkling) is drawn near a point on the screen, for tapping one to loot. */
  corpseAt(x: number, y: number): boolean {
    const c = this.renderer.domElement;
    for (const v of this.enemies.values()) {
      if (!v.sparkle?.visible) continue;
      const p = v.sparkle.position.clone(); p.y += 0.4; p.project(this.camera);
      if (p.z > 1) continue;
      if (Math.hypot((p.x + 1) / 2 * c.clientWidth - x, (1 - p.y) / 2 * c.clientHeight - y) < 60) return true;
    }
    return false;
  }

  /** Where his feet are on screen (for the pop-ups under him). */
  underFeet(): { x: number; y: number } {
    const v = this.player.root.position.clone(); v.y += heightAt(v.x, v.z);
    v.project(this.camera);
    const c = this.renderer.domElement;
    return { x: (v.x + 1) / 2 * c.clientWidth, y: (1 - v.y) / 2 * c.clientHeight };
  }

  overHead(): { x: number; y: number } {
    const v = this.player.root.position.clone(); v.y += VITALS_HEIGHT + heightAt(v.x, v.z);
    v.project(this.camera);
    const c = this.renderer.domElement;
    return { x: (v.x + 1) / 2 * c.clientWidth, y: (1 - v.y) / 2 * c.clientHeight };
  }

  /** Where his feet are on the screen (CSS pixels). */
  underFoot(): { x: number; y: number } {
    const v = this.player.root.position.clone(); v.y = heightAt(v.x, v.z);
    v.project(this.camera);
    const c = this.renderer.domElement;
    return { x: (v.x + 1) / 2 * c.clientWidth, y: (1 - v.y) / 2 * c.clientHeight };
  }

  private lvlGeo = new THREE.PlaneGeometry(LEVEL_TAG, LEVEL_TAG);
  /** The quest-yellow sword shown beside the level of a mob the quest you're on asks for (drawn once). */
  private questMat = (() => {
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const g = cv.getContext('2d')!, path = new Path2D(GAME_ICONS.strike);
    g.translate(6, 6); g.scale(52 / 512, 52 / 512);
    g.shadowColor = '#000000e0'; g.shadowBlur = 5; g.shadowOffsetY = 1; g.fillStyle = '#ffd24a'; g.fill(path); g.fill(path); // (a soft shadow, no black outline: Steve 2026-12-18)
    const tex = baked(cv); tex.colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false });
  })();
  private tags = new Map<string, THREE.Texture>();
  /** A mob's level as a little picture (made once per level and colour): the number in its colour with a dark edge, or
   *  a red skull for one 10+ levels above you. */
  /** The debuffs' icons: each ability's own button icon (the same file, so it always matches), in a dark red frame, as
   *  WoW shows a debuff. */
  private bubble!: THREE.Mesh;
  private debuffImg = new Map<AbilityId, HTMLImageElement>();
  private debuffMats = new Map<AbilityId, THREE.MeshBasicMaterial>();
  private debuffMat(id: AbilityId) {
    const had = this.debuffMats.get(id); if (had) return had;
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const g = cv.getContext('2d')!;
    const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false });
    this.debuffMats.set(id, mat);
    const glyph = PAINTED_ONE.has(id) ? undefined : ARCHER_GLYPH[id];
    if (glyph) {
      // A glyph move: its button's glyph on its colour (layout.ts), in the same frame.
      const grad = g.createRadialGradient(26, 20, 4, 32, 32, 40); grad.addColorStop(0, glyph[0]); grad.addColorStop(1, glyph[1]);
      g.fillStyle = '#0a0607'; g.fillRect(0, 0, 64, 64); g.fillStyle = grad; g.fillRect(5, 5, 54, 54);
      g.save(); g.translate(12, 12); g.scale(40 / 512, 40 / 512); g.fillStyle = '#fff6e0'; const key = `ab_${id}`, turn = ICON_TURN[key], path = new Path2D(); path.addPath(new Path2D(GAME_ICONS[key] ?? ''), turn ? new DOMMatrix([...TURN_MATRIX[turn]]) : undefined); g.fill(path); g.restore();
      g.strokeStyle = '#c0281c'; g.lineWidth = 4; g.strokeRect(3, 3, 58, 58);
      return mat;
    }
    const img = new Image();
    img.onload = () => {
      g.fillStyle = '#0a0607'; g.fillRect(0, 0, 64, 64); g.drawImage(img, 5, 5, 54, 54);
      g.strokeStyle = '#c0281c'; g.lineWidth = 4; g.strokeRect(3, 3, 58, 58);
      t.needsUpdate = true;
    };
    this.debuffImg.set(id, img); img.src = ABILITY_ICON(id, this.weapon);
    return mat;
  }
  private weapon: Weapon = 'sword';
  /** The debuffs follow their buttons: the icons for the weapon type in your main hand. */
  rendIcon(weapon: Weapon) {
    this.weapon = weapon;
    for (const [id, img] of this.debuffImg) { const src = ABILITY_ICON(id, weapon); if (!img.src.endsWith(src.replace(/^\.\//, ''))) img.src = src; }
  }

  private levelTag(level: number, c: Con) {
    const key = `${level}|${c}`;
    let tex = this.tags.get(key);
    if (tex) return tex;
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const g = cv.getContext('2d')!;
    const colour = { grey: '#9d9d9d', green: '#40c040', white: '#f2ead8', red: '#ff3a2a', skull: '#ff3a2a' }[c];
    if (c === 'skull') {
      g.translate(6, 6); g.scale(52 / 512, 52 / 512);
      const path = new Path2D(GAME_ICONS.skull);
      g.shadowColor = '#000000e0'; g.shadowBlur = 5; g.shadowOffsetY = 1; g.fillStyle = colour; g.fill(path); g.fill(path);
    } else {
      g.font = `${level > 9 ? 40 : 46}px "Questfall Figures", "Marcellus", serif`; g.textAlign = 'center'; g.textBaseline = 'middle';
      g.shadowColor = '#000000e8'; g.shadowBlur = 6; g.shadowOffsetY = 1.5;
      g.fillStyle = colour; g.fillText(String(level), 32, 34); g.fillText(String(level), 32, 34);
    }
    tex = baked(cv); tex.colorSpace = THREE.SRGBColorSpace;
    this.tags.set(key, tex);
    return tex;
  }

  /** Point the guide arrow at the objective, from the edge of the screen on its side (clear of the bars at the top and
   *  the buttons at the bottom); hidden when the target's in view or you're close. */
  /** `goal`: the target (the arrow hides once it's near or on screen) and the point down the way there to point at. */
  pointTo(goal: { at: { x: number; z: number }; target: { x: number; z: number } } | null, dead: boolean) {
    const p = this.player.root.position, el = this.arrow;
    const hide = () => { if (!el.hidden) el.hidden = true; };
    if (!goal || dead || Math.hypot(goal.target.x - p.x, goal.target.z - p.z) < 12) return hide();
    const at = goal.at, d = Math.max(0.1, Math.hypot(at.x - p.x, at.z - p.z));
    const w = this.renderer.domElement.clientWidth, h = this.renderer.domElement.clientHeight;
    const screen = (x: number, z: number) => { const v = new THREE.Vector3(x, 1 + heightAt(x, z), z).project(this.camera); return { x: (v.x + 1) / 2 * w, y: (1 - v.y) / 2 * h, behind: v.z > 1 }; };
    const me = screen(p.x, p.z), there = screen(goal.target.x, goal.target.z);
    const box = { l: GUIDE.side, r: w - GUIDE.side, t: GUIDE.top, b: h - GUIDE.bottom };
    if (!there.behind && there.x > box.l && there.x < box.r && there.y > box.t && there.y < box.b) return hide();
    // From you towards it, out to the edge of that box. The way on screen comes from a point a few metres from you
    // towards it (always in view: the target itself can be past the camera's far plane, which flips its projection).
    const k0 = 4 / d, toward = screen(p.x + (at.x - p.x) * k0, p.z + (at.z - p.z) * k0);
    let dx = toward.x - me.x, dy = toward.y - me.y;
    const len = Math.hypot(dx, dy) || 1; dx /= len; dy /= len;
    const ox = Math.min(box.r, Math.max(box.l, me.x)), oy = Math.min(box.b, Math.max(box.t, me.y));
    const tx = dx > 0 ? (box.r - ox) / dx : dx < 0 ? (box.l - ox) / dx : Infinity;
    const ty = dy > 0 ? (box.b - oy) / dy : dy < 0 ? (box.t - oy) / dy : Infinity;
    const k = Math.min(tx, ty), bob = Math.sin(this.time * 5) * 4;
    el.hidden = false;
    el.style.transform = `translate(${ox + dx * (k + bob)}px, ${oy + dy * (k + bob)}px) rotate(${Math.atan2(dy, dx)}rad)`;
  }

  /** The enemies whose nameplates are up (your target's, and every one nearby unless Settings → Nameplates says
   *  target only): their little 3D bars are hidden, the plates drawn in their place. */
  private plated = new Set<number>();
  setPlated(ids: Iterable<number>) { this.plated = new Set(ids); }
  /** Where an enemy's nameplate goes on the screen (CSS pixels: the middle of its health bar), or null when there's
   *  none to show (it's gone, or off the screen). */
  plateAt(id: number | null): { x: number; y: number } | null {
    const v = id === null ? undefined : this.enemies.get(id);
    if (!v) return null;
    const p = v.bar.getWorldPosition(new THREE.Vector3()); p.y += heightAt(p.x, p.z); p.project(this.camera); // (the figures stand at 0: the ground's height is added in their shader)
    if (p.z > 1 || Math.abs(p.x) > 1.1 || Math.abs(p.y) > 1.1) return null;
    const c = this.renderer.domElement;
    return { x: (p.x + 1) / 2 * c.clientWidth, y: (1 - p.y) / 2 * c.clientHeight };
  }

  marker(id: number | null, now: boolean) {
    const v = id === null ? undefined : this.enemies.get(id);
    this.bang.visible = !!v;
    if (!v) return;
    const top = isBoss(v.type) ? 4.6 : v.type === 'brute' ? 3.3 : 2.6;
    this.bang.position.set(v.fig.root.position.x, top + 1.05 + Math.sin(this.time * 2.4) * 0.18, v.fig.root.position.z); // (above its health bar)
    (this.bang.material as THREE.SpriteMaterial).color.setHex(now ? 0xffd040 : 0xff2a1c);
    this.bang.scale.setScalar(0.75);
  }

  private blob(r: number) {
    // A soft contact shadow right under the feet; the sun casts the real one (darker with shadows off: applyGfx).
    const m = blobMesh(r);
    m.rotation.x = -Math.PI / 2; m.position.y = 0.015;
    this.scene.add(m);
    return m;
  }

  // Resolution follows the frame rate: it starts at up to 1.25× on a phone (sharp) and steps down a quarter at a time
  // while frames run slow (to 1×, plain CSS pixels), and back up once there's been plenty of headroom for a while. On a
  // bigger screen both ends shrink so the pixel count stays a phone's (resRange).
  private ratio = resRange(innerWidth, innerHeight)[0];
  private frames = 0; private spent = 0; private calm = 0; private stuck = 0;
  /** Shadows held at Low for the session: frames ran slow even at Auto's lowest resolution. */
  private lite = false;
  private adapt(realDt: number) {
    if (realDt > 0.25) return; // (a tab switch or a stall loading something: not the steady frame rate)
    this.frames++; this.spent += realDt;
    if (this.spent < RES.every) return;
    const avg = this.spent / this.frames; this.frames = 0; this.spent = 0;
    if (GFX.res !== 'auto') return; // (a fixed resolution: Settings → Graphics)
    const was = this.ratio, cap = GFX.fps / 60; // (at a 30 fps cap, slow and fast are halved)
    const s = this.renderer.getSize(new THREE.Vector2()), [hi, lo] = resRange(s.x, s.y);
    if (avg > 1 / (RES.slow * cap)) {
      // Still slow at the lowest resolution (a weak tablet's GPU): the sun's shadows drop to Low for this session.
      if (this.ratio <= lo && !this.lite && ++this.stuck >= RES.calm) { this.lite = true; this.applyGfx(); }
      this.ratio = Math.max(lo, this.ratio - 0.25); this.calm = 0;
    }
    else if (avg < 1 / (RES.fast * cap) && ++this.calm >= RES.calm) { this.ratio = Math.min(hi, this.ratio + 0.25); this.calm = 0; }
    if (this.ratio !== was) { this.renderer.setPixelRatio(this.ratio); this.renderer.setSize(s.x, s.y, false); }
  }

  /** The pixel ratio for a `w` × `h` screen: a fixed setting (scaled down on big screens as Auto is), or Auto's kept in its range. */
  private fitRatio(w: number, h: number) {
    const [hi, lo] = resRange(w, h);
    this.ratio = GFX.res === 'auto' ? Math.min(hi, Math.max(lo, this.ratio)) : Math.min(devicePixelRatio, RES_RATIO[GFX.res] * resRange(w, h, Infinity)[0] / RES.max);
    this.renderer.setPixelRatio(this.ratio);
  }

  resize(w: number, h: number) {
    this.fitRatio(w, h);
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  /** Everything round the start ready to show (the town's scenery and its folk), so nothing pops in. */
  prepare(s: State) { return Promise.all([this.world.whenReady(s.player.pos.x, s.player.pos.z), this.folk.loaded]).then(() => {}); }

  /** A fresh room: drop the old enemies' models. */
  /** How far you can see (1: the original view; Settings → View distance): the haze, the scenery built round you and
   *  the camera's far plane all scale with it. */
  setSight(k: number) {
    SIGHT.k = k; this.lightKey = ''; this.mist = -1;
    this.camera.far = Math.max(140, 118 * k + 30); this.camera.updateProjectionMatrix();
    const fog = this.scene.fog as THREE.Fog; fog.near = 48 * k; fog.far = 100 * k;
    this.world.refresh();
  }

  /** Into another zone (or the same one afresh). `shift`: walked through a pass or flown over the edge without a break,
   *  this far (m): the camera moves on with him, turned as it was. */
  reset(s: State, shift?: Vec) {
    // Each zone has its own map: rebuild the world when the seed changes (or take the one built ahead).
    const across = shift && this.seam && this.seam.seed === s.worldSeed && this.ahead?.world ? this.seam : null;
    if (across) {
      // Over the seam on foot: the zone next door, drawn in place all along, is now the one you're in, and the one you
      // left is drawn on past the seam behind you; every piece stays just where it was on screen.
      const was = this.world, wasSeed = this.worldSeed, now = this.ahead!.world!;
      setTerrain(this.renderer, s.worldSeed, zone(s.worldSeed));
      now.place({ x: 0, z: 0 }); was.place({ x: -across.off.x, z: -across.off.z }); now.blend(false); was.blend(true);
      this.world = now; this.worldSeed = s.worldSeed;
      this.ahead = { seed: wasSeed, world: was, at: [] };
      this.seam = { seed: wasSeed, exit: across.back, back: across.exit, off: { x: -across.off.x, z: -across.off.z } };
      setSeam(wasSeed, across.back.at, axes(across.back).n, this.seam.off);
      [this.sky, this.sky2] = [this.sky2, this.sky]; this.sky.layer(0); this.sky2.layer(1);
      this.lightKey = '';
      this.folk.reset(zone(s.worldSeed));
    } else if (s.worldSeed !== this.worldSeed) {
      this.dropSeam();
      this.scene.remove(this.world.group); this.world.dispose();
      setTerrain(this.renderer, s.worldSeed, zone(s.worldSeed)); // (only the hills' map and phases change: no shader is built again)
      const ready = this.ahead?.seed === s.worldSeed ? this.ahead.world : null;
      this.world = ready ?? new WorldView(this.scene, s.worldSeed);
      if (ready) { ready.setSeam(null); ready.place({ x: 0, z: 0 }); this.scene.add(ready.group); }
      else this.ahead?.world?.dispose();
      this.ahead = null;
      this.worldSeed = s.worldSeed;
      this.folk.reset(zone(s.worldSeed));
    }
    for (const v of this.enemies.values()) this.removeEnemy(v);
    this.enemies.clear();
    this.cheer = false; this.dead = false;
    for (const o of this.shots.values()) this.scene.remove(o);
    this.shots.clear();
    for (const g of this.beams.values()) this.scene.remove(g);
    this.beams.clear();
    for (const c of this.comets) this.scene.remove(c.head);
    for (const g of this.glows) this.scene.remove(g.s);
    this.comets = []; this.glows = [];
    this.buildCaveBits(s);
    this.camPos.set(s.player.pos.x, 0, s.player.pos.z);
    if (shift) { this.lastCam.x += shift.x; this.lastCam.z += shift.z; if (this.lastStep) { this.lastStep.x += shift.x; this.lastStep.z += shift.z; } return; } // (on without a break: running or flying on, the camera as it was)
    loop(this.player, 'Idle', 0);
    // The camera straight round behind him, the way he faces (landing in a zone: at the settlement's gate).
    if (this.cameraMode === 'behind') { this.camYaw = this.heading = s.player.facing; this.yawVel = 0; this.turning = false; this.offT = 0; }
    this.lastCam.set(s.player.pos.x, 0, s.player.pos.z);
  }

  /** Get the zone ahead ready a little at a time while you walk or fly on (its layout, its hills, its ground, then the
   *  scenery round where you'll come in, and the models along the way), so crossing over is only a swap. `setup`: done
   *  to its ground once it's built (the seam it's drawn to). */
  private prepareAhead(seed: number, at: () => Vec[], setup?: (w: WorldView) => void) {
    if (this.ahead?.seed === seed || seed === this.worldSeed) return;
    this.dropSeam();
    if (this.ahead?.world) this.ahead.world.dispose();
    const mine = { seed, world: null as WorldView | null, at: [] as Vec[] };
    this.ahead = mine;
    const live = () => this.ahead === mine;
    const later = (fn: () => void) => setTimeout(() => { if (live()) fn(); }, 30);
    later(() => {
      const z = zone(seed); // (laid out)
      later(() => {
        prepareTerrain(seed, z); // (its hills)
        later(() => {
          mine.at = at();
          const w = withTerrain(seed, () => new WorldView(this.scene, seed)); // (its ground, built on its own hills)
          this.scene.remove(w.group);
          setup?.(w);
          const [first, ...rest] = mine.at;
          if (first) w.update(first.x, first.z); // (the scenery round where you'll come in)
          mine.world = w;
          // (The models of what stands along the rest of the way, loaded now so it builds at once.)
          const kinds = new Set<string>();
          for (const p of rest) for (let i = -6; i <= 6; i += 2) for (let j = -6; j <= 6; j += 2) for (const q of cellProps(seed, Math.floor(p.x / CELL) + i, Math.floor(p.z / CELL) + j)) if (!q.kind.startsWith('_')) kinds.add(q.kind);
          for (const k of kinds) void loadProp(k);
        });
      });
    });
  }

  /** Stop drawing the zone next door past the seam (it's kept, ready, in case you come back). */
  private dropSeam() {
    if (!this.seam) return;
    if (this.ahead?.world) this.scene.remove(this.ahead.world.group);
    this.world.setSeam(null); setSeam(null); this.seam = null; this.lightKey = '';
  }

  /** What's ahead, each frame: the zone over the nearest pass, got ready once you're within `SEAM.ready` m of its mouth
   *  and drawn in place past the seam within `SEAM.show` (so it's there, out to the haze, long before you see the edge);
   *  or the one the gryphon's bound for. */
  private lookAhead(s: State, px: number, pz: number) {
    const f = s.player.flight;
    if (f) {
      this.dropSeam();
      if (f.leg !== 0) return;
      const seed = zoneSeed(s.townSeed, f.to), from = zoneKind(s.worldSeed) as ZoneKind;
      this.prepareAhead(seed, () => {
        const w = inbound(zone(seed), bearing(from, f.to)), L = Math.hypot(w.end.x - w.from.x, w.end.z - w.from.z), pts: Vec[] = [];
        for (let d = 0; d <= L; d += 40) pts.push({ x: w.from.x + (w.end.x - w.from.x) * d / L, z: w.from.z + (w.end.z - w.from.z) * d / L });
        return pts;
      });
      return;
    }
    const z = zone(s.worldSeed), here = zoneKind(s.worldSeed) as ZoneKind;
    let best: { e: ChunkExit; d: number } | null = null;
    for (const e of z.exits ?? []) { const d = Math.hypot(e.at.x - px, e.at.z - pz); if (!best || d < best.d) best = { e, d }; }
    const on = this.seam;
    if (on && (!best || best.e !== on.exit || best.d > View.SEAM.hide)) this.dropSeam();
    if (!best || best.d > View.SEAM.ready) return;
    const e = best.e, seed = zoneSeed(s.townSeed, e.to), owner = e.side === 'n' || e.side === 'w'; // (the mountains along the seam: the north or west pass's zone's)
    const backOf = () => zone(seed).exits?.find(x => x.to === here);
    this.prepareAhead(seed, () => { const b = backOf(); return b ? [b.at, b.land] : []; }, w => { const b = backOf(); if (b) w.setSeam({ at: b.at, n: axes(b).n, owner: !owner }); });
    const nb = this.ahead?.seed === seed ? this.ahead.world : null;
    if (this.seam || !nb || best.d > View.SEAM.show) return;
    const back = backOf();
    if (!back) return;
    // (Drawn in place: its ground moved so its pass's mouth meets ours, ours cut at the seam, the hills past it its own.)
    const off = { x: e.at.x - back.at.x, z: e.at.z - back.at.z };
    this.seam = { seed, exit: e, back, off };
    this.world.setSeam({ at: e.at, n: axes(e).n, owner });
    nb.setSeam({ at: back.at, n: axes(back).n, owner: !owner }); nb.place(off); this.world.blend(false); nb.blend(true);
    this.scene.add(nb.group);
    setSeam(seed, e.at, axes(e).n, off);
    this.lightKey = '';
  }
  /** How near a pass's mouth (m) the zone beyond is got ready, drawn in place, and let go again. */
  private static SEAM = { ready: 330, show: 260, hide: 290 };

  /** How thick the mist is at a point: in the air out past the zone's edge (the clouds the gryphon flies through
   *  between zones). On foot there's none: the zone next door is drawn in place. */
  private mistAt(s: State, px: number, pz: number) {
    const z = zone(s.worldSeed), smooth = (a: number, b: number, v: number) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
    if (s.player.flight) {
      const r = zoneRect(z), out = Math.max(r.x0 - px, px - r.x1, r.z0 - pz, pz - r.z1);
      return smooth(-60, FLIGHT.past * 0.6, out);
    }
    return 0;
  }

  private removeEnemy(v: EnemyView) {
    this.scene.remove(v.fig.root, v.shadow, v.zone);
    if (v.sparkle) this.scene.remove(v.sparkle);
  }

  private addEnemy(e: Enemy): EnemyView {
    const fig = enemyFigure(e.type);
    if (e.rare) fig.body.scale.multiplyScalar(RARE.size); // (a rare elite: drawn bigger)
    if (e.named) fig.body.scale.multiplyScalar(WANTED.size); // (a Wanted outlaw: a little bigger)
    if (e.torch || (TORCHBEARERS.has(e.type) && e.id % 3 === 0)) this.torchIn(fig); // (the outlaws: one in three carries a torch)
    markMob(fig.materials); // (lit apart from the world, so it stands out: gfx.ts STANDOUT)
    outline(fig.body); // (a thin dark outline, so it stands out from the ground: gfx.ts STANDOUT)
    this.scene.add(fig.root);
    const d = ENEMIES[e.type];
    // The strike zone: a faint wedge showing where the hit will land, filling up as the wind-up runs.
    const sector = (opacity: number) => {
      const g = new THREE.CircleGeometry(d.reach + 0.45, 28, -d.arc / 2, d.arc);
      g.rotateX(-Math.PI / 2); g.rotateY(-Math.PI / 2);
      return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0xff3020, transparent: true, opacity, depthWrite: false }));
    };
    const zone = new THREE.Group();
    zone.add(sector(0.18));
    const zoneFill = sector(0.4);
    zone.add(zoneFill);
    zone.position.y = 0.03; zone.visible = false;
    this.scene.add(zone);
    // Dizzy stars for stunned and staggered enemies.
    const stars = new THREE.Group();
    for (let k = 0; k < 3; k++) {
      const st = new THREE.Mesh(new THREE.OctahedronGeometry(0.09), new THREE.MeshBasicMaterial({ color: 0xffe25a }));
      st.position.set(Math.cos(k * 2.09) * 0.32, 0, Math.sin(k * 2.09) * 0.32);
      stars.add(st);
    }
    stars.visible = false;
    fig.root.add(stars);
    stars.position.y = isBoss(e.type) ? 3.7 : e.type === 'brute' ? 2.4 : 1.9;
    // A health bar, with its level to the left (coloured as WoW does by how it compares with yours; a skull for 10+
    // above), shown while it's up.
    const bar = new THREE.Group();
    // Thin and dark-framed, in a deep red.
    // (Drawn in the transparent pass, after the ground: the areas' floors fade at their edges, so they're drawn there too
    // and would cover an opaque bar.)
    const bg = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.07), new THREE.MeshBasicMaterial({ color: 0x080506, depthTest: false, depthWrite: false, transparent: true }));
    const fillGeo = new THREE.PlaneGeometry(0.76, 0.04); fillGeo.translate(0.38, 0, 0);
    const barFill = new THREE.Mesh(fillGeo, new THREE.MeshBasicMaterial({ color: 0xb02a1c, depthTest: false, depthWrite: false, transparent: true }));
    barFill.position.set(-0.38, 0, 0.001);
    bg.renderOrder = 10; barFill.renderOrder = 11;
    const lvl = new THREE.Mesh(this.lvlGeo, new THREE.MeshBasicMaterial({ transparent: true, depthTest: false, depthWrite: false }));
    lvl.position.set(-0.4 - LEVEL_TAG / 2, 0, 0.002); lvl.renderOrder = 12;
    const quest = new THREE.Mesh(this.lvlGeo, this.questMat);
    quest.scale.setScalar(0.8); quest.position.set(-0.4 - LEVEL_TAG * 1.25, 0, 0.002); quest.renderOrder = 12; quest.visible = false;
    // The debuffs (Rend, Sunder Armour): icons in a row on the bar's top edge while they last, in the order they went on.
    const debuffs = Object.fromEntries(DEBUFFS.map(id => {
      const m = new THREE.Mesh(this.lvlGeo, this.debuffMat(ownMove(this.cls, id)));
      m.scale.setScalar(0.85); m.position.set(0.3, LEVEL_TAG * 0.62, 0.003); m.renderOrder = 12; m.visible = false;
      return [id, m];
    })) as unknown as Record<Debuff, THREE.Mesh>;
    bar.add(bg, barFill, lvl, quest, ...Object.values(debuffs));
    bar.position.y = stars.position.y + 0.25;
    bar.visible = false;
    fig.root.add(bar);
    const v: EnemyView = { fig, type: e.type, shadow: this.blob(d.radius * 1.3), zone, zoneFill, stars, bar, barFill, flashT: 0, animDt: 0, last: '', lastPos: new THREE.Vector2(e.pos.x, e.pos.z), deadT: 0, spawnT: 0, lain: false, lvl, lvlKey: '', quest, debuffs, order: [],
      // (Half of each kind stand about in the library's idle and half in their own, and half fall its way: by id, so a
      // mob keeps its ways while in sight.)
      idle: CLIPS[e.type].idle === 'Idle' && e.id % 2 ? has(fig, 'UAL_Idle', 'Idle') : CLIPS[e.type].idle,
      death: (e.id >> 1) % 2 ? has(fig, 'UAL_Death', CLIPS[e.type].death) : CLIPS[e.type].death, blows: 0, hits: 0, atk: null };
    this.enemies.set(e.id, v);
    return v;
  }

  /** Draw a frame between two ticks. `dt` is animation time (0 during hit-stop). */
  render(prev: State, cur: State, alpha: number, dt: number, realDt: number) {
    this.time += dt; this.frameN++;
    const p0 = prev.player, p1 = cur.player;
    // Through a cave mouth: no sliding across the gap, and the camera jumps with you.
    const jump = Math.hypot(p1.pos.x - p0.pos.x, p1.pos.z - p0.pos.z) > 8;
    const px = jump ? p1.pos.x : lerp(p0.pos.x, p1.pos.x, alpha), pz = jump ? p1.pos.z : lerp(p0.pos.z, p1.pos.z, alpha);
    if (jump || Math.hypot(this.camPos.x - px, this.camPos.z - pz) > 30) this.camPos.set(px, 0, pz);
    // (Each zone its own light throughout, blended into the next one's across a seam at a pass.)
    { const sm = this.seam, t = sm ? (() => { const n = axes(sm.exit).n, d = (px - sm.exit.at.x) * n.x + (pz - sm.exit.at.z) * n.z, u = Math.max(0, Math.min(1, (d + 45) / 90)); return u * u * (3 - 2 * u); })() : 0;
      this.caveMode(lightOf(cur.worldSeed), sm ? lightOf(zoneSeed(cur.townSeed, sm.exit.to)) : null, t, cur.worldSeed, sm?.seed); }
    if (this.seam && this.ahead?.world) this.ahead.world.update(px - this.seam.off.x, pz - this.seam.off.z);
    { // (The mist in a pass or past the edge in the air: thicker and paler, its ends eased.)
      const m = this.mistAt(cur, px, pz);
      if (Math.abs(m - this.mist) > 0.004) {
        this.mist = m;
        const fog = this.scene.fog as THREE.Fog;
        const to = cur.player.flight ? View.CLOUDS : View.MIST;
        fog.near = this.haze.near + (to.near - this.haze.near) * m; fog.far = this.haze.far + (to.far - this.haze.far) * m;
        fog.color.copy(this.haze.colour).lerp(View.CLOUD, 0.55 * m);
      }
    }
    this.lookAhead(cur, px, pz);
    // (On the gryphon: up and away from the flight master, level in the air, and down by the next.)
    { const f = p1.flight, smooth = (t: number) => { const u = Math.max(0, Math.min(1, t)); return u * u * (3 - 2 * u); };
      const goal = f ? FLIGHT.alt * smooth(f.leg === 0 ? f.d / FLIGHT.climb : Math.hypot(f.end.x - f.from.x, f.end.z - f.from.z) / FLIGHT.climb - f.d / FLIGHT.climb) : 0;
      this.alt += (goal - this.alt) * (1 - Math.exp(-realDt * 6)); if (!f && this.alt < 0.02) this.alt = 0; }
    this.drawCave(px, pz, realDt);
    this.player.root.position.set(px, this.alt, pz);
    this.bubble.visible = (p1.shield ?? 0) > 0; if (this.bubble.visible) { this.bubble.position.set(px, 0.95, pz); (this.bubble.material as THREE.MeshBasicMaterial).opacity = 0.12 + 0.05 * Math.sin(this.time * 3); }
    this.player.root.rotation.y = lerpAngle(p0.facing, p1.facing, alpha);
    this.playerShadow.position.set(px, 0.015, pz);
    // Footsteps: one every 1.4 m walked (not while charging).
    if (this.lastStep) {
      const d = Math.hypot(px - this.lastStep.x, pz - this.lastStep.z);
      if (d > 3) this.lastStep = { x: px, z: pz, walked: 0 }; // a teleport or a new run
      else if (p1.action.kind !== 'charge') {
        this.lastStep.walked += d; this.lastStep.x = px; this.lastStep.z = pz;
        if (this.lastStep.walked > (p1.mounted ? 1.1 : 1.4) && cur.phase === 'fight') { this.lastStep.walked = 0; const g = groundOf(cur.place); if (p1.mounted) sfx.hoof(g); else sfx.step(g); } // (hooves on the horse)
      } else { this.lastStep.x = px; this.lastStep.z = pz; }
    } else this.lastStep = { x: px, z: pz, walked: 0 };
    this.ghostly(cur);
    this.lastDt = dt; this.animatePlayer(cur);
    this.player.mixer.update(dt);
    if (this.shotAt >= 0) this.shotAt += dt;
    const tr = cur.trap; this.trapMesh.visible = !!tr; if (tr) { this.trapMesh.position.set(tr.x, 0.06, tr.z); this.trapMesh.rotation.y += dt * 0.6; }
    if (cur.style === 'two' && !p1.mounted) bothHands(this.player.root); // (both hands on a two-handed weapon)
    if (this.horse.root.visible) this.horse.mixer.update(dt);
    this.folk.update(dt, { x: px, z: pz }, this.time);
    this.things.sync(cur, this.time);
    this.chests.sync(cur, this.time, dt);
    this.usable.update(this.time, px, pz);
    // The swoosh follows the blade from just before the hit through the follow-through (the Warrior's sword only).
    const a = p1.action;
    const swinging = this.form ? false : a.kind === 'swing' ? a.t > SWING.windup * 0.4 && a.t < SWING.windup + SWING.recover * 0.5
      : a.kind === 'ability' ? a.t > STRIKE.windup * 0.4 && a.t < STRIKE.windup + STRIKE.recover * 0.5
      : a.kind === 'clap' ? a.t > THUNDERCLAP.windup * 0.4 && a.t < THUNDERCLAP.windup + 0.08 : false;
    this.trail.update(realDt, swinging, a.kind === 'ability' || a.kind === 'clap' ? 1 : a.kind === 'swing' && a.with !== 'auto' ? 0.6 : 0,
      a.kind === 'swing' && a.with === 'heroic' ? 0xff2a18 : a.kind === 'swing' && a.with === 'cleave' ? 0x3cff70 : null); // (Heroic Strike red, Cleave green)
    this.drawLoot(cur, realDt);
    this.drawHearth(px, pz, realDt);
    this.drawShots(prev, cur, alpha, realDt);
    this.playerFlash = Math.max(0, this.playerFlash - realDt);
    flash(this.player, this.playerFlash > 0 ? 0.9 : 0, 0xff2020);

    this.drawPet(prev, cur, alpha, dt, realDt);
    const seen = new Set<number>(), wanted = questWanted(cur);
    for (const e of cur.enemies) {
      seen.add(e.id);
      const v = this.enemies.get(e.id) ?? (enemyReady(e.type) ? this.addEnemy(e) : null);
      if (!v) continue; // (its model still on its way: drawn once it's in)
      const e0 = prev.enemies.find(x => x.id === e.id) ?? e;
      const x = lerp(e0.pos.x, e.pos.x, alpha), z = lerp(e0.pos.z, e.pos.z, alpha);
      v.fig.root.position.set(x, 0, z);
      v.fig.root.rotation.y = lerpAngle(e0.facing, e.facing, alpha);
      v.shadow.position.set(x, 0.015, z);
      this.animateEnemy(v, e, x, z, dt);
      // (Far off, a mob's animation is stepped every second or fourth frame, with the time saved up, so the many more in
      // sight since the view went further cost little: at that size nobody sees the difference.)
      v.animDt += dt;
      const far = Math.hypot(x - this.camera.position.x, z - this.camera.position.z), every = far > 75 ? 4 : far > 45 ? 2 : 1;
      if ((this.frameN + e.id) % every === 0) { v.fig.mixer.update(v.animDt); v.animDt = 0; }
      v.flashT = Math.max(0, v.flashT - realDt);
      const shine = e.state === 'dead' && v.flashT <= 0 && (!!e.loot?.length || !!e.items?.length) && v.deadT >= 0.6; // (a body with loot in it glows, pulsing)
      flash(v.fig, v.flashT > 0 ? 0.55 : shine ? 0.32 + Math.sin(this.time * 3.5) * 0.14 : e.state === 'staggered' ? 0.25 + Math.sin(this.time * 18) * 0.15 : 0, shine ? this.lootColour(e) : e.state === 'staggered' && v.flashT <= 0 ? 0xffd040 : 0xffffff);
      v.bar.visible = e.state !== 'dead' && e.state !== 'lying' && !this.plated.has(e.id); // (those with a nameplate show it instead: plateAt)
      v.barFill.scale.x = Math.max(0.001, e.hp / e.maxHp);
      // Debuffs on: added to the end of the row as they go on, dropped as they wear off.
      for (const [id, on] of [['rend', e.bleed > 0 && !e.poison], ['sunder', e.sunderT > 0], ['sting', e.bleed > 0 && !!e.poison], ['mark', (e.markT ?? 0) > 0]] as [Debuff, boolean][]) {
        const k = v.order.indexOf(id);
        if (on && k < 0) v.order.push(id); else if (!on && k >= 0) v.order.splice(k, 1);
      }
      for (const id of DEBUFFS) v.debuffs[id].visible = false;
      v.order.forEach((id, k) => { const m = v.debuffs[id]; m.visible = true; m.material = this.debuffMat(ownMove(this.cls, id)); m.position.x = 0.3 + k * LEVEL_TAG * 0.9; });
      v.quest.visible = questMob(cur, e, wanted); // one the quest needs (or the Chieftain, while he's up)
      const c = con(e.level, cur.level), key = `${e.level}|${c}`;
      if (key !== v.lvlKey) { v.lvlKey = key; (v.lvl.material as THREE.MeshBasicMaterial).map = this.levelTag(e.level, c); (v.lvl.material as THREE.MeshBasicMaterial).needsUpdate = true; }
      v.bar.quaternion.copy(this.camera.quaternion);
      v.bar.quaternion.premultiply(v.fig.root.quaternion.clone().invert());
    }
    for (const [id, v] of this.enemies) if (!seen.has(id)) { this.removeEnemy(v); this.enemies.delete(id); }

    this.world.update(px, pz);
    // The sun (and its shadow map) follows the warrior; snapped to texels so shadows don't shimmer as you move.
    const snap = 40 * SHADOW_REACH[GFX.shadowDist] / this.sun.shadow.mapSize.x, sx = Math.round(px / snap) * snap, sz = Math.round(pz / snap) * snap;
    this.sun.position.set(sx - 8, 26, sz + 6); // high, a little west: short midday shadows
    this.sun.target.position.set(sx, 0, sz - 4);
    this.fx.update(realDt);
    this.updateCamera(px, pz, this.player.root.rotation.y, realDt);
    U.time.value = this.time; this.ambient.update(px, pz, this.camera, this.renderer.domElement.height);
    this.sky.update(this.camera, this.time, this.sunDir.subVectors(this.sun.position, this.sun.target.position)); if (this.sky2.group.visible) this.sky2.update(this.camera, this.time, this.sunDir);
    outlineFor(this.camera, this.renderer.domElement.clientHeight);
    this.renderer.render(this.scene, this.camera);
    this.adapt(realDt);
  }

  /** Fallen and released, as WoW: your body lies where it fell (its death's last frame) and you're a pale see-through
   *  ghost; back to life, both go. */
  private ghostly(s: State) {
    const ghost = s.phase === 'ghost' && !!s.corpse;
    if (ghost && !this.corpse) {
      const f = this.form?.fig ?? this.player, src = f.body, clip = f.actions[this.form ? CLIPS[this.form.model as 'bear' | 'tiger'].death : this.fall]?.getClip();
      const body = cloneSkinned(src), g = new THREE.Group();
      if (clip) { const mx = new THREE.AnimationMixer(body), a = mx.clipAction(clip); a.setLoop(THREE.LoopOnce, 1); a.clampWhenFinished = true; a.play(); mx.setTime(clip.duration - 0.01); }
      g.add(body); g.position.set(s.corpse!.x, 0, s.corpse!.z); g.rotation.y = this.player.root.rotation.y;
      this.scene.add(g); this.corpse = g;
    } else if (!ghost && this.corpse) { this.scene.remove(this.corpse); this.corpse = null; }
    if (ghost && !this.ghosted) {
      const kept = new Map<THREE.Mesh, THREE.Material | THREE.Material[]>();
      const pale = (m: THREE.Material) => {
        const c = m.clone() as THREE.MeshStandardMaterial;
        c.transparent = true; c.opacity = 0.45; c.depthWrite = false;
        if (c.color) c.color.lerp(new THREE.Color(0xd8ecff), 0.6);
        if (c.emissive) { c.emissive.setHex(0x6f9fd0); c.emissiveIntensity = 0.6; }
        return c;
      };
      this.player.root.traverse(o => { const m = o as THREE.Mesh; if (!m.isMesh || !m.material) return; kept.set(m, m.material); m.material = Array.isArray(m.material) ? m.material.map(pale) : pale(m.material); });
      this.ghosted = kept; this.playerShadow.visible = false;
    } else if (!ghost && this.ghosted) {
      for (const [m, mat] of this.ghosted) { const old = m.material; for (const x of Array.isArray(old) ? old : [old]) x.dispose(); m.material = mat; }
      this.ghosted = null; this.playerShadow.visible = true;
    }
  }

  /** Where he sits on the gryphon (m up and forward from where he'd stand). */
  private static GRYPHON_SEAT = { y: 1.35, z: -0.05 };
  /** The gryphon's wings beating as it flies (its own clips are for the ground): each wing's bones swung up and down. */
  private flap() {
    const t = this.time * 3.2, beat = Math.sin(t), g = this.gryphon.body;
    for (const side of ['L', 'R'] as const) {
      const sgn = side === 'L' ? 1 : -1;
      [1, 2, 3].forEach((n, i) => { const b = g.getObjectByName(`wing${n}${side}`) ?? g.getObjectByName(`wing${n}.${side}`); if (b) b.rotation.z += sgn * (0.55 * beat - 0.15) * (i === 0 ? 1 : 0.45); });
    }
  }

  private animatePlayer(s: State) {
    const p = s.player, a = p.action, f = this.player;
    if (s.phase !== 'dead') this.dead = false;
    // The Druid in a form: the beast in her place (back to herself on the horse).
    const want = s.cls === 'druid' && !p.mounted ? (s.style === 'two' ? 'tiger' : 'bear') : null;
    if (this.form && this.form.model !== want) { f.root.remove(this.form.fig.root); this.form = null; f.body.visible = true; }
    if (want && !this.form && !ready(want)) void request([want]); // (the beast's model still on its way: herself till it's in)
    if (want && !this.form && ready(want)) {
      const fig = makeFigure(want, want === 'bear' ? 1.5 : 1.15);
      fig.root.position.set(0, 0, 0); f.root.add(fig.root); this.form = { fig, model: want }; f.body.visible = false;
      const pos = f.root.position; this.fx.ring(new THREE.Vector3(pos.x, 0.1, pos.z), 1.4, 0x8ad05a, 0.45, 0.3); this.fx.sparksAt(new THREE.Vector3(pos.x, 0.6, pos.z), new THREE.Vector3(0, 0.8, 0), 16, 0xc0f080);
    }
    if (this.form) {
      const g = this.form.fig, c = CLIPS[want!], d = ENEMIES[want!], speed = Math.hypot(p.vel.x, p.vel.z);
      g.root.position.y = 0;
      if (s.phase === 'dead') { if (!this.dead) { this.dead = true; once(g, c.death, 0.1); } }
      else if ((a.kind === 'swing' || a.kind === 'ability' || a.kind === 'clap') && speed <= 0.6) { // (on the run, the beast just runs)
        const w = a.kind === 'swing' ? SWING : a.kind === 'clap' ? THUNDERCLAP : STRIKE;
        scrub(g, d.clipAttack, clipTime(a.t, w.windup, w.recover, d.clipFrom, d.clipImpact, d.clipTo), 0.05);
      } else if (a.kind === 'charge' || speed > 0.6) loop(g, c.run, 0.15, c.runScale * Math.max(0.7, speed / 5));
      else loop(g, c.idle, 0.2);
      g.mixer.update(this.lastDt);
      return;
    }
    // On the flight master's gryphon: sat on its back, its wings beating (slower and spread as it glides).
    this.gryphon.root.visible = !!p.flight;
    if (p.flight) {
      this.horse.root.visible = false;
      f.body.position.set(0, this.standY + View.GRYPHON_SEAT.y, View.GRYPHON_SEAT.z);
      this.playerShadow.scale.setScalar(2.2);
      loop(f, 'Sit_Chair_Pose', 0.08);
      loop(this.gryphon, 'Run', 0.3, 0.55);
      this.gryphon.mixer.update(this.lastDt);
      this.flap();
      return;
    }
    // On the horse: up in the saddle, the horse galloping (or standing) under him; his shadow grows to the horse's.
    this.horse.root.visible = p.mounted;
    f.body.position.set(0, this.standY + (p.mounted ? this.seat.y : 0), p.mounted ? this.seat.z : 0);
    this.playerShadow.scale.setScalar(p.mounted ? 2 : 1);
    if (p.mounted) {
      const speed = Math.hypot(p.vel.x, p.vel.z);
      loop(f, 'Sit_Chair_Pose', 0.08);
      if (speed > 0.6) loop(this.horse, 'Gallop', 0.15, Math.max(0.7, speed / 9)); else loop(this.horse, 'Idle', 0.2);
      return;
    }
    if (s.phase === 'dead') { if (!this.dead) { this.dead = true; this.fall = Math.random() < 0.5 ? has(f, 'UAL_Death', 'Death_A') : 'Death_A'; once(f, this.fall, 0.1); } return; }
    // The Hearthstone's cast: hands raised, a spell gathering (Steve 2026-12-18), till it's done or stopped.
    if (p.hearthT > 0 && f.actions.Spellcast_Long) { loop(f, 'Spellcast_Long', 0.2); return; }
    // The Archer: her bow out while she shoots, or has a target out of reach and stands to shoot it.
    // The Archer: standing with a target, she shoots (the clip from each arrow loosed) or holds aim; moving, she runs
    // (her arrows fly all the same).
    // The Mage the same way: the cast from each bolt, or standing ready.
    if (isCaster(s.cls) && p.auto && p.target !== null && a.kind === 'none' && Math.hypot(p.vel.x, p.vel.z) < 0.6) {
      if (this.shotAt >= 0 && this.shotAt < 0.7) { scrub(f, 'Spellcast_Shoot', 0.15 + this.shotAt * 1.1, 0.06); return; }
      loop(f, 'Idle', 0.15); return;
    }
    if (s.cls === 'archer' && p.auto && p.target !== null && a.kind === 'none' && Math.hypot(p.vel.x, p.vel.z) < 0.6) {
      if (this.shotAt >= 0 && this.shotAt < 0.75) { scrub(f, '2H_Ranged_Shoot', 0.3 + this.shotAt, 0.06); return; }
      loop(f, '2H_Ranged_Aiming', 0.15); return;
    }
    // Swings and instant abilities: stood still, the whole body; on the run (they never root him), the upper body
    // only, his legs running on under it.
    const run = Math.hypot(p.vel.x, p.vel.z), play = (clip: string, time: number, fade: number) =>
      run > 0.6 ? runAndScrub(f, 'Running_A', Math.max(0.7, run / 5.6 * 1.15), clip, time, fade) : scrub(f, clip, time, fade);
    if (a.kind === 'swing') {
      // Auto attack's swings take turns through the style's (the off hand its own); Heroic Strike and Cleave theirs.
      const c = SWING_CLIPS[s.style], k = a.hand === 'off' ? c.off ?? c.main[0] : a.with === 'heroic' ? c.heroic : a.with === 'cleave' ? c.cleave : c.main[a.n % c.main.length];
      play(k.clip, clipTime(a.t, SWING.windup, SWING.recover, k.from, k.impact, k.to), 0.05);
      return;
    }
    if (a.kind === 'ability') {
      const k = ABILITY_CLIPS[a.id][s.style];
      play(k.clip, clipTime(a.t, STRIKE.windup, STRIKE.recover, k.from, k.impact, k.to), 0.04);
      return;
    }
    if (a.kind === 'clap') {
      const c = THUNDERCLAP;
      if (s.cls === 'rogue') { play('Dualwield_Melee_Attack_Slice', clipTime(a.t, c.windup, c.recover, 0.2, 0.55, 1.0), 0.04); return; } // (Fan of Knives: a sweep of both blades; her figure has no two-handed clips)
      play(c.clip, clipTime(a.t, c.windup, c.recover, c.clipFrom, c.clipImpact, c.clipTo), 0.04);
      return;
    }
    if (a.kind === 'charge') { scrub(f, 'Blocking', 0.4, 0.05); return; }
    if (a.kind === 'recover') { scrub(f, 'Block_Attack', 0.35 + a.t * 2, 0.04); return; }
    if (this.cheer && Math.hypot(p.vel.x, p.vel.z) < 0.2 && p.action.kind === 'none') { this.cheer = false; once(f, 'Cheer', 0.2); return; }
    if (f.current === f.actions.Cheer && f.actions.Cheer.isRunning() && Math.hypot(p.vel.x, p.vel.z) < 0.2) return;
    const speed = Math.hypot(p.vel.x, p.vel.z);
    if (speed > 0.6) loop(f, 'Running_A', 0.12, Math.max(0.7, speed / 5.6 * 1.15));
    else if (f.current && /^(Hit_A|UAL_Hit_)/.test(f.current.getClip().name) && f.current.isRunning()) return;
    else loop(f, s.style === 'two' ? '2H_Melee_Idle' : 'Idle', 0.18); // (two-handed: the weapon held ready)
  }

  /** WoW's loot glitter: a few gold glints twinkling over a body while there are quest items in it. */
  /** The colour a body with loot in it shines: an epic's purple, a blue's blue, else gold. */
  private lootColour(e: Enemy) {
    const has = (r: Rarity) => e.items?.some(i => (i.rarity ?? 'green') === r);
    return has('epic') ? 0xc070ff : has('blue') ? 0x5aa8ff : has('green') ? 0x40ff60 : e.loot?.length ? 0xffd040 : 0xd8d8d8; // (by the best in it: an epic's purple, a blue's blue, a green's green, quest items gold, only greys grey)
  }

  /** WoW's loot glitter, made plain on a phone (Steve: "needs to be more obvious"): a soft pulsing halo over the body and
   *  a dozen bright glints twinkling and drifting up off it, while there are quest items or gear in it (the body itself
   *  also glows: render). */
  private drawSparkle(v: EnemyView, e: Enemy, x: number, z: number) {
    const on = (!!e.loot?.length || !!e.items?.length) && v.deadT >= 0.6; // (once it has fallen)
    if (!on) { if (v.sparkle) v.sparkle.visible = false; return; }
    const best = this.lootColour(e);
    if (!v.sparkle) {
      v.sparkle = new THREE.Group();
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: best, transparent: true, opacity: 0.5, blending: THREE.AdditiveBlending, depthWrite: false }));
      halo.position.y = 0.45; halo.scale.setScalar(2.4); halo.renderOrder = 5;
      v.sparkle.add(halo);
      for (let k = 0; k < 12; k++) {
        const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: k % 3 ? best : 0xfffbe0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: false }));
        const a = k * 2.4, r = 0.2 + (k % 4) * 0.2;
        s.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); s.renderOrder = 6;
        v.sparkle.add(s);
      }
      this.scene.add(v.sparkle);
    }
    v.sparkle.visible = true;
    v.sparkle.position.set(x, heightAt(x, z), z);
    v.sparkle.children.forEach((s, k) => {
      const m = (s as THREE.Sprite).material as THREE.SpriteMaterial;
      if (k === 0) { m.color.setHex(best); m.opacity = 0.4 + Math.sin(this.time * 3.5) * 0.18; s.scale.setScalar(2.2 + Math.sin(this.time * 3.5) * 0.3); return; }
      if ((k - 1) % 3) m.color.setHex(best);
      const tw = Math.max(0, Math.sin(this.time * (3.1 + k * 0.37) + k * 1.7)), rise = (this.time * 0.45 + k * 0.23) % 1;
      s.scale.setScalar((0.18 + tw * 0.6) * (1 - rise * 0.5));
      s.position.y = 0.15 + rise * 1.5;
      m.opacity = Math.min(1, (1 - rise) * 1.6);
    });
  }

  private animateEnemy(v: EnemyView, e: Enemy, x: number, z: number, dt: number) {
    const c = CLIPS[e.type], d = ENEMIES[e.type], f = v.fig;
    const moved = Math.hypot(x - v.lastPos.x, z - v.lastPos.y) / Math.max(dt, 1e-4);
    v.lastPos.set(x, z);
    v.zone.visible = e.state === 'windup';
    v.stars.visible = e.state === 'stunned' || e.state === 'staggered';
    if (v.stars.visible) v.stars.rotation.y += dt * 6;
    const changed = v.last !== e.state;
    v.last = e.state;
    switch (e.state) {
      case 'lying':
        // Lying among the bones, still as the rest of them.
        v.lain = true; f.root.scale.setScalar(1);
        if (f.actions.Skeletons_Inactive_Floor_Pose) scrub(f, 'Skeletons_Inactive_Floor_Pose', 0, 0);
        else scrub(f, c.death, f.actions[c.death].getClip().duration - 0.01, 0); // (a zombie lies as it fell)
        break;
      case 'spawn': {
        v.spawnT += dt;
        if (v.lain && f.actions.Skeletons_Awaken_Floor) {
          // Getting up off the floor: the whole clip over the time the engine gives it.
          const dur = f.actions.Skeletons_Awaken_Floor.getClip().duration;
          scrub(f, 'Skeletons_Awaken_Floor', Math.min(dur - 0.01, v.spawnT / AWAKEN.time * dur), 0.1);
          f.root.scale.setScalar(1);
          break;
        }
        if (v.lain) {
          // A zombie getting up: its death run backwards.
          const dur = f.actions[c.death].getClip().duration;
          scrub(f, c.death, Math.max(0, dur - 0.01 - v.spawnT / AWAKEN.time * dur), 0.1);
          f.root.scale.setScalar(1);
          break;
        }
        if (c.spawn) scrub(f, c.spawn, Math.min(3.5, v.spawnT / d.spawn * 2.2), 0);
        else loop(f, v.idle, 0);
        f.root.scale.setScalar(c.spawn ? 1 : Math.min(1, 0.3 + v.spawnT / d.spawn));
        break;
      }
      case 'windup': case 'strike': case 'recover': {
        f.root.scale.setScalar(1);
        if (changed && e.state === 'windup') {
          // Every other blow, the library's own attack in place of its type's, where the model has one.
          const alts = (UAL_ATTACKS[d.clipAttack] ?? []).filter(k => f.actions[k.clip]), n = v.blows++;
          v.atk = alts.length && n % 2 ? alts[(n >> 1) % alts.length] : null;
        }
        const k = v.atk ?? { clip: d.clipAttack, from: d.clipFrom, impact: d.clipImpact, to: d.clipTo };
        const t = e.state === 'windup' ? d.windup - e.t : e.state === 'strike' ? d.windup + (d.active - e.t) : d.windup + d.active + (d.recover - e.t);
        scrub(f, k.clip, clipTime(t, d.windup, d.active + d.recover, k.from, k.impact, k.to), 0.08);
        if (e.state === 'windup') {
          v.zone.position.set(x, 0.03, z);
          v.zone.rotation.y = e.facing;
          v.zoneFill.scale.setScalar(Math.max(0.05, 1 - e.t / d.windup));
        }
        break;
      }
      case 'hurt': if (changed) once(f, hurtClip(f, c.hurt, v.hits++), 0.04, 1.4); break;
      case 'stunned': case 'staggered': if (changed) once(f, c.stun, 0.05, 0.7); break;
      case 'dead':
        if (changed) { once(f, v.death, 0.05, (e.type === 'goblin' ? 1.6 : 1.3) * (v.death === 'UAL_Death' ? 1.6 : 1)); v.deadT = 0; } // (the library's fall is long: quickened)
        v.deadT += dt;
        if (e.loot?.length || e.items?.length) v.deadT = Math.min(v.deadT, 1.5); // (quest items or gear still in it: it lies there till looted, then sinks away)
        this.drawSparkle(v, e, x, z);
        if (!f.actions[c.death]) { v.shadow.visible = false; f.root.position.y = -v.deadT * 2.2; break; } // (a tentacle sinks back under the water)
        v.shadow.visible = v.deadT < 2.5;
        if (v.deadT > 2.5) f.root.position.y = -(v.deadT - 2.5) * 0.8; // sink away
        break;
      default:
        f.root.scale.setScalar(1);
        // (Pacing about camp at a walk: the run slowed to match, not a sprint on the spot.)
        if (moved > 0.5 && e.state === 'idle' && c.walk) loop(f, c.walk, 0.2, 1); // (a grazer pacing about walks)
        else if (moved > 0.5) loop(f, c.run, 0.15, c.runScale * (e.state === 'idle' ? Math.max(0.45, Math.min(1, moved / ENEMIES[e.type].speed)) : 1)); else loop(f, v.idle, 0.2);
    }
  }

  /** The Hunter's pet: made when it's out (again if she tames another), running, biting, lying where it fell. */
  private drawPet(prev: State, cur: State, alpha: number, dt: number, realDt: number) {
    const pt = cur.pet;
    if (this.pet && (!pt || pt.family !== this.pet.family)) { this.scene.remove(this.pet.fig.root, this.pet.shadow); this.pet = null; }
    if (!pt) return;
    const fam = PET_FAMILIES[pt.family];
    if (!this.pet && fam.totem) { // (the Shaman's Searing Totem: the red canyons' totem, still, a fire glow at its top)
      const root = new THREE.Group(), body = new THREE.Group(); root.add(body); this.scene.add(root);
      void propGroup('lm_totem').then(m => { m.scale.setScalar(0.42); body.add(m); });
      const glow = new THREE.Mesh(new THREE.SphereGeometry(0.22, 10, 8), new THREE.MeshBasicMaterial({ color: 0xff8a2a, transparent: true, opacity: 0.8, blending: THREE.AdditiveBlending, depthWrite: false }));
      glow.position.y = 1.5; body.add(glow);
      const fig: Figure = { root, body, mixer: new THREE.AnimationMixer(body), actions: {}, current: null, materials: [] };
      this.pet = { fig, family: pt.family, shadow: this.blob(fam.radius * 1.4), lastPos: new THREE.Vector2(pt.pos.x, pt.pos.z), biteT: 9, down: false, flashT: 0 };
    }
    if (this.pet && fam.totem) { const r = this.pet.fig.root; r.position.set(pt.pos.x, 0, pt.pos.z); r.rotation.y = pt.facing; this.pet.shadow.position.set(pt.pos.x, 0.015, pt.pos.z); return; }
    if (!this.pet && !enemyReady(fam.model)) return; // (its model still on its way)
    if (!this.pet) {
      const fig = makeFigure(fam.model as ModelKey, fam.height);
      this.scene.add(fig.root);
      const shadow = this.blob(fam.radius * 1.1);
      this.pet = { fig, family: pt.family, shadow, lastPos: new THREE.Vector2(pt.pos.x, pt.pos.z), biteT: 9, down: false, flashT: 0 };
    }
    const v = this.pet, f = v.fig, p0 = prev.pet ?? pt, jump = Math.hypot(pt.pos.x - p0.pos.x, pt.pos.z - p0.pos.z) > 8;
    const x = jump ? pt.pos.x : lerp(p0.pos.x, pt.pos.x, alpha), z = jump ? pt.pos.z : lerp(p0.pos.z, pt.pos.z, alpha);
    f.root.position.set(x, 0, z); f.root.rotation.y = lerpAngle(p0.facing, pt.facing, alpha);
    v.shadow.position.set(x, 0.015, z);
    const moved = Math.hypot(x - v.lastPos.x, z - v.lastPos.y) / Math.max(dt, 1e-4);
    v.lastPos.set(x, z);
    const c = CLIPS[fam.model], d = ENEMIES[fam.model];
    v.biteT += dt;
    if (pt.state === 'down') { if (!v.down) once(f, c.death, 0.05, 1.3); v.down = true; }
    else {
      v.down = false;
      const clip = f.actions[d.clipAttack]?.getClip().duration ?? 0.6, len = Math.max(0.3, (d.clipTo - d.clipFrom) || clip);
      if (v.biteT < len) scrub(f, d.clipAttack, Math.min(clip - 0.01, (d.clipFrom || 0) + v.biteT), 0.06);
      else if (moved > 0.5) loop(f, c.run, 0.15, c.runScale * Math.min(1.6, Math.max(0.6, moved / 6)));
      else loop(f, c.idle, 0.2);
    }
    f.mixer.update(dt);
    v.flashT = Math.max(0, v.flashT - realDt);
    flash(f, v.flashT > 0 ? 0.5 : 0, 0xff3020);
  }

  /** 'behind': WoW's third person, the camera following behind him as he turns; 'top': the original high Diablo
   *  Immortal view, always looking north. A setting (Settings → Camera), so it's one tap back. */
  cameraMode: 'behind' | 'top' = 'behind';
  /** How far out the camera sits: 1 as designed, less is closer (1 / Settings → Zoom). */
  zoom = 1;
  /** The way the camera looks (radians, as the engine's facing: 0 = +z), eased round behind him. */
  camYaw = Math.PI;
  private lastCam = new THREE.Vector3();
  private camH = 0;
  private heading = Math.PI; private yawVel = 0; private offT = 0; private turning = false; private stillT = 0; private looked = false;
  /** Turn the camera round him by hand (a swipe above him): it stays there till he runs off another way (it doesn't
   *  settle back behind him while he stands). */
  look(dYaw: number) {
    if (this.cameraMode !== 'behind') return;
    const wrapA = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
    this.camYaw = wrapA(this.camYaw + dYaw); this.heading = this.camYaw; this.yawVel = 0; this.turning = false; this.offT = 0; this.looked = true;
  }
  private updateCamera(px: number, pz: number, facing: number, dt: number) {
    // Follow the warrior exactly, with no lag as he sets off (Steve, 2026-12-17: it used to ease after him); only the
    // height still eases, so it rides over the ground smoothly.
    const k = 1 - Math.exp(-dt * 7);
    this.camPos.x = px;
    this.camPos.z = pz;
    const s = this.fx.shake;
    if (this.cameraMode === 'behind') {
      // Swing round behind the way he's running, or once he's stood a moment the way he faces (CAM_BEHIND above),
      // then sit back and up, looking at a point just ahead of him.
      const C = CAM_BEHIND, mx = px - this.lastCam.x, mz = pz - this.lastCam.z, moving = dt > 0 && Math.hypot(mx, mz) > dt * 1.5;
      this.lastCam.set(px, 0, pz);
      const wrapA = (a: number) => Math.atan2(Math.sin(a), Math.cos(a));
      if (moving) { const h = Math.atan2(mx, mz); this.heading += wrapA(h - this.heading) * (1 - Math.exp(-dt * C.heading)); this.stillT = 0; this.looked = false; }
      else { this.heading = this.camYaw; this.stillT += dt; } // (so setting off again starts from where it looks)
      let goal = 0;
      if (moving) {
        const off = wrapA(this.heading - this.camYaw);
        if (Math.abs(off) > C.start) this.offT += dt; else if (!this.turning) this.offT = 0;
        if (this.offT >= C.wait) this.turning = true;
        if (this.turning && Math.abs(off) < C.stop) this.turning = false;
        goal = this.turning ? off : 0;
      } else {
        this.offT = 0; this.turning = false;
        const off = wrapA(facing - this.camYaw);
        if (!this.looked && this.stillT >= C.settle && Math.abs(off) > C.stop) goal = off;
      }
      this.yawVel += (C.spring * C.spring * goal - 2 * C.spring * this.yawVel) * dt;
      this.yawVel = Math.max(-C.most, Math.min(C.most, this.yawVel));
      this.camYaw = wrapA(this.camYaw + this.yawVel * dt);
      if (this.camera.fov !== C.fov) { this.camera.fov = C.fov; this.camera.updateProjectionMatrix(); }
      const fx = Math.sin(this.camYaw), fz = Math.cos(this.camYaw);
      const z = this.zoom * (1 + 0.5 * this.alt / FLIGHT.alt), gh = this.camH = this.camH + (heightAt(this.camPos.x, this.camPos.z) + this.alt - this.camH) * k; // (rising and falling with the ground, eased; up with the gryphon, and further back)
      this.camera.position.set(this.camPos.x - fx * CAM_BEHIND.back * z + s.x, gh + CAM_BEHIND.up * z + s.y, this.camPos.z - fz * CAM_BEHIND.back * z + s.z);
      this.camera.lookAt(this.camPos.x + fx * CAM_BEHIND.ahead, gh + CAM_BEHIND.lookY, this.camPos.z + fz * CAM_BEHIND.ahead);
      // Fade what stands between the camera and him.
      SEE.on.value = 1; SEE.cam.value.copy(this.camera.position); SEE.player.value.set(px, heightAt(px, pz) + this.alt + 1.0, pz);
      return;
    }
    this.camYaw = Math.PI; // (looking north)
    if (this.camera.fov !== TOP_FOV) { this.camera.fov = TOP_FOV; this.camera.updateProjectionMatrix(); }
    SEE.on.value = 0;
    // About 50° down and far back, so characters are small on screen as in Diablo Immortal.
    const gh = this.camH = this.camH + (heightAt(this.camPos.x, this.camPos.z) + this.alt - this.camH) * k;
    this.camera.position.set(this.camPos.x + s.x, gh + 22.5 * this.zoom + s.y, this.camPos.z + 19 * this.zoom + s.z);
    this.camera.lookAt(this.camPos.x + s.x * 0.5, gh, this.camPos.z - 0.8);
  }

  /** Turn events into feel: sound, buzz, sparks, flashes, shake, numbers. Returns hit-stop seconds wanted. */
  /** Show the weapon he has on in his hand. */
  /** What's worn, on the warrior, holding the weapons of the style he's fighting in. */
  dress(worn: Partial<Record<GearSlot, Item>>, style: Style) { dress(this.player, worn, style, this.cls); }
  /** The character's class: the Knight's figure, or the Rogue for the Archer (once, as the game starts). */
  setClass(cls: ClassId, race: RaceId = 'human') {
    if (cls === this.cls && race === this.race) return;
    this.cls = cls; this.race = race;
    const old = this.player;
    this.scene.remove(old.root); old.root.remove(this.horse.root, this.gryphon.root);
    this.player = makeFigure(figureOf(cls, race));
    this.scene.add(this.player.root);
    this.player.root.add(this.horse.root, this.gryphon.root);
    this.standY = this.player.body.position.y;
    loop(this.player, 'Idle');
    this.scene.remove(this.trail.mesh);
    this.trail = new SwordTrail(this.player.body.getObjectByName(figureOf(cls).startsWith('rogue') ? 'Knife' : figureOf(cls).startsWith('mage') ? '2H_Staff' : '1H_Sword')!);
    this.scene.add(this.trail.mesh);
  }

  /** Camps that have called out at you (cleared once all of them are back at rest, so a camp that leashes home calls
   *  again next time). */
  private called = new Set<number>();
  /** A camp turning on you: the nearest of it calls out (its family's voice). */
  private campCalls(s: State) {
    const busy = new Map<number, Enemy>();
    for (const e of s.enemies) {
      if (e.state === 'dead' || e.state === 'lying' || e.state === 'spawn' || e.state === 'idle' || e.state === 'home') continue;
      const o = busy.get(e.camp), d = (x: Enemy) => Math.hypot(x.pos.x - s.player.pos.x, x.pos.z - s.player.pos.z);
      if (!o || d(e) < d(o)) busy.set(e.camp, e);
    }
    for (const c of this.called) if (!busy.has(c)) this.called.delete(c);
    for (const [c, e] of busy) if (!this.called.has(c)) { this.called.add(c); sfx.voice(e.type, 'a'); }
  }

  handle(events: GameEvent[], s: State): { hitstop: number; slowmo: boolean } {
    let hitstop = 0, slowmo = false;
    const at = (x: number, z: number, y = 1) => new THREE.Vector3(x, y, z);
    const p = s.player;
    for (const e of events) {
      switch (e.type) {
        case 'swing': sfx.swing(e.with === 'auto' ? (e.hand === 'off' ? 1 : 0) : 2); break;
        case 'hit': {
          const v = this.enemies.get(e.id);
          if (v) v.flashT = e.heavy ? 0.1 : 0.07;
          if (e.kind === 'pet') {
            // Her pet's bite: smaller, softer than her own hits (no shake or buzz), its number in a pet's colour.
            const w = at(e.pos.x, e.pos.z, 1);
            this.fx.sparksAt(w, new THREE.Vector3(0, 0.4, 0), 5, 0xffd8a0);
            this.fx.text(w, String(e.damage), e.crit ? 'pet crit' : 'pet', v?.bar);
            sfx.hit(false);
            break;
          }
          const dir = new THREE.Vector3(e.pos.x - p.pos.x, 0, e.pos.z - p.pos.z).normalize();
          const where = at(e.pos.x, e.pos.z, 1);
          this.fx.sparksAt(where, dir, e.heavy ? 14 : 7, e.kind === 'overpower' ? 0xffd27a : 0xfff0c0);
          // WoW's numbers over the target: white for a plain auto attack (swing or shot), yellow for an ability or spell,
          // smaller for a bleed's tick; a crit the same colour, much bigger, slammed in then held before it rises.
          const auto = (e.kind === 'strike' && !isCaster(this.cls)) || e.kind === 'thorns';
          this.fx.text(where, String(e.damage), `dmg${auto ? '' : ' yel'}${e.kind === 'bleed' ? ' dot' : ''}${e.crit ? ' crit' : ''}`, v?.bar);
          if (e.kind === 'charge') { this.fx.ring(at(p.pos.x, p.pos.z), 1.6, 0xffe0a0, 0.35, 0.18); if (this.cls !== 'paladin') sfx.chargeHit(); } // (Hammer of Justice: its landing is the hammer's own sound)
          else if (e.kind !== 'strike' || !isCaster(this.cls)) sfx.hit(e.heavy, e.kind === 'strike' && this.cls === 'archer' ? 0.6 : 1); // (a spell's landing is its own sound; an arrow's bites softer)
          this.fx.kick(e.kind === 'overpower' ? 0.75 : e.heavy ? 0.4 : 0.18);
          buzz(e.kind === 'overpower' ? 45 : e.heavy ? 22 : 10);
          hitstop = Math.max(hitstop, e.hitstop);
          break;
        }
        case 'petBite': if (this.pet) this.pet.biteT = 0; break;
        case 'petHurt': if (this.pet) this.pet.flashT = 0.08; break;
        case 'petDown': this.fx.text(at(s.pet?.pos.x ?? p.pos.x, s.pet?.pos.z ?? p.pos.z, 1.4), 'Your pet has fallen', ''); break;
        case 'kill': { sfx.kill(); const k = s.enemies.find(x => x.id === e.id); if (k) sfx.voice(k.type, 'd'); break; }
        case 'charge': sfx.charge(); this.fx.ring(at(p.pos.x, p.pos.z), 0.9, 0xffffff, 0.25, 0.1, 0.5); break;
        case 'shot': if (e.mine && e.kind !== 'arrow' && e.kind !== 'spell' && e.kind !== 'hammer') break; sfx.cast(missileOf(e.kind, e.ability, this.cls)); break; // (a reflected shot makes no new sound)
        case 'shoot': this.shotAt = 0; break;
        case 'shotHit': sfx.land(missileOf(e.kind, e.ability, this.cls)); this.fx.sparksAt(at(e.pos.x, e.pos.z, 1.1), new THREE.Vector3(0, 0.5, 0), 8, e.kind === 'spell' ? 0xffb070 : e.kind === 'fireball' ? 0xff8a30 : e.kind === 'waterbolt' ? 0x70e0ff : e.kind === 'lightning' ? 0xc8f4ff : e.kind === 'rock' ? 0xb0a070 : e.kind === 'hex' ? 0x80ff60 : e.kind === 'shadow' ? 0xb070ff : e.kind === 'moonfire' ? 0xffb0f0 : 0xfff0c0); break;
        case 'miss': {
          // Your blow missed, resisted, dodged or parried: the word over it, and a clink for a parry.
          const v = this.enemies.get(e.id);
          if (e.how === 'parry') sfx.blocked();
          this.fx.text(at(e.pos.x, e.pos.z, 0.3), e.how === 'dodge' ? 'Dodge' : e.how === 'parry' ? 'Parry' : e.how === 'resist' ? 'Resist' : 'Miss', 'miss');
          if (v) v.flashT = 0.04;
          break;
        }
        case 'dodge': this.fx.text(at(p.pos.x, p.pos.z), 'Dodge', 'miss'); sfx.swing(1); break;
        case 'sunder': { // its armour cracks: a clank, a flash and the word over it
          const v = this.enemies.get(e.id);
          sfx.blocked(); this.fx.text(at(e.pos.x, e.pos.z, 0.3), 'Sunder', 'parry'); this.fx.ring(at(e.pos.x, e.pos.z, -0.9), 1.2, 0x9ab0c8, 0.3, 0.14); buzz(8);
          if (v) v.flashT = 0.06;
          break;
        }
        case 'overpowerReady': this.fx.text(at(p.pos.x, p.pos.z, 0.4), CLASS_UI[this.cls].proc, 'parry'); buzz(10); break;
        case 'daze': { const v = this.enemies.get(e.id); this.fx.text(at(e.pos.x, e.pos.z, 0.3), CLASS_UI[this.cls].daze, 'parry'); if (v) v.flashT = 0.06; break; }
        case 'trap': // Frost Trap springs: a cold ring out to its reach and a flurry of frost
          sfx.blocked(); buzz(20); this.trapMesh.visible = false;
          this.fx.ring(at(e.pos.x, e.pos.z), e.radius, CLASS_UI[this.cls].spell && this.cls !== 'mage' ? CLASS_UI[this.cls].spell! : 0x8ad8ff, 0.5, 0.35);
          this.fx.sparksAt(at(e.pos.x, e.pos.z, 0.4), new THREE.Vector3(0, 0.8, 0), 22, CLASS_UI[this.cls].spell && this.cls !== 'mage' ? CLASS_UI[this.cls].spell! : 0xc8f0ff);
          break;
        case 'shieldUp': { const q = this.player.root.position; this.fx.ring(new THREE.Vector3(q.x, 0.1, q.z), 1.3, 0xffe890, 0.4, 0.3); sfx.equip(); break; }
        case 'shieldHit': if (e.left <= 0) { const q = this.player.root.position; this.fx.text(new THREE.Vector3(q.x, 2.2, q.z), 'Shield broken', 'miss'); } else { const q = this.player.root.position; this.fx.text(new THREE.Vector3(q.x, 2.0, q.z), 'Absorbed', 'miss'); } break;
        case 'throw': sfx.swing(1); break;
        case 'ability': if (e.id === 'heroic' || e.id === 'cleave') sfx.equip(); break;
        case 'shock': {
          // (the Mage's: Shatter's burst in frost)
          const c = CLASS_UI[this.cls].spell ?? 0xffe0a0;
          sfx.blast(); buzz(35); this.fx.kick(0.5);
          this.fx.ring(at(e.pos.x, e.pos.z), e.radius, c, 0.5, 0.35);
          this.fx.sparksAt(at(e.pos.x, e.pos.z, 0.4), new THREE.Vector3(0, 0.8, 0), 18, c);
          break;
        }
        case 'mount': {
          // Up onto the horse (or down): a puff of dust and the creak of the saddle.
          const pos = this.player.root.position;
          this.fx.ring(new THREE.Vector3(pos.x, 0.05, pos.z), e.on ? 1.6 : 1.1, 0xd8c8a0, 0.45, 0.25, 0.6);
          this.fx.sparksAt(new THREE.Vector3(pos.x, 0.3, pos.z), new THREE.Vector3(0, 0.6, 0), e.on ? 14 : 8, 0xc8b890);
          if (e.on) sfx.mount(); else sfx.dismount();
          buzz(e.on ? 18 : 10);
          break;
        }
        case 'chest': {
          // A treasure chest opened: its lid back, a burst of the item's colour, a chime.
          const c = LOOT_COLOURS[e.item.rarity ?? 'green'], at0 = this.chests.opened(c.beam) ?? at(e.pos.x, e.pos.z, 0);
          if (e.item.rarity === 'blue') sfx.epicDrop(); else sfx.drop();
          sfx.learn(); buzz([15, 25, 30]);
          this.fx.ring(at0.clone().setY(at0.y + 0.05), 1.8, c.trail, 0.6, 0.3);
          this.fx.sparksAt(at0.clone().setY(at0.y + 0.7), new THREE.Vector3(0, 2.2, 0), 26, c.trail);
          this.fx.sparksAt(at0.clone().setY(at0.y + 0.7), new THREE.Vector3(0, 1.6, 0), 14, 0xffd860);
          break;
        }
        case 'bodyDrop': if (e.item.rarity === 'epic') sfx.epicDrop(); else sfx.drop(); break; // (into the body: its glitter shows it)
        case 'drop': if (e.item.rarity === 'epic') sfx.epicDrop(); else sfx.drop(); this.launch(e.id, e.from.x, e.from.z, e.pos.x, e.pos.z, e.item.rarity); break;
        case 'pickup': {
          sfx.pickup(); buzz(15);
          const g = this.beams.get(e.id);
          if (g && s.phase === 'fight') { this.fx.sparksAt(g.position.clone().setY(0.6), new THREE.Vector3(0, 1, 0), 12, LOOT_COLOURS[e.item.rarity ?? 'green'].trail); this.scene.remove(g); this.beams.delete(e.id); }
          // Its name over your head in its rarity's colour (WoW's: grey, green, blue, purple); several looted at once stack up.
          const n = events.slice(0, events.indexOf(e)).filter(x => x.type === 'pickup').length;
          this.fx.text(at(p.pos.x, p.pos.z, 1.6 + n * 0.45), e.item.name, `loot ${{ poor: 'poor', green: '', blue: 'rare', epic: 'epic' }[e.item.rarity ?? 'green']}`.trim());
          break;
        }
        case 'coin': { // copper off the bodies (MONEY.coin): a clink, and how much over your head
          sfx.coin(); const c = e.amount, g = Math.floor(c / 10000), sv = Math.floor(c / 100) % 100, k = c % 100;
          this.fx.text(at(p.pos.x, p.pos.z, 1.2), [g && `${g}g`, sv && `${sv}s`, k && `${k}c`].filter(Boolean).join(' '), 'coin');
          break;
        }
        case 'questAccept': sfx.questAccept(); buzz(12); break;
        case 'questReady': sfx.questReady(); buzz([15, 30, 15]); break;
        case 'questNode': {
          // A quest's thing picked up or used: a torch's flames, holy water's golden light, a banner or snare set down,
          // a proclamation torn; a crate or herb taken, a puff of gold.
          const q = QUESTS.find(x => x.id === e.quest), p0 = at(e.pos.x, e.pos.z, 0.4);
          if (q?.fx === 'fire') { sfx.fireball(); this.fx.sparksAt(p0, new THREE.Vector3(0, 2.2, 0), 26, 0xff7a20); this.fx.ring(at(e.pos.x, e.pos.z, 0.05), 2.4, 0xff8a30, 0.6, 0.3); this.fx.kick(0.25); }
          else if (q?.fx === 'holy') { sfx.holy(); this.fx.ding(at(e.pos.x, e.pos.z, 0), 0xfff0a0); this.fx.sparksAt(p0, new THREE.Vector3(0, 1.6, 0), 18, 0xfff4c0); }
          else if (q?.fx === 'tear') { sfx.pickup(); this.fx.sparksAt(p0, new THREE.Vector3(0, 1.0, 0), 12, 0xe8d8a8); }
          else if (q?.fx === 'plant') { sfx.pickup(); this.fx.ring(at(e.pos.x, e.pos.z, 0.05), 1.6, 0xffd060, 0.5, 0.2); this.fx.sparksAt(p0, new THREE.Vector3(0, 0.8, 0), 10, 0xb8a080); }
          else { sfx.pickup(); this.fx.sparksAt(p0, new THREE.Vector3(0, 1.2, 0), 12, 0xffd860); }
          buzz(14);
          break;
        }
        case 'questDone': sfx.questDone(); buzz([20, 30, 40]); this.fx.ding(at(p.pos.x, p.pos.z, 0)); break;
        case 'hearth': sfx.hearth(e.on); this.hearthGlow = e.on ? 0.001 : 0; break;
        case 'hearthed': sfx.hearthed(); buzz([20, 40, 20]); this.hearthGlow = 0; this.fx.ding(at(e.to.x, e.to.z, 0), 0x7fb8ff); this.fx.ring(at(e.to.x, e.to.z, 0.05), 2.2, 0x7fb8ff, 0.7, 0.3); break;
        case 'looted': {
          // Loot (AoE): a rustle of the pouch, and a puff of gold off every body it came from.
          sfx.pickup(); buzz(12);
          for (const id of e.ids) { const v = this.enemies.get(id); if (v) this.fx.sparksAt(v.fig.root.position.clone().setY(heightAt(v.fig.root.position.x, v.fig.root.position.z) + 0.3), new THREE.Vector3(0, 1.2, 0), 10, 0xffd860); }
          break;
        }
        case 'questItem': {
          // One of the quest's items (or a slay quest's kill, "Bat slain"): its name floats up gold from the kill, with a soft chime.
          const q = QUESTS.find(x => x.id === e.id)!;
          this.fx.text(at(e.pos.x, e.pos.z, 0.6), `${q.item} ${e.have}/${e.need}`, 'quest');
          sfx.questItem(e.have >= e.need);
          break;
        }
        case 'awaken': {
          // A skeleton stirs: a rattle and a puff of dust off the floor.
          const v = this.enemies.get(e.id);
          if (v) { sfx.awaken(); this.fx.sparksAt(v.fig.root.position.clone().setY(0.2), new THREE.Vector3(0, 0.5, 0), 8, 0xb8b0a0); }
          break;
        }
        case 'thunderclap': {
          // The slam: a crack of thunder, a bright shockwave out to its full reach, dust and sparks, a big shake.
          sfx.thunderclap(); buzz([40, 30, 60]); this.fx.kick(0.85);
          const c = at(e.pos.x, e.pos.z, 0);
          this.fx.ring(c, e.radius, 0xbfe0ff, 0.5, 0.45);
          this.fx.ring(c, e.radius * 0.65, 0xffffff, 0.4, 0.3);
          this.fx.ring(c, 1.2, 0xfff2c0, 0.3, 0.25);
          this.fx.sparksAt(at(e.pos.x, e.pos.z, 0.3), new THREE.Vector3(0, 0.6, 0), 30, 0xd8ecff);
          for (let k = 0; k < 6; k++) { const a = k / 6 * Math.PI * 2; this.fx.bolt(at(e.pos.x, e.pos.z, 2.2), at(e.pos.x + Math.sin(a) * e.radius * 0.8, e.pos.z + Math.cos(a) * e.radius * 0.8, 0.1)); }
          break;
        }
        case 'noRage': sfx.noRage(); break;
        case 'interrupted': {
          // Your interrupt broke its spell off: a crack, sparks and a word over it (broken off any other way, its cast bar says so).
          const k = s.enemies.find(x => x.id === e.id);
          if (!k || !e.by) break;
          sfx.parry(); buzz(25); this.fx.kick(0.25);
          this.fx.sparksAt(at(k.pos.x, k.pos.z, 1.6), new THREE.Vector3(0, 0.5, 0), 14, 0xd8c8ff);
          this.fx.text(at(k.pos.x, k.pos.z, 0.3), 'Interrupted', 'miss');
          break;
        }
        case 'overpower': sfx.overpower(); break;
        case 'swapStyle': sfx.equip(); break;
        case 'windup': {
          const k = s.enemies.find(x => x.id === e.id);
          if (k?.type === 'brute') sfx.windup();
          if (k && Math.random() < 0.35) sfx.voice(k.type, 'x'); // (a grunt on some blows, not all)
          break;
        }
        case 'hurt': sfx.hurt(); buzz(e.crush ? [30, 20, 60] : 40); this.playerFlash = e.crush ? 0.25 : 0.15; this.fx.kick(e.crush ? 0.6 : 0.35); this.fx.text(at(p.pos.x, p.pos.z), e.crush ? `-${e.damage} (Crushing)` : `-${e.damage}`, 'hurt');
          if (p.action.kind === 'none') once(this.player, hurtClip(this.player, 'Hit_A', this.hits++), 0.05, 1.5);
          break;
        case 'blocked': sfx.blocked(); buzz(12); this.fx.kick(0.15); this.fx.sparksAt(at(p.pos.x, p.pos.z, 1.1), new THREE.Vector3(0, 0, -1), 5, 0xc8d8ff);
          once(this.player, 'Block_Hit', 0.04, 1.6); break;
        case 'parry':
          sfx.parry(); buzz([15, 30, 25]);
          this.fx.ring(at(p.pos.x, p.pos.z), 1.2, 0xfff2a0, 0.45, 0.16);
          this.fx.ring(at(e.pos.x, e.pos.z), 0.9, 0xffd040, 0.5, 0.12);
          this.fx.sparksAt(at((p.pos.x + e.pos.x) / 2, (p.pos.z + e.pos.z) / 2, 1.2), new THREE.Vector3(0, 1, 0), 18, 0xfff6c0);
          this.fx.text(at(p.pos.x, p.pos.z), 'PARRY!', 'parry');
          this.fx.kick(0.3);
          hitstop = Math.max(hitstop, 0.08); slowmo = true;
          break;
        case 'campCleared': sfx.clear(); this.cheer = true; break;
        // (Its own class names: a pop classed 'xp' picked up the XP bar's 3 px height and vanished.)
        // A kill's XP comes up a little below the other pops over the mob (a quest item, say); a quest's over you, higher,
        // a moment later, so the two don't land on each other.
        case 'xp': if (e.quest) { const q = at(e.pos.x, e.pos.z, 1.6); setTimeout(() => this.fx.text(q, `+${e.amount} XP`, 'xpquest'), 350); } else this.fx.text(at(e.pos.x, e.pos.z, -0.5), `+${e.amount} XP`, 'xpgain'); break;
        case 'levelUp': sfx.ding(); buzz([30, 40, 30, 40, 80]); this.fx.levelUp(at(p.pos.x, p.pos.z, 0)); this.cheer = true; break;
        case 'bossRises': sfx.bossRises(); buzz([80, 60, 120]); this.fx.kick(0.6); this.fx.ring(at(e.pos.x, e.pos.z), 3, 0x8a2aff, 1, 0.3); break;
        case 'bossDown': this.fx.kick(0.8); this.fx.ring(at(e.pos.x, e.pos.z), 3.5, 0xffd040, 0.9, 0.35); break;
        case 'die': sfx.die(); buzz([60, 40, 120]); break;
      }
    }
    this.campCalls(s);
    return { hitstop, slowmo };
  }

  /** Projectiles: crossbow bolts (the arrow model) and fireballs, each with a little trail. */
  private drawShots(prev: State, cur: State, alpha: number, dt: number) {
    const seen = new Set<number>();
    for (const sh of cur.shots) {
      seen.add(sh.id);
      let o = this.shots.get(sh.id);
      if (!o) { o = this.makeShot(sh); this.shots.set(sh.id, o); this.scene.add(o); }
      const p0 = prev.shots.find(x => x.id === sh.id) ?? sh;
      o.position.set(p0.pos.x + (sh.pos.x - p0.pos.x) * alpha, 1.1, p0.pos.z + (sh.pos.z - p0.pos.z) * alpha);
      o.rotation.y = Math.atan2(sh.vel.x, sh.vel.z);
      if (sh.kind === 'axe' || sh.kind === 'hammer') o.children[0].rotation.x += dt * 16; // (a thrown axe tumbles end over end)
      else if (sh.kind !== 'spear') o.rotation.z += dt * 8; // (a thrown spear flies point first)
      if (Math.random() < 0.6) this.fx.sparksAt(o.position.clone(), new THREE.Vector3(-sh.vel.x, 0, -sh.vel.z).normalize().multiplyScalar(0.2), 1,
        sh.kind === 'spell' ? (SPELL_LOOKS[this.cls] ?? SPELL_LOOK)[sh.ability ?? 'shoot']?.[0] ?? 0xc890ff : sh.kind === 'hammer' ? 0xffe080 : sh.kind === 'fireball' ? 0xffa040 : sh.kind === 'waterbolt' ? 0x90ecff : sh.kind === 'lightning' ? 0xd8f8ff : sh.kind === 'rock' ? 0xa8e070 : sh.kind === 'hex' ? 0x90ff70 : sh.kind === 'shadow' ? 0xc080ff : sh.kind === 'moonfire' ? 0xffc0f4 : sh.kind === 'axe' ? 0xd0d0d0 : sh.kind === 'spear' ? 0xc8e070 : 0xfff0c0);
    }
    for (const [id, o] of this.shots) if (!seen.has(id)) { this.scene.remove(o); this.shots.delete(id); }
  }

  private makeShot(sh: Shot): THREE.Object3D {
    if (sh.kind === 'spell') { // (the Mage's: Shoot's arcane bolt, or her spell's, by the Archer move it works as)
      const look = SPELL_LOOKS[this.cls] ?? SPELL_LOOK, [colour, core, size] = look[sh.ability ?? 'shoot'] ?? look.shoot!, g = new THREE.Group();
      g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.3 * size, 0), new THREE.MeshBasicMaterial({ color: core })));
      g.add(new THREE.Mesh(new THREE.SphereGeometry(0.52 * size, 12, 8), new THREE.MeshBasicMaterial({ color: colour, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false })));
      return g;
    }
    if (sh.kind === 'bolt' || sh.kind === 'arrow') {
      const g = new THREE.Group(), arrow = makeProp('arrow');
      arrow.scale.setScalar(1.6); arrow.rotation.x = Math.PI / 2; g.add(arrow);
      if (sh.mine && sh.kind === 'bolt') g.add(new THREE.Mesh(new THREE.SphereGeometry(0.22, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd040, transparent: true, opacity: 0.6, blending: THREE.AdditiveBlending, depthWrite: false })));
      return g;
    }
    if (sh.kind === 'hammer') { // (the Paladin's Hammer of Justice: a golden hammer of light, tumbling end over end)
      const g = new THREE.Group(), spin = new THREE.Group(), gold = new THREE.MeshBasicMaterial({ color: 0xffe8a0 });
      const haft = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.05, 0.8, 6), gold); haft.position.y = -0.1; spin.add(haft);
      const head = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.24, 0.24), gold); head.position.y = 0.3; spin.add(head);
      spin.add(new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffc040, transparent: true, opacity: 0.45, blending: THREE.AdditiveBlending, depthWrite: false })));
      g.add(spin);
      return g;
    }
    if (sh.kind === 'axe') { // (a troll axe thrower's: the axe model, tumbling end over end)
      const g = new THREE.Group(), spin = new THREE.Group(), axe = makeProp('axe');
      axe.scale.setScalar(0.85); axe.position.y = -0.2; spin.add(axe); g.add(spin);
      return g;
    }
    if (sh.kind === 'spear') { // (a dryad spearmaiden's: a red shaft and a gold leaf blade, point first)
      const g = new THREE.Group(), wood = new THREE.MeshLambertMaterial({ color: 0x8a2a1c }), gold = new THREE.MeshLambertMaterial({ color: 0xf0c050, emissive: 0x3a2a00 });
      const shaft = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.04, 1.7, 6), wood); shaft.rotation.x = Math.PI / 2; g.add(shaft);
      const tip = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.42, 4), gold); tip.rotation.x = Math.PI / 2; tip.position.z = 1.06; tip.scale.set(1, 1, 0.35); g.add(tip);
      return g;
    }
    if (sh.kind === 'rock') { // (a kobold rockcaller's: a lump of stone in a green glow)
      const g = new THREE.Group();
      g.add(new THREE.Mesh(new THREE.DodecahedronGeometry(0.3, 0), new THREE.MeshLambertMaterial({ color: 0x8a7458, flatShading: true })));
      g.add(new THREE.Mesh(new THREE.SphereGeometry(0.48, 10, 8), new THREE.MeshBasicMaterial({ color: 0x70d040, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false })));
      return g;
    }
    const [colour, core] = sh.kind === 'waterbolt' ? [0x1a78e0, 0x8fe0ff] : sh.kind === 'hex' ? [0x40c020, 0xd0ff90] : sh.kind === 'shadow' ? [0x6a20d0, 0xe0b0ff] : sh.kind === 'moonfire' ? [0xd040c0, 0xfff0ff] : sh.kind === 'lightning' ? [0x7a6cff, 0xf0fcff] : [0xff7a20, 0xffe080]; // (seawater, a troll witch doctor's green hex, an orc doomcaller's violet shadow bolt, a harpy stormcaller's lightning, or fire)
    const g = new THREE.Group();
    g.add(new THREE.Mesh(new THREE.IcosahedronGeometry(0.32, 0), new THREE.MeshBasicMaterial({ color: core })));
    g.add(new THREE.Mesh(new THREE.SphereGeometry(0.55, 12, 8), new THREE.MeshBasicMaterial({ color: colour, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false })));
    return g;
  }

  /** The light and haze where you are: the forest's midday, or an area's own (lit like WoW's caves and dungeons rather
   *  than Diablo's: bright, coloured ambient light so every room reads, a tinted haze at the edges instead of black, the
   *  torches as warm accents), blending from one to the other over the first 10 m you walk into an area. (The camera
   *  sits about 29 m away.) */
  private static LIGHT: Record<'forest' | DungeonKind, [fog: number, near: number, far: number, hemi: number, hemiColour: number, sun: number, sunColour: number]> = {
    forest: [0x5e7c52, 44, 96, 1.3, 0xe4efd0, 2.9, 0xffd898], // Highbough (Feralas): a golden afternoon sun through the great trees, a warm green-gold haze
    cave: [0x2a2018, 46, 100, 1.8, 0xe0c49c, 2.2, 0xffd8a8], // warm amber
    crypt: [0x1c2830, 46, 100, 1.9, 0x9cc4d4, 2.0, 0xc8e4f0], // cool blue-green
    swamp: [0x1f2c22, 42, 92, 1.25, 0xc8d4b8, 1.6, 0xf0ecd0], // a green murk under a dull sky
    desert: [0xc0844c, 50, 110, 1.2, 0xffd8a8, 2.3, 0xffcc90], // Silithus: a hot gold sun through an orange dust haze
    snow: [0xa8b8c8, 48, 104, 1.35, 0xd8e4f4, 1.9, 0xeef4ff], // a cold, pale light and a blue-grey haze
    peaks: [0x3a2420, 46, 100, 1.5, 0xf0b890, 2.2, 0xffc890], // a smoky red haze, lit from below by the lava
    haunted: [0x302a42, 42, 94, 1.75, 0xc4bce8, 1.8, 0xd8d0ff], // a violet dusk under a pale moon
    plains: [0xb4c8b0, 54, 118, 1.5, 0xf0f4ff, 3.0, 0xfff0c8], // wide open, a bright sun and a soft haze
    jungle: [0x24382a, 42, 94, 1.5, 0xd0ecc0, 2.0, 0xf8f0c8], // a green, steamy shade
    cove: [0xa8d4e0, 54, 118, 1.6, 0xf0f8ff, 3.0, 0xfff2d8], // a bright tropical sun, a pale sea haze
    hinterlands: [0xa8c4c0, 54, 118, 1.5, 0xeef6ff, 2.9, 0xfff2d4], // sunny open highlands, a cool blue-green hill haze
    moonwood: [0x2c3058, 44, 98, 1.8, 0xc8c4ff, 1.9, 0xd8e0ff], // night under a big moon: a blue-violet haze, silver moonlight
    felwood: [0x22361a, 40, 90, 1.35, 0xb4dc90, 1.15, 0xc8e890], // Felwood: a sickly jade haze, a dim green-gold light over black trees
    canyons: [0xc89068, 54, 118, 1.45, 0xffe8d0, 3.0, 0xffd0a0], // a hot, low sun and a dusty red haze
    crater: [0x9aa874, 50, 110, 1.8, 0xf4f4d8, 3.0, 0xfff0c0], // a warm, steamy haze, yellow-green, a high hot sun
    plague: [0x9c9a58, 40, 92, 1.5, 0xe8e4c0, 2.2, 0xf4eca0], // daylight through a sickly yellow-green plague fog
    barrens: [0xd2bc88, 54, 120, 1.5, 0xfff0d0, 3.1, 0xffe0a8], // the savanna: a high, hot sun through a pale golden haze
  };
  private lightKey = '';
  /** The colour of the clouds between zones (the mist turns toward it). */
  private static CLOUD = new THREE.Color(0xdde4ea);
  /** The haze at its thickest (m): where it starts, and where nothing more is seen. */
  private static MIST = { near: 4, far: 30 };
  /** In the air: thinner, so he and his gryphon stay clear of it in the clouds. */
  private static CLOUDS = { near: 10, far: 52 };
  private readonly sunDir = new THREE.Vector3();
  /** The light, haze, grade and sky of the zone you're in (`a`), blended by `t` into the zone next door's (`b`) across a
   *  seam at a pass, so walking over changes nothing at once. */
  private caveMode(a: DungeonKind, b: DungeonKind | null, t: number, seedA: number, seedB?: number) {
    const key = `${a}:${b}:${t.toFixed(2)}:${seedA}:${seedB}`;
    if (key === this.lightKey) return;
    this.lightKey = key; this.under = null;
    const B = b ?? a, la = View.LIGHT[a], lb = View.LIGHT[B], mix = (i: number) => la[i] + (lb[i] - la[i]) * t;
    const col = (i: number, out: THREE.Color) => out.setHex(la[i]).lerp(new THREE.Color(lb[i]), t);
    const fog = this.scene.fog as THREE.Fog;
    // (Each sky built under its own zone's grade, then the grade, vignette, rim light and particles blended: gfx.ts.)
    if (b && seedB !== undefined) { applyLook(B); const f2 = new THREE.Color(lb[0]); this.sky2.set(zoneKind(seedB), B, f2, gradeColour(f2.clone())); }
    applyLook(a); { const f1 = new THREE.Color(la[0]); this.sky.set(zoneKind(seedA), a, f1, gradeColour(f1.clone())); }
    if (b) applyLook(a, B, t);
    this.sky.fade(1, b ? 1 - t : 1); this.sky2.group.visible = !!b && t > 0.001; this.sky2.fade(t, t);
    this.ambient.setKind(t < 0.5 ? a : B);
    col(0, fog.color); gradeColour(col(0, this.scene.background as THREE.Color)); fog.near = mix(1) * SIGHT.k; fog.far = mix(2) * SIGHT.k;
    this.haze.near = fog.near; this.haze.far = fog.far; this.haze.colour.copy(fog.color); this.mist = -1; // (the mist's put back on it below)
    this.hemi.intensity = mix(3); col(4, this.hemi.color); this.sun.intensity = mix(5); col(6, this.sun.color);
    if (this.lantern) this.lantern.visible = false;
  }

  /** The cave's lights and mouths: every torch gets a flickering flame and a warm pool of light on the floor round it
   *  (drawn, not real lights: they'd cost too much on a phone); in the forest each mouth is a dark opening in a heap of
   *  rocks with a torch either side; and underground a soft lantern glow follows you so you can always see. */
  private buildCaveBits(s: State) {
    this.scene.remove(this.caveBits);
    this.caveBits = new THREE.Group(); this.flames = [];
    this.scene.add(this.caveBits);
    for (const c of zone(s.worldSeed).dungeons) this.buildDungeonBits(c);
    // The camps' fires (campFire): a flickering flame over each fire pit and a warm pool of light round it.
    for (const c of zone(s.worldSeed).camps) {
      if (!campFire(c)) continue;
      const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffa040, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
      f.position.set(c.x, 0.75, c.z);
      const p = this.pool(4.5, 0xff9a40, 0.4); p.position.set(c.x, 0.05, c.z);
      this.caveBits.add(f, p); this.flames.push({ s: f, pool: p, k: Math.random() * 10, sz: 1.5 });
    }
    this.lantern = this.pool(5.5, 0xffc890, 0.18); this.lantern.visible = this.under === 'cave' || this.under === 'crypt'; this.caveBits.add(this.lantern);
  }

  private pool(r: number, colour: number, opacity: number) {
    const m = new THREE.Mesh(new THREE.CircleGeometry(r, 32), new THREE.MeshBasicMaterial({ map: this.glowTex, color: colour, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false }));
    m.rotation.x = -Math.PI / 2; return m;
  }

  /** A mouth's frame: its turn, and a point in it (x across the way in, z out from the area: −z goes in). */
  private frame(m: { at: Vec; dir: Vec }) {
    const turn = Math.atan2(-m.dir.x, -m.dir.z), c = Math.cos(turn), s = Math.sin(turn);
    return { turn, at: (lx: number, lz: number) => ({ x: m.at.x + lx * c + lz * s, z: m.at.z - lx * s + lz * c }) };
  }

  /** The swamp's own bits: murky water over its wet cells, a soft glow round each glowing toadstool, and its ways in
   *  from the forest (a trail into the reeds between two lantern posts). */
  private buildSwamp(c: Cave) {
    // Water: pools with soft, wandering shores (shoreMask), dark and glossy just over the mud, on a band of darker wet
    // mud round them.
    if (c.water.size) {
      const sh = shoreMask(c.water);
      const plane = (y: number, mat: THREE.Material) => {
        const g = sheet(sh.w, sh.h); g.rotateX(-Math.PI / 2);
        const m = new THREE.Mesh(g, mat); m.position.set(sh.x + sh.w / 2, y, sh.z + sh.h / 2); m.receiveShadow = true;
        this.caveBits.add(m);
      };
      plane(0.035, new THREE.MeshStandardMaterial({ color: 0x1c1a10, roughness: 0.6, alphaMap: sh.mud, transparent: true, depthWrite: false }));
      plane(0.05, new THREE.MeshStandardMaterial({ color: 0x1a3a44, emissive: 0x0c2026, roughness: 0.08, metalness: 0.35, alphaMap: sh.water, transparent: true, depthWrite: false }));
    }
    // The toadstools' glow.
    for (const t of c.torches) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0x9affd0, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
      s.position.set(t.x, 0.9, t.z); s.scale.setScalar(1.4);
      const p = this.pool(3.6, 0x6affb0, 0.32); p.position.set(t.x, 0.06, t.z);
      this.caveBits.add(s, p); this.flames.push({ s, pool: p, k: Math.random() * 10 });
    }
    // The ways in: the trail runs into the reeds between two lantern posts.
    for (const mo of c.mouths) {
      const { at } = this.frame(mo);
      for (const side of [-1, 1]) {
        const g = new THREE.Group(), q = at(side * 2.6, 1.2); g.position.set(q.x, 0, q.z);
        void propGroup('hw_post_lantern').then(model => { model.scale.setScalar(1.1); g.add(model); }).catch(() => {});
        const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffc070, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
        f.position.set(0, 1.9, 0); f.scale.setScalar(0.8); g.add(f);
        const p = this.pool(3, 0xffa050, 0.35); p.position.set(0, 0.05, 0); g.add(p);
        this.caveBits.add(g);
      }
      for (let k = 0; k < 6; k++) {
        const g = new THREE.Group(), across = (k % 2 ? 1 : -1) * (3.6 + (k >> 1) * 0.9), along = -2.5 + (k >> 1) * 1.6;
        const q = at(across, -along); g.position.set(q.x, 0, q.z);
        void propGroup(k % 3 ? 'sw_reed_4' : 'sw_bush_4').then(model => { model.scale.setScalar(k % 3 ? 1.8 : 1.4); model.rotation.y = k; g.add(model); }).catch(() => {});
        this.caveBits.add(g);
      }
    }
  }

  /** The desert's own bits: braziers where the cave has torches, and its ways in from the forest (a patch of sand
   *  running into the trees between boulders and cacti, a brazier either side). */
  private buildDesert(c: Cave, torch: (x: number, z: number) => void) {
    for (const t of c.torches) torch(t.x, t.z);
    for (const mo of c.mouths) {
      const { at } = this.frame(mo);
      // Sand running out over the forest floor, boulders and cacti either side of the way in.
      const sp = at(0, 2), sand = this.pool(4, 0xc09a64, 0.85); (sand.material as THREE.MeshBasicMaterial).blending = THREE.NormalBlending; sand.position.set(sp.x, 0.03, sp.z);
      this.caveBits.add(sand);
      for (const [along, across, kind, s] of [[-1, -3.4, 'rock_b', 0.9], [-0.6, 3.5, 'rock_d', 0.8], [-3, -4.2, 'ds_cactus_3', 2.4], [-2.6, 4.4, 'ds_cactus_4', 2.0], [-4.6, -3.2, 'ds_grass_4', 2.2], [-4.4, 3.4, 'ds_cactus_2', 2.4]] as const) {
        const g = new THREE.Group(), q = at(across, -along); g.position.set(q.x, 0, q.z);
        void propGroup(kind).then(model => { model.scale.setScalar(s); model.rotation.y = along; g.add(model); }).catch(() => {});
        this.caveBits.add(g);
      }
      for (const lx of [-2.4, 2.4]) { const q = at(lx, 1.4); torch(q.x, q.z); }
    }
  }

  /** The snowfields' own bits: torches, and its ways in from the forest (snow drifting out over the forest floor between
   *  snowy rocks and pines, a torch either side). */
  private buildSnow(c: Cave, torch: (x: number, z: number) => void) {
    for (const t of c.torches) torch(t.x, t.z);
    for (const mo of c.mouths) {
      const { at } = this.frame(mo);
      const sp = at(0, 2), snow = this.pool(4.2, 0xe4ecf4, 0.9); (snow.material as THREE.MeshBasicMaterial).blending = THREE.NormalBlending; snow.position.set(sp.x, 0.03, sp.z);
      this.caveBits.add(snow);
      for (const [along, across, kind, s] of [[-1, -3.4, 'sn_rock_1', 3], [-0.6, 3.5, 'sn_rock_4', 3], [-3, -4.2, 'sn_pine_2', 1.6], [-2.6, 4.4, 'sn_pine_4', 1.7], [-4.6, -3.2, 'sn_bush_1', 1.4], [-4.4, 3.4, 'sn_pine_1', 1.8]] as const) {
        const g = new THREE.Group(), q = at(across, -along); g.position.set(q.x, 0, q.z);
        void propGroup(kind).then(model => { model.scale.setScalar(s); model.rotation.y = along; g.add(model); }).catch(() => {});
        this.caveBits.add(g);
      }
      for (const lx of [-2.4, 2.4]) { const q = at(lx, 1.4); torch(q.x, q.z); }
    }
  }

  /** The newer areas' own bits: torches (the haunted woods' lantern posts glow a ghostly violet), the dragon peaks'
   *  lava (glowing pools over its lava cells, soft-edged as the swamp's water), and each way in from the forest: a patch
   *  of the area's ground running out over the forest floor between its own scenery, a light either side (none on the
   *  plains, open country). */
  private buildWild(c: Cave, torch: (x: number, z: number) => void) {
    if (c.kind !== 'haunted') for (const t of c.torches) torch(t.x, t.z);
    else for (const t of c.torches) { const p = this.pool(3.6, 0xa890ff, 0.35); p.position.set(t.x, 0.05, t.z); this.caveBits.add(p); }
    if (c.kind === 'cove') { this.buildSea(c); return; }
    // The Goldmeadows' meres (its `water`, where the murlocs keep): clear blue over pale sand, a band of wet bank round them.
    if (c.kind === 'plains' && c.water.size) {
      const sh = shoreMask(c.water), g = sheet(sh.w, sh.h); g.rotateX(-Math.PI / 2);
      const bank = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x5a5a32, roughness: 0.7, alphaMap: sh.mud, transparent: true, depthWrite: false }));
      bank.position.set(sh.x + sh.w / 2, 0.035, sh.z + sh.h / 2);
      const lake = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x2f7fa0, emissive: 0x0c2c3a, roughness: 0.1, metalness: 0.25, alphaMap: sh.water, transparent: true, depthWrite: false }));
      lake.position.set(sh.x + sh.w / 2, 0.05, sh.z + sh.h / 2); lake.receiveShadow = true;
      this.caveBits.add(bank, lake);
    }
    // The crater's tar pits (its `water`): black and glossy, a band of dark tarry mud round them.
    if (c.kind === 'crater' && c.water.size) {
      const sh = shoreMask(c.water), g = sheet(sh.w, sh.h); g.rotateX(-Math.PI / 2);
      const mud = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x1a120c, roughness: 0.7, alphaMap: sh.mud, transparent: true, depthWrite: false }));
      const tar = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x060505, emissive: 0x020101, roughness: 0.05, metalness: 0.6, alphaMap: sh.water, transparent: true, depthWrite: false }));
      mud.position.set(sh.x + sh.w / 2, 0.035, sh.z + sh.h / 2); tar.position.set(sh.x + sh.w / 2, 0.05, sh.z + sh.h / 2);
      mud.renderOrder = 1; tar.renderOrder = 2;
      this.caveBits.add(mud, tar);
    }
    const molten = c.chasm?.size ? new Set([...c.lava].filter(k => !c.chasm!.has(k))) : c.lava; // (a chunked zone's chasms are cut into its floor: world.ts)
    if (molten.size) {
      // (The Jadeblight Weald's pools are jadefire: the same, in fel green, a black-green crust round them.)
      const fel = c.kind === 'felwood';
      const sh = shoreMask(molten), g = sheet(sh.w, sh.h); g.rotateX(-Math.PI / 2);
      const crust = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: fel ? 0x0a120a : 0x140a08, roughness: 0.9, alphaMap: sh.mud, transparent: true, depthWrite: false }));
      crust.position.set(sh.x + sh.w / 2, 0.035, sh.z + sh.h / 2);
      const lava = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: fel ? 0x5cff2a : 0xff6a1a, alphaMap: sh.water, transparent: true, depthWrite: false }));
      lava.position.set(sh.x + sh.w / 2, 0.05, sh.z + sh.h / 2);
      this.caveBits.add(crust, lava);
      // (A warm glow over each pool's cells, now and then.)
      let k = 0;
      for (const cell of [...molten].sort()) { if (k++ % 3) continue; const [cx, cz] = cell.split(',').map(Number), p = this.pool(5, fel ? 0x6aff40 : 0xff7a30, 0.28); p.position.set((cx + 0.5) * CELL, 0.06, (cz + 0.5) * CELL); this.caveBits.add(p); this.flames.push({ s: new THREE.Sprite(), pool: p, k: Math.random() * 10 }); }
    }
    const MOUTH: Record<string, { ground: number; props: [string, number][]; lights: boolean }> = {
      peaks: { ground: 0x4a3e3a, props: [['rock_b', 0.9], ['rock_d', 0.8], ['rock_a', 1.1], ['rock_c', 1], ['hw_ribcage', 1.1], ['un_dead_1', 1.8]], lights: true },
      haunted: { ground: 0x4e4436, props: [['hw_dead_m', 1.4], ['hw_dead_l', 1.5], ['hw_pine_o', 1.7], ['hw_gravestone', 1.1], ['hw_pumpkin', 0.9], ['hw_pine_y', 1.8]], lights: true },
      plains: { ground: 0x7e9a48, props: [['f_rock_3_b', 0.9], ['un_oak_2', 1.8], ['un_birch_3', 1.8], ['f_bush_2_a', 1.2], ['f_bush_4_a', 1.2], ['un_oak_1', 2]], lights: false },
      jungle: { ground: 0x46562c, props: [['sw_bush_3', 1.6], ['sw_bush_4', 1.4], ['sw_palm_3', 2.4], ['sw_bamboo_3', 2.2], ['hw_post_skull', 1.1], ['sw_palm_4', 2.2]], lights: true },
    };
    const m0 = MOUTH[c.kind];
    for (const mo of c.mouths) {
      const { at } = this.frame(mo);
      const sp = at(0, 2), patch = this.pool(4.2, m0.ground, 0.9); (patch.material as THREE.MeshBasicMaterial).blending = THREE.NormalBlending; patch.position.set(sp.x, 0.03, sp.z);
      this.caveBits.add(patch);
      ([[-1, -3.4], [-0.6, 3.5], [-3, -4.2], [-2.6, 4.4], [-4.6, -3.2], [-4.4, 3.4]] as const).forEach(([along, across], n) => {
        const [kind, sc] = m0.props[n], g = new THREE.Group(), q = at(across, -along); g.position.set(q.x, 0, q.z);
        void propGroup(kind).then(model => { model.scale.setScalar(sc); model.rotation.y = along; g.add(model); }).catch(() => {});
        this.caveBits.add(g);
      });
      if (!m0.lights) continue;
      if (c.kind === 'haunted') for (const lx of [-2.6, 2.6]) {
        const g = new THREE.Group(), q = at(lx, 1.2); g.position.set(q.x, 0, q.z);
        void propGroup('hw_post_lantern').then(model => { model.scale.setScalar(1.1); g.add(model); }).catch(() => {});
        const p = this.pool(3, 0xa890ff, 0.35); p.position.set(0, 0.05, 0); g.add(p); this.caveBits.add(g);
      } else for (const lx of [-2.4, 2.4]) { const q = at(lx, 1.4); torch(q.x, q.z); }
    }
  }

  /** The cove's sea: deep blue-green water over its sea cells (soft-shored, as the swamp's pools), out to the horizon
   *  beyond its sea sides, with a band of foam and a pale turquoise over the shallows along the sand. */
  private buildSea(c: Cave) {
    for (const t of c.torches) { const p = this.pool(3, 0xffc070, 0.25); p.position.set(t.x, 0.05, t.z); this.caveBits.add(p); }
    if (!c.lava.size) return;
    const sh = shoreMask(c.lava), g = sheet(sh.w, sh.h); g.rotateX(-Math.PI / 2);
    const at = (m: THREE.Mesh, y: number) => { m.position.set(sh.x + sh.w / 2, y, sh.z + sh.h / 2); m.renderOrder = y > 0.04 ? 2 : 1; this.caveBits.add(m); }; // (drawn after the zone's floor, whatever their distance)
    // The shallows: pale turquoise over the sand along the water (its own mask, the sea's cells in it too so the two meet).
    const sw = shoreMask(new Set([...c.water, ...c.lava])), gw = sheet(sw.w, sw.h); gw.rotateX(-Math.PI / 2);
    const shallow = new THREE.Mesh(gw, new THREE.MeshBasicMaterial({ color: 0x7ed4cc, alphaMap: sw.water, transparent: true, opacity: 0.7, depthWrite: false }));
    shallow.position.set(sw.x + sw.w / 2, 0.035, sw.z + sw.h / 2); shallow.renderOrder = 1; this.caveBits.add(shallow);
    at(new THREE.Mesh(g, new THREE.MeshStandardMaterial({ color: 0x1f7a96, emissive: 0x0a3442, roughness: 0.15, metalness: 0.2, alphaMap: sh.water, transparent: true, depthWrite: false })), 0.05);
    // The open sea, on past the zone's edge along its sea sides (and a little round its corners).
    const b = c.box, X0 = b.cx0 * CELL, X1 = (b.cx1 + 1) * CELL, Z0 = b.cz0 * CELL, Z1 = (b.cz1 + 1) * CELL, far = 400, round = 120;
    const mat = new THREE.MeshStandardMaterial({ color: 0x1f7a96, emissive: 0x0a3442, roughness: 0.15, metalness: 0.2 });
    const plane = (x0: number, x1: number, z0: number, z1: number) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(x1 - x0, z1 - z0).rotateX(-Math.PI / 2), mat); m.position.set((x0 + x1) / 2, 0.05, (z0 + z1) / 2); this.caveBits.add(m); };
    for (const side of c.sea ?? ['n']) {
      if (side === 'n') plane(X0 - round, X1 + round, Z0 + 2 - far, Z0 + 2);
      if (side === 's') plane(X0 - round, X1 + round, Z1 - 2, Z1 - 2 + far);
      if (side === 'w') plane(X0 + 2 - far, X0 + 2, Z0 - round, Z1 + round);
      if (side === 'e') plane(X1 - 2, X1 - 2 + far, Z0 - round, Z1 + round);
    }
  }

  private buildDungeonBits(c: Cave) {
    const pool = (r: number, colour: number, opacity: number) => this.pool(r, colour, opacity);
    const flame = c.kind === 'crypt' ? 0x9fe0c8 : 0xffa040, glow = c.kind === 'crypt' ? 0x6ad0b0 : 0xff9a40; // the crypt's torches burn a ghostly green
    const torch = (x: number, z: number) => {
      const f = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: flame, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
      f.position.set(x, 1.55, z); f.scale.setScalar(0.9);
      const p = pool(4.2, glow, 0.4); p.position.set(x, 0.05, z);
      this.caveBits.add(f, p); this.flames.push({ s: f, pool: p, k: Math.random() * 10 });
    };
    if (c.kind === 'swamp') { this.buildSwamp(c); return; }
    if (c.kind === 'desert') { this.buildDesert(c, torch); return; }
    if (c.kind === 'snow') { this.buildSnow(c, torch); return; }
    if (c.kind === 'peaks' || c.kind === 'haunted' || c.kind === 'plains' || c.kind === 'jungle' || c.kind === 'cove' || c.kind === 'canyons' || c.kind === 'moonwood' || c.kind === 'crater' || c.kind === 'plague' || c.kind === 'hinterlands' || c.kind === 'barrens' || c.kind === 'felwood') { this.buildWild(c, torch); return; }
    for (const t of c.torches) torch(t.x, t.z);
    // The settlement where you land (round the start): a soft glow over its yard and a torch inside each corner of its walls.
    { const d = pool(15, 0xffd8a8, 0.16); d.position.set(c.start.x, 0.05, c.start.z); this.caveBits.add(d); }
    for (const sx of [-1, 1]) for (const sz of [-1, 1]) torch(c.start.x + sx * (SETTLEMENT.wide / 2 - 3), c.start.z + sz * (SETTLEMENT.deep / 2 - 3));
    // The mouths at the forest's edge, each facing the trail: the crypt's are arched gates in a stretch of wall (a
    // mausoleum in the graveyard outside), the cave's openings between heaps of rock. (In a mouth's own frame, x runs
    // across the way in and -z goes in.)

    if (c.kind === 'crypt') {
      for (const mo of c.mouths) {
        const { turn, at } = this.frame(mo), m = mo.at;
        // An open gateway, nothing across it: gateposts either side of the 4 m way through and wall beyond. A gate on the
        // crypt's south side faces the camera, so it's kept low (broken walls, short posts), as the crypt's own south
        // walls are, and you can see the way through and yourself in it.
        const low = mo.dir.z < -0.5;
        for (const [kind, lx] of [[low ? 'wall_broken' : 'wall', -4.2], [low ? 'wall_broken' : 'wall', 4.2], ['pillar', -2.2], ['pillar', 2.2]] as const) {
          const g = new THREE.Group(), q = at(lx, 0); g.position.set(q.x, 0, q.z); g.rotation.y = turn;
          if (low) g.scale.y = kind === 'pillar' ? 0.5 : 0.35;
          void propGroup(kind).then(model => g.add(model)).catch(() => {});
          this.caveBits.add(g);
        }
        if (m === c.entrance) {
          const g = new THREE.Group(), q = at(-7.5, 6.5); g.position.set(q.x, 0, q.z); g.rotation.y = turn + Math.PI / 2;
          void propGroup('hw_crypt').then(model => {
            const box = new THREE.Box3().setFromObject(model), sz = box.getSize(new THREE.Vector3()), k = 4.4 / Math.max(sz.x, sz.z);
            model.scale.setScalar(k); model.position.set(-(box.min.x + sz.x / 2) * k, -box.min.y * k, -(box.min.z + sz.z / 2) * k);
            g.add(model);
          }).catch(() => {});
          this.caveBits.add(g);
        }
        for (const lx of [-2.6, 2.6]) { const q = at(lx, 0.8); torch(q.x, q.z); }
      }
      return;
    }
    for (const mo of c.mouths) {
      const { turn, at } = this.frame(mo), m = mo.at;
      // Rocks heaped either side of the way in, rising behind; the passage beyond fading into the dark.
      const g = new THREE.Group(); g.position.set(m.x, 0, m.z); g.rotation.y = turn;
      const dark = pool(3.4, 0x000000, 0.6); (dark.material as THREE.MeshBasicMaterial).blending = THREE.NormalBlending; dark.position.set(0, 0.03, -4); g.add(dark);
      void propGroup('rock_b').then(rock => {
        const box = new THREE.Box3().setFromObject(rock), sz = box.getSize(new THREE.Vector3());
        // Each rock sized exactly (width, height, depth), all clear of the 4 m passage.
        for (const [x, z, w, h, d] of [[-3, -0.6, 1.8, 2.2, 1.6], [3, -0.6, 1.8, 2.0, 1.6], [-3.2, -2.4, 2, 2.8, 1.6], [3.2, -2.5, 2, 2.7, 1.6],
          [-4.5, -1.2, 1.5, 1.4, 1.4], [4.5, -1.0, 1.5, 1.3, 1.4], [-3.1, -4.3, 2, 2.4, 1.6], [3.1, -4.3, 2, 2.4, 1.6]] as const) {
          const hh = at(x, z).z - m.z > 0.5 ? Math.min(h, 1.1) : h; // (low on the side towards the camera, so the way in shows)
          const r = rock.clone(true); r.scale.set(w / sz.x, hh / sz.y, d / sz.z); r.position.set(x - (box.min.x + sz.x / 2) * w / sz.x, -box.min.y * hh / sz.y, z - (box.min.z + sz.z / 2) * d / sz.z);
          g.add(r);
        }
      }).catch(() => {});
      this.caveBits.add(g);
      for (const lx of [-2.2, 2.2]) { const q = at(lx, 0.8); torch(q.x, q.z); }
    }
  }

  /** A lit torch in a figure's off hand (Enemy.torch, Steve 2026-12-18, from a WoW clip's outlaw): a stave, a pitch-black
   *  head and a flickering glow. */
  private torchIn(fig: Figure) {
    const g = new THREE.Group();
    const stave = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.025, 0.55, 6), new THREE.MeshStandardMaterial({ color: 0x5a3a1e, roughness: 0.9 }));
    const head = new THREE.Mesh(new THREE.CylinderGeometry(0.055, 0.04, 0.12, 7), new THREE.MeshStandardMaterial({ color: 0x2a1a10, emissive: 0x6a2a08, roughness: 0.8 }));
    head.position.y = 0.3;
    const flame = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: 0xffa040, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }));
    flame.position.y = 0.42; flame.scale.setScalar(0.5);
    g.add(stave, head, flame);
    attach(fig, 'handslot.l', g);
    // (The bone's scale undone, so the torch is the same size on every model.)
    fig.body.updateMatrixWorld(true);
    const ws = new THREE.Vector3(); g.parent?.getWorldScale(ws); const rs = new THREE.Vector3(); fig.root.getWorldScale(rs);
    if (ws.x > 0) g.scale.setScalar(1.7 * rs.x / ws.x);
    this.torchFlames.push({ s: flame, k: Math.random() * 10, root: fig.root });
  }
  private torchFlames: { s: THREE.Sprite; k: number; root: THREE.Object3D }[] = [];

  private drawCave(px: number, pz: number, dt: number) {
    this.torchFlames = this.torchFlames.filter(f => { f.k += dt * 11; f.s.scale.setScalar(0.5 * (0.85 + Math.sin(f.k) * 0.1 + Math.sin(f.k * 2.7) * 0.07)); return !!f.root.parent; });
    for (const f of this.flames) {
      f.k += dt * 9;
      const flick = 0.85 + Math.sin(f.k) * 0.08 + Math.sin(f.k * 2.3) * 0.06;
      f.s.scale.setScalar((f.sz ?? 0.9) * flick); (f.pool.material as THREE.MeshBasicMaterial).opacity = 0.5 * flick;
    }
    if (this.lantern) this.lantern.position.set(px, 0.04, pz);
  }

  /** A green item on the ground: a tall beam of green light you can see from afar, and a spinning gem. */
  private addBeam(id: number, x: number, z: number, rarity: Rarity = 'green') {
    const lc = LOOT_COLOURS[rarity];
    const g = new THREE.Group();
    const big = rarity === 'epic' ? 1.8 : 1; // (an epic's beam: wider and brighter, seen from right across the zone)
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.22 * big, 0.3 * big, 9, 16, 1, true), new THREE.ShaderMaterial({
      uniforms: { c: { value: new THREE.Color(lc.beam) }, t: { value: 0 } },
      vertexShader: 'varying float vY; void main() { vY = position.y / 9.0 + 0.5; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
      fragmentShader: 'uniform vec3 c; uniform float t; varying float vY; void main() { float a = pow(clamp(1.0 - vY, 0.0, 1.0), 1.6) * (0.75 + 0.25 * sin(t * 4.0)); gl_FragColor = vec4(c * a, a); }',
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    }));
    beam.position.y = 4.5; beam.name = 'beam';
    const gem = new THREE.Mesh(new THREE.OctahedronGeometry(0.22), new THREE.MeshBasicMaterial({ color: lc.gem }));
    gem.position.y = 0.55; gem.name = 'gem';
    const pool = new THREE.Mesh(new THREE.CircleGeometry(0.7, 24), new THREE.MeshBasicMaterial({ color: lc.beam, transparent: true, opacity: 0.35, blending: THREE.AdditiveBlending, depthWrite: false }));
    pool.rotation.x = -Math.PI / 2; pool.position.y = 0.03;
    g.add(beam, gem, pool);
    if (big > 1) { beam.scale.y = 1.6; beam.position.y = 4.5 * 1.6; pool.scale.setScalar(1.8); gem.scale.setScalar(1.5); }
    g.position.set(x, 0, z);
    g.scale.set(1, 0.01, 1); // grows up out of the ground
    this.scene.add(g);
    this.beams.set(id, g);
  }

  /** A green flies up out of the camp (or the fallen Chieftain), arcs high through the sky leaving a trail of green
   *  light, and comes down where it lands; its beam rises there. As Diablo does for legendaries. */
  launch(id: number, fx: number, fz: number, tx: number, tz: number, rarity: Rarity = 'green') {
    const c = LOOT_COLOURS[rarity];
    const head = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: c.head, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
    head.scale.setScalar(rarity === 'epic' ? 2.4 : rarity === 'blue' ? 1.7 : 1.3);
    this.scene.add(head);
    this.comets.push({ id, from: new THREE.Vector3(fx, 1, fz), to: new THREE.Vector3(tx, 0.3, tz), t: 0, head, c });
  }

  private flyComets(s: State, dt: number) {
    const DUR = 1.25, APEX = 7;
    const at = (c: typeof this.comets[number], k: number) => {
      const p = c.from.clone().lerp(c.to, k);
      p.y = c.from.y + (c.to.y - c.from.y) * k + Math.sin(k * Math.PI) * APEX;
      return p;
    };
    for (const c of this.comets) {
      const k0 = c.t;
      c.t = Math.min(1, c.t + dt / DUR);
      c.head.position.copy(at(c, c.t));
      // The trail: soft green glows laid evenly along the arc it just flew (however slow the frame), fading out.
      const steps = Math.max(1, Math.ceil((c.t - k0) * 90));
      for (let n = 1; n <= steps; n++) {
        const g = new THREE.Sprite(new THREE.SpriteMaterial({ map: this.glowTex, color: c.c.trail, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true }));
        g.position.copy(at(c, k0 + (c.t - k0) * n / steps));
        this.scene.add(g);
        const life = 1.1 + Math.random() * 0.3;
        this.glows.push({ s: g, life, max: life, size: 0.8 });
      }
      if (c.t >= 1) {
        this.scene.remove(c.head);
        // Landed: a burst, and the beam (unless it was picked up mid-flight).
        this.fx.ring(c.to.clone().setY(0.05), 1.1, c.c.trail, 0.45, 0.2);
        this.fx.sparksAt(c.to.clone().setY(0.5), new THREE.Vector3(0, 1, 0), 14, c.c.gem);
        sfx.pickup();
        if (s.loot.some(l => l.id === c.id) || s.phase !== 'fight') this.addBeam(c.id, c.to.x, c.to.z, (Object.keys(LOOT_COLOURS) as Rarity[]).find(k => LOOT_COLOURS[k] === c.c) ?? 'green');
      }
    }
    this.comets = this.comets.filter(c => c.t < 1);
    for (const g of this.glows) {
      g.life -= dt;
      const k = g.life / g.max;
      g.s.scale.setScalar(g.size * (0.4 + 0.6 * k));
      g.s.material.opacity = k * k;
      if (g.life <= 0) { this.scene.remove(g.s); g.s.material.dispose(); }
    }
    this.glows = this.glows.filter(g => g.life > 0);
  }

  private drawLoot(s: State, dt: number) {
    this.flyComets(s, dt);
    for (const l of s.loot) if (!this.beams.has(l.id) && !this.comets.some(c => c.id === l.id)) this.addBeam(l.id, l.pos.x, l.pos.z, l.item.rarity);
    for (const [id, g] of this.beams) {
      if (!s.loot.some(l => l.id === id) && s.phase === 'fight') { this.scene.remove(g); this.beams.delete(id); continue; }
      g.scale.y = Math.min(1, g.scale.y + dt * 3);
      const gem = g.getObjectByName('gem')!; gem.rotation.y += dt * 2.5; gem.position.y = 0.55 + Math.sin(this.time * 3 + id) * 0.08;
      ((g.getObjectByName('beam') as THREE.Mesh).material as THREE.ShaderMaterial).uniforms.t.value += dt;
    }
  }

  private drawHearth(px: number, pz: number, dt: number) {
    // The Hearthstone's cast: a blue light gathering round him, motes rising.
    if (this.hearthGlow > 0) {
      this.hearthGlow += dt;
      if (Math.random() < dt * 14) { const a = Math.random() * 6.28, r = 0.4 + Math.random() * 0.5; this.fx.sparksAt(new THREE.Vector3(px + Math.sin(a) * r, 0.2 + heightAt(px, pz), pz + Math.cos(a) * r), new THREE.Vector3(0, 1.6, 0), 1, 0x8cc4ff); }
      if (Math.random() < dt * 1.6) this.fx.ring(new THREE.Vector3(px, 0.05 + heightAt(px, pz), pz), 1.1, 0x7fb8ff, 0.6, 0.1, 0.5);
    }
  }

  /** Overpower's and Execute's shockwave the moment they land (the sword trail covers every swing). */
  impacts(prev: State, cur: State) {
    const a = cur.player.action, b = prev.player.action, pos = new THREE.Vector3(cur.player.pos.x, 0, cur.player.pos.z);
    if (a.kind === 'ability' && a.id !== 'rend' && a.id !== 'sunder' && a.hit && !(b.kind === 'ability' && b.hit)) this.fx.ring(pos, 1.5, a.id === 'execute' ? 0xff5040 : 0xffc040, 0.35, 0.16);
    // Heroic Strike: red streaks slashing down; Cleave: a wide green sweep across, as the swing lands.
    if (a.kind === 'swing' && a.hit && !(b.kind === 'swing' && b.hit && b.t <= a.t)) {
      const f = cur.player.facing, ahead = pos.clone().add(new THREE.Vector3(Math.sin(f), 0, Math.cos(f)).multiplyScalar(1.1));
      if (a.with === 'heroic') for (const k of [-0.4, 0, 0.4]) this.fx.slash(ahead.clone().add(new THREE.Vector3(Math.cos(f) * k, 0, -Math.sin(f) * k)), f, 1.3, 1.9, 0xff2a18, Math.PI / 2);
      if (a.with === 'cleave') for (const r of [2.3, 2.9, 3.4]) this.fx.slash(pos, f, 2.8, r, 0x3cff70);
    }
  }
}

/** The kinds of mob the quests you have on here ask for (none while the Chieftain's up: he alone). */
export const questWanted = (s: State): string[] => s.boss === null ? s.givers.filter(g => g.status === 'taken' && g.where === zone(s.worldSeed).kind).flatMap(g => { const q = QUESTS.find(o => o.id === g.quest); return q && killQuest(q) ? q.from : []; }) : []; // (only quests whose mobs you kill or loot: not the camp mobs by a gather or use quest's things, Steve 2026-12-18)
/** A mob you need to defeat for a quest: marked with the quest sword by its health bar and on its target portrait. */
export const questMob = (s: State, e: Enemy, wanted = questWanted(s)) => wanted.includes(e.type) || e.id === s.boss || !!e.named; // (a Wanted quest's outlaw: there only while it's on)
