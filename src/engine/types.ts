export type DungeonKindName = 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle';
import type { ZoneKind } from './world';
import type { QuestId } from './talents';
import type { MarkKind } from './landmarks';
import type { AbilityId, RageAbility } from './tuning';
import type { ClassId, Item, ItemKind, Kit, Style } from './loot';
import type { Effects, Talents } from './talents';
import type { EnemyType, Ground, PetFamily } from './tuning';

export interface Vec { x: number; z: number }

export type PlayerAction =
  | { kind: 'none' }
  | { kind: 'swing'; hand: 'main' | 'off'; t: number; target: number | null; hit: boolean; with: 'auto' | 'heroic' | 'cleave'; n: number } // n: which of the style's swings (for the animation)
  | { kind: 'charge'; t: number; target: number | null; dir: Vec; hit: boolean }
  | { kind: 'recover'; t: number; dur: number }
  | { kind: 'ability'; id: 'rend' | 'sunder' | 'overpower' | 'execute'; t: number; target: number | null; hit: boolean }
  | { kind: 'clap'; t: number; hit: boolean };

/** Anything flying: archers' bolts, skeleton mages' fireballs, and shots parried back. */
export interface Shot {
  id: number; kind: 'spear' | 'bolt' | 'fireball' | 'waterbolt' | 'rock' | 'lightning' | 'axe' | 'hex' | 'shadow' | 'moonfire' | 'arrow' | 'spell' | 'hammer'; // (arrow: the Archer's; spell: the casters' bolts, the same rules; hammer: the Paladin's Hammer of Justice)
  through?: boolean; // (Piercing Shots: an Auto Shot arrow that's hit one enemy, going on into another)
  ability?: 'arcane' | 'concussive' | 'multishot' | 'sting' | 'mark' | 'rapidfire' | 'killshot' | 'charge'; // an Archer's ability's arrow (else Auto Shot); charge: Hammer of Justice
  target?: number; // (Multi-Shot's: the enemy it's for, so it passes others by)
  mine: boolean; // the player's (or reflected by the player)
  owner: number; // who fired it (an enemy id, or 0 for the player)
  pos: Vec; vel: Vec; damage: number; life: number;
  pierce: number; hit: number[]; // enemies it has already hit
}

export interface Player {
  pos: Vec; vel: Vec; facing: number; hp: number; maxHp: number;
  calm: number; // seconds since last hurt (health comes back after a while)
  action: PlayerAction;
  /** Auto attack: on, at whom, and each hand's swing timer (seconds to the next swing; it waits at 0 until the target is
   *  in reach). `next`: Heroic Strike or Cleave queued on the next main-hand swing. */
  auto: boolean; target: number | null; swingT: number; offT: number; swings: number; next: 'heroic' | 'cleave' | 'arcane' | 'multishot' | null; // (the Archer's on her next Auto Shot)
  shotT: number; // the Archer: seconds to the next Auto Shot
  rapidT: number; // > 0: Rapid Fire ready (she crit); it keeps until used or nothing's fighting her
  trapCd: number; // seconds till Frost Trap can be set again
  gcd: number; // seconds left of the global cooldown
  chargeCd: number; clapCd: number; invuln: number;
  overpowerT: number; // > 0: Overpower ready (a target dodged or parried); it keeps until used or nothing's fighting you
  rage: number; // kept for the whole run: it never drains
  mounted: boolean; runT: number; // on the horse; seconds run (moving, not fighting) toward mounting
  shield?: number; // the Priest's Power Word: Shield: what's left of it (taken before health; full again between fights)
  hearthT: number; // > 0: casting the Hearthstone, seconds left (moving or using anything stops it; a hit sets it back)
  /** On a flight master's gryphon (sim.ts, flyOn): flying the leg from `from` to `end` (`d` m along it), `leg` 0 out of
   *  the zone you took off from, 1 in over the zone you're bound for (`to`) to its flight master. */
  flight?: Flight;
}
export interface Flight { to: ZoneKind; leg: 0 | 1; from: Vec; end: Vec; d: number }

/** A quest giver in the quest zone's settlement: the quest they offer (!), the one you've taken from them (a grey ? till
 *  it's done, then a gold ? to hand it in), or nothing more once it's handed in ('turned'). */
