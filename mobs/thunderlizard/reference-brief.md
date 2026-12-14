# Thunder lizard: reference brief (2026-12-14)

**In game:** Stormback Thunder Lizard (`thunderlizard`), the wild plains, quests Lightning Glands and Thunder on the Plains.

## Sources opened
- warcraft.wiki.gg pages (via WebFetch): Thunder lizard (race), Thunder Lizard (mob), Lightning Hide, Stormhide.
- Wiki image host (static.wikia.nocookie.net/wowpedia): Thunder_Lizard.jpg, Lightning_Hide.jpg, Stormhide.jpg, Thunderhead.jpg,
  Thunderstomp.jpg, Elder_Thunder_Lizard.jpg, Raging_Thunder_Lizard.jpg, Owatanka.jpg, Stormsnout.jpg, Akunda.jpg, Skum.jpg,
  Drowned_Thunder_Lizard.jpg, Stormspine.png, Thunderlizard.jpg (Warcraft III-era art), Thunderlizard_dragonflight_model.jpg
  (15 images, sheet in project files thunderlizard/census.png; not committed: Blizzard's).
- Not found on the host: Thunder_Lizard_HS.jpg, Thunderhawk.jpg, Thunder_Lizard_Calf.jpg, Stormscale.jpg, Thunderbrow.jpg.
- Wowhead and Wowpedia proper are outside the network allowlist.

## Vanilla
Beasts (thunder lizard family). Durotar (Thunder Ridge: Thunder Lizard, Lightning Hide), the Barrens (Stormhide, Thunderhead,
Stormsnout, rare Thunderstomp, Owatanka), Desolace (Elder and Raging Thunder Lizards), Wailing Caverns (Skum, boss).
Classic loot: Lightning Gland, Thunder Lizard Horn, Thunder Lizard Blood. Head Butt up close, Lizard Bolt (lightning) at range.

## Features that must survive at phone distance
1. Low, heavy rhino barrel, back arched highest mid-back.
2. Double row of big faceted crystal plates down the spine (jade on most; purple, red, green by skin).
3. One great nose horn curving back, a lesser horn behind it.
4. Long wedge head carried low, heavy brow, small pale eyes.
5. Wide mouth with teeth; tusks / cheek spikes at the jaw.
6. Short thick bowed legs on round clawed feet.
7. Thick tail with spikes at its end.

## Silhouette
Head low and forward; shoulders and hips equal, no hump; crystals the tallest thing; tail out behind, sloping down.

## Colours
Main: storm blue mottled hide (Owatanka, Skum, Akunda's blue-teal). Supporting: darker navy mottles and saddle, pale grey-lilac
belly. Accent: jade crystals going near-white at the tips; ivory horns; amber eyes.

## Variants
- Colour (same model): green (Elder, Raging), mauve-pink (Thunder Lizard, Durotar: variant a), red-brown with violet crystals
  (Stormhide, Thunderstomp: variant b), olive (Lightning Hide, Thunderhead), black-red (Stormsnout).
- Role: none besides size. Elders and bosses (Elder/Raging Thunder Lizard, Akunda, Skum) are the same beast drawn bigger.

## Census (one line per image)
| Image | Role |
|---|---|
| Thunder Lizard | base (mauve) |
| Lightning Hide | base (olive, red crystals) |
| Stormhide | base (red, violet crystals) |
| Thunderhead | base (olive) |
| Stormsnout | base (dark red-brown) |
| Thunderstomp | base, rare (brown) |
| Owatanka | base, named (blue) |
| Elder Thunder Lizard | elder (green, big) |
| Raging Thunder Lizard | elder (pale green) |
| Akunda | elder/boss (blue-teal) |
| Skum | boss (blue-teal) |
| Drowned Thunder Lizard | corpse (later expansion) |
| Stormspine | later expansion |
| Thunderlizard (WC3 art) | base |
| Thunderlizard (Dragonflight) | later expansion |

Counts: base 7 (+1 WC3), elder/boss 4, later-expansion 3. **Core: the base thunder lizard** (the only role with a real count;
it is the family's look). Extra: Thunder lizard (elder).

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| Quaternius Ultimate Animated Animals bull (kodo's road, metaball body) | 5,4,5,4,3,2,3 | 26 |
| Quaternius Animated Dinosaurs Stegosaurus | 4,3,3,3,2,2,3 | 20 |
| KayKit (no quadruped) | 1,1,1,1,2,2,1 | 9 |
KayKit has no quadruped rig. The bull won: four stout legs with IK, a long tail chain, a headbutt clip (Attack_Headbutt) and the
kodo's proven smooth-body pipeline (head one skin with the body). Clips: Idle, Walk, Gallop, Attack_Headbutt, Idle_HitReact_Left,
Death (+ the bull's others kept).

## Poses
Idle (head sways), Walk, Gallop, Attack_Headbutt (lowers the horned head), Idle_HitReact_Left, Death (rolls on its side).

## Familiarity and originality
Reads to anyone as a "rhino-stegosaur": horned head plus crystal-plated back. Original: our own crystal shapes (faceted diamond
leaves), storm-blue palette with amber eyes, tusks and cheek spikes, our own name (Stormback).
