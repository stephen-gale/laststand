# Saving

Everything is saved in the browser (`localStorage`). With a GitHub token linked, the same data is also saved to the
repo, so progress survives a cleared browser and moves between devices, a run in progress included.

| What | Browser key | Code |
|---|---|---|
| The character: its name and class (Warrior, Hunter or Mage, ids `knight`, `archer`, `mage`) and race (`race`, none for Human; a new one is stored as just `{ cls, name, race }` till first loaded), level, XP, talents, gear worn, bag, difficulty, rage ability, the upgrade dot, their town's seed (`townSeed`), the Hunter's tamed beast (`pet`), the zones flown to and quests taken lately, flight paths found and places explored per zone (`recent`, `recent.paths`, `recent.explored`), transmog's looks collected (`looks`) and looks picked (`mog`) | `warrior-character` | `src/ui/profile.ts` |
| The camera: behind him or top-down (Settings → Camera) | `warrior-camera` | `src/main.ts` |
| Camera zoom, 70–160%, more is closer (Settings → Zoom) | `warrior-zoom` | `src/main.ts` |
| View distance: 1.5, 2 or 2.5 (Normal, Far, Farthest; Settings → View distance; Far by default) | `warrior-sight` | `src/main.ts` |
| Graphics: shadows, shadow distance, resolution, frame-rate cap, ground cover, particles, anti-aliasing (Settings → Graphics) | `questfall-gfx` | `src/ui/gfx.ts` |
| The frame-rate counter, shown or hidden (Settings → Frame rate; hidden by default) | `warrior-fps` | `src/main.ts` |
| Mini map: north up (default), or turns (Settings → Mini map) | `warrior-mapnorth` | `src/main.ts` |
| The waypoint arrow, on or off (Settings → Waypoint arrow; off by default) | `warrior-guide` | `src/main.ts` |
| Lifetime stats (the character's), which feed its achievements, and the achievements it has earned (`earned`: id → when) | `warrior-stats` | `src/ui/stats.ts` |
| Account-wide stats: every character's rolled up (counts summed, bests kept), kept after a character is deleted (first made from every character there is; its time played is shown at the foot of Settings); part of the GitHub save | `warrior-account` | `src/ui/stats.ts` |
| The run in progress (the engine's whole state, run time, greens left behind, and whose run it is: the roster id) | `warrior-run` | `src/ui/runSave.ts` |
| The other characters (each one's character, stats and run in progress): `{ active, chars }` | `warrior-roster` | `src/ui/roster.ts` |
| Save counter, time of the last save and of the last upload | `warrior-save-rev`, `warrior-saved-at`, `warrior-pushed-at` | `src/ui/cloud.ts` |
| GitHub token (this device only, never uploaded) | `warrior-github-token` | `src/ui/github.ts` |
| Sound on or off (this device only) | `warrior-muted` | `src/ui/audio.ts` |
| The quest tracker's zones folded (each zone name's − / +: a list of zone ids; this device only) | `warrior-quests-folded` | `src/main.ts` |

## The run in progress

- Saved when you pause or leave the app, after each quest taken or handed in, each Hearthstone home and each item picked up, each fall, release and resurrection, and every 10 s of play, and on Quit; never
  cleared (there are no runs since 2026-12-17: the world goes on for good). Fallen or a ghost is kept too: you come back to the Release Spirit box, or as the ghost. Opening the game with a world saved puts you straight back in it, exactly
  where you were (same map, enemies, quests (the givers' and how far along) and health), with the character's talents and gear as they are now,
  playing at once (paused on the pause menu only if something was fighting you). Coming back to the app while it's still
  open in the background is the same: it paused itself on the way out and carries straight on if you're safe.
- **Updates never interrupt play**: a newer version found while you're in the world (on coming back to the app, or now and
  then on a menu) is loaded when you're next on the character select (after Quit). A fresh launch always gets the latest.
- The engine's state is plain data, so it's stored as JSON (a test checks a reloaded run plays on exactly the same).
  **Bump `RUN_VERSION` in `src/ui/runSave.ts` when the engine's `State` changes shape**: an older run save is then
  not loaded as it is but **carried over** (Steve 2026-12-18: an update had been throwing the world away, quests and
  all): the zone it was in is laid out as the game lays it out now, and `carryOver` in `src/engine/sim.ts` puts the
  character's own part back onto it: where they stood (unless that spot is now inside something: then the zone's
  landing place), health, resource, the quests (each giver's and how far along), the quest zone, the breadcrumb, the
  run's tallies, the chests' timers, the pet's health and a fall (the corpse). The camps start afresh. Anything that
  no longer exists (a quest or zone gone) is dropped. `fitRun` in `src/main.ts` does this as the game opens.
- **Whose it is:** a run save names its character (the roster's id) and is only carried on by that character.
- **Two copies of the game open** (an old tab, or the app installed before the moves from /warrior/ to /farstead/, /laststand/ and /questfall/: they
  share this browser's saves): if the other one switches character, this one is stale and reloads instead of saving its
  run or level over the new character's (an Archer once came back level 17 that way, with the Knight's run).

## GitHub

- **Link a token** in Settings → Cloud save: a fine-grained token with repository access to `stephen-gale/questfall`
  and **Contents: Read and write**. The game checks it can write to the repo before keeping it.
- Saves go to **`progress.json` on the `saves` branch** (created from `main` the first time), one bundle of the three
  saves above plus the save counter. The `saves` branch never deploys.
- **Uploads**: when you pause or leave the app, finish a quest or a run, and a few seconds after the character changes
  (talents, gear, difficulty); nothing is sent if nothing has changed. Settings → Cloud save also has **Save now**.
  Uploads go one at a time; each write remembers the file's new version (sha), and on a conflict it re-reads and
  retries up to 3 times.
- **Loading**: when the game opens it loads GitHub's copy if that has been saved more times than this device's (the
  save counter, not the clock, decides), then restarts once. **Load from GitHub** (tap twice) replaces this device's
  save. Linking a token when GitHub already has a newer save offers that save rather than overwriting it.
- The service worker never caches GitHub (it only handles the game's own files).

## Characters

The character being played lives in `warrior-character`, `warrior-stats` and `warrior-run`; the others wait in
`warrior-roster`. Home is the character select: a card for each (class, name, level), by last played (the one in play first, then each by when it was put away, `left` in the roster; the test character always last), the one picked edged in gold (kept
for the session in `questfall-pick`; Enter world as another sets `questfall-enter`, swaps them in, reloads and goes
straight in). The run's save also holds `where` (the place it was left in) and the profile `city` (their city's name),
for the line under the name. **+ New** puts the current one away and starts a level-1; the **cog** by the name offers **Change name** and **Delete character**, which asks again first (the last character can't be deleted). Deleting the character
in play brings in the oldest other, or a new level-1 if it was the only one. Each swap reloads the game. The roster is
part of the GitHub save bundle.

**The test character** (roster id `test`, profile `test: true`): a level-30 Warrior with every zone open, added to the
roster as the game opens if it's missing and topped up every time (level 30, every zone in `recent.been` and its flight path in `recent.paths`); always the
last card before **+ New**, and it can't be deleted (`ensureTestCharacter` in `src/ui/roster.ts`). A first-time player
(no roster when the page opened) still gets the character select.
