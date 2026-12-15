# Infernal: reference brief (2026-12-15)

Built as the **Shardfall Infernal** (type `infernal`), parked by Moonwood's Fel Circle until Felwood is built.

## Sources opened
- warcraft.wiki.gg/wiki/Infernal (via WebFetch: appearance text, image file names, named infernals)
- warcraft.wiki.gg/wiki/Category:Infernals (122 pages; named infernals)
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), sheeted in project files `infernal/census.png`.
  Not committed (Blizzard's). Files: Angered_Infernal, Blazing_Infernal, Darkflame_Infernal, Dormant_Infernal,
  Giant_Infernal, Hateful_Infernal_by_Nathan_Bowden (art), Hellfire_Infernal, Immolatus, Infernal (WC3 art),
  InfernalAwake (cinematic), Infernal_(warlock_minion), Infernal_Attacker, Infernal_Defender, Infernal_Lord,
  Infernal_Monster_Guide (art), Infernal_Sentry, Infernal_Servant, Infernal_TCG (art), Infernal_WC3_manual (art),
  Infernal_Warbringer, Kroshius, Legion_infernal_concept_art (art), Lesser_Infernal, Massive_Infernal, Minfernal,
  Orange_Infernal (WC3), Red_and_Green_Infernals (WC3), Searing_Infernal, Smoldering_Infernal (.jpg unless noted).
- Blocked: wowhead, wowpedia.fandom.com pages (only search snippets read).

## Vanilla
- Demon (Burning Legion). Desolace (Mannoroc Coven: Lesser Infernals), Felwood (Kroshius in Shatter Scar Vale,
  infernal sentries), Blasted Lands, Azshara; the warlock's level 50 summon (Infernal, Immolatus questline).

## Must survive at phone distance
1. Body of separate rounded boulders, gaps between them lit by fel fire.
2. Each boulder glows yellow-green where it faces its joint (bottoms of shoulders, ends of forearms, fists, shins).
3. Shoulder boulders the biggest, set high: their tops stand above the head.
4. A small skull-like head sunk at the top of the chest, glowing eyes, a crown of green flame.
5. A Y-shaped fel crack down the barrel chest.
6. Long arms ending in boulder fists that hang to the knees.
7. Short heavy legs of two stones each.

## Silhouette
Hunched, top-heavy, wide as it is tall; no neck; arms hang forward; lumbering walk; two-fisted overhead smash.

## Colours
Main: grey stone with a faint green cast. Supporting: dark slate creases. Accent: fel yellow-green glow
(hot near-white at the centre), thin amber cracks in the stone.

## Census (29 images)
| Image | Role |
|---|---|
| Lesser Infernal, Infernal Servant, Infernal Defender, Infernal Attacker, Angered, Massive, Kroshius, Immolatus, Searing, Smoldering, Giant, Darkflame, Blazing, warlock minion, Minfernal | base brute (Classic boulder model) |
| Infernal Sentry | base, blue-grey coat |
| Infernal Warbringer | base, purple coat |
| Hellfire Infernal, Infernal Lord | later (TBC+) jagged-plate model, dark |
| Dormant Infernal, InfernalAwake | meteor / crater (spawn effect) |
| WC3 art, TCG, concept art | art (style only) |

Counts: 15 base-brute images in the Classic model, 2 coats, 2 later-model, 2 meteor, 8 art. Every role is the same
melee brute: **one core form** (Shardfall Infernal). No caster/archer/elite role exists in the family. The later
jagged model (Infernal Lord) is an expansion design, not listed. Related families on the way (abyssals = fire
elementals in Classic; doomguard, felguard, imp, felhound) have their own rows.

## Colour variants
- variant-a: slate blue-grey (Infernal Sentry) -> `infernal-variant-a_texture.png`
- variant-b: violet-black (Infernal Warbringer) -> `infernal-variant-b_texture.png`
(textures on the same mesh; not wired.)

## Poses and animation
Idle hunched, fists hanging; lumbering run; overhead two-fisted smash (KayKit 2H_Melee_Attack_Chop); hit; collapse
into a heap of stones (Death_A).

## Familiarity
Reads at once as a rock golem/demon of stone and green fire to anyone; WoW players know the boulder-and-fel look.

## Kept original
Our own stone shapes, chipping, layout, crack pattern and paint; a Y crack of beads, no Blizzard mesh or texture;
own name (Shardfall).

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Barbarian rig + elemkit stone boulders (as the Cragfist Elemental) | 5,4,5,5,4,4,4 | 31 |
| KayKit Barbarian rig + metaball smooth body (giant.py) | 4,4,5,5,2,2,2 | 24 |
| Quaternius Ultimate Monsters golem | 4,3,2,3,2,2,3 | 19 |
Won: the KayKit Barbarian with elemkit's rigid boulders, legs kept and lengthened (Classic infernals are boulders
riding bones, exactly the stone elemental's build; the Barbarian clips give the chop smash).
