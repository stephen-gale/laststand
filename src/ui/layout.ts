import { ABILITIES, TWIN, type AbilityId, type Weapon } from '../engine/tuning';
import { asset } from './asset';
import { gameIcon } from './gameIcons';
// The button cluster, Diablo Immortal style: Charge big in the bottom-right corner, the other abilities in an arc
// round it, and the fighting-style button. (Auto attack has no button: it starts by itself.)

/** What each button is called. */
export const NAMES = Object.fromEntries(Object.entries(ABILITIES).map(([k, a]) => [k, a.name])) as Record<AbilityId, string>;
/** Each ranged or Rogue move's colours: its glyph's ground (game-icons, credited), used for any move not yet in PAINTED_ONE. */
export const ARCHER_GLYPH: Partial<Record<AbilityId, [string, string]>> = {
  arcane: ['#7a4ad8', '#201040'], concussive: ['#c86a2a', '#3a1608'], multishot: ['#3aa86a', '#0c2a18'], sting: ['#6aa82a', '#16280a'],
  mark: ['#d8a02a', '#3a2606'], pet: ['#c8843a', '#2e1a08'], trap: ['#6ad8f0', '#0a2a3a'], pierce: ['#2a8ad8', '#0a2040'], rapidfire: ['#e0d040', '#3a3008'], killshot: ['#d83a3a', '#3a0a0a'],
  // The Mage's: fire orange and red, frost icy blue, arcane violet
  fireblast: ['#ff8a2a', '#4a1404'], frostbolt: ['#7ad0ff', '#0a2448'], missiles: ['#c07aff', '#2a0a4a'], ignite: ['#ff5a1a', '#3a0a02'],
  weakness: ['#d070ff', '#2a0640'], wandspec: ['#b08aff', '#1e0e40'], nova: ['#a8ecff', '#0a3048'], icelance: ['#9ae4ff', '#06284a'], pyroblast: ['#ff4a2a', '#4a0602'],
  // The Rogue's: steel, poison green, blood red, gold
  cheapshot: ['#f0c86a', '#3a2a08'], sinister: ['#d8d8e8', '#20222e'], bladeflurry: ['#e0e070', '#2e2e08'], garrote: ['#d83a3a', '#3a0606'],
  expose: ['#c88a4a', '#2e1806'], riposte: ['#f0e0a0', '#2e2810'], fanofknives: ['#9ad8c0', '#0a2a22'], eviscerate: ['#ff4a4a', '#3a0808'],
  // The Priest's: holy gold and shadow violet
  mindblast: ['#b070ff', '#200a40'], mindflay: ['#8a5ad8', '#1a0a34'], holynova: ['#ffe070', '#3a2a06'], swpain: ['#9a4ae0', '#1a0630'],
  weaving: ['#7a3ac8', '#160628'], pwshield: ['#fff0a0', '#3a3010'], psychicscream: ['#d08aff', '#2a0a44'], smite: ['#ffe890', '#3a2c08'], holyfire: ['#ffa040', '#4a1a04'],
  // The Warlock's: fel green, shadow and hellfire
  shadowbolt: ['#a060ff', '#1e0838'], deathcoil: ['#70d040', '#122a06'], rainoffire: ['#ff7a2a', '#481004'], corruption: ['#8ad040', '#1a2a06'],
  shadowvuln: ['#c050ff', '#280640'], demon: ['#e05a3a', '#3a0a06'], howl: ['#b08ad8', '#1e1030'], shadowburn: ['#d050ff', '#2a0040'], drainsoul: ['#9a7aff', '#140a3a'],
  // The Shaman's: storm, frost, flame and earth
  lightningbolt: ['#7ab0ff', '#0a1a48'], frostshock: ['#8ae4ff', '#06284a'], chainlightning: ['#a0c8ff', '#0e1e48'], flameshock: ['#ff6a1a', '#3a0a02'],
  stormstrike: ['#90b8ff', '#0a1a3a'], searing: ['#ff9a3a', '#3a1404'], earthbind: ['#c8a060', '#2e1e08'], earthshock: ['#b08a50', '#2a1a06'], elemastery: ['#60a0ff', '#081c48'],
  // The Paladin's: holy gold and white
  judgement: ['#ffe080', '#3a2a06'], hammerjustice: ['#f0d070', '#382806'], sealcommand: ['#ffd060', '#3a2404'], consecration: ['#fff0a0', '#3a3008'],
  crusader: ['#f0c060', '#362204'], reckoning: ['#e8e0c0', '#2e2810'], holywrath: ['#fff4b0', '#3a3410'], hammerwrath: ['#ffc040', '#3a1e04'],
  // The Druid's: claws and the wild, Faerie Fire's violet
  claw: ['#e0a060', '#3a1a06'], pounce: ['#d8b070', '#2e2008'], swipe: ['#e08a40', '#3a1404'], rake: ['#e0402a', '#3a0806'],
  faeriefire: ['#e070ff', '#300840'], shred: ['#f0b060', '#3a1e04'], roar: ['#c0a070', '#2a1e0a'], bite: ['#ff5a3a', '#3a0a06'],
  // The interrupts
  pummel: ['#d8602a', '#3a1004'], kick: ['#c8b070', '#2a2208'], rebuke: ['#f0d070', '#382806'], bash: ['#c07a40', '#2a1404'], scatter: ['#c8a040', '#2e2006'],
  counterspell: ['#9a5aff', '#1c0838'], silence: ['#b070ff', '#1e0838'], spelllock: ['#70d040', '#0e2a06'], windshear: ['#6ab8ff', '#08204a'],
};
/** The buttons' icons: game-icons.net (credited), except Charge's two chevrons, which Steve chose. */
/** Icons painted in Blender from the game's own weapon models (`scripts/blender/ability_icons.py`): one
 *  per weapon type (your main hand's type decides). */