export interface Giver { quest: QuestId; have: number; status: 'offer' | 'taken' | 'done' | 'turned'; at?: number; where: ZoneKind; step?: number; rewards?: Item[]; dest?: MarkKind; prev?: QuestId; intro?: true } // (intro: a new character's first giver, in Lionsford: their boars, then the visit to the class trainer) // (dest: an errand taken, handed in to whoever's out at that landmark (every quest is offered in the settlement). prev: the quest before this one in their chain)
/** A thing in the world for a gather or use quest (a crate to pick up, a tent to burn): laid out for the layout you're in. */
export interface QuestNode { id: number; quest: QuestId; pos: Vec; done?: boolean } // (step: which of their follow-ups this is, from 1 (CHAIN.steps in all). rewards: the items on offer for it, one picked on handing it in) // (at: which of the settlement's giver spots they stand at. where: the zone it's in, whose mobs count: the quest zone)

export type EnemyState = 'lying' | 'spawn' | 'idle' | 'home' | 'chase' | 'windup' | 'strike' | 'recover' | 'hurt' | 'stunned' | 'staggered' | 'dead';

export interface Enemy {
  id: number; type: EnemyType; camp: number; home: Vec;
  level: number; // its level (shown by its health bar, coloured by how it compares with yours)
  pos: Vec; knock: Vec; facing: number; hp: number; maxHp: number;
  state: EnemyState; t: number; cd: number; token: boolean;
  orbit: number; // which way it circles while waiting
  slow: number; // seconds left of being slowed (Thunder Clap: everything it does at a little over half speed)
  bleed: number; bleedT: number; bleedDmg: number; // Rend: ticks left, seconds to the next, and each tick's damage
  sunderT: number; // Sunder Armour: seconds left of taking more damage
  markT?: number; // Hunter's Mark: the same, the Archer's
  poison?: boolean; // its damage over time is Poison Sting's (shown so), not Rend's
  wander?: Vec; // waiting at camp: where it's pacing to
  bolting?: boolean; // this wind-up is for its bolt (EnemyDef.bolt), not a blow
  castT?: number; // casting a spell (CAST): the whole cast, s (its wind-up's length this time); 0 or none when not
  lockT?: number; // interrupted: s till it can cast again (it fights in melee meanwhile)
  named?: string; // a Wanted quest's outlaw (QuestDef.outlaw, WANTED): his own name; tougher, at his landmark with a guard
  torch?: true; // holds a lit torch (drawn in his off hand)
  rare?: string; // a rare elite (RARE): its own name; tougher, a silver frame, always a blue, likelier an epic
  fought?: Vec; // where you stood when you last hurt its camp: it gives up the chase only once you're CAMP.leash past it (so kiting it, hitting as you go, is fine)
  onPet?: boolean; // the Hunter's pet bit it (Growl): it fights the pet till the pet falls
  slot?: number; // a camp's: which of its camp's enemies it is (CampDef.enemies), so that one alone comes back once it's killed
  loot?: QuestId[]; // dead: quest items its body holds, one per quest, till you loot it (CORPSE: one Loot takes every body near)
  coin?: number; // dead: copper in its pockets (MONEY.coin), till you loot it
  items?: Item[]; // dead: gear its body holds (a rare's blue, an epic, its camp's green), till you loot it with room in your bag
}

/** The Hunter's pet (PET): following her, going for her target, or fallen (it gets up once the fight is over). */
export interface Pet {
  family: PetFamily; pos: Vec; facing: number; hp: number; maxHp: number;
  state: 'follow' | 'attack' | 'down';
  target: number | null; // whom it's biting
  biteT: number; // seconds to its next bite
  calm: number; // seconds since it was last hurt
  charged: number[]; // (the boar's: targets it has already stunned with a first bite)
}

export type Phase = 'fight' | 'dead' | 'ghost'; // (a run goes on, quest after quest, until you quit: fallen ('dead'), you release your spirit and run back to your corpse as a ghost, as WoW)

/** A camp sleeps until you come near, wakes (its enemies rise), and once cleared comes back after a while. */
export interface CampState { id: number; status: 'dormant' | 'awake' | 'cleared'; timer: number; rare?: { slot: number; name: string }; down?: Record<number, number> } // rare: its rare elite, decided as it (re)appears so the maps can show it (the `slot`th of its enemies); down: its killed enemies by slot, and seconds till each comes back (CAMP.respawn, wherever you are)

