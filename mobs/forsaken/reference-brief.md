# Gravebound (Forsaken): reference brief

The game's own take on Classic WoW's free undead (the Forsaken): risen humans, gaunt and rotting, still in the gear
they wore in life. In game: **Gravebound Warden** (`gravewarden`) and **Gravebound Plaguebrewer** (`plaguebrewer`), in
the haunted woods. Built by `scripts/blender/forsaken.py` (main branch).

## Sources opened
- warcraft.wiki.gg/wiki/Forsaken (via WebFetch): appearance (5 to 6 ft, thin, gaunt, decaying skin, unkempt hair,
  stages of decay from fresh to near-mummified, green ichor), the named groups (Deathguard, Deathstalker, Dark
  Ranger, Royal Apothecary Society, Executors, Queensguard).
- Web search results for Forsaken Apothecary, Deathguard, Dark Ranger (Hillsbrad), Silverpine Forest NPCs (Classic).
- wowpedia.fandom.com, warcraft.wiki.gg and Wowhead are blocked in bash here; the images came from the wiki's image host
  (static.wikia.nocookie.net/wowpedia/images/...). Not committed (Blizzard's).

## Census (36 images; sheet: project files `forsaken/census.png`)
| Image | Role |
|---|---|
| Deathguard_Burgess, Deathguard_Dillinger, Deathguard_Elite, Deathguard_Linnea, Deathguard_Saltain | melee guard: pale cowl, violet-grey mail, spiked pauldrons, axe or sword (**warden**, core) |
| Executor_Zygand | executor (elite, mounted) |
| Forsaken_Bodyguard, Forsaken_Warrior (art) | melee (warden) |
| Apothecary, Apothecary_Lydon, Apothecary_Renferrel, Master_Apothecary_Faranell | caster: black and violet robes, vials in hand (**plaguebrewer**, core) |
| Forsaken_Herbalist | apothecary kin (plaguebrewer) |
| Deathstalker_Erland, Deathstalker_Faerleia, Forsaken_Assassin, Forsaken_Infiltrator, Forsaken_Intruder, Forsaken_Thug, Forsaken_Spy, Forsaken_Courier, Forsaken_Scout, Forsaken_Dark_Stalker | rogue: leather, hood, daggers (deathstalker, extra) |
| Dark_Ranger, Dark_Ranger_Velonara | archer: undead elf, bow (dark ranger, extra) |
| Forsaken_Priest, Shadow_Priest_Sarvis, Forsaken_Mage, Forsaken_Seeker | robed shadow caster, mace or staff (shadow priest, extra) |
| High_Executor_Darthalia, Grand_Executor_Mortuus | heavy-armoured commander (executor, extra) |
| Dreadguard | a later-expansion felguard-like guard; not used |
| Undercity_Guardian | abomination (its own mob row) |
| Dark_Caster, Dark_Summoner | Scourge skeleton casters (the skeleton thread) |
| Rotting_Dead | ghoul (the ghoul thread) |

Core forms: the deathguard (melee) and the apothecary (caster), the two most iconic Forsaken looks of Classic.

## Vanilla zones and faction
Tirisfal Glades, Undercity, Silverpine Forest, Hillsbrad Foothills (hostile to the Alliance there), Ashenvale
(intruders), Arathi. Undead (humanoid-ish), Horde. In game: the haunted woods (the Tirisfal/Silverpine/Duskwood kind of
zone), so no new zone.

## Must survive at phone distance
1. Corpse skin: pale grey-green.
2. Glowing yellow eyes.
3. Lips rotted away: a grin of bare teeth over a bony jaw.
4. Gaunt, thin limbs; a slight stoop, head forward.
5. Warden: the pale lavender cowl and heavy shoulder mantle, the violet mail, bone spikes, an axe.
6. Brewer: black robe with violet trim, tall collar, lank black hair, glowing green vials and a flask.

## Silhouette
Warden: a big pale hood-and-mantle mass over a narrow mail body, spikes off the shoulders, a long axe. Brewer: a tall
collar flaring behind the head, a long robe and cloak, a bright green flask in hand. Both stand human-sized (1.85 m),
a little under the knight.

## Colours
Skin (70,82,72)–(206,214,184); bone (220,208,176); eyes (255,210,70) glowing. Warden: mail (46,40,60)–(138,128,160),
tabard violet (40,16,54)–(136,70,168), cowl lavender (96,86,112)–(214,204,226), bronze accents. Brewer: robe
(16,14,22)–(76,66,96), violet bands (58,20,76)–(172,92,204), plague green (56,204,15).

## Variants
Colour: deathguard palettes barely vary (lavender/purple), so no material variants were made. Role: as the census.

## Base choice (1–5: body plan, proportions, rig, clips, swappable parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Knight (warden) | 5 4 5 5 5 3 4 | 31 |
| KayKit Mage + Knight head (brewer) | 5 4 5 5 5 3 4 | 31 |
| KayKit Skeleton Warrior | 4 3 4 4 3 3 3 | 24 (reads as a skeleton: the skeleton thread's) |
| KayKit Rogue Hooded | 5 4 5 5 4 2 3 | 28 (the deathstalker later) |
The humans' own bodies: a Forsaken is a dead human in their old gear, so KayKit's people with corpse parts.

## Poses and clips
Idle, Running_A, Hit_A, Death_A; the warden 1H_Melee_Attack_Chop, the brewer Throw (the flask). All KayKit clips kept.

## Familiarity and originality
Anyone reads "undead soldier" and "plague doctor/alchemist" at once. Our own name (Gravebound), our own cowl, mantle
and axe shapes, vials and flask; no Blizzard models, textures or names.

## Third look (2026-12-14, Steve: "the warden looks like an onion"; casters wanted "more apothecary: long robe and hood, dark green")
- Deathless Warden: the Knight's helm kept, blackened iron with violet trim and crest spikes; iron breastplate; heavy two-plate spiked pauldrons over the lavender shawl; tabard; cleaver-axe.
- Deathless Plaguebrewer: deep dark-green hood (sphere with a face window, draped to the chest), dark-green robe to the ground, bronze belt with three glowing plague vials, a flask in hand.
- Renders: gravewarden/turnaround-v3.png, poses-v3.png; plaguebrewer/turnaround-v3.png, poses-v3.png.

## Deathless Deathstalker (2026-12-14, made core by Steve)
- References (census sheet rows): Deathstalker_Erland, Deathstalker_Faerleia, Forsaken_Assassin, Forsaken_Infiltrator, Forsaken_Intruder, Forsaken_Spy, Forsaken_Scout, Forsaken_Dark_Stalker, Forsaken_Thug, Forsaken_Courier (wiki image host; not committed).
- Must survive at phone distance: a hood round the corpse face, glowing eyes, the bony grin, dark purple-black leathers, studded shoulders and bracers, bare clawed feet, a crouch, two daggers.
- Base scores (body plan, proportions, rig, clips, parts, props, little new geometry): KayKit Rogue 5 5 5 5 4 5 4 (won: slim leathers, both knives, dual-wield clips); Rogue_Hooded 5 4 5 5 3 5 3 (its hood is fused to a female face: no room for the Deathless head); Knight 4 3 5 5 4 2 2.
- Build: forsaken.py stalker. Rogue body and knives (1.25x, skinned to the hand slots), the Knight's head with the Deathless face, close dark-plum cowl (round and close, not a tall point: the warden's pointed hood was called an onion), studded pauldrons, bracers, bone at elbows and knees, claw toes, crouch (spine 14, chest 9, head -13). 7,130 tris, 1 atlas + glow material, 76 clips; the game uses Idle, Running_A, Dualwield_Melee_Attack_Stab, Hit_A, Death_A.
