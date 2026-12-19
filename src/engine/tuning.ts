// Every number that shapes how combat feels, in one place. Distances in metres, times in seconds.

export const TICK = 1 / 60;

/** Camps wake when you come within `wake` m, fall back asleep beyond `sleep` m if untouched, chase you up to `leash` m
 *  from home, notice you within `aggro` m, and come back `respawn` s after being cleared (once you're out of sight). */
/** The crypt's skeletons lie among the bones until you come close, then get up (a beat apart) before they fight. */
export const AWAKEN = { range: 9.5, time: 1.5, stagger: 0.45 };
/** Camp mobs waiting for you pace about their spot, as in WoW, so they look alive: a slow walk to a point up to `radius`
 *  m from home (where there's ground to stand on), then a pause of `wait` to `wait + waitMore` s, and again. */
/** The Hearthstone: its cast (seconds; no cooldown), and how far a hit sets the cast back. Quest givers are spoken to
 *  from within `talk` m; a tavern's innkeeper (to set the Hearthstone there) from within `inn` m of the tavern's middle. */
export const HEARTH = { cast: 5, pushback: 1, talk: 5, inn: 9 };
/** Where a new character first stands in a settlement (`overlook` in town.ts): `pad` m in from the walls, `room` m clear
 *  of the buildings, every quest giver `near` to `far` m off, within `ahead` radians of the way you face and within `cone` either side of the way you face, as
 *  seen by the camera `back` m behind you (view.ts's CAM_BEHIND.back), which no building's `over` × its radius hides them from. */
export const OVERLOOK = { pad: 2.5, room: 1, near: 4, far: 17, ahead: 0.7, cone: 0.2, back: 15, over: 1 };
/** Falling, as WoW: Release Spirit and you rise as a ghost at the zone's graveyard (by its flight master; the
 *  tavern's door in the city), run back (`speed` × your pace, nothing sees you) and come back to life where you stand
 *  within `reach` m of your corpse, with `hp` of your health. No timer, no sickness. */
export const GHOST = { speed: 1.5, reach: 14, hp: 0.5 };

/** Quests: a zone offers one only if one of its mob areas holds enough of its mobs to do it there (SPREAD.quest); `easy`: the share of the count asked below level 6.
 *  Every zone's settlement has quests; the flight master's pick (State.questZone) pays `bonus` × their XP, the rest
 *  1 ÷ `bonus` of the quest table's (Steve 2026-12-17: the table's XP is the bonus zone's). `log`: the most quests on at
 *  once (taken, done or not yet handed in). `early`: below this level a quest (or a breadcrumb) gives at most one level's XP
 *  (Steve 2026-12-19: a playtester's first quest, the Marshal's boars, took them from level 2 to 5). */
export const QUEST = { easy: 0.5, xp: 260, bonus: 1.5, log: 6, early: 6 }; // (xp: an ordinary quest's, before its level: the breadcrumb and discoveries are shares of it)
/** Never a clean place to stop (Steve, 2026-12-15): a giver whose quest is handed in offers a follow-up at once (a fresh
 *  quest of the zone), up to `steps` in all while the zone has fresh ones; the quests move on once every giver has none
 *  left. Then a breadcrumb: reaching the zone they've moved to pays `crumb` × a quest's XP. Each reward is a choice of
 *  `rewards` items, shown on the quest's card before you take it (pick one on handing it in, WoW-style). */
/** Quests at your level (Steve, 2026-12-18: first "the first quests for the entry level or 1 over, then progressively
 *  harder", then "just do it based on my current level"): a quest's tier is that of the camps you'd fight it in
 *  (`questTier` in sim.ts; a boss the top, an outlaw `wanted`); a giver's quest is of the hardest tier whose mobs are no
 *  higher than you (`campLevel`), never above it or below it while any such are left, each tier below `below` × as
 *  likely again. */
export const RAMP = { tiers: 4, wanted: 2, below: 0.3 };
export const CHAIN = { steps: 6, crumb: 0.35, rewards: 3, deliver: 0.3, fight: 0.85, kin: 4, local: 5, localR: 45 };
// (fight: the chance a quest (not an errand) is to slay mobs or loot their bodies when objects in the world are also on
// offer, so with the errands about 3 in 4 are (Steve, 2026-12-17); deliver: the chance a giver's second step is an errand to someone out at a landmark, whose quests are the third;
// kin: how much likelier a follow-up is on the same mobs as the quest before it, the story going on; local: how much
// likelier someone out at a landmark gives a quest on the mobs within localR m of it.)
/** A gather or use quest's things in the world: how near you must be to pick one up or use it, how far the camps within
 *  `alarm` m come at you for using one on their things, how many spare to a gather quest, how far apart, the ring round a
 *  camp they lie in, how far herbs keep from camps, how many of the quest's mobs a zone needs to have them by their
 *  camps, and how far off a delivery's landmark is (if one is). */
export const NODE = { scout: 12, reach: 3.2, alarm: 16, spare: 2, gap: 3.5, ring: [6, 11] as [number, number], campGap: 12, camps: 4, far: 70,
  safe: 14, out: [12, 16, 20, 25] }; // safe: how far from every camp someone out at a landmark stands (its mobs' spots and CAMP.aggro, with room), stepping out from the landmark's edge by `out` m for it
/** Discovery XP (Steve, 2026-12-15): coming within `reach` m of a landmark's edge gives `xp` × a quest's XP and its name
 *  in a banner, once each visit (a zone's laid out afresh each flight, its landmarks with it). */
/** A Wanted quest's outlaw (Steve 2026-12-18, a WoW clip's Garrick Padfoot): `levels` over the quests' level, `hp` ×
 *  the health and `damage` × the blows of his kind, drawn `size` × bigger; his guard one of the zone's own, at its level.
 *  He stands at his landmark as you come within CAMP.wake of it, and goes once you're CAMP.sleep away and he's unhurt. */
export const WANTED = { levels: 1, hp: 2.4, damage: 1.25, size: 1.1 };
/** Rare elites (Steve, 2026-12-15): a camp waking has `chance` of one of its mobs (not a boss or his guards, nor a
 *  passive beast) being a rare: its own name, `levels` above the rest, `hp` × the health and `damage` × the blows,
 *  drawn `size` × bigger, a silver winged frame; it always drops a blue, and at level 30 is likelier to drop an epic (EPIC.rare). */
export const RARE = { chance: 0.05, levels: 1, hp: 3, damage: 1.35, size: 1.2,
  names: ['Gorefang', 'Old Vicejaw', 'Ashmaw', 'Gnarlhide', 'Bloodscar', 'Thornclaw', 'Grimtusk', 'Mournhowl', 'Sludgeback', 'Ironjaw', 'Duskreaver', 'Rotbelly',
    'Scarhide', 'Blackmaw', 'Stonegrip', 'Venomspite', 'Ragehorn', 'Hollowgaze', 'Frostmane', 'Cinderjaw', 'Mirescale', 'Bonegnaw', 'Skullsplitter', 'Nightfang'] };
/** Exploring (src/engine/explore.ts): each of a wild zone's places (its chunks) found gives this share of the XP your
 *  level takes, rounded but never under 1 (Steve: XP at every level), once a visit. Very small (Steve, 2026-12-17: walking out of
 *  the city took him to level 3 when it was a tenth of a quest's XP): a whole zone explored is about a fifth of a level. */
export const DISCOVER = { xp: 0.005 };

/** How quest offers lean towards what you haven't done lately: a zone or quest's weight is 1 if it isn't among the
 *  last few (`zones`, `quests` long, most recent first), else 1 − (1 − floor) × regrow^rank, so the last one flown to
 *  or taken is still possible, just much less likely, and each step further back counts for less. Weighted at random,
 *  never a round: what comes next can't be read off what came before. */
export const FRESH = { zones: 5, quests: 8, zoneFloor: 0.15, questFloor: 0.1, regrow: 0.6 };
/** Walking through a zone's pass (plans.ts) into the zone beyond, with no break (Steve 2026-12-17: "remove loading
 *  screens between zones when running between them", "It needs to be seamless"): you're over once you're past the
 *  mouth's line on the zone's edge (`edge` m), anywhere across its `half` m either side of the road, and go on just where
 *  you'd be were the zones side by side mouth to mouth (as far over the line, as far across), facing the way you were. */
export const PASS = { edge: 0, half: 7 };
/** The flight master's gryphon (Steve 2026-12-17: "have gryphons fly you there in real time"): its speed (m/s), how far
 *  past a zone's edge it flies before the zone beyond comes in (in the clouds), and how high it flies and how far it
 *  takes to climb and come down (m; for the drawing: the engine is flat). */
export const FLIGHT = { speed: 34, past: 30, alt: 26, climb: 70 };

/** Levels go to 60 as WoW's (Steve 2026-12-17, the zones at WoW's own levels): everything that grows with level grows at
 *  the pace it did when the cap was 30, so level 60 is as strong as 30 was and every two levels are one of then
 *  (`pace`: 1 at level 1, 30 at 60). Ability, style and other unlock levels were moved to 2L − 2 (Rend 6 → 10), but
 *  WoW's own where it has them: Tame Beast, the Searing Totem and the Voidwalker 10, the Succubus 20, the Felhunter 30, riding 40. */
export const pace = (level: number) => 1 + (level - 1) * 29 / 59;
/** How long a level takes (Steve 2026-12-18: levels came too quick for training to feel worth looking forward to, about
 *  a settlement's three quests each): from level `from`, each takes `times` the XP it did, about a settlement and a
 *  half's quests, as WoW's take a good many. */
export const LEVELLING = { from: 6, times: 2 };

/** The level each wild zone opens at (Steve, 2026-12-16): in the order of the WoW zone it stands for, WoW's 1–60 roughly
 *  halved to our 30 (the level a WoW zone's quests start at). Until then the flight master won't fly you there and no
 *  quests go there; once open, the quests go to a zone they've never been in before any other (lowest first). */
export const ZONE_LEVEL = {
  plains: 1,       // Elwynn Forest, Westfall, Redridge (1-25)
  haunted: 10,     // Silverpine and Duskwood (10-30): next door to the Goldmeadows, first (Steve 2026-12-17)
  barrens: 14,     // the Barrens (10-25)
  moonwood: 18,    // Ashenvale (18-30): before the canyons, breaking up the rocky, less green zones (Steve 2026-12-17)
  canyons: 22,     // Stonetalon and Thousand Needles (15-35)
  swamp: 26,       // the Wetlands (20-30), with Dustwallow and the Swamp of Sorrows: before Stranglethorn (Steve 2026-12-17)
  jungle: 30,      // Stranglethorn Vale (30-45)
  cove: 35,        // Booty Bay and the Cape of Stranglethorn (35-45): west of Thornmaw, straight after it (Steve 2026-12-17: its pirates more iconic than Azshara's)
  hinterlands: 40, // the Hinterlands (40-50)
  forest: 42,      // Feralas (40-50)
  desert: 44,      // Tanaris (40-50)
  crater: 47,      // Un'Goro Crater (48-55): straight on from the Sunscorch Expanse, as Tanaris to Un'Goro (Steve 2026-12-17)
  peaks: 50,       // Searing Gorge and the Burning Steppes (43-58)
  felwood: 52,     // Felwood (48-55)
  snow: 54,        // Winterspring (55-60)
  plague: 56,      // the Plaguelands (51-60): last, after Winterspring (Steve 2026-12-17)
} as const;


/** Paths are the player's (Steve, 2026-12-17): no mob stands, rises or paces within `clear` m of a road as drawn (each
 *  road cell a disc `r` × the 4 m cell across, round its middle). Only one chasing you, or going home after, crosses one. */
export const ROAD = { r: 0.85, clear: 1.5 };
/** The way in to a zone, from each pass from an easier zone (or the city) to the settlement (Steve, 2026-12-18: "just
 *  roads into the zones city to have easy mobs... roads out can be hard"): every mob within `reach` m of it is of the
 *  zone's easiest tier. */
export const WAY_IN = { reach: 30 };
export const WANDER = { radius: 7, near: 0.35, speed: 1.1, wait: 2.5, waitMore: 5 }; // (each walk goes to a spot `near`..1 × radius from home)
/** WoW's mob areas (Steve, 2026-12-16): each kind wanders alone, `count` to an area (a chunk), at least `gap` m apart where
 *  there's room, within `reach` m of the area's camp spots; none within `lair` m of the boss's lair.
 *  One that notices you or is hit brings any of its area within `link` m (WoW's social pull: two that wandered close
 *  come together). They pace further about their spot than a camp's (`wander`). A lone one cleared drops a green `loot` ×
 *  as often as a camp did, and turns out a rare elite `rare` × as often; the area's cheer is for clearing all of it.
 *  An area a quest is done in has at least `quest` × the kills it needs on average (its need over its drop chance), so
 *  clearing the one area once nearly always does it (Steve, 2026-12-18): more than `count` where a quest asks for it. */
export const SPREAD = { quest: 1.25, count: 10, gap: 18, reach: 30, lair: 18, link: 5, wander: 4, loot: 0.3, rare: 0.3 };
export const CAMP = { wake: 90, sleep: 110, aggro: 7.5, leash: 22, respawn: 60, jitter: 0.25, rise: 1.2 }; // (wake: far off, out in the haze, so camps are already standing there when they come into view; Steve 2026-12-17 wanted mobs seen from further: 48 → 90 m) // respawn: s after it was killed that each enemy comes back on its own spot, wherever you are (Steve, 2026-12-17: by time, not distance), give or take `jitter` of it; one coming back in sight rises out of the ground over `rise` s
/** Bodies (Steve, 2026-12-17, as WoW): one with quest items in it lies till you loot it; Loot within `reach` of one takes
 *  every such body within `aoe` (AoE loot). A body with nothing in it (or looted) sinks away after `fade` s. */
export const CORPSE = { reach: 4.5, aoe: 14, fade: 4 };
/** Treasure chests (Steve, 2026-12-18): each wild zone has `spots` set places one may stand (chests.ts). Once one's
 *  opened (Loot within `reach`, or tap it), after `cooldown` s (give or take `jitter` of it, wherever you are) there's
 *  `chance` of a fresh one at another of its spots, else another wait. In it one item: a green, or a blue by `blue`. */
export const CHEST = { spots: 6, reach: 3.2, cooldown: 420, jitter: 0.3, chance: 0.6, blue: 0.35, gap: 45 };

export const PLAYER = {
  radius: 0.45,
  hp: 100,
  speed: 6.2, // (5.6 till Steve 2026-12-19 found movement sluggish)
  accel: 90, // reach full speed in ~0.07 s (was 45)
  decel: 110, // stop in ~0.06 s (was 60)
  turn: 32, // radians per second towards where you're going: about-face in 0.1 s (was 20)
  blockSpeed: 0.4, // fraction of speed while blocking
  hurtInvuln: 0.35,
  regenAfter: 5, // seconds without being hurt before health comes back
  regen: 8, // health per second
};

/** Auto-aim: the nearest enemy within this range, favouring the one you're pushing towards. */
export const AIM_RANGE = 4.5;

export const CHARGE = {
  cooldown: 5,
  range: 14, // finds a target this far away
  min: 0, // and no nearer
  speed: 24,
  noTargetDist: 4,
  maxTime: 0.5,
  damage: 30,
  stun: 1.1,
  splash: 1.6, // radius around the impact
  knock: 5,
  hitstop: 0.08,
  recover: 0.2,
};

/** A parried enemy's stagger (a hit of yours it parried doesn't stagger it: this is when you parry its blow). */
export const PARRY = { stagger: 0.5 };

// ── WoW-style combat ──────────────────────────────────────────────────────────────────────────────────────────
// Auto attack swings on a timer at whoever you've attacked while they're in reach; abilities spend rage and share a
// global cooldown (GCD); Heroic Strike and Cleave replace your next main-hand swing instead. Every style and weapon
// deals the same auto-attack damage over time (a test checks); they differ in how it comes.
export type Style = 'shield' | 'two' | 'dual';
export type Weapon = 'sword' | 'axe' | 'mace' | 'spear' | 'dagger' | 'bow' | 'crossbow' | 'staff' | 'wand';
/** Auto attack by style: seconds between swings and damage per swing (level 1, a level-1 weapon). Dual wield swings
 *  both blades, the off hand for half (its timer half a swing behind). */
export const AUTO: Record<Style, { speed: number; damage: number; off?: number }> = {
  shield: { speed: 1.8, damage: 43 },
  two: { speed: 2.8, damage: 67 },
  dual: { speed: 1.8, damage: 29, off: 14.5 },
};
/** A swing's animation: the hit lands after `windup`; he can't move until `recover` is over. `reach` is added to both
 *  radii. Two-handed swings also hit `splash` more enemies in reach for half. */
/** The styles' trade: two-handed and dual wield deal more (everything: swings and abilities) and take more than
 *  weapon and shield, which keeps its block and the best parry (as WoW's Defensive against Battle and Berserker). */
export const STYLE_RISK: Record<Style, { dealt: number; taken: number }> = { shield: { dealt: 1, taken: 1 }, two: { dealt: 1.15, taken: 1.15 }, dual: { dealt: 1.15, taken: 1.15 } };
export const SWING = { windup: 0.16, recover: 0.26, reach: 1.7, knock: 2, hitstop: 0.05, splash: { shield: 0, two: 1, dual: 0 } as Record<Style, number> };
/** Weapon types: `speed` (slower swings hit harder by as much: damage over time stays the same), and what each adds to
 *  auto attacks: a sword's crit chance, an axe's swing also striking another enemy in reach (half damage), a mace's
 *  chance to stagger (not a boss), a spear's reach. */
export const WEAPON_TYPES: Record<Weapon, { speed: number; crit: number; splash: number; stagger: number; reach: number }> = {
  sword: { speed: 1, crit: 0.05, splash: 0, stagger: 0, reach: 0 },
  axe: { speed: 1.1, crit: 0, splash: 1, stagger: 0, reach: 0 },
  mace: { speed: 1.2, crit: 0, splash: 0, stagger: 0.1, reach: 0 },
  spear: { speed: 1, crit: 0, splash: 0, stagger: 0, reach: 1.2 },
  dagger: { speed: 0.75, crit: 0.03, splash: 0, stagger: 0, reach: 0 }, // (the Rogue's: quick, light stabs)
  // Ranged (the Archer's Auto Shot; `speed` as for swings: a crossbow's slower shots hit harder by as much)
  bow: { speed: 1, crit: 0, splash: 0, stagger: 0, reach: 0 },
  crossbow: { speed: 1.35, crit: 0.03, splash: 0, stagger: 0, reach: 0 },
  // The Mage's Shoot, the same way: a wand as a bow, a staff (slower, harder bolts) as a crossbow
  wand: { speed: 1, crit: 0, splash: 0, stagger: 0, reach: 0 },
  staff: { speed: 1.35, crit: 0.03, splash: 0, stagger: 0, reach: 0 },
};
/** The swings' animations by style (they take turns; the off hand has its own), and Heroic Strike's and Cleave's. */
export interface Clip { clip: string; from: number; impact: number; to: number }
/** The Universal Animation Library's attacks, retargeted onto KayKit's rig (scripts/ual.mjs): its overhand sword cut
 *  (the second flourish after `to` left out), and its cross and jab. */
const UAL_SWORD: Clip = { clip: 'UAL_Sword_Attack', from: 0.05, impact: 0.46, to: 0.78 };
const UAL_CROSS: Clip = { clip: 'UAL_Punch_Cross', from: 0.1, impact: 0.24, to: 0.85 };
const UAL_JAB: Clip = { clip: 'UAL_Punch_Jab', from: 0.08, impact: 0.18, to: 0.75 };
/** What a mob's own attack clip gives way to every other blow (src/ui/view.ts), where its model has the clip. */
export const UAL_ATTACKS: Record<string, Clip[]> = {
  '1H_Melee_Attack_Chop': [UAL_SWORD], '1H_Melee_Attack_Slice_Diagonal': [UAL_SWORD], '1H_Melee_Attack_Stab': [UAL_SWORD],
  Dualwield_Melee_Attack_Slice: [UAL_SWORD], Dualwield_Melee_Attack_Chop: [UAL_SWORD], Dualwield_Melee_Attack_Stab: [UAL_SWORD],
  Unarmed_Melee_Attack_Punch_A: [UAL_CROSS, UAL_JAB],
};
export const SWING_CLIPS: Record<Style, { main: Clip[]; off?: Clip; heroic: Clip; cleave: Clip }> = {
  shield: {
    main: [{ clip: '1H_Melee_Attack_Slice_Diagonal', from: 0.2, impact: 0.42, to: 0.85 }, { clip: '1H_Melee_Attack_Slice_Horizontal', from: 0.1, impact: 0.3, to: 0.8 }, UAL_SWORD],
    heroic: { clip: '1H_Melee_Attack_Chop', from: 0.2, impact: 0.55, to: 1.0 }, cleave: { clip: '1H_Melee_Attack_Slice_Horizontal', from: 0.05, impact: 0.28, to: 0.85 },
  },
  two: {
    main: [{ clip: '2H_Melee_Attack_Slice', from: 0.12, impact: 0.38, to: 0.85 }, { clip: '2H_Melee_Attack_Chop', from: 0.35, impact: 0.72, to: 1.3 }],
    heroic: { clip: '2H_Melee_Attack_Chop', from: 0.3, impact: 0.72, to: 1.35 }, cleave: { clip: '2H_Melee_Attack_Slice', from: 0.05, impact: 0.38, to: 0.9 },
  },
  dual: {
    main: [{ clip: 'Dualwield_Melee_Attack_Slice', from: 0.3, impact: 0.55, to: 0.95 }, { clip: 'Dualwield_Melee_Attack_Chop', from: 0.3, impact: 0.55, to: 0.8 }, UAL_SWORD],
    off: { clip: 'Dualwield_Melee_Attack_Chop', from: 0.62, impact: 0.85, to: 1.15 },
    heroic: { clip: 'Dualwield_Melee_Attack_Stab', from: 0.15, impact: 0.38, to: 0.8 }, cleave: { clip: 'Dualwield_Melee_Attack_Slice', from: 0.2, impact: 0.55, to: 1.0 },
  },
};
/** Abilities, learned by level. Damage is in units of a normal swing (43 at level 1 with a level-1 weapon; × the
 *  style's `ABILITY_SCALE`). Heroic Strike and Cleave go on your next main-hand swing (no rage from that swing); the
 *  rest are instant on the GCD. */
