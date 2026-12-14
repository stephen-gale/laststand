# Working on Questfall (repo: questfall; formerly laststand, farstead and warrior)

A mobile 3D hack-and-slash prototype, played **one-handed in portrait**, in **zones**, each its own map and only the one you're in loaded: **your town**, a big walled town kept from run to run (until "New town" at the foot of the flight master's list), where you set out; and the zones out in the wild, each laid out afresh every time you fly there (Gloomwood, the forest: a Torchlight II-style grid of 7 × 6 big chunks, joined like a maze (two or three camps each, or a landmark: a lumber mill, a tower, a farmstead, standing stones); and a zone for each biome, as big: the cave, crypt, swamp, snowfields and jungle (rooms and tunnels) and the desert, dragon peaks, haunted woods, wild plains and pirate cove (open ground; the cove with the sea along its north edge)). A **flight master** in town (and at each zone's flight point) flies you between them; each quest names the zone it sends you to.
Progression is early-WoW: a character kept between runs (levels to 30, a talent point per level; talents change the abilities), plate gear in a new class every five levels with suffix attributes and three fighting styles (weapon and shield, two-handed, dual wield; `docs/mechanics.md`), and a difficulty setting (Easy, Normal, Hard) with the mobs' levels scaling to the character's. In a run, quests follow one after another (collect items from one kind of mob, or slay some to summon the boss of the ground you're on, each fighting his own way, and defeat him) and give most of the XP and the gear; a run goes on until you fall or quit. Shrines buff you when you walk up to them. Two classes, each its own character: the Knight (plate, Strength, melee) and the Archer (leather, Agility, bows and crossbows only: `docs/mechanics.md`, Archer); the Mage is recorded in `docs/mage.md`.
**No time pressure:** nothing the player has earned may run out with time (no buff timers, no draining bars, no countdowns); end things by kills or actions instead (`docs/design.md`).
One thumb handles everything: Charge (the big button), the other abilities learned by level in an arc round it; WoW-style auto attack starts by itself when an enemy fighting you is in reach or attacks you (instant ones on a global cooldown; Overpower and Execute pop up when usable), the Hearthstone bottom left (his frame and his target's mirrored under him, as WoW), and dragging to move (fighting styles are picked on the Character screen); the warrior never moves or attacks on his own. No block button: dodge, parry and block are chances from gear and style. Not twitchy: the grind is the game, kept enticing. Uses the models from Dungeon Healer (`stephen-gale/healer`).
Every rule and number: `docs/mechanics.md`. The pitch, controls, feel and Steve's decisions: `docs/design.md`.

- Merge changes to `main` straight away unless Steve says otherwise. Pushing to `main` deploys to GitHub Pages
  (`.github/workflows/deploy.yml`, tests must pass).
- Keep the engine (`src/engine`) pure: no DOM, no timing, no `Math.random`. `step(state, input)` advances one fixed
  60 Hz tick and returns the new state plus `GameEvent`s; the UI (`src/ui`, `src/main.ts`) turns events into
  animation, sound, haptics and screen effects. New mechanics = new event types plus how the UI shows them.
- All randomness goes through the seeded generator in `src/engine/rng.ts`, kept in the state.
- Every number that shapes the feel lives in `src/engine/tuning.ts`. Attack animations are scrubbed to the combat
  timings (`clipFrom` / `clipImpact` / `clipTo`), so changing a wind-up never desyncs the animation.
- Feel first: hits need hit-stop, flash, sparks, sound, shake and a buzz; enemy attacks need a readable wind-up.
- Steve plays on an Android phone in portrait, one-handed: design for 393 × 744 first, tap targets at least 44 px,
  every control reachable by one thumb: a Diablo Immortal-style cluster in the bottom-right corner (big Strike, ability
  slots round it, positions in `src/ui/layout.ts`); drag above it to move.
- Run `npm test` before shipping, and check visual changes with `npm run shot` (builds, plays a few seconds headlessly
  at 393 × 744, screenshots into `shots/`). `#autotest` in the URL exposes `__game()`, `__set(fn)` and `__tp(x, z)`.
- Keep `docs/mechanics.md` in step with the engine: every change to abilities, talents, gear, shrines, run levels, enemies, camps, the rift or
  XP (`src/engine/mechanics.test.ts` checks the talent, shrine, suffix and enemy tables against the code). Record Steve's decisions in
  the table in `docs/design.md`.
- 3D models: `public/models/*.glb`, built by `scripts/build-models.mjs` from the CC0 packs (KayKit Adventurers and
  Skeletons, Medieval Hexagon and Dungeon Remastered on GitHub (the town's buildings from Medieval Hexagon's zip, `medieval_hexagon/` on this repo's `models` branch); the Forest Nature Pack, Resource Bits, Halloween Bits and Fantasy Weapons Bits and Character Animations zips and
  Quaternius's Ultimate Animated Animals (the wolf), Pirate Kit (the pirate cove's mobs and scenery, `pirate_kit/`, glTF, as `pk_*`), Easy Animated Enemy Pack (rat, spider, wasp, snake, frog), Animated Dinosaurs (the jungle's dinosaurs; `dinosaurs/`) and Nature Crops Pack (the swamp's plants and the desert's cacti; both FBX converted with FBX2glTF), the Fantasy Props MegaKit's props (`props_megakit/`, glTF with base colours only) and the Ultimate Nature Pack's trees and the snowfields' snowy trees, rocks and bushes (`ultimate_nature/`, FBX converted; simplified and drawn flat-shaded), on this repo's `models` branch; Quaternius raw files on the healer repo's `models` branch); new mobs are built headlessly in Blender (`pip install bpy` on Python 3.11; `scripts/blender/<mob>.py` builds, `scripts/blender/render.py` renders for checking; sources, `.blend` and renders on the `models` branch under `mobs/`, built into the game with `MOBS=`), humanoids on the KayKit rig with the shared head (`scripts/blender/head.py`: every humanoid with a human-like face calls `ground_head` last, so all faces match, grounded not chibi; beast-headed mobs such as the kobold build their own head instead), hand-painted WoW-style, original designs; scenery goes to `public/models/props/`
  (forest models as `f_*`, scaled by `FOREST` in `src/engine/world.ts` to match the knight). Keep every pack collected.
- Installable as an app: `public/manifest.webmanifest`, icons in `public/icons/` and the home screen's logo (`public/logo.webp`), both
  made by `python3 scripts/make-icon.py` (the knight charging down a rise at a goblin camp in the forest, `art/icon-scene.png` rendered by `scripts/render-icon-scene.py`, with the quest's gold sword top right), so the app icon and home match, and `public/sw.js` (offline, cache
  first then refresh). Bump `VERSION` in `public/sw.js` when adding or removing files in `public/`; `npm run shot`
  checks it's still installable.
- What's saved where (browser keys, the run in progress, the GitHub `saves` branch): `docs/saving.md`. Bump `RUN_VERSION`
  in `src/ui/runSave.ts` when the engine's `State` changes shape.
- Uses UK English.
