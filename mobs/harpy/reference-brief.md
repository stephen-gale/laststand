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
