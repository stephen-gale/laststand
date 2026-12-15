# Hyena: reference brief (2026-12-15)

## Sources opened
- warcraft.wiki.gg/wiki/Hyena and /wiki/Category:Hyenas (via WebFetch: text, NPC list, file names).
- Search results for Wowpedia Hyena, Hecklefang Snarler, Blisterpaw Hyena, Dire hyena, Hyena Matriarch.
- 48 images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), not committed (Blizzard's):
  Hyena.png, Hecklefang_Hyena/Snarler/Stalker/Scavenger, Blisterpaw_Hyena, Starving/Rabid/Murderous_Blisterpaw,
  Bonepaw_Hyena, Starving/Rabid/Magram/Maraudine_Bonepaw, Snickerfang_Hyena, Starving_Snickerfang,
  Pesterhide_Hyena/Snarler, Gordok_Hyena, Kolkar/Galak_Packhound, Rabid_Hyena, Jaxx_the_Rabid, Snort_the_Heckler,
  Mangy_Hyena, Feral_Hyena, Snarlfang_Hyena, Bloodsnarl_Hyena, Hyena_concept, Dire_hyena.png, Banzai_TCG,
  Snarl_(hyena), Gnarl_(hyena), Steelsnap, Gnashjaw, Snarltooth, Slaverjaw, Skarf, Ashmane, Dustmane_Howler,
  Dustmane_Pack_Leader, Redrock_Howler, Scavenging_Cub.png, Bonepicker_Hyena, Ashfang_Hyena, Tamed_Hyena, Taz, Giggler.
- Not reachable: wowhead, wowpedia pages themselves (network allowlist).

## Vanilla
Beasts (tamable). The Barrens (Hecklefang), Thousand Needles (Pesterhide), Desolace (Bonepaw, Magram/Maraudine
packhounds), Tanaris (Blisterpaw), Blasted Lands (Snickerfang), Dire Maul (Gordok Hyena), Kolkar/Galak packhounds.

## Must survive at phone distance
1. Sloping back: high shoulders, low small rump. 2. Long thin legs, dark stockings. 3. Big blunt head carried low.
4. Black muzzle, jaws open in a snarl, white teeth. 5. Big rounded upright ears. 6. Stiff dark crest of bristles
from crown to mid-back. 7. Spotted coat. 8. Short bushy tail hanging down. 9. Big black claws.

## Colours
Main tawny orange-tan; supporting dark brown spots and dark grey-brown legs; accent black muzzle/ears, white teeth,
amber eyes, red gums.

## Census (48 images)
Two models show up: the Classic lanky spotted hyena (8.0.1 refresh of the vanilla model: Hecklefang, Pesterhide,
Snickerfang, Blisterpaw starving/murderous, Mangy, Maraudine, Magram, Gordok, Steelsnap, Skarf ~22) and the 11.2
chunky retail model with ear rings (Dustmane, Blisterpaw, Bloodsnarl, Bonepicker, Snarl, Gnarl, Taz ~22; not
Classic, not used). Roles: every image is the same beast (no casters/archers/brutes); named pack leaders and
matriarchs are the same beast drawn bigger; cubs smaller; coats vary per zone (tawny, purple, grey-white,
green-yellow, red).
- Core (1 form): the hyena, tawny spotted (most common Classic coat). Extra row: Hyena (matriarch), elite scale.
- Colour variants: hyena-variant-a purple (Pesterhide), -b grey-white (Snickerfang): atlases only, unwired.

## Base
| Base | body | proportions | rig | anims | parts | props | little new geo | total |
| KayKit (none quadruped) | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 7 |
| Quaternius Wolf.gltf + new metaball body (bigcat.py road) | 5 | 4 | 5 | 4 | 3 | 3 | 3 | 27 |
| Quaternius Fox | 4 | 2 | 4 | 3 | 2 | 1 | 2 | 18 |
Wolf rig wins: same quadruped plan, 12 clips (Idle, Walk, Gallop, Attack, HitReact, Death...), and the big cats'
metaball body proves the road. KayKit has no quadruped rig.

## Poses
Idle (head low, snarling), Gallop for run, Attack (lunging bite), Idle_HitReact_Left, Death.

## Familiarity / originality
Anyone reads it as a hyena (spots, slope, snarl). Original: own mesh and paint, own name (Sniggerjaw), no Blizzard
textures or meshes.
