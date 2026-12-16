# Plaguehound: reference brief (2026-12-16)

## Sources opened
- warcraft.wiki.gg/wiki/Darkhound (text via WebFetch: appearance, notable darkhounds, image file list)
- warcraft.wiki.gg/wiki/Plaguehound_Runt (southwestern Eastern Plaguelands; pet family Hound; "Plaguehound Runts are darkhounds")
- Web search results for Plaguehound / Frenzied Plaguehound (wowclassicdb npc 8596-8598, Wowhead Classic) - result text only;
  Wowhead and wowclassicdb pages were not opened (outside the network allowlist).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), 24 files, sheeted and looked at
  (not committed: Blizzard's). They are current in-game screenshots, so the coats are the modern client's.

## Classic facts
Plaguehound Runt, Plaguehound and Frenzied Plaguehound roam the Eastern Plaguelands (levels about 53-58), the Scourge's
hunting dogs. In the game files they are darkhounds: one model shared with Tirisfal's Cursed/Ravenous Darkhounds, the
rares Bayne, Plague, Fidonis and Arcanus, and Blackrock Depths' Verek and Grimhowl. Beasts (hunter-tameable, "Hound").

## Census (24 images)
| Image | Look | Role |
|---|---|---|
| Plaguehound.jpg | runed: dark teal, green runes, glowing paws, white mane | base (melee) |
| Plaguehound_Runt.jpg | runed green | base |
| Frenzied_Plaguehound.jpg | runed green-gold | base |
| Arcanus.jpg | runed blue | base |
| Ceredos.jpg | runed black-green | base |
| Mage_Slayer.jpg | runed blue | base |
| Bayne.jpg | plain lavender, teal mane | base |
| Cursed_Darkhound.jpg | plain lavender, magenta mane | base |
| Ravenous_Darkhound.jpg | plain lavender, magenta mane | base |
| Bleakheart.jpg | plain pale yellow | base |
| Blight-Howl.jpg | plain dark grey | base |
| Plaguefang.jpg | plain dark grey | base |
| Bloodhound.jpg | plain red, yellow mane | base |
| Grimhowl.jpg | plain red, yellow mane | base |
| Verek.jpg | plain red, yellow mane | base |
| Rokad_the_Ravager.jpg | plain red, yellow mane | base |
| Darkhound.png | plain red (render) | base |
| Fidonis.jpg | plain pale green | base |
| Plague.jpg | plain, dead (yellow mane) | base |
| Servant_of_Ilgalar.jpg | plain lavender | base |
| Spike.jpg | plain yellow | base |
| Plagued_Deathhound.jpg | two-headed bone hound | EXCLUDED: another model (two heads), own extra row |
| Bonegrinder.jpg | abomination | EXCLUDED: another family |
| Spike.png | scenery | EXCLUDED: not a mob |

Gate: 3 of 24 excluded (under a third). The remaining 21 are all one silhouette (100%), one melee role. The name asked
for (plague hound) is the runed coat: 6 images (Plaguehound, Runt, Frenzied, Arcanus, Ceredos, Mage Slayer), at least 5.
Core: one form, the Runescar Plaguehound. Plain coats are palettes (variant a lavender/magenta, b red/yellow), an extra
row "Darkhound (cursed)"; the two-headed deathhound an extra row.

## Features that must survive at phone distance (seen in most of the runed group)
1. Lean hunting-hound body: deep chest, high withers, waist tucked high, long legs.
2. Big long head, snout bared in a grin of teeth.
3. Tall pointed ears swept back.
4. A ragged pale (bone-white) mane from the brow down the neck to the shoulders.
5. Dark teal-green hide with glowing green rune circles on shoulders and haunches.
6. Dark lower legs, big black-clawed paws wrapped in green-yellow glow.
7. Glowing eyes; small horns/spurs about the brow and jaw; a thin tail.

## Silhouette
Head forward at withers height; the mane a crest over the neck; ears the tallest point; legs long under a narrow waist.

## Colours
Main dark teal (34,76,72); supporting near-black legs (18,32,36), paler green light on the back; accents rune green
(150,255,150), bone-white mane, plague-fire glow (0.55,1,0.3).

## Base (scores 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Quaternius Ultimate Animated Animals Wolf (animals/glTF/Wolf.gltf, 12 clips): 5,4,5,5,2,1,2 = 24. Chosen.
- The felhound build (felhound.blend): 5,3,5,5,2,1,2 = 23 - same rig but tentacles, plates and an eyeless head to strip;
  its script's machinery (metaballs, Part, bakes) was reused instead of its file.
- KayKit (no quadruped rig): 1,1,1,1,3,2,1 = 10. KayKit failed: it has no quadruped.

## Poses and animations
Idle, Walk, Gallop (run), Attack (bite lunge), Idle_HitReact_Left, Death - the wolf's.

## Familiarity
Anyone reads it as a diseased demon dog: hound body, bared teeth, glowing runes and paws.

## Kept original
Own proportions and mane, our own rune design (rings with ticks, bars down the forelegs) rather than WoW's glyphs, fire as
flames round the paws, own name (Runescar Plaguehound).
