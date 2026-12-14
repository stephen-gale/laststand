# Bat: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Bat (read through WebFetch: the named bats and the page's image files).
- Wiki image host (static.wikia.nocookie.net/wowpedia), 28 images downloaded and sheeted (project files `bat/census.jpg`):
  Duskbat.jpg, Duskbat_HS.jpg, Mangy_Duskbat.jpg, Greater_Duskbat.jpg, Vampiric_Duskbat.jpg, Fangor.jpg,
  Ressan_the_Needler.jpg, Kree.jpg, Plaguebat.jpg, Noxious_Plaguebat.jpg, Monstrous_Plaguebat.jpg, Duskwing.jpg,
  Bloodseeker_Bat.jpg, Blood_Seeker.jpg, Gurubashi_Bat_Rider.jpg, Jeklik.jpg, High_Priestess_Jeklik.jpg,
  Groyat,_the_Blind_Hunter.jpg, Blind_Hunter.jpg, Kraul_Bat.jpg, Vile_Bat.jpg, Cave_Bat.jpg, Dire_Bat.jpg,
  Bat_(critter).jpg, Bat_HS.jpg, Snubnose.jpg, Armored_Bloodwing.jpg, Hir'eek_HS.jpg. (Blizzard's images: not
  committed; names listed only.)
- Not reachable here: wowhead, wowpedia.fandom.com pages (network allowlist). Search results text only.

## Vanilla zones, faction, type
Beasts. Tirisfal Glades and Silverpine (duskbats, Fangor, Ressan, Kree), Duskwood, the Plaguelands (plaguebats,
Duskwing), Razorfen Kraul (blind cave bats, Groyat), Zul'Gurub (bloodseeker bats, bat riders, Jeklik), caves.
Hostile, in flocks.

## Features that must survive at phone distance
1. Huge leathery wings held high in a V, finger bones fanning out from the wrist, the trailing edge scalloped.
2. A big hooked thumb claw standing up off each wrist.
3. Tall pointed ears, cupped forward, set out to the sides of a big broad head.
4. A short upturned pug snout with flared nostrils.
5. A mouth gaping in a screech: two long upper fangs, two lower, a red inside.
6. Small dark eyes under a heavy brow.
7. A short stocky furry body with a dark shaggy mane round the neck and chest.
8. Thin hind legs dangling, hooked claws.
9. Always on the wing: it hovers, bobbing with each beat.

## Silhouette
Head: big, round-backed, ears as tall as the head again. Shoulders: wing roots high on the chest. Wings: span about
three times the body's height, wrists above the head. Legs: thin, dangling. No visible tail. Posture: body upright and
tilted forward a little, head up.

## Colours
Main: russet brown fur. Supporting: wine-brown membranes, dark bones, near-black/dark-brown mane. Accent: dusky pink
skin (inner ears, snout), ivory fangs, red mouth.

## Variants
- Colour variants (same model): brown/red duskbats (most: ~13 of the census), pale grey with pink wings (plaguebats,
  the Kraul's blind bats, ~7), black/dark (vile and cave bats, ~4), blood red (vampiric, bloodseekers).
- Role variants: bat rider (a troll riding the bat: Gurubashi Bat Rider), the bat-woman boss (Jeklik, Hir'eek:
  a troll in bat form, a boss), later expansions' dire and armoured bats (not Classic).

## Census
| Image | Role |
|---|---|
| Duskbat, Duskbat_HS, Mangy Duskbat, Greater Duskbat, Vampiric Duskbat, Fangor, Ressan, Kree, Duskwing, Bloodseeker Bat, Blood Seeker, Bat (critter), Bat_HS, Cave Bat, Vile Bat | base bat (brown/red/black skins) |
| Plaguebat, Noxious Plaguebat, Monstrous Plaguebat, Groyat, Blind Hunter, Kraul Bat | base bat, pale skin (bigger ones among them) |
| Gurubashi Bat Rider, Snubnose | rider on a bat (extra) |
| Jeklik, High Priestess Jeklik, Hir'eek_HS | boss in bat form (not a bat mob) |
| Dire Bat, Armored Bloodwing | later expansions |

Core forms (by count): the bat (brown, ~15) and the pale bat (~6), the same model in two palettes, the pale one
bigger (as the Monstrous Plaguebat and Groyat). Extra: bat rider (row in mobs.csv).

## Base choice
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | Little new geo | Total |
|---|---|---|---|---|---|---|---|---|
| Easy Animated Enemy Pack bat (the old cave bat) | 3 | 1 | 3 | 3 | 1 | 1 | 4 | 16 |
| Quaternius Ultimate Monsters dragon (chibi flyer) | 2 | 1 | 2 | 3 | 1 | 1 | 2 | 12 |
| New geometry on a rig of its own (vulture's approach, dragon kit wings, bear's metaball skin) | 5 | 5 | 4 | 4 | 4 | 3 | 1 | 26 |
KayKit has no flying body. The enemy pack's bat is a round chibi ball with paddle wings (it was the old non-WoW bat),
so the bat is new geometry on its own rig, its clips keyed in-script.

## Poses and animations
Hover (two beats a loop, fingers folding on the upstroke), fly (leaning in), bite (rear back wings high, lunge, snap at
half way), hit (knocked back, head thrown back screeching), death (drops, falls onto its back, wings open).

## Familiarity outside WoW
Anyone knows a giant bat at once: the wings, ears and fangs carry it.

## Kept original
Our own proportions, palette and face (pug snout, mane, ears built here), our own names (Gloomfang Bat, Pallid
Nightwing), no Blizzard textures or meshes.
