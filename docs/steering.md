# Steering notes for a new session: Questfall

## The project
- **Questfall** (formerly Last Stand): Steve's mobile 3D hack-and-slash (portrait, one-handed, early-WoW progression). It was called
  Farstead until 2026-12-12 and has been renamed back.
- **Repo:** `stephen-gale/questfall` (formerly `laststand`, `farstead` and `warrior`).
- **Live game:** stephen-gale.github.io/questfall/
- **Read first:** `CLAUDE.md` (the rules), `docs/mechanics.md` (every rule and number) and `docs/design.md`
  (Steve's decisions, newest first).
- **Done 2026-12-14:** the pirate cove, its own zone (`docs/mechanics.md`, the biomes' zones).
- **Done 2026-12-14:** the red canyons (`canyons` in the code, `savanna` till 2026-12-15; Stonetalon-like, rugged; the wild plains are the grassy zone), its own zone, holding the harpies and quillbacks. Its scenery is existing models recoloured in the view (`ALIAS` in `src/ui/world.ts`: `sv_*` kinds); its mesas are solid cells laid in `layCave`. New savanna mobs go in `SAVANNA_TIERS` (`src/engine/world.ts`) and the savanna list in `sim.test.ts`. The Storm Matriarch is a stand-in (the stormcaller at 3.9 m): her own model is the `Harpy (matriarch)` row of `docs/mobs.csv`.

## Workflow (Steve's standing rules)
- Commit and push to `main` straight away; that deploys to GitHub Pages. Check the deploy with
  `gh run list -R stephen-gale/questfall -L1 --json headSha,conclusion,status`.
- Push with `git -c push.negotiate=true push -q origin main`.
- Run `npm test` and `npm run shot` before shipping, and look at the screenshots in `shots/`.
- Keep `docs/mechanics.md` in step with the engine. `src/engine/mechanics.test.ts` checks the enemy, talent,
  shrine and suffix tables against the code: a new enemy needs a row with its exact HP, hit, wind-up and XP.
- Record each of Steve's decisions as a new row straight after `| Date | Decision |\n|---|---|\n` in `docs/design.md`.
- Bump `VERSION` in `public/sw.js` (now `warrior-v62`) when files in `public/` are added or removed.
- Bump `RUN_VERSION` in `src/ui/runSave.ts` (now 20) when the State or the world's layout changes.
- UK English. Keep on-screen text minimal. No time pressure: nothing the player has earned may run out with time.
- The engine stays pure (`src/engine`): no DOM, no timing, no `Math.random`; all randomness goes through the seeded rng.
- Steve wants honest, direct answers, and his usage limit is tight: work efficiently and don't over-iterate.

## Environment gotchas
- The shell can only reach GitHub. Don't try other hosts. Proxy errors about accounts.google.com or
  android.clients.google.com are Chromium noise.
- **Google Drive** is connected. `mcp__Google_Drive__download_file_content` saves each file to disk under
  `/tmp/claude-tool-results/...`, so packs Steve shares on Drive can be fetched one file at a time.
- **Model sources:**
  - Raw Quaternius monsters: the healer repo's `models` branch (`models/raw/`).
  - Animals, Easy Enemy Pack, props and the **Pirate Kit**: this repo's `models` branch
    (`git fetch origin models`, then work from `FETCH_HEAD`).
- **Building models:** `scripts/build-models.mjs` takes six positional pack directories and then the model keys to
  build. To build only a few monsters or animals, pass dummy paths and an empty Forest Nature Pack folder:
  ```
  mkdir -p /tmp/mb/F/KayKit_Forest_Nature_Pack_1.0_FREE/Assets/gltf
  ANIMALS=<animals dir> node scripts/build-models.mjs <raw dir> x x x x /tmp/mb/F <keys...>
  ```
- **Quick engine scripts:** `npx -y tsx file.ts`. Vitest hides `console.log` output.
- **Screenshots:** a Playwright script serving `dist/` with `#autotest` in the URL. `__zone()`, `__tp(x, z)`,
  `__set(fn)`, `__view` and `__THREE` are exposed. Put test gear in `localStorage['warrior-character']`, with
  `kind` and `material` on each item.
- Paid model packs must not go into the public repo, and nothing from Blizzard may either. CC0 packs are fine;
  CC-BY packs need a line on the credits screen.

## What was done on 2026-12-12
- **New mobs** from packs we already had:
  - Forest: orcs (with the wolves they keep), stags and foxes in their own packs. Wolves no longer mix with goblins.
  - Cave: spiked oozes, mushnubs and grown mushnubs.
  - Swamp: bog oozes and mirefins.
  - Crypt: ghosts and wraiths (they drift about rather than lying on the floor).
  - Desert: raptors.
- **The world grew to 10 × 8 chunks** with four new areas, each with its own mobs, boss, quests, light, floor and
  entrance dressing:
  - Dragon peaks (lava pools you can't walk on; the Ember Wyrm).
  - Haunted woods (hedge witches and spirits; the Hollow Hag).
  - Wild plains (wild animals only; Old Thunderhoof).
  - Jungle (rooms and tunnels; the Witch Doctor).

  Open-ground areas are listed in `OPEN_KINDS`. The new areas' scenery is the `WILD` table and `wildProps` in
  `world.ts`; their look is `buildWild` in `view.ts`. Their music borrows existing tracks (the `BORROW` map in
  `audio.ts`).
- **Plate sets** (2026-12-15): `scripts/blender/plate.py <mobs/knight/knight.glb> <out>` builds a set per class
  (plate_N.glb, Plate_<slot> objects skinned to the Knight's rig: body-fitted pieces are shells of his own meshes,
  the rest one-bone parts placed against his bones' heads, so a reshaped rig carries them). They go on the `models`
  branch under mobs/plate/; `build-models.mjs` merges them into knight.glb as `plate<N>_<slot>` nodes on his skin,
  hidden till worn (`wearSet` in `gearLook.ts`).
- **Leather sets**: `scripts/blender/leather.py <mobs/rogue/rogue.glb> <out>`, the same way (shared builders in
  `scripts/blender/armourkit.py`), merged into rogue.glb as `leather<N>_<slot>` (mobs/leather/ on `models`). The code
  trappings are gone.
- **Cloth sets**: `scripts/blender/cloth.py <mobs/mage/mage.glb> <out>` likewise (`cloth<N>_<slot>`, mobs/cloth/), and
  run on each race's Mage (mobs/mage_<race>/ → mobs/cloth_<race>/, `setsDir` in build-models). Changing any set means
  re-running it on the race bodies too.
- **Removed** the visor and the hood going up and down with the town: helm and hood just stay on when worn.
- **Renamed back to Last Stand**, and the repo moved to `laststand`.

## What was done on 2026-12-13
- **Mobs built in Blender, here:** Blender 5.0 installs as a Python package (`python3.11 -m venv v && v/bin/pip install bpy`)
  and renders with Cycles on the CPU (EEVEE needs a GPU). Don't name a script after a standard module (`inspect.py`
  crashed it). Steve's ranked list (CSV in the project files) is the order; the build brief is the "Complete mob build prompt".
- **The Harpy** (`scripts/blender/harpy.py`): KayKit's Rogue with wings, crest, tail, ruff, feathered skirt and talons,
  her atlas repainted; flocks on the dragon peaks and a Harpy Plumes quest.

## Whelps, drakes, the dragon and drakonid (2026-12-14)
- `scripts/blender/dragonkit.py`: the dragon family's shared kit. A winged quadruped rig (root, hips, chest, a neck
  chain, head, jaw, a tail chain, four legs, each wing an arm, forearm and four fingers) and its own five clips (Idle,
  Run, Bite with the strike at 55%, Hit, Death), keyed procedurally; the body lofted from elliptical sections and
  subdivided, horns, spikes, teeth and claws as cones, solid membranes; weights by distance to each part's bones. The
  texture is baked: position, normal, AO and each part's coordinates baked to images, then painted in numpy (spine
  stripe, belly plates, scale rows, veined membranes, horns pale to the tip). Glow eyes as `<Name>_glow`.
- `whelp.py`, `drake.py`, `dragon.py <out>` (the dragon is the Ember Wyrm, model key `wyrm`; built from the drake's
  joints, so build the drake first or keep them in step); a second arg gives a colour variant (whelp: black, green;
  drake: black, blue), written as its own GLB on the models branch, not in the game.
- `drakonid.py <KayKit Adventurers dir> <out> [black|blue]`: KayKit's Barbarian, its faces sorted into skin, leather
  and trim by the atlas swatch they were on, then baked and painted with the same kit; tail bones keyed into the six
  clips it plays; hunched rest pose. Mirrored parts must map `.l` to `.r` (KayKit's lower-case sides).
- Heads (redone the same day): `standard_parts` lofts the skull with squared, flat-bottomed sections (`head_square`,
  `head_flat`), the jaw below it (`jaw_scale`, `jaw_drop`, `jaw_top`), brows over the eyes, nostril knobs, and the
  teeth on the mouth line (`teeth_round`). The eye is placed from the head (`eye_at` = (f along, angle round),
  `eye_r`, `eye_tilt`), sets `P['eye']` with an orientation matrix, and `eyes()` then adds a slit pupil (`<Name>_pupil`).
  `paint` darkens the palate, a lip line, the eye sockets and the nostrils (`P['_face']`).
- `drakonid.py ... caster`: the Drakonid Flamecaller (`drakonidcaster.glb`): hood, tabard, small shoulder caps, a staff
  along the hand slot's +Y (KayKit's 1H clips hold it levelled ahead), the orb and chest ember a third material
  `<Name>_fire_glow`. Plays Idle, Running_A, Spellcast_Shoot, Hit_A, Death_A.
- Sources, blends, renders and the reference brief on the models branch under `mobs/<whelp|drake|dragon|drakonid|drakonidcaster>/`.

## Naga Tidecaller (2026-12-14)
- `scripts/blender/naga_caster.py <naga.blend> <out>`: runs on the Naga's build (run `naga.py` first); trident set
  aside, staff and orbs (a second material, `nagacaster_glow`: names ending `_glow` keep their light in the game and
  stay out of the hit flash), fin hood; a siren like the wiki's sea witches: the Naga's reptile head set aside for the
  Rogue's (moved onto the hunched head bone, `ground_head`, hair painted violet; in CHARACTERS), torso slimmed (third arg:
  the KayKit Adventurers dir, default /tmp/kk/adv); the atlas hue-shifted, new swatches painted where no UV lands.
  Ranged (`waterbolt` shots). Sources on the models branch under `mobs/nagacaster/` with its reference brief.

## Naga (2026-12-14)
- **The Naga** (`scripts/blender/naga.py`): KayKit's Knight with his legs, cape and helmet set aside, the hips and
  everything above them lifted 0.4 m onto a serpent's tail (a tube on a chain of `tail_*` bones from the root, so it
  stays on the ground; sway keyed into the five clips the game plays; the hips sink by the lift as he dies), fin crest,
  ear and arm fins, shell pauldrons, tassets and a trident; Naga Tidewardens in the cove's shallows, a Black Pearls quest.

## The shared head (2026-12-14)
- **`scripts/blender/head.py`**: `ground_head(rig)` warps every head on the KayKit rig (vertices weighted to the head
  bone, and meshes parented to it) into one grounded, less chibi face; its numbers are the `HEAD` table at the top.
  Run on its own, it writes the Knight, Rogue, Rogue_Hooded and Mage to `mobs/` (the game's knight, rogue and mage are
  built from those); `harpy.py` and `naga.py` call it just before export. Every new humanoid build calls it last.
- **`scripts/blender/body.py`** (2026-12-14): `slim_body(rig)` thins every humanoid's torso and limbs round their bones
  (call it before `ground_head`). The game still shrinks their heads and narrows them a little itself (`PROPORTIONS`
  in `src/ui/models.ts`), so Blender renders show heads bigger than the game does: judge sizes in game.

## Quillbacks (quilboar, 2026-12-14)
- **The Quillback Tusker** (`scripts/blender/quilboar.py`): KayKit's Barbarian with his head, bear hat, cape, shield,
  mug and axes set aside; a boar's head of its own (`Quilboar_Head`, face, ears: no `ground_head`, not in CHARACTERS),
  quills (`Quilboar_Quills`, 4-sided tapered tubes, two banded swatches), a hump, chest and furred belly as balls, kilt,
  rope belt and bandolier (`Quilboar_Torso`), hooves, bracers, claws, a thorn club; hunched as the kobold. Not slimmed
  (`body.py`): the bulk is the look. 8.5k triangles, one material. Colour variants a/b (grey hide and black quills,
  ruddy hide and rust quills) are atlases on the models branch, not wired.
- **The Quillback Earthcaller** (`scripts/blender/quilboar_caster.py`, run on `quilboar.blend`): sets the club aside and
  deletes the kilt's faces (they poked through), a long two-walled robe skirt whose lower rings follow the legs, red
  and teal atlas, teal quills, a root staff with a glowing stone (`earthcaller_glow`), beads; ranged, the `rock` shot.
- Reference brief and sheet: `mobs/quilboar/` on the models branch. Role variants still to do (mobs.csv), from a census of 24 named
  Classic quilboar: hunter (stalkers, thrown spears), thornweaver/mystic (healer), battleguard (the armoured Razorfen
  quilguards and defenders, elite), matriarch (boss caster) and the war boar (a beast).

## Kobold (2026-12-14)
- **The Kobold** (`scripts/blender/kobold.py`): KayKit's Rogue with her head, cape and weapons set aside; a rat's head
  built as pieces of its own (`Kobold_Head`, face, ears, ruff). It deliberately doesn't call `ground_head` (that would
  warp the rat's head too): the one exception to "every humanoid calls it". Nor is he in models.ts's CHARACTERS (whose
  heads the game rescales). A candle (its flame a second, glowing material), tail, claws, rag kilt and pickaxe; hunched
  by posing spine, chest and head and applying that as the rest pose, so every clip plays hunched. Kobold Diggers in
  the cave, a Candle Stubs quest.
- **Redone to the build prompt** (2026-12-14): reference briefs (`mobs/<mob>/reference-brief.md` on the models branch,
  wiki text plus Classic screenshots from static.wikia.nocookie.net, which the network allows: image paths are
  `/wowpedia/images/<md5[0]>/<md5[0:2]>/<File_name.jpg>`). The kobold, naga and harpy were reshaped to them. The naga's
  head is now a reptile's of its own (no `ground_head`; not in CHARACTERS); the harpy stands on stretched leg bones.
- **The Kobold Rockcaller** (`scripts/blender/kobold_geomancer.py`): opens kobold.blend, sets the pickaxe aside, adds a
  staff with a glowing crystal (`_glow` material) and rune-stones; ranged, a new `rock` shot.
- **The mob list** (`docs/mobs.csv`): Steve's ranked list with a Status column; mark each mob as it's built. A family's rows have a Form: `core` (the forms that make the mob done, chosen per family by what feels Classic WoW, the forms that were commonplace and iconic: often one melee and one caster, but two melee or two casters when that's justified) or `extra` (optional census variants, kept for browsing under More variants, never holding the mob back). Readable on a phone at https://raw.githack.com/stephen-gale/questfall/main/docs/mobs.html (`docs/mobs.html` + `mobs.js`, fetching the CSV live; not on GitHub Pages, where the installed game would open it).

- **Harpy Stormcaller** (`scripts/blender/harpy_caster.py`, run on `harpy.blend`): storm-violet plumage, cyan crest
  and tips, a crown of tall plumes, a glowing charm and sparks at her hands (`_glow`); ranged, a new `lightning` shot.
  Reference brief: `mobs/harpy_caster/` on the models branch. The harpy's slayer, ambusher and matriarch are still to do.

