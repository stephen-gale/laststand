# Chimaera: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Chimaera (via WebFetch: description, notable list, image names) and Category:Chimaeras (33 pages).
- Wiki image host (static.wikia.nocookie.net/wowpedia), 25 images downloaded and sheeted (not committed; Blizzard's):
  Fledgling_Chimaera, Chimaera_Matriarch, Chillwind_Chimaera, Chillwind_Ravager, Chimera (concept art), Brumeran,
  Norissis, Ronak, Prince_Lakma, The_Razza, Young_Chimaera, Ashenvale_Chimaera, Fledgling_Chillwind,
  Frostwing_Chimaera, Chimaerok, Chimaerok_Devourer, Arcane_Chimaerok, Mistwing_Rogue, Mistwing_Ravager,
  Mistwing_Cliffdweller, The_Evalcharr, Alash'anir, Displaced_Chimaera, Evasive_Chimaera_HS, Kaldorei_Chimaera (all .jpg).
- Could not open: wowhead / wowpedia pages directly (blocked); Rampaging_Chimaera and Lord_Lakmaeran images not found.
  Sheets: project files chimaera/census.png and chimaera/reference.jpg.

## Vanilla
Beasts. Stonetalon Mountains (Fledgling Chimaera, Chimaera Matriarch), Feralas (Rampaging Chimaera, The Razza,
Lord Lakmaeran and the Isle of Dread's chimaeroks), Winterspring (Chillwind Chimaera and Ravager, Brumeran, Ronak).
Hostile, always hovering. "Large, two-headed flying beasts"; each head breathes its own attack.

## Features that must survive at phone distance
1. Two heads side by side, long narrow pale goat-skull snouts, jaws open on rows of teeth, glowing eyes.
2. Long ridged horns swept back and up off each skull.
3. A big shaggy black (or blue) mane over the shoulders and up the necks.
4. Broad wings held wide: thick leading arm, membrane veined in cells like cracked plates, dark ragged trailing edge.
5. A lean lion's body: orange scaled hide on the back (Matriarch), cream fur chest, belly and legs.
6. Big pale paws with dark hooked talons, dangling as it hovers.
7. A long thin whip tail, dark and banded, a blade at the tip.

## Silhouette
Heads forward and a little down from a hump of mane; wings out wide and level, beating slowly; legs hanging; tail
trailing down behind. Never on the ground while alive.

## Colours
Stonetalon (core): black mane with a blue sheen; orange hide; cream fur; gold-orange wings, maroon ragged edge;
maroon tail; pale tan heads; ivory horns. Accent: gold eyes.

## Census (25 images)
| Image | Role |
|---|---|
| Fledgling_Chimaera | base (Classic, Stonetalon) |
| Chimaera_Matriarch | elite/big (Classic, Stonetalon) |
| Young_Chimaera | base |
| The_Razza | base, rare (Classic, Feralas) |
| Prince_Lakma | base, rare (green) |
| Chillwind_Chimaera | base (Classic, Winterspring, blue-white) |
| Chillwind_Ravager | base (Classic, Winterspring) |
| Brumeran, Ronak | base, named (Winterspring) |
| Norissis | base, violet |
| Fledgling_Chillwind | base |
| Ashenvale_Chimaera, Kaldorei_Chimaera, Alash'anir | base (later, mounts and armoured) |
| Frostwing_Chimaera, Mistwing_Rogue/Ravager/Cliffdweller, The_Evalcharr, Displaced_Chimaera | base (later expansions) |
| Chimaerok, Chimaerok_Devourer, Arcane_Chimaerok | related family: chimaerok (Feralas Isle of Dread; later) |
| Chimera (concept art), Evasive_Chimaera_HS (Hearthstone art) | art only |

Counts: base form 20, elite/matriarch 1 (+ Lord Lakmaeran by name), chimaerok 3. No casters, archers or brutes:
the family is one model in many skins.
**Core**: the base chimaera alone (Cliffwing Chimaera). **Extras**: Chimaera (matriarch), Chimaerok (own rows).
Colour variants: Feralas green (variant-a), Chillwind blue-white (variant-b).

## Base
| Base | body plan | proportions | rig | anims | parts | props | little new geo | total |
|---|---|---|---|---|---|---|---|---|
| KayKit (no beasts) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 7 |
| Quaternius wolf + dragon wings | 2 | 2 | 2 | 2 | 1 | 1 | 2 | 12 |
| Own rig on the dragon kit (as vulture, drakes) | 5 | 5 | 5 | 4 | 4 | 1 | 2 | 26 |
KayKit has no quadrupeds; Quaternius has no two-headed or winged quadruped (its dragons are legless chibis), and a
wolf body plus grafted wings and a second neck means a new rig anyway. So: new geometry on a rig of its own with the
dragon kit's helpers (scripts/blender/chimaera.py), clips Idle (hover), Fly, Bite, Hit, Death.

## Poses
Slow deep wing beats while hovering; heads looking about each its own way; rear back and lunge with both heads.

## Familiarity and originality
Reads to anyone as a two-headed winged chimera. Original: our own heads, mane clumps, wing cells and tail blade, our
own name (Cliffwing Chimaera); nothing copied from Blizzard's models or textures.