/** The zones flown to and quests taken lately, most recent first (kept with the character). */
export interface Recent { zones: Ground[]; quests: QuestId[]; been?: Ground[]; done?: Partial<Record<Ground, number>>; paths?: Ground[]; explored?: Partial<Record<Ground, number[]>>; home?: ZoneKind } // home: where the Hearthstone is set (an inn's tavern; none: Lionsford, the Goldmeadows' settlement) // paths: the zones whose flight master you've found (talked to), so can fly to (the city's always); explored: each zone's places (`placesOf`) found, kept for good // been: every zone the quests have been in for this character, in order (a zone newly opened that isn't among them comes next: ZONE_LEVEL)

export interface State {
  tick: number; seed: number; worldSeed: number; townSeed: number; // (worldSeed: the zone you're in; townSeed: your town's, kept from run to run)
  shots: Shot[];
  phase: Phase; camps: CampState[];
  /** The character's level and XP (kept between runs), XP gained this run, its talents, and their effects added up
   *  with gear's. Then this run's kills, its quest and the Chieftain. */
  level: number; xp: number; xpRun: number; difficulty: number; rageAbility: RageAbility; talents: Talents; gear: Effects; fx: Effects; kills: number;
  /** What's worn (armour, and each fighting style's weapons) and the style in use: switch any time. */
  kit: Kit; style: Style;
  cls: ClassId; // the class: the Knight, the Archer (Auto Shot from range) or the Mage (Shoot from range, the Archer's twin)
  trained?: AbilityId[]; // the abilities trained at the class's trainer (MONEY.train; none given: every one its level allows, as before training cost gold)
  ranks?: Partial<Record<AbilityId, number>>; // each trained ability's rank bought (RANK; none listed: rank 1; none given: every rank, as before ranks)
  rides?: boolean; // riding bought (MONEY.riding): from MOUNT_LEVEL you mount up as you run
  trap?: Vec | null; // the Archer's Frost Trap, set and waiting
  petFamily?: PetFamily | null; // the Hunter's tamed beast (kept with the character), and the pet itself while it's out
  pet?: Pet | null;
  killsBy: Partial<Record<EnemyType, number>>; // this run's kills by type
  givers: Giver[]; // the quest givers whose quests matter: the quest zone's three, the zone you're in's three, and any whose quest you've taken (how many of its items or kills you have)
  questZone: ZoneKind; // the bonus zone (the flight master says): its quests pay QUEST.bonus × XP. Its three givers all done, it moves to another zone
  quests: number; // quests handed in this run
  zoneQuests?: QuestId[]; // the quests the quest zone's givers have given (since the quests moved there): their follow-ups are fresh ones
  hereQuests?: QuestId[]; // the same for the zone you're in this visit, if it isn't the quest zone (every zone's givers have quests)
  crumb?: ZoneKind | null; // the quests have moved: a breadcrumb, paid on reaching that zone (CHAIN.crumb)
  nodes?: { seed: number; list: QuestNode[] }; // the things for gather and use quests taken in the zone you're in (laid out afresh each visit: `seed` the layout's)
  recent: Recent; // the zones flown to and quests taken lately (kept with the character): offers lean away from them
  boss: number | null; // the Chieftain's id while he's up (a Chieftain quest's kills are done)
  /** Items lying on the ground (walk over one to pick it up), and those picked up this run. */
  loot: { id: number; pos: Vec; item: Item; reward?: number; full?: boolean }[]; found: Item[]; have: Partial<Record<ItemKind, number>>; // have: the best class (bracket) of each kind of your own gear you hold, for drops to fill in (loot.ts, haveOf); reward: a quest's, seconds till it comes to you by itself
  player: Player; enemies: Enemy[]; nextId: number;
  place: string | null; // where you are, named as you walk in: an area's kind, 'town', or `forest:N` (a stretch of forest)
  /** Each wild zone's treasure chest (chests.ts, CHEST): at which of its spots one stands (-1: none just now), the spot
   *  the last one stood at, and seconds till the next might appear (counting wherever you are). */
  chests?: Partial<Record<ZoneKind, { at: number; last: number; t: number }>>;
  corpse?: Vec | null; // fallen ('dead' or 'ghost'): where your body lies
}

