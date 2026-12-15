# Felhound: reference brief (2026-12-15)

## Sources opened
- warcraft.wiki.gg/wiki/Felhound (text via WebFetch: description, named felhounds, image file list)
- warcraft.wiki.gg/wiki/Category:Felhounds (118 pages: the census list)
- warcraft.wiki.gg/wiki/Felhound_(Blasted_Lands) (Classic level 54-57, Blasted Lands, Drain Life, Noxious Breath)
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), 27 files, sheeted and looked at
  (not committed: Blizzard's). Wowhead and wowpedia.fandom pages themselves were not reachable from bash.

## Classic facts
Demons of the Burning Legion. Classic: Blasted Lands (Felhound, under the Felguard Sentries), Felwood (Jaedenar Hound,
Jaedenar Hunter), Dire Maul and the warlock's Felhunter pet (the same model). Mana-eaters: Spell Lock, Devour Magic,
Drain Life.

## Census (27 images)
| Image | Model | Role |
|---|---|---|
| Fel_Guard_Hound.jpg | Classic | base hound |
| Felbeast.jpg | Classic | base hound |
| Felhound-RPG.png | Classic (RPG render) | base hound |
| Felhound_Manastalker.jpg | Classic | base hound |
| Felhound_Tracker.jpg | Classic | base hound |
| Felslayer.jpg | Classic | base hound |
| Fiendish_Hound.jpg | Classic | base hound |
| Legion_Hound.jpg | Classic | base hound (pair) |
| Manahound.jpg | Classic/TBC | base hound |
| Vicious_Felhunter.jpg | Classic | base hound |
| Felhound.jpg | Legion | base hound |
| Fel_Stalker.jpg | Legion | base hound |
| Felhound_Minion.jpg | Legion | base hound |
| Felhunter.jpg | Legion | base hound (pet) |
| Jaedenar_Hound.jpg | Legion | base hound |
| Mage_Hunter.jpg | Legion | base hound |
| Netherhound.jpg | Legion | base hound |
| Obedient_Felhound.png | Legion | base hound |
| Voracious_Felhound.jpg | Legion | base hound |
| Fel_hunter_concept.jpg | concept art | base hound |
| Felbeast_sketch.jpg | concept sketch | base hound |
| Felhunter_HS.jpg | Hearthstone art | base hound |
| Dreadhound.jpg | card art | base hound |
| Frenzied_Felhound.jpg | card art | base hound |
| Darkhound.png | its own model | Darkhound (own row, 91) |
| Fel_Beast.jpg | armoured Legion pet | extra (armoured) |

Every felhound image is the same melee hound: one **core** form. Colour coats seen: orange-red (most), deeper red,
violet/teal (Legion manahounds): palettes. The Darkhound (two-headed) already has its own mobs.csv row.

## Features that must survive at phone distance
1. Two long whip tentacles rising from the shoulders and arching forward over the head, banded black and bone.
2. A red star-shaped sucker (five points) at each tentacle's tip.
3. A low wide eyeless head, mostly jaw, a full row of long teeth.
4. Two great bone horns from behind the jaw sweeping forward along the head, past the snout.
5. A back armoured in black-and-bone banded plates, a fringe of dark quills down both sides.
6. Orange-red scaly hide netted with dark cracks; paler belly.
7. Low, lizard-like stance; long thin tail; cream tufts at the ankles over black claws.

## Silhouette
Head low and forward; shoulders and chest heavy; legs read short under a deep body; tentacles make a tall arch above
(the silhouette's signature); tail straight out behind.

## Colours
Main orange-red hide (184,60,30), supporting dark crimson cracks and black plates, accents bone (horns, bands, tufts)
and red stars.

## Base (scores 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Quaternius Ultimate Animated Animals Wolf (Wolf.gltf, 12 clips): 5,3,5,5,2,1,2 = 23. Chosen.
- Worg build (worg.blend): 5,3,5,5,2,1,3 = 24 but carries a mane and painted coat to strip; same rig, so the worg's
  method was reused instead of its file.
- KayKit (no quadruped rig): 1,1,1,1,3,2,1 = 10.
KayKit failed: it has no quadruped. New geometry on the wolf's rig (the worg's metaball road).

## Poses and animations
Idle, Gallop (run), Attack (bite lunge), Idle_HitReact_Left, Death: all the wolf's.

## Familiarity
Non-WoW players read it as a demon hound: tentacles, horns, teeth, red hide.

## Kept original
Own proportions, a five-point star (not the Classic model's exact sucker), our banding and crack pattern, own name
(Spellmaw Felhound).
