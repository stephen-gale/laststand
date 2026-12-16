// Lifetime stats, kept in the browser: the character's (`warrior-stats`) and the account's (`warrior-account`, every
// character rolled up, kept after one is deleted). They feed the character's achievements (src/ui/achievements.ts),
// which replaced the Stats screen; which achievements are earned, and when, is kept here too (`earned`).
import type { GameEvent, State } from '../engine/types';
import { markSaved } from './cloud';
import { newlyEarned, type Achievement, type Progress } from './achievements';

export interface Stats {
  timePlayed: number; // seconds in runs (not paused or on menus)
  enemiesDefeated: number;
  runs: number;
  runsCompleted: number; // Chieftain killed
  fastestRun: number; // seconds, 0 = none yet
  deaths: number;
  bossesSlain: number;
  bestLevel: number;
  mostKillsInRun: number;
  longestRun: number; // seconds
  parries: number;
  overpowers: number;
  charges: number;
  crits: number;
  damageDealt: number;
  damageTaken: number;
  kills: Record<string, number>; // by enemy type
  itemsFound: number;
  shrinesUsed: number;
  dodges: number;
  campsCleared: number;
  quests: number; // handed in
  questZones: Record<string, number>; // quests handed in, by the zone they sent you to
  zones: Record<string, number>; // flights to each zone (and hearths home to the city)
  blues: number; // rare items picked up
  discovered?: number; // places discovered (once a visit each: explore.ts)
  explored?: Record<string, number>; // visits to each zone in which every place was found
  earned: Record<string, number>; // achievements earned: when (ms since 1970); the character's only
}

const KEY = 'warrior-stats';
export const emptyStats = (): Stats => ({ timePlayed: 0, enemiesDefeated: 0, runs: 0, runsCompleted: 0, fastestRun: 0, deaths: 0, bossesSlain: 0, bestLevel: 1, mostKillsInRun: 0,
  longestRun: 0, parries: 0, overpowers: 0, charges: 0, crits: 0, damageDealt: 0, damageTaken: 0, kills: {}, itemsFound: 0, shrinesUsed: 0,
  dodges: 0, campsCleared: 0, quests: 0, questZones: {}, zones: {}, blues: 0, earned: {} });

/** Saved stats as they stand now: the red canyons' code name was `savanna` till 2026-12-15 (now `canyons`), so its
 *  flights, quests handed in and achievement move to the new key. */
export function migrateStats<T extends Partial<Stats>>(s: T): T {
  const was = 'savanna', now = 'canyons';
  for (const m of ['zones', 'questZones'] as const) {
    const o = s[m];
    if (o && was in o) { o[now] = (o[now] ?? 0) + o[was]; delete o[was]; }
  }
  const e = s.earned;
  if (e && `zonequests-${was}` in e) { e[`zonequests-${now}`] ??= e[`zonequests-${was}`]; delete e[`zonequests-${was}`]; }
  return s;
}

export function loadStats(): Stats {
  try { return migrateStats({ ...emptyStats(), ...JSON.parse(localStorage.getItem(KEY) ?? '{}') }); } catch { return emptyStats(); }
}

/** Account-wide stats (`warrior-account`): every character's, rolled up and kept for good, even after a character is
 *  deleted. The first time, it's made from every character there is (the one in play and the roster's). */
export const ACCOUNT_KEY = 'warrior-account';
/** One set of stats added into another: counts summed, bests kept. */
export function rollUp(into: Stats, s: Partial<Stats>) {
  const sums = ['timePlayed', 'enemiesDefeated', 'runs', 'runsCompleted', 'deaths', 'bossesSlain', 'parries', 'overpowers', 'charges', 'crits', 'damageDealt', 'damageTaken', 'itemsFound', 'shrinesUsed', 'dodges', 'campsCleared', 'quests', 'blues'] as const;
  for (const k of sums) into[k] += s[k] ?? 0;
  into.bestLevel = Math.max(into.bestLevel, s.bestLevel ?? 1);
  into.mostKillsInRun = Math.max(into.mostKillsInRun, s.mostKillsInRun ?? 0);
  into.longestRun = Math.max(into.longestRun, s.longestRun ?? 0);
  if (s.fastestRun) into.fastestRun = into.fastestRun ? Math.min(into.fastestRun, s.fastestRun) : s.fastestRun;
  for (const m of ['kills', 'questZones', 'zones'] as const) for (const [k, v] of Object.entries(s[m] ?? {})) into[m][k] = (into[m][k] ?? 0) + v;
  return into;
}
function loadAccount(): Stats {
  try {
    const kept = localStorage.getItem(ACCOUNT_KEY);
    if (kept) return migrateStats({ ...emptyStats(), ...JSON.parse(kept) });
    const a = rollUp(emptyStats(), loadStats());
    const roster = JSON.parse(localStorage.getItem('warrior-roster') ?? 'null') as { chars?: Record<string, { stats: string | null }> } | null;
    for (const c of Object.values(roster?.chars ?? {})) if (c.stats) rollUp(a, migrateStats(JSON.parse(c.stats) as Partial<Stats>));
    localStorage.setItem(ACCOUNT_KEY, JSON.stringify(a));
    return a;
  } catch { return emptyStats(); }
}