## Troll (2026-12-14)
- **One script, three roles** (`scripts/blender/troll.py`): KayKit's Barbarian rig and clips (his belt, strap and
  bracers kept as the troll's harness; head, hat, cape, shield and axes set aside). Shared slim body with a narrower
  torso and thinner limbs, then lankier: the arms' bones stretched (upper 1.32, lower 1.36) and the hands 1.4×, made
  the rest pose (bones' inherit_scale off while posing); hunched like the kobold. His own head (no `ground_head`): a
  loft with a hooked nose, a jutting jaw with tusks, horn-like ears, a mohawk of thick locks, war paint. One body
  writes troll.glb (spear), trollaxe.glb (throwing axe, axes on the back) and trollhexer.glb (mask, grass skirt, staff,
  `troll_glow` charm). Spear and staff are tilted in the fist (50° and 115° about the hand slot's X) so they're held up,
  not trailing, in KayKit's clips.
- **Tribes are palettes**: troll.py paints the atlas three times; build-models writes `troll-forest.webp` and
  `troll-sand.webp` beside the models (`tints` on the troll entry) and `TINTS` in `src/ui/models.ts` makes
  foresttroll / foresttrollaxe / sandtroll / sandtrollhexer from the jungle models with the atlas swapped. New tribe =
  a palette in TRIBES, a tint entry, and its EnemyTypes.
- New shot kinds: `axe` (the axe prop tumbling) and `hex` (a green bolt).
- Reference brief and the census sheet: `mobs/troll/` on the models branch. Still to do (mobs.csv): shadow hunter,
  berserker, warrior, blood drinker, shadowcaster, scout, wolf rider.

## Murloc (2026-12-14)
- **The Murloc Shorerunner** (`scripts/blender/murloc.py`): KayKit's Rogue rig and clips with every one of her meshes
  set aside; the whole body is new geometry weighted to her bones (a frog-fish head with a cheek-to-cheek mouth of
  needle teeth, a pale dropped jaw, bulging eyes, square scale-markings, a crest of fin-spines; pot-bellied torso;
  thin limbs shading to webbed hands and feet; a fishing spear). No `ground_head`, no `slim_body` (beast head, limbs
  built thin). Hunched like the kobold (rest pose applied). Its atlas is painted from a palette; variant-a (blue,
  yellow fins) and variant-b (violet) textures are written beside it.
- **The Murloc Tideseer** (`scripts/blender/murloc_caster.py`, run on `murloc.blend`): variant-a's colours, a
  driftwood staff with an open clam and a glowing pearl (`murloc_glow`), shell necklace; `waterbolt` shots.
- Reference brief: `mobs/murloc/reference-brief.md` on the models branch. Variant census (57 wiki images, 8 tribes): still to do
  the netter (nets that root), oracle (healer), hunter (throws spears, pet crab), nightcrawler (poison, backstab) and
  a king/elite. Heads sit low: spine 40°, chest 38°, head −78° (Steve: "their heads should be lower").
  Long arms, muscled shoulders (Steve): upper and lower arm bones stretched 1.5× in edit mode (hands moved out, kept
  their size), a deltoid over each shoulder, and the upper arms turned down and forward at rest so they dangle in every
  clip. The Tideseer finds its staff line from the hand's pose in Idle, so the staff stands upright.

## Gnoll (2026-12-14)
- **The Gnoll Scavenger** (`scripts/blender/gnoll.py`): KayKit's Barbarian (his strap, big buckled belt and bracers
  kept; head, hat, cape and weapons set aside), slimmed with `slim_body` (S3), paws and forearms grown
  (`gnollkit.grow`), then a hyena's head of his own (no `ground_head`; not in CHARACTERS), a mohawk mane running down
  over a spotted hump, a short tail, ragged rags and a cleaver; hunched deep (spine 30°, chest 34°, head −62°) as the
  rest pose, so the hump rises over his head as in the Classic screenshots. Shared builders in
  `scripts/blender/gnollkit.py`; it remembers the upright bone matrices on the rig (`keep_rest`), so the variants
  design parts upright and `Part.build(carry=True)` carries them through the hunch.
- **Gnoll Spirithowler** (`gnoll_mystic.py`, on gnoll.blend): hood, feathers, shoulder skulls, long robe, staff with a
  storm orb (`gnoll_mystic_glow`); ranged, the `lightning` shot. **Gnoll Mauler** (`gnoll_brute.py`): spiked pauldrons
  and collar, belly plate, two-handed maul (`2H_Melee_Attack_Chop`), drawn bigger, poise. Gnoll packs in the Highbough Wilds
  (scavengers near the start, then with a spirithowler, then led by a mauler); a Gnoll Manes quest; a Pack Breaker
  achievement family. Alpha (elite), poacher (skirmisher) and runt rows still to do. Brief, census and sources:
  `mobs/gnoll/` on the models branch.

## Leper gnome (2026-12-14)
- **The Leper Gnome Scrapper** (`scripts/blender/gnome.py`): KayKit's Barbarian (body, arms, legs and head kept; hat,
  cape and weapons set aside; his beard split off into a hidden `Gnome_Beard`), slimmed with `slim_body`, hands and
  boots grown; a chin and jaw ball (the head's mesh is open where the beard was), a big bulbous nose, moustache,
  huge pointed ears, dark tufts, brass goggles with glowing green lenses (`gnome_glow`); then `ground_head` over all
  of it. Sickly yellow-green blotched skin, off-white tunic, a big spanner. Not in CHARACTERS (the big head is the
  look), HEIGHT 1.3, so a gnome stands well under the knight's shoulder.
- **Leper Gnome Sparkwright** (`gnome_caster.py`, on gnome.blend): the beard back on, bushier, hair and beard
  orange-red, red lenses (on the atlas), grey work shirt, black gloves, a rust-red apron, and a coil-wound spark rod
  with a glowing ball (`sparkwright_glow`); ranged, the `lightning` shot. In the snowfields (one gang per tier); a
  Glowing Cogs quest; a Cog Breaker achievement family.
- **Leper Gnome Radguard** (`gnome_defender.py`, on gnome.blend; made core by Steve): the head and all on it set
  aside inside a round red diving-bell helmet (green glass window, `radguard_glow`; brass valves, fin, antenna), a
  brass collar, red pads, a flame-striped red rad suit, magenta gloves, brass boots, a short sword (Slice_Diagonal).
  HEIGHT 1.45 (the helmet, fin and antenna count in it). Census extra left on the mob list: mech-suit boss. Brief, census and sources: `mobs/gnome/` on the models branch.

## Centaur (2026-12-14)
- **The Centaur Warhoof** (`scripts/blender/centaur.py`): KayKit's Barbarian from the waist up (his rig and every
  clip), lifted onto a horse's body built new: a `barrel` bone (the hips now hang from it) and four three-bone legs
  (`leg_fl_0..2` etc.) plus a two-bone tail. The horse's motion is keyed procedurally into the five clips the game plays,
  each leg solved by a two-bone IK so the hooves stay planted: a trot, a rear-and-stamp attack timed to the chop, a jolt,
  and a fold-down death; the man's own hip motion is damped. Colour variants: `python centaur.py <kk> <out> violet|green`.
- Reference brief and variant census (35 named centaurs): `mobs/centaur/reference-brief.md` on the models branch.
- **The Centaur Windseer** (`scripts/blender/centaur_caster.py`, run on `centaur.blend`): the Barbarian's torso set
  aside and KayKit's Rogue's put on the same rig, lifted; her atlas swatches copied into the centaur's; a golden staff
  with a storm orb (`centaurcaster_glow`); `lightning` shots. The horse's motion lives in `scripts/blender/centaurkit.py`
  (shared IK keying), so the caster keys Spellcast_Shoot too.
- **The Centaur Ironhoof** (`scripts/blender/centaur_mauler.py`, run on `centaur.blend`): the warhoof's man kept (his
  axe, thorn band and topknot set aside), a spiked red cap fitted to the grounded head, a cuirass measured round his
  body, a peytral raycast onto the barrel's chest, plate cuffs on every cannon and a two-handed warhammer built in the
  handslot's frame; the horse keyed into 2H_Melee_Attack_Chop with centaurkit.
- Still to do (mobs.csv rows, extras): the archer and the khan (elite).

## Ogre (2026-12-14)
- **The Ogre Bruiser and Ogre Twinmage** (`scripts/blender/ogre.py`, one build writing `ogre.glb` and `ogremage.glb`, as the
  trolls): KayKit's Barbarian (head, hat, cape, shield, mug and axes set aside), his own body blown up round its bones
  (`inflate`; the tunic's fur hem cut off) so the joints still bend, then new bulk over it (belly, chest, hump, shoulders,
  forearms, fists, thighs, feet), a small head of his own (no `ground_head`; not in CHARACTERS), striped cloth bracers
  and a loincloth; hunched (spine 8°, chest 16°, head −24°) as the rest pose. Not slimmed: the bulk is the point. Each
  role exports with its own atlas (the bruiser tan-gold and blue, the twinmage blue and crimson); two colour variants
  (`ogre-variant-a` bone-white and red, `-b` red and charcoal) written for later (TINTS candidates). The twinmage casts
  `fireball` (`Spellcast_Shoot`); both walk (`Walking_A`). Reference brief and census (82 named ogres): `mobs/ogre/` on
  the models branch. Shaman, warlock, lord, Gordok guard and king rows still to do.

## Orc (2026-12-14)
- **The Orc Grunt** (`scripts/blender/orc.py`, type `orc`): KayKit's Barbarian (strap, belt and bracers kept, in Horde
  red and black), `slim_body` with bulk kept (torso 0.92 × 0.86, limbs 0.9), forearms, fists and feet grown with
  `gnollkit`; a head of his own (no `ground_head`: a brute's face, not a man's; not in CHARACTERS), the shoulder
  mantle repainted as bare trapezius, KayKit's round mitts cut away for built fists (four curled fingers, knuckles,
  thumb), a spiked red pauldron, a war-cloth, a war axe and a round shield; a light hunch (spine 12°, chest 12°,
  head −26°) as the rest pose. Variant skins: `orc-variant-a` (grey) and `-b` (slate-violet) textures, not wired.
- **The Orc Doomcaller** (`orc_caster.py` on orc.blend, type `orccaster`): robe skirt weighted from the hips to each
  leg, stole, horned skull pauldron, braided beard, a skull staff turned upright in the fist (`STAFF_TURN`), violet
  `orc_caster_glow` orb and shadowflame; a new `shadow` shot (violet). Extras still to do (mobs.csv): warlord
  (elite plate), shaman, assassin, tracker (spear), berserker (two-handed). Brief and census: `mobs/orc/` on models.

## Night elf (2026-12-14)
- **The Nightwood Sentinel** (`scripts/blender/nightelf.py`): KayKit's Rogue (cape, crossbows, knives set aside),
  `slim_body` then `ground_head` (in CHARACTERS), violet skin, teal hair with a long tail down her back, glowing silver
  eyes (`nightelf_glow`), long swept ears, a silver breastplate with a gold crescent, great swept pauldrons with violet
  fins, a plated belt skirt, violet striped leggings and lacquered gauntlets and greaves, a crescent glaive
  (`1H_Melee_Attack_Slice_Diagonal`). **The Nightwood Druid** (`nightelf_druid.py`; Steve: like WoW's druids): KayKit's hooded Rogue, the same
  kit of ears and builders (`nelfkit.py`), long green hair falling from the hood, a brown hooded robe with a skirt of
  panels to the ankles, a leaf-green sash, a leafy staff with a glowing seed (`nightelfdruid_glow`; eyes
  `nightelfdruid_eye_glow`), the `lightning` shot. Both drawn the knight's height (1.9 m; Steve).
  In Moonwood, their own zone (Steve's choice: `moonwood`, open ground, violet groves carved like the red canyons' mesas, `mw_*` ALIAS scenery; boss the Night Warden = the sentinel drawn 3.8 m; Break the Watch slay quest);
  Moonsilver Sigils quest; Moonfall achievement family. Brief and census (39 wiki images): `mobs/nightelf/` on the models
  branch. Highborne ghost, cultist, druid of the claw, fang lord, Highborne summoner and Silverwing elite rows to do.

## Human outlaws (2026-12-14)
- **The Redmask Cutthroat and Redmask Firebrand** (`scripts/blender/human.py`, then `human_caster.py` on its
  `human.blend`): KayKit's Mage (hat, cape, wand, staff and spellbooks set aside), `slim_body` and `ground_head` (in
  CHARACTERS in `models.ts`). The mask is a shell laid on the head by casting rays at it (`BVHTree`), drawn taut across
  the face and hanging straight from the chin, built before `ground_head` so it's warped with the face; a band round the
  back, a knot and tails, a point over the throat. The coat repainted as a leather jerkin (the forearms moved onto a
  bracer swatch), two-lame studded pauldrons, a short sword in `handslot.r`. The firebrand: a flared robe skirt (its
  lower rings weighted to the thighs), a black mantle, a staff with a glowing `firebrand_glow` ember; `fireball` shots.
  Enemy types stay `woodbandit` (Redmask Cutthroat) and `bandit` (the desert's Dune Bandit: the cutthroat's model with
  `human-sand.webp`, TINTS); the firebrand is `banditmage`. Reference brief and census (98 wiki images):
  `mobs/human/` on the models branch. Scarlet Crusade, Syndicate, Bloodsail and Dalaran rows are extras.

## Ghoul and zombie (2026-12-14)
- Two melee forms, the two the Classic undead are made of (Steve: two melee is fine when it's what feels like Classic):
  **the Gravegnaw Ghoul** (`ghoul`, `scripts/blender/ghoul.py`) and **the Mouldering Dead** (`zombie`,
  `scripts/blender/zombie.py`), which replaces the Quaternius zombie in the crypt and the haunted woods.
- Ghoul: KayKit's Barbarian slimmed hard, arms and shanks stretched (pose scale baked; the hips raised by what the legs
  gained), hunched deep (spine 28°, chest 36°, head −58°), a head of his own (domed skull, heavy brow, glowing eyes,
  a huge underbite full of fangs; no `ground_head`, not in CHARACTERS), lank black hair, ribs and a belly wound, long
  blood-dark fingers with hooked claws, bandaged legs, a ragged loincloth. Clips: Running_A and
  Dualwield_Melee_Attack_Slice (a two-claw rake). Ghoul packs in the crypt and the haunted woods; a Ghoul Talons quest.
- Zombie: the Barbarian's body with the Knight's bare head moved onto his rig (one rig), `slim_body` then
  `ground_head` (in CHARACTERS), slumped; teal skin, lank hair, glowing eyes, a gaping mouth, the left forearm's bone
  bare, arrows in his back, violet sash, torn trousers. The Skeletons pack's clips are imported into the build (same
  rig) for `Walking_D_Skeletons`, the shamble; its floor pose pulls the arms off a whole body, so the zombie still lies
  and rises by its death clip. Attack: `2H_Melee_Attack_Chop` with empty hands (both fists overhead).
- Colour variants (plague green, flayed red for the ghoul; plague green, drowned grey-violet for the zombie) are
  textures on the models branch, not wired in. Census (51 wiki images) in `mobs/ghoul/reference-brief.md`; extras on
  the mob list: ghoul berserker (spiked brute), plague-spewing ghoul, troll zombie, the abomination-like horror.

## Tauren (2026-12-14)
- **The Blackmane Hornbreaker** (`scripts/blender/tauren.py`): KayKit's Barbarian (head, hat, cape, shield, mug and axes
  set aside; his rig and every clip kept), not slimmed; a bull's head of its own (`Tauren_Head`, a loft of rings; no
  `ground_head`, not in CHARACTERS), face paint from the head's UVs (u back to nose), horns, droopy ears, brass nose
  ring, black dreadlocks, a hair mantle over the hump, fetlock tufts, cloven hooves, a tail, a red pauldron and a
  painted totem maul in `handslot.r`; hunched (spine 12°, chest 22°, head −38°) as the rest pose. Locks that point
  back read as quills from the game's high camera: keep the mane hanging down, lying on the hump. Colour variants
  (brown with red paint, ash-grey with blue) written as atlases beside the main one; not wired in yet (TINTS could).
- **The Blackmane Spiritcaller** (`scripts/blender/tauren_caster.py`, run on `tauren.blend`): maul set aside, loincloth
  faces deleted, a green robe skirt, a horned-skull staff with a storm orb (`taurencaster_glow`), `lightning` shots.
- Reference brief and census (27 wiki pictures): `mobs/tauren/reference-brief.md` on the models branch. Extras to do:
  stomper, reaver, naturalist, bandit, elder crone.

## Deathless (Forsaken, 2026-12-14)
- **Deathless Warden** and **Deathless Plaguebrewer** (`scripts/blender/forsaken.py <kk> <out> warden|brewer`): the
  free risen dead of Classic's undead race (our own name, renamed from Gravebound so it doesn't clash with the Gravegnaw Ghoul (Steve); the game avoids Blizzard's proper nouns, as with the
  quillbacks). One script, two bases on KayKit's rig: the warden is the Knight (plate repainted as grey scale mail with violet bands; cape,
  swords and shields set aside) keeping his helm (skinned to the head bone, blackened iron, violet trim) with an iron
  breastplate, heavy two-plate spiked pauldrons over a thin ragged lavender shawl, bone through the skin at the elbows
  and knees, clawed bare toes, a long violet tabard and a cleaver-axe, after the deathguards; the brewer is the Mage's
  robe in dark green (hat, cape, staff and books set aside) let down to the ground by a skirt from the belt, the
  Knight's head (her bearded one set aside) in a deep dark-green hood (`hood()`), vials at the belt and a flask to throw
  (`Throw` clip, the green `hex` shot), after the apothecaries. Steve's rejections, in order: a puffy pale cowl and
  mantle ("marshmallows"), a tall flared collar, cape and slicked hair ("vampires"), a pointed violet hood ("an
  onion"); he asked for a helm and better armour on the warden and a long hooded dark-green robe on the brewer. The
  Knight's hair is cut away above the brows on both (it pokes through anything worn on the head). Both: corpse skin, the eyes' faces on a glow material (`forsaken_glow`), the lips rotted to a jawbone
  and teeth, sunken cheeks, the slim body thinner still, a slight stoop, then `ground_head`; in CHARACTERS.
- **Deathless Deathstalker** (`forsaken.py ... stalker`, made core by Steve): the Rogue's body and knives (drawn 1.25x, skinned
  to the hand slots), the Knight's head, a close dark-plum cowl (kept round and close, not a tall point: Steve called the
  warden's pointed hood an onion), studded leather pauldrons and bracers, bone at the elbows and knees, clawed bare toes,
  a lower crouch; Dualwield_Melee_Attack_Stab; HEIGHT 1.8.
