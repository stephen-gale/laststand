# Ogre: reference brief (2026-12-14)

Rank 6 on Steve's mob list. Built as two core forms, the commonest and most iconic Classic ogres: the **Ogre Bruiser**
(one-headed melee) and the **Ogre Twinmage** (the two-headed ogre mage). Both in Gloomwood. Script: `scripts/blender/ogre.py`.

## Sources actually opened
- warcraft.wiki.gg/wiki/Ogre and /wiki/Ogre_Mage (read through WebFetch: appearance, clans, classes, named magi).
- Search results (wowpedia, vanilla-wow-archive.fandom.com Ogre and Ogre mage pages, Blizzard forum threads on Stonemaul ogres): titles only.
- 82 images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted and looked at (census below).
  Not committed (Blizzard's); the census sheets are in the project's files (`ogre/census-*.png`).
- Not reachable: Wowhead, wowpedia.fandom.com and warcraft.wiki.gg in bash (blocked); used the wiki text and image host instead.

## Vanilla
- Zones: Alterac (Crushridge), Arathi (Boulderfist), Redridge/Stranglethorn (Mosh'Ogg, Splinter Fist in Duskwood),
  Loch Modan/Badlands (Mo'grosh, Dustbelcher), Blasted Lands (Dreadmaul), Feralas (Gordunni), Dustwallow (Stonemaul),
  Tanaris (Dunemaul), Burning Steppes / Blackrock Spire (Firegut, Spirestone), Dire Maul (Gordok). Humanoid; hostile.
- Lore: big (8 ft and up), round ears, a single horn on the forehead, skins from peach to red, blue and ashen; magi are
  blue and usually two-headed; they like to show off their bodies (little clothing), war paint, huge spiked clubs.

## Features that must survive at phone distance
1. Huge pot belly hanging over the belt.
2. Very broad round shoulders; a hump of muscle rising behind a small head sunk low and forward (no neck).
3. A single bone horn (or spike) from the forehead.
4. Underbite with two short lower tusks; heavy brow; broad pug nose; small eyes.
5. Huge forearms and fists, in wide striped cloth bracers.
6. Short thick legs, big flat feet with three stubby toes.
7. A loincloth with a long front flap in the clan colour; swirl tattoos on the shoulders; a band of war paint over the eyes.
8. Twinmage: two heads side by side, robe over one shoulder, a staff; blue skin.

## Silhouette
Head: small, round, low, a spike on top. Shoulders: as wide as the belly, higher than the head's base. Limbs: arms long
and thick to the fists, legs short. Posture: hunched forward, knees slightly bent. Weapons: a huge wooden club or
iron-bound maul held in one hand (Crushridge Brute, Gordunni Brute, Dreadmaul Brute); magi a staff, a glowing hand.

## Colours
- Bruiser (Gloomwood): tan-gold skin (main), royal blue cloth with white stripes (supporting), blue tattoos and war paint,
  bone horn and tusks, yellow eyes (accents). The commonest Classic look (Splinter Fist, Mosh'Ogg, Crushridge, Spirestone).
- Twinmage: blue skin (lore), crimson robe with gold trim (Crushridge Mage), an orange ember.
- Colour variants written for later: variant-a bone-white with red bands (Dunemaul, Dustbelcher, Mo'grosh), variant-b
  red with charcoal (Firegut). Others seen: green (Gordunni), purple (Dreadmaul), grey (Gordok), pale blue (Boulderfist).

## Variant census (82 images)
| Name | Role |
|---|---|
| Ogre, Gordunni Ogre, Boulderfist Ogre, Crushridge Ogre, Dunemaul Ogre, Dustbelcher Ogre, Dreadmaul Ogre, Firegut Ogre, Mo'grosh Ogre, Splinter Fist Ogre, Spirestone Enforcer | base melee (club, mace) |
| Gordunni / Boulderfist / Crushridge / Dunemaul / Dustbelcher / Dreadmaul / Firegut / Mo'grosh / Mosh'Ogg Brute, Gordok Brute | melee (maul, club) = Bruiser |
| Boulderfist / Crushridge / Dunemaul / Mo'grosh Enforcer, Boulderfist / Crushridge / Dustbelcher / Dreadmaul Mauler, Dustbelcher / Splinter Fist Warrior, Crushridge Warmonger, Mosh'Ogg Warmonger | melee (the same body, other weapons) = Bruiser |
| Gordunni / Dunemaul / Dustbelcher / Dreadmaul / Firegut Ogre Mage, Crushridge Mage, Boulderfist Magus, Spirestone Ogre Magus / Battle Mage / Lord Magus, Gordok Ogre-Mage, Gordok Mage-Lord, Cho'Rush the Observer, Draz'Zilb, Brogg, Mai'Zoth, Glubtok, Mogor | two-headed caster (staff, robe, glowing hand) = Twinmage |
| Gordunni / Boulderfist / Mo'grosh / Mosh'Ogg / Dustbelcher Shaman, Mo'grosh Mystic, Spirestone Mystic | one-headed caster with staff = shaman (extra) |
| Gordunni / Dunemaul / Dreadmaul / Gordok Warlock, Splinter Fist Fire Weaver | two-headed caster with spear-staff = warlock (extra) |
| Boulderfist / Mosh'Ogg / Dustbelcher Lord, Spirestone Warlord | bigger leader = lord (extra) |
| Guard Mol'dar, Guard Fengus, Guard Slip'kik, Captain Kromcrush, Gordok Captain, Gordok Reaver, Spirestone Butcher | heavy plate and chains = Gordok guard (extra, elite) |
| King Gordok | crowned boss = king (extra) |
| Splinter Fist Taskmaster / Enslaver, Mosh'Ogg Butcher | base body with whip or cleaver (folded into the Bruiser) |
| Ogre (art), Ogron concept, Ogre mage sketch, Mosh'ogg Enforcer (Hearthstone) | art (for feel only) |

## Base choice (scores 1-5: body plan, proportions, rig, animations, parts, props, little new geometry)
- **KayKit Barbarian** 5, 4, 5, 5, 4, 3, 3 = 29: humanoid, already stocky and short-legged; the Knight's clip library;
  his body blown up round its bones keeps the joints bending cleanly. **Chosen.**
- KayKit Knight 5, 2, 5, 5, 3, 2, 2 = 24: too slim, plate to hide.
- Quaternius Ultimate Monsters orc (the old ogre) 4, 3, 1, 2, 2, 3, 4 = 19: own rig, five crude clips, can't share the
  Knight's animations; KayKit wins.

## Poses and animation
Idle, a slow walk (Walking_A, not a run: ogres lumber), one-handed chop with the maul (1H_Melee_Attack_Chop),
Spellcast_Shoot for the twinmage's fireball, Hit_A, Death_A.

## Familiarity and originality
Anyone reads "ogre" from the belly, small horned head, tusks and huge club. Original: our own mesh, palette, names
(Ogre Bruiser, Ogre Twinmage), a rope belt and iron-bound maul of our own design; no Blizzard meshes or textures used.
