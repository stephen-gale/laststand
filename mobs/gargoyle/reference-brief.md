# Gargoyle: reference brief (2026-12-15)

## Sources opened
- warcraft.wiki.gg (via WebFetch): Gargoyle (race page, its notable list and image file names), Gargoyle (Stratholme),
  Stoneskin Gargoyle (Naxxramas, level 31 elite in Classic's numbers on that page: Acid Volley, Stoneskin).
- Search results (titles only): Stonespine Gargoyle, Scourge Gargoyle, wowclassicdb Stoneskin Gargoyle (npc 16168),
  Wowhead Stonespine (npc 10809, Stratholme rare).
- Images: 27 files from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted and looked at. Not
  committed (Blizzard's); the census sheet is in the project files, gargoyle/census.png.
- Not opened: wowhead.com, wowpedia.fandom.com and warcraft.wiki.gg in bash (blocked); no model viewer reachable.

## What it is
- Undead (Scourge). Classic: Naxxramas (Plague Quarter: Stoneskin Gargoyle, Plagued Gargoyle), Stratholme
  (Stonespine, gargoyles of Slaughter Square), the Plaguelands; Kirtonos the Herald (Scholomance) uses the model in his
  bat form. Later: Icecrown (Spire, Stonespine, Aldur'thar and Vigilant Gargoyles), Ebon Blade gargoyles.
- Hostile, melee clawers that swoop; some spit acid; they can turn to stone, motionless, posing as statues, to heal.

## Features that must survive at phone distance
1. Huge leathery bat's wings, held high and spread, the wrists above the head, a hooked claw at each wrist.
2. Gaunt, hunched, long-armed body; the shoulders humped up round the neck.
3. A bat's face: pug nose with a leaf over it, wide mouth, jutting fangs (an underbite), heavy brow.
4. Big pointed ears out to the sides and up.
5. Glowing eyes (green, pink or red by coat).
6. A shaggy pale mane from the crown down the nape (the Classic Stoneskin and Plagued Gargoyles' white mane).
7. Big clawed hands and digitigrade-looking feet with talons.
8. Stone skin: cracked plates (our addition to sell "stone" in the hand-painted style; WoW's is a rough hide).
9. A whip of a tail (the concept art's, with a spade tip).

## Silhouette
- Head: small on the body, thrust forward; ears make a wide V above it.
- Shoulders: humped; wings rise from the shoulder blades, not the arms.
- Limbs: long thin arms reaching to the knees in the hunch, big hands; heavy thighs, thin raked shins, long feet.
- Wings: the dominant shape, about twice the body's width each side.
- Tail: low, trailing behind on the ground.
- Posture: hunched forward, head up, arms hanging and ready.

## Colours
- Main: blue-grey stone (Stoneskin/Plagued Gargoyle's pale blue skin, darkened for value).
- Supporting: dusky lavender-grey wing membrane, darker at the arm, paler to the edge; dark slate spars.
- Accents: white mane, plague-green glowing eyes, pinkish inner ears, ivory fangs, near-black claws.

## Census (27 images)
| Image | Role |
|---|---|
| Aldur'thar_Sentry.jpg | base melee (teal coat) |
| Boneguard_Scout.jpg | base melee (dark) |
| Dire_gargoyle.png | base melee (render) |
| Dreadwind.jpg | base (flight master, teal) |
| Ebon_Blade_Gargoyle.jpg | base melee (white) |
| Ebon_Blade_Winged_Defender.jpg | base melee (teal) |
| Effritus.jpg | stoneskin elite (named, pale stone, statue-like) |
| Frenzied_Gargoyle.jpg | base melee |
| Gargoyle.jpg | concept art (horns, tail) |
| Gargoyle_(Darkshore).jpg | base melee (dark blue) |
| Gargoyle_(Stratholme).jpg | base melee (red-lit) |
| Gargoyle_Ambusher.jpg | base melee (teal) |
| Gargoyle_Sentry.jpg | base melee (dusk violet) |
| Gargoyle_TCG.jpg | card art (fan-facing art, pose ideas only) |
| Gilded_Gargoyle.jpg | Hearthstone art (gold statue) |
| Gish_the_Unmoving.jpg | stoneskin elite (named, green wings) |
| Kirtonos_the_Herald.jpg | boss (human form shown; his bat form is the model) |
| Plagued_Gargoyle.jpg | acid spitter (Classic Naxxramas, pale blue) |
| Putrid_Gargoyle.jpg | base melee |
| Shatterskin_Gargoyle.jpg | Hearthstone art |
| Spire_Gargoyle.jpg | acid spitter (Icecrown) |
| Statue_Gargoyle_Pose.png | statue pose (stoneskin) |
| Stoneskin_Gargoyle.jpg | acid spitter / stoneskin (Classic Naxxramas) |
| Stonespine.jpg | stoneskin elite (Classic Stratholme rare, brown) |
| Stonespine_Gargoyle.jpg | base melee (Icecrown) |
| Stonespine_Gargoyle_TCG.jpg | card art |
| Vigilant_Gargoyle.jpg | base melee (green wings) |

Counts (in-game images): base melee 16, acid spitter 3, stoneskin elite / statue 4, boss 1. One model in many coats.
- Core: the base melee form only (16 of 24; the family's signature). Named **Blightwing Gargoyle** in game; the CSV
  row is `Gargoyle (blightwing)`.
- Extras: `Gargoyle (acid spitter)`, `Gargoyle (stoneskin elite)` (mobs.csv, `to do`).
- Colour variants (same model): dusk violet (Gargoyle Sentry) = gargoyle-variant-a; sandstone with red eyes
  (Stonespine) = gargoyle-variant-b; blue-grey (Stoneskin/Plagued) = the main coat.

## Base
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | Little new geometry | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Barbarian rig + new body + new wing bones | 4 | 4 | 5 | 5 | 3 | 2 | 2 | 25 |
| KayKit Rogue (the CSV's suggestion) | 3 | 2 | 5 | 5 | 2 | 1 | 2 | 20 |
| Own rig on dragonkit (as the bat) | 4 | 4 | 3 | 2 | 3 | 2 | 1 | 19 |
- The Barbarian rig wins: the gargoyle is a biped that claws like a man, so it shares the Adventurers' clips (the
  moonkin's two-claw rake); his broad frame suits the hunch. The wings need bones of their own either way; the dragon
  kit already makes membranes on arm, forearm and finger bones, so it's reused for them (as the bat's).

## Poses and animations
- Idle: hunched, wings flexing with the breath. Run: the wings beating twice a stride. Attack: two-claw rake
  (Dualwield_Melee_Attack_Slice), the wings flung up on the wind-up and driven down on the strike. Hit: the wings flare.
  Death: the wings fold and sag as he falls.

## Familiarity
- Anyone knows a gargoyle: a winged stone fiend with horns or ears, claws and fangs, crouched on a ledge. The bat
  wings and stone skin carry it even for players who never saw WoW's.

## Kept original
- Our own name (Blightwing), our own body: cracked stone plates painted on, a spaded tail from the concept art's idea
  rather than any model, no horns (the mane and ears carry the head), our own palette. No Blizzard mesh, texture or
  image used.
