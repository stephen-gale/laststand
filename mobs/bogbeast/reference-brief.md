# Moss flayer (bog beast) — reference brief, 2026-12-16

Steve: "I was meaning the warpwood moss flayers type mob. It's a large elemental."

## Sources
- warcraft.wiki.gg Category:Bog_beasts (95 pages, via WebFetch). 32 Classic-era images from the wiki image host
  (static.wikia.nocookie.net/wowpedia), sheeted in project files bogbeast/census.jpg: Warpwood_Moss_Flayer,
  Warpwood_Shredder, Withervine_Bark_Ripper, Withervine_Mire_Beast, Swampwalker, Swampwalker_Elder, Fen_Creeper,
  Fen_Dweller, Lake_Creeper, Lake_Skulker, Mire_Lord, Mossy_Rampager, Swamp_Spirit, Decaying_Horror,
  Shadethicket_(Bark_Ripper, Oracle, Raincaller, Stone_Mover, Wood_Shaper), Branch_Snapper, Mushgog, Deviate_Shambler,
  Fenstalker, Thornvine_Creeper, Fungal_Lurcher, Mirelow, Tangled_Horror; excluded: Bog_Beast (old model),
  Jungle_Stalker (a raptor), Plague_Beast, Sludge_Beast (an ooze), Spore_Shambler (another model). 5 of 32 excluded.

## Census
27 of 27 kept are one model; only the palette changes:
- dark hide, crimson bark (Warpwood Moss Flayer and Shredder, Thornvine, Decaying Horror, Deviate Shambler, Branch Snapper, Mossy Rampager): 7
- blue-black bark, green mane (Fen Creeper, Lake Skulker, Withervine Mire Beast, Mire Lord, Raincaller, Stone Mover): 6
- teal mane, red bark (Fenstalker, Lake Creeper, Wood Shaper, Withervine Bark Ripper, Mirelow): 5
- yellow-green (Shadethicket Bark Ripper and Oracle, Swampwalkers, Mushgog): 5
- others: Fen Dweller (all green), Tangled Horror (brown), Fungal Lurcher (orange).
One core form: the Warpwood palette (Steve's pick). Others are TINT candidates.

## Phone-distance features
Huge hunched hulk, wider than tall; a shaggy deep-green moss mane over head, shoulders and back with small yellow
flowers; a small sunken face with glowing eyes and a long moss beard; long massive arms to the ground with big
claws; short stump legs; angular crimson bark shards plating forearms, upper arms, thighs and shins; dark green-brown hide.

## Base
Our tar beast (tarbeast.py, elemkit on KayKit's Barbarian rig): already Classic's bog beast model in a tar coat, so
FORM=flayer adds the bark shards and a 'moss' coat. KayKit's Barbarian clips (Idle, Running_A, 2H chop, Hit, Death).

## Original choices
Our own name (Deepmoss Flayer), own metaball body and shards; no Blizzard meshes or textures.
