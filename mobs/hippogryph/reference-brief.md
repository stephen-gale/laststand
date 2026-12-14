# Hippogryph: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Hippogryphs (via WebFetch: anatomy text, the image file names, the named hippogryphs).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), 27 resolved; sheet in project files
  `hippogryph/census.jpg`. Not committed (Blizzard's). Wowhead and wowpedia.fandom.com pages not opened (blocked).

## Census (one line per image)
| Image | Role |
|---|---|
| Frayfeather_Hippogryph.jpg | base (Feralas; pale grey-green, silver wings) |
| Frayfeather_Stagwing.jpg | base (Feralas; blue body, green wings) |
| Frayfeather_Skystormer.jpg | base (Feralas; grey-violet, silver wings) |
| Frayfeather_Patriarch.jpg | base, bigger (Feralas; blue-green) |
| Thunderhead_Hippogryph.jpg | base (Azshara; dark teal, flame-orange breast) |
| Thunderhead_Stagwing.jpg | base (Azshara; white with brown wings) |
| Thunderhead_Skystormer.jpg | base (Azshara; teal and orange) |
| Thunderhead_Patriarch.jpg | base, bigger (Azshara; teal and orange) |
| Sharptalon.jpg | named elite (Ashenvale; electric blue) |
| Skystormer.jpg | named (blue-green) |
| Antilos.jpg | named (white-lilac) |
| Antilus_the_Soarer.jpg | named (white, icy blue) |
| Daggerbeak.jpg | named (magenta) |
| Empyrean.jpg | named (blue-black, red crest) |
| Steelfeather.jpg | named (white, brown wings) |
| Stormfeather.jpg | named (violet) |
| Grimfeather.jpg | named (teal-black, orange) |
| Jai'alator.jpg | named, armoured mount (violet) |
| Teldrassil_Hippogryph.jpg | armoured mount (later) |
| Cen_War_Hippo.jpg | armoured mount (later) |
| Corrupted_Hippogryph.jpg | corrupted (green, later) |
| Snowstorm.jpg | not a hippogryph (a white bear mount): dropped |
| Hippogryph_Hatchling.jpg | pet (cartoon) |
| Hippogryph_HS.jpg, Frantic_Hippogryph.jpg | Hearthstone art (pose ideas only) |
| Flight_master_hippogryph.jpg | tabard emblem |

Counts: every mob in the old world is the one hippogryph form (21 of 21 creature images), in many skins; patriarchs
and named ones are the same model scaled. No casters, archers or brutes. **Core: the hippogryph (one form).** The
armoured war mounts are later expansions and not mobs; no extra rows needed (patriarch = scale only).

## Vanilla zones and type
Beasts (Hippogryph family). Ashenvale (Sharptalon), Feralas (Frayfeather), Azshara (Thunderhead); the night elves' flight
masters' mounts. In Questfall: Moonwood (the Ashenvale-like night forest).

## Must survive at phone distance
1. a big raptor's head with a deep, hooked beak (pale horn, dark at the hook);
2. small branching antlers off the crown, and a crest of long feathers swept back;
3. a thick shaggy neck and breast of feathers, spilling back over the shoulders onto the hide;
4. big wings held high over the back in a V, primaries spread;
5. bird forelegs: feathered "trousers", scaly shanks, four big black talons;
6. stag hind legs: haunch, hock, slim cannon, small dark hooves;
7. long trailing tail feathers;
8. jewel colours: blue/teal plumage, green wings (Frayfeather) or dark teal with orange (Thunderhead).

## Silhouette
Head big and forward on an S-neck; shoulders high, humped with plumage; front half bird, back half deer; wings up and
back; legs medium (lowered from the first try: stilt legs read wrong); tail feathers out behind.

## Colours
Main sapphire blue plumage; supporting green-teal wings and a teal head; accents ivory antlers, horn beak, amber eyes, tan
hide with dark legs.

## Variants
- Colour: variant-a Thunderhead (dark teal, orange breast and linings), variant-b stagwing (white, brown wings). Textures on
  the models branch, unwired.
- Role: none in the census.

## Poses
Idle with wings half raised; trot with wing beats; a stabbing peck (Bite at 55%); flinch; collapse with wings spread.

## Familiarity
A hippogryph/griffin hybrid reads at once to anyone (eagle front, deer back, antlers say "not a gryphon").

## Originality
Our own geometry and palette; name "Duskplume Hippogryph" (not Frayfeather/Thunderhead); proportions and feather layout
our own.

## Base choice (scores 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Dragon kit winged-quadruped rig + new geometry (dragonkit.py): 5,4,5,4,3,2,2 = 25. Chosen: four legs plus wings
  with five clips already keyed, the same pipeline as the vulture's feathers.
- Quaternius Stag.gltf + new head/wings/forelegs: 3,4,3,4,2,2,2 = 20. Stag hindquarters only; the wings would need new bones
  keyed into all 13 clips, and the head, neck and forelegs replaced anyway.
- Vulture rig: 2,2,3,2,3,2,3 = 17. Two legs only.
No KayKit base (no beasts).

## Build notes
- scripts/blender/hippogryph.py, ~15k tris (feathers are many thick blades; optimise later), one 512 px texture (160
  colours), one material + glow eyes. 39 bones; clips Idle, Run, Bite, Hit, Death.