/** (Icons are drawn for the Knight's weapons.) */
const ICON_WEAPONS: Weapon[] = ['sword', 'axe', 'mace', 'spear'];
/** The other classes' moves, painted the same way, one icon a move (not per weapon). */
export const PAINTED_ONE: ReadonlySet<AbilityId> = new Set<AbilityId>([
  'arcane', 'concussive', 'multishot', 'sting', 'mark', 'pet', 'trap', 'pierce', 'rapidfire', 'killshot',
  'pummel', 'kick', 'rebuke', 'bash', 'scatter', 'counterspell', 'silence', 'spelllock', 'windshear', // (the interrupts: one each, the Warrior's too)
  'fireblast', 'frostbolt', 'missiles', 'ignite', 'weakness', 'wandspec', 'nova', 'icelance', 'pyroblast',
  'cheapshot', 'sinister', 'bladeflurry', 'garrote', 'expose', 'riposte', 'fanofknives', 'eviscerate',
  'bite', 'chainlightning', 'claw', 'consecration', 'corruption', 'crusader', 'deathcoil', 'demon', 'drainsoul', 'earthbind', 'earthshock', 'elemastery', 'faeriefire', 'flameshock', 'frostshock', 'hammerjustice', 'hammerwrath', 'holyfire', 'holynova', 'holywrath', 'howl', 'judgement', 'lightningbolt', 'mindblast', 'mindflay', 'pounce', 'psychicscream', 'pwshield', 'rainoffire', 'rake', 'reckoning', 'roar', 'sealcommand', 'searing', 'shadowbolt', 'shadowburn', 'shadowvuln', 'shred', 'smite', 'stormstrike', 'swipe', 'swpain', 'weaving',
]);
export const ABILITY_ICON = (id: AbilityId, weapon: Weapon = 'sword') => asset(`abilities/${PAINTED_ONE.has(id) ? id : `${id}_${ICON_WEAPONS.includes(weapon) ? weapon : 'sword'}`}.webp`);
/** A small second glyph in a move's corner, saying what it does to its target (none now). */
const BADGE: Partial<Record<AbilityId, string>> = {};
/** Twinkles: four-pointed stars round Arcane Shot's arrow (it's imbued with magic). [x, y, size] in a 100 box. */
const TWINKLES: [number, number, number][] = [[22, 24, 13], [78, 20, 9], [80, 70, 12], [30, 78, 8], [52, 12, 6], [88, 45, 6]];
const star = (x: number, y: number, r: number) => `M${x} ${y - r}Q${x + r * 0.16} ${y - r * 0.16} ${x + r} ${y}Q${x + r * 0.16} ${y + r * 0.16} ${x} ${y + r}Q${x - r * 0.16} ${y + r * 0.16} ${x - r} ${y}Q${x - r * 0.16} ${y - r * 0.16} ${x} ${y - r}Z`;
const EXTRA: Partial<Record<AbilityId, string>> = { arcane: `<svg class="twinkles" viewBox="0 0 100 100"><path d="${TWINKLES.map(([x, y, r]) => star(x, y, r)).join('')}"/></svg>` };