- In the haunted woods (Tirisfal/Silverpine's kin), in bands of three to five, a Plague Vials quest, a Back to the
  Grave achievement family. Kept apart from the skeleton and ghoul rebuilds (bare bones and mindless dead): these are
  clothed, armed and thinking. Brief and census (36 Classic Forsaken): `mobs/forsaken/` on the models branch.
  Deathstalker, dark ranger, shadow priest and executor rows still to do (extras).

## Goblin (2026-12-14)
- **The Goblin Prospector** (`scripts/blender/goblin.py`): KayKit's Barbarian (strap, belt, bracers kept), slimmed past
  S3 (`slim_body` with torso 0.6/0.68, limbs 0.6), arms stretched (upper 1.16, lower 1.2) and hands and boots grown,
  then a head of his own (a loft: no `ground_head`, not in CHARACTERS): huge sideways ears, a long hooked nose, a wide
  grin of square teeth, a small chin, a heavy brow, a black topknot in a brass ring; striped shoulder rolls; a pickaxe.
  Hunched (spine 16°, chest 14°, head −26°) as the rest pose, with `keep_rest` so the variants build upright.
- **Goblin Fireslinger** (`goblin_caster.py`, on goblin.blend): rust-orange vest, goggles, a satchel of bombs and a
  fireball on his right hand (`goblin_glow`, `goblin_core_glow`); the `fireball` shot. **Goblin Bruiser**
  (`goblin_bruiser.py`): spiked pauldrons, breastplate, collar, spiked mace and buckler; the old `hobgoblin` type keeps
  its id and stats (saves, quests) but is drawn as the bruiser. `gnollkit.open_parent` now takes the rig and material
  names, so any family can layer variants that way.
- Brief, census (35 wiki images) and sources: `mobs/goblin/` on the models branch. Sapper, tinker, shiv and pirate are
  extra rows in mobs.csv (Steve: no hobgoblins; WoW has no brute goblins).

## Dwarves: the Embervein (Dark Iron-style) dwarves (2026-12-14)
- **The Embervein Ironguard and Embervein Firebinder** on the dragon peaks (Blackrock country: lava, golems and dragonkin),
  from Classic screenshots of 64 named Dark Irons. `scripts/blender/dwarf.py` builds the Ironguard on KayKit's Barbarian
  (hat, cape, mug and axes set aside; head, beard and round shield kept): legs shortened to 0.62 by scaling the leg bones
  in pose and applying it as the rest pose, the hips lowered to match (so the clips still plant his feet), the torso and
  arms broadened with `slim_body` run outwards (a dwarf's bulk is the point), then `ground_head` broader in the jaw at
  scale 0.66 (not in CHARACTERS: no in-game stretch). Parts built after the head reshaping, from its measured shape: the
  spade beard and braids, helm, pauldrons, breastplate, belt, tassets, mail skirt, hammer, toe caps. The eyes glow (the
  head's eye faces on `dwarf_glow`). `dwarf_caster.py` opens dwarf.blend, sets the warrior's kit aside (listed on the rig
  as `ironguard_kit`) and adds the robe, mantle, cloth pauldrons, hair cap, topknot, fringe, circlet and caged-ember staff
  on a repainted atlas copy; the staff's angle is found from where the hand points in Idle, so it stands upright.
  `fireball` shots. Sources: `mobs/dwarf/` on the models branch. Rifleman, slaver, sapper, tunneler, priest, ambusher and
  noble rows are extras on the mob list.

## Skeletons (2026-12-14)
- **The bare skeleton** (`scripts/blender/skeleton.py`, the Skeleton Rattler, type `minion`): KayKit's Skeleton Minion
  rig (every Skeletons-pack clip, the crypt's lie-on-the-floor and awaken ones too); his chibi body set aside, his skull
  cut down (0.35 × 0.40 × 0.40, the face drawn longer) with the glowing eyes shrunk into black sockets. The rig is
  stretched gangly in edit mode: everything from the hips up lifted 0.55, the legs stretched back to the ground (hips
  drawn in to x 0.13), the arms × 1.4. The clips' hips keys are lowered by the lift as the hips near the floor, so the
  lying and death poses still lie on it. New bones built with `gnollkit` (tubes and balls, 1.5 × real thickness so they
  read): ribcage, spine, pelvis, collarbones, big hands with curled fingers, big splayed feet; rope belt and rags; a
  rusty sword in `handslot.r`. Atlas painted from a palette; `skeleton-blue_texture.png` is the archer's colours.
- **Role variants**, each opening `skeleton.blend` (`skelkit.py`: `open_skeleton`, `dome`, `spike`, `flap`):
  `skeleton_warrior.py` (type `brute`: helm, horns, pauldrons, tunic, tabard, bracers, fur cuffs, boots, falchion;
  also the Chieftain and his guards), `skeleton_mage.py` (type `skelmage`, and the Lich at 4.2 m: violet fire on the
  skull and in the eyes, `skeleton_mage_glow`; the staff turned upright in the fist, `STAFF_TILT` 115°),
  `skeleton_archer.py` (type `archer`: the blue atlas, a quiver; the game still hands him the crossbow prop). Weapons are
  built in, so `enemyFigure` no longer attaches blades, axes or staffs to skeletons. Not in CHARACTERS (heads are theirs).
  Heights: Rattler and Archer 1.91, Warrior 2.4, Mage 2.43 (its fire). Brief and census (47 wiki images):
  `mobs/skeleton/` on the models branch. Bonecaster, warlord, berserker, labourer and bone construct rows to do.

## Furbolgs (2026-12-14)
- **Furbolg Ravager** and **Furbolg Totemcaller** (`scripts/blender/furbolg.py`, one script, both GLBs): KayKit's
  Barbarian (head, hat, cape, shield, mug and axes set aside; rig and clips kept), not slimmed; a bear's head of its
  own (`Furbolg_Head`, a loft of rings, u back to nose; no `ground_head`, not in CHARACTERS), open jaw with fangs,
  round ears, feather fans behind them, hump, claw necklace, green-teal loincloth, big tan paws with claws; arms
  stretched (upperarm 1.1, lowerarm 1.2, hand 1.25) and hunched (spine 14°, chest 26°, head −44°) as the rest pose.
  Parts named `FurbolgW_*` go only in the ravager, `FurbolgS_*` only in the totemcaller. The staff is built after the
  hunch, along the slot direction that points up at Idle frame 10 (as the dwarf firebinder's). Spikes along the hump
  read as a hedgehog: keep tufts lying down the arms.
- Colour variants (Foulweald blue-grey, Blackwood black) as atlases on the models branch, not wired in (TINTS could).
  Census and brief: `mobs/furbolg/reference-brief.md` on the models branch. Extras: pathfinder, den watcher, avenger,
  mystic, chieftain.

## Wolves (2026-12-14)
- **The Timber Wolf** (`scripts/blender/wolf.py`): Quaternius's Ultimate Animated Animals wolf (KayKit has no quadruped),
  its armature and all twelve clips kept. Reshaped (snout drawn out, ears 1.5× and swept back, paws 1.2×, deeper
  shoulders) and the head carried low (neck −16°, head +12°, baked into the rest so every clip keeps it), then dressed
  in thick four-sided spikes skinned with their root's weights: the hackle crest (peaking over the shoulders), a ruff
  at the cheeks and throat, a back ridge, elbow and thigh tufts, a spiked tail, four claws a paw and fangs. ~8,000
  triangles, one material plus `wolf_glow` (the eyes).
- Painted through a gradient atlas (u = shade, v = band: body, hackles, claws, teeth, nose, eyes): each palette is a
  texture on the same layout. `wolf-canyon` is the red canyons' light brown **Canyon Wolf** (type `canyonwolf`, TINTS;
  Steve: no ice wolves, so the Husky and the snowfields' packs went; wolves only in the Highbough Wilds and the canyons);
  `wolf-silvermane` (2026-12-15) is the Hinterlands' silver-white **Silvermane Wolf** (type `silvermane`, TINTS), parked
  in the wild plains' highlands until that zone ships: `farmCountry` in `world.ts` keeps its packs up there (with the
  owlbeasts), where half the lowland beasts' camps become theirs. `wolf-variant-a` (prairie tan) and `-variant-b` (black) wait on the models branch for a
  zone that wants them (`-variant-b` would do for the Silvermane Stalker extra).
- `scripts/blender/render.py` frames quadrupeds' length with `LONG=1`.
- Brief, census (40 wiki images: one wolf model in many palettes, plus the bigger worg) and sources: `mobs/wolf/` on the
  models branch. The worg is an extra row in mobs.csv.

## Spiders (2026-12-14)
- `scripts/blender/spider.py <Spider.glb> <out> widow|lurker` (Quaternius Easy Enemy spider: no KayKit spider rig).
  The source's armature and five clips are kept; its chibi mesh is set aside and every part is new, built in world
  space (the rig is scaled 100 and turned, so parts take `matrix_parent_inverse`), each leg's shin blending into its
  foot IK bone (which the clips plant). One painted atlas plus a `<key>_glow` eye material; variants a/b as textures.
- Types: `spider` (Shadeweb Widow, the cave; 0.95 m) and `spiderlurker` (Thornleg Lurker, Moonwood nests; 1.05 m; Steve had both made smaller).
  Quests Spider Silk and Clear the Webs; achievements family `spiders` (Web Breaker, out of Pest Control).
- Census (45 wiki images) and brief: `mobs/spider/` on the models branch. Tarantula, venomspitter, broodmother and
  mist creeper rows are extras.

## Raptors (2026-12-14)
- **Dune Raptor** (red canyons) and **Velociraptor** (jungle) are one model, `scripts/blender/raptor.py`, on
  Quaternius's Velociraptor (Animated Dinosaurs, `dinosaurs/Blends/Velociraptor.blend` on the models branch: the
  .blend, not the FBX-converted glb, whose bones are broken). The pack's mesh sits under a 3.5x parent-inverse: the
  script bakes it into the mesh first so verts and bones agree. Stood up (Body -14°, Neck -12°, Head +24°, Tail1 +10°,
  applied as rest with the leg IK kept); the pack's head cut away and a new one built in the Head bone's frame
  (`hp(s, x, z)`, scaled by HK), lower jaw on a new `Jaw` bone (+X opens it) keyed into every clip; a Hit clip added.
  Clips renamed Idle, Walk, Run, Jump, Bite, Death, Hit.
- Head (v3, after Steve's "low poly, budget"): skull and jaw are fused ellipsoid blobs in the head frame (cranium,
  snout, brows, nasal ridge, jaw muscles, chin, throat), voxel-remeshed, smoothed, cut at the mouth line and decimated
  (~3.3k + 1.7k tris); body subdivided once with creased claws. About 12.8k tris in all.
- Texture: masks (part id, gradient/belly, stripes from a Wave texture on object coordinates) and occlusion baked in
  Cycles, palettes painted on them in numpy, saved at 512 px in 96 flat colours (lossless webp went from 330 KB to
  85 KB). Palettes: `raptor` (violet), `raptor-jungle` (TINTS for the velociraptor), variants a (blood red) and b
  (orange, teal stripes) on the models branch. Eyes are `raptor_glow`, untextured, so a tint leaves them alone.
- Brief and census: `mobs/raptor/reference-brief.md` on the models branch. Extra: the matriarch (elite).

## Bears (2026-12-14)
- **Highland Grizzly** (`scripts/blender/bear.py`): Quaternius's wolf rig and all twelve clips kept, its mesh set aside
  (`removed-original-parts`) and a new body grown round the bones from metaballs (a lone blob's surface sits at about
  0.58 of its radius), voxel-remeshed, smoothed, decimated and smooth-shaded; skinned by bone heat (IK and pole bones
  kept out). Neck lowered and head pitched up as the rest pose. Jaw and mouth are their own blob families, rigid on
  `Head`, the jaw open 26°. Claws, fangs, nose and glossy black eyes with a catchlight (Steve: no glow) in `bear_bits`; flat fur tabs only at the belly
  and the backs of the forelegs (`bear_fur`): shingles over the hump read as pine-cone scales and a cheek ruff as
  flaps, so the coat's fur is painted (stretched noise baked in Cycles, frosted tips where it faces up). About 6,800
  triangles, one 512 px atlas. Black bear and white bear atlases (`bear-variant-a/b`) on the models branch, unwired.
  Brief and census: `mobs/bear/reference-brief.md` on the models branch. Extra: plagued bear.
- Face (Steve: "more like the reference, especially around the brow"): a low flat wedge of a skull running into a long
  muzzle, tan only on the snout; a heavy scowling brow (`bear_brow`, its own chain of blobs laid on the face by raycast,
  so the skull's blobs can't smooth it away; low over the nose, rising outwards, thickest over the eyes); the eyes set
  under it; ears set back with tan insides; snarl wrinkles across the bridge. (Ellipsoid rotations from
  `rotation_difference` onto a near-opposite axis spin the other axes arbitrarily: build the frame by hand.)

## Devilsaur (2026-12-14)
- **Tyrant Devilsaur** (the jungle, type id `trex` kept, HEIGHT 4.2): `scripts/blender/devilsaur.py`, raptor.py's
  pipeline on Quaternius's T-rex (`dinosaurs/Blends/Trex.blend`; its mesh under a 1/3 parent-inverse, baked in;
  the pack's teeth and tongue hang off the Neck bone, cut by material). Reared up (Body -18°, Head +22°, Tail1 +12°),
  own head of fused blobs (HK 1.18 after Steve found 1.35 too big; painted as the body so it isn't a stuck-on colour; tail thickened and drawn out 45%, smoothing 8 so the knobs survive), Jaw bone, bone spikes on the spine bones.
- (Until 12-15, replaced by blotches) Tiger stripes: a band wave along Y on the body, along Z on the thighs (part id LIMB, set per face: mixed ids across a
  face's corners blend into other parts' colours and draw pale seams), threshold 1.02 - 0.55·stripe so they taper out.
- Markings (Steve 12-15: orange, no stripes): Voronoi blotches + freckles on noise-warped object coords, fading down the flanks, a dark saddle; scale seams painted. Palettes: devilsaur (orange, in game), devilsaur-ironhide (green) and variant-a (pale blue-violet) on the models branch, mobs/devilsaur.

## Boars (2026-12-14)
- **Ridgeback Boar** (type `boar`, wild plains): `scripts/blender/boar.py` on Quaternius's Bull (Ultimate Animated
  Animals, `animals/glTF/Bull.gltf` on the models branch; the packs have no pig), rig and all 13 clips kept. The body
  let down 0.5 onto its legs (the feet's IK targets stay put, so the legs bend), the neck dropped, applied as rest;
  belly deepened, a hump over the shoulders, the back sloped to the rump, legs and tail thinned; the bull's head cut
  away and a boar's lofted in its place (`hp(s, x, z)` frame, tusks, flat pink nose disc, ears). The pack's faces come
  apart (flat shading), so the script merges them before subdividing once and decimating back (smooth, about 3,750
  triangles); crest, ruff, belly fringe, hoof tufts and tail tuft are flat blades (about 4,000). Masks baked in Cycles
  (part, belly, back), mottling from a Voronoi on object coordinates, occlusion; palettes in numpy. Saved with an
  octree quantise: median cut dropped the small pink nose into the skin colour.
- Palettes: `boar` (mottled grey), variants a (blue-black, crag) and b (tawny, goretusk) on the models branch, unwired.
- Brief and census: `mobs/boar/reference-brief.md` on the models branch. Extras: the armoured war boar (the
  quilboar's battle boars, already a row) and the plagued boar.

## Scorpids (2026-12-14)
- **Sandsting Scorpid** (`scripts/blender/scorpid.py`): Quaternius's Easy Enemy spider rig and its five clips kept
  (renamed `Scorpid_Idle/_Walk/_Attack/_Hit/_Death`), its mesh set aside (`removed-original-parts`). Each leg chain is
  shrunk toward the ground under its hip (uniformly, so the clips pose it the same, only smaller: walking legs 0.5,
  the front pair 0.8; Steve 2026-12-14: chunkier, like a tarantula, so every part is thick); the front pair carry the pincers (rigid on their bones, nothing weighted to the IK foot
  bones). A new tail of six bones (`Tail1..5`, `Sting`) off `Abdomen`, keyed into every clip: sway, cock back and
  whip the sting over the head at the bite (frame 9 of 18), flinch, droop. Swept parts subdivided once and
  smooth-shaded; spikes, teeth and arm joints not. About 13,400 triangles, one 1024 px atlas painted in-script
  (spots, the branching mark) plus `scorpid_glow` eyes. Yellow-leopard and black-and-red atlases
  (`scorpid-variant-a/b`) on the models branch, unwired. Brief and census: `mobs/scorpid/reference-brief.md` on the
  models branch. Extra: giant (elite) scorpid.

## Open items and ideas
- **Pirate cove**: built (2026-12-14). Its mobs are the Pirate Kit's own characters; they could be rebuilt WoW-style in Blender later.
- **Demon area:** needs a pack. KayKit Series 5 (about $20, CC0, so allowed in the repo once bought) has a
  Tiefling, a vampire and a frost golem.
- **MiniPoly weapons bundle** (poly.pizza/bundle/Weapons-3XsZHBf07H): a trident, cleaver, talwar, devil's sword
  and axes. Steve would need to share it (Drive works). Three of its models are CC-BY and need crediting.
- **Rough edges:** the new areas have no music of their own, and the lava is a flat orange (could be animated).
- **Earlier offers Steve hasn't answered:**
  - Open up the snowfields like the desert.
  - A WoW-style rock elemental.
  - Swap lonely forest tracks.
  - The quiver and dual-wield gap at level 16.

## Satyrs (2026-12-14)
- **Shadehorn Ravager** (`satyr`), **Shadehorn Hellcaller** (`satyrcaster`, fireball) and **Shadehorn Nightstalker**
  (`satyrrogue`, dual stab), all from `scripts/blender/satyr.py <kk> <out> ravager|hellcaller|nightstalker` on KayKit's
  Barbarian: his legs set aside and the leg bones made 45% longer (the hips raised to match, as the dwarf's but the
  other way), new goat legs on the same bones (fur thigh, knee forward, hock back, thin cannon, two pale hoof toes);
  slim body; the Barbarian's head (and its beard) through `ground_head` with its own ears shrunk away, eyes on a glow
  material, then horns, long ears, a crest and cap of hair, claws, loincloth and tail built from the
  measured head; shaggy all over after Steve's look at the references (a mane to mid-back and over the shoulders,
  a full beard, rings of long tufts lying down the thighs, shins and forearms; about 10.5k triangles). In CHARACTERS (head shrunk in game), 2.25 to 2.3 m to the horn tips (the body about the knight's height). Covens in every Moonwood tier; Satyr Horns
  (`satyrhorns`; `horns` is the bulls') and Drive Out the Shadehorn quests; Horns of the Shadehorn achievements.
  Census and brief: `mobs/satyr/reference-brief.md` on the models branch. Extras: felsworn, trickster, betrayer, lord,
  shadowdancer (female).

## Dryads (2026-12-14)
- **Grovewild Spearmaiden** (`dryad`, Throw, a thrown `spear` shot drawn in view.ts) and **Grovewild Thornguard**
  (`dryadthorn`, 1H stab; the same GLB with `dryad-moss.webp` swapped in by TINTS), from `scripts/blender/dryad.py <kk>
  <out>`: KayKit's Rogue from the waist up lifted 1.0 onto a fawn's body on new bones (`barrel`, `leg_{fl,fr,hl,hr}_{0,1,2}`,
  `tail_0/1`, the centaur's layout, motion keyed by `scripts/blender/centaurkit.py` into Idle, Running_A, Throw,
  1H_Melee_Attack_Stab, Hit_A, Death_A). Slim body and shared head first, then her parts fitted to the measured head and
  body: elf ears, curly moss locks (tubes winding round a sagging line), leaves and a flower in her hair, a leaf bra
  and leaf pauldrons, vine armlets, a fur ruff and white tuft over the join, chestnut hide with fawn spots, woven pink
  shin wraps, square gold cuffs, cloven hooves, a spear with a gold leaf blade. Her belt and straps are painted as skin
  (cut away, they leave a gap at the waist). About 11k triangles. In CHARACTERS (head shrunk in game), HEIGHT 2.5.
  Glades in every Moonwood tier; Moonpetal Blooms and Thorns in the Glade quests; Glade Breaker achievements. Census
  and brief: `mobs/dryad/reference-brief.md` on the models branch. Extra: grove tender.

## Carrion birds (2026-12-14)
- **Sandscour Vulture** and **Sunscorch Roc** (both the desert's) are one model, `scripts/blender/vulture.py`: new
  geometry on a rig of its own (root, hips, chest, three neck bones, head and jaw, two tail bones, thigh/shin/tarsus/toes
  and three wing bones a side), using the dragon kit's loft, weighting, baking and `Poser` helpers. Every feather is a
  thick, cambered blade weighted rigidly to the bone at its root (no stretching): 11 secondaries, 7 primaries (the outer
  four narrow and spread: the fingered tip), two rows of coverts and an alula a wing; a fanned tail of 7. The head is
  built at life size and scaled 1.35 about its base (`HS`) so it reads from the game's camera. About 11k triangles.
- Clips (own, 24 fps): Idle (hover, two beats a loop, the root lifted `LIFT` 0.42 m so the talons clear the ground),
  Fly (leaning in, legs trailing), Rake (rear up to 45%, the swoop lands at 55%), Hit, Death (drops and pitches onto its
  breast, wings open on the ground). The rest pose stands on its talons, so HEIGHT measures talon to wing.
- Texture: baked part coordinates and occlusion, painted in numpy (scalloped body plumage, feathers dark at the root
  with a pale shaft, barbs and a lit rim, banded legs, wrinkled red skin), saved at 512 px in 128 colours. Palettes:
  `vulture` (black), `vulture-roc` (TINTS for the roc), variants a (brown, the fleshripper's) and b (ash grey) on the
  models branch. Eyes `vulture_glow` (amber, low).
- Brief and census (32 wiki images): `mobs/vulture/reference-brief.md` on the models branch.

## Elementals (2026-12-14)
- One script, `scripts/blender/elemental.py <KayKit Adventurers> <out> fire|magma|earth|water|air`, on the kit
  `scripts/blender/elemkit.py`: KayKit's Barbarian rig with every clip, his meshes set aside, the arm chain moved out to
  x 0.34 and stretched 1.3× in edit mode (only translated and stretched along each bone, so the clips' rotations hold).
  No leg meshes: the body tails off above the ground (the legs' bones still play, unseen).
- Soft bodies (fire, water, air): metaballs round the bones, voxel remeshed, smoothed and decimated (~5k tris), skinned
  by distance to a bone set (`soft_weights`; the upper arm only counts from a quarter of the way out, so the shoulders
  stay with the chest). Flames, claws, bracers, gems and eyes are tubes, lathes and ellipsoids, each on one bone.
- Stone bodies (magma, earth): separate boulders, each rigid to one bone (chest, waist and tail slabs, shoulders,
  forearms, fists, head, pebbles on `root`).
- Paint: part id + gradient per corner, baked with object-space position, normal and AO; the painter lays the palette in
  numpy (the fire's heat from the chest out, a V brow, the stone's strata and lava veins, rune bands).
- Materials: `<name>` matte, `<name>_lit` (a body that is its own light: models.ts keeps its emissive map and the hit
  flash adds to it), `<name>_glow` (eyes, bands: steady, out of the flash).
- Game keys: fire → `golemling` (Ember Elemental, 2.3 m, Punch_A), magma → `golem` (Magma Behemoth, 3.0 m, 2H chop),
  earth → `rockelemental` (Cragfist Elemental, the cave, 2.7 m, 2H chop; sandstone, `chip` flattens facets),
  water → `waterelemental` (Brinecrest Elemental, the cove's shallows, 2.5 m, Punch_A; `_lit`, opaque (drawn see-through it vanished in game), the spout's foot weighted to `root`),
  air → `airelemental` (Dustwhirl Elemental, the desert, 2.5 m, Punch_A; the wind's streaks are `band`s: lens-section
  strips laid on helices over the body by raycasts (kept below the arms, which a ray at their height would hit)).
- Brief and census: `mobs/elemental/reference-brief.md` on the models branch.
- Rechecked against the census (Steve, 2026-12-14: "air and fire don't look quite right"): the fire's crown is now
  billowing columns of flame (a second metaball mesh, each column topped by a tongue), not spikes radiating out; one
  smoking tail point; small eye slits. The air is dark slate (Cyclonian, Thundering Exile), helical streaks pressed
  into and painted over the whole body (`swirl`, round each arm on the arms). Wisps off its hood and shoulders were
  tried and dropped: they read as spines.

## Worgs and worgen (2026-12-14)
- `scripts/blender/worg.py <Wolf.gltf> <out>`: the bear's method (bear.py) on Quaternius's wolf rig: a new metaball body
  (deep chest, tucked waist, long legs, a mane of hanging `lock`s: chains of shrinking ellipsoids, so it stays smooth),
  a separate jaw and mouth on `Head`, bone-heat skin. Painted on baked masks plus `mask2` (the mane), whose strands are
  drawn hanging. Type `worg` (Shadowmaw Worg), 1.95 m, the haunted woods. Variants a (bleak white) and b (brown) unwired.
- `scripts/blender/worgen.py <KayKit Adventurers> <out>`: KayKit's Barbarian rig with every clip, all his meshes set
  aside; a metaball body round the bones in the T-pose, bone-heat skinned to the 20 real deform bones (IK and control
  bones set non-deform for the heat solve, restored after); the head, jaw, mouth and pale crest are separate metaball
  meshes rigid on `head`. Then hunched (spine 16, chest 30, head -26) with longer arms and bigger hands, baked into the
  rest; the legs stretched (upperleg 1.3, lowerleg 1.4, hips raised to keep the feet down). Steve (2026-12-14): lean arms
  under great squared shoulders, long pointed tabard, studded gold belt, long segmented gold bracers, dark hands (as
  Classic's). One material + `<key>_glow` (eyes, the caster's orbs); each role exported with its own painted atlas.
  Types `worgen` (Grimhowl Ripper, two-claw rake) and `worgencaster` (Grimhowl Nightcaller, 'shadow' shots), 2.45 m.
- Briefs and census: `mobs/worg/` and `mobs/worgen/reference-brief.md` on the models branch; sheets in project files `worgen/`.

## Basilisks (2026-12-14)
- **Crystalback Basilisk** (`scripts/blender/basilisk.py`): Quaternius's Easy Enemy spider rig and its five clips kept
  (renamed `Basilisk_Idle/_Walk/_Attack/_Hit/_Death`), its mesh set aside (`removed-original-parts`). Three leg pairs
  (`FrontLeg`, `MidBackLeg`, `BackLeg`) are each turned about the hip to splay like a lizard's, moved along the body and
  shrunk toward the ground (edit-bone transforms, so the clips pose them the same, only shorter); `MidFrontLeg` carries
  nothing. New bones `Neck`, `Skull`, `Jaw` and `Tail1..5` off `Body`, keyed into every clip (breathing, a swaying tail,
  a rear-back-and-snap bite landing at frame 9 of 18, a flinch, a slump). The spider's Body moves are scaled by 0.3; in the
  hit and the death the legs hold the idle stance (the spider's flung and curled legs read as stilts) and in death the
  body sinks onto its belly instead of flipping over. Swept parts subdivided once; crystals, teeth and claws faceted.
  About 15,200 triangles, one 1024 px atlas painted in-script (scales, shell spots, crystals) plus `basilisk_glow` eyes.
  Red-brown and orange atlases (`basilisk-variant-a/b`) on the models branch, unwired. Brief and census:
  `mobs/basilisk/reference-brief.md` on the models branch. Extra: matriarch.

## Crocolisks (2026-12-14)
- `scripts/blender/crocolisk.py <out> [wetlands|saltwater|drywallow]`: no pack has a crocodile, so a rig and five clips
  of its own (Idle, Run, Bite, Hit, Death), built with `dragonkit.py`'s lofting, baking and numpy painting. Bones: root,
  hips, chest, neck, head, jaw, five tail bones and three leg pairs (front, mid, back: Classic crocolisks have six legs),
  sprawled (upper limb out sideways, forearm down). The trunk is ONE loft from the tail's tip to the snout's tip (the
  head's underside held flat at the mouth line), so the head can't look stuck on; the lower jaw is its own loft rigid on
  `jaw`. Eye knobs, a scowling brow ridge running back into a spike, cheek spikes, interlocking teeth with two lower fangs
  jutting past the lip, three barbels a side, two rows of spikes closing into one tail crest. Painted by baked position
  so the head takes the body's masks. Painted in Ripscale's skin (Steve 2026-12-15, after the first teal, gold and blue
  was too colourful and a brighter green after it): green-grey sides, head and legs, a dull green ribbed stripe on top,
  tan spikes, a ringed tail, a pale banded belly. The jaws open by lifting the head (Bite, Idle), so the jaw never digs in.
  Run: a tripod gait with the spine snaking. About 12,500 triangles, one 1024 px atlas + `Crocolisk_glow` eyes.
  Type `crocolisk` (Mirejaw Crocolisk), HEIGHT 0.8 (about 4.7 m long), the swamp only. Green, Wetlands (teal, gold and blue),
  saltwater (blue) and drywallow (bone) palettes in the script, unwired. Brief and census: `mobs/crocolisk/reference-brief.md` on models.

## Snapjaws (2026-12-14)
- `scripts/blender/turtle.py <Wolf.gltf> <out>`: the bear's method on Quaternius's wolf rig, all twelve clips kept: the
  neck bent low (Torso3 -8, Neck1 -40, Neck2 -18, Head +46 to level it) and the tail tucked down, baked into the rest; the
  leg chains (with their feet, IK and pole targets) moved 0.24 out for a turtle's stance. A new metaball body (pillar
  legs on round feet, a short thick neck, a broad flat head with brow ridges, a blunt hooked beak) bone-heat skinned;
  the jaw (underslung, open 30°, jutting) and mouth are separate metaball meshes rigid on `Head`, so the face is one
  piece with the neck and painted with it. The shell is built: an oval dome (`dome(th, rho)`, the rim lifted at the
  front over the neck), a plastron underneath, one scalloped ribbed roll round the skirt (Steve: two read as a birthday cake) (`roll`), and broad faceted plates
  standing up in three tiers round a crown (flat-shaded, `cone(flat=)`), all weighted rigidly to Back/Torso/Torso2 together. Claws, tusks and eyes as parts.
- Head (2026-12-15, from the Classic close-ups): tall boxy skull, brow ridges with a negative blob between them (a scowl),
  an upturned nose point, an upper-lip ledge; the jaw hollowed by a negative blob so a skin rim surrounds the red, tusks
  at its corners, a chin spike.
- The wolf's bite dips the head to the ground, under the rim: the Attack clip's Torso3/Neck rotations are halved.
- Paint on baked masks (part, shell rim-to-crown, roll ribs) plus Voronoi plates and scales: palettes `turtle` (blue,
  yellow-green shell), variants a (olive under orange) and b (red under slate) on the models branch, unwired.
- Type `turtle` (Shoalback Snapjaw), 1.6 m, the pirate cove's sand; about 11k triangles, one 512 atlas.
- Brief and census (28 wiki images): `mobs/turtle/reference-brief.md` on the models branch.

## Big cats (2026-12-14)
- `scripts/blender/bigcat.py <Wolf.gltf> <out>` builds the shared cat: Quaternius's wolf rig and its 12 clips kept, the
  head lowered and the tail hung and curled (baked into the rest), a new body grown from metaballs (bear.py's way),
  claws, sabre fangs, nose and eyes as parts. Painted in numpy from baked rest positions and normals: stripes are
  formulas (trunk bands by y, leg bands by z, tail rings, forehead and cheek stripes and a scowling brow line in head
  space), so palettes in PALETTES (tiger, tiger-variant-a white, -b sandy, panther) are all one layout.
- In game: `tiger` (Thornstripe Tiger, jungle, HEIGHT 1.5). The panther atlas is written as public/models/panther.webp
  (`tints` on the tiger's build entry); a panther type uses it with TINTS `{ from: 'tiger', tex: 'panther' }`.
- `panther` (Duskclaw Panther, jungle, HEIGHT 1.45): TINTS of `tiger` with panther.webp. Its palette (PALETTES['panther'])
  was darkened to the census (navy-black coat, blue sheen on top, paws only a little paler, so no sock lines). Brief:
  models branch mobs/panther/reference-brief.md.
- Lions, nightsabers: add a palette (or a small script layered on bigcat.blend for manes).

## Crabs (2026-12-14)
- **Saltshell Crawler** (`scripts/blender/crab.py <Spider.glb> <out>`): Quaternius's Easy Enemy spider rig and its five
  clips kept (renamed `Crab_Idle/_Walk/_Attack/_Hit/_Death`), its mesh set aside (`removed-original-parts`). As the
  scorpid, each leg chain shrunk toward the ground under its hip (walking legs 0.4-0.44, short and thick: Steve, 2026-12-15,
  the first long legs looked like a spider's, then chunkier again; the front pair 0.6; a high round dome) and nothing weighted to the IK foot bones. The front legs
  carry the claws, rigid on their bones: on its left a big rounded crusher (tall, narrow hand, thick blunt fingers in a
  C, knobbed teeth), on its right a long slender cutter. A domed shell wider at the front, brow ridges in a V, a
  lavender mouth plate with painted bars, eyestalks with glossy black eyes, spikes at the front corners. Glossy deep
  blue painted in-script (dark sides, pale cyan sheen bands), one 1024 px atlas, one material, about 11,300 triangles.
  Ivory (Reef Crawler) and teal (Sand Crawler) atlases (`crab-variant-a/b`) on the models branch, unwired. HEIGHT 0.5
  (below the knight's knee; Steve asked for them smaller twice). Passive (`PASSIVE`) until hit.
  Brief and census: `mobs/crab/reference-brief.md` on models. Extras: surf crawler (red, round), giant crab.

## Hippogryphs (2026-12-14)
- `hippogryph` (Duskplume Hippogryph, Moonwood, HEIGHT 2.9 to the wing tips, flocks of two to four; quests `hippofeathers`
  and `chiefHippogryphs`; achievements 'beasts'). scripts/blender/hippogryph.py: the dragon kit's rig and five clips
  (Idle, Run, Bite as a peck, Hit, Death), the vulture's thick feather blades for the wings (primaries on the finger bones),
  ruff, cape, trouser hems, crest and tail; head lofted at HS 1.25 with brows and beak; antlers lofted cones.
- Palettes on one layout: hippogryph (sapphire/green), hippogryph-variant-a (Thunderhead), -b (white stagwing): textures on
  the models branch mobs/hippogryph, unwired (a TINTS entry would wire one).
- ~15k tris (the feathers): trim the ruff/cape counts or feather sides if performance needs it.

## Oozes (2026-12-14)
- `scripts/blender/ooze.py <out>`: no pack has the old world's ooze (Quaternius's Green Blob is a hopping chibi jelly), so a
  rig and five clips of its own (Idle, Walk, Slam, Hit, Death) on the elementals' kit (`elemkit.py`: metaballs, bake,
  materials). Bones: root, base (the puddle) with front and back lips, body0..2 up the mound and head (the skull). The
  goo is one metaball family (a wide lobed puddle in terraces, a mound leaning forward like a slug's head, a back that
  trails out behind, drips), voxel remeshed; its sole is flattened and dropped. A fanged skull with slanted sockets and a
  scowling brow sits half-sunk in the front of the crown, two bone spines rise behind it and vertebrae run down the back
  (ray-placed on the goo); a sword hilt and three arrows stuck in it; glassy bubbles. Two materials on one atlas:
  `ooze_goo` (roughness 0.3, wet) and `ooze` (bone and gear, matte). The clips squash and stretch with bone scale keys
  (a bone's own Y is along it). About 12,000 triangles. Palettes: green (Bog Ooze), `ooze-tar` (Tar Ooze, black with
  silver bands, TINTS), and crimson and violet variants (a, b) on the models branch, unwired.
  Types `ooze` (Bog Ooze, HEIGHT 1.45) and `tarooze` (Tar Ooze, 1.6), the swamp only (also the ooze pit landmark);
  `spikeooze` (the cave's old Quaternius blob) stays out of camps. Brief and census: `mobs/ooze/reference-brief.md` on models.

## Wind serpents (2026-12-14)
- **Windfang Serpent** and **Elder Skycoil** (both the red canyons') are one model, `scripts/blender/windserpent.py`:
  new geometry on a rig of its own (root, hips, chest, neck_0-2, head, jaw, tail_0-5 down to the hook, wing1-3 each
  side), using the dragon kit's weighting, baking and keying helpers as the vulture does. The body is ONE tube from the
  tail's tip to the snout (parallel-transported frames, belly to the front), so the head has no seam; brows are grown
  out of that tube, the jaw tucks under it. Wings: an arm with spurs and three rows of thick pointed scale-feathers
  hanging to a trailing edge (`TRAIL`). Crown of 11 splayed plumes, cheek frills, neck spines. Clips Idle (hover, LIFT
  0.22), Fly, Bite (impact 55%), Breath (the elder's lightning, 50%), Hit, Death. About 9,400 triangles, one 512 px
  atlas (128 colours) plus `windserpent_glow` eyes with slit pupils.
- Palettes: `windserpent` (green and gold), `windserpent-cloud` (TINTS for the Skycoil), variants a (orange, the
  thunderhawks') and b (blue) on the models branch, unwired. HEIGHT 3.3 and 4.4 (wingtips included).
- Brief and census (32 wiki images): `mobs/windserpent/reference-brief.md` on the models branch. Extras: hatchling,
  Hakkar the Soulflayer (boss). The Deviate serpents of Wailing Caverns are their own thread.

## Gryphons (2026-12-14)
- **Wildcrest Gryphon** (`scripts/blender/gryphon.py`, type `gryphon`): a rig of its own (the dragon kit's four legs,
  neck, jaw and tail, with the vulture's three-bone feathered wings) and its own clips (Idle, Run, Strike, Hit, Death).
  The skin is one metaball body (breast, loins, haunches, neck, head, feathered fore-thighs, lion's hind legs, tail),
  remeshed, smoothed and decimated, weighted by bone heat; the parts ride it: the mane's white feather blades (crown,
  cheeks, rings down the neck to a pointed ruff) take the weights of the skin under each, the brow ridges and the gape,
  the upper bill (its own metaball solid so the hook stays smooth), the lower bill on the jaw, the eagle's shanks, toes
  and talons, the tail's tuft, the wings' arms and rows of feathers. One 512 px atlas painted from baked masks (the head
  white by position on the head-to-breast axis, so the face is painted with the body); eyes a second material (gold,
  faint glow) with black pupils. Snowy (variant-a) and ebon (variant-b) atlases on the models branch, unwired.
- Standing, the wings are raised in a V and turned on the arm (TWIST) so their face shows from the front, as the old
  world's do. ~14k triangles (an elite's budget). HEIGHT 2.5 (it stands over the knight).
- Wild plains, pairs and threes in every tier; the highlands' ring of standing stones prefers their camp.
- Extras on mobs.csv: skylord (bigger elite), armoured war gryphon, wyvern (could reuse this rig with membrane wings).

## Makrura (2026-12-14)
- `scripts/blender/makrura.py <KayKit Adventurers> <out>`: KayKit's Barbarian rig with every clip, all his meshes set
  aside. A lobster-man from metaball families, each remeshed, smoothed and decimated: the belly (thin stacked rings so
  the segment ridges show) and the carapace with its rim of upright plates are bone-heat skinned on hips/spine/chest
  only; everything else is a hard segment rigid on one bone (upper arm, forearm, the claw's palm and fixed finger, the
  hinged finger, the head, eyestalks), so the joints read as a shell's. Thin tapering pieces (feelers, antennae, the
  legs' pointed shins) are lofted tubes with a parallel-transported frame (a metaball chain that thin breaks into
  beads; a world-up frame twists). Four legs: the front pair on the side's own leg bones, the back pair on the other
  side's, so they walk in turn. The stance bakes only the arms forward (Z 24°, elbow 44°: `ARMS` env); KayKit's clips
  then lower the claws in front (a pre-lowered rest pushed them into the body in Idle).
- 2026-12-15 (Steve): parts are tagged by role (`ROLE` '' both, 'p' Pincher, 'b' Shellback). The Shellback is the
  horned makrura: no eyestalks, glowing slit eyes, red horn antennae with glowing tips, four glowing tendrils (glow
  material `makrurabrute_glow`), lofted hooked claw fingers, spiked plates round the shell. The Pincher's eyes are
  small, dull amber and lidded (Steve found the big white ones comical).
- Paint on baked masks + Voronoi spots + AO: `makrura` (Reefclaw Pincher, red-orange), `makrurabrute` (Reefclaw
  Shellback, maroon), variants a (Drysnap green-orange) and b (sea blue) on the models
  branch, unwired. About 11k / 13.4k triangles, one 512 atlas each.
- Types `makrura` and `makrurabrute` in the pirate cove (every tier), HEIGHT 1.5 / 2.35 (Steve 2026-12-15: the Pincher smaller); attack Dualwield Chop (both
  claws). Brief and census (27 wiki images): `mobs/makrura/reference-brief.md` on the models branch.

## Yetis (2026-12-14)
- **Rimehorn Yeti** (`scripts/blender/yeti.py <KayKit Adventurers dir> <out>`): KayKit's Barbarian rig and all 76 clips
  kept, his meshes set aside; a new body from metaballs round the T-pose bones (worgen.py's way): a barrel chest and pot
  belly, a hump and traps rising beside a low-set head, thick arms and big hands, short legs on great flat feet, shaggy
  locks off the forearms, shoulders, flanks and shins; a belly tuft joined into the body before bone heat (so it moves
  with it). Head, jaw (open 42°), mouth and ruff/beard are separate smooth meshes rigid on `head`; horns, teeth, tusks,
  eye sockets, eyes and claws are kit parts. Where the bare blue skin shows is worked out in the upright build and kept as
  a vertex attribute through the posing, then baked with the rest, so the face is painted with the body.
- A light stoop and long arms/short legs baked into the rest (worgen.py's stretch). About 14,200 triangles, one 512 px
  atlas, one material. In game: `yeti` (HEIGHT 2.8), attack `2H_Melee_Attack_Chop` (a two-fisted smash), walks with
  `Walking_A`. Ice Thistle (violet) and Feral Scar (green) atlases `yeti-variant-a/b` on the models branch, unwired.
- Face rechecked against the Classic yetis (2026-12-15, Steve): a long ape's face (narrow skull, scowling brow, a long
  nose ridge to a big upturned snout with nostril pits), a tall gape (jaw open 66°, a throat blob closing it) with blunt
  blocky teeth top and bottom, small yellow-green eyes in dark sockets, big pointed ears, the beard below the jaw; the
  face, hands and feet slate-navy (`dark` attribute), the chest paler with a cyan sheen, grey-blue strokes in the fur.

## Bats (2026-12-14)
- `scripts/blender/bat.py <out>`: new geometry on a rig of its own (root, hips, chest, neck, head, jaw, two ear bones,
  legs, each wing an arm, forearm and four fingers), clips Idle (hover, root lifted LIFT 0.55), Fly, Bite (snap at 50%),
  Hit, Death. Body, head (drawn 1.3x, HS), mane, cupped ears and nostrils are metaballs plus lofted ears joined and
  voxel-remeshed into ONE skin (so nothing looks stuck on), bone-heat skinned with the jaw and hands kept out; the jaw
  and mouth are their own metaball meshes rigid on `jaw` (opened 34 degrees in the rest). Wings: the dragon kit's
  membranes and spars, solidified. Painted with the kit's baker (`par`/`reg` set per face on the remeshed parts).
- Types `bat` (Gloomfang Bat, 1.75 m) and `nightwing` (Pallid Nightwing = TINTS of bat with bat-pallid.webp, 2.5 m,
  poise), the cave only. Variants a (black) and b (blood red) on the models branch, unwired.
- Brief and census (28 wiki images): `mobs/bat/reference-brief.md` on the models branch; sheet in project files `bat/`.

## Pterrordaxes (2026-12-14)
- `scripts/blender/pterrordax.py <out>`: new geometry on a rig of its own (root, hips, chest, neck, head, jaw, three tail
  bones, legs, each wing an arm, forearm and ONE long finger), clips Idle (hover, root lifted LIFT 0.6), Fly, Bite (snap
  at 50%), Hit, Death. Body, neck, skull and beak are metaballs, the crest and the tail's vane thick slabs, joined and
  voxel-remeshed into ONE skin, bone-heat skinned, then the whole head (beak and crest) given to `head` alone so the
  crest doesn't bend with the neck. The jaw is its own metaball mesh rigid on `jaw` (open 24 degrees in the rest);
  teeth, eyes (yellow, slit pupil) and claws are cast onto the skin. Wings: the dragon kit's membrane with one finger
  (the last panel runs from the finger's tip back to the ankle), solidified; three hooked wrist claws.
- One type (Steve, 2026-12-15: "one type in orange"): `pterrordax` (Amberwing Pterrordax, 1.7 m rest height, ~5.2 m
  span), burnt orange, the jungle only. Variants a (the first build's green) and b (blue with red wings) on the models
  branch, unwired. ~12.7k tris, 512 px atlas, one material.
- Brief and census (15 wiki images): `mobs/pterrordax/reference-brief.md` on the models branch.

## Moonkin (2026-12-14)
- **Moonkin Thrasher** (`moonkin`) and **Moonkin Starcaller** (`moonkincaster`), both from `scripts/blender/moonkin.py
  <KayKit Adventurers> <out>`: KayKit's Barbarian rig and all its clips, all his meshes set aside; a new body grown from
  metaballs round the T-pose bones (as the worgen's), voxel-remeshed, smoothed, decimated and bone-heat skinned. Head,
  beak, lower beak, mouth and beard are separate meshes rigid on the head; the wing feathers (flat metaball chains along
  the top and back of each arm, so they hang down the outside with the arms lowered) are weighted by their place along
  the arm. Talons, antlers, eyes and the stone charms with feather tassels are built parts. Masks baked in Cycles, the
  palettes laid on in numpy (belly scales from a Voronoi cell's height), one 512 px atlas per role, one material plus a
  glow material (the charms' eyes and the Starcaller's moon orbs). About 19,000 triangles (over the 8k guide: trim the
  beard and wings if performance needs). Attack clips: Dualwield_Melee_Attack_Slice (a rake with both talons) and
  Spellcast_Shoot ('moonfire' shots, pink and silver). HEIGHT 2.9 to the antler tips.
- White (Raging Moonkin / Winterspring owlbeast) and red-and-black (Hinterlands) atlases `moonkin-variant-a/b` on the
  models branch, unwired (TINTS could). Brief and census: `mobs/moonkin/reference-brief.md` on models. Extras: the
  Winterspring owlbeast (an elite, drawn bigger), Lunaclaw (a named moonkin).

## Plainstriders (2026-12-14)
- **Tallgrass Strider** (type `strider`, wild plains, neutral: `PASSIVE`): `scripts/blender/strider.py <Velociraptor.blend>
  <out>` on Quaternius's velociraptor rig (models branch `dinosaurs/Blends/`), its IK legs and six clips kept, its mesh
  set aside. The bones moved in edit mode (rolls kept with `align_roll`): the neck stood up and long, the arms laid back
  along the flanks, the legs drawn in with the backward ankle raised; a Jaw bone. Body, neck, thighs, banded legs and
  toes are one metaball surface (remeshed, smoothed, decimated) skinned with bone-heat weights (only the trunk, neck and
  leg bones deforming); the head (cranium, deep hooked beak, tall casque) and lower beak fused from ellipsoids, rigid on
  Head and Jaw. Thick blade feathers (fringe, tail tuft, stub wings, neck mane, quill crest) ride the skin by the nearest
  body verts' weights. Painted on baked masks (part id one per face, so ids never blend into a third). New `Peck`
  (impact frame 14 of 24) and `Hit` clips keyed in world pitch. About 10,000 triangles, one 512 px atlas, one material.
- The game's high camera foreshortens an upright neck: it was lengthened and the head drawn 1.42x to read. HEIGHT 2.3.
- Palettes `strider-variant-a` (white, dark spots) and `-b` (rose, black casque) on the models branch, unwired. Brief and
  census: `mobs/strider/reference-brief.md` on models. No role variants in Classic (the rares are skins).

## Harvest golems (2026-12-14)
- `scripts/blender/harvestgolem.py <KayKit Adventurers dir> <out>` builds both golems: the Barbarian's rig and every
  clip kept, all his meshes set aside, a new body of gnollkit parts (pot belly and chest in a patched burlap shirt, baggy
  trousers, a stiff pointed shoulder yoke (`plate()`, also the hat brim), straw tufts, a rope noose, a sack head with a
  brow and glowing eyes on `harvestgolem_glow`, iron gauntlets with three scythe claws each, iron clogs). ~7.5k tris.
- Two GLBs from one build, each with its own atlas: `harvestgolem` (Haybound Thresher) and `harvestwatcher` (Haybound
  Scarewatch, HEIGHT 2.9 vs 2.6). Palettes in PALETTES; harvestgolem-variant-a (reaper yellow) and -b (foe reaper
  teal) are written for later. Attack clip Dualwield_Melee_Attack_Slice (both claws), walk Walking_A.
- Wild plains camps, quests Rusted Cogs + Scrap the Scarecrows, achievements family 'golems'. Their landmark (2026-12-15):
  'farmstead' on the plains (scripts/blender/lm_farmstead.py → lm_farmstead), behind a golem camp; and fields round
  the farmland (Steve 2026-12-15: fields straight up to the centaurs felt odd; "its own chunk"): Cave.farm from
  farmCountry (world.ts, FARM_R 60 + FARM_FRAY 16 dithered, frays toward Cave.alt too) round the lowland camp with the
  most lowland camps near it; camps inside re-picked to golem groups of their tier, golem camps outside to others (own
  rng). farmFields (landmarks.ts) sows plots PLOT×PLOT_Z cells with tracks, thinning outward, none on the rim;
  lm_fence_broken + FARM_BITS props. Between fields: WILD_FARM scenery, `plains_farm` cover (cover.ts), dusty floor
  (ui/world.ts). placeMarks keeps the farmstead in it and other landmarks out.

## Silithids (2026-12-14)
- **Sandhive Drone** and **Sandhive Reaver** (`scripts/blender/silithid.py <Spider.glb> <out> drone|reaver`): Quaternius's
  Easy Enemy spider rig and its five clips kept (renamed `Silithid_*` / `Reaver_*`: Idle, Walk, Attack, Hit (the
  spider's Jump), Death), its mesh set aside. Leg chains shrunk toward the ground (0.78-0.82) as the scorpid's. The
  drone's eight legs are leaf-shaped chitin plates (`leaf` in `bugkit.py`: pointed at both ends, spurred past each
  joint, serrated); the reaver's front pair are re-posed in the rest (posed, then `pose.armature_apply`) so its scythes
  stand raised, its six other legs thin dark spears under spiked thighs, a humped shell of two wing covers. About
  16,000-17,000 triangles each (over the normal budget, like the scorpid's 13,400: trim later if it shows).
- **Sandhive Stinger** (`scripts/blender/silithid_wasp.py <Wasp.glb> <out>`): Quaternius's Easy Enemy wasp rig, turned
  to face -Y, its three clips kept (`Stinger_Fly/_Attack/_Death`) and `Stinger_Hit` made from the flight's first 12
  frames with the body thrown back. Four wings on the two wing bones. About 8,700 triangles.
- Shared helpers `scripts/blender/bugkit.py` (atlas painter with tiger stripes and spots, sweeps, leaves, spikes).
  Each writes a 1024 px atlas plus a `_glow` eye material and two variant atlases (other hives' colours: copper and
  plum drones; yellow and copper reavers; crimson and gold stingers) on the models branch, unwired. Sources, renders,
  brief and census table: `mobs/silithid/` on models. Extras on the mob list: tunneler beetle (Qiraji royalty share
  it), creeper, grub/scarab swarm. The desert's boss is still the old Sand Reaver (off); a silithid hive lord would suit.
- 2026-12-15 Steve: chunkier, especially the legs, and smaller. Leg chains shrunk to 0.62-0.66, leg plates about 1.6x
  thicker, the reaver's spear legs and the stinger's legs thicker, the stinger's body fuller; HEIGHT 1.0 (drone), 1.15
  (reaver), 2.1 (stinger), radii 0.5 / 0.65. Don't grow them back without asking.
- 2026-12-15 Steve, later: one an ambusher (nimble), one a burrower (chunky); the wasps upright as in the references.
  `silithid` is now the **Sandhive Burrower** (drone form rebuilt as a domed banded shell, orange with blue flames; the
  crawler moved to the extras), `silithidreaver` the **Sandhive Ambusher** (walking legs 0.92-0.94, thin; body raised
  to 1.45, the covers rising to a tall wedge). The stinger's rest pose is pitched upright (`Thorax` turned 58 degrees,
  the abdomen aimed straight down, then `pose.armature_apply`), wings raised in a V facing front, its two front leg
  pairs long black blades spread wide. HEIGHT 1.05 / 1.5 / 2.4. Later the same day (Steve: ambusher pointed at the top, more triangular; both smaller): the wing covers are two broad triangular plates leaning into an A-frame with a horn at the apex, and HEIGHT is 0.85 / 1.4 / 2.4; then the ambusher down to 1.15 (Steve: smaller).

## Chimaeras (2026-12-14)
- **Cliffwing Chimaera** (`scripts/blender/chimaera.py`): new geometry on a rig of its own (no pack has a winged or
  two-headed quadruped), using the dragon kit's loft, wing, weighting, baking and keying helpers, as the vulture does.
  Built as it hovers (the body high, the legs hanging); bones root, hips, chest, `tail_0..5`, and per side `neck0/neck1/
  head/jaw`, legs and a wing (`wing1/wing2/finger0..3`). Heads built life size and drawn 1.3x about the neck's end (HS).
  Clips Idle (two slow beats, the heads looking about apart), Fly, Bite (rear back, both heads lunge, the left a beat
  ahead, impact 55%), Hit, Death (drops onto its belly, legs splayed, tail lifted to lie along the ground).
  About 17,500 triangles (over the elite budget: trim the trunk and mane rings if it costs), one 512 px atlas painted in
  numpy (membrane cells by a Voronoi on the wing's position, the ragged edge and holes), `chimaera_glow` eyes. Feralas
  green and Chillwind blue atlases (`chimaera-variant-a/b`) on the models branch, unwired. Brief and census:
  `mobs/chimaera/reference-brief.md` on the models branch. Extras: matriarch, chimaerok.

## Lions (2026-12-14)

The wild plains' Sunhide prides. Both forms are the shared big cat (scripts/blender/bigcat.py, the tiger thread's body):
the Sunhide Huntress is its 'lioness' palette on the lions' own head (lion.py writes lioness.glb too); the Sunhide Lion
is scripts/blender/lion.py, run on bigcat's output with CAT=lion (a domed crown, small rounded ears upright on it: Steve, 2026-12-15): bigcat.blend in the 'lion' palette plus a smooth dark ruff round the
neck, crown, throat and chest, about 150 chunky pointed locks grown out of it (framing the face, sweeping back, a crest
along the spine), and a tuft on the tail, all in a second material (lion_mane, a 256 px gradient). Rebuild the lion after
any change to bigcat.py. Reference census and brief: models branch mobs/lion. Extras: black, white and blue-green coats.

## Serpents and adders (2026-12-14)
- `scripts/blender/serpent.py <out> serpent|adder`: new geometry on a rig of its own (no pack has a usable snake: the
  Quaternius snake is a chibi with four body bones and no death clip), with the dragon kit's weighting, baking and
  keying helpers. One tube from the tail's tip to the snout, its sections framed so the dorsal side stays up (to the back
  where the body rears); the skull is the same tube (flat crown, jowls, brows swelling out of it; the vertices round
  each section bunched at 45 and 135 degrees so the brows and lips are crisp), so the face is painted with the body. A
  hinged jaw with fangs and a forked tongue; own eyes (a glowing ball with a black slit, `<kind>_glow` + `<kind>_pupil`).
- Rig: root; `body_0..` up from where the body leaves the ground to the skull; `tail_0..` back to the tip, hung off
  the root (so the body can rear or topple without lifting it); `head`, `jaw`. Weights by distance along the body.
  Clips keyed in the script: `<Kind>_Idle`, `_Slither`, `_Strike`, `_Hit`, `_Death`.
- Serpent: the hood is the body's sections widened and flattened (front a little hollow), a ribbon of frill round
  each edge scalloped between dark spines, a crest of spikes behind the head, fins down the tail. About 14,700
  triangles (elite range; trim later). HEIGHT 2.6. Adder: king-snake rings, a broad viper's head, a rattle-knobbed
  tail; about 8,800 triangles; HEIGHT 0.62 (about 3 m long). One 1024 px atlas each.
- Types: `serpent` (Bogscale Serpent) and `snake` (Bogscale Adder, the Mire Snake's id), swamp only. Palette variants
  (serpent: Deviate lilac, Razzashi blue-black; adder: emerald boa, white python) are textures on the models branch,
  unwired. Brief and census: `mobs/serpent/reference-brief.md` on models. Extras: spitting cobra, python.

## Kodos (2026-12-14)
- `kodo` (Ashback Kodo), red canyons only, PASSIVE (placid until its herd is hit), herds of 2-4 in every tier; the kodo graveyard landmark now prefers a kodo herd. Quests `kodohorns` (Kodo Horns) and `chiefKodos` (The Kodo Herds).
- Model: scripts/blender/kodo.py on Quaternius's Bull.gltf (models branch animals/glTF), the bear's method: bull mesh set aside, body grown from metaballs round the bones, voxel remesh, bone heat. The body is let down 0.3 and the legs bent back onto their feet (a small CCD solve in the script); the neck dropped and the tail moved down and swung back, all applied as the rest. The skull blobs belong to the body's own metaball family so the head is one skin with the body; jaw, mouth and tongue are rigid on Head. Hide painted from baked Voronoi cells (plates), normal Z (saddle, belly) and noise. Sources and renders: models branch mobs/kodo.
- Census and brief: mobs/kodo/reference-brief.md. Extras on the list: Kodo (pack) and Kodo (war), and the matriarch/ancient drawn bigger.

## Owls (2026-12-14)
- `owl` (Gloamfeather Owl), ONE type (Steve 2026-12-15: the screecher's snowy colours at the owl's size, HEIGHT 1.5; the
  `screecher` type and its owl-screecher tint were removed, its row back to extra). Moonwood parliaments; quests
  `owlplumes` (Gloamfeather Plumes) and `chiefOwls` (Hush the Night); achievements 'beasts'. Whiskers removed
  (Steve 2026-12-15: they read as a moustache).
- scripts/blender/owl.py: the vulture's bird rig and five clips (Idle hover, Fly, Rake at 55%, Hit, Death), the gryphon's
  metaball skin with ray-cast plumes (crown, breast, facial ruff, white brows/ear tufts), a metaball bill, glowing
  sphere eyes (`owl_glow`). ~12k tris, one 512 px atlas, 128 colours.
- Palettes on one layout: owl (snowy), owl-variant-a (tawny), -b (forest green), -c (grey-violet, the first owl's);
  a-c on the models branch mobs/owl, unwired. Brief and census: mobs/owl/reference-brief.md on models.

## Mountain giants (2026-12-14)
- **Rimrock Giant** (type `giant`, `scripts/blender/giant.py` on `elemkit.py`): KayKit Barbarian rig (arms widened and
  lengthened as the elementals'), spine and chest bent forward and the head tipped back, applied as the rest pose so
  every clip plays hunched; his meshes set aside. Body = metaballs (torso and arms one family, each leg its own so they
  never weld), voxel remeshed, smoothed, decimated, distance-skinned. The face is a sculpted sheet (brow, sockets, nose,
  mouth, ridged beard as displacement over a sheet cast onto the chest), closed into a shell, subdivided; weights blend
  from the head (face) to the chest (beard). Moss mantle = metaballs cast down onto the shoulders and hump; grass blades
  on its tops. Plates are painted (3D Voronoi cracks + a tone per plate), moss masks by position and normal.
- About 13,200 triangles, one 1024 atlas, `giant` + `giant_glow` (eyes, dim). HEIGHT 4.2 (knight 1.9, tauren 2.7, ogre
  3.4). Clips Idle, Running_A (0.6), 2H_Melee_Attack_Chop, Hit_A, Death_A. Spare coat `giant_cliff_texture.png` (Feralas
  grey with yellow-green moss) on the models branch. Brief and census: `mobs/giant/reference-brief.md` there.
- 2026-12-15 (Steve): light grey coat (`grey` in COATS; the sandstone one is `giant_canyon_texture.png`), face re-sculpted (crown band, sockets, teeth grille, beard locks; the face sheet's back is its rim fanned to one point, so only the front costs triangles), moss fringe = broad flame tufts (tongue flat 0.45) cast onto the mantle's surface, none over the face or off the shoulders' ends (the arms swing those away). About 15,500 triangles.
- The health bar sits at a fixed 2.15 m for every non-boss, so on the giant (and the ogre, the drake) it crosses the face.

## Banshees (2026-12-14)
- `scripts/blender/banshee.py <KayKit Adventurers> <out> wailer|shrieker`: KayKit's Rogue (rig and every clip kept), her
  legs, cape and weapons set aside; slim_body first (the gown and sleeves are measured on the slim waist), then a lofted
  two-layer gown from the waist to the ground (twelve folds, a tattered hem; the shrieker's an open lilac overgown on a
  violet underskirt: Steve, 2026-12-15, the light style only, blue and purple), bell sleeves hanging from the forearms, hooked claws, a belt with a glowing gem, long ears (nelfkit),
  and a great upswept mane grown from metaball `lock`s (worg.py's method) then remeshed, smoothed and decimated, rigid
  on `head`. ground_head last. Eyes, gem and the wailer's hem on `_glow` materials; the body material is `<key>_ghost`,
  which makeFigure (src/ui/models.ts) draws at 0.82 opacity.
- Type `banshee` (Mournveil Banshee, two-claw rake; Steve 2026-12-15: one form only, melee, light style; the script's
  `shrieker` role still builds the old caster but it isn't in the game), 2.3 m
  with the mane, in CHARACTERS. A choir in every haunted tier. Quests `veils` and `chiefBanshees`. ~9.7k / 10.9k tris.
- Brief and census: `mobs/banshee/reference-brief.md` on the models branch; sheets and renders in project files `banshee/`.

## Imps (2026-12-15)

- **Cackling Imp** (`imp`, `scripts/blender/imp.py <KayKit Adventurers> <out>`): the Barbarian's rig, body, arms,
  legs and belt and every clip kept; head, hat, cape, weapons set aside. Slimmed past the goblin (`slim_body` torso
  0.52/0.6, limbs 0.48), arms stretched, hands grown. Its own metaball head (round skull, slanted brow, snub nose,
  ear-to-ear grin of little teeth, pointed chin), ringed horns swept back, broad ears, claws, a fur kilt, shoulder
  tufts, a barbed tail, glowing eyes and fire (`imp_glow`): flame tongues round the legs from the knee down and a
  flame in the left hand. The arm bracers' faces are moved onto the skin swatch (bare arms). Hunch baked as the goblin.
- About 8k tris, one 1024 px atlas plus the glow. Palettes `imp-variant-a` (fel green) and `-b` (brick red) on the
  models branch, unwired (variant-b is now the old brick red). 0.9 m, pale grey with yellow fire (Steve 2026-12-16: smaller, the classic grey and yellow; was 1.2 m and red). Also the Warlock's Imp pet's model (PET_FAMILIES.imp). Brief and census:
  `mobs/imp/reference-brief.md` on the models branch. Extras: fel imp (winged, TBC-style), imp lord.

## Starfallen Apparition (Moonwood's Highborne ghost of light, 2026-12-15)

- `scripts/blender/apparition.py <KayKit Adventurers> <out>`: KayKit's hooded Rogue's rig only (all her meshes set
  aside). A baked pose first (troll.py's way): hips lifted 0.5 m, spine 1.18, arms 1.2/1.35 (the clips key every bone
  relative to its rest, so they play on it). Then one body of light from metaballs (trunk chain to a thin tail, mantle,
  arm chains, peaked cowl), remeshed, smoothed, decimated, UV'd by height round the vertical, weighted to its two
  nearest bones. Glowing slit eyes on the cowl (no face: Steve had the dark void removed), spiral streaks in the
  atlas, `ribbon()` strips winding round the trunk (three, following its radius) and each forearm, three glow bands,
  a tail curling up behind like smoke (the ring of wisp spikes read as a star: Steve), waist and forearm streamers, talons. Kept a hooded figure so it doesn't read as an elemental (Steve). Steve had the first, robed version redone the same day ("less like a humanoid ghost and more like energy").
- Material `apparition_energy_lit`: makeFigure draws `_energy_lit` self-lit (the `_lit` rule) at 0.85 opacity
  (additive vanished on Moonwood's dark ground). Type `apparition`, 2.5 m, not in CHARACTERS; Moonwood hauntings every tier;
  quests `starfallen`, `chiefStarfallen`. ~3.8k tris. Brief: `mobs/apparition/reference-brief.md` on the models branch.

## Goblin shredders (2026-12-14)
- `scripts/blender/shredder.py <KayKit Adventurers dir> <out>` builds the Timbergrinder Shredder: the Barbarian's rig and
  every clip kept, all his meshes set aside, a new machine of chamfered hull blocks (`chbox()`/`hull()`: convex hulls with
  box-projected UVs onto a riveted-plate swatch) plus gnollkit tubes/balls/blades. Cabin = the face (V brow, green lamp
  eyes on `shredder_glow`, a painted furnace grille with bars and tusks), goblin pilot in the hatch, exhaust stacks,
  horned pods, saw disc on the right hand (faces forward), grapple claw on the left, pointed feet. ~4.5k tris.
- Attack clip 1H_Melee_Attack_Chop (the right arm: the saw), walk Walking_A, HEIGHT 2.9.
- Palettes in PALETTES: shredder-variant-a (XT prototype steel) and -b (Warsong brown/green) written for later.
- the Highbough Wilds goblin crews from tier 1 on; quests Bent Sawblades + Stop the Logging; achievements in 'goblinoids'.

## Faerie dragons (2026-12-14)
- `scripts/blender/faeriedragon.py <out>` builds `faerie.glb` (Idle, Fly, Bite, Cast, Hit, Death) on its own rig (root, hips,
  chest, neck, head, jaw, four tail bones, four legs, a forewing and hindwing bone each side), the pterrordax's way: a metaball
  body + frill and crest fans voxel-remeshed into one skin, bone heat weights, the head (frills, crest) given to the head bone,
  a separate jaw, eye balls cast onto the skin, butterfly wings as thick fans (par a = radius, b = angle) painted with the
  pattern in numpy. Four palettes on one layout: faerie (darter), faerie-weaver (the spellweaver's TINT), variant-a (nether),
  variant-b (deviate). Sources, renders and the brief on the models branch under mobs/faerie.
- Type `faerie` (Glimmerwing Darter, Bite) only (Steve 2026-12-15: one form, the lighter; the Spellweaver TINT and type removed, the Cast clip and faerie-weaver palette kept in the script), PASSIVE until hit (Steve 2026-12-15). HEIGHT 1.25
  and 1.6 (Steve 2026-12-15: smaller, more delicate wings, 0.0045 thick), both including the hover gap (LIFT 0.55 in every clip).

## Thunder lizards (2026-12-14)
- `thunderlizard` (Stormback Thunder Lizard), wild plains only, hostile, twos in the first two tiers and threes in the last two. Quests `glands` (Lightning Glands) and `chiefLizards` (Thunder on the Plains).
- Model: scripts/blender/thunderlizard.py on Quaternius's Bull.gltf (models branch animals/glTF), the kodo's script reworked: body let down 0.5, legs re-solved onto their feet, neck dropped, tail bones Tail2-7 lengthened 1.45x in edit mode and every clip's tail rotation keys pulled 60% back to rest (the bull's swish whipped the heavy tail up). Crystal plates are a separate flat-shaded part (faceted diamond-section leaves), cast onto the back; eyes a second material `thunderlizard_glow`. Sources, brief and renders: models branch mobs/thunderlizard.

## Duskhorn Stags (Moonwood's deer, rebuilt WoW-style, 2026-12-14)
- `scripts/blender/stag.py <Stag.gltf> <out>`: Quaternius's Ultimate Animated Animals stag (models branch animals/glTF),
  its rig and 13 clips kept, its mesh and antlers set aside; a new body grown from metaballs round the bones (bear.py's
  pipeline: voxel remesh, smooth, decimate, bone-heat weights), the head drawn 1.3x (HS) with a long nose, big dark eyes
  ringed pale, big ears; the throat's beard as uneven hanging lobes, painted dark (strands read as teeth, tabs as scales).
  Antlers: two beams sweeping out and up with 11 flattened, fat-middled tines each (Part.path: elliptical tubes), forks on
  the long ones, rigid on the head. ~8.9k tris, one 512 atlas baked from masks (mask, mask2, detail, AO).
- Palettes: stag (russet, in game), stag-variant-a (the Shadowhorn's teal-black), -b (silver spirit stag), unwired.
- Type `stag` kept (Duskhorn Stag, PASSIVE), Moonwood herds in every tier. Extra row: the doe. Sources: models branch mobs/stag.

## Treants (2026-12-14)
- `scripts/blender/treant.py <KayKit Adventurers dir> <out> stomper|tangler` builds `treant.glb` (Oldbough Stomper) or
  `treantcaster.glb` (Oldbough Tangler) on elemkit (Barbarian rig, arms widened and stretched 1.45, every clip kept), hunched
  as the giant. Trunk + arms one metaball mass, each leg its own flaring to the ground with five root claws; the face is a
  displaced sheet (giant.py's way) with deep sockets, eye balls on `<name>_glow`, a sunk mouth with separate tooth pegs;
  branches are tongues off the crown and shoulders with ragged metaball leaf clumps plus broad drooping fronds; the tangler
  adds a swept vine helix round each arm (glowing). One 1024 atlas painted in numpy (bark ridges = fbm stretched along the
  limb). ~13k / 14k tris (high for a normal mob: trim the leaves first if needed).
- Attack clips: Unarmed_Melee_Attack_Punch_A (stomper), Spellcast_Shoot with 'hex' green shots (tangler). HEIGHT: stomper 2.5 with its branches, so its head is at the knight's 1.9 (Steve 2026-12-15), tangler 3.4.
- 2026-12-15 Steve: faces less aggressive (the references' 'jaw' is a long beard of bark ridges with a small mouth: fangs
  and the gaping mouth went, the brow arched not scowling, eyes bigger) and one form in leaf, one bare: `LEAFY = CASTER`
  (the stomper bare-branched with forked twigs, blunt crooked branches; the tangler leafy).
- the Highbough Wilds groves in every tier; quests Living Bark + Root and Branch; achievements family 'treants' ('Timber!').
- Census 31 wiki images (project files treant/census.png); brief at models branch mobs/treant/reference-brief.md.
  Extra: the ancient protector model (bulky, leafy, ape-like). Colour coats seen: green, gold, grey-blue (Deeprot,
  Warpwood Guardian), white (Petrified, Withered), orange (Vengeful Ancient): palettes for later.

## Highland Owlbeasts (2026-12-15)
- `owlbeast` (Highland Owlbeast), the wild plains' highlands only (farmCountry moves any lowland owlbeast camp out and
  gives about a third of the highland camps to them), hostile; one, then twos and threes. Quests `owlbeasttalons`
  (Owlbeast Talons) and `chiefOwlbeasts` (Owlbeast Country); achievement family 'moonkin' (Owlbane).
- Model: a TINT of `moonkin` (src/ui/models.ts), the atlas `moonkin-owlbeast` painted by scripts/blender/moonkin.py
  (PAL) on the moonkin's own UV layout, so rebuild the moonkin and its tints together. Drawn 3.4 m (the moonkin 2.9).
  Bound for the planned Hinterlands zone when it ships. Sources and renders: models branch mobs/moonkin (owlbeast.glb,
  renders-owlbeast).

## Succubi (2026-12-15)
- `scripts/blender/succubus.py <kk> <out>`: KayKit's Rogue, slim_body + ground_head first, then parts fitted to the
  measured head. The Rogue's boots are cut away (faces on swatch (2,3)) for greaves and cloven hooves; her own belt kept.
- New bones: `wing.l/.r` + `wingtip.l/.r` (off the chest), `tail_0..3` (off the hips), `whip_0..6` (off handslot.r). Their
  motion is keyed into the five game clips only: the wings' beat and the tail's sway as functions of t; the lash link by
  link from the hand's own motion (gravity, lag, wind when running, lying on the ground), cracked straight forward at
  t = 0.45 of the attack (= clipImpact). Change clipImpact and re-run the script, or the crack lands off the hit.
- Type 'succubus' (Shadowlash Temptress), Moonwood camps with the satyrs (parked until Felwood), achievements family
  'demons' (other demons join it). No quest of her own yet. Atlases for the crimson and ivory colour variants on the
  models branch (mobs/succubus/), not wired.

## Blightsworn Necromancer (the Cult of the Damned's caster, 2026-12-15)

- `scripts/blender/necromancer.py <KayKit Adventurers> <out>`: the Mage (cape, wand, books set aside) with the Knight's
  head (the forsaken brewer's way), slim_body, ground_head last. Her hat kept but reshaped (brim drawn in to half, crown
  45% taller, tip bent back) and dyed black, crimson band. Robe black, let down to the ground (a skirt from the belt,
  ivory and violet hem bands), crimson sash, violet cuffs, a high flared collar behind the head, spiked iron pauldrons
  with bone spikes, a bone skull on the belt, a pointed black goatee, ashen skin. Her 2H staff kept, drawn 1.3x longer
  and turned in the hand so it stands upright at Idle frame 10 (the slot's up direction there); eyes and crystal on
  `necromancer_glow` (green, 0.8). ~6k tris.
- Type `necromancer` (Blightsworn Necromancer), 2.4 m (the hat adds a lot above the head; the body matches the
  plaguebrewer's), in CHARACTERS. Ranged `shadow` bolts. Haunted woods until the Plaguelands zone: one camp a tier, the
  necromancer standing among the skeletons and zombies he raised (they lie in the ground, he doesn't). Quest
  `grimoire` (Forbidden Pages), achievements family 'cult' ('Cult Breaker').
- Census 30 wiki images (necromancer: Scholomance, Thuzadin, Deatholme, Morbent Fel, Gunther; acolyte: hooded and
  masked; summoner; liches). Brief: `mobs/necromancer/reference-brief.md` on the models branch. Extras on mobs.csv:
  acolyte (hooded, masked), dark summoner (spiked pauldrons, skull staff, summons).

## Felhounds (2026-12-15)
- `scripts/blender/felhound.py <Wolf.gltf> <out>`: the worg's method (worg.py) on Quaternius's wolf rig, all 12 clips kept:
  a metaball body (deep and heavy, so the long wolf legs read short), a separate plates mesh down the spine (bone heat
  like the body), jaw and mouth rigid on Head; built parts (Part: spike, path for the tentacles, ball): horns sweeping
  forward, teeth rows, two tentacles (Bezier path, rigid on Torso3/Neck1, so they ride the body; no sway bones yet) with
  a five-point star, quills, tail spines, ankle tufts, claws. Steve 2026-12-16: head bigger (HS 1.78), horns bigger
  (1.9 long), legs thicker, hide lighter and more orange. Painted from baked masks + a baked rest-position image
  (the plates' bands) + a Voronoi edge bake (the hide's cracks). ~12.2k tris, one 512 atlas, one material.
- Type `felhound` (Spellmaw Felhound), HEIGHT 2.8 (to the tentacle stars; its back about a worg's), Moonwood tiers and
  the fel circle (landmarks.ts) until Felwood is built; quests feltendrils, chiefFelhounds; achievements family
  'demons' (imp and infernal join it). Variants a (violet, fel green) and b (blue-teal, a manahound) unwired.
- Brief, census (27 wiki images: one melee hound, Classic and Legion models) and renders: `mobs/felhound/` on the models
  branch.

## Runescar Plaguehounds (2026-12-16)
- `scripts/blender/plaguehound.py <Wolf.gltf> <out>`: felhound.py's road on Quaternius's wolf rig, all 12 clips kept: a
  lean metaball body (deep chest, tucked waist, long legs), jaw and mouth rigid on Head; built parts: tall ears and brow
  horns and jaw spurs (rigid on Head), a mane of pale spikes cast down onto the neck (bone-heat weights of the face hit),
  a tail tuft, teeth rows, nose, claws; eyes and paw fire a second material `plaguehound_glow` (0.6). Runes are painted
  from a baked rest-position image (rings on the shoulders, haunches and neck, bars down the forelegs). UVs: hide islands
  scaled up before packing so the mane's many spikes don't take the atlas. ~10.4k tris, one 512 atlas + glow.
- Coat slate-grey (Steve 2026-12-16: grey, the commonest darkhound coat), green runes and fire kept. Type `plaguehound` (Runescar Plaguehound), HEIGHT 1.4 (to the ear tips; Steve 2026-12-16: smaller, about a Timber Wolf), haunted tiers (packs of 2, 3, 3, 4) until the
  Plaguelands ship; quest plaguefangs, and chiefBlight takes it; achievements family 'beasts'. Variants a (cursed
  darkhound, lavender) and b (bloodhound, red) unwired. Brief, census and renders: `mobs/plaguehound/` on the models branch.

## Sniggerjaw Hyenas (2026-12-15)

`scripts/blender/hyena.py <Wolf.gltf> <out>` builds type 'hyena' (Sniggerjaw Hyena) on Quaternius's wolf rig with
bigcat.py's metaball road: the wolf's 12 clips kept, the head carried low and the short tail hung down baked into the
rest; a sloping body (high shoulder hump, small low rump), long thin legs, a big blunt head with the jaws open in a
snarl (upper and lower teeth as spikes), big rounded ears, a crest of dark 4-sided bristles cast down the neck to
mid-back. Painted from baked rest positions: tawny coat, jittered-grid dark spots, dark barred stockings, black muzzle
and ears. ~7.7k tris, one 512 atlas. Palettes `hyena`, `hyena-variant-a` (purple) and `-b` (grey-white) are written as
textures; only `hyena` is wired. Wild plains packs (PLAINS_TIERS); quests Bristly Manes + The Laughing Pack; beasts
achievements. Census (48 wiki images, models branch mobs/hyena/reference-brief.md): one Classic model in many coats,
plus the newer chunky retail model (not used). When the plains split, the hyenas go to the Barrens-like zone.

## The Ebonpact (our Shadow Council, 2026-12-15)

- Types `pactwarlock` (Ebonpact Warlock, 'shadow' shots) and `pactenforcer` (Ebonpact Enforcer, mace chop), both from
  `scripts/blender/pact.py <dir holding human.blend> <out> warlock|enforcer`, layered on the Redmask Cutthroat's
  human.blend (human.py), so body, face and head carry over. Warlock: the mask and sword set aside, a long violet robe
  with a pointed ragged hem and a green rune band, a black tabard with a green eye sigil, a fan of black spikes behind
  the neck, iron pauldrons with bone horns, a black goatee, staff with two horns round a fel-green orb, fel fire in the
  left hand. Enforcer: the mask dyed violet, charcoal leathers, iron pauldrons with spikes, a violet eye tabard front
  and back, a flanged spiked mace. Eyes on `pact_<form>_glow` (fel green, strength 0.8). ~5.4k / 6.4k tris.
- Census (40 wiki images: Shadowsworn, Jaedenar, Dark Strand, Burning and Searing Blade, Shadow Council Warlock and
  Enforcer, the demon lords): robed casters lead (about 22), armoured enforcers and thugs next (about 11): those two
  are the core. Extras on mobs.csv: summoner (with a voidwalker or felhunter), assassin, shadow lord (Fel'dan,
  Banehollow). Brief at models branch mobs/pact/reference-brief.md.
- Parked in Moonwood (cult camps in every tier; the Fel Circle landmark may stand behind one) until the planned Felwood
  zone ships: move them there then, beside the demons. Quests Sigils of the Pact + Break the Ebonpact; achievements
  family 'ebonpact' (Pactbreaker).

## Plagued beasts (2026-12-15)

- **Blightfur Grizzly** (`plaguebear`) and **Blightback Swine** (`plagueboar`): the grizzly and the Ridgeback Boar in
  plagued atlases (TINTS `bear-plagued`, `boar-plagued`), as Classic's Diseased Grizzlies, Mange and the Angerclaws, and
  Plagued Swine, Hamhide and Varah. Parked in the haunted woods until the Plaguelands zone comes; move them there then.
- The marks are painted, no new geometry: `scripts/blender/plaguekit.py` bakes the world position and normal into the
  atlas (so a mark runs across UV seams) and lays on ragged sores crowded with yellow blisters, claw-rake gashes with
  a pale rib bar (the bear) or bare ribs on rotted hide (the boar), and dark hollows round the boar's eyes. bear.py and
  boar.py write `bear-plagued_texture.png` / `boar-plagued_texture.png` beside their other palettes (same UV layout:
  both builds are deterministic, checked pixel-identical against the shipped atlases).
- The bear keeps its glossy black eyes (Steve: no glowing eyes on the bear), though the references have pale ones.
- Quests: Blighted Pelts, Rotten Tusks (collect), Cull the Blighted (slay either). Pet families: bear and boar.

## Gorillas (the jungle's Mosscrest troops, 2026-12-15)
- Types `gorilla` (Mosscrest Gorilla, Unarmed_Melee_Attack_Punch_A) and `silverback` (Mosscrest Silverback, 2H_Melee_Attack_Chop, poise), jungle only; quests `gorillafangs` (Gorilla Fangs) and `chiefGorillas` (Gorilla Hunt), achievements family 'beasts'. HEIGHT 2.2 / 2.7.
- Model: scripts/blender/gorilla.py <KayKit Adventurers dir> <out>, the yeti's method on KayKit's Barbarian (his meshes set aside, a metaball body with bone heat on 20 deform bones, head/jaw/mouth/crest/beard rigid on the head bone, a stoop and long arms baked into the rest). The head is laid out then scaled 1.12 about HC (HS), so casts and head masks go through HS. One atlas layout, four palettes: gorilla, silverback (adds the 'silver' saddle mask and the beard object, exported only in silverback.glb), variant-a (Un'Goro slate teal), variant-b (Groddoc rust). Sources, brief and renders: models branch mobs/gorilla.
- No knuckle-walking clip on the KayKit rig, so (Steve 2026-12-16: much smaller, almost round, look as if on all fours) the trunk is baked pitched far forward (spine 26°, chest 34°, head -56°, G_SPINE/G_CHEST/G_HEAD), arms stretched (1.25, 1.5) so the knuckles reach the ground in the idle, and knuckle_run() rewrites Running_A's arm keys: arms hanging from the idle pose, swinging 22° forward / 16° back with the opposite leg. HEIGHT 1.3 / 1.6.

## Felguards (2026-12-15)
- `scripts/blender/felguard.py <kk> <out>`: KayKit's Barbarian, slimmed (Steve 2026-12-16: slim and athletic; slim_body torso 0.78/0.8, limbs 0.8, then muscle back on arms/chest). The belly under the waist plate is drawn in to `taper(z)` (hips, narrow waist, chest) and the plate fitted to that taper, so it reads as a V; only the pecs show. Steve 2026-12-16 ("pecs and shoulders look odd"): the Barbarian's neck/upper-back mound is brought down and in, trapezius slopes neck to shoulder, flat pecs high on the chest sweeping into the armpits, pauldrons are deep domes over the shoulder + a lower lame with gold bands (no flat discs). Legs 1.4× (upperleg pose-scaled, the hips
  raised by the same amount, `armature_apply`, as dwarf.py shortens them), the waist (hips/spine) drawn in, the legs
  drawn in toward their bones, then all-new parts: own demon head (loft), crest horns, back spines on a back plate,
  pauldrons, vambraces, a belt over the Barbarian's own (his belt is drawn into his torso's swatch, so the torso is
  painted afresh), cuisses, knees, greaves, sabatons, and a glaive in handslot.r. The fists are the Barbarian's mitts,
  grown a little and painted as gauntlets. `extent()` measures the body at a height for fitting the armour: the
  meshes are low-poly, so use a band of ±0.07 m or more, or it finds nothing.
- Type 'felguard' (Felsworn Legionnaire), 2H: idle clip `2H_Melee_Idle` (the glaive held ready), attack
  `2H_Melee_Attack_Chop`. Moonwood camps with the succubi (parked until Felwood), achievements family 'demons'. No
  quest of his own yet. Atlases for the amber and fel-green colour variants on the models branch (mobs/felguard/),
  not wired.

## Tar beasts (2026-12-15)
- **Blackpitch Lurker** (type `tarbeast`, `scripts/blender/tarbeast.py` on `elemkit.py`): KayKit Barbarian rig, arms
  stretched (ARM_K 1.6) and the spine/chest bent forward, head back, applied as the rest pose before any mesh (giant.py's
  way). Body metaballs (torso + arms one mass, each leg its own stump); cords are tubes swept round the limbs on the
  surface (`wrap`); the mane a metaball mantle cast onto the shoulders and lifted into a dome over crown and hump, drooping
  lobes at its edge and a short fringe (Steve: mossy on top only, no hanging locks); the face a
  small oval displaced sheet (brow, sockets, a long drooping nose) with a beard of moss tendrils; pale flowers + leaf
  stars on the crown; three hooked claws and a thumb a hand; tar drips at the elbows and belly.
- About 7,600 triangles (a normal mob: Steve 2026-12-16, moss only on top, no hanging locks), one 1024 atlas, `tarbeast`
  (roughness 0.5, wet tar) + `tarbeast_glow` (eyes, petals). HEIGHT 3.0. Clips: Idle, Running_A, 2H_Melee_Attack_Chop,
  Hit_A, Death_A (the Barbarian's).
- Coats: `tar` (the game's) and `bog` (tarbeast_bog_texture.png, brown-green mud and yellow-green moss, on the models
  branch, unwired: the Bog beast row could be a TINT of this model). Camps: jungle, one then ones and twos; the Tar Pits
  landmark draws their camp. Parked there until an Un'Goro zone ships.
- Brief and census: `mobs/tarbeast/reference-brief.md` on models. Extra: Tar beast (lord), the elite.

## Gargoyles (2026-12-15)
- `gargoyle` (Blightwing Gargoyle), the haunted woods, roosts of two to four in every tier, hostile; bound for the
  planned Plaguelands zone when it ships. Quests `gargoyletalons` (Gargoyle Talons) and `chiefGargoyles` (Ground the
  Blightwings); achievement family 'undead'. Drawn 2.6 m to the wing tips (the body about 2 m).
- Model: scripts/blender/gargoyle.py. KayKit's Barbarian rig with every clip kept and his meshes set aside; a new body
  of metaballs (body, tail, head, ears, jaw, mane) skinned by bone heat (tail on the hips, mane head to chest), hunched
  by armature_apply. The wings are dragonkit.py's membranes on new bones (`wing1/wing2/finger0-3.L/R` on the chest),
  added after the hunch, and their motion is keyed into Idle, Running_A, Dualwield_Melee_Attack_Slice, Hit_A and
  Death_A (other clips leave the wings at rest, raised and spread). One textured material plus `gargoyle_glow` (eyes).
- Paint: masks and Voronoi plate edges baked in Cycles, painted in numpy. Don't quantise the atlas: median-cut merged
  the white mane with the green eyes (it came out lime).
- Colour variants `gargoyle-variant-a` (dusk violet, Gargoyle Sentry) and `-b` (sandstone, Stonespine) as textures on
  the models branch, unwired (TINTS could). Brief and census: `mobs/gargoyle/reference-brief.md` on models. Extras:
  acid spitter, stoneskin elite (mobs.csv).

## Bound Voidwalker (Classic's voidwalker, 2026-12-15)

- `scripts/blender/voidwalker.py <KayKit Adventurers> <out>`: KayKit's Barbarian rig only (all his meshes set aside),
  baked as the apparition's: hips +0.3, spine bowed 16° forward and widened, head sunk 0.1 and kept looking ahead, arms
  1.2/1.3 long. Body = metaballs (chest, hump, deltoids, traps, arms, broad hands, a small low head with brow and jaw, the
  waist into a tail of smoke to a point at the ground), voxel-remeshed, smoothed, decimated; UVs cylindrical (trunk:
  u round from the front at 0.75, v up; arms round and along; head faces spherical from the face's middle, darkening to
  a crease so the head stands out of the shoulders). Weighted to the two nearest bones (tail on hips).
- Parts: bronze bracers (tubes, rims, a diamond setting, three spikes), green stones on `voidwalker_gem_glow`, pale eyes
  on `voidwalker_eye_glow`, three talons and a thumb per hand. Body material `voidwalker_body_lit` (self-lit 0.35, so it
  never sinks into Moonwood's dark). ~3.9k tris, one 1024 atlas.
- Type `voidwalker` (Bound Voidwalker), 2.5 m, poise, Dualwield_Melee_Attack_Chop (both fists). Moonwood: a hellcaller and
  voidwalker camp in every tier, Fel Circle guards; quests `voidessence`, `chiefVoidwalkers`; achievements family 'demons'.
  PET_FAMILIES.voidwalker draws this model (height 2.0).
- Census 19 wiki images (Voidwalker_Minion.jpg, Summoned_Voidwalker.jpg, Zar'shuul.jpg etc.); brief at models branch
  mobs/voidwalker/reference-brief.md. Extra: Outland's shadeplate voidwalker (smoky black, stone pauldrons).

## Dreadlords (2026-12-16)
- `scripts/blender/dreadlord.py <KayKit Adventurers> <out>`: KayKit's Barbarian, hat/cape/weapons/legs set aside; the
  satyr's long goat legs (leg bones scaled 1.45, hips raised, `armature_apply`); `slim_body` then `ground_head` (jaw 0.62,
  lower 1.18, scale 0.6: a much smaller head than the shared one, Steve 2026-12-16; ears 0.01: his own long ears;
  horns big, out to the sides then up); the Barbarian's hair and beard painted skin (bald, a pointed chin). Parts:
  horns, ears, fangs, claws, bracers, pauldrons (gem on `dreadlord_glow`), collar, sternum ridge, belt gem, violet tabard
  (skull painted, corrected for the panel's aspect), tassets, goat legs with cuisses and knee spikes. Bat wings: new bones
  wing1/wing2/finger0-3 per side on the chest and dragonkit's membranes (the gargoyle's way), the kit's region UVs mapped
  onto atlas swatches so it stays one material; wings keyed in Idle, Running_A, Dualwield_Melee_Attack_Slice, Hit_A,
  Death_A. ~9.8k tris (elite budget). Spare atlases `dreadlord-variant-a` (red wings, gold plate) and `-b` (dark,
  Balnazzar's) on the models branch.
- Type `dreadlord` (Duskmantle Dreadlord), HEIGHT 3.7 (to the wing tips; his body a head over the felguards), in
  CHARACTERS (head rescaled in game). Moonwood tiers 2-4 with felguards, Fel Circle mobs; quests `dreadsignets` and
  `chiefDreadlords`; achievements family 'demons'.
- Census 33 wiki images (project files dreadlord/census.png); brief at models branch mobs/dreadlord/reference-brief.md.

## Infernals (2026-12-15)
- `scripts/blender/infernal.py <KayKit Adventurers> <out>` on `elemkit.py` (the stone elementals' kit): the Barbarian's rig,
  arms widened and stretched, spine and chest bent forward and the head back, the legs scaled 1.45 from the hip and the
  hips raised to the ground (pose, then `armature_apply`, so every clip plays hunched on longer legs). Every piece is a
  rigid boulder on one bone (chipped facets); `rock(..., fel=[dirs], felk)` turns the vertices facing a joint into part
  `FEL` with a 0..1 grade, so the stone's own cap glows (`infernal_glow`) and the paint greens the rock toward it.
  Glowing knots (`CORE`) at the joints, a crack of fel beads ray-cast onto the chest in a Y, eye slits tilted angry, a
  grin, a crown of flame tongues. ~10k tris, one 1024 atlas; spare coats `infernal-variant-a` (slate blue, the Sentry)
  and `-b` (violet, the Warbringer) as textures on the models branch.
- Type `infernal` (Shardfall Infernal), HEIGHT 4.4 (Steve 2026-12-16: "make them bigger"; was 3.2), radius 1.1, reach 2.9, `2H_Melee_Attack_Chop`, poise. Moonwood camps every tier (with
  satyr hellcallers later), and the Fel Circle landmark prefers its camps. Move to Felwood when that zone exists.
- Census 29 wiki images (project files infernal/census.png); brief at models branch mobs/infernal/reference-brief.md.

## Gutstitch abominations (2026-12-15)
- Types `abomination` (Gutstitch Butcher, 1H chop with a cleaver) and `abomspewer` (Gutstitch Spewer, 'hex' shots as bile,
  Throw clip), both 3.0 m, in the haunted woods' tiers until the Plaguelands zone ships (then move them there).
- `scripts/blender/abomination.py`: elemkit's metaball road on the Barbarian rig (giant.py's method): hunch made the rest
  pose, one body mass with a negative blob carving the belly gash, legs each their own mass, a metaball head per form
  (underbite, crooked teeth, tusks, the Butcher's tongue, the Spewer's gape and drool), ribs, iron band and guts on the
  gash, chains, kit in the hand slots, a third arm rigid on the chest. Painted: Voronoi hides with stitched seams.
  Both forms are baked together; each form's own parts are moved aside during the bake so their AO doesn't mix.
- Sources, census and brief: models branch `mobs/abomination/`. Extra on the mob list: the boss (Patchwerk-like).

## Charnel grubs (2026-12-16)
- Types `grub` (Charnel Grub, 0.6 m tall; was 0.95, Steve: smaller) and `grubdevourer` (Charnel Devourer, 0.9 m, TINTS `grub-devourer`), the
  carrion grubs, in the haunted woods' tiers until the Plaguelands zone ships (then move them there). Bite clip, slow.
- `scripts/blender/grub.py`: new geometry on a rig of its own (body in the middle, chest/neck/head forward, tail0/tail1
  back, jaw_L/jaw_R mandibles), one lathed body (oval section, flat belly, eleven telescoping ridged rolls, pointed
  tail, open front closed by a lathed lip ring, throat funnel and tooth ring), elemkit for the bake, paint and export.
  Clips Idle, Crawl (a squeeze wave tail to head, bone scale keys), Bite (rears, mandibles spread, lunges at 0.5),
  Hit, Death (rolls onto its side and curls). About 7k triangles, one material.
- Sources, census and brief: models branch `mobs/grub/`. Palettes variant-a (pink rot worm) and variant-b (pale
  ravager grub) on the models branch, unwired. Extras on the mob list: the Silithid grub (desert) and the giant
  burrowing worm.

## Gravelback troggs (2026-12-16)
- Types `trogg` (Gravelback Skullbasher, 1H chop with a club) and `troggcaster` (Gravelback Geomancer, 'rock' shots,
  Spellcast_Shoot), both HEIGHT 1.75, in the cave's tiers (bands of three to six; two bands in the later tiers).
- `scripts/blender/trogg.py`: gnollkit's road on the Barbarian (as gnoll.py): slim_body, arms lengthened by pose-scaling
  (troll.py's way) and the forearms thickened, own head (no ground_head), stone-shard crest and growths, the Barbarian's
  chest strap bared (leather faces above the belt moved to hide), hunch made the rest pose. Writes two colour variants
  (slate-blue Rockjaw, violet Caverndeep); `trogg_caster.py` opens trogg.blend and uses variant a for the Geomancer.
- Sources, census table and brief: models branch `mobs/trogg/`. Extras on the mob list: backbreaker, ambusher, digger,
  irradiated (a palette).

## Mossrot trolls (2026-12-16)
- Steve's "moss flayers": Classic's Mossflayer trolls (Zul'Mashar, Eastern Plaguelands). Types `mossflayer` (Mossrot
  Shambler, one of their risen dead, claws: the ghoul's Dualwield slice, 2.4 m) and `mosscannibal` (Mossrot Cannibal,
  the troll witch doctor's model with the `troll-moss` atlas, 'hex' shots, 2.6 m). A camp a tier in the haunted woods
  until the Plaguelands zone ships (then move them there). Own quests: Grave-Moss Charms (collect), Lay Them Down (slay).
- `scripts/blender/mossflayer.py` opens troll.py's troll.blend: every role kit set aside, hunched further (spine 10,
  chest 8, head -18), atlas repainted (wraps on the sleeve swatch run diagonally so they ring both the arms, whose UVs
  run along u, and the shins, along v), beard locks hung from the measured jaw, a mossy hide on the right shoulder,
  rags at the belt, the eye faces on a `mossflayer_glow` material. The Cannibal's palette is the `moss` entry in
  troll.py's TRIBES. Rebuild troll.blend first, then mossflayer.py.
- Sources, census and brief: models branch `mobs/mossflayer/`. Extras on the mob list: shadowhunter, warlord.

## Gravespinner Fiends (Classic's crypt fiends, 2026-12-16)
- `cryptfiend` (Gravespinner Fiend), the haunted woods, nests in every tier (one, two with two ghouls, three), hostile;
  bound for the Plaguelands zone when it ships. Quests `fiendcarapace` (Fiend Carapace) and `chiefCryptfiends` (Cut the
  Threads); achievement family 'undead'. HEIGHT 1.9, radius 0.65 (Steve 2026-12-16: smaller, was 2.6).
- Model: `scripts/blender/cryptfiend.py <Spider.glb> <out>` on Quaternius's Easy Enemy spider rig (models branch
  easy_enemy/glb/Spider.glb), bugkit.py's part builders. The front legs are moved up to the shoulders in edit mode
  (chain shortened to 0.72) and turned down-and-forward by pose + armature_apply: the clips swing them as arms. Legs:
  each segment rigid on its own bone with a ball over the joint (the spider's knees fold so far that a ring blended
  between two bones pinches to nothing). The head (Steve 2026-12-16: "there should be a distinct head") is one long
  pale skull on a neck held clear of the shoulders, grown 1.35x about the neck's top; no white spikes, horns or quills
  anywhere (Steve: they threw the silhouette off), knees are round bone caps. Then (Steve, same day: "add some hair
  back", from the reference) a shaggy coat of thick bent locks over the abdomen (`lock()`: 5-sided tapered sweeps that
  stand off the surface and curl down, longest on the ridge) and a dark mane from the crown down the back of the neck.
  The head is painted grey, not white (Steve, same day). The face (Steve: "improve the head and face design, check
  census"): from the census faces, a broad hood with a
  flat face, its sides flaring down past the cheeks, a brow ridge, three pairs of glossy dark eye domes (painted
  highlight, small green glow in each), a gem on the brow, and two long furred mandibles (S_FANG) hanging over the chest.
- Clips: Idle, Walk, Attack kept; Hit made from Spider_Jump's crouch (frames 0 to 4 and back); Death rekeyed (body
  pitched 24 degrees and dropped 0.6 m, each leg turned up at the hip by the same, arms/head/abdomen 60% of the spider's
  death): the spider's own rolls onto its back and buried the torso.
- One material plus `cryptfiend_glow` (eyes). Colour variants `cryptfiend-variant-a` (teal) and `-b` (gold) as textures
  on the models branch, unwired. Brief and census: `mobs/cryptfiend/reference-brief.md` on models. Extras: overseer
  elite, crypt lord (mobs.csv). About 7k triangles.

## Moss flayers (bog beasts) (2026-12-16)
- Steve's "Warpwood moss flayers" (Dire Maul): type `bogbeast`, Rotroot Flayer, 2.4 m (Steve: smaller; was 3.4), Moonwood's tiers until Felwood is built (moved out of
  the Highbough Wilds 2026-12-16: Steve "looks out of place but may look ok in felwood"; one, then pairs; move to Felwood then). Quests Living Moss (collect), Weeding the Wood (slay).
- `FORM=flayer python scripts/blender/tarbeast.py <kk> <out>` writes bogbeast.glb: the tar beast's body and mane plus
  `shard()` bark plates (part id BARK) on the forearms, upper arms, thighs and shins, the 'moss' coat. Pass an
  absolute out dir: with a relative one the atlas isn't embedded in the GLB (it exports white).
- Census 32 wiki images (project files bogbeast/census.jpg): palettes for later TINTS (blue-black Fen/Lake/Mire,
  teal mane with red bark, yellow-green Shadethicket/Swampwalker). Sources models branch `mobs/bogbeast/`.
