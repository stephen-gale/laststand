# Quilboar: reference brief (2026-12-14)

In game: **Quillback Tusker** (warrior, `quilboar`) and **Quillback Earthcaller** (caster, `earthcaller`), the wild plains; quest "Quillback Quills".

## Sources actually opened
- warcraft.wiki.gg (via WebFetch, text only): Quillboar (race page), Razorfen Geomancer, Razormane Thornweaver. Search result text for Razormane Seer, Warfrenzy, Geolord Mottle, Vanilla WoW wiki "Quilboar thornweaver".
- Images, all from static.wikia.nocookie.net/wowpedia (Classic in-game screenshots unless noted; not committed, Blizzard's):
  Razormane_Quilboar, Razormane_Hunter, Razormane_Defender, Razormane_Geomancer, Razormane_Mystic, Razormane_Seer, Razormane_Thornweaver,
  Razormane_Stalker, Razormane_Dustrunner, Razormane_Water_Seeker, Razormane_Warfrenzy, Bristleback_Water_Seeker, Bristleback_Shaman,
  Bristleback_Thornweaver_Classic, Bristleback_Battleboar, Razorfen_Geomancer, Razorfen_Defender, Razorfen_Warrior, Razorfen_Quilguard,
  Death's_Head_Geomancer, Geolord_Mottle, Kreenig_Snarlsnout, Charlga_Razorflank, Agathelos_the_Raging, Razorfen_Kraul (zone),
  Hulking_Kraulguard (later expansion); official art: Razorfen_Geomancer_HS, Razormane_Battleguard_HS (Hearthstone), Quilboar_Art_Blizzard_Samwise,
  Quilboar_concept_art, Razormane_-_Concept, Razormane_Bristleback (concept sketches).
- Could not open: wowhead.com, wowpedia.fandom.com pages, warcraft.wiki.gg in bash (blocked by the network).

## Vanilla
Durotar, Mulgore, the Barrens, Razorfen Kraul, Razorfen Downs. Tribes: Razormane, Bristleback, Razorfen, Death's Head. Humanoid, hostile.

## Must survive at phone distance
1. A great crest of long quills fanning up and back from the crown and down the back (the silhouette).
2. A boar's head: long snout ending in a flat disc, small eyes under a heavy brow, pointed ears out to the sides.
3. Tusks curving up out of the lower jaw.
4. Hunched posture: a massive pale hump of shoulders, the head low and forward of it, no neck.
5. Brawny arms with big three-clawed hands, bracers.
6. Short legs on big cloven hooves.
7. Warriors: rust/ochre kilt, rope belt and a thick rope bandolier. Casters: long red robe with teal zigzag panels.

## Silhouette
Head: low, forward, snout slightly down. Shoulders: wider than anything else, a hump behind the head. Limbs: thick, short legs. Back: quills. Weapons: a crude club or blade (warriors), a staff (casters). Posture: hunched forward.

## Colours
Main: pale tan / peach hide (grey in some tribes). Supporting: grey-mauve face and hands, brown belly fur, rust kilt / red robe. Accent: ochre bracers, ivory tusks, cream quills banded brown (warriors), teal quills and teal zigzags (casters).

## Variants
- Colour (same model): grey hide with black quills (Razormane Quilboar, Dustrunner), ruddy hide with rust quills (Bristleback). Built as atlases `quilboar-variant-a/-b`, not wired.
- Role (census of 24 named mobs on one sheet, role read from gear): warrior (Quilboar, Hunter, Defender, Water Seeker, Kreenig: **built**, Tusker);
  caster/geomancer (Razormane, Razorfen, Death's Head Geomancers, Geolord Mottle, Seer, Shaman: **built**, Earthcaller);
  healer/druid (Mystic, Thornweavers: to do); hunter/stalker (Stalker, Dustrunner: to do); elite armoured (Razorfen Defender, Warrior, Quilguard, Warfrenzy, Battleguard: to do);
  boss matriarch (Charlga Razorflank: to do); beast (Battleboar, Agathelos: to do). Each has a docs/mobs.csv row.

## Poses and animation
Idle hunched; overhead one-handed chop with the club (1H_Melee_Attack_Chop); casters Spellcast_Shoot. Hit_A, Death_A.

## Familiarity
Boar-folk with porcupine quills read as "pig-men" to anyone; the quills make them unmistakable.

## Kept original
Our own names (Quillback Tusker / Earthcaller), our own palette mix, a thorn-studded club, banded quills as 4-sided tubes, no Blizzard textures or meshes.

## Base
Scores (body plan, proportions, rig, anims, parts, props, little new geometry), out of 5:
- KayKit Barbarian: 5, 4, 5, 5, 4, 3, 3 = 29 (bulky torso and arms already; shares the Knight's clips) **chosen**
- KayKit Knight: 5, 3, 5, 5, 4, 2, 2 = 26 (armour to strip, slimmer)
- Quaternius Orc / humanoid: 4, 3, 2, 3, 2, 2, 3 = 19 (other rig, fewer shared clips)
