# Questfall

A mobile 3D RPG in the spirit of early World of Warcraft, played **one-handed in portrait**.

**Play it:** [stephen-gale.github.io/questfall](https://stephen-gale.github.io/questfall/) (installable as an app from the browser menu).

Make a character (nine classes, each with its own races, as in vanilla WoW), set out from your walled city and fly to the
wild zones: the Highbough Wilds, the swamp, snowfields, jungle, desert, dragon peaks, haunted woods, plains, pirate cove,
red canyons and Moonwood, each laid out afresh every visit. Take quests in each zone's settlement, collect items and slay
mobs to summon the zone's boss, level to 30, learn talents from your class trainer in the city, and collect gear. There
are no timers: nothing you earn runs out.

## Controls

- **Move:** drag above the buttons; swipe left or right above your character to turn the camera.
- **Fight:** auto attack starts by itself when an enemy is in reach or attacks you. The big button in the bottom-right
  corner is your main ability, with the others learned by level in an arc round it; ones like Overpower and Execute pop up
  under your character when they can be used. Dodge, parry and block are chances from your gear, not timing.
- **Hearthstone:** bottom left, back to the last flight master you flew to.
- **Pause:** top left, for settings and to quit.

On a computer: WASD or the arrow keys to move, J for the big button, 1 to 9 for the other abilities, Tab (Shift+Tab) to
change target.

## Developing

`npm install`, then `npm run dev` to play locally, `npm test` for the tests and `npm run shot` for headless screenshots.
Pushing to `main` deploys to GitHub Pages once the tests pass.

Where to read next: `CLAUDE.md` (how the project is put together), `docs/design.md` (the pitch, controls and decisions),
`docs/mechanics.md` (every rule and number) and `docs/saving.md` (what's saved where).

Models are from free CC0 packs (KayKit, Quaternius and others) plus original mobs built in Blender; see `CLAUDE.md`.