export type AbilityId = 'heroic' | 'charge' | 'cleave' | 'rend' | 'sunder' | 'thunderclap' | 'overpower' | 'execute'
  | 'arcane' | 'concussive' | 'multishot' | 'sting' | 'mark' | 'pierce' | 'pet' | 'trap' | 'rapidfire' | 'killshot' // (the Archer's; pierce now only as the Mage's Wand Specialization's twin)
  | 'fireblast' | 'frostbolt' | 'missiles' | 'ignite' | 'weakness' | 'wandspec' | 'nova' | 'icelance' | 'pyroblast' // (the Mage's)
  | 'cheapshot' | 'sinister' | 'bladeflurry' | 'garrote' | 'expose' | 'riposte' | 'fanofknives' | 'eviscerate' // (the Rogue's)
  | 'mindflay' | 'mindblast' | 'holynova' | 'swpain' | 'weaving' | 'pwshield' | 'psychicscream' | 'smite' | 'holyfire' // (the Priest's)
  | 'deathcoil' | 'shadowbolt' | 'rainoffire' | 'corruption' | 'shadowvuln' | 'demon' | 'howl' | 'shadowburn' | 'drainsoul' // (the Warlock's)
  | 'hammerjustice' | 'judgement' | 'sealcommand' | 'consecration' | 'crusader' | 'reckoning' | 'holywrath' | 'hammerwrath' // (the Paladin's)
  | 'frostshock' | 'lightningbolt' | 'chainlightning' | 'flameshock' | 'stormstrike' | 'searing' | 'earthbind' | 'earthshock' | 'elemastery' // (the Shaman's)
  | 'pounce' | 'claw' | 'swipe' | 'rake' | 'faeriefire' | 'shred' | 'roar' | 'bite' // (the Druid's)
  | 'pummel' | 'scatter' | 'kick' | 'rebuke' | 'bash' | 'counterspell' | 'silence' | 'spelllock' | 'windshear'; // (the interrupts: Pummel and Scatter Shot, and their twins)
export const ABILITY_IDS: AbilityId[] = ['heroic', 'charge', 'cleave', 'rend', 'thunderclap', 'overpower', 'execute', 'pummel']; // (the buttons; Sunder Armour is a passive, below)
/** The Archer's, in the order of the keys 1–8 (as ABILITY_IDS is the Knight's). */
export const ARCHER_IDS: AbilityId[] = ['arcane', 'concussive', 'multishot', 'sting', 'trap', 'rapidfire', 'killshot', 'scatter'];
/** The Mage's (Classic WoW's mage spells), each the twin of an Archer's move in the same place. */
export const MAGE_IDS: AbilityId[] = ['fireblast', 'frostbolt', 'missiles', 'ignite', 'nova', 'icelance', 'pyroblast', 'counterspell'];
/** The Rogue's (Classic WoW's rogue moves), each the twin of a Warrior's in the same place, in the order of ABILITY_IDS. */
export const ROGUE_IDS: AbilityId[] = ['sinister', 'cheapshot', 'bladeflurry', 'garrote', 'fanofknives', 'riposte', 'eviscerate', 'kick'];
/** The Priest's, Warlock's and Shaman's (each the Hunter's twin, in the order of ARCHER_IDS), and the Paladin's and
 *  Druid's (the Warrior's twins, in the order of ABILITY_IDS): docs/mechanics.md. */
export const PRIEST_IDS: AbilityId[] = ['mindblast', 'smite', 'holynova', 'swpain', 'psychicscream', 'mindflay', 'holyfire', 'silence']; // (Smite her first spell, a holy caster: Steve 2026-12-19)
export const WARLOCK_IDS: AbilityId[] = ['shadowbolt', 'deathcoil', 'rainoffire', 'corruption', 'howl', 'shadowburn', 'drainsoul', 'spelllock'];
export const SHAMAN_IDS: AbilityId[] = ['lightningbolt', 'frostshock', 'chainlightning', 'flameshock', 'earthbind', 'earthshock', 'elemastery', 'windshear'];
export const PALADIN_IDS: AbilityId[] = ['judgement', 'hammerjustice', 'sealcommand', 'consecration', 'holywrath', 'reckoning', 'hammerwrath', 'rebuke'];
export const DRUID_IDS: AbilityId[] = ['claw', 'pounce', 'swipe', 'rake', 'roar', 'shred', 'bite', 'bash'];
export const CLASS_ABILITIES = { knight: ABILITY_IDS, archer: ARCHER_IDS, mage: MAGE_IDS, rogue: ROGUE_IDS, priest: PRIEST_IDS, warlock: WARLOCK_IDS, paladin: PALADIN_IDS, shaman: SHAMAN_IDS, druid: DRUID_IDS } as const;
export type ClassKey = keyof typeof CLASS_ABILITIES;
/** Each of the Mage's spells and passives, and the Archer's move it works as (the same numbers, the same rules; Arcane
 *  Explosion and Frost Nova go off round her rather than at a target or as a trap: sim.ts). */
export const TWIN: Partial<Record<AbilityId, AbilityId>> = {
  fireblast: 'arcane', frostbolt: 'concussive', missiles: 'multishot', ignite: 'sting', weakness: 'mark', wandspec: 'pierce',
  nova: 'trap', icelance: 'rapidfire', pyroblast: 'killshot',
  // The Rogue's, on the Warrior's moves: Cheap Shot rushes in as Charge, Eviscerate finishes as Execute.
  cheapshot: 'charge', sinister: 'heroic', bladeflurry: 'cleave', garrote: 'rend', expose: 'sunder', riposte: 'overpower', fanofknives: 'thunderclap', eviscerate: 'execute',
  // The Priest's, Warlock's and Shaman's on the Hunter's (Psychic Scream and Howl of Terror sprung round them at once, as
  // Frost Nova; Power Word: Shield a shield of her own; the Warlock's demon and the Shaman's totem are the pet).
  smite: 'concussive', mindblast: 'arcane', holynova: 'multishot', swpain: 'sting', weaving: 'mark', psychicscream: 'trap', mindflay: 'rapidfire', holyfire: 'killshot',
  deathcoil: 'concussive', shadowbolt: 'arcane', rainoffire: 'multishot', corruption: 'sting', shadowvuln: 'mark', demon: 'pet', howl: 'trap', shadowburn: 'rapidfire', drainsoul: 'killshot',
  frostshock: 'concussive', lightningbolt: 'arcane', chainlightning: 'multishot', flameshock: 'sting', stormstrike: 'mark', searing: 'pet', earthbind: 'trap', earthshock: 'rapidfire', elemastery: 'killshot',
  // The Paladin's and Druid's on the Warrior's (Hammer of Justice thrown, not a rush: Steve).
  hammerjustice: 'charge', judgement: 'heroic', sealcommand: 'cleave', consecration: 'rend', crusader: 'sunder', reckoning: 'overpower', holywrath: 'thunderclap', hammerwrath: 'execute',
  // The interrupts: the melee classes' as Pummel, the casters' as the Hunter's Scatter Shot.
  kick: 'pummel', rebuke: 'pummel', bash: 'pummel', counterspell: 'scatter', silence: 'scatter', spelllock: 'scatter', windshear: 'scatter',
  pounce: 'charge', claw: 'heroic', swipe: 'cleave', rake: 'rend', faeriefire: 'sunder', shred: 'overpower', roar: 'thunderclap', bite: 'execute',
};
/** A class's own move (or passive) that works as the base class's `id` (the move itself for the Warrior and Hunter). */
export const ownMove = (cls: ClassKey | undefined, id: AbilityId): AbilityId =>
  ([...CLASS_ABILITIES[cls ?? 'knight'], ...PASSIVES[cls ?? 'knight']] as AbilityId[]).find(x => x !== id && TWIN[x] === id) ?? id;
/** Ranks (Steve 2026-12-18: "buy ranks of skills to keep the damage increasing, giving them a reason to come back to the
 *  city every 2 levels all the way to 60"), as WoW's: each button ability gets a new rank every `every` levels from the
 *  one it's learnt at (Classic's ranks come every 6 to 10 levels; the abilities' learn levels stagger them, so something
 *  comes to train about every two levels), bought only at the class's trainer in the city for what a new ability of
 *  that level costs (MONEY.train). An ability grows with your level until its next rank comes out, then holds there
 *  (its level's share of the damage, `RUN.hp` a six-pace step) until that rank is trained. The traps and fears
 *  (Frost Trap and its twins) deal no damage, so they have one rank, as do the passives. */
export const RANK = { every: 8, unranked: ['trap', 'pummel', 'scatter'] as AbilityId[],
  /** What each rank past the first adds besides damage (Steve 2026-12-18, as WoW's ranks lengthen Hammer of Justice's
   *  stun and Thunder Clap's slow): Charge's stun (s) and Thunder Clap's and Concussive Shot's slows (s), and the rage
   *  (Focus, Mana, Energy) Charge and Concussive Shot give. Their twins likewise. */
  extra: { stun: 0.1, slow: 1, daze: 0.5, gain: 1 } };
/** The levels an ability's ranks come at (rank 1 first: the level it's learnt at). Every rank past the first comes at an
 *  even level (Steve 2026-12-18: "level requirements for skills always even numbers so they're easier to remember"), so
 *  those learnt at level 1 get theirs at 10, 18, 26 … */
export const rankLevels = (id: AbilityId): number[] => {
  const from: number = ABILITIES[id].level, out = [from];
  if (RANK.unranked.includes(TWIN[id] ?? id) || Object.values(PASSIVES).some(ps => (ps as readonly AbilityId[]).includes(id))) return out;
  const second = (ABILITIES[id] as { rank2?: number }).rank2 ?? (ABILITIES[TWIN[id] ?? id] as { rank2?: number }).rank2; // (its own phase, so something comes every two levels: ABILITIES' rank2)
  for (let l = second ?? from + RANK.every + (from % 2); l <= 60; l += RANK.every) out.push(l);
  return out;
};
/** How many ranks of an ability a level allows. */
export const ranksAt = (id: AbilityId, level: number) => rankLevels(id).filter(l => l <= level).length;
/** The other way: the Archer's move, and the Mage's spell that works as it. */
export const MAGE_OF: Partial<Record<AbilityId, AbilityId>> = Object.fromEntries([...MAGE_IDS, 'weakness', 'wandspec'].map(m => [TWIN[m as AbilityId], m]));
/** Learned by level but with no button: Sunder Armour (Heroic Strike sunders), Hunter's Mark (Arcane Shot marks), Tame
 *  Beast (the Hunter's pet, in Piercing Shots' old place; the Mage's Wand Specialization still works as Piercing Shots). */
export const PASSIVES = {
  knight: ['sunder'] as AbilityId[], archer: ['mark', 'pet'] as AbilityId[], mage: ['weakness', 'wandspec'] as AbilityId[], rogue: ['expose'] as AbilityId[],
  priest: ['weaving', 'pwshield'] as AbilityId[], warlock: ['shadowvuln', 'demon'] as AbilityId[], paladin: ['crusader'] as AbilityId[], shaman: ['stormstrike', 'searing'] as AbilityId[], druid: ['faeriefire'] as AbilityId[],
} as const;
export const ABILITIES = {
  heroic: { name: 'Heroic Strike', level: 2, rank2: 8, rage: 15, bonus: 0.9 }, // + this many swings' damage
  charge: { name: 'Charge', level: 1, rage: -15 }, // gives rage (the resource builder, from level 1)
  cleave: { name: 'Cleave', level: 22, rage: 20, bonus: 0.4, targets: 2, radius: 2.6 }, // the swing hits this many, each + bonus
  rend: { name: 'Rend', level: 4, rage: 10, ticks: 3, every: 3, damage: 0.4 }, // a bleed: each tick
  sunder: { name: 'Sunder Armour', level: 14, rage: 0, bonus: 0.15, time: 20 }, // a passive: Heroic Strike's target takes +bonus damage for `time` seconds
  overpower: { name: 'Overpower', level: 12, rage: 5, damage: 1.6, crit: 0.25 }, // after a target dodges or parries
  thunderclap: { name: 'Thunder Clap', level: 6, rage: 20, cooldown: 4, radius: 5, damage: 0.9, slow: 10 }, // slow: seconds of slowed attacks
  execute: { name: 'Execute', level: 34, rage: 15, below: 0.2, damage: 3 }, // a target under 20% health
  // The Archer's (Focus for rage): all ranged (no melee moves or weapons). Shots are instant (no stopping), at her target
  // anywhere in Auto Shot's range; each `damage` is in normal shots (an ability's unit).
  arcane: { name: 'Arcane Shot', level: 2, rank2: 8, rage: 15, bonus: 0.9 }, // on her next Auto Shot (as Heroic Strike): + this many units
  concussive: { name: 'Concussive Shot', level: 1, rage: -15, damage: 0.3, daze: 4, cooldown: 5 }, // as Charge: gives Focus, a light shot slowing everything the target does for `daze` s
  multishot: { name: 'Multi-Shot', level: 6, rage: 20, share: 0.8, targets: 3, radius: 7 }, // on her next Auto Shot (as Cleave): an arrow each at her target and the nearest others round it, each `share` of the shot
  sting: { name: 'Poison Sting', level: 4, rage: 10, ticks: 3, every: 3, damage: 0.4 }, // poison: each tick (as Rend)
  mark: { name: "Hunter's Mark", level: 14, rage: 0, bonus: 0.15, time: 20 }, // a passive, as Sunder Armour: Arcane Shot's target takes +bonus for `time` s
  pet: { name: 'Tame Beast', level: 10, rage: 0 }, // a passive: her pet (PET), tamed at the stable master in the city
  pierce: { name: 'Piercing Shots', level: 18, rage: 0, share: 0.5 }, // (the Mage's Wand Specialization works as it) a passive (as two-handed's splash): Auto Shot's arrow carries on into the next enemy for `share`
  trap: { name: 'Frost Trap', level: 22, rage: 15, trigger: 2.2, radius: 5, slow: 10, cooldown: 4 }, // set at her feet: the first enemy to come within `trigger` m springs it, slowing the attacks of all within `radius` m for `slow` s (as Thunder Clap)
  rapidfire: { name: 'Rapid Fire', level: 12, rage: 5, damage: 1.6, barrage: 3.5 }, // after she crits: another instant shot (barrage: the Barrage talent's reach round the target, m)
  killshot: { name: 'Kill Shot', level: 26, rage: 15, below: 0.2, damage: 3 }, // a target under 20% health (as Execute)
  // The Mage's (Mana for Focus; Classic WoW's mage spells): each works as its Archer twin (TWIN), with its numbers, all
  // instant (no cast bars, as every move in the game). Here for their names and levels.
  fireblast: { name: 'Fire Blast', level: 2, rage: 15 }, // as Arcane Shot: instant
  frostbolt: { name: 'Frostbolt', level: 1, rage: -15 }, // as Concussive Shot: gives Mana, chills (slows) her target
  missiles: { name: 'Arcane Missiles', level: 6, rage: 20 }, // as Multi-Shot: her target and the nearest others round it
  ignite: { name: 'Ignite', level: 4, rage: 10 }, // as Poison Sting: her target burns
  weakness: { name: 'Magic Weakness', level: 14, rage: 0 }, // a passive, as Hunter's Mark: Fire Blast's target takes more from everything
  wandspec: { name: 'Wand Specialization', level: 26, rage: 0 }, // a passive, as Piercing Shots: Shoot's bolts carry on
  nova: { name: 'Frost Nova', level: 12, rage: 15, radius: 5 }, // as Frost Trap, sprung at once round her
  icelance: { name: 'Ice Lance', level: 34, rage: 5 }, // as Rapid Fire: after a crit (WoW's Fingers of Frost)
  pyroblast: { name: 'Pyroblast', level: 26, rage: 15 }, // as Kill Shot: a target under 20% health
  // The Rogue's (Energy for rage; Classic WoW's rogue moves): each works as its Warrior twin (TWIN), with its numbers.
  // Learned at their twins' levels (Steve: Garrote in Rend's place at 6, Eviscerate in Execute's at 18).
  cheapshot: { name: 'Cheap Shot', level: 1, rage: -15 }, // as Charge: a dash from the shadows, a stun and Energy
  sinister: { name: 'Sinister Strike', level: 2, rage: 15 }, // as Heroic Strike
  bladeflurry: { name: 'Blade Flurry', level: 6, rage: 20 }, // as Cleave
  eviscerate: { name: 'Eviscerate', level: 22, rage: 15 }, // as Execute: a target under 20% health
  expose: { name: 'Expose Armour', level: 14, rage: 0 }, // a passive, as Sunder Armour: Sinister Strike's target takes more
  riposte: { name: 'Riposte', level: 26, rage: 5 }, // as Overpower: after her target dodges or parries
  fanofknives: { name: 'Fan of Knives', level: 34, rage: 20 }, // as Thunder Clap: knives all round, slowing
  garrote: { name: 'Garrote', level: 4, rage: 10 }, // as Rend: her target bleeds
  // The Priest's (Mana; Classic WoW's priest spells), each as its Hunter twin.
  smite: { name: 'Smite', level: 1, rage: -15 }, // as Concussive Shot: gives Mana, her target slowed (her first spell, holy: Steve 2026-12-19)
  mindblast: { name: 'Mind Blast', level: 2, rage: 15 }, // as Arcane Shot
  holynova: { name: 'Holy Nova', level: 6, rage: 20 }, // as Multi-Shot: light bursts on her target and those beside it
  swpain: { name: 'Shadow Word: Pain', level: 4, rage: 10 }, // as Poison Sting
  weaving: { name: 'Shadow Weaving', level: 14, rage: 0 }, // a passive, as Hunter's Mark: Mind Blast's target takes more
  pwshield: { name: 'Power Word: Shield', level: 6, rage: 0, share: 0.1 }, // a passive (in Tame Beast's place): a shield of `share` of her max health whenever a fight starts, kept till broken
  psychicscream: { name: 'Psychic Scream', level: 12, rage: 15, radius: 5 }, // as Frost Trap, sprung at once round her (as Frost Nova)
  mindflay: { name: 'Mind Flay', level: 22, rage: 5 }, // as Rapid Fire: after a crit
  holyfire: { name: 'Holy Fire', level: 34, rage: 15 }, // as Kill Shot
  // The Warlock's.
  deathcoil: { name: 'Death Coil', level: 1, rage: -15 }, // as Concussive Shot: his target cowers (slowed)
  shadowbolt: { name: 'Shadow Bolt', level: 2, rage: 15 }, // as Arcane Shot
  rainoffire: { name: 'Rain of Fire', level: 6, rage: 20 }, // as Multi-Shot (at its level: Summon Demon is his from 1)
  corruption: { name: 'Corruption', level: 4, rage: 10 }, // as Poison Sting
  shadowvuln: { name: 'Shadow Vulnerability', level: 14, rage: 0 }, // a passive, as Hunter's Mark: Shadow Bolt's target takes more
  demon: { name: 'Summon Demon', level: 1, rage: 0 }, // a passive, as Tame Beast: his demon (PET_FAMILIES' demons, each from its own level: the Imp from 1, as WoW), picked at his trainer
  howl: { name: 'Howl of Terror', level: 34, rage: 15, radius: 5 }, // as Frost Trap, sprung at once round him
  shadowburn: { name: 'Shadowburn', level: 22, rage: 5 }, // as Rapid Fire: after a crit (Shadow Trance)
  drainsoul: { name: 'Drain Soul', level: 26, rage: 15 }, // as Kill Shot
  // The Paladin's (Mana; each as its Warrior twin).
  hammerjustice: { name: 'Hammer of Justice', level: 1, rage: -15 }, // as Charge, thrown (no rush): a stun and Mana
  judgement: { name: 'Judgement', level: 2, rage: 15 }, // as Heroic Strike
  sealcommand: { name: 'Seal of Command', level: 6, rage: 20 }, // as Cleave
  consecration: { name: 'Consecration', level: 4, rage: 10 }, // as Rend: holy ground under his target
  crusader: { name: 'Judgement of the Crusader', level: 14, rage: 0 }, // a passive, as Sunder Armour: Judgement's target takes more
  reckoning: { name: 'Reckoning', level: 12, rage: 5 }, // as Overpower
  holywrath: { name: 'Holy Wrath', level: 26, rage: 20 }, // as Thunder Clap
  hammerwrath: { name: 'Hammer of Wrath', level: 34, rage: 15 }, // as Execute
  // The Shaman's (Mana; each as its Hunter twin).
  frostshock: { name: 'Frost Shock', level: 1, rage: -15 }, // as Concussive Shot
  lightningbolt: { name: 'Lightning Bolt', level: 2, rage: 15 }, // as Arcane Shot
  chainlightning: { name: 'Chain Lightning', level: 6, rage: 20 }, // as Multi-Shot
  flameshock: { name: 'Flame Shock', level: 4, rage: 10 }, // as Poison Sting
  stormstrike: { name: 'Stormstrike', level: 14, rage: 0 }, // a passive, as Hunter's Mark: Lightning Bolt's target takes more
  searing: { name: 'Searing Totem', level: 10, rage: 0 }, // a passive, as Tame Beast: a totem planted by him, throwing fire
  earthbind: { name: 'Earthbind Totem', level: 22, rage: 15 }, // as Frost Trap: set at his feet
  earthshock: { name: 'Earth Shock', level: 12, rage: 5 }, // as Rapid Fire
  elemastery: { name: 'Elemental Mastery', level: 34, rage: 15 }, // as Kill Shot
  // The Druid's (each as its Warrior twin; Rage in Bear Form, Energy in Cat Form).
  pounce: { name: 'Pounce', level: 1, rage: -15 }, // as Charge
  claw: { name: 'Claw', level: 2, rage: 15 }, // as Heroic Strike (Maul in Bear Form)
  swipe: { name: 'Swipe', level: 6, rage: 20 }, // as Cleave
  rake: { name: 'Rake', level: 4, rage: 10 }, // as Rend
  faeriefire: { name: 'Faerie Fire', level: 14, rage: 0 }, // a passive, as Sunder Armour: Claw's target takes more
  shred: { name: 'Shred', level: 26, rage: 5 }, // as Overpower
  roar: { name: 'Demoralizing Roar', level: 12, rage: 20 }, // as Thunder Clap
  bite: { name: 'Ferocious Bite', level: 22, rage: 15 }, // as Execute
  // The interrupts (Steve 2026-12-18, from a WoW clip: "enemy cast bars, and interrupts"): each pops up while your
  // target is casting a spell (CAST) and breaks it off, locking the caster out of its spells for `lock` s, so it comes at
  // you in melee meanwhile. No damage, so one rank. Pummel in melee reach; Scatter Shot and its twins at range.
  pummel: { name: 'Pummel', level: 26, rage: 10, lock: 6 },
  scatter: { name: 'Scatter Shot', level: 34, rage: 10, lock: 6 },
  kick: { name: 'Kick', level: 12, rage: 10 }, // as Pummel
  rebuke: { name: 'Rebuke', level: 22, rage: 10 }, // as Pummel
  bash: { name: 'Bash', level: 34, rage: 10 }, // as Pummel
  counterspell: { name: 'Counterspell', level: 22, rage: 10 }, // as Scatter Shot
  silence: { name: 'Silence', level: 26, rage: 10 }, // as Scatter Shot
  spelllock: { name: 'Spell Lock', level: 12, rage: 10 }, // as Scatter Shot
  windshear: { name: 'Wind Shear', level: 26, rage: 10 }, // as Scatter Shot
} as const;
/** The classes whose area-control move goes off round them at once (Frost Nova, Psychic Scream, Howl of Terror) rather
 *  than waiting at their feet as Frost Trap (and Earthbind Totem) does. */
