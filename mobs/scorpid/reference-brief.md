# Scorpid: reference brief

Built 2026-12-14 as the **Sandsting Scorpid** (EnemyType `scorpid`), the desert's scorpids. Script: `scripts/blender/scorpid.py`.

## Sources actually opened
- warcraft.wiki.gg/wiki/scorpid and Category:Scorpids (read through WebFetch: the family, its named mobs and zones).
- warcrafttavern.com Black Scorpids page (which Classic mobs share the black-and-red skin).
- 46 wiki images from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...), sheeted and looked at
  (project files scorpid/census-*.jpg). Not committed (Blizzard's). Wowhead and model viewers not reachable here.

## Vanilla
Beasts. Durotar (Scorpid Worker, Venomtail, Clattering, Sarkoth, Death Flayer), Tanaris (Dunestalker, Tail Lasher,
Hunter, Reaver, Scorpitar, Gargantapid), Silithus (Stonelash Scorpid/Pincer/Flayer, Krellack, Deathclasp, Toxx),
Desolace (Scorpashi Snapper/Lasher/Venomlash), Blasted Lands (Scorpok Stinger), Badlands (Blackshell, Serkett),
Burning Steppes/Searing Gorge (Firetail, Deathlash, Scorpoxx, Snips), Thousand Needles (Scorpid Terror, Vile Sting,
Venomclaw, The Barbed Horror).

## Must survive at phone distance
1. Huge flat pincers, as wide as the body, resting on the ground in front, toothed inner edges, dark tips.
2. A thick segmented tail rising straight up from the back and curling forward over it.
3. A big pale bulb at the tail's end with a hooked sting.
4. A broad, flat carapace with a dark branching ("tree") mark down its middle.
5. Two tall horn spikes at the carapace's front corners.
6. Spotted skin (round dark spots), lighter on top.
7. A low body on short thin legs; a fanged little face with small eyes.

## Silhouette
Low and wide; the tail is the only tall thing (about twice the body's height). Pincers forward-and-in, elbows raised.

## Colours
Main (Tanaris dunestalkers, our desert): lilac-pink shell, plum spots, near-black mark, pale lavender horns going
violet at the tips, a pale bulb, blue eyes. Variants (textures on the models branch, unwired): a = yellow leopard
(Scorpashi, Sand Scorpid), b = black with red spots (Sarkoth, Krellack, Scorpid Terror).

## Census (one line per image)
| Image | Role |
|---|---|
| Scorpid_Worker, Venomtail_Scorpid, Clattering_Scorpid, Scorpid_Reaver, Scorpid_Hunter, Scorpid_Dunestalker, Scorpid_Tail_Lasher, Scorpid_Terror, Stonelash_Scorpid, Stonelash_Pincer, Stonelash_Flayer, Scorpashi_Snapper, Scorpashi_Lasher, Scorpashi_Venomlash, Scorpok_Stinger, Firetail_Scorpid, Deathlash_Scorpid, Corrupted_Scorpid, Venomlash_Scorpid, Scorpid_Cliffcrawler, Scorpid_Duneburrower, Sand_Scorpid, Rocktail_Scorpid, Venomtip_Scorpid, Durotar_Scorpion, Scorpid_Skitterer, Scorpid_Bonecrawler | base form (skins only) |
| Sarkoth, Death_Flayer, Krellack, Toxx, Scorpitar, Clack_the_Reaver, Blackshell_the_Impenetrable, Serkett, Scorpoxx, Snips, Vile_Sting, Venomclaw, The_Barbed_Horror | named rares: base form, own skins |
| Deathclasp, Gargantapid | giant elite / boss: the same model drawn big |
| Armored_Scorpid, Scorpid_Hatchling, Deathstrike | later-expansion models (not Classic) |
| Scorpid | official art (orc beside a black-and-red scorpid) |

Counts: base form ~40 of 43 Classic images (incl. rares); giant 2. **Core: the base form only** (Classic scorpids
are one model in many skins, like the raptors and bears). **Extra: Scorpid (giant).** No casters or other roles.

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Quaternius Easy Enemy Spider (models branch easy_enemy/glb/Spider.glb): 5,3,5,4,2,1,2 = 22. Eight limbs with an
  attack that lifts the front pair: the front pair become the pincers, the other six the legs. Chosen.
- Quaternius Crab (not in our packs): not available.
- KayKit: no arthropod at all (fails on body plan).
The rig's legs are shrunk (uniformly, toward the ground under each hip) so the clips pose them the same, only lower;
a new six-bone tail is keyed into every clip. Clips kept: Idle, Walk, Attack, Jump (as Hit), Death.

## Poses
Idle: tail sways. Walk: tail bobs. Attack: pincers rise (the spider's attack), the tail cocks back and whips the
sting over the head at the bite. Hit: flinch. Death: the spider's roll onto its back, the tail falling open.

## Familiarity and originality
Anyone knows a scorpion at once. Original: our own mesh, palette, spot pattern and name; no Blizzard textures.