export const iconFor = (id: AbilityId, weapon: Weapon = 'sword') => { if (PAINTED_ONE.has(id)) return `<img class="paint" src="${ABILITY_ICON(id)}" alt="">`; const own = ARCHER_GLYPH[id], tw = TWIN[id] as AbilityId | undefined, g = own ?? (tw && ARCHER_GLYPH[tw]), gid = own ? id : tw && ARCHER_GLYPH[tw] ? tw : id, b = BADGE[id]; return g ? `<span class="paint glyph${b ? ' badged' : ''}" style="--a:${g[0]};--b:${g[1]}">${gameIcon(`ab_${gid}`)}${b ? gameIcon(b, 'fxbadge') : ''}${EXTRA[id] ?? ''}</span>` : `<img class="paint" src="${ABILITY_ICON(id, weapon)}" alt="">`; };

/** The cluster sits in the bottom-right corner (300 × 280): Charge big in the corner (dragging it also walks); round
 *  its upper left a fan of 60 px circles (style.css; Steve, 2026-12-17: "let's try them as circles"), centred on 135°
 *  (straight up-left), so it widens evenly both ways as more are learned. The fan hugs Charge (Steve, 2026-12-18: they
 *  "feel very far away"): its rims 10 px off Charge's and 10 px off each other's (`FAN`), and it only reaches out
 *  further if that many buttons would sweep past `FAN.sweep` round it. The style button (52 px) at the far left.
 *  Positions are centres in px from the cluster's bottom-left corner. */
export const CLUSTER = { w: 300, h: 280 };
export const STRIKE = { x: 222, y: 80, size: 104 };
export const SLOT_SIZE = 60;
const at = (r: number, deg: number) => ({ x: Math.round(STRIKE.x + Math.cos(deg * Math.PI / 180) * r), y: Math.round(STRIKE.y + Math.sin(deg * Math.PI / 180) * r) });
/** Overpower and Execute aren't in the cluster: they pop up under the warrior only while they can be used. */
export const POPUPS = ['overpower', 'execute', 'pummel'] as const;
export type ArcAbility = AbilityId;
export const ARC_IDS: ArcAbility[] = ['heroic', 'cleave', 'rend', 'thunderclap'];
/** How far a button reaches from its centre: a circle's radius plus its 4 px rim. */
export const REACH = (size: number) => size / 2 + 4;
/** The fan: rims `gap` px off Charge's, `apart` px off each other's, centred on `mid`, sweeping at most `sweep` degrees
 *  (centre to centre) before it moves out to fit. */
