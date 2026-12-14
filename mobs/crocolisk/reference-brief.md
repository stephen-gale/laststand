# Crocolisk: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Crocolisk (via WebFetch: text, the notable list, image file names). Wowhead and the model
  viewers were not reachable from here.
- 37 images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted in project files
  `crocolisk/census.png`; not committed (Blizzard's).

## Classic zones, creature type
Beasts. Wetlands (Young / Wetlands / Giant Wetlands Crocolisk), Loch Modan (Loch Crocolisk), Stranglethorn (Snapjaw,
Elder Saltwater, River), Durotar and the Barrens' rivers (Dreadmaw, Corrupted Dreadmaw), Swamp of Sorrows (Sawtooth,
Young Sawtooth, Sawtooth Snapper, Swamp), Dustwallow (Drywallow, Mottled Drywallow, Deadmire), Zul'Gurub (Zulian).

## Must survive at phone distance
1. Long, low body sprawled on **six** short thick legs (the wiki: "six-legged, semiaquatic reptiles").
2. A broad teal/green **ribbed stripe** down the back, flanked by two rows of pale bony spikes.
3. Long flat head, the snout widening at the tip, the mouth line full of teeth, fangs jutting past the lip.
4. Whisker-like **barbels** trailing from the jaw.
5. Eyes on knobs under heavy brows, glowing yellow-green.
6. A long tail ringed dark and light, its spikes closing into one crest.
7. Golden, scaled flanks; steel-blue head and legs; pale belly; white claws.

## Colours
Main teal-green (back) and gold (flanks); support steel blue (head, legs), dark teal; accent cream spikes, white claws
and teeth, red mouth, yellow-green eyes.

## Census (37 images)
| Image | Role |
|---|---|
| Snapjaw, Wetlands, Young Wetlands, Giant Wetlands, Loch, Dreadmaw, Corrupted Dreadmaw, Saltwater, Sawtooth, Sawtooth Snapper, Young Sawtooth, Drywallow, Mottled Drywallow, Darkwater, River, Zulian, Swamp, Deadmire, Ripscale, Vern, Bushwhacker, Frenzied, Mangal, Chops, Crocolisk (art) | base form (25), skins only |
| Lockmaw, Gorebite, Goretooth, Gosh-Haldir, Craw the Ravager, Mahamba, Horrorjaw, Manglemaw | later hulking form (8): extra |
| Giant Wetlands, Elder Saltwater, Mahamba, Deadmire | big / rare scale: extra (giant) |
| Sewer Beast, Snort the Heckler, Captured Crocolisk | not crocolisks / no crocolisk shown |

No casters, archers or armoured roles: beasts. **Core: one form** (the six-legged base, 25 of 34 crocolisk images).
Extras: giant, hulking.

## Colour variants
Wetlands green-gold-blue (built, in game), saltwater blue (variant a), drywallow bone (variant b): `crocolisk-variant-a/b`.

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- dragonkit's own rig (drake.py): 3, 3, 5 (editable, six legs easy), 4, 4, 1, 3 = 23. **Chosen.**
- Quaternius Stegosaurus.blend: 2 (four upright legs), 2, 2, 3, 2, 1, 2 = 14.
- Quaternius wolf rig (bear.py method): 2, 1, 2 (no middle legs, short tail), 3, 2, 1, 2 = 13.
KayKit has no quadruped; no pack has a crocodile or a six-legged reptile.

## Poses
Idle (breathing, a slow gape lifting the head), Run (tripod gait, spine snaking), Bite (head rears, jaws gape, lunge
and snap with a shake), Hit (flinch), Death (legs splay flat, slumps onto its side, jaws agape).

## Familiarity and originality
Reads as a crocodile to anyone; the six legs, barbels and ribbed stripe say crocolisk to WoW players. Original
geometry and paint; name "Mirejaw Crocolisk" is ours.
