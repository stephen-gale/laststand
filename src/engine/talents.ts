// Progression that lasts, early-WoW style: the character's level and XP are kept between runs (XP is never wasted),
// every level past the first gives a talent point, and talents are what change the abilities. Gear (green items, see
// loot.ts) adds stats. Each run also has a quest (its items summon the Chieftain, whose death completes the run).
// All numbers here; their effects are read through mods() below.
import { pace, ABILITIES, ABILITY_SCALE, AUTO, CHARGE, DEFENCE, LEVEL_GAP, MOUNT, MOUNT_LEVEL, NORMAL_SWING, PLAYER, RAGE, RANGED, STYLE_RISK, SWING, WEAPON_TYPES, CLASS_ABILITIES, PASSIVES, TWIN, ownMove, rankLevels, RANK, LEVELLING, ZONE_LEVEL, type AbilityId, type EnemyType, type Ground, type PetFamily, type RageAbility } from './tuning';
import type { Recent, State } from './types';
import type { DungeonKind } from './world';
import { CLASS_BASE_STATS, CLASS_STAT_FX, OWN_RATING, PRIMARY, isRanged, levelFx, levelScale, ratingFor, type ClassId, type ItemKind, type Kit, type Style } from './loot';

/** Everything that can change how the character plays, in plain units. Talents set them, and so do gear's stats. */
export interface Effects {
  damage?: number; // +fraction to everything you deal
  haste?: number; // +fraction attack speed
  hp?: number; // +max health
  crit?: number; // chance to crit (double damage)
  critDamage?: number; // +fraction on top of a crit's double
  leech?: number; // health back per hit
  move?: number; // +fraction move speed
  regen?: number; // health comes back this much faster (and a little sooner)
  chargeCd?: number; // −fraction Charge cooldown
  chargeDamage?: number; // +fraction Charge damage
  parry?: number; // +chance to parry an enemy's blow
  dodge?: number; // +chance to dodge an enemy's blow
  block?: number; // +chance to block with a shield
  overpower?: number; // +fraction Overpower damage
  thorns?: number; // damage back when you block a hit
  cleave?: number; // per rank: Cleave hits one more enemy
  shock?: number; // per rank: Charge stuns everything near where you land for this many seconds
  sweep?: number; // 1: Overpower hits everything around you
  rageGain?: number; // +fraction rage from everything
  rageCost?: number; // abilities cost this much less rage
  rageMax?: number; // more rage you can hold
  rageDamage?: number; // +fraction damage while you have at least half your rage
  rageHeal?: number; // Thunder Clap heals this fraction of max health
  rampage?: number; // 1: Thunder Clap hitting three or more enemies gives some rage back
  armour?: number; // gear: armour (cuts hits, by the attacker's level)
  expertise?: number; // −chance for your blows to miss, or enemies to dodge or parry them
  // The Archer's (each the twin of a Knight's above; the Mage's talents use the same)
  multishot?: number; // per rank: Multi-Shot hits one more enemy (Improved Cleave's twin)
  concCd?: number; // −fraction Concussive Shot cooldown (Improved Charge's)
  concDamage?: number; // +fraction Concussive Shot damage (Momentum's)
  trapStun?: number; // per rank: Frost Trap also stuns what it catches for this many seconds (Shockwave's)
  rapidfire?: number; // +fraction Rapid Fire damage (Improved Overpower's)
  barrage?: number; // 1: Rapid Fire hits everything near the target (Sweeping Strikes')
  trapHeal?: number; // Frost Trap springing heals this fraction of max health (Fervour's)
}
export type Effect = keyof Effects;

export interface Talent {
  id: string; name: string; text: string; max: number;
  tier: number; col: number; // its row (0 at the top) and column: 0 offence, 1 defence and health, 2 movement and the rest
  fx: Effects; // per rank
  level?: number; // a new ability (one rank): only from this character level
  req?: string; // needs every rank of this talent first
}

/** The Warrior's talent tree: rows of three, a choice of how to play (hit harder, last longer, get about faster). A row
 *  opens once ROW_POINTS per row above it are spent in the rows above, so everything on a row opens at the same level
 *  (abilities are learned by level, not here). Talents can be bought up to a few ranks; some need every rank of one
 *  above. */
export const TALENTS: Talent[] = [
  { id: 'cruelty', name: 'Cruelty', text: '+2% chance to crit', max: 5, tier: 0, col: 0, fx: { crit: 0.02 } },
  { id: 'toughness', name: 'Toughness', text: '+8 max health', max: 5, tier: 0, col: 1, fx: { hp: 8 } },
  { id: 'fleet', name: 'Fleet Foot', text: '+3% move speed', max: 5, tier: 0, col: 2, fx: { move: 0.03 } },
  { id: 'flurry', name: 'Flurry', text: '+4% attack speed', max: 5, tier: 1, col: 0, fx: { haste: 0.04 } },
  { id: 'shieldMastery', name: 'Shield Mastery', text: '+2% chance to block', max: 5, tier: 1, col: 1, fx: { block: 0.02 } },
  { id: 'focusedRage', name: 'Focused Rage', text: 'Abilities cost 1 less rage', max: 3, tier: 1, col: 2, fx: { rageCost: 1 } },
  { id: 'cleave', name: 'Improved Cleave', text: 'Cleave hits one more enemy', max: 3, tier: 2, col: 0, fx: { cleave: 1 } },
  { id: 'bloodCraze', name: 'Blood Craze', text: 'Heal 1 per hit', max: 5, tier: 2, col: 1, fx: { leech: 1 } },
  { id: 'impCharge', name: 'Improved Charge', text: 'Charge cooldown 8% shorter', max: 5, tier: 2, col: 2, fx: { chargeCd: 0.08 } },
  { id: 'impale', name: 'Impale', text: 'Crits deal +20% more', max: 5, tier: 3, col: 0, fx: { critDamage: 0.2 }, req: 'cruelty' },
  { id: 'shockwave', name: 'Shockwave', text: 'Charge stuns everything near where you land for 0.5 s', max: 3, tier: 3, col: 1, fx: { shock: 0.5 } },
  { id: 'impOverpower', name: 'Improved Overpower', text: 'Overpower deals +15% more', max: 3, tier: 3, col: 2, fx: { overpower: 0.15 } },
  { id: 'battleFury', name: 'Battle Fury', text: '+5% damage while at half rage or more', max: 3, tier: 4, col: 0, fx: { rageDamage: 0.05 } },
  { id: 'fervour', name: 'Fervour', text: 'Thunder Clap heals 5% of max health', max: 3, tier: 4, col: 1, fx: { rageHeal: 0.05 } },
  { id: 'momentum', name: 'Momentum', text: 'Charge deals +12% more', max: 5, tier: 4, col: 2, fx: { chargeDamage: 0.12 }, req: 'impCharge' },
  { id: 'executioner', name: 'Executioner', text: '+4% damage', max: 5, tier: 5, col: 0, fx: { damage: 0.04 } },
  { id: 'unbreakable', name: 'Unbreakable', text: '+10 max health, +1% chance to block', max: 5, tier: 5, col: 1, fx: { hp: 10, block: 0.01 } },
  { id: 'sweep', name: 'Sweeping Strikes', text: 'Overpower hits everything around you, +10% damage', max: 3, tier: 5, col: 2, fx: { sweep: 1, overpower: 0.1 } },
];
/** The Archer's: the Knight's tree slot for slot, each talent the same kind of thing for her moves (rage is Focus;
 *  shields and parrying are dodging; Cleave, Charge, Overpower and Thunder Clap are Multi-Shot, Concussive Shot, Rapid Fire and
 *  Frost Trap). Toughness, Fleet Foot and Blood Craze are the same talents. */
export const ARCHER_TALENTS: Talent[] = [
  { id: 'lethalShots', name: 'Lethal Shots', text: '+2% chance to crit', max: 5, tier: 0, col: 0, fx: { crit: 0.02 } },
  { id: 'toughness', name: 'Toughness', text: '+8 max health', max: 5, tier: 0, col: 1, fx: { hp: 8 } },
  { id: 'fleet', name: 'Fleet Foot', text: '+3% move speed', max: 5, tier: 0, col: 2, fx: { move: 0.03 } },
  { id: 'swiftShots', name: 'Swift Shots', text: '+4% attack speed', max: 5, tier: 1, col: 0, fx: { haste: 0.04 } },
  { id: 'evasion', name: 'Evasion', text: '+2% chance to dodge', max: 5, tier: 1, col: 1, fx: { dodge: 0.02 } },
  { id: 'focusedAim', name: 'Focused Aim', text: 'Abilities cost 1 less Focus', max: 3, tier: 1, col: 2, fx: { rageCost: 1 } },
  { id: 'impMultishot', name: 'Improved Multi-Shot', text: 'Multi-Shot hits one more enemy', max: 3, tier: 2, col: 0, fx: { multishot: 1 } },
  { id: 'bloodCraze', name: 'Blood Craze', text: 'Heal 1 per hit', max: 5, tier: 2, col: 1, fx: { leech: 1 } },
  { id: 'impConcussive', name: 'Improved Concussive Shot', text: 'Concussive Shot cooldown 8% shorter', max: 5, tier: 2, col: 2, fx: { concCd: 0.08 } },
  { id: 'mortalShots', name: 'Mortal Shots', text: 'Crits deal +20% more', max: 5, tier: 3, col: 0, fx: { critDamage: 0.2 }, req: 'lethalShots' },
  { id: 'entrapment', name: 'Entrapment', text: 'Frost Trap stuns what it catches for 0.5 s', max: 3, tier: 3, col: 1, fx: { trapStun: 0.5 } },
  { id: 'impRapidFire', name: 'Improved Rapid Fire', text: 'Rapid Fire deals +15% more', max: 3, tier: 3, col: 2, fx: { rapidfire: 0.15 } },
  { id: 'huntersFury', name: "Hunter's Fury", text: '+5% damage while at half Focus or more', max: 3, tier: 4, col: 0, fx: { rageDamage: 0.05 } },
  { id: 'frostWard', name: 'Frost Ward', text: 'Frost Trap heals 5% of max health when it springs', max: 3, tier: 4, col: 1, fx: { trapHeal: 0.05 } },
  { id: 'concussiveForce', name: 'Concussive Force', text: 'Concussive Shot deals +12% more', max: 5, tier: 4, col: 2, fx: { concDamage: 0.12 }, req: 'impConcussive' },
  { id: 'marksman', name: 'Marksman', text: '+4% damage', max: 5, tier: 5, col: 0, fx: { damage: 0.04 } },
  { id: 'survivalist', name: 'Survivalist', text: '+10 max health, +1% chance to dodge', max: 5, tier: 5, col: 1, fx: { hp: 10, dodge: 0.01 } },
  { id: 'barrage', name: 'Barrage', text: 'Rapid Fire hits everything near the target, +10% damage', max: 3, tier: 5, col: 2, fx: { barrage: 1, rapidfire: 0.1 } },
];
/** The Mage's: the Archer's tree slot for slot (so the Knight's too), each under a Classic WoW mage talent's name (rage
 *  is Mana; Multi-Shot, Concussive Shot, Rapid Fire and Frost Trap are Arcane Missiles, Frostbolt, Ice Lance and Frost
 *  Nova). The same effects as the Archer's twins. Toughness, Fleet Foot and Blood Craze are the same talents. */
export const MAGE_TALENTS: Talent[] = [
  { id: 'criticalMass', name: 'Critical Mass', text: '+2% chance to crit', max: 5, tier: 0, col: 0, fx: { crit: 0.02 } },
  { id: 'toughness', name: 'Toughness', text: '+8 max health', max: 5, tier: 0, col: 1, fx: { hp: 8 } },
  { id: 'fleet', name: 'Fleet Foot', text: '+3% move speed', max: 5, tier: 0, col: 2, fx: { move: 0.03 } },
  { id: 'netherwind', name: 'Netherwind Presence', text: '+4% attack speed', max: 5, tier: 1, col: 0, fx: { haste: 0.04 } },
  { id: 'prismaticCloak', name: 'Prismatic Cloak', text: '+2% chance to dodge', max: 5, tier: 1, col: 1, fx: { dodge: 0.02 } },
  { id: 'arcaneFocus', name: 'Arcane Focus', text: 'Spells cost 1 less Mana', max: 3, tier: 1, col: 2, fx: { rageCost: 1 } },
  { id: 'impExplosion', name: 'Improved Arcane Missiles', text: 'Arcane Missiles hits one more enemy', max: 3, tier: 2, col: 0, fx: { multishot: 1 } },
  { id: 'bloodCraze', name: 'Blood Craze', text: 'Heal 1 per hit', max: 5, tier: 2, col: 1, fx: { leech: 1 } },
  { id: 'impFrostbolt', name: 'Improved Frostbolt', text: 'Frostbolt cooldown 8% shorter', max: 5, tier: 2, col: 2, fx: { concCd: 0.08 } },
  { id: 'iceShards', name: 'Ice Shards', text: 'Crits deal +20% more', max: 5, tier: 3, col: 0, fx: { critDamage: 0.2 }, req: 'criticalMass' },
  { id: 'frostbite', name: 'Frostbite', text: 'Frost Nova freezes what it catches for 0.5 s', max: 3, tier: 3, col: 1, fx: { trapStun: 0.5 } },
  { id: 'hotStreak', name: 'Fingers of Frost', text: 'Ice Lance deals +15% more', max: 3, tier: 3, col: 2, fx: { rapidfire: 0.15 } },
  { id: 'arcanePower', name: 'Arcane Power', text: '+5% damage while at half Mana or more', max: 3, tier: 4, col: 0, fx: { rageDamage: 0.05 } },
  { id: 'iceBarrier', name: 'Ice Barrier', text: 'Frost Nova heals 5% of max health', max: 3, tier: 4, col: 1, fx: { trapHeal: 0.05 } },
  { id: 'piercingIce', name: 'Piercing Ice', text: 'Frostbolt deals +12% more', max: 5, tier: 4, col: 2, fx: { concDamage: 0.12 }, req: 'impFrostbolt' },
  { id: 'firePower', name: 'Fire Power', text: '+4% damage', max: 5, tier: 5, col: 0, fx: { damage: 0.04 } },
  { id: 'arcaneFortitude', name: 'Arcane Fortitude', text: '+10 max health, +1% chance to dodge', max: 5, tier: 5, col: 1, fx: { hp: 10, dodge: 0.01 } },
  { id: 'combustion', name: 'Shatter', text: 'Ice Lance bursts on everything near the target, +10% damage', max: 3, tier: 5, col: 2, fx: { barrage: 1, rapidfire: 0.1 } },
];
/** The Rogue's: the Warrior's tree slot for slot, under Classic WoW rogue talents' names (rage is Energy; Cleave,
 *  Charge, Overpower and Thunder Clap are Blade Flurry, Cheap Shot, Riposte and Fan of Knives). She has no shield, so
 *  blocking is dodging, as the Hunter's. Toughness, Fleet Foot and Blood Craze are the same talents. */
