// The run in progress, kept in the browser (`warrior-run`) so closing the app, or the phone unloading it, doesn't lose
// it: the game's whole state (the engine's state is plain data) plus the bits main.ts keeps beside it. Saved when you
// pause or leave the app, after each quest and every 10 s of play; cleared when the run ends. Bump RUN_VERSION when
// the engine's State changes shape: an older save is then dropped rather than loaded wrong.
import type { State } from '../engine/types';
import { markSaved } from './cloud';
import { activeId } from './roster';

const KEY = 'warrior-run';
export const RUN_VERSION = 75; // 75: worgs and worgen in the haunted woods (the camps changed); 74: air elementals in the desert (the camps changed); 73: water elementals in the cove (the camps changed); 72: rock elementals in the cave (the camps changed); 71: fire elementals on the dragon peaks (the camps changed); 70: vulture flocks in the desert (the camps changed); 69: scorpids in the desert (the camps changed); 68: ridgeback boars on the wild plains (the camps changed); 67: grizzlies in the snowfields (the camps changed); 66: the crypt folded into the haunted woods (the zones and camps changed); 65: the graveyard full size (its layout changed); 64: wolves only in Gloomwood and the red canyons (canyon wolves; the camps changed); 63: the crypt a graveyard (its layout changed); 62: satyr covens in Moonwood (the camps changed); 61: Thornleg Lurker nests in Moonwood (the camps changed); 60: furbolg dens in Moonwood (the camps changed); 59: every zone open ground, each mob kind in one zone (the layouts and camps changed); 58: deathstalkers in the haunted woods (the camps changed); 57: centaur ironhoofs on the wild plains (the camps changed); 56: leper gnome radguards in the snowfields (the camps changed); 55: skeleton archers back in the crypt (the camps changed); 54: the crypt's archers became Rattlers (the camps changed); 53: Moonwood, a zone of its own (the night elves moved there from Gloomwood; the zones changed); 52: Embervein dwarves on the dragon peaks (the camps changed); 51: goblin fireslingers in the goblin crews (the camps changed); 50: leper gnomes in the snowfields (the camps changed); 49: the deathless in the haunted woods (the camps changed); 48: Blackmane tauren in the red canyons (the camps changed); 47: ghoul packs in the crypt and the haunted woods (the camps changed); 46: Redmask firebrands with the cutthroats in Gloomwood (the camps changed); 45: night elves in Gloomwood (the camps changed); 44: orc doomcallers in Gloomwood's orc warbands (the camps changed); 43: ogre twinmages in Gloomwood (the camps changed); 42: centaur windseers on the wild plains (the camps changed); 41: the red canyons (savanna), a zone of its own; the harpies moved there from the dragon peaks and the quillbacks from the wild plains (the zones' order and camps changed); 40: trolls in the jungle, the forest and the desert (the camps changed); 39: quillbacks on the wild plains (the camps changed); 38: centaurs on the wild plains (the camps changed); 37: gnoll packs in Gloomwood (the camps changed); 36: murlocs in the swamp (the camps changed); 35: drakonid flamecallers on the dragon peaks (the camps changed); 34: drakonid broodguards on the dragon peaks (the camps changed); 33: the city without its castle, watchtowers (the layouts changed); 32: a settlement in every wild zone, the city's castle (the layouts changed); 31: quest offers lean towards zones and quests not done lately (recent); 30: harpy stormcallers on the dragon peaks (the camps changed); 29: kobold rockcallers in the cave (the camps changed); 28: naga tidecallers in the cove (the camps changed); 27: the difficulty instead of run levels (State.difficulty); 26: kobolds in the cave (the camps changed); 25: your own town, a zone kept from run to run, the rest laid out afresh each flight (townSeed); 24: naga in the pirate cove (the camps changed); 23: the jungle's dinosaurs (the camps changed); 22: zones, each biome its own map, and the flight master (givers.where; the world seed names the zone); 21: harpies on the dragon peaks (the camps changed); 20: four more areas, a bigger world (the camps changed); 19: quest givers in town, the Hearthstone (givers, hearthT); 18: the open desert (its camps changed); 17: big chunks, landmarks (the camps changed); 16: no Dash, Concussive Shot's cooldown; 15: classes (cls; the Archer's shots, trap, dash); 14: quest rewards come to you (loot.reward); 13: Sunder Armour (enemies' sunderT); 12: WoW-style combat (auto attack, abilities, GCD, hit tables, bleeds); 11: plate gear, fighting styles (kit, style); 10: bosses wait in lairs for their own quests; 9: the horse; 8: places named per run; 7: the town you set out from; 6: the snowfields, a boss for each; 5: the map opened up; 4: the guide timer went; 3: the world became a chunk grid

/** char: whose run it is (the roster's id), so it's never carried on by another character. */
export interface RunSave { v: number; state: State; runTime: number; runLost: number; char?: string | null }

export function saveRun(r: Omit<RunSave, 'v'>) {
  try { localStorage.setItem(KEY, JSON.stringify({ v: RUN_VERSION, char: activeId(), ...r })); markSaved(); } catch { /* storage unavailable */ }
}

export function loadRun(): RunSave | null {
  try {
    const r = JSON.parse(localStorage.getItem(KEY) ?? 'null') as RunSave | null;
    const me = activeId();
    return r && r.v === RUN_VERSION && r.state?.phase === 'fight' && !(r.char && me && r.char !== me) ? r : null; // (another character's: never)
  } catch { return null; }
}

export function clearRun() {
  try { if (localStorage.getItem(KEY) !== null) { localStorage.removeItem(KEY); markSaved(); } } catch { /* storage unavailable */ }
}