export const SPRUNG: string[] = ['mage', 'priest', 'warlock'];
/** The Paladin's Hammer of Justice: Charge's numbers, thrown (m/s), and the moment he takes to throw it (s). */
export const HAMMER = { speed: 24, recover: 0.35 };
/** Out of a fight the Rogue is stealthed: camps notice her only this close (a share of CAMP.aggro). */
export const STEALTH = 0.5;
export const NORMAL_SWING = 43;
export const ABILITY_SCALE: Record<Style, number> = { shield: 1, two: 1.3, dual: 0.85 };
/** The global cooldown: seconds after an instant ability before another. */
export const GCD = 1.2;
/** An instant ability's animation (Rend, Overpower, Execute): the hit after `windup`. */
export const STRIKE = { windup: 0.12, recover: 0.3, knock: 4, hitstop: 0.1 };
export const ABILITY_CLIPS: Record<'rend' | 'sunder' | 'overpower' | 'execute', Record<Style, Clip>> = {
  rend: { shield: SWING_CLIPS.shield.cleave, two: SWING_CLIPS.two.cleave, dual: SWING_CLIPS.dual.cleave },
  sunder: { shield: SWING_CLIPS.shield.heroic, two: SWING_CLIPS.two.heroic, dual: SWING_CLIPS.dual.heroic },
  overpower: { shield: { clip: '1H_Melee_Attack_Stab', from: 0.15, impact: 0.38, to: 0.9 }, two: { clip: '2H_Melee_Attack_Stab', from: 0.15, impact: 0.38, to: 0.9 }, dual: SWING_CLIPS.dual.heroic },
  execute: { shield: SWING_CLIPS.shield.heroic, two: SWING_CLIPS.two.heroic, dual: { clip: 'Dualwield_Melee_Attack_Chop', from: 0.3, impact: 0.55, to: 1.0 } },
};
/** Styles open by level (two-handed and dual wield specialisations), and the horse. */
export const STYLE_LEVEL: Record<Style, number> = { shield: 1, two: 18, dual: 30 };
export const MOUNT_LEVEL = 40; // (WoW's)
/** Defence and the hit table. Yours: dodge (base + Agility), parry (by style + Strength), block (a shield: base + per
 *  class of shield) stopping `blockReduce` of a hit; armour cuts what lands (armour / (armour + armourK × the
 *  attacker's level scale): a set of your level's takes off about a fifth). Theirs: every enemy dodges, armed ones
 *  parry too, more the higher their level above yours (LEVEL_GAP). */
export const DEFENCE = {
  armourK: 128, max: 0.3, blockMax: 0.5,
  dodge: 0.05, parry: { shield: 0.08, two: 0.05, dual: 0.05 } as Record<Style, number>, block: 0.1, blockPer: 0.01, blockReduce: 0.6,
  mobMin: 0.03, // (even mobs well below you dodge now and then, so Overpower comes up)
};
/** The level gap, as Classic WoW's hit tables (warcraft.wiki.gg: Attack table, Hit cap, Glancing blow, Crushing blow;
 *  a mob's defence and your weapon skill are 5 a level, so a level is 5 points). Against a mob `gap` levels above you:
 *  - you **miss** 5% + 0.5% a level up to two above, then 2% + 2% a level (8% at three, 10% at four);
 *  - it **dodges** 5% + 0.5% a level; armed ones **parry** as often up to two above, then 14% (+1.5% a level past three);
 *    shots can be dodged but not parried;
 *  - a **spell** (the casters' bolts and spells) can't be dodged or parried but misses (resisted) 4% + 1% a level up to
 *    two above, then 17% + 11% a level (28% at four);
 *  - **glancing blows**: 10% of your auto-attack swings + 10% a level (40% at three), each doing between `glanceLo` and
 *    `glanceHi` of the hit, less the wider the gap (about 95% even, 65% at three, 45% at four), and never a crit;
 *  - your crits come 1% a level less;
 *  - its blows **crush** (×1.5) once it's three or more above you: 15% + 10% a level (25% at four), unless
 *    dodged, parried or blocked; and your dodge, parry and block are 0.2% a level less.
 *  Below you, all of it eases off the same way (no miss, glance or crush under 0). */
export const LEVEL_GAP = {
  far: 3, // (where the steep part starts)
  miss: 0.05, missPer: 0.005, missFar: 0.02, missFarPer: 0.02,
  dodge: 0.05, dodgePer: 0.005,
  parryFar: 0.14, parryFarPer: 0.015,
  spell: 0.04, spellPer: 0.01, spellFar: 0.17, spellFarPer: 0.11, spellMin: 0.01, spellMax: 0.99,
  glance: 0.1, glancePer: 0.1, // (chance)
  glanceLo: [1.3, 0.05, 0.91] as const, glanceHi: [1.2, 0.03, 0.2, 0.99] as const, // (per point of the gap: 5 a level)
  critPer: 0.01,
  crush: 0.15, crushPer: 0.1, crushMult: 1.5,
  avoidPer: 0.002,
};

/** Rage: 0–100. Your main-hand swings give `swing` × the swing's seconds (the off hand half), taking damage gives
 *  `taken` × the share of your health it took, and Charge gives its own; abilities spend it. It never drains (no time
 *  pressure: docs/design.md). */
export const RAGE = { max: 100, swing: 3.2, taken: 40 };

/** Thunderclap, the rage ability: slam the ground, hitting and stunning everything around you (the Chieftain only
 *  takes the damage). */
export const THUNDERCLAP = {
  knock: 4, hitstop: 0.12, // (the rest in ABILITIES.thunderclap)
  windup: 0.32, recover: 0.38,
  clip: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4,
};

/** (Left from when the rage ability was chosen: saves still carry it. Thunder Clap is an ability now.) */
export type RageAbility = 'thunderclap' | 'whirlwind';
export const RAGE_ABILITIES: RageAbility[] = ['thunderclap'];

/* Enemy health (ENEMIES below) is set so a camp mob takes about three times the hits it used to at the character
 * level meant for its run level (your level's power keeps pace with the run levels: talents.ts levelPower); one- and
 * two-hit kills are for going back to lower runs. The Chieftain and his guards have twice their old health, and the
 * big hits (Charge, Overpower, Thunderclap, Whirlwind) were raised to match. */
export type EnemyType = 'sailback' | 'deadfurbolg' | 'frostsaber' | 'blackflamecaller' | 'blackdrakonid' | 'blackdrake' | 'blackwhelp' | 'shadowmage' | 'footpad' | 'jadeooze' | 'fencreeper' | 'plaguehound' | 'trogg' | 'troggcaster' | 'grub' | 'grubdevourer' | 'abomination' | 'abomspewer' | 'imp' | 'infernal' | 'imp' | 'plaguebear' | 'plagueboar' | 'pactwarlock' | 'pactenforcer' | 'chimaera' | 'treant' | 'treantcaster' | 'faerie' | 'shredder' | 'pterrordax' | 'owl' | 'chimaera' | 'nightwing' | 'windserpent' | 'skycoil' | 'deathstalker' | 'vulture' | 'roc' | 'goblincaster' | 'gravewarden' | 'plaguebrewer' | 'necromancer' | 'goblin' | 'minion' | 'brute' | 'chieftain' | 'archer' | 'skelmage' | 'guard' | 'wolf' | 'hobgoblin' | 'rat' | 'spider' | 'spiderlurker' | 'wasp' | 'snake' | 'frog' | 'zombie' | 'bandit' | 'thornhulk' | 'prickling' | 'woodbandit' | 'banditmage' | 'ogre' | 'ogremage' | 'bat'
  | 'snowling' | 'canyonwolf' | 'silvermane' | 'boar' | 'raider' | 'yeti' | 'sporeking' | 'lich' | 'bogtyrant' | 'sandreaver' | 'rimefiend'
  | 'orc' | 'stag' | 'fox' | 'raptor' | 'ooze' | 'spikeooze' | 'tarooze' | 'mushnub' | 'mushbrute' | 'mirefin' | 'ghost' | 'wraith'
  | 'whelp' | 'drake' | 'golemling' | 'golem' | 'witch' | 'bull' | 'strider' | 'armabee' | 'tribal' | 'monkroose' | 'birb' | 'wyrm' | 'hag' | 'thunderhoof' | 'witchdoctor'
  | 'harpy' | 'drakonid' | 'ironguard' | 'firebinder' | 'velociraptor' | 'trex' | 'triceratops' | 'stegosaurus' | 'parasaurolophus' | 'apatosaurus' | 'corsair' | 'finback' | 'jawbrute' | 'drowned' | 'gunner' | 'tentacle' | 'redgale' | 'naga' | 'kobold' | 'murloc' | 'tideseer' | 'nagacaster' | 'rockcaller' | 'quilboar' | 'earthcaller' | 'harpycaster' | 'drakonidcaster' | 'gnoll' | 'gnollmystic' | 'gnollbrute' | 'gnome' | 'sparkwright' | 'radguard' | 'ghoul' | 'orccaster' | 'centaur' | 'nightelf' | 'nightelfdruid' | 'centaurcaster' | 'centaurbrute'
  | 'dreadlord'
  | 'cryptfiend'
  | 'voidwalker' | 'harvestgolem' | 'harvestwatcher' | 'troll' | 'trollaxe' | 'trollhexer' | 'foresttroll' | 'foresttrollaxe' | 'sandtroll' | 'sandtrollhexer' | 'matriarch' | 'nightwarden' | 'tyrantking' | 'foresttrollhexer' | 'warlord' | 'jadelord' | 'owlbeast' | 'tarbeast' | 'bogbeast' | 'hyena' | 'tauren' | 'taurencaster' | 'furbolg' | 'furbolgshaman' | 'bear' | 'lion' | 'lioness' | 'gryphon' | 'tiger' | 'hippogryph' | 'worg' | 'worgen' | 'worgencaster' | 'felhound' | 'scorpid' | 'serpent' | 'silithid' | 'silithidreaver' | 'silithidwasp' | 'crab' | 'turtle' | 'makrura' | 'makrurabrute' | 'crocolisk' | 'basilisk' | 'kodo' | 'thunderlizard' | 'airelemental' | 'waterelemental' | 'rockelemental' | 'giant' | 'satyr' | 'satyrcaster' | 'satyrrogue' | 'banshee' | 'apparition' | 'dryad' | 'dryadthorn' | 'moonkin' | 'moonkincaster' | 'panther' | 'gargoyle' | 'gorilla' | 'silverback' | 'succubus' | 'felguard' | 'mossflayer' | 'mosscannibal' | 'icetroll' | 'icetrollhexer' | 'crusader' | 'inquisitor' | 'buccaneer' | 'magus';

/** Wild animals that leave you be until you attack them (or one of their camp): the Goldmeadows' boars, foxes, stags and tallgrass striders, and the
 *  jungle's plant-eating dinosaurs. The others (wolves, bulls, raptors, the devilsaur and the rest) come for you as
 *  soon as they notice you. */
export const PASSIVE: EnemyType[] = ['boar', 'giant', 'faerie', 'crab', 'kodo', 'fox', 'stag', 'strider', 'triceratops', 'stegosaurus', 'parasaurolophus', 'apatosaurus'];

export interface EnemyDef {
  hp: number; radius: number; speed: number;
  windup: number; active: number; recover: number; cooldown: number;
  reach: number; damage: number; arc: number;
  /** Heavy enemies shrug off normal hits mid-swing; only a parry or a charge stops them. */
  poise: boolean;
  knockScale: number;
  spawn: number; // seconds to rise from the ground
  hurt: number; // flinch time
  clipAttack: string; clipFrom: number; clipImpact: number; clipTo: number;
  /** Rooted where it stands (the cove's tentacles, reaching up out of the shallows): it never walks, paces or gets
   *  pushed; you go to it. */
  rooted?: boolean;
  /** Ranged enemies keep their distance and shoot: a projectile of this kind, speed (m/s) and preferred range (m). */
  ranged?: { shot: 'spear' | 'bolt' | 'fireball' | 'waterbolt' | 'rock' | 'lightning' | 'axe' | 'hex' | 'shadow' | 'moonfire'; speed: number; range: number };
  /** A shot it also has, for when you're out of its reach: it doesn't keep its distance (as `ranged` does) but keeps
   *  coming, and between its blows fires this at you from beyond its reach (a thunder lizard's lightning from its horn). */
  bolt?: { shot: 'lightning'; speed: number; range: number };
}

