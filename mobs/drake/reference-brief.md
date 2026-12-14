# Drake: reference brief
Vanilla: dragonkin, the adolescent stage, horse-sized, wings wider than the body is long. Red drakes at the Dragonmaw
Gates and Grim Batol (Wetlands; Axtroz), black drakes in the Burning Steppes and Badlands (Blacklash, Hematus),
blue in Winterspring and Azshara, green in the Swamp of Sorrows; Blackwing Lair's Ebonroc, Firemaw, Flamegor.
In game: Drake, the dragon peaks' heavy (a hard, wide bite; Dragon Scales).

## Must survive at phone distance
1. Long neck rising in an S to a smaller head than a dragon's.
2. Two horns swept back plus cheek horns.
3. Huge membrane wings, pale membranes (ivory on red) with dark spars and a scalloped trailing edge.
4. A row of spikes from the neck down the back and tail.
5. A spiked club at the tail's end (Axtroz, the black drakes).
6. Gold belly plates; lean body on four legs; glowing eyes.

## Silhouette
Low, lean body; neck and wings rise above it; tail as long as the body, ending in a spiked knob.

## Colours
Red: crimson main, maroon spine, accent gold belly, ivory membranes veined rust, ivory horns dark at the root.
Colour variants: black (charcoal, ember-orange belly and membranes), blue (cobalt, icy pale belly and membranes).
Role variants: none distinct in Classic (named drakes are elites of the same model); the grown dragon is its own mob.

## Poses
Wings half-raised at rest; a trot with wing beats; rear back and bite; flinch; slump with the wings across the ground.
(In WoW they're usually airborne; here they walk, as dragons do on the ground.)

## Familiarity and originality
"Dragon" at a glance. Own geometry, rig, clips and painting; generic name.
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
scripts/blender/drake.py (on dragonkit.py). 8,120 triangles (elite range), one 1024 texture material + eyes glow.
43 bones. Clips Idle, Run, Bite, Hit, Death. Variants: a = black, b = blue. Fixed in testing: UV layers removed by
stale reference (texture came out grey: now removed by name); stood too tall on thin legs (dropped 0.25, legs
thickened); wings swept back too far at rest; death rolled onto the back (now slumps on its belly, legs splayed).
