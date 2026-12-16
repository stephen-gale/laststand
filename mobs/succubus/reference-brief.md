# Succubus (Shadowlash Temptress): reference brief

## Sources opened
- warcraft.wiki.gg/wiki/sayaad (read through WebFetch: names, image file names, notable succubi); Felwood NPCs and
  Desolace NPCs pages (named demons). wowpedia/warcraft.wiki.gg and Wowhead are blocked in bash; images came from the
  wiki's image host (static.wikia.nocookie.net/wowpedia), as Steve asks. Not committed (Blizzard's).
- Images sheeted and looked at (15): Succubus_(warlock_minion).png, Succubus_Old.png, Succubus_Monster_Guide.png,
  Succubus.jpg (WC3 portrait), Hederine_Initiate.jpg, Coercitor_Nixa.jpg (Legion fel), Demoness.jpg (concept sketch),
  Blood_Steward_of_Kirtonos.jpg, Mistress_Nagmara.jpg, Rakaiah.jpg, Moora.jpg, Salia.jpg, Sensiria.jpg (not a succubus
  model), Incubus.jpg (TCG art), Incubus_(warlock_minion).png (Legion-era, not Classic).

## Vanilla
Demon (Burning Legion). The warlock's minion; world succubi in Felwood (Moora, Salia), Dire Maul (Hederine Initiates),
Blackrock Depths (Mistress Nagmara), Scholomance (Blood Steward of Kirtonos), the warlock quests (Rakaiah).

## Features that must read at phone distance
1. Big bat wings off the shoulder blades, the top finger rising above the head, spotted purple membrane.
2. Two great curved horns from the brow, back and up.
3. Lavender skin deepening to magenta down the limbs.
4. Black hair to the shoulders; glowing pale eyes.
5. Little clothing: a black leather top and high-cut bottom with teal-green accents, bare midriff and thighs.
6. Dark greaves from the knee, spiked, on cloven hooves.
7. A thin spined tail.
8. A whip (coiled at her side, cracked in the attack).

Silhouette: upright, slender, hand on hip; wings make the shape. Palette: lavender (main), black-plum leather
(supporting), teal (accent: eyes, trim).

## Census
| Image | Role |
|---|---|
| Succubus (warlock minion) | base: whip, wings |
| Succubus Old / Monster Guide | base |
| Hederine Initiate | base (darker palette) |
| Moora | base |
| Salia | base, crimson palette |
| Blood Steward of Kirtonos | base, crimson (a boss's servant) |
| Mistress Nagmara | base (named mistress) |
| Rakaiah | base, pale ivory palette |
| Coercitor Nixa | Legion fel succubus (later) |
| Incubus, Incubus (minion) | later expansions, not Classic |
| Demoness (sketch), Succubus.jpg (WC3) | concept and portrait |

Every Classic succubus is the same model and role (whip, Lash of Pain, Seduction). Core: one form, the
**temptress** (mobs.csv `Succubus (temptress)`). Extra: `Succubus (mistress)` (the named elites, drawn bigger, crimson).
Colour variants: variant-a crimson (Salia, Blood Steward), variant-b ivory (Rakaiah): atlases here, not wired.

## Base
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | New geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Rogue | 5 | 4 | 5 | 5 | 4 | 2 | 3 | 28 |
| KayKit Mage | 4 | 3 | 5 | 5 | 3 | 1 | 3 | 24 |
| Quaternius female | 4 | 3 | 2 | 3 | 2 | 1 | 3 | 18 |
Rogue wins: the slim female KayKit body, every Adventurers clip. Kept: rig, head, body, arms, legs (boots cut away).

## Build notes
- New bones: wing.l/.r + wingtip.l/.r, tail_0..3, whip_0..6; their motion keyed into Idle, Running_A,
  1H_Melee_Attack_Slice_Diagonal, Hit_A, Death_A (the whip from the hand's own motion; the crack at 0.45 = clipImpact).
- 7.3k tris, one 1024 atlas + glow material (eyes).

## Poses
Idle (whip lying by her hooves, wings breathing), run (wings and lash streaming), a diagonal lash, flinch, fall.

## Familiarity and originality
Anyone knows a horned, bat-winged demon temptress with a whip. Our own: the name, the Rogue-based chibi-heroic body,
our own palette and parts. Clothing as the census (Steve, 2026-12-16): a leather top over the bust with teal rims and
shoulder straps, bare midriff, back, shoulders and thighs, a high-cut bottom with short front and back flaps, a choker,
arm bands and bracers.
