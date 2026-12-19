# Each zone's environment, matched to its WoW zone

Steve, 2026-12-19: "Match every one of our zones to the equivalent WoW zone in terms of environment". Each wild zone
was set beside in-game screenshots of the WoW zone (or zones) it stands for (from the WoW wiki's zone and subzone
pages, kept with the comparison panels in the project files under `environment-density/`), and its scenery tuned to
read like them at our camera, without changing the flat KayKit look.

## What every WoW zone shares, and what we changed for all

- **Trees many times a player's height, crowns over the camera.** WoW's trees carry broad crowns high on long bare
  trunks, so under them you see trunks and the floor, and a wood is a hall of trunks, not a wall of crowns at eye
  level. Ours stood 3.5 to 7.5 m, crowns right at the camera (15 m back, 8.5 m up: view.ts `CAM_BEHIND`), so woods
  read as green blobs and 8 of 32 camp spots had a crown dithered over the screen. Now each zone's trees grow by its
  `TREE_GROW` (world.ts) and thin by its square where you walk among them, and those get their trunks drawn out
  (`tall_<kind>`: ui/world.ts stretches everything under 30% of a tree's height by 2.3, the crown riding up on it).
  The walls of zones you can't walk through are left as they were: grown, they hung over the camera as it swung
  round behind you (the swamp's thickets), and thinned they'd open gaps onto ground you can't reach. So in the
  unwooded zones it's their lone trees out on open ground that grow.
- **Great rock round the edge.** WoW frames its views with mountains behind the trees. Ours were Medieval Hexagon's
  hex-tile mountains, toy terraces of cone pines with yellow rims, the same in every zone. Now three rugged crags
  (`lm_crag_a/b/c`, scripts/blender/lm_crag.py) in each zone's own rock (`CRAG_ROCK` in ui/world.ts), the same
  footprint so the edge's collision holds. (The canyons, the Barrens, the crater and the Plaguelands ring theirs with
  their own rocks, as before.)
- **Roads lined.** Elwynn's and Westfall's roads run between rough post-and-rail fences, Duskwood's between fences
  and hanging lanterns. `ROADSIDE` (world.ts) lays a zone's fence (`lm_fence_rail`, scripts/blender/lm_fence_rail.py)
  along straight stretches of its roads, with gaps, and its lamp posts now and then.

## Zone by zone

| Zone | WoW | What its WoW zone looks like | Trees ×  | Edge rock | Roadside |
|---|---|---|---|---|---|
| The Goldmeadows | Elwynn, Westfall | Elwynn: huge broad oaks on long trunks, lush grass, stumps and logs, fenced roads, farms; Westfall: open golden fields, lone autumn trees | 2.4 | warm grey | rail fence |
| Duskpine Forest | Duskwood, Silverpine | Towering dark oaks with massive trunks, cobbled road with lantern posts and fences, blue-teal gloom; Silverpine's very tall thin pines | 2.6 | blue-grey | grey fence, lanterns |
| The Sunparched Reach | the Barrens | Flat tan savanna, big flat-topped acacias well apart, red-brown bluffs, oases of palms | 2.2 | own bluffs | — |
| Mistvale | Ashenvale | Enormous trees with violet and teal crowns, thick undergrowth, rivers, night-elf ruins | 2.8 | violet grey | — |
| The Skyspire Canyons | Stonetalon, Thousand Needles, Desolace | Sheer canyon walls, sparse tall dead pines, mesas and spires, bare ground | 2.0 | own sandstone | — |
| The Weeping Fen | Wetlands, Dustwallow, Swamp of Sorrows | Flat marsh and pools, reeds, broad-crowned trees, mossy dripping willows, haze | 2.4 | olive grey | — |
| Thornmaw Jungle | Stranglethorn | Dense tall jungle canopy, ferns, camps of tents, ruins | 2.6 | mossy | — |
| The Sorrowtide Coast | Azshara (Booty Bay's cape) | Red and orange autumn trees, rocky shore, ruins | 1.3 (palms grown less: grown more they hung over the camera) | tan | — |
| The Verdant Fells | the Hinterlands, Arathi | Tall conifers on rolling hills, orange rock outcrops, troll ruins | 2.4 | orange | odd fence |
| The Highbough Wilds | Feralas | Gigantic trees, deep green haze, vines | 1.6 (its trees were already tall) | mossy green | — |
| The Sunscorch Expanse | Tanaris | Open dunes, very sparse: bones, wreckage, the odd cactus valley; rocky mountains far off | 1.6 (cacti) | sandy | — |
| Emberfern Crater | Un'Goro | Green haze, tall vine-hung trees, tree ferns and palms, rock pillars, hot springs | 1.9 | own crags | — |
| The Ashen Steppes | Burning Steppes | Red sky, ash ground, obsidian spires, lava, ruins; few trees | 1.5 | charcoal | — |
| The Jadeblight Weald | Felwood | Giant pale trunks, red-orange leaf litter, jade ooze streams, glowing mushrooms | 1.6 | dark | — |
| Dun Khaldar | Winterspring, Dun Morogh | Snowy hills, tall snow-laden pines in clumps, frozen lakes | 2.4 | ice grey | — |
| The Blighted Marches | the Plaguelands | Orange-brown haze, dead red pines, blighted farms, broken fences | 2.2 | own crags | broken fence |

## Follow-ups (2026-12-19, Steve: "Keep going and don't stop until all are done")

- **The Weeping Fen:** a thicket's rim is reeds, bushes and thin palms, its willows back in its heart, so the paths run
  through open marsh (rim willows hung their crowns over the camera).
- **Grass to the hero's size** (Steve: "the grass looks quite tall compared to our character"): the hero is about
  1.65 m, short in the leg; grass had reached his chest. Ground cover now drawn at 0.55 of its old size (grass to the
  knee or shin, flowers about the ankle, as in WoW's Northshire shots), and the zones' grass, flower and low fern props
  likewise (`LOW_FIT`). A ring of far grass out to 76 m was tried and taken out (Steve wants a high frame rate: the
  ground's painted grass carries the distance); draw calls 389 → 369 at a Goldmeadows camp.
- **The Sunparched Reach:** khaki grass ground (no sand ripples) with broad patches of rust-red dirt, paler tan roads.
