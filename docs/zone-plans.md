# Hand-designed zone plans

Steve (2026-12-17): "The zones and mobs still feel so randomly placed. It's chaotic to walk around", "I would also
consider having entrances and exits to each zone walkable", "Ensure the essence and feel of each zone is kept as closely
as you can", then "Build all the zones". The plan doc is the Claude Doc "Questfall hand-designed zone layouts plan".

Every wild zone is **one fixed map**: `ZONE_PLANS` in `src/engine/plans.ts` says which chunk of its deck
(`src/engine/chunks/<zone>.ts`) sits in each of the 5 × 4 slots and what lives there. The rules (`docs/mechanics.md`,
Zone plans and Walking between zones) are checked by `src/engine/plans.test.ts`.

## Layout rules every plan follows

1. **A road out from the settlement** to every pocket's landmark, the lair and the passes (found by `roads` in
   `chunks.ts`, the passes first, so the main road runs from the settlement to the zone's ways out).
2. **Pockets, not scatter**: each mob kind lives in one named slot round its landmark (`:mob@tier`).
3. **Quiet ground between**: a third to a half of the slots hold no pocket, only a few lone wildlife (`~lone`) or nobody.
4. **Danger rises with distance**: tier 0 by the settlement (south row) to 3 in the far north; the lair is far out.
5. **Landmarks as anchors**: every landmark of the zone's deck has a slot.
6. **Passes at the edges** to the neighbouring zones, pairing up on opposite sides.
7. **Faithful in spirit only**: ingredients and mood from the WoW zone closest to ours, the arrangement our own. Never
   trace a WoW map.

## Changing a plan

Edit the zone's rows in `plans.ts` (north row first; the settlement in the south row; a cove's north row only shore
chunks). A slot is `chunk[:mob][@tier][~lone][=Name]`. Then run `npx vitest run src/engine/plans.test.ts`: it fails if a
kind of the zone's tier table has no home, if the far row isn't tougher than the near one, or if a pass can't be walked
out of. Draw the zone top-down to check it (a throwaway vitest dump of `zone(...)` + PIL, as the chunk decks were drawn).
A new zone needs a plan, and its neighbours an exit to it on the opposite side.

## The world grid

How the zones sit beside each other (columns west to east, rows north to south; each pair joined by a pass on the
facing sides, the city by its south gate road to the Goldmeadows' south pass). The world map picture is drawn from
this grid by a throwaway dump of every zone and PIL (project files `world-map/`).

| | -3 | -2 | -1 | 0 | 1 | 2 |
|---|---|---|---|---|---|---|
| -3 | | | | | Dun Khaldar | |
| -2 | | Blighted Marches | | | Jadeblight Weald | |
| -1 | | Verdant Fells | | | Mistvale | Sorrowtide Coast |
| 0 | Ashen Steppes | Weeping Fen | Duskpine Forest | **Goldmeadows** | Sunparched Reach | |
| 1 | | | Thornmaw Jungle | Kingsreach (city) | Skyspire Canyons | Highbough Wilds |
| 2 | | | | Emberfern Crater | Sunscorch Expanse | |
