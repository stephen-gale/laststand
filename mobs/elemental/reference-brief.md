# Elementals: reference brief

Steve, 2026-12-14: "Start building the elementals (rock, fire, water, air, any others)". One script builds them all:
`scripts/blender/elemental.py <KayKit Adventurers> <out> fire|magma|earth|water|air` (kit: `elemkit.py`).

## Sources
- warcraft.wiki.gg pages read through WebFetch: *Fire elemental*, *Earth elemental* (their galleries and "notable" tables
  gave the named mobs; the RPG text: "flames in the rough shape of a muscular humanoid torso, black metal bracers, the
  torso trailing off into a fiery tail"; earth: "a hulking rock mass, a flat head with glowing eyes, stone arms with
  copper bracers, a formless rock base floating above the ground").
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia/images/<md5>/...), 75 in all, sheeted per element
  (project files `elementals/census-*.jpg`). Not committed (Blizzard's). Wowhead and the model viewers were not reachable.

## Vanilla homes
- Fire: Burning Steppes, Searing Gorge, Blackrock Depths, Molten Core, Un'Goro (Fire Plume Ridge), Badlands (Angor),
  Arathi (Burning Exiles), Stonetalon, Ashenvale (Thunder Peak).
- Earth: Badlands, Arathi (Rumbling Exiles), Silithus, Desolace, Thousand Needles, Maraudon, Uldaman.
- Water: Ashenvale (Befouled), Arathi (Cresting Exiles), Feralas, Azshara, Dustwallow, Silithus (Azure Templar's),
  Dire Maul, Blackfathom.
- Air: Silithus (Dust Stormers, Whirlwind Rippers/Stormwalkers), Arathi (Thundering Exiles), Tanaris, Thousand Needles,
  Azshara.
- Creature type Elemental; hostile, unaligned (or bound by Dark Irons, cultists of the Twilight's Hammer).

## Census
### Fire (30 images)
| Image | Role |
|---|---|
| Blazing Elemental, Inferno Elemental, Burning Exile, Living Blaze, Blazerunner, Searing Elemental, Burning Destroyer, Burning Ravager, Burning Spirit, Rogue Flame Spirit, Greater Fire Elemental, Flameguard, Lord Incendius, Overmaster Pyron, Ambassador Infernus, Lord Magmathar, Baron Geddon | the flame brute (17) |
| Magma Elemental, Lava Elemental, Firesworn, Lava Surger, Molten Elemental | molten stone: floating basalt segments, lava bands (5) |
| Flamekin Sprite, Torcher, Rager, Spitter | imp-like flamekin (4) |
| Ragnaros, Prince Skaldrenox, Elemental Slave, Fire elemental portrait | boss / lord / other (4) |
Core: the flame brute and the molten stone form (second, and Molten Core's signature look). Extra: flamekin.

### Earth (21 images)
| Image | Role |
|---|---|
| Rock, Lesser Rock, Greater Rock, Enraged Rock Elemental, Rumbling Exile, Earth elemental, Rok'Alim, Desert Rumbler, Earthen Templar, Stone Fury, Avalanchion, Elemental Slave | the floating-segment rock elemental (12) |
| Fozruk, Primordial Behemoth, Baron Kazum | mossy stone giants (3; later-era model) |
| Stone Behemoth, Stone Steward | Uldaman's stone keepers, golem-like (2) |
| Theradras, Myzrael, Shardtooth, Cavern Shambler | boss / not elementals (4) |
Core: the rock elemental. Extra: stone giant.

### Water (12 images)
| Image | Role |
|---|---|
| Befouled Water Elemental, Cresting Exile, Sea Elemental, Lesser Water Elemental, Bound Water Elemental, Azure Templar's, Tideress, Hydrospawn, Watery Invader | the water elemental (9) |
| Water Revenant, Arkkoroc, Lord Skwol | later / boss (3) |
Core: the water elemental.

### Air (14 images)
| Image | Role |
|---|---|
| Dust Stormer, Thundering Exile, Whirlwind Stormwalker, Enraged Air Spirit, Cyclonian, Whirlwind Ripper, Squall | the wind brute: a cowled, swirling body on a vortex tail, bracers, clawed fists (7) |
| Hoary Templar's, Cyclone Warrior | the tornado with fists (2) |
| Thundering Invader, High Marshal Whirlaxis, Lord Kri, Thunderhead, Prince Skaldrenox | other / boss / not elementals (5) |
Core: the wind brute. Extra: the tornado form.

## Features that must survive at phone distance
1. No legs: a broad, top-heavy body that tails off above the ground (flame, water spout, vortex, floating stones).
2. Huge shoulders and chest, the head sunk low into them (fire, water, air) or tiny on top (rock).
3. Long thick arms, oversized forearms and hands or fists.
4. Heavy bracers on every one (black bronze with a gem on fire, glowing rune bands on rock, gold with a gem on water,
   dark iron on air).
5. Glowing eyes under a heavy brow.
6. Fire: flames licking off crown, shoulders, back; yellow heart, orange, red edges. Rock: layered stone, a small head
   crowned with a flame, pebbles hovering beneath. Water: teal translucence, a crest on the head, foam at the edges, a
   spout to a ripple ring. Air: grey streaks of wind wrapped round the body, a hooded head, yellow eyes.

## Colours
- Fire: yellow core (255,214,72), orange (255,134,26), red (222,58,12); accents black bronze, red gem, white eyes.
- Magma: basalt (62,50,46), lava (255,120,24) to (255,214,90); band orange with dark runes.
- Rock (cave): blue-grey slate (112,116,130), pale tops (178,176,180), amber rune bands.
- Water: teal/aqua; gold bracers with an aqua gem; white foam.
- Air (desert): dusty tan-grey streaks; dark bracers; yellow eyes.

## Base choice (scores 1-5: body plan, silhouette, rig, clips, parts, props, little new geometry)
| Base | Score | Notes |
|---|---|---|
| KayKit Barbarian rig, new meshes | 4,4,5,5,2,1,2 = 23 | humanoid upper body and arms are all an elemental moves; his punches, chops, hits and death play as they are; broad build |
| KayKit Mage rig | 4,3,5,5,2,1,2 = 22 | slighter rig, same clips |
| Quaternius Goleling (the old cinder golems) | 2,2,3,2,1,1,3 = 14 | chibi flying blob with tiny arms: wrong silhouette |
KayKit wins (Barbarian): the arm chain moved out and stretched 1.3x in the rest pose for the broad, long-armed shape.

## Familiar to non-WoW players
A man of fire, a man of stone, a living wave and a whirlwind with fists: classic fantasy elementals, readable at once.

## Kept original
Our own names (Ember Elemental, Magma Behemoth...), our own proportions, flame and stone shapes, rune patterns and
palettes; nothing traced from Blizzard's models or textures.

## Built
- fire → Ember Elemental (type `golemling`, dragon peaks), magma → Magma Behemoth (type `golem`, dragon peaks).
- earth → Cragfist Elemental (type `rockelemental`, the cave): warm sandstone (the classic Rock Elemental colouring), rune bands.
- water → Brinecrest Elemental (type `waterelemental`, the pirate cove's shallows): deep teal to aqua, foam-tipped crests, gold bracers with an aqua gem, a spout to a ripple ring.
- air → Sandgale Elemental (type `airelemental`, the desert): dusty grey wind (cooler than the sand, to stand off it), a hood drawn to a point, yellow eyes, streaks wound down a vortex, iron bracers.
