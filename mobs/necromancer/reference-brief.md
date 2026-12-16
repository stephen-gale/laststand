# Blightsworn Necromancer: reference brief (2026-12-15)

The game's own take on Classic WoW's Cult of the Damned necromancers: the living human cultists of the plague who
raise the dead for the Scourge. The caster for the planned Plaguelands zone; parked in the haunted woods until it ships.

## Sources opened
- warcraft.wiki.gg (via WebFetch): Cult of the Damned, List of necromancers (names of the Classic necromancer mobs and
  NPCs). Wowpedia/warcraft.wiki.gg pages are blocked in bash; Wowhead not opened.
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia), 30 files, sheeted and looked at (census sheet in
  project files `necromancer/census.jpg`; the images themselves are Blizzard's and not committed).

## Census (30 images)
| Image | Role read from it |
|---|---|
| Scholomance_Necromancer.jpg | necromancer: black robe, white front, spiked silver pauldrons, staff with green crystal |
| Thuzadin_Necromancer.jpg | necromancer: tall pointed hat, black robe, orange-red sash, green crystal staff |
| Deatholme_Necromancer.jpg | necromancer: pointed hat, black robe, red sash, a shadow orb |
| Necromancer.jpg | necromancer: long robe, staff, green shadow orbs |
| Morbent_Fel.jpg | necromancer (named): pointed hat, black robe, green-crystal staff, goatee |
| Gunther_Arcanus.jpg | necromancer (named): pointed hat, black-and-red robe, fire in hand |
| Scholomance_Dark_Summoner.jpg | summoner: pointed hat, beard, violet-trimmed robe, big pauldrons |
| Dark_Summoner.jpg | summoner: huge spiked pauldrons, skull mask, summoning |
| Master_Necromancer.jpg | summoner/elite: horned skull headdress, purple and red robes |
| Decrepit_Necromancer.jpg | summoner/elite: skull headdress, blue robes, long beard |
| Araj_the_Summoner.png | boss (lich-like summoner) |
| Maleki_the_Pallid.jpg | boss: long hair, black plate-robes |
| Doctor_Theolen_Krastinov.jpg | boss: butcher (not a caster) |
| Kel'Thuzad.jpg, Icon_of_the_Damned.jpg | lich / the cult's sigil |
| Acolyte.jpg | acolyte: black hood and mask, red trim |
| Thuzadin_Acolyte.jpg | acolyte: hood, cloth mask, green robe, red sash |
| Thuzadin_Shadowcaster.jpg | acolyte/caster: hood and mask |
| Scholomance_Acolyte.jpg | acolyte: dark robe, shadow spell |
| Cultist_Acolyte.jpg | acolyte (later era) |
| Scholomance_Neophyte.jpg, Scholomance_Adept.jpg, Scholomance_Necrolyte.jpg, Scholomance_Occultist.jpg, Cultist_Necrolyte.jpg | students: various robes, shadow casting |
| Dark_Adept.jpg | caster: green robe, staff |
| Dark_Caster.jpg | bare skeleton caster (skeleton family) |
| Death_Cultist.jpg | quilboar cultist (other family) |
| Shadowmage.jpg, Spectral_Researcher.jpg | unrelated / ghost |

Counts: necromancer (pointed hat or robe + crystal staff) 6, summoner/master 4, acolyte (hood + mask) 4, students 5,
bosses/other 11. **Core: the necromancer** (the leader, and the cult's signature look). Extras on mobs.csv: acolyte,
dark summoner; the Lich keeps its own row.

## Must read at phone distance
1. Tall pointed hat (narrow brim), black, a red band.
2. Long black robe to the ground.
3. A staff, taller than he is, with a glowing green crystal.
4. Red-orange sash.
5. Spiked pauldrons; a high collar behind the head.
6. Pale, ashen skin; a goatee; eyes with a sickly glow.
7. A skull somewhere on him (the belt).

Silhouette: upright, a narrow cone of robe with a cone of hat on top, the staff a vertical line beside him.
Colours: main black (with a cold violet sheen), supporting deep violet and ivory hems, accent crimson sash and green glow.
Poses: idle leaning on the staff; casts shadow bolts (Spellcast_Shoot); stands among the dead he raised.
Familiarity: a black-robed witch-hat necromancer with a glowing staff reads to anyone.
Originality: own name (Blightsworn), own combination (KayKit Mage's hat reshaped, collar, skull buckle), no Blizzard textures.

## Base (scores out of 5: body plan, proportions, rig, clips, parts, props, little new geometry)
- KayKit Mage + Knight's head: 5, 4, 5, 5, 5, 5 (hat and crystal staff), 4 = **33, chosen**.
- KayKit Rogue_Hooded: 5, 4, 5, 5, 4, 2, 3 = 28 (would suit the acolyte).
- KayKit Skeleton Mage (skeleton.blend): 3, 3, 5, 5, 3, 3, 2 = 24 (a bone body: wrong, the cultists are living).

Build: `scripts/blender/necromancer.py` (main branch). ~6k tris, one atlas (1024 x 1024) + `necromancer_glow`, 41 bones,
every KayKit clip (the game takes Idle, Running_A, Spellcast_Shoot, Hit_A, Death_A).
