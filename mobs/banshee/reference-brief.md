# Banshee: reference brief (Mournveil Wailer, Mournveil Shrieker)

## Sources actually opened
- warcraft.wiki.gg (via WebFetch): `Banshee`, `Category:Banshees` (144 pages), `Wailing Banshee` (Stratholme; Anti-Magic Shield, Banshee Curse), `Hate Shrieker` (Corin's Crossing, Eastern Plaguelands; Banshee Curse, Deafening Screech).
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia), 30 files (below). Not committed (Blizzard's); census sheet in project files `banshee/census.png`.
- Not opened: Wowhead and model viewers (outside the network allowlist).

## Vanilla zones, faction, type
Undead (Scourge), female. Tirisfal Glades (Lost Soul), Eastern/Western Plaguelands (Hate Shrieker, Tormented Spirit, Forlorn Spirit), Stratholme (Wailing Banshee, Shrieking Banshee, Baroness Anastari), Hillsbrad/Alterac (Nissa Agamand, Blind Mary), Darkshore/Azshara (Highborne spirits). In game: the haunted woods (Tirisfal/Silverpine/Duskwood country).

## Features that must survive at phone distance
1. A great upswept mane, rising off the head like a flame (the single strongest read).
2. No legs: a long gown flaring to the ground in tattered points, floating.
3. Long swept elf ears.
4. Pale corpse skin (blue-white or grey-blue), glowing eyes.
5. Long hanging bell sleeves, long clawed fingers held forward.
6. A belt with a jewelled clasp at the waist; a plunging bodice.
7. Translucency / a glow fading out at the hem.

## Silhouette
Head small under a tall mane (the mane about as tall again as the head); narrow shoulders, thin arms with heavy hanging sleeves; a wasp waist flaring into a wide bell of a gown, its hem the widest point; hands with spread claws.

## Colours
- Wailer: blue-white skin; icy blue hair white at the tips; white-lavender gown; silver trim; blue gem; cold cyan glow at the hem.
- Shrieker: grey-blue skin; crimson hair; black gown over a blood-red underskirt; tarnished gold trim; red gem.

## Census (30 images)
| Image | Look | Role |
|---|---|---|
| Lost_Soul | pale lavender gown, violet hair | base (pale wailer) |
| Tormented_Spirit | white gown, blue hair | base (pale wailer) |
| Forlorn_Spirit | lilac gown, blue hair | base (pale wailer) |
| Forgotten_Wailer | blue-white gown | base (pale wailer) |
| Tormented_Wailer | grey-white gown, red hair | base (pale wailer) |
| Anguished_Soul | grey-blue | base (pale wailer) |
| Banshee_(Hyjal) | white gown, blue hair | base (pale wailer) |
| Death_Singer | cream gown, white hair | base (pale wailer) |
| Blind_Mary | cream gown, white hair | named (pale wailer) |
| Remorseful_Highborne | white, green-tinged | pale wailer (Highborne) |
| Wailing_Highborne | white, glowing hem | pale wailer (Highborne) |
| Highborne_Apparition | translucent, glowing hem | pale wailer (Highborne) |
| Cursed_Highborne | lilac gown, glowing hem | pale wailer (Highborne) |
| Howling_Banshee | olive gown, shadow aura | pale wailer |
| Banshee (WC3 art) | white, wild hair | pale wailer |
| Lady_Sylvanas_Windrunner | living ranger | not a banshee form (skipped) |
| Hate_Shrieker | black gown over red, white hair | shrieker |
| Wailing_Banshee | black-red gown, green hair | shrieker |
| Shrieking_Banshee | black-red, red hair | shrieker |
| Shrieking_Terror | black-crimson, green hair | shrieker |
| Wailing_Ancestor | black gown, red hair | shrieker |
| Vengeful_Highborne | black-red, red hair | shrieker |
| Banshee_Soulclaimer | black-red, black hair | shrieker |
| Soul_Weaver | navy gown, blue hair | shrieker |
| Eldreth_Spirit | navy-black gown, blue hair | shrieker |
| Anguished_Highborne | purple skin, purple gown, green hair | Highborne (purple) |
| Nissa_Agamand | purple, green hair | Highborne-style (named) |
| Baroness_Anastari | crimson, green hair | boss |
| Wailer | purple gown, blue hair | Highborne (purple) |

Counts: pale wailers ~16, dark shriekers ~9, purple Highborne ~4, boss ~1. Every one is the same floating, clawed caster body; they differ in gown and hair.

**Core:** Wailer (the commonest look, close in with claws) and Shrieker (the Stratholme/Plaguelands look, second commonest; casts). **Extras:** Baroness (boss); Highborne spirits already have their own row (Night elf (highborne ghost)); the old Ghost / Wraith row stays as an extra.

## Base choice
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | Little new geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Rogue (female, slim) | 4 | 4 | 5 | 5 | 5 | 2 | 3 | 28 |
| KayKit Mage (robe) | 3 | 3 | 5 | 5 | 4 | 2 | 3 | 25 |
| Quaternius ghost (Ultimate Monsters) | 2 | 2 | 2 | 3 | 1 | 1 | 2 | 13 |
Rogue wins: female, slim, and the Knight's clip library (claws: Dualwield_Melee_Attack_Slice; casting: Spellcast_Shoot). Her legs are set aside: the gown hides the floating lower body.

## Poses and animations
Idle hovering with claws forward; a two-claw rake (wailer); a raised-hands cast (shrieker); hit; death (falls back, gown fanned).

## Familiar to non-WoW players
Yes: a long-haired screaming ghost woman in a trailing gown reads as "banshee" anywhere.

## Kept original
Our own names (Mournveil), our own palette pairing, a smooth stylised metaball mane rather than WoW's hair cards, no skull belt crest copied; a new mesh throughout (no Blizzard assets).
