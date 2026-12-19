# Zone rules

The rules every wild zone must keep, gathered from Steve's decisions (dates in brackets). Read this before changing a
zone's layout, its mobs or its quests, and check the change in game, not only on the top-down map. Where a test enforces
a rule, the test is named; the rest have to be checked by eye. The numbers are in `docs/mechanics.md`; the history of
each decision is in `docs/design.md`.

## Every zone

### Identity
1. **One WoW zone it stands for** (2026-12-17), keeping that zone's essence: its mood, ground, kinds of places and
   mobs. The map is our own, never traced from WoW's.
2. **One fixed name**, the same every visit, and its settlement's too (`BIOME_LABEL`, `SETTLEMENT_NAME` in `names.ts`):
   a genuine WoW-style name with that zone's mood. Never the WoW name, never a near-miss spelling of it (2026-12-16).
3. **One fixed map** for everyone (`ZONE_PLANS` in `plans.ts`, `PLAN_SEED`), whatever the character's seed (2026-12-17;
   `plans.test.ts`).
4. **WoW's own level range**: `ZONE_LEVEL`, cap 60 (2026-12-17). Quests aren't offered below the zone's level, but the
   zone can always be walked into or flown to once its flight master is found.

### Settlement
5. **Where the WoW zone's best-known town is** (2026-12-17, again 2026-12-19): the Crossroads in the middle of the
   Barrens, Goldshire at the Goldmeadows' crossroads, and so on (per zone below).
6. **Walled only where its WoW town is** (`WALLED` in `town.ts`); otherwise just banners at its gates (2026-12-17).
7. **A gate where each road to a pass leaves it**: on the side the way out really goes, not only the side the pass lies
   toward (2026-12-19). Each gate's road runs straight out a few cells before it may turn (`GATE_ROAD`) (`sim.test.ts`,
   "every wild zone has a small settlement").
8. Inside: a flight master and his gryphon, an inn (Hearthstone), a market, three quest givers in view of where a new
   character stands, at least four buildings (2026-12-18/19).

