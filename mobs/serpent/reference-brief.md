# Serpents and adders: reference brief (2026-12-14)

Steve's ask: "Deviate viper / adder / serpent". Built: **Bogscale Serpent** (type `serpent`) and **Bogscale Adder**
(type `snake`, the old Mire Snake's id kept), both in the swamp. Script: `scripts/blender/serpent.py <out> serpent|adder`.

## Sources opened
- warcraft.wiki.gg (through WebFetch): Serpent, Category:Snakes (191 pages), Deviate creatures. wowhead and
  warcraft.wiki.gg images are blocked in bash; every image came from the wiki's image host
  (static.wikia.nocookie.net/wowpedia/images/...). Images not committed (Blizzard's); file names below.

## Census (47 images, sheet: project files `serpent/census.png`)
| Image | Form | Role |
|---|---|---|
| Deviate_Viper, Deviate_Viper_HS (art), Deviate_Moccasin, Jungle_Serpent, Razzashi_Serpent, Razzashi_Adder, Razzashi_Cobra, Emperor_Cobra, Blinkeye_the_Rattler, Shimmerscale, Hakkari_Minion, Sandfury_Guardian, Serpent, Snake (hunter pet), Spitting_Cobra | rearing hooded serpent | melee (Spitting Cobra: ranged spit) |
| Adder, Albino_Snake, Black_Kingsnake, Brown_Snake, Crimson_Snake, Deviate_Python, Emerald_Boa, Golden_Boa, King_Snake, Marsh_Serpent, Moccasin, Pit_Viper, Rat_Snake, Rattlesnake, Rock_Viper, Sidewinder, Swamp_Snake, Swamp_Serpent, Tree_Python, Anklor | ground snake | melee (many are critters) |
| Ancient_Python, Elder_Python, Moss_Serpent, Marsh_Anaconda, Death_Adder | thick python / anaconda (later expansions) | brute |
| Giant_Anaconda_HS, Hissy, Skarik_HS, Venomous_Cobra, Water_Moccasin_HS, Snake_Trap_TCG | card art | (pose ideas only) |
| Deviate_Coiler | winged serpent | (the wind serpent thread's) |

Counts: hooded serpent 15, ground snake 20, python 5. **Core:** the hooded serpent (the signature Classic look:
Wailing Caverns' deviates, Zul'Gurub's Razzashi) and the ground snake (the most images, and Steve's "adder").
**Extras** (mobs.csv rows, to do): spitting cobra (ranged), python (big constrictor brute).

## Features that must read at phone distance
Hooded serpent: an S-shaped rearing body from a tail curled on the ground; a huge oval hood as wide as half its height;
pale ribbed belly plates down the hood's front; a dark back; a frill of flame-coloured fin all round the hood's edge
with dark spines through it; a small lizard-like head on top with a crest of spikes, jaws open, fangs, a forked tongue;
spiky fins down the tail. Ground snake: long and thick, S-curves, the front raised, a broad triangular head with heavy
brows and slit eyes, bold rings (king snake: red, cream, black), a pale ribbed belly.

## Colours
Serpent: ivory-gold ribs, dark teal back, teal-green head, orange-to-red frill, near-black spines, amber eyes.
Variants (textures on models): a = Deviate lilac/violet with a blue frill; b = Razzashi blue-black with a cyan frill.
Adder: brick red with cream rings edged black, cream belly, gold eyes. Variants: a = emerald boa green; b = the Deviate
python's pale white.

## Base
No KayKit snake. Quaternius Easy Enemy `Snake.glb` (models branch easy_enemy/glb) scored low: a chibi with four body
bones, an IK pole target, a tongue chain, no death clip, a head too big to reshape (body plan 3, proportions 1, rig 2,
clips 2, parts 1, props 1, new geometry 1). A KayKit humanoid rig fails body plan outright. So a rig of our own (the
vulture's and crocolisk's route): a bone chain along the body from the base where it leaves the ground (9 bones up to
the skull, 5 or 6 back down the tail, the tail hung off the root), head, jaw. Clips keyed here: Idle, Slither, Strike,
Hit, Death.

## Original
Own names (Bogscale), own palettes, hood and frill proportions our own, no Blizzard textures or meshes.
