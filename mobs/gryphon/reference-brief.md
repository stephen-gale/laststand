# Gryphon: reference brief

Built 2026-12-14 (Steve: "Gryphon", one of nine mob threads). In game as the **Wildcrest Gryphon** (type `gryphon`),
the wild plains' highlands (the Hinterlands country there).

## Sources opened
- warcraft.wiki.gg/wiki/Gryphons (read through WebFetch: appearance, breeds, named gryphons, image file names).
- Search results for Gryphon / Wild Gryphon / Razorbeak pages on warcraft.wiki.gg (wowclassicdb.com listed, not opened).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<File>), 29 resolved, looked at
  side by side (census sheet in project files gryphon/census.jpg; Blizzard's images are not committed):
  Gryphon.png, Gryphon.jpg, Gryphon4.jpg, Gryphon_HS.jpg (Hearthstone art), GryphonAPG.jpg, White_gryphon.png,
  Alpine_Gryphon.jpg, Gryphon_and_Wyvern_WoW_Classic.jpg (official art), Flight_master_gryphon.jpg, Razorbeak_Gryphon.jpg,
  Razorbeak_Skylord.jpg, Soaring_Razorbeak.jpg, Trained_Razorbeak.jpg, Wild_Gryphon.jpg, Aerie_Gryphon.jpg,
  Dawnfeather_Gryphon.jpg, Enraged_Gryphon.jpg, Untamed_Gryphon.jpg, Wildhammer_Gryphon_Hatchling.jpg, Gryphon_Hatchling.jpg,
  Gryphon_Chris_Robinson.jpg (official art), Snowblind.jpg, Avalanche.jpg, Whirlwing.jpg, Jetwing.jpg, Swift_Red_Gryphon.jpg,
  Golden_Gryphon.jpg, Snowy_Gryphon.jpg, Ebon_Gryphon.jpg.
- Not found (404): Gryphon_concept.jpg, Theramore_Gryphon.jpg, Armored_gryphon_concept.jpg, *.png variants of the mobs.
- warcraft.wiki.gg / wowpedia pages are blocked to curl here; Wowhead not opened.

## Vanilla
- Creature type Beast (family gryphon). Hostile wild ones: the Hinterlands' Razorbeak Gryphons and Skylords (Aerie Peak
  country), Wild Gryphons (Hillsbrad/Alterac). Tame ones are the Alliance's flight-point mounts.
- Faction: wild beasts; Wildhammer dwarves ride them.

## Must survive at phone distance
1. A big white eagle's head, shaggy layered feathers swept back, flaring at the cheeks.
2. A heavy golden hooked beak (big, deep at the root, sharp hook).
3. A scowling white brow over a fierce gold eye.
4. The white running down the neck into a pointed ruff over a brown breast.
5. Brown wings held high in a V, broad layered feathers, darker primaries, tawny coverts.
6. Eagle forelegs: brown feathered thighs, bright yellow scaly shanks, long dark talons.
7. Lion hindquarters, golden tawny, and a long lion's tail with a dark tuft.

## Silhouette
Head high on an arched neck over a deep chest; shoulders higher than the rump; wings up in a V standing (their face
turned forward, feathers hanging outward); forelegs straight under the chest, hind legs a lion's (knee forward, hock
back). The V of the wings is the read from the game's high camera.

## Colours
Main: brown (wings, breast). Supporting: golden tawny (lion half), white (head and ruff). Accent: yellow-gold (beak,
shanks), gold eye.

## Census (one line per image; role from what it holds and wears)
| Image | Role |
|---|---|
| Gryphon.png, Gryphon.jpg, Gryphon4.jpg, Flight_master_gryphon.jpg | base form (brown/white), tame |
| Wild_Gryphon.jpg | base form, hostile wild |
| Razorbeak_Gryphon.jpg | base form, hostile (Hinterlands; this image a later blue reskin) |
| Razorbeak_Skylord.jpg | base form, hostile, the bigger elder (named group, same model) |
| Soaring_Razorbeak.jpg, Trained_Razorbeak.jpg | base form (flying / tame) |
| Aerie_Gryphon.jpg, Untamed_Gryphon.jpg, Dawnfeather_Gryphon.jpg | base form |
| Alpine_Gryphon.jpg, Avalanche.jpg, Snowblind.jpg, Snowy_Gryphon.jpg, White_gryphon.png, GryphonAPG.jpg | snowy coat (palette) |
| Ebon_Gryphon.jpg, Jetwing.jpg, Whirlwing.jpg | ebon/dark coat (palette) |
| Golden_Gryphon.jpg, Swift_Red_Gryphon.jpg, Enraged_Gryphon.jpg | mount coats / armoured (palette, rider) |
| Gryphon_HS.jpg | armoured war gryphon (art) |
| Gryphon_Hatchling.jpg, Wildhammer_Gryphon_Hatchling.jpg | hatchling (critter) |
| Gryphon_Chris_Robinson.jpg, Gryphon_and_Wyvern_WoW_Classic.jpg | art with riders |

Counts: base form ~13, coat palettes ~10, armoured 2, hatchlings 2. Core = the wild gryphon (one model in many coats,
as Classic has it). Extras on mobs.csv: Gryphon (skylord, the bigger elite), Gryphon (armoured war gryphon), Wyvern (the
Horde's cousin, its own build), Gryphon (hatchling, critter). Coats: snowy (variant-a) and ebon (variant-b) atlases.

## Base
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | New geo | Total |
|---|---|---|---|---|---|---|---|---|
| Dragon kit rig (dragonkit.py, ours) + vulture wings | 5 | 5 | 4 | 3 | 4 | 3 | 2 | 26 |
| Quaternius wolf rig (bear/tiger style metaball body) | 3 | 3 | 4 | 4 | 3 | 1 | 2 | 20 |
| KayKit (none: no beasts) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 7 |
KayKit has no beast at all; the Quaternius wolf has no wing bones (a wing is two extra chains and every clip re-keyed),
so the gryphon has a rig of its own: the dragon kit's four legs, neck, jaw and tail, with the vulture's three-bone
feathered wings, and its own five clips (Idle, Run, Strike, Hit, Death).

## Poses
Standing with wings raised (idle, breathing, head turning); a bounding lope with the wings beating; the strike rears up
on the haunches, wings high and talons drawn up, then lunges down with beak and talons; a flinch; a slump onto its side.

## Familiarity
Anyone knows a gryphon: eagle in front, lion behind. The WoW cues (white bald-eagle head, V wings, gold beak) make it
the old world's.

## Kept original
Our own name (Wildcrest), our own sculpt and painting; no Blizzard mesh, texture or exact design.
