# Ooze: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Ooze and Category:Oozes (via WebFetch: the list of named oozes and the page's image files).
- Wiki image host (static.wikia.nocookie.net/wowpedia), 35 images, sheeted in `census.png` (project files ooze/census.png).
  Not committed (Blizzard's). wowhead / model viewers not reachable from here.

## Where, what
Classic oozes: Dustwallow (Acidic Swamp Ooze, Corrosive Swamp Ooze), Felwood (Cursed, Tainted, Jadefire-side oozes),
Un'Goro (Primal, Glutinous, Muculent, Gargantuan oozes), Blackrock / Burning Steppes (Black Ooze, Black Slime),
Gnomeregan (Irradiated Slime), Wailing Caverns (Evolving / Devouring Ectoplasm), Maraudon (Noxious Slime),
Plaguelands (Plague Slime, Rotting Sludge), AQ40 (Viscidus and his globs). Creature type: elemental (some aberrations).

## Census (one line per image)
| Image | Form | Colour |
|---|---|---|
| Ooze | skull mound | green |
| Acidic_Swamp_Ooze, Corrosive_Swamp_Ooze | skull mound | green / violet |
| Black_Ooze, Black_Slime, Plague_Slime, Forest_Ooze, Devouring_Ectoplasm | skull mound | black, silver bands |
| Cloned_Ooze, Crimson_Ooze, Primal_Ooze (jpg, png) | skull mound | red |
| Creeping_Ooze, Cursed_Ooze, Emerald_Ooze, Irradiated_Slime, Jade_Ooze, Noxious_Slime, Rotting_Sludge, Tainted_Ooze, Muculent_Ooze, Viscidus | skull mound | green (Viscidus a boss) |
| Evolving_Ectoplasm, Gargantuan_Ooze | skull mound | blue / black, big |
| Glutinous_Ooze, Green_Sludge, Fel_Ooze, Cobalt_Globule, Silty_Oozeling | globule (dome, no skull) | green / blue / grey |
| Bog_Beast, Bloodvenom_Slimeslave_2, Irradiated_Horror, Primordial_Behemoth, Toxic_Sludge, Creeping_Sludge | other families (bog beast, slime humanoid, mech) | - |

Counts: skull mound 26, globule 5, other families 6. Colours of the mound: green 13, black/silver 7, red 4, violet/blue 2.
**Core**: the skull mound, in green (Bog Ooze) and black (Tar Ooze), the two commonest colours, wired as two types.
**Extra rows**: Ooze (globule), Ooze (gargantuan). No casters or archers: oozes have no roles. Red and violet are palettes
(variant-a, variant-b), unwired.

## Must survive at phone distance
1. A slumped mound leaning forward, peaked at the front like a slug's head.
2. A wide puddle with a wavy, lobed rim and terraced ripples, trailing out behind.
3. A big fanged skull half-sunk at the front of the crown, goo over its top.
4. Bone spines: two rising from the crown, vertebrae down the back.
5. Eaten gear stuck in it: a sword hilt, arrows (a spear in some).
6. Glossy wet surface with bright highlight bands; glassy bubbles on the body and puddle.
7. Saturated lime green (or black with silver bands).

## Silhouette, colours
Head: the skull, scowling, the jaw open. No limbs. Posture: rears back and slams forward. Main lime (86,186,34), dark
(22,78,14), light (168,236,70), shine (236,255,168); bone yellowed ivory stained by the goo. Tar: near-black with
silver-white bands.

## Base shortlist (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Score | Notes |
|---|---|---|
| KayKit (any) | 1,1,1,1,1,2,1 | no blob; humanoid rig only |
| Quaternius Green Blob (Ultimate Monsters) | 3,1,3,2,1,1,2 | a round chibi jelly with a face that hops; nothing of the mound, skull or puddle |
| New mesh on a rig of its own (elemkit) | 5,5,4,3,4,3,2 | chosen: no limbs to share clips with anyway |

## Poses
Idle wobble and sway; Walk surges (front lip reaches, the body stretches and squashes); Slam rears up then slams down
and forward (impact at 0.56 s); Hit jiggles back; Death shudders and slumps into its puddle, skull rolling forward.

## Familiarity, originality
Reads as "slime monster with a skull in it" to anyone. Our own: new mesh and paint, our own skull, gear and names
(Bog Ooze, Tar Ooze), no Blizzard assets.
