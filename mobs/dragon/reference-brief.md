# Dragon (The Ember Wyrm): reference brief
Vanilla: grown dragons are bosses: Onyxia (Dustwallow), Nefarian and Vaelastrasz (Blackrock), Azuregos (Azshara),
the green dragons of the Dream (Ysondre, Emeriss, Lethon, Taerar), Chromaggus. In game: The Ember Wyrm, the dragon
peaks' boss, in his lair (the boss quest).

## Must survive at phone distance
1. Heavy body, deep chest, thick haunches; a long neck.
2. A big head crowned with horns (three pairs swept back), jaw frills and brow spikes.
3. Big blade-spikes along the back; a heavy spiked tail club.
4. Wings broader than the drake's, warm glowing membranes.
5. A molten belly (banded plates) against dark scales; glowing eyes.

## Colours
Black dragon of the lava (Onyxia, Nefarian): charcoal scales with a red sheen (main), near-black spine (supporting),
molten orange belly and ember membranes (accent), ivory horns. Variants: not built (one boss).

## Familiarity and originality
Instantly a dragon. Built on the drake's joints, grown; own design; the name is ours.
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
## Base (scored 1-5: body plan, proportions, rig, animations, swappable parts, props, little new geometry)
| Base | Plan | Prop. | Rig | Anims | Parts | Props | Geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit (any) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 7 (no creature with wings or four legs) |
| Quaternius Ultimate Monsters Dragon / Dragon Evolved (healer repo models/raw/flying__Dragon*.gltf) | 2 | 1 | 3 | 3 | 1 | 1 | 2 | 13 (chibi flyers: no legs, a ball of a body) |
| Quaternius Animated Dinosaurs Triceratops/Velociraptor (models branch dinosaurs/) | 3 | 2 | 1 | 3 | 1 | 1 | 2 | 13 (FBX rigs at scale 200, foot bones loose from the legs, no hit clip, no wings) |
| New geometry on a new rig (scripts/blender/dragonkit.py) | 5 | 5 | 4 | 3 | 3 | 3 | 1 | 24 |
KayKit has no dragon; neither Quaternius pack has a winged quadruped, and the dinosaur rigs would need retargeting and
wing bones added anyway. So the last resort: one rig and clip set of our own, shared by whelp, drake and dragon (so
one fix carries to all three). Clips: Idle (48 f), Run (16), Bite (24; strike at 55%), Hit (12), Death (30), 24 fps.

## Build
scripts/blender/dragon.py (the drake's joints grown; on dragonkit.py). 9,958 triangles (boss), one 1024 texture
material + eyes glow. 43 bones. Clips Idle, Run, Bite, Hit, Death. Model key `wyrm` in the game.
