# Owl: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg (via WebFetch): Owl, Category:Owls, Strigid Owl, Strigid Screecher, Strigid Hunter, Winterspring Owl,
  Winterspring Screecher. Wowhead, wowpedia.fandom.com and warcraft.wiki.gg itself are blocked in bash.
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), not committed (Blizzard's): Strigid_Owl.jpg,
  Strigid_Hunter.jpg, Strigid_Screecher.jpg, Winterspring_Owl.jpg, Winterspring_Screecher.jpg, Old_Hell-hoot.jpg,
  New_Hell-hoot.jpg, Alit.jpg, Barn_Owl.jpg, Deepwoods_Owl.jpg, Forest_Owl.jpg, Great_Horned_Owl.jpg, Hawk_Owl.jpg,
  Hyjal_Owl.jpg, Ironbeak_Hunter.jpg, Ironbeak_Owl.jpg, Shadowwing_Owl.jpg, Snowy_Owl.jpg, Stormpike_Owl.jpg,
  Tawny_Owl.jpg, Vale_Owl.jpg (21). 404: Moontouched_Owl, Carrodin, Long-Eared_Owl, Moonshade_Owl, Razorbeak_Owl,
  Nightscreech. Census sheet in the project files (owl/census.png).

## Vanilla
Beasts (Owl family, Bird of Prey pets). Teldrassil (Strigid Owl 5-6, Strigid Hunter 8-9, Strigid Screecher), Winterspring
(Winterspring Owl, Winterspring Screecher, 54-59; reskinned in Cataclysm), rares Hell-hoot (Winterspring), Carrodin
(Wetlands elite), Alit (Western Plaguelands); later Hinterlands/Alterac owls. Our zone: Moonwood (Ashenvale/Darkshore).

## Must survive at phone distance
1. Big round head sunk into the shoulders, no neck. 2. Two big glowing yellow eyes close together, looking ahead.
3. Shaggy white brows sweeping up and out into ear tufts. 4. A big blue-green hooked beak. 5. White whiskers hanging
beside the beak. 6. Barred plumage (dark bands). 7. Always hovering upright on long raised wings. 8. Pale streamers
hanging under the tail; feathered legs, dark talons held forward.

## Silhouette, colour
Head a round ball on a pear body; wings long and raised in a V, pointed tips; tail streamers make a long vertical drop.
Main grey-violet, supporting near-black bars, accent white (brows, whiskers, streamers), teal beak, yellow eyes.

## Census (21 images; every one the same hovering model, so roles are names and sizes, not kits)
| Image | Read as |
|---|---|
| Strigid Owl, Strigid Hunter, Forest, Deepwoods, Vale, Tawny, Barn, Hawk, Great Horned, Shadowwing, Stormpike, Alit, Ironbeak Owl, Ironbeak Hunter, Hyjal, Snowy (16) | the owl (base form, hunters the same) |
| Strigid Screecher, Winterspring Screecher, Winterspring Owl, Old/New Hell-hoot (5) | the screecher (bigger, pale or dark coats) |
Core: the owl (16 of 21) and the screecher (5, the iconic Teldrassil/Winterspring kind). No caster/brute roles exist.
Colour variants: grey-violet (core), snowy rose (screecher), tawny (variant-a), forest green (variant-b).

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Our vulture rig + gryphon metaball skin (scripts/blender/vulture.py, gryphon.py): 5,4,5,5,3,3,3 = 28. Chosen.
- Quaternius Birb: 3,1,3,3,1,1,2 = 14 (round chibi, stubby wings, no talons).
- KayKit Barbarian rig (as the moonkin): 1,1,4,2,2,1,1 = 12 (a biped; owls hover on wings).
KayKit has no bird; the Birb is chibi; so new geometry on the bird rig the vulture made.

## Poses
Idle hover (beats, head swivels and cocks), Fly (leaning), Rake (rear back, swoop, talons at 55%), Hit, Death (drops).

## Familiarity, originality
Anyone reads it as a great horned owl. Our own: names (Gloamfeather), proportions, painted bars and palette, original
geometry; no Blizzard mesh or texture used.
