# Spiders: reference brief (2026-12-14)

## Sources
- Wiki images, all from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<File>), sheeted as
  `census.png` (project files spider/census.png). Not committed (Blizzard's): Black_Widow, Black_Widow_Hatchling,
  Broodmother, Carrion_Lurker, Carrion_Recluse, Cave_Creeper, Cave_Stalker, Crystal_Spider, Darkfang_Lurker,
  Darkfang_Spider, Darkfang_Venomspitter, Deepmoss_Creeper, Deepmoss_Matriarch, Deepmoss_Venomspitter, Forest_Spider,
  Giant_Darkfang_Spider, Giant_Webwood_Spider, Giant_spider (concept), Githyiss_the_Vile, Green_Recluse, Gretheer,
  Leech_Widow, Mine_Spider, Mist_Creeper, Mother_Fang, Naraxis, Night_Web_Matriarch, Night_Web_Spider, Plague_Lurker,
  Pygmy_Venom_Web_Spider, Razzashi_Broodwidow, Razzashi_Venombrood, Redridge_Tarantula, Spider, Tarantula, Tomb_Spider
  (.png), Trapdoor_Spider, Venom_Web_Spider, Webwood_Lurker, Webwood_Silkspinner, Webwood_Spider, Webwood_Venomfang,
  Wildthorn_Lurker, Wildthorn_Stalker, Wildthorn_Venomspitter (all .jpg). 45 images.
- Wowpedia/Wowhead pages themselves are outside the network allowlist; the images were the reference.

## Classic WoW
Beasts. Duskwood, Elwynn's mines, Ashenvale, Teldrassil, Stonetalon (Wildthorn), Dustwallow (Darkfang), Arathi/
Hillsbrad, Silverpine, Redridge (tarantulas), dungeons (Deadmines, Zul'Gurub, Blackrock).

## Census (by model shape)
| Shape | Images | Examples |
|---|---|---|
| Smooth, long-legged "widow" (glossy round abdomen, thin legs, red/coloured marks) | ~20 | Black Widow, Venom Web, Night Web, Mother Fang, Naraxis, Leech Widow, Green/Carrion Recluse, Mine, Crystal, Tomb, Trapdoor, Razzashi, Plague Lurker |
| Spiky "lurker" (legs flaring into tufts of thick spikes, banded abdomen, black hooked claws) | ~18 | Webwood Spider/Silkspinner, Darkfang Spider/Lurker/Giant, Wildthorn Lurker/Stalker, Deepmoss Creeper/Matriarch, Forest Spider, Cave Stalker, Carrion Lurker, Gretheer, Cave Creeper |
| Furry tarantula (round, short thick legs) | ~6 | Tarantula, Redridge Tarantula, Webwood Lurker/Venomfang, Wildthorn Venomspitter |
| One-off | 1 | Mist Creeper (one huge eye) |

Roles by name: lurker/creeper/stalker (melee, the base), venomspitter (ranged poison: 3), widow/recluse, matriarch/
broodmother (elite/boss: 5), hatchling (small).

**Core forms**: the two leading shapes, widow (~20) and spiky lurker (~18): the commonplace and iconic Classic
spiders. Extras: tarantula, venomspitter, broodmother, mist creeper.

## Must survive at phone distance
- Eight legs with a high knee and planted claws; a two-part body (small carapace, big abdomen).
- Widow: glossy blue-black ball abdomen with red marks; long thin knobbed legs; a cluster of glowing red eyes; fangs.
- Lurker: lime tufts of thick spikes at every joint, dark legs between, black hooked tips; cream-and-olive banded
  abdomen; spines down the back; pale fangs.

## Colours
- Widow: blue-black main, cold blue-violet highlight, blood-red accent. Variants: pale lilac (tomb/pygmy), green-red (recluse).
- Lurker: lime main, dark brown-olive legs, cream bands, black-violet claws. Variants: burnt orange (darkfang), bone grey (stalkers).

## Base (scored 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
1. Quaternius Easy Enemy Spider (easy_enemy/glb/Spider.glb): 5, 4, 5, 4 (Idle, Walk, Attack, Jump, Death), 1, 1, 2 = 22. **Chosen.**
2. Quaternius Ultimate Monsters / Animals: no spider in our packs.
3. KayKit: no spider or eight-legged rig (KayKit fails on body plan).
Kept the rig and five clips; all-new mesh (the source mesh is chibi).

## Poses
Idle sway, scuttle walk, rear-up lunge (attack), hop (hurt), flip on its back with legs curled (death: classic).

## Familiarity and originality
Anyone knows a giant spider. Original: our own shapes, palettes and names (Shadeweb Widow, Thornleg Lurker); no
Blizzard meshes or textures.
