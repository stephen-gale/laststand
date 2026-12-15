# Tar beast: reference brief (2026-12-15)

Steve: build the gap mobs, each in its own thread, reference first. The tar beast is for the planned Un'Goro zone; until
it ships, the mob camps in the jungle by the Tar Pits landmark.

## Sources opened
- warcraft.wiki.gg/wiki/tar_beast (via WebFetch): "bog beast-like" elementals of the Lakkari Tar Pits, Un'Goro Crater;
  types Tar Beast, Tar Creeper, Tar Lurker, Tar Lord; they hurl blobs and stick foes to their skin.
- warcraft.wiki.gg/wiki/bog_beast (via WebFetch): "timberlings, thistleshrubs and tar beasts use the same model as bog
  beasts" (each its own creature type). Lists the named bog beasts.
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia), 34 files, sheeted and looked at (census below).
  Not committed (Blizzard's); file names listed here. wowhead and wowpedia pages themselves were not opened (blocked).

## What it is
- Un'Goro Crater (Classic, level 50s): Tar Beast, Tar Creeper, Tar Lurker, Tar Lord (elite). Creature type elemental.
  Neutral/hostile wildlife round the tar pits.
- Body plan: Classic's bog beast. A gorilla-like hunched hulk; a hump; very long massive arms to the ground with three
  huge hooked claws and a thumb; short thick stumpy legs; limbs twisted like roots, cords wrapping forearms and thighs;
  a shaggy moss mane over head, shoulders and back hanging in strands; flowers and leaf stars sprouting from the crown;
  a small sunken face under the mane, two pale eyes, a long drooping nose running into a tentacle/moss beard.

## Must survive at phone distance
1. Hunched gorilla silhouette, head low between the shoulders, hump above.
2. Huge long arms, knuckles near the ground, three big pale hooked claws.
3. Short stumpy legs.
4. Green shaggy mane over head and shoulders, hanging in locks.
5. Small face with glowing pale eyes and a long beard of tendrils.
6. Blue-black glossy tar body (the tar skin) with cords wrapping the limbs.
7. Pale flowers and bright leaf stars on the crown.

## Colours (tar skin)
- Main: blue-black tar (30, 38, 54) with a slate-blue sheen (110, 140, 170).
- Supporting: green moss mane (34, 120, 84), highlights (96, 200, 132), deep (10, 52, 40).
- Accent: pale blue-white flowers, bright green leaves, pale eyes, pale blue-grey claws.

## Census (34 images from the wiki's image host)
| File | Role / form |
|---|---|
| Tar_Beast.jpg | base (tar skin) |
| Tar_Creeper.jpg | base (tar skin) |
| Tar_Lurker.jpg | base (tar skin) |
| Tar_Lord.jpg | elite, same model (tar skin) |
| Tar_beast.png | base, model render (tar skin) |
| Tar_Creeper_HS.jpg, Tar_Lurker_HS.jpg, Tar_Lord_HS.jpg | Hearthstone art (a different, gooey design; not used) |
| Statue_TarTyrant_Boss_Pose.png | Rumble's Tar Tyrant (bog model, teal) |
| Bog_Beast.jpg, Bogbeast.png, Mire_Lord.jpg, Mirelow.jpg, Gormashh.jpg, Molt_Thorn.jpg, Drogoth_the_Roamer.jpg, Dessecus.jpg, Verdan_the_Everliving.jpg, Branch_Snapper.jpg, The_Husk.jpg, Meshlok_the_Harvester.jpg | the same model in bog skins (green, red, brown, dark) |
| Timberling.png, Timberling_Bark_Ripper.jpg, Timberling_Trampler.jpg | the same model, orange/yellow (Darkshore) |
| Thistleshrub_Dew_Collector.jpg, Thistleshrub_Rootshaper.jpg | the same model, white/gold (Tanaris) |
| Bog_Lord.jpg, Mire_Beast.jpg, Withered_Protector.jpg, Mushgog.jpg, Sap_Beast.jpg, Swamp_Ooze.jpg, Mudsnout_Gnoll.jpg, Bogbeastart.jpg | other families / later models (not this one) |

Counts: every Classic tar beast (5 in-game images) is one melee form; the Tar Lord is that form as an elite. No casters.
**Core:** Tar beast (lurker), the one form. **Extra:** Tar beast (lord), the elite drawn bigger. Related family: Bog
beast (its own mobs.csv row, the same model in a swamp skin: a spare `bog` atlas is written for it).

## Base (scores 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Barbarian, metaball body (giant.py / treant.py road on elemkit.py) | 5,4,5,5,3,3,3 | 28 |
| Quaternius gorilla-ish brute (none in our packs; a monster pack yeti) | 3,3,2,3,2,1,3 | 17 |
| Ultimate Monsters blob/ooze | 1,1,2,2,1,1,2 | 10 |
KayKit Barbarian wins: biped brute, the Adventurers' clips (Idle, Running_A, 2H_Melee_Attack_Chop, Hit_A, Death_A).

## Poses
Idle hunched with arms hanging; a heavy two-armed chop for its slam; a slow lumbering run (runScale 0.6).

## Familiarity
A swamp thing / moss golem: anyone reads "a mud monster from the tar pit" at once.

## Kept original
Own proportions and sculpt (built from metaballs), own face (an oval with a drooping nose, not Blizzard's), own cord
pattern and colours; name Blackpitch Lurker is ours. Nothing ripped; the wiki images are references only.
