# Pirate cove: plan (not built yet)

Quaternius's Pirate Kit (CC0) is on the `models` branch as `pirate_kit/glTF/` (self-contained glTF, 50 files).

- **Zone:** a tenth zone, `pirates`, added to `ZONES` (flown to from the flight master), open ground like the plains (`OPEN_KINDS`, `WILD` in `src/engine/world.ts`,
  `buildWild` in `src/ui/view.ts`): sand floor, walled by `Environment_Cliff1-4` and palms, docks and broken docks,
  shacks (`Environment_House1-3`), cannons, barrels, chests, anchors, skulls and big bones. A beached `Ship_Small`
  and a `Ship_Large` moored off one edge.
- **Mobs:** pirate crew (`Characters_Henry`, `Anne`, `Mako`, `Sharky`: clips Idle/Run/Sword/HitReact/Death), skeleton
  pirates (`Characters_Skeleton`, `Skeleton_Headless`), and the tentacle (`Characters_Tentacle`: Tentacle_Idle/Attack/
  Poke) rising from the shallows as a stationary heavy. Give them cutlasses/axes from `Weapon_*`.
- **Boss:** `Characters_Captain_Barbarossa` grown big; escort a skeleton pirate. Quests: collect doubloons from the
  crew, slay skeleton pirates, and the boss.
- **Steps:** add models in `scripts/build-models.mjs` (point a new `PIRATE` env at `pirate_kit/glTF`), props to
  `public/models/props/` as `pk_*`; then the same edits as the four areas added on 2026-12-12 (see that commit).
  (Since 2026-12-14 every biome is a zone of its own, so it needs no room on the forest's map.)
