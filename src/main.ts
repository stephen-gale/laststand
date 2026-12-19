import * as THREE from 'three';
import { asset } from './ui/asset';
import { heightAt } from './ui/terrain';
// Fonts (bundled, so it works offline), as WoW's: Marcellus for all the text (for Friz Quadrata), Metamorphous for
// quest titles and the logo (for Morpheus), Spectral's figures (style.css), Alegreya Sans for the numbers flying off hits.
import '@fontsource/marcellus/latin-400.css';
import '@fontsource/metamorphous/latin-400.css';
import '@fontsource/cinzel/latin-700.css';
import '@fontsource/alegreya-sans/latin-700.css';
import '@fontsource/alegreya-sans/latin-800.css';
// The loop: a fixed 60 Hz simulation with rendering interpolated between ticks (smooth on 90/120 Hz screens too),
// plus hit-stop (the world freezes for a beat on a big hit) and slow motion after a parry.
import { MAX_LEVEL, abilityFigure, withRank, rankGain, MOB, con, zoneBand, questLevel, type QuestDef, CLASS_TALENTS, addFx, canLearn, defence, talentFx, mods, pointsAt, DIFFICULTY, NORMAL, mobBase, spent, tierOpen, xpToNext } from './engine/talents';
import { sellPrice, ARMOUR_OF, ARMOUR_SLOTS, BRACKETS_OF, CLASS_NAMES, CLASS_STATS, QUIVER_LEVEL, CLASSES, OPEN_CLASSES, isRanged, isCaster, styleLevel, styleName, STYLES_OF, KIND_NAMES, SLOT_NAMES, STAT_NAMES, armourType, baseLine, baseStat, gearFxOf, handsOf, kitOf, onlyFor, statLine, statText, stylesOf, usable, type ClassId, type GearSlot, type Item, type Stat, type Style } from './engine/loot';
import { casting, questLevelIn, questsOn, awayAt, chestNear, nodeNear, atQuests, giverHere, giverXp, canLoot, canRevive, cycleTargets, exploredIn, flights, hereKind, homeOf, homeTown, innNear, knowsPath, nextZone, zoneOpen, zoneLock, giverAt, inRangeFor, setStyle, newGame, carryOver, objective, objectives, questDef, questXpOf, step, townOf } from './engine/sim';
import { placeAt, placesOf } from './engine/explore';
import { drawWorldMap, worldMapAt } from './ui/worldMap';
import { WORLD_SEED, ZONES, campFire, cellProps, zone, zoneKind, zoneSeed, type ZoneKind } from './engine/world';
import { BIOME_LABEL, SETTLEMENT_NAME } from './engine/names';
import { MARK_NAMES } from './engine/landmarks';
import { WARDEN, contactOf, giverOf, questStory, type Person } from './engine/story';
import type { Giver } from './engine/types';
import type { WildKind } from './engine/world';
import { BAG, CORPSE, MOUNT, ZONE_LEVEL, ABILITIES, CHARGE, RANGED, SPRUNG, CHAIN, CLASS_ABILITIES, TWIN, rankLevels, ownMove, PASSIVE, PASSIVES, ENEMY_NAMES, spellOf, GCD, HEARTH, QUEST, isBoss, MOUNT_LEVEL, MONEY, PET_FAMILIES, PET_IDS, DEMON_IDS, demonLevel, STYLE_LEVEL, TICK, type AbilityId, type EnemyType, type PetFamily, type Weapon } from './engine/tuning';
import { talentIcon } from './ui/talentIcons';
import { bagSize, nextBag, trainPrice, rankOf, trainable, trainNext, sell, spend, NAME_MAX, absorb, addItem, buildOf, hasNews, cleanName, compare, discard, equip, loadProfile, nameOf, parseProfile, randomName, saveProfile, sellAll, against, looksFor, shownWorn, type Profile } from './ui/profile';
import { money } from './ui/money';
import { itemIcon, slotIcon } from './ui/itemIcons';
import { ICON_AUTHORS, gameIcon } from './ui/gameIcons';
import { BuildingPortrait, Face, Portrait, TargetFace } from './ui/portrait';
import { GearIcons } from './ui/gearIcons';
import { checkAchievements, formatTime, freezeStats, getAccountStats, getStats, saveStats, track, trackDeath, trackRunStart, trackTime } from './ui/stats';
import { ACHIEVEMENTS, CATEGORIES, progressOf, tally, type Achievement, type CategoryId } from './ui/achievements';
import type { Input, State } from './engine/types';
import { buzz, groundOf, hushAudio, type Ground, isMuted, MUSIC_LEVELS, musicSetting, setMuted, setAmbience, setMusic, setMusicSetting, sfx, unlockAudio } from './ui/audio';
import { Controls, HOLD_MS } from './ui/input';
import { ABILITY_ICON, PAINTED_ONE, ARCHER_GLYPH, NAMES, iconFor, FRAMES_CLEAR, PROCS, SLOT_SIZE, STRIKE, STYLE_BTN, TARGET_BTNS, VITALS_BELOW, fan, PAD, padArc, isTablet } from './ui/layout';
import { CLASS_COLOUR, CLASS_UI, arcOf, barOf, bigOf, popsOf } from './ui/classes';
import { figureOf, loadModels, type ModelKey } from './ui/models';
import { FACTIONS, HORDE_OPEN, RACE_BLURB, RACE_NAMES, factionOf, raceOf, racesFor, type Faction, type RaceId } from './ui/races';
import { View, LOOT_COLOURS, enemyFigure, enemyModel, enemyReady, idleClip, questMob } from './ui/view';
import { GFX, GFX_CHOICES, GFX_DEFAULT, LOOKS, STANDOUT, U, applyLook, applyStandout, saveGfx, type Gfx } from './ui/gfx';
import { MiniMap, type Goal, type Mark } from './ui/minimap';
import { FLIGHT_NEW, type GiverMark } from './ui/folk';
import { CITY_NAME, GIVER_SPOTS } from './engine/town';
import { applyBundle, isNewer, lastPushedAt, onSync, pullBundle, pushNow, type SyncResult } from './ui/cloud';
import { checkToken, getToken, setToken } from './ui/github';
import { RUN_VERSION, loadRun, saveRun, staleRun, whereOf, type RunSave } from './ui/runSave';
import { CharStage, RACE_SCENE } from './ui/charStage';
import { activeId, characters, changeRace, deleteCharacter, dropTestCharacter, isStale, newCharacter, newcomer, renameCharacter, selectCharacter } from './ui/roster';

const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;
const canvas = $<HTMLCanvasElement>('game');
const overlay = $('overlay'), banner = $('banner');
const buttonsEl = $('buttons'), frames = $('frames'), rageFill = $('ragefill'), hpFill = $('hpfill'), hpText = $('hptext'), lvl = $('lvl'), xpFill = $('xpfill');
const questsEl = $('quests'), hearthBtn = $('hearth'), bagBtn = $('bagbtn'), autoRunBtn = $('autorun'), lootBtn = $('loot'), targetEl = $('target'), tgtFill = $('tgtfill'), tgtHp = $('tgthp'), tgtName = $('tgtname'), tgtLvl = $('tgtlvl'), castbar = $('castbar'), errEl = $('err'), questCard = $('questcard'), deathBox = $('deathbox');
const bStyle = $('b-style'), bStrike = $('b-charge'), bPrev = $('b-tprev'), bNext = $('b-tnext'), tcycle = $('tcycle'); // (the big button: Charge)
const procs = $('procs'), swingBar = document.querySelector('#vitals .swing') as HTMLElement, swingFill = $('swingfill');
/** Camera: behind him (WoW's third person) or the original top-down view; kept in the browser (Settings → Camera). */
const CAMERA_KEY = 'warrior-camera';
const cameraMode = (): 'behind' | 'top' => (localStorage.getItem(CAMERA_KEY) === 'top' ? 'top' : 'behind');
/** Camera zoom, 70–160% (more is closer: the camera's distance is divided by it), in steps of 10; kept in the browser. */
/** The mini map keeps north up, unless set to turn with the view (Settings → Mini map). */
const MAP_KEY = 'warrior-mapnorth';
/** The waypoint arrow at the screen's edge pointing to the quest: off unless switched on (Settings → Waypoint arrow). */
const GUIDE_KEY = 'warrior-guide';
const guideOn = () => localStorage.getItem(GUIDE_KEY) === '1';
const mapNorth = () => localStorage.getItem(MAP_KEY) !== '0';
const ZOOM_KEY = 'warrior-zoom', ZOOM = { min: 0.7, max: 1.6, step: 0.1 };
const zoomLevel = () => { const z = Number(localStorage.getItem(ZOOM_KEY)); return z >= ZOOM.min && z <= ZOOM.max ? z : 1; };
/** How far you can see (Settings → View distance): Normal (the original 100 m haze), Far (1.5×, the default) or
 *  Farthest (2×); and the frame-rate counter (Settings → Frame rate), to see what the distance costs on a phone. */
const SIGHT_KEY = 'warrior-sight', SIGHTS = [{ name: 'Normal', k: 1.5 }, { name: 'Far', k: 2 }, { name: 'Farthest', k: 2.5 }] // (Steve 2026-12-17: see further; was 1, 1.5, 2);
const sightIndex = () => { const i = SIGHTS.findIndex(o => String(o.k) === localStorage.getItem(SIGHT_KEY)); return i < 0 ? 1 : i; };
const FPS_KEY = 'warrior-fps', fpsEl = $('fps');
/** Nameplates on every enemy nearby (the default) or only your target's (Settings → Interface → Nameplates). */
const PLATES_KEY = 'warrior-plates', PLATES = { range: 24, most: 10, broken: 1, wide: 112, above: 17, below: 7, cast: 22, debuffs: 18 }; // (px: a plate's width with its level box, and how far its name reaches above the bar's middle and the bar (or the cast bar) below, and its row of debuffs under that)
const platesAll = () => localStorage.getItem(PLATES_KEY) !== 'target';
const fpsOn = () => localStorage.getItem(FPS_KEY) === '1';
/** The class being played (fixed for the page: switching characters reloads). */
const CLS = loadProfile().cls;
/** Its moves, and its big button's: Charge, the Archer's Concussive Shot or the Mage's Frostbolt (on the same big button). */
const MY_IDS: readonly AbilityId[] = CLASS_ABILITIES[CLS], BIG: AbilityId = bigOf(CLS);
// (the newer classes' buttons are made here, not in index.html: their arc in the cluster, their two pop-ups under the hero)
for (const id of MY_IDS) if (id !== BIG && !document.getElementById(`b-${id}`)) {
  const b = document.createElement('button'), pop = popsOf(CLS).includes(id);
  b.id = `b-${id}`; b.className = `btn ab${pop ? ' pop hidden' : ''}`; b.innerHTML = '<b class="cd"></b>';
  if (pop) $('procs').append(b); else $('b-style').before(b);
}
const abilityBtn = Object.fromEntries(MY_IDS.map(id => [id, $(id === BIG ? 'b-charge' : `b-${id}`)])) as Record<AbilityId, HTMLElement>;
// (the other class's buttons stay hidden)
for (const el of document.querySelectorAll<HTMLElement>('#buttons .ab, #procs .ab')) if (!Object.values(abilityBtn).includes(el)) el.classList.add('hidden', 'other');
/** The style button's glyph (the Druid's: her forms, a bear's head and a cat's). */
const styleIcon = (st: Style) => (CLS === 'druid' ? (st === 'two' ? 'style_cat' : 'style_bear') : `style_${st}`);
const MY_ARC: readonly AbilityId[] = arcOf(CLS), MY_POPS: readonly AbilityId[] = popsOf(CLS);
/** A moment of slow motion (on a parry). */
const SLOWMO = { time: 0.25, scale: 0.4 };

/** Menu icons (game-icons.net, credited). */
const SETTINGS_ICON = gameIcon('settings');
const SPEAKER = (off: boolean) => gameIcon(off ? 'muted' : 'sound');

/** HTML-safe text (names are typed in). */
const esc = (t: string) => t.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
/** A die (roll another name). */
const DICE_ICON = `<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="3.5" width="17" height="17" rx="3.5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="8.5" cy="8.5" r="1.6"/><circle cx="15.5" cy="8.5" r="1.6"/><circle cx="12" cy="12" r="1.6"/><circle cx="8.5" cy="15.5" r="1.6"/><circle cx="15.5" cy="15.5" r="1.6"/></svg>`;
/** A close cross (top right of a screen). */
const CLOSE_ICON = `<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.6 4.2 12 10.6l6.4-6.4 1.4 1.4-6.4 6.4 6.4 6.4-1.4 1.4-6.4-6.4-6.4 6.4-1.4-1.4 6.4-6.4-6.4-6.4z"/></svg>`;
/** The Hearthstone: a smooth grey-blue stone with a glowing rune on it (our own drawing). */
/** Loot's pouch: a painted drawstring purse of worn, stitched leather tied with a gold cord, empty and slumped (Steve:
 * you may have little or nothing in it; scripts/blender/loot_icon.py, like the ability icons). */
/** The bag you carry, painted (scripts/blender/bag_icons.py): tier 0 the satchel you start with, then each bag the
 *  merchant sells (BAG.bags), as WoW's bag icons. The inventory button above the Hearthstone, Loot and the merchant's
 *  Buy row all show it (Steve, 2026-12-18). */
// The target portrait's dragon frames (an elite's gold, a rare's silver), from public/ by their hashed addresses.
for (const k of ['elite', 'rare']) document.documentElement.style.setProperty(`--dragon-${k}`, `url(${new URL(asset(`frames/${k}.webp`), location.href).href})`); // (whole: a var() url is read against the stylesheet)
const bagImg = (tier: number) => `<img src="${asset(`bags/bag${Math.max(0, Math.min(BAG.bags.length, tier))}.webp`)}" alt="" draggable="false">`;
const HEARTH_ICON = `<svg viewBox="0 0 64 64" aria-hidden="true"><defs><radialGradient id="hs" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#c9d2dc"/><stop offset=".6" stop-color="#7d8b9a"/><stop offset="1" stop-color="#3c4652"/></radialGradient><radialGradient id="hg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#d8f0ff"/><stop offset=".5" stop-color="#5fb0ff"/><stop offset="1" stop-color="#1e5fbf" stop-opacity="0"/></radialGradient></defs>`
  + `<path d="M32 6C46 6 56 16 57 31 58 47 47 58 32 58 17 58 6 47 7 31 8 16 18 6 32 6Z" fill="url(#hs)" stroke="#1b2028" stroke-width="3"/>`
  + `<circle cx="32" cy="33" r="17" fill="url(#hg)" opacity=".85"/>`
  + `<path d="M32 19c7 0 12 5 12 12 0 5-4 9-9 9-4 0-7-3-7-6.5 0-3 2.5-5.5 5.5-5.5 2.4 0 4 1.8 4 3.8" fill="none" stroke="#eaf6ff" stroke-width="3.6" stroke-linecap="round"/></svg>`;


// Fill the buttons with their icons, and put them in their places (src/ui/layout.ts).
let iconWeapon: Weapon = 'sword';
/** Every ability's button glows in its own colour for a moment as it's used (PRESS_SHOW_MS), throwing out rings. */
const PRESS_SHOW_MS = 450;
const RING: Partial<Record<AbilityId, string>> = {
  heroic: '#ff4a2a', charge: '#f0c86a', cleave: '#3ad06a', rend: '#e0302a', thunderclap: '#5aa8ff', overpower: '#f0c86a', execute: '#f0c86a',
  concussive: '#f0c86a', arcane: '#b478ff', multishot: '#3ad06a', sting: '#8ad040', trap: '#7fd8ff', rapidfire: '#ff9a3a', killshot: '#ff4a2a',
  fireblast: '#ff8a2a', frostbolt: '#7ad0ff', missiles: '#c890ff', ignite: '#ff5a1a', nova: '#a8ecff', icelance: '#9ae4ff', pyroblast: '#ff4a2a', // (the Mage's)
  cheapshot: '#f0c86a', sinister: '#e8e8f0', bladeflurry: '#e0e070', garrote: '#e0302a', fanofknives: '#9ad8c0', riposte: '#f0e0a0', eviscerate: '#ff4a4a', // (the Rogue's)
};
for (const [id, [c]] of Object.entries(ARCHER_GLYPH) as [AbilityId, [string, string]][]) RING[id] ??= c; // (the newer classes': their glyph's colour)
const pressedUntil: Partial<Record<AbilityId, number>> = {};
function dressButtons(weapon: Weapon = 'sword') {
  for (const id of MY_IDS) {
    const el = abilityBtn[id];
    el.querySelectorAll(':scope > svg, :scope > img, :scope > .paint').forEach(n => n.remove());
    el.insertAdjacentHTML('beforeend', iconFor(id, weapon));
    el.setAttribute('aria-label', NAMES[id]);
  }
}
dressButtons();
// Sound starts on the first touch anywhere (browsers need one), so the menus have sound too.
addEventListener('pointerdown', () => unlockAudio(), { once: true, capture: true });
const at = (el: HTMLElement, x: number, y: number) => { el.style.left = `${x}px`; el.style.bottom = `${y}px`; };
/** The abilities you have, fanned out evenly round the Charge button (redone when you learn one). Until Charge is
 *  learned, Heroic Strike takes the big button's place and size; when Charge comes, it glides out to its place in the
 *  fan (the buttons ease between places: `#buttons.anim`). */
let arcKey = '';
/** The moves known when last drawn (null before the first frame: those aren't new), and those learned but not yet shown
 *  popping in. */
let knownBefore: Set<AbilityId> | null = null, rankBefore = new Map<AbilityId, number>();
const freshQueue = new Map<AbilityId, 'fresh' | 'rankup'>(); // (a new move pops in; a new rank of one swells where it is)
/** How high the cluster's buttons reach (px over its bottom, their rims included): the frames keep above it. */
let fanTop = STRIKE.y + STRIKE.size / 2 + 5;
function placeArc(known: AbilityId[], heroicBig = false) {
  const k = `${known.join()}|${heroicBig}`; if (k === arcKey) return; arcKey = k;
  const inFan = heroicBig ? known.filter(id => id !== 'heroic') : known, pos = fan(inFan);
  fanTop = Math.max(STRIKE.y + STRIKE.size / 2, ...inFan.map(id => pos[id]!.y + SLOT_SIZE / 2)) + 5;
  for (const id of inFan) { at(abilityBtn[id], pos[id]!.x, pos[id]!.y); abilityBtn[id].classList.remove('big'); }
  if (heroicBig) { at(abilityBtn.heroic, STRIKE.x, STRIKE.y); abilityBtn.heroic.classList.add('big'); }
}
// A new move's (or rank's) glow fades by itself; then it's an ordinary button again.
document.addEventListener('animationend', e => { if (e.animationName === 'newfade') (e.target as HTMLElement).classList.remove('fresh', 'rankup'); });
setTimeout(() => $('buttons').classList.add('anim'), 2500); // (no gliding as the game first lays them out)
function placeButtons() {
  at(bStrike, STRIKE.x, STRIKE.y);
  placeArc([...MY_ARC]);
  procs.style.gap = `${PROCS.gap}px`;
  at(bStyle, STYLE_BTN.x, STYLE_BTN.y);
}
placeButtons();

document.addEventListener('contextmenu', e => e.preventDefault());
document.addEventListener('gesturestart', e => e.preventDefault());

declare global { interface Window { __game?: () => State; __set?: (fn: (s: State) => void) => void; __tp?: (x: number, z: number) => void; __zone?: () => unknown; __drop?: () => void; __doll?: (k: string) => void } }

/** A loading screen, kept clean (Steve, 2026-12-17): black, with where you're going over a bar in the middle (`bar`: its
 *  fill's attributes; by default it creeps along, how long the work takes not being known). */
const loadingScreen = (where = '', bar = 'class="creep"') =>
  `<div class="loading"><div class="where">${where ? `<b>${where}</b>` : ''}<div class="lbar"><i ${bar}></i></div></div></div>`;

