# Treant: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg (via WebFetch): Category:Treants, Treant, Irontree_Stomper, Wandering_Forest_Walker, Felwood_NPCs, Ashenvale_(Classic).
- Wiki image host (static.wikia.nocookie.net/wowpedia/images/...), 31 images (not committed, Blizzard's): Ancient_Protector, Ancient_of_War,
  Corrupted_Treant, Crazed_Ancient, Darkwood_Treant, Deeprot_Stomper, Deeprot_Tangler, Elder_Treant, Gnarl_Leafbrother, Grove_Walker,
  Ironbark_Protector, Irontree_Stomper, Irontree_Wanderer, Old_Whitebark, Petrified_Guardian, Petrified_Treant, Splintergraft (art),
  Tendris_Warpwood, Treant, Treant_Ally, Treant_Sapling (.png), Vengeful_Ancient, Wandering_Forest_Walker, Warpwood_Crusher,
  Warpwood_Guardian, Warpwood_Stomper, Warpwood_Tangler, Warpwood_Treant, Withered_Ancient, Withered_Protector, Woodlands_Walker.
- Couldn't open: wowhead, wowpedia.fandom.com pages (outside the allowlist).

## Vanilla homes
Feralas (Wandering Forest Walker), Dire Maul (Warpwood Treant, Stomper, Tangler, Guardian, Crusher; Ironbark Protector; Tendris Warpwood),
Felwood (Irontree Stomper, Irontree Wanderer), Ashenvale (Crazed/Withered Ancient, Ancient Protector guards). Creature type elemental.
Questfall: Gloomwood (Steve's Feralas-like forest), by the one-zone rule.

## Must survive at phone distance
1. Trunk body flaring at the foot into clawed roots (no real legs, a skirt of roots).
2. Long skull-like face low between hunched shoulders: big round dark sockets, glowing eyes.
3. Gaping vertical jaw of long wooden teeth running down onto the chest.
4. Three or four thick branches rising from the crown/back, leaf clumps on them.
5. Long arms with leafy wrists, three long flat claws.
6. Bark in long vertical ridges.
7. A cord with an amulet on the chest.

## Silhouette
Narrow waist, broad hunched shoulders, head forward and low, crown of branches making it taller than wide; arms hang to the knees.

## Colours
Main: bark (olive-gold, brown, grey-blue or green by coat). Supporting: darker grooves. Accent: leaves (gold, green, violet) and glowing eyes
(cyan, amber, magenta).

## Census (role read from the picture)
| Image | Role |
|---|---|
| Treant, Treant_Ally, Irontree_Stomper, Irontree_Wanderer, Warpwood_Treant, Warpwood_Stomper, Warpwood_Guardian, Warpwood_Crusher (bulkier), Wandering_Forest_Walker (heals), Crazed_Ancient, Withered_Ancient, Corrupted_Treant, Darkwood_Treant, Deeprot_Stomper, Gnarl_Leafbrother, Grove_Walker, Old_Whitebark, Petrified_Treant, Petrified_Guardian, Vengeful_Ancient, Woodlands_Walker, Elder_Treant | melee treant (~22-24) |
| Warpwood_Tangler, Deeprot_Tangler (+ the Forest Walker's Regrowth/Force of Nature) | caster (~3-4) |
| Ancient_Protector, Ironbark_Protector, Withered_Protector, Treant_Sapling, Ancient_of_War, Tendris_Warpwood | ancient protector model: guards, elites, bosses (~6-7) |
| Splintergraft | art, ignored |

Core: the melee stomper (the overwhelming leader) + the tangler (the caster, second role and Dire Maul's signature). Extra: Treant (ancient protector).
Colour coats (palettes, not roles): green, gold, grey-blue, white (petrified/withered), orange (vengeful), brown with violet leaves (Warpwood).

## Base choice (1-5: body plan, proportions, rig, animations, parts, props, little new geometry)
- KayKit Barbarian (rig + clips, new body): 5,4,5,5,3,2,2 = 26. Chosen: humanoid plan, every Adventurers clip, the giant's proven pipeline.
- KayKit Knight with swaps: 5,2,5,5,4,1,1 = 23 (a knight's proportions read wrong; everything replaced anyway).
- Quaternius Ultimate Monsters tree-ish monster: 3,3,2,2,1,1,3 = 15 (few clips, wrong rig family).

## Poses
Idle, Running_A (a lumbering walk at runScale 0.6), Unarmed_Melee_Attack_Punch_A (a clawed swipe), Spellcast_Shoot (tangler), Hit_A, Death_A.

## Familiar to non-WoW players
A walking angry tree is generic fantasy (Ents, D&D treants): instantly read.

## Kept original
Own proportions and face (no copied mesh or texture), own names (Oldbough Stomper/Tangler), painted from scratch in numpy.
