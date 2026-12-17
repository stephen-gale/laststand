// Characters. The one being played lives in the usual browser keys (`warrior-character`, `warrior-stats`,
// `warrior-run`); the others wait in `warrior-roster` as `{ active, chars: { id: { character, stats, run, created } } }`.
// New, select and delete swap saves between them; the caller reloads the game afterwards so everything starts from the
// character now in play.
import { markSaved } from './cloud';
import { raceOf, type RaceId } from './races';
import { CLASSES, EPIC_SETS, epicItem, type ClassId, type GearSlot, type Item, type ItemKind } from '../engine/loot';
import { MAX_LEVEL } from '../engine/talents';
import { ZONE_UNLOCK } from '../engine/tuning';
import { ZONES } from '../engine/world';

export const ROSTER_KEY = 'warrior-roster';
const LIVE = { character: 'warrior-character', stats: 'warrior-stats', run: 'warrior-run' } as const;

interface Stored { character: string | null; stats: string | null; run: string | null; created: string; left?: string } // left: when they were last put away (last played)
interface Roster { active: string; created: string; chars: Record<string, Stored> }

const read = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const write = (k: string, v: string | null) => {
  try { if (v === null) localStorage.removeItem(k); else localStorage.setItem(k, v); } catch { /* storage unavailable */ }
};
const newId = () => `c${Date.now().toString(36)}${Math.floor(Math.random() * 1e4).toString(36)}`;

function load(): Roster {
  try {
    const r = JSON.parse(read(ROSTER_KEY) ?? 'null') as Roster | null;
    if (r?.active && r.chars) return { ...r, created: r.created ?? new Date().toISOString() };
  } catch { /* a fresh roster below */ }
  return { active: newId(), created: new Date().toISOString(), chars: {} };
}
/** The character being played (as this browser has it now), or null before there's a roster. */
export function activeId(): string | null {
  try { return (JSON.parse(read(ROSTER_KEY) ?? 'null') as Roster | null)?.active ?? null; } catch { return null; }
}
/** The character this page is playing: who was active when it opened, then whoever it switches to. Another copy of the
 *  game (they share this browser's saves) that switches character makes this page stale. */
let mine = activeId();
/** No roster when this page opened: a first-time player (the test character is added for them too, so this is kept). */
export const newcomer = mine === null;
export const isStale = () => { const now = activeId(); return !!(mine && now && now !== mine); };
const save = (r: Roster) => { mine = r.active; write(ROSTER_KEY, JSON.stringify(r)); markSaved(true); };

/** What a character row shows (and, for the character select's stage, how they're stored: their character and run). */
export interface CharacterRow { id: string; active: boolean; character: string | null; run: string | null; cls: ClassId; race: RaceId; name: string | null; level: number; itemLevel: number | null; played: number }

function summary(id: string, active: boolean, character: string | null, stats: string | null, run: string | null): CharacterRow {
  let level = 1, itemLevel: number | null = null, played = 0, cls: CharacterRow['cls'] = 'knight', name: string | null = null, race: RaceId = 'human';
  try {
    const p = JSON.parse(character ?? '{}') as { level?: number; cls?: string; race?: string; name?: string; worn?: Record<string, { level: number }> };
    race = raceOf(p); level = p.level ?? 1; if (CLASSES.includes(p.cls as ClassId)) cls = p.cls as ClassId; name = p.name?.trim() || null;
    const items = Object.values(p.worn ?? {});
    if (items.length) itemLevel = Math.round(items.reduce((a, it) => a + it.level, 0) / items.length);
  } catch { /* defaults */ }
  try { played = (JSON.parse(stats ?? '{}') as { timePlayed?: number }).timePlayed ?? 0; } catch { /* none */ }
  return { id, active, character, run, cls, race, name, level, itemLevel, played };
}

/** When a stored character was last played: put away (`left`), or, from before that was kept, made. */
const lastPlayed = (c: Stored) => c.left ?? c.created;
/** Every character by last played (Steve, 2026-12-17): the one in play first, then the most recently played. */
export function characters(): CharacterRow[] {
  const r = load();
  const others = Object.entries(r.chars).sort(([, a], [, b]) => lastPlayed(b).localeCompare(lastPlayed(a)))
    .map(([id, c]) => summary(id, false, c.character, c.stats, c.run));
  const all = [summary(r.active, true, read(LIVE.character), read(LIVE.stats), read(LIVE.run)), ...others];
  return [...all.filter(c => c.id !== TEST_ID), ...all.filter(c => c.id === TEST_ID)]; // (the test character always last)
}