async function start() {
  overlay.classList.add('on');
  overlay.innerHTML = loadingScreen('', 'id="load"');
  // Progress saved to GitHub from another device: if it's newer than this one's, take it and start again with it.
  if (getToken()) {
    const remote = await Promise.race([pullBundle().catch(() => null), new Promise<null>(r => setTimeout(() => r(null), 5000))]);
    if (remote && isNewer(remote)) { applyBundle(remote); location.reload(); return; }
  }
  dropTestCharacter(); // (the old test character, if this browser still has it: roster.ts)
  const me = loadProfile(), hero = figureOf(me.cls, raceOf(me));
  const heroes = [hero, ...characters().map(r => figureOf(r.cls, r.race))]; // (every character's, for the character select's dais)
  // Only what's needed to start is waited for: the heroes, and the mobs about him where he left off (and the Druid's
  // beasts, the pet); the rest come in the background (models.ts loadModels).
  const run = loadRun(), here = run ? [...run.state.enemies.map(e => e.type), ...zone(run.state.worldSeed).camps.flatMap(c => c.enemies)] : [];
  const need = [...new Set(here)].map(t => enemyModel(t)[0]);
  if (me.cls === 'druid') need.push('bear', 'tiger');
  if (run?.state.pet) need.push(PET_FAMILIES[run.state.pet.family].model as ModelKey);
  await loadModels(import.meta.env.BASE_URL, (d, t) => { $('load').style.width = `${d / t * 100}%`; }, [...new Set(heroes)], need); // (the heroes' races' models, if not Human's)

  const view = new View(canvas, $('pops'), WORLD_SEED);
  view.setClass(me.cls, raceOf(me)); // (the Knight, the Archer or the Mage, as their race)
  const minimap = new MiniMap($('minimap') as HTMLCanvasElement), subzone = $('subzone');
  /** On the maps: loot lying about to pick up (not a quest's reward, which comes to you). */
  const hex = (n: number) => `#${n.toString(16).padStart(6, '0')}`;
  const mapMarks = (): Mark[] => {
    const z = zone(state.worldSeed);
    return [
      ...state.loot.filter(l => l.reward === undefined).map(l => ({ x: l.pos.x, z: l.pos.z, kind: 'loot' as const, colour: hex(LOOT_COLOURS[l.item.rarity ?? 'green'].beam) })),
      // The quest givers, as one mark (they stand close together): a gold ? if one has a quest done, else a gold ! if one
      // has a quest you can take, else a grey ? (yours, not yet done).
      ...(giverGlyph() && atQuests(state) ? [{ ...giversAt(), kind: 'giver' as const, ...giverGlyph()! }] : []),
      // Someone out by a landmark with a quest for you, or yours to hand in: their own mark.
      ...state.givers.flatMap((g, k) => awayAt(g) && giverHere(state, k) && g.status !== 'turned' ? [{ ...giverAt(state, k), kind: 'giver' as const, glyph: g.status === 'offer' ? '!' : '?', colour: g.status === 'taken' ? '#a8a8a8' : '#ffd200' }] : []),
      // (In the city, with a talent point to spend: the barracks or archery range, in orange, where they're learnt.)
      ...(trainer() && freePoints() > 0 ? [{ x: trainer()!.x, z: trainer()!.z, kind: 'giver' as const, colour: '#ff9a2a', glyph: '+' }] : []),
      { ...z.flight.at, kind: 'flight' as const, colour: knowsPath(state, hereKind(state)) ? '#ffd200' : FLIGHT_NEW[1] }, // (the flight master: green till you've learnt his flight path)
      // (A planned zone's passes out to its neighbours (plans.ts): a pale blue arrow at each mouth, pointing out.)
      ...(z.exits ?? []).map(e => ({ x: e.at.x, z: e.at.z, kind: 'giver' as const, colour: '#9fd3ff', glyph: ({ n: '^', s: 'v', e: '>', w: '<' } as const)[e.side] })),
    ];
  };
  /** Where to go: the quest's objectives; a giver's shows their ! or ? (so it's clear it's them). */
  const mapGoals = (): Goal[] => {
    if (state.phase !== 'fight' && state.corpse) return [{ ...state.corpse, glyph: '\u2620\ufe0e' }]; // (a ghost: its corpse, a skull)
    const town = zone(state.worldSeed).town, goals = objectives(state, false);
    const mine = goals.filter(o => !atQuests(state) || !town?.givers.some(g => g.x === o.x && g.z === o.z));
    const g = giverGlyph();
    return mine.length < goals.length && g ? [...mine, { ...giversAt(), glyph: g.glyph }] : mine;
  };
  /** Where the givers stand (their middle), and the mark they share on the maps. */
  const giversAt = () => { const gs = state.givers.map((_, k) => k).filter(k => giverHere(state, k) && !awayAt(state.givers[k])).map(k => giverAt(state, k)); return { x: gs.reduce((a, g) => a + g.x, 0) / gs.length, z: gs.reduce((a, g) => a + g.z, 0) / gs.length }; };
  /** The city's building where this class learns its talents (the Warrior's barracks, the Hunter's archery range, the
   *  Mage's Wizard's Sanctum, the Rogue's barracks too), if you're in the city. */
  const trainer = () => {
    const z = zone(state.worldSeed);
    if (z.kind !== 'town' || !z.town) return null;
    const k = CLASS_UI[profile.cls].trainer.piece;
    return z.town.pieces.find(q => q.kind.startsWith(k)) ?? null;
  };
  const giverGlyph = (): { glyph: string; colour: string } | null => {
    const here = state.givers.filter((g, k) => giverHere(state, k) && !awayAt(g) && !(g.quest === 'trainer' && g.status === 'done'));
    return here.some(g => g.status === 'done') ? { glyph: '?', colour: '#ffd200' }
      : here.some(g => g.status === 'offer') ? { glyph: '!', colour: '#ffd200' }
      : here.some(g => g.status === 'taken') ? { glyph: '?', colour: '#a8a8a8' } : null;
  };
  /** The places of a zone not yet found (kept for good, as WoW's map: explore.ts, `Recent.explored`). */
  const fogOf = (k: ZoneKind = hereKind(state), z = zone(state.worldSeed)) => {
    const all = placesOf(z), known = exploredIn(state, k);
    return { all, hidden: all.filter((_, i) => !known.includes(i)) };
  };
  // Tap the mini map: the zone's map takes over the screen (the game carries on behind it, so auto run keeps going); its World map button zooms out to every
  // zone (worldMap.ts), and a zone tapped there zooms in to its map; Back there returns to the zone map you came from. Close under them (or ×) closes it.
  const worldmap = $('worldmap'), wmCanvas = worldmap.querySelector('canvas')!, wmTitle = worldmap.querySelector('.ttl')!, wmBack = worldmap.querySelector('.world') as HTMLButtonElement, wmReturn = worldmap.querySelector('.back') as HTMLButtonElement;
  const elsewhere = new MiniMap(document.createElement('canvas')); // (another zone's map, drawn from the world map)
  let mapShows: ZoneKind | 'world' = 'world', lastZoneMap: ZoneKind | null = null, mapZone: ZoneKind | null = null, mapDrawn = 0;
  /** While the map's open the game runs on: the zone you're in is redrawn as you move (and through a pass, the map
   *  follows you into the next zone); anything else that stops the game (a menu, a trainer, a level's new move) closes it. */
  const keepMap = (now: number) => {
    if (worldmap.hidden) return;
    if (paused && !$('fade').classList.contains('on')) { closeMap(); return; }
    const k = hereKind(state);
    if (k !== mapZone) { if (mapShows === mapZone) showZoneMap(k); mapZone = k; mapDrawn = now; return; }
    if (mapShows === k && now - mapDrawn >= 100) { mapDrawn = now; showZoneMap(k); }
  };
  const showZoneMap = (k: ZoneKind) => {
    mapShows = k; lastZoneMap = k; wmBack.hidden = false; wmReturn.hidden = true; worldmap.classList.remove('wide');
    wmTitle.textContent = k === 'town' ? townOf(state).name : `${BIOME_LABEL[k]}${k in ZONE_LEVEL ? ` (${ZONE_LEVEL[k as keyof typeof ZONE_LEVEL]})` : ''}`;
    if (k === hereKind(state)) { minimap.drawAll(wmCanvas, state.player.pos, state.player.facing, mapGoals(), mapMarks(), fogOf()); return; }
    const z = zone(zoneSeed(state.townSeed, k));
    elsewhere.setWorld(zoneSeed(state.townSeed, k), z);
    // (Somewhere else: no arrow; its flight master once you've found it, its passes, and its fog.)
    const marks: Mark[] = [...(k === 'town' || knowsPath(state, k) ? [{ ...z.flight.at, kind: 'flight' as const, colour: '#ffd200' }] : []),
      ...(z.exits ?? []).map(e => ({ x: e.at.x, z: e.at.z, kind: 'giver' as const, colour: '#9fd3ff', glyph: ({ n: '^', s: 'v', e: '>', w: '<' } as const)[e.side] }))];
    elsewhere.drawAll(wmCanvas, null, 0, [], marks, fogOf(k, z));
  };
  const showWorldMap = () => {
    mapShows = 'world'; wmBack.hidden = true; wmReturn.hidden = false; worldmap.classList.add('wide'); wmTitle.textContent = 'The World';
    drawWorldMap(wmCanvas, { here: hereKind(state), pos: state.player.pos, facing: state.player.facing, quests: state.questZone ?? null, crumb: state.crumb ?? null,
      known: k => k === 'town' || knowsPath(state, k), explored: k => k === 'town' ? 1 : (n => n ? exploredIn(state, k).length / n : 0)(placeCount(k)) });
  };
  /** How many places a zone has (laid out once each, only when the world map first asks). */
  const placeCounts = new Map<ZoneKind, number>();
  const placeCount = (k: ZoneKind) => { if (!placeCounts.has(k)) placeCounts.set(k, placesOf(zone(zoneSeed(state.townSeed, k))).length); return placeCounts.get(k)!; };
  $('minimap').addEventListener('click', () => {
    if (paused || state.phase !== 'fight' || !worldmap.hidden) return;
    worldmap.hidden = false; mapZone = hereKind(state);
    showZoneMap(mapZone);
  });
  wmBack.addEventListener('click', e => { e.stopPropagation(); showWorldMap(); });
  wmReturn.addEventListener('click', e => { e.stopPropagation(); showZoneMap(lastZoneMap ?? hereKind(state)); });
  wmCanvas.addEventListener('click', e => {
    if (mapShows !== 'world') return;
    e.stopPropagation();
    const k = worldMapAt(wmCanvas, e.offsetX, e.offsetY);
    if (k) showZoneMap(k);
  });
  const closeMap = () => { worldmap.hidden = true; };
  worldmap.querySelector('.x')!.addEventListener('click', closeMap);
  worldmap.querySelector('.close')!.addEventListener('click', closeMap);
  /** What a level brings that you didn't have: an ability, a fighting style or the horse. */
  const LEARN_LINE: Record<string, string> = {
    heroic: 'Your next swing hits harder', charge: 'Rush an enemy and stun it', cleave: 'Your next swing hits two',
    rend: 'Your target bleeds', thunderclap: 'Hit and slow all around you', overpower: 'After a dodge or parry: a heavy blow',
    arcane: 'An instant, heavy shot', concussive: 'Slow your target and gain Focus', multishot: 'Shoot your target and two near it', sting: 'Your target is poisoned',
    mark: 'Arcane Shot makes its target take more damage', rapidfire: 'After a crit: another quick shot', pierce: 'Auto Shot carries on into the next enemy', pet: 'A beast at your side: tame one at the archery range', sunder: 'Heroic Strike makes its target take more damage', killshot: 'Finish a target under 20% health', trap: 'A trap that slows enemies\' attacks', quiver: 'Wear a quiver',
    ...Object.fromEntries((['pummel', 'scatter', 'kick', 'rebuke', 'bash', 'counterspell', 'silence', 'spelllock', 'windshear'] as const).map(id => [id, 'Break off your target\'s spell'])),
    execute: 'Finish a target under 20% health', two: 'Two-handed weapons', dual: 'A weapon in each hand', riding: 'Run a moment to mount up',
    // The Mage's
    fireblast: 'An instant blast of fire', frostbolt: 'Chill your target and gain Mana', missiles: 'Arcane bolts at your target and those beside it', ignite: 'Your target burns',
    weakness: 'Fire Blast makes its target take more from everything', wandspec: 'Shoot carries on into the next enemy', nova: 'Chill everything around you', icelance: 'After a crit: a lance of ice',
    pyroblast: 'A great ball of fire to finish a target under 20% health', orb: 'Hold an orb in your off hand',
    // The Rogue's
    cheapshot: 'Rush an enemy and stun it', sinister: 'A heavy blow at once', bladeflurry: 'Your next swing hits two',
    garrote: 'Your target bleeds', expose: 'Sinister Strike makes its target take more damage', riposte: 'After a dodge or parry: a heavy blow',
    fanofknives: 'Hit and slow all around you', eviscerate: 'Finish a target under 20% health', duals: 'A blade in each hand',
    // The Priest's
    smite: 'Holy light that slows your target and gives Mana', mindblast: 'An instant blast of shadow', holynova: 'Holy light on your target and those beside it', swpain: 'Your target suffers',
    weaving: 'Mind Blast makes its target take more from everything', pwshield: 'A shield that takes blows for you, whole again between fights', psychicscream: 'Slow everything around you',
    mindflay: 'After a crit: a Mind Flay', holyfire: 'Holy fire to finish a target under 20% health',
    // The Warlock's
    deathcoil: 'Make your target cower and gain Mana', shadowbolt: 'An instant bolt of shadow', rainoffire: 'Fire on your target and those beside it', corruption: 'Your target is corrupted',
    shadowvuln: 'Shadow Bolt makes its target take more from everything', demon: 'A demon at your side: the Imp first, then the Voidwalker (10), Succubus (20) and Felhunter (30); pick one at the Shadowed Hall', howl: 'Make everything around you cower',
    shadowburn: 'After a crit: a burst of shadow', drainsoul: 'Drain the soul of a target under 20% health',
    // The Paladin's
    hammerjustice: 'Throw a hammer that stuns, and gain Mana', judgement: 'A holy blow at once', sealcommand: 'A holy sweep at two enemies', consecration: 'Holy ground burns your target',
    crusader: 'Judgement makes its target take more damage', reckoning: 'After a dodge or parry: a heavy blow', holywrath: 'Hit and slow all around you', hammerwrath: 'Finish a target under 20% health',
    // The Shaman's
    frostshock: 'Freeze your target and gain Mana', lightningbolt: 'An instant bolt of lightning', chainlightning: 'Lightning leaps between enemies', flameshock: 'Your target burns',
    stormstrike: 'Lightning Bolt makes its target take more from everything', searing: 'A totem that throws fire at your foes', earthbind: 'A totem that slows enemies near it',
    earthshock: 'After a crit: a quick shock', elemastery: 'A sure crit to finish a target under 20% health',
    // The Druid's
    pounce: 'Leap at an enemy and stun it', claw: 'A heavy blow at once', swipe: 'Swipe at two enemies', rake: 'Your target bleeds',
    faeriefire: 'Claw makes its target take more damage', shred: 'After a dodge or parry: a heavy blow', roar: 'Hit and slow all around you', bite: 'Finish a target under 20% health',
    cat: 'Fight as a great cat: harder blows, Energy',
  };
  const learnedAt = (level: number) => [
    // (No card for an ability or Riding to train (Steve, 2026-12-18): a new character's second quest sends them to the trainer.)
    ...PASSIVES[CLS].filter(id => ABILITIES[id].level === level).map(id => ({ icon: iconFor(id, mods(state).weapon), name: NAMES[id], kind: 'Learned', line: LEARN_LINE[id] })),
    ...(CLS === 'archer' && level === QUIVER_LEVEL ? [{ icon: gameIcon('quiver'), name: 'Quiver', kind: 'New slot', line: LEARN_LINE.quiver }] : []),
    ...(isCaster(CLS) && level === QUIVER_LEVEL ? [{ icon: gameIcon('orb'), name: 'Off-hand orb', kind: 'New slot', line: LEARN_LINE.orb }] : []),
    ...(isRanged(CLS) ? [] : STYLES_OF[CLS] ?? []).filter(st => st !== 'shield' && styleLevel(CLS, st) === level).map(st => ({ icon: gameIcon(styleIcon(st)), name: styleName(CLS, st), kind: CLS === 'druid' ? 'New form' : 'New fighting style', line: LEARN_LINE[CLS === 'rogue' ? 'duals' : CLS === 'druid' ? 'cat' : st] })),
    ...(CLS === 'warlock' ? DEMON_IDS.filter(f => demonLevel(f) === level && level > 1).map(f => ({ icon: gameIcon(`pet_${f}`), name: PET_FAMILIES[f].name, kind: 'New demon', line: `${PET_FAMILIES[f].trait}. Summon it at the Shadowed Hall` })) : []),
  ];
  /** The next thing a level will bring after `level`: its level and name. */
  const nextLearned = (level: number) => {
    const all = [...[...MY_IDS, ...PASSIVES[CLS]].map(id => ({ level: ABILITIES[id].level, name: NAMES[id] })),
      ...(isRanged(CLS) ? [{ level: QUIVER_LEVEL, name: CLS === 'archer' ? 'Quiver' : 'Off-hand orb' }] : (STYLES_OF[CLS] ?? []).filter(st => st !== 'shield').map(st => ({ level: styleLevel(CLS, st), name: styleName(CLS, st) }))), { level: MOUNT_LEVEL, name: 'Riding' },
      ...(CLS === 'warlock' ? DEMON_IDS.map(f => ({ level: demonLevel(f), name: PET_FAMILIES[f].name })) : [])];
    return all.filter(a => a.level > level).sort((a, b) => a.level - b.level)[0];
  };
  /** Hold a button: its tooltip, as WoW's (Steve): the icon and name, what it costs, its range, cast and cooldown, and
   *  what it does (the learned card's line, then its numbers as they stand with your talents). */
  const RES = { rage: 'Rage', focus: 'Focus', mana: 'Mana', energy: 'Energy' } as const;
  const pc = (x: number) => `${Math.round(x * 100)}%`;
  const secs = (x: number) => `${+x.toFixed(1)}`;
  /** `at`: the trainer's (the rank it would teach, none of the "train it" lines, and what that rank adds to the one before). */
  const abilityTip = (id: AbilityId, at?: { rank: number }) => {
    const a = ABILITIES[id], base = TWIN[id] ?? id, m = mods(withRank(state, id, at?.rank)), res = RES[barOf(CLS, state.style)];
    const unit = isRanged(CLS) ? 'a shot' : 'a swing', cost = m.cost(id);
    const costLine = a.rage < 0 ? `Generates ${base === 'charge' ? m.chargeGain : base === 'concussive' ? m.concGain : -a.rage} ${res}` : cost > 0 ? `${cost} ${res}` : 'No cost';
    const sprung = SPRUNG.includes(CLS);
    const range = base === 'charge' ? `${CHARGE.range} m range` : base === 'thunderclap' || (base === 'trap' && sprung) ? 'Around you'
      : base === 'trap' ? 'At your feet' : isRanged(CLS) ? `${RANGED.range} m range` : 'Melee range';
    const cd = base === 'charge' ? m.chargeCd : base === 'concussive' ? m.concCd : base === 'thunderclap' ? ABILITIES.thunderclap.cooldown : base === 'trap' ? ABILITIES.trap.cooldown : 0;
    const A = ABILITIES;
    const detail: Partial<Record<AbilityId, string>> = {
      charge: id === 'hammerjustice' ? `Thrown at an enemy up to ${CHARGE.range} m away: a ${secs(m.chargeStun)} sec stun.` : `Rushes an enemy up to ${CHARGE.range} m away: a ${secs(m.chargeStun)} sec stun to all within ${CHARGE.splash} m, and starts your attacks.`,
      heroic: `An extra ${pc(A.heroic.bonus)} of ${unit}'s damage.`,
      cleave: `Hits ${m.cleaveTargets} enemies, each for an extra ${pc(A.cleave.bonus)} of ${unit}.`,
      rend: `${A.rend.ticks} hits over ${A.rend.ticks * A.rend.every} sec, each ${pc(A.rend.damage)} of ${unit}.`,
      overpower: `${pc(m.overpower)} of ${unit}, with ${pc(A.overpower.crit)} more chance to crit. Only after your target dodges or parries.`,
      thunderclap: `${pc(A.thunderclap.damage)} of ${unit} to everything within ${A.thunderclap.radius} m, their attacks slowed for ${secs(m.clapSlow)} sec.`,
      execute: `${pc(A.execute.damage)} of ${unit}. Only on a target under ${pc(A.execute.below)} health.`,
      arcane: `An extra ${pc(A.arcane.bonus)} of a shot's damage.`,
      concussive: `${pc(m.concDamage)} of a shot, and your target slowed for ${secs(m.concDaze)} sec.`,
      multishot: `Also hits up to ${m.multiTargets - 1} enemies near your target, each for ${pc(A.multishot.share)} of a shot.`,
      sting: `${A.sting.ticks} hits over ${A.sting.ticks * A.sting.every} sec, each ${pc(A.sting.damage)} of a shot.`,
      trap: sprung ? `Goes off at once: everything within ${A.trap.radius} m has its attacks slowed for ${A.trap.slow} sec.`
        : `Springs when an enemy comes within ${A.trap.trigger} m: everything within ${A.trap.radius} m has its attacks slowed for ${A.trap.slow} sec.`,
      rapidfire: `${pc(m.rapidfire)} of a shot. Only after a critical strike.`,
      killshot: `${pc(A.killshot.damage)} of a shot. Only on a target under ${pc(A.killshot.below)} health.`,
      pummel: `Interrupts a spell. Its caster can't cast again for ${A.pummel.lock} sec.`,
      scatter: `Interrupts a spell. Its caster can't cast again for ${A.scatter.lock} sec.`,
    };
    // Its rank (Steve 2026-12-18), and a word when the next is out and waiting at the trainer.
    const rank = at?.rank ?? rankOf(profile, id), ranked = rankLevels(id).length > 1, nextAt = rankLevels(id)[rank];
    const learned = at ? rankUp(id, rank) : !m.knows(id) ? state.level >= a.level ? `<p class="need">Train it at the ${CLASS_UI[CLS].trainer.name}</p>` : `<p class="need">Learned at level ${a.level}</p>`
      : nextAt !== undefined && nextAt <= state.level ? `<p class="need">Rank ${rank + 1} waiting at the ${CLASS_UI[CLS].trainer.name}</p>` : '';
    return `<div class="head"><div class="ic">${iconFor(id, m.weapon)}</div><div><h3>${NAMES[id]}</h3><small>${MY_POPS.includes(id) ? 'Ability · pops up when usable' : 'Ability'}${ranked && rank ? ` · Rank ${rank}` : ''}</small></div></div>`
      + `<div class="row"><span>${costLine}</span><span>${range}</span></div>`
      + `<div class="row"><span>Instant</span><span>${cd ? `${+cd.toFixed(1)} sec cooldown` : ''}</span></div>`
      + `<p class="what">${LEARN_LINE[id] ?? ''}.</p>${detail[base] ? `<p class="num">${detail[base]}</p>` : ''}${dmgLine(id, at?.rank)}${learned}`;
  };
  /** A rank's own figure, as WoW's tooltips (Steve 2026-12-18): "44 damage", "+44 damage" (on top of a swing or shot),
   *  "… to each", "… over 9 sec". */
  const dmgText = (d: NonNullable<ReturnType<typeof abilityFigure>>, id?: AbilityId) => `${id && ['heroic', 'cleave', 'arcane'].includes(TWIN[id] ?? id) ? '+' : ''}${d.amount} damage${d.each ? ' to each' : d.over ? ` over ${d.over} sec` : ''}`;
  const dmgLine = (id: AbilityId, rank?: number) => { const d = abilityFigure(state, id, rank); return d ? `<p class="dmg">${dmgText(d, id)}</p>` : ''; };
  /** What a rank adds over the one before, as the bag's gear comparison: "vs Rank 2", then the gain in green, in
   *  damage with your gear as it stands (and the share it is). */
  const rankUp = (id: AbilityId, rank: number) => {
    if (rank < 2) return '';
    const a = abilityFigure(state, id, rank - 1), b = abilityFigure(state, id, rank);
    const plus = a && b ? `+${b.amount - a.amount} damage` : `+${Math.round(rankGain(id, rank) * 100)}% damage`;
    return `<div class="vs"><div class="diff">${[plus, ...rankExtras(id, rank)].map(x => `<span class="plus">${x}</span>`).join('')}</div></div>`;
  };
  /** What a rank adds besides damage (RANK.extra), against the one before: a longer stun or slow, more rage. */
  const rankExtras = (id: AbilityId, rank: number) => {
    const a = mods(withRank(state, id, rank - 1)), b = mods(withRank(state, id, rank)), base = TWIN[id] ?? id, res = RES[barOf(CLS, state.style)], out: string[] = [];
    const add = (d: number, what: string) => { if (d > 1e-6) out.push(`+${secs(d)} ${what}`); };
    if (base === 'charge') { add(b.chargeStun - a.chargeStun, 'sec stun'); add(b.chargeGain - a.chargeGain, res); }
    if (base === 'thunderclap') add(b.clapSlow - a.clapSlow, 'sec slow');
    if (base === 'concussive') { add(b.concDaze - a.concDaze, 'sec slow'); add(b.concGain - a.concGain, res); }
    return out;
  };
  const hearthTip = () => {
    const where = homeTown(state).name;
    return `<div class="head"><div class="ic hs">${HEARTH_ICON}</div><div><h3>Hearthstone</h3><small>Item</small></div></div>`
      + `<div class="row"><span>${HEARTH.cast} sec cast</span><span>No cooldown</span></div>`
      + `<p class="what">Returns you to the inn at ${esc(where)}. Speak to the innkeeper at any tavern to change it.</p><p class="num">Being hit sets the cast back ${HEARTH.pushback} sec.</p>`;
  };
  const tipEl = $('tip');
  /** Show a tooltip above the button held (clear of the thumb), kept on screen. */
  const showTip = (html: string, el: HTMLElement) => {
    tipEl.innerHTML = html; tipEl.hidden = false;
    const r = el.getBoundingClientRect(), w = tipEl.offsetWidth;
    tipEl.style.left = `${Math.max(8, Math.min(innerWidth - w - 8, r.left + r.width / 2 - w / 2))}px`;
    tipEl.style.bottom = `${Math.min(innerHeight - tipEl.offsetHeight - 8, innerHeight - r.top + 14)}px`;
  };
  const hideTip = () => { tipEl.hidden = true; };
  /** The buttons bottom left (Hearthstone, bag, Auto-run): a tap does what it does; held, its tooltip shows instead, as
   *  the abilities' (Steve, 2026-12-18), and lifting then doesn't tap. */
  const holdTip = (btn: HTMLElement, html: () => string, tap: () => void) => {
    let hold = 0, tipped = false;
    btn.addEventListener('pointerdown', () => { tipped = false; clearTimeout(hold); hold = window.setTimeout(() => { if (state.phase !== 'fight' || paused) return; tipped = true; showTip(html(), btn); buzz(8); }, HOLD_MS); });
    for (const ev of ['pointerup', 'pointercancel', 'pointerleave'] as const) btn.addEventListener(ev, () => { clearTimeout(hold); if (tipped) hideTip(); });
    btn.addEventListener('contextmenu', e => e.preventDefault()); // (no long-press menu over it)
    btn.addEventListener('click', () => { if (tipped) { tipped = false; return; } tap(); });
  };
  /** What a ding brings, shown one card at a time; the first talent point brings a card explaining talents too, with the
   *  building where this class learns them (`building`). */
  type Learned = ReturnType<typeof learnedAt>[number] & { building?: { kind: string; scale: number; sy?: number }; seen?: () => void; body?: string; ok?: string };
  const learnQueue: Learned[] = [];
  let learnArt: BuildingPortrait | null = null;
  /** The card that explains talents (Steve, 2026-12-16): once per character, with their first talent point (level 10). */
  const talentsCard = (): Learned | null => {
    const b = townOf(state).pieces.find(q => q.kind.startsWith(CLASS_UI[CLS].trainer.piece));
    const where = CLASS_UI[CLS].trainer.name;
    return { icon: '', name: 'Talents', kind: 'Talent point', building: b, seen: () => { profile.talentCard = true; },
      line: `Every level from now on brings a talent point. Talents make your abilities stronger or change how they work.<br><br>When you go back to your city, spend them at the <b>${where}</b>: fly there from any flight master.` };
  };
  /** The card that explains transmog (Steve, 2026-12-17): once per character, the first time they come into their city
   *  after spending a talent point (so never on the visit they spent it, with the trainer still on their mind). */
  const mogCard = (): Learned | null => {
    const b = townOf(state).pieces.find(q => q.kind.startsWith('t_blacksmith_'));
    return { icon: '', name: 'Transmog', kind: 'Wardrobe', building: b, seen: () => { profile.mogCard = true; },
      line: `Every armour look you pick up is yours to keep, even once you sell the piece.<br><br>Tap the <b>Blacksmith</b> in your city to open the Wardrobe and wear any look you've collected over the gear you have on. Only the look changes: the stats stay the piece's own.` };
  };
  /** A new character's first moment in the world (Steve, 2026-12-18): how to move and attack, once. */
  const welcomeCard = (): Learned => {
    const res = RES[barOf(CLS, state.style)], big = NAMES[BIG];
    const tip = (ic: string, h: string, p: string) => `<div class="wtip"><div class="tic">${ic}</div><div><b>${h}</b><p>${p}</p></div></div>`;
    return { icon: '', name: 'Welcome to Questfall', kind: '', seen: () => { profile.welcomed = true; }, ok: "Let's go", line: '',
      body: tip('<svg viewBox="0 0 48 48"><circle cx="24" cy="24" r="19" class="ring"/><circle cx="31" cy="17" r="8.5" class="knob"/></svg>', 'Moving', isTablet(innerWidth, innerHeight) ? 'Use the joystick, or drag anywhere on the screen.' : `Drag anywhere on the screen, or drag the ${big} button.`)
        + tip(`<span class="bigic">${iconFor(BIG, mods(state).weapon)}</span>`, 'Attacking', `${big}, your main attack, builds ${res} but has a cooldown. You auto attack even when not using an ability.`)
        + tip('<span class="bang">!</span>', 'Quests', 'Tap people with a <b class="gold">!</b> over their head to take their quests.')
        + '<p class="bye">Have fun and enjoy adventuring!</p>' };
  };
  /** Walking out of a wild zone's settlement with no quest taken while its folk have some to give (Steve, 2026-12-19):
   *  a reminder, once per character. */
  const questNudge = (): Learned => ({ icon: '', name: 'No quest yet', kind: '', seen: () => { profile.questNudged = true; }, line: '',
    body: `<div class="wtip"><div class="tic"><span class="bang">!</span></div><div><p>Tap people with a <b class="gold">!</b> over their head in ${esc(zone(state.worldSeed).town!.name)} to take their quests. Quests give most of your experience and gear.</p></div></div>` });
  /** Into the city: the transmog card, if it's due. */
  const cityCards = () => {
    if (profile.mogCard || spent(profile.talents) === 0 || zoneKind(state.worldSeed) !== 'town') return;
    const c = mogCard(); if (!c) return;
    learnQueue.push(c);
    if (!learnOpen && !learnSoon) { learnSoon = true; setTimeout(() => { learnSoon = false; showLearned(); }, 1200); } // (once the loading screen's gone and the city's name has shown)
  };
  let learnOpen = false, learnSoon = false;
  const learnEl = $('learned');
  /** Pause and show the next thing learned; × or OK carries on (or shows the next). */
  function showLearned() {
    const n = learnQueue.shift();
    if (!n || state.phase !== 'fight') { learnQueue.length = 0; return; }
    if (paused && !learnOpen) { learnQueue.unshift(n); setTimeout(showLearned, 500); return; } // (a menu's open: wait)
    learnOpen = true; paused = true;
    const nx = nextLearned(state.level);
    learnEl.innerHTML = n.body ? `<div class="card welcome"><button class="x" aria-label="Close">×</button><h2>${n.name}</h2>${n.body}<button class="ok">${n.ok ?? 'OK'}</button></div>`
      : `<div class="card${n.building ? ' talents' : ''}"><button class="x" aria-label="Close">×</button><p class="kind">${n.kind}</p>${n.building ? '<canvas class="hall"></canvas>' : `<div class="ic">${n.icon}</div>`}<h2>${n.name}</h2><p>${n.line}</p>${nx && !n.building ? `<p class="next">Next move learned at level ${nx.level}: ${nx.name}</p>` : ''}<button class="ok">OK</button></div>`;
    learnEl.hidden = false;
    if (n.building) learnArt = new BuildingPortrait(learnEl.querySelector('canvas')!, n.building);
    if (n.seen) { n.seen(); saveProfile(profile); }
    const close = () => { learnEl.hidden = true; learnArt?.dispose(); learnArt = null; if (learnQueue.length) { learnOpen = false; paused = false; showLearned(); return; } learnOpen = false; paused = false; last = performance.now(); };
    learnEl.querySelector('.x')!.addEventListener('click', close); learnEl.querySelector('.ok')!.addEventListener('click', close);
  }
  view.cameraMode = cameraMode(); view.zoom = 1 / zoomLevel(); view.setSight(SIGHTS[sightIndex()].k); fpsEl.hidden = !fpsOn();
  /** The stick pushes relative to the camera: up the screen is the way it looks (north, top-down). The camera's way is
   *  taken when the push starts and kept till you let go, so as the camera swings round behind him a held push keeps
   *  him running straight, never chasing the camera round in circles. */
  let frameYaw: number | null = null;
  const toWorld = (i: Input): Input => {
    // (Auto-run goes the way the camera looks now, so a swipe above him steers it, as turning the camera does in WoW.)
    const pushing = (i.move.x !== 0 || i.move.z !== 0) && !controls.autoMoving;
    if (!pushing) frameYaw = null; else frameYaw ??= view.camYaw;
    const yaw = frameYaw ?? view.camYaw;
    const fx = Math.sin(yaw), fz = Math.cos(yaw), { x, z } = i.move;
    return { ...i, move: { x: -fz * x - fx * z, z: fx * x - fz * z } };
  };
  const taps = Object.fromEntries(MY_IDS.filter(id => id !== BIG).map(id => [id, abilityBtn[id]]));
  const controls = new Controls($('stickzone'), $('stick'), $('knob'), { big: bStrike, style: bStyle, prev: bPrev, next: bNext, ...taps });
  controls.keyIds = MY_IDS; controls.big = BIG;
  // A tablet: the joystick in the bottom-left corner, the bag, Hearthstone and Auto-run in an arc round it (PAD in
  // layout.ts); back to the phone's places if the screen turns out not to be one.
  const padEl = $('pad'), padKnob = $('padknob');
  controls.attachPad(padEl, padKnob, PAD.travel);
  const fitPad = () => {
    const on = isTablet(innerWidth, innerHeight), bottom = (y: number) => `calc(env(safe-area-inset-bottom) + ${y}px)`;
    document.body.classList.toggle('tablet', on);
    Object.assign(padEl.style, { width: `${PAD.size}px`, height: `${PAD.size}px`, left: `${PAD.x - PAD.size / 2}px`, bottom: bottom(PAD.y - PAD.size / 2) });
    Object.assign(padKnob.style, { width: `${PAD.knob}px`, height: `${PAD.knob}px`, marginLeft: `${-PAD.knob / 2}px`, marginTop: `${-PAD.knob / 2}px` });
    const arc = padArc(), feed = $('lootfeed');
    for (const [k, c] of Object.entries(arc)) {
      const el = $(k), w = k === 'autorun' ? 52 : 54;
      el.style.left = on ? `${c.x - w / 2}px` : ''; el.style.bottom = on ? bottom(c.y - w / 2) : '';
    }
    feed.style.bottom = on ? bottom(Math.max(...Object.values(arc).map(c => c.y)) + 27 + 18) : '';
  };
  addEventListener('resize', fitPad); fitPad();
  controls.onFirstTouch = unlockAudio;
  controls.onHold = (name, el) => { if (state.phase === 'fight' && !paused) showTip(abilityTip(name === 'big' ? BIG : name as AbilityId), el); };
  controls.onHoldEnd = hideTip;
  controls.enemyAt = (x, y) => view.enemyAt(x, y);
  controls.npcAt = (x, y) => {
    if (paused || state.phase !== 'fight') return false;
    // A body with quest items in it (sparkling): looted, with every such body near, if you're by one.
    if (view.corpseAt(x, y)) { if (canLoot(state)) pendingLoot = true; else showErr('You are too far away!'); return true; }
    // A treasure chest: opened, if you're by it.
    if (view.chestAt(x, y)) { if (chestNear(state)) pendingLoot = true; else showErr('You are too far away!'); return true; }
    // A quest's thing in the world (a crate, a herb, their tent): picked up or used, if you're by it.
    const node = view.nodeAt(x, y);
    if (node !== null) { if (nodeNear(state)?.id === node) pendingLoot = true; else showErr('You are too far away!'); return true; }
    // Someone out in the zone by a landmark: their quest, or the errand you brought them.
    const out = view.contactAt(x, y);
    if (out !== null && state.givers[out]) {
      const at = giverAt(state, out), p = state.player.pos;
      if (Math.hypot(at.x - p.x, at.z - p.z) > HEARTH.talk) showErr('You are too far away!');
      else if (state.givers[out].status !== 'turned') openQuest(out, true);
      return true;
    }
    const spot = view.giverAt(x, y), k = state.givers.findIndex((g, j) => giverHere(state, j) && !awayAt(g) && (g.at ?? j) === spot && g.status !== 'turned');
    if (spot === 'flight') {
      const at = zone(state.worldSeed).flight.at, p = state.player.pos;
      if (Math.hypot(at.x - p.x, at.z - p.z) > HEARTH.talk) showErr('You are too far away!');
      else openFlight();
      return true;
    }
    if (spot === null || k < 0) {
      // A tavern (the city's or a settlement's): its innkeeper, to make it your home.
      const inn = tavern();
      if (spot === null && inn && view.buildingAt(x, y, inn)) {
        if (!innNear(state)) showErr('You are too far away!'); else openInn();
        return true;
      }
      // The barracks (the Knight's) or the archery range (the Archer's), in the city: its talents.
      const t = trainer();
      if (spot === null && t && view.buildingAt(x, y, t)) {
        // (Sent here by Lionsford's Marshal: the quest handed in first, then the trainer's screen.)
        const tq = state.givers.findIndex(g => g.quest === 'trainer' && g.status === 'done');
        if (tq >= 0) { openQuest(tq, true); return true; }
        paused = true; sfx.talk(); inRun = true; trainerScreen(); return true;
      }
      // The blacksmith, in the city: the wardrobe (transmog).
      const sm = smithy();
      if (spot === null && sm && view.buildingAt(x, y, sm)) { paused = true; sfx.talk(); wardrobeScreen(); return true; }
      // The merchant (the city's market, a settlement's market, tavern or smithy): sell what's in your bag.
      const mk = merchant();
      if (spot === null && mk && view.buildingAt(x, y, mk)) { paused = true; sfx.talk(); shopScreen(); return true; }
      return false; // (a giver with nothing more to give)
    }
    const at = giverAt(state, k), p = state.player.pos;
    if (Math.hypot(at.x - p.x, at.z - p.z) > HEARTH.talk) showErr('You are too far away!');
    else openQuest(k, true);
    return true;
  };
  controls.lookAbove = () => (view.cameraMode === 'behind' ? view.overHead().y : -1); // (the top-down view doesn't turn)
  controls.lookAboveAuto = () => (view.cameraMode === 'behind' ? view.underFoot().y + 30 : -1); // (auto-running: over him steers too)
  controls.onLook = d => view.look(d);
  const resize = () => view.resize(innerWidth, innerHeight);
  addEventListener('resize', resize); resize();

  let seed = (Date.now() % 100000) + 1;
  let state = newGame(seed), prev = state;
  let acc = 0, hitstop = 0, slowmo = 0, paused = true;
  /** The last boss slain, and a boss's name with its article ("The Chieftain", "The Lich"). */
  let lastBoss: EnemyType = 'chieftain';
  const bossName = (b: EnemyType) => (ENEMY_NAMES[b].startsWith('The ') ? ENEMY_NAMES[b] : `The ${ENEMY_NAMES[b]}`);
  view.reset(state);
  /** For the ambience: how far the nearest camp fire and church are. */
  let soundSpots: { seed: number; fires: { x: number; z: number }[]; churches: { x: number; z: number }[] } | null = null;
  const nearSounds = () => {
    if (soundSpots?.seed !== state.worldSeed) {
      const z = zone(state.worldSeed);
      soundSpots = { seed: state.worldSeed, fires: z.camps.filter(campFire).map(c => ({ x: c.x, z: c.z })),
        churches: [...z.townCells.values()].flat().filter(q => q.kind.startsWith('t_church')).map(q => ({ x: q.x, z: q.z })) };
    }
    const p = state.player.pos, d = (q: { x: number; z: number }) => Math.hypot(q.x - p.x, q.z - p.z);
    let fire = Infinity, church = Infinity;
    for (const f of soundSpots.fires) fire = Math.min(fire, d(f));
    for (const c of soundSpots.churches) church = Math.min(church, d(c));
    return { fire, church };
  };
  if (location.hash.includes('autotest')) { window.__game = () => state; (window as unknown as { __view: unknown; __THREE: unknown }).__view = view; (window as unknown as { __THREE: unknown }).__THREE = THREE; window.__set = fn => { fn(state); prev = state; }; window.__tp = (x, z) => { state.player.pos = { x, z }; prev = state; view.reset(state); }; window.__zone = () => zone(state.worldSeed); (window as unknown as { __gfx: unknown }).__gfx = { U, applyLook, LOOKS, STANDOUT, applyStandout }; (window as unknown as { __fly: unknown }).__fly = (k: ZoneKind) => { state.player.pos = { ...zone(state.worldSeed).flight.at }; if (k !== 'town' && !knowsPath(state, k)) (state.recent.paths ??= []).push(k as never); if (!zoneOpen(state, k)) { state.level = Math.max(state.level, ZONE_LEVEL[k as keyof typeof ZONE_LEVEL]); (state.recent.been ??= []).push(k as never); } /* (a zone not open yet: up to its level, and counted as been in) */ prev = state; pendingFly = k; skipFlight = !location.hash.includes('fly'); }; /* (#autotest: straight there, as before the gryphon flew in real time; #autotest-fly to ride it) */ (window as unknown as { __h: unknown }).__h = heightAt; (window as unknown as { __props: unknown }).__props = (cx: number, cz: number) => cellProps(state.worldSeed, cx, cz);
    // A green dropping 6 m ahead of the warrior, to see its flight.
    window.__doll = (k: string) => { dollKey = k as ModelKey; characterScreen(); };
    (window as unknown as { __char: unknown }).__char = () => characterScreen(); // (the home screen has no Character button now)
    (window as unknown as { __bags: unknown }).__bags = () => bagScreen();
    (window as unknown as { __profile: unknown }).__profile = () => profile; // (to fill the bag, buy bags, for checks)
    (window as unknown as { __inn: unknown }).__inn = () => openInn(); // (the innkeeper's card, without walking to the tavern)
    (window as unknown as { __shop: unknown }).__shop = () => shopScreen(); // (the merchant's screen, without walking to the market)
    (window as unknown as { __trainer: unknown }).__trainer = () => { inRun = true; trainerScreen(); }; // (the class trainer's, likewise)
    window.__drop = () => { const p = state.player.pos, to = { x: p.x + 2, z: p.z - 3 }; state.loot.push({ id: 990, pos: to, item: { id: 990, kind: 'feet', name: 'Recruit\'s Sabatons of the Wolf', level: 3, armour: 4, suffixes: ['of the Wolf'], stats: { agi: 1, spi: 1 } } }); prev = state; view.launch(990, p.x - 2, p.z - 7, to.x, to.z); }; }

  /** A line in the loot feed above the bag (#lootfeed): the last few kept, each fading by itself. */
  const feed = (html: string) => {
    const box = $('lootfeed'), el = document.createElement('div');
    el.innerHTML = html; box.appendChild(el);
    el.addEventListener('animationend', () => el.remove());
    while (box.children.length > 4) box.firstElementChild!.remove();
  };
  const showBanner = (text: string, sub = '') => {
    banner.innerHTML = `<span class="t">${text}</span>${sub ? `<small>${sub}</small>` : ''}`;
    banner.classList.toggle('levelup', !!sub);
    banner.classList.remove('show'); void banner.offsetWidth; banner.classList.add('show');
  };

  /** A red line at the top, as WoW's errors ("You are too far away!"), fading after a moment. */
  const showErr = (text: string) => { errEl.textContent = text; errEl.classList.remove('show'); void errEl.offsetWidth; errEl.classList.add('show'); };

  // Quests: three givers in town, each with a quest on offer (!); taken ones are listed on the right (a grey ? over the
  // giver till done, then a gold ? to hand it in). Tap a giver to see theirs: Accept, or Complete Quest.
  /** What a quest asks, and how far along it is. */
  const askLine = (q: QuestDef, g?: Giver) => q.id === 'trainer' ? `Visit your trainer at the ${CLASS_UI[profile.cls].trainer.name} in ${CITY_NAME}` : q.kind === 'collect' || q.kind === 'gather' ? `Collect ${q.need} ${q.items.toLowerCase()}` : q.kind === 'slay' ? `Slay ${q.need} ${q.items.split(' ')[0].toLowerCase()}`
    : q.kind === 'use' ? `${(q.ask ?? q.name).replace('{n}', String(q.need))}${q.tool ? ` with the ${q.tool.toLowerCase()}` : ''}`
    : q.kind === 'deliver' ? `Take the ${q.item.toLowerCase()} to ${deliverTo(g)}` : q.kind === 'explore' ? `Scout ${scoutOf(q)}` : q.outlaw ? `Bring ${q.item}` : `Defeat ${q.items.replace(/^The /, 'the ')}`;
  /** The landmark an Explore quest sends you to (once taken: its spot is by it), or "the place marked on your map". */
  const scoutOf = (q: QuestDef) => {
    const n = state.nodes?.seed === state.worldSeed ? state.nodes.list.find(o => o.quest === q.id) : undefined, z = n && zone(state.worldSeed);
    const m = z?.marks?.reduce((a, b) => Math.hypot(b.x - n!.pos.x, b.z - n!.pos.z) < Math.hypot(a.x - n!.pos.x, a.z - n!.pos.z) ? b : a);
    return m ? MARK_NAMES[m.kind].replace(/^The /, 'the ') : 'the place marked on your map';
  };
  /** Who a giver is (as they stand now: one of their settlement's three, or someone out at a landmark). */
  const personOf = (g: Giver, k: number): Person => { const m = awayAt(g); return g.where === 'town' ? WARDEN : m ? contactOf(g.where, m) : giverOf(g.where as WildKind, g.at ?? k); };
  /** The zone a quest is about: its giver's (the city gate warden's letter: the zone it's for, the quests'). */
  const aboutZone = (g?: Giver): ZoneKind => !g ? state.questZone : g.quest === 'trainer' ? 'town' : g.where === 'town' ? state.questZone : g.where; // (the trainer's visit: the city)
  /** Where an errand goes: whoever's at its landmark (once taken), or "someone out in the zone" (on offer). */
  const deliverTo = (g?: Giver) => g?.where === 'town' ? `${SETTLEMENT_NAME[state.questZone as WildKind] ?? 'the settlement'} in ${BIOME_LABEL[state.questZone].replace(/^The /, 'the ')}` : g?.dest ? `${contactOf(g.where, g.dest).name} at ${MARK_NAMES[g.dest].replace(/^The /, 'the ')}` : `someone out in ${BIOME_LABEL[g?.where ?? state.questZone].replace(/^The /, 'the ')}`;
  /** What a quest's giver says (offering it, waiting on it, or taking it back done). */
  const storyOf = (g: Giver) => {
    const q = questDef(state, g.quest), w = aboutZone(g) as WildKind;
    return questStory(q, { name: nameOf(profile), cls: CLASS_NAMES[profile.cls] ?? 'adventurer', zone: BIOME_LABEL[w], settlement: SETTLEMENT_NAME[w] ?? 'the settlement',
      to: g.dest ? contactOf(g.where, g.dest).name : 'our scout', mark: g.dest ? MARK_NAMES[g.dest].replace(/^The /, 'the ') : 'the landmark' }, g.step ?? 1);
  };
  // (The count is its own span, so the quest log can make it pop as it ticks up.)
  const goalLine = (q: QuestDef, have: number, g?: Giver) => q.id === 'trainer' ? `Tap the ${CLASS_UI[profile.cls].trainer.name} in ${CITY_NAME}` : q.kind === 'deliver' ? `Deliver to ${g?.dest ? contactOf(g.where, g.dest).name : 'them'}` : q.kind === 'boss' ? `${q.item} slain: <i class="n">${have}</i>/1` : `${q.items}: <i class="n">${Math.min(have, q.need)}</i>/${q.need}`;
  /** Inputs from the HUD, handed to the next tick: a giver spoken to, the Hearthstone used, a zone to fly to. */
  let pendingTalk: number | null = null, pendingAbandon: number | null = null, pendingHearth = false, pendingFly: ZoneKind | null = null, pendingTame: PetFamily | null = null, pendingRelease = false, pendingRevive = false, pendingLoot = false, pendingHome = false;
  const whereLine = (k: ZoneKind) => k === 'town' ? CITY_NAME : BIOME_LABEL[k];
  /** Who gave you a quest you have on (in the log: the one you took it from, though an errand's out with someone else now). */
  const giverName = (g: Giver, k: number) => g.status === 'done' && g.dest ? giverOf(g.where as WildKind, g.at ?? k).name : personOf(g, k).name;
  /** A zone's painted icon on the flight master's list (public/zones, scripts/blender/zone_icons.py; Steve 2026-12-16:
   *  to know them at a glance); the city's, the Alliance's lion. */
  const zoneIcon = (k: ZoneKind) => k === 'town' ? `<i class="zi city">${gameIcon('faction_alliance')}</i>` : `<i class="zi"><img src="${asset(`zones/${k}.webp`)}" alt=""></i>`; // (each zone goes by its WoW namesake)
  /** The flight master's list: your town, and every zone out in the wild (laid out afresh each time you fly there, so
   *  only the town has a name here), those your quests need marked with the quest sword. */
  const openFlight = () => {
    // (Where the quests are, marked and first; the city too, with talent points to spend there.)
    const need = new Set<ZoneKind>([state.questZone, ...state.givers.filter(g => g.status === 'taken' || g.status === 'done').map(g => g.where)]);
    if (freePoints() > 0) need.add('town');
    const yours = (k: ZoneKind) => state.givers.filter(g => g.where === k && (g.status === 'taken' || g.status === 'done')).length;
    const rank = (k: ZoneKind) => (k === state.questZone ? 2 : need.has(k) ? 1 : 0); // (the quests' zone on top, a row to itself)
    paused = true;
    questCard.innerHTML = `<div class="card flight"><button class="x" aria-label="Close">×</button><p class="kind">Flight master</p><h2>Where to?</h2>`
      // (One to a row, full width; those a taken quest needs, or the city with one to hand in, first and edged gold.)
      + '<div class="zones">' + [...flights(state)].sort((a, b) => rank(b) - rank(a) || (ZONE_LEVEL[a as keyof typeof ZONE_LEVEL] ?? 0) - (ZONE_LEVEL[b as keyof typeof ZONE_LEVEL] ?? 0)).map(k => `<button class="zone${need.has(k) ? ' need' : ''}${k === state.questZone ? ' quest' : ''}${zoneLock(state, k) ? ' low' : ''}" data-zone="${k}">${zoneIcon(k)}<span class="zt"><b>${BIOME_LABEL[k]}</b>${zoneLock(state, k) ? `<span class="unlock">Quests from level ${zoneLock(state, k)!.level}</span>` : need.has(k) ? `<span>${k === 'town' ? 'Talents' : [k === state.questZone ? `Bonus: ${QUEST.bonus}× quest XP` : '', yours(k) ? `${yours(k)} of your quests` : ''].filter(Boolean).join(' · ')}</span>` : k === 'town' ? `<span>${townOf(state).name}</span>` : ''}</span></button>`).join('')
      // (The quests' zone, its flight master not found yet: walk there, Steve 2026-12-17.)
      + (state.questZone !== hereKind(state) && !flights(state).includes(state.questZone) ? (() => { const hop = nextZone(hereKind(state), state.questZone); return `<div class="zone quest unfound">${zoneIcon(state.questZone)}<span class="zt"><b>${BIOME_LABEL[state.questZone]}</b><span>Flight path not found: walk there${hop && hop !== state.questZone ? `, by way of ${hop === 'town' ? townOf(state).name : BIOME_LABEL[hop]}` : ''}</span></span></div>`; })() : '')
      + '</div></div>'; // (no "New town": the city is one, hand-built, Steve 2026-12-16)
    questCard.hidden = false; cardAt = performance.now();
    questCard.querySelector('.x')!.addEventListener('click', closeQuest);
    questCard.querySelector('.decline')?.addEventListener('click', () => { sfx.pick(); closeQuest(); });
    for (const b of questCard.querySelectorAll<HTMLElement>('[data-zone]')) b.addEventListener('click', () => { pendingFly = b.dataset.zone as ZoneKind; sfx.fly(); closeQuest(); });
    sfx.talk();
  };
  // The tap that opens a card ends on its pointerup, and the browser's click comes just after, onto whatever button the
  // card has put under the finger (a zone on the flight master's list, flying you off unasked): swallow clicks for a moment.
  let cardAt = 0;
  questCard.addEventListener('click', e => { if (performance.now() - cardAt < 450) { e.stopPropagation(); e.preventDefault(); } }, true);
  let questArt: BuildingPortrait | null = null;
  const closeQuest = () => { questCard.hidden = true; questArt?.dispose(); questArt = null; paused = false; last = performance.now(); };
  /** A quest's card: what it asks (and how far along, if taken) and its rewards, a choice of items shown from the start
   *  under "Reward options:", none picked (tap one to see it); handing it in, "Choose your reward:", tap the one you
   *  want first, WoW-style; by its giver, Accept or Complete Quest. */
  let pendingPick = 0;
  const openQuest = (k: number, byGiver: boolean) => {
    const g = state.givers[k], q = questDef(state, g.quest), rewards = g.rewards ?? [];
    const act = byGiver && g.status === 'offer' ? 'Accept' : byGiver && g.status === 'done' ? 'Complete Quest' : '';
    const choose = act === 'Complete Quest' && rewards.length > 1;
    let picked = choose ? -1 : 0;
    paused = true;
    // Handing it in looks unlike taking it (Steve 2026-12-18), as WoW's reward panel does its detail panel: "Quest
    // Complete" on a gold band, no objectives, the giver's thanks, then the rewards big and glowing to be picked.
    const turnin = act === 'Complete Quest';
    const label = rewards.length > 1 ? (turnin ? 'Choose your reward:' : 'Reward options:') : 'You will receive:';
    const tiles = rewards.map((it, j) => { const c = compare(profile, it); return `<button class="rw" data-rw="${j}" aria-label="${esc(it.name)}">${itemIcon(it, turnin ? 58 : g.status === 'offer' ? 40 : 48)}${c === 'same' ? '' : `<i class="${c}">${c === 'up' ? '▲' : c === 'no' ? '✕' : '▼'}</i>`}</button>`; }).join('');
    // (WoW's: who's speaking, what they say (offering it, waiting on it, or taking it back), then its objectives.)
    const who = personOf(g, k), said = storyOf(g), words = byGiver && g.status === 'done' ? said.done : byGiver && g.status === 'taken' ? said.wait || said.tell : said.tell;
    const errandDone = q.kind === 'deliver' && g.status === 'done';
    const kind = turnin ? '<p class="kind band">✔ Quest Complete</p>' : `<p class="kind">${g.status === 'offer' ? 'New Quest' : g.status === 'done' && !errandDone ? 'Quest complete' : 'Quest'}${(g.step ?? 1) > 1 ? ` · part ${g.step}` : ''}</p>`;
    questCard.innerHTML = `<div class="card quest ${turnin ? `turnin${choose ? '' : ' picked'}` : g.status === 'offer' ? 'offer' : 'log'}"><button class="x" aria-label="Close">×</button>${kind}<h2>${q.name}</h2>${q.outlaw && !turnin ? `<div class="wanted"><b>Wanted</b><span>${esc(q.outlaw.name)}</span></div>` : ''}`
      + `<p class="who">${esc(byGiver || g.status === 'offer' ? who.name : giverName(g, k))}</p><p class="story">${esc(words)}</p>${q.id === 'trainer' ? '<canvas class="hall"></canvas>' : ''}`
      + (turnin ? '' : `<h3>Quest Objectives</h3><p class="ask">${askLine(q, g)}</p><p class="where">${whereLine(aboutZone(g))}</p>${g.status !== 'offer' && !errandDone ? `<p class="prog${g.status === 'done' ? ' done' : ''}">${goalLine(q, g.have, g)}</p>` : ''}`)
      + `<h3>Rewards</h3>`
      + (rewards.length ? `<p class="rwlabel">${label}</p><div class="rewards">${tiles}</div><div class="rwinfo">${choose ? '<p class="hint">Tap the reward you want</p>' : ''}</div>` : '')
      + `<p class="reward">${rewards.length ? 'You will also receive' : 'You will receive'}: <b>${giverXp(state, g)} XP</b>${rewards.length || g.quest === 'letter' ? '' : ' and an item'}${g.where === state.questZone ? ` <span class="bonus">(${QUEST.bonus}× bonus zone)</span>` : ''}</p>`
      + (act === 'Accept' ? `<div class="acts"><button class="ok">Accept</button><button class="decline">Decline</button></div>` : `<button class="ok"${choose ? ' disabled' : ''}>${act || 'OK'}</button>`)
      + (!byGiver && (g.status === 'taken' || g.status === 'done') ? '<button class="abandon">Abandon Quest</button>' : '') + '</div>';
    questCard.hidden = false; cardAt = performance.now();
    // (The visit to your trainer: their building drawn, so you know it when you see it.)
    questArt?.dispose(); questArt = null;
    const tb = q.id === 'trainer' ? townOf(state).pieces.find(p => p.kind.startsWith(CLASS_UI[profile.cls].trainer.piece)) : undefined;
    if (tb) questArt = new BuildingPortrait(questCard.querySelector<HTMLCanvasElement>('canvas.hall')!, tb);
    const ok = questCard.querySelector<HTMLButtonElement>('.ok')!, info = questCard.querySelector('.rwinfo');
    // Tap a reward to see it (again to close it, unless it's the one you're choosing).
    let open = -1;
    const show = (j: number) => { open = j; questCard.querySelectorAll('.rw').forEach((b, i) => b.classList.toggle('sel', i === j)); if (info) info.innerHTML = j < 0 ? (choose ? '<p class="hint">Tap the reward you want</p>' : '') : itemCard(rewards[j]) + versus(rewards[j]); };
    for (const b of questCard.querySelectorAll<HTMLElement>('[data-rw]')) b.addEventListener('click', () => { const j = Number(b.dataset.rw); sfx.pick(); if (choose) { show(j); picked = j; ok.disabled = false; questCard.querySelector('.card')?.classList.add('picked'); } else show(open === j ? -1 : j); });
    questCard.querySelector('.x')!.addEventListener('click', closeQuest);
    ok.addEventListener('click', () => { if (act) { pendingTalk = k; pendingPick = Math.max(0, picked); } else sfx.pick(); closeQuest(); });
    // Abandon Quest (from the log, WoW's): asked once more, then given up; its giver offers it again.
    const ab = questCard.querySelector<HTMLButtonElement>('.abandon');
    ab?.addEventListener('click', () => {
      if (!ab.classList.contains('sure')) { ab.classList.add('sure'); ab.textContent = `Abandon "${q.name}"? Tap again`; sfx.pick(); return; }
      pendingAbandon = k; sfx.pick(); closeQuest();
    });
    sfx.talk();
  };
  /** The quest log, right side: each taken quest's name and how it's going (redrawn only when that changes). */
  // A count going up (a goblin slain, an ear picked up) pops (Steve): the old number swells bright, turns to the new one
  // at its biggest and shrinks back; the last one shows its full count popping before the line reads Complete.
  const QUEST_TICK_MS = 1000; // (how long a count's pop lasts)
  const QUEST_GAP = 14; // px kept between the quest list and the buttons under it
  let questsKey = '';
  const questHad = new Map<string, number>(), countUntil = new Map<string, number>();
  const drawQuests = () => {
    const list = state.givers.map((g, k) => ({ g, k })).filter(x => x.g.status === 'taken' || x.g.status === 'done');
    const now = performance.now();
    const counting = (id: string) => (countUntil.get(id) ?? 0) > now;
    const key = list.map(x => `${x.k}:${x.g.quest}:${x.g.have}:${x.g.status}:${counting(`${x.k}:${x.g.quest}`)}`).join('|') + `|${state.crumb ?? ''}`;
    if (key === questsKey) return;
    questsKey = key;
    const ticks: [HTMLElement, number][] = [];
    // (The quests moved: a breadcrumb to the zone they're in, paid on getting there.)
    const shown = list.length + (state.crumb ? 1 : 0);
    qHead.hidden = !shown;
    qHead.textContent = `Quests (${shown})`;
    // Grouped by zone, each under its name with its own −/+, each quest's level after its name; lowest zone first, then
    // lowest quest (Steve 2026-12-19).
    const lvl = (k: ZoneKind) => ` <em>(${questLevelIn(state, k)})</em>`;
    const lines = new Map<ZoneKind, [number, string][]>();
    const put = (k: ZoneKind, html: string) => { if (!lines.has(k)) lines.set(k, []); lines.get(k)!.push([questLevelIn(state, k), html]); };
    if (state.crumb) put(state.crumb, `<button class="q crumb"><b>A letter for ${SETTLEMENT_NAME[state.crumb as WildKind] ?? BIOME_LABEL[state.crumb]}${lvl(state.crumb)}</b><span>Walk or fly there · +${questXpOf(state, QUEST.xp * CHAIN.crumb, false)} XP</span></button>`);
    for (const { g, k } of list) {
      const q = questDef(state, g.quest), id = `${k}:${g.quest}`, had = questHad.get(id);
      const up = had !== undefined && g.have > had && q.kind !== 'boss';
      if (up && g.status === 'done') countUntil.set(id, now + QUEST_TICK_MS + 500);
      put(g.where, `<button class="q${g.status === 'done' ? ' done' : ''}" data-giver="${k}"${up ? ` data-tick="${Math.min(had, q.need)}"` : ''}><b>${q.name}${lvl(g.where)}</b><span>${q.kind === 'deliver' && g.status === 'done' ? goalLine(q, g.have, g) : g.status === 'done' && !counting(id) ? 'Complete' : goalLine(q, g.have, g)}</span></button>`);
    }
    const zl = (k: ZoneKind) => ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] ?? 0;
    qList.innerHTML = [...lines].sort(([a], [b]) => zl(a) - zl(b)).map(([z, l]) => `<div class="qzone${qFolds.has(z) ? ' folded' : ''}" data-zone="${z}"><button class="zhead" data-fold="${z}"><b>${whereLine(z)}</b><i>${qFolds.has(z) ? '+' : '−'}</i></button><div class="zq">${l.sort((a, b) => a[0] - b[0]).map(x => x[1]).join('')}</div></div>`).join('');
    questHad.clear();
    for (const { g, k } of list) questHad.set(`${k}:${g.quest}`, g.have);
    qFade();
    for (const b of qList.querySelectorAll<HTMLElement>('[data-tick]')) {
      const n = b.querySelector<HTMLElement>('.n');
      if (!n) continue;
      ticks.push([n, Number(n.textContent)]);
      n.textContent = b.dataset.tick!; n.style.animationDuration = `${QUEST_TICK_MS}ms`; n.classList.add('tick'); // (the old number first, swelling…)
    }
    if (ticks.length) setTimeout(() => { for (const [n, v] of ticks) n.textContent = String(v); }, QUEST_TICK_MS * 0.2); // (…turning at its biggest)
  };
  // Each zone's name hides its quests (−) to see more of the world, and brings them back (+); kept on this device. Too
  // many to fit: the list scrolls, its cut edges fading out.
  const qHead = $('qhead'), qList = $('qlist');
  const qFolds = new Set<ZoneKind>((() => { try { const v = JSON.parse(localStorage.getItem('warrior-quests-folded') ?? '[]'); return Array.isArray(v) ? v : []; } catch { return []; } })());
  qList.addEventListener('click', e => {
    const h = (e.target as HTMLElement).closest<HTMLElement>('[data-fold]');
    if (!h) return;
    const z = h.dataset.fold as ZoneKind, on = !qFolds.has(z);
    if (on) qFolds.add(z); else qFolds.delete(z);
    localStorage.setItem('warrior-quests-folded', JSON.stringify([...qFolds]));
    h.parentElement!.classList.toggle('folded', on); h.querySelector('i')!.textContent = on ? '+' : '−';
    qFade();
  });
  const qFade = () => {
    const more = qList.scrollHeight - qList.clientHeight > 2;
    qList.classList.toggle('up', more && qList.scrollTop > 2);
    qList.classList.toggle('down', more && qList.scrollTop < qList.scrollHeight - qList.clientHeight - 2);
  };
  qList.addEventListener('scroll', qFade, { passive: true });
  // As tall as there's room for: down to just above the highest button under it (more abilities learnt, it shrinks back).
  const qFit = () => {
    const box = qList.getBoundingClientRect();
    let floor = innerHeight;
    for (const b of document.querySelectorAll<HTMLElement>('#buttons .btn, #loot')) {
      if (!b.offsetParent) continue;
      const r = b.getBoundingClientRect();
      if (r.width && r.right > box.left && r.left < box.right && r.top > box.top) floor = Math.min(floor, r.top);
    }
    const h = `${Math.max(60, Math.floor(floor - box.top - QUEST_GAP))}px`;
    if (qList.style.maxHeight !== h) { qList.style.maxHeight = h; qFade(); }
  };
  addEventListener('resize', () => { qFit(); qFade(); });
  setInterval(qFit, 500); // (abilities come and go with levels, styles and forms)
  questsEl.addEventListener('click', e => { const b = (e.target as HTMLElement).closest<HTMLElement>('[data-giver]'); if (b && !paused && state.phase === 'fight') openQuest(Number(b.dataset.giver), false); });
  hearthBtn.innerHTML = HEARTH_ICON;
  // Auto-run: tap on, tap off (lit while on); pushing to move, the Hearthstone or a menu turns it off.
  // (its icon is his own boots, and Use's his own gloves: drawn from what he wears, by refreshFace below)
  const autoRunCv = document.createElement('canvas'), useCv = document.createElement('canvas'); useCv.className = 'gearcv'; autoRunCv.className = 'gearcv';
  autoRunBtn.append(autoRunCv);
  if (location.hash.includes('autotest')) (window as unknown as { __gearCv: unknown }).__gearCv = { feet: autoRunCv, hands: useCv }; // (for checks)
  let autoRunSeed = state.worldSeed;
  controls.onAutoRun = on => { autoRunBtn.classList.toggle('on', on); autoRunBtn.setAttribute('aria-pressed', String(on)); };
  autoRunBtn.addEventListener('pointerdown', e => e.preventDefault());
  holdTip(autoRunBtn, () => `<div class="head"><div class="ic bagic"><img src="${autoRunCv.toDataURL()}" alt=""></div><div><h3>Auto-run</h3><small>${controls.autoRun ? 'On' : 'Off'}</small></div></div>`
    + '<p class="what">Run on by yourself the way the camera faces. Swipe over your character to steer; tap again, or move yourself, to stop.</p>',
    () => { unlockAudio(); if (!paused && state.phase !== 'dead') controls.setAutoRun(!controls.autoRun); });
  /** The bag's picture on the bag button and Loot, kept to the biggest bag bought. */
  let bagShown = -1;
  const showBag = () => {
    const t = profile.bags ?? 0;
    if (t !== bagShown) { bagShown = t; bagBtn.querySelector('i')!.innerHTML = bagImg(t); if (lootBtn.dataset.use !== 'true') lootBtn.innerHTML = bagImg(t); }
    const free = bagSize(profile) - profile.bag.length, f = bagBtn.querySelector('b')!, n = `${profile.bag.length}/${bagSize(profile)}`; // (what's in it out of what it holds: Steve 2026-12-18)
    if (f.textContent !== n) f.textContent = n;
    bagBtn.classList.toggle('full', free <= 0); bagBtn.classList.toggle('low', free > 0 && free <= BAG.low);
  };
  bagBtn.innerHTML = '<i></i><b></b>';
  procs.append(lootBtn); // (in the pop-ups' row, after Overpower and Execute: all three in a row when they're up)
  lootBtn.addEventListener('click', () => { if (!paused && state.phase === 'fight') pendingLoot = true; });
  deathBox.addEventListener('click', e => { if (!(e.target as HTMLElement).closest('button') || paused) return; if (state.phase === 'dead') pendingRelease = true; else if (canRevive(state)) pendingRevive = true; });
  holdTip(hearthBtn, hearthTip, () => { if (!paused && state.phase === 'fight') { pendingHearth = true; controls.setAutoRun(false); } });

  const pauseBtn = $('pause'), statsBtn = $('statsbtn');
  // Stats: a bar-chart button in the top right of the home screen.
  // Settings: the gear top right of the home screen (and the pause menu), holding Stats and Credits.
  statsBtn.innerHTML = SETTINGS_ICON; statsBtn.setAttribute('aria-label', 'Settings');
  statsBtn.addEventListener('click', () => settingsScreen());
  let runTime = 0;
  const profile = loadProfile();
  /** Talent points to spend. */
  const freePoints = () => pointsAt(profile.level) - spent(profile.talents);
  /** Show a screen in the overlay; `page` screens scroll from the top (Character, Talents). */
  /** Mute or unmute, swapping just the button's icon. */
  const toggleMute = () => {
    setMuted(!isMuted());
    for (const id of ['mute', 'gmute']) { const b = document.getElementById(id); if (b) { b.innerHTML = SPEAKER(isMuted()); b.setAttribute('aria-label', isMuted() ? 'Unmute' : 'Mute'); } }
  };
  // (The one in a run, beside pause.)
  { const g = $('gmute'); g.innerHTML = SPEAKER(isMuted()); g.setAttribute('aria-label', isMuted() ? 'Unmute' : 'Mute'); g.addEventListener('click', toggleMute); }
  /** The pet a character has out, shown at their side on the character select (as the engine's petOut and familyOf):
   *  the Hunter's tamed beast once she can have it out, the Warlock's demon (his Imp till he's summoned another he's old enough for). */
  const petShown = (p: Profile): PetFamily | null => {
    const f = p.pet && PET_FAMILIES[p.pet] ? p.pet : null;
    if (p.cls === 'archer') return f && !PET_FAMILIES[f].demon && p.level >= ABILITIES.pet.level ? f : null;
    if (p.cls === 'warlock') return p.level < ABILITIES.demon.level ? null : f && PET_FAMILIES[f].demon && p.level >= demonLevel(f) ? f : 'imp';
    return null;
  };
  let stage: CharStage | null = null; // the character select's dais, while the home screen is up
  let portrait: Portrait | null = null; // the paper doll's 3D knight, while the Character screen is up
  /** `refresh`: the same screen updated (a talent picked, an item equipped): no entrance animation, and it stays
   *  scrolled where it was. */
  const show = (html: string, page = false, refresh = false) => {
    portrait?.dispose(); portrait = null; stage?.dispose(); stage = null;
    const scroll = overlay.scrollTop, listScroll = overlay.querySelector(':scope > .scroll')?.scrollTop ?? 0;
    overlay.innerHTML = html; overlay.classList.add('on'); overlay.classList.toggle('page', page);
    // (a title held at the top with the options scrolling under it: a screen whose options are in a .scroll)
    const list = overlay.querySelector<HTMLElement>(':scope > .scroll'); overlay.classList.toggle('sheet', !!list);
    overlay.scrollTop = refresh ? scroll : 0;
    if (list && refresh) list.scrollTop = listScroll;
    overlay.classList.remove('enter');
    if (!refresh) { void overlay.offsetWidth; overlay.classList.add('enter'); } // ease in
  };
  // The run in progress is kept in the browser (and with it on GitHub) so you carry on where you left off.
  let live = false; // a run is under way
  // Another copy of the game open on this phone (an old tab, or the app from before the move to /farstead/, /laststand/ and then /questfall/: they share
  // this browser's saves) that changed character: this one is stale, so it reloads rather than writing its old run or
  // level over the other character's (an Archer once came back level 17 with the Knight's run that way).
  const stale = () => { if (isStale()) { location.reload(); return true; } return false; };
  window.addEventListener('storage', e => { if (e.key === 'warrior-roster') stale(); });
  const keepRun = () => { if (live && !stale()) saveRun({ state, runTime, runLost, where: placeNow() }); };
  /** Where he is, for the character select: his city by name (learnt for the profile, for when there's no run to go back
   *  to), or the zone out in the wild. */
  const placeNow = () => {
    const k = zoneKind(state.worldSeed);
    if (k !== 'town') return BIOME_LABEL[k];
    const n = townOf(state).name;
    if (profile.city !== n) { profile.city = n; saveProfile(profile); }
    return n;
  };
  // If the phone takes the graphics away (WebGL context lost: low memory, or the app left in the background), the scene
  // goes black. Keep the run, and reload once the graphics come back, carrying on where you were.
  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); keepRun(); });
  canvas.addEventListener('webglcontextrestored', () => { keepRun(); location.reload(); });
  /** A run saved by an older version (an update changed the engine's State since): the zone it was in laid out as the
   *  game lays it out now, with the character's place, health, resource and quests carried onto it (`carryOver`), so
   *  coming back after an update is still straight back where you were. */
  const fitRun = (r: RunSave | null): RunSave | null => {
    if (!r || !staleRun(r)) return r;
    try {
      const k = zoneKind(r.state.worldSeed), sd = typeof r.state.seed === 'number' ? r.state.seed : (Math.floor(Math.random() * 1e9) % 1000000) + 1;
      const fresh = newGame(sd, zoneSeed(townSeedOf(), k), buildOf(profile));
      return { ...r, v: RUN_VERSION, state: carryOver(fresh, r.state), runTime: r.runTime || 0, runLost: r.runLost || 0 };
    } catch { return null; } // (nothing to carry: a new run from the town)
  };
  /** Carry on a saved run: just as it was, paused, with the character's talents and gear as they are now (they may have
   *  changed on another device). */
  const resumeRun = (r: RunSave) => {
    statsBtn.classList.add('hidden');
    live = true; runLost = r.runLost; runTime = r.runTime;
    state = r.state; seed = state.seed; knownBefore = null; // (what he knows on coming back isn't new)
    state.talents = { ...profile.talents }; state.rageAbility = profile.rageAbility ?? state.rageAbility;
    state.cls = profile.cls; state.trained = [...(profile.trained ?? [])]; state.ranks = { ...profile.ranks }; state.rides = !!profile.rides; state.player.shotT ??= 0; state.difficulty = profile.difficulty ?? state.difficulty; // (changed in Settings on the home screen, after Change character)
    state.kit = kitOf(profile.worn, profile.cls, profile.level); if (!stylesOf(state.kit, state.level).includes(state.style)) state.style = 'shield';
    state.gear = gearFxOf(state.kit, state.style); state.fx = addFx(talentFx(state.talents, profile.cls), state.gear);
    const max = mods(state).maxHp; state.player.maxHp = max; state.player.hp = Math.min(max, state.player.hp);
    prev = state; view.reset(state); view.dress(shownWorn(profile), state.style);
    document.body.classList.remove('menu'); pauseBtn.classList.remove('hidden');
    // Straight back in (as WoW's logging back in), unless something's fighting him: then the pause menu, to choose when.
    if (fighting()) { paused = true; pauseMenu(); } else { paused = false; overlay.classList.remove('on', 'page'); } // (the loading card goes; the frame clock starts below, after this runs at load)
  };
  /** Whether anything's fighting him (not just standing about at its camp, or walking home). */
  const fighting = () => state.enemies.some(e => !['lying', 'spawn', 'idle', 'home', 'dead'].includes(e.state));
  /** Paused by going to the background (not by him): back in, it carries on by itself if he's safe. */
  let autoPaused = false;
  /** A newer version deployed while he's in a run: it's loaded at the home screen, never mid-run. */
  let updateReady = false;
  /** The character's town: its seed, made the first time (and by "Go to new town"). */
  const newTownSeed = () => (Math.floor(Math.random() * 1e9) % 1000000) + 1;
  const townSeedOf = () => { if (!profile.townSeed) { profile.townSeed = newTownSeed(); saveProfile(profile); } return profile.townSeed; };
  /** Start Run: a loading card first (the town takes a moment to lay out), painted before the work begins. */
  let starting = false;
  const startRun = () => {
    if (starting) return;
    starting = true; unlockAudio(); atHome(false);
    // (Then the town's laid out and its scenery and folk load; its name comes once you're there.)
    show(loadingScreen());
    requestAnimationFrame(() => setTimeout(() => {
      seed = (Math.floor(Math.random() * 1e9) % 1000000) + 1;
      zone(zoneSeed(townSeedOf(), 'town')); // (lays the town out)
      requestAnimationFrame(() => setTimeout(() => { void beginRun().finally(() => { starting = false; }); }, 0));
    }, 0));
  };
  const beginRun = async () => {
    live = true;
    statsBtn.classList.add('hidden');
    // Every run sets out from the character's own town (the zones out in the wild are laid out afresh as you fly to them).
    runLost = 0;
    state = newGame(seed, zoneSeed(townSeedOf(), 'town'), { ...buildOf(profile), intro: true }); prev = state; knownBefore = null; view.reset(state); view.dress(shownWorn(profile), state.style); runTime = 0; // (a new character: in Lionsford, at its Marshal's: `intro`)
    paused = true;
    await view.prepare(state); // (the town's scenery and folk, so nothing pops in)
    trackRunStart();
    overlay.classList.remove('on', 'page'); document.body.classList.remove('menu'); pauseBtn.classList.remove('hidden'); paused = false;
    // The town you're setting out from.
    showBanner(placeNow(), hereKind(state) === 'town' ? 'Town' : SETTLEMENT_NAME[hereKind(state) as WildKind] ?? '');
    if (!profile.welcomed && state.level === 1 && !profile.xp) { learnQueue.push(welcomeCard()); if (!learnOpen && !learnSoon) { learnSoon = true; setTimeout(() => { learnSoon = false; showLearned(); }, 1200); } } // (once the town's name has shown)
    cityCards();
  };
  let runLost = 0; // greens left behind this run because the bag was full
  const xpBar = () => profile.level >= MAX_LEVEL ? '' : `<div class="bar lvlbar"><i style="width:${profile.xp / xpToNext(profile.level) * 100}%"></i></div>`;
  /** An item's name in its rarity's colour (green, or blue for the Chieftain's rares). */
  const green = (it: Item) => `<b class="${it.rarity ?? 'green'}">${it.name}</b>`;
  /** The style a character stands in (the one they last fought in, if their weapons still make it). */
  const restStyle = (p: typeof profile): Style => { const k = kitOf(p.worn, p.cls, p.level); return stylesOf(k, p.level).includes(p.style ?? 'shield') ? p.style ?? 'shield' : 'shield'; };
  /** The character picked on the character select (kept for the session; the one in play till another's tapped). */
  const PICK_KEY = 'questfall-pick', ENTER_KEY = 'questfall-enter';
  /** How long Enter world as another character waits for its sound before the page reloads (the roar's peak past). */
  const ENTER_SOUND_MS = 2200;
  const session = (k: string, v?: string | null) => { try { if (v === undefined) return sessionStorage.getItem(k); if (v === null) sessionStorage.removeItem(k); else sessionStorage.setItem(k, v); } catch { /* storage unavailable */ } return null; };
  // Home: the character select, as WoW's. The picked character on a dais (swipe to spin them), their name in their
  // class's colour, level, race and class and where they are; every character in a strip under them (tap to pick, the
  // last card makes a new one) and Enter world at the bottom. Mute top left, Settings top right; the cog by the name
  // renames, changes race or deletes.
  const title = (swap = false) => {
    atHome(true); // (so a reload from here, a new character or a newer version, stays on this screen)
    if (updateReady) { location.reload(); return; } // (a newer version: loaded now, between runs)
    paused = true; questCard.hidden = true;
    pauseBtn.classList.add('hidden');
    saveStats(); // (so the one in play shows their time so far)
    const rows = characters();
    let picked = rows.find(r => r.id === session(PICK_KEY)) ?? rows[0];
    const profileOf = (r: typeof picked) => (r.active ? profile : parseProfile(r.character));
    show(`<div class="charsel">
      <button id="mute" class="corner" aria-label="${isMuted() ? 'Unmute' : 'Mute'}">${SPEAKER(isMuted())}</button>
      <button id="hset" class="corner right" aria-label="Settings">${SETTINGS_ICON}</button>
      <div class="selstage"><canvas id="selcv"></canvas><h1 class="seltitle">Questfall</h1>
        <div class="selwho"><div class="selname"><b class="cname" id="selname"></b><i id="seledit" class="edit" role="button" aria-label="Edit character">${SETTINGS_ICON}</i></div><span id="selline"></span><small id="selwhere"></small></div></div>
      <div class="selroster" id="selroster">${rows.map(r => `<button class="selcard alt" data-id="${r.id}" style="--cc:${CLASS_COLOUR[r.cls]}">${gameIcon(`cls_${r.cls}`, 'clsicon')}<b>${esc(nameOf(r))}</b><small>Level ${r.level}</small></button>`).join('')}
        <button class="selcard selnew alt" id="cnew" aria-label="New character"><i>+</i><small>New</small></button></div>
      <button id="go" class="start">Enter world</button></div>`, false, swap);
    stage = new CharStage($('selcv') as HTMLCanvasElement);
    const pick = (r: typeof picked) => {
      picked = r; session(PICK_KEY, r.id);
      const p = profileOf(r), race = raceOf(p);
      const fam = petShown(p), pet = fam ? { model: PET_FAMILIES[fam].model as ModelKey, height: PET_FAMILIES[fam].height, idle: idleClip(PET_FAMILIES[fam].model) } : undefined;
      stage?.show(figureOf(p.cls, race), shownWorn(p), restStyle(p), CLASS_COLOUR[p.cls], race, p.cls, pet);
      const sel = overlay.querySelector<HTMLElement>('.charsel')!, sc = RACE_SCENE[race];
      sel.style.setProperty('--cc', CLASS_COLOUR[p.cls]); sel.style.setProperty('--sky', sc.sky[0]); sel.style.setProperty('--hz', sc.sky[1]);
      const name = $('selname'); name.textContent = nameOf(p); name.style.color = CLASS_COLOUR[p.cls];
      $('selline').textContent = `Level ${p.level} ${RACE_NAMES[race]} ${CLASS_NAMES[p.cls]}`;
      $('selwhere').textContent = whereOf(r.run) ?? p.city ?? 'Yet to set out';
      for (const el of overlay.querySelectorAll<HTMLElement>('.selcard[data-id]')) el.classList.toggle('on', el.dataset.id === r.id);
    };
    pick(picked);
    overlay.querySelector('.selcard.on')?.scrollIntoView({ inline: 'center', block: 'nearest' });
    for (const el of overlay.querySelectorAll<HTMLElement>('.selcard[data-id]')) el.addEventListener('click', () => {
      const r = rows.find(x => x.id === el.dataset.id)!;
      if (r !== picked) { pick(r); sfx.select(); }
    });
    $('cnew').addEventListener('click', () => classScreen());
    $('seledit').addEventListener('click', () => editCharacter(picked, rows.length, () => { freezeStats(); location.reload(); }));
    $('hset').addEventListener('click', () => settingsScreen());
    document.body.classList.add('menu'); controls.setAutoRun(false); // (logged out: he doesn't run on)
    $('mute').addEventListener('click', toggleMute);
    // Enter world as the one picked: straight in if they're in play, else swapped in first (the page reloads, then goes in).
    // (The drum and roar first: swapping characters reloads the page, so it waits for the sound before it does.)
    let going = false;
    $('go').addEventListener('click', () => {
      if (going) return;
      going = true; unlockAudio(); sfx.enterWorld();
      if (picked.active) { enterWorld(); return; }
      saveStats(); selectCharacter(picked.id); session(ENTER_KEY, '1'); freezeStats();
      show(loadingScreen()); setTimeout(() => location.reload(), ENTER_SOUND_MS);
    });
  };
  /** Enter world: back into the run left with Change character, just where he was (as WoW's logging back in), or, with
   *  none, a new one from his town. */
  const enterWorld = () => {
    const r = fitRun(loadRun());
    if (!r) { startRun(); return; }
    if (starting) return;
    starting = true; unlockAudio(); atHome(false);
    show(loadingScreen(esc(r.where ?? '')));
    requestAnimationFrame(() => setTimeout(() => {
      zone(r.state.worldSeed); // (lays the zone out)
      resumeRun(r); last = performance.now(); starting = false;
    }, 0));
  };
  /** On the character select (shown, or left for with Change character): kept for this session, so a reload (a new
   *  version, a character made or swapped) comes back to it rather than straight into the world. */
  const atHome = (on: boolean) => { try { if (on) sessionStorage.setItem('questfall-home', '1'); else sessionStorage.removeItem('questfall-home'); } catch { /* storage unavailable */ } };

  // Character (home screen and pause menu): a paper doll with the six slots round the warrior, stats under it. The
  // inventory has a screen of its own (bagScreen, Steve 2026-12-18).
  let charFrom: 'home' | 'pause' = 'home';
  let dollKey: ModelKey = 'knight'; // (autotest can show another model here, to check proportions)
  /** Gear changed mid-run: the run picks it up straight away. */
  const applyGear = (live = charFrom === 'pause') => {
    if (!live) return;
    state.kit = kitOf(profile.worn, profile.cls, profile.level);
    if (!stylesOf(state.kit, state.level).includes(state.style)) state.style = 'shield';
    state.gear = gearFxOf(state.kit, state.style);
    view.dress(shownWorn(profile), state.style);
    state.fx = addFx(talentFx(state.talents, profile.cls), state.gear);
    const max = mods(state).maxHp;
    state.player.hp = Math.min(max, Math.max(1, state.player.hp + max - state.player.maxHp)); state.player.maxHp = max;
    prev = state;
  };
  const LEFT: GearSlot[] = ['head', 'shoulders', 'chest'], RIGHT: GearSlot[] = ['hands', 'legs', 'feet'];
  /** The weapon slots under the doll (the main hand serves both sword and shield and dual wield); those of the style in
   *  use are lit. */
  const WEAPON_ROW: Record<ClassId, GearSlot[]> = Object.fromEntries(CLASSES.map(c => [c, CLASS_UI[c].weapons])) as Record<ClassId, GearSlot[]>;
  /** The Knight's styles, by the slot whose Equip button picks it (shield first: known from level 1). */
  const STYLE_OF: Partial<Record<GearSlot, Style>> = { shield: 'shield', two: 'two', off: 'dual' };
  const STYLE_USES: Record<ClassId, Record<Style, GearSlot[]>> = Object.fromEntries(CLASSES.map(c => [c, CLASS_UI[c].uses])) as Record<ClassId, Record<Style, GearSlot[]>>;
  const characterScreen = (from: 'home' | 'pause' = charFrom, refresh = false) => {
    charFrom = from;
    statsBtn.classList.add('hidden');
    const b = buildOf(profile), style = from === 'pause' ? state.style : (stylesOf(b.kit!, profile.level).includes(profile.style ?? 'shield') ? profile.style ?? 'shield' : 'shield');
    const s = { cls: profile.cls, fx: addFx(talentFx(from === 'pause' ? state.talents : b.talents ?? {}, profile.cls), gearFxOf(b.kit!, style)), kit: b.kit, style, level: from === 'pause' ? state.level : b.level } as unknown as State, m = mods(s);
    // Gear's attributes, from what's worn (armour, and the weapons of the style in use).
    const tot: Record<Stat, number> = { str: 0, sta: 0, agi: 0, spi: 0, int: 0 };
    const counted = [...ARMOUR_SLOTS, ...STYLE_USES[profile.cls][style]];
    for (const sl of counted) { const it = profile.worn[sl]; if (it && usable(profile.cls, it)) for (const [k, v] of Object.entries(it.stats)) tot[k as Stat] += v as number; }
    const slot = (sl: GearSlot, size = 60) => { const it = profile.worn[sl]; return `<button class="slot${it && profile.fresh?.includes(it.id) ? ' dot' : ''}" ${it ? `data-worn="${sl}"` : 'disabled'} aria-label="${SLOT_NAMES[sl]}">${it ? itemIcon(it, size) : slotIcon(sl, size, isCaster(profile.cls))}</button>`; };
    // Armour against a mob of your own level, as the share of a hit it takes off.
    const armourCut = Math.round((1 - defence(s, s.level)) * 100);
    show(`<button id="chclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1>Character</h1>
      <div class="doll"><div class="col">${LEFT.map(sl => slot(sl)).join('')}</div>
        <div class="figure"><canvas class="knight" id="doll3d"></canvas><b class="cname">${esc(nameOf(profile))}</b><b class="lvlline">Level ${s.level} ${RACE_NAMES[raceOf(profile)]} ${CLASS_NAMES[profile.cls]}</b>${xpBar()}</div>
        <div class="col">${RIGHT.map(sl => slot(sl)).join('')}</div></div>
      <div class="wslots">${WEAPON_ROW[profile.cls].filter(sl => (sl !== 'two' || profile.level >= STYLE_LEVEL.two) && (sl !== 'off' || profile.level >= styleLevel(profile.cls, 'dual')) && (sl !== 'quiver' || profile.level >= QUIVER_LEVEL) || profile.worn[sl]).map(sl => { const st = isRanged(profile.cls) ? undefined : (profile.cls === 'rogue' || profile.cls === 'druid') && sl === 'main' ? 'shield' : profile.cls === 'paladin' && sl === 'main' ? undefined : STYLE_OF[sl], can = !!st && stylesOf(s.kit, s.level).includes(st);
        return `<div class="wstyle${STYLE_USES[profile.cls][style].includes(sl) ? ' on' : ''}"><small>${sl === 'quiver' ? CLASS_UI[profile.cls].quiver ?? SLOT_NAMES[sl] : profile.cls === 'druid' && (sl === 'main' || sl === 'two') ? styleName('druid', sl === 'main' ? 'shield' : 'two') : SLOT_NAMES[sl]}</small><div>${slot(sl, 52)}</div>${st ? `<button class="equip${st === style ? ' using' : ''}" data-style="${st}" ${can && st !== style ? '' : 'disabled'}>${st === style ? 'Equipped' : 'Equip'}</button>` : ''}</div>`; }).join('')}</div>
      <div class="pdstats">
        <div class="pdbox"><h3>Attributes</h3>${CLASS_STATS[profile.cls].map(k => { const v = Math.round(baseStat(k, s.level, profile.cls)) + tot[k]; return `<div><span>${STAT_NAMES[k]}</span><b${tot[k] ? ' class="up"' : ''}>${v}</b></div>`; }).join('')}
          <div><span>Armour</span><b>${Math.round(m.armour)}</b></div></div>
        <div class="pdbox"><h3>${isCaster(profile.cls) ? 'Spell' : isRanged(profile.cls) ? 'Ranged' : 'Melee'}</h3><div><span>Health</span><b>${m.maxHp}</b></div><div><span>Damage</span><b>+${Math.round((m.out - 1) * 100)}%</b></div>
          <div><span>Crit</span><b>${Math.round(m.crit * 100)}%</b></div><div><span>Dodge</span><b>${(m.dodge * 100).toFixed(1)}%</b></div>${m.parry ? `<div><span>Parry</span><b>${(m.parry * 100).toFixed(1)}%</b></div>` : ''}${m.blockChance ? `<div><span>Block</span><b>${(m.blockChance * 100).toFixed(0)}%</b></div>` : ''}
          <div><span>Damage taken</span><b>−${armourCut}%</b></div></div>
      </div>
      <div class="pdbtns"><button id="achbtn" class="alt">Achievements <small>${tally(getStats().earned).earned} / ${ACHIEVEMENTS.length}</small></button><button id="colbtn" class="alt">Collections <small>${(profile.looks ?? []).length} / ${ARMOUR_SLOTS.length * BRACKETS_OF[profile.cls].length}</small></button></div>
      <button id="back">Back</button>`, true, refresh);
    $('achbtn').addEventListener('click', () => achievementScreen(from));
    $('colbtn').addEventListener('click', () => collectionsScreen(from));
    portrait = new Portrait($('doll3d') as HTMLCanvasElement, dollKey === 'knight' ? figureOf(profile.cls, raceOf(profile)) : dollKey, shownWorn(profile), style, profile.cls);
    overlay.querySelectorAll<HTMLElement>('[data-worn]').forEach(el => el.addEventListener('click', () => wornTip(el, el.dataset.worn as GearSlot)));
    // Equip under a weapon: fight in its style (weapon and shield, two-handed, dual wield), now and in runs to come.
    overlay.querySelectorAll<HTMLElement>('[data-style]').forEach(el => el.addEventListener('click', () => {
      const st = el.dataset.style as Style;
      profile.style = st; saveProfile(profile); sfx.equip();
      if (from === 'pause') {
        setStyle(state, st); const p = state.player;
        if (p.action.kind === 'swing' || p.action.kind === 'recover') p.action = { kind: 'none' };
        p.swingT = mods(state).swingTime * 0.5; p.offT = mods(state).offTime; prev = state;
        view.dress(shownWorn(profile), st);
      }
      characterScreen(from, true);
    }));
    $('chclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => {
      // Leaving the Character screen: what's new on the character has been seen (what's new in the bag waits for the bag).
      if (profile.fresh?.some(id => !profile.bag.some(i => i.id === id))) { profile.fresh = profile.fresh.filter(id => profile.bag.some(i => i.id === id)); saveProfile(profile); }
      // Opened in the game (by the portrait): back to the game, not the pause menu (Steve 2026-12-18).
      if (from === 'pause') { portrait?.dispose(); portrait = null; resumeGame(); } else title();
    });
  };
  // The bag (Steve, 2026-12-18: inventory apart from the Character screen, opened by the bag above the Hearthstone):
  // the bag you carry, painted, with its name and how full it is, your money, then its slots as a grid (empty ones dark),
  // each with a green up or red down arrow for a higher or lower item level than what's worn. Tap an item to compare it
  // and put it on (or discard it). Selling is done at a merchant (shopScreen).
  const bagScreen = (from: 'home' | 'pause' = charFrom, refresh = false) => {
    charFrom = from;
    statsBtn.classList.add('hidden');
    const t = profile.bags ?? 0, name = t ? BAG.bags[t - 1].name : BAG.start;
    show(`<button id="bagclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1>Inventory</h1>
      <div class="baghead"><span class="bagpic">${bagImg(t)}</span><span><b>${name}</b><small>${profile.bag.length} / ${bagSize(profile)} slots</small></span><div class="purse">${money(profile.gold ?? 0)}</div></div>
      <div class="grid">${profile.bag.map(it => { const c = compare(profile, it);
        return `<button class="cell${profile.fresh?.includes(it.id) ? ' dot' : ''}" data-item="${it.id}" aria-label="${it.name}">${itemIcon(it, 52)}${c === 'same' ? '' : `<i class="${c}">${c === 'up' ? '▲' : c === 'no' ? '✕' : '▼'}</i>`}</button>`; }).join('')}${'<span class="cell empty"></span>'.repeat(Math.max(0, bagSize(profile) - profile.bag.length))}</div>
      <small class="hint">${nextBag(profile) ? 'Bigger bags are sold at the market.' : ''}</small>
      <button id="back">Back</button>`, true, refresh);
    overlay.querySelectorAll<HTMLElement>('[data-item]').forEach(el => el.addEventListener('click', () => itemTip(el, Number(el.dataset.item), () => bagScreen(from, true))));
    $('bagclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => {
      // Leaving the bag: whatever was new in it has been seen, so the dot goes.
      if (hasNews(profile)) { profile.upgrade = false; profile.fresh = []; saveProfile(profile); }
      if (from === 'pause') resumeGame(); else title();
    });
  };
  // Achievements (Character → Achievements, under the inventory): the character's own, by category, each category with how
  // many are earned; time played at the top. Tap one not yet earned for a bar of how far along it is.
  const openCats = new Set<CategoryId>();
  /** Collections (Steve, 2026-12-18), beside Achievements: every transmog look there is for your class, the ones
   *  you've collected in colour, the rest dark; more kinds of collection to come under it. */
  const collectionsScreen = (from: 'home' | 'pause' = charFrom) => {
    statsBtn.classList.add('hidden');
    const mat = ARMOUR_OF[profile.cls], names = BRACKETS_OF[profile.cls];
    const look = (sl: GearSlot, b: number): Item => ({ id: 0, kind: sl as Item['kind'], name: `${names[b]} ${KIND_NAMES[sl as Item['kind']]}`, level: b * 5 + 1, suffixes: [], stats: {}, ...(mat !== 'plate' ? { material: mat } : {}) });
    const have = (profile.looks ?? []).length, all = ARMOUR_SLOTS.length * names.length;
    show(`<button id="colclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1>Collections</h1>
      <h2>Appearances <small>${have} / ${all}</small></h2><small class="hint">Every armour look you pick up is yours for good, even once the piece is sold. Wear them at the blacksmith in your city.</small>
      <div class="cols">${ARMOUR_SLOTS.map(sl => { const got = looksFor(profile, sl);
        return `<div class="colrow"><small>${SLOT_NAMES[sl]} <b>${got.length} / ${names.length}</b></small><div>${names.map((n, b) => `<span class="slot colitem${got.includes(b) ? '' : ' missing'}" aria-label="${esc(n)}${got.includes(b) ? '' : ' (not collected)'}">${itemIcon(look(sl, b), 44)}</span>`).join('')}</div></div>`; }).join('')}</div>
      <button id="back">Back</button>`, true);
    $('colclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => characterScreen(from));
  };
  const achievementScreen = (from: 'home' | 'pause' = charFrom, refresh = false) => {
    statsBtn.classList.add('hidden');
    const level = from === 'pause' ? state.level : profile.level;
    checkAchievements(level, profile.worn, profile.bags); // (anything already reached, such as gear just put on)
    const st = getStats(), p = { stats: st, level, worn: profile.worn }, all = tally(st.earned);
    const date = (ms: number) => new Date(ms).toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
    const row = (a: Achievement) => {
      const got = st.earned[a.id], n = progressOf(a, p);
      return `<button class="ach${got ? ' got' : ''}" data-ach="${a.id}"><span><b>${a.name}</b><small>${a.line}</small></span>${got ? `<i>${date(got)}</i>` : `<i>${n ? Math.floor((n / a.goal) * 100) + '%' : ''}</i>`}
        ${got ? '' : `<div class="achbar"><div><i style="width:${(n / a.goal) * 100}%"></i></div><span>${n.toLocaleString('en-GB')} / ${a.goal.toLocaleString('en-GB')}</span></div>`}</button>`;
    };
    show(`<button id="achclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1 class="achh">Achievements</h1>
      <div class="played"><small>Time played</small><b>${formatTime(st.timePlayed)}</b></div>
      <p class="achall">${all.earned} of ${all.total} earned</p>
      ${CATEGORIES.map(c => { const t = tally(st.earned, c.id);
        return `<details class="achcat" data-cat="${c.id}"${openCats.has(c.id) ? ' open' : ''}><summary>${gameIcon(c.icon)}<b>${c.name}</b><span class="${t.earned === t.total ? 'all' : ''}">${t.earned} / ${t.total}</span></summary>
          <div class="achlist">${ACHIEVEMENTS.filter(a => a.cat === c.id).map(row).join('')}</div></details>`; }).join('')}
      <button id="back">Back</button>`, true, refresh);
    overlay.querySelectorAll<HTMLDetailsElement>('.achcat').forEach(d => d.addEventListener('toggle', () => { const c = d.dataset.cat as CategoryId; if (d.open) openCats.add(c); else openCats.delete(c); }));
    // Tapping one not yet earned shows (or hides) its progress bar.
    overlay.querySelectorAll<HTMLElement>('.ach:not(.got)').forEach(el => el.addEventListener('click', () => { el.classList.toggle('open'); sfx.pick(); }));
    $('achclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => characterScreen(from));
  };
  /** An achievement earned mid-run: its name in the banner (one after another if several come at once). */
  const achQueue: Achievement[] = []; let achBusy = false;
  const achieved = (a: Achievement) => { achQueue.push(a); if (!achBusy) nextAchieved(); };
  const nextAchieved = () => {
    const a = achQueue.shift();
    if (!a) { achBusy = false; return; }
    achBusy = true; showBanner(a.name, 'Achievement earned'); sfx.clear();
    setTimeout(nextAchieved, 2800);
  };
  /** A tooltip over the Character screen, by the item tapped (above it if there's room, else below): tap outside to
   *  close it. The page itself stays put. */
  const tip = (anchor: HTMLElement, html: string) => {
    closeTip();
    const cover = document.createElement('div'); cover.className = 'tipcover';
    const box = document.createElement('div'); box.className = 'tip'; box.innerHTML = html;
    overlay.append(cover, box);
    anchor.classList.add('sel');
    const a = anchor.getBoundingClientRect(), o = overlay.getBoundingClientRect(), b = box.getBoundingClientRect();
    const above = a.top - b.height - 10 > 8;
    const top = (above ? a.top - b.height - 10 : a.bottom + 10) - o.top + overlay.scrollTop;
    const left = Math.max(8, Math.min(o.width - b.width - 8, a.left + a.width / 2 - b.width / 2 - o.left));
    box.style.top = `${top}px`; box.style.left = `${left}px`;
    box.classList.add(above ? 'up' : 'down');
    cover.addEventListener('click', closeTip);
    return box;
  };
  const closeTip = () => { overlay.querySelectorAll('.tip, .tipcover').forEach(n => n.remove()); overlay.querySelectorAll('.sel').forEach(n => n.classList.remove('sel')); };
  const WEAPON_NAMES: Record<string, string> = { sword: 'Sword', axe: 'Axe', mace: 'Mace', spear: 'Polearm', bow: 'Bow', crossbow: 'Crossbow', staff: 'Staff', wand: 'Wand' };
  const ARMOUR_NAMES = { plate: 'Plate', leather: 'Leather', cloth: 'Cloth', mail: 'Mail' } as const;
  /** What an item is: "Leather Helm", "One-handed Axe", "Ranged Crossbow". */
  const kindLine = (it: Item) => { const a = armourType(it); return a ? `${ARMOUR_NAMES[a]} ${KIND_NAMES[it.kind]}` : `${KIND_NAMES[it.kind]}${it.weapon ? ` ${WEAPON_NAMES[it.weapon]}` : ''}`; };
  /** The other class's: in red, whose it is. */
  const notMine = (it: Item) => it.kind === 'junk' ? '' : usable(profile.cls, it, profile.level) ? '' : usable(profile.cls, it) ? `<span class="nouse">Requires level ${QUIVER_LEVEL}</span>` : `<span class="nouse">${CLASSES.filter(c => usable(c, it)).map(c => CLASS_NAMES[c]).join(' or ') || CLASS_NAMES[onlyFor(it) ?? 'knight']} only</span>`;
  /** An item's card; `price`: its sell price under it (as WoW's), in the bag and at the merchant. */
  const itemCard = (it: Item, price = false) => it.kind === 'junk'
    ? `<div class="itemcard poor">${itemIcon(it, 56)}<div>${green(it)}<span>Junk</span>${price ? `<span class="sellp">Sell price ${money(sellPrice(it))}</span>` : ''}</div></div>`
    : `<div class="itemcard ${it.rarity ?? 'green'}">${itemIcon(it, 56)}<div>${green(it)}<span>${kindLine(it)} · item level ${it.level}</span>${notMine(it)}${baseLine(it) ? `<span class="base">${baseLine(it)}</span>` : ''}<span>${statLine(it)}</span>${price ? `<span class="sellp">Sell price ${money(sellPrice(it))}</span>` : ''}</div></div>`;
  const wornTip = (el: HTMLElement, sl: GearSlot) => {
    const it = profile.worn[sl];
    if (it) tip(el, `<small class="hint">Equipped · ${SLOT_NAMES[sl]}</small>${itemCard(it)}`);
  };
  /** How a bag item changes your stats against one worn item (or none). */
  const diffLines = (it: Item, cur: Item | null | undefined) => {
    const lines: string[] = [];
    const base = (it.armour ?? 0) - (cur?.armour ?? 0), dmg = (it.damage ?? 0) - (cur?.damage ?? 0);
    if ((it.armour !== undefined || cur?.armour !== undefined) && base) lines.push(`<span class="${base > 0 ? 'plus' : 'minus'}">${base > 0 ? '+' : '−'}${Math.abs(base)} Armour</span>`);
    if ((it.damage !== undefined || cur?.damage !== undefined) && dmg) lines.push(`<span class="${dmg > 0 ? 'plus' : 'minus'}">${dmg > 0 ? '+' : '−'}${Math.abs(dmg)} Damage</span>`);
    for (const k of Object.keys(STAT_NAMES) as Stat[]) {
      const d = (it.stats[k] ?? 0) - (cur?.stats[k] ?? 0);
      if (d) lines.push(`<span class="${d > 0 ? 'plus' : 'minus'}">${d > 0 ? statText(k, d) : `−${-d} ${STAT_NAMES[k]}`}</span>`);
    }
    return lines.length ? lines.join('') : '<span class="same">No change</span>';
  };
  /** How an item would change your stats against what's worn in its slot ("vs" the worn one), as the bag shows it: a
   *  one-handed weapon gets a column for each hand. Nothing for junk or what you can't wear. (The quest card's rewards.) */
  const versus = (it: Item) => {
    if (it.kind === 'junk' || !usable(profile.cls, it, profile.level)) return '';
    const hands = handsOf(profile.cls, it.kind, profile.level);
    const vs = (h: GearSlot) => esc(profile.worn[h]?.name ?? `empty ${SLOT_NAMES[h].toLowerCase()}`);
    if (hands.length > 1) return `<div class="vs hands">${hands.map(h => `<div class="hand"><small class="hint">vs ${vs(h)}</small><div class="diff">${diffLines(it, profile.worn[h])}</div></div>`).join('')}</div>`;
    return `<div class="vs"><small class="hint">vs ${vs(hands[0])}</small><div class="diff">${diffLines(it, profile.worn[hands[0]])}</div></div>`;
  };
  /** A bag item: its card, how it changes your stats against what's worn, and Equip / Discard. A one-handed weapon gets
   *  a column for each hand, its change against what that hand holds over that hand's button. */
  const itemTip = (el: HTMLElement, id: number, redo: () => void) => {
    const it = profile.bag.find(i => i.id === id);
    if (!it) return;
    const hands = handsOf(profile.cls, it.kind, profile.level); // (no off hand till Dual Wield's learnt)
    const body = !usable(profile.cls, it, profile.level) ? '<button class="tdiscard alt slim">Discard</button>' : hands.length > 1
      ? `<div class="hands">${hands.map(h => `<div class="hand"><small class="hint">vs ${profile.worn[h]?.name ?? `empty ${SLOT_NAMES[h].toLowerCase()}`}</small><div class="diff">${diffLines(it, profile.worn[h])}</div><button class="tequip" data-hand="${h}">${SLOT_NAMES[h]}</button></div>`).join('')}</div>
        <button class="tdiscard alt slim">Discard</button>`
      : `<div class="diff">${diffLines(it, against(profile, it))}</div><div class="row"><button class="tequip half">Equip</button><button class="tdiscard alt half">Discard</button></div>`;
    const box = tip(el, `${itemCard(it, true)}${body}`);
    box.querySelectorAll<HTMLElement>('.tequip').forEach(bt => bt.addEventListener('click', () => { equip(profile, id, bt.dataset.hand as GearSlot | undefined); applyGear(); sfx.equip(); redo(); }));
    box.querySelector('.tdiscard')!.addEventListener('click', () => { discard(profile, id); redo(); });
  };

  // Talents: a point per level past the first. Tap a talent to see it, then Learn; tiers open as points go in above.
  const TREE = CLASS_TALENTS[CLS]; // (this character's tree)
  let picked = TREE[0].id;
  /** Talents are learnt (and reset) in the city, at the barracks (the Knight) or the archery range (the Archer): they take
   *  effect straight away. Nowhere else shows them. */
  let inRun = false;
  const applyTalents = () => {
    if (!inRun) return;
    state.talents = { ...profile.talents };
    state.fx = addFx(talentFx(state.talents, profile.cls), state.gear);
    const max = mods(state).maxHp;
    state.player.hp = Math.min(max, Math.max(1, state.player.hp + max - state.player.maxHp)); state.player.maxHp = max;
    prev = state;
  };
  const TRAINER: Record<ClassId, string> = Object.fromEntries(CLASSES.map(c => [c, CLASS_UI[c].trainer.name])) as Record<ClassId, string>;
  const talentScreen = (from: 'home' | 'pause' | 'trainer' = 'home', refresh = false) => {
    inRun = from !== 'home';
    const spend = from === 'trainer';
    statsBtn.classList.add('hidden');
    const t = profile.talents, free = pointsAt(profile.level) - spent(t), d = TREE.find(x => x.id === picked) ?? TREE[0];
    const tiers = [...new Set(TREE.map(x => x.tier))].sort((a, b) => a - b);
    if (!TREE.some(x => x.id === picked)) picked = TREE[0].id;
    show(`<h1>Talents</h1>
      <small class="hint">${free} point${free === 1 ? '' : 's'} to spend${spend || !free ? '' : ` at the ${TRAINER[profile.cls]} in your city`}</small>
      <div class="tree">${tiers.map(tier => {
        // A row of three. A new ability (one rank) is framed in gold. What can't be had yet is greyed out.
        return `<div class="tier${tierOpen(t, tier, profile.cls) ? '' : ' locked'}">${[0, 1, 2].map(col => {
        const x = TREE.find(y => y.tier === tier && y.col === col);
        if (!x) return '<span></span>';
        const r = t[x.id] ?? 0;
        return `<button class="tal${r ? ' has' : ''}${r === x.max ? ' max' : ''}${x.id === picked ? ' sel' : ''}${spend && canLearn(t, profile.level, x.id, profile.cls) ? ' can' : ''}${x.level ? ' ability' : ''}${x.req ? ' req' : ''}" data-tal="${x.id}" aria-label="${x.name}">${talentIcon(x.id, 46)}<i>${r}/${x.max}</i></button>`;
      }).join('')}</div>`; }).join('')}</div>
      <div class="talinfo${refresh ? ' swap' : ''}"><b>${d.name}</b><span>${d.text}${d.max > 1 ? ' per rank' : ''}</span><small>Rank ${t[d.id] ?? 0} / ${d.max}</small></div>
      ${spend ? `<button id="learn" ${canLearn(t, profile.level, picked, profile.cls) ? '' : 'disabled'}>Learn</button>
      <div class="row"><button id="reset" class="alt half" ${spent(t) ? '' : 'disabled'}>Reset</button><button id="back" class="alt half">Back</button></div>${profile.cls === 'archer' ? '<button id="stable" class="alt">Stable master</button>' : profile.cls === 'warlock' ? '<button id="stable" class="alt">Summon demon</button>' : ''}` : '<button id="back" class="alt">Back</button>'}`, true, refresh);
    $('stable')?.addEventListener('click', () => stableScreen());
    overlay.querySelectorAll<HTMLElement>('[data-tal]').forEach(b => b.addEventListener('click', () => { picked = b.dataset.tal!; talentScreen(from, true); }));
    $('learn')?.addEventListener('click', () => {
      if (!canLearn(profile.talents, profile.level, picked, profile.cls)) return;
      profile.talents[picked] = (profile.talents[picked] ?? 0) + 1; saveProfile(profile); applyTalents(); sfx.learn(); talentScreen(from, true);
    });
    $('reset')?.addEventListener('click', () => { profile.talents = {}; saveProfile(profile); applyTalents(); talentScreen(from, true); });
    // (Back to the Character screen it opens from; at the barracks, back to the game.)
    $('back').addEventListener('click', () => { if (from === 'trainer') trainerScreen(); else characterScreen(from); });
  };
  /** The tavern here (the city's, or a settlement's: each has one), its innkeeper setting your Hearthstone. */
  const tavern = () => zone(state.worldSeed).town?.pieces.find(q => q.kind.startsWith('t_tavern_')) ?? null;
  /** The innkeeper (Steve 2026-12-18): make this inn your home, so the Hearthstone brings you here. (Taverns are only for
   *  that: no selling or training there.) */
  const openInn = () => {
    const here = hereKind(state), name = zone(state.worldSeed).town!.name, home = homeOf(state) === here;
    paused = true;
    questCard.innerHTML = `<div class="card quest inn"><button class="x" aria-label="Close">×</button><p class="kind">Innkeeper</p><h2>${esc(name)}</h2>`
      + `<p class="story">${home ? 'Welcome back! This is your home. Your Hearthstone will bring you back here, wherever you roam.' : `Welcome, traveller! Shall I make this inn your home? Your Hearthstone will bring you back here instead of to ${esc(homeTown(state).name)}.`}</p>`
      + (home ? '' : '<button class="ok home">Make this inn your home</button>')
      + (home ? '<button class="ok bye">Farewell</button>' : '') + '</div>';
    questCard.hidden = false; cardAt = performance.now();
    questCard.querySelector('.x')!.addEventListener('click', closeQuest);
    questCard.querySelector('.home')?.addEventListener('click', () => { pendingHome = true; closeQuest(); });
    questCard.querySelector('.bye')?.addEventListener('click', closeQuest);
    sfx.talk();
  };
  /** The city's blacksmith (transmog), if you're in the city. */
  const smithy = () => { const z = zone(state.worldSeed); return z.kind === 'town' && z.town ? z.town.pieces.find(q => q.kind.startsWith('t_blacksmith_')) ?? null : null; };
  /** Where you can sell (Steve, 2026-12-17: items are sold at a shop, not from the menu): the market, the only place
   *  (Steve 2026-12-18; the city and every settlement has one). */
  const merchant = () => zone(state.worldSeed).town?.pieces.find(q => q.kind.startsWith('t_market_')) ?? null;
  /** Whether the merchant has anything for you: something in your bag to sell, or the next bag, affordable at your level. */
  const shopWorthIt = () => { const nb = nextBag(profile); return profile.bag.length > 0 || (!!nb && profile.level >= nb.level && (profile.gold ?? 0) >= nb.price); };
  /** The merchant (Steve, 2026-12-18): your money, then two tabs, Sell (opened first: by far the more used) and Buy.
   *  Sell: your bag, tap an item to see it and what it fetches, then Sell; Sell all (full width, no "Are you sure?",
   *  it shows what it all fetches). Buy: the next bag for sale (BAG), once your level's up to it. */
  let shopTab: 'sell' | 'buy' = 'sell';
  const shopScreen = (refresh = false) => {
    statsBtn.classList.add('hidden');
    if (!refresh) shopTab = 'sell';
    const nb = nextBag(profile), all = profile.bag.reduce((t, it) => t + sellPrice(it), 0);
    const tab = (k: typeof shopTab, n: string) => `<button class="${shopTab === k ? 'on' : 'alt'}" data-tab="${k}">${n}</button>`;
    const sellTab = `<h2>Inventory <small>${profile.bag.length} / ${bagSize(profile)}</small></h2><small class="hint">Tap an item to sell it. What you wear isn't for sale.</small>
      ${profile.bag.length ? `<div class="grid">${profile.bag.map(it => { const c = compare(profile, it);
        return `<button class="cell" data-sell="${it.id}" aria-label="${esc(it.name)}">${itemIcon(it, 52)}${c === 'same' ? '' : `<i class="${c}">${c === 'up' ? '▲' : c === 'no' ? '✕' : '▼'}</i>`}</button>`; }).join('')}</div>`
        : '<small class="hint">Your bag is empty.</small>'}
      <button id="sellall" class="alt wide" ${profile.bag.length ? '' : 'disabled'}>Sell all${profile.bag.length ? ` <small>${money(all)}</small>` : ''}</button>`;
    const buyTab = `<h2>Bags</h2>
      ${nb ? `<div class="buyrow${profile.level < nb.level ? ' dim' : ''}"><span class="bi">${bagImg((profile.bags ?? 0) + 1)}</span><span class="bt"><b>${nb.name}</b><small>+${nb.slots} inventory slots · ${profile.level < nb.level ? `from level ${nb.level}` : money(nb.price, profile.gold ?? 0)}</small></span><button id="buybag" ${profile.level >= nb.level && (profile.gold ?? 0) >= nb.price ? '' : 'disabled'}>Buy</button></div>` : '<small class="hint">You have every bag there is.</small>'}`;
    show(`<button id="shclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1>Merchant</h1>
      <div class="purse"><small>Your money</small>${money(profile.gold ?? 0)}</div>
      <div class="tabs shoptabs">${tab('sell', 'Sell')}${tab('buy', 'Buy')}</div>
      ${shopTab === 'sell' ? sellTab : buyTab}
      <button id="back" class="wide">Back</button>`, true, refresh);
    overlay.querySelectorAll<HTMLElement>('[data-tab]').forEach(el => el.addEventListener('click', () => { shopTab = el.dataset.tab as typeof shopTab; shopScreen(true); }));
    overlay.querySelectorAll<HTMLElement>('[data-sell]').forEach(el => el.addEventListener('click', () => {
      const id = Number(el.dataset.sell), it = profile.bag.find(i => i.id === id);
      if (!it) return;
      const box = tip(el, `${itemCard(it, true)}<button class="tsell">Sell</button>`);
      box.querySelector('.tsell')!.addEventListener('click', () => { if (sell(profile, id)) sfx.sell(); shopScreen(true); });
    }));
    $('buybag')?.addEventListener('click', () => {
      if (!nb || profile.level < nb.level || !spend(profile, nb.price)) return;
      profile.bags = (profile.bags ?? 0) + 1; saveProfile(profile); sfx.sell();
      // Each bag is an achievement of its own (Steve, 2026-12-18), its banner in place of the bag's.
      const got = checkAchievements(profile.level, profile.worn, profile.bags);
      if (got.length) { got.forEach(achieved); saveStats(); } else showBanner(nb.name, `+${nb.slots} inventory slots`);
      shopScreen(true);
    });
    // Sell all: everything in the bag goes (blues too), straight away (Steve, 2026-12-18: no "Are you sure?").
    $('sellall')?.addEventListener('click', () => { if (sellAll(profile)) sfx.sell(); shopScreen(true); });
    $('shclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => { overlay.classList.remove('on', 'page'); paused = false; last = performance.now(); setTimeout(keepRun, 0); });
  };
  /** Training (Steve, 2026-12-17): the class's trainer teaches each ability past level 1 once your level's up to it, for
   *  coins (MONEY.train), and from MOUNT_LEVEL sells riding (MONEY.riding); talents are learnt here too. */
  const applyTraining = () => { state.trained = [...(profile.trained ?? [])]; state.ranks = { ...profile.ranks }; state.rides = !!profile.rides; prev = state; };
  /** The trainer's filter (Steve, 2026-12-18), as WoW's: a drop-down of three ticks, what's ready to train (on at
   *  first), what's still above your level (red) and what you know already (grey). Kept while the game's open. */
  const trainFilter = { avail: true, unavail: false, known: false };
  let trainFilterOpen = false;
  /** Whether the trainer has anything for you: an ability (or riding) your level's up to and you can afford, or a talent point to spend. */
  const trainWorthIt = () => {
    const gold = profile.gold ?? 0;
    if (pointsAt(profile.level) - spent(profile.talents) > 0) return true;
    if (!profile.rides && profile.level >= MOUNT_LEVEL && gold >= MONEY.riding) return true;
    return trainable(profile).some(r => gold >= trainPrice(r.id, r.rank));
  };
  const trainerScreen = (refresh = false) => {
    statsBtn.classList.add('hidden');
    const gold = profile.gold ?? 0, f = trainFilter;
    const all = (CLASS_ABILITIES[profile.cls] as readonly AbilityId[]).slice().sort((a, b) => ABILITIES[a].level - ABILITIES[b].level);
    // Each ability: its next rank (a new one: rank 1), ready or above your level, and the rank you have, as WoW's (Steve 2026-12-18).
    type Row = { icon: string; name: string; rank?: string; n: number; level: number; price: number; id: string; st: 'avail' | 'unavail' | 'known' };
    const weapon = mods(state).weapon, rows: Row[] = [];
    for (const id of all) {
      const have = rankOf(profile, id), levels = rankLevels(id), many = levels.length > 1, at = levels[have], icon = iconFor(id, weapon);
      if (at !== undefined) rows.push({ icon, name: NAMES[id], rank: many ? `Rank ${have + 1}` : undefined, n: have + 1, level: at, price: trainPrice(id, have + 1), id, st: at <= profile.level ? 'avail' : 'unavail' });
      if (have) rows.push({ icon, name: NAMES[id], rank: many ? `Rank ${have}` : undefined, n: have, level: levels[have - 1], price: 0, id, st: 'known' });
    }
    rows.push({ icon: gameIcon('riding'), name: 'Riding', n: 1, level: MOUNT_LEVEL, price: MONEY.riding, id: 'riding', st: profile.rides ? 'known' : profile.level >= MOUNT_LEVEL ? 'avail' : 'unavail' });
    const order = { avail: 0, unavail: 1, known: 2 };
    const shown = rows.filter(r => f[r.st]).sort((a, b) => order[a.st] - order[b.st] || a.level - b.level);
    const ready = trainable(profile), readyCost = ready.reduce((t, r) => t + trainPrice(r.id, r.rank), 0);
    // What each does (Steve 2026-12-18: "when purchasing an ability it needs to say what it does, and for an upgrade
    // show what extra it does compared to the previous rank, like gear comparisons do"): a new one's line, a new rank's
    // gain over the one before in green; tap the row for the whole tooltip.
    const does = (r: Row) => r.id === 'riding' ? `+${pc(MOUNT.speed)} speed`
      : r.st !== 'known' && r.n > 1 ? upLine(r.id as AbilityId, r.n)
      : `${LEARN_LINE[r.id] ?? ''}${(d => d ? ` · ${dmgText(d, r.id as AbilityId)}` : '')(abilityFigure(state, r.id as AbilityId, r.n))}`;
    const upLine = (id: AbilityId, n: number) => {
      const a = abilityFigure(state, id, n - 1), b = abilityFigure(state, id, n);
      const more = [a && b ? `+${b.amount - a.amount} damage` : `+${Math.round(rankGain(id, n) * 100)}% damage`, ...rankExtras(id, n)].join(', ');
      return `<span class="plus">${more}</span>${a && b ? ` (${a.amount} → ${b.amount})` : ''}`;
    };
    const row = (r: Row) => `<div class="buyrow ${r.st}" data-row="${r.id}:${r.n}:${r.st}"><span class="bi">${r.icon}</span><span class="bt"><b>${r.name}</b><small>${r.rank ? `${r.rank} · ` : ''}${r.st === 'unavail' ? `Requires level ${r.level}` : `Level ${r.level}`}${r.st === 'known' ? '' : ` · ${money(r.price, gold)}`}</small><small class="does">${does(r)}</small></span>${
      r.st === 'known' ? '<i class="knownmark">Known</i>' : `<button data-train="${r.id}" ${r.st === 'avail' && gold >= r.price ? '' : 'disabled'}>Train</button>`}</div>`;
    const tick = (k: keyof typeof trainFilter, label: string) => `<label class="ftick ${k}"><input type="checkbox" data-filt="${k}" ${f[k] ? 'checked' : ''}><span>${label}</span></label>`;
    show(`<button id="trclose" class="corner right" aria-label="Close">${CLOSE_ICON}</button><h1>${esc(TRAINER[profile.cls].replace(/^\w/, c => c.toUpperCase()))}</h1>
      <div class="purse"><small>Your money</small>${money(gold)}</div>
      <div class="tfilter${trainFilterOpen ? ' open' : ''}"><button id="tfilt" class="alt" aria-expanded="${trainFilterOpen}">Filter <span class="caret">▾</span></button>
        <div class="tfmenu">${tick('avail', 'Available')}${tick('unavail', 'Unavailable')}${tick('known', 'Already known')}</div></div>
      ${ready.length > 1 ? `<button id="trainall" class="wide" ${ready.some(r => gold >= trainPrice(r.id, r.rank)) ? '' : 'disabled'}>Train all <small>${money(readyCost, gold)}</small></button>` : ''}
      ${shown.length ? shown.map(row).join('') : `<p class="hint">${f.avail && !f.unavail && !f.known ? 'Nothing new to learn just now.' : 'Nothing to show.'}</p>`}
      <button id="talents" class="alt">Talents${pointsAt(profile.level) - spent(profile.talents) > 0 ? ` <small>${pointsAt(profile.level) - spent(profile.talents)} to spend</small>` : ''}</button>
      <button id="back">Back</button>`, true, refresh);
    $('tfilt').addEventListener('click', () => { trainFilterOpen = !trainFilterOpen; trainerScreen(true); });
    overlay.querySelectorAll<HTMLInputElement>('[data-filt]').forEach(c => c.addEventListener('change', () => { trainFilter[c.dataset.filt as keyof typeof trainFilter] = c.checked; trainerScreen(true); }));
    const learnt = (id: AbilityId) => { const r = rankOf(profile, id); return rankLevels(id).length > 1 && r > 1 ? `Rank ${r}` : 'Learned'; };
    // Tap a row: its tooltip, as a held button's, for the rank on the row (a new rank's against the one before), with Train.
    overlay.querySelectorAll<HTMLElement>('[data-row]').forEach(el => el.addEventListener('click', e => {
      if ((e.target as HTMLElement).closest('button')) return;
      const [id, n, st] = el.dataset.row!.split(':'), r = rows.find(x => x.id === id && x.n === +n && x.st === st)!;
      const body = id === 'riding'
        ? `<div class="head"><div class="ic">${gameIcon('riding')}</div><div><h3>Riding</h3><small>Skill</small></div></div><p class="what">Ride a horse: run a moment to mount up, and you go ${pc(MOUNT.speed)} faster until you fight or are hurt.</p>`
        : abilityTip(id as AbilityId, { rank: +n });
      const box = tip(el, `<div class="abtip">${body}</div>${st === 'known' ? '' : `<button class="ttrain" ${st === 'avail' && gold >= r.price ? '' : 'disabled'}>${st === 'unavail' ? `Requires level ${r.level}` : `Train · ${money(r.price, gold)}`}</button>`}`);
      box.querySelector('.ttrain')?.addEventListener('click', () => { closeTip(); overlay.querySelector<HTMLElement>(`[data-train="${id}"]`)?.click(); });
    }));
    overlay.querySelectorAll<HTMLElement>('[data-train]').forEach(b => b.addEventListener('click', () => {
      const id = b.dataset.train!;
      if (id === 'riding') { if (!spend(profile, MONEY.riding)) return; profile.rides = true; showBanner('Riding', 'Run a moment to mount up'); }
      else { if (!trainNext(profile, id as AbilityId)) return; showBanner(NAMES[id as AbilityId], learnt(id as AbilityId)); }
      saveProfile(profile); applyTraining(); sfx.learn(); trainerScreen(true);
    }));
    // Train all: every rank ready, lowest level first, as far as the money goes.
    $('trainall')?.addEventListener('click', () => {
      const got: AbilityId[] = [];
      for (let r = trainable(profile)[0]; r && trainNext(profile, r.id); r = trainable(profile)[0]) got.push(r.id);
      if (!got.length) return;
      showBanner(got.length === 1 ? NAMES[got[0]] : 'Training', got.length === 1 ? learnt(got[0]) : `${got.length} learned`);
      saveProfile(profile); applyTraining(); sfx.learn(); trainerScreen(true);
    });
    $('talents').addEventListener('click', () => talentScreen('trainer'));
    $('trclose').addEventListener('click', () => $('back').click());
    $('back').addEventListener('click', () => { overlay.classList.remove('on', 'page'); inRun = false; paused = false; last = performance.now(); setTimeout(keepRun, 0); });
  };
  /** Transmog at the blacksmith (Steve, 2026-12-15): every armour look you've picked up is kept for good (sold or not);
   *  show any of a slot's over what's worn there, or its own. Changes show at once, on the doll and in the game. */
  const wardrobeScreen = (refresh = false) => {
    statsBtn.classList.add('hidden');
    const mat = ARMOUR_OF[profile.cls], names = BRACKETS_OF[profile.cls];
    const look = (sl: GearSlot, b: number): Item => ({ id: 0, kind: sl as Item['kind'], name: `${names[b]} ${KIND_NAMES[sl as Item['kind']]}`, level: b * 5 + 1, suffixes: [], stats: {}, ...(mat !== 'plate' ? { material: mat } : {}) });
    const have = (profile.looks ?? []).length, all = ARMOUR_SLOTS.length * names.length;
    show(`<h1>Wardrobe</h1><small class="hint">Show any look you've collected over what you wear. Looks are yours for good, even once the piece is sold.</small>
      <div class="figure"><canvas class="knight" id="doll3d"></canvas></div><small class="hint">Looks collected: ${have} / ${all}</small>
      <div class="mog">${ARMOUR_SLOTS.map(sl => {
        const worn = profile.worn[sl], cur = profile.mog?.[sl], got = looksFor(profile, sl);
        return `<div class="mogrow"><small>${SLOT_NAMES[sl]}</small><div>${worn ? `<button class="slot mogpick${cur === undefined ? ' sel' : ''}" data-mog="${sl}" data-b="own" aria-label="Its own look">${itemIcon(worn, 44)}</button>` + got.map(b => `<button class="slot mogpick${cur === b ? ' sel' : ''}" data-mog="${sl}" data-b="${b}" aria-label="${esc(names[b])}">${itemIcon(look(sl, b), 44)}</button>`).join('') : '<i>Nothing worn</i>'}</div></div>`; }).join('')}</div>
      <button id="back" class="alt">Back</button>`, true, refresh);
    portrait = new Portrait($('doll3d') as HTMLCanvasElement, figureOf(profile.cls, raceOf(profile)), shownWorn(profile), state.style, profile.cls);
    overlay.querySelectorAll<HTMLElement>('[data-mog]').forEach(el => el.addEventListener('click', () => {
      const sl = el.dataset.mog as GearSlot, b = el.dataset.b!;
      profile.mog ??= {};
      if (b === 'own') delete profile.mog[sl]; else profile.mog[sl] = Number(b);
      saveProfile(profile); sfx.equip(); view.dress(shownWorn(profile), state.style); wardrobeScreen(true);
    }));
    $('back').addEventListener('click', () => { overlay.classList.remove('on', 'page'); paused = false; last = performance.now(); setTimeout(keepRun, 0); });
  };
  /** The stable master (by the archery range, the Hunter's): tame a beast of any family she has slain one of, from
   *  level 10 (Tame Beast). Picking one goes back to the game, where it comes to her side. */
  const stableScreen = () => {
    const demons = profile.cls === 'warlock', lvl = demons ? ABILITIES.demon.level : ABILITIES.pet.level;
    const kills = getStats().kills, ready = profile.level >= lvl;
    const slain = (f: PetFamily) => demons ? profile.level >= demonLevel(f) : PET_FAMILIES[f].from.some(t => (kills[t] ?? 0) > 0); // (a demon answers him from its own level)
    const mineOf = (f: PetFamily) => profile.pet === f || (demons && f === 'imp' && !(profile.pet && PET_FAMILIES[profile.pet]?.demon && profile.level >= demonLevel(profile.pet))); // (the Warlock's Imp till he summons another)
    show(`<h1>${demons ? 'Summon Demon' : 'Stable Master'}</h1>
      <small class="hint">${demons ? (ready ? 'Bind a demon to fight at your side' : `Demons answer you from level ${lvl}`) : ready ? 'Tame a beast you have slain one of: it fights at your side' : `Tame a beast from level ${lvl}`}</small>
      <div class="stable">${(demons ? DEMON_IDS : PET_IDS).map(f => { const d = PET_FAMILIES[f], ok = ready && slain(f), mine = mineOf(f);
        return `<button class="petpick alt${mine ? ' mine' : ''}" data-pet="${f}" ${ok && !mine ? '' : 'disabled'}>${gameIcon(`pet_${f}`)}<b>${d.name}${mine ? ' <small class="gold">Yours</small>' : ''}</b><small>${ok || mine ? d.trait : demons ? `From level ${Math.max(lvl, demonLevel(f))}` : `Slay a ${ENEMY_NAMES[d.from[0]]} first`}</small></button>`; }).join('')}</div>
      <button id="back" class="alt">Back</button>`, true);
    for (const b of overlay.querySelectorAll<HTMLElement>('[data-pet]')) b.addEventListener('click', () => {
      pendingTame = b.dataset.pet as PetFamily; overlay.classList.remove('on', 'page'); inRun = false; paused = false; last = performance.now(); setTimeout(keepRun, 0);
    });
    $('back').addEventListener('click', () => talentScreen('trainer'));
  };
  /** Settings' "Load latest version" (Steve 2026-12-19): the world saved, the service worker and its shell cache
   *  dropped, then a reload from the network. The hashed models stay cached (a changed one is a new address anyway). */
  const loadLatest = async () => {
    const b = document.getElementById('supdate'); if (b) b.textContent = 'Loading…';
    keepRun(); void pushNow();
    try {
      for (const r of await navigator.serviceWorker?.getRegistrations() ?? []) await r.unregister();
      for (const k of await caches.keys()) if (k !== 'questfall-assets') await caches.delete(k);
    } catch { /* (nothing to clear) */ }
    location.replace(`${location.pathname}?fresh=${Date.now()}${location.hash}`); // (a new address: no cached copy of the page can answer it)
  };
  /** Settings: a page for each kind (as WoW's options), each a list of buttons that go round their choices. */
  const settingsScreen = (from: 'home' | 'pause' = 'home') => {
    statsBtn.classList.add('hidden');
    const PAGES: [string, string][] = [['game', 'Gameplay'], ['camera', 'Camera'], ['ui', 'Interface'], ['sound', 'Sound']];
    show(`<h1>Settings</h1><div class="scroll">${PAGES.map(([k, n]) => `<button class="alt" data-page="${k}">${n}</button>`).join('')}<button id="sgfx" class="alt">Graphics</button><button id="sgit" class="alt">Cloud save</button><button id="scredits" class="alt">Credits</button><button id="supdate" class="alt">Load latest version</button><button id="back">Back</button><div class="played-total">Total time played (all characters): <b>${formatTime(getAccountStats().timePlayed)}</b></div><div class="build">${location.pathname.replace(/\/$/, '').split('/').pop() || 'farstead'} · ${new Date(__BUILT_AT__).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}</div></div>`);
    for (const el of overlay.querySelectorAll<HTMLElement>('[data-page]')) el.addEventListener('click', () => settingsPage(el.dataset.page as SettingsPage, from));
    $('sgit').addEventListener('click', () => githubScreen(from));
    $('sgfx').addEventListener('click', () => graphicsScreen(from));
    $('scredits').addEventListener('click', () => creditsScreen(from));
    $('supdate').addEventListener('click', () => void loadLatest());
    $('back').addEventListener('click', () => (from === 'pause' ? pauseMenu() : title()));
  };
  type SettingsPage = 'game' | 'camera' | 'ui' | 'sound';
  const settingsPage = (page: SettingsPage, from: 'home' | 'pause', again = false) => {
    const again_ = () => settingsPage(page, from, true);
    // The mobs' level band by the difficulty, shown under it (Steve 2026-12-18: here only, not on the pause menu).
    // Mobs keep their zone's levels (Steve 2026-12-18): the band where you are, or (from home, or in the city) how far the difficulty moves every zone's.
    const lvl = from === 'pause' ? state.level : profile.level, here = from === 'pause' ? hereKind(state) : 'town', zl = ZONE_LEVEL[here as keyof typeof ZONE_LEVEL] as number | undefined;
    const band = mobBase(zl ?? 1, profile.difficulty ?? NORMAL), off = DIFFICULTY[profile.difficulty ?? NORMAL].off;
    const bandLine = zl !== undefined ? `<small class="mobband con ${con(questLevel(band, lvl), lvl)}">Mobs here level ${band}–${band + MOB.band}</small>` : `<small class="mobband">${off === 0 ? 'Mobs at their zone\'s levels' : `Mobs ${Math.abs(off)} levels ${off < 0 ? 'below' : 'above'} their zone's`}</small>`;
    const TITLE: Record<SettingsPage, string> = { game: 'Gameplay', camera: 'Camera', ui: 'Interface', sound: 'Sound' };
    const body: Record<SettingsPage, string> = {
      game: `<button id="sdiff" class="alt">Difficulty: ${DIFFICULTY[profile.difficulty ?? NORMAL].name}</button>${bandLine}<button id="sguide" class="alt">Waypoint arrow: ${guideOn() ? 'On' : 'Off'}</button>`,
      camera: `<button id="scam" class="alt">Camera: ${cameraMode() === 'behind' ? 'Behind' : 'Top-down'}</button><div class="row zoom"><button id="zout" class="alt" aria-label="Zoom out">−</button><span>Zoom ${Math.round(zoomLevel() * 100)}%</span><button id="zin" class="alt" aria-label="Zoom in">+</button></div><button id="ssight" class="alt">View distance: ${SIGHTS[sightIndex()].name}</button>`,
      ui: `<button id="smap" class="alt">Mini map: ${mapNorth() ? 'North up' : 'Turns'}</button><button id="sfps" class="alt">Frame rate: ${fpsOn() ? 'Shown' : 'Hidden'}</button><button id="splates" class="alt">Nameplates: ${platesAll() ? 'All enemies' : 'Target only'}</button>`,
      sound: `<button id="ssound" class="alt">Sound: ${isMuted() ? 'Off' : 'On'}</button><button id="smusic" class="alt">Music: ${MUSIC_LEVELS[musicSetting()].name}</button>`,
    };
    show(`<h1>${TITLE[page]}</h1><div class="scroll">${body[page]}<button id="back">Back</button></div>`, false, again);
    const on = (id: string, f: () => void) => document.getElementById(id)?.addEventListener('click', () => { f(); again_(); });
    const zoomBy = (d: number) => { const z = Math.round(Math.min(ZOOM.max, Math.max(ZOOM.min, zoomLevel() + d)) * 10) / 10; localStorage.setItem(ZOOM_KEY, String(z)); view.zoom = 1 / z; };
    on('zin', () => zoomBy(ZOOM.step)); on('zout', () => zoomBy(-ZOOM.step));
    on('ssight', () => { const o = SIGHTS[(sightIndex() + 1) % SIGHTS.length]; localStorage.setItem(SIGHT_KEY, String(o.k)); view.setSight(o.k); });
    on('smusic', () => setMusicSetting((musicSetting() + 1) % MUSIC_LEVELS.length));
    on('ssound', toggleMute);
    on('sfps', () => { localStorage.setItem(FPS_KEY, fpsOn() ? '0' : '1'); fpsEl.hidden = !fpsOn(); });
    on('splates', () => localStorage.setItem(PLATES_KEY, platesAll() ? 'target' : 'all'));
    on('sguide', () => localStorage.setItem(GUIDE_KEY, guideOn() ? '0' : '1'));
    on('smap', () => localStorage.setItem(MAP_KEY, mapNorth() ? '0' : '1'));
    on('scam', () => { localStorage.setItem(CAMERA_KEY, cameraMode() === 'behind' ? 'top' : 'behind'); view.cameraMode = cameraMode(); });
    // Difficulty: Easy, Normal, Hard, round again; the run in progress takes it at once (the next camp to wake).
    on('sdiff', () => { profile.difficulty = ((profile.difficulty ?? NORMAL) + 1) % DIFFICULTY.length; saveProfile(profile); state.difficulty = profile.difficulty; prev = state; });
    $('back').addEventListener('click', () => settingsScreen(from));
  };
  /** Graphics (gfx.ts): each setting a button that goes round its choices, in effect at once (anti-aliasing from the
   *  next launch); Reset puts them all back. */
  const graphicsScreen = (from: 'home' | 'pause', again = false) => {
    statsBtn.classList.add('hidden');
    const NAMES: Record<keyof Gfx, string> = { shadows: 'Shadows', shadowDist: 'Shadow distance', res: 'Resolution', fps: 'Frame rate cap', cover: 'Ground cover', particles: 'Particles', outline: 'Mob outlines', aa: 'Anti-aliasing' };
    const keys = Object.keys(NAMES) as (keyof Gfx)[];
    const now = (k: keyof Gfx) => (GFX_CHOICES[k] as readonly (readonly [unknown, string])[]).find(c => c[0] === GFX[k])?.[1] ?? '';
    show(`<h1>Graphics</h1><div class="scroll">${keys.map(k => `<button id="g_${k}" class="alt"><span>${NAMES[k]}: ${now(k)}</span></button>`).join('')}
      <small class="hint">Lower settings run cooler and last longer on a phone. Anti-aliasing changes the next time the game starts.</small>
      <button id="greset" class="alt">Reset to defaults</button><button id="back">Back</button></div>`, false, again);
    for (const k of keys) $(`g_${k}`).addEventListener('click', () => {
      const cs = GFX_CHOICES[k] as readonly (readonly [unknown, string])[], i = cs.findIndex(c => c[0] === GFX[k]);
      (GFX as unknown as Record<string, unknown>)[k] = cs[(i + 1) % cs.length][0];
      saveGfx(); view.applyGfx(); graphicsScreen(from, true);
    });
    $('greset').addEventListener('click', () => { Object.assign(GFX, GFX_DEFAULT); saveGfx(); view.applyGfx(); graphicsScreen(from, true); });
    $('back').addEventListener('click', () => settingsScreen(from));
  };
  /** Credits: everyone whose work is in the game. */
  const creditsScreen = (from: 'home' | 'pause') => {
    const who = (title: string, lines: string[]) => `<div class="credit"><h2>${title}</h2>${lines.map(l => `<p>${l}</p>`).join('')}</div>`;
    show(`<h1>Credits</h1>
      ${who('Models', ['KayKit by Kay Lousberg: Adventurers, Skeletons, Dungeon, Medieval Hexagon, Forest Nature, Resource Bits, Halloween Bits, Fantasy Weapons Bits (CC0)', 'Quaternius: goblin, Ultimate Animated Animals, Ultimate Animated Character Pack, Ultimate Monsters, Fantasy Props MegaKit, Ultimate Nature Pack, Easy Animated Enemy Pack, Nature Crops Pack, Animated Dinosaurs (CC0)'])}
      ${who('Sound', ['Kenney: Impact Sounds, RPG Audio', 'MedicineStorm: Medieval Weapon Sounds', 'StarNinjas, Almitory, EZduzziteh, qubodup, TinyWorlds, IgnasD, HaelDB, untamedpixels (OpenGameArt, CC0)'])}
      ${who('Music', ['Tsorthan Grove: Shades of a Forest, Moonlit Lullaby for the Lost, Moonlit Clouds, The Forest of No Memory, Lanterns in the Hollowed Forest, Pale Season, Mevalian Winter, Kingdom of Icereach, Sleep & Snow, Shores of Imagination, The Winged Forest', 'Umplix: Ambience of a Fallen Age, Haunted Memories', 'congusbongus: Cathedral in the Forest, Ancient Caverns, A Lurking Evil', 'Tozan: Caught in the Desert Plains, Jungle Sway 1, Kothari Forest Glade Area', 'Yoiyami: Sunset Plains, First Light Particles', 'SpringySpringo: Ambient/Loading Screen Music Pack', 'Spring Spring: Spring\'s Pastorales', 'The Oracle: Mists in the Elven Lands', 'Wolfgang_: At Home (Orchestral)', 'Holizna: Quiet Village', 'Sen: A Dreamy Forest', '1khaled_khalil1: Among Mountains', 'Paul Wortmann: Dark Cavern Ambient', 'Eldritch Grim: Lost in the Desert', 'NBJDLukasAbsolute: Merchants and Sea Salt', 'TAD: Unexplored (Orchestra)', 'DST: GrassLands Theme (OpenGameArt, CC0)'])}
      ${who('Icons', [`game-icons.net by ${ICON_AUTHORS.map(a => a[0].toUpperCase() + a.slice(1)).join(', ')} (CC BY 3.0)`])}
      ${who('Fonts', ['Marcellus by Astigmatic, Metamorphous by Sorkin Type, Spectral by Production Type, Alegreya Sans by Huerta Tipográfica (SIL Open Font License)'])}
      <button id="back">Back</button>`, true);
    $('back').addEventListener('click', () => settingsScreen(from));
  };
  /** Saving to GitHub: link a token (this device only), save now, or load GitHub's copy. */
  const githubScreen = (from: 'home' | 'pause', note = '') => {
    statsBtn.classList.add('hidden');
    const at = lastPushedAt(), when = at ? new Date(at).toLocaleString('en-GB', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }) : '';
    const linked = !!getToken();
    show(`<h1>Cloud save</h1>${linked
      ? `<div class="statlist"><span>Last saved</span><b>${when || '—'}</b></div><button id="gsave">Save now</button><button id="gload" class="alt">Load from GitHub</button><button id="gunlink" class="alt">Unlink</button>`
      : `<input id="gtoken" type="password" placeholder="GitHub token" autocomplete="off"><button id="glink">Link</button>`}
      ${note ? `<small class="hint">${note}</small>` : ''}<button id="back">Back</button>`);
    $('back').addEventListener('click', () => settingsScreen(from));
    const said: Record<SyncResult, string> = { saved: 'Saved', 'no-token': 'No token', 'bad-token': 'Token refused', failed: 'Couldn\'t reach GitHub' };
    if (!linked) {
      $('glink').addEventListener('click', async () => {
        const tok = ($('gtoken') as HTMLInputElement).value.trim();
        if (!tok) return;
        const ok = await checkToken(tok);
        if (ok !== 'ok') { githubScreen(from, ok === 'bad-token' ? 'Token refused' : ok === 'no-access' ? 'No write access to the repo' : 'Couldn\'t reach GitHub'); return; }
        setToken(tok);
        // GitHub already has a newer save (from another device): offer it rather than overwrite it.
        const remote = await pullBundle().catch(() => null);
        if (remote && isNewer(remote)) { githubScreen(from, 'GitHub has a newer save: Load from GitHub to use it'); return; }
        const r = await pushNow(true); githubScreen(from, said[r]);
      });
      return;
    }
    $('gsave').addEventListener('click', async () => { keepRun(); const r = await pushNow(true); githubScreen(from, said[r]); });
    $('gload').addEventListener('click', async () => {
      if (!confirmLoad) { confirmLoad = true; githubScreen(from, 'Tap again to replace this device\'s save'); return; }
      confirmLoad = false;
      const remote = await pullBundle().catch(() => null);
      if (!remote) { githubScreen(from, 'Nothing saved on GitHub yet'); return; }
      live = false; freezeStats(); applyBundle(remote); location.reload();
    });
    $('gunlink').addEventListener('click', () => { setToken(null); githubScreen(from); });
  };
  let confirmLoad = false;
  /** A character's cog: change their name or race, or delete them (asked again first). */
  const editCharacter = (r: ReturnType<typeof characters>[number], count: number, reload: () => void) => {
    const box = document.createElement('div'); box.className = 'confirm';
    const menu = () => {
      box.innerHTML = `<div><h2>${esc(nameOf(r))}</h2><button id="ename">Change name</button><button id="erace">Change race</button>${count > 1 ? '<button id="edel" class="danger">Delete character</button>' : ''}<button id="eno" class="alt">Cancel</button></div>`;
      box.querySelector('#eno')!.addEventListener('click', () => box.remove());
      box.querySelector('#ename')!.addEventListener('click', () => { box.remove(); askName(nameOf(r), r.cls, name => { if (r.active) { profile.name = name; saveProfile(profile); } else renameCharacter(r.id, name); title(true); }); });
      box.querySelector('#erace')!.addEventListener('click', () => { box.remove(); raceScreen(r.cls, r.race, race => {
        if (race !== r.race) { saveStats(); if (r.active) { if (race === 'human') delete profile.race; else profile.race = race; saveProfile(profile); } else changeRace(r.id, race); freezeStats(); location.reload(); } // (a reload, to load the new race's figure)
        else title(true);
      }); });
      box.querySelector('#edel')?.addEventListener('click', () => {
        box.innerHTML = `<div><h2>Delete ${esc(nameOf(r))}?</h2><button id="cyes" class="danger">Delete</button><button id="cno" class="alt">Cancel</button></div>`;
        box.querySelector('#cno')!.addEventListener('click', menu);
        box.querySelector('#cyes')!.addEventListener('click', () => { saveStats(); deleteCharacter(r.id); if (r.active) reload(); else { box.remove(); title(true); } });
      });
    };
    menu(); overlay.appendChild(box);
  };
  /** New character: pick a class (in alphabetical order, Steve 2026-12-15). */
  const classScreen = () => {
    const BLURB: Record<ClassId, string> = Object.fromEntries(CLASSES.map(c => [c, CLASS_UI[c].blurb])) as Record<ClassId, string>;
    show(`<h1>New character</h1><div class="classes">${OPEN_CLASSES.filter(c => racesFor(c).length).sort((a, b) => CLASS_NAMES[a].localeCompare(CLASS_NAMES[b])).map(c => `<button class="classpick alt" data-cls="${c}">${gameIcon(`cls_${c}`)}<b>${CLASS_NAMES[c]}</b><small>${BLURB[c]}</small></button>`).join('')}</div><button id="back" class="alt">Back</button>`);
    $('back').addEventListener('click', () => title());
    for (const el of overlay.querySelectorAll<HTMLElement>('.classpick')) el.addEventListener('click', () => raceScreen(el.dataset.cls as ClassId));
  };
  /** New character, then: a race (looks only). Also a character's cog's Change race: `now` their race, `pick` what to do
   *  with the new one. */
  const raceScreen = (cls: ClassId, now?: RaceId, pick?: (race: RaceId) => void) => {
    const tile = (r: RaceId) => {
      const ok = racesFor(cls).includes(r) || r === now, f = factionOf(r);
      return `<button class="racepick alt ${f}${ok ? '' : ' no'}${r === now ? ' now' : ''}" data-race="${r}"${ok ? '' : ' disabled'}>${HORDE_OPEN ? gameIcon(`faction_${f}`) : ''}<b>${RACE_NAMES[r]}</b><small>${ok ? RACE_BLURB[r] : `Can't be a ${CLASS_NAMES[cls]}`}</small></button>`;
    };
    const side = (f: Faction) => `<div class="side ${f}"><h2>${gameIcon(`faction_${f}`)}${FACTIONS[f].name}</h2>${FACTIONS[f].races.map(tile).join('')}</div>`;
    // (while the Horde is out of the game, no sides at all: the open races, two to a row, no emblems; Steve 2026-12-16)
    show(`<h1>Choose a race</h1>${HORDE_OPEN ? `<div class="races">${side('alliance')}${side('horde')}</div>` : `<div class="races one">${FACTIONS.alliance.races.map(tile).join('')}</div>`}<button id="back" class="alt">Back</button>`);
    $('back').addEventListener('click', () => pick ? title(true) : classScreen());
    for (const el of overlay.querySelectorAll<HTMLButtonElement>('.racepick:not(.no)')) el.addEventListener('click', () => pick ? pick(el.dataset.race as RaceId) : nameScreen(cls, el.dataset.race as RaceId));
  };
  /** New character, then: a name (a random one to start from; edit it, or roll another). */
  const nameScreen = (cls: ClassId, race: RaceId, name = randomName(cls)) => {
    show(`<h1>Name your ${race === 'human' ? '' : `${RACE_NAMES[race]} `}${CLASS_NAMES[cls]}</h1><div class="namerow"><input id="cname" maxlength="${NAME_MAX}" value="${esc(name)}" autocomplete="off" spellcheck="false" aria-label="Name"><button id="croll" class="alt" aria-label="Another name">${DICE_ICON}</button></div>
      <button id="cmake">Create</button><button id="back" class="alt">Back</button>`, false, true);
    const input = $('cname') as HTMLInputElement;
    $('croll').addEventListener('click', () => { input.value = randomName(cls, input.value); });
    $('back').addEventListener('click', () => raceScreen(cls));
    $('cmake').addEventListener('click', () => { saveStats(); newCharacter(cls, cleanName(input.value) || randomName(cls), race); session(PICK_KEY, null); freezeStats(); location.reload(); });
  };
  /** Change a name: a box over the screen, Save or Cancel. */
  const askName = (now: string, cls: ClassId, done: (name: string) => void) => {
    const box = document.createElement('div'); box.className = 'confirm';
    box.innerHTML = `<div><h2>Name</h2><div class="namerow"><input id="rname" maxlength="${NAME_MAX}" value="${esc(now)}" autocomplete="off" spellcheck="false" aria-label="Name"><button id="rroll" class="alt" aria-label="Another name">${DICE_ICON}</button></div><button id="rsave">Save</button><button id="rno" class="alt">Cancel</button></div>`;
    overlay.appendChild(box);
    const input = box.querySelector('input')!;
    box.querySelector('#rroll')!.addEventListener('click', () => { input.value = randomName(cls, input.value); });
    box.querySelector('#rno')!.addEventListener('click', () => box.remove());
    box.querySelector('#rsave')!.addEventListener('click', () => { const n = cleanName(input.value); box.remove(); if (n) done(n); });
  };
  onSync(() => {});
  checkAchievements(profile.level, profile.worn, profile.bags); // (those already reached by what was counted before: earned quietly)
  const saved = fitRun(loadRun());
  let home = false; try { home = sessionStorage.getItem('questfall-home') === '1'; } catch { /* storage unavailable */ }
  // (Enter world as another character: swapped in, the page reloaded, and in they go.)
  const enter = session(ENTER_KEY) === '1'; session(ENTER_KEY, null);
  // Opening the game takes you straight into the world as the character last played (Steve 2026-12-17): back into
  // their run, or a new one from their town. The character select only for a first-time player, or when this session
  // went to it (Change character on the pause menu).
  const played = (!newcomer && activeId() !== null) || profile.level > 1 || profile.xp > 0;
  if (enter) enterWorld(); else if (home || !played) title(); else if (saved) resumeRun(saved); else enterWorld();
  // The HUD's portrait: redrawn when what he wears or his style changes; tapping it opens the Character screen.
  let faceKey = '';
  const face = new Face($('facecv') as HTMLCanvasElement), gearIcons = new GearIcons({ feet: autoRunCv, hands: useCv });
  if (location.hash.includes('autotest')) (window as unknown as { __gearIcons: unknown }).__gearIcons = gearIcons;
  const refreshFace = () => {
    const k = `${state.style}|${Object.values(profile.worn).map(i => i?.id).join(',')}|${JSON.stringify(profile.mog ?? {})}`;
    if (k !== faceKey) { faceKey = k; face.dressAs(shownWorn(profile), state.style, figureOf(profile.cls, raceOf(profile)), profile.cls); gearIcons.dressAs(shownWorn(profile), state.style, figureOf(profile.cls, raceOf(profile)), profile.cls); }
    face.tick(); gearIcons.tick();
  };
  // The target frame, top middle: what you've targeted (its portrait, level coloured by how it compares with yours,
  // its name and health); a boss's and his escort's framed by a gold dragon, as WoW's elites.
  const tface = new TargetFace($('tgtcv') as HTMLCanvasElement);
  const tgtQuest = $('tgtquest'); tgtQuest.innerHTML = gameIcon('strike');
  let tgtKey = '';
  const drawTarget = (e: State['enemies'][number] | undefined) => {
    targetEl.hidden = !e || state.phase !== 'fight';
    if (!e) return;
    const k = `${e.id}|${e.type}`;
    if (k !== tgtKey && enemyReady(e.type)) { // (its portrait once its model's in)
      tgtKey = k;
      tface.show(e.type, () => enemyFigure(e.type), idleClip(e.type));
      tgtName.textContent = e.rare ?? e.named ?? ENEMY_NAMES[e.type];
      targetEl.classList.toggle('elite', e.camp === 0 || isBoss(e.type) || !!e.rare);
      targetEl.classList.toggle('rare', !!e.rare); // (a rare elite: the dragon in silver)
    }
    tgtQuest.hidden = !questMob(state, e); // (one you need for a quest: the quest sword over its portrait's top left, as by its health bar)
    const c = con(e.level, state.level);
    tgtLvl.textContent = c === 'skull' ? '??' : String(e.level); tgtLvl.className = `con ${c}`;
    tgtName.className = `${PASSIVE.includes(e.type) ? 'neutral' : `con ${c}`}${(e.rare ?? e.named ?? ENEMY_NAMES[e.type]).length > 13 ? ' long' : ''}`; // (its name in its level's colour, as the level: white in range, green below, red above; yellow for those that leave you be, as WoW's)
    tgtFill.style.width = `${Math.max(0, e.hp / e.maxHp) * 100}%`;
    tgtHp.textContent = `${Math.max(0, Math.ceil(e.hp))} / ${e.maxHp}`;
    // Its debuffs under its health, as over its bar (Rend, Sunder Armour; the Archer's Poison Sting, Hunter's Mark).
    const db = view.debuffsOf(e.id), dk = `${db.join()}|${mods(state).weapon}`;
    if (dk !== tgtDebuffs) { tgtDebuffs = dk; $('tdebuffs').innerHTML = db.map(debuffIcon).join(''); } // (the Archer's and Mage's: their buttons' glyphs)
    tface.tick();
  };
  let tgtDebuffs = '';
  /** A debuff's icon (the Archer's and Mage's: their buttons' glyphs). */
  const debuffIcon = (id: string) => ARCHER_GLYPH[id as AbilityId] && !PAINTED_ONE.has(id as AbilityId) ? `<i class="dbg">${iconFor(id as AbilityId)}</i>` : `<img src="${ABILITY_ICON(id as AbilityId, mods(state).weapon)}" alt="">`;
  // Nameplates over enemies' heads, as Classic WoW's (Steve 2026-12-18: "the health plate of the enemies you're
  // targeting, just like WoW"; then, from a WoW clip, every enemy nearby, unless Settings → Interface → Nameplates says
  // target only): its name, a red health bar (yellow for those that leave you be) and its level in a box on the right,
  // where its own little bar was; the quest sword on the left for one the quest wants; a
  // caster's spell winding up in a cast bar under it; and its debuffs under that (Steve 2026-12-19). Your target's is lit (gold name, full strength), the others dimmed.
  type Plate = { el: HTMLElement; nm: HTMLElement; fill: HTMLElement; lv: HTMLElement; q: HTMLElement; cb: HTMLElement; cbFill: HTMLElement; cbName: HTMLElement; db: HTMLElement; key: string; dbKey: string; cast: string };
  const platesEl = $('plates'), plates: Plate[] = [];
  const newPlate = (): Plate => {
    const el = document.createElement('div');
    el.className = 'plate';
    el.innerHTML = `<span class="db"></span><span class="nm"></span><div class="pb"><i></i></div><b class="lv"></b><i class="q">${gameIcon('strike')}</i><div class="cb"><i></i><span></span></div>`;
    platesEl.append(el);
    const q = <T extends HTMLElement>(sel: string) => el.querySelector<T>(sel)!;
    return { el, nm: q('.nm'), fill: q('.pb i'), lv: q('.lv'), q: q('.q'), cb: q('.cb'), cbFill: q('.cb i'), cbName: q('.cb span'), db: q('.db'), key: '', dbKey: '', cast: '' };
  };
  /** Casters whose spell was broken off (the 'interrupted' event), and when (the tick): their cast bar shows
   *  "Interrupted" a moment (PLATES.broken s of game time). */
  const broken = new Map<number, number>();
  const drawPlates = (tgt: State['enemies'][number] | undefined) => {
    const me = state.player.pos;
    for (const [id, t] of broken) if ((state.tick - t) * TICK > PLATES.broken) broken.delete(id);
    const up = (e: State['enemies'][number]) => e.state !== 'dead' && e.state !== 'lying' && e.state !== 'spawn';
    const near = state.phase !== 'fight' ? [] : state.enemies
      .filter(e => up(e) && (e === tgt || (platesAll() && Math.hypot(e.pos.x - me.x, e.pos.z - me.z) < PLATES.range)))
      .map(e => ({ e, d: e === tgt ? -1 : Math.hypot(e.pos.x - me.x, e.pos.z - me.z) })).sort((x, y) => x.d - y.d).slice(0, PLATES.most);
    const shown: { e: State['enemies'][number]; at: { x: number; y: number } }[] = [];
    // Stacked as WoW's: nearest (your target first) where it stands, each further one lifted clear of those placed.
    const placed: { x: number; t: number; b: number }[] = [];
    for (const { e } of near) {
      const at = view.plateAt(e.id);
      if (!at) continue;
      const tall = PLATES.above + (casting(e) || broken.has(e.id) ? PLATES.cast : PLATES.below) + (view.debuffsOf(e.id).length ? PLATES.debuffs : 0);
      for (let moved = true; moved;) {
        moved = false;
        for (const r of placed) if (Math.abs(r.x - at.x) < PLATES.wide && at.y + tall - PLATES.above > r.t && at.y - PLATES.above < r.b) { at.y = r.t - tall + PLATES.above - 1; moved = true; }
      }
      placed.push({ x: at.x, t: at.y - PLATES.above, b: at.y + tall - PLATES.above });
      shown.push({ e, at });
    }
    view.setPlated(shown.map(o => o.e.id));
    while (plates.length < shown.length) plates.push(newPlate());
    plates.forEach((pl, i) => {
      const o = shown[i];
      pl.el.hidden = !o;
      if (!o) return;
      const { e, at } = o, c = con(e.level, state.level), name = e.rare ?? e.named ?? ENEMY_NAMES[e.type], k = `${e.id}|${name}|${e.level}|${c}|${e === tgt}`;
      if (k !== pl.key) {
        pl.key = k; pl.nm.textContent = name;
        pl.lv.className = `lv ${c}`; pl.lv.innerHTML = c === 'skull' ? gameIcon('skull') : String(e.level);
        pl.el.classList.toggle('neutral', PASSIVE.includes(e.type));
        pl.el.classList.toggle('elite', !e.rare && (e.camp === 0 || isBoss(e.type))); pl.el.classList.toggle('rare', !!e.rare);
        pl.el.classList.toggle('tgt', e === tgt);
      }
      pl.q.hidden = !questMob(state, e);
      pl.fill.style.width = `${Math.max(0, e.hp / e.maxHp) * 100}%`;
      // Its debuffs under it (under its cast bar while it casts), your target's too.
      const db = view.debuffsOf(e.id), dk = `${db.join()}|${mods(state).weapon}`;
      if (dk !== pl.dbKey) { pl.dbKey = dk; pl.db.innerHTML = db.map(debuffIcon).join(''); }
      // Its cast bar: the spell filling as it winds up; "Interrupted" in red when it's broken off.
      const spell = spellOf(e.type), cast = casting(e) ? 'on' : broken.has(e.id) ? 'off' : '';
      if (cast !== pl.cast) { pl.cast = cast; pl.cb.className = `cb ${cast}`; pl.el.classList.toggle('casting', !!cast); pl.cbName.textContent = cast === 'off' ? 'Interrupted' : spell ?? ''; }
      if (cast === 'on') pl.cbFill.style.width = `${Math.min(1, Math.max(0, 1 - e.t / e.castT!)) * 100}%`;
      pl.el.style.zIndex = e === tgt ? '3' : '2';
      pl.el.style.transform = `translate(${Math.round(at.x - 46)}px, ${Math.round(at.y - 4)}px)`;
    });
  };
  $('face').addEventListener('click', () => {
    if (paused || state.phase !== 'fight') return;
    paused = true; keepRun(); void pushNow();
    characterScreen('pause');
  });
  // The bag, above the Hearthstone (Steve, 2026-12-18): the inventory, on a screen of its own.
  bagBtn.addEventListener('pointerdown', e => e.preventDefault());
  holdTip(bagBtn, () => { const t = profile.bags ?? 0, free = bagSize(profile) - profile.bag.length;
    return `<div class="head"><div class="ic bagic">${bagImg(t)}</div><div><h3>${t ? BAG.bags[t - 1].name : BAG.start}</h3><small>${bagSize(profile)} slot bag</small></div></div>`
      + `<div class="row"><span>${profile.bag.length} / ${bagSize(profile)} used</span><span${free <= 0 ? ' class="nouse"' : ''}>${free} free</span></div>`
      + (nextBag(profile) ? '<p class="what">Bigger bags are sold at the market.</p>' : ''); },
    () => { if (paused || state.phase !== 'fight') return; unlockAudio(); paused = true; keepRun(); void pushNow(); sfx.pick(); bagScreen('pause'); });
  pauseBtn.addEventListener('click', () => {
    if (paused) return;
    paused = true;
    keepRun(); void pushNow();
    pauseMenu();
  });
  function resumeGame() { overlay.classList.remove('on', 'page'); inRun = false; charFrom = 'home'; paused = false; last = performance.now(); }
  /** The Guide (pause menu; Steve 2026-12-18): what level to be for each zone, lowest first: its mobs' levels (`zoneBand`, on your Difficulty), its
   *  settlement under it; the zones for your level lit, the quests' zone marked. */
  function guideScreen() {
    const lv = state.level, rows = (Object.keys(ZONE_LEVEL) as (keyof typeof ZONE_LEVEL)[]).filter(k => (ZONES as string[]).includes(k))
      .sort((a, b) => ZONE_LEVEL[a] - ZONE_LEVEL[b]).map(k => {
        const { from, to } = zoneBand(k, state.difficulty), here = lv >= from && lv <= to, past = lv > to;
        return `<div class="gz${here ? ' now' : past ? ' past' : ''}">${zoneIcon(k)}<span class="gzt"><b>${BIOME_LABEL[k]}</b><span>${SETTLEMENT_NAME[k]}${k === state.questZone ? ' · <em>your quests</em>' : ''}</span></span><span class="gzl">${from}–${to}</span></div>`;
      }).join('');
    show(`<h1>Guide</h1><h2 class="gh">Zone levels</h2><p class="gnote">The level to be for each zone's quests. You're level ${lv}.</p><div class="guide">${rows}</div><button id="back">Back</button>`, true);
    $('back').addEventListener('click', pauseMenu);
  }
  function pauseMenu() {
    show(`<button id="mute" class="corner" aria-label="${isMuted() ? 'Unmute' : 'Mute'}">${SPEAKER(isMuted())}</button><h1>Paused</h1>
      <button id="pguide" class="alt">Guide</button>
      <button id="pstats" class="alt">Settings</button>
      <button id="quit" class="alt">Save and quit</button>
      <button id="resume">Close</button>`); // (Close at the foot, back to the game, as WoW's Return to Game; Steve 2026-12-17)
    $('mute').addEventListener('click', toggleMute);
    $('pguide').addEventListener('click', guideScreen);
    $('pstats').addEventListener('click', () => settingsScreen('pause'));
    $('resume').addEventListener('click', resumeGame);
    // Quit: logging out, as WoW's. Nothing ends: the world's kept just as it is (where he is, his quests) and it's to
    // the character select; Enter world carries on from there (Steve 2026-12-17: no runs).
    $('quit').addEventListener('click', () => { inRun = false; charFrom = 'home'; keepRun(); absorb(profile, state); void pushNow(); live = false; atHome(true); title(); });
  }
  // Pause by itself when the app goes to the background.
  // Leaving the app: everything's saved here and sent to GitHub.
  document.addEventListener('visibilitychange', () => {
    saveStats();
    hushAudio(document.hidden); // (no music playing on in the background)
    if (!document.hidden) {
      void checkVersion();
      if (autoPaused && live && !fighting()) { overlay.classList.remove('on', 'page'); document.body.classList.remove('menu'); inRun = false; charFrom = 'home'; paused = false; last = performance.now(); }
      autoPaused = false;
      return;
    }
    if (!paused) { paused = true; autoPaused = true; pauseMenu(); }
    keepRun(); void pushNow();
  });
  /** Back from the background (a phone keeps the old page alive, so it never reloads by itself): if a newer version
   *  has been deployed since, reload into it. The run was saved on the way out and carries on, paused. */
  const checkVersion = async () => {
    if (!import.meta.env.PROD || !location.protocol.startsWith('http')) return;
    try {
      const res = await fetch(`version.txt?t=${Date.now()}`, { cache: 'no-store' });
      const v = res.ok ? (await res.text()).trim() : '';
      if (v && v !== __BUILT_AT__) { if (live) updateReady = true; else { keepRun(); location.reload(); } }
    } catch { /* offline: carry on */ }
  };
  setInterval(() => { if (paused && !document.hidden) void checkVersion(); }, 120000); // (and now and then on a menu)
  setInterval(saveStats, 5000);
  setInterval(() => { if (!paused) keepRun(); }, 10000);

  // Fallen, as WoW: the run goes on. Release Spirit (a ghost at the zone's graveyard), run back to the corpse and
  // Resurrect by it (the box over the screen's middle, driven by the state each frame).
  const died = () => {
    questCard.hidden = true;
    trackDeath();
    setTimeout(keepRun, 0);
  };

  // Quit: the character's progress is kept (their level, gear and quests handed in), the zone they were in isn't;
  // straight to the character select, no summary (there's no run to sum up).

  let last = performance.now();
  let skipFlight = false;
  let goal: ReturnType<typeof objective> = null, goalAt = 0, goalQuest = '';
  // The frame-rate counter (Settings → Frame rate): frames a second over each half second, and the resolution the
  // adaptive scaling has settled on (a slow phone drops resolution before it drops frames).
  let fpsN = 0, fpsT = performance.now();
  let budget = 0, lastNow = performance.now();
  const frame = (now: number) => {
    // The frame-rate cap (Settings → Graphics): skip screen refreshes until a frame's worth of time has gone by.
    const gap = 1000 / GFX.fps; budget = Math.min(budget + now - lastNow, gap * 2); lastNow = now;
    if (budget < gap - 2) { requestAnimationFrame(frame); return; }
    budget = Math.max(0, budget - gap);
    if (fpsOn() && ++fpsN && now - fpsT >= 500) { fpsEl.textContent = `${Math.round(fpsN * 1000 / (now - fpsT))} fps · ${view.renderer.getPixelRatio().toFixed(2)}×`; fpsN = 0; fpsT = now; }
    const realDt = Math.min(0.05, (now - last) / 1000);
    last = now;
    let animDt = 0;
    if (!paused) {
      if (hitstop > 0) hitstop -= realDt;
      else {
        const scale = slowmo > 0 ? SLOWMO.scale : 1;
        slowmo = Math.max(0, slowmo - realDt);
        acc += realDt * scale; animDt = realDt * scale;
        if (state.phase === 'fight') { runTime += realDt; trackTime(realDt); }
        while (acc >= TICK) {
          prev = state;
          const inp = toWorld(controls.read());
          inp.bagFull = profile.bag.length >= bagSize(profile); inp.bagRoom = Math.max(0, bagSize(profile) - profile.bag.length); // (gear looted past it stays in the body) // (a quest's reward then lands at your feet, and loot stays on the ground)
          if (pendingAbandon !== null) { inp.abandon = pendingAbandon; pendingAbandon = null; }
          if (pendingTalk !== null) { inp.talk = pendingTalk; inp.pick = pendingPick; pendingTalk = null; pendingPick = 0; }
          if (pendingHearth) { inp.hearth = true; pendingHearth = false; }
          if (pendingHome) { inp.setHome = true; pendingHome = false; }
          if (pendingFly) { inp.fly = pendingFly; pendingFly = null; }
          if (skipFlight && state.player.flight) state.player.flight.d = 1e9; else if (skipFlight && !inp.fly) skipFlight = false; // (#autotest's __fly: each leg done at once)
          if (pendingTame) { inp.tame = pendingTame; pendingTame = null; }
          if (pendingRelease) { inp.release = true; pendingRelease = false; }
          if (pendingRevive) { inp.revive = true; pendingRevive = false; }
          if (pendingLoot) { inp.loot = true; pendingLoot = false; }
          const r = step(state, inp);
          state = r.state;
          acc -= TICK;
          view.impacts(prev, state);
          track(r.events, prev);
          if (r.events.length) for (const a of checkAchievements(state.level, profile.worn, profile.bags)) achieved(a);
          // An attack made (an ability, or a swing of auto attack) ends auto-run (Steve 2026-12-18), as stopping to fight does.
          if (controls.autoRun && r.events.some(e => e.type === 'ability' || e.type === 'swing' || (e.type === 'shot' && e.mine))) controls.setAutoRun(false); // (a ranged class's shots too)
          const fx = view.handle(r.events, state);
          if (fx.slowmo) slowmo = SLOWMO.time;
          for (const e of r.events) {
            if (e.type === 'die') died();
            if (e.type === 'interrupted') broken.set(e.id, state.tick);
            if (e.type === 'coin') { profile.gold = (profile.gold ?? 0) + e.amount; saveProfile(profile); feed(money(e.amount)); }
            if (e.type === 'pickup') feed(`<span class="${e.item.rarity ?? 'green'}">[${esc(e.item.name)}]</span>`);
            if (e.type === 'ability') { pressedUntil[e.id] = performance.now() + PRESS_SHOW_MS; abilityBtn[e.id]?.classList.remove('fresh', 'rankup'); } // (used before its glow has faded: it goes at once)
            if (e.type === 'hurt') { document.body.classList.remove('hurt'); void document.body.offsetWidth; document.body.classList.add('hurt'); }
            if (e.type === 'levelUp') {
              // The ding: a big banner, a golden flash over the screen and a moment of slow motion.
              const opened = ZONES.filter(k => ZONE_LEVEL[k as keyof typeof ZONE_LEVEL] === e.level); // (a zone whose quests start at this level: ZONE_LEVEL)
              const point = pointsAt(e.level) > pointsAt(e.level - 1); // (a point every level from TALENT_LEVEL)
              showBanner(`Level ${e.level}`, opened.length ? `Quests now in ${opened.map(k => BIOME_LABEL[k]).join(', ')}` : point ? 'Talent point gained' : 'Level up!');
              document.body.classList.remove('ding'); void document.body.offsetWidth; document.body.classList.add('ding');
              slowmo = Math.max(slowmo, 0.5); profile.level = state.level; profile.xp = state.xp; saveProfile(profile);
              learnQueue.push(...learnedAt(e.level));
              if (!profile.talentCard && pointsAt(e.level) > 0) { const c = talentsCard(); if (c) learnQueue.push(c); } }
            if (e.type === 'chest') showBanner('Treasure chest', e.item.rarity === 'blue' ? `<span class="blue">${esc(e.item.name)}</span>` : `<span style="color:#3ee03a">${esc(e.item.name)}</span>`);
            if (e.type === 'tamed') { profile.pet = e.family; saveProfile(profile); sfx.learn(); showBanner(`${PET_FAMILIES[e.family].name} ${PET_FAMILIES[e.family].demon ? 'bound' : 'tamed'}`, PET_FAMILIES[e.family].trait); setTimeout(keepRun, 0); }
            if (e.type === 'release') { sfx.release(); setTimeout(keepRun, 0); }
            if (e.type === 'revive') { sfx.revive(); showBanner('Resurrected'); setTimeout(keepRun, 0); }
            if (e.type === 'petDown') showBanner('Your pet has fallen', 'It gets up once the fight is over');
            if (e.type === 'questDone' && e.id === 'trainer') setTimeout(() => { if (!paused) { paused = true; sfx.talk(); inRun = true; trainerScreen(); } }, 900); // (then straight on to training)
            if (e.type === 'questDone') {
              profile.recent = structuredClone(state.recent); saveProfile(profile); // (the quests handed in per zone, kept with the character)
              setTimeout(() => { keepRun(); void pushNow(); }, 0); // (once this tick's state is in)
              if (e.coin) { profile.gold = (profile.gold ?? 0) + e.coin; saveProfile(profile); } // (its coins: MONEY.quest)
              showBanner('Quest complete', `+${e.xp} XP${e.coin ? ` · ${money(e.coin)}` : ''}`);
              // (A follow-up from them straight away: their ! is back.)
              const g = state.givers[e.giver];
              if (g?.status === 'offer') setTimeout(() => showBanner('More work', `${questDef(state, g.quest).name} · from the same giver`), 2200);
            }
            // (All three handed in: the quests have moved on; the flight master knows where.)
            if (e.type === 'questsMoved') setTimeout(() => showBanner(`A letter for ${SETTLEMENT_NAME[e.to as WildKind] ?? BIOME_LABEL[e.to]}`, `${BIOME_LABEL[e.to]} · take it there for +${e.xp} XP`), 2200);
            if (e.type === 'crumb') { setTimeout(() => showBanner(`Letter delivered: ${e.name}`, `+${e.xp} XP · ${QUEST.bonus}× quest XP in ${BIOME_LABEL[e.to]}`), 2600); setTimeout(keepRun, 0); }
            if ((e.type === 'drop' || e.type === 'bodyDrop') && e.item.rarity === 'epic') { showBanner(`<span class="epic">${esc(e.item.name)}</span>`, 'Epic!'); document.body.classList.remove('ding'); void document.body.offsetWidth; document.body.classList.add('ding'); }
            if (e.type === 'flightPath') { showBanner(`${e.name} flight path discovered`); sfx.learn(); profile.recent = structuredClone(state.recent); saveProfile(profile); setTimeout(keepRun, 0); }
            if (e.type === 'discover') { showBanner(`Discovered: ${e.name}`, `+${e.xp} XP`); sfx.learn(); profile.recent = structuredClone(state.recent); saveProfile(profile); setTimeout(keepRun, 0); }
            if (e.type === 'explored') setTimeout(() => showBanner(`${BIOME_LABEL[e.zone]} explored`, 'Every place found'), 2200);
            if (e.type === 'questAccept') { const q = questDef(state, e.id), g = state.givers[e.giver]; profile.recent = structuredClone(state.recent); saveProfile(profile); showBanner(q.name, `${askLine(q, g)} · ${BIOME_LABEL[aboutZone(g)]}`); setTimeout(keepRun, 0); }
            if (e.type === 'questLogFull') showErr(`Your quest log is full (${QUEST.log})`);
            if (e.type === 'questAbandon') { showBanner('Quest abandoned', questDef(state, e.id).name); setTimeout(keepRun, 0); }
            if (e.type === 'questReady') { const q = questDef(state, e.id); showBanner(q.kind === 'boss' ? `${bossName(lastBoss)} slain!` : q.name, 'Objectives complete'); }
            if (e.type === 'hearth' && !e.on) { castbar.classList.add('stopped'); castbar.querySelector('span')!.textContent = 'Interrupted'; setTimeout(() => { castbar.classList.remove('stopped'); castbar.querySelector('span')!.textContent = 'Hearthstone'; }, 900); }
            if (e.type === 'flew') {
              profile.townSeed = state.townSeed; profile.recent = structuredClone(state.recent); saveProfile(profile); // (a new town kept from now on; the zone flown to remembered)
              if (e.shift) {
                // Walked through a pass, or over the edge on the gryphon: the next zone was got ready on the way, so it's
                // only swapped in, and you go on without a break (Steve 2026-12-17: "remove loading screens between
                // zones"); its name comes up as WoW's does.
                view.reset(state, e.shift); prev = state; acc = Math.min(acc, TICK);
                showBanner(esc(placeNow()), e.walked ? 'Entering' : 'Flying over');
                setTimeout(keepRun, 0); if (e.walked) cityCards();
                break;
              }
              // Another zone: its loading screen while it's laid out and its scenery comes in round you.
              const fade = $('fade'); fade.innerHTML = loadingScreen(esc(placeNow())); fade.classList.add('on'); paused = true; prev = state;
              acc = 0; setTimeout(() => { view.reset(state); void Promise.all([view.prepare(state), new Promise(r => setTimeout(r, 400))]).then(() => { fade.classList.remove('on'); paused = false; last = performance.now(); setTimeout(keepRun, 0); cityCards(); }); }, 250);
              break;
            }
            if (e.type === 'homeSet') { showBanner(`${e.name} is now your home`); sfx.learn(); profile.recent = structuredClone(state.recent); saveProfile(profile); setTimeout(keepRun, 0); }
            if (e.type === 'hearthed') {
              // Home: its loading screen a moment while the town comes in round you.
              const fade = $('fade'); fade.innerHTML = loadingScreen(esc(placeNow())); fade.classList.add('on'); paused = true;
              void Promise.all([view.prepare(state), new Promise(r => setTimeout(r, 350))]).then(() => { fade.classList.remove('on'); paused = false; last = performance.now(); setTimeout(keepRun, 0); });
            }
            if (e.type === 'cave') {
              // Walked into somewhere new: its name, and what kind of place it is.
              showBanner(e.name, e.label);
              const k = hereKind(state);
              if (e.left && !profile.questNudged && k !== 'town' && !questsOn(state) && state.givers.some(g => g.status === 'offer' && g.where === k)) learnQueue.push(questNudge());
            }
            if (learnQueue.length && !learnOpen && !learnSoon) { learnSoon = true; setTimeout(() => { learnSoon = false; showLearned(); }, 700); } // (after the ding's moment)
            if (e.type === 'noRage') { const b = abilityBtn[e.id]; b.classList.remove('nope'); void b.offsetWidth; b.classList.add('nope'); setTimeout(() => b.classList.remove('nope'), 300); } // (taken off after its shake: left on, it overrode the glow's pulse for good)
            if (e.type === 'bagFull') showBanner('Bag full');
            if (e.type === 'pickup') {
              setTimeout(keepRun, 0); // (so a closed app can't hand the same item over twice)
              const where = addItem(profile, e.item);
              if (where === 'lost') { runLost++; showBanner('Bag full'); }
              if (where === 'worn') applyGear(true); // an empty slot: on it goes, working at once
            }
            if (e.type === 'swapStyle') { profile.style = e.style; saveProfile(profile); view.dress(shownWorn(profile), e.style); }
            if (e.type === 'bossDown') lastBoss = e.boss;
            if (e.type === 'bossRises') showBanner(`${bossName(state.enemies.find(x => x.id === e.id)?.type ?? 'chieftain')} rises!`);
          }
          if (fx.hitstop > 0) { hitstop = fx.hitstop; acc = Math.min(acc, TICK * 0.5); break; }
        }
      }
    }
    keepMap(now);
    // Nothing to draw behind the menu screens (they're opaque).
    if (!(paused && document.body.classList.contains('menu'))) view.render(prev, state, Math.min(1, acc / TICK), animDt, realDt);
    // The music of the zone you're in, its settlement included (a cave or crypt inside it has its own; none on the home
    // screen; quieter while paused or fallen).
    const home = document.body.classList.contains('menu');
    setMusic(home ? null : state.place === 'cave' || state.place === 'crypt' ? state.place : zoneKind(state.worldSeed) as Ground, paused || state.phase !== 'fight');
    setAmbience(home ? null : groundOf(state.place), home ? { fire: Infinity, church: Infinity } : nearSounds(), home ? false : paused || state.phase !== 'fight', home); // (on the home screens, only a fire crackling softly)
    // HUD.
    const p = state.player, hp = Math.max(0, p.hp);
    hpFill.style.width = `${hp / p.maxHp * 100}%`; hpText.textContent = `${Math.ceil(hp)} / ${p.maxHp}`;
    hpFill.parentElement!.classList.toggle('low', hp < p.maxHp * 0.3);
    // The Hunter's pet: its family's icon and its health under hers (greyed while it's fallen).
    const pet = state.pet, pf = $('petframe');
    pf.hidden = !pet;
    if (pet) {
      if (pf.dataset.fam !== pet.family) { pf.dataset.fam = pet.family; pf.querySelector('.pi')!.innerHTML = gameIcon(`pet_${pet.family}`); }
      $('petfill').style.width = `${Math.max(0, pet.hp) / pet.maxHp * 100}%`; pf.classList.toggle('down', pet.state === 'down');
    }
    lvl.textContent = String(state.level); refreshFace(); $('pname').textContent = nameOf(profile);
    bagBtn.classList.toggle('dot', hasNews(profile)); showBag(); // (something new in the bag: a dot on it, as the portrait had before the bag had its own screen)
    xpFill.style.width = `${state.xp / xpToNext(state.level) * 100}%`;
    // The quest log, and what each giver has over their head.
    drawQuests();
    const marks: GiverMark[] = Array(GIVER_SPOTS).fill(null);
    const glyphOf = (g: Giver): GiverMark => g.quest === 'trainer' && g.status === 'done' ? null : g.status === 'offer' ? '!' : g.status === 'done' ? '?' : g.status === 'taken' ? 'grey?' : null;
    state.givers.forEach((g, k) => { if (giverHere(state, k) && !awayAt(g)) marks[g.at ?? k] = glyphOf(g); });
    view.giverMarks(marks);
    view.flightNew(!knowsPath(state, hereKind(state))); // (a flight master with a path to teach you: his wing green, as WoW's)
    // The buildings you can use here glow softly (your trainer, the smith, the merchant: only with something in your bag
    // to sell, or a bag you can buy now; the trainer only with something to train that you can afford, or a talent point
    // to spend; Steve, 2026-12-18).
    // A tavern glows too while it isn't your home (Steve 2026-12-18: you can make it so).
    view.usableBuildings([...new Set([trainWorthIt() ? trainer() : null, smithy(), shopWorthIt() ? merchant() : null, homeOf(state) !== hereKind(state) ? tavern() : null])].filter(b => !!b));
    // Those out in the zone by its landmarks (a delivery's someone, and the quests they give), their marks over them.
    view.contacts(state.givers.flatMap((g, k) => { const m = awayAt(g); return m && giverHere(state, k) ? [{ giver: k, at: giverAt(state, k), look: contactOf(g.where, m).look, mark: glyphOf(g) }] : []; }));
    // The Hearthstone: out of town; its cast bar while casting.
    hearthBtn.classList.toggle('hidden', !!p.flight); // (shown everywhere, its home town too; not on the gryphon)
    if (state.phase !== 'fight') hearthBtn.classList.add('hidden'); // (not as a ghost)
    bagBtn.classList.toggle('hidden', !!p.flight || state.phase !== 'fight'); // (the bags, above it: likewise)
    lootBtn.classList.toggle('hidden', !canLoot(state)); // (by a body with quest items in it, or a quest's thing)
    { const n = nodeNear(state), use = !!n && questDef(state, n.quest).kind === 'use' && !state.enemies.some(e => e.state === 'dead' && (e.loot?.length || e.items?.length) && Math.hypot(e.pos.x - p.pos.x, e.pos.z - p.pos.z) <= CORPSE.reach);
      if (lootBtn.dataset.use !== String(use)) { lootBtn.dataset.use = String(use); if (use) lootBtn.replaceChildren(useCv); else lootBtn.innerHTML = bagImg(profile.bags ?? 0); lootBtn.classList.toggle('use', use); lootBtn.setAttribute('aria-label', use ? 'Use' : 'Loot'); } }
    hearthBtn.classList.toggle('casting', p.hearthT > 0);
    // Auto-run stops on falling, and on landing somewhere new (a flight, the Hearthstone).
    if (controls.autoRun && (state.phase === 'dead' || state.worldSeed !== autoRunSeed)) controls.setAutoRun(false);
    autoRunSeed = state.worldSeed;
    autoRunBtn.classList.toggle('hidden', state.phase === 'dead');
    // Fallen: Release Spirit; a ghost (the world grey, as WoW's) by its corpse: Resurrect.
    { const dead = state.phase === 'dead', ghost = state.phase === 'ghost', near = ghost && canRevive(state);
      document.body.classList.toggle('fallen', dead); document.body.classList.toggle('ghost', ghost);
      const want = dead ? 'release' : near ? 'revive' : '';
      if (deathBox.dataset.kind !== want) {
        deathBox.dataset.kind = want; deathBox.hidden = !want;
        deathBox.innerHTML = dead ? '<p>You died.</p><button>Release Spirit</button>' : near ? '<p>Resurrect now?</p><button>Resurrect</button>' : '';
      } }
    castbar.classList.toggle('on', p.hearthT > 0 || castbar.classList.contains('stopped'));
    if (p.hearthT > 0) {
      (castbar.firstElementChild as HTMLElement).style.width = `${(1 - p.hearthT / HEARTH.cast) * 100}%`;
      const to = castbar.querySelector('b')!, where = homeTown(state).name; // (where it'll take you, under the bar)
      if (to.textContent !== where) to.textContent = where;
    }
    // The abilities: learned ones shown (by level), greyed without the rage or on the global cooldown, Charge's and
    // Thunder Clap's cooldowns sweeping round; Overpower and Execute only while they can be used; dim out of range.
    const m0 = mods(state), tgt = state.enemies.find(e => e.id === p.target && e.state !== 'dead');
    // The swing timer under the rage bar: a thin white line filling to the next main-hand swing while auto attack is on a target.
    const swinging = p.auto && !!tgt;
    swingBar.classList.toggle('on', swinging);
    if (swinging) swingFill.style.width = `${(1 - Math.min(1, isRanged(CLS) ? p.shotT / m0.shotTime : p.swingT / m0.swingTime)) * 100}%`; // (the Archer's: to her next Auto Shot)
    placeArc(MY_ARC.filter(id => m0.knows(id)), (CLS === 'knight' && !m0.knows('charge'))); // (the fan widens as you learn more; Heroic Strike big till Charge)
    if (m0.weapon !== iconWeapon) { iconWeapon = m0.weapon; dressButtons(iconWeapon); view.rendIcon(iconWeapon); } // (icons for the weapon in hand)
    // A move just learned pops into the arc with a gold burst, then keeps a soft glow till it's first used (Steve,
    // 2026-12-18: so you see it's been added). Held back while a card or menu covers the buttons, so it's seen.
    // A new rank of a move already known (Steve, 2026-12-18: "have it glow also"): it swells with the same gold ring
    // where it stands, and glows the same till used.
    const knownNow = MY_IDS.filter(id => m0.knows(id)), rankNow = new Map(knownNow.map(id => [id, state.ranks?.[ownMove(CLS, id)] ?? 1]));
    if (knownBefore) for (const id of knownNow) {
      if (!knownBefore.has(id)) freshQueue.set(id, 'fresh');
      else if (rankNow.get(id)! > (rankBefore.get(id) ?? 1) && !freshQueue.has(id)) freshQueue.set(id, 'rankup');
    }
    knownBefore = new Set(knownNow); rankBefore = rankNow;
    if (freshQueue.size && !paused && state.phase === 'fight' && !document.body.classList.contains('menu')) {
      for (const [id, how] of freshQueue) { const b = abilityBtn[id]; b.classList.remove('fresh', 'rankup'); void b.offsetWidth; b.classList.add(how); }
      sfx.learn(); buzz([10, 30, 20]); freshQueue.clear();
    }
    for (const id of MY_IDS) {
      const b = abilityBtn[id], known = m0.knows(id);
      const base = TWIN[id] ?? id; // (a twin class's move: its Warrior's or Hunter's rules)
      const usable = base === 'overpower' ? p.overpowerT > 0 : base === 'rapidfire' ? p.rapidT > 0 : base === 'execute' || base === 'killshot' ? !!tgt && tgt.hp <= tgt.maxHp * ABILITIES.execute.below : base === 'pummel' || base === 'scatter' ? !!tgt && casting(tgt) : true;
      b.classList.toggle('hidden', !known || (MY_POPS.includes(id) && !usable));
      if (!known) continue;
      const cd = base === 'charge' ? p.chargeCd / m0.chargeCd : base === 'thunderclap' ? p.clapCd / ABILITIES.thunderclap.cooldown : base === 'concussive' ? p.chargeCd / m0.concCd : 0;
      const gcd = p.gcd / GCD;
      b.style.setProperty('--cd', String(Math.max(cd, gcd)));
      b.classList.toggle('cooling', cd > 0 || gcd > 0);
      // Lit only with the rage and an enemy in range. Else (Steve 2026-12-18): grey with nothing in range; red when what
      // you're targeting is in range but you're short of rage (energy, mana).
      const inRange = inRangeFor(state, id), short = p.rage < m0.cost(id);
      b.classList.toggle('short', inRange && short && !!tgt);
      b.classList.toggle('poor', !inRange || (short && !tgt));
      b.classList.toggle('pressed', (pressedUntil[id] ?? 0) > performance.now());
      b.style.setProperty('--q', RING[id] ?? '#f0c86a');
    }
    document.body.classList.toggle('fighting', p.auto && !!tgt && state.phase === 'fight'); // (and a glow round the screen's edge)
    rageFill.style.width = `${p.rage / m0.rageMax * 100}%`;
    rageFill.parentElement!.classList.toggle('hidden', !m0.knows(MY_IDS[0])); // (no rage shown until he has something to spend it on)
    const bar = barOf(CLS, state.style); // (the Hunter's Focus, the casters' and Paladin's Mana blue, the Rogue's Energy yellow, as WoW's)
    for (const k of ['focus', 'mana', 'energy'] as const) rageFill.parentElement!.classList.toggle(k, bar === k);
    // Health and rage over his head.
    // (under him: his frame and his target's, but never down over the ability fan: the target's would cover its top button)
    const uf = view.underFeet(), oh = view.overHead(), clear = buttonsEl.getBoundingClientRect().bottom - fanTop - FRAMES_CLEAR - frames.offsetHeight;
    frames.style.transform = `translateY(${Math.round(Math.min(uf.y + VITALS_BELOW, clear))}px)`;
    castbar.style.transform = `translate(${Math.round(oh.x - 70)}px, ${Math.round(oh.y - 30)}px)`; // (over his head)
    drawTarget(tgt); drawPlates(tgt);
    // Overpower and Execute over his head.
    procs.style.transform = `translate(calc(${Math.round(oh.x)}px - 50%), ${Math.round(oh.y - 84)}px)`; // (over his head, clear of the frames under him)
    // The style button: once there's a second style to switch to; it shows the style in use.
    const styles = stylesOf(state.kit, state.level);
    bStyle.classList.add('hidden'); void styles; // (no style button in the game view: styles are picked on the Character screen)
    if (bStyle.dataset.style !== state.style) { bStyle.dataset.style = state.style; bStyle.innerHTML = gameIcon(styleIcon(state.style)); bStyle.setAttribute('aria-label', styleName(CLS, state.style)); }
    // The previous and next target buttons: while there's someone to go round to (one other than yours, at least).
    const ring = state.phase === 'fight' ? cycleTargets(state) : [], cycling = ring.some(e => e.id !== p.target);
    bPrev.classList.toggle('hidden', !cycling); bNext.classList.toggle('hidden', !cycling);
    if (cycling) { // (either side of the screen's middle, over his head)
      tcycle.style.transform = `translateY(${Math.round(oh.y - TARGET_BTNS.above)}px)`;
      bPrev.style.left = `${Math.round(innerWidth / 2 - TARGET_BTNS.apart)}px`; bNext.style.left = `${Math.round(innerWidth / 2 + TARGET_BTNS.apart)}px`;
    }
    view.marker(p.auto ? p.target : null, false); // (your target, marked)
    minimap.setWorld(state.worldSeed, zone(state.worldSeed)); minimap.draw(p.pos, p.facing, mapNorth() ? Math.PI : view.camYaw, mapGoals(), mapMarks());
    // (The place he's in under the map, as WoW's subzone: the road out to a neighbour near one of a zone's passes.)
    { const z = zone(state.worldSeed), out = z.exits?.find(e => Math.hypot(e.at.x - p.pos.x, e.at.z - p.pos.z) < (z.kind === 'town' ? 12 : 40)), k = out ? -1 : placeAt(z, p.pos);
      const name = out ? `Road to ${out.to === 'town' ? CITY_NAME : BIOME_LABEL[out.to]}` : z.kind === 'town' ? z.name : k >= 0 ? placesOf(z)[k].name : BIOME_LABEL[z.kind];
      if (subzone.textContent !== name) subzone.textContent = name; }
    // The way to the quest's mobs, worked out four times a second (routing over the paths is too much for every frame).
    const gk = `${state.givers.map(g => `${g.quest}:${g.status}`).join(',')}:${state.boss}:${state.phase}`;
    if (now - goalAt > 250 || goalQuest !== gk) { goal = objective(state); goalAt = now; goalQuest = gk; }
    view.pointTo(guideOn() || state.phase === 'ghost' ? goal : null, state.phase === 'dead'); // (the waypoint arrow, if switched on in Settings; a ghost's always, to its corpse)
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);
}

if (location.search.includes('fresh=')) history.replaceState(null, '', location.pathname + location.hash); // (Load latest version's address tidied away)
void start();

// Installable and playable offline (production builds only).
if ('serviceWorker' in navigator && location.protocol.startsWith('http') && import.meta.env.PROD) {
  // Check for a new service worker on every launch. No reload when one takes over (Steve 2026-12-18: the loading screen
  // came twice): the page was fetched fresh anyway, and every file it asks for is by its hash (sw.js).
  navigator.serviceWorker.register('sw.js', { updateViaCache: 'none' }).then(r => r.update()).catch(() => {});
}
