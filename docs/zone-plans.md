# Hand-designed zone plans

Steve (2026-12-17): "The zones and mobs still feel so randomly placed. It's chaotic to walk around", "I would also
consider having entrances and exits to each zone walkable", "Ensure the essence and feel of each zone is kept as closely
as you can", then "Build all the zones". The plan doc is the Claude Doc "Questfall hand-designed zone layouts plan".

Every wild zone is **one fixed map**: `ZONE_PLANS` in `src/engine/plans.ts` says which chunk of its deck
(`src/engine/chunks/<zone>.ts`) sits in each of the 5 × 4 slots and what lives there. The rules (`docs/mechanics.md`,
Zone plans and Walking between zones) are checked by `src/engine/plans.test.ts`.

## Layout rules every plan follows

1. **A road out from the settlement** to every pocket's landmark, the lair and the passes (found by `roads` in
   `chunks.ts`). The passes come first, each from the settlement gate that faces it: the zone's main roads, two cells
   wide, as WoW's run from its town to its ways out; the landmarks and the lair branch off them on tracks one cell wide.
   Every gate's road runs on somewhere (tested), straight out of the gate for `GATE_ROAD` cells before it turns (Steve
   2026-12-19: a road turning off at once under the trees looked like a dead end), on through any woods in front of it, and on to another road straight ahead
   (`GATE_ON` cells at most) where its own turns off; in a wooded zone a road may cut through
   the woods (dearer than glades, `WOODS_ROAD`), the cells it cuts becoming open ground.
2. **Pockets, not scatter**: each mob kind lives in one named slot round its landmark (`:mob@tier`).
3. **Quiet ground between**: a third to a half of the slots hold no pocket, only a few lone wildlife (`~lone`) or nobody.
4. **Danger rises with distance**: tier 0 beside the settlement to 3 far from it; the lair is far out. The settlement sits
   where the WoW zone's best-known town does (Steve 2026-12-17: "for barrens it is iconic for the settlement to be in the
   centre"): the Reach, Mistvale and the Goldmeadows in the middle (Lionsford as Goldshire), Duskpine and the Marches on
   the east side, the Expanse and the Crater up north, the Highbough Wilds and the Verdant Fells out west, Dun Khaldar
   east of the middle, the Ashen Steppes in the south-west by the pass from the Goldmeadows (Morgan's Vigil); the rest in
   the south row. (Steve 2026-12-19: "Needs to feel like their wow counterpart in terms of settlement location, major
   roads, and landmarks".)
5. **Landmarks as anchors**: every landmark of the zone's deck has a slot.
6. **Passes at the edges** to the neighbouring zones, pairing up on opposite sides, joined as their WoW zones are (Steve
   2026-12-17: "commonality to what people are used to from wow"): see The world grid.
7. **Faithful in spirit only**: ingredients and mood from the WoW zone closest to ours, the arrangement our own. Never
   trace a WoW map.

## Changing a plan

Edit the zone's rows in `plans.ts` (north row first; the settlement anywhere but on a sea side's shore: the cove's `sea`, its third argument,
`['s', 'w']`, its south row and west column all shore chunks, turned to face the sea). A slot is `chunk[:mob][@tier][~lone][=Name]`. Then run `npx vitest run src/engine/plans.test.ts`: it fails if a
kind of the zone's tier table has no home, if the far row isn't tougher than the near one, or if a pass can't be walked
out of. Draw the zone top-down to check it (a throwaway vitest dump of `zone(...)` + PIL, as the chunk decks were drawn).
A new zone needs a plan, and its neighbours an exit to it on the opposite side.

## The world grid

How the zones sit beside each other, as WoW's do (Steve 2026-12-17): the Kalimdor-like zones west, the Eastern
Kingdoms-like east, Duskpine and the Weeping Fen (Wetlands and Dustwallow in one) the crossings between them (Steve 2026-12-17 swapped the two: Duskpine north of the Goldmeadows, the Fen west). Columns west to east,
rows north to south; each pair joined by a pass on the facing sides; the city south of the Goldmeadows, its grand north
gate's road on to the meadows' south pass. The world map picture is drawn from this grid by a throwaway dump of every
zone and PIL (project files `world-map/`).

| | -3 | -2 | -1 | 0 | 1 |
|---|---|---|---|---|---|
| -4 | | | Dun Khaldar | | |
| -3 | | | Jadeblight Weald | | |
| -2 | | | Mistvale | | Blighted Marches |
| -1 | Highbough Wilds | Skyspire Canyons | Sunparched Reach | Duskpine Forest | Verdant Fells |
| 0 | Emberfern Crater | Sunscorch Expanse | Weeping Fen | **Goldmeadows** | Ashen Steppes |
| 1 | | Sorrowtide Coast | Thornmaw Jungle | Kingsreach (city) | |

The links: the Goldmeadows north to Duskpine, west to the Fen, east to the Ashen Steppes (Redridge to the Burning
Steppes), south to the city; Duskpine west to the Reach and east to the Verdant Fells (Silverpine to Hillsbrad and the
Hinterlands); the Fen north to the Reach (Dustwallow to the Barrens) and south to Thornmaw (the Wetlands before
Stranglethorn), so the road goes Goldmeadows, Duskpine, the Reach, Mistvale, the Canyons, then down through the Fen to
the jungle; the Fells north
to the Marches; the Reach north to Mistvale (Ashenvale) and west to the Canyons (Stonetalon); the Canyons west to the
Highbough Wilds (Feralas) and south to the Expanse (Tanaris); the Expanse west to the Crater (Un'Goro); Mistvale north
to the Weald (Felwood); the Weald north to Dun Khaldar (Winterspring); Thornmaw west to the Sorrowtide Coast (Booty Bay's pirate cape, straight
after Stranglethorn: Steve 2026-12-17).