// The test character (Steve, 2026-12-17): a Warrior at the top level with every zone open, always in the roster and
// always last on the character select (before + New). Topped up each time the game opens: back to the top level, every
// zone open; made afresh, in the Warrior's epic set, if it's gone.
export const TEST_ID = 'test';
const TEST_SLOTS: Partial<Record<ItemKind, GearSlot[]>> = { one: ['main', 'off'] };
function topUp(json: string | null): string {
  let p: Record<string, unknown> = {};
  try { p = (JSON.parse(json ?? 'null') as Record<string, unknown> | null) ?? {}; } catch { /* made afresh */ }
  if (!p.test) {
    const worn: Partial<Record<GearSlot, Item>> = {};
    let id = 1;
    for (const kind of Object.keys(EPIC_SETS.knight.pieces) as ItemKind[]) for (const sl of TEST_SLOTS[kind] ?? [kind as GearSlot]) worn[sl] = epicItem('knight', kind, id++);
    p = { cls: 'knight', name: 'Tester', worn, bag: [], nextItem: id, talents: {}, test: true };
  }
  const recent = (p.recent ?? {}) as { zones?: unknown[]; quests?: unknown[]; been?: string[]; done?: Record<string, number> };
  const done = { ...recent.done };
  for (const z of ZONES) done[z] = Math.max(done[z] ?? 0, ZONE_UNLOCK.quests);
  p.level = MAX_LEVEL; p.xp = 0;
  p.recent = { zones: recent.zones ?? [], quests: recent.quests ?? [], been: [...new Set([...(recent.been ?? []), ...ZONES])], done };
  return JSON.stringify(p);
}
/** Make sure the test character is there and topped up (run as the game opens). */
export function ensureTestCharacter() {
  const r = load();
  if (r.active === TEST_ID) { const was = read(LIVE.character), now = topUp(was); if (now !== was) { write(LIVE.character, now); markSaved(true); } return; }
  const c = r.chars[TEST_ID], now = topUp(c?.character ?? null);
  if (c?.character === now) return;
  r.chars[TEST_ID] = { ...c, character: now, stats: c?.stats ?? null, run: c?.run ?? null, created: c?.created ?? new Date().toISOString() };
  save(r);
}

/** Put the character in play away into the roster. */
const stash = (r: Roster) => {
  r.chars[r.active] = { character: read(LIVE.character), stats: read(LIVE.stats), run: read(LIVE.run), created: r.created, left: new Date().toISOString() };
};
/** Bring a stored character into play (or, with none, a new one at level 1). */
const bring = (r: Roster, id: string | null) => {
  const c = id ? r.chars[id] : undefined;
  write(LIVE.character, c?.character ?? null); write(LIVE.stats, c?.stats ?? null); write(LIVE.run, c?.run ?? null);
  if (id && c) { r.active = id; r.created = c.created; delete r.chars[id]; } else { r.active = newId(); r.created = new Date().toISOString(); }
};

/** Start a new level-1 character of a class and race (the current one is kept): stored as just its class, race and name
 *  till it's first loaded (profile.ts gives it its class's starting gear). */
export function newCharacter(cls: ClassId = 'knight', name?: string, race: RaceId = 'human') { const r = load(); stash(r); bring(r, null); write(LIVE.character, JSON.stringify({ cls, name, ...(race === 'human' ? {} : { race }) })); save(r); }

/** Rename a character waiting in the roster (the one in play is renamed through its profile). */
export function renameCharacter(id: string, name: string) {
  const r = load(), c = r.chars[id];
  if (!c) return;
  try { c.character = JSON.stringify({ ...(JSON.parse(c.character ?? '{}') as object), name }); save(r); } catch { /* left as it was */ }
}

/** Play another character. */
export function selectCharacter(id: string) {
  const r = load();
  if (id === r.active || !r.chars[id]) return;
  stash(r); bring(r, id); save(r);
}

/** Delete a character. Deleting the one in play brings in the oldest other, or a new level-1 if it was the only one. */
export function deleteCharacter(id: string) {
  const r = load();
  if (id !== r.active) { delete r.chars[id]; save(r); return; }
  const next = Object.entries(r.chars).sort(([, a], [, b]) => a.created.localeCompare(b.created))[0]?.[0] ?? null;
  bring(r, next); save(r);
}
