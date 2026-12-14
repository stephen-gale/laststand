# Leper gnome: reference brief (2026-12-14)

Family row: `Gnome / leper gnome` (rank 53), now `Leper gnome (scrapper)` and `Leper gnome (sparkwright)`, with two
extras on the mob list. Built by `scripts/blender/gnome.py` and `gnome_caster.py`.

## Sources opened
- warcraft.wiki.gg (through WebFetch): `Leper_Gnome` (appearance, history, named leper gnomes), `Gnomeregan_(instance)`
  (every Classic encounter: Launch Bay's Leprous Assistant, Defender and Technician; Engineering Labs' Leprous
  Machinesmith; the mech bosses).
- Web search result text: Leprous Machinesmith, Irradiated Technician, Crazed Leper Gnome, wowclassicdb faction 53.
- Images: the wiki's image host (static.wikia.nocookie.net/wowpedia/images), 30 files, sheeted and looked at
  (census sheet in the project files, `gnome/census.png`; not committed: Blizzard's). Files: Leprous_Technician.jpg,
  Leprous_Machinesmith.jpg, Leprous_Defender.jpg, Leprous_Assistant.jpg, Leper_Gnome.jpg, Crazed_Leper_Gnome.jpg,
  LeperGnome.png, Leper_gnome.png, Leper_GnomeHS.jpg, Irradiated_Technician.jpg, Razlo_Crushcog.jpg, Gibblewilt.jpg,
  Mekgineer_Thermaplugg.jpg, Commander_Boltcog.jpg, Plugger_Spazzring.jpg, Mekgineer_Steamrigger.jpg,
  Twizzleflux_the_Insane.jpg, Gerenzo_Wrenchwhistle.jpg, Haggle.jpg, Jennings.jpg, Holdout_Technician.jpg,
  Telzo_Sparkspanner.jpg, Apprentice_Crispin.jpg, Ganoosh.jpg, Gnome.jpg (2003 concept art), Dark_Iron_Agent.jpg,
  Gnomeregan_Entrance.jpg, Gnomeregan_loading_screen.jpg, Toxic_Airfield.jpg, Electrocutioner_6000.jpg.
- Not reachable: wowhead.com, wowpedia.fandom.com pages (outside the network allowlist).

## Where and what
Humanoids (gnomes), hostile. Classic: Gnomeregan (levels 24 to 33) and outside it in Dun Morogh (the Toxic Airfield,
Iceflow Lake): Leper Gnome (level 7 to 9) near the entrance. Gnomes irradiated when Gnomeregan was flooded with
radiation, driven mad, serving Thermaplugg. So in Questfall: **the snowfields** (our Dun Morogh).

## Must survive at phone distance
1. Small: a gnome comes up to a human's chest; a big head on a short body.
2. Huge pointed ears sticking out sideways.
3. A big bulbous nose.
4. Sickly yellow-green skin, blotched (gangrenous sores).
5. Goggles over the eyes, glowing radioactive green (the scrapper) or red (the machinesmith).
6. Wild, sparse hair: tufts on a bald crown.
7. Engineer's clothes: vest or apron, straps, belts, big boots and gloves.
8. A tool for a weapon (spanner, wrench); the caster's sparks from a gadget.

## Silhouette
Head: wide, domed and bald, ears out like wings, nose forward. Shoulders narrow and thin arms (emaciated), big hands.
Legs short, boots big. No tail, wings or horns. Posture upright, a little slouched; weapon one-handed.

## Colours
Main: sickly yellow-green skin (olive in shadow, pale chartreuse in light). Supporting: grimy off-white shirt, dark
brown leather, charcoal trousers (scrapper); grey shirt, rust-red leather apron, black gloves (sparkwright).
Accent: radioactive green lenses, brass rims; the sparkwright's red lenses and orange-red beard, blue-white spark.

## Variant census
| Image | Role |
|---|---|
| Leper Gnome (Dun Morogh) | base melee: knife, tunic, dark hair |
| Leprous Technician | base melee: knife, white shirt, black vest, goggles, grey moustache |
| Leprous Assistant | base (unarmed helper): overalls, sunglasses, white beard |
| LeperGnome / Leper_gnome / Leper_GnomeHS (art) | base melee: vest, dagger and buckler |
| Leprous Machinesmith | engineer caster: huge red beard, red goggles, red apron |
| Plugger Spazzring | caster look: red wizard hat and coat (a barkeep, named) |
| Leprous Defender / Crazed Leper Gnome / Irradiated Technician | armoured melee: radiation suit with a green-glass dome helmet |
| Commander Boltcog / Razlo Crushcog | named commanders in mechs (spider tank, war suit) |
| Mekgineer Thermaplugg / Steamrigger / Twizzleflux | bosses in big mech suits |
| Gibblewilt, Haggle, Jennings, Crispin, Ganoosh, Gerenzo, Telzo | named NPCs: base gnomes in robes, hoods, vests |
| Holdout Technician (healthy gnome, friendly) | the unafflicted look, for comparison: spiky hair, goggles |
| Gnome concept art | armoured engineer with gadgets on its back |
| Dark Iron Agent | a related family met in Gnomeregan (dwarves: their own row) |

Roles found: base melee, engineer caster, rad-suited defender, mech-suit boss. Rows: `Leper gnome (scrapper)` core
(built), `Leper gnome (sparkwright)` core (built), `Leper gnome (rad-suit defender)` core (Steve's call, built as the
Leper Gnome Radguard by gnome_defender.py from Leprous_Defender.jpg, Crazed_Leper_Gnome.jpg and Irradiated_Technician.jpg), `Leper gnome (mech-suit
boss)` extra. Mechanical families (mechano-strider / spider tank, clockwork gnome / alarm-o-bot) already have rows.
Core: the scrapper and the sparkwright (the commonest Gnomeregan leper gnomes are the knife-and-vest technicians;
the machinesmith is the iconic engineer, and a melee plus caster gives the gangs some play).

## Poses and animations
Idle, run, a one-handed overhead chop with the spanner (scrapper); the Spellcast_Shoot thrust of the rod (sparkwright);
hit, death. All from the KayKit Adventurers' library.

## Familiarity
Anyone knows "a mad little goblin-gnome tinkerer in goggles with a spanner". Non-WoW players read a green gremlin-gnome;
the goggles and tools say gnome and engineer.

## Kept original
Our own names (Scrapper, Sparkwright), our own spanner and coil-wound spark rod (Classic's have knives), our own
outfits and palette; no Blizzard meshes, textures or icons.

## Base choice
| Base | Body plan | Proportions | Rig | Anims | Parts | Props | Little new geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Barbarian | 5 | 5 (stocky, big head, beard) | 5 | 5 | 4 | 3 | 4 | 31 |
| KayKit Rogue (CSV's pick) | 5 | 3 (female, slim, no beard) | 5 | 5 | 4 | 3 | 3 | 28 |
| KayKit Knight | 5 | 4 | 5 | 5 | 3 (helmet) | 2 | 3 | 27 |

The Barbarian won: male, stocky, a beard to split off and give back to the Machinesmith-style caster, and the KayKit
chibi proportions already put a gnome's big head on a short body. Built at HEIGHT 1.2 in game (knight 1.9).
