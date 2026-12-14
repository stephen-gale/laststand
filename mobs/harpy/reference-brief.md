# Harpy: reference brief and build report (2026-12-14, redone to the mob build prompt)

## Sources actually opened
- warcraft.wiki.gg/wiki/Harpy (text): a cross between a night-elf woman and a hunting bird; large wings for arms; long taloned feet; clans Bloodfeather, Bloodfury, Dustwind, Northspring, Screeching, Windfury, Witchwing, Wormwing.
- Screenshots and concept art (wowpedia images on static.wikia.nocookie.net: Witchwing_Harpy.jpg, Windfury_Harpy.jpg, Harpy_concept_art.jpg). Used for proportions, silhouette and palette only.
- Role variants researched by the harpy caster thread (Windcaller / Wind Witch / Storm Witch, Slayer, Ambusher / Roguefeather, Matriarch).

## Features that must read at phone distance
1. Wings in place of arms, broad and long.
2. Long, bird legs from the knee down: scaly shins, big hooked talons.
3. Slender humanoid woman's upper body and face.
4. A feather crest and long hair.
5. Feathered thighs or cuffs at the knee.
6. Bright plumage (blue, black, pink-red by clan).

## Silhouette
Tall and leggy, wings spread wide (T) or folded to the ground, crest on top.

## Palette
Main: teal plumage. Supporting: indigo mane and primaries. Accent: crimson crest and tips, gold legs.

## Variants found
- Roles: warrior (built), **caster** (windcaller; the harpy thread is building it), slayer (elite), ambusher, matriarch: rows in `docs/mobs.csv`, to do.
- Colour: by clan (Witchwing black, Northspring pink-red, Windfury blue).

## Kept original
Our own feather and leg geometry and textures; a tunic of plumage rather than bare skin; our palette.

## Base shortlist
| Base | Scores | Total |
|---|---|---|
| KayKit Rogue (chosen) | 4, 4, 5, 5, 5, 2, 2 | 27 |
| KayKit Mage | 4, 3, 5, 5, 5, 2, 2 | 26 |
| Quaternius bird (Animals) | 2, 2, 2, 3, 1, 1, 2 | 13 |

## Build report
- Script: `scripts/blender/harpy.py`. GLB: `mobs/harpy/harpy.glb`; game: `public/models/harpy.glb`. Renders: `mobs/harpy/renders/`.
- Base: KayKit Adventures `Rogue.glb`, legs, cape and weapons set aside; the shared head (`ground_head`) kept, as hers is a human face.
- Triangles: 7,577. Texture: one 1024 atlas, 1 material (`harpy`).
- Bones: 41, names unchanged; the hips and everything above raised 0.5 m and the leg bones stretched (knee at 0.56 m), so she stands on long bird legs. Clips: all 76; the game uses Idle, Running_A, 2H_Melee_Attack_Chop, Hit_A, Death_A.
- Changes in the redo: long legs with a bare thigh, a feather cuff at the knee, long scaly shins and bigger talons; bigger wings; a short skirt so the legs show; a smaller ruff.
- Problems fixed: the export came out in the rest pose (the rig was left at REST: set back to POSE before export); the bigger primaries dug 0.5 m into the ground when the arms hang (re-angled and shortened: about 0 m in idle, 0.2 m at the run's widest swing).
- Needs Steve's judgement: her head is the shared head, still rounder than the Classic face.

## Variant census (2026-12-14)
30 Classic harpies, images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/…, named `<Mob_Name>.jpg`), sheeted and looked at (the sheet is kept outside the repo: the images are Blizzard's). Not found on the host: Bloodfury Windcaller / Storm Witch, Screeching and Northspring harpies.
All share one body (bare skin, arms as wings, feathered thighs, scaly shanks, big talons); the clans differ by palette: Witchwing pale skin and black wings, Windfury and Dustwind teal and blue, Bloodfeather and Bloodfury red and orange, the sorceresses white and pink.

| Mob | Clan / zone | Role (read from the image) |
|---|---|---|
| Witchwing Harpy, Windfury Harpy, Bloodfury Harpy, Bloodfeather Harpy, Dustwind Harpy | Barrens, Mulgore, Ashenvale, Teldrassil, Desolace | base (Harpy Raider) |
| Dustwind Pillager | Desolace | base |
| Witchwing Windcaller, Windfury Wind Witch, Windfury Sorceress, Bloodfeather Sorceress, Bloodfeather Wind Witch, Dustwind Storm Witch (lightning in her hands) | | caster (Harpy Stormcaller) |
| Witchwing Slayer, Bloodfury Slayer, Bloodfeather Fury, Dustwind Savage | | brute (slayer row) |
| Witchwing Ambusher, Bloodfury Ambusher | | skirmisher (ambusher row) |
| Witchwing Roguefeather, Bloodfury Roguefeather (a blade in each hand) | | armed skirmisher (new roguefeather row) |
| Windfury Matriarch, Bloodfeather Matriarch | | elite (matriarch row) |
| Serena Bloodfeather, Sister Hatelash, Grenka Bloodscreech, Edana Hatetalon, Fury Shelda, Bloodfury Ripper | Barrens, Mulgore, Ashenvale, Teldrassil | named leaders: matriarch row (bosses) |
| Wormwing Screecher | Stonetalon | base (red palette) |
| Marion Wormwing | Stonetalon | a hunched purple crone: new hag row (boss) |

Rows on docs/mobs.csv: raider (done), stormcaller (done), slayer, ambusher, roguefeather, matriarch, hag. Clan palettes are colour variants (TINTS in models.ts, as the trolls' tribes).
Size check (in game, 2026-12-14): Harpy Raider and Stormcaller stand the same body height (the Stormcaller's plumes on top), a head taller than the Knight, as the wiki's harpies stand over a human. The matriarch should be bigger when built.
