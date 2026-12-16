# Felguard (Felsworn Legionnaire): reference brief

Built 2026-12-15 by `scripts/blender/felguard.py` (main branch). In game as `felguard`, the **Felsworn Legionnaire**:
Moonwood, beside the succubi and satyrs by the Fel Circle, until the planned Felwood zone ships.

## Sources opened
- warcraft.wiki.gg: Felguard (appearance text, image list), Category:Felguard (every named felguard), search results
  for Felguard Legionnaire, Jaedenar Legionnaire, Felguard Elite, Felguard Sentry.
- Images, all from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), not committed (Blizzard's):
  Aggonis.jpg, Anger_Guard.jpg, Chaos_Guard.jpg, Fel_Soldier.jpg, Felcular.jpg, Felguard.png,
  Felguard_(warlock_minion).jpg, Felguard_Annihilator.jpg, Felguard_Brute.jpg, Felguard_Destroyer.jpg,
  Felguard_Elite.jpg, Felguard_Invader.jpg, Felguard_Legionnaire.jpg, Felguard_Lieutenant.jpg, Felguard_Protector.jpg,
  Felguard_Punisher.jpg, Felguard_Sentry.jpg, Felguard_Warden.jpg, Felguardblue_Reforged.jpg, Felguardsamwise.JPG
  (Samwise concept art), Forge_Camp_Legionnaire.jpg, Greater_Felguard.jpg, Jaedenar_Legionnaire.jpg, Jax'zor.jpg,
  Kaskk.jpg, Klinfran_the_Crazed.jpg, Lesser_Felguard.jpg, Rathorian.jpg, Taragaman_the_Hungerer.jpg, Tzerak.jpg.
  Census sheet: census.png in the project files (felguard/).
- Wowhead and wowpedia.fandom.com pages were not reachable from the build machine.

## Classic WoW
Demon (Burning Legion). Felwood (Jaedenar), Azshara, Winterspring, Blasted Lands, Ragefire Chasm (Taragaman), Dire Maul.

## Must survive at phone distance
1. Hulking V-shaped build: huge chest and arms, small head sunk low between the shoulders.
2. Bare blue skin on the torso and arms.
3. A crest of horns from the brow and two great spines rising from the back behind the head.
4. Glowing eyes in a scowling, fanged face.
5. Dark blood-red plate on the legs, waist and one huge pauldron; jagged cream-gold trim.
6. A huge two-handed weapon: glaive, axe or long blade, held low.
7. Armoured forearms and spiked knees.

## Silhouette
Head small and low, spines making a tall crown; very broad shoulders (right pauldron bigger); narrow waist; long
armoured legs; the glaive diagonal across the body in the ready idle.

## Colours
Main: blue skin. Supporting: dark blood-red plate, black under-armour. Accent: cream-gold trim, fel-green eyes and rune.

## Census (30 images)
| Image | Role |
|---|---|
| Aggonis, Anger Guard, Chaos Guard, Fel Soldier, Felguard (WC3), Felguard (warlock minion), Felguard Destroyer, Felguard Elite, Felguard Invader, Felguard Legionnaire, Felguard Protector, Felguard Punisher, Felguard Warden, Forge Camp Legionnaire, Greater Felguard, Jaedenar Legionnaire, Kaskk, Klinfran, Lesser Felguard, Rathorian, Tzerak, Jax'zor, Reforged, Samwise art | base melee: glaive, axe or long blade (24) |
| Felcular, Felguard Annihilator, Felguard Brute, Felguard Lieutenant, Felguard Sentry | brute: great hammer (5) |
| Taragaman the Hungerer | boss/elite (1) |

Skin: blue ~14, amber/yellow ~6, green ~4, red/black ~3 (palettes). No casters: felguards are all melee.

Core form: the blade/glaive legionnaire (24 of 30). Extras (mobs.csv): Felguard (brute) with a hammer, Felguard
(elite). Colour variants written: felguard-variant-a (amber skin), -variant-b (fel green), not wired.

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- KayKit Barbarian: 5, 4, 5, 5 (2H clips), 4, 3, 3 = 29. Chosen: the bulkiest KayKit body, every 2H clip.
- KayKit Knight: 5, 3, 5, 5, 3, 3, 2 = 26 (too slim; his plate is the wrong shape).
- Quaternius/Ultimate Monsters demon: 4, 3, 2, 3, 2, 2, 3 = 19 (own rig, no 2H clips).

## Poses and clips
2H_Melee_Idle (glaive held ready), Running_A, 2H_Melee_Attack_Chop, Hit_A, Death_A. Legs lengthened 1.4×
(bones too, hips raised), so every clip still plants the feet.

## Familiarity and originality
Reads to anyone as an armoured horned demon brute. Own design: our own head, own plate shapes, gold demon-face buckle,
own glaive with a fel rune; name our own (Felsworn Legionnaire).