export interface Input {
  move: Vec; // drag to move, length 0..1, screen up = -z
  strike: boolean; // the big button pressed this tick: auto attack on the nearest enemy (or the one you're pushing at)
  ability?: AbilityId | null; // an ability's button pressed this tick
  swap?: boolean; // the style button pressed this tick: on to the next fighting style you have the weapons for
  target?: number | null; // an enemy tapped this tick: it becomes your target and auto attack turns on at it
  cycle?: 1 | -1; // the next (1, clockwise: to the right on screen) or previous (-1) target button pressed this tick: as a tap on that enemy
  talk?: number | null; // a quest giver spoken to (their index): take their quest, or hand it in
  pick?: number; // handing in: which of the quest's rewards you chose (its index)
  abandon?: number | null; // a taken quest given up (its giver's index), from the quest log
  bagFull?: boolean; // no room in your bag: a quest's reward is dropped at your feet, and items on the ground stay there
  hearth?: boolean; // the Hearthstone used this tick: back to the inn it's set to, after its cast
  setHome?: boolean; // a tavern's innkeeper asked (standing by the tavern): the Hearthstone set to this town's inn
  fly?: ZoneKind | null; // a zone picked from the flight master's list (standing by him): off you fly
  tame?: PetFamily | null; // a beast picked at the stable master (the Hunter, in the city): her pet from now on
  release?: boolean; // fallen: Release Spirit (you rise as a ghost at the zone's graveyard)
  revive?: boolean; // a ghost by your corpse: Resurrect (back to life where you stand)
  bagRoom?: number; // how many items your bag has room for (gear looted from bodies past it stays in them)
  loot?: boolean; // Loot pressed (or a body tapped): by a body with quest items in it, every such body near gives them up (CORPSE); else a quest's thing within reach is picked up or used (NODE)
}