export const ENEMIES: Record<EnemyType, EnemyDef> = {
  // The carrion grubs (Steve, 2026-12-16; the Plaguelands' fat maggots, parked in the haunted woods till that zone
  // ships): slow crawlers that rear up and lunge with a bite of their mandibles. The Devourer is the bigger, tougher one.
  grub: { hp: 150, radius: 0.42, speed: 2.4, windup: 0.95, active: 0.08, recover: 0.6, cooldown: 1.4, reach: 1.3, damage: 11, arc: 1.3, poise: false, knockScale: 0.7, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.62, clipTo: 1.2 },
  grubdevourer: { hp: 260, radius: 0.58, speed: 2.3, windup: 1.0, active: 0.08, recover: 0.65, cooldown: 1.5, reach: 1.6, damage: 17, arc: 1.4, poise: false, knockScale: 0.45, spawn: 0.6, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.62, clipTo: 1.2 },
  // The haunted woods' deathless (built in Blender, scripts/blender/forsaken.py): the free risen dead, gaunt and rotting in
  // their old gear. Wardens in an iron helm and spiked pauldrons with a cleaver; plaguebrewers in long dark-green hooded
  // robes, throwing flasks of glowing green plague from range; deathstalkers, hooded, quick, a dagger in each hand.
  gravewarden: { hp: 160, radius: 0.45, speed: 3.1, windup: 0.95, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.6, damage: 13, arc: 1.4, poise: false, knockScale: 0.95, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  plaguebrewer: { hp: 115, radius: 0.42, speed: 2.9, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Throw', clipFrom: 0.1, clipImpact: 0.55, clipTo: 0.95, ranged: { shot: 'hex', speed: 9, range: 9 } },
  deathstalker: { hp: 125, radius: 0.42, speed: 3.7, windup: 0.75, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 11, arc: 1.4, poise: false, knockScale: 1.05, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.38, clipTo: 0.8 },
  // The Blightsworn Necromancer (scripts/blender/necromancer.py): a living cultist of the plague, after Classic's Cult of
  // the Damned (Scholomance, Stratholme, the Plaguelands): black robe, tall pointed hat, a staff with a green crystal. He
  // keeps back among the dead he raised and throws shadow bolts. In the haunted woods' skeleton and zombie camps until
  // the Plaguelands come.
  necromancer: { hp: 120, radius: 0.42, speed: 2.8, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'shadow', speed: 9, range: 9.5 } },
  goblin: { hp: 84, radius: 0.4, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.25, damage: 6, arc: 1.6, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  minion: { hp: 120, radius: 0.42, speed: 2.7, windup: 0.95, active: 0.08, recover: 0.5, cooldown: 1.3, reach: 1.4, damage: 9, arc: 1.6, poise: false, knockScale: 1, spawn: 1.6, hurt: 0.4, clipAttack: '1H_Melee_Attack_Slice_Diagonal', clipFrom: 0.1, clipImpact: 0.45, clipTo: 1.0 },
  chieftain: { hp: 1300, radius: 0.9, speed: 2.3, windup: 1.4, active: 0.12, recover: 0.9, cooldown: 1.6, reach: 2.7, damage: 30, arc: 1.6, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: '1H_Melee_Attack_Jump_Chop', clipFrom: 0.15, clipImpact: 0.8, clipTo: 1.33 },
  archer: { hp: 102, radius: 0.42, speed: 2.8, windup: 0.9, active: 0.05, recover: 0.6, cooldown: 1.6, reach: 1.2, damage: 8, arc: 1, poise: false, knockScale: 1, spawn: 1.6, hurt: 0.4, clipAttack: '1H_Ranged_Shoot', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0, ranged: { shot: 'bolt', speed: 13, range: 8 } },
  skelmage: { hp: 135, radius: 0.42, speed: 2.4, windup: 1.1, active: 0.05, recover: 0.7, cooldown: 2.2, reach: 1.2, damage: 16, arc: 1, poise: false, knockScale: 1, spawn: 1.6, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 8.5, range: 9 } },
  // The forest's wolves: quick, fragile, in packs; a short bite with a readable lunge.
  wolf: { hp: 66, radius: 0.45, speed: 4.6, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 5, arc: 1.4, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The cave's vermin: rats (quick, weak, in swarms; a hit interrupts them) and spiders (heavier, a slow venomous lunge
  // that can't be interrupted).
  // Spiders (scripts/blender/spider.py, on Quaternius's spider rig): the Shadeweb Widow above, the cave's; and the
  // Thornleg Lurker, Moonwood's, in nests: bigger, tougher and a little quicker, a lunge just as heavy and unstoppable.
  spiderlurker: { hp: 260, radius: 0.5, speed: 3.7, windup: 0.95, active: 0.1, recover: 0.7, cooldown: 1.4, reach: 1.6, damage: 16, arc: 1.3, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: 'Spider_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  rat: { hp: 45, radius: 0.4, speed: 4.4, windup: 0.6, active: 0.08, recover: 0.45, cooldown: 0.9, reach: 1.1, damage: 4, arc: 1.4, poise: false, knockScale: 1.5, spawn: 0.5, hurt: 0.3, clipAttack: 'Rat_Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The swamp's: frogs (weak hoppers), wasps (fast, fragile stingers) and snakes (a long, readable lunge; a hit can
  // stop it).
  frog: { hp: 70, radius: 0.5, speed: 3.6, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.3, damage: 6, arc: 1.4, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.3, clipAttack: 'Frog_Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  wasp: { hp: 50, radius: 0.45, speed: 4.8, windup: 0.55, active: 0.08, recover: 0.45, cooldown: 0.9, reach: 1.3, damage: 5, arc: 1.4, poise: false, knockScale: 1.6, spawn: 0.5, hurt: 0.25, clipAttack: 'Wasp_Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The snake is the Bogscale Adder (scripts/blender/serpent.py adder): a big banded ground snake, the front raised to
  // strike. The Bogscale Serpent beside it is the rearing hooded serpent of Wailing Caverns and Zul'Gurub (serpent.py
  // serpent): slow, tough and tall; it draws its hood back and strikes down over a long reach. Can't be interrupted.
  serpent: { hp: 250, radius: 0.6, speed: 2.9, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.5, reach: 2.3, damage: 17, arc: 1.1, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: 'Serpent_Strike', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  snake: { hp: 140, radius: 0.55, speed: 3.2, windup: 0.95, active: 0.1, recover: 0.6, cooldown: 1.3, reach: 1.9, damage: 13, arc: 1.0, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.3, clipAttack: 'Adder_Strike', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // The crypt's zombies (Mouldering Dead): slow and sturdy, both fists brought down overhead, a swing you can see
  // coming. A hit interrupts it.
  zombie: { hp: 150, radius: 0.45, speed: 2.2, windup: 1.0, active: 0.08, recover: 0.6, cooldown: 1.4, reach: 1.4, damage: 11, arc: 1.4, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.95 },
  // Ghouls (Gravegnaw Ghouls): the zombie's quick, frail kin; they come loping in and rake with both claws, a short
  // wind-up, often.
  // The abominations (Steve, 2026-12-15; the Plaguelands' brutes, parked in the haunted woods till that zone ships): huge, slow
  // and hard-hitting. The Butcher hacks with his cleaver; the Spewer keeps back and spits bile.
  abomination: { hp: 420, radius: 0.8, speed: 2.1, windup: 1.3, active: 0.1, recover: 0.85, cooldown: 1.9, reach: 2.1, damage: 26, arc: 1.7, poise: true, knockScale: 0.25, spawn: 0.6, hurt: 0.25, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The Mossrot trolls (Steve, 2026-12-16: "moss flayers", Classic's Mossflayer tribe of Zul'Mashar; parked in the haunted
  // woods till the Plaguelands ship): the Shambler is one of their risen dead, hunched and white-haired, raking with
  // both claws like the ghoul but slower and tougher; the Cannibal one of the living, the troll witch doctor's hexes.
  mossflayer: { hp: 170, radius: 0.5, speed: 3.0, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.6, damage: 13, arc: 1.4, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.95 },
  mosscannibal: { hp: 120, radius: 0.48, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 16, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'hex', speed: 9, range: 9 } },
  abomspewer: { hp: 340, radius: 0.8, speed: 2.0, windup: 1.2, active: 0.05, recover: 0.8, cooldown: 2.3, reach: 1.6, damage: 20, arc: 1, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.3, clipAttack: 'Throw', clipFrom: 0.1, clipImpact: 0.55, clipTo: 0.95, ranged: { shot: 'hex', speed: 8, range: 9 } },
  ghoul: { hp: 100, radius: 0.45, speed: 3.8, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.5, damage: 9, arc: 1.4, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.95 },
  // The desert's: bandits (quick blades, in gangs), pricklings (small biting cacti) and thornhulks (big cactus brutes
  // that can't be interrupted).
  bandit: { hp: 95, radius: 0.42, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.35, damage: 8, arc: 1.6, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  prickling: { hp: 60, radius: 0.45, speed: 3.4, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.2, damage: 5, arc: 1.4, poise: false, knockScale: 1.4, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite_Front', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The desert's carrion birds (scripts/blender/vulture.py: their own rig, always on the wing): vultures in flocks,
  // hovering, then a swoop that rakes with the talons (a readable rear-up first); a hit knocks one out of it. Further
  // in, the rocs: the same bird twice the size in red, a heavier rake that can't be interrupted.
  // The red canyons' wind serpents (scripts/blender/windserpent.py: a rig of their own, always on the wing): the
  // Windfang Serpent, in twos and threes, hanging upright in the air on its wings, rearing back and striking in with a
  // bite; further in, the Elder Skycoil, the same serpent half as big again in lilac and white, keeping back and
  // breathing lightning (the old world's wind serpents' Lightning Breath).
  windserpent: { hp: 120, radius: 0.55, speed: 3.9, windup: 0.8, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.7, damage: 10, arc: 1.2, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  skycoil: { hp: 250, radius: 0.75, speed: 3.3, windup: 1.1, active: 0.05, recover: 0.7, cooldown: 2.2, reach: 1.6, damage: 18, arc: 1, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: 'Breath', clipFrom: 0.05, clipImpact: 0.5, clipTo: 1.0, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // The jungle's pterrordaxes (scripts/blender/pterrordax.py: their own rig, always on the wing): Amberwing
  // Pterrordaxes in twos to fours, hovering on great tan wings; it rears back with its wings high and its long beak
  // gaping, then lunges in and snaps (Bite: the snap at half way).
  pterrordax: { hp: 130, radius: 0.6, speed: 4.4, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.25, reach: 1.8, damage: 10, arc: 1.3, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.5, clipTo: 1.0 },
  vulture: { hp: 90, radius: 0.5, speed: 4.2, windup: 0.75, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.6, damage: 8, arc: 1.5, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Rake', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  // Moonwood's owls (scripts/blender/owl.py: the vulture's kind of bird rig, always on the wing): snowy owls in
  // parliaments, as Classic Teldrassil's strigid owls and Winterspring's (Steve, 2026-12-15: one owl type). They rear back on raised wings and rake with their talons, landing at 55%.
  owl: { hp: 150, radius: 0.55, speed: 4.4, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.7, damage: 13, arc: 1.5, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.3, clipAttack: 'Rake', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  // Moonwood's faerie dragons (scripts/blender/faeriedragon.py: a rig of their own, always on the wing): Glimmerwing
  // flights, as Classic Feralas's Sprite Darters: little turquoise lizards on butterfly wings, leaving you be until hit
  // (PASSIVE). One form (Steve 2026-12-15: only the lighter one). It rears back and darts in to bite, snapping at 50%.
  faerie: { hp: 110, radius: 0.5, speed: 4.6, windup: 0.75, active: 0.08, recover: 0.45, cooldown: 1.15, reach: 1.5, damage: 11, arc: 1.4, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.5, clipTo: 1.0 },
  roc: { hp: 280, radius: 0.75, speed: 3.6, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.6, reach: 2.1, damage: 17, arc: 1.6, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: 'Rake', clipFrom: 0.0, clipImpact: 0.55, clipTo: 1.0 },
  // The red canyons' chimaeras (scripts/blender/chimaera.py: their own rig, always on the wing): two-headed, hovering on
  // broad gold wings; they rear back and lunge, both heads snapping (the left a beat ahead). Big and heavy: can't be interrupted.
  chimaera: { hp: 320, radius: 0.8, speed: 3.6, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.6, reach: 2.4, damage: 18, arc: 1.7, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.25, clipAttack: 'Bite', clipFrom: 0.0, clipImpact: 0.55, clipTo: 1.0 },
  thornhulk: { hp: 330, radius: 0.65, speed: 2.2, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.7, reach: 1.9, damage: 20, arc: 1.4, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Punch', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  spider: { hp: 200, radius: 0.55, speed: 3.4, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.4, reach: 1.6, damage: 14, arc: 1.2, poise: true, knockScale: 0.6, spawn: 0.6, hurt: 0.25, clipAttack: 'Spider_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // The forest's Redmask Cutthroats (the desert's bandits in red masks and brown leather: quick blades, in gangs), and ogres (worth two goblin bruisers:
  // very slow, a huge, wide maul swing that can't be interrupted; the two-headed Twinmage hangs back and hurls fireballs). The cave's bats: quick, fragile, in flocks.
  woodbandit: { hp: 95, radius: 0.42, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.35, damage: 8, arc: 1.6, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  footpad: { hp: 95, radius: 0.42, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.35, damage: 8, arc: 1.6, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The Redmask Firebrand: the outlaws' renegade fire mage, in with the cutthroats from the second tier on; keeps back
  // and throws fire.
  banditmage: { hp: 90, radius: 0.42, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 10, range: 9 } },
  shadowmage: { hp: 90, radius: 0.42, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 10, range: 9 } },
  ogre: { hp: 720, radius: 0.85, speed: 2.0, windup: 1.45, active: 0.12, recover: 0.95, cooldown: 2.0, reach: 2.4, damage: 34, arc: 1.8, poise: true, knockScale: 0.15, spawn: 0.6, hurt: 0.2, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  ogremage: { hp: 420, radius: 0.85, speed: 2.0, windup: 1.2, active: 0.05, recover: 0.8, cooldown: 2.4, reach: 1.6, damage: 22, arc: 1, poise: false, knockScale: 0.3, spawn: 0.6, hurt: 0.3, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 8.5, range: 10 } },
  // The cave's bats (scripts/blender/bat.py: their own rig, always on the wing): Gloomfang Bats in flocks; Pallid
  // Nightwings (the bat in ash grey and pale pink, drawn bigger) among the later ones. It rears back with its wings
  // thrown high and its mouth gaping, then lunges in and bites (Bite: the snap at half way).
  bat: { hp: 80, radius: 0.5, speed: 4.6, windup: 0.7, active: 0.08, recover: 0.45, cooldown: 1.1, reach: 1.5, damage: 7, arc: 1.4, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.25, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.5, clipTo: 1.0 },
  nightwing: { hp: 240, radius: 0.7, speed: 4.0, windup: 0.9, active: 0.1, recover: 0.6, cooldown: 1.5, reach: 1.9, damage: 15, arc: 1.5, poise: true, knockScale: 0.6, spawn: 0.6, hurt: 0.25, clipAttack: 'Bite', clipFrom: 0.0, clipImpact: 0.5, clipTo: 1.0 },
  // The goblins' heavy, the crew's hired muscle in iron with a spiked mace and a buckler (the brute's job up top).
  // The Highbough Wilds' treants (scripts/blender/treant.py, a smooth walking tree on KayKit's Barbarian rig), as Classic's Warpwood
  // treants of Dire Maul, Feralas's Wandering Forest Walkers and Felwood's Irontree Stompers: the Oldbough Stomper, slow and
  // heavy, a long clawed swipe; the Oldbough Tangler (violet leaves, vines round its arms) keeps back and hurls green bolts
  // of the wild. Both barely moved by knockback; can't be interrupted.
  treant: { hp: 400, radius: 0.5, speed: 2.3, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 1.6, damage: 22, arc: 1.6, poise: true, knockScale: 0.25, spawn: 0.6, hurt: 0.25, clipAttack: 'Unarmed_Melee_Attack_Punch_A', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.2 },
  treantcaster: { hp: 300, radius: 0.8, speed: 2.2, windup: 1.15, active: 0.05, recover: 0.8, cooldown: 2.3, reach: 1.6, damage: 18, arc: 1, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.3, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'hex', speed: 8.5, range: 10 } },
  // The goblin crews' Timbergrinder Shredder (scripts/blender/shredder.py, a new walker on the Barbarian's rig), as Classic
  // Stonetalon's and Ashenvale's logging shredders: slow, heavy, a long reach with the buzz saw on its right arm. Can't be interrupted.
  shredder: { hp: 460, radius: 0.85, speed: 2.3, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.9, reach: 2.4, damage: 26, arc: 1.5, poise: true, knockScale: 0.25, spawn: 0.6, hurt: 0.25, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  hobgoblin: { hp: 360, radius: 0.6, speed: 2.2, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 1.9, damage: 22, arc: 1.4, poise: true, knockScale: 0.3, spawn: 0.5, hurt: 0.25, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The snowfields': snowlings (little yetis in swarms), ice wolves (a pack hunter, a little tougher than the forest's),
  // frost raiders (axe-men, in war parties) and yetis (the Rimehorn Yeti, rebuilt WoW-style, scripts/blender/yeti.py: the heavy,
  // a slow two-fisted smash that can't be interrupted).
  snowling: { hp: 60, radius: 0.45, speed: 3.5, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.2, damage: 5, arc: 1.4, poise: false, knockScale: 1.4, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite_Front', clipFrom: 0, clipImpact: 0.25, clipTo: 0.4 },
  canyonwolf: { hp: 80, radius: 0.45, speed: 4.6, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 6, arc: 1.4, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  silvermane: { hp: 90, radius: 0.45, speed: 4.6, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 7, arc: 1.4, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 }, // (the Hinterlands' Silvermane Wolf, in the wild plains' highlands until that zone ships: the timber wolf in silver-white, a touch tougher)
  raider: { hp: 110, radius: 0.42, speed: 3.4, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.4, damage: 9, arc: 1.6, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'SwordSlash', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.0 },
  yeti: { hp: 380, radius: 0.65, speed: 2.2, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 1.9, damage: 22, arc: 1.4, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.12, clipImpact: 0.56, clipTo: 0.85 },
  // The forest's orcs (warriors with their wolves; a heavy cleaver swing), and its wild beasts on their own: stags
  // (a slow, hard antler charge that can't be stopped) and foxes (quick, weak). The red canyons' raptors (fast biters, in
  // packs). The cave's oozes (spiked, in clusters) and mushnubs (little fungi; the grown ones heavy). The swamp's oozes
  // and mirefins (fishmen in shoals). The crypt's ghosts (drifting, a cold touch) and wraiths (flying skulls, a hard
  // butt that can't be stopped).
  orc: { hp: 170, radius: 0.5, speed: 3.0, windup: 0.95, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.6, damage: 13, arc: 1.6, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  stag: { hp: 190, radius: 0.6, speed: 4.2, windup: 1.05, active: 0.1, recover: 0.6, cooldown: 1.5, reach: 1.8, damage: 15, arc: 1.2, poise: true, knockScale: 0.5, spawn: 0.5, hurt: 0.25, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.8 },
  fox: { hp: 50, radius: 0.4, speed: 4.6, windup: 0.6, active: 0.08, recover: 0.45, cooldown: 0.9, reach: 1.15, damage: 4, arc: 1.4, poise: false, knockScale: 1.5, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  raptor: { hp: 90, radius: 0.5, speed: 4.6, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.4, damage: 7, arc: 1.4, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.4, clipTo: 0.83 },
  ooze: { hp: 120, radius: 0.6, speed: 2.6, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.6, damage: 9, arc: 1.5, poise: false, knockScale: 0.9, spawn: 0.6, hurt: 0.3, clipAttack: 'Slam', clipFrom: 0.1, clipImpact: 0.56, clipTo: 1.1 },
  jadeooze: { hp: 120, radius: 0.6, speed: 2.6, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.6, damage: 9, arc: 1.5, poise: false, knockScale: 0.9, spawn: 0.6, hurt: 0.3, clipAttack: 'Slam', clipFrom: 0.1, clipImpact: 0.56, clipTo: 1.1 },
  spikeooze: { hp: 110, radius: 0.5, speed: 2.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.3, damage: 9, arc: 1.4, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite_Front', clipFrom: 0, clipImpact: 0.25, clipTo: 0.4 },
  tarooze: { hp: 170, radius: 0.65, speed: 2.5, windup: 0.9, active: 0.08, recover: 0.65, cooldown: 1.4, reach: 1.7, damage: 12, arc: 1.5, poise: false, knockScale: 0.7, spawn: 0.6, hurt: 0.3, clipAttack: 'Slam', clipFrom: 0.1, clipImpact: 0.56, clipTo: 1.1 },
  mushnub: { hp: 55, radius: 0.45, speed: 3.3, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.2, damage: 5, arc: 1.4, poise: false, knockScale: 1.4, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite_Front', clipFrom: 0, clipImpact: 0.25, clipTo: 0.4 },
  mushbrute: { hp: 340, radius: 0.65, speed: 2.3, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.7, reach: 1.8, damage: 20, arc: 1.4, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Bite_Front', clipFrom: 0, clipImpact: 0.25, clipTo: 0.4 },
  mirefin: { hp: 120, radius: 0.45, speed: 3.2, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.4, damage: 9, arc: 1.6, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  ghost: { hp: 100, radius: 0.45, speed: 3.0, windup: 0.9, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.4, damage: 9, arc: 1.4, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.3, clipAttack: 'Punch', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  wraith: { hp: 220, radius: 0.55, speed: 3.4, windup: 1.1, active: 0.1, recover: 0.7, cooldown: 1.5, reach: 1.6, damage: 16, arc: 1.2, poise: true, knockScale: 0.5, spawn: 0.5, hurt: 0.25, clipAttack: 'Headbutt', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The dragon peaks': whelps (small dragons that keep back and spit fire), drakes (the heavy: a hard, wide bite) and
  // fire elementals (type ids kept from the cinder golems they replaced, 2026-12-14: 'golemling' the Ember Elemental, a
  // brute of living flame in threes, 'golem' the Magma Behemoth, floating basalt and lava, slow and very hard to stop). The haunted
  // woods': witches (keep back and hurl fire). The wild plains': bulls (a heavy charge that can't be stopped) and
  // tallgrass striders (plainstriders: big flightless birds on long legs, in flocks; they leave you be, then peck). The jungle's: tribesmen (spears, in war parties), birbs (quick, fragile
  // pecking birds), armabees (armoured bees) and monkrooses (the heavy: a big, wide swipe).
  whelp: { hp: 85, radius: 0.45, speed: 3.2, windup: 0.95, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 11, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0, ranged: { shot: 'fireball', speed: 9, range: 8 } },
  blackwhelp: { hp: 85, radius: 0.45, speed: 3.2, windup: 0.95, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 11, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0, ranged: { shot: 'fireball', speed: 9, range: 8 } },
  // The dragon peaks' harpies (the first mob built in Blender, scripts/blender/harpy.py): quick, in flocks, a wide
  // two-winged swipe (the knight's two-handed chop, her wings sweeping down).
  // The pirate cove's naga (built in Blender, scripts/blender/naga.py): serpent-folk wardens of the shallows, in
  // pairs and threes, a long trident thrust (the knight's two-handed stab) that reaches past a sword's.
  naga: { hp: 150, radius: 0.5, speed: 3.3, windup: 0.95, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.9, damage: 12, arc: 1.0, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.2, clipImpact: 0.75, clipTo: 1.3 },
  // The cave's kobolds (built in Blender, scripts/blender/kobold.py): small, hunched rat-folk diggers in gangs, a
  // candle on the head and a pickaxe in hand; weak alone, quick, an overhead pick chop (the rogue's one-handed chop).
  kobold: { hp: 85, radius: 0.4, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.3, reach: 1.35, damage: 8, arc: 1.2, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The swamp's murlocs (scripts/blender/murloc.py): hunched frog-fish folk with a crest of fins, in shoals of three
  // to five; a quick, darting jab of a short fishing spear (the rogue's one-handed stab). Their Tideseers
  // (scripts/blender/murloc_caster.py, on the murloc) keep back and fling bolts of seawater from a clam-topped staff.
  murloc: { hp: 95, radius: 0.42, speed: 3.7, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.5, damage: 8, arc: 1.0, poise: false, knockScale: 1.15, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Stab', clipFrom: 0.12, clipImpact: 0.4, clipTo: 0.9 },
  tideseer: { hp: 95, radius: 0.42, speed: 3.1, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 12, arc: 1, poise: false, knockScale: 1.15, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'waterbolt', speed: 9, range: 9 } },
  // The wild plains' centaurs (scripts/blender/centaur.py: KayKit's Barbarian from the waist up on a horse's body of
  // its own): big, quick nomad raiders in war bands of two to four; rears up on its hind legs as the axe goes back
  // and stamps down as it lands (the one-handed chop), a wide, heavy blow. Too big to stagger.
  centaur: { hp: 240, radius: 0.75, speed: 4.4, windup: 1.0, active: 0.1, recover: 0.6, cooldown: 1.6, reach: 2.1, damage: 16, arc: 1.6, poise: true, knockScale: 0.45, spawn: 0.6, hurt: 0.3, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // Their casters, the windseers (scripts/blender/centaur_caster.py, on the centaur with KayKit's Rogue from the waist up):
  // keep back among the warhoofs and hurl crackling bolts of lightning from a golden staff.
  centaurcaster: { hp: 150, radius: 0.7, speed: 3.8, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // Their heavy brutes, the ironhoofs (scripts/blender/centaur_mauler.py, on the centaur): helmed and plated in red,
  // a great two-handed warhammer; slow, and the hammer comes down hard (they rear as it goes up).
  centaurbrute: { hp: 340, radius: 0.8, speed: 3.6, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 2.0, reach: 2.3, damage: 24, arc: 1.8, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // The naga's casters (scripts/blender/naga_caster.py, built on the Naga): sea-witches with a staff and a fin hood,
  // standing off about 9 m among the tidewardens and hurling bolts of seawater.
  nagacaster: { hp: 120, radius: 0.5, speed: 2.8, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'waterbolt', speed: 9, range: 9 } },
  // The wild plains' quillbacks (scripts/blender/quilboar.py): hunched boar-folk brutes with a crest of quills, in war
  // bands; a thorn-studded club brought down overhead (the barbarian's one-handed chop).
  tauren: { hp: 300, radius: 0.6, speed: 3.1, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.1, damage: 20, arc: 1.8, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.3, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  taurencaster: { hp: 170, radius: 0.6, speed: 2.9, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 16, arc: 1, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  quilboar: { hp: 120, radius: 0.5, speed: 3.3, windup: 0.9, active: 0.08, recover: 0.55, cooldown: 1.4, reach: 1.5, damage: 11, arc: 1.2, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The quillbacks' earth-caster (scripts/blender/quilboar_caster.py, on the tusker): in a long red robe, keeps back
  // and hurls glowing rocks from a root-bound staff.
  earthcaller: { hp: 110, radius: 0.5, speed: 2.9, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'rock', speed: 9, range: 9 } },
  // The kobolds' earth-caster (scripts/blender/kobold_geomancer.py, on the kobold): keeps back and hurls glowing rocks.
  // The goblins' caster: keeps his distance and hurls fireballs.
  // The Cackling Imp (scripts/blender/imp.py, KayKit Barbarian rig): a small pale-grey demon with long ridged horns, broad
  // ears and a grin of little teeth, legs wreathed in fire; as Classic's imps, it keeps its distance and throws firebolts.
  imp: { hp: 80, radius: 0.35, speed: 3.6, windup: 0.85, active: 0.05, recover: 0.55, cooldown: 1.8, reach: 1.1, damage: 11, arc: 1, poise: false, knockScale: 1.4, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 10, range: 9 } },
  goblincaster: { hp: 90, radius: 0.4, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 8.5, range: 9 } },
  rockcaller: { hp: 90, radius: 0.4, speed: 3.0, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 12, arc: 1, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'rock', speed: 9, range: 9 } },
  // The harpies' spellcasters (scripts/blender/harpy_caster.py, built on the Harpy): Stormcallers, in storm violet
  // with a crown of cyan plumes, keeping about 9 m back among the flock and hurling crackling bolts of lightning.
  harpycaster: { hp: 105, radius: 0.45, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // The drakonids' caster (scripts/blender/drakonid.py caster, on the broodguard): hooded, keeps back and casts fireballs from a staff.
  drakonidcaster: { hp: 170, radius: 0.55, speed: 2.9, windup: 1.1, active: 0.05, recover: 0.65, cooldown: 2.2, reach: 1.2, damage: 18, arc: 1, poise: false, knockScale: 0.8, spawn: 0.6, hurt: 0.35, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 9, range: 9 } },
  blackflamecaller: { hp: 170, radius: 0.55, speed: 2.9, windup: 1.1, active: 0.05, recover: 0.65, cooldown: 2.2, reach: 1.2, damage: 18, arc: 1, poise: false, knockScale: 0.8, spawn: 0.6, hurt: 0.35, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 9, range: 9 } },
  // The Embervein dwarves of the dragon peaks (scripts/blender/dwarf.py, dwarf_caster.py): the Ironguard, short and broad in
  // blackened plate behind a shield, a heavy hammer, barely knocked back; the Firebinder keeps back and hurls fire.
  ironguard: { hp: 280, radius: 0.5, speed: 2.7, windup: 1.1, active: 0.08, recover: 0.7, cooldown: 1.7, reach: 1.4, damage: 17, arc: 1.2, poise: false, knockScale: 0.5, spawn: 0.5, hurt: 0.3, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  firebinder: { hp: 150, radius: 0.5, speed: 2.7, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 16, arc: 1, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 9, range: 9 } },
  // The dragon peaks' drakonid (built in Blender on KayKit's Barbarian, scripts/blender/drakonid.py): hulking
  // dragonkin broodguards, hunched, in pairs among the drakes, a long glaive swept down in both hands (the knight's
  // two-handed chop): a hard, wide cut that can't be stopped.
  // The cave's troggs (scripts/blender/trogg.py, on KayKit's Barbarian): Gravelback Skullbashers, hunched, long-armed
  // cave brutes crusted with stone, in bands; a stone-studded club brought down overhead (the barbarian's one-handed chop).
  trogg: { hp: 130, radius: 0.5, speed: 3.3, windup: 0.95, active: 0.08, recover: 0.55, cooldown: 1.4, reach: 1.6, damage: 12, arc: 1.3, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // Their earth-casters (scripts/blender/trogg_caster.py, on the trogg): Gravelback Geomancers, slate-blue, in a hide
  // mantle, a rough stone in the fist; keep back and hurl rocks.
  troggcaster: { hp: 105, radius: 0.5, speed: 3.0, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'rock', speed: 9, range: 9 } },
  // The Highbough Wilds' gnolls (built in Blender on KayKit's Barbarian, scripts/blender/gnoll.py): hunched hyena-men in packs.
  // Scavengers: a crude cleaver brought down overhead (the one-handed chop), a little tougher than a kobold.
  orccaster: { hp: 125, radius: 0.5, speed: 2.9, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 0.95, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'shadow', speed: 9, range: 9 } },
  gnoll: { hp: 110, radius: 0.45, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.3, reach: 1.5, damage: 10, arc: 1.3, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // Night elves (scripts/blender/nightelf.py and nightelf_druid.py, on KayKit's Rogue and Knight): Nightwood
  // Sentinels, quick and tall, a crescent glaive swept down across (a long reach), and their Druids, in brown hooded robes
  // with a leafy staff (as Classic WoW's druids; Steve), keeping about 9 m back and calling down lightning.
  nightelf: { hp: 150, radius: 0.45, speed: 3.9, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.3, reach: 1.8, damage: 12, arc: 1.5, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Slice_Diagonal', clipFrom: 0.1, clipImpact: 0.45, clipTo: 1.0 },
  // Bears (scripts/blender/bear.py, a new body on Quaternius's wolf rig): the snowfields' Highland Grizzly, as the bears of
  // Classic Dun Morogh, Alterac and Winterspring. Heavy and quick, in pairs and threes: a lunging bite and swipe.
  // Scorpids (scripts/blender/scorpid.py, a new body on Quaternius's spider rig, a tail of new bones): the desert's
  // Sandsting Scorpid, as the scorpids of Classic Tanaris, Durotar and Silithus. Wide, low and tough; the claws snap
  // and the sting whips over its head (a long reach). Can't be interrupted.
  // Thunder lizards (scripts/blender/thunderlizard.py, a new smooth body on Quaternius's bull rig and its clips, the
  // kodo's road): the wild plains' Stormback Thunder Lizard, as the thunder lizards of Classic's Durotar, Barrens and
  // Desolace: a low rhino of a lizard with a double row of crystal plates down its back; heavy and hard to shift, it
  // lowers its horned head and butts, and from further off throws lightning from its horn as it comes (never backing off).
  thunderlizard: { hp: 300, radius: 1.1, speed: 3.5, windup: 0.95, active: 0.1, recover: 0.75, cooldown: 1.5, reach: 2.4, damage: 16, arc: 1.3, poise: true, knockScale: 0.35, spawn: 0.7, hurt: 0.25, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0, bolt: { shot: 'lightning', speed: 12, range: 11 } },
  // Kodos (scripts/blender/kodo.py, a new smooth body on Quaternius's bull rig and its clips): the red canyons' Ashback
  // Kodo, as the kodos of Classic's Barrens and Desolace: huge, slow and placid (they leave you be until one of the herd
  // is hit), then a lowered head and a heavy swing of the horns (a long reach). Hard to knock about; can't be interrupted.
  kodo: { hp: 360, radius: 1.3, speed: 3.2, windup: 1.05, active: 0.1, recover: 0.8, cooldown: 1.6, reach: 2.6, damage: 18, arc: 1.4, poise: true, knockScale: 0.3, spawn: 0.7, hurt: 0.25, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  // Basilisks (scripts/blender/basilisk.py, a new six-legged body on Quaternius's spider rig, new neck, jaw and tail
  // bones): the red canyons' Crystalback Basilisk, as the basilisks of Classic's Badlands, Blasted Lands and Desolace.
  // Slow and armoured; rears back and snaps its jaws shut in a lunge. Can't be interrupted.
  basilisk: { hp: 260, radius: 0.85, speed: 3.0, windup: 1.0, active: 0.1, recover: 0.75, cooldown: 1.5, reach: 1.9, damage: 16, arc: 1.2, poise: true, knockScale: 0.45, spawn: 0.6, hurt: 0.25, clipAttack: 'Basilisk_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // Crocolisks (scripts/blender/crocolisk.py, a body, rig and clips of their own on the dragon kit): the swamp's
  // Mirejaw Crocolisk, as the six-legged crocolisks of the Wetlands, Stranglethorn and Dustwallow. Long, low and
  // tough; slow on land, the long snout lunges and snaps (a long reach). Can't be interrupted.
  crocolisk: { hp: 210, radius: 0.6, speed: 3.3, windup: 0.9, active: 0.08, recover: 0.65, cooldown: 1.35, reach: 1.9, damage: 14, arc: 1.1, poise: true, knockScale: 0.6, spawn: 0.6, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // The Ridgesail Basker (scripts/blender/sailback.py, the crocolisk's road on the dragon kit): Emberfern Crater's
  // sail-backed lizards, as Un'Goro's diemetradons. Squat on four legs under a tall red sail, tusked; bites.
  sailback: { hp: 250, radius: 0.75, speed: 3.0, windup: 0.9, active: 0.08, recover: 0.65, cooldown: 1.35, reach: 1.9, damage: 15, arc: 1.1, poise: true, knockScale: 0.6, spawn: 0.6, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // Crabs (scripts/blender/crab.py, a new body on Quaternius's spider rig): the pirate cove's Saltshell Crawler, as
  // the crawlers of Classic Westfall, Darkshore and Durotar. Tall on spindly legs, a big crusher claw and a long
  // cutter; the claws snap down together. Can't be interrupted.
  crab: { hp: 190, radius: 0.55, speed: 3.5, windup: 0.9, active: 0.1, recover: 0.65, cooldown: 1.35, reach: 1.6, damage: 13, arc: 1.2, poise: true, knockScale: 0.6, spawn: 0.6, hurt: 0.25, clipAttack: 'Crab_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // Silithids (scripts/blender/silithid.py on Quaternius's spider rig, silithid_wasp.py on his wasp rig): the desert's
  // Sandhive, as the hives of Classic Silithus, Tanaris and Un'Goro. Burrowers ('silithid': domed and chunky, the old
  // world's tunnelers) swarm in threes and fours; an ambusher ('silithidreaver': high on long thin legs, scythes raised, a
  // slow, wide double cut that can't be interrupted) leads the bigger swarms; stingers hover over them and dart in.
  silithid: { hp: 150, radius: 0.5, speed: 3.9, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.7, damage: 11, arc: 1.4, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.3, clipAttack: 'Silithid_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  silithidreaver: { hp: 320, radius: 0.65, speed: 3.4, windup: 1.05, active: 0.1, recover: 0.75, cooldown: 1.5, reach: 2.1, damage: 19, arc: 1.7, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.25, clipAttack: 'Reaver_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  silithidwasp: { hp: 85, radius: 0.5, speed: 4.4, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.6, damage: 8, arc: 1.3, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Stinger_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  scorpid: { hp: 230, radius: 0.55, speed: 3.6, windup: 0.95, active: 0.1, recover: 0.7, cooldown: 1.4, reach: 1.6, damage: 15, arc: 1.3, poise: true, knockScale: 0.55, spawn: 0.6, hurt: 0.25, clipAttack: 'Scorpid_Attack', clipFrom: 0.05, clipImpact: 0.5, clipTo: 0.95 },
  // Worgs (scripts/blender/worg.py, a new body on Quaternius's wolf rig): the haunted woods' Shadowmaw Worg, as Classic
  // Silverpine's and Duskwood's worgs: a wolf grown huge and savage, a great black mane; quick, in packs, a lunging bite.
  // The felhound (scripts/blender/felhound.py, a new body on Quaternius's wolf rig): a demon's hunting hound, as Classic
  // Felwood's and the Blasted Lands' felhounds: two tentacles, an eyeless jaw, bone horns; parked by Moonwood's fel
  // circle with the satyrs until Felwood is built. Tough and quick, a savage bite.
  // The plaguehound (scripts/blender/plaguehound.py, a new body on Quaternius's wolf rig): Classic's Eastern Plaguelands
  // darkhounds, a lean teal hound with glowing green runes, a pale spiky mane and paws in plague fire; in packs in the
  // haunted woods until the Plaguelands come. Quick, a snapping bite.
  plaguehound: { hp: 170, radius: 0.5, speed: 4.7, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.15, reach: 1.7, damage: 12, arc: 1.5, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  felhound: { hp: 210, radius: 0.6, speed: 4.4, windup: 0.75, active: 0.08, recover: 0.55, cooldown: 1.25, reach: 1.75, damage: 14, arc: 1.5, poise: false, knockScale: 0.75, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  worg: { hp: 200, radius: 0.6, speed: 4.6, windup: 0.75, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.7, damage: 13, arc: 1.5, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // Worgen (scripts/blender/worgen.py, a new body on KayKit's Barbarian rig, both roles in one script): the haunted woods'
  // Grimhowl pack, as Classic's Nightbane and Moonrage. The Ripper rakes with both claws from close in; the Nightcaller
  // keeps back and hurls bolts of shadow.
  worgen: { hp: 190, radius: 0.55, speed: 4.0, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.6, damage: 14, arc: 1.5, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  worgencaster: { hp: 140, radius: 0.55, speed: 3.4, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.0, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'shadow', speed: 9, range: 9 } },
  // Banshees (scripts/blender/banshee.py, KayKit's Rogue with her legs set aside: she floats on her gown): the haunted
  // woods' Mournveil, as Classic's wailing banshees: one form (Steve, 2026-12-15), in the light style, sweeping in to rake
  // with both claws.
  // Gravespinner Fiend (scripts/blender/cryptfiend.py, a new body on Quaternius's spider rig): the Scourge's crypt fiends
  // (nerubians raised) of the Plaguelands, Stratholme, Razorfen Downs and Naxxramas, parked in the haunted woods until the
  // Plaguelands zone ships. Big and slow to turn: a gaunt torso on six legs, the arms lunging down with their talons.
  cryptfiend: { hp: 300, radius: 0.65, speed: 3.6, windup: 0.95, active: 0.1, recover: 0.65, cooldown: 1.45, reach: 1.8, damage: 18, arc: 1.6, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.3, clipAttack: 'Cryptfiend_Attack', clipFrom: 0.05, clipImpact: 0.62, clipTo: 0.95 },
  // Blightwing Gargoyle (scripts/blender/gargoyle.py, a smooth new body on KayKit's Barbarian rig, bat's wings on new bones):
  // the Scourge's gargoyles of the Plaguelands, Stratholme and Naxxramas, parked in the haunted woods until the Plaguelands
  // zone ships. Stone-skinned and tough for their size, quick on the ground, raking with both claws.
  gargoyle: { hp: 210, radius: 0.55, speed: 4.0, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.35, reach: 1.7, damage: 14, arc: 1.5, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  banshee: { hp: 150, radius: 0.5, speed: 4.2, windup: 0.75, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.5, damage: 13, arc: 1.4, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  // The Bound Voidwalker (scripts/blender/voidwalker.py, a body of shadow grown on KayKit's Barbarian's rig, hunched, the
  // legs gone into a tail of smoke, bronze bracers on the forearms): Classic's voidwalker, the demon the satyrs' hellcallers
  // call up beside them. Slow and hard to shift: it soaks blows and clubs down with both fists.
  voidwalker: { hp: 260, radius: 0.6, speed: 3.0, windup: 1.05, active: 0.08, recover: 0.6, cooldown: 1.5, reach: 1.9, damage: 13, arc: 1.6, poise: true, knockScale: 0.35, spawn: 0.6, hurt: 0.3, clipAttack: 'Dualwield_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  // The Starfallen Apparition (scripts/blender/apparition.py, on KayKit's hooded Rogue's rig drawn out tall, the body a tail of
  // mist, grown as one smooth body of light): Moonwood's haunting Highborne, as Classic's hooded apparitions of Dire Maul
  // and Darkshore. It drifts in and rakes with both long talons.
  apparition: { hp: 150, radius: 0.5, speed: 4.0, windup: 0.75, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.6, damage: 13, arc: 1.4, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  // Tigers (scripts/blender/bigcat.py, a new cat body on Quaternius's wolf rig, shared with the panthers): the jungle's
  // Thornstripe Tiger, as Classic Stranglethorn's. Lean and quick, in pairs: a pouncing bite and rake. Hitting it interrupts it.
  // Hippogryphs (scripts/blender/hippogryph.py, a body of their own on the dragon kit's winged-quadruped rig): Moonwood's
  // Duskplume Hippogryph, as Classic Ashenvale's, Feralas's and Azshara's: a raptor's front on a stag's hindquarters, in
  // flocks of two and three. Big and strong: a stabbing peck of the hooked beak. Hitting it interrupts it.
  hippogryph: { hp: 230, radius: 0.85, speed: 4.4, windup: 0.9, active: 0.08, recover: 0.6, cooldown: 1.4, reach: 2.1, damage: 15, arc: 1.6, poise: false, knockScale: 0.6, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // Harvest golems (scripts/blender/harvestgolem.py, a new scarecrow-dressed iron body on the Barbarian's rig): the wild
  // plains' rogue farm machines, as Classic Westfall's. Slow and heavy, a wide two-claw slash. The Scarewatch is the bigger, tougher one.
  harvestgolem: { hp: 220, radius: 0.7, speed: 2.6, windup: 0.95, active: 0.08, recover: 0.7, cooldown: 1.7, reach: 1.9, damage: 15, arc: 2.0, poise: false, knockScale: 0.5, spawn: 0.6, hurt: 0.3, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.9 },
  harvestwatcher: { hp: 320, radius: 0.8, speed: 2.5, windup: 1.05, active: 0.08, recover: 0.75, cooldown: 1.9, reach: 2.1, damage: 20, arc: 2.0, poise: true, knockScale: 0.35, spawn: 0.6, hurt: 0.28, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.9 },
  // Lions (the shared big cat, scripts/blender/bigcat.py; the mane by scripts/blender/lion.py): the wild plains' Sunhide
  // prides, as Classic's Barrens and Mulgore lions: the maned Sunhide Lion, heavier, and the lean Sunhide Huntress, quicker;
  // both a pouncing bite.
  lion: { hp: 210, radius: 0.5, speed: 4.6, windup: 0.8, active: 0.08, recover: 0.55, cooldown: 1.25, reach: 1.5, damage: 14, arc: 1.5, poise: false, knockScale: 0.75, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  lioness: { hp: 160, radius: 0.45, speed: 5.0, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.15, reach: 1.45, damage: 11, arc: 1.5, poise: false, knockScale: 0.85, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The Sniggerjaw Hyena (scripts/blender/hyena.py, on the wolf's rig as the big cats): the wild plains' pack hunters, as
  // Classic's Barrens and Thousand Needles hyenas: lanky, quick and weak alone, in packs of three to five; a snapping bite.
  hyena: { hp: 130, radius: 0.45, speed: 5.2, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.05, reach: 1.45, damage: 9, arc: 1.5, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.38, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  tiger: { hp: 190, radius: 0.6, speed: 4.8, windup: 0.75, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.8, damage: 13, arc: 1.5, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  frostsaber: { hp: 190, radius: 0.6, speed: 4.8, windup: 0.75, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.8, damage: 13, arc: 1.5, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The jungle's gorillas (2026-12-15, Steve: WoW-style gorillas; Classic Stranglethorn's Mistvale gorillas, Feralas's
  // Groddoc apes and Un'Goro's): scripts/blender/gorilla.py on KayKit's Barbarian rig. The Mosscrest Gorilla throws big
  // punches; the Mosscrest Silverback, an elder, brings both fists down in a slow, crushing smash and finishes it.
  gorilla: { hp: 240, radius: 0.5, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.6, damage: 15, arc: 1.5, poise: false, knockScale: 0.6, spawn: 0.5, hurt: 0.35, clipAttack: 'Unarmed_Melee_Attack_Punch_A', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.2 },
  silverback: { hp: 400, radius: 0.6, speed: 2.8, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 1.8, damage: 24, arc: 1.5, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.12, clipImpact: 0.56, clipTo: 0.85 },
  // Gryphons (scripts/blender/gryphon.py, a rig and body of its own: no pack has a winged quadruped): the wild plains'
  // Wildcrest Gryphon, in the highlands as the Hinterlands' Razorbeaks. It rears up, wings high, and lunges with beak
  // and talons. Big and strong; can't be interrupted.
  gryphon: { hp: 280, radius: 0.75, speed: 4.4, windup: 0.95, active: 0.1, recover: 0.65, cooldown: 1.45, reach: 2.0, damage: 17, arc: 1.6, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.3, clipAttack: 'Strike', clipFrom: 0.0, clipImpact: 0.55, clipTo: 1.0 },
  bear: { hp: 260, radius: 0.7, speed: 4.2, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.8, damage: 16, arc: 1.5, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // The plagued beasts (the grizzly's and the boar's builds in a sickly atlas: plaguekit.py), parked in the haunted woods until
  // the Plaguelands come: the Blightfur Grizzly, as the Plaguelands' Diseased Grizzlies and Felwood's Angerclaws, a
  // little tougher than the snowfields' bears; the Blightback Swine, as the Plagued Swine, in the boars' sounders.

  plaguebear: { hp: 280, radius: 0.7, speed: 4.2, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.8, damage: 16, arc: 1.5, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // Panthers (the big-cat body of scripts/blender/bigcat.py, its panther atlas): the jungle's Duskclaw Panther, as
  // Stranglethorn's black panthers. Quick prowlers in pairs and threes: a pouncing bite and swipe.
  panther: { hp: 150, radius: 0.55, speed: 5.0, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.6, damage: 10, arc: 1.4, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // Snapjaws (scripts/blender/turtle.py, a new body and a spiked shell on Quaternius's wolf rig): the pirate cove's
  // Shoalback Snapjaw, as the snapjaws of Classic's coasts and oases. Slow, very tough, the shell shrugs off knockback;
  // a lunging snap of the jaws.
  // Makrura (scripts/blender/makrura.py, a new smooth creature on KayKit's Barbarian rig, both roles in one script): the
  // pirate cove's Reefclaw lobster-men, as the makrura of Classic's Durotar coast, Desolace and Azshara. Squat and
  // armoured, they close in sideways on four legs and crush with both claws at once; the Shellback is slower and tougher.
  makrura: { hp: 200, radius: 0.55, speed: 3.3, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.7, damage: 13, arc: 1.5, poise: false, knockScale: 0.6, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  makrurabrute: { hp: 290, radius: 0.8, speed: 2.9, windup: 1.0, active: 0.08, recover: 0.6, cooldown: 1.5, reach: 1.9, damage: 17, arc: 1.5, poise: true, knockScale: 0.4, spawn: 0.5, hurt: 0.3, clipAttack: 'Dualwield_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  turtle: { hp: 300, radius: 0.85, speed: 2.6, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.5, reach: 1.9, damage: 16, arc: 1.4, poise: true, knockScale: 0.35, spawn: 0.6, hurt: 0.25, clipAttack: 'Attack', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.95 },
  // Furbolgs (scripts/blender/furbolg.py, on KayKit's Barbarian, both roles in one script): Moonwood's bear-folk, as the
  // Timbermaw, Foulweald and Thistlefur of Classic Ashenvale. The Ravager clubs from close in, slow and heavy; the
  // Totemcaller keeps back and hurls lightning from a totem staff.
  // Satyrs (scripts/blender/satyr.py, on KayKit's Barbarian, every role in one script): Moonwood's Shadehorn satyrs,
  // as the Classic satyrs of Ashenvale and Felwood: goat-legged, horned, clawed. The Ravager rakes with both claws,
  // quick and light; the Hellcaller keeps back and hurls fire; the Nightstalker darts in and stabs with two daggers.
  satyr: { hp: 150, radius: 0.45, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.4, damage: 12, arc: 1.5, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  // Moonkin (scripts/blender/moonkin.py, a smooth new body on KayKit's Barbarian rig): Moonwood's owlbeasts, as the
  // moonkin of Classic Darkshore and the owlbeasts of Winterspring. Big and lumbering, raking with both talons; their
  // oracles keep off and call down moonfire. Hitting them interrupts them.
  moonkin: { hp: 240, radius: 0.6, speed: 3.1, windup: 0.95, active: 0.08, recover: 0.6, cooldown: 1.45, reach: 1.9, damage: 15, arc: 1.6, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  // The Highland Owlbeast (2026-12-15): the moonkin's body in the Hinterlands' red and black (Classic's Primitive and
  // Vicious Owlbeasts), drawn bigger: a heavier, slower rake that a hit doesn't knock about, in the wild plains' highlands.
  owlbeast: { hp: 360, radius: 0.7, speed: 3.0, windup: 1.05, active: 0.08, recover: 0.65, cooldown: 1.6, reach: 2.2, damage: 20, arc: 1.7, poise: false, knockScale: 0.4, spawn: 0.6, hurt: 0.3, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  moonkincaster: { hp: 150, radius: 0.6, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 0.7, spawn: 0.6, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'moonfire', speed: 9, range: 9 } },
  satyrcaster: { hp: 115, radius: 0.45, speed: 3.3, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 11, range: 9 } },
  // The succubus (scripts/blender/succubus.py, KayKit's Rogue with bat wings, horns, hooves, a tail and a whip): the
  // Shadowlash Temptress, the Burning Legion's first demon in the game (Felwood's to come; for now by Moonwood's fel
  // circle, beside the satyrs who serve the Legion). A long lash cracked down across from her shoulder: long reach, narrow.
  // The felguard (scripts/blender/felguard.py, KayKit's Barbarian made a horned blue demon in the Legion's red plate):
  // the Felsworn Legionnaire, the Burning Legion's foot soldier (Felwood's to come; for now by Moonwood's fel circle).
  // A great glaive brought down two-handed: slow, heavy, wide, and he shrugs off knockback.
  felguard: { hp: 420, radius: 0.6, speed: 3.0, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.4, damage: 24, arc: 1.9, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // The dreadlord (scripts/blender/dreadlord.py, KayKit's Barbarian as a tall nathrezim: bat wings on new bones, swept
  // horns, dark teal plate, goat legs): an elite that rakes with long claws, both hands, slow and heavy.
  dreadlord: { hp: 640, radius: 0.6, speed: 3.2, windup: 1.0, active: 0.1, recover: 0.7, cooldown: 1.6, reach: 2.3, damage: 26, arc: 1.8, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  succubus: { hp: 130, radius: 0.42, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 2.6, damage: 12, arc: 0.9, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Slice_Diagonal', clipFrom: 0.1, clipImpact: 0.45, clipTo: 1.0 },
  pactwarlock: { hp: 115, radius: 0.42, speed: 3.1, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1.05, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'shadow', speed: 9, range: 9 } },
  pactenforcer: { hp: 150, radius: 0.44, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.1, reach: 1.4, damage: 12, arc: 1.6, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  satyrrogue: { hp: 125, radius: 0.42, speed: 3.9, windup: 0.75, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 11, arc: 1.4, poise: false, knockScale: 1.05, spawn: 0.5, hurt: 0.35, clipAttack: 'Dualwield_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.38, clipTo: 0.8 },
  // Dryads (scripts/blender/dryad.py: KayKit's Rogue from the waist up on a fawn's body of its own): Moonwood's
  // Grovewild dryads, as Classic Ashenvale's and Maraudon's. The Spearmaiden keeps back and throws spears (as the
  // Warcraft III dryads); the Thornguard, green as Maraudon's Celebrian dryads, closes in and stabs with hers.
  dryad: { hp: 120, radius: 0.5, speed: 3.9, windup: 0.9, active: 0.05, recover: 0.6, cooldown: 1.9, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: 'Throw', clipFrom: 0.1, clipImpact: 0.55, clipTo: 0.95, ranged: { shot: 'spear', speed: 12, range: 9 } },
  dryadthorn: { hp: 150, radius: 0.5, speed: 4.0, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.9, damage: 13, arc: 1.1, poise: false, knockScale: 0.9, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Stab', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  furbolg: { hp: 230, radius: 0.55, speed: 3.3, windup: 1.0, active: 0.08, recover: 0.6, cooldown: 1.5, reach: 1.9, damage: 15, arc: 1.6, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  deadfurbolg: { hp: 230, radius: 0.55, speed: 3.3, windup: 1.0, active: 0.08, recover: 0.6, cooldown: 1.5, reach: 1.9, damage: 15, arc: 1.6, poise: false, knockScale: 0.6, spawn: 0.6, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  furbolgshaman: { hp: 140, radius: 0.55, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 0.7, spawn: 0.6, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  nightelfdruid: { hp: 110, radius: 0.45, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // Their shamans (scripts/blender/gnoll_mystic.py, on the gnoll): Spirithowlers, hooded and feathered, keeping about
  // 9 m back among the pack and calling down bolts of lightning from a storm orb on a staff.
  gnollmystic: { hp: 95, radius: 0.45, speed: 3.1, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // The snowfields' leper gnomes (built in Blender on KayKit's Barbarian, scripts/blender/gnome.py): small, sickly,
  // goggled gnomes driven mad by the fallout, in gangs out of their ruined workshops. Scrappers: quick and frail, an
  // oversized spanner swung overhead (the one-handed chop).
  gnome: { hp: 80, radius: 0.36, speed: 3.9, windup: 0.75, active: 0.08, recover: 0.45, cooldown: 1.15, reach: 1.3, damage: 8, arc: 1.2, poise: false, knockScale: 1.3, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // Their engineers (scripts/blender/gnome_caster.py, on the scrapper): Sparkwrights, red-bearded, in leather aprons,
  // keeping about 9 m back and throwing crackling sparks from a coil-wound rod.
  sparkwright: { hp: 85, radius: 0.36, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 12, arc: 1, poise: false, knockScale: 1.25, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // Their armoured ones (scripts/blender/gnome_defender.py, on the scrapper): Radguards, sealed in padded red rad suits
  // under a round diving-bell helmet with a glowing green window; tougher and slower, a short sword's diagonal slash.
  radguard: { hp: 170, radius: 0.42, speed: 3.3, windup: 0.95, active: 0.08, recover: 0.5, cooldown: 1.35, reach: 1.4, damage: 11, arc: 1.2, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.4, clipAttack: '1H_Melee_Attack_Slice_Diagonal', clipFrom: 0.1, clipImpact: 0.45, clipTo: 1.0 },
  // Their brutes (scripts/blender/gnoll_brute.py, on the gnoll): Maulers in spiked iron, bigger, leading the later packs;
  // a two-handed maul brought down hard (the two-handed chop) that can't be stopped.
  gnollbrute: { hp: 280, radius: 0.55, speed: 3.0, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.0, damage: 19, arc: 1.8, poise: true, knockScale: 0.5, spawn: 0.6, hurt: 0.3, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  drakonid: { hp: 300, radius: 0.6, speed: 2.9, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.2, damage: 19, arc: 2.0, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.3, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  blackdrakonid: { hp: 300, radius: 0.6, speed: 2.9, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.2, damage: 19, arc: 2.0, poise: true, knockScale: 0.4, spawn: 0.6, hurt: 0.3, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  harpy: { hp: 120, radius: 0.45, speed: 3.9, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.2, reach: 1.5, damage: 10, arc: 1.8, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // The jungle's dinosaurs (Quaternius's animated dinosaurs). Hunters, that come for you: velociraptors (quick, in
  // packs, a snapping lunge) and the devilsaur (the heavy: a slow, huge bite that can't be stopped). Plant-eaters,
  // that leave you be until one of their herd is attacked: parasaurolophus (light, quick), triceratops (a hard horn
  // butt), stegosaurus (a wide sweep of the spiked tail) and apatosaurus (enormous and slow, a crushing stamp).
  velociraptor: { hp: 95, radius: 0.45, speed: 4.8, windup: 0.65, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.4, damage: 7, arc: 1.4, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Bite', clipFrom: 0.05, clipImpact: 0.4, clipTo: 0.83 },
  trex: { hp: 540, radius: 1.15, speed: 3.3, windup: 1.3, active: 0.12, recover: 0.85, cooldown: 2.0, reach: 3.0, damage: 28, arc: 1.4, poise: true, knockScale: 0.2, spawn: 0.6, hurt: 0.2, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.6, clipTo: 1.17 },
  parasaurolophus: { hp: 110, radius: 0.55, speed: 4.2, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.5, damage: 8, arc: 1.4, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.3, clipAttack: 'Parasaurolophus_Attack', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.83 },
  triceratops: { hp: 340, radius: 0.8, speed: 3.7, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.2, damage: 20, arc: 1.2, poise: true, knockScale: 0.3, spawn: 0.5, hurt: 0.25, clipAttack: 'Triceratops_Attack', clipFrom: 0, clipImpact: 0.4, clipTo: 0.75 },
  stegosaurus: { hp: 330, radius: 0.85, speed: 2.7, windup: 1.2, active: 0.12, recover: 0.8, cooldown: 1.9, reach: 2.4, damage: 18, arc: 2.4, poise: true, knockScale: 0.3, spawn: 0.5, hurt: 0.25, clipAttack: 'Stegosaurus_Attack', clipFrom: 0.2, clipImpact: 0.9, clipTo: 1.6 },
  apatosaurus: { hp: 680, radius: 1.15, speed: 2.3, windup: 1.5, active: 0.12, recover: 0.9, cooldown: 2.2, reach: 2.9, damage: 30, arc: 1.6, poise: true, knockScale: 0.1, spawn: 0.6, hurt: 0.2, clipAttack: 'Apatosaurus_Attack', clipFrom: 0.2, clipImpact: 1.0, clipTo: 1.7 },
  // The pirate cove's (Quaternius's Pirate Kit): corsairs (axe-women, in crews), finbacks (shark-folk deckhands, quick,
  // in gangs), reef brutes (the heavy: hulking shark-men, a cleaver that can't be stopped), drowned sailors (skeletons
  // with daggers), headless gunners (skeletons without heads, keeping back and lobbing lit bombs) and sea tentacles
  // (rooted in the shallows, a long, sweeping slap: you go to them).
  corsair: { hp: 115, radius: 0.42, speed: 3.5, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.5, damage: 9, arc: 1.6, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'Sword', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.85 },
  finback: { hp: 90, radius: 0.42, speed: 4.0, windup: 0.75, active: 0.08, recover: 0.45, cooldown: 1.0, reach: 1.4, damage: 7, arc: 1.6, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.3, clipAttack: 'Sword', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.85 },
  jawbrute: { hp: 390, radius: 0.65, speed: 2.4, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.0, damage: 22, arc: 1.6, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Sword', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.85 },
  drowned: { hp: 120, radius: 0.42, speed: 3.0, windup: 0.9, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.35, damage: 9, arc: 1.4, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'Sword', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.85 },
  gunner: { hp: 110, radius: 0.42, speed: 2.8, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Punch', clipFrom: 0.05, clipImpact: 0.4, clipTo: 0.77, ranged: { shot: 'fireball', speed: 8, range: 9 } },
  tentacle: { hp: 300, radius: 0.6, speed: 0, windup: 1.15, active: 0.1, recover: 0.8, cooldown: 1.6, reach: 3.4, damage: 18, arc: 1.4, poise: true, knockScale: 0, spawn: 0.6, hurt: 0.25, clipAttack: 'Tentacle_Attack', clipFrom: 0, clipImpact: 0.5, clipTo: 0.9, rooted: true },
  drake: { hp: 400, radius: 1.0, speed: 2.8, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.6, damage: 23, arc: 1.8, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  blackdrake: { hp: 400, radius: 1.0, speed: 2.8, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.6, damage: 23, arc: 1.8, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  golemling: { hp: 190, radius: 0.6, speed: 2.8, windup: 0.9, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.6, damage: 12, arc: 1.4, poise: false, knockScale: 0.7, spawn: 0.5, hurt: 0.35, clipAttack: 'Unarmed_Melee_Attack_Punch_A', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.2 },
  // The cave's Cragfist Elemental (elemental.py earth): floating slabs of sandstone, a little head crowned with a flame,
  // great stone forearms in bands of glowing runes; in pairs, a slow overhead slam.
  // Tar beasts (scripts/blender/tarbeast.py, a smooth hunched body on KayKit's Barbarian rig): the jungle's Blackpitch
  // Lurker, as Un'Goro's tar beasts of the Lakkari Tar Pits (Classic's bog beast in tar). A normal mob, not an elite (Steve),
  // in ones and twos: slow, a two-armed clawing slam; hitting it interrupts it.
  // The moss flayer (Steve, 2026-12-16: "the Warpwood moss flayers... a large elemental"; Classic's bog beasts, as Dire
  // Maul's Warpwood Moss Flayers): the tar beast's body plated in crimson bark (tarbeast.py, FORM=flayer), drawn bigger;
  // in the Highbough Wilds' treant groves. A slow, heavy two-handed slam, staggers only when it means to.
  bogbeast: { hp: 520, radius: 0.65, speed: 2.4, windup: 1.3, active: 0.1, recover: 0.85, cooldown: 1.9, reach: 1.8, damage: 25, arc: 1.7, poise: true, knockScale: 0.25, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  tarbeast: { hp: 260, radius: 0.8, speed: 2.4, windup: 1.1, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.0, damage: 16, arc: 1.6, poise: false, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  fencreeper: { hp: 260, radius: 0.8, speed: 2.4, windup: 1.1, active: 0.1, recover: 0.75, cooldown: 1.7, reach: 2.0, damage: 16, arc: 1.6, poise: false, knockScale: 0.5, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // Mountain giants (scripts/blender/giant.py, a smooth stone body on KayKit's Barbarian rig): the red canyons' Rimrock
  // Giant, as Classic's sandstone giants of Desolace and the Badlands. An elite, not a boss: always alone and passive (Steve), very slow, a
  // huge overhead two-fisted slam with a long reach; barely moved by knockback. Can't be interrupted.
  giant: { hp: 760, radius: 1.05, speed: 2.1, windup: 1.45, active: 0.12, recover: 0.95, cooldown: 2.1, reach: 2.7, damage: 32, arc: 1.9, poise: true, knockScale: 0.1, spawn: 0.6, hurt: 0.2, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  rockelemental: { hp: 330, radius: 0.75, speed: 2.4, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.1, damage: 20, arc: 1.7, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // The pirate cove's Brinecrest Elemental (elemental.py water): a heavy-shouldered body of sea water on a spout, crests
  // breaking off its shoulders and head, clawed hands, gold bracers; in the shallows in twos and threes, a hard punch.
  waterelemental: { hp: 240, radius: 0.65, speed: 3.0, windup: 0.95, active: 0.08, recover: 0.6, cooldown: 1.4, reach: 1.7, damage: 15, arc: 1.5, poise: true, knockScale: 0.5, spawn: 0.5, hurt: 0.3, clipAttack: 'Unarmed_Melee_Attack_Punch_A', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.2 },
  // The desert's Dustwhirl Elemental (elemental.py air): a hooded body of dust-laden wind on a vortex, streaks of wind
  // wound round it, clawed fists in iron bracers; quick, in twos and threes, a hard punch.
  airelemental: { hp: 200, radius: 0.6, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 1.7, damage: 13, arc: 1.5, poise: false, knockScale: 0.7, spawn: 0.5, hurt: 0.35, clipAttack: 'Unarmed_Melee_Attack_Punch_A', clipFrom: 0.1, clipImpact: 0.5, clipTo: 1.2 },
  golem: { hp: 460, radius: 0.85, speed: 2.0, windup: 1.4, active: 0.12, recover: 0.9, cooldown: 2.0, reach: 2.3, damage: 26, arc: 1.8, poise: true, knockScale: 0.2, spawn: 0.6, hurt: 0.2, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  // The Shardfall Infernal (scripts/blender/infernal.py: separate boulders on KayKit's Barbarian rig, held together by fel
  // fire): Classic's infernal, the demon of stone that falls from the sky, parked by Moonwood's Fel Circle (the satyrs
  // call them down) until Felwood is built. One at a time; a slow two-fisted smash, can't be interrupted.
  infernal: { hp: 420, radius: 1.1, speed: 2.3, windup: 1.3, active: 0.12, recover: 0.85, cooldown: 1.9, reach: 2.9, damage: 24, arc: 1.8, poise: true, knockScale: 0.25, spawn: 0.6, hurt: 0.2, clipAttack: '2H_Melee_Attack_Chop', clipFrom: 0.3, clipImpact: 0.78, clipTo: 1.4 },
  witch: { hp: 115, radius: 0.42, speed: 2.8, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 2.0, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Shoot_OneHanded', clipFrom: 0, clipImpact: 0.3, clipTo: 0.54, ranged: { shot: 'fireball', speed: 8.5, range: 9 } },
  bull: { hp: 380, radius: 0.7, speed: 3.8, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.2, damage: 22, arc: 1.2, poise: true, knockScale: 0.3, spawn: 0.5, hurt: 0.25, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  // The wild plains' boars (scripts/blender/boar.py, on the pack's bull): low, heavy-fronted, a tall black crest; in
  // sounders of three to five. A short dip of the head, then a hooking toss of the tusks.
  boar: { hp: 125, radius: 0.55, speed: 4.2, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.6, damage: 10, arc: 1.2, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  plagueboar: { hp: 140, radius: 0.55, speed: 4.2, windup: 0.85, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 1.6, damage: 10, arc: 1.2, poise: false, knockScale: 0.8, spawn: 0.5, hurt: 0.3, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  strider: { hp: 115, radius: 0.55, speed: 3.8, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.2, reach: 1.6, damage: 9, arc: 1.2, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.3, clipAttack: 'Peck', clipFrom: 0, clipImpact: 0.58, clipTo: 1.0 }, // (the neck rears back, then the beak stabs down: frame 14 of 24)
  armabee: { hp: 90, radius: 0.45, speed: 4.2, windup: 0.7, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.3, damage: 7, arc: 1.4, poise: false, knockScale: 1.2, spawn: 0.5, hurt: 0.3, clipAttack: 'Headbutt', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The trolls (scripts/blender/troll.py): lanky and hunched, tusked, crested; three tribes (the jungle's Vinefang,
  // sky-blue; the forest's Mossjaw, green; the desert's Dustmane, sand-pale) and three roles. Headhunters jab with a
  // long spear from further off than most (2.2 m), axe throwers keep about 8 m back and hurl spinning axes, witch
  // doctors keep back and cast bolts of green hex. The tribes are the same troll in other colours, the forest's and the
  // desert's a little tougher (they're met further from the flight point).
  troll: { hp: 140, radius: 0.48, speed: 3.6, windup: 0.9, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 2.2, damage: 12, arc: 0.9, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.45, clipTo: 0.95 },
  trollaxe: { hp: 110, radius: 0.48, speed: 3.4, windup: 0.9, active: 0.05, recover: 0.6, cooldown: 1.9, reach: 1.2, damage: 12, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'Throw', clipFrom: 0.1, clipImpact: 0.55, clipTo: 0.95, ranged: { shot: 'axe', speed: 11, range: 8 } },
  trollhexer: { hp: 110, radius: 0.48, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'hex', speed: 9, range: 9 } },
  foresttroll: { hp: 150, radius: 0.48, speed: 3.6, windup: 0.9, active: 0.08, recover: 0.6, cooldown: 1.3, reach: 2.2, damage: 13, arc: 0.9, poise: false, knockScale: 0.95, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.45, clipTo: 0.95 },
  foresttrollaxe: { hp: 120, radius: 0.48, speed: 3.4, windup: 0.9, active: 0.05, recover: 0.6, cooldown: 1.9, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 0.95, spawn: 0.5, hurt: 0.35, clipAttack: 'Throw', clipFrom: 0.1, clipImpact: 0.55, clipTo: 0.95, ranged: { shot: 'axe', speed: 11, range: 8 } },
  sandtroll: { hp: 150, radius: 0.48, speed: 3.8, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 2.2, damage: 13, arc: 0.9, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.45, clipTo: 0.95 },
  foresttrollhexer: { hp: 120, radius: 0.48, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'hex', speed: 9, range: 9 } },
  sandtrollhexer: { hp: 120, radius: 0.48, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 16, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'hex', speed: 9, range: 9 } },
  // The Icetusk, Dun Khaldar's ice trolls (Frostmane): headhunters with spears, seers throwing bolts of frost.
  icetroll: { hp: 150, radius: 0.48, speed: 3.7, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.3, reach: 2.2, damage: 13, arc: 0.9, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.45, clipTo: 0.95 },
  icetrollhexer: { hp: 120, radius: 0.48, speed: 3.0, windup: 1.05, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 15, arc: 1, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'waterbolt', speed: 9, range: 9 } },
  // The Crimson Oath, the Blighted Marches' zealot crusaders (the Scarlet Crusade): crusaders with longswords,
  // inquisitors throwing holy fire.
  crusader: { hp: 130, radius: 0.42, speed: 3.6, windup: 0.85, active: 0.08, recover: 0.55, cooldown: 1.1, reach: 1.4, damage: 11, arc: 1.6, poise: false, knockScale: 1.0, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  inquisitor: { hp: 100, radius: 0.42, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 14, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 10, range: 9 } },
  // The Redwake, the Sorrowtide Coast's pirates (the Bloodsail Buccaneers): buccaneers with cutlasses, magi throwing
  // bolts of brine.
  buccaneer: { hp: 110, radius: 0.42, speed: 3.8, windup: 0.8, active: 0.08, recover: 0.5, cooldown: 1.0, reach: 1.4, damage: 10, arc: 1.6, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.35, clipAttack: '1H_Melee_Attack_Chop', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  magus: { hp: 95, radius: 0.42, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.65, cooldown: 2.1, reach: 1.2, damage: 13, arc: 1, poise: false, knockScale: 1.1, spawn: 0.5, hurt: 0.4, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'waterbolt', speed: 10, range: 9 } },
  tribal: { hp: 130, radius: 0.45, speed: 3.4, windup: 0.85, active: 0.08, recover: 0.5, cooldown: 1.1, reach: 1.6, damage: 10, arc: 1.4, poise: false, knockScale: 1, spawn: 0.5, hurt: 0.35, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  monkroose: { hp: 370, radius: 0.65, speed: 2.6, windup: 1.25, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.0, damage: 22, arc: 1.8, poise: true, knockScale: 0.3, spawn: 0.6, hurt: 0.25, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  birb: { hp: 60, radius: 0.4, speed: 4.6, windup: 0.6, active: 0.08, recover: 0.45, cooldown: 0.9, reach: 1.2, damage: 5, arc: 1.4, poise: false, knockScale: 1.5, spawn: 0.5, hurt: 0.3, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  // The newer areas' bosses: the Wyrm (the dragon peaks) the hardest-hitting, a huge, wide bite; the Hag (the haunted
  // woods) keeps her distance and throws fire quickly; Old Thunderhoof (the wild plains) charges in from far off, often;
  // the Witch Doctor (the jungle) quick for his size, a wide sweep.
  // Captain Redbrine (the pirate cove's boss): quick on his feet, a wide cutlass sweep.
  redgale: { hp: 1300, radius: 0.9, speed: 3.1, windup: 1.1, active: 0.12, recover: 0.7, cooldown: 1.3, reach: 2.7, damage: 27, arc: 2.2, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Sword', clipFrom: 0.05, clipImpact: 0.42, clipTo: 0.85 },
  wyrm: { hp: 1550, radius: 1.5, speed: 2.4, windup: 1.6, active: 0.12, recover: 1.1, cooldown: 1.8, reach: 4.2, damage: 36, arc: 2.4, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.55, clipTo: 1.0 },
  // The Storm Matriarch (the red canyons' boss): the harpies' queen, the stormcaller grown huge; she keeps her distance
  // and hurls lightning, two harpy raiders rising with her.
  matriarch: { hp: 1150, radius: 0.85, speed: 3.2, windup: 1.0, active: 0.05, recover: 0.6, cooldown: 1.3, reach: 1.6, damage: 24, arc: 1, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'lightning', speed: 11, range: 9 } },
  // The Tyrant King (the crater's boss, Steve 2026-12-15): the oldest devilsaur in the crater, a Tyrant Devilsaur grown
  // huge; a slow, sweeping bite that hits like a falling tree, two velociraptors rising with him.
  tyrantking: { hp: 1450, radius: 1.6, speed: 3.1, windup: 1.45, active: 0.12, recover: 0.95, cooldown: 1.9, reach: 4.0, damage: 34, arc: 1.6, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Bite', clipFrom: 0.1, clipImpact: 0.6, clipTo: 1.17 },
  // The Night Warden (Moonwood's boss): the sentinels' captain, a sentinel grown huge with a great crescent glaive;
  // a long, sweeping slash, two sentinels rising with her.
  // The Hinterlands' boss: the forest trolls' warlord, a Mossjaw headhunter grown huge: a long, heavy spear thrust (3.4 m) that
  // hits hard but turns slowly (a narrow arc): step aside and it misses.
  warlord: { hp: 1300, radius: 0.85, speed: 3.4, windup: 1.15, active: 0.1, recover: 0.75, cooldown: 1.4, reach: 3.4, damage: 30, arc: 0.7, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: '2H_Melee_Attack_Stab', clipFrom: 0.15, clipImpact: 0.45, clipTo: 0.95 },
  nightwarden: { hp: 1250, radius: 0.85, speed: 3.6, windup: 1.05, active: 0.1, recover: 0.7, cooldown: 1.3, reach: 3.2, damage: 27, arc: 1.8, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: '1H_Melee_Attack_Slice_Diagonal', clipFrom: 0.1, clipImpact: 0.45, clipTo: 1.0 },
  // The Jadeblight Weald's boss (2026-12-16): the Jadefire Lord, the satyrs' lord, a Shadehorn Ravager drawn 3.8 m tall:
  // both claws raked through a wide arc, slow to wind up and hard to stop.
  jadelord: { hp: 1300, radius: 0.85, speed: 3.7, windup: 1.0, active: 0.1, recover: 0.65, cooldown: 1.25, reach: 3.0, damage: 28, arc: 2.0, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Dualwield_Melee_Attack_Slice', clipFrom: 0.1, clipImpact: 0.45, clipTo: 0.85 },
  hag: { hp: 1050, radius: 0.8, speed: 2.4, windup: 0.9, active: 0.05, recover: 0.5, cooldown: 1.2, reach: 1.6, damage: 20, arc: 1, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Shoot_OneHanded', clipFrom: 0, clipImpact: 0.3, clipTo: 0.54, ranged: { shot: 'fireball', speed: 10, range: 8 } },
  thunderhoof: { hp: 1350, radius: 1.0, speed: 3.6, windup: 1.2, active: 0.12, recover: 0.8, cooldown: 1.4, reach: 3.8, damage: 30, arc: 1.2, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Attack_Headbutt', clipFrom: 0.05, clipImpact: 0.55, clipTo: 1.0 },
  witchdoctor: { hp: 1250, radius: 0.9, speed: 3.0, windup: 1.1, active: 0.12, recover: 0.7, cooldown: 1.3, reach: 2.8, damage: 26, arc: 2.2, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  // The bosses, one to each kind of ground (BOSSES): each fights its own way. The Chieftain (the forest) is the plain
  // heavy hitter; the Hollow King (the cave) slow, with a huge, wide slam; the Lich (the crypt) stands off and hurls
  // fireballs (parry them back); the Bog Tyrant (the swamp) lunges a long way, narrowly; the Sand Reaver (the desert) is
  // quick, with short wind-ups and lighter hits; the Rime Fiend (the snowfields) toughest of all, a wide, crushing blow.
  sporeking: { hp: 1400, radius: 0.9, speed: 2.0, windup: 1.6, active: 0.12, recover: 1.0, cooldown: 1.8, reach: 3.2, damage: 32, arc: 2.6, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  lich: { hp: 1000, radius: 0.8, speed: 2.2, windup: 1.2, active: 0.05, recover: 0.7, cooldown: 1.8, reach: 1.6, damage: 26, arc: 1, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Spellcast_Shoot', clipFrom: 0.1, clipImpact: 0.5, clipTo: 0.9, ranged: { shot: 'fireball', speed: 9, range: 9 } },
  bogtyrant: { hp: 1300, radius: 0.9, speed: 2.8, windup: 1.3, active: 0.12, recover: 0.9, cooldown: 1.6, reach: 3.6, damage: 30, arc: 1.0, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Punch', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  sandreaver: { hp: 1150, radius: 0.85, speed: 3.4, windup: 0.95, active: 0.1, recover: 0.6, cooldown: 1.0, reach: 2.4, damage: 22, arc: 1.8, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  rimefiend: { hp: 1500, radius: 0.9, speed: 2.2, windup: 1.5, active: 0.12, recover: 1.1, cooldown: 1.7, reach: 2.9, damage: 34, arc: 2.0, poise: true, knockScale: 0.1, spawn: 1.6, hurt: 0.2, clipAttack: 'Weapon', clipFrom: 0.05, clipImpact: 0.45, clipTo: 0.86 },
  // The Chieftain's two bodyguards: tougher than any camp enemy, well short of the Chieftain.
  guard: { hp: 480, radius: 0.6, speed: 2.4, windup: 1.2, active: 0.1, recover: 0.8, cooldown: 1.7, reach: 2.0, damage: 18, arc: 1.4, poise: true, knockScale: 0.3, spawn: 1.6, hurt: 0.25, clipAttack: '1H_Melee_Attack_Jump_Chop', clipFrom: 0.15, clipImpact: 0.8, clipTo: 1.33 },
  brute: { hp: 390, radius: 0.6, speed: 2.1, windup: 1.3, active: 0.1, recover: 0.8, cooldown: 1.8, reach: 2.0, damage: 24, arc: 1.4, poise: true, knockScale: 0.3, spawn: 1.6, hurt: 0.25, clipAttack: '1H_Melee_Attack_Jump_Chop', clipFrom: 0.15, clipImpact: 0.8, clipTo: 1.33 },
};

/** At most this many enemies swing at you at once; the rest circle, waiting their turn. */
export const ATTACKERS = 3;
export const CIRCLE_DIST = 2.8;

/** What each enemy is called on screen and in docs/mechanics.md. */
/** Enemy casters' spells, the WoW way (Steve 2026-12-18 chose it): a spell winds up `time` × the caster's wind-up (the
 *  extra taken off its cooldown, so it hurts no harder over a fight), shown in a cast bar under its nameplate; your
 *  hits only push it back `pushback` s each (never past its start); a stun, a stagger or an interrupt (Pummel and its
 *  twins) breaks it off. */
export const CAST = { time: 2, pushback: 0.35 };
/** Enemy spells (Steve 2026-12-18, from a WoW clip: casters' cast bars under their nameplates): what a caster's shot is
 *  called while it winds up, by the shot's kind, or by the caster where it has its own. Thrown and shot weapons (spears,
 *  arrows, axes) aren't spells, nor are a beast's breath or a flask: those have no cast bar. */
export const SPELL_NAMES: Partial<Record<NonNullable<EnemyDef['ranged']>['shot'], string>> = {
  fireball: 'Fireball', shadow: 'Shadow Bolt', hex: 'Hex', lightning: 'Lightning Bolt', waterbolt: 'Frostbolt', moonfire: 'Moonfire', rock: 'Stone Bolt',
};
const SPELL_OWN: Partial<Record<EnemyType, string | null>> = { imp: 'Firebolt', whelp: null, blackwhelp: null, gunner: null, skycoil: null, abomspewer: null, plaguebrewer: null };
/** The spell an enemy casts, if it's a caster (its cast bar's name), else undefined. */
export const spellOf = (t: EnemyType): string | undefined => {
  const own = SPELL_OWN[t], shot = ENEMIES[t].ranged?.shot;
  return own === null ? undefined : own ?? (shot && SPELL_NAMES[shot]);
};
export const ENEMY_NAMES: Record<EnemyType, string> = {
  sailback: 'Ridgesail Basker',
  deadfurbolg: 'Rotpelt Furbolg',
  frostsaber: 'Icepelt Sabercat',
  blackflamecaller: 'Blackscale Flamecaller',
  blackdrakonid: 'Blackscale Broodguard',
  blackdrake: 'Blackscale Drake',
  blackwhelp: 'Blackscale Whelp',
  shadowmage: 'Blackveil Mystic',
  footpad: 'Blackveil Footpad',
  jadeooze: 'Emerald Ooze',
  fencreeper: 'Sludgeroot Creeper',
  plaguehound: 'Runescar Plaguehound',
  trogg: 'Gravelback Skullbasher', troggcaster: 'Gravelback Geomancer',
  grub: 'Charnel Grub', grubdevourer: 'Charnel Devourer', abomination: 'Gutstitch Butcher', abomspewer: 'Gutstitch Spewer', mossflayer: 'Mossrot Shambler', mosscannibal: 'Mossrot Cannibal',
  imp: 'Cackling Imp', treant: 'Oldbough Stomper', treantcaster: 'Oldbough Tangler', shredder: 'Timbergrinder Shredder', faerie: 'Glimmerwing Darter', pterrordax: 'Amberwing Pterrordax', gravewarden: 'Deathless Warden', plaguebrewer: 'Deathless Plaguebrewer', necromancer: 'Blightsworn Necromancer', deathstalker: 'Deathless Deathstalker', rat: 'Rat', spider: 'Shadeweb Widow', spiderlurker: 'Thornleg Lurker', wasp: 'Marsh Wasp', snake: 'Bogscale Adder', serpent: 'Bogscale Serpent', frog: 'Bog Frog', zombie: 'Mouldering Dead', bandit: 'Dune Bandit', woodbandit: 'Redmask Cutthroat', banditmage: 'Redmask Firebrand', ogre: 'Ogre Bruiser', ogremage: 'Ogre Twinmage', bat: 'Gloomfang Bat', nightwing: 'Pallid Nightwing', prickling: 'Prickling', thornhulk: 'Thornhulk', vulture: 'Sandscour Vulture', owl: 'Gloamfeather Owl', chimaera: 'Cliffwing Chimaera', windserpent: 'Windfang Serpent', skycoil: 'Elder Skycoil', roc: 'Sunscorch Roc', goblin: 'Goblin Prospector', minion: 'Skeleton Rattler', brute: 'Skeleton Warrior', chieftain: 'Chieftain', guard: 'Chieftain\'s Guard', wolf: 'Timber Wolf', hobgoblin: 'Goblin Bruiser', goblincaster: 'Goblin Fireslinger', archer: 'Skeleton Archer', skelmage: 'Skeleton Mage',
  snowling: 'Snowling', canyonwolf: 'Canyon Wolf', silvermane: 'Silvermane Wolf', boar: 'Ridgeback Boar', raider: 'Frost Raider', yeti: 'Rimehorn Yeti', sporeking: 'The Hollow King', lich: 'The Lich', bogtyrant: 'The Bog Tyrant', sandreaver: 'The Sand Reaver', rimefiend: 'The Rime Fiend',
  orc: 'Orc Grunt', stag: 'Duskhorn Stag', fox: 'Fox', raptor: 'Dune Raptor', ooze: 'Bog Ooze', spikeooze: 'Spiked Ooze', tarooze: 'Tar Ooze', mushnub: 'Mushnub', mushbrute: 'Grown Mushnub', mirefin: 'Mirefin', ghost: 'Ghost', wraith: 'Wraith',
  whelp: 'Dragon Whelp', drake: 'Drake', golemling: 'Ember Elemental', golem: 'Magma Behemoth', infernal: 'Shardfall Infernal', rockelemental: 'Cragfist Elemental', giant: 'Rimrock Giant', tarbeast: 'Blackpitch Lurker', bogbeast: 'Rotroot Flayer', waterelemental: 'Brinecrest Elemental', airelemental: 'Dustwhirl Elemental', witch: 'Hedge Witch', bull: 'Wild Bull', strider: 'Tallgrass Strider', armabee: 'Armabee', tribal: 'Jungle Tribesman', troll: 'Vinefang Headhunter', trollaxe: 'Vinefang Axe Thrower', trollhexer: 'Vinefang Witch Doctor', foresttroll: 'Mossjaw Headhunter', foresttrollaxe: 'Mossjaw Axe Thrower', sandtroll: 'Dustmane Headhunter', sandtrollhexer: 'Dustmane Hexer', icetroll: 'Icetusk Headhunter', icetrollhexer: 'Icetusk Seer', crusader: 'Crimson Oath Crusader', inquisitor: 'Crimson Oath Inquisitor', buccaneer: 'Redwake Buccaneer', magus: 'Redwake Magus', monkroose: 'Monkroose', birb: 'Shrikebill',
  dreadlord: 'Duskmantle Dreadlord', gargoyle: 'Blightwing Gargoyle', cryptfiend: 'Gravespinner Fiend', wyrm: 'The Ember Wyrm', tyrantking: 'The Tyrant King', foresttrollhexer: 'Mossjaw Witch Doctor', warlord: 'The Mossjaw Warlord', hag: 'The Hollow Hag', thunderhoof: 'Old Thunderhoof', witchdoctor: 'The Witch Doctor', nightelf: 'Nightwood Sentinel', voidwalker: 'Bound Voidwalker', nightwarden: 'The Night Warden', jadelord: 'The Jadefire Lord', nightelfdruid: 'Nightwood Druid', bear: 'Highland Grizzly', plaguebear: 'Blightfur Grizzly', plagueboar: 'Blightback Swine', kodo: 'Ashback Kodo', thunderlizard: 'Stormback Thunder Lizard', lion: 'Sunhide Lion', lioness: 'Sunhide Huntress', hyena: 'Sniggerjaw Hyena', panther: 'Duskclaw Panther', gorilla: 'Mosscrest Gorilla', silverback: 'Mosscrest Silverback', gryphon: 'Wildcrest Gryphon', tiger: 'Thornstripe Tiger', harvestgolem: 'Haybound Thresher', harvestwatcher: 'Haybound Scarewatch', hippogryph: 'Duskplume Hippogryph', worg: 'Shadowmaw Worg', felhound: 'Spellmaw Felhound', worgen: 'Grimhowl Ripper', worgencaster: 'Grimhowl Nightcaller', banshee: 'Mournveil Banshee', apparition: 'Starfallen Apparition', scorpid: 'Sandsting Scorpid', silithid: 'Sandhive Burrower', silithidreaver: 'Sandhive Ambusher', silithidwasp: 'Sandhive Stinger', crab: 'Saltshell Crawler', turtle: 'Shoalback Snapjaw', makrura: 'Reefclaw Pincher', makrurabrute: 'Reefclaw Shellback', crocolisk: 'Mirejaw Crocolisk', basilisk: 'Crystalback Basilisk', furbolg: 'Furbolg Ravager', furbolgshaman: 'Furbolg Totemcaller', satyr: 'Shadehorn Ravager', satyrcaster: 'Shadehorn Hellcaller', satyrrogue: 'Shadehorn Nightstalker', pactwarlock: 'Ebonpact Warlock', pactenforcer: 'Ebonpact Enforcer', succubus: 'Shadowlash Temptress', felguard: 'Felsworn Legionnaire', dryad: 'Grovewild Spearmaiden', dryadthorn: 'Grovewild Thornguard', moonkin: 'Moonkin Thrasher', moonkincaster: 'Moonkin Starcaller', owlbeast: 'Highland Owlbeast', harpy: 'Harpy Raider', naga: 'Naga Tidewarden', nagacaster: 'Naga Tidecaller', kobold: 'Kobold Digger', murloc: 'Murloc Shorerunner', tideseer: 'Murloc Tideseer', rockcaller: 'Kobold Rockcaller', quilboar: 'Quillback Tusker', earthcaller: 'Quillback Earthcaller', harpycaster: 'Harpy Stormcaller', drakonid: 'Drakonid Broodguard', drakonidcaster: 'Drakonid Flamecaller', ironguard: 'Embervein Ironguard', firebinder: 'Embervein Firebinder', centaur: 'Centaur Warhoof', centaurcaster: 'Centaur Windseer', centaurbrute: 'Centaur Ironhoof', orccaster: 'Orc Doomcaller', gnoll: 'Gnoll Scavenger', gnome: 'Leper Gnome Scrapper', sparkwright: 'Leper Gnome Sparkwright', radguard: 'Leper Gnome Radguard', gnollmystic: 'Gnoll Spirithowler', gnollbrute: 'Gnoll Mauler', ghoul: 'Gravegnaw Ghoul', matriarch: 'The Storm Matriarch', tauren: 'Blackmane Hornbreaker', taurencaster: 'Blackmane Spiritcaller',
  velociraptor: 'Velociraptor', trex: 'Tyrant Devilsaur', triceratops: 'Triceratops', stegosaurus: 'Stegosaurus', parasaurolophus: 'Parasaurolophus', apatosaurus: 'Apatosaurus',
  corsair: 'Corsair', finback: 'Finback', jawbrute: 'Reef Brute', drowned: 'Drowned Sailor', gunner: 'Headless Gunner', tentacle: 'Sea Tentacle', redgale: 'Captain Redbrine' };

/** Where you stand when a boss quest's last kill falls decides who rises: each kind of ground has its own boss, and two
 *  of its toughest as his escort (the forest's Chieftain his old guards). */
export type Ground = 'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood';
export const BOSSES: Record<Ground, { boss: EnemyType; escort: EnemyType }> = {
  forest: { boss: 'chieftain', escort: 'guard' }, cave: { boss: 'sporeking', escort: 'spider' }, crypt: { boss: 'lich', escort: 'brute' },
  swamp: { boss: 'bogtyrant', escort: 'murloc' }, desert: { boss: 'sandreaver', escort: 'sandtroll' }, snow: { boss: 'rimefiend', escort: 'bear' },
  peaks: { boss: 'wyrm', escort: 'blackdrake' }, haunted: { boss: 'hag', escort: 'zombie' }, plains: { boss: 'chieftain', escort: 'woodbandit' }, jungle: { boss: 'witchdoctor', escort: 'troll' },
  cove: { boss: 'redgale', escort: 'naga' }, canyons: { boss: 'matriarch', escort: 'harpy' }, moonwood: { boss: 'nightwarden', escort: 'nightelf' }, crater: { boss: 'tyrantking', escort: 'velociraptor' }, plague: { boss: 'lich', escort: 'ghoul' }, felwood: { boss: 'jadelord', escort: 'satyr' },
  hinterlands: { boss: 'warlord', escort: 'foresttroll' },
  barrens: { boss: 'thunderhoof', escort: 'centaur' }, // (the starting zone's (plains) is a stand-in till one is built: it has no boss quest)
};
export const isBoss = (t: EnemyType) => Object.values(BOSSES).some(b => b.boss === t);

/** How much slower a slowed enemy does everything. */
export const SLOWED = 0.55;
/** The enemies with a weapon in hand: they can parry your blows (every enemy can dodge). */
export const ARMED: EnemyType[] = ['icetroll', 'crusader', 'buccaneer', 'trogg', 'abomination', 'felguard', 'pactenforcer', 'shredder', 'dryad', 'dryadthorn', 'satyrrogue', 'furbolg', 'deathstalker', 'gravewarden', 'nightelf', 'goblin', 'minion', 'brute', 'chieftain', 'guard', 'bandit', 'woodbandit', 'ogre', 'raider', 'hobgoblin', 'sandreaver', 'orc', 'mirefin', 'tribal', 'witchdoctor', 'corsair', 'finback', 'jawbrute', 'drowned', 'redgale', 'naga', 'kobold', 'drakonid', 'ironguard', 'murloc', 'gnoll', 'gnollbrute', 'centaur', 'centaurbrute', 'quilboar', 'tauren', 'troll', 'foresttroll', 'sandtroll', 'gnome', 'radguard', 'footpad', 'blackdrakonid', 'deadfurbolg'];

/** Projectiles: how fast a reflected shot flies back, and how hard it hits. */
export const SHOT = { reflectSpeed: 20, reflectDamage: 2.5, radius: 0.35, life: 3 };
/** The Archer's Auto Shot: at her target anywhere within `range` m (close up too), moving or standing (a casual game:
 *  no stopping to shoot). Every `speed` s (× the bow's or crossbow's speed), each arrow doing `damage` (× the same:
 *  damage over time as a one-handed swing's); arrows fly at `arrow` m/s. She loses a target past `lose` m. */
export const RANGED = { range: 16, lose: 20, speed: 2.0, damage: 47.8, arrow: 30, knock: 1.5, hitstop: 0.04 };

/** The horse, once Riding is learned (a talent, from level 20): run (moving, not fighting) for `after` seconds and you're
 *  instantly mounted, `speed` faster (a fraction); attacking, blocking or being hurt puts you back on foot. */
export const MOUNT = { after: 3, speed: 0.6 };

/** The Hunter's pet (from level 10, ABILITIES.pet): a beast she tames at the stable master in the city, from the
 *  families she has slain. It follows her, bites her target (or whatever is biting it), and what it bites turns on it
 *  (Growl: melee mobs only). It's her level; its health a share of hers, its damage a share of her Auto Shot's damage
 *  a second (her gear and talents count). Fallen, it lies there and gets up (at `getUp` of its health) once nothing is
 *  fighting her: no timers. */
export const PET = {
  share: 0.35, // its damage a second, of her Auto Shot's
  hp: 1, // its health, of hers
  swing: 1.6, // seconds between bites
  speed: 6.2, // m/s (faster still when it's fallen behind)
  reach: 0.6, // m past the two bodies
  range: 20, // goes for her target this far from her
  follow: 2.2, // m behind her, to one side
  teleport: 30, // further than this from her (a flight, the horse), it's at her side at once
  regenAfter: 5, regen: 0.04, // its health comes back (a share of it a second) after this long unhurt
  getUp: 0.5,
  growl: 3, // the bear's: what's within this many m of its bite turns on it too
  bleed: 0.15, // the raptor's: each bite's bleed, a share of the bite a tick (3 ticks, as Rend)
  slow: 3, // the spider's: seconds its bite slows
  stun: 1.1, // the boar's: its first bite on a target stuns
  bolt: 18, // the Imp's firebolts, m/s
  seduce: 2.5, // the Succubus's: seconds her first lash on each foe holds it charmed (still)
  spellLock: 1.5, // the Felhunter's: its bites on a caster (a foe that fights from range) hit this much harder, and always interrupt
};
export type PetFamily = 'wolf' | 'bear' | 'cat' | 'boar' | 'raptor' | 'spider' | 'crab' | 'bat' | 'imp' | 'voidwalker' | 'succubus' | 'felhound' | 'searing';
/** Each family: its model (a mob of ours, drawn at `height`), from which mobs she can tame it (one slain is enough),
 *  and its trait. hp, damage and speed multiply PET's; taken multiplies the damage it takes. */
export const PET_FAMILIES: Record<PetFamily, { name: string; model: EnemyType; from: EnemyType[]; height: number; radius: number; hp: number; damage: number; speed: number; taken: number; trait: string; demon?: true; level?: number; ranged?: number; totem?: true }> = {
  wolf: { name: 'Wolf', model: 'wolf', from: ['wolf', 'canyonwolf', 'silvermane', 'worg'], height: 1.1, radius: 0.45, hp: 1, damage: 1, speed: 1.3, taken: 1, trait: 'Fast: keeps up with you anywhere' },
  bear: { name: 'Bear', model: 'bear', from: ['bear', 'plaguebear'], height: 1.35, radius: 0.6, hp: 1.5, damage: 0.8, speed: 0.9, taken: 1, trait: 'Tough: more health, and its growl draws others near its bite' },
  cat: { name: 'Cat', model: 'tiger', from: ['tiger', 'panther', 'lion', 'lioness', 'frostsaber'], height: 1.1, radius: 0.5, hp: 0.85, damage: 1.3, speed: 1.1, taken: 1, trait: 'Fierce: bites hardest' },
  boar: { name: 'Boar', model: 'boar', from: ['boar', 'plagueboar'], height: 1.1, radius: 0.5, hp: 1.15, damage: 0.95, speed: 1, taken: 1, trait: 'Charges in: its first bite stuns' },
  raptor: { name: 'Raptor', model: 'raptor', from: ['raptor', 'velociraptor'], height: 1.4, radius: 0.5, hp: 0.95, damage: 1.05, speed: 1.1, taken: 1, trait: 'Savage: its bites bleed' },
  spider: { name: 'Spider', model: 'spider', from: ['spider', 'spiderlurker'], height: 0.8, radius: 0.5, hp: 0.95, damage: 1, speed: 1, taken: 1, trait: 'Venomous: its bites slow' },
  crab: { name: 'Crab', model: 'crab', from: ['crab'], height: 0.7, radius: 0.5, hp: 1.1, damage: 0.9, speed: 0.9, taken: 0.7, trait: 'Armoured: takes less from every blow' },
  bat: { name: 'Bat', model: 'bat', from: ['bat', 'nightwing'], height: 1.2, radius: 0.45, hp: 0.85, damage: 1, speed: 1.2, taken: 1, trait: 'On the wing: each bite catches another nearby for half' },
  // The Warlock's demons (summoned at his Shadowed Hall, not tamed: `from` is empty), each answering him from its
  // `level`, as WoW's: the Imp first, then the Voidwalker, the Succubus and the Felhunter (Steve, 2026-12-17). Drawn
  // as the mobs of theirs in the Jadeblight Weald.
  imp: { name: 'Imp', model: 'imp', from: [], height: 0.8, radius: 0.4, hp: 0.7, damage: 1.15, speed: 1.1, taken: 1, trait: 'Throws firebolts from range; never draws enemies off you', demon: true, level: 1, ranged: 8 },
  // The Shaman's Searing Totem: planted where he fights (it never moves; out of a fight it's at his side again), throwing
  // fire at his target within its reach; nothing fights it. Drawn as the red canyons' totem.
  searing: { name: 'Searing Totem', model: 'golemling', from: [], height: 1, radius: 0.35, hp: 1, damage: 1.25, speed: 0, taken: 1, trait: 'Planted where he fights, it throws fire at his target', ranged: 12, totem: true },
  voidwalker: { name: 'Voidwalker', model: 'voidwalker', from: [], height: 2.0, radius: 0.55, hp: 1.6, damage: 0.65, speed: 0.95, taken: 0.75, trait: 'The tank: takes less, and its threat draws everything near its target', demon: true, level: 10 },
  succubus: { name: 'Succubus', model: 'succubus', from: [], height: 1.9, radius: 0.45, hp: 0.85, damage: 1.35, speed: 1.1, taken: 1, trait: 'Lash of Pain hits hardest; her first lash on each foe seduces it, holding it still', demon: true, level: 20 },
  felhound: { name: 'Felhunter', model: 'felhound', from: [], height: 2.2, radius: 0.5, hp: 1.15, damage: 1, speed: 1.2, taken: 1, trait: 'Spell Lock: its bites hit casters harder and always break their spells', demon: true, level: 30 },
};
/** The Hunter's beasts, tamed from mobs she has slain. */
export const PET_IDS = (Object.keys(PET_FAMILIES) as PetFamily[]).filter(f => !PET_FAMILIES[f].demon && !PET_FAMILIES[f].totem);
/** The Warlock's demons. */
export const DEMON_IDS = (Object.keys(PET_FAMILIES) as PetFamily[]).filter(f => PET_FAMILIES[f].demon);
/** The level a demon answers the Warlock from. */
export const demonLevel = (f: PetFamily) => PET_FAMILIES[f].level ?? 1;

/** Money (Steve, 2026-12-17: "Do mount, bags, training. Also have some mobs drop greys"), in copper: 100 copper a
 *  silver, 100 silver a gold, as WoW. Earned by selling at a merchant and from quests; spent on training, riding and
 *  bags. Nothing costs anything by the hour (no repairs, no upkeep): it's only ever spent when you choose. */
export const MONEY = {
  /** A kill's chance of a piece of grey junk in its body (a boss's or rare elite's: always, and worth `boss` times as much). */
  junkChance: 0.4, junkBoss: 4,
  /** What a piece of junk sells for at a mob's level (± `spread`). */
  junk: (level: number) => Math.round(2 + pace(level) * 3), spread: 0.3,
  /** Loose copper (Steve 2026-12-18, from a WoW clip: "You loot 4 Copper" off every Defias Thug): `coinChance` of the
   *  folk who carry money (COIN_FOLK) have some on them, `coin` at their level (± `coinSpread`); a boss or rare elite
   *  always, `junkBoss` times as much. */
  coinChance: 0.8, coin: (level: number) => Math.max(1, Math.round(pace(level) * 1.5)), coinSpread: 0.6,
  /** What gear sells for: a green at its item level; a grey (worn starter gear) `poor` of that; a blue and an epic more. */
  green: (level: number) => Math.round(5 + pace(level) * 6), poor: 0.25, blue: 2.5, epic: 4,
  /** A quest handed in: coins on top of its XP, at the quests' level. */
  quest: (level: number) => Math.round(10 + pace(level) * 5),
  /** Training an ability at your class's trainer, by the level it's learnt at (those of level 1 come free), rounded to
   *  a clean price (Steve: "cleaner numbers"): 10 copper steps under a silver, 50 under 10 silver, then whole silver.
   *  The first come at level 2 for 10 copper (Steve 2026-12-19; a new character has the Marshal's boar coins by then). */
  train: (level: number) => { const c = pace(level) ** 2 * 1.2, step = c < 100 ? 10 : c < 1000 ? 50 : 100; return Math.max(10, Math.round(c / step) * step); },
  /** Riding (from MOUNT_LEVEL), bought from your trainer: the big thing to save up for. */
  riding: 20000,
};
/** The folk who carry money (MONEY.coin): people of every kind, not beasts, spirits or the mindless dead. */
export const COIN_FOLK = new Set<string>(['bandit', 'woodbandit', 'banditmage', 'footpad', 'shadowmage', 'crusader', 'inquisitor', 'pactwarlock', 'pactenforcer',
  'necromancer', 'gnoll', 'gnollmystic', 'gnollbrute', 'goblin', 'goblincaster', 'hobgoblin', 'raider', 'corsair', 'buccaneer', 'gunner', 'jawbrute', 'magus',
  'murloc', 'tideseer', 'mirefin', 'kobold', 'rockcaller', 'trogg', 'troggcaster', 'gnome', 'sparkwright', 'radguard', 'ironguard', 'firebinder', 'orc', 'orccaster',
  'centaur', 'centaurcaster', 'centaurbrute', 'quilboar', 'earthcaller', 'tribal', 'witchdoctor', 'troll', 'trollaxe', 'trollhexer', 'foresttroll',
  'foresttrollaxe', 'foresttrollhexer', 'sandtroll', 'sandtrollhexer', 'icetroll', 'icetrollhexer', 'ogre', 'ogremage', 'tauren', 'taurencaster', 'naga',
  'nightelf', 'satyr', 'satyrcaster', 'satyrrogue', 'chieftain', 'guard', 'drakonid', 'blackdrakonid', 'deathstalker', 'gravewarden', 'plaguebrewer', 'wanted', 'wantedguard']);
/** The bags a merchant sells, one after another, each adding its slots to the inventory (it starts at BAG.base). */
export const BAG = {
  base: 12, // (Steve 2026-12-18: the starting bag holds only 12, so there's reason to buy bigger; was 24)
  /** The bag you start with (its slots are `base`); each bought is bigger, as Steve wants them to grow: a small sack, a
   *  little bag, a satchel, a backpack (2026-12-18). */
  start: 'Small Sack',
  /** Free slots at or under which the bag button's count turns orange (red when none: Steve 2026-12-18). */
  low: 3,
  bags: [
    { name: 'Linen Pouch', slots: 4, price: 1000, level: 1 },
    { name: 'Woollen Satchel', slots: 6, price: 4000, level: 14 },
    { name: "Traveller's Pack", slots: 8, price: 15000, level: 28 },
    { name: 'Silk Haversack', slots: 8, price: 40000, level: 42 },
  ],
};
/** Grey junk (vendor trash), by what dropped it: the first rule whose pattern matches the mob's type id; each piece a name
 *  and its icon (src/ui/gameIcons.ts, `j_*`). The last rule catches everyone else (people: bandits, cultists, pirates). */
export const JUNK: { match: RegExp; items: [string, string][] }[] = [
  { match: /imp|voidwalker|succubus|felguard|felhound|dreadlord|infernal|satyr/, items: [['Fel Ash', 'j_shard'], ['Chipped Horn', 'j_horn'], ['Smouldering Cinder', 'j_shard']] },
  { match: /whelp|drake|wyrm|drakonid|sailback/, items: [['Scorched Scale', 'j_scale'], ['Broken Talon', 'j_claw'], ['Charred Horn', 'j_horn']] },
  { match: /owl|vulture|roc$|harpy|gryphon|hippogryph|pterrordax|bat$|nightwing|birb|strider|moonkin|chimaera|windserpent|skycoil|faerie/, items: [['Bent Feather', 'j_feather'], ['Hollow Bone', 'j_bone'], ['Ruffled Plume', 'j_feather']] },
  { match: /spider|scorpid|silithid|wasp|cryptfiend|grub|fencreeper|armabee/, items: [['Cracked Chitin', 'j_chitin'], ['Severed Leg', 'j_claw'], ['Broken Stinger', 'j_chitin']] },
  { match: /crab|makrura|turtle|finback|jawbrute|tentacle/, items: [['Cracked Shell', 'j_shell'], ['Briny Claw', 'j_claw'], ['Slimy Shell', 'j_shell']] },
  { match: /raptor|rex|saurus|tops|crocolisk|basilisk|lizard|serpent|snake|frog|tarbeast/, items: [['Cracked Scale', 'j_scale'], ['Shed Skin', 'j_hide'], ['Dull Claw', 'j_claw']] },
  { match: /ooze|bogtyrant/, items: [['Murky Residue', 'j_slime'], ['Sticky Goo', 'j_slime']] },
  { match: /treant|thornhulk|prickling|mush|spore|dryad|bogbeast/, items: [['Withered Leaf', 'j_leaf'], ['Rotting Bark', 'j_leaf'], ['Squashed Mushroom', 'j_mushroom']] },
  { match: /elemental|golem|giant|rockcaller|earthcaller|rimefiend|redgale|snowling/, items: [['Dull Shard', 'j_shard'], ['Crumbled Stone', 'j_shard'], ['Cooled Ember', 'j_shard']] },
  { match: /shredder|harvest|sparkwright|radguard|gunner/, items: [['Bent Gear', 'j_gear'], ['Rusty Bolts', 'j_gear']] },
  { match: /skel|zombie|ghoul|ghost|wraith|banshee|apparition|lich|abom|necro|grave|deathstalker|drowned|mossflayer|mosscannibal|deadfurbolg|gargoyle|plague|minion|brute|chieftain|^archer$|^guard$/, items: [['Bone Fragments', 'j_bone'], ['Rotten Rag', 'j_cloth'], ['Cracked Skull', 'j_bone']] },
  { match: /wolf|worg|hyena|lion|tiger|panther|saber|bear|boar|fox|gorilla|silverback|yeti|kodo|bull|stag|thunderhoof|monkroose|furbolg|rat$|owlbeast|matriarch|tyrantking|hound/, items: [['Broken Fang', 'j_fang'], ['Ragged Pelt', 'j_hide'], ['Cracked Claw', 'j_claw'], ['Torn Hide', 'j_hide']] },
  { match: /./, items: [['Torn Cloth Scrap', 'j_cloth'], ['Tarnished Earring', 'j_trinket'], ['Cracked Vial', 'j_vial'], ['Frayed Rag', 'j_cloth']] },
];