export const ROGUE_TALENTS: Talent[] = [
  { id: 'malice', name: 'Malice', text: '+2% chance to crit', max: 5, tier: 0, col: 0, fx: { crit: 0.02 } },
  { id: 'toughness', name: 'Toughness', text: '+8 max health', max: 5, tier: 0, col: 1, fx: { hp: 8 } },
  { id: 'fleet', name: 'Fleet Foot', text: '+3% move speed', max: 5, tier: 0, col: 2, fx: { move: 0.03 } },
  { id: 'lightningReflexes', name: 'Lightning Reflexes', text: '+4% attack speed', max: 5, tier: 1, col: 0, fx: { haste: 0.04 } },
  { id: 'deflection', name: 'Deflection', text: '+2% chance to dodge', max: 5, tier: 1, col: 1, fx: { dodge: 0.02 } },
  { id: 'relentless', name: 'Relentless Strikes', text: 'Moves cost 1 less Energy', max: 3, tier: 1, col: 2, fx: { rageCost: 1 } },
  { id: 'impBladeFlurry', name: 'Improved Blade Flurry', text: 'Blade Flurry hits one more enemy', max: 3, tier: 2, col: 0, fx: { cleave: 1 } },
  { id: 'bloodCraze', name: 'Blood Craze', text: 'Heal 1 per hit', max: 5, tier: 2, col: 1, fx: { leech: 1 } },
  { id: 'impCheapShot', name: 'Improved Cheap Shot', text: 'Cheap Shot cooldown 8% shorter', max: 5, tier: 2, col: 2, fx: { chargeCd: 0.08 } },
  { id: 'lethality', name: 'Lethality', text: 'Crits deal +20% more', max: 5, tier: 3, col: 0, fx: { critDamage: 0.2 }, req: 'malice' },
  { id: 'kidneyShot', name: 'Kidney Shot', text: 'Cheap Shot stuns everything near where you land for 0.5 s', max: 3, tier: 3, col: 1, fx: { shock: 0.5 } },
  { id: 'impRiposte', name: 'Improved Riposte', text: 'Riposte deals +15% more', max: 3, tier: 3, col: 2, fx: { overpower: 0.15 } },
  { id: 'aggression', name: 'Aggression', text: '+5% damage while at half Energy or more', max: 3, tier: 4, col: 0, fx: { rageDamage: 0.05 } },
  { id: 'recuperate', name: 'Recuperate', text: 'Fan of Knives heals 5% of max health', max: 3, tier: 4, col: 1, fx: { rageHeal: 0.05 } },
  { id: 'initiative', name: 'Initiative', text: 'Cheap Shot deals +12% more', max: 5, tier: 4, col: 2, fx: { chargeDamage: 0.12 }, req: 'impCheapShot' },
  { id: 'murder', name: 'Murder', text: '+4% damage', max: 5, tier: 5, col: 0, fx: { damage: 0.04 } },
  { id: 'endurance', name: 'Endurance', text: '+10 max health, +1% chance to dodge', max: 5, tier: 5, col: 1, fx: { hp: 10, dodge: 0.01 } },
  { id: 'adrenaline', name: 'Adrenaline Rush', text: 'Riposte hits everything around you, +10% damage', max: 3, tier: 5, col: 2, fx: { sweep: 1, overpower: 0.1 } },
];
/** A twin class's tree: its twin's, slot for slot (the same effects, ranks, rows and needs), under its own names. */
const twinTree = (base: Talent[], names: [string, string, string][]): Talent[] => base.map((t, i) => {
  const [id, name, text] = names[i];
  const out: Talent = { ...t, id, name, text };
  if (t.req) out.req = names[base.findIndex(x => x.id === t.req)][0];
  return out;
});
/** The Priest's: the Hunter's (and so the Mage's) tree under Classic WoW priest talents' names. */
export const PRIEST_TALENTS: Talent[] = twinTree(ARCHER_TALENTS, [
  ['holySpec', 'Holy Specialization', '+2% chance to crit'], ['toughness', 'Toughness', '+8 max health'], ['fleet', 'Fleet Foot', '+3% move speed'],
  ['divineFury', 'Divine Fury', '+4% attack speed'], ['martyrdom', 'Martyrdom', '+2% chance to dodge'], ['mentalAgility', 'Mental Agility', 'Spells cost 1 less Mana'],
  ['impHolyNova', 'Improved Holy Nova', 'Holy Nova hits one more enemy'], ['bloodCraze', 'Blood Craze', 'Heal 1 per hit'], ['silentResolve', 'Silent Resolve', 'Mind Flay cooldown 8% shorter'],
  ['shadowPower', 'Shadow Power', 'Crits deal +20% more'], ['impScream', 'Improved Psychic Scream', 'Psychic Scream stuns what it catches for 0.5 s'], ['searingLight', 'Searing Light', 'Smite deals +15% more'],
  ['forceOfWill', 'Force of Will', '+5% damage while at half Mana or more'], ['inspiration', 'Inspiration', 'Psychic Scream heals 5% of max health'], ['impMindFlay', 'Improved Mind Flay', 'Mind Flay deals +12% more'],
  ['darkness', 'Darkness', '+4% damage'], ['impFortitude', 'Improved Fortitude', '+10 max health, +1% chance to dodge'], ['holyReach', 'Holy Reach', 'Smite bursts on everything near the target, +10% damage'],
]);
/** The Warlock's: the Hunter's tree under Classic WoW warlock talents' names. */
export const WARLOCK_TALENTS: Talent[] = twinTree(ARCHER_TALENTS, [
  ['devastation', 'Devastation', '+2% chance to crit'], ['toughness', 'Toughness', '+8 max health'], ['fleet', 'Fleet Foot', '+3% move speed'],
  ['bane', 'Bane', '+4% attack speed'], ['demonicEmbrace', 'Demonic Embrace', '+2% chance to dodge'], ['cataclysm', 'Cataclysm', 'Spells cost 1 less Mana'],
  ['impRainOfFire', 'Improved Rain of Fire', 'Rain of Fire hits one more enemy'], ['bloodCraze', 'Blood Craze', 'Heal 1 per hit'], ['grimReach', 'Grim Reach', 'Death Coil cooldown 8% shorter'],
  ['ruin', 'Ruin', 'Crits deal +20% more'], ['impHowl', 'Improved Howl of Terror', 'Howl of Terror stuns what it catches for 0.5 s'], ['nightfall', 'Nightfall', 'Shadowburn deals +15% more'],
  ['emberstorm', 'Emberstorm', '+5% damage while at half Mana or more'], ['siphonLife', 'Siphon Life', 'Howl of Terror heals 5% of max health'], ['impDeathCoil', 'Improved Death Coil', 'Death Coil deals +12% more'],
  ['shadowMastery', 'Shadow Mastery', '+4% damage'], ['felStamina', 'Fel Stamina', '+10 max health, +1% chance to dodge'], ['conflagrate', 'Conflagrate', 'Shadowburn bursts on everything near the target, +10% damage'],
]);
/** The Shaman's: the Hunter's tree under Classic WoW shaman talents' names. */
export const SHAMAN_TALENTS: Talent[] = twinTree(ARCHER_TALENTS, [
  ['thundering', 'Thundering Strikes', '+2% chance to crit'], ['toughness', 'Toughness', '+8 max health'], ['fleet', 'Fleet Foot', '+3% move speed'],
  ['shFlurry', 'Flurry', '+4% attack speed'], ['anticipation', 'Anticipation', '+2% chance to dodge'], ['convection', 'Convection', 'Spells cost 1 less Mana'],
  ['impChain', 'Improved Chain Lightning', 'Chain Lightning hits one more enemy'], ['bloodCraze', 'Blood Craze', 'Heal 1 per hit'], ['reverberation', 'Reverberation', 'Frost Shock cooldown 8% shorter'],
  ['elementalFury', 'Elemental Fury', 'Crits deal +20% more'], ['earthsGrasp', "Earth's Grasp", 'Earthbind Totem stuns what it catches for 0.5 s'], ['concussion', 'Concussion', 'Earth Shock deals +15% more'],
  ['elemDevastation', 'Elemental Devastation', '+5% damage while at half Mana or more'], ['healingWay', 'Healing Way', 'Earthbind Totem heals 5% of max health when it springs'], ['impFrostShock', 'Improved Frost Shock', 'Frost Shock deals +12% more'],
  ['callOfThunder', 'Call of Thunder', '+4% damage'], ['ancestral', 'Ancestral Knowledge', '+10 max health, +1% chance to dodge'], ['overload', 'Lightning Overload', 'Earth Shock bursts on everything near the target, +10% damage'],
]);
/** The Paladin's: the Warrior's tree under Classic WoW paladin talents' names (he has a shield: blocking stays). */
export const PALADIN_TALENTS: Talent[] = twinTree(TALENTS, [
  ['conviction', 'Conviction', '+2% chance to crit'], ['toughness', 'Toughness', '+8 max health'], ['fleet', 'Pursuit of Justice', '+3% move speed'],
  ['vindication', 'Vindication', '+4% attack speed'], ['redoubt', 'Redoubt', '+2% chance to block'], ['benediction', 'Benediction', 'Abilities cost 1 less Mana'],
  ['impSealCommand', 'Improved Seal of Command', 'Seal of Command hits one more enemy'], ['bloodCraze', 'Blood Craze', 'Heal 1 per hit'], ['guardiansFavor', "Guardian's Favor", 'Hammer of Justice cooldown 8% shorter'],
  ['vengeance', 'Vengeance', 'Crits deal +20% more'], ['righteous', 'Hammer of the Righteous', 'Hammer of Justice stuns everything near where it strikes for 0.5 s'], ['impReckoning', 'Improved Reckoning', 'Reckoning deals +15% more'],
  ['sanctity', 'Sanctity Aura', '+5% damage while at half Mana or more'], ['healingLight', 'Healing Light', 'Holy Wrath heals 5% of max health'], ['impHammer', 'Improved Hammer of Justice', 'Hammer of Justice deals +12% more'],
  ['twoHandSpec', 'Two-Handed Weapon Specialization', '+4% damage'], ['devotion', 'Improved Devotion Aura', '+10 max health, +1% chance to block'], ['repentance', 'Repentance', 'Reckoning hits everything around you, +10% damage'],
]);
/** The Druid's: the Warrior's tree under Classic WoW feral druid talents' names (no shield in his forms: dodging for
 *  blocking, as the Rogue's). */
export const DRUID_TALENTS: Talent[] = twinTree(TALENTS, [
  ['sharpenedClaws', 'Sharpened Claws', '+2% chance to crit'], ['toughness', 'Toughness', '+8 max health'], ['fleet', 'Feline Swiftness', '+3% move speed'],
  ['bloodFrenzy', 'Blood Frenzy', '+4% attack speed'], ['feralInstinct', 'Feral Instinct', '+2% chance to dodge'], ['ferocity', 'Ferocity', 'Moves cost 1 less Rage or Energy'],
  ['impSwipe', 'Improved Swipe', 'Swipe hits one more enemy'], ['bloodCraze', 'Blood Craze', 'Heal 1 per hit'], ['feralCharge', 'Feral Charge', 'Pounce cooldown 8% shorter'],
  ['primalFury', 'Primal Fury', 'Crits deal +20% more'], ['brutalImpact', 'Brutal Impact', 'Pounce stuns everything near where you land for 0.5 s'], ['impShred', 'Improved Shred', 'Shred deals +15% more'],
  ['savageFury', 'Savage Fury', '+5% damage while at half Rage or Energy or more'], ['furor', 'Furor', 'Demoralizing Roar heals 5% of max health'], ['predatory', 'Predatory Strikes', 'Pounce deals +12% more'],
  ['heartOfTheWild', 'Heart of the Wild', '+4% damage'], ['thickHide', 'Thick Hide', '+10 max health, +1% chance to dodge'], ['leaderOfThePack', 'Leader of the Pack', 'Shred hits everything around you, +10% damage'],
]).map(t => ({ ...t, fx: t.fx.block !== undefined ? Object.fromEntries(Object.entries(t.fx).map(([k, v]) => [k === 'block' ? 'dodge' : k, v])) as Effects : t.fx }));
/** Each class's tree. */
export const CLASS_TALENTS: Record<ClassId, Talent[]> = { knight: TALENTS, archer: ARCHER_TALENTS, mage: MAGE_TALENTS, rogue: ROGUE_TALENTS, priest: PRIEST_TALENTS, warlock: WARLOCK_TALENTS, paladin: PALADIN_TALENTS, shaman: SHAMAN_TALENTS, druid: DRUID_TALENTS };
/** Points that must be spent in the rows above to open each row (per row above): 3, so the sixth row opens with 15 of
 *  the 21 points there are by level 30. */
export const ROW_POINTS = 3;
export type Talents = Record<string, number>;

export const talent = (id: string, cls: ClassId = 'knight') => CLASS_TALENTS[cls].find(t => t.id === id) ?? TALENTS.find(t => t.id === id) ?? ARCHER_TALENTS.find(t => t.id === id) ?? MAGE_TALENTS.find(t => t.id === id) ?? ROGUE_TALENTS.find(t => t.id === id) ?? Object.values(CLASS_TALENTS).flat().find(t => t.id === id);
/** The level of the first talent point (Steve, 2026-12-16: level 2 came so quickly that going back to the city for it
 *  felt strange; WoW's come from 10 too). */
export const TALENT_LEVEL = 20;
/** A talent point every other level from TALENT_LEVEL (the first at level 20; 21 at level 60, as there were at 30). */
export const pointsAt = (level: number) => level < TALENT_LEVEL ? 0 : Math.floor((level - TALENT_LEVEL) / 2) + 1;
export const spent = (t: Talents) => Object.values(t).reduce((a, b) => a + b, 0);
const spentAbove = (t: Talents, tier: number, cls: ClassId = 'knight') => CLASS_TALENTS[cls].filter(x => x.tier < tier).reduce((a, x) => a + (t[x.id] ?? 0), 0);
/** Points a row needs spent in the rows above: ROW_POINTS per row above. */
export const rowGate = (tier: number): number => tier * ROW_POINTS;
/** Whether a row is open: enough points spent in the rows above. */
export const tierOpen = (t: Talents, tier: number, cls: ClassId = 'knight') => spentAbove(t, tier, cls) >= rowGate(tier);
/** Why a talent can't be learned yet (or null if it can, points aside). */
export function talentLock(t: Talents, id: string, level = 99, cls: ClassId = 'knight'): string | null {
  const d = CLASS_TALENTS[cls].find(x => x.id === id);
  if (!d) return 'unknown';
  if (spentAbove(t, d.tier, cls) < rowGate(d.tier)) return `Needs ${rowGate(d.tier)} points above`;
  if (d.req && (t[d.req] ?? 0) < talent(d.req, cls)!.max) return `Needs ${talent(d.req, cls)!.max} in ${talent(d.req, cls)!.name}`;
  if (d.level && level < d.level) return `Level ${d.level}`;
  return null;
}
/** Whether one more point can go into a talent. */
export const canLearn = (t: Talents, level: number, id: string, cls: ClassId = 'knight') => {
  const d = CLASS_TALENTS[cls].find(x => x.id === id);
  return !!d && (t[id] ?? 0) < d.max && spent(t) < pointsAt(level) && !talentLock(t, id, level, cls);
};

/** Keep only the ranks that are allowed, in tree order (a save from an older version, or too few points). */
export function validTalents(t: Talents | undefined, level: number, cls: ClassId = 'knight'): Talents {
  const out: Talents = {};
  for (const d of [...CLASS_TALENTS[cls]].sort((a, b) => a.tier - b.tier || (a.req ? 1 : 0) - (b.req ? 1 : 0))) for (let r = 0; r < (t?.[d.id] ?? 0); r++) if (canLearn(out, level, d.id, cls)) out[d.id] = (out[d.id] ?? 0) + 1;
  return out;
}

/** Add effects together. */
export function addFx(...all: Effects[]): Effects {
  const out: Effects = {};
  for (const fx of all) for (const [k, v] of Object.entries(fx)) out[k as Effect] = (out[k as Effect] ?? 0) + (v as number);
  return out;
}
export const talentFx = (t: Talents, cls: ClassId = 'knight'): Effects =>
  addFx(...Object.entries(t).map(([id, r]) => { const d = talent(id, cls); return d ? Object.fromEntries(Object.entries(d.fx).map(([k, v]) => [k, v * r])) : {}; }));

/** What the character brings into a run: level, XP, talents and gear's effects. */
export interface Build { intro?: boolean; trained?: AbilityId[]; ranks?: Partial<Record<AbilityId, number>>; rides?: boolean; level: number; xp: number; difficulty?: number; recent?: Recent; rageAbility?: RageAbility; talents?: Talents; kit?: Kit; style?: Style; cls?: ClassId; pet?: PetFamily | null; have?: Partial<Record<ItemKind, number>> }