export type GameEvent =
  | { type: 'swing'; step: number; hand: 'main' | 'off'; with: 'auto' | 'heroic' | 'cleave' }
  | { type: 'bagFull' } // walked onto an item with no room for it in the bag (it stays on the ground)
  | { type: 'shoot' } // the Archer looses an arrow (Auto Shot)
  | { type: 'petBite'; target: number } // the Hunter's pet bites
  | { type: 'petHurt'; damage: number; by: number }
  | { type: 'petDown' } | { type: 'petUp' } // fallen; up again once the fight's over
  | { type: 'tamed'; family: PetFamily }
  | { type: 'hit'; id: number; damage: number; pos: Vec; heavy: boolean; hitstop: number; kind: HitKind; crit: boolean }
  | { type: 'shot'; id: number; kind: Shot['kind']; mine: boolean; ability?: Shot['ability'] }
  | { type: 'shotHit'; kind: Shot['kind']; pos: Vec; ability?: Shot['ability'] }
  | { type: 'miss'; id: number; pos: Vec; how: 'miss' | 'resist' | 'dodge' | 'parry' } // your blow missed (a spell resisted), or dodged or parried by an enemy
  | { type: 'kill'; id: number; pos: Vec }
  | { type: 'charge' }
  | { type: 'throw' } // (the Paladin's Hammer of Justice leaves his hand)
  | { type: 'shieldUp' } | { type: 'shieldHit'; left: number } // (the Priest's Power Word: Shield: whole again; a blow on it)
  | { type: 'windup'; id: number }
  | { type: 'interrupted'; id: number; by?: AbilityId } // a caster's spell broken off (by: the interrupt that did it, if one did)
  | { type: 'enemySwing'; id: number }
  | { type: 'hurt'; damage: number; crush?: true } // (crush: a crushing blow, from one three or more levels above you)
  | { type: 'blocked'; id: number; damage: number }
  | { type: 'parry'; id: number; pos: Vec } // you parried an enemy's blow
  | { type: 'dodge'; id: number } // you dodged an enemy's blow (or shot)
  | { type: 'sunder'; id: number; pos: Vec } // Sunder Armour cracked an enemy's armour
  | { type: 'overpowerReady' }
  | { type: 'swapStyle'; style: Style }
  | { type: 'overpower' }
  | { type: 'ability'; id: AbilityId } // an ability used (Heroic Strike and Cleave: queued)
  | { type: 'autoOn'; target: number } // auto attack started (or turned on someone new)
  | { type: 'thunderclap'; pos: Vec; radius: number }
  | { type: 'bodyDrop'; id: number; pos: Vec; item: Item } // gear that went into a body (the enemy `id`'s), to be looted
  | { type: 'chest'; zone: ZoneKind; at: number; pos: Vec; item: Item } // a treasure chest opened (chests.ts): which of the zone's spots, and the item that was in it
  | { type: 'coin'; amount: number; pos: Vec } // copper looted from the bodies (MONEY.coin), all of it at once
  | { type: 'looted'; ids: number[]; pos: Vec } // the bodies looted at once (AoE loot), and where you stood
  | { type: 'questItem'; id: QuestId; pos: Vec; have: number; need: number } // one more for a quest's count from a kill: a collect quest's item, or a slay quest's kill
  | { type: 'questNode'; id: number; quest: QuestId; pos: Vec } // a quest's thing picked up or used (it goes)
  | { type: 'questReady'; id: QuestId } // a quest's done: hand it in to its giver
  | { type: 'questDone'; id: QuestId; xp: number; coin?: number; giver: number; where?: ZoneKind } // a quest handed in (its XP and coins (copper, MONEY.quest), and its reward flies out)
  | { type: 'questAccept'; id: QuestId; giver: number } // a quest taken from a giver
  | { type: 'questLogFull' } // a quest offered, but QUEST.log are on already
  | { type: 'questAbandon'; id: QuestId; giver: number } // a quest given up (its giver offers it again)
  | { type: 'hearth'; on: boolean } // the Hearthstone's cast begun (on) or stopped short
  | { type: 'hearthed'; from: Vec; to: Vec } // its cast done: back by the door of the inn it's set to (`homeOf`)
  | { type: 'homeSet'; at: ZoneKind; name: string } // the Hearthstone set to this town's inn
  | { type: 'questsMoved'; to: ZoneKind; xp: number } // (xp: the breadcrumb's, paid on reaching it)
  | { type: 'crumb'; to: ZoneKind; xp: number; name: string } // the breadcrumb's letter delivered: you've reached the settlement of the zone the quests moved to (name)
  | { type: 'rare'; id: number; name: string } // a rare elite among a camp waking
  | { type: 'discover'; name: string; xp: number; pos: Vec } // a place found (once for good): its name and XP
  | { type: 'explored'; zone: ZoneKind } // every place in the zone found
  | { type: 'flightPath'; zone: ZoneKind; name: string } // a zone's flight master found: you can fly there from now on
  | { type: 'flew'; to: ZoneKind; name: string; walked?: boolean; shift?: Vec } // flown (or hearthed, or walked through a pass: walked) to another zone: the view lays it out afresh. shift: crossed over without a break (walked through a pass, or over the edge on a gryphon): how far he moved in the swap, so the camera moves with him
  | { type: 'takeoff'; to: ZoneKind } // up on the flight master's gryphon, bound for a zone
  | { type: 'landed'; to: ZoneKind } // the gryphon down by the flight master there
  | { type: 'awaken'; id: number } // a skeleton lying on the crypt floor starts to get up
  | { type: 'noRage'; id: AbilityId } // an ability pressed without enough rage (or nothing in reach)
  | { type: 'spawn'; id: number }
  | { type: 'campCleared'; id: number; boss: boolean }
  | { type: 'xp'; amount: number; pos: Vec; quest?: true } // (quest: a quest's reward XP)
  | { type: 'levelUp'; level: number }
  | { type: 'mount'; on: boolean } // onto the horse (on) or back on foot
  | { type: 'cave'; enter: boolean; at: Vec; name: string; label: string; left?: boolean } // walked into somewhere new: its name, and what kind of place (`label`); `left`: out of the zone's town or settlement
  | { type: 'drop'; id: number; from: Vec; pos: Vec; item: Item } // flies from `from` (the camp or the Chieftain) to `pos`
  | { type: 'pickup'; id: number; item: Item }
  | { type: 'shock'; pos: Vec; radius: number }
  | { type: 'trap'; pos: Vec; radius: number } // the Archer's Frost Trap springs
  | { type: 'daze'; id: number; pos: Vec } // Concussive Shot slows its target
  | { type: 'bossRises'; id: number; pos: Vec }
  | { type: 'bossDown'; pos: Vec; boss: EnemyType }
  | { type: 'campWoke'; id: number }
  | { type: 'die'; pos: Vec } // you fell (pos: your corpse)
  | { type: 'release'; from: Vec; to: Vec } // Release Spirit: a ghost at the graveyard
  | { type: 'revive'; pos: Vec }; // back to life by your corpse

export type HitKind = 'pet' | 'strike' | 'heroic' | 'cleave' | 'rend' | 'bleed' | 'execute' | 'charge' | 'overpower' | 'thorns' | 'clap';
