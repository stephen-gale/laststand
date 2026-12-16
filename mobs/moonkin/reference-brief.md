# Moonkin: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Wildkin (read through WebFetch): breeds, zones, appearance, image file names.
- Wiki image host (static.wikia.nocookie.net/wowpedia/images/...), 34 images downloaded and sheeted (Blizzard's, not committed):
  Moonkin.jpg, Moonkin_Oracle.jpg, Raging_Moonkin.jpg, Savage_Owlbeast.jpg, Primitive_Owlbeast.jpg, Crazed_Owlbeast.jpg,
  Crazed_Owlbeast2.jpg, Berserk_Owlbeast.jpg, Moontouched_Owlbeast.jpg, Raging_Owlbeast.jpg, Aberrant_Owlbeast.jpg,
  Rampaging_Owlbeast.png, Vicious_Owlbeast.jpg, Razortalon.jpg, Ragebeak.jpg, Aroom.jpg, Lunaclaw.jpg, Lunaclaw_Spirit.jpg,
  Cukkaw.jpg, Wildkin.png (WC3 icon); concept/card art (pose and feel only): Owlkin_concept.jpg, WildKinArt.jpg,
  Boomkin_HS.jpg, Moonkin_Hatchling.jpg, Astralaire.jpg, Wildkin_concept_10.2.jpg, Moonkin_Customization_concept_art.jpg,
  Jungle_Moonkin.jpg, Darkmire_Moonkin_HS.jpg, Moonbeast_HS.jpg. Not wildkin (dropped): Vale_Screecher, Rogue_Vale_Screecher,
  Ironbeak_Owl, Jadefire_Felsworn. Wowhead and the wiki pages themselves are blocked by the network in bash.

## Vanilla
Beasts (wildkin), hostile. Darkshore (Moonkin, Moonkin Oracle, Raging Moonkin), Winterspring (Crazed, Berserk,
Moontouched, Raging Owlbeasts), the Hinterlands (Savage, Primitive, Vicious owlbeasts), Feralas, Moonglade.

## Must survive at phone distance
1. A great pear of a body on short thick legs, the belly low and round.
2. A pale belly of scaled feathers (cream, white or gold by coat).
3. A dark shaggy mantle over the shoulders and upper chest.
4. Round stone charms (three hollows, a face) hung round the mantle, a feather tassel under each.
5. An owl's head, small on the body, flat-faced, beady eyes under a scowling brow, ear tufts out to the sides.
6. A big hooked yellow beak, gaping, red inside; a pale beard spilling down the chest.
7. Tall branching antlers.
8. Arms that are wings: long feathers hanging from them, white-tipped.
9. Yellow hands with three big black talons; big yellow bird's feet with talons.

## Silhouette
Head small and thrust forward; antlers widen it; shoulders broad under the mantle; arms long, hanging to the thighs,
feathers trailing down the outsides; legs short and wide-set; no tail.

## Colours
Darkshore (core): brown flanks, cream belly, dark brown mantle, pale grey-white face, yellow beak/hands/feet, pale
antlers, blue-grey stone charms. Oracle: deep blue and teal, pale cyan belly, teal antlers. Raging/Winterspring: white
with a navy mantle and teal antlers, gold charms. Hinterlands: red-orange with a black mantle.

## Census (role by what it holds and wears)
| Image | Role |
|---|---|
| Moonkin | melee (base) |
| Moonkin Oracle | caster |
| Raging Moonkin | melee |
| Savage / Primitive / Vicious / Aberrant / Rampaging Owlbeast | melee |
| Crazed (x2) / Berserk / Moontouched / Raging Owlbeast | melee (Winterspring, bigger) |
| Razortalon, Ragebeak, Aroom, Cukkaw | melee (named) |
| Lunaclaw, Lunaclaw Spirit | melee (named, quest) |
Counts: ~17 melee, 1 caster. One model in many coats.
Core: melee (the commonplace form) and the caster: rare in the census but the family's signature (moonkin = moonfire,
the druid form) so it is core too. Extras: the owlbeast (Winterspring elite, drawn bigger), Lunaclaw.

## Base scores (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- KayKit Barbarian rig + new metaball body: 4,4,5,5,3,2,2 = 25. Chosen: humanoid biped, the Knight's animation library.
- KayKit Barbarian reshaped mesh: 4,2,5,5,3,2,3 = 24; his armour and proportions fight the pear body.
- Quaternius bear/wolf rig (as the bear): 1,2,3,2,2,1,2 = 13; quadruped.

## Poses
Idle hunched with arms hanging; a two-talon rake (Dualwield_Melee_Attack_Slice); casting with both hands
(Spellcast_Shoot, moonfire).

## Familiarity and originality
An antlered owl-bear reads at once as a fantasy owlbeast to anyone. Our own: a new body, our own charm design, our own
palettes and names (Moonkin Thrasher, Moonkin Starcaller); no Blizzard mesh or texture used.

## The Highland Owlbeast (2026-12-15)
Built for the planned Hinterlands zone, parked in the wild plains' highlands until it ships. A fresh owlbeast census
from the wiki's image host (static.wikia.nocookie.net/wowpedia), 12 images, all one melee model in different coats:

| Image | Zone | Coat |
|---|---|---|
| Primitive_Owlbeast.jpg | Hinterlands | black mantle and face, flame-red arms and legs, gold-to-orange belly, black antlers |
| Vicious_Owlbeast.jpg | Hinterlands | the same red and black |
| Savage_Owlbeast.jpg | Hinterlands | dark navy and brown, pale belly |
| Rampaging_Owlbeast.png | Hinterlands | brown, tan belly, orange charms |
| Aberrant_Owlbeast.jpg | Felwood | brown and gold, white belly, white skull charms |
| Berserk_Owlbeast.jpg | Winterspring | navy mantle, brown and lilac |
| Crazed_Owlbeast.jpg | Winterspring | white and navy, teal antlers |
| Moontouched_Owlbeast.jpg | Winterspring | white and navy, teal antlers |
| Raging_Owlbeast.jpg / Ragged_Owlbeast.jpg | Winterspring | pale pink-white |
| Razortalon.jpg | Hinterlands (named) | olive and teal |
| Ragebeak.jpg | Hinterlands (named) | grey and white |

Picked the red and black (Primitive, Vicious): the Hinterlands' signature and the furthest from the Moonwood moonkin's
brown and blue. Same model, rig and clips as the Moonkin Thrasher (a TINT in game), its atlas moonkin-owlbeast painted
by moonkin.py's PAL: blue-black mantle, grey-blue face and beard, flame-red flanks with black-tipped wing feathers, gold
belly shading to orange, dark grey beak (as the references) and bone-white charms. Drawn 3.4 m (the moonkin 2.9).
Role variants: none in the census (every owlbeast is the melee model); the white Winterspring coat stays variant-a.
