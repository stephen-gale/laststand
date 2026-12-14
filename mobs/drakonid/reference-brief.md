# Drakonid (Drakonid Broodguard): reference brief
Vanilla: dragonkin humanoids, Nefarian's soldiers: Blackrock Spire, Blackwing Lair (red, black/Death Talon, blue,
green, bronze and chromatic drakonid; Death Talon Overseer; Broodlord Lashlayer). In game: Drakonid Broodguard,
the dragon peaks, in pairs and threes with the drakes further in (Broodguard Sigils; also Dragon Scales).

## Must survive at phone distance
1. Hulking, hunched brute with a pot belly of banded pale plates.
2. A small dragon head for the body: short snout, toothy jaw, glowing eyes, and a crest of horns fanned back.
3. Huge round gold pauldrons banded in purple/maroon, each with a spike.
4. A loincloth (red/purple) front and back.
5. A thick tail to the ground; clawed three-toed feet; claws on the hands.
6. A long glaive held in both hands (the old model twirls a polearm).
No wings (Classic drakonid have none; winged dragonkin are dragonspawn like Drakkisath).

## Base
| Base | Plan | Prop. | Rig | Anims | Parts | Props | Geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Barbarian (Adventurers, Barbarian.glb) | 5 | 4 | 5 | 5 | 4 | 3 | 3 | 29 |
| KayKit Knight | 5 | 3 | 5 | 5 | 4 | 3 | 3 | 28 |
| Quaternius Velociraptor (biped) | 2 | 2 | 1 | 2 | 1 | 1 | 2 | 11 |
The Barbarian: broadest chest and belly (the pot belly), the Knight's whole animation library, his 2H clips for a
glaive. Clips used: 2H_Melee_Idle, Running_A, 2H_Melee_Attack_Chop, Hit_A, Death_A (tail bones keyed into those and
Idle).

## Colours
Red: crimson scales (main), maroon (supporting), tan belly plates, gold pauldrons and bracers, purple loincloth
(accents), steel glaive on dark wood. Colour variants: black (Death Talon: charcoal, dull tan belly, red cloth), blue
(Azure: cobalt, pale belly, silver trim, orange cloth); green, bronze and chromatic exist too. Role variants: the
dragonspawn (centaur-like; its own row, to do) and its casters (scalebanes, spellbinders: new row "Dragonspawn
(caster)", to do); Classic drakonid themselves are all warriors.

## Familiarity and originality
Reads as "dragon-man warrior". Own head, crest, armour and glaive; the shared humanoid head is not used (a beast head).
## Sources opened
- warcraft.wiki.gg (read with WebFetch; blocked in bash): Dragon whelp, Drakonid, Dragonkin, Drake, Dragonspawn,
  Red dragonflight pages, for the image file names, Classic zones, named mobs and the kinds of dragonkin.
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<file>), sheeted and checked
  before modelling and again against the renders (not committed; Blizzard's):
  - whelps: Whelps.jpg, Whelps2.jpg, Whelps.png, Crimson_Whelp.jpg, Red_Whelp.jpg, Searing_Whelp.jpg,
    Dark_Whelpling.jpg, Scalding_Whelp.jpg, Black_Whelp_HS_2.jpg (Hearthstone art: pose only)
  - drakes: Drakes.JPG, Black_Drake_(Burning_Steppes).jpg, Red_Drake.jpg, Blue_Drake.jpg, Axtroz.jpg, Ebonroc.jpg,
    Firemaw.jpg, Flamegor.jpg, Drake_concept.jpg (concept art)
  - dragonkin: Red_Drakonid.jpg, Death_Talon_Overseer.jpg, Chromatic_Drakonid.jpg, Shadowsworn_Drakonid.jpg,
    Azure_Enforcer.jpg, Warden_of_Time.jpg, Ferithos.jpg, Death_Talon_Wyrmkin.jpg, Red_dragonkin.jpg,
    General_Drakkisath.jpg, DragonSpawn1.jpg, Dragonspawn.png, Twilight_Dragonspawn.jpg, Azure_Spellbinder.jpg,
    Dragonspawn_Classic.jpg (concept), Dragonkin.png
  - dragons: Onyxia.jpg, Azuregos.jpg, Ysondre.jpg, Emeriss.jpg, Lethon.jpg, Taerar.jpg, Vaelastrasz.jpg,
    Nefarian.jpg, Chromaggus.jpg, Dragon.jpg (concept)
- Couldn't open: Wowhead and wowpedia.fandom.com pages (outside the network allowlist); no model viewers.

## Build
scripts/blender/drakonid.py on KayKit's Barbarian (Adventurers 1.0). 7,778 triangles, one 1024 texture material +
eyes glow. 45 bones (KayKit's 41 + tail_0..3), all 76 KayKit clips kept. Variants: a = black (Death Talon), b = blue.
Fixed in testing: mirrored pauldron, bracer and claws followed the left arm (KayKit's sides are lower-case .l/.r);
the Barbarian's grey gloves became gold fists (hand faces now skin).
