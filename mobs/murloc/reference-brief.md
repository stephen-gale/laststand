# Murloc: reference brief (2026-12-14)

## Sources opened
- Wiki images from static.wikia.nocookie.net/wowpedia (sheeted together and compared against the renders; not
  committed, they are Blizzard's): Murloc.png (WC3 art), Murloc_Coastrunner.png, Murloc_Flesheater.jpg,
  Murloc_Forager.jpg, Murloc_Hunter.jpg, Murloc_Lurker.jpg, Murloc_Minor_Oracle.png, Murloc_Minor_Tidecaller.jpg,
  Murloc_Netter.png, Murloc_Nightcrawler.jpg, Murloc_Oracle.png, Murloc_Raider.png, Murloc_Scout.jpg,
  Murloc_Shorestriker.jpg, Murloc_Streamrunner.jpg, Murloc_Tidecaller.jpg, Murloc_Tidehunter.png, Murloc_Warrior.png,
  Old_Murk-Eye.jpg. All Classic-era in-game screenshots apart from the WC3 one.
- warcraft.wiki.gg/wiki/Murlocs and /wiki/Murloc_Tidehunter (via WebFetch: text only). Search results named the
  Oracle, Minor Oracle and Netter pages (wowpedia.fandom.com is blocked here; not opened).

## Vanilla
Coasts, lakes and swamps everywhere: Westfall (Old Murk-Eye), Elwynn, Loch Modan, Wetlands, Darkshore, Swamp of
Sorrows, Stranglethorn, Tirisfal, Dustwallow. Humanoid (murloc). Hostile to all.

## Must survive at phone distance
1. Huge head that is most of the body, no neck; frog-fish, broad and blunt.
2. Mouth split cheek to cheek, full of small needle teeth; pale throat and jaw.
3. Big round bulging eyes on the sides (yellow on blue ones, red-orange on green ones), dark pupil.
4. A band of dark square scale-markings from the eye round the back of the head.
5. A tall crest of thick fin-spines from the brow down the back, in a contrasting colour (red on green, yellow on blue).
6. Deep hunch, long thin gangly arms and legs.
7. Limbs shading from the body colour to the hands' and feet's (green to yellow to red; blue to green).
8. Big webbed hands and long-toed frog feet.
9. Small crude weapons (dagger, scimitar, spear); casters an orb of water in the hand.

## Silhouette
Head: wide dome, blunt snout. Shoulders: none, sloping into the head. Limbs: thin, long. No tail, no wings.
Crest: the dominant vertical shape. Posture: bent far forward, head level, arms hanging.

## Colour
Main: skin (green or turquoise). Supporting: darker back (teal or violet patch), cream belly and throat.
Accent: crest, hands and feet (red-orange or yellow / green), teal or blue markings.

## Variants
- Colour (same model): green with red fins (Tidehunter, Raider, Forager, Netter); blue with yellow fins (Coastrunner,
  Oracle, Warrior, Lurker); violet-grey (Nightcrawler, Old Murk-Eye). Built: main = green/red; variant-a = blue/yellow;
  variant-b = violet.
- Role variants: see the census below. Each has a row in docs/mobs.csv.

## Variant census (2026-12-14)
57 wiki images sheeted (census-files.md beside this brief lists them; images not committed), from 8 tribes: the
Westfall/Redridge murlocs, Bluegill (Wetlands), Greymist (Darkshore), Mirefin (Dustwallow), Vile Fin (Tirisfal,
Silverpine), Saltscale (Stranglethorn), Murkgill, plus named ones (Old Murk-Eye, Murkdeep, Gobbler, Gmurgl,
Razorspine, Saltscale Tide Lord). Not murlocs, dropped: Blackfathom Oracle, Lord Sakrasis, Spitelash Warrior (naga),
Silt Crawler (crab), Gorlash, Grimtooth, Murk Thresher. No murlocs found in Classic dungeons or raids. Roles, from gear
and wiki abilities:
- Melee (Puddlejumper, Muckdweller, Forager, Lurker, Scout, Streamrunner, Coastrunner, Raider, Warrior, Shorestriker,
  Flesheater, Shredder): daggers, scimitars, spears. **Built: Murloc Shorerunner.**
- Water caster (Tidehunter: water bolt, splash; Tidecaller and Minor Tidecaller: frost nova; orbs of blue glow in
  the hands). **Built: Murloc Tideseer.**
- Healer (Oracle, Minor Oracle, Seer: Renew, frost ward on allies). To do.
- Netter (Netter: nets that root). To do.
- Hunter (Murloc Hunter, Greymist/Saltscale/Murkgill Hunter: throws weapons, a pet crab). To do.
- Rogue (Nightcrawler: slowing poison, backstab; dusk violet). To do.
- King/elite (Old Murk-Eye, Murkdeep, Gobbler, Gmurgl, Razorspine, Saltscale Tide Lord). To do.

## Revision (Steve, 2026-12-14)
"Their heads should be lower": hunch deepened to spine 40°, chest 38°, head −78°.

## Poses and animations
Idle hunched with arms dangling; a darting run; a quick jab or slash; casters thrust an orb forward. KayKit clips:
Idle, Running_A, 1H_Melee_Attack_Stab (Shorerunner), Spellcast_Shoot (Tideseer), Hit_A, Death_A.

## Familiarity
Very high for WoW players. To anyone else it reads at once as a fish-frog goblin.

## Kept original
Own geometry and painted atlas throughout; own names (Shorerunner, Tideseer); a fishing spear and a clam-topped
driftwood staff rather than WoW's weapon models; the markings are raised square plates, not a copied texture.

## Base choice (1-5: body plan, proportions, rig, animations, swappable parts, props, little new geometry)
- KayKit Rogue rig, all-new meshes: 4, 3, 5, 5, 3, 3, 2 = 25. **Chosen**: humanoid, shares the Knight's clips.
- KayKit Rogue reshaped (kobold-style, keeping body/limbs): 4, 2, 5, 5, 4, 3, 4 = 27 on paper, but her clothed
  body and boots read as a person, not a fish-frog; tried in thought and rejected for the silhouette.
- Quaternius "big Fish" (the swamp's mirefin): 3, 3, 2, 3, 2, 2, 4 = 19: its own rig, not shared; KayKit wins.

## Build notes
Triangles: Shorerunner 4,006; Tideseer 4,382. Texture 1024 px atlas, one material (Tideseer adds `murloc_glow`).
41 bones, every Adventurers clip kept. Rig untouched apart from the hunch applied to the rest pose.
