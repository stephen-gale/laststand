# Ghoul and zombie: reference brief (2026-12-14)

The `Zombie / ghoul` family on Steve's list (rank 10). Two core forms, both melee (Steve: two melee is fine where that
is what feels like Classic): the **Gravegnaw Ghoul** (`ghoul`, scripts/blender/ghoul.py) and the **Mouldering Dead**
(`zombie`, scripts/blender/zombie.py, replacing the Quaternius zombie).

## Sources opened
- warcraft.wiki.gg/wiki/Ghoul (page text via WebFetch: appearance, notable ghouls, image file names),
  warcraft.wiki.gg/wiki/Category:Ghouls and Category:Zombies (every named page).
- Search results for Rotting Dead, Mindless Zombie (warcraft.wiki.gg, wowclassicdb, Wowhead).
- 51 images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted and looked at (census sheets in
  project files `ghoul/census-ghouls.png`, `ghoul/census-zombies.png`). Not committed (Blizzard's). Wowhead's model
  viewer and wowpedia.fandom.com pages could not be opened (network).

## Classic places, factions, type
Undead, the Scourge. Ghouls: Duskwood (Rotted One, Plague Spreader, Flesh Eater), Western and Eastern Plaguelands
(Rotting, Plague, Diseased, Cannibal, Gibbering, Ghoul Ravener), Stratholme, Scholomance, Naxxramas. Zombies: Tirisfal
(Rotting Dead, Mindless Zombie, Ravaged Corpse, the Agamands), Duskwood, Plaguelands, Zul'Farrak's troll zombies.

## What must survive at phone distance
Ghoul: (1) deep hunch, head thrust forward; (2) very long, gangly arms; (3) big blood-dark hands with long hooked
claws; (4) a big bald skull with a huge underbite, fangs standing up out of the lower jaw; (5) small pale eyes under a
heavy brow, flat nose; (6) lank black hair from the back of the skull; (7) grey-green dead skin, ribs, a red belly
wound; (8) bandage-wrapped legs, buckled straps, loincloth.
Zombie: (1) a lanky human, slumped forward; (2) pale teal skin; (3) gaping mouth; (4) glowing white eyes; (5) lank black
hair; (6) bare bone on a forearm; (7) arrows stuck in the back and shoulder (Rotting Dead, Ravaged Corpse); (8) a
purple-red sash, torn dark trousers, bare feet.

## Silhouette
Ghoul: the head low and forward of the shoulders, arms hanging to the knees, claws fanned; knees bent. Zombie: upright
but sagging, arms reaching, a shambling walk, the arrows sticking up off the back.

## Colours
Ghoul: main grey-green skin; supporting crimson-black hands, near-black hair, dark leather; accent off-white bandages,
raw red wounds, pale glowing eyes. Zombie: main teal skin; supporting charcoal and navy cloth, black hair; accent violet
sash, glowing eyes, bone, red flesh.

## Variants (census)
| Image | Role |
|---|---|
| Ghoul, Rotting Ghoul, Plague Ghoul, Plagued Ghoul, Ghoul Ravener, Cannibal Ghoul, Gibbering Ghoul, Mindless Ghoul, Hungering Ghoul, Raging Ghoul, Frenzied Ghoul, Devouring Ghoul, Flesheating Ghoul, Flesh Eater, Rotted One, Bone Chewer, Decomposing Ghoul, Infectious Ghoul | base ghoul (palettes: grey, green, red, blue) |
| Diseased Ghoul, Fetid Ghoul, Plague Spreader | plague ghoul (glowing green): colour variant, or a plague-spewer role (extra) |
| Searing Ghoul, Leprithus | red/flayed palette |
| Ghoul Berserker, Spiked Ghoul | brute: spiked plates, bigger (extra) |
| Gregor Agamand, Horgus the Ravager, Eliza, Stephen Browman | named ghouls (base form) |
| Ghoul (WC3), Ghoul concept art 2007 | concept: underbite, claws, hunch confirmed |
| Rotting Dead, Mindless Zombie, Ravaged Corpse, Risen Zombie, Rotting Cadaver, Mangled Cadaver, Ravaged Cadaver, Wretched Zombie, Plagued Zombie, Rotting Shambler, Shambling Corpse, Gangrenus, Thurman Agamand, Rotting Horror | base zombie (arrows, sash, torn trousers) |
| Fetid Zombie | plague-green zombie: colour variant |
| Zul'Farrak Zombie, Sandfury Zombie, Shambling Horror | troll zombie (extra) |
| Decaying Horror | abomination-like horror: the Abomination row |

No caster in either family (the Scourge's casters are the Cult of the Damned and skeletal mages, rows of their own).

## Base choice (1-5: body plan, proportions, rig, clips, swappable parts, props, little new geometry)
- KayKit Barbarian: 5, 4, 5, 5, 5, 3, 4 = 31. Bare arms, strap, belt and bracers; the gnoll and troll kits already
  reshape him. **Chosen for both.**
- KayKit Knight: 5, 3, 5, 5, 3, 2, 3 = 26: plate everywhere; only his bare head is used (the zombie's face).
- KayKit Skeleton Minion: 4, 2, 5, 5, 2, 2, 2 = 22: a skeleton's body; its clips (the shamble, rising off the floor) are
  imported into the zombie build (same rig).
Quaternius Zombie (the old model): flat and off-style, kept out.

## Poses and clips
Ghoul: Idle, Running_A (a loping run), Dualwield_Melee_Attack_Slice (a two-claw rake), Hit_A, Death_A. Zombie: Idle,
Walking_D_Skeletons (the shamble), 2H_Melee_Attack_Chop with empty hands (both fists overhead), Hit_A, Death_A. Both lie
in the crypt and rise by their death clip run backwards (the Skeletons' floor pose pulls a whole body's arms off).

## Familiarity and originality
Anyone knows a zombie and a ghoul. Our own: names (Gravegnaw Ghoul, Mouldering Dead), proportions, palette, parts and
textures; no Blizzard mesh, texture or exact design.
