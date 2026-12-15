// The playable races: what a character looks like (their own model per class, scripts/blender/race.py), picked when
// the character is made and kept with them (Profile.race). Looks only, for now: a race changes no number.
import type { ClassId } from '../engine/loot';
export type RaceId = 'human' | 'dwarf' | 'nightelf' | 'deathless' | 'orc';
export const RACES: readonly RaceId[] = ['human', 'dwarf', 'nightelf', 'deathless', 'orc'];
export const RACE_NAMES: Record<RaceId, string> = { human: 'Human', dwarf: 'Dwarf', nightelf: 'Nightwood Elf', deathless: 'Deathless', orc: 'Orc' };
export const RACE_BLURB: Record<RaceId, string> = {
  human: 'Steady and stubborn, from the city.',
  dwarf: 'Short, broad and bearded, from the mountain halls.',
  nightelf: 'Tall, violet-skinned and long-eared, from Moonwood.',
  deathless: 'Risen dead, free of their masters: ashen skin, eyes aglow.',
  orc: 'Green-skinned, tusked and broad, born to the war-drum.',
};
/** A stored race, or Human for characters made before races (or anything unknown). */
export const raceOf = (p: { race?: string | null }): RaceId => (RACES as readonly string[]).includes(p.race ?? '') ? p.race as RaceId : 'human';
/** Which races can be each class, as in vanilla WoW (Steve, 2026-12-15): Hunters only dwarves, elves and orcs, Mages
 *  only humans and the Deathless; orcs are Warriors, Hunters or Rogues. Only new characters are held to it: those made before keep their race. */
export const RACES_FOR: Record<ClassId, readonly RaceId[]> = {
  knight: ['human', 'dwarf', 'nightelf', 'deathless', 'orc'],
  archer: ['dwarf', 'nightelf', 'orc'],
  mage: ['human', 'deathless'],
  rogue: ['human', 'dwarf', 'nightelf', 'deathless', 'orc'],
  priest: ['human', 'dwarf', 'nightelf', 'deathless'],
  warlock: ['human', 'deathless', 'orc'],
  paladin: ['human', 'dwarf'],
  shaman: ['orc'], // (trolls and the cattle-folk too, once they're playable)
  druid: ['nightelf'],
};
