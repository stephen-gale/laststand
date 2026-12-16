# Boar: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Boar (read through WebFetch: named boars and the page's image files).
- 38 pictures from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), sheeted together and looked at
  side by side (project files `boar/census.png`); not committed (Blizzard's). Files: see the census table.
- Not reached: Wowhead and wowpedia.fandom.com (outside the network), model viewers.

## The old world's boars
- Elwynn (Stonetusk), Durotar (Mottled, Dire Mottled), the Barrens, Loch Modan (Mountain), Westfall (Goretusk), Dun
  Morogh (Crag), Redridge, Teldrassil (Thistle), Ashenvale... Beasts, hostile, in loose groups.
- What survives at phone distance:
  1. A tall crest of black, flat spikes from between the ears over a hump at the shoulders to the middle of the back,
     tallest over the hump.
  2. A big wedge of a head carried low, running down to a long snout with a flat pink disc of a nose.
  3. A great pair of ivory tusks curving up and back from the corners of the lower jaw, a smaller pair in front.
  4. Small dark eyes, pointed ears set back on the skull.
  5. A deep chest and belly with a black fringe under it; the back sloping down to the rump.
  6. Thin legs, black hooves with black tufts over them; a thin tail with a tuft at the end.
  7. The mottled skin: pale grey-white with darker grey blotches (the commonest skin), or black, or tawny.
- Silhouette: front-heavy, the crest the highest point, the head below the withers; legs a little bent.
- Colours (mottled): main pale warm grey, supporting darker grey back and blotches, accent black crest/tufts, pink
  snout and ears, ivory tusks.
- Poses: rooting idle, a low gallop, a dip of the head and a hooking toss of the tusks to attack.
- Familiar to anyone: a wild boar with a punk crest.
- Kept original: our own proportions and head, a crest of blades rather than WoW's texture-card mane, our own palettes
  and name (Ridgeback Boar).

## Census (38 pictures)
| Picture | Role |
| --- | --- |
| Stonetusk_Boar, Mottled_Boar, Elder_Mottled_Boar, Dire_Mottled_Boar, Rockhide_Boar, Crag_Boar, Large_Crag_Boar, Elder_Crag_Boar, Scarred_Crag_Boar, Goretusk, Young_Goretusk, Great_Goretusk, Ashmane_Boar, Thistle_Boar, Mountain_Boar, Mangy_Mountain_Boar, Elder_Mountain_Boar, Corrupted_Mottled_Boar, Bellygrub, Princess, Snoot_the_Rooter, Benet, Lo'Shall, Targol, Bristleback_Battleboar, Boar, Tusker (Tusker is a later great boar) | the boar (plain), one model in many skins: 27 |
| Agam'ar, Raging_Agam'ar, Rotting_Agam'ar, Scruff, Swee, Hogzilla, Battle_Boar, Agathelos_the_Raging | armoured war boar (plate on the back, the quilboar's battle boars): 8 |
| Plagued_Swine, Hamhide, Varah | plagued / undead boar: 3 |

- Core: the plain boar (27 of 38; every zone's commonest beast). Built as the Ridgeback Boar.
- Extras (rows in docs/mobs.csv): the armoured war boar (already the Quilboar (war boar) row) and the plagued boar.
- Colour variants (same model): mottled grey (built, in game), black crag (variant a), tawny goretusk (variant b).

## Base
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | New geometry | Total |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Quaternius Bull (Ultimate Animated Animals) | 5 | 4 | 5 | 5 (Attack_Headbutt, Gallop, Death, hit reacts) | 3 | 2 | 3 | 27 |
| Quaternius Wolf | 5 | 3 (lean, digitigrade paws) | 5 | 4 (a bite) | 3 | 2 | 2 | 24 |
| KayKit (any) | 1 (no quadruped) | 1 | 1 | 1 | 3 | 2 | 1 | 10 |
- KayKit has no quadruped rig; the packs have no pig (the CSV's Quaternius Pig isn't in the models branch or Steve's
  Drive). The bull won: cloven hooves, a deep chest, a sloping back and a head-butt that reads as a tusk toss.

## Plagued variant (2026-12-15)
Census sheet of the plagued forms (wiki image host, not committed): Diseased_Black_Bear, Diseased_Grizzly, Mange, Pavlova,
Yogursa, Little_Bjorn, Grimrot, Hibernus_the_Sleeper, Ferra, Angerclaw_Bear, Angerclaw_Grizzly, Angerclaw_Mauler,
Plagued_Swine, Hamhide, Varah, Rotting_Agam'ar, Diseased_Wolf (17 images, project files plagued/census.jpg).
Read from them: the bears are the healthy model in a washed-out mauve-grey (or black, maroon) coat crusted with round
dark-red sores topped with yellow blisters, and a few raw red rakes down the flanks with pale bars; the swine are pale
grey-blue to grey-violet with the black crest, dark hollows round the eyes (a skull-like face) and white ribs painted
on the flank. Built as palettes on the same mesh (bear-plagued, boar-plagued; marks by plaguekit.py from baked world
position and normal). In game: Blightfur Grizzly (plaguebear) and Blightback Swine (plagueboar), haunted woods until
the Plaguelands zone ships. Our own names, our own paint; the bear keeps its black eyes (Steve's rule).
