# Plainstrider (tallstrider) — reference brief

In game: **Tallgrass Strider** (type `strider`), the wild plains, neutral (yellow name), flocks of two to five.
Quests: Strider Beaks (collect 8), Thin the Flock (slay 10).

## Sources opened
- warcraft.wiki.gg/wiki/Tallstrider and Category:Tallstriders (via WebFetch: the family's text and its 63 pages' names).
- warcraft.wiki.gg/wiki/Adult_Plainstrider (neutral to both factions, Mulgore, level 5-6).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/…), 29 files, sheeted in project files
  `strider/census.png`. Not committed (Blizzard's). wowhead and wowpedia.fandom.com pages were not opened (blocked).

## Vanilla
Mulgore, the Barrens, Darkshore (foreststriders), Stonetalon, Desolace, Feralas, Swamp of Sorrows (rares). Beasts,
neutral; hunters tame them. About six feet tall.

## Must survive at phone distance
1. A big round egg of a body, high off the ground, on long thin legs.
2. A long thick bare neck stood up from the chest.
3. The cassowary head: a tall rounded casque (helmet) over the crown, pale blue on the common skins.
4. A deep, heavy, hooked beak, darker than the casque.
5. The neck's colours: red at the throat fading to blue lower down (the Barrens and Mulgore adults).
6. A dark spiky mane down the back of the neck and a fringe of quills at the back of the head.
7. Shins banded light and dark; big three-toed feet with pale claws.
8. Stub wings and a short dark tail tuft; a shaggy dark fringe round the body's lower edge.

## Silhouette
Head: casque taller than the beak is deep, beak about half the head's length, hooked tip. Neck: about as long as the
legs, gentle S, thick. Body: egg, chest high and round, rump lower into the tuft. Legs: hip under mid-body, the backward
joint (ankle) about a quarter of the way up, long tarsus. No arms; wings tiny.

## Colours (core: the adults of Mulgore and the Barrens)
Main slate grey-green (body); supporting near-black (feathers), grey-green banded legs, slate-blue beak; accent red and
blue neck, pale blue casque, orange eye, ivory claws.

## Census (29 images)
| Image | Role |
|---|---|
| Plainstrider, Adult_Plainstrider, Elder_Plainstrider, Greater_Plainstrider, Ornery_Plainstrider, Wayward_Plainstrider, Towering_Plainstrider, Tainted_Plainstrider, Fleeting_Plainstrider, Deviate_Plainstrider | base form (skins: grey, blue, white-spotted, red) |
| Foreststrider, Foreststrider_Fledgling, Giant_Foreststrider, Timberstrider, Greater_Timberstrider, Fleetfoot, Glenrunner, Goodie | base form (brown forest skins) |
| Mazzranache, Mulgore_Hatchling | base form (rose pink) |
| Strider_Clutchmother, Swampstrider, Seawing, Dustflight_the_Cowardly, Violet | base form (teal, green, violet skins; rares) |
| Darkmoon_Strider_HS, Lost_Tallstrider_HS, Savage_tallstrider_concept | card art / concept (pose ideas only) |
| Plainstriderskull | a prop |

Counts: 26 in-game pictures, every one the same model. **Core: the plain strider** (one form). No casters, brutes or
elites; the rares and the "greater" ones are skins or sizes. Colour variants: white with dark spots (fleeting,
`strider-variant-a`), rose pink with a black casque (Mazzranache, `strider-variant-b`); unwired.

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| Quaternius Velociraptor (Animated Dinosaurs) | 4, 3, 5, 4, 2, 1, 2 | 21 |
| Quaternius Alpaking (Ultimate Monsters: the old woolhorn) | 2, 2, 3, 3, 1, 1, 2 | 14 |
| KayKit (any) | 1, 1, 1, 1, 1, 1, 1 | 7 |

KayKit has no two-legged animal. The velociraptor is the only two-legged rig with a neck, tail and IK legs; its clips
(Idle, Walk, Run, Jump, Bite, Death) carry. The bones are moved (neck up and long, arms as wings, ankles raised); the
mesh is new (metaballs), since the raptor's body is the wrong shape everywhere.

## Poses and animation
Idle (bob, the pack's), Run, Peck (new: rears back, stabs down; impact frame 14 of 24), Hit (new: flinch), Death (the
pack's fall). The legs' IK keeps the feet planted.

## Familiarity
Anyone reads it as a big flightless bird (ostrich, cassowary); WoW players know the plainstrider by the casque, the
red-blue neck and the banded legs.

## Kept original
Own geometry and painting, no Blizzard mesh or texture; an original name (Tallgrass Strider); the body's feather
plates painted as big soft cells; proportions pushed (longer neck, bigger head) for the game's high camera.
