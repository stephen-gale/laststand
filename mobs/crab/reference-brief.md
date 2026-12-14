# Crab (Saltshell Crawler): reference brief

## Sources opened
- warcraft.wiki.gg/wiki/Crawler and Category:Crabs (read through WebFetch; the category lists 253 crab pages).
- warcrafttavern.com Classic hunter-pet pages: Blue Crabs (Pygmy Tide, Corrupted Surf, Tide, Sea, Encrusted Tide,
  Clattering, Southern Sand Crawler) and Ivory Crab (Encrusted Surf, Young/Reef/Raging/Enraged Reef Crawler, Spined
  Crawler, Skittering/Snapping/Barbed Crustacean).
- 38 pictures from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), sheeted as census.png
  (project files crab/census.png). Not committed: they are Blizzard's. File names are listed in the census below.
- wowhead and wowpedia pages themselves are outside the network allowlist; only their search-result text was read.

## Vanilla
Creature type Beast, family Crab. Every coast: Westfall, Darkshore, Durotar, Ashenvale's shore, Desolace, Stranglethorn,
Tanaris, Blackfathom Deeps; murloc hunters keep crawlers as pets. Neutral to hostile beasts, levels 9-45.

## Must survive at phone distance
1. Small, wide, glossy shell held well off the ground.
2. Tall spindly legs whose knees rise above the shell (spider-like arch), pointed dark tips.
3. Unequal claws held out in front: a big rounded crusher and a long thin cutter.
4. Two eyestalks with dark eyes over the front edge.
5. A frowning face: V brow ridges over a pale mouth plate of bars.
6. Glossy enamel look: deep colour with pale sheen bands, lighter joints.

## Silhouette
Shell: an oval wider at the front, a low dome. Limbs: three or four pairs of walking legs, angular segments fattest in the
middle. Claws: one crusher hand as big as the face, fingers in a C; one slender cutter reaching to the ground. Posture:
high and alert; the attack lifts both claws and snaps them down.

## Colours
Main: deep royal blue, navy in the creases, pale cyan sheen (Tide, Sea, Clattering, Ocean, Hermit Tide Crawlers).
Supporting: lavender face and joints. Accent: glossy black eyes, near-black leg tips.

## Census (38 pictures)
| Picture | Model / skin | Role |
|---|---|---|
| Crawler, Shore Crawler, Sand Crawler, Desert Crawler | crawler, teal legs + pale lilac body | base |
| Pygmy Tide, Encrusted Tide, Sea, Clattering, Southern Sand, Ocean, Hermit Tide Crawler, Crab, Great Sea Crab, Emperor Crab | crawler, blue | base (Great Sea, Emperor big) |
| Young Reef, Reef, Raging Reef, Enraged Reef, Spined Crawler, Encrusted Surf Crawler | crawler, ivory | base |
| Barbed, Skittering, Snapping Crustacean | crawler, bronze-ivory | base (Blackfathom) |
| Silt Crawler, King Crawler, Golden Crawler | crawler, yellow-green / green | base (King big) |
| Corrupted Surf Crawler | crawler, dark blue | base |
| Monstrous Crawler | crawler, bronze, big | giant |
| Pygmy Surf, Surf, Mature Surf Crawler, Tide Crawler (red), Crusty | round red surf crab | base, other model |
| Barbed Crawler, Scuttler, Harbor Crawler, Elder Sunset Crawler | later expansions' updated crab | not Classic |
Counts: tall-legged crawler ~28 (blue ~11, the commonest skin), red surf crab ~5, giants 4 (King, Monstrous, Great Sea, Emperor).
There are no caster or armed roles: crabs are beasts.

## Core and extra
- **Core: Crab (crawler)**, the tall-legged crawler in blue: by far the commonest and the iconic Classic crab.
- Extra: Crab (surf crawler), the round red Durotar/Westfall crab (5 pictures, far behind).
- Extra: Crab (giant), the King/Monstrous/Great Sea crawlers drawn bigger.
Colour variants (same mesh): ivory (Reef Crawlers) = variant-a, teal + lilac (Sand/Shore Crawlers) = variant-b.

## Base choice
| Base | Body plan | Proportion | Rig | Anims | Parts | Props | Little new geo | Total |
|---|---|---|---|---|---|---|---|---|
| Quaternius Easy Enemy Spider (models branch easy_enemy/glb/Spider.glb) | 5 | 4 | 5 | 4 | 2 | 1 | 2 | 23 |
| KayKit (any) | 1 | 1 | 1 | 1 | 3 | 2 | 1 | 10 |
| Quaternius Pirate Kit tentacle / Easy Enemy frog | 1 | 2 | 2 | 2 | 2 | 1 | 1 | 11 |
KayKit has no arthropod; no pack has a crab (the CSV's "Quaternius Crab" isn't in Steve's packs). The spider rig has
eight legs that arch up and down to planted IK feet and an attack that lifts the front pair: claws on the front legs,
six walking legs. Clips: Spider_Idle (100 f), Spider_Walk (20), Spider_Attack (18, snap at 9), Spider_Jump (17,
used as Hit), Spider_Death (25, rolls over on its back: fine for a crab).

## Poses and animation
Idle: legs shifting, claws raised; Walk: forward scuttle (the game moves mobs forward, so no sideways walk); Attack:
both claws rise and slam down; Death: flips on its back, legs curling.

## Familiarity
Anyone knows a crab: shell, eyestalks, claws. The tall legs and the one big claw make it read as WoW's.

## Kept original
Our own mesh and painting; name "Saltshell Crawler" (not a Classic name); the H groove and brow V are our own pattern;
smooth glossy forms rather than WoW's faceted low-poly; no Blizzard textures.

## Wiki files used
Crawler.jpg, Pygmy_Surf_Crawler.jpg, Surf_Crawler.jpg, Mature_Surf_Crawler.jpg, Encrusted_Surf_Crawler.jpg,
Corrupted_Surf_Crawler.jpg, Pygmy_Tide_Crawler.jpg, Tide_Crawler.jpg, Encrusted_Tide_Crawler.jpg, Young_Reef_Crawler.jpg,
Reef_Crawler.jpg, Raging_Reef_Crawler.jpg, Enraged_Reef_Crawler.jpg, Sea_Crawler.jpg, Clattering_Crawler.jpg,
Spined_Crawler.jpg, Barbed_Crustacean.jpg, Skittering_Crustacean.jpg, Snapping_Crustacean.jpg, Shore_Crawler.jpg,
Silt_Crawler.jpg, Sand_Crawler.jpg, Southern_Sand_Crawler.jpg, King_Crawler.jpg, Monstrous_Crawler.jpg,
Ocean_Crawler.jpg, Hermit_Tide_Crawler.jpg, Elder_Sunset_Crawler.png, Golden_Crawler.jpg, Barbed_Crawler.jpg,
Desert_Crawler.jpg, Great_Sea_Crab.jpg, Emperor_Crab.jpg, Crab.jpg, Crusty.jpg, Scuttler.jpg, Lava_Crab.jpg,
Harbor_Crawler.jpg.
