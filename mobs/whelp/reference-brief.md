# Dragon Whelp: reference brief
Vanilla: dragonkin (beast-like), the infant stage. Red whelps below Grim Batol (Wetlands), black whelps in Redridge,
the Burning Steppes and Badlands (Scalding/Searing Whelps), green in Feralas and the Swamp of Sorrows, blue in
Winterspring/Azshara, bronze in Tanaris; whelp packs in Blackrock and Onyxia's Lair. Hostile, in packs.
In game: Dragon Whelp, the dragon peaks, keeps back and spits fire (Dragon Scales, Snuff the Brood).

## Must survive at phone distance
1. A big head for the body: rounded skull, short blunt snout, a toothy grin with two fangs.
2. Huge glowing eyes (yellow on red, green on black).
3. Two horns swept back off the skull, small frills at the cheeks.
4. Wings raised in a V, bigger than the body, membranes a warmer, paler colour than the scales.
5. A chest held up, pot belly with banded pale plates.
6. Short legs with pale claws; a thin tail with a little spade.

## Silhouette
Head and raised wings dominate; body compact; tail trailing low. Wings never folded flat.

## Colours
Red: main crimson, supporting maroon along the spine, accent orange-gold belly and orange membranes, ivory horns.
Colour variants: black (near-black brown, tan-orange belly, orange membranes, green eyes); green (leaf green, yellow
belly, yellow-green membranes); blue and bronze exist too. Role variants: none (every whelp is the same creature;
the broodmother is a full dragon).

## Poses
Idle with wings easing and the tail swaying; a trot; a rear-back and snap (fire spit); a flinch; a slump.

## Familiarity and originality
Reads as "baby dragon" to anyone. Ours is built from scratch (no Blizzard geometry or textures): own proportions,
own horn layout and painting; the name is generic.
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
scripts/blender/whelp.py (on dragonkit.py). 6,730 triangles (normal mob), one 1024 texture material + eyes glow
(Whelp_glow). 40 bones. Clips Idle, Run, Bite, Hit, Death (all made here; none missing). Variants: a = black (green
eyes), b = green. Fixed in testing: the eyes sat inside the skull (moved out, smaller, glow toned down so they read
yellow, not white); the run's wing beat fanned the fingers open (less).
