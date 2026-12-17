# Zones from hand-built chunks

Steve (2026-12-16): the world felt samey; zones should be pieced together from fewer, bigger chunks designed on purpose,
with paths, landmarks and bridges, so each run feels new but familiar. The full plan (every planned zone's chunk deck
and the props it needs) is the Claude Doc "Questfall hand-built zone chunks plan". The rules as built are in
`docs/mechanics.md` (Hand-built chunks); the engine is `src/engine/chunks.ts`.

## Adding a zone's deck

1. Write its chunks in `src/engine/chunks/<zone>.ts`: 22 × 22 character maps, north at the top (letters in
   `chunks.ts`). One `settle` (its 14 × 10 `T` yard: the settlement's 48 × 32 m walls and a cell round), one `lair` (a `B`), a `piece` per landmark (`mark`, an `L` with a
   `C` near it) and links. Open country (Steve: open world, never a maze): edges open, rock as masses standing in the
   ground (mesas, spires, ridges), no roads drawn (they're found across the zone). Chasms (`_`) shouldn't touch the
   map's edge except where a gorge may run on; put a bridge (`b`, 2 cells wide, 4 long) across each.
2. Add the deck to `CHUNK_DECKS` in `src/engine/world.ts`.
3. Draw it and a few laid-out zones (from the layout's open/road/chasm cells, not the raw maps) as pictures for Steve before it goes in game (a throwaway script: bundle the deck
   with `npx rolldown` and draw it with Python, as the canyons' were).
4. In-game shots at every landmark and bridge, then `npm test`, then ship.

## Decks

The red canyons' deck is hand-drawn (`src/engine/chunks/canyons.ts`). The other wild zones' are drawn by
`python3 scripts/chunk-decks.py` from shared shapes and each zone's features (pools, lava, the cove's shore chunks); edit
that script and re-run it rather than the .ts files. The Highbough Wilds is chunked too (forest.ts), through the same `biomeZone` as the rest: its woods are the `#` cells (solid), `forestProps` in world.ts thickens trees into them by the distance to the nearest glade.

## Order (Steve's pick: the canyons first)

Red canyons (done), then every other wild zone (done, 2026-12-16: Steve "do this for all zones"), then the Highbough Wilds (done), then the zone plan's zones as they're built (starting zone and Barrens, the Highbough Wilds as Feralas,
Un'Goro (done 2026-12-16: Emberfern Crater, `crater`), Hinterlands (done 2026-12-16: the Verdant Fells, `hinterlands`), Plaguelands (done 2026-12-16: `plague`, The Blighted Marches), Felwood), then the rest. The paused zone threads finish mobs, quests, light and
sound, but leave layout to chunks.
