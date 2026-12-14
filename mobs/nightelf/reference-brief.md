# Night elves: reference brief (2026-12-14)

Steve: every Vanilla playable race as enemy mobs, a thread each. This is the night elves.

## Sources actually opened
- warcraft.wiki.gg (through WebFetch; bash is blocked): `Night_elf`, `Sentinels`, `Druid_of_the_Fang_(mob)` (Classic
  abilities: Druid's Slumber, Healing Touch, Lightning Bolt, Serpent Form; Wailing Caverns, level 8 to 30, elite).
- Wiki images, downloaded from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/<md5>/...), put on one
  census sheet and looked at (`census.png`, in project files `nightelf/`). Not committed (they're Blizzard's):
  Astranaar_Sentinel.jpg, Darnassus_Sentinel.jpg, Teldrassil_Sentinel.jpg, Silverwing_Sentinel.jpg,
  Silverwing_Warrior.jpg, Silverwing_Elite.jpg, Sentinel.jpg, Sentinel_Huntress.png, Sentinel_Amarassan.jpg,
  Sentinel_Glynda_Nal'Shea.jpg, Shandris_Feathermoon.jpg, Raene_Wolfrunner.jpg, Druid_of_the_Fang_(mob).jpg,
  Lord_Cobrahn.jpg, Lady_Anacondra.jpg, Lord_Pythas.jpg, Lord_Serpentis.jpg, Naralex.jpg, Druid_of_the_Claw.jpg,
  Druid_of_the_Talon.jpg, Moonglade_Warden.jpg, Dark_Strand_Fanatic.jpg, Dark_Strand_Adept.jpg,
  Dark_Strand_Voidcaller.jpg, Dark_Strand_Cultist.jpg, Dark_Strand_Enforcer.jpg, Dark_Strand_Excavator.jpg,
  Highborne_Apparition.jpg, Lingering_Highborne.jpg, Highborne_Lichling.jpg, Highborne_Summoner.jpg,
  Shen'dralar_Ancient.jpg, Ilyenia_Moonfire.jpg, Priestess_of_Elune.jpg, Sister_Aquinne.jpg, Rellian_Greenspyre.jpg,
  Twilight_Disciple.jpg, Darnassian_Protector.jpg, Warden.jpg (concept art).
- Wowhead and the Blizzard sites are outside the network allowlist: not opened.

## Where, who, what
Kalimdor's north: Teldrassil, Darkshore, Ashenvale, Felwood, Moonglade, Feralas, Azshara; Wailing Caverns (the Druids
of the Fang), Dire Maul (Highborne), Warsong Gulch (Silverwing Sentinels). Humanoids. Hostile to Horde players
(Sentinels) or to all (Druids of the Fang, the Dark Strand cult, the Highborne dead).

## Features that must survive at phone distance
1. Long ears swept up and back, far past the head.
2. Violet skin (lavender to plum), never human pink.
3. Glowing silver-white eyes, no pupils.
4. Hair in teal, blue or green (Sentinels teal or indigo, the Fang druids green).
5. Tall and lean (7 to 8 feet): drawn taller than the knight.
6. Sentinels: silver breastplate, huge swept pauldrons with upturned fins, striped violet leggings, a crescent glaive.
7. Fang druids: ochre and violet snakeskin leather, bare arms, lightning crackling in the hand.

## Silhouette
Head: narrow face, ears out like horns. Shoulders: Sentinels' pauldrons broad and finned, wider than the hips. Limbs:
long and slim. Weapon: a crescent blade curving up from the fist. Druid: spiky swept hair, a cobra-hood mantle
framing the head (our addition, for the serpent cult at a glance), a glowing orb.

## Colours
Main: violet (skin and cloth). Supporting: deep plum and steel silver (Sentinel), ochre leather (druid). Accent: teal
or green hair, gold crescent, white-blue glow (eyes, lightning).

## Variant census (39 images)
| Image | Role |
|---|---|
| Astranaar / Darnassus / Teldrassil / Silverwing Sentinel, Sentinel, Sentinel Huntress, Amarassan, Glynda Nal'Shea, Shandris, Raene Wolfrunner | melee: the Sentinel (glaive, silver plate) |
| Silverwing Warrior | melee: Sentinel with a sword |
| Silverwing Elite | elite melee: Sentinel |
| Druid of the Fang | caster (lightning in hand, snakeskin leather) |
| Lady Anacondra | caster boss (lightning) |
| Lord Cobrahn, Lord Pythas, Lord Serpentis | elite / boss: fang lords (claws, big axe) |
| Naralex | named NPC (sleeping druid) |
| Druid of the Claw, Moonglade Warden | brute druids (bear) |
| Druid of the Talon | bird form (a creature, not an elf model) |
| Dark Strand Fanatic, Cultist, Enforcer, Excavator | melee cultists (black and violet) |
| Dark Strand Adept, Voidcaller | shadow casters (voidwalker beside) |
| Highborne Apparition, Lingering Highborne, Highborne Lichling | ghosts (caster) |
| Highborne Summoner, Shen'dralar Ancient | arcane casters (gold silk robes) |
| Ilyenia Moonfire, Priestess of Elune, Sister Aquinne | friendly casters (priestess robes) |
| Rellian Greenspyre | friendly NPC |
| Twilight Disciple | not a night elf (Twilight cult) |
| Darnassian Protector | related family: treant (own row, Treant / ancient) |
| Warden | concept art (the Wardens: later lore, not Classic) |

Roles: melee (Sentinel), caster (Fang druid), ghost caster (Highborne), cultist, brute druid (claw), elite and bosses
(Silverwing elite, fang lords), arcane caster (Highborne summoner). Each has a row in docs/mobs.csv.

**Core forms** (commonplace and iconic in Classic): the **Sentinel** (melee) and the **Druid of the Fang** (caster).
The rest are extras.

## Poses and animation
Sentinel: quick diagonal glaive slash (`1H_Melee_Attack_Slice_Diagonal`), light run. Druid: cast forward
(`Spellcast_Shoot`, the `lightning` shot), as Lightning Bolt.

## Familiarity
Anyone knows "dark elf warrior in silver armour" and "druid with lightning" at a glance; the long ears and violet skin
say night elf to WoW players.

## Kept original
Our names (Nightwood Sentinel, Nightwood Fangcaller); our own glaive (a crescent sickle, not the three-bladed moon
glaive), breastplate crescent, pauldron fins and belt skirt; the druid's cobra-hood mantle and fang pauldrons are our
own design. No Blizzard textures or meshes: KayKit's Rogue and Knight repainted, new low-poly parts.

## Base choice (score 1 to 5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Rogue (Sentinel) | 5 5 5 5 4 3 4 | 31 |
| KayKit Knight (druid; a man, as the references) | 5 4 5 5 4 2 4 | 29 |
| KayKit Mage (druid) | 5 4 5 5 3 3 2 (robe and hat to undo; the druids wear leather) | 27 |
KayKit wins (humanoids on the Knight's rig share every clip). No Quaternius needed.
