# Gnoll: reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Gnolls (via WebFetch: physiology, clans, roles) and vanilla-wow-archive.fandom.com/wiki/Gnoll
  (clans by zone; alphas, brutes, mystics, shamans).
- 52 wiki images from Wowpedia's image host (`static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<file>`), sheeted and
  compared against every render. Not committed (Blizzard's). Classic in-game screenshots:
  Riverpaw_Gnoll, Riverpaw_Outrunner, Riverpaw_Bandit, Riverpaw_Miner, Riverpaw_Mongrel, Riverpaw_Runt, Riverpaw_Scout,
  Riverpaw_Overseer, Riverpaw_Taskmaster, Riverpaw_Brute, Riverpaw_Mystic, Riverpaw_Herbalist, Riverpaw_Shaman,
  Redridge_Drudger, Redridge_Poacher, Redridge_Mongrel, Redridge_Basher, Redridge_Thrasher, Redridge_Alpha,
  Redridge_Mystic, Mosshide_Gnoll, Mosshide_Mongrel, Mosshide_Mystic, Mosshide_Mistweaver, Shadowhide_Gnoll,
  Shadowhide_Assassin, Shadowhide_Warrior, Shadowhide_Brute, Shadowhide_Darkweaver, Shadowhide_Slayer,
  Rabid_Shadowhide_Gnoll, Wildpaw_Gnoll, Wildpaw_Brute, Wildpaw_Mystic, Woodpaw_Alpha, Palemane_Tanner,
  Palemane_Poacher, Palemane_Skinner, Mudsnout_Gnoll, Mudsnout_Shaman, Rot_Hide_Gnoll, Rot_Hide_Savage,
  Rot_Hide_Mongrel, Rot_Hide_Brute, Rot_Hide_Mystic, Rot_Hide_Plague_Weaver, Hogger. Official art: Gnoll.png (WC3-style
  portrait), Gnoll_art_book.jpg, Gnollart.jpeg (concept sketches), Hogger_TCG.jpg (TCG art: pose ideas only).
- Not reachable: wowhead.com, wowpedia.fandom.com pages (blocked by the network; their images came via the image host).

## Where and what
Humanoid. Vanilla: Elwynn and Westfall (Riverpaw), Redridge (Redridge, Shadowhide), Wetlands (Mosshide), Hillsbrad
(Mudsnout), Tirisfal (Rot Hide), Alterac Valley (Wildpaw), Mulgore (Palemane), Feralas (Woodpaw), Desolace, Badlands.
Hostile to all. In Questfall: Gloomwood (the Elwynn-like forest), in packs.

## Must survive at phone distance
1. Deep hunch: the head hangs low and forward, at shoulder height.
2. A great spotted hump over the shoulders that rises above the head.
3. A tall, stiff, near-black mohawk mane from the brow down over the hump.
4. A short, deep, blunt muzzle in a dark mask; black nose.
5. A wide grin running far back along the jaw, packed with yellowed teeth top and bottom.
6. Small, close-set yellow eyes; round-tipped ears sticking out sideways.
7. Big paws and forearms (bracers), big pale feet, striped shanks (digitigrade look).
8. Ragged kilt/shorts, a big square belt buckle, a chest strap; a crude cleaver, axe or club.

## Silhouette
Head low in front of a high hump; shoulders broad; arms long, fists big; legs short and bowed; feet large. Mane is the
top line. Brutes: big pauldrons and a huge weapon widen the shoulders. Mystics: hood plus feathers make a wide head.

## Colour
Main: ochre / tan fur with dark brown leopard spots (Riverpaw, Redridge), cream belly. Supporting: near-black mane,
dark brown-black muzzle, dark leather. Accent: mustard rags (Riverpaw), yellow eyes, ivory teeth, red armbands.
Clan palettes: blue-grey (Shadowhide, Palemane, Wildpaw, Mudsnout), green-grey (Mosshide, Woodpaw), slate (Rot Hide).

## Variant census (52 named mobs, roles read from gear)
- Grunt (cleaver/axe/club, light gear): Riverpaw Gnoll/Outrunner/Bandit/Miner/Scout, Redridge Drudger/Poacher,
  Shadowhide Gnoll/Assassin/Slayer, Wildpaw Gnoll, Rot Hide Gnoll/Savage, Mosshide Gnoll, Palemane Tanner/Poacher,
  Mudsnout Gnoll. -> **Gnoll Scavenger** (built).
- Caster (robe, hood, feathers, skulls, staff): Riverpaw Mystic/Herbalist/Shaman, Redridge Mystic, Mosshide
  Mystic/Mistweaver, Shadowhide Darkweaver, Wildpaw Mystic, Rot Hide Mystic/Plague Weaver, Mudsnout Shaman.
  -> **Gnoll Spirithowler** (built; lightning, after the Riverpaw Shaman's). Darkweaver / Plague Weaver are the same
  model in darker robes: a colour variant if wanted.
- Brute (heavy iron, spikes, maul/mace/shield): Riverpaw Brute, Redridge Basher/Thrasher, Shadowhide Brute/Warrior,
  Wildpaw Brute, Rot Hide Brute, Palemane Skinner. -> **Gnoll Mauler** (built).
- Elite / leader (bigger, plate, sword or cleaver): Redridge Alpha, Woodpaw Alpha, Riverpaw Overseer/Taskmaster,
  Hogger. -> Gnoll (alpha) row, to do.
- Runt (small, weak, in numbers): Riverpaw Runt, Riverpaw/Redridge/Mosshide/Rot Hide Mongrels -> Gnoll (runt), to do.
- Archer / skirmisher: no bows in Classic's gnolls (poachers carry knives); WC3 had bow-carrying Poachers and
  Assassins -> Gnoll (poacher) row, to do.
Colour variants built (atlases on this branch): variant-a slate blue (Shadowhide-like), variant-b moss grey (Mosshide).

## Poses and animation
Idle hunched, weight forward; a cackling, chopping overhead swing; casters thrust the staff. KayKit clips used: Idle,
Running_A, 1H_Melee_Attack_Chop (scavenger), Spellcast_Shoot (spirithowler), 2H_Melee_Attack_Chop (mauler), Hit_A,
Death_A. All exist on the Barbarian's rig; none missing.

## Familiarity to non-WoW players
Very high: a hyena-man (D&D's gnoll) reads at once from the spotted hump, the mane and the grin.

## Kept original
Own geometry throughout (no Blizzard mesh or texture); our own names (Scavenger, Spirithowler, Mauler); palette and
props generic (cleaver, maul, storm orb); the hood, skulls and feathers arranged our own way.

## Base choice (1-5: body plan, proportions, rig, animations, swappable parts, props, little new geometry)
- KayKit Barbarian: 5, 4, 5, 5, 5, 4, 3 = 31. Chest strap, square-buckled belt and bracers match the screenshots. **Chosen.**
- KayKit Rogue: 5, 3, 5, 5, 4, 2, 3 = 27 (the kobold's base; slighter, no strap or buckle).
- Quaternius (none with a hunched biped hyena body plan; a wolf/quadruped would need a new rig): 2, 2, 1, 2, 1, 1, 1 = 10.

## Build numbers
Scavenger 5,836 triangles, Spirithowler 6,876, Mauler 6,528; one 1024 atlas each (plus the spirithowler's glow
material); 41 bones, 76 clips in the source GLBs, 5 kept in game.
