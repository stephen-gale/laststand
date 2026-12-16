# Abomination: reference brief (2026-12-15)

## Sources opened
- warcraft.wiki.gg/wiki/Abomination (via WebFetch: appearance text and the page's image file names);
  warcraft.wiki.gg Category:Stratholme_Main_Gate_mobs (mob list). wowpedia/warcraft.wiki.gg are blocked in bash.
- 48 images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted and looked at (census sheet in
  the project files, abomination/census.png; the images themselves are not committed).

## What it is
Scourge flesh constructs: corpses stitched into an 8 ft+ brute. Classic: Stratholme (Patchwork Horror, Bile Spewer,
Venom Belcher, Ramstein the Gorger), Eastern/Western Plaguelands (Plague Monstrosity and the slaughterhouses),
Naxxramas (Patchwork Golem, Bile Retcher, Sludge Belcher, Patchwerk), Duskwood (Stitches). Undead, hostile.

## Must survive at phone distance
1. Huge round belly, split open down the front: ribs across the gap, guts spilling out, an iron band riveted over it.
2. Small head sunk low in front of a hump of shoulders; underbite of crooked yellow teeth, thick tongue lolling.
3. Hunched, short thick legs, long heavy arms with huge forearms.
4. A third, smaller arm out of the upper back holding a cleaver or hook overhead.
5. Cleaver in one hand, meat hook (or hook on a chain) in the other; chains round the wrists.
6. Patchwork of mismatched hides joined by dark stitched seams.
7. Pale skin (old model: bone-white/lavender with pink), later violet-grey and sickly green coats.

## Colours
Main: pale lavender-grey flesh. Supporting: plum-dark seams, pink and grey-green hide patches. Accent: raw red guts,
bone ribs, yellow teeth, rusted iron. Spewer: sallow yellow-green with glowing bile green.

## Census (48 images; role from what it holds)
| Image | Role |
|---|---|
| Abomination, Abomination-Old_Model, Abomination_Guard, Bitsy, Borgoth_the_Bloodletter, Brothogg_the_Slavemaster, Corpulous, Flesh_Golem, Glutton, Gordo, Gory, Goutgut, Gristlegut, Hulking_Abomination, Knucklerot, Lieutenant_Grummus, Lieutenant_Murp, Meathook, Patchwork_Golem, Patchwork_Horror, Putridius, Quartermaster_Ozorg, Ramstein, Rottgut, Sergeant_Gorth, Stitched_Horror, Turgid_the_Vile, Vile, Chained_Abomination_china, Butcher, Bloodfeast | melee brute (cleaver, hook, chains), one model in many coats (about 31) |
| Bile_Spewer, Venom_Belcher, Sludge_Belcher, Bile_Retcher, Vilegut | bile spewer (same model, ranged spit) (5) |
| Patchwerk, Patchwerk_Classic, Stitches, Stitches_TCG, Stitched_Giant | boss / giant forms (5) |
| Grobbulus, Living_Monstrosity, Plague_Monstrosity, Thaddius, Gibbering_Ghoul, Mindless_Undead, Surgical_Assistant | other families (flesh giant, golems, ghoul, cultists) |

Core forms: the melee Butcher (by far the most common) and the Spewer (the only other recurring role, and the
Plaguelands/Stratholme signature). Extra: the boss (Patchwerk-like). The flesh golem row on the mob list stays its own.

## Base (scores 1-5: plan, proportions, rig, clips, parts, props, little new geometry)
- KayKit Barbarian + metaball body (giant.py's road): 5,4,5,5,3,3,2 = 27 (chosen: KayKit rig, Adventurers' clips,
  smooth fat bulk only metaballs give).
- KayKit Barbarian inflated (ogre.py's road): 5,3,5,5,4,3,3 = 28 but the belly and gash can't be carved; rejected.
- Quaternius Ultimate Monsters orc/ogre: 4,3,2,3,2,2,3 = 19; off-rig.

## Poses and clips
Idle, Walking_A (lumbering), 1H_Melee_Attack_Chop (Butcher), Throw (Spewer's bile), Hit_A, Death_A.

## Familiar to non-WoW players
Reads as a Frankenstein-style butcher ogre at once; the split belly and the third arm make it this one.

## Kept original
Own proportions and head, our own seams pattern and palette, no copied textures; names our own (Gutstitch).