### Roads
9. **Roads stop only at a landmark, the lair, a pass or a gate. Never abruptly** (2026-12-19; `chunks.test.ts`, "roads
   end only at a landmark ..."). No road may look as if it ends: check gates and bends in game.
10. **Main roads run from the settlement's gates to every pass**, two cells wide, like WoW's roads from town to zone
    exits; landmarks and the lair branch off them on one-cell tracks (2026-12-19).
11. **Every gate's road runs on into the zone's roads** (`chunks.test.ts`, "every settlement gate's path runs on into a
    road"), and the town's dirt path blends into the zone road past the gate rather than stopping at the flags.
12. **No ring of roads round a settlement** (2026-12-19).
13. In wooded zones roads may cut through the woods, and those cells become open ground (2026-12-19).
14. **Nothing on a road**: no pebbles, rocks or props (2026-12-19), and no mob stands or wanders within `ROAD.clear` of
    one (2026-12-17; `chunks.test.ts`, "no mob stands on a road").

### Ground and scenery
15. **Open country, not a maze or corridors**; you shouldn't be able to tell it's built from a grid (2026-12-16).
16. **Elevation everywhere** except the settlement, water, the rim, bridges and landmark grounds (2026-12-16).
17. **No invisible walls**: every solid cell beside open ground shows something (a tree, a rock, a cliff)
    (2026-12-16; `chunks.test.ts`). Woods in wooded zones can be walked through (2026-12-18). The edge-of-map rocks
    collide (2026-12-18).
18. **Scenery density and size like the WoW zone's, sized to our hero** (2026-12-19; `docs/environment.md`). The flat
    KayKit look, no textured packs. Frame rate comes first: prefer ground texture to geometry.

### Landmarks
19. **At least 3 landmarks** (`ZONE_MARKS`; `landmarks.test.ts`), each with a slot in the plan and reached by a road.
20. Landmarks sit where their WoW counterparts sit relative to the town and the exits, as closely as the grid allows
    (2026-12-19).

### Passes and the world map
21. **Walkable passes to the neighbouring zones**, joined as the WoW zones are (`WORLD_GRID`, links in
    `docs/zone-plans.md`), in pairs on opposite sides (2026-12-17; `plans.test.ts`). No loading screen: the next zone
    is drawn in place (2026-12-18).
22. **The way in is easy**: mobs near the road in from an easier zone or the city are tier 0 (`WAY_IN`); roads out
    toward harder zones keep their tiers (2026-12-18; `plans.test.ts`).

### Mobs
23. **Only mobs rebuilt WoW-style** (their `docs/mobs.csv` row is done) live in camps (2026-12-14).
24. **Each mob kind lives where its WoW counterpart does**, in one zone unless it would be odd missing from another
    (2026-12-14).
25. **Pockets, not scatter**: each kind lives in one named area round its landmark, as lone wanderers spread out, not
    packs (2026-12-16/18). A third to a half of the map is quiet ground with only a few wildlife (2026-12-17).
26. **Danger rises with distance from the settlement**: tier 0 beside it, up to 3 far out; the boss's lair far out
    (`plans.test.ts`; `sim.test.ts`, "nearest camps are the easiest").
27. **Mobs keep their zone's levels**, not yours (2026-12-18). Murlocs only by water (2026-12-17; `chunks.test.ts`).
28. **Enough of a quest's mob in one area** to finish it there, with a quarter to spare (2026-12-18; `plans.test.ts`).
29. Respawns are by time, not distance (2026-12-17).

### Quests
30. **Every wild zone has quests**: three givers in its settlement, about 18 a zone in chains (2026-12-17).
31. **At your level**: a zone's first quests are at its entry level, then progressively harder (2026-12-18;
    `sim.test.ts`, "a giver's quests are of the camps at your level").
32. **Only WoW's own kinds of objective**: kill, collect from bodies, use or deliver at objects in the world, a boss at
    his lair (2026-12-17). Every quest starts in the settlement (2026-12-18).
33. A letter (breadcrumb) sends you on to the next zone's settlement (2026-12-17).
34. **No time pressure**: nothing earned runs out with time (`docs/design.md`).
35. **Never two quests on the same mobs in a row** (2026-12-19; `sim.test.ts`, "a giver's next quest is never on the
    mobs of the one before"): a giver's next quest is on other mobs (after an errand, other than the quest before it too),
    and where there's a choice the three givers aren't on the same mobs at once.
36. **A new character's first quests are fights**: in the Goldmeadows two slaying quests at the first level (boars by the
    King's Road, kobolds in their camp north of Lionsford), no flowers to pick; while the visit to your trainer is out it
    is the only quest offered (2026-12-19).

## Shipping
- Every deployed change is reported with what the build time at the bottom of Settings should read, in London time,
  once it's live (Steve 2026-12-19).

## Each zone

Slots are numbered 0 to 19, north row first (see `plans.ts`).

| Zone (code) | WoW zone | Settlement and where | Passes | Must keep |
|---|---|---|---|---|
| The Goldmeadows (`plains`) | Elwynn, Westfall | Lionsford at the crossroads in the middle, as Goldshire; open | n Duskpine, w Weeping Fen, e Ashen Steppes, s the city (King's Road) | The starting zone (level 1). Roads out to all four passes. Boars by the city road, kobolds just north of town and in the north-east mine, golems in the farm's fields by the east road, the outlaws' mill and Redmask Hideout up north, murlocs at the lake, gnolls and the burnt village in the north-west |
| Duskpine Forest (`haunted`) | Silverpine, Duskwood | The Ossuary on the east side, as Darkshire; open | s Goldmeadows, w the Reach, e Verdant Fells | The east–west road through the forest. Worgs and spiders near town, the Deathless at the chapel, the dead at the farm, banshees and the witch's hut deeper in; out west the worgen keep, the dark spire, the graveyard (Raven Hill) and the boss |
| The Sunparched Reach (`barrens`) | The Barrens | Southwind Crossing in the middle, as the Crossroads; walled | n Mistvale, s Weeping Fen, e Duskpine (by the watch post), w the canyons | Four roads straight out of town (the Gold Road). Oasis to the north-west, raptor grounds south-east, harpies on the north-west bluffs; in the far south the great bones, the centaurs and the bramble den (Razorfen) round the boss |
| Mistvale (`moonwood`) | Ashenvale | Elunara in the middle of the wood, as Astranaar | s the Reach, n Jadeblight Weald | Night elves' moonwell and tower round town, the orcs' lumber camp to the south-east, furbolgs and spiders in the north, moonkin at the glaive, Highborne ruins out west by the boss |
| The Skyspire Canyons (`canyons`) | Stonetalon, Thousand Needles, Desolace | Windcrest Post in the south | e the Reach, w Highbough Wilds, s Sunscorch Expanse | Red mesas and spires, rugged with little foliage. The great lift near the Reach's pass, centaurs on the grey Desolace flats, troggs and elementals in the far crags, the harpy roost by their matriarch |
| The Weeping Fen (`swamp`) | Wetlands, Swamp of Sorrows, Dustwallow | Blackfen Hold in the south; walled | n the Reach, e Goldmeadows, s Thornmaw | The crossing between the continents. Crocolisks in the shallows by town, murlocs at the sunken temple, the orcs' war camp, the red dragons at the far north end |
| Thornmaw Jungle (`jungle`) | Stranglethorn | Smuggler's Hook in the south, as Booty Bay | n Weeping Fen, w Sorrowtide Coast | Tigers and raptors near town, the hunters' camp, gorillas and basilisks further in, goblins' logging camp, smugglers' shore, the ziggurat (Zul'Gurub) in the north-east, the arena out west |
| The Verdant Fells (`hinterlands`) | The Hinterlands | Gryphonroost out west under the aerie, as Aerie Peak | w Duskpine, n Blighted Marches | Green rolling highlands. Silvermanes round town, owlbeasts at the keep, the violet dome, ogres in the north-east crags, the forest trolls' terraces and village out east |
| The Highbough Wilds (`forest`) | Feralas | Starplume Hold on the west side, as Feathermoon; walled | e the canyons | Giant trees and deep green woods. The twin colossi and dream gate in the north, the great ruin (Dire Maul) in the middle beside the boss, gnolls in the south, yetis and gorillas in the deep east |
| The Sunscorch Expanse (`desert`) | Tanaris, Silithus | Rustwater in the north, as Gadgetzan; walled | n the canyons, w Emberfern Crater | Open dunes. Troll ruins and altar to the north-west (Zul'Farrak), the hourglass to the east (Caverns of Time), bandits and rocs south-east, the silithid hives far south |
| The Sorrowtide Coast (`cove`) | Booty Bay's cape | Moonspray Point on the south shore | e Thornmaw | The sea along its south and west. Crabs and turtles on the beaches by town, the makrura at the jetty, naga at the drowned ruins, shrine and lighthouse up the west shore, pirates' landing in the north-east |
| Emberfern Crater (`crater`) | Un'Goro | Pathfinder's Refuge on the north rim, as Marshal's Refuge | e Sunscorch Expanse | A sunken bowl of ferns and steam. The tar pits in the west, the fire plume in the middle, the hot springs, the devilsaur nest and silithids in the south |
| The Jadeblight Weald (`felwood`) | Felwood | Thornbough Glade in the south, as Emerald Sanctuary | s Mistvale, n Dun Khaldar | Imps and felhounds near town, the jadefire springs, the warlocks' shadow hold (Jaedenar) in the west, and the demon gate, the infernal crater and the fel circle far north |
| The Ashen Steppes (`peaks`) | Burning Steppes | Cinderwatch in the south-west by the pass, as Morgan's Vigil | w Goldmeadows | Black ash and lava. Cinder golems round town, the Embervein dwarves' forge and gate, orcs and ogres across the middle, the black dragonflight at the far north-east end (Blackrock Mountain) |
| The Blighted Marches (`plague`) | The Plaguelands | Dawn's Vigil on the east side, as Light's Hope; walled | s Verdant Fells | Grey dead orchards. Plagued beasts round town, the Scourge's camps across the middle, the necropolis and fallen gate in the north, the Crimson Oath's bastion and the boss out west. The last zone (level 56) |
| Dun Khaldar (`snow`) | Winterspring | Brewhold east of the middle, as Everlook; walled | s Jadeblight Weald (south-west, by the furbolgs' den, as Timbermaw) | Snowfields. The frozen lake on the road in (Lake Kel'Theril), the leper gnomes' wreck and drill, the yetis' cave and ice trolls in the north, the mountain gate and the boss out west |
