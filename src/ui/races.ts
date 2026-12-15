// The playable races: what a character looks like (their own model per class, scripts/blender/race.py), picked when
// the character is made and kept with them (Profile.race). Looks only, for now: a race changes no number.
export type RaceId = 'human' | 'dwarf' | 'nightelf' | 'deathless';
export const RACES: readonly RaceId[] = ['human', 'dwarf', 'nightelf', 'deathless'];
export const RACE_NAMES: Record<RaceId, string> = { human: 'Human', dwarf: 'Dwarf', nightelf: 'Nightwood Elf', deathless: 'Deathless' };
export const RACE_BLURB: Record<RaceId, string> = {
  human: 'Steady and stubborn, from the city.',
  dwarf: 'Short, broad and bearded, from the mountain halls.',
  nightelf: 'Tall, violet-skinned and long-eared, from Moonwood.',
  deathless: 'Risen dead, free of their masters, eyes aglow.',
};
/** A stored race, or Human for characters made before races (or anything unknown). */
export const raceOf = (p: { race?: string | null }): RaceId => (RACES as readonly string[]).includes(p.race ?? '') ? p.race as RaceId : 'human';