/** XP for each kill, and how much each character level takes. */
export const XP: Record<EnemyType, number> = { sailback: 4, deadfurbolg: 4, frostsaber: 4, blackflamecaller: 4, blackdrakonid: 5, blackdrake: 5, blackwhelp: 3, shadowmage: 3, footpad: 2, jadeooze: 3, fencreeper: 4, cryptfiend: 6, mossflayer: 4, mosscannibal: 3, plaguehound: 4, trogg: 3, troggcaster: 3, dreadlord: 9, grub: 3, grubdevourer: 5, abomination: 6, abomspewer: 6, imp: 3, voidwalker: 5, gargoyle: 4, tarbeast: 4, bogbeast: 7, plaguebear: 5, plagueboar: 2, pactwarlock: 4, pactenforcer: 5, treant: 6, treantcaster: 6, faerie: 3, shredder: 7, pterrordax: 3, owl: 3, chimaera: 6, lion: 4, lioness: 3, hyena: 3, harvestgolem: 4, harvestwatcher: 6, windserpent: 3, skycoil: 6, vulture: 2, roc: 5, boar: 2, gnome: 2, sparkwright: 3, radguard: 3, gravewarden: 3, plaguebrewer: 3, necromancer: 4, deathstalker: 3, nightelf: 4, nightwarden: 60, jadelord: 62, nightelfdruid: 4, bear: 5, panther: 3, gryphon: 5, tiger: 4, hippogryph: 5, worg: 4, felhound: 5, worgen: 4, worgencaster: 4, banshee: 4, apparition: 4, scorpid: 4, serpent: 5, silithid: 3, silithidreaver: 6, silithidwasp: 2, crab: 3, turtle: 5, makrura: 3, makrurabrute: 5, crocolisk: 4, basilisk: 4, kodo: 6, thunderlizard: 5, furbolg: 4, furbolgshaman: 4, satyr: 4, satyrcaster: 4, satyrrogue: 4, succubus: 4, felguard: 6, dryad: 4, dryadthorn: 4, moonkin: 5, moonkincaster: 4, owlbeast: 7, goblin: 2, minion: 2, brute: 5, chieftain: 60, archer: 2, skelmage: 3, guard: 10, wolf: 2, hobgoblin: 5, goblincaster: 3, rat: 1, spider: 4, spiderlurker: 5, wasp: 2, snake: 4, frog: 1, zombie: 3, bandit: 2, woodbandit: 2, banditmage: 3, ogre: 10, ogremage: 8, bat: 2, nightwing: 5, prickling: 1, thornhulk: 5, snowling: 1, canyonwolf: 2, silvermane: 2, raider: 2, yeti: 5, sporeking: 60, lich: 60, bogtyrant: 60, sandreaver: 60, rimefiend: 60, orc: 3, stag: 4, fox: 1, raptor: 2, ooze: 3, spikeooze: 2, tarooze: 4, mushnub: 1, mushbrute: 5, mirefin: 2, ghost: 2, wraith: 4, whelp: 3, drake: 5, golemling: 2, golem: 5, airelemental: 4, waterelemental: 4, rockelemental: 5, infernal: 6, giant: 9, witch: 3, bull: 5, strider: 2, armabee: 2, tribal: 2, monkroose: 5, birb: 1, wyrm: 60, hag: 60, thunderhoof: 60, witchdoctor: 60, harpy: 2, velociraptor: 2, trex: 8, triceratops: 5, stegosaurus: 5, parasaurolophus: 2, apatosaurus: 10, corsair: 2, finback: 2, jawbrute: 5, drowned: 2, gunner: 3, tentacle: 4, redgale: 60, naga: 3, kobold: 2, murloc: 2, tideseer: 3, rockcaller: 3, quilboar: 3, earthcaller: 3, nagacaster: 3, harpycaster: 3, drakonid: 5, drakonidcaster: 4, ironguard: 5, firebinder: 4, orccaster: 3, gnoll: 2, gnollmystic: 3, gnollbrute: 5, centaur: 5, ghoul: 3, centaurcaster: 4, centaurbrute: 7, troll: 3, trollaxe: 3, trollhexer: 3, foresttroll: 3, foresttrollaxe: 3, sandtroll: 3, sandtrollhexer: 3, matriarch: 60, tyrantking: 60, foresttrollhexer: 3, warlord: 60, tauren: 4, taurencaster: 4, gorilla: 4, silverback: 6, icetroll: 3, icetrollhexer: 3, crusader: 4, inquisitor: 4, buccaneer: 3, magus: 3 }; // (little: the quest gives most of a run's XP)
export const MAX_LEVEL = 60;
/** (Growth with level goes at `pace`, tuning.ts.) */
/** A grind between levels: a pair of quests (one of each) at the run level meant for you gives about 580 XP on Run I
 *  (260 + 200, the Chieftain 60, the kills the rest), so a level takes about one and a half pairs up to level 11 (the amount needed grows at the
 *  same pace as the run levels' XP bonus, ×1.6 every 6 levels), and steadily more after (+12% more a level). */
/** XP from one level to the next. The first few come quickly (Steve, 2026-12-17: about 5 kills to level 2, 10 more to
 *  level 3; a starting zone's nearest mobs give about 2.3 XP each), so your first talents and the feel of levelling come
 *  early; from level 6 it's the grind. */
export const EARLY_XP = [12, 24, 36, 50, 320, 500, 700, 900]; // (about 5, 10, 15 and 20 kills to levels 2–5, then on up to the curve)
export const xpToNext = (level: number) => { const p = pace(level), slow = level >= LEVELLING.from ? LEVELLING.times : 1; return (EARLY_XP[level - 1] ?? Math.round(860 * Math.pow(RUN.xp, (p - 1) / 6) * (1 + 0.12 * Math.max(0, p - 11)) / 10) * 10) * slow; }; // (a level as long as one was at the same pace when the cap was 30: 60 takes twice as long, Steve 2026-12-17)
/** Each level past the first also raises the character's attributes (BASE_STATS in loot.ts: +3 Strength, +2 Stamina,
 *  +1 Agility, +1 Spirit), which is +3% damage, +4 health, +0.4% crit and 3% faster health back. */

/** How a mob's health, damage and XP grow: ×1.5, ×1.35 and ×1.6 every six levels. */
export const RUN = { hp: 1.5, damage: 1.35, xp: 1.6 };
/** How hard rank `rank` of an ability hits, as everything does halfway to its next rank (RANK.every ÷ 2 levels on from
 *  the level it comes at), against a level-1 one: mods().rank divides this by your level's. The trainer shows what a
 *  new rank adds as this against the one before (Steve 2026-12-18: "show what extra it does compared to the previous
 *  rank, like gear comparisons do"). */
export const rankPower = (id: AbilityId, rank: number) => {
  const levels = rankLevels(id), at = levels[Math.min(levels.length, Math.max(1, rank)) - 1];
  return Math.pow(RUN.hp, (pace(Math.min(MAX_LEVEL, at + RANK.every / 2)) - 1) / 6);
};
/** What a rank adds to the one before's damage, as a fraction (0.34: a third more); 0 for rank 1 or an unranked move. */
export const rankGain = (id: AbilityId, rank: number) => rank < 2 || rankLevels(id).length < rank ? 0 : rankPower(id, rank) / rankPower(id, rank - 1) - 1;
export const runScale = (n: number) => ({ hp: Math.pow(RUN.hp, n - 1), damage: Math.pow(RUN.damage, n - 1), xp: Math.pow(RUN.xp, n - 1) }); // (n steps of six levels, plus one)
/** Difficulty (in Settings). The mobs keep their zone's levels, as WoW's (Steve 2026-12-18: the world no longer levels
 *  with you, so getting stronger, and training, shows): a zone's band of levels starts at the level it opens at
 *  (ZONE_LEVEL) plus the difficulty's `off` (never below 1). */
export const DIFFICULTY = [{ name: 'Easy', off: -2 }, { name: 'Normal', off: 0 }, { name: 'Hard', off: 2 }] as const;
export const NORMAL = 1;
/** The bottom of the mobs' band in a zone opening at `zoneLevel`, on `difficulty`. */
export const mobBase = (zoneLevel: number, difficulty: number) => Math.max(1, zoneLevel + (DIFFICULTY[difficulty] ?? DIFFICULTY[NORMAL]).off);

/** Mob levels, as in WoW. Mobs span their zone's band of levels: from its bottom (`mobBase`) for
 *  camps near the flight point up to `band` above for the furthest (heavies one more, within the band); a boss is 3
 *  above his quest's level and his guards 2. A mob's health, damage and XP grow with its level (×1.5, ×1.35 and ×1.6 every
 *  six levels, the same as from one run level to the next), and the gap between its level and yours colours its level
 *  and changes the fight both ways, by `step` a level (each way capped):
 *  grey (10+ below: no contest, no XP), green (3–9 below: easy), white (within 2), red (3–9 above: hard),
 *  skull (10+ above: certain death). */
export const MOB = { hp: 3, band: 8, step: 1.12, dealt: [0.25, 3] as const, taken: [0.25, 4] as const, grey: -10, green: -3, red: 3, skull: 10, xpDown: 0.12, xpUp: 0.05, xpMin: 0.1, xpMax: 1.3, greyQuest: 0.05, outgrown: 0.2 };
export type Con = 'grey' | 'green' | 'white' | 'red' | 'skull';
export const con = (mob: number, me: number): Con => {
  const d = mob - me;
  return d <= MOB.grey ? 'grey' : d <= MOB.green ? 'green' : d < MOB.red ? 'white' : d < MOB.skull ? 'red' : 'skull';
};
const clamp = (v: number, [lo, hi]: readonly [number, number]) => Math.min(hi, Math.max(lo, v));
/** What your hits do to a mob of `mob` level (×), and what its hits do to you (×). */
export const dealtBy = (mob: number, me: number) => clamp(Math.pow(MOB.step, me - mob), MOB.dealt);
export const takenFrom = (mob: number, me: number) => clamp(Math.pow(MOB.step, mob - me), MOB.taken);
/** The hit table against a mob `gap` levels above you (below: negative), as Classic WoW's (LEVEL_GAP): your chance to
 *  miss, and its to dodge and parry (`parry` only if it's armed; `kind` spell: a miss is a resist, no dodge or parry;
 *  ranged: no parry). */
export const hitTable = (gap: number, kind: 'melee' | 'ranged' | 'spell', armed: boolean) => {
  const G = LEVEL_GAP, far = gap >= G.far;
  if (kind === 'spell') return { miss: Math.min(G.spellMax, Math.max(G.spellMin, far ? G.spellFar + G.spellFarPer * (gap - G.far) : G.spell + G.spellPer * gap)), dodge: 0, parry: 0 };
  const near = Math.max(0, G.dodge + G.dodgePer * gap);
  return {
    miss: far ? G.missFar + G.missFarPer * gap : Math.max(0, G.miss + G.missPer * gap),
    dodge: Math.max(DEFENCE.mobMin, near),
    parry: kind === 'melee' && armed ? (far ? G.parryFar + G.parryFarPer * (gap - G.far) : near) : 0,
  };
};
/** A glancing blow (auto-attack swings only): its chance against a mob `gap` levels above you, and the share of the
 *  hit it does, `lo` to `hi` (rolled between). */
export const glancing = (gap: number) => {
  const G = LEVEL_GAP, d = 5 * gap, [la, lb, lm] = G.glanceLo, [ha, hb, hmin, hmax] = G.glanceHi;
  return { chance: Math.min(1, Math.max(0, G.glance + G.glancePer * gap)), lo: Math.max(0.01, Math.min(lm, la - lb * d)), hi: Math.max(hmin, Math.min(hmax, ha - hb * d)) };
};
/** A mob `gap` levels above you: its chance to crush you (×LEVEL_GAP.crushMult), none under three above. */
export const crushing = (gap: number) => gap >= LEVEL_GAP.far ? Math.min(1, LEVEL_GAP.crush + LEVEL_GAP.crushPer * (gap - LEVEL_GAP.far)) : 0;
/** Mobs of levels 1–5 are gentler, to learn on: `EASY` of the health and damage (and a new character's quests ask half). */
export const EASY = { below: 10, hp: 0.7, damage: 0.7 };
export const mobScale = (level: number) => { const easy = level < EASY.below, p = pace(Math.max(1, level)); return { hp: MOB.hp * Math.pow(RUN.hp, (p - 1) / 6) * (easy ? EASY.hp : 1), damage: Math.pow(RUN.damage, (p - 1) / 6) * (easy ? EASY.damage : 1), xp: Math.pow(RUN.xp, (p - 1) / 6) }; };
/** XP for a kill (or quest) of `mob` level: falling away fast below you (−12% a level, to a tenth) so lower runs
 *  aren't worth farming, a little more above (+5% a level, to ×1.3), none for grey (a grey quest a twentieth). */
export const xpFor = (mob: number, me: number, quest = false) => {
  const d = mob - me;
  if (con(mob, me) === 'grey') return quest ? MOB.greyQuest : 0;
  return d < 0 ? Math.max(MOB.xpMin, 1 + MOB.xpDown * d) : Math.min(MOB.xpMax, 1 + MOB.xpUp * d);
};
/** XP from mobs and quests in a zone you've outgrown, your level past the top of its band (Steve 2026-12-18: "heavily
 *  reduced"): `outgrown` of it, on top of `xpFor`. */
export const outgrownXp = (base: number, me: number) => me > Math.min(MAX_LEVEL, base + MOB.band) ? MOB.outgrown : 1;
/** A camp's mobs' level from the band's bottom `base` (heavies a level up), and a boss's and his guards'. */
export const campLevel = (base: number, tier: number, heavy = false) => Math.min(MAX_LEVEL, base + Math.min(MOB.band, Math.round(tier * MOB.band / 3) + (heavy ? 1 : 0)));
/** The levels a zone's mobs span on a difficulty (its camps, nearest the flight point first; bosses up to 3 above). */
export const zoneBand = (k: keyof typeof ZONE_LEVEL, difficulty = NORMAL) => { const from = mobBase(ZONE_LEVEL[k], difficulty); return { from, to: Math.min(MAX_LEVEL, from + MOB.band) }; };
/** A boss's level (and his guards'), from his quest's. */
export const bossLevel = (questLevel: number, guard = false) => Math.min(MAX_LEVEL + 2, questLevel + (guard ? 2 : 3));
/** A quest's level: yours, within the zone's band (from `base`), so a zone's quests go green, then grey, as you outgrow it. */
export const questLevel = (base: number, me: number) => Math.min(base + MOB.band, Math.max(base, me));

/** Quests: each run starts with one, to collect so many of something from one kind of mob (each kill of that kind has
 *  `chance` to give one). Finishing it gives a chunk of XP (`QUEST.xp`, × the run level's XP) and the Chieftain rises
 *  where you are; killing him completes the run. A run's quest is picked from those the map has enough mobs for. */
/** Quests, one after another for as long as the run goes on (a new one is taken up as soon as one's done), picked at
 *  random from those the map has enough of the right mobs for (never the same twice running). A **collect** quest asks
 *  for so many of something from one kind of mob (each kill has `chance` to give one); a **Chieftain** quest asks you
 *  to slay so many of one kind of mob, then he rises, and defeating him finishes it. Each finished quest gives its XP
 *  (× the run level's XP) and a reward item (a blue `LOOT.blueChance` of the time). */