let stats = loadStats();
let account = loadAccount();
let dirty = false;
export const getStats = () => stats;
export const getAccountStats = () => account;
/** Both: the character's and the account's (every change goes to both). */
const both = () => [stats, account];

let frozen = false;
/** Stop saving (another save is about to be loaded in its place). */
export const freezeStats = () => { frozen = true; };

export function saveStats() {
  if (!dirty || frozen) return;
  try { localStorage.setItem(KEY, JSON.stringify(stats)); localStorage.setItem(ACCOUNT_KEY, JSON.stringify(account)); dirty = false; markSaved(); } catch { /* storage unavailable */ }
}

/** Record what a tick's events say about the run. */
export function track(events: GameEvent[], s: State) {
  for (const e of events) {
    for (const st of both()) switch (e.type) {
      case 'kill': {
        st.enemiesDefeated++;
        const type = s.enemies.find(x => x.id === e.id)?.type ?? 'unknown';
        st.kills[type] = (st.kills[type] ?? 0) + 1;
        break;
      }
      case 'hit': st.damageDealt += e.damage; if (e.crit) st.crits++; break;
      case 'hurt': st.damageTaken += e.damage; break;
      case 'blocked': st.damageTaken += e.damage; break;
      case 'parry': st.parries++; break;
      case 'overpower': st.overpowers++; break;
      case 'charge': st.charges++; break;
      case 'bossDown': st.bossesSlain++; break;
      case 'levelUp': st.bestLevel = Math.max(st.bestLevel, e.level); break;
      case 'pickup': st.itemsFound++; if (e.item.rarity === 'blue') st.blues++; break;
      case 'shrine': st.shrinesUsed++; break;
      case 'dodge': st.dodges++; break;
      case 'campCleared': st.campsCleared++; break;
      case 'questDone': {
        st.quests++;
        const where = e.where ?? s.givers[e.giver]?.where;
        if (where) st.questZones[where] = (st.questZones[where] ?? 0) + 1;
        break;
      }
      case 'flew': st.zones[e.to] = (st.zones[e.to] ?? 0) + 1; break;
      case 'discover': st.discovered = (st.discovered ?? 0) + 1; break;
      case 'explored': st.explored = { ...st.explored, [e.zone]: (st.explored?.[e.zone] ?? 0) + 1 }; break;
      default: continue;
    }
    dirty = true;
  }
}

/** Mark the achievements whose goals are now reached as earned (now), and say which. */
export function checkAchievements(level: number, worn: Progress['worn']): Achievement[] {
  const fresh = newlyEarned({ stats, level, worn }), now = Date.now();
  for (const a of fresh) stats.earned[a.id] = now;
  if (fresh.length) dirty = true;
  return fresh;
}

export function trackTime(seconds: number) { for (const st of both()) st.timePlayed += seconds; dirty = true; }
export function trackRunStart() { for (const st of both()) st.runs++; dirty = true; saveStats(); }
export function trackRunEnd(s: State, seconds: number, died: boolean, completed = false) {
  for (const st of both()) {
    if (died) st.deaths++;
    if (completed) { st.runsCompleted++; st.fastestRun = st.fastestRun ? Math.min(st.fastestRun, seconds) : seconds; }
    st.mostKillsInRun = Math.max(st.mostKillsInRun, s.kills);
    st.longestRun = Math.max(st.longestRun, seconds);
  }
  dirty = true; saveStats();
}

/** You fell (the run goes on: a ghost runs back to its corpse). */
export function trackDeath() {
  for (const st of both()) st.deaths++;
  dirty = true; saveStats();
}

/** "1 h 23 m", "12 m 05 s", "45 s". */
export function formatTime(sec: number) {
  const h = Math.floor(sec / 3600), m = Math.floor(sec / 60) % 60, s = Math.floor(sec % 60);
  return h ? `${h} h ${m} m` : m ? `${m} m ${String(s).padStart(2, '0')} s` : `${s} s`;
}
