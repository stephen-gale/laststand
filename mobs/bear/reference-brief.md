# Bear: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Bear (via WebFetch: the page text, its image file names and the named Classic bears).
- Wiki image host `static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<File>.jpg`: 43 Classic bear screenshots,
  sheeted in project files `bear/census.png` (images not committed; names below).
- Couldn't open: Wowhead model viewer, WoW concept art files (`The_Art_of_World_of_Warcraft_bear_concept_art_*.png` 404 on the host).

## Vanilla
Creature type Beast (bear family). Dun Morogh (Ice Claw, young black bears), Loch Modan (black bears, Ol' Sooty),
Hillsbrad and Alterac (gray bears), Darkshore (thistle bears), Ashenvale (Ashenvale bears), Felwood (Angerclaw,
diseased), Feralas (Ironfur), Winterspring (Shardtooth), the Plaguelands (diseased grizzlies).

## Features that must survive at phone distance
1. A great hump over the shoulders, the back sloping down to a lower rump.
2. Head carried low and forward, under the hump.
3. Big broad head, small round ears, fluffed cheeks, a short strong muzzle with a pale/tan tip and black nose.
4. Snarling open mouth: red gums, long fangs.
5. Pillar legs, darker than the body, on broad paws with long pale claws.
6. Glowing small eyes (yellow or red).
7. A deep chest and belly hanging low; a stub of a tail.
8. Shaggy coat: the strands drawn back along the body, frosted paler tips on grizzlies.

## Silhouette
Head below the hump line; shoulders the highest point; heavy forearms; belly low between the legs; rump rounded.
No weapons. Death: rolls onto its side.

## Colours
Main warm brown (grizzly); supporting near-black brown on the legs and underside; accents tan muzzle, ivory claws and
teeth, red gums, amber eyes.

## Census (43 images: one line each, role read from what it is)
| Image | Role |
|---|---|
| Angerclaw_Bear, Angerclaw_Grizzly, Angerclaw_Mauler | plagued/corrupted (Felwood) |
| Ashenvale_Bear, Elder_Ashenvale_Bear, Giant_Ashenvale_Bear | base (brown, gold) |
| Big_Samras, Black_Bear, Elder_Black_Bear, Grizzled_Black_Bear, Young_Black_Bear, Ol'_Sooty, Blackpaw, Blackpaw_Bear, Ursol'lok | base (black) |
| Den_Mother | base (teal-blue palette, named) |
| Diseased_Black_Bear, Diseased_Grizzly, Mange, Pavlova, Yogursa, Little_Bjorn, Grimrot, Hibernus_the_Sleeper, Ferra | plagued (blistered) |
| Elder_Gray_Bear, Gray_Bear, Vicious_Gray_Bear, Ice_Claw_Bear | base (grey) |
| Elder_Shardtooth, Shardtooth_Bear, Shardtooth_Mauler | base (white) |
| Grizzly_Bear, Old_Grizzlegut, Mongress | base (brown) |
| Grizzled_Ironfur_Bear, Ironfur_Bear, Ironfur_Patriarch | base (green-tinted Feralas coat) |
| Thistle_Bear, Grizzled_Thistle_Bear, Rabid_Thistle_Bear, Thistle_Cub | base (red-brown) |
| Ursangous | base (grey with a painted mark, named) |

Counts: base form about 31 (in nine coats), plagued about 12. Elders, giants and cubs are scale only.
**Core:** the bear (one form; Classic bears are one model in many skins). **Extra:** Bear (plagued): blisters and
sores on the same mesh, a palette and painted marks. Colour variants: black bear and white bear atlases (variant a, b).
Related family met on the way: furbolgs (already built), druids of the claw (night elf extra).

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit (any) | 1,1,1,1,1,1,1 | 7: no quadruped |
| Quaternius Wolf (rig kept, new body) | 4,3,4,5,2,1,2 | 21 |
| Quaternius Bull (rig kept, new body) | 3,3,4,4,2,1,2 | 19: hooves, headbutt attack |
Quaternius Wolf won: paws and digitigrade legs closest to a bear's, a bite Attack, hit reacts both sides, a gallop.
No pack we hold has a bear, so the mesh is new (metaballs round the wolf's bones), the wolf's set aside.

## Poses and clips
Idle, Walk, Gallop (run), Attack (the lunge and bite), Idle_HitReact_Left (hit), Death; all twelve wolf clips kept.
No rear-up or swipe clip: the bite lunge stands in.

## Familiarity
Anyone knows a grizzly at once; the WoW touches (hump, snarl, glowing eyes, huge claws) sell the old world.

## Kept original
Our own blob-built body and our own paint; no Blizzard mesh or texture; our name (Highland Grizzly).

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
