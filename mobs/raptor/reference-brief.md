# Raptor: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/raptor (via WebFetch: appearance text, named raptors, image file names) and
  warcraft.wiki.gg/wiki/Category:Raptors (the list of raptor pages).
- 57 images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/…), sheeted and looked at:
  census sheet in the project files (`raptor/census.png`). Not committed (Blizzard's).
- Search result text (Wowpedia, wowclassicdb, Warcraft Tavern's raptor pet colours). Wowhead and wowpedia.fandom.com
  pages themselves are blocked here.

## Classic zones, faction, type
Beast (raptor family, hunter-tameable). The Barrens (Sunscale), Wetlands (Bloodfen, Mottled), Arathi Highlands
(Highland), Stranglethorn (Lashtail, Stranglethorn Raptor, Jungle Stalker), Dustwallow (Dart,
Nychus), Durotar (Bloodtalon, Swiftclaw, Screamslash), Un'Goro (Ravasaurs), Wailing Caverns (Deviate). Hostile beasts.

## Features that must read at phone distance
1. Upright, bird-like stance: chest high, the long tail held out straight behind.
2. A big boxy head, deep jaw, often gaping: a row of teeth.
3. One thick curved ivory horn on the nose (the signature), a heavy brow over the eye.
4. Glowing teal eyes.
5. Teal leaf-shaped feathers at the elbows and up the backs of the shins.
6. Cream cloth wraps round the wrists and ankles.
7. A cord of turquoise and bone beads round the neck.
8. Big dark sickle claws on the feet; long grasping forearms with claws.
9. Bold stripes over the back, flanks, tail and thighs on a bright body colour; a paler belly and throat.

## Silhouette
Head: large (bigger than a museum velociraptor's), squared at the back, a long but deep snout, horn on top.
Shoulders/neck: thick neck rising steeply from the chest. Limbs: thick thighs, slim shins and feet; forearms held in
front. Tail: long, straight, tapering. Posture: tipped up about 30° from horizontal.

## Colours
Main: one saturated body colour per skin (magenta-violet, red, orange, green, blue, slate). Supporting: a darker shade
down the back and the stripes in a contrasting cool or warm colour. Accent: teal feathers, eyes and beads; ivory horn
and teeth; cream wraps; dark plum claws.

## Variant census (57 pictures)
| Name | Role |
| --- | --- |
| Sunscale Raptor, Lashtail, Screecher, Scytheclaw | base (magenta-violet) |
| Bloodfen Raptor, Lashtail, Screecher, Razormaw | base (red) |
| Bloodtalon Raptor, Scythemaw, Taillasher | base (red, dark stripes) |
| Mottled Raptor, Screecher, Scytheclaw, Razormaw | base (purple / blue / green) |
| Highland Raptor, Lashtail, Scytheclaw, Thrasher, Strider, Razormaw, Fleshstalker | base (orange, teal stripes) |
| Lashtail Raptor, Stranglethorn Raptor, Jungle Stalker, Razzashi Raptor | base (green / purple / red) |
| Deviate Stalker, Creeper, Ravager, Guardian, Slayer | base (Wailing Caverns skins) |
| Ravasaur, Ravasaur Hunter, Ravasaur Runner | base (Un'Goro skins) |
| Avis, Dart, Fez, Gor'krosh, Ishamuhale, Nychus, Saurix, Screamslash, Swiftclaw, Tethis, Elder Razormaw | named base (rare spawns, re-skins) |
| Razormaw Matriarch, Ravasaur Matriarch, Takk the Leaper, Skullripper, King Reaperclaw, Goreclaw the Ravenous | elite / matriarch |
| Ohgan, Riding Raptor, Swift Blue/Olive/Orange Raptor, Raptor (Hearthstone) | not mobs (pet, mounts, art) |

Counts: about 45 base form, 6 elite/matriarch, the rest not mobs. Classic raptors are one model in many skins: no
caster or archer exists. **Core: the pack hunter** (one form). **Extra: the matriarch** (bigger, darker). Skins are
palettes (TINTS), not new forms.

## Poses and animation
Idle with the jaw panting, a fast run with the tail level, a rearing then lunging bite with the jaw snapping, a flinch
with the jaw gaping, a death roll onto the side.

## Familiarity to non-WoW players
Very high: "colourful raptor" reads at once; the horn and the beads/feathers make it a fantasy-tribal raptor.

## What's ours
Our own build on a CC0 rig: our proportions, our horn and spike layout, our bead and feather placement, our stripe
pattern and palettes; no Blizzard mesh, texture or icon. Names are ours (Dune Raptor, Velociraptor).

## Base choice (1-5: body plan, proportions, rig, animations, parts, props, little new geometry)
| Base | Scores | Total |
| --- | --- | --- |
| Quaternius Velociraptor (Animated Dinosaurs) | 5, 3, 4, 4, 2, 1, 3 | 22 |
| Ultimate Monsters "Dino" (the old Dune Raptor) | 3, 2, 3, 3, 1, 1, 2 | 15 |
| KayKit Adventurers (any) | 1, 1, 2, 1, 3, 2, 1 | 11 |
KayKit has no dinosaur or biped-beast rig, so Quaternius wins (the skill's rule for dinosaurs). File:
`dinosaurs/Blends/Velociraptor.blend`; clips Idle, Walk, Run, Jump, Attack, Death (no hit clip: one was added).