export type QuestId = 'letter' | 'trainer' | 'sailspines' | 'chiefBaskers' | 'insignia' | 'chiefCrusade' | 'bossFelwood' | 'livingmoss' | 'chiefFlayers' | 'fiendcarapace' | 'chiefCryptfiends' | 'mosscharms' | 'chiefMossrot' | 'plaguefangs' | 'stoneshards' | 'chiefTroggs' | 'dreadsignets' | 'chiefDreadlords' | 'grubichor' | 'chiefGrubs' | 'meathooks' | 'chiefAboms' | 'imphorns' | 'felcores' | 'chiefInfernals' | 'imphorns' | 'voidessence' | 'chiefVoidwalkers' | 'gargoyletalons' | 'chiefGargoyles' | 'pitchglobs' | 'chiefTarbeasts' | 'blightpelts' | 'blighttusks' | 'chiefBlight' | 'pactsigils' | 'chiefPact' | 'owlbeasttalons' | 'chiefOwlbeasts' | 'chimaerahorns' | 'chiefChimaeras' | 'livingbark' | 'chiefTreants' | 'glands' | 'chiefLizards' | 'faeriewings' | 'chiefFaeries' | 'sawblades' | 'chiefShredders' | 'veils' | 'chiefBanshees' | 'starfallen' | 'chiefStarfallen' | 'pterrorscales' | 'chiefPterrordax' | 'stonetears' | 'chiefGiants' | 'owlplumes' | 'chiefOwls' | 'chimaerahorns' | 'chiefChimaeras' | 'kodohorns' | 'chiefKodos' | 'hoodscales' | 'chiefHooded' | 'lionmanes' | 'chiefLions' | 'hyenamanes' | 'chiefHyenas' | 'chimaerahorns' | 'chiefChimaeras' | 'chitin' | 'chiefSilithids' | 'dryadblooms' | 'chiefDryads' | 'golemcogs' | 'chiefGolems' | 'pantherpelts' | 'chiefPanthers' | 'gorillafangs' | 'chiefGorillas' | 'moonkinfeathers' | 'chiefMoonkin' | 'chiefBats' | 'gryphonquills' | 'chiefGryphons' | 'serpentcrests' | 'chiefSerpents' | 'chiefOozes' | 'crabclaws' | 'chiefCrabs' | 'crocteeth' | 'chiefCrocs' | 'crystals' | 'chiefBasilisks' | 'carrion' | 'chiefVultures' | 'venomsacs' | 'chiefScorpids' | 'scutes' | 'chiefSnapjaws' | 'pincers' | 'chiefMakrura' | 'boartusks' | 'chiefBoars' | 'grizzlypelts' | 'chiefBears' | 'tigerpelts' | 'chiefTigers' | 'hippofeathers' | 'chiefHippogryphs' | 'worgpelts' | 'chiefWorgs' | 'feltendrils' | 'chiefFelhounds' | 'worgenclaws' | 'chiefWorgen' | 'satyrhorns' | 'chiefSatyrs' | 'necklaces' | 'chiefFurbolgs' | 'plaguevials' | 'grimoire' | 'fetishes' | 'bones' | 'moonsilver' | 'chiefElves' | 'bossMoonwood' | 'manes' | 'ears' | 'pelts' | 'tusks' | 'tails' | 'silk' | 'chiefSpiders' | 'stingers' | 'fangs' | 'hearts' | 'talons' | 'scarves' | 'spines' | 'furs' | 'axes' | 'chiefRaiders' | 'chiefSnakes' | 'chiefBandits' | 'chiefGoblins' | 'chiefWolves' | 'chiefDead' | 'chiefHobs' | 'hides' | 'batwings' | 'chiefOgres' | 'beads' | 'antlers' | 'claws' | 'slime' | 'caps' | 'scales' | 'ectoplasm' | 'chiefOrcs' | 'chiefGhosts' | 'dragonscales' | 'cores' | 'charms' | 'horns' | 'beaks' | 'chiefStriders' | 'masks' | 'feathers' | 'plumes' | 'sickles' | 'plates' | 'chiefRaptors' | 'chiefWhelps' | 'chiefBulls' | 'chiefTribe' | 'bossPeaks' | 'bossHaunted' | 'bossPlains' | 'bossJungle'
  | 'chiefHarpies' | 'bossCanyons' | 'bossCrater' | 'bossPlague' | 'bossHinterlands' | 'doubloons' | 'ink' | 'pearls' | 'candles' | 'windmotes' | 'chiefSandgales' | 'livingwater' | 'chiefBrinecrests' | 'livingstone' | 'chiefCragfists' | 'cogs' | 'quills' | 'murlocfins' | 'trolltusks' | 'tufts' | 'sigils' | 'ingots' | 'chiefDrowned' | 'bossCove'
  | 'frogleg' | 'heartwood' | 'frosttufts' | 'dustpelts' | 'silverpelts' | 'chiefSilvermanes' | 'foxbrush' | 'shells' | 'monkroose' | 'dinohides' | 'fins' | 'chiefYetis' | 'chiefGnomes' | 'chiefCorsairs' | 'chiefNaga' | 'chiefTrolls' | 'chiefRaptorPacks' | 'chiefDwarves' | 'chiefGolems' | 'chiefQuill' | 'chiefTauren' | 'chiefZombies' | 'chiefMurlocs' | 'chiefDeathless' | 'chiefCentaurs' | 'chiefKobolds' | 'chiefGnolls' | 'bowstrings' | 'chiefSkelmages' | 'chiefGhouls' | 'seeds' | 'chiefSentinels' | 'chiefStags'
  | 'bossForest' | 'bossCave' | 'bossCrypt' | 'bossSwamp' | 'bossDesert' | 'bossSnow'
  | 'stolencrates' | 'stolenore' | 'meadowbloom' | 'mirecaps' | 'gravemoss' | 'sunthistle' | 'frostbloom' | 'starlilies' | 'bloodvine' | 'driftcargo'
  | 'torchtents' | 'holywater' | 'felcauldrons' | 'charges' | 'waymarkers' | 'proclamations' | 'snares'
  | 'dispatch' | 'provisions' | 'poultice' | 'letters'
  | 'wantedEdric' | 'wantedSilas';
/** The kinds of quest (Steve, 2026-12-17, WoW's: objects in the world and deliveries as well as kills). **gather**:
 *  things lying in the world (crates, herbs) picked up by walking to each and pressing Loot (or tapping it); **use**:
 *  the quest's item used on things in the world (a torch on their tents, holy water on the graves), one press each by
 *  them, which brings their camp down on you; **deliver**: something carried to someone out in the zone, at one of its
 *  landmarks, handed in to them (who then has quests of their own: a chain led across the zone). */