export const FAN = { gap: 10, apart: 10, mid: 135, sweep: 140 };
/** How far out (px, centre to centre) and how far apart (degrees) a fan of `n` buttons sits: as close in as fits. */
export const fanShape = (n: number) => {
  const chord = REACH(SLOT_SIZE) * 2 + FAN.apart, near = REACH(STRIKE.size) + REACH(SLOT_SIZE) + FAN.gap;
  const r = n < 2 ? near : Math.max(near, chord / 2 / Math.sin(FAN.sweep / (n - 1) / 2 * Math.PI / 180));
  return { r, step: 2 * Math.asin(chord / 2 / r) * 180 / Math.PI };
};
/** Where the abilities you have sit: a fan centred on `FAN.mid`, in ARC_IDS order (lower left first). */
export const fan = (ids: ArcAbility[]): Partial<Record<ArcAbility, { x: number; y: number }>> => {
  const { r, step } = fanShape(ids.length);
  return Object.fromEntries(ids.map((id, i) => [id, at(r, FAN.mid + ((ids.length - 1) / 2 - i) * step)]));
};
/** The Archer's: Concussive Shot big in the corner (her first move, as Charge is the Knight's), the rest in the fan,
 *  Rapid Fire and Kill Shot popping up under her. */
export const ARCHER_ARC: ArcAbility[] = ['arcane', 'multishot', 'sting', 'trap'];
export const ARCHER_POPUPS = ['rapidfire', 'killshot', 'scatter'] as const;
/** The Mage's, the Archer's twins in their places: Frostbolt big, Ice Lance and Pyroblast popping up. */
export const MAGE_ARC: ArcAbility[] = ['fireblast', 'missiles', 'ignite', 'nova'];
export const MAGE_POPUPS = ['icelance', 'pyroblast', 'counterspell'] as const;
/** The Rogue's, the Warrior's twins in their places: Cheap Shot big (Charge's), Riposte and Eviscerate popping up. */
export const ROGUE_ARC: ArcAbility[] = ['sinister', 'bladeflurry', 'garrote', 'fanofknives'];
export const ROGUE_POPUPS = ['riposte', 'eviscerate', 'kick'] as const;
/** All four learned. */
export const SLOTS = fan(ARC_IDS) as Record<ArcAbility, { x: number; y: number }>;
/** The pop-ups' row: centred this far (px, to the buttons' centres) under the warrior's feet, 60 px buttons 14 px apart. */
export const PROCS = { below: 90, gap: 14 }; // (under his bars, clear of his feet and of whoever he's fighting)
/** His frame and his target's (their tops): this many px under his feet (negative: beside his legs, so their bars clear the
 *  ability cluster). */
export const VITALS_BELOW = -34;
/** ...but always at least this many px above the cluster's top button (main.ts lifts them), so the target's bar never
 *  covers an ability, however the camera puts him on screen. */
export const FRAMES_CLEAR = 8;
/** The fighting-style button (shown once you have a second style's weapons and level): tap for the next style. */
export const STYLE_BTN = { x: 30, y: 192, size: 52 };
/** The previous and next target buttons: bare chevrons (no disc), either side of the screen's middle this far out (px,
 *  their centres), over his head (their centres this far above its top), for going round a pack without tapping the
 *  mobs themselves (as WoW's Tab); clear of the cast bar and the pop-ups between them. Their tap areas are 44 px. */
export const TARGET_BTNS = { apart: 100, above: 40, size: 44 };
/** Tablets (Steve, 2026-12-19): a joystick fixed in the bottom-left corner, the bag, Hearthstone and Auto-run in an arc
 *  round its upper right (the bag on top). A screen is a tablet's when its short side is at least `minSide` CSS px
 *  (a phone's is under 450). Centres in px from the screen's bottom-left corner (above the safe area); `ring` is how far
 *  the buttons' centres sit from the joystick's; `travel` how far its knob goes. */
export const PAD = { x: 112, y: 112, size: 156, knob: 66, travel: 44, ring: 124, minSide: 600 };
export const PAD_ARC = { bagbtn: 92, hearth: 46, autorun: 0 } as const;
/** Where each of the arc's buttons sits (its centre). */
export const padArc = () => Object.fromEntries(Object.entries(PAD_ARC).map(([k, deg]) => [k, { x: Math.round(PAD.x + Math.cos(deg * Math.PI / 180) * PAD.ring), y: Math.round(PAD.y + Math.sin(deg * Math.PI / 180) * PAD.ring) }])) as Record<keyof typeof PAD_ARC, { x: number; y: number }>;
export const isTablet = (w: number, h: number) => Math.min(w, h) >= PAD.minSide;
