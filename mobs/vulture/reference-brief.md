# Carrion birds (vulture, roc): reference brief

Built 2026-12-14 for the desert (Steve: "Add wow style scorpions and vultures to the desert", a thread each).

## Sources opened
- warcraft.wiki.gg: `Carrion_bird` (pet family page: no mob list), `Category:Vultures` (133 pages, 54 images: the
  census below), via WebFetch. classic-wow-archive.fandom.com `Carrion_bird` (zones, featherless heads, broad
  slow-flapping wings, Swoop knockdown).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), 32 of 33 tried resolved (Parched_Buzzard.jpg
  404). Sheeted (census.jpg, project files vulture/) and looked at; not committed (Blizzard's).
- Not opened: wowhead (blocked), model viewers.

## Vanilla
Beasts (carrion bird family). Westfall (Fleshripper), Barrens (Barrens Vulture), Badlands (Buzzard, Black Slayer),
Thousand Needles (Salt Flats Vulture/Scavenger), Mulgore, Arathi, Desolace, Blasted Lands, Tanaris (Roc, Fire Roc,
Searing Roc). Swoop knockdown; Demoralizing Screech as a pet.

## Must survive at phone distance
1. Always on the wing: huge wings held high in a V (never seen standing).
2. Fingered primaries spread at the wingtip; layered rows of big feathers.
3. Bald red/orange head on a bare neck, a scowling brow, amber eye.
4. Big pale ruff (cream; lilac on some) round the neck's root.
5. Heavy hooked beak, horn-yellow, the hook dark; screeching open.
6. Long dangling banded legs (red-orange, violet on brown skins), big dark talons.
7. Dark compact body, short fanned tail.

## Silhouette
Head small but jutting forward on an S-neck; shoulders broad where the wings join; the body semi-upright in the hover;
legs half the body's height again, trailing back in flight; wings spanning about 2.5x the bird's height.

## Colours
Core (black buzzard): blue-black feathers with slate highlights, cream ruff, red head, orange-red legs, horn beak.
Roc: crimson wings with black tips, pale gold ruff, violet-red head, violet legs. Brown (fleshripper): tawny wings
paling to the edges, white ruff, violet legs. Grey (variant b): ash wings, lilac ruff, orange head.

## Census (32 images)
| Image | Role |
|---|---|
| Barrens Vulture, Black Slayer, Bonepicker (Blasted Lands), Carrion Vulture, Elder Mesa Buzzard, Giant Buzzard, Greater Fleshripper, Spiteflayer, Starving Buzzard, Swoop, Taloned Swoop, Young Mesa Buzzard, Wayward Buzzard, Zaricotl, Sky Shadow | base form, black skin (15) |
| Carrion Bird (mob), Fleshripper, Young Fleshripper, Mesa Buzzard, Mountain Buzzard, Salt Flats Scavenger, Salt Flats Vulture, Carrion Horror, Diseased Vulture | base form, brown skin (9) |
| Roc, Fire Roc, Searing Roc, Greater Roc, Bonestripper Buzzard, Bonestripper Vulture | roc: same form, red/orange skin, bigger (6) |
| Vultros | base form, blue-grey (named) |
| Warcraft 3 concept art Carrion bird | concept |

No casters, archers or armoured forms: the family is one form in several skins. Core forms: the vulture (24 of 32,
the commonplace look) and the roc (6, the Tanaris signature, the desert being Tanaris-like), built as a tint drawn
1.5x. Colour variants: brown and grey written as palettes (variant-a, variant-b), unwired.

## Base
| Base | Body plan | Proportions | Rig | Anims | Parts | Props | New geometry | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit (none) | - | - | - | - | - | - | - | n/a |
| Quaternius Birb (Ultimate Monsters) | 2 | 1 | 2 | 2 | 1 | 1 | 2 | 11 |
| Harpy rebuild (KayKit Rogue) | 1 | 1 | 2 | 1 | 2 | 2 | 1 | 10 |
| New rig with the dragon kit's helpers | 5 | 5 | 4 | 3 | 4 | 3 | 1 | 25 |
KayKit has no bird; the Birb is a round chibi with stub wings and no neck; a humanoid rig can't fold into a bird.
So: new geometry on a rig of its own (scripts/blender/vulture.py), as the dragons were.

## Poses and animation
Hover (two slow beats a loop, bobbing), fly (leaning in), rake (rear up, swoop, talons forward, beak open), flinch,
death (drop and sprawl, wings open on the ground).

## Familiarity
Anyone knows a vulture: bald red head, ruff, hooked beak, black wings, circling the desert.

## Kept original
Our own proportions, feather layout, palettes and names (Sandscour Vulture, Sunscorch Roc); no Blizzard mesh or
texture used.