export type QuestKind = 'collect' | 'slay' | 'boss' | 'gather' | 'use' | 'deliver' | 'explore' | 'wanted';
export interface QuestDef {
  id: QuestId; kind: QuestKind; name: string;
  item: string; items: string; // what's collected (collect) or what the count says (slay: "Goblins slain"; boss: his name)
  off?: true; // never offered: a boss not yet rebuilt WoW-style (Steve, 2026-12-14), his code kept for when he is, or an objective WoW never had (Steve, 2026-12-17)
  ground?: Ground; // a boss quest: whose ground he waits on (in his lair: the forest's ruins, or the far room of an area)
  need: number; chance: number; from: EnemyType[]; xp: number;
  /** gather and use: the model of the things (public/models/props, or 'poster'), where they lie ('camps': round camps of
   *  `from`; 'open': about the zone's open country; 'marks': one by each of several landmarks), and the zones they're
   *  found in (none: any wild zone with camps of `from`). use: what it says to do ("Burn {n} war tents"), the item
   *  used (none: by hand) and how it looks done. */
  thing?: string; lie?: 'camps' | 'open' | 'marks'; zones?: DungeonKind[]; ask?: string; tool?: string; fx?: 'fire' | 'holy' | 'plant' | 'tear';
  /** wanted (Steve 2026-12-18, from a WoW clip's "Bounty on Garrick Padfoot"): a named outlaw always to be found at one
   *  of the zone's landmarks (`mark`) with a `guard` by him, no summoning; his head (`item`) looted from his body.
   *  He's one of `type` (its model and blows), tougher (WANTED), carrying a torch if `torch`. */
  outlaw?: { name: string; type: EnemyType; guard: EnemyType; mark: string; torch?: true };
}
/** Whether a quest's count goes up from kills (its mobs must be about in numbers for it to be given). */
export const killQuest = (q: QuestDef) => q.kind === 'collect' || q.kind === 'slay';
const SKELETONS: EnemyType[] = ['minion', 'archer', 'skelmage', 'brute'];
/** Whose camps the objects of a gather or use quest lie round. */
const RAIDERS: EnemyType[] = ['bandit', 'woodbandit', 'banditmage', 'footpad', 'shadowmage', 'gnoll', 'gnollmystic', 'gnollbrute', 'goblin', 'goblincaster', 'hobgoblin', 'raider', 'corsair', 'buccaneer', 'jawbrute', 'magus', 'murloc', 'tideseer'];
const DIGGERS: EnemyType[] = ['kobold', 'rockcaller', 'trogg', 'troggcaster', 'gnome', 'sparkwright', 'radguard', 'ironguard', 'firebinder'];
const WARBANDS: EnemyType[] = ['orc', 'orccaster', 'centaur', 'centaurcaster', 'centaurbrute', 'quilboar', 'earthcaller', 'tribal', 'troll', 'trollaxe', 'trollhexer', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'sandtroll', 'sandtrollhexer', 'ogre', 'ogremage', 'tauren', 'taurencaster', 'gnoll', 'gnollmystic', 'gnollbrute'];
const RESTLESS: EnemyType[] = [...SKELETONS, 'zombie', 'ghoul', 'ghost', 'wraith', 'banshee', 'mossflayer', 'mosscannibal', 'gravewarden', 'deathstalker'];
const FEL: EnemyType[] = ['satyr', 'satyrcaster', 'satyrrogue', 'imp', 'pactwarlock', 'pactenforcer', 'felhound', 'infernal', 'voidwalker', 'dreadlord', 'plaguebrewer', 'necromancer'];
const ZEALOTS: EnemyType[] = ['bandit', 'woodbandit', 'banditmage', 'footpad', 'shadowmage', 'crusader', 'inquisitor', 'pactwarlock', 'pactenforcer', 'necromancer'];
const PROWLERS: EnemyType[] = ['wolf', 'worg', 'hyena', 'lion', 'lioness', 'tiger', 'panther', 'bear', 'canyonwolf', 'silvermane', 'fox', 'boar'];
export const QUESTS: QuestDef[] = [
  { id: 'bones', kind: 'collect', name: 'Rattling Bones', item: 'Skeleton bone', items: 'Skeleton bones', need: 10, chance: 0.65, from: SKELETONS, xp: 260 },
  { id: 'ears', kind: 'collect', name: 'Goblin Trophies', item: 'Goblin ear', items: 'Goblin ears', need: 12, chance: 0.45, from: ['goblin', 'goblincaster'], xp: 260 },
  { id: 'pelts', kind: 'collect', name: 'Grey Pelts', item: 'Wolf pelt', items: 'Wolf pelts', need: 8, chance: 0.5, from: ['wolf'], xp: 260 },
  { id: 'tails', kind: 'collect', name: 'Rat Tails', item: 'Rat tail', items: 'Rat tails', need: 10, chance: 0.65, from: ['rat'], xp: 260 },
  { id: 'silk', kind: 'collect', name: 'Spider Silk', item: 'Silk gland', items: 'Silk glands', need: 5, chance: 0.7, from: ['spider', 'spiderlurker'], xp: 260 },
  { id: 'stingers', kind: 'collect', name: 'Wasp Stingers', item: 'Stinger', items: 'Stingers', need: 10, chance: 0.6, from: ['wasp'], xp: 260 },
  { id: 'hoodscales', kind: 'collect', name: 'Hood Scales', item: 'Hood scale', items: 'Hood scales', need: 6, chance: 0.6, from: ['serpent'], xp: 260 },
  { id: 'fangs', kind: 'collect', name: 'Venom Fangs', item: 'Adder fang', items: 'Adder fangs', need: 6, chance: 0.6, from: ['snake'], xp: 260 },
  { id: 'hearts', kind: 'collect', name: 'Rotting Hearts', item: 'Rotting heart', items: 'Rotting hearts', need: 8, chance: 0.6, from: ['zombie'], xp: 260 },
  { id: 'talons', kind: 'collect', name: 'Ghoul Talons', item: 'Ghoul talon', items: 'Ghoul talons', need: 10, chance: 0.6, from: ['ghoul'], xp: 260 },
  { id: 'insignia', kind: 'collect', name: 'Oathbreaker', item: 'Crimson insignia', items: 'Crimson insignia', need: 10, chance: 0.55, from: ['crusader', 'inquisitor'], xp: 260 },
  { id: 'scarves', kind: 'collect', name: 'Bandit Colours', item: 'Bandit scarf', items: 'Bandit scarves', need: 10, chance: 0.55, from: ['bandit', 'woodbandit', 'banditmage', 'footpad', 'shadowmage'], xp: 260 },
  { id: 'serpentcrests', kind: 'collect', name: 'Crests of the Wind', item: 'Serpent crest', items: 'Serpent crests', need: 8, chance: 0.55, from: ['windserpent', 'skycoil'], xp: 260 },
  { id: 'glands', kind: 'collect', name: 'Lightning Glands', item: 'Lightning gland', items: 'Lightning glands', need: 6, chance: 0.6, from: ['thunderlizard'], xp: 260 },
  { id: 'kodohorns', kind: 'collect', name: 'Kodo Horns', item: 'Kodo horn', items: 'Kodo horns', need: 6, chance: 0.6, from: ['kodo'], xp: 260 },
  { id: 'stonetears', kind: 'collect', name: 'Stonetears', item: 'Stonetear', items: 'Stonetears', need: 5, chance: 0.6, from: ['giant'], xp: 280 },
  { id: 'livingmoss', kind: 'collect', name: 'Living Moss', item: 'Clump of living moss', items: 'Clumps of living moss', need: 6, chance: 0.6, from: ['bogbeast'], xp: 270 },
  { id: 'sailspines', kind: 'collect', name: 'Sail Spines', item: 'Sail spine', items: 'Sail spines', need: 8, chance: 0.6, from: ['sailback'], xp: 260 },
  { id: 'pitchglobs', kind: 'collect', name: 'Pitch Globs', item: 'Pitch glob', items: 'Pitch globs', need: 6, chance: 0.6, from: ['tarbeast', 'fencreeper'], xp: 270 },
  { id: 'crystals', kind: 'collect', name: 'Crystal Harvest', item: 'Basilisk crystal', items: 'Basilisk crystals', need: 8, chance: 0.6, from: ['basilisk'], xp: 260 },
  { id: 'crocteeth', kind: 'collect', name: 'Crocolisk Teeth', item: 'Crocolisk tooth', items: 'Crocolisk teeth', need: 8, chance: 0.6, from: ['crocolisk'], xp: 260 },
  { id: 'pincers', kind: 'collect', name: 'Reefclaw Pincers', item: 'Makrura pincer', items: 'Makrura pincers', need: 8, chance: 0.55, from: ['makrura', 'makrurabrute'], xp: 260 },
  { id: 'scutes', kind: 'collect', name: 'Snapjaw Scutes', item: 'Spiked scute', items: 'Spiked scutes', need: 6, chance: 0.6, from: ['turtle'], xp: 260 },
  { id: 'crabclaws', kind: 'collect', name: 'Crawler Claws', item: 'Crawler claw', items: 'Crawler claws', need: 8, chance: 0.6, from: ['crab'], xp: 260 },
  { id: 'chitin', kind: 'collect', name: 'Sandhive Chitin', item: 'Chitin shard', items: 'Chitin shards', need: 10, chance: 0.55, from: ['silithid', 'silithidreaver', 'silithidwasp'], xp: 260 },
  { id: 'venomsacs', kind: 'collect', name: 'Scorpid Venom', item: 'Venom sac', items: 'Venom sacs', need: 8, chance: 0.6, from: ['scorpid'], xp: 260 },
  { id: 'spines', kind: 'collect', name: 'Cactus Spines', item: 'Spine', items: 'Spines', need: 10, chance: 0.65, from: ['prickling'], xp: 260 },
  { id: 'worgpelts', kind: 'collect', name: 'Worg Pelts', item: 'Worg pelt', items: 'Worg pelts', need: 6, chance: 0.6, from: ['worg'], xp: 260 },
  { id: 'voidessence', kind: 'collect', name: 'Essence of the Void', item: 'Void essence', items: 'Void essences', need: 8, chance: 0.6, from: ['voidwalker'], xp: 260 },
  { id: 'starfallen', kind: 'collect', name: 'Starfallen Essence', item: 'Starfallen essence', items: 'Starfallen essences', need: 8, chance: 0.6, from: ['apparition'], xp: 260 },
  { id: 'dreadsignets', kind: 'collect', name: 'Signets of Dread', item: 'Dread signet', items: 'Dread signets', need: 4, chance: 0.75, from: ['dreadlord'], xp: 280 },
  { id: 'felcores', kind: 'collect', name: 'Smouldering Fel Cores', item: 'Fel core', items: 'Fel cores', need: 5, chance: 0.7, from: ['infernal'], xp: 260 },
  { id: 'fiendcarapace', kind: 'collect', name: 'Fiend Carapace', item: 'Carapace shard', items: 'Carapace shards', need: 8, chance: 0.6, from: ['cryptfiend'], xp: 260 },
  { id: 'gargoyletalons', kind: 'collect', name: 'Gargoyle Talons', item: 'Gargoyle talon', items: 'Gargoyle talons', need: 8, chance: 0.6, from: ['gargoyle'], xp: 260 },
  { id: 'veils', kind: 'collect', name: 'Shreds of the Veil', item: 'Banshee veil', items: 'Banshee veils', need: 8, chance: 0.55, from: ['banshee'], xp: 260 },
  { id: 'mosscharms', kind: 'collect', name: 'Grave-Moss Charms', item: 'Grave-moss charm', items: 'Grave-moss charms', need: 8, chance: 0.6, from: ['mossflayer', 'mosscannibal'], xp: 260 },
  { id: 'meathooks', kind: 'collect', name: 'Butcher\'s Hooks', item: 'Rusted meat hook', items: 'Rusted meat hooks', need: 6, chance: 0.6, from: ['abomination', 'abomspewer'], xp: 260 },
  { id: 'worgenclaws', kind: 'collect', name: 'Worgen Claws', item: 'Worgen claw', items: 'Worgen claws', need: 8, chance: 0.55, from: ['worgen', 'worgencaster'], xp: 260 },
  { id: 'hippofeathers', kind: 'collect', name: 'Duskplume Feathers', item: 'Duskplume feather', items: 'Duskplume feathers', need: 8, chance: 0.6, from: ['hippogryph'], xp: 260 },
  { id: 'hyenamanes', kind: 'collect', name: 'Bristly Manes', item: 'Bristly mane', items: 'Bristly manes', need: 8, chance: 0.6, from: ['hyena'], xp: 240 },
  { id: 'lionmanes', kind: 'collect', name: 'Sunhide Pelts', item: 'Sunhide pelt', items: 'Sunhide pelts', need: 8, chance: 0.6, from: ['lion', 'lioness'], xp: 260 },
  { id: 'tigerpelts', kind: 'collect', name: 'Striped Pelts', item: 'Striped pelt', items: 'Striped pelts', need: 8, chance: 0.6, from: ['tiger', 'frostsaber'], xp: 260 },
  { id: 'silverpelts', kind: 'collect', name: 'Silvermane Pelts', item: 'Silvermane pelt', items: 'Silvermane pelts', need: 8, chance: 0.5, from: ['silvermane'], xp: 260 },
  { id: 'gryphonquills', kind: 'collect', name: 'Gryphon Quills', item: 'Gryphon quill', items: 'Gryphon quills', need: 6, chance: 0.6, from: ['gryphon'], xp: 260 },
  { id: 'gorillafangs', kind: 'collect', name: 'Gorilla Fangs', item: 'Gorilla fang', items: 'Gorilla fangs', need: 8, chance: 0.6, from: ['gorilla', 'silverback'], xp: 260 },
  { id: 'pantherpelts', kind: 'collect', name: 'Panther Pelts', item: 'Panther pelt', items: 'Panther pelts', need: 8, chance: 0.6, from: ['panther'], xp: 260 },
  { id: 'grizzlypelts', kind: 'collect', name: 'Grizzly Pelts', item: 'Grizzly pelt', items: 'Grizzly pelts', need: 6, chance: 0.6, from: ['bear'], xp: 260 },
  { id: 'grubichor', kind: 'collect', name: 'Grub Ichor', item: 'Vial of grub ichor', items: 'Vials of grub ichor', need: 8, chance: 0.6, from: ['grub', 'grubdevourer'], xp: 260 },
  { id: 'blightpelts', kind: 'collect', name: 'Blighted Pelts', item: 'Blighted pelt', items: 'Blighted pelts', need: 6, chance: 0.6, from: ['plaguebear'], xp: 260 },
  { id: 'plaguefangs', kind: 'collect', name: 'Plaguehound Fangs', item: 'Plaguehound fang', items: 'Plaguehound fangs', need: 8, chance: 0.55, from: ['plaguehound'], xp: 260 },
  { id: 'blighttusks', kind: 'collect', name: 'Rotten Tusks', item: 'Rotten tusk', items: 'Rotten tusks', need: 8, chance: 0.55, from: ['plagueboar'], xp: 260 },
  { id: 'furs', kind: 'collect', name: 'Yeti Furs', item: 'Yeti fur', items: 'Yeti furs', need: 6, chance: 0.6, from: ['yeti'], xp: 260 },
  { id: 'axes', kind: 'collect', name: 'Raider Axes', item: 'Raider axe', items: 'Raider axes', need: 10, chance: 0.55, from: ['raider'], xp: 260 },
  { id: 'tusks', kind: 'collect', name: 'Brass Knuckles', item: 'Brass knuckle', items: 'Brass knuckles', need: 3, chance: 0.6, from: ['hobgoblin'], xp: 260 },
  { id: 'hides', kind: 'collect', name: 'Ogre Hides', item: 'Ogre hide', items: 'Ogre hides', need: 2, chance: 0.8, from: ['ogre', 'ogremage'], xp: 260 },
  { id: 'batwings', kind: 'collect', name: 'Bat Wings', item: 'Bat wing', items: 'Bat wings', need: 10, chance: 0.6, from: ['bat', 'nightwing'], xp: 260 },
  { id: 'chiefBats', kind: 'slay', name: 'Clear the Roost', item: 'Bat slain', items: 'Bats slain', need: 12, chance: 1, from: ['bat', 'nightwing'], xp: 200 },
  { id: 'beads', kind: 'collect', name: 'Orcish War Beads', item: 'War bead', items: 'War beads', need: 8, chance: 0.55, from: ['orc', 'orccaster'], xp: 260 },
  { id: 'antlers', kind: 'collect', name: 'A Fine Rack', item: 'Antler', items: 'Antlers', need: 5, chance: 0.7, from: ['stag'], xp: 260 },
  { id: 'claws', kind: 'collect', name: 'Raptor Claws', item: 'Raptor claw', items: 'Raptor claws', need: 10, chance: 0.55, from: ['raptor'], xp: 260 },
  { id: 'slime', kind: 'collect', name: 'Ooze Samples', item: 'Ooze sample', items: 'Ooze samples', need: 10, chance: 0.6, from: ['ooze', 'tarooze', 'jadeooze'], xp: 260 },
  { id: 'livingstone', kind: 'collect', name: 'Living Stone', item: 'Living stone', items: 'Living stones', need: 6, chance: 0.6, from: ['rockelemental'], xp: 260 },
  { id: 'livingwater', kind: 'collect', name: 'Living Water', item: 'Globe of living water', items: 'Globes of living water', need: 6, chance: 0.6, from: ['waterelemental'], xp: 260 },
  { id: 'windmotes', kind: 'collect', name: 'Motes of Wind', item: 'Mote of wind', items: 'Motes of wind', need: 6, chance: 0.6, from: ['airelemental'], xp: 260 },
  { id: 'stoneshards', kind: 'collect', name: 'Trogg Stones', item: 'Stone shard', items: 'Stone shards', need: 10, chance: 0.55, from: ['trogg', 'troggcaster'], xp: 260 },
  { id: 'candles', kind: 'collect', name: 'Candle Stubs', item: 'Candle stub', items: 'Candle stubs', need: 10, chance: 0.6, from: ['kobold', 'rockcaller'], xp: 260 },
  // Moonwood's (its night elves' Moonsilver Sigils is below).
  { id: 'chiefOwlbeasts', kind: 'slay', name: 'Owlbeast Country', item: 'Owlbeast slain', items: 'Owlbeasts slain', need: 10, chance: 1, from: ['owlbeast'], xp: 200 },
  { id: 'chiefMoonkin', kind: 'slay', name: 'Clear the Roosts', item: 'Moonkin slain', items: 'Moonkin slain', need: 10, chance: 1, from: ['moonkin', 'moonkincaster'], xp: 200 },
  { id: 'chiefDryads', kind: 'slay', name: 'Thorns in the Glade', item: 'Dryad slain', items: 'Dryads slain', need: 12, chance: 1, from: ['dryad', 'dryadthorn'], xp: 200 },
  { id: 'chiefFelhounds', kind: 'slay', name: 'Call Off the Hounds', item: 'Felhound slain', items: 'Felhounds slain', need: 8, chance: 1, from: ['felhound'], xp: 200 },
  { id: 'chiefPact', kind: 'slay', name: 'Break the Ebonpact', item: 'Cultist slain', items: 'Cultists slain', need: 12, chance: 1, from: ['pactwarlock', 'pactenforcer'], xp: 200 },
  { id: 'chiefSatyrs', kind: 'slay', name: 'Drive Out the Shadehorn', item: 'Satyr slain', items: 'Satyrs slain', need: 12, chance: 1, from: ['satyr', 'satyrcaster', 'satyrrogue'], xp: 200 },
  { id: 'chiefFurbolgs', kind: 'slay', name: 'Trouble in the Dens', item: 'Furbolg slain', items: 'Furbolgs slain', need: 12, chance: 1, from: ['furbolg', 'furbolgshaman', 'deadfurbolg'], xp: 200 },
  { id: 'chiefElves', kind: 'slay', name: 'Break the Watch', item: 'Night elf slain', items: 'Night elves slain', need: 12, chance: 1, from: ['nightelf', 'nightelfdruid'], xp: 200 },
  { id: 'bossMoonwood', kind: 'boss', name: 'The Night Warden', item: 'Night Warden', items: 'The Night Warden', need: 1, chance: 1, from: ['nightwarden'], xp: 320, ground: 'moonwood' },
  { id: 'bossHinterlands', kind: 'boss', name: 'The Mossjaw Warlord', item: 'Mossjaw Warlord', items: 'The Mossjaw Warlord', need: 1, chance: 1, from: ['warlord'], xp: 320, ground: 'hinterlands' },
  { id: 'bossFelwood', kind: 'boss', name: 'The Jadefire Lord', item: 'Jadefire Lord', items: 'The Jadefire Lord', need: 1, chance: 1, from: ['jadelord'], xp: 330, ground: 'felwood' },
  { id: 'owlbeasttalons', kind: 'collect', name: 'Owlbeast Talons', item: 'Owlbeast talon', items: 'Owlbeast talons', need: 8, chance: 0.6, from: ['owlbeast'], xp: 260 },
  { id: 'moonkinfeathers', kind: 'collect', name: 'Moonkin Feathers', item: 'Moonkin feather', items: 'Moonkin feathers', need: 8, chance: 0.6, from: ['moonkin', 'moonkincaster'], xp: 260 },
  { id: 'dryadblooms', kind: 'collect', name: 'Moonpetal Blooms', item: 'Moonpetal bloom', items: 'Moonpetal blooms', need: 8, chance: 0.6, from: ['dryad', 'dryadthorn'], xp: 260 },
  { id: 'feltendrils', kind: 'collect', name: 'Fel Tendrils', item: 'Fel tendril', items: 'Fel tendrils', need: 6, chance: 0.6, from: ['felhound'], xp: 260 },
  { id: 'pactsigils', kind: 'collect', name: 'Sigils of the Pact', item: 'Ebon sigil', items: 'Ebon sigils', need: 8, chance: 0.6, from: ['pactwarlock', 'pactenforcer'], xp: 260 },
  { id: 'imphorns', kind: 'collect', name: 'Imp Horns', item: 'Imp horn', items: 'Imp horns', need: 8, chance: 0.6, from: ['imp'], xp: 260 },
  { id: 'satyrhorns', kind: 'collect', name: 'Satyr Horns', item: 'Satyr horn', items: 'Satyr horns', need: 8, chance: 0.6, from: ['satyr', 'satyrcaster', 'satyrrogue'], xp: 260 },
  { id: 'necklaces', kind: 'collect', name: 'Claw Necklaces', item: 'Claw necklace', items: 'Claw necklaces', need: 8, chance: 0.6, from: ['furbolg', 'furbolgshaman', 'deadfurbolg'], xp: 260 },
  { id: 'moonsilver', kind: 'collect', name: 'Moonsilver Sigils', item: 'Moonsilver sigil', items: 'Moonsilver sigils', need: 10, chance: 0.55, from: ['nightelf', 'nightelfdruid'], xp: 260 },
  { id: 'plaguevials', kind: 'collect', name: 'Plague Vials', item: 'Plague vial', items: 'Plague vials', need: 8, chance: 0.55, from: ['gravewarden', 'plaguebrewer', 'deathstalker'], xp: 260 },
  { id: 'grimoire', kind: 'collect', name: 'Forbidden Pages', item: 'Forbidden page', items: 'Forbidden pages', need: 8, chance: 0.6, from: ['necromancer'], xp: 260 },
  { id: 'manes', kind: 'collect', name: 'Gnoll Manes', item: 'Mane tuft', items: 'Mane tufts', need: 10, chance: 0.55, from: ['gnoll', 'gnollmystic', 'gnollbrute'], xp: 260 },
  { id: 'cogs', kind: 'collect', name: 'Glowing Cogs', item: 'Glowing cog', items: 'Glowing cogs', need: 10, chance: 0.55, from: ['gnome', 'sparkwright', 'radguard'], xp: 260 },
  { id: 'quills', kind: 'collect', name: 'Quillback Quills', item: 'Barbed quill', items: 'Barbed quills', need: 10, chance: 0.6, from: ['quilboar', 'earthcaller'], xp: 260 },
  { id: 'caps', kind: 'collect', name: 'Mushnub Caps', item: 'Mushnub cap', items: 'Mushnub caps', need: 10, chance: 0.6, from: ['mushnub', 'mushbrute'], xp: 260 },
  { id: 'trolltusks', kind: 'collect', name: 'Troll Tusks', item: 'Troll tusk', items: 'Troll tusks', need: 10, chance: 0.55, from: ['troll', 'trollaxe', 'trollhexer', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'sandtroll', 'sandtrollhexer', 'icetroll', 'icetrollhexer'], xp: 260 },
  { id: 'murlocfins', kind: 'collect', name: 'Murloc Fins', item: 'Murloc fin', items: 'Murloc fins', need: 8, chance: 0.55, from: ['murloc', 'tideseer'], xp: 260 },
  { id: 'fetishes', kind: 'collect', name: 'Blackmane Fetishes', item: 'Totem fetish', items: 'Totem fetishes', need: 8, chance: 0.6, from: ['tauren', 'taurencaster'], xp: 260 },
  { id: 'livingbark', kind: 'collect', name: 'Living Bark', item: 'Strip of living bark', items: 'Strips of living bark', need: 6, chance: 0.6, from: ['treant', 'treantcaster'], xp: 270 },
  { id: 'sawblades', kind: 'collect', name: 'Bent Sawblades', item: 'Bent sawblade', items: 'Bent sawblades', need: 5, chance: 0.6, from: ['shredder'], xp: 260 },
  { id: 'golemcogs', kind: 'collect', name: 'Rusted Cogs', item: 'Rusted cog', items: 'Rusted cogs', need: 8, chance: 0.6, from: ['harvestgolem', 'harvestwatcher'], xp: 260 },
  { id: 'tufts', kind: 'collect', name: 'Centaur Tail Tufts', item: 'Tail tuft', items: 'Tail tufts', need: 8, chance: 0.6, from: ['centaur', 'centaurcaster', 'centaurbrute'], xp: 260 },
  { id: 'scales', kind: 'collect', name: 'Mirefin Scales', item: 'Mirefin scale', items: 'Mirefin scales', need: 10, chance: 0.55, from: ['mirefin'], xp: 260 },
  { id: 'ectoplasm', kind: 'collect', name: 'Ectoplasm', item: 'Ectoplasm', items: 'Ectoplasm', need: 8, chance: 0.6, from: ['ghost', 'wraith'], xp: 260 },
  { id: 'dragonscales', kind: 'collect', name: 'Dragon Scales', item: 'Dragon scale', items: 'Dragon scales', need: 8, chance: 0.6, from: ['whelp', 'drake', 'drakonid', 'blackwhelp', 'blackdrake', 'blackdrakonid'], xp: 260 },
  { id: 'sigils', kind: 'collect', name: 'Broodguard Sigils', item: 'Brood sigil', items: 'Brood sigils', need: 6, chance: 0.6, from: ['drakonid', 'drakonidcaster', 'blackdrakonid', 'blackflamecaller'], xp: 260 },
  { id: 'ingots', kind: 'collect', name: 'Smouldering Ingots', item: 'Smouldering ingot', items: 'Smouldering ingots', need: 8, chance: 0.6, from: ['ironguard', 'firebinder'], xp: 260 },
  { id: 'cores', kind: 'collect', name: 'Smouldering Cores', item: 'Smouldering core', items: 'Smouldering cores', need: 8, chance: 0.6, from: ['golemling', 'golem'], xp: 260 },
  { id: 'charms', kind: 'collect', name: "Witches' Charms", item: 'Witch charm', items: 'Witch charms', need: 6, chance: 0.6, from: ['witch'], xp: 260 },
  { id: 'horns', kind: 'collect', name: 'Bull Horns', item: 'Bull horn', items: 'Bull horns', need: 4, chance: 0.7, from: ['bull'], xp: 260 },
  { id: 'boartusks', kind: 'collect', name: 'Ridgeback Tusks', item: 'Boar tusk', items: 'Boar tusks', need: 8, chance: 0.55, from: ['boar'], xp: 260 },
  { id: 'beaks', kind: 'collect', name: 'Strider Beaks', item: 'Strider beak', items: 'Strider beaks', need: 8, chance: 0.55, from: ['strider'], xp: 260 },
  { id: 'masks', kind: 'collect', name: 'Tribal Masks', item: 'Tribal mask', items: 'Tribal masks', need: 8, chance: 0.55, from: ['tribal'], xp: 260 },
  { id: 'feathers', kind: 'collect', name: 'Bright Feathers', item: 'Bright feather', items: 'Bright feathers', need: 10, chance: 0.6, from: ['birb'], xp: 260 },
  { id: 'plumes', kind: 'collect', name: 'Harpy Plumes', item: 'Crimson plume', items: 'Crimson plumes', need: 10, chance: 0.55, from: ['harpy', 'harpycaster'], xp: 260 },
  { id: 'sickles', kind: 'collect', name: 'Sickle Claws', item: 'Sickle claw', items: 'Sickle claws', need: 10, chance: 0.55, from: ['velociraptor'], xp: 260 },
  { id: 'plates', kind: 'collect', name: 'Stegosaur Plates', item: 'Back plate', items: 'Back plates', need: 5, chance: 0.7, from: ['stegosaurus'], xp: 260 },
  { id: 'chiefOozes', kind: 'slay', name: 'Scour the Mire', item: 'Ooze slain', items: 'Oozes slain', need: 10, chance: 1, from: ['ooze', 'tarooze', 'jadeooze'], xp: 200 },
  { id: 'chiefTreants', kind: 'slay', name: 'Root and Branch', item: 'Treant felled', items: 'Treants felled', need: 6, chance: 1, from: ['treant', 'treantcaster'], xp: 210 },
  { id: 'chiefShredders', kind: 'slay', name: 'Stop the Logging', item: 'Shredder wrecked', items: 'Shredders wrecked', need: 6, chance: 1, from: ['shredder'], xp: 200 },
  { id: 'chiefGoblins', kind: 'slay', name: 'Thin the Rabble', item: 'Goblin slain', items: 'Goblins slain', need: 15, chance: 1, from: ['goblin', 'goblincaster'], xp: 200 },
  { id: 'chiefWolves', kind: 'slay', name: 'Wolves at the Door', item: 'Wolf slain', items: 'Wolves slain', need: 10, chance: 1, from: ['wolf'], xp: 200 },
  { id: 'chiefDead', kind: 'slay', name: 'Lay Them to Rest', item: 'Skeleton slain', items: 'Skeletons slain', need: 12, chance: 1, from: SKELETONS, xp: 200 },
  { id: 'chiefSpiders', kind: 'slay', name: 'Clear the Webs', item: 'Spider slain', items: 'Spiders slain', need: 10, chance: 1, from: ['spider', 'spiderlurker'], xp: 200 },
  { id: 'chiefHooded', kind: 'slay', name: 'The Hooded Ones', item: 'Serpent slain', items: 'Serpents slain', need: 6, chance: 1, from: ['serpent'], xp: 200 },
  { id: 'chiefSnakes', kind: 'slay', name: 'Cold Blood', item: 'Adder slain', items: 'Adders slain', need: 8, chance: 1, from: ['snake'], xp: 200 },
  { id: 'chiefSerpents', kind: 'slay', name: 'Ground the Serpents', item: 'Wind serpent slain', items: 'Wind serpents slain', need: 10, chance: 1, from: ['windserpent', 'skycoil'], xp: 200 },
  { id: 'chiefLizards', kind: 'slay', name: 'Thunder on the Plains', item: 'Thunder lizard slain', items: 'Thunder lizards slain', need: 8, chance: 1, from: ['thunderlizard'], xp: 200 },
  { id: 'chiefKodos', kind: 'slay', name: 'The Kodo Herds', item: 'Kodo slain', items: 'Kodos slain', need: 8, chance: 1, from: ['kodo'], xp: 200 },
  { id: 'chiefGiants', kind: 'slay', name: 'Felling the Mountain', item: 'Giant slain', items: 'Giants slain', need: 5, chance: 1, from: ['giant'], xp: 220 },
  { id: 'chiefFlayers', kind: 'slay', name: 'Weeding the Wood', item: 'Moss flayer uprooted', items: 'Flayers uprooted', need: 6, chance: 1, from: ['bogbeast'], xp: 220 },
  { id: 'chiefBaskers', kind: 'slay', name: 'Thinning the Herd', item: 'Basker slain', items: 'Baskers slain', need: 8, chance: 1, from: ['sailback'], xp: 210 },
  { id: 'chiefTarbeasts', kind: 'slay', name: 'Out of the Pits', item: 'Tar beast slain', items: 'Tar beasts slain', need: 6, chance: 1, from: ['tarbeast', 'fencreeper'], xp: 220 },
  { id: 'chiefBasilisks', kind: 'slay', name: 'Eyes of Stone', item: 'Basilisk slain', items: 'Basilisks slain', need: 10, chance: 1, from: ['basilisk'], xp: 200 },
  { id: 'chiefCrocs', kind: 'slay', name: 'Jaws of the Mire', item: 'Crocolisk slain', items: 'Crocolisks slain', need: 10, chance: 1, from: ['crocolisk'], xp: 200 },
  { id: 'chiefMakrura', kind: 'slay', name: 'Clacking on the Shore', item: 'Makrura slain', items: 'Makrura slain', need: 10, chance: 1, from: ['makrura', 'makrurabrute'], xp: 200 },
  { id: 'chiefSnapjaws', kind: 'slay', name: 'Shell Game', item: 'Snapjaw slain', items: 'Snapjaws slain', need: 8, chance: 1, from: ['turtle'], xp: 200 },
  { id: 'chiefCrabs', kind: 'slay', name: 'Shell Shock', item: 'Crawler slain', items: 'Crawlers slain', need: 10, chance: 1, from: ['crab'], xp: 200 },
  { id: 'chiefSilithids', kind: 'slay', name: 'Break the Swarm', item: 'Hive insect slain', items: 'Hive insects slain', need: 12, chance: 1, from: ['silithid', 'silithidreaver', 'silithidwasp'], xp: 200 },
  { id: 'chiefScorpids', kind: 'slay', name: 'Sting of the Sands', item: 'Scorpid slain', items: 'Scorpids slain', need: 10, chance: 1, from: ['scorpid'], xp: 200 },
  { id: 'chiefBandits', kind: 'slay', name: 'Sand and Steel', item: 'Bandit slain', items: 'Bandits slain', need: 12, chance: 1, from: ['bandit', 'woodbandit', 'banditmage', 'footpad', 'shadowmage'], xp: 200 },
  { id: 'chiefRaiders', kind: 'slay', name: 'Raiders in the Snow', item: 'Raider slain', items: 'Raiders slain', need: 12, chance: 1, from: ['raider'], xp: 200 },
  // The bosses, each waiting in his lair on his own ground: go there and defeat him.
  { id: 'bossForest', kind: 'boss', name: 'The Chieftain', item: 'Chieftain', items: 'The Chieftain', need: 1, chance: 1, from: ['chieftain'], xp: 320, ground: 'forest' },
  { id: 'bossCave', kind: 'boss', name: 'The Hollow King', item: 'Hollow King', items: 'The Hollow King', need: 1, chance: 1, from: ['sporeking'], xp: 320, ground: 'cave', off: true },
  { id: 'bossCrypt', kind: 'boss', name: 'The Lich', item: 'Lich', items: 'The Lich', need: 1, chance: 1, from: ['lich'], xp: 320, ground: 'crypt', off: true },
  { id: 'bossSwamp', kind: 'boss', name: 'The Bog Tyrant', item: 'Bog Tyrant', items: 'The Bog Tyrant', need: 1, chance: 1, from: ['bogtyrant'], xp: 320, ground: 'swamp', off: true },
  { id: 'bossDesert', kind: 'boss', name: 'The Sand Reaver', item: 'Sand Reaver', items: 'The Sand Reaver', need: 1, chance: 1, from: ['sandreaver'], xp: 320, ground: 'desert', off: true },
  { id: 'bossSnow', kind: 'boss', name: 'The Rime Fiend', item: 'Rime Fiend', items: 'The Rime Fiend', need: 1, chance: 1, from: ['rimefiend'], xp: 320, ground: 'snow', off: true },
  { id: 'chiefOgres', kind: 'slay', name: 'Ogre Hunt', item: 'Ogre slain', items: 'Ogres slain', need: 2, chance: 1, from: ['ogre', 'ogremage'], xp: 200 },
  { id: 'chiefOrcs', kind: 'slay', name: 'The Orcish Threat', item: 'Orc slain', items: 'Orcs slain', need: 10, chance: 1, from: ['orc', 'orccaster'], xp: 200 },
  { id: 'chiefGhosts', kind: 'slay', name: 'Restless Spirits', item: 'Spirit laid to rest', items: 'Spirits laid to rest', need: 10, chance: 1, from: ['ghost', 'wraith'], xp: 200 },
  { id: 'chiefWhelps', kind: 'slay', name: 'Snuff the Brood', item: 'Whelp slain', items: 'Whelps slain', need: 10, chance: 1, from: ['whelp', 'blackwhelp'], xp: 200 },
  { id: 'chiefStriders', kind: 'slay', name: 'Thin the Flock', item: 'Strider slain', items: 'Striders slain', need: 10, chance: 1, from: ['strider'], xp: 200 },
  { id: 'chiefBoars', kind: 'slay', name: 'Root Them Out', item: 'Boar slain', items: 'Boars slain', need: 10, chance: 1, from: ['boar'], xp: 200 },
  { id: 'chiefBulls', kind: 'slay', name: 'Thin the Herd', item: 'Bull slain', items: 'Bulls slain', need: 4, chance: 1, from: ['bull'], xp: 200 },
  { id: 'chiefTribe', kind: 'slay', name: 'Drums in the Jungle', item: 'Tribesman slain', items: 'Tribesmen slain', need: 10, chance: 1, from: ['tribal'], xp: 200 },
  { id: 'chiefRaptors', kind: 'slay', name: 'Clever Girls', item: 'Velociraptor slain', items: 'Velociraptors slain', need: 12, chance: 1, from: ['velociraptor'], xp: 200 },
  { id: 'bossPeaks', kind: 'boss', name: 'The Ember Wyrm', item: 'Ember Wyrm', items: 'The Ember Wyrm', need: 1, chance: 1, from: ['wyrm'], xp: 320, ground: 'peaks' },
  { id: 'bossHaunted', kind: 'boss', name: 'The Hollow Hag', item: 'Hollow Hag', items: 'The Hollow Hag', need: 1, chance: 1, from: ['hag'], xp: 320, ground: 'haunted', off: true },
  { id: 'bossPlains', kind: 'boss', name: 'Old Thunderhoof', item: 'Thunderhoof', items: 'Old Thunderhoof', need: 1, chance: 1, from: ['thunderhoof'], xp: 320, ground: 'barrens', off: true },
  { id: 'bossJungle', kind: 'boss', name: 'The Witch Doctor', item: 'Witch Doctor', items: 'The Witch Doctor', need: 1, chance: 1, from: ['witchdoctor'], xp: 320, ground: 'jungle', off: true },
  { id: 'chiefHobs', kind: 'slay', name: 'Break the Warband', item: 'Goblin Bruiser slain', items: 'Goblin Bruisers slain', need: 6, chance: 1, from: ['hobgoblin'], xp: 200 },
  // The red canyons' (its harpies' Harpy Plumes is above).
  { id: 'chiefHarpies', kind: 'slay', name: 'Clip Their Wings', item: 'Harpy slain', items: 'Harpies slain', need: 12, chance: 1, from: ['harpy', 'harpycaster'], xp: 200 },
  { id: 'bossPlague', kind: 'boss', name: 'The Lich', item: 'Lich', items: 'The Lich', need: 1, chance: 1, from: ['lich'], xp: 320, ground: 'plague' }, // (the crypt's, the Plaguelands' since 2026-12-15)
  { id: 'bossCanyons', kind: 'boss', name: 'The Storm Matriarch', item: 'Storm Matriarch', items: 'The Storm Matriarch', need: 1, chance: 1, from: ['matriarch'], xp: 320, ground: 'canyons' },
  { id: 'bossCrater', kind: 'boss', name: 'The Tyrant King', item: 'Tyrant King', items: 'The Tyrant King', need: 1, chance: 1, from: ['tyrantking'], xp: 320, ground: 'crater' },
  // The pirate cove's.
  { id: 'doubloons', kind: 'collect', name: 'Stolen Doubloons', item: 'Doubloon', items: 'Doubloons', need: 12, chance: 0.5, from: ['corsair', 'finback', 'jawbrute', 'buccaneer', 'magus'], xp: 260 },
  { id: 'pearls', kind: 'collect', name: 'Black Pearls', item: 'Black pearl', items: 'Black pearls', need: 8, chance: 0.5, from: ['naga', 'nagacaster'], xp: 260 },
  { id: 'ink', kind: 'collect', name: 'Ink from the Deep', item: 'Ink sac', items: 'Ink sacs', need: 5, chance: 0.7, from: ['tentacle'], xp: 260 },
  { id: 'chiefDrowned', kind: 'slay', name: 'Back to the Deep', item: 'Drowned laid to rest', items: 'Drowned laid to rest', need: 10, chance: 1, from: ['drowned', 'gunner'], xp: 200 },
  { id: 'bossCove', kind: 'boss', name: 'Captain Redbrine', item: 'Captain Redbrine', items: 'Captain Redbrine', need: 1, chance: 1, from: ['redgale'], xp: 320, ground: 'cove', off: true },
  // Quests for mobs that had none, and slay quests for families with only a collect one (so every zone offers several).
  { id: 'frogleg', kind: 'collect', name: 'Frog Legs', item: 'Frog leg', items: 'Frog legs', need: 10, chance: 0.65, from: ['frog'], xp: 260 },
  { id: 'owlplumes', kind: 'collect', name: 'Gloamfeather Plumes', item: 'Gloamfeather plume', items: 'Gloamfeather plumes', need: 8, chance: 0.6, from: ['owl'], xp: 260 },
  { id: 'chiefOwls', kind: 'slay', name: 'Hush the Night', item: 'Owl slain', items: 'Owls slain', need: 10, chance: 1, from: ['owl'], xp: 200 },
  { id: 'faeriewings', kind: 'collect', name: 'Glimmering Wingscales', item: 'Glimmering wingscale', items: 'Glimmering wingscales', need: 8, chance: 0.6, from: ['faerie'], xp: 260 },
  { id: 'chiefFaeries', kind: 'slay', name: 'Wings in the Canopy', item: 'Faerie dragon slain', items: 'Faerie dragons slain', need: 10, chance: 1, from: ['faerie'], xp: 200 },
  { id: 'pterrorscales', kind: 'collect', name: 'Pterrordax Scales', item: 'Pterrordax scale', items: 'Pterrordax scales', need: 10, chance: 0.55, from: ['pterrordax'], xp: 260 },
  { id: 'chiefPterrordax', kind: 'slay', name: 'Beware the Skies', item: 'Pterrordax slain', items: 'Pterrordaxes slain', need: 12, chance: 1, from: ['pterrordax'], xp: 200 },
  { id: 'carrion', kind: 'collect', name: 'Carrion Feathers', item: 'Carrion feather', items: 'Carrion feathers', need: 10, chance: 0.55, from: ['vulture', 'roc'], xp: 260 },
  { id: 'chiefVultures', kind: 'slay', name: 'Clear the Skies', item: 'Carrion bird slain', items: 'Carrion birds slain', need: 12, chance: 1, from: ['vulture', 'roc'], xp: 200 },
  { id: 'chimaerahorns', kind: 'collect', name: 'Chimaera Horns', item: 'Chimaera horn', items: 'Chimaera horns', need: 8, chance: 0.6, from: ['chimaera'], xp: 260 },
  { id: 'chiefChimaeras', kind: 'slay', name: 'Two Heads, No Mercy', item: 'Chimaera slain', items: 'Chimaeras slain', need: 8, chance: 1, from: ['chimaera'], xp: 200 },
  { id: 'heartwood', kind: 'collect', name: 'Thornhulk Heartwood', item: 'Heartwood', items: 'Heartwood', need: 6, chance: 0.6, from: ['thornhulk'], xp: 260 },
  { id: 'frosttufts', kind: 'collect', name: 'Frost Tufts', item: 'Frost tuft', items: 'Frost tufts', need: 10, chance: 0.65, from: ['snowling'], xp: 260 },
  { id: 'dustpelts', kind: 'collect', name: 'Dusty Pelts', item: 'Canyon wolf pelt', items: 'Canyon wolf pelts', need: 8, chance: 0.5, from: ['canyonwolf'], xp: 260 },
  { id: 'foxbrush', kind: 'collect', name: 'Red Fox Brushes', item: 'Fox brush', items: 'Fox brushes', need: 4, chance: 0.7, from: ['fox'], xp: 260 },
  { id: 'shells', kind: 'collect', name: 'Armabee Shells', item: 'Armabee shell', items: 'Armabee shells', need: 8, chance: 0.6, from: ['armabee'], xp: 260 },
  { id: 'monkroose', kind: 'collect', name: 'Monkroose Tails', item: 'Striped tail', items: 'Striped tails', need: 4, chance: 0.7, from: ['monkroose'], xp: 260 },
  { id: 'dinohides', kind: 'collect', name: 'Thick Hides', item: 'Thick hide', items: 'Thick hides', need: 8, chance: 0.6, from: ['triceratops', 'parasaurolophus', 'apatosaurus', 'stegosaurus', 'trex'], xp: 260 },
  { id: 'fins', kind: 'collect', name: 'Finback Fins', item: 'Finback fin', items: 'Finback fins', need: 10, chance: 0.6, from: ['finback'], xp: 260 },
  { id: 'chiefWorgs', kind: 'slay', name: 'Worg Hunt', item: 'Worg slain', items: 'Worgs slain', need: 8, chance: 1, from: ['worg'], xp: 200 },
  { id: 'chiefVoidwalkers', kind: 'slay', name: 'Banish the Bound', item: 'Voidwalker banished', items: 'Voidwalkers banished', need: 10, chance: 1, from: ['voidwalker'], xp: 200 },
  { id: 'chiefStarfallen', kind: 'slay', name: 'The Restless Highborne', item: 'Apparition laid to rest', items: 'Apparitions laid to rest', need: 10, chance: 1, from: ['apparition'], xp: 200 },
  { id: 'chiefDreadlords', kind: 'slay', name: 'Lords of the Dusk', item: 'Dreadlord slain', items: 'Dreadlords slain', need: 4, chance: 1, from: ['dreadlord'], xp: 220 },
  { id: 'chiefInfernals', kind: 'slay', name: 'Stones from the Sky', item: 'Infernal shattered', items: 'Infernals shattered', need: 6, chance: 1, from: ['infernal'], xp: 200 },
  { id: 'chiefCryptfiends', kind: 'slay', name: 'Cut the Threads', item: 'Crypt fiend slain', items: 'Crypt fiends slain', need: 8, chance: 1, from: ['cryptfiend'], xp: 200 },
  { id: 'chiefGargoyles', kind: 'slay', name: 'Ground the Blightwings', item: 'Gargoyle shattered', items: 'Gargoyles shattered', need: 10, chance: 1, from: ['gargoyle'], xp: 200 },
  { id: 'chiefBanshees', kind: 'slay', name: 'Hush the Wailing', item: 'Banshee laid to rest', items: 'Banshees laid to rest', need: 10, chance: 1, from: ['banshee'], xp: 200 },
  { id: 'chiefMossrot', kind: 'slay', name: 'Lay Them Down', item: 'Mossrot slain', items: 'Mossrots slain', need: 10, chance: 1, from: ['mossflayer', 'mosscannibal'], xp: 200 },
  { id: 'chiefAboms', kind: 'slay', name: 'Unstitched', item: 'Abomination slain', items: 'Abominations slain', need: 6, chance: 1, from: ['abomination', 'abomspewer'], xp: 200 },
  { id: 'chiefWorgen', kind: 'slay', name: 'The Grimhowl Pack', item: 'Worgen slain', items: 'Worgen slain', need: 10, chance: 1, from: ['worgen', 'worgencaster'], xp: 200 },
  { id: 'chiefHippogryphs', kind: 'slay', name: 'Wings over the Treetops', item: 'Hippogryph slain', items: 'Hippogryphs slain', need: 10, chance: 1, from: ['hippogryph'], xp: 200 },
  { id: 'chiefHyenas', kind: 'slay', name: 'The Laughing Pack', item: 'Hyena slain', items: 'Hyenas slain', need: 12, chance: 1, from: ['hyena'], xp: 200 },
  { id: 'chiefLions', kind: 'slay', name: 'Thin the Pride', item: 'Lion slain', items: 'Lions slain', need: 10, chance: 1, from: ['lion', 'lioness'], xp: 200 },
  { id: 'chiefTigers', kind: 'slay', name: 'Tiger Hunt', item: 'Tiger slain', items: 'Tigers slain', need: 10, chance: 1, from: ['tiger', 'frostsaber'], xp: 200 },
  { id: 'chiefSilvermanes', kind: 'slay', name: 'Howls in the Hills', item: 'Silvermane slain', items: 'Silvermanes slain', need: 10, chance: 1, from: ['silvermane'], xp: 200 },
  { id: 'chiefGryphons', kind: 'slay', name: 'Clipped Wings', item: 'Gryphon slain', items: 'Gryphons slain', need: 8, chance: 1, from: ['gryphon'], xp: 200 },
  { id: 'chiefGorillas', kind: 'slay', name: 'Gorilla Hunt', item: 'Gorilla slain', items: 'Gorillas slain', need: 10, chance: 1, from: ['gorilla', 'silverback'], xp: 200 },
  { id: 'chiefPanthers', kind: 'slay', name: 'Panther Hunt', item: 'Panther slain', items: 'Panthers slain', need: 10, chance: 1, from: ['panther'], xp: 200 },
  { id: 'chiefBears', kind: 'slay', name: 'Bear Country', item: 'Bear slain', items: 'Bears slain', need: 8, chance: 1, from: ['bear'], xp: 200 },
  { id: 'chiefGrubs', kind: 'slay', name: 'Crush the Brood', item: 'Charnel grub slain', items: 'Charnel grubs slain', need: 10, chance: 1, from: ['grub', 'grubdevourer'], xp: 200 },
  { id: 'chiefBlight', kind: 'slay', name: 'Cull the Blighted', item: 'Blighted beast slain', items: 'Blighted beasts slain', need: 10, chance: 1, from: ['plaguebear', 'plagueboar', 'plaguehound'], xp: 200 },
  { id: 'chiefYetis', kind: 'slay', name: 'Yeti Hunt', item: 'Yeti slain', items: 'Yetis slain', need: 6, chance: 1, from: ['yeti'], xp: 200 },
  { id: 'chiefGnomes', kind: 'slay', name: 'Gnomes Gone Bad', item: 'Gnome slain', items: 'Gnomes slain', need: 12, chance: 1, from: ['gnome', 'sparkwright', 'radguard'], xp: 200 },
  { id: 'chiefCorsairs', kind: 'slay', name: 'Repel Boarders', item: 'Pirate slain', items: 'Pirates slain', need: 15, chance: 1, from: ['corsair', 'finback', 'jawbrute', 'buccaneer', 'magus'], xp: 200 },
  { id: 'chiefNaga', kind: 'slay', name: 'Turn the Tide', item: 'Naga slain', items: 'Naga slain', need: 10, chance: 1, from: ['naga', 'nagacaster'], xp: 200 },
  { id: 'chiefCrusade', kind: 'slay', name: 'Zeal Unchecked', item: 'Crusader slain', items: 'Crusaders slain', need: 12, chance: 1, from: ['crusader', 'inquisitor'], xp: 200 },
  { id: 'chiefTrolls', kind: 'slay', name: 'Troll Trouble', item: 'Troll slain', items: 'Trolls slain', need: 12, chance: 1, from: ['troll', 'trollaxe', 'trollhexer', 'foresttroll', 'foresttrollaxe', 'foresttrollhexer', 'sandtroll', 'sandtrollhexer', 'icetroll', 'icetrollhexer'], xp: 200 },
  { id: 'chiefRaptorPacks', kind: 'slay', name: 'Raptor Hunt', item: 'Raptor slain', items: 'Raptors slain', need: 12, chance: 1, from: ['raptor'], xp: 200 },
  { id: 'chiefDwarves', kind: 'slay', name: 'Douse the Forges', item: 'Dwarf slain', items: 'Dwarves slain', need: 10, chance: 1, from: ['ironguard', 'firebinder'], xp: 200 },
  { id: 'chiefGolems', kind: 'slay', name: 'Cinders to Ash', item: 'Elemental slain', items: 'Elementals slain', need: 10, chance: 1, from: ['golemling', 'golem'], xp: 200 },
  { id: 'chiefQuill', kind: 'slay', name: 'Bristles and Tusks', item: 'Quillback slain', items: 'Quillbacks slain', need: 12, chance: 1, from: ['quilboar', 'earthcaller'], xp: 200 },
  { id: 'chiefTauren', kind: 'slay', name: 'The Blackmane Feud', item: 'Blackmane slain', items: 'Blackmane slain', need: 10, chance: 1, from: ['tauren', 'taurencaster'], xp: 200 },
  { id: 'chiefZombies', kind: 'slay', name: 'Feed the Pyre', item: 'Corpse burned', items: 'Corpses burned', need: 12, chance: 1, from: ['zombie', 'ghoul'], xp: 200 },
  { id: 'chiefMurlocs', kind: 'slay', name: 'Muddy Waters', item: 'Murloc slain', items: 'Murlocs slain', need: 12, chance: 1, from: ['murloc', 'tideseer'], xp: 200 },
  { id: 'chiefDeathless', kind: 'slay', name: 'The Deathless Watch', item: 'Deathless slain', items: 'Deathless slain', need: 10, chance: 1, from: ['gravewarden', 'plaguebrewer', 'deathstalker'], xp: 200 },
  { id: 'chiefCentaurs', kind: 'slay', name: 'Hooves of War', item: 'Centaur slain', items: 'Centaurs slain', need: 8, chance: 1, from: ['centaur', 'centaurcaster', 'centaurbrute'], xp: 200 },
  { id: 'chiefCragfists', kind: 'slay', name: 'Breaking the Stone', item: 'Elemental slain', items: 'Elementals slain', need: 8, chance: 1, from: ['rockelemental'], xp: 200 },
  { id: 'chiefBrinecrests', kind: 'slay', name: 'Break the Waves', item: 'Elemental slain', items: 'Elementals slain', need: 8, chance: 1, from: ['waterelemental'], xp: 200 },
  { id: 'chiefSandgales', kind: 'slay', name: 'Still the Storm', item: 'Elemental slain', items: 'Elementals slain', need: 8, chance: 1, from: ['airelemental'], xp: 200 },
  { id: 'chiefTroggs', kind: 'slay', name: 'Back into the Deep', item: 'Trogg slain', items: 'Troggs slain', need: 10, chance: 1, from: ['trogg', 'troggcaster'], xp: 200 },
  { id: 'chiefKobolds', kind: 'slay', name: 'Snuff the Candles', item: 'Kobold slain', items: 'Kobolds slain', need: 12, chance: 1, from: ['kobold', 'rockcaller'], xp: 200 },
  { id: 'chiefGnolls', kind: 'slay', name: 'Gnolls in the Wood', item: 'Gnoll slain', items: 'Gnolls slain', need: 12, chance: 1, from: ['gnoll', 'gnollmystic', 'gnollbrute'], xp: 200 },
  // The crypt's and Moonwood's, thin after each kind kept to one zone.
  { id: 'bowstrings', kind: 'collect', name: 'Cut Their Strings', item: 'Gut bowstring', items: 'Gut bowstrings', need: 8, chance: 0.6, from: ['archer'], xp: 260 },
  { id: 'chiefSkelmages', kind: 'slay', name: 'Silence the Bonecallers', item: 'Mage slain', items: 'Mages slain', need: 8, chance: 1, from: ['skelmage'], xp: 200 },
  { id: 'chiefGhouls', kind: 'slay', name: 'Gnawing Hunger', item: 'Ghoul slain', items: 'Ghouls slain', need: 12, chance: 1, from: ['ghoul'], xp: 200 },
  { id: 'seeds', kind: 'collect', name: 'Moonbloom Seeds', item: 'Moonbloom seed', items: 'Moonbloom seeds', need: 8, chance: 0.6, from: ['nightelfdruid'], xp: 260 },
  { id: 'chiefSentinels', kind: 'slay', name: 'Shadows of the Sentinels', item: 'Sentinel slain', items: 'Sentinels slain', need: 12, chance: 1, from: ['nightelf'], xp: 200 },
  { id: 'chiefStags', kind: 'slay', name: 'The Moonlit Hunt', item: 'Stag slain', items: 'Stags slain', need: 6, chance: 1, from: ['stag'], xp: 200 },
  // Objects in the world and deliveries (Steve, 2026-12-17), as WoW's own kinds (Steve: "Review real wow quest types
  // and objectives and use those rather than making up your own"): things to pick up by their camps or about the open
  // country (Milly's Harvest, Cactus Apple Surprise, Fungal Spores), the quest's item used on one thing of theirs, which
  // brings the camp down on you (Scarlet Diversions: burn the command tent), a landmark to scout (Explore: The Northern
  // Pylon), and errands to someone out at a landmark (Deliver / Find and speak: a giver's second step, the one it's
  // carried to having quests of their own). The made-up ones (snares, proclamations, graves, cauldrons, charges) are off.
  // Wanted (Steve 2026-12-18): a named outlaw and his guard, always at the same landmark (WANTED), his head the proof.
  { id: 'wantedEdric', kind: 'wanted', name: 'Wanted: Edric Vane', item: 'Edric\'s Head', items: 'Edric\'s Head', need: 1, chance: 1, from: [], xp: 300, zones: ['plains'],
    outlaw: { name: 'Edric Vane', type: 'woodbandit', guard: 'woodbandit', mark: 'windmill', torch: true } },
  { id: 'wantedSilas', kind: 'wanted', name: 'Wanted: Silas Dunmore', item: 'Silas\'s Signet', items: 'Silas\'s Signet', need: 1, chance: 1, from: [], xp: 300, zones: ['desert'],
    outlaw: { name: 'Silas Dunmore', type: 'bandit', guard: 'bandit', mark: 'ruins', torch: true } },
  { id: 'stolencrates', kind: 'gather', name: 'Recovered Goods', item: 'Stolen crate', items: 'Stolen crates', need: 6, chance: 1, from: RAIDERS, xp: 260, thing: 'mk_crate', lie: 'camps' },
  // (Stolen goods all lie in crates, so they're easy to find (Steve 2026-12-18); the ore was a lump lost among the rocks.)
  { id: 'stolenore', kind: 'gather', name: 'Ore Gone Missing', item: 'Crate of stolen ore', items: 'Crates of stolen ore', need: 6, chance: 1, from: DIGGERS, xp: 260, thing: 'mk_crate', lie: 'camps' },
  { id: 'meadowbloom', kind: 'gather', name: 'Meadowbloom', item: 'Meadowbloom', items: 'Meadowblooms', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_flower_2', lie: 'open', zones: ['plains', 'forest', 'hinterlands'] },
  { id: 'mirecaps', kind: 'gather', name: 'Mirecaps', item: 'Mirecap', items: 'Mirecaps', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_mush_1', lie: 'open', zones: ['swamp', 'crater', 'jungle'] },
  { id: 'gravemoss', kind: 'gather', name: 'Gravemoss', item: 'Tuft of gravemoss', items: 'Tufts of gravemoss', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_mush_3', lie: 'open', zones: ['haunted', 'plague', 'felwood'] },
  { id: 'sunthistle', kind: 'gather', name: 'Sunthistle', item: 'Sunthistle', items: 'Sunthistles', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_flower_4', lie: 'open', zones: ['desert', 'barrens', 'canyons'] },
  { id: 'frostbloom', kind: 'gather', name: 'Frostbloom', item: 'Frostbloom', items: 'Frostblooms', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_flower_3', lie: 'open', zones: ['snow', 'peaks'] },
  { id: 'starlilies', kind: 'gather', name: 'Starlit Lilies', item: 'Starlit lily', items: 'Starlit lilies', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_flower_1', lie: 'open', zones: ['moonwood'] },
  { id: 'bloodvine', kind: 'gather', name: 'Bloodvine', item: 'Coil of bloodvine', items: 'Coils of bloodvine', need: 8, chance: 1, from: [], xp: 240, thing: 'sw_vine', lie: 'open', zones: ['jungle', 'cove'] },
  { id: 'driftcargo', kind: 'gather', name: 'Washed Ashore', item: 'Barrel of cargo', items: 'Barrels of cargo', need: 6, chance: 1, from: [], xp: 240, thing: 'pk_barrel', lie: 'open', zones: ['cove'] },
  { id: 'torchtents', kind: 'use', name: 'Up in Smoke', item: 'Command tent', items: 'Command tent burned', need: 1, chance: 1, from: WARBANDS, xp: 260, thing: 'tent', lie: 'camps', ask: 'Burn their command tent', tool: 'Flask of lamp oil', fx: 'fire' },
  { id: 'holywater', off: true, kind: 'use', name: 'Rest for the Restless', item: 'Open grave', items: 'Graves consecrated', need: 5, chance: 1, from: RESTLESS, xp: 260, thing: 'hw_dirt_grave', lie: 'camps', ask: 'Consecrate {n} open graves', tool: 'Flask of holy water', fx: 'holy' },
  { id: 'felcauldrons', off: true, kind: 'use', name: 'Purge the Taint', item: 'Fel cauldron', items: 'Cauldrons cleansed', need: 4, chance: 1, from: FEL, xp: 260, thing: 'mk_cauldron', lie: 'camps', ask: 'Cleanse {n} fel cauldrons', tool: 'Purifying salts', fx: 'holy' },
  { id: 'charges', off: true, kind: 'use', name: 'Bring Down the Tunnels', item: 'Tunnel mouth', items: 'Charges set', need: 4, chance: 1, from: DIGGERS, xp: 260, thing: 'rb_stone_l', lie: 'camps', ask: 'Set {n} blasting charges by their diggings', tool: 'Blasting charge', fx: 'fire' },
  { id: 'proclamations', off: true, kind: 'use', name: 'Tear Them Down', item: 'Proclamation', items: 'Proclamations torn down', need: 5, chance: 1, from: ZEALOTS, xp: 240, thing: 'poster', lie: 'camps', ask: 'Tear down {n} proclamations', fx: 'tear' },
  { id: 'snares', off: true, kind: 'use', name: 'Set the Snares', item: 'Game trail', items: 'Snares set', need: 4, chance: 1, from: PROWLERS, xp: 240, thing: 'mk_chain', lie: 'camps', ask: 'Set {n} snares by their dens', tool: "Trapper's snare", fx: 'plant' },
  { id: 'waymarkers', kind: 'explore', name: 'Scouting Ahead', item: 'Landmark', items: 'Landmark scouted', need: 1, chance: 1, from: [], xp: 200, lie: 'marks' },
  // (The city gate warden's, a new character's third, after their trainer: back to Lionsford, the letter delivered
  // walking in through its walls (the breadcrumb's way: State.crumb). Never offered by a zone: `off`.)
  // (A new character's second: Lionsford's Marshal sends them to their class trainer in the city, handed in by tapping
  // the trainer's building there. Never offered by a zone: `off`.)
  { id: 'trainer', kind: 'deliver', name: 'Report to Your Trainer', item: 'Letter of introduction', items: 'Letter of introduction', need: 1, chance: 1, from: [], xp: 150, off: true },
  { id: 'letter', kind: 'deliver', name: 'A Letter for Lionsford', item: 'Sealed letter', items: 'Sealed letter', need: 1, chance: 1, from: [], xp: 0, off: true },
  { id: 'dispatch', kind: 'deliver', name: 'Urgent Dispatch', item: 'Sealed dispatch', items: 'Sealed dispatch', need: 1, chance: 1, from: [], xp: 150 },
  { id: 'provisions', kind: 'deliver', name: 'Provisions for the Watch', item: 'Sack of provisions', items: 'Sack of provisions', need: 1, chance: 1, from: [], xp: 150 },
  { id: 'poultice', kind: 'deliver', name: "A Healer's Errand", item: 'Herbal poultice', items: 'Herbal poultice', need: 1, chance: 1, from: [], xp: 150 },
  { id: 'letters', kind: 'deliver', name: 'Word from Home', item: 'Bundle of letters', items: 'Bundle of letters', need: 1, chance: 1, from: [], xp: 150 },
];
/** How many of a quest's mobs a map needs before it can be given (× need / chance; under 1 as cleared camps come
 *  back). (The arrow at the screen edge always points to the nearest of them.) */

const f = (s: State, k: Effect) => s.fx[k] ?? 0;
const clamp01 = (most: number, x: number) => Math.max(0, Math.min(most, x)); // (a chance: never below nothing)
// The level's attributes, cached per level (mods() runs often).
const lvCache = new Map<string, Effects>();
const lv = (s: State, k: Effect) => { const key = `${s.cls ?? 'knight'}${s.level}`; let e = lvCache.get(key); if (!e) lvCache.set(key, e = levelFx(s.level, s.cls ?? 'knight')); return e[k] ?? 0; };

/** Your level's power: together with the Strength each level gives (+3% damage a level), damage grows ×1.5 every six
 *  levels, the same as enemies' health from one run level to the next. So at the level meant for a run level a fight
 *  takes the same number of hits whichever run it is, and going back down a run or two makes mobs fall in one or two. */
export const levelPower = (level: number, cls: ClassId = 'knight') => Math.pow(RUN.hp, (pace(level) - 1) / 6) / (1 + (CLASS_STAT_FX[cls][PRIMARY[cls]].damage ?? 0) * CLASS_BASE_STATS[cls][PRIMARY[cls]].per * (pace(level) - 1));

/** Every effect, in one place. */
export const mods = (s: State) => {
  const style: Style = s.style ?? 'shield', kit = s.kit?.styles?.[style], weapon = kit?.weapon ?? 'sword', wt = WEAPON_TYPES[weapon];
  const speed = (1 + f(s, 'haste')), auto = AUTO[style];
  return {
    style, weapon, off: kit?.off,
    /** Everything you deal is multiplied by `out` (gear and level, the weapon's damage against your level's);
     *  everything you take by `taken`. */
    out: (1 + f(s, 'damage') + lv(s, 'damage')) * levelPower(s.level, s.cls ?? 'knight') * weaponFactor(kit?.rating ?? OWN_RATING, s.level)
      * ((s.player?.rage ?? 0) >= (RAGE.max + f(s, 'rageMax')) / 2 ? 1 + f(s, 'rageDamage') : 1) * STYLE_RISK[style].dealt,
    taken: STYLE_RISK[style].taken,
    speed,
    /** Auto attack: seconds between main-hand (and off-hand) swings, their damage, reach, and the weapon's extras. */
    swingTime: auto.speed * wt.speed / speed, swingDamage: auto.damage * wt.speed,
    offTime: auto.off ? auto.speed * WEAPON_TYPES[kit?.off ?? 'sword'].speed / speed : 0, offDamage: (auto.off ?? 0) * WEAPON_TYPES[kit?.off ?? 'sword'].speed,
    reach: SWING.reach + wt.reach, splash: SWING.splash[style] + wt.splash, swingCrit: wt.crit, swingStagger: wt.stagger,
    /** An ability's damage unit: a normal swing, by style (two-handed abilities hit harder, dual wield's less). */
    unit: NORMAL_SWING * ABILITY_SCALE[style],
    cost: (id: AbilityId) => Math.max(0, ABILITIES[id].rage - (ABILITIES[id].rage > 0 ? f(s, 'rageCost') : 0)),
    /** The share of an ability's damage its rank lets through (`id`: the Warrior's or Hunter's move it runs as). As WoW's,
     *  the rank carries the growth, not your level (Steve 2026-12-18: a rank you haven't trained should clearly fall
     *  behind): each rank hits as everything does halfway to the next (RANK.every ÷ 2 levels on), whatever your level,
     *  so a new rank is a step up (about a third) and one left untrained falls further behind every level. */
    rank: (id: AbilityId) => {
      if (!s.ranks) return 1; // (none given: every rank, as before ranks)
      const own = ownMove(s.cls ?? 'knight', id), levels = rankLevels(own);
      if (levels.length < 2) return 1;
      return rankPower(own, s.ranks[own] ?? 1) / Math.pow(RUN.hp, (pace(s.level) - 1) / 6);
    },
    /** The rank held of a move (`id`: the Warrior's or Hunter's it runs as); 1 when no ranks are given. */
    rankN: (id: AbilityId) => rankHeld(s, id),
    /** What the ranks add besides damage (RANK.extra): Charge's stun and the rage it gives, Thunder Clap's slow,
     *  Concussive Shot's slow and the Focus it gives. */
    chargeStun: CHARGE.stun + RANK.extra.stun * (rankHeld(s, 'charge') - 1),
    chargeGain: -ABILITIES.charge.rage + RANK.extra.gain * (rankHeld(s, 'charge') - 1),
    clapSlow: ABILITIES.thunderclap.slow + RANK.extra.slow * (rankHeld(s, 'thunderclap') - 1),
    concDaze: ABILITIES.concussive.daze + RANK.extra.daze * (rankHeld(s, 'concussive') - 1),
    concGain: -ABILITIES.concussive.rage + RANK.extra.gain * (rankHeld(s, 'concussive') - 1),
    /** Whether a move is learned (the Mage's spells also answer for the Archer twins they work as: sim.ts runs them as those). */
    knows: (id: AbilityId) => ([...CLASS_ABILITIES[s.cls ?? 'knight'], ...PASSIVES[s.cls ?? 'knight']] as AbilityId[]).some(x => (x === id || TWIN[x] === id) && s.level >= ABILITIES[x].level && (ABILITIES[x].level <= 1 || !s.trained || !CLASS_ABILITIES[s.cls ?? 'knight'].includes(x as never) || s.trained.includes(x))), // (an ability past level 1 once it's trained: MONEY.train; passives come by themselves) // (at the class's own move's level: the Rogue's Eviscerate early, Garrote late)
    /** The Archer's Auto Shot (the Mage's Shoot): seconds between shots, each arrow's damage (before `out`; × the ranged
     *  weapon's rating against the melee weapon's, as `out` carries the melee one's), and range. */
    archer: isRanged(s.cls),
    shotTime: RANGED.speed * WEAPON_TYPES[s.kit?.ranged?.weapon ?? 'bow'].speed / speed,
    shotDamage: RANGED.damage * WEAPON_TYPES[s.kit?.ranged?.weapon ?? 'bow'].speed * weaponFactor(s.kit?.ranged?.rating ?? OWN_RATING, s.level) / weaponFactor(kit?.rating ?? OWN_RATING, s.level),
    shotCrit: WEAPON_TYPES[s.kit?.ranged?.weapon ?? 'bow'].crit,
    /** An Archer's shot ability's damage unit: a normal swing, by her ranged weapon (against the melee one in `out`). */
    shotUnit: NORMAL_SWING * weaponFactor(s.kit?.ranged?.rating ?? OWN_RATING, s.level) / weaponFactor(kit?.rating ?? OWN_RATING, s.level),
    mountAfter: MOUNT.after, // seconds of running before you mount
    mountSpeed: 1 + MOUNT.speed, // × move speed on the horse
    move: 1 + f(s, 'move'),
    concCd: ABILITIES.concussive.cooldown * (1 - Math.min(0.6, f(s, 'concCd'))), concDamage: ABILITIES.concussive.damage * (1 + f(s, 'concDamage')),
    multiTargets: ABILITIES.multishot.targets + f(s, 'multishot'),
    rapidfire: ABILITIES.rapidfire.damage * (1 + f(s, 'rapidfire')), barrage: f(s, 'barrage') > 0,
    trapStun: f(s, 'trapStun'), trapHeal: f(s, 'trapHeal'),
    maxHp: Math.round(PLAYER.hp + f(s, 'hp') + lv(s, 'hp')),
    crit: f(s, 'crit') + lv(s, 'crit'), critMult: 2 + f(s, 'critDamage'),
    leech: f(s, 'leech'),
    cleaveTargets: ABILITIES.cleave.targets + f(s, 'cleave'),
    riding: s.level >= MOUNT_LEVEL && s.rides !== false, // (bought from the trainer: MONEY.riding)
    chargeCd: CHARGE.cooldown * (1 - Math.min(0.6, f(s, 'chargeCd'))), chargeDamage: CHARGE.damage * (1 + f(s, 'chargeDamage')),
    shock: f(s, 'shock') ? { radius: 3.5, stun: f(s, 'shock') } : null,
    /** Your hit table against an enemy's blow: dodge (Agility), parry (style and Strength), block (a shield). */
    dodge: clamp01(DEFENCE.max, DEFENCE.dodge + f(s, 'dodge') + lv(s, 'dodge')),
    parry: isRanged(s.cls) ? 0 : clamp01(DEFENCE.max, DEFENCE.parry[style] + f(s, 'parry') + lv(s, 'parry')), // (the Archer: no blade to parry with)
    blockChance: style === 'shield' ? clamp01(DEFENCE.blockMax, (kit?.block ?? DEFENCE.block) + f(s, 'block')) : 0,
    blockReduce: DEFENCE.blockReduce,
    overpower: ABILITIES.overpower.damage * (1 + f(s, 'overpower')),
    /** Gear's armour (against an attacker's level). */
    armour: f(s, 'armour'),
    sweep: f(s, 'sweep') > 0,
    thorns: f(s, 'thorns'),
    rageGain: 1 + f(s, 'rageGain'),
    rageMax: RAGE.max + f(s, 'rageMax'), // how much rage you can hold
    rageHeal: f(s, 'rageHeal'), rampage: f(s, 'rampage') > 0,
    regenAfter: Math.max(1.5, PLAYER.regenAfter - 2.4 * (f(s, 'regen') + lv(s, 'regen'))), regen: PLAYER.regen * (1 + f(s, 'regen') + lv(s, 'regen')),
  };
};

/** A weapon's damage against what your level expects: a weapon of your level ×1, older ones less, newer more (by the
 *  square root, between ×0.6 and ×1.3). */
export const weaponFactor = (rating: number, level: number) => Math.max(0.6, Math.min(1.3, Math.sqrt(rating / ratingFor(level))));
/** What's left of a hit from a mob of `mobLevel` after armour. */
export const defence = (s: State, mobLevel: number) => {
  const m = mods(s);
  return 1 - m.armour / (m.armour + DEFENCE.armourK * levelScale(mobLevel));
};

/** An ability rank's own figure, as WoW's tooltips give it (Steve 2026-12-18: "just show what WoW shows"): fixed by the
 *  rank alone, not your gear, talents or level ("Heroic Strike: +44 damage"), what the move itself adds before a mob
 *  of your level and crits (Heroic Strike's, Cleave's and Arcane Shot's: their bonus on top of the swing or shot).
 *  `rank`: the one held if not given. `each`: every enemy it reaches takes this; `over`: a bleed or poison, this much
 *  in all over that many seconds. Null for what deals no damage (the traps). */
export const abilityFigure = (s: State, id: AbilityId, rank?: number): { amount: number; each?: true; over?: number } | null => {
  const base: AbilityId = TWIN[id] ?? id, own = ownMove(s.cls ?? 'knight', base);
  // As a level-1 character with nothing on: the rank's own share (mods().rank) is then all that's left.
  const bare: State = { ...s, level: 1, fx: {}, kit: { cls: s.cls, armour: {}, styles: {} }, style: 'shield', ranks: { ...s.ranks, [own]: rank ?? rankHeld(s, base) } };
  const m = mods(bare), r = m.rank(base), A = ABILITIES;
  const hit = (x: number) => Math.max(1, Math.round(x * m.out));
  const dot = (per: number, d: { ticks: number; every: number }) => ({ amount: hit(per) * d.ticks, over: d.ticks * d.every });
  switch (base) {
    case 'charge': return { amount: hit(m.chargeDamage * r), each: true };
    case 'heroic': return { amount: hit(m.unit * A.heroic.bonus * r) };
    case 'cleave': return { amount: hit(m.unit * A.cleave.bonus * r), each: true };
    case 'rend': return dot(m.unit * A.rend.damage * r, A.rend);
    case 'overpower': return { amount: hit(m.unit * m.overpower * r) };
    case 'thunderclap': return { amount: hit(m.unit * A.thunderclap.damage * r), each: true };
    case 'execute': return { amount: hit(m.unit * A.execute.damage * r) };
    case 'arcane': return { amount: hit(m.shotUnit * A.arcane.bonus * r) };
    case 'multishot': return { amount: hit(m.shotDamage * A.multishot.share * r), each: true };
    case 'sting': return dot(m.shotUnit * A.sting.damage * r, A.sting);
    case 'concussive': return { amount: hit(m.shotUnit * m.concDamage * r) };
    case 'rapidfire': return { amount: hit(m.shotUnit * m.rapidfire * r) };
    case 'killshot': return { amount: hit(m.shotUnit * A.killshot.damage * r) };
    default: return null;
  }
};

/** The rank of a move held (`id`: the Warrior's or Hunter's it runs as, or the class's own): 1 with no ranks given. */
export const rankHeld = (s: State, id: AbilityId) => {
  if (!s.ranks) return 1;
  const own = ownMove(s.cls ?? 'knight', id), n = rankLevels(own).length;
  return Math.min(n, Math.max(1, s.ranks[own] ?? 1));
};
/** The state as it would be with rank `rank` of `id` (the class's own move), for showing what a rank would do. */
export const withRank = (s: State, id: AbilityId, rank?: number): State => rank === undefined || !s.ranks ? s : { ...s, ranks: { ...s.ranks, [ownMove(s.cls ?? 'knight', TWIN[id] ?? id)]: rank } };
