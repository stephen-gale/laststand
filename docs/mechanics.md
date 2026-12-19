# Warrior: mechanics

Every rule and number in the game. Numbers live in code (`src/engine/tuning.ts`, `src/engine/talents.ts`,
`src/engine/loot.ts`, `src/engine/world.ts`); keep this file in step with them. `src/engine/mechanics.test.ts` checks
the talent, suffix and enemy tables against the code. Four classes: the Warrior, the Hunter, the Mage and the Rogue (below). Why things are the way they are: `docs/design.md`.

## The character (kept)
Early-WoW style: the character levels up for good, talents change the abilities, and gear (greens only, for now) adds
stats. Everything is saved in the browser (`warrior-character`).
- **Levels 1–60** (Steve 2026-12-17: the cap was 30; now WoW's, with the zones at WoW's own levels, `ZONE_LEVEL`).
  Everything that grows with level grows at **`pace`** (tuning.ts: 1 at level 1, 30 at level 60), the pace it grew at when
  the cap was 30: every two levels now are one of then, and level 60 is as strong as 30 was. Unlock levels moved to
  2L − 2 (Rend 6 → 10, Execute 18 → 34), but WoW's own where it has one (Tame Beast, the Searing Totem and the
  Voidwalker 10, the Succubus 20, the Felhunter 30, riding 40). A character from before has its level and its gear's
  item levels moved onto the new scale (`to60` in profile.ts: 30 is 60) and starts its new level from 0 XP.
  **Quests** give most of the XP, kills a little; it's kept whatever happens. The first levels come quickly: **12, 24,
  36, 50, 320, 500, 700 and 900 XP** to reach levels 2 to 9 (about 5 kills to level 2, 10 more to 3, 15 to 4, 20 to 5).
  From level 9 a level takes `860 × 1.6^((pace − 1) / 6)` XP, × (1 + 0.12 per pace past 11), rounded to 10: what a
  level took at the same pace before, so 60 takes about twice as long as 30 did (Steve 2026-12-17). From **level 6** every
  level takes **twice** that (`LEVELLING` in tuning.ts; Steve 2026-12-18: levels came too quick for the trainer to be worth
  looking forward to). A pair of quests (one of each kind) at your level gives about 580 × the XP for mobs
  of that level (×1.6 every six paces), so a level is about **three pairs of quests up to level 22** in the quest zone
  (a settlement and a half), and more and more after.
- **The ding:** each level heals you fully and raises your attributes: **+3 Strength, +2 Stamina, +1 Agility, +1
  Spirit** (from 20 / 20 / 15 / 15 at level 1; only what's above the level-1 values counts, the same as gear's
  points). That's +3% damage, +4 max health, +0.4% crit and 3% faster health back per level, plus a **talent point** every level from level 10. No menu: the fight carries on.
- **Level power:** with that Strength, your damage grows **×1.5 every six levels** (the same as enemies' health over six levels), so a fight with a mob of your own level
  takes about the same number of hits at every level; the mobs keep their zone's levels (below), so you outgrow a zone as
  you level. A camp mob of your level takes about **twenty-four swings' worth** (enemy health is tripled for the WoW-style
  fight, Steve 2026-12-18: half again on the double it was; fewer with abilities).
- **Talents**: **one point every level from level 10**, as WoW's (51 at level 60, of the 76 ranks in a tree), spent in a tree of six rows of
  three (below); Reset is free. **They're learnt in your city**: tap the **barracks** (the Warrior), the **archery
  range** (the Hunter) or the **Wizard's Sanctum** (the Mage: a pale mage tower with a spire in the city's roof colour and a glowing crystal, near the garrison (in place of a home, mill or smithy if no open ground is within 18 m of it), 19 m tall), from anywhere in the city, for the tree with Learn and Reset; they work straight away. With a point to spend
  an orange **+** marks it on the maps, and the flight master's list marks the city
  "Talents" (the building no longer glows: Steve found it looked on fire). Talents aren't on the Character screen at all, and no red dot shows for a point to spend.
  With the first point a card explains talents (once per character, after the ding's other cards): what they do, and that
  they're spent at the class's trainer (named) back in the city, shown as that building from your own city, turning slowly.
- **The horse** (from **level 40**, once **Riding** is bought from the class's trainer for **2 gold**, MONEY.riding; characters already 20 before money came in have it): run for **3 s** (moving, not fighting, not hurt) and
  you're instantly mounted: a horse under you, **60% faster**. You stay up standing still; fighting, any ability, or
  being hurt, puts you straight back on foot (and stopping before you're up starts
  the count again). Nothing changes its speed (MOUNT in tuning.ts). No timer takes it away.
- **Character** (home screen and pause menu): a paper doll with the six armour slots round the warrior (helm,
  shoulders and chest on the left; gloves, leggings and boots on the right), level and XP under him, then one row of
  weapon slots: **Main hand, Off hand, Two hand, Shield** (Two hand only from level 10 and Off hand from 16, when those
  styles are learned, unless something's already in them) (the main hand serves both weapon and shield and dual wield;
  the slots the style in use lit), then stats (health, damage bonus, crit, armour and what it takes off a hit from
  your level, dodge, parry, block; Strength,
  Stamina, Agility and Spirit: your level's, and gear's in green). The **inventory** (**12** slots to start) has a screen of its
  own, opened by the **bag** button above the Hearthstone (its picture the biggest bag bought, items in it / slots on it, e.g. 3/12, a
  red dot for something new; Loot shows the same bag): the bag's name and slots, your money, then a grid of every slot,
  item icons, each with a green ▲ or red ▼ when it's worth more or less than what's worn in its slot (for a one-handed
  weapon, the lesser of the two hands; none when equal; ▲ for an empty slot). Its worth is its item level (for armour and weapons, the
  level its shown Armour or Damage stands for, so a level up that rounds to the same armour gains nothing) plus its
  attributes, weighted by class: each point of the main attribute (a Warrior's Strength, a Hunter's Agility) 1, of
  Stamina 0.5, of the other one (a Warrior's Agility, a Hunter's Strength) 0.3, of Spirit 0.25. Tap one to compare it with
  what's worn (base and stat differences) and Equip it (a one-handed weapon: Main hand or Off hand, the Off hand offered only once Dual Wield is learnt (Steve, 2026-12-18); before, it just goes in the main hand) or Discard it;
  tap a worn piece to see it. Changes made from the pause menu work straight away.
- **Selling is done at a merchant**, not from the Character screen (Steve, 2026-12-17): tap the city's **market**, or a
  settlement's market, the only place to sell (Steve 2026-12-18: every settlement has a market and a tavern, both
  given every chance to fit), for the **Merchant**: your money, then two tabs (Steve 2026-12-18), **Sell** (open first, the one used most) and
  **Buy** (the next **bag** for sale). Sell: the inventory grid; tap an item to see it and its sell price and **Sell** it,
  or **Sell all** (full width, showing what it all fetches) to empty the inventory at once, blues too (what's worn
  stays; no "Are you sure?", Steve 2026-12-18).
- **Money** (Steve, 2026-12-17; `MONEY`, `BAG` and `JUNK` in `src/engine/tuning.ts`), in copper, shown as WoW's gold,
  silver and copper coins (100 to the next; `src/ui/money.ts`), kept on the character (`gold`). **Earned:** selling at
  a merchant (junk its own worth; gear `5 + 6 × item level` copper for a green, ×0.25 grey, ×2.5 blue, ×4 epic) and
  every quest handed in (`10 + 5 × the quests' level`, shown with its XP). **Spent:** training, riding and bags. Nothing
  costs anything by the hour (no repairs).
- **Grey junk:** a kill has a **40%** chance (a boss or rare elite always, worth ×4) of a piece of junk in its body,
  looted with the rest, named for what it was (JUNK: beasts a Broken Fang or Ragged Pelt, birds a Bent Feather, bugs
  Cracked Chitin, undead Bone Fragments, elementals a Dull Shard, oozes Murky Residue, people a Torn Cloth Scrap...),
  worth `2 + 3 × the mob's level` copper ±30%. It can't be worn: it fills the bag until sold (or discarded).
- **Loose copper** (Steve, 2026-12-18, from a WoW levelling clip): the folk who carry money (`COIN_FOLK`: people of every
  kind, not beasts, spirits or the mindless dead) have an **80%** chance of `1.5 × pace(level)` copper ±60% in their
  body (a boss or rare elite always, ×4), looted with the rest: all the bodies' coins at once, floating up over you
  ("4c") and into your money.
- **Loot feed:** above the bag, the last four things looted (coins, and gear and junk in their rarity's colour), each
  line fading after a few seconds (`#lootfeed`).
- **Bags:** the inventory holds **12** (the **Small Sack** you start with; 24 until 2026-12-18); a merchant sells bags one after another, each adding slots for good: Linen
  Pouch +4 (10 silver, level 1), Woollen Satchel +6 (40 silver, level 14), Traveller's Pack +8 (1.5 gold, level 28),
  Silk Haversack +8 (4 gold, level 42): 38 in all. A character already carrying more than the bag holds keeps it all
  (nothing is lost), but picks up nothing more till there's room.
- **Training:** each ability past level 1 opens at its level (no card for it: a new character's second quest sends them to the class trainer, its card showing that building turning slowly),
  then is bought at the class's trainer (tap its building in the city: the **trainer screen** lists the class's abilities and Riding, each
  with its price, under a **Filter** drop-down of three ticks as WoW's: **Available** (green; ready to train, the only one on at first), **Unavailable** (above your level, in red, "Requires level N") and **Already known** (grey); no line about what's next, `pace(level)² × 1.2` copper rounded clean (to 10 copper under a silver, 50 copper under 10 silver, then whole silver), never under 10 copper: 10c at levels 2 to 6, 40c at 10, 1s 50c at 20, 3s 50c at 34. The first thing to train comes at **level 2** (the first spender: Heroic Strike and its twins; Steve 2026-12-19, back from 4), and a new character's boar quest takes them past it with 20c to spend, plus Riding from level 20, and a Talents button). Untrained, its button
  doesn't show and its tooltip says to train it. Passives come by themselves. Characters from before money came in
  keep every ability their level had given them (`trained` on the character; the engine's `State.trained`).
- **Ranks** (Steve 2026-12-18): every button ability has a new rank every **8 levels** from the one it's learnt at, to 60
  (Rend 4, 12, 20 … 60; each class's moves come in WoW's order for that class (Steve 2026-12-19) on the same eight levels
  (1, 2, 4, 6, 12, 22, 26, 34), but every class's damage-over-time and area moves at 4 and 6, so its early moves are
  always of use (Steve 2026-12-19: no crit, low-health or interrupt moves that early), and Heroic Strike's twins keep their
  own step, `rank2` (2, 8, 16 … 56 as WoW's), so something new comes **every two levels**; every rank and every skill to train comes at an even level, as Steve asked, so those learnt at level 1 rank up at
  10, 18, 26 …; Frost Trap and its twins, Frost Nova, Psychic Scream, Howl of Terror and Earthbind Totem, deal no damage and
  have one rank, as do the passives). Ranks are bought only at the class's trainer in the city, each for what a new
  ability of its level costs (`MONEY.train`, 1.7 to 2 gold in all to 60). An ability grows with your level as everything
  does not grow with your level at all: as WoW's, the **rank carries the growth** (Steve 2026-12-18: an untrained rank
  should clearly fall behind). Each rank hits as an ability would halfway to the next (4 levels after the rank's own
  level, ×1.5 a six-pace step), so a newly trained rank is about **a third stronger** than the one before, and one left
  untrained falls further behind every level (an eighth under your level's once its next rank is out, while that rank
  would be a seventh over it; a third under by the rank after). Auto attack, gear and talents aren't held. The trainer lists each ability's next rank (Available, or
  Unavailable with its level) and the rank held (Already known), and **Train all** buys every rank ready, lowest first, as
  far as the money goes. Ranks add more than damage, as WoW's (`RANK.extra`): each rank past the first lengthens
  Charge's stun by 0.1 sec and gives 1 more rage, and lengthens Thunder Clap's slow by 1 sec and Concussive Shot's by
  0.5 sec (Concussive Shot gives 1 more Focus too); their twins likewise. Each row says what it teaches: a new ability its line, a new rank its gain over the one before
  in green ("+11 damage (146 → 157)"), a new ability what it hits for, by each rank's own figure as WoW's tooltips
  give it (`abilityFigure` in `talents.ts`: fixed by the rank alone, not gear, talents or level; Heroic Strike's,
  Cleave's and Arcane Shot's the bonus on top of the swing or shot, "+44 damage"); tapping a row opens the ability's whole
  tooltip for that rank, with "vs Rank N" as the bag's gear comparison and a Train button. The ability's tooltip shows its rank and "Rank N waiting at the …" when one is. Characters from
  before ranks have every rank of what they'd trained that their level allows.
- **A new character** starts with a poor (grey) **Worn Shortsword** and **Battered Buckler** on and nothing else.
  Unarmoured, he shows no helm, a brown cloth shirt (no cape), brown cloth trousers, bare hands and sandals.
- Greens go into the inventory **the moment you pick them up**: on if their slot is empty (working at once; armour,
  shields and two-handed weapons only: a one-handed weapon always goes into the inventory, so you choose main hand or
  off hand), otherwise into the inventory; with it full they're lost ("Bag full"; the summary says how many).

## Difficulty
**The mobs keep their zone's levels**, as WoW's (Steve 2026-12-18: when they followed yours, getting stronger and
training never showed). A zone's band of levels starts at the level it opens at (`ZONE_LEVEL`) and runs **8** above
(`MOB.band`, at most 60; `zoneBand` in `src/engine/talents.ts`): camps nearest the flight point at the bottom, the
furthest at the top (heavies one more, within the band). The **Difficulty** (in Settings, per character; tap to go round
**Easy**, **Normal**, **Hard**; Normal to start) moves every zone's band: **−2** on Easy, as it is on Normal, **+2** on Hard
(never below 1; `mobBase`). A quest's level is yours, kept within the band where it's handed in (`questLevel`), so a zone's
quests go green, then grey, as you outgrow it. **A zone you've outgrown** (your level past the top of its band, as the
Guide shows it) gives **a fifth** of the XP from its mobs and quests on top of that (`MOB.outgrown` 0.2, `outgrownXp`;
Steve 2026-12-18: "heavily reduced"; not the city, discoveries or letters). A boss is 3 above his quest's level and his guards 2. Changing the
difficulty takes from the next camp. Mobs of levels 1–9 have 70% of the health and damage, and below level 6 quests ask
half as many, to learn on. Settings → Gameplay shows the difficulty and, under it, the band where you are ("Mobs here
level 10–18", coloured by how the quest level compares with yours; from home or the city, how far the difficulty moves the
zones). Greens drop from two below the quest level up to five above that.

## The world (no runs)
- **There are no runs** (Steve 2026-12-17: "Remove the concept of a run"). Each character has one world that goes on
  for good, as WoW's: where they are, their quests, the zones they've opened. Nothing ends it; **Save and quit** (pause menu:
  Settings, Save and quit, then Close at the foot to go back to the game) is logging out: everything's kept as it is and it's to the character select. (In the code
  the world in progress is still the `RunSave` in `src/ui/runSave.ts`.)
- The home screen is a **character select**, as WoW's: the picked character on a dais (swipe to spin), their name in
  their class's colour (`CLASS_COLOUR` in `src/ui/classes.ts`), level, race and class and where they are (the zone their
  world is in, or their city); a strip of every character (tap to pick; the last card, **+ New**, makes one) and
  **Enter world**. Behind the dais, their race's homeland (`RACE_SCENE` in `src/ui/charStage.ts`: scenery, sky, light,
  snow, fireflies or motes, and the ambience of the matching zone). (Settings top right; the Character screen is the portrait in the world). Picking only shows them; Enter world as
  another character swaps them in first (a reload, then straight in). Enter world carries on just where you were when you quit; a brand-new character starts in their
  town. A reload on the character select stays there (for that session). **Opening the game goes straight into the
  world** as the character last played, where they were; only a first-time player starts on the character select.
- A new character starts in **your town**, by its flight master just inside the south wall (its old gate walled up, as are the east and west ones: no banners, guards or street), the way on to the Goldmeadows through the grand north gate (his gryphon beside him, perched in a bed of hay, as in every settlement, both facing the street), at full health, with your level, talents
  and gear; its name comes up. The town is kept; **New town**, under a divider at the foot of the
  flight master's list, asks "You will leave [the town] forever. Continue?" and, on Continue, lays out a new one and
  flies you there (your quests carry on), kept from then on. Its south, east and west gates are walled up; the grand north gate is open onto the road to the Goldmeadows (or the flight master flies you out to the zones).
- **The quest loop** (Steve, 2026-12-15; every zone, 2026-12-17): **every zone out in the wild has quests**: land
  anywhere and **three quest givers** about its **settlement's** square each offer a quest of that zone (judged on the
  layout you landed in), a gold **!** over their head (and on the maps). One zone at a time is the **bonus zone**
  (`State.questZone`), and **the flight master tells you which**: on his list it comes first, edged and lit gold,
  "Bonus: 1.5× quest XP" under it (zones with quests of yours on are edged too, "N of your quests"). **Its quests pay
  the XP in the table below; anywhere else two thirds of it** (`QUEST.bonus` 1.5 in `tuning.ts`; Steve: what quests
  gave before is now the bonus). Leaving a zone, its givers' offers go (a fresh lot next visit, none twice in a visit);
  the bonus zone's stay where they were till it moves. **At most 6 quests on at once** (`QUEST.log`; taken or done and
  not yet handed in): a giver tapped with the log full says "Your quest log is full (6)" in red. **Abandon Quest**: tap
  a quest in the log to open its card, **Abandon Quest** at its foot, tap again to be sure; anywhere, any time; its
  count goes and its giver offers it again (a boss quest's boss, if up, sinks back). **Tap one** within **5 m** to see their quest (its name, what it asks, its reward): **Accept**
  takes it (its name and what it asks show in a banner); further off, "You are too far away!" in red. All three can be on at once (up to six from anywhere), and **every quest taken counts each kill** that it wants (two on goblins both go up). A taken quest's
  giver has a grey **?**; once it's done (a banner: "Objectives complete") a gold **?**: go back and tap them to
  **Complete Quest** for its XP and reward; then they've nothing more. Hand them in one at a time or all together.
  **Follow-ups** (Steve, 2026-12-15: never a clean place to stop): handing a quest in, its giver **offers another at once**
  (their gold **!** is back, a banner "More work"), a fresh quest of the zone (none twice since the quests came there),
  up to **6 from each giver** (`CHAIN.steps`; 18 a zone, Steve 2026-12-17: 60 should take twice as long as 30 did), the card saying "part 2", "part 3"; once a zone's fresh quests run
  out, more of the same work (a quest done there before, never one a giver has on now). **At your level** (Steve 2026-12-18: "the first quests for the entry level or 1 over, then progressively harder",
  then "just do it based on my current level"; within the 3-in-4 fights): a quest's tier is that of the camps you'd do
  it at (the lowest tier one area holds enough of its mobs at; things by camps likewise; a boss the top, an outlaw tier
  2, errands and things in the open tier 0: `questTier`), and a giver's quest is of the hardest tier whose mobs are no
  higher than you (`RAMP`, `campLevel`): at a zone's entry level its easiest camps, a tier up each time you pass the
  next tier's level, back in a zone you've outgrown its hardest; if none is left at that tier, the nearest below it
  (each tier lower 0.3× as likely again). **Once every bonus zone giver has nothing more, the bonus moves**: a new zone is picked (never the one just done)
  with three new quests, and a **letter** (WoW's breadcrumb quests, Steve 2026-12-17) for that zone's settlement: a banner "A letter for [settlement] · [zone] · take it there for +N XP", and it stands at the top of the quest log ("A letter for [settlement] · [zone] · walk or fly there · +N XP"). **Walking into that settlement** (`updateCrumb`, `inTown`)
  delivers it: **0.35 × a quest's XP** (`CHAIN.crumb`), a banner "Letter delivered: [settlement]", and its flight path if you didn't know it yet.
  **Reaching the next zone's level** (Steve 2026-12-18: the lowest of its levels in the Guide, `guideLevel`) sends the
  letter at once (`moveOn`), whatever's left where the quests were: they move to the zone they've never been in that's just
  opened (the givers where you stand keep their offers, without the bonus).
  **A new character's start** (Steve 2026-12-18, as new humans in WoW start at the abbey; `intro` in `sim.ts`, `Build.intro`):
  a new character (level 1, no XP, Lionsford's flight path not found) starts in **Lionsford**, its flight path known, at
  the **back of the settlement facing its three quest givers** (Steve 2026-12-19; `overlook` in `town.ts`, `OVERLOOK` in
  `tuning.ts`: as far from every gate as can be, each giver in sight past the buildings and in the camera's view, within
  17 m), the first of them **Marshal Edric Hale**, the only one with work till you're back from the city (Steve 2026-12-19:
  the other two offer theirs once you return; `held` in `sim.ts`). His first quest is always **Root Them Out** (slay
  boars, halved below level 6 as every early quest; boar camps in the next fields). Handed in (level 2 to 3: below level 6
  a quest or a breadcrumb gives **at most one level's XP**, `QUEST.early`; Steve 2026-12-19), his next is **Report to Your
  Trainer** (`trainer`): carried (done at once), the card showing your trainer's building turning slowly; in the city the
  guide leads to its door, and **tapping the building** hands it in (level 3 to 4), then opens the trainer to buy
  the ability you'll have by then. Back in the city, **Gate Warden Hollis Brand** (a guard just inside the grand north
  gate, gold **!**; `HERALD` in `town.ts`, `WARDEN` in `story.ts`, the city's one quest giver) offers **A Letter for
  Lionsford** (`letter`): the letter above, back to Lionsford by the road through the gate or by gryphon (taking no room in
  the log). The Marshal has more work once you're back (his part 3 on). Neither quest is ever offered by a zone (`off`).
  **Rewards to choose** (WoW's): every quest offers **3 items** (`CHAIN.rewards`), rolled when it's offered and shown on its
  card from the start under "Reward options:", none picked (icons with the green ▲ or red ▼ against what's worn; tap one to see it, again to close it, with how it changes your stats against what's worn in its slot, as the bag shows it: "vs" the worn piece, a column per hand for a one-hander), of your own class, each a
  different kind of piece where it can be (pieces you're missing likelier, as drops), always greens (Steve 2026-12-18: blues come only from mobs).
  Taking it, the card says "New Quest" with its objectives, the rewards small as a preview, and Accept / Decline. Handing it in looks
  unlike it (WoW's reward panel): "Quest Complete" on a gold band over a gold-edged page, no objectives, the giver's thanks,
  then "Choose your reward:" with the items big and glowing, none picked; **tap the one you want** (Complete Quest waits till you do; the others dim); it goes straight into your bag. The XP comes after the items ("You will also receive").
  Below level 6 a quest asks half as many, rounded up. A zone is picked from those with at least three quests it has
  enough of the right mobs for (at least need ÷ chance of them in **one mob area**, so it's done in the one place: Steve
  2026-12-18; cleared camps come back) or whose boss it is (bosses set aside, `off`, aren't offered); then its three quests, all
  different, at most one boss, and none in a run's first three. **Zones open by level** (`ZONE_LEVEL` in `tuning.ts`,
  Steve 2026-12-16), in the order of the WoW zones they stand for, at WoW's own levels (Steve 2026-12-17, the cap 60): the Goldmeadows (Elwynn) 1,
  Duskpine Forest (Silverpine, Duskwood) 10, the Sunparched Reach (Barrens) 14, Mistvale (Ashenvale) 18, the Skyspire
  Canyons (Stonetalon, Thousand Needles) 22 (Mistvale first, as in WoW, breaking up the rocky zones), the Weeping Fen
  (Wetlands, Dustwallow, Swamp of Sorrows) 26 (before Stranglethorn, as the Wetlands), Thornmaw Jungle (Stranglethorn) 30, the Sorrowtide Coast (Booty Bay's cape, west of Thornmaw: Steve 2026-12-17) 35,
  the Verdant Fells (Hinterlands) 40, the Highbough Wilds (Feralas) 42, the Sunscorch Expanse (Tanaris) 44, Emberfern
  Crater (Un'Goro) 47 (straight on from Tanaris), the Ashen Steppes (Burning Steppes) 50,
  the Jadeblight Weald (Felwood) 52, Dun Khaldar (Winterspring) 54, the Blighted Marches (Plaguelands) 56 (Steve 2026-12-17: the Plaguelands last). **Every zone can be flown to at
  any level once you've found its flight master** (Steve 2026-12-17: the flight master lists them all; a zone below your
  level is greyed with "Quests from level N" but still flown to; then "players need to talk to flight masters first to
  unlock them": see Flight paths): only its **quests wait on the level**, as WoW's do (`zoneLock`: your level against
  `guideLevel`, the lowest of the zone's levels in the Guide: `ZONE_LEVEL` on your Difficulty; the quests' zone, or one you hold quests from, always counts as open). The old chain of 3 quests in the zone
  before is gone; quests handed in are still counted per zone (`recent.done`, `questsIn`). **The Guide** (pause menu) lists each zone with the levels it's for (its mobs' levels, `zoneBand` on your Difficulty;
  zones overlap, as WoW's), lowest first, the zones for your level lit. A level-up that reaches a zone's
  level says "Quests now in <zone>". Quests only go to zones at your level or below (levels
  1–4: the starting zone's, over and over), and **a zone the quests have never been in for this character goes first**
  (`recent.been`, kept with the character; the earliest-opening first), so a zone newly opened is where they go next; once
  every open zone has had them, **offers lean towards the fresh** (`FRESH` in
  `tuning.ts`): the character remembers the last 5 zones flown to and the last 8 quests taken (kept between runs), and
  each draw is weighted, never a round: a zone or quest not among them weighs 1, one `rank` places back
  1 − (1 − floor) × 0.6^rank (floor 0.15 for zones, 0.1 for quests), so the last zone flown to is about a seventh as
  likely, the one before about half, and so on. A new character, never flown anywhere, gets its first three in
  the starting zone, the Goldmeadows (code name `plains`; Steve, 2026-12-15). The woods of every wooded zone are walked through (Steve, 2026-12-18: the Goldmeadows, the Highbough Wilds, Moonwood, Duskpine Forest, Thornmaw Jungle and the Jadeblight Weald; `WOODED` in world.ts): their trees, and the lone trees out in the open, don't block you; boulders, columns, Highbough's ancient giants, the highland crags and the rock round each zone's edge still do (`Cave.woods`). A quest's zone shows on its card and its banner ("Collect 5 wolf pelts · The Sunparched Reach"):
  **only kills in that zone count** for it, and it's handed in to its giver there. In the city, or with nothing left to do in the zone you're in, the maps and the arrow lead to the flight master (or, while the quests' zone's flight master isn't found, to the pass on the way there). A
  boss quest is a quest like any other (every zone has its boss's lair):

  | Quest | Kind | Asks | From | Chance a kill | XP (bonus zone; elsewhere ⅔) |
  |---|---|---|---|---|---|
  | Rattling Bones | collect | 10 skeleton bones | the crypt's skeletons (any kind) | 65% | 260 |
  | Goblin Trophies | collect | 12 goblin ears | goblin prospectors and fireslingers | 45% | 260 |
  | Grey Pelts | collect | 8 wolf pelts | The Highbough Wilds' timber wolves | 50% | 260 |
  | Rat Tails | collect | 10 rat tails | the cave's rats | 65% | 260 |
  | Spider Silk | collect | 5 silk glands | spiders: the haunted woods' widows and Moonwood's lurkers | 70% | 260 |
  | Wasp Stingers | collect | 10 stingers | the swamp's wasps | 60% | 260 |
  | Hood Scales | collect | 6 hood scales | the swamp's Bogscale Serpents | 60% | 260 |
  | Venom Fangs | collect | 6 adder fangs | the swamp's Bogscale Adders | 60% | 260 |
  | Rotting Hearts | collect | 8 rotting hearts | the Plaguelands' zombies (Mouldering Dead) | 60% | 260 |
  | Ghoul Talons | collect | 10 ghoul talons | the crypt's Gravegnaw Ghouls | 60% | 260 |
  | Bandit Colours | collect | 10 bandit scarves | bandits (the desert's Dune Bandits, or the forest's Redmask cutthroats and firebrands) | 55% | 260 |
  | Cactus Spines | collect | 10 spines | the desert's pricklings | 65% | 260 |
  | Motes of Wind | collect | 6 motes of wind | the desert's Dustwhirl Elementals | 60% | 260 |
  | Crests of the Wind | collect | 8 serpent crests | the red canyons' wind serpents (Windfangs and Elder Skycoils) | 55% | 260 |
  | Chimaera Horns | collect | 8 chimaera horns | Dun Khaldar's Cliffwing Chimaeras | 60% | 260 |
  | Lightning Glands | collect | 6 lightning glands | the Barrens' Stormback Thunder Lizards | 60% | 260 |
  | Kodo Horns | collect | 6 kodo horns | the red canyons' Ashback Kodos | 60% | 260 |
  | Chimaera Horns | collect | 8 chimaera horns | Dun Khaldar's Cliffwing Chimaeras | 60% | 260 |
  | Crystal Harvest | collect | 8 basilisk crystals | the jungle's Crystalback Basilisks | 60% | 260 |
  | Stonetears | collect | 5 stonetears | the Sorrowtide Coast's Rimrock Giants | 60% | 280 |
  | Living Moss | collect | 6 clumps of living moss | The Jadeblight Weald's Rotroot Flayers | 60% | 270 |
  | Sail Spines | collect | 8 sail spines | Emberfern Crater's Ridgesail Baskers | 60% | 260 |
  | Pitch Globs | collect | 6 pitch globs | Emberfern Crater's Blackpitch Lurkers | 60% | 270 |
  | Crocolisk Teeth | collect | 8 crocolisk teeth | the swamp's Mirejaw Crocolisks | 60% | 260 |
  | Reefclaw Pincers | collect | 8 makrura pincers | the pirate cove's Reefclaw makrura (pinchers and shellbacks) | 55% | 260 |
  | Snapjaw Scutes | collect | 6 spiked scutes | the pirate cove's Shoalback Snapjaws | 60% | 260 |
  | Sandhive Chitin | collect | 10 chitin shards | the desert's Sandhive silithids (drones, reavers, stingers) | 55% | 260 |
  | Scorpid Venom | collect | 8 venom sacs | the desert's Sandsting Scorpids | 60% | 260 |
  | Worg Pelts | collect | 6 worg pelts | the haunted woods' Shadowmaw Worgs | 60% | 260 |
  | Fiend Carapace | collect | 8 carapace shards | the Plaguelands' Gravespinner Fiends | 60% | 260 |
  | Gargoyle Talons | collect | 8 gargoyle talons | the Plaguelands' Blightwing Gargoyles | 60% | 260 |
  | Shreds of the Veil | collect | 8 banshee veils | the Plaguelands' Mournveil banshees | 55% | 260 |
  | Grave-Moss Charms | collect | 8 grave-moss charms | the Plaguelands' Mossrot trolls (shamblers and cannibals) | 60% | 260 |
  | Butcher's Hooks | collect | 6 rusted meat hooks | the Plaguelands' Gutstitch abominations (butchers and spewers) | 60% | 260 |
  | Worgen Claws | collect | 8 worgen claws | the haunted woods' Grimhowl worgen (rippers and nightcallers) | 55% | 260 |
  | Duskplume Feathers | collect | 8 Duskplume feathers | Highbough's Duskplume Hippogryphs | 60% | 260 |
  | Striped Pelts | collect | 8 striped pelts | the jungle's Thornstripe Tigers | 60% | 260 |
  | Silvermane Pelts | collect | 8 Silvermane pelts | the Verdant Fells' Silvermane Wolves | 50% | 260 |
  | Gryphon Quills | collect | 6 gryphon quills | the Verdant Fells' Wildcrest Gryphons | 60% | 260 |
  | Gorilla Fangs | collect | 8 gorilla fangs | the jungle's and Emberfern Crater's Mosscrest gorillas and silverbacks | 60% | 260 |
  | Panther Pelts | collect | 8 panther pelts | the jungle's Duskclaw Panthers | 60% | 260 |
  | Grizzly Pelts | collect | 6 grizzly pelts | the snowfields' Highland Grizzlies | 60% | 260 |
  | Grub Ichor | collect | 8 vials of grub ichor | the Plaguelands' Charnel Grubs and Devourers | 60% | 260 |
  | Blighted Pelts | collect | 6 blighted pelts | the Plaguelands' Blightfur Grizzlies | 60% | 260 |
  | Plaguehound Fangs | collect | 8 plaguehound fangs | the Plaguelands' Runescar Plaguehounds | 55% | 260 |
  | Rotten Tusks | collect | 8 rotten tusks | the Plaguelands' Blightback Swine | 55% | 260 |
  | Yeti Furs | collect | 6 yeti furs | the snowfields' yetis | 60% | 260 |
  | Raider Axes | collect | 10 raider axes | the snowfields' frost raiders | 55% | 260 |
  | Brass Knuckles | collect | 3 brass knuckles | goblin bruisers | 60% | 260 |
  | Ogre Hides | collect | 2 ogre hides | the forest's ogres (bruisers and twinmages) | 80% | 260 |
  | Bat Wings | collect | 10 bat wings | the haunted woods' bats (Gloomfang Bats and Pallid Nightwings) | 60% | 260 |
  | Orcish War Beads | collect | 8 war beads | orcs (the swamp's, the dragon peaks' and Mistvale's) | 55% | 260 |
  | A Fine Rack | collect | 5 antlers | Moonwood's Duskhorn Stags | 70% | 260 |
  | Raptor Claws | collect | 10 raptor claws | the Barrens' raptors | 55% | 260 |
  | Ooze Samples | collect | 10 ooze samples | the swamp's Bog Oozes and Emberfern Crater's Tar Oozes | 60% | 260 |
  | Blackmane Fetishes | collect | 8 totem fetishes | the red canyons' Blackmane tauren (hornbreakers and spiritcallers) | 60% | 260 |
  | Quillback Quills | collect | 10 barbed quills | the Barrens' quillbacks (tuskers and earthcallers) | 60% | 260 |
  | Living Stone | collect | 6 living stones | the red canyons' Cragfist Elementals | 60% | 260 |
  | Trogg Stones | collect | 10 stone shards | the red canyons' Gravelback troggs (skullbashers and geomancers) | 55% | 260 |
  | Candle Stubs | collect | 10 candle stubs | the Goldmeadows' kobolds (diggers and rockcallers) | 60% | 260 |
  | Gloamfeather Plumes | collect | 8 Gloamfeather plumes | Moonwood's owls | 60% | 260 |
  | Glimmering Wingscales | collect | 8 glimmering wingscales | Highbough's faerie dragons (darters) | 60% | 260 |
  | Essence of the Void | collect | 8 void essences | The Jadeblight Weald's Bound Voidwalkers | 60% | 260 |
  | Starfallen Essence | collect | 8 Starfallen essences | Moonwood's Starfallen Apparitions | 60% | 260 |
  | Signets of Dread | collect | 4 dread signets | The Jadeblight Weald's Duskmantle Dreadlords | 75% | 280 |
  | Smouldering Fel Cores | collect | 5 fel cores | The Jadeblight Weald's Shardfall Infernals | 70% | 260 |
  | Owlbeast Talons | collect | 8 owlbeast talons | the Verdant Fells' Highland Owlbeasts | 60% | 260 |
  | Moonkin Feathers | collect | 8 moonkin feathers | Moonwood's moonkin (thrashers and starcallers) | 60% | 260 |
  | Moonpetal Blooms | collect | 8 moonpetal blooms | Moonwood's Grovewild dryads (spearmaidens and thornguards) | 60% | 260 |
  | Fel Tendrils | collect | 6 fel tendrils | The Jadeblight Weald's Spellmaw Felhounds | 60% | 260 |
  | Sigils of the Pact | collect | 8 Ebon sigils | The Jadeblight Weald's Ebonpact cultists (warlocks and enforcers) | 60% | 260 |
  | Imp Horns | collect | 8 imp horns | The Jadeblight Weald's Cackling Imps (by the satyrs' fel circle) | 60% | 260 |
  | Satyr Horns | collect | 8 satyr horns | The Jadeblight Weald's Shadehorn satyrs (ravagers, hellcallers and nightstalkers) | 60% | 260 |
  | Claw Necklaces | collect | 8 claw necklaces | Moonwood's furbolgs (ravagers and totemcallers) | 60% | 260 |
  | Moonsilver Sigils | collect | 10 moonsilver sigils | Moonwood's night elves (sentinels and druids) | 55% | 260 |
  | Glowing Cogs | collect | 10 glowing cogs | the snowfields' leper gnomes (scrappers, sparkwrights and radguards) | 55% | 260 |
  | Gnoll Manes | collect | 10 mane tufts | The Highbough Wilds' gnolls (scavengers, spirithowlers and maulers) | 55% | 260 |
  | Mushnub Caps | collect | 10 mushnub caps | the cave's mushnubs (either kind) | 60% | 260 |
  | Oathbreaker | collect | 10 crimson insignia | the Crimson Oath (crusaders, inquisitors) | 55% | 260 |
  | Troll Tusks | collect | 10 troll tusks | trolls (the jungle's Vinefang, the Verdant Fells' Mossjaw, the desert's Dustmane, Dun Khaldar's Icetusk) | 55% | 260 |
  | Murloc Fins | collect | 8 murloc fins | the swamp's murlocs (shorerunners and tideseers) | 55% | 260 |
  | Rusted Cogs | collect | 8 rusted cogs | the Goldmeadows' harvest golems (threshers and scarewatches) | 60% | 260 |
  | Centaur Tail Tufts | collect | 8 tail tufts | the Barrens' centaurs (warhoofs, windseers and ironhoofs) | 60% | 260 |
  | Mirefin Scales | collect | 10 mirefin scales | the swamp's mirefins | 55% | 260 |
  | Ectoplasm | collect | 8 ectoplasm | the haunted woods' ghosts and wraiths | 60% | 260 |
  | Dragon Scales | collect | 8 dragon scales | the dragon peaks' whelps, drakes and drakonid | 60% | 260 |
  | Broodguard Sigils | collect | 6 brood sigils | the dragon peaks' drakonid (broodguards and flamecallers) | 60% | 260 |
  | Smouldering Ingots | collect | 8 smouldering ingots | the dragon peaks' Embervein dwarves (ironguards and firebinders) | 60% | 260 |
  | Smouldering Cores | collect | 8 smouldering cores | the dragon peaks' fire elementals (either kind) | 60% | 260 |
  | Witches' Charms | collect | 6 witch charms | the haunted woods' hedge witches | 60% | 260 |
  | Forbidden Pages | collect | 8 forbidden pages | the Plaguelands' Blightsworn necromancers | 60% | 260 |
  | Plague Vials | collect | 8 plague vials | the haunted woods' deathless (wardens, plaguebrewers and deathstalkers) | 55% | 260 |
  | Bull Horns | collect | 4 bull horns | the Barrens' bulls | 70% | 260 |
  | Bristly Manes | collect | 8 Bristly manes | the Barrens' Sniggerjaw Hyenas | 60% | 240 |
  | Sunhide Pelts | collect | 8 Sunhide pelts | the Barrens' Sunhide lions and huntresses | 60% | 260 |
  | Ridgeback Tusks | collect | 8 boar tusks | the Goldmeadows' ridgeback boars | 55% | 260 |
  | Strider Beaks | collect | 8 strider beaks | the Barrens' tallgrass striders | 55% | 260 |
  | Tribal Masks | collect | 8 tribal masks | the jungle's tribesmen | 55% | 260 |
  | Bright Feathers | collect | 10 bright feathers | the jungle's shrikebills | 60% | 260 |
  | Harpy Plumes | collect | 10 crimson plumes | the red canyons' harpies (stormcallers too) | 55% | 260 |
  | Pterrordax Scales | collect | 10 pterrordax scales | Emberfern Crater's Amberwing Pterrordaxes | 55% | 260 |
  | Sickle Claws | collect | 10 sickle claws | Emberfern Crater's velociraptors | 55% | 260 |
  | Stegosaur Plates | collect | 5 back plates | the jungle's stegosauruses | 70% | 260 |
  | Stolen Doubloons | collect | 12 doubloons | the pirate cove's crews (the Redwake buccaneers and magi; corsairs, finbacks, reef brutes) | 50% | 260 |
  | Ink from the Deep | collect | 5 ink sacs | the pirate cove's sea tentacles | 70% | 260 |
  | Living Water | collect | 6 globes of living water | the pirate cove's Brinecrest Elementals | 60% | 260 |
  | Crawler Claws | collect | 8 crawler claws | the pirate cove's Saltshell Crawlers | 60% | 260 |
  | Black Pearls | collect | 8 black pearls | the pirate cove's naga (tidewardens and tidecallers) | 50% | 260 |
  | Frog Legs | collect | 10 frog legs | the swamp's frogs | 65% | 260 |
  | Thornhulk Heartwood | collect | 6 heartwood | the desert's thornhulks | 60% | 260 |
  | Carrion Feathers | collect | 10 carrion feathers | the desert's carrion birds (vultures and rocs) | 55% | 260 |
  | Frost Tufts | collect | 10 frost tufts | the snowfields' snowlings | 65% | 260 |
  | Dusty Pelts | collect | 8 canyon wolf pelts | the red canyons' canyon wolves | 50% | 260 |
  | Red Fox Brushes | collect | 4 fox brushes | Moonwood's foxes | 70% | 260 |
  | Armabee Shells | collect | 8 armabee shells | the jungle's armabees | 60% | 260 |
  | Monkroose Tails | collect | 4 striped tails | the jungle's monkrooses | 70% | 260 |
  | Thick Hides | collect | 8 thick hides | the jungle's big dinosaurs (triceratops, parasaurolophus, apatosaurus, stegosaurus, devilsaur) | 60% | 260 |
  | Finback Fins | collect | 10 finback fins | the pirate cove's finbacks | 60% | 260 |
  | Cut Their Strings | collect | 8 gut bowstrings | the crypt's Rattlers (skeleton archers) | 60% | 260 |
  | Moonbloom Seeds | collect | 8 moonbloom seeds | Moonwood's night elf druids | 60% | 260 |
  | Living Bark | collect | 6 strips of living bark | The Highbough Wilds' Oldbough treants (stompers and tanglers) | 60% | 270 |
  | Bent Sawblades | collect | 5 bent sawblades | the jungle's goblin shredders | 60% | 260 |
  | Root and Branch | slay | fell 6 treants | The Highbough Wilds' Oldbough treants | every kill | 210 |
  | Stop the Logging | slay | wreck 6 shredders | the jungle's goblin shredders | every kill | 200 |
  | Thin the Rabble | slay | slay 15 goblins | goblin prospectors and fireslingers | every kill | 200 |
  | Wolves at the Door | slay | slay 10 wolves | The Highbough Wilds' timber wolves | every kill | 200 |
  | Lay Them to Rest | slay | slay 12 skeletons | the crypt's skeletons | every kill | 200 |
  | Clear the Webs | slay | slay 10 spiders | spiders: the haunted woods' widows and Moonwood's lurkers | every kill | 200 |
  | The Hooded Ones | slay | slay 6 serpents | the swamp's Bogscale Serpents | every kill | 200 |
  | Cold Blood | slay | slay 8 adders | the swamp's Bogscale Adders | every kill | 200 |
  | Sand and Steel | slay | slay 12 bandits | bandits (the desert's Dune Bandits, or the forest's Redmask cutthroats and firebrands) | every kill | 200 |
  | Raiders in the Snow | slay | slay 12 raiders | the snowfields' frost raiders | every kill | 200 |
  | Break the Warband | slay | slay 6 goblin bruisers | goblin bruisers | every kill | 200 |
  | The Orcish Threat | slay | slay 10 orcs | orcs (the swamp's, the dragon peaks' and Mistvale's) | every kill | 200 |
  | Restless Spirits | slay | lay 10 spirits to rest | the haunted woods' ghosts and wraiths | every kill | 200 |
  | Snuff the Brood | slay | slay 10 whelps | the dragon peaks' whelps | every kill | 200 |
  | Thin the Flock | slay | slay 10 striders | the Barrens' tallgrass striders | every kill | 200 |
  | Root Them Out | slay | slay 10 boars | the Goldmeadows' ridgeback boars | every kill | 200 |
  | Thin the Herd | slay | slay 4 bulls | the Barrens' bulls | every kill | 200 |
  | Drums in the Jungle | slay | slay 10 tribesmen | the jungle's tribesmen | every kill | 200 |
  | Beware the Skies | slay | slay 12 pterrordaxes | Emberfern Crater's Amberwing Pterrordaxes | every kill | 200 |
  | Clever Girls | slay | slay 12 velociraptors | Emberfern Crater's velociraptors | every kill | 200 |
  | Back to the Deep | slay | lay 10 drowned to rest | the pirate cove's drowned sailors and headless gunners | every kill | 200 |
  | Hush the Night | slay | slay 10 owls | Moonwood's owls | every kill | 200 |
  | Wings in the Canopy | slay | slay 10 faerie dragons | Highbough's faerie dragons (darters) | every kill | 200 |
  | Banish the Bound | slay | banish 10 Bound Voidwalkers | The Jadeblight Weald's Bound Voidwalkers | every kill | 200 |
  | The Restless Highborne | slay | slay 10 Starfallen Apparitions | Moonwood's Starfallen Apparitions | every kill | 200 |
  | Lords of the Dusk | slay | slay 4 Duskmantle Dreadlords | The Jadeblight Weald's Duskmantle Dreadlords | every kill | 220 |
  | Stones from the Sky | slay | shatter 6 Shardfall Infernals | The Jadeblight Weald's Shardfall Infernals | every kill | 200 |
  | Owlbeast Country | slay | slay 10 owlbeasts | the Verdant Fells' Highland Owlbeasts | every kill | 200 |
  | Clear the Roosts | slay | slay 10 moonkin | Moonwood's moonkin | every kill | 200 |
  | Thorns in the Glade | slay | slay 12 dryads | Moonwood's Grovewild dryads | every kill | 200 |
  | Call Off the Hounds | slay | slay 8 felhounds | The Jadeblight Weald's Spellmaw Felhounds | every kill | 200 |
  | Break the Ebonpact | slay | slay 12 cultists | The Jadeblight Weald's Ebonpact cultists | every kill | 200 |
  | Drive Out the Shadehorn | slay | slay 12 satyrs | The Jadeblight Weald's Shadehorn satyrs | every kill | 200 |
  | Trouble in the Dens | slay | slay 12 furbolgs | Moonwood's furbolgs | every kill | 200 |
  | Break the Watch | slay | slay 12 night elves | Moonwood's night elves (sentinels and druids) | every kill | 200 |
  | Clip Their Wings | slay | slay 12 harpies | the red canyons' harpies (raiders and stormcallers) | every kill | 200 |
  | Clear the Skies | slay | slay 12 carrion birds | the desert's vultures and rocs | every kill | 200 |
  | Clear the Roost | slay | slay 12 bats | the haunted woods' bats (Gloomfang Bats and Pallid Nightwings) | every kill | 200 |
  | Ogre Hunt | slay | slay 2 ogres | the forest's ogres (bruisers and twinmages) | every kill | 200 |
  | Still the Storm | slay | slay 8 Dustwhirl Elementals | the desert's Dustwhirl Elementals | every kill | 200 |
  | Ground the Serpents | slay | slay 10 wind serpents | the red canyons' Windfangs and Elder Skycoils | every kill | 200 |
  | Two Heads, No Mercy | slay | slay 8 chimaeras | Dun Khaldar's Cliffwing Chimaeras | every kill | 200 |
  | Thunder on the Plains | slay | slay 8 thunder lizards | the Barrens' Stormback Thunder Lizards | every kill | 200 |
  | The Kodo Herds | slay | slay 8 kodos | the red canyons' Ashback Kodos | every kill | 200 |
  | Two Heads, No Mercy | slay | slay 8 chimaeras | Dun Khaldar's Cliffwing Chimaeras | every kill | 200 |
  | Eyes of Stone | slay | slay 10 basilisks | the jungle's Crystalback Basilisks | every kill | 200 |
  | Felling the Mountain | slay | slay 5 giants | the Sorrowtide Coast's Rimrock Giants | every kill | 220 |
  | Weeding the Wood | slay | slay 6 moss flayers | The Jadeblight Weald's Rotroot Flayers | every kill | 220 |
  | Thinning the Herd | slay | slay 8 baskers | Emberfern Crater's Ridgesail Baskers | every kill | 210 |
  | Out of the Pits | slay | slay 6 tar beasts | Emberfern Crater's Blackpitch Lurkers | every kill | 220 |
  | Scour the Mire | slay | slay 10 oozes | the swamp's Bog Oozes and Emberfern Crater's Tar Oozes | every kill | 200 |
  | Jaws of the Mire | slay | slay 10 crocolisks | the swamp's Mirejaw Crocolisks | every kill | 200 |
  | Clacking on the Shore | slay | slay 10 makrura | the pirate cove's Reefclaw makrura | every kill | 200 |
  | Shell Game | slay | slay 8 snapjaws | the pirate cove's Shoalback Snapjaws | every kill | 200 |
  | Break the Swarm | slay | slay 12 hive insects | the desert's Sandhive silithids | every kill | 200 |
  | Sting of the Sands | slay | slay 10 scorpids | the desert's Sandsting Scorpids | every kill | 200 |
  | Worg Hunt | slay | slay 8 worgs | the haunted woods' Shadowmaw Worgs | every kill | 200 |
  | Cut the Threads | slay | slay 8 crypt fiends | the Plaguelands' Gravespinner Fiends | every kill | 200 |
  | Ground the Blightwings | slay | slay 10 gargoyles | the Plaguelands' Blightwing Gargoyles | every kill | 200 |
  | Hush the Wailing | slay | slay 10 banshees | the Plaguelands' Mournveil banshees | every kill | 200 |
  | Back into the Deep | slay | slay 10 troggs | the red canyons' Gravelback troggs | every kill | 200 |
  | Lay Them Down | slay | slay 10 Mossrot trolls | the Plaguelands' Mossrot trolls | every kill | 200 |
  | Unstitched | slay | slay 6 abominations | the Plaguelands' Gutstitch abominations | every kill | 200 |
  | The Grimhowl Pack | slay | slay 10 worgen | the haunted woods' Grimhowl worgen | every kill | 200 |
  | Wings over the Treetops | slay | slay 10 hippogryphs | Highbough's Duskplume Hippogryphs | every kill | 200 |
  | The Laughing Pack | slay | slay 12 hyenas | the Barrens' Sniggerjaw Hyenas | every kill | 200 |
  | Thin the Pride | slay | slay 10 lions | the Barrens' Sunhide lions and huntresses | every kill | 200 |
  | Tiger Hunt | slay | slay 10 tigers | the jungle's Thornstripe Tigers | every kill | 200 |
  | Howls in the Hills | slay | slay 10 silvermanes | the Verdant Fells' Silvermane Wolves | every kill | 200 |
  | Clipped Wings | slay | slay 8 gryphons | the Verdant Fells' Wildcrest Gryphons | every kill | 200 |
  | Gorilla Hunt | slay | slay 10 gorillas | the jungle's and Emberfern Crater's Mosscrest gorillas and silverbacks | every kill | 200 |
  | Panther Hunt | slay | slay 10 panthers | the jungle's Duskclaw Panthers | every kill | 200 |
  | Bear Country | slay | slay 8 bears | the snowfields' Highland Grizzlies | every kill | 200 |
  | Crush the Brood | slay | slay 10 charnel grubs | the Plaguelands' Charnel Grubs and Devourers | every kill | 200 |
  | Cull the Blighted | slay | slay 10 blighted beasts | the Plaguelands' Blightfur Grizzlies, Blightback Swine and Runescar Plaguehounds | every kill | 200 |
  | Yeti Hunt | slay | slay 6 yetis | the snowfields' yetis | every kill | 200 |
  | Gnomes Gone Bad | slay | slay 12 leper gnomes | the snowfields' leper gnomes | every kill | 200 |
  | Repel Boarders | slay | slay 15 pirates | the pirate cove's crews (the Redwake buccaneers and magi; corsairs, finbacks, reef brutes) | every kill | 200 |
  | Break the Waves | slay | slay 8 Brinecrest Elementals | the pirate cove's Brinecrest Elementals | every kill | 200 |
  | Shell Shock | slay | slay 10 crawlers | the pirate cove's Saltshell Crawlers | every kill | 200 |
  | Turn the Tide | slay | slay 10 naga | the pirate cove's naga | every kill | 200 |
  | Zeal Unchecked | slay | slay 12 crusaders | the Crimson Oath (crusaders, inquisitors) | every kill | 200 |
  | Troll Trouble | slay | slay 12 trolls | trolls (Vinefang, Mossjaw, Dustmane or Icetusk) | every kill | 200 |
  | Raptor Hunt | slay | slay 12 raptors | the Barrens' raptors | every kill | 200 |
  | Douse the Forges | slay | slay 10 Embervein dwarves | the dragon peaks' dwarves | every kill | 200 |
  | Cinders to Ash | slay | slay 10 fire elementals | the dragon peaks' fire elementals | every kill | 200 |
  | Bristles and Tusks | slay | slay 12 quillbacks | the Barrens' quillbacks | every kill | 200 |
  | The Blackmane Feud | slay | slay 10 Blackmane | the red canyons' tauren | every kill | 200 |
  | Feed the Pyre | slay | burn 12 corpses | the crypt's ghouls and the Plaguelands' zombies | every kill | 200 |
  | Muddy Waters | slay | slay 12 murlocs | the swamp's murlocs | every kill | 200 |
  | The Deathless Watch | slay | slay 10 Deathless | the haunted woods' deathless | every kill | 200 |
  | Scrap the Scarecrows | slay | scrap 8 golems | the Goldmeadows' harvest golems | every kill | 200 |
  | Hooves of War | slay | slay 8 centaurs | the Barrens' centaurs | every kill | 200 |
  | Breaking the Stone | slay | slay 8 Cragfist Elementals | the red canyons' Cragfist Elementals | every kill | 200 |
  | Snuff the Candles | slay | slay 12 kobolds | the Goldmeadows' kobolds | every kill | 200 |
  | Gnolls in the Wood | slay | slay 12 gnolls | The Highbough Wilds' gnolls | every kill | 200 |
  | Silence the Bonecallers | slay | slay 8 mages | the crypt's skeleton mages | every kill | 200 |
  | Gnawing Hunger | slay | slay 12 ghouls | the crypt's ghouls | every kill | 200 |
  | Shadows of the Sentinels | slay | slay 12 sentinels | Moonwood's night elf sentinels | every kill | 200 |
  | The Moonlit Hunt | slay | slay 6 stags | Moonwood's Duskhorn Stags | every kill | 200 |
  | The Chieftain | boss | defeat him in his lair | the forest's ruins | — | 320 |
  | The Hollow King | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the cave's far chunk | — | 320 |
  | The Lich | boss | defeat him in his lair (the Plaguelands' boss since 2026-12-15; the crypt's is never offered) | the Plaguelands' lair, The Lich's Barrow | — | 320 |
  | The Bog Tyrant | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the swamp's far chunk | — | 320 |
  | The Sand Reaver | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the desert's far chunk | — | 320 |
  | The Rime Fiend | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the snowfields' far room | — | 320 |
  | The Ember Wyrm | boss | defeat him in his lair | the dragon peaks' far quarter | — | 320 |
  | The Hollow Hag | boss | not offered (not rebuilt WoW-style yet); defeat her in her lair | the haunted woods' far quarter | — | 320 |
  | Captain Redbrine | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair (by his hoard) | the pirate cove's far quarter | — | 320 |
  | The Night Warden | boss | defeat her in her lair | Moonwood's far quarter | — | 320 |
  | The Mossjaw Warlord | boss | defeat him in his lair | the Verdant Fells' far quarter | — | 320 |
  | The Jadefire Lord | boss | defeat him in his lair | the Jadeblight Weald's far quarter | — | 330 |
  | The Storm Matriarch | boss | defeat her in her lair | the red canyons' far quarter | — | 320 |
  | Old Thunderhoof | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the Barrens' far quarter | — | 320 |
  | The Witch Doctor | boss | not offered (not rebuilt WoW-style yet); defeat him in his lair | the jungle's far chunk | — | 320 |
  | Recovered Goods | gather | 6 stolen crates | by raiders' camps (bandits, gnolls, goblins, raiders, pirates, murlocs) | — | 260 |
  | Ore Gone Missing | gather | 6 crates of stolen ore | by diggers' camps (kobolds, troggs, gnomes, dark iron dwarves) | — | 260 |
  | Meadowbloom | gather | 8 meadowblooms | the open country: Highbough, the Verdant Fells (not the Goldmeadows: its first quests are fights, Steve 2026-12-19) | — | 240 |
  | Mirecaps | gather | 8 mirecaps | the open country: the Weeping Fen, the crater, the jungle | — | 240 |
  | Gravemoss | gather | 8 tufts of gravemoss | the open country: Duskpine, the Blighted Marches, the Jadeblight Weald | — | 240 |
  | Sunthistle | gather | 8 sunthistles | the open country: the Sunscorch Expanse, the Sunparched Reach, the canyons | — | 240 |
  | Frostbloom | gather | 8 frostblooms | the open country: Dun Khaldar, the Ashen Steppes | — | 240 |
  | Starlit Lilies | gather | 8 starlit lilies | the open country: Mistvale | — | 240 |
  | Bloodvine | gather | 8 coils of bloodvine | the open country: the jungle, the Sorrowtide Coast | — | 240 |
  | Washed Ashore | gather | 6 barrels of cargo | the open country: the Sorrowtide Coast | — | 240 |
  | Up in Smoke | use | burn their command tent (flask of lamp oil) | in one of the warbands' camps (orcs, centaurs, quillbacks, trolls, ogres, tauren, gnolls) | — | 260 |
  | Scouting Ahead | explore | scout a landmark (reach it) | one at least 70 m from where you land | — | 200 |
  | Urgent Dispatch | deliver | a sealed dispatch | to someone out at a landmark | — | 150 |
  | Provisions for the Watch | deliver | a sack of provisions | to someone out at a landmark | — | 150 |
  | A Healer's Errand | deliver | a herbal poultice | to someone out at a landmark | — | 150 |
  | Word from Home | deliver | a bundle of letters | to someone out at a landmark | — | 150 |

  **Quest story, objects in the world and errands** (Steve, 2026-12-17: "Do 1 … Do 3", WoW's quest text and its other
  kinds of objective). **Every settlement's three givers are people with names**, the same every visit and drawn as
  themselves (`GIVERS` in `src/engine/story.ts`, their figures passed to `layTown`: the Goldmeadows' Marshal Edric Hale,
  Goodwife Maren Tilly and Brother Aldous, and so on for every zone). **Every quest has its giver's words** (`STORY`):
  a few lines of what's wrong and what they ask, shown on its card above **Quest Objectives** (WoW's layout, the
  speaker's name under the title), a line while it isn't done ("Have you got them yet?"), and a **reply on handing it
  in**; a later step of a giver's chain opens with a word on what came before. **Never the same mobs twice in a row**
  (Steve 2026-12-19: "slay kobolds then next loot candle sticks from them … feels like you're re doing the same quest"):
  a giver's follow-up is on other mobs than the quest before it (after an errand, than the one before that too), unless
  nothing else is left at your level, and where there's a choice it isn't on the mobs another giver has on offer or
  under way (`freshQuest`).
  **Only WoW's own kinds of objective** (Steve, 2026-12-17: "Review real wow quest types and objectives and use those
  rather than making up your own. Don't use timed quests"): kill (`slay`), kill and loot (`collect`), gather objects
  (`gather`: Milly's Harvest, Cactus Apple Surprise, Fungal Spores), use a quest item on something (`use`: Scarlet
  Diversions' command tent), explore (`explore`: The Northern Pylon), deliver and find-and-speak (`deliver`), and the
  named boss. The ones made up earlier (snares, proclamations, graves, cauldrons, charges) are `off`. No timed quests;
  escorts (WoW has them, untimed) not yet.
  **Objects in the world** (`gather` and `use`, `NODE` in `tuning.ts`, laid out by `src/engine/errands.ts`): taking one
  lays its things out in the zone you're in (`State.nodes`, kept where they lie while the zone's the same map, as many as it still wants), each
  glittering gold as a body with loot does, **round the camps of its mobs** (6–11 m out, spread over several) or **about
  the open country** (herbs, away from camps, not in the place you land). **Loot by one, or tap it, within 3.2 m** picks
  it up (`gather`, 2 spare) or **uses the quest's item on it** (`use`: the button shows a hand; the tent goes up in
  flames), and **using one brings every camp within 16 m down on you** (`NODE.alarm`). The guide arrow and the maps
  lead to them. **Explore**: a spot by one landmark at least 70 m from where you land, nothing drawn there; coming
  within 12 m of it (`NODE.scout`) does it, no button; the card names the landmark once taken.
  **Most quests are still fights**: where a zone offers both, a quest (other than an errand) is to slay mobs or loot
  their bodies 85% of the time (`CHAIN.fight`), so with the errands about **3 in 4** are (Steve, 2026-12-17). Killing a
  `gather` or `use` quest's mobs counts nothing towards it: only picking up or using its things does.
  **Errands** (`deliver`): a giver's **second step** is, 30% of the time (`CHAIN.deliver`), something to carry to
  **someone out at one of the zone's landmarks** at least 70 m off (one nobody hostile keeps, if there is one; they
  stand at its edge but at least 14 m from every camp (`NODE.safe`), stepping up to 25 m further out for it, and a
  landmark where they can't comes last (Steve, 2026-12-18: not among the murlocs); named and drawn the same every time there: `contactOf`). Taken, it's ready at once: their gold **?** shows over them out
  there (and on the maps), and handed in to them; the giver's **next quest is offered back in the settlement**
  (step 3; Steve, 2026-12-18: every quest starts in the zone's hub, for casual players), likelier on the mobs round
  that landmark (`CHAIN.local` 5×, camps within 45 m). Given up, it waits with its giver again, for the same someone.
  Errands are never a giver's first quest.

  **Looting** (Steve, 2026-12-17, as WoW): a collect quest's item goes into the body of the mob that drops it (by the
  quest's chance, and only while you still need more than the bodies lying about already hold), and a body with quest
  items in it glitters gold and lies there till you loot it. Within **4.5 m** of one, a pouch button (**Loot**) shows in the
  pop-ups' row with Overpower and Execute (after them, all in a row when they're up); tapping it, or tapping a glittering body, loots **every** such body within **14 m** at once (AoE
  loot), each item floating up from its body. Looted bodies, and bodies with nothing in them, sink away **4 s** later
  (`CORPSE` in `src/engine/tuning.ts`). Slay quests count their kills as they fall, with no looting.
  A collect quest's items float up in quest yellow from the body as you loot it with a chime; the bar at the top counts them
  (Skeleton bones 3 / 10), or a slay quest's kills (Goblins slain 4 / 15); a slay quest ends on its last kill, with no
  boss. A **boss quest** sends you to **his lair** on his own ground (the guide arrow leads there): the forest's boss in
  the ruins, each zone's in its chunk the longest walk from the flight point. As you come within **48 m** of it he rises there
  with **two escorts** either side of him (in front of and behind him if there isn't room beside him; always on open
  ground, never in a wall; at least 480 health each at level 1, by their level); the banner names him and the bar
  shows his health. They **wait in the lair** like a camp and come for you within 7.5 m (giving up past 22 m and
  walking back, healing). Leave him be and go **64 m** away and they sink back, to rise again whole when you return.
  He's a strong mob like any other (60 XP, no drop of his own); defeating him completes the quest (hand it in to its giver). Each fights his own
  way:

  | Where | Boss | Escort | How he fights |
  |---|---|---|---|
  | The forest | The Chieftain | two Chieftain's Guards | the plain heavy hitter: a giant armoured skeleton, a slow, hard falchion |
  | The cave | The Hollow King | two Shadeweb Widows | slow, with a huge, wide slam (3.2 m, a broad arc) |
  | The crypt | The Lich | two brutes | stands off about 9 m and hurls fireballs: parry them back |
  | The swamp | The Bog Tyrant | two mire snakes | a long, narrow lunge (3.6 m) |
  | The desert | The Sand Reaver | two thornhulks | quick: short wind-ups and lighter hits, coming often |
  | The snowfields | The Rime Fiend | two yetis | the toughest: a wide, crushing blow |
  | Moonwood | The Night Warden | two Nightwood Sentinels | the sentinels' captain, a sentinel grown huge: a long, sweeping glaive slash (3.2 m, a broad arc) |
  | The Verdant Fells | The Mossjaw Warlord | two Mossjaw Headhunters | the forest trolls' warlord, a headhunter grown huge: a long, heavy spear thrust (3.4 m) that hits hard but turns slowly (a narrow arc): step aside and it misses |
  | The Jadeblight Weald | The Jadefire Lord | two Shadehorn Ravagers | the satyrs' lord, a ravager grown huge: both claws raked through a wide arc (3 m) |
- **A quest handed in** gives its XP (by its level, as below) and the **reward you picked** of its three, **straight into your
  bag** (two-handed weapons only from level 10, when you can use them). With the bag full it drops at your feet instead, and
  stays there ("Bag full" as you reach it) till you've made room and walk over it.
- **The Hearthstone** (a round button bottom left, always shown, even inside the town it's set to; hidden only on the gryphon and as a ghost): a **5 s**
  cast (he raises his hands in KayKit's `Spellcast_Long`, a blue light gathering round him), then you're **back at your
  home inn**, by the tavern's door, wherever you were (a short fade while it comes in). **No cooldown.** Moving, attacking, an ability, tapping an
  enemy stops it ("Interrupted"); each hit you take sets it back 1 s. It takes you off the horse and
  turns auto attack off. A cast bar shows over his head, the inn's town under it.
- **Your home inn** (Steve 2026-12-18): the city and **every settlement has a tavern**; tap it within `HEARTH.inn` (9 m) of
  its middle and its **innkeeper** asks "Make this inn your home" (Welcome back, if it already is), and the Hearthstone
  brings you there from then on ("<Town> is now your home"). Until you pick one it's **Lionsford's**, in the Goldmeadows
  (`HOME`, `homeOf` in `sim.ts`). Kept with the character for good (`Recent.home`). Taverns are only for this (no selling
  or training there), and a tavern **glows** like the other buildings you can use while it isn't your home.
- **Auto-run** (a round button beside the Hearthstone, its icon a painted boot in the colours of the boots he wears, `src/ui/gearIcons.ts`; Num Lock on a keyboard): tap it and he runs on
  the way the camera looks with no thumb on the screen, the button lit gold; swiping above him turns the camera and so
  steers him, as WoW's mouse-turning. Tap it again, push to move (stick, Charge's wheel or the keys), cast the
  Hearthstone, fall, fly or log out and it stops. Ghosts can auto-run back to their corpse.
- **Play goes on** until you quit (pause → **Quit**, straight to the character select with no summary; Change character
  only steps out).
- **Falling** (2026-12-16, Steve: "run back to their corpse like in WoW") doesn't end it. You lie where you fell and
  everything that was after you gives up and walks home, healing (a boss too); "You died." and **Release Spirit**. You
  rise as a **ghost** at the zone's graveyard (by its flight master; in the city, the tavern's door), the world grey and
  cold, a pale see-through ghost of yourself, running **1.5×** your pace (`GHOST` in `tuning.ts`). Nothing sees you or
  wakes for you; no abilities, Hearthstone, quests or flights. The waypoint arrow (always, whatever Settings say) and a
  skull on the maps lead back to your body. Within **14 m** of it, **Resurrect** brings you back where you stand, with
  **half** your health (rage, Focus, Mana and Energy as they were); the Hunter's pet comes to your side. No timer, no
  spirit healer, no sickness (nothing may run out with time). Each fall counts towards Deaths.
- **Greens:** a cleared camp gives one **20%** of the time up to level 10, **15%** after (`LOOT.campChance`) (camps no longer count towards anything else); **10%** of those are a **blue** instead (`LOOT.blueChance`; with rare elites, the only blues: quests give greens).
  **Gear is looted, not dropped on the ground** (Steve, 2026-12-17): the green goes into the body of the last of the camp
  to fall, a rare elite's blue and an epic into the killer's own body, and you take them with **Loot** along with any
  quest items (AoE, as above). A body with loot in it glows, pulsing, under a soft halo with bright glints drifting up off it (Steve: "needs to be more obvious"), all tinted by the best in it (purple an epic, blue a blue, green a green, gold quest items, grey only greys). Each item looted floats up over your head in its rarity's colour, as WoW's (grey, green, blue, purple), several at once stacked (Steve).
  With the bag full, what doesn't fit stays in the body ("Bag full"), and a body holding anything of yours never sinks
  away, and its mob doesn't come back while it does (nothing earned runs out with time). Only a quest's reward with a
  full bag still lands at your feet under a beam; walk within **2.6 m** to pick it up.
- **The arrow** (off unless switched on: Settings → Waypoint arrow, `warrior-guide`) is a guide, as in Diablo III, sitting at the edge of the screen on the side the target is (clear of the
  bars at the top and the buttons at the bottom). It **always** points to the nearest of the taken quests' mobs (one already
  up, or the nearest camp of them), or a giver with a quest done (or, with nothing taken, one with a quest on offer), **down the way you'd walk**: it finds the shortest way along the paths and trails
  and through the areas' passages and open cells (The Highbough Wilds' glades and the woods' edges too; never across an area's wall) and points at a spot 12 m
  along it, worked out four times a second. While a boss is up it points to him. Hidden once the target's on screen, or within 12 m.
- **Exploring** (Steve, 2026-12-16, as WoW; it took over the 2026-12-15 landmark discovery XP): each of a wild zone's
  chunks is a **place** (`src/engine/explore.ts`), named after its landmark if it holds one (`MARK_NAMES` in
  `landmarks.ts`) or else after its design ("The Long Grass"; a design laid twice in a zone gets the way it lies from the
  zone's middle in front: "The Northern Long Grass"). Walking into a place (the settlement's too, the first time)
  brings up "Discovered: [its name]" and gives **0.5% of the XP your level takes**, rounded but at least 1 (`DISCOVER`; 1 XP in the first five levels, about a fifth
  of a level for a whole zone; Steve 2026-12-17: it was 0.1 × a quest's and walking out of the city reached level 3), **once, kept for good** per zone
  (`Recent.explored`, the character's; Steve 2026-12-17, as WoW's map). The zone map hides places not yet found under a
  soft grey fog; quest objectives, givers, the flight master and loot show on it all the same, and the mini map
  is never fogged (as WoW's). Every place of a zone found: "[zone] explored" (and its achievement, "Explore [zone]").
  Not in the city.
- Health comes back at **8 per second** after **5 s** without being hurt.
- Stats are kept behind the scenes (time played, enemies defeated and a count of each enemy type, greens found)
  for the achievements; there's no Stats screen.

## Who lives where (checked against WoW, 2026-12-17)
Steve: each mob kind lives where its WoW counterpart does; a kind shared by two zones only where it would be odd missing from
either; zones kept near the same number of kinds. Moved: the orcs out of the Highbough Wilds (Feralas has none) to the swamp
(the Wetlands' Dragonmaw) and the dragon peaks (the Burning Steppes' Blackrock); the Mossjaw trolls out of Highbough (the
Hinterlands' alone); Crystalback Basilisks from the red canyons to the jungle (Stranglethorn's crystal basilisks); Cliffwing
Chimaeras from the red canyons to Dun Khaldar (Winterspring's chimaeras); the red canyons' kodos left to the Barrens. Added
to a second zone: yetis to Highbough (Feralas's Feral Scar), murlocs and tideseers to the Goldmeadows (Elwynn's and
Westfall's coasts; they keep to the water, below), Dune Raptors to the jungle (Stranglethorn's), furbolgs to Dun Khaldar (Winterspring's Winterfall),
ogres to the Verdant Fells (Arathi's Boulderfist). Put back in camps after the cave went (they had dropped out): Shadeweb
Widows and their Widows' Hollow to the haunted woods (Duskwood's), Gloomfang Bats and Pallid Nightwings to the haunted
woods, Gravelback troggs and Cragfist Elementals to the red canyons (the Badlands', at the Crystal Field). Then (Steve):
no Blightsworn Necromancers or Mossrot trolls in the Plaguelands (out of every camp for now), and the Mournveil banshees
moved to the haunted woods, as Silverpine's; no Charnel Devourers (the grubs alone); the Rimrock Giants moved from the red canyons to the Sorrowtide Coast (Azshara's
cliff giants), and the goblin crews and their shredders from the red canyons to the jungle (Stranglethorn's Venture Co.); ogres to the desert (Tanaris's Dunemaul), and orcs to Mistvale (Ashenvale's Warsong
loggers).

**Murlocs only by the water** (Steve, 2026-12-17): murlocs and tideseers (`BY_WATER` in `world.ts`) are only given the
camps, and mob areas, with water within 3 cells (12 m: `shoreOf`, the shallows, pools or the cove's sea; never the crater's
tar), and their lone wanderers are spread only within that reach of it. The first area by the water in a zone that has
murlocs goes to them. The Goldmeadows got water for them: a lake beside the Lakeside Keep and a link chunk, the Crystal
Mere (a mere in open grass, as Elwynn's Crystal Lake), which every layout deals at least once; the farmland keeps off it.
`src/engine/chunks.test.ts` checks every murloc stands by water and that the swamp and the Goldmeadows always have some.

Then the census (every Classic zone's creature list against ours, the Claude Doc "Zone mob census against Classic WoW";
Steve took the musts): Highbough gained gorillas (Feralas's Ironfur gorillas); the Weeping Fen got Sludgeroot Creepers (fen creepers), red
whelps and drakes (Dustwallow's and the Wetlands' red flight) and raptors; the Ashen Steppes' dragonkin are all black
(Blackscale Whelps, Drakes, Broodguards and Flamecallers, and the Ember Wyrm drawn black to match), red in the Fen alone;
the desert got hyenas; the haunted woods zombies; Dun Khaldar Icepelt Sabercats (frostsabers) and moonkin; the Sorrowtide
Coast satyrs (Azshara's Haldarr); the canyons centaurs (Desolace's Kolkar), kodos back and troggs; the crater silithids
(Un'Goro's hive) and a new model, the Ridgesail Basker (Un'Goro's diemetradons); the Verdant Fells Emerald Oozes (Jade Oozes), Blackveil Footpads and Mystics (the Syndicate) and
raptors; the Barrens harpies; the Jadeblight Weald Rotpelt Furbolgs (Deadwood). The new kinds are recoloured models
(TINTS in `src/ui/models.ts`), with the parent's numbers.

| Zone (WoW) | Kinds | Mobs |
|---|---|---|
| The Goldmeadows (Elwynn, Westfall) | 13 | boars, timber wolves, Redmask outlaws, gnolls, kobolds, murlocs, harvest golems (no spiders: too menacing for the starting zone, Steve 2026-12-17) |
| The Highbough Wilds (Feralas) | 13 | treants, ogres, timber wolves, gnolls, hippogryphs, faerie dragons, yetis, gorillas |
| The Weeping Fen (Wetlands, Swamp of Sorrows, Dustwallow) | 12 | murlocs, crocolisks, bog oozes, adders and serpents, orcs, fen creepers, red whelps and drakes, raptors |
| The Sunscorch Expanse (Tanaris, Silithus) | 13 | bandits, scorpids, vultures and rocs, Dustmane trolls, silithids, air elementals, ogres, hyenas |
| Duskpine Forest (Duskwood, Silverpine, Tirisfal) | 15 | skeletons, the Deathless, worgs and worgen, widows, bats, banshees, zombies |
| Thornmaw Jungle (Stranglethorn) | 15 | Vinefang trolls, tigers, panthers, gorillas, basilisks, raptors, goblins and shredders, Redwake pirates |
| Dun Khaldar (Winterspring, Dun Morogh) | 13 | leper gnomes, grizzlies, yetis, Icetusk trolls, furbolgs, chimaeras, frostsabers, moonkin |
| The Ashen Steppes (Burning Steppes, Searing Gorge) | 12 | black whelps, drakes and drakonids, fire elementals, Embervein dwarves, orcs, ogres |
| The Sorrowtide Coast (Azshara) | 12 | naga, water elementals, snapjaws, crabs, makrura, Redwake pirates, Rimrock Giants, satyrs |
| The Skyspire Canyons (Stonetalon, Thousand Needles, Desolace, Badlands) | 14 | harpies, tauren, canyon wolves, wind serpents, troggs, rock elementals, centaurs, kodos |
| Mistvale (Ashenvale, Darkshore) | 14 | orcs, night elves, furbolgs, lurkers, moonkin, dryads, owls, stags, apparitions |
| Emberfern Crater (Un'Goro) | 13 | sail-backed baskers (diemetradons), raptors, devilsaurs, pterrordaxes, tar oozes, tar beasts, fire elementals, gorillas, silithids |
| The Blighted Marches (the Plaguelands) | 16 | the Scourge, skeletons, the Crimson Oath, plagued beasts |
| The Verdant Fells (Hinterlands, Arathi) | 12 | Mossjaw trolls, gryphons, owlbeasts, Silvermane wolves, ogres, jade oozes, the Blackveil, raptors |
| The Sunparched Reach (the Barrens) | 14 | centaurs, lions, thunder lizards, striders, kodos, quillbacks, raptors, hyenas, harpies |
| The Jadeblight Weald (Felwood, the Blasted Lands) | 14 | satyrs, the Legion's demons, the Ebonpact, Rotroot Flayers, Rotpelt Furbolgs |

## The world: zones
- **Zones**, each its own map (a zone's seed is a seed of its own under 2²⁴ plus its place in the list times 2²⁴,
  `zoneSeed` in `src/engine/world.ts`): **the town**, kept from run to run (its seed is the character's, `townSeed`,
  changed only by New town), and the zones out in the wild, **each one fixed, hand-designed map, the same every visit
  and for every character** (Steve 2026-12-17; its plan in `src/engine/plans.ts`, below; the seed only names it):
  **The Highbough Wilds** (the forest) and a zone for each biome: the Goldmeadows (the starting zone), cave, swamp, crypt, desert, haunted woods,
  jungle, snowfields, dragon peaks, pirate cove, red canyons, Moonwood, Emberfern Crater, the Barrens and the Jadeblight Weald (a new zone goes on the end of `ZONES`). Each is the same size:
  **7 × 6 chunks** of 64 m (448 × 384 m). **Only the zone you're in is laid out in the view and drawn**; which zones
  have enough of a quest's mobs is judged from a layout of each from the town's seed (camps only, no scenery).
- **Flight paths** (Steve 2026-12-17, "Make the flightmaster change"): a zone's flight master flies you there only once
  you've **found him**, walking up within `HEARTH.talk` (5 m) of him (`findPath` in `sim.ts`; event `flightPath`, the
  banner "[settlement] flight path discovered"; till then his wing overhead and his mark on the maps are green, as WoW's,
  gold once found), kept with the character for good
  (`Recent.paths`; a character from before keeps the zones it had handed quests in). The city's is known from the start;
  a new character walks out of its grand north gate to the Goldmeadows. The Hearthstone still takes you to your home inn. While the
  quests' zone isn't found yet, the flight master's list shows it at the foot, dashed, "Flight path not found: walk
  there, by way of <the next zone>" (`nextZone`: the fewest passes), and with nothing else to do the maps and the arrow
  lead to the pass on the way there instead of to him (`onward`).
- **The flight master**: one in your city, where you start (a gold **wing** over his head, a flag of the town's
  colour behind him; the wing on the maps too), and one in each wild zone's **settlement**, where you land. **Tap him** within 5 m: a list of
  the city (with its name) and every zone out in the wild open at your level but the one you're in (by name; those not open yet greyed at the foot, what each waits on under its name, "Unlocks at level N" while you're below it, then "N more quests in <the zone before>", and the level-up banner names a zone opening at that level), one full-width button to a row (Steve 2026-12-16), each with its painted icon on the left (`public/zones/<zone>.webp`, made by `scripts/blender/zone_icons.py` from its game-icons symbol `zone_<zone>`; the city the Alliance lion), the quest zone on top, a little taller; it (and the city, with a
  talent point to spend) come first, edged and lit gold, "Quests" (or "Talents") under their name. Pick one and **his gryphon flies you there in real time** (Steve 2026-12-17: "have gryphons fly you there in real time, not just a loading screen"): up from beside him and out over the zone the way the other lies on the world map (`bearing`, from `WORLD_GRID`), `FLIGHT.speed` (34 m/s), `FLIGHT.alt` (26 m) up, climbing and coming down over `FLIGHT.climb` (70 m); `FLIGHT.past` (30 m) out past the zone's edge, in the clouds (the mist, thinner in the air: 10 to 52 m), the zone you're bound for comes in under you without a break (the zones between are passed over in the clouds) and it flies on in over it and lands by its flight master (`fly`, `flyOn` and `inbound` in `sim.ts`; `Player.flight`, its leg 0 out, 1 in; events `takeoff`, `flew` with `shift`, `landed`). While you fly nothing about you stirs: no fights, no Hearthstone, nothing to steer (a flight across the map takes 10 to 20 s). You land beside its flight master, its camps asleep. Loot lying
  about comes with you; whatever was fighting you, and a boss, stay behind.
- **The Hearthstone** brings you back to your home inn (Lionsford's till you set another at a tavern), by its door.
- **Place names** (`src/engine/names.ts`), the same every visit (Steve: no made-up names drawn afresh): each wild zone
  has a name in WoW's style with the mood of the WoW zone it is closest to (familiar, but genuine alternatives,
  not parodies: Steve), and its settlement one in the spirit of that zone's best-known town:

  | Zone (code) | Name | Settlement |
  |---|---|---|
  | forest | The Highbough Wilds (Feralas) | Starplume Hold |
  | cave | Ironvault Deeps | Stonebeard Dig |
  | swamp | The Weeping Fen | Blackfen Hold |
  | desert | The Sunscorch Expanse | Rustwater |
  | snow | Dun Khaldar | Brewhold |
  | peaks | The Ashen Steppes | Cinderwatch |
  | haunted | Duskpine Forest | The Ossuary |
  | plains | The Goldmeadows (the starting zone: Elwynn and Westfall) | Lionsford |
  | barrens | The Sunparched Reach (the Barrens) | Southwind Crossing |
  | jungle | Thornmaw Jungle | Smuggler's Hook |
  | cove | The Sorrowtide Coast | Moonspray Point |
  | canyons | The Skyspire Canyons | Windcrest Post |
  | moonwood | Mistvale | Elunara |
  | crater | Emberfern Crater | Pathfinder's Refuge |
  | plague | The Blighted Marches | Dawn's Vigil |
  | hinterlands | The Verdant Fells | Gryphonroost |
  | felwood | The Jadeblight Weald | Thornbough Glade |

  Only the city has a name of its own (one of 24, kept from run to run). Landing in a wild zone brings up its
  settlement's name with the zone's under it, and walking out of the gate the zone's name alone (every stretch of the
  forest is the one zone, so walking between them names nothing). The city comes up with "City" under it.
- **Rolling ground** (`src/ui/terrain.ts`), only for show: every wild zone rises and falls in hills and hollows (up to
  about 8 m from top to bottom, new every flight; Steve, 2026-12-16: "not all one flat surface"), and a zone's second
  country (the plains' highlands, the canyons' Desolace) stands **4.5 m** up on an upland with slopes a few cells wide.
  The hills ease down over 12 m to what's built level: the settlement or town, water, lava and the sea, an 8 m band
  inside the zone's rim, the rope bridges and each landmark's ground (which keep no upland either, bar the landmarks).
  Where they may rise and the upland's lift are a map, a texel a cell, that the shaders and `heightAt` read alike; the
  floors are baked from it in 2 m squares, and water and lava sheets are cut in 4 m squares. The rules stay on the
  flat: walking, reach and range ignore the hills.
- **The Highbough Wilds is a wild zone like the rest** (Steve, 2026-12-16: "It should just be another zone"): laid out by the same
  code (`biomeZone`, its ground a `Cave` like the others', the woods its solid cells), with its own deck
  (`src/engine/chunks/forest.ts`): the Woodgate (the settlement), the Old Ruins (the boss's lair, in a great glade; the
  ruins' broken wall, 17 m round, and tiled floor round it), the Lumber Mill, the Old Tower and the
  Standing Stones in chunks of their own (landmarks in `ZONE_MARKS`, as every zone's, built from the town's and the
  forest's pieces), and links (twin woods, glades, the deep wood, long rides, a meadow, a round glade). Glades and roads
  are open ground; the woods are solid, so every wood cell touching a glade (corners too) always gets a tree and a bush
  or rock, never left bare (no invisible walls); they thicken from their edge in (by the distance to the nearest glade: Ultimate Nature oaks,
  birches and pines near the edge, the lighter pines further in, now and then one of the ancient giant trees or a
  Highborne ruin deep in), the odd lone tree out in a glade. Its mobs (`TIERS`) are in mob areas like every zone's, a
  landmark's chunk its landmark's people. One name, the Highbough Wilds, all through.
- **Hand-built chunks** (Steve, 2026-12-16; `src/engine/chunks.ts`, plan: `docs/zone-chunks.md`): **every wild zone**
  (The Highbough Wilds too) is laid out from a deck of designed chunks instead (`src/engine/chunks/<zone>.ts`; the red canyons'
  hand-drawn, the rest drawn by `scripts/chunk-decks.py` from shared shapes: a hollow, a ring, a ridge, a mass at one
  side or open ground round each landmark; twin masses, scattered spires or copses, one great mass, broken ridges,
  open flats or a round hollow for links). Each zone's own country fills the rock: the cave's rock masses, the swamp's
  thickets with pools of water, the snowfields' pine stands, the jungle's and Moonwood's thick groves, the desert's
  outcrops, the dragon peaks' black crags with lava pools, the haunted woods' dead wood, the plains' copses and
  highland chunks (the farmland round its farmstead, off the other landmarks), and the pirate cove's palms and rocks,
  its north row all shore chunks with the sea (never turned; the lair the row below), the sand along the sea its
  shallows. Map letters `~` (shallow water, walkable) and `v` (deep water or lava, not walkable) besides the canyons'.
  Each chunk is a 22 × 22 cell map (**88 m** square) of open country: rock, open ground, chasm, bridge, camps, its
  landmark, the boss's lair, the settlement's yard. A zone is **5 × 4 chunks** (440 × 352 m), each placed where the
  zone's **plan** puts it (below; before the plans they were dealt afresh every flight), turned and mirrored from the
  zone's own fixed stream (the settlement and shore chunks never turned). Open world, not a maze (Steve: "not
  obvious it's made up by a grid ... not a labyrinth"): chunks open into each other on every side; the ground is read
  through a smooth **warp** (up to 3.5 cells), so seams and straight edges bend away, lone crumbs of rock are tidied, a
  rim of rock 1 to 4 cells deep (by noise) closes the zone, and the second country (Desolace) lies in a ragged round
  patch on its chunk. Camps, landmarks, the lair and the yard stay where the map puts them with clear ground round
  them; whatever can't be walked to from the settlement becomes rock. **Roads** aren't in the maps: they're found after,
  from the settlement's gates to each landmark and the lair (nearest first), the cheapest walk over open ground (dearer
  beside rock, a little wander, cheaper along a road already laid and over bridges), two cells wide, drawn as soft
  paler dirt. A set piece's camps are its landmark's people (`markMobs`) when its tier has any; camps' tiers go by the
  walk from the settlement as elsewhere. **Chasms** can't be walked into (the warp fades out near a bridge so the gorge
  meets it square); the ground is cut 7 m deep under them (`groundAt` in `terrain.ts`: only where every cell a point
  touches is chasm, so the lip stays at the top), and a **rope bridge** (`lm_rope_bridge`, 16 m) crosses each; a gorge
  can also be walked round. The canyons' deck: the Landing, the Matriarch's Crag (lair), six landmark chunks (Harpy
  Roost Crag, Wolf Den Hollow, Totem Ground, Bramble Hollow, Raptor Ridge, Bone Flats on grey Desolace ground) and
  seven links (Twin Mesas, Spire Field, the Great Mesa, Broken Ridge, Rope Bridge Gorge, Red Flats, Grey Flats).
- **Zone plans** (`src/engine/plans.ts`, `docs/zone-plans.md`; Steve 2026-12-17: "the zones and mobs still feel so
  randomly placed", then "build all the zones", keeping each zone's essence and feel): every wild zone is **one fixed
  map**, laid out from `PLAN_SEED` whatever the seed. The plan names the chunk in each of the 20 slots (north row
  first; the settlement where the WoW zone's best-known town is: the Reach, Mistvale and the Goldmeadows in the middle, Duskpine and the
  Marches east, the Expanse and Crater north, the Highbough Wilds and Verdant Fells west, Dun Khaldar east of the middle, the
  Ashen Steppes south-west by its pass, the rest in the south row; main roads from the settlement's gates to the passes,
  two cells wide, the landmarks and lair on one-cell tracks off them; danger rising with distance from it) and what lives there, as `chunk[:mob][@tier][~lone][=Name]`: a
  **pocket** (`:mob@tier`) is about SPREAD.count lone wanderers of that kind, made of every group of the zone's tier
  table at that tier holding it (`planGroup`: its casters, leaders and machines come along), at tier 0 (by the
  settlement) to 3 (far out); **quiet ground** (`~lone`) has only `LONE` (3) of a wildlife kind wandering, or nobody.
  Pockets get tougher with the walk from the settlement (the far row's tiers above the near row's: tested), but
  **the way in** (the road from each pass from an easier zone, or the city, to the settlement's gates, `wayIn`; roads
  out toward harder zones keep their tiers) is the zone's easiest: every mob
  within `WAY_IN.reach` (30 m) of it is tier 0, and a quiet slot's wildlife all of it where any is that near (Steve
  2026-12-18: "level 16 spiders on the path to the town"; tested), every
  kind in the zone's tier table has a home somewhere (tested), and a slot's `=Name` is its place name (exploring, the
  label under the minimap) in place of its landmark's. The maps are our own, not traced from WoW: each keeps the
  mood, ground and kinds of places of the WoW zone it stands for (the comment over each plan).
- **Walking between zones** (Steve 2026-12-17: "entrances and exits to each zone walkable"): a plan's exits
  (`side slot zone`) are **passes** through the zone's rim, `EXIT.wide` (3) cells across from the middle of the slot's
  edge out to the zone's box edge, the mountains outside parted round each mouth, the road run out to it. Walk over the
  mouth's line on the edge (anywhere `PASS.half`, 7 m, either side of the road) and you're in the zone beyond (any zone,
  any level: its quests wait on the level), **seamlessly** (Steve 2026-12-17/18: "remove loading screens between zones",
  "It needs to be seamless ... the adjacent zone has already started loading as I walk up to it", for every pass): you go
  on from just where you'd be were the two zones side by side mouth to mouth, facing the way you were, the camera as it
  was (`walkOut` and `travel(..., from, out, across)` in `sim.ts`; event `flew` with `walked` and `shift`). The drawing:
  within 330 m of a pass's mouth the zone beyond is got ready a step at a time (its layout, its hills, its ground and
  scenery: `prepareAhead` in `view.ts`), and within 260 m it's **drawn in place** past the seam, its ground moved so its
  pass meets ours (`lookAhead`): each zone draws only its own side of the line through the mouth (its scenery left out
  past it, its ground cut by a clipping plane: `setSeam` and `place` in `world.ts`), but for the mountains along the edge,
  kept by one side (the zone whose pass faces north or west); the two grounds blend across the line (Steve 2026-12-18: "a
  gradient between the 2"): each goes on 10 m past it, and the zone next door's is laid over yours, faded from whole
  10 m inside its side to gone 10 m inside yours (`BLEND`, `seamFade`, `blend` in `world.ts`); past the seam the hills are the other zone's (`setSeam` in
  `terrain.ts`, a second hills map in every shader), the ground along every pass's line level on both sides; the light,
  haze, grade, vignette and sky blend from one zone's to the other's over 45 m either side of the line (`caveMode`,
  `applyLook(a, b, t)`, a second `Sky` faded in). The same rule holds from either side, so crossing only hands the two
  over: nothing on screen changes. Every shader is the same in every zone (the hills' phases uniforms), so no zone change
  rebuilds them. The zone's name comes up, "Entering". Passes pair up on opposite sides (tested), each can be walked out of from its
  landing (tested); camps keep clear of them. The minimap shows each mouth as a pale blue arrow, and near
  one the label under it reads "Road to <zone>". The links follow WoW's (Steve 2026-12-17): the Goldmeadows north to Duskpine Forest, west to the
  Weeping Fen and east to the Ashen Steppes; Duskpine west to the Sunparched Reach and east to the Verdant Fells; the Fen
  north to the Reach and south to Thornmaw Jungle (Duskpine and the Fen swapped places, Steve 2026-12-17, so the road
  runs on zone to zone in level order); the Fells
  north to the Blighted Marches; the Reach north to Mistvale and west to the Skyspire Canyons; the Canyons west to the
  Highbough Wilds and south to the Sunscorch Expanse; the Expanse west to Emberfern Crater; Mistvale north to the
  Jadeblight Weald; the Weald north to Dun Khaldar; Thornmaw west to the Sorrowtide Coast (grid: `docs/zone-plans.md`). The city's
  grand north gate stands open (Steve 2026-12-17: "Have the city lead to the first zone", "Have the gate open north for
  the city, so you're progressing forwards", "Like stormwind, have a grander exit also"): a gatehouse of twin
  blue-roofed towers (`lm_city_gate`, `scripts/blender/city_gate.py`, drawn ×`GRAND.scale` 1.12 over the wall's gate
  section and its neighbours) in the middle of the north wall at the head of the main avenue (Steve 2026-12-17: "centre
  top, not top left"; the Wizard's Sanctum moved to the north-east corner to clear the avenue), and three pairs of stone heroes
  (`lm_hero_statue`) lining the road out (`GRAND` in `town.ts`); the road runs on to the city's pass (`townZone` in
  `world.ts`, `CITY_OUT` 26 m past the gate, the woods kept off it) and on to the Goldmeadows' south pass (the plan's
  `s 16 town`), arriving by the orchard south of Lionsford; walking back in lands you just inside the north gate. The
  whole world drawn as one map: project files `world-map/questfall-world-map.png`, grid in `docs/zone-plans.md`.
- **Settlements:** every wild zone has a small one where you land (`layTown` in `src/engine/town.ts`, kind
  `settlement`). Its **gates face its passes** (Steve, 2026-12-17: the way you walk in to find it): one in each wall a
  pass lies toward (`gates` from `layChunks`, the way out of each cut clear, the roads leaving from every gate). Only the
  fortified ones are **walled** (`WALLED`: the Reach, the Fen, Highbough, the Expanse, Dun Khaldar, the Marches, as the
  Crossroads, Menethil, Feathermoon, Gadgetzan, Everlook and Light's Hope); the rest are open villages and camps, no
  walls or towers, banners where the gates would be (Steve: "Not every settlement needs walls and gates though. Match
  the vibe of the zone"). Laid out with the zone: **48 × 32 m** (was the first town's 32 × 24; grown 2026-12-17 so its buildings, drawn bigger, have room; a tower at each corner, the
  south wall low) with its gates **open**, a well, two homes by the gate, a market (the only place to sell) and a tavern (its inn, where you can set your Hearthstone), a church, lumber mill,
  windmill or blacksmith, and two more homes (as many as fit); two guards inside the first gate, folk at doors and by the
  well, one or two walking; the **flight master** inside, near the first gate; **three quest givers** about its middle,
  at least 4 m apart (the quests, when the quests are in this zone; otherwise just townsfolk). The city has none.
  One of its north corner towers is a watchtower. A name of its own (one of 22, never a city's), and its own roof colour. No camp within 26 m of its middle or 14 m of
  its walls; the peaks' lava, the cove's sea and the swamp's water keep clear of it too.
  - **In the Highbough Wilds**, in the first chunk, against the north side of the forest's south edge: a gate toward each of its
    chunk's open edges (the north one first), the paths leaving through them. That chunk counts as the start for
    everything that grows harder further off.
  - **In a biome**, near the middle of its south edge: a yard carved round it (a cell beyond its walls), its one gate on
    the north, a passage on from it to its chunk's room. In the cave and crypt, a soft glow over the yard and a torch inside each corner.
- **Your city** (the town you set out from; labelled City) is a zone of its own: a big walled town in the middle of the grid, the forest thick all
  round it outside its walls. A city is a name (one of 24), a roof colour (blue, red, green or yellow, on its towers,
  banners and every building) and its own layout, all from its seed, so it's the same every run till New town.
  - **Buildings drawn 1.3× bigger** than the pack's (houses, tavern, smithy, church, market, mills, well and the trainers'
    halls; `BUILDING` in `town.ts`; not the walls, towers or clutter), in the city and the settlements alike, their footprints with them.
  - Walls **96 × 64 m** (grown from 64 × 48 with its buildings, 2026-12-17; the hand-drawn plan stretched 1.4 × 1.33 about the square) in 8 m sections (12 by 8; KayKit Medieval Hexagon, drawn 4× size), tall
    **watchtowers** (the pack's tall tower with a lookout) at the north corners and every other joint along the north and side walls, towers at the south corners; the south
    side, facing the camera, low. A gate near the middle of the south, east and west sides (a banner either side), all **shut** (the south
    one a plain wall; the others' doors drawn closed). Streets from each gate meet at a square where they cross, worn to soil.
  - The watchtowers stand square to the walls (not at random angles). The homes' and the tavern's walls are solid as
    invisible posts (`FOOT` in `town.ts`), not just a circle round the middle.
  - **Its zone is just the city in the forest**: the maps show the walls and 16 m of forest round them (the rest dark,
    the minimap zoomed in to 50 m), and no scenery stands past 40 m beyond that (as far as the camera sees from inside).
  - **Barracks** (a weapon rack either side of the door) and an **archery range** (three targets out in front) by the
    north wall either side of the main street, both drawn 1.6× the pack's size and 15% taller again (the pack makes them
    to fit one hex, no bigger than a cottage), and a **catapult** by the north wall either side.
  - Its buildings are set down where they fit, clear of the streets, walls and each other, each facing the nearest
    street: two homes first near where you start (so the town is round you from the start), a market and a well by the
    square, a tavern near it, then a blacksmith, a church, a lumber mill, a windmill and up to 18 homes; barrels, crates, sacks and
    buckets by their doors (kept off the way in), and lumber, long crates and wheelbarrows by the walls. A **path** (worn
    to soil, narrower than the streets) runs from every building's door to the nearest street, in the city and the settlements. You bump into the walls, towers and
    buildings, not the clutter.
  - **Townsfolk**, only for show (nothing in the game touches them; humans, dwarves, gnomes and Nightwood Elves in
    medieval clothes, `folk_<outfit>_<race>` from `scripts/blender/townsfolk.py`: townsman, labourer, cook, robed elder,
    goodwife, townswoman, lady and lass, the guards in mail and the town's blue tabard; quest givers who'd wear it, such
    as wardens and sergeants, keep their class's gear; loaded behind the
    loading card ("Writing your adventure"), with its scenery, so nothing pops in): two guards inside a settlement's gate, either side of the street (the city has only its gate warden, at the north gate); someone at a few of the doors; two chatting
    by the square; four to six walking the streets between the gates and the square, pausing at each end. Those
    standing turn to look at you within 6 m and wave the first time you come within 3.5 m (again after 12 s).
  - No camps or mobs in the city's zone.
- The forest's chunks are joined like a maze: a random spanning tree from the start gives the **open** edges (a path
  crosses each), and about two in three of the others open too (`OPEN_EDGES`); the rest are **ridges** of rock and trees along the border, half
  of them with a gap in the middle; a ridge wanders up to 3.5 m either side of its border. Each forest chunk has a node
  near its middle (nudged up to 10 m); paths join the nodes across the open edges, crossing each border at a random
  point and bending on the way (each leg's middle pushed aside by up to 30% of its length).
- **Camps:** the ruins sit in the forest chunk furthest from the start, with a camp inside; every other forest chunk
  (but the town's) has **two or three camps** (three in two chunks in five, and in every dead end) round its node,
  14–21 m out and at least 17 m apart, each down a short bending trail of its own. What a camp holds depends on how far
  the chunk is from the start along the paths. Highbough is Feralas (Steve, 2026-12-15): Oldbough treant groves (two
  stompers, tanglers with them from the second tier on), ogre camps (bruisers, a twinmage among the bigger ones), Redmask
  cutthroats (a firebrand with them from the second tier on; until the starting zone takes them), gnoll packs (a
  spirithowler, then a mauler leading), orc warbands (grunts and a doomcaller, with the wolves they keep), Mossjaw troll
  war bands from the second tier on, flocks of Duskplume hippogryphs and flights of Glimmerwing faerie dragons (both
  moved from Moonwood, as Feralas's Frayfeathers and sprite darters; the darters passive until hit), and wolf packs. Its
  goblin crews and their shredders moved to the red canyons (Venture Co.). The look (deeper green than any other zone, and thick, Steve 2026-12-16): tall oaks and willows in a deep emerald,
  warm green with mossy trunks (`fe_*` in `src/ui/world.ts`'s ALIAS), the ancient giant trees rising through the woods
  (about one cell in sixteen past 5 m from a glade), mossy boulders, dark-green undergrowth even in the glades, waist-high ferns and grass and moss underfoot, under a golden
  afternoon sun and a green-gold haze.
  Wolf packs keep to themselves, never mixed in with ogres or bandits (the forest's stags and foxes moved to Moonwood, 2026-12-14).
- **Landmarks:** four forest chunks (not the town's or the ruins') each have one, a kind to each, as one of their
  camps' spots, in a clearing of its own, its front toward the node and its camp in front of it:
  - **Lumber mill** (13 m clearing): the mill, log piles, lumber and a wheelbarrow, the stumps of felled trees round
    it. Redmask outlaws, 3 to 6 (cutthroats, with a firebrand or two from the second tier on).
  - **Abandoned tower** (11 m): a tall tower among fallen stones, a broken wall round it open at the front. An ogre
    (two from the second tier; a twinmage with them in the third; two bruisers and a twinmage in the last).
  - **Standing stones** (11 m): a ring of tall rocks, open front and back. A wolf den, 3 to 6 wolves.
- **The wild zones' landmarks** (`src/engine/landmarks.ts`, models by `scripts/blender/lm_*.py`): every wild zone has at
  least three (Steve's rule, new zones too; `landmarks.test.ts` checks each fits on every layout), placed (with a random stream of their own, so the rest of the zone lays out as
  before) behind a camp at least 40 m from the flight point, on ground with room for it (shallows allowed only for the
  sunken temple), clear of the lair, the other camps and each other. A camp of the landmark's own people is
  chosen if one has room, any other if not; the camp keeps its mobs. The landmark faces its camp and the flight point;
  its ground is kept clear of the zone's own scattered scenery; big pieces collide through invisible `_block` circles.
  - **Dragon peaks:** a dragon's skeleton (13 m; drakes, drakonids or whelps), with obsidian spires and basalt round it;
    the Embervein forge (8 m; ironguard and firebinders): hearth, chimney, anvil, trough, bellows, slag.
  - **Pirate cove:** a shipwreck rolled on the sand, her mast down (12 m; the drowned or corsairs), barrels, chests,
    driftwood, crab pots, a rowing boat, nets.
  - **Haunted woods:** a ruined chapel with its bell tower (11 m; ghosts, wraiths or witches), a lych-gate and graves
    in front, a gallows.
  - **Plaguelands:** the plague camp (9 m; the Cult of the Damned's, necromancers, zombies or ghouls): ragged tents,
    glowing vats, a plague cart, a cauldron; the bone pit and the ritual circle.
  - **Moonwood:** a moonwell (9 m; druids or sentinels), glowing, curved spires over it, columns and an elven arch.
  - **The Jadeblight Weald:** the satyrs' fel circle (8 m, moved from Moonwood); a Demon Gate (9 m; dreadlords, felguards,
    imps or the Ebonpact), a Legion portal of horned black stone round a sheet of fel fire on a rune-cut dais, braziers
    burning green; the Tainted Moonwell (8.5 m; satyrs or flayers), Moonwood's well gone fel green among stained columns;
    the Infernal Crater (9 m; infernals or felhounds), a scorched pit ringed by thrown-up rock round a fallen infernal's
    stone heart cracked with fel fire; and the Jadefire Springs (8 m; flayers, felhounds or succubi), three rims of dark
    stone brimming with glowing jadefire under a dead black tree (`scripts/blender/lm_fel.py`).
  - **Wild plains:** a centaur camp (10 m): hide tents round a fire pit, bone fences, two skull totems.
  - **Cave:** a mine head in a heap of rock, rails, a loaded cart (9 m; kobolds). **Crypt:** a mausoleum with obelisks
    and graves (9 m; skeletons). **Swamp:** a sunken temple, columns, a great stone face, murloc huts (10 m; murlocs or
    mirefins). **Snowfields:** a wrecked gnomish machine, its rotor and cogs in the snow (9 m; leper gnomes).
    **Jungle:** a troll ziggurat with a tiki shrine, tikis and torches by the stair (12 m; trolls).
  - **More of them (three or more to a zone):** an ember altar of basalt teeth (peaks; fire elementals); a naga shrine
    with a stone serpent over a glowing pool (cove, shallows allowed; naga) and a pirate lookout on stilts (corsairs);
    a hedge witch's hut on stilts (haunted; witches); a furbolg den in a great hollow stump (Moonwood; furbolgs) and a
    spiders' web nest (Moonwood's lurkers; the cave's spiders, among rocks); a great beast's bones and a watering hole
    (plains; bulls and plainstriders); a grove of giant glowing mushrooms (cave; mushnubs); a bone pit (crypt; ghouls) and a ritual circle of
    rune stones (bonecallers); a fisher's stilt hut (swamp); a
    yeti's cave (snowfields); a colossal statue buried in the sand,
    a bandit camp of striped awnings round a fire and a sand troll altar (desert); a harpy roost on a crag, a Blackmane
    great totem, a quillback bramble den and a wolf den in red stone (red canyons).
  - **And more (five to a zone, the graveyard aside):** an Embervein gate cut into a basalt crag, stone dwarves guarding it
    (peaks; ironguard), and a dragon's clutch of eggs in embers (whelps, drakes); a pirates' jetty over the shallows and
    a dug-up treasure chest with its digger's skeleton (cove); a ruined barn (haunted; zombies) and a ring of black
    pillars round a spectral brazier (wraiths, ghosts); a night elf sentinel tower (Moonwood; sentinels, druids) and a
    satyrs' fel circle of toppled white stones (the Jadeblight Weald since 2026-12-16; satyrs and the Legion's demons); a centaur barrow ringed with standing stones and a raided
    caravan (plains; centaurs); a glowing crystal outcrop (cave; rockcallers) and a kobold candle camp (kobolds); a great
    mangrove on arching roots (swamp, shallows allowed; crocolisks, serpents, adders, frogs) and a bubbling ooze pit (oozes, mirefins); a leper
    gnome drilling rig with leaking green barrels (snowfields; gnomes) and a crown of ice spires (snowlings); a fallen
    troll idol's head (jungle; trolls); sandstone
    temple ruins (desert; sand trolls) and an oasis under palms (pricklings); a raptor nest under a red overhang (red
    canyons; raptors); a Westfall-style farmstead (plains, 2026-12-15; harvest golems): a timber-framed farmhouse under a
    red roof, a windmill, a fenced wheat patch, haystacks, a pumpkin cart and an empty scarecrow post. And the harvest golems keep to
    **the farmland** (2026-12-15, Steve: "its own chunk, that gracefully changes to the rest of the zone"): one big stretch
    of lowland per plains map, about 60 m round (never in the highlands, away from the flight point), the farmstead in
    it, every golem camp in it and no other camp (a camp there is always the golems'; one outside never). Its fields lie
    in plots, each one crop (bare dusty soil thinly sown: wheat, stubble, sprouts, a few pumpkins), with grassy tracks
    between them; the plots thin out toward its edge, and the edge frays cell by cell into the plains (and toward the
    highlands), so it fades in. Between the fields its own ground: a dry, dusty olive floor, short yellowed grass and
    stubble, the odd lone oak, hedge bush and haystack. Broken fences along some field edges; round bales, square bale
    stacks, barrels, crates and sacks about the fields and tracks. All flat, no collision; no other landmark stands in it.
  - The peaks also scatter obsidian spires and basalt columns as scenery, and the cove driftwood, seaweed and crab pots.
  - **Scenery sized like its WoW zone's** (2026-12-19, Steve: "Match every one of our zones to the equivalent wow zone in
    terms of environment"; zone by zone in `docs/environment.md`): trees in open ground and woods you walk through are
    grown by the zone's `TREE_GROW` (`src/engine/world.ts`, 1.3 to 2.8) and thinned to keep the same cover (about
    2.2 / grow² of them kept, so a wood is fewer, bigger trees); tall ones are drawn with their trunk stretched (`tall_`
    kinds, `lifted` in `src/ui/world.ts`) so the crown sits over the camera. Walls of trees you can't walk through are
    left as they were. Each zone's edge is ringed by crags of its own rock (`lm_crag_a/b/c`, tinted by `CRAG_ROCK`), not
    the pine mountains, and straight stretches of road get fences (and Duskpine's lanterns) by `ROADSIDE`.
    The swamp's thicket rims stay low (reeds, bushes, thin palms; willows only in a thicket's heart), so the Fen is
    open marsh as the Wetlands. Grass, flowers and low ferns are sized to the hero (about 1.65 m, short in the leg) as WoW's
    are to theirs: grass to his knee or shin, flowers about his ankle (`SIZE` 0.55 in `src/ui/cover.ts`, `LOW_FIT` in
    `src/engine/world.ts`). Ground cover is drawn only within 38 m; past that the ground's painted grass carries it
    (Steve: a high frame rate first, texture over geometry). The Reach's ground is khaki grass with patches of
    rust-red dirt, as the Barrens'.
  - **The WoW zone census's** (2026-12-16, Steve: "ensure all WoW landmarks outside of dungeons are considered"; the
    census doc lists every Classic zone's named places and what became of each): 45 more, each a set piece chunk of its
    zone's deck and a model of its own (`scripts/blender/lm_census.py`, `lm_census2.py`, `lm_census3.py`), camp mobs in
    brackets. **The Goldmeadows** (Elwynn and Westfall, Redridge and Loch Modan folded in): the Old Windmill (harvest
    golems), the Burnt Village (Redmask outlaws), the Gnoll Camp, the Lakeside Keep with its bridge (gnolls) and its lake beside it, the Old
    Orchard (boars among the windfalls; `lm_orchard.py`, in the Old Dam's place, 2026-12-17), the Abbey (wolves, boars), the Mage's Tower (outlaws). **Highbough Wilds:** the Fallen Citadel and the Ogre
    Camp (ogres), the Twin Colossi (hippogryphs, treants), the Dream Gate (faerie dragons, treants). **Blighted Marches:**
    the Scourge Ziggurat, the Plague Cauldron, the Fallen Gate, the Hero's Tomb, the Necropolis hanging overhead on chains
    over a ring of rock (the Scourge). **Thornmaw Jungle:** the Blood Arena (trolls), the Hunters' Camp (tigers, panthers,
    gorillas). **Duskpine Forest:** the Dark Keep (worgen), the Dark Spire (skeletons). **Mistvale:** the Starfallen Ruins
    (apparitions), the Great Glaive (moonkin), the Moon Tree with its stair (dryads, druids). **Sunscorch Expanse:** the
    Scarab Gate (silithids), the Hourglass Cave (scorpids, air elementals). **The Barrens:** the Watch Post (centaurs).
    **Emberfern Crater:** the Hot Springs (gorillas, pterrordaxes, baskers), the Fungal Rock (the giant mushrooms). **Weeping Fen**
    (Wetlands folded in): the Burnt Inn (crocolisks, serpents), the Dragon's Cave (red whelps, drakes). **Dun Khaldar:** the Mountain Gate (leper
    gnomes), the Snowbound Ruins (Alterac's; bears, yetis), the Frozen Lake (yetis). **Ashen Steppes:** the Slag Pit (dwarves,
    fire elementals), the Black Crag behind a lava moat with its chain bridge (dwarves), the Ash Pillar (fire elementals).
    **Sorrowtide Coast:** the Drowned Ruins (a shore chunk; naga), the Lighthouse (crabs, snapjaws), the Shark's Maw
    (makrura, crabs). **Jadeblight Weald:** the Shadow Hold (the Ebonpact). **Greycrag Fells:** the Violet Dome (the Syndicate's
    footpads and mystics). **Skyspire Canyons:** the Dig Site (troggs), the Great Lift (wind serpents,
    basilisks), the Salt Flats Track (basilisks, kodos).
  - **The landmark fit review** (2026-12-17, Steve: "a review of other landmarks that need repositioning or swapping";
    every landmark's own mobs checked against the camps of its zone): the Highbough's Farmstead went (its orcs left Feralas,
    and the Goldmeadows has one); the Logging Camp moved from the red canyons to **Thornmaw Jungle** with the goblin crews and
    their shredders (Stranglethorn's Venture Co.), in the Jungle Huts' place (their tribesmen camp nowhere); the canyons' Oil
    Derrick went with the goblins. The **Weeping Fen**'s Wasp Hive gave way to **the Orc War Camp** (the Wetlands'
    Dragonmaw: three hide tents and a war banner with a black claw inside a crescent of sharpened stakes, a fire ring, red
    dragon eggs in a straw nest under a chained post; orcs, doomcallers, red whelps and drakes), and **Dun Khaldar**'s
    Longhouse to **the Frostfur Den** (Winterspring's Winterfall: a great hollow pine stump capped and drifted with snow, a
    white pelt over its mouth, a frost-painted totem with a bear's skull, a snowy lean-to; furbolgs); models
    `scripts/blender/lm_review.py`. Landmarks whose people camp nowhere now gather others of their zone: the Ruined Chapel
    (the Deathless), the Witch's Hut (banshees, plaguebrewers), the Wraith Stones (banshees, bats), the Shipwreck, the
    Smugglers' Lookout and the Buried Hoard (the Redwake pirates, crabs), the Fallen Statue (the Dunemaul ogres), the Ice
    Spire (frostsabers, chimaeras).
  - **Vanilla flavours** (Steve, 2026-12-14): the desert is Silithus (an orange dust haze, golden sand, silithid hive
    spikes and arches in the walls and out on the sand; a hive mound, its arches bowed over it, kept by the Sandhive's silithids, and
    a Twilight's Hammer camp of dark tents round a violet-glowing obelisk). The red canyons have
    a **second country** over about two fifths of their ground, in big soft patches (`Cave.alt`, `altCountry` in
    `world.ts`, its own hash of the seed): the canyons' **Desolace** (grey dust, the rocks and cliffs in a dead grey, bleached trees, bones, the kodo
    graveyard). A landmark marked `alt` stands in the second country, the zone's others out of it. (The plains' highlands, Arathi and the Hinterlands, became the Verdant Fells, 2026-12-16.) the Highbough Wilds is Feralas:
    now and then deep in the wood an ancient giant tree (about 14 m, its canopy over the rest), and near the paths the
    odd Highborne ruin (a pale pointed arch among broken columns), under a deeper green haze.
- Mountains ring the world's edge (not the south, behind the camera) and the areas' outer walls, leaving gaps where
  the trails come through. They're solid where they're drawn (Steve 2026-12-18: "You shouldn't be able to run through
  the rocks at the edge of the map"): a body near a wild zone's edge is pushed out of every edge mountain that may be
  drawn there, its own and, along a side whose pass faces east or south, the zone next door's that the seam keeps (they
  come up to 26 m in over the rim): `edgeMountains` in `world.ts`. The forest is oaks, birches and pines (with the odd dead tree, mossy stump or fallen log) where
  you'd see them, and lighter pines deep in the woods, in open glades near the paths and camps (the odd tree within 3 m of them), thickening further off; trees and rocks block movement,
  bushes and grass don't.
- **Camps:** a camp wakes when you come within **90 m**, far out in the haze (its enemies are simply standing there, no
  rising in, so they're already there when you see them; the crypt's dead lie on the floor instead). While they wait they
  **pace about their spot**, as in WoW: a slow walk (1.1 m/s) to a point 2.5–7 m from home (so a walk crosses the camp), a pause of 2.5–7.5 s,
  and again (a boss waits still in his lair). They notice you
  within **7.5 m** (`CAMP.aggro`), and once one notices you (or is hit) the whole camp comes. **Gentle wild animals** (foxes, stags,
  tallgrass striders, the Goldmeadows' boars (Steve 2026-12-18), Highbough's faerie dragons, the Sorrowtide Coast's Rimrock Giants, the jungle's plant-eating dinosaurs and the pirate cove's crabs: `PASSIVE` in `src/engine/tuning.ts`) never notice you (their name shows yellow on the target frame, as WoW's neutral mobs; a hostile one's name takes its level's colour, as the level does: white within 2 levels of you, green below, red above, grey far below): they leave you be until you hit one of their camp,
  then the whole camp comes; wolves, bulls and the rest come for you unprovoked (and bring any stags in with them). Run more than **22 m** from where you last
  hurt one of the camp (from its camp, if you never did) and they give up, walk home and heal: kite them as far as you
  like so long as you keep hitting them (Steve, 2026-12-17; `Enemy.fought`); so does anything still after you (a boss too, and whatever is on your pet)
  the moment you step inside a settlement's or your city's walls, and nothing out there takes you on while you're in
  (Steve, 2026-12-17: WoW's evade; `sheltered` in `src/engine/sim.ts`). An untouched camp goes back to sleep when you're **110 m** away. **Respawns
  are by time, not distance** (Steve, 2026-12-17): every mob killed comes back on its own spot **60 s** (±25%) after it
  fell, wherever you are; in sight it rises out of the ground there (its body gone, loot and all), out of sight the camp
  simply has it again for when you come. Walking off and back no longer refills a camp. (A rare elite, if the camp gets a
  new one, is decided as the whole camp is cleared.)
- **Mob areas, no packs** (Steve, 2026-12-16: as in WoW, mobs don't walk in packs but alone, each kind in an area of its
  own, about ten of them, so a gathering quest is done in one place without travelling; `spreadCamps` in `world.ts`,
  `SPREAD` in `tuning.ts`). In every wild zone each chunk is one **mob area**: its camps all take one kind (one
  of its tier's groups, the zone's least used yet so every kind has its areas; a set piece's its landmark's people), at
  the tier of the chunk's middling walk from the settlement. Those camps are only the spots it's spread round: **10**
  lone wanderers (fewer where there's no room, as in the cove's shallows), **more where a quest is done there** (Steve
  2026-12-18: "ensure there's enough mobs for a quest in 1 area": each kill quest's best area is topped up with its mobs
  to **1.25 ×** its kills on average, need ÷ chance, `SPREAD.quest`, so clearing it once nearly always does it; 8 wolf
  pelts at 50% → 20 wolves in Wolfholt Wood; the extras spread a little wider; only the murlocs, kept to the water's
  edge, may fall short of the spare), each **a camp of its own** (one mob), at least
  **18 m** apart where there's room (no closer than 12.6; a quest's extras no closer than 9), within **30 m** of the area's
  spots (Steve 2026-12-18: "Mobs are too close together... I'm constantly pulling the next caster until I've cleared out a
  whole camp in 1 pull"), pacing no more than **4 m** from their spot, on open ground in the same
  country as its spot (shallows or dry ground, highlands or lowland, farmland or not), never within **1.5 m** of a road
  as drawn (each road cell a disc 0.85 × the cell round its middle; `ROAD` in `tuning.ts`), a landmark's
  footing or the settlement, nor within 18 m of the lair. The area's mix is kept (casters and leaders
  among the rest: every kind of its group shows up at least once). A lone one paces further about its spot (up to **9 m**),
  but never to a spot, or along a line, within **1.5 m** of a road (Steve, 2026-12-17: the paths are the player's); only one
  chasing you, or going home after, crosses a road.
  Pull one and only it comes, unless another of its area has wandered within **5 m** of it (WoW's social pull: that one
  comes too, and any within 5 m of it). Each comes back by itself 45 s after it falls, once you're 52 m off. A lone one
  drops a green **0.3 ×** as often as a camp did, and is a rare elite 0.3 × as often; the cheer (and the achievement's
  camp cleared) is for clearing a whole area. Lone wanderers get no tents or campfire.

## The biomes' zones: the cave, the crypt, the swamp, the desert, the snowfields, the dragon peaks, the haunted woods, the wild plains, the jungle, the pirate cove, the red canyons, Moonwood and the Plaguelands
- **The cave is no longer a zone** (Steve, 2026-12-16: a whole zone of cave with a settlement inside was odd). Its
  kobold diggers and rockcallers (with the Mine Head and Kobold Camp landmarks) and Shadeweb Widows (with the Widows'
  Nest) moved to **Highbough** (the kobolds until the starting zone takes them, as Elwynn's); its Gravelback troggs and Cragfist Elementals
  (with the Crystal Field) to the **red canyons**, as the Badlands'; its bats to the **haunted woods**. Like the crypt
  it keeps its place in SEED_ORDER (and its layout code) so every other zone's seed stays put; it's never flown to.
- **Only mobs rebuilt WoW-style are laid in camps** (Steve, 2026-12-14, "remove mobs we haven't wowified"; the mob list's
  rows marked done). Out of every camp for now, though their stats, models and quests stay in the code for when they're
  rebuilt: the cave's rats, mushnubs and spiked oozes; the swamp's frogs, wasps, snakes, bog oozes and mirefins (the
  swamp is the murlocs' alone); the desert's pricklings and thornhulks; the haunted woods' ghosts, wraiths and hedge
  witches; the jungle's tribesmen, shrikebills, armabees, monkrooses and plant-eating dinosaurs (the Vinefang trolls,
  velociraptors and devilsaurs stay, and Duskclaw Panthers prowl there since 2026-12-14); the snowfields' snowlings and frost raiders (leper gnomes and grizzlies stay; the yetis came back rebuilt);
  the wild plains' bulls (boars, tallgrass striders and centaurs stay); the pirate cove's pirates, the drowned and the sea
  tentacles (the naga and the Brinecrest Elementals hold it, every other naga camp on the sand, so no shacks are built);
  Moonwood's foxes (its stags came back rebuilt). Where a description below names them, they're out for now. Quests whose mobs are out
  aren't offered. **Bosses** too (Steve, the same evening): only those drawn with rebuilt models are offered (the
  Chieftain, a Skeleton Warrior; the Ember Wyrm; the Storm Matriarch; the Night Warden). The Hollow King, Bog Tyrant,
  Sand Reaver, Rime Fiend, Hollow Hag, Old Thunderhoof, Witch Doctor and Captain Redbrine (and the Lich) are kept in
  the code but their quests are `off`, so those zones have no boss for now (their escorts, should they come back: a
  murloc, a Dustmane Headhunter, a grizzly, a zombie, a centaur, a Vinefang Headhunter and a Naga Tidewarden).
- Each is a zone of its own: the whole 7 × 6 grid one walled-in box of its **open ground** (Steve, 2026-12-14: no more
  rooms and tunnels anywhere, so every zone has room for landmarks), inside a wavy rim 1–3 cells deep. Each has its own
  things standing in it to walk round, laid as random walks over the cells (none within 20 m of the flight point; a way
  through is two cells wide at least, and whatever they'd cut off is filled in too; their hearts packed so they read as
  masses): the cave's **rock masses** (caverns between), the swamp's and jungle's **thickets**, the snowfields' **pine
  stands and outcrops**, Moonwood's groves and the red canyons' mesas. The crypt's zone is **the graveyard** instead (below).
- **Camps**: two in each chunk, at least 16 m apart, none within 26 m of the flight point. They grow
  harder with the walk from the flight point: four tiers over the walk to the furthest camp. **The boss's lair** is the
  chunk the longest walk from it.
- **Each mob kind keeps to one zone** (Steve, 2026-12-14: little or no overlap), unless it would be odd missing from
  more than one: wolves roam the Highbough Wilds (grey timber wolves) and the red canyons (light brown canyon wolves); the trolls are three tribes (Mossjaw, Dustmane, Vinefang).
- The light and haze are the zone's own throughout.
- (What follows of mouths and trails describes the areas as they were, walked into from the forest, before they became
  zones; the dressing of their ground, walls and mobs still holds.)
- The mouths: the **cave**'s is an opening between heaps of rock, torches either side, the passage beyond fading into
  the dark. The **crypt**'s is an open gateway (gateposts either side, nothing across it; kept low when it's on the crypt's south side, facing the camera) in a stretch of stone wall with green-burning torches, its
  entrance in a **graveyard** (graves, gravestones, a broken fence, dead trees, lantern posts, about 12 m across, with a
  mausoleum). The **swamp**'s is the trail running into the reeds between two lantern posts. The **desert**'s is sand
  running out over the forest floor between boulders and cacti, with a brazier either side. The **snowfields**' is snow
  drifting out over the forest floor between snowy rocks and pines, with a torch either side.
- **The snowfields**: open snow, pine stands and snowy outcrops, under a cold, pale light and a blue-grey haze, walled by snowbound pines, birches and
  snowy rocks (low rocks and bushes on the side facing the camera, rocks and smaller trees at the sides, tall pines and
  big rocks to the north), with the odd snowy bush, rock, stump, fallen log or dead tree, the raiders' crates, barrels,
  chests and weapon stands, and torches. Rimehorn Yetis in twos and threes (2026-12-14, a lone one at first) and leper gnome gangs (spanner-
  swinging scrappers, then radguards in rad suits and a sparkwright or two, as outside a fallen gnome city in Classic),
  and Highland Grizzlies in pairs and threes (2026-12-14), as the bears of Dun Morogh, Alterac and Winterspring.
- **The desert**: open sand under a hard sun and a pale dusty haze, walled by sandstone boulders and cacti (low rocks
  and dry grass on the side facing the camera, tall cacti and big boulders to the north), with dry grass, small cacti,
  bleached bones and pebbles, the bandits' crates, barrels and weapon stands, and braziers. Vulture flocks hovering over the sand (a Sunscorch Roc or two among them from the third tier on), bandits, pricklings, thornhulks and, from the second tier on, Dustmane troll war parties (its raptors moved to the red canyons) (headhunters with a hexer or two), and Sandsting Scorpids in twos, threes and fours (2026-12-14), as the scorpids of Tanaris, Durotar and Silithus; Dustwhirl air elementals (Silithus's dust stormers) in twos and threes from the second tier on; and the **Sandhive** silithids (2026-12-14), as the hives of Silithus, Tanaris and Un'Goro: swarms of burrowers with stingers hovering over them, an ambusher leading the bigger ones from the second tier on. **The swamp**: open mud and water among thickets of willows and palms, walled by jungle (low
  berry bushes and reeds on the side facing the camera, bamboo and bushes at the sides, palms and tall bamboo to the
  north), with shallow pools of murky water you can wade through (about half the open ground; never by the flight point or round a camp), reeds round
  the water, grass, flowers, vines and mushrooms on the mud, now and then a cauldron or pots, and glowing toadstools; a dim green haze under a dull sky.
  Frogs, wasps, snakes, Bog Oozes in twos and threes in every tier (their Tar Oozes moved to Emberfern Crater, 2026-12-16), mirefin shoals and murloc shoals (shorerunners with fishing spears, tideseers among the later ones), and Mirejaw Crocolisks in twos and threes in every tier (2026-12-14), and Bogscale Adders in twos and threes with a hooded Bogscale Serpent among them in every tier (2026-12-14), as the crocolisks of the Wetlands, Stranglethorn and Dustwallow, lurking by the mangroves and the mire pit.
- **The dragon peaks** (open ground): dark ash under a smoky red haze, walled by dark crags; **pools of lava** out on
  the open ground (glowing, a few cells each, never by a way in; you can't walk on them, and nothing they'd cut off is
  left open), bones and charred trees. Dragon whelps (spitting fire from range), drakes, drakonid broodguards (further in, with the drakes, flamecallers among them casting fireballs from range) and fire elementals (Ember Elementals, and Magma Behemoths further in; its harpies moved to the red canyons). Its ways in:
  ash running out between crags and bones, a torch either side.
- **The haunted woods** (Duskwood and Silverpine; open ground): dead leaf litter under a violet dusk, walled by dead trees and autumn pines, with
  graves, gravestones, pumpkins, candles, a witch's cauldron, and lantern posts glowing violet along its edge. Skeleton
  bands (rattlers, archers, mages and warriors; shared with the Plaguelands), the deathless (the free risen dead: wardens
  with cleavers and hooded deathstalkers with two daggers in bands of three or more, plaguebrewers throwing plague among
  the later ones), worg packs (Shadowmaw Worgs) and Grimhowl worgen bands (rippers, a nightcaller or two among the later
  ones); its ghosts, wraiths and hedge witches wait to be rebuilt. (The Scourge moved to the Plaguelands, 2026-12-15.) Its ways in: between dead
  trees and gravestones, a lantern post either side. Its landmarks: the ruined chapel, the deathless' plague camp, the
  witch's hut, and since the crypt was folded in, **the graveyard** (the mausoleum inside an iron railing, its gate
  toward its camp with a green lamp either side, rows of headstones over their mounds, dark yews at its corners), the
  bone pit and the ritual circle.
- **The Goldmeadows** (code name `plains`, the starting zone, Elwynn Forest and Westfall; Steve, 2026-12-15: the wild
  plains split in two): bright grass under a high sun, copses of oaks and birches, boulders, flowers and grass. Sounders
  of ridgeback boars and timber wolf packs in the meadows; Redmask outlaw gangs (cutthroats, firebrands among the later
  ones) at their **lumber mill** (both moved here from the Highbough Wilds); gnoll packs (scavengers, then spirithowlers and maulers;
  shared with the Highbough Wilds); kobold diggers by **the mine head** and at their **kobold camp** (rockcallers among the later ones; the cave's, by way of Highbough);
  rogue harvest golems (Haybound Threshers, a Scarewatch or two among the later ones) only in the farmland round **the
  farmstead**. (Its highlands went to the Verdant Fells, 2026-12-16.) A new character's first quests are here. Its boss is a stand-in (`BOSSES.plains`, no boss
  quest) until one is built. No lights at its ways in: open country.
- **The Barrens** (code name `barrens`, The Sunparched Reach; Steve, 2026-12-15: the savanna half of the old wild
  plains): flat yellow-tan savanna under a high hot sun and a pale golden haze, flat-topped acacias in stands, thorn
  scrub, tan boulders and bluffs (`bn_rock_*`), tall straw-gold grass. Centaur war bands (two at first, up to four
  further out, windseers and ironhoofs among the later ones) round **the oasis** (moved from the desert) and their camp;
  Sunhide lion prides; Stormback Thunder Lizards in twos and threes; flocks of tallgrass striders; Ashback Kodo herds
  (shared with the red canyons); quillback war bands at **the bramble den** and raptor packs at **the raptor nest** (both
  moved from the red canyons); Sniggerjaw Hyena packs (three, then four or five). Landmarks: the oasis, centaur camp,
  great bones, waterhole, wrecked caravan, barrow, bramble den and raptor nest. Its boss is Old Thunderhoof (not offered
  till rebuilt).
- **The pirate cove** (open ground; Quaternius's Pirate Kit): pale sand under a bright tropical sun and a pale sea haze.
  **The sea** runs all along its south and west edges (Steve, 2026-12-17: Booty Bay's cape; the north before), the
  plan's `sea` sides (`plans.ts`): the shore chunks along them are turned to face it, the sea runs on past them to the
  zone's edge and the open sea is drawn on to the horizon beyond (no mountains out on it); inlets and lagoons reach in
  from the chunks: you can't walk on it. The landing stands back from the beach, by the road east to Thornmaw. The sand along the water is **the shallows** (walkable, a pale turquoise), where the naga, the sea tentacles and the Brinecrest water elementals keep. Saltshell Crawlers (crabs) scuttle on the sand in twos and threes in every tier (2026-12-14), as the crawlers of Westfall, Darkshore and Durotar, and by the jetties. Shoalback Snapjaws (2026-12-14) lie up on the sand in twos and threes, as the snapjaws of Classic's coasts. Reefclaw makrura (2026-12-14), the lobster-men, clack about the sand in every tier, two to four together: pinchers, and a heavy shellback among the later ones, as the makrura of Classic's Durotar coast, Desolace and Azshara.
  Walled by palms, rocks and sea cliffs (low rocks and palms on the side facing the camera, palms and rocks at the
  sides, tall palms and cliffs to the north), with big bones and skull heaps to walk round, and barrels, chests,
  buckets, bombs, cannonballs, anchors and skulls on the sand. **Shacks** stand behind about half the pirates' camps (each
  takes a cell, solid, never one that would cut anything off), a cannon, barrels and chests by them; up to five
  **jetties** run out over the sea, a ship moored off the first and boats drawn up by the others; and the captain's
  hoard (a chest of gold, a bag and coins) stands in his lair. Corsair crews and finback gangs (a reef brute leading
  the later ones), the drowned (sailors and headless gunners), **sea tentacles** and **naga**: the tentacles' and the
  naga's camps are moved out to the nearest shallows (14 m from any other camp, 26 m from the flight point), where the
  tentacles reach up and stay put and the naga stand guard (tidewardens with tridents, and from the start a tidecaller
  or two among them hurling seawater from range). Its boss
  is Captain Redbrine.
- **The red canyons** (`canyons` in the code, `savanna` till 2026-12-15; open ground; after WoW's Stonetalon Mountains and the Barrens' rocky
  edges; the rugged one of the two, the wild plains the grassy one): red-brown dirt under a hot, low sun and a dusty
  red haze. **Mesas, ridges and crags** of red sandstone stand all over it (`sv_*` scenery: the KayKit rocks and the Pirate
  Kit's sea cliffs, simplified by `scripts/canyon-cliffs.mjs`, drawn in the canyons' reds), broad and narrow, with **canyons** winding between them, a little thinner by the flight point in
  the south (no rock within 20 m of it; a canyon is two cells wide at least, and whatever the rock would cut off is rock
  too; rock heaped behind each face so a mesa reads as a mass). Walled by the same rock (low on the side facing the
  camera, middling at the sides, tall crags to the north) and red mountains beyond. Little grows: the odd thorny dead
  tree or lone flat-topped acacia, dry tufts, pebbles and bleached bones. **Canyon wolf** packs (light brown, as the Barrens' prairie wolves; Steve, 2026-12-14) (its raptor packs and quillback war bands went
  to the Barrens, 2026-12-15), **Ashback Kodo** herds of two to four (2026-12-14, as the kodos of the Barrens and Desolace; they leave you be until one is hit, and keep the kodo graveyard), **Crystalback Basilisks** in twos to fours (2026-12-14, as the basilisks of the Badlands, Blasted Lands and Desolace), **Cliffwing Chimaeras** on the wing (2026-12-14, one at first, then twos and threes, as Stonetalon's), **Rimrock Giants** (2026-12-14, mountain giants as Classic's (grey stone, yellow-green moss): elites, always alone and passive), **Cliffwing Chimaeras** on the wing (2026-12-14, one at first, then twos and threes, as Stonetalon's), **wind serpents** in twos and threes (2026-12-14: Windfang Serpents, an Elder Skycoil breathing lightning among the later ones, as the cloud serpents of Thousand Needles and Stonetalon) and **harpy flocks** (raiders
  with a stormcaller or two among them, more and bigger further in). Its boss is **the Storm Matriarch**, the harpies'
  queen (for now the stormcaller drawn 3.9 m tall), hurling lightning, two harpy raiders rising with her.
- **Moonwood** (`moonwood`; open ground; Steve, 2026-12-14: a zone of its own for the night elves, after WoW's
  Ashenvale and Darkshore): forever night under a big moon, a blue-violet haze and silver moonlight over blue-green
  grass. **Groves** of great trees in violet and teal leaf (oaks, willows, pines: `mw_*` scenery, the Ultimate Nature
  trees recoloured by the view) stand all through it, glades and paths winding between them (none within 20 m of the
  flight point; whatever a grove would cut off is grove too); pale-glowing mushrooms and flowers, and the white stone
  of old elven ruins (columns, carved pillars, broken walls). **Night elves**: Nightwood sentinel patrols, druid
  circles and war bands of both, more and bigger further in; and its **wildlife**, each kind in its own herd or pack:
  herds of **Duskhorn Stags** (rebuilt WoW-style, 2026-12-14: three at first, up to five further in) and foxes that leave you be until hit, and nests of **Thornleg Lurkers**, big spiky spiders (its wolves are the Highbough Wilds' and the red canyons' now). **Furbolg dens**
  (2026-12-14): two ravagers at first, up to three and two totemcallers further in. **Grovewild dryad glades** (2026-12-14): two spearmaidens at first, a
  thornguard among them later, up to five with two thornguards further in. **Moonkin roosts** (2026-12-14):
  two thrashers at first, then a starcaller among them, up to three thrashers and two starcallers further in. Its boss is **the Night Warden**, the sentinels' captain
  (for now the sentinel drawn 3.8 m tall), two sentinels rising with her.
  (Its Duskplume hippogryphs and Glimmerwing faerie dragons moved to Highbough, 2026-12-15.) **Gloamfeather owls** (2026-12-14)
  in parliaments: two at first, three later, four and a pair further in (one snowy type since 2026-12-15).
  **Starfallen Apparitions** (2026-12-15) haunt it, hooded Highborne ghosts of light: two at first, up to five
  further in. Its Shadehorn satyrs and the demons parked here while they were built moved to the Jadeblight Weald
  (2026-12-16). Meant to hold the other Ashenvale folk later (nightsabers).
- **The Jadeblight Weald** (`felwood`, settlement Thornbough Glade; 2026-12-16, Steve's zone plan: after WoW's Felwood,
  with the Blasted Lands' infernals): a corrupted wood in a sickly jade haze, its own sickly trees (Steve, 2026-12-16:
  `lm_feltree_*` by `scripts/blender/lm_feltrees.py`: great pale trunks with thin withered crowns, dark twisted trees
  hung with rotten strands, blighted weepers trailing yellowing leaf, rust-brown trees thinning, dead snags with
  fel-green bracket fungus), black dead brush (`fw_*` scenery, recoloured by the view), dark rock, fel-green toadstools and flowers glowing, and
  **jadefire pools** (its chunks' `v` cells, drawn as the dragon peaks' lava in fel green; you can't walk in them). Its
  chunk deck (`src/engine/chunks/felwood.ts`, from `scripts/chunk-decks.py`): Thornbough Glade, the Jadefire Throne
  (the lair), five landmark pieces and five links (Twin Blights, the Withered Stands, the Rotwood, the Jadefire Pools,
  the Blighted Aisles). It holds only the Burning Legion and those who serve it, all moved from Moonwood: **Shadehorn
  satyrs** (ravagers, nightstalkers, hellcallers, the hellcallers with the **Bound Voidwalkers** and **Cackling Imps**
  they call up), **Shadowlash succubi**, **Spellmaw Felhounds**, **Felsworn Legionnaires**, **Shardfall Infernals**,
  **Duskmantle Dreadlords** with their felguards, the **Ebonpact** (our Shadow Council: warlocks and enforcers) and
  **Rotroot Flayers** (Felwood's corrupted bog beasts), each kind in its own chunk as everywhere. Its boss is **the
  Jadefire Lord**, the satyrs' lord (a Shadehorn Ravager drawn 3.8 m tall), raking both claws through a wide arc, two
  satyrs rising with him. Its ambience is the haunted woods' for now.
- **The Verdant Fells** (`hinterlands`; Steve, 2026-12-16: a zone of its own after Classic's Hinterlands, with a touch of
  Arathi; its settlement Gryphonroost, after Aerie Peak): sunny open highlands under a cool blue-green haze, a fresh green
  floor, heather, bracken, harebells and daisies. Its chunk deck (`chunks/hinterlands.ts`, from `scripts/chunk-decks.py`):
  crags of grey rock packed with dark pines, pinewoods, open fells and moor, broken ridges, a gorge with a rope bridge,
  and its five landmarks: **the Aerie** (the gryphons' timber decks and nests built into the foot of a great pine-clad crag,
  a green and gold banner over them; the crag round it, `Cave.peak`, is drawn as high cliffs and grey pinnacles),
  the **Highland Keep**, the **Stone Circle** and the **Troll Terraces** (moved here from the plains' highlands, which
  went with them) and **the Troll Village** (thatched forest troll huts round a bonfire, skull posts at its way in). Its
  mobs, each area one kind: **Mossjaw forest trolls** (headhunters, axe throwers, and from the second tier on **Mossjaw
  Witch Doctors**, the jungle's witch doctor in the forest tribe's colours), **Wildcrest Gryphons**, **Highland
  Owlbeasts** and **Silvermane Wolves** (all three moved here from the plains' highlands). Its boss is **the Mossjaw
  Warlord** (a forest troll headhunter drawn 3.8 m tall), two headhunters rising with him.
- **The jungle** (open ground among dense thickets of palms, willows and bamboo): a mossy floor in a steamy green shade, walled by palms, bamboo,
  willows and bushes, with flowers, ferns, mushrooms, vines, skull totems and pots, and torches. Tribesmen's war
  parties, Vinefang troll war bands (headhunters, axe throwers, witch doctors), shrikebills, armabees and monkrooses; and **dinosaurs** (Quaternius's animated dinosaurs): herds of
  plant-eaters that leave you be until one is hit (parasaurolophus and triceratops near the flight point, stegosauruses
  further in, apatosauruses deepest), Thornstripe tigers in pairs and threes (2026-12-14) and Mosscrest gorilla troops (2026-12-15: two or three, a Silverback leading the later ones). Its velociraptors, devilsaurs, pterrordaxes and Blackpitch Lurkers moved to Emberfern Crater (2026-12-16), leaving the jungle Stranglethorn's.
- **Emberfern Crater** (`crater`; open ground; 2026-12-16, Steve's zone plan: Un'Goro split from the jungle; settlement
  Pathfinder's Refuge): an open crater floor of ochre earth and moss under a bright hazy sky, tree ferns and palms in
  brakes, low ferns, red, gold, blue and green crystal clusters, steam vents, and black **tar pools** (the deck's
  shallow-water cells, drawn as glossy tar with a mud rim; nothing grows in them), walled by big red rocks. Laid out
  from its own chunk deck (`scripts/chunk-decks.py`, `src/engine/chunks/crater.ts`). Mobs: velociraptor packs, Amberwing
  Pterrordaxes, Tar Oozes, Blackpitch Lurkers, Ridgesail Baskers (sail-backed lizards, pairs and threes, 2026-12-17), fire elementals (cinder golems and golemlings, as on the peaks) round the
  Fire Plume, Mosscrest gorillas and silverbacks (shared with the jungle), and devilsaurs hunting with raptors.
  Landmarks: **the Fire Plume** (a black volcano 18 m across, a glowing lava mouth and lava runnels; fire elementals),
  **the Tar Pits** and **the Dinosaur Nest** (both moved from the jungle), and **the Crystal Pylon** (a stone obelisk
  crowned with a glowing crystal; pterrordaxes, raptors). Boss: **the Tyrant King** in the Tyrant's Hollow (quest
  bossCrater; two velociraptors rise with him).
- Walls are solid (they come from each place's grid) and kept low on the side facing the camera. Both are **well lit,
  like WoW's caves and dungeons** (bright coloured light, a tinted haze, not darkness): the cave warm amber, the crypt
  cool blue-green, with **torches** along the walls (warm flames in the cave, ghostly green in the crypt).
- **The cave** is the goblins' mine gone to the vermin: rock walls, ore, stone and old timber, lanterns on the walls, crates, barrels, chains and the odd anvil; rats (in swarms), Shadeweb Widows (big spiders), bat flocks (Gloomfang Bats; Pallid Nightwings among the later ones, and in pairs), spiked oozes and mushnubs (with a grown one now and then), kobold diggers in gangs of three to six (rockcallers among the later ones), Cragfist Elementals (living stone, in ones to threes further in), Gravelback trogg bands (skullbashers with clubs, geomancers hurling rocks among the later ones), among rock masses heaped up all over its floor (its goblin crews keep to the Highbough Wilds now). **The crypt is gone as a zone** (Steve, 2026-12-14): it was made a graveyard, then folded into the haunted woods,
  two night-time undead zones being too alike; its dead (skeletons and ghoul packs) live there now and its graveyard is
  one of their landmarks. (Its code stays, unflown: `crypt` keeps its place in the zones' seed order so the others' and
  your city's seeds stay put; the Lich is the Plaguelands' boss now.) The forest keeps woodland things (ogres, gnolls, orcs, wolves).
- **The Plaguelands** (`plague`, The Blighted Marches; settlement Dawn's Vigil; Steve 2026-12-15: "quintessential
  WoW", after the Eastern and Western Plaguelands and Tirisfal's edge; open ground from its own chunk deck): daylight
  through a sickly yellow-green fog over grey-brown blight, stands of dead wood, the dead orchards' rows of bare fruit
  trees in sick yellow leaf, grey crags, broken fences and farm walls, graves and bones; ringed by grey crags. The
  Scourge, moved in from the haunted woods: the Mouldering Dead, Gravegnaw ghoul packs, Mournveil banshee choirs,
  skeleton bands (shared with the haunted woods), Blightsworn necromancers among the dead they raised, Gutstitch
  abominations (Butchers with their zombies, a Spewer among the later ones), Blightwing Gargoyle roosts, Gravespinner
  Fiend nests, Charnel Grub broods (a Devourer among the later ones), the plague's beasts (Blightfur Grizzlies,
  Blightback Swine, Runescar Plaguehounds) and the Mossrot trolls (risen Shamblers, living Cannibals hexing behind
  them). Landmarks: the plague camp (the Cult of the Damned's: necromancers, zombies or ghouls keep it), the bone pit
  and the ritual circle (all three from the haunted woods). Its boss is the Lich (the skeleton mage drawn 4.2 m) in The
  Lich's Barrow, with ghouls rising at his side. Music: the graveyard's for now.
- **The haunted woods' and the Plaguelands' risen dead lie in the ground** (skeletons as heaps of bones, zombies and ghouls where they fell; ghosts, witches and the deathless don't) until you come within **9.5 m** of one, then the whole
  camp gets up (**1.5 s**, up to 0.45 s apart) before fighting. Lying or getting up, they can't be hit.
- **A boss** waits in his lair on his own ground for his quest: the forest's in the ruins, each zone's in its far chunk.

## The camera
- **Behind** (the default, being tried): WoW's third person, 17 m behind him and 14 m up, swinging round behind the
  way he runs. To keep it from swaying: it follows his running (smoothed), not his facing (turning to an enemy never
  moves it); it waits until he's run more than about 25° off its line for 0.35 s, then turns till it's squarely behind
  him, easing in and out (a damped spring, at most about 63°/s); and a push on the stick keeps the direction it had
  when it started until you let go, so he runs straight while the camera comes round; the stick pushes relative to the view (up is the way the camera looks). **Top-down**: the original high
  view, always looking north. With the behind camera, scenery standing between it and him dithers away round the line
  to him, so he's never hidden. Settings → Camera switches between them (kept in the browser, `warrior-camera`); Settings → Zoom brings either closer
  or further out, 70–160%, more is closer (`warrior-zoom`). Settings → View distance: Normal (1.5×: the haze from 72 to 150 m
  from the camera, scenery built round him to 102 m), Far (the default, 2×) or Farthest (2.5×), all times the original
  view (the haze from 48 to 100 m, scenery to 68 m): the haze, the scenery built round him, the townsfolk shown round
  a town and the camera's far plane all scale with it (`SIGHT` in `src/ui/world.ts`; `warrior-sight`; the
  grass stays within about 40 m). Mobs show from 90 m (camps wake there); those over 45 m from the camera animate every
  second frame, over 75 m every fourth, to keep the cost down. Settings → Frame rate shows frames a second and the adaptive resolution top middle (`warrior-fps`).

- **His frame** (beside and under him, on the left, 112 px wide and inset from the edge, as WoW's player frame: his portrait, with his name, health, rage and swing timer stacked under it; his target's frame mirrored on the right, both aligned at the top). His portrait: his head as he's dressed (live: idling, blinking, now and then rolling his neck), the level on the frame's lower left, a red dot
  on its upper right when there's an upgrade in the inventory or a piece of gear has gone on by itself (picked up into
  an empty slot; that slot wears a red dot too on the Character screen); leaving the Character screen clears them; tap
  it for the Character screen (the game waits).
- **The quest log** (right side, under the mini map; pause and mute top left): each taken quest's name over how it's going ("Wolf pelts: 5/10",
  "Goblins slain: 4/8", "Chieftain slain: 0/1"; "Complete" in green once done). Tap one for its card. As a count goes up its
  number pops: the old one swells to twice its size, glowing gold, turns to the new one at its biggest and shrinks back over a
  second (the last one shows its full count popping before the line reads Complete). Every kill that counts (a slay quest's
  as well as a collect quest's item, as it's looted) floats up in quest yellow from the mob ("Goblin ear 3/12", "Bat slain 5/12").
- **The target frame** (on the right, mirrored: its portrait, then name and health under it, the health draining toward the right): what you've targeted, its portrait (live,
  framed on its head), its level coloured by how it compares with yours (?? for a skull), its name and its health (with
  numbers). A boss's and his escort's portrait has a gold, winged frame, as WoW's elites. One you need to defeat for a quest (the same mobs as have the quest-yellow sword by their health bar) has that sword over its portrait's top left, overlapping the frame a little. Its debuffs (Rend, Sunder Armour, Poison Sting, Hunter's Mark) show as icons under its health, as over its health bar; his own frame has a row for his (none yet).
- **The quest's objectives** (the camps with the taken quests' mobs, not yet cleared; a boss's lair; the boss once he's
  up; a giver with a quest done, their **?**; with nothing taken, the givers' **!**) are
  marked on the mini map (the three nearest; if none is in view, the nearest right at its edge with a gold pointer out to the rim, the way to go) and the full map (all) with the gold sword the quest's mobs have by
  their health bars. The givers always show on them as **one mark** (they stand close together), big and chunky: a gold ? if a quest's done,
  else a gold ! if there's one you can take, else a grey ? (taken, not yet done). Over their heads the marks are big and
  chunky too, bobbing gently.
- **The mini map** (top-right corner, round): north up (Settings → Mini map turns it with the view instead, up the way the camera
  looks, `warrior-mapnorth` `0`), an N on its rim, the warrior a white arrow in the middle pointing his way, 126 m
  each way. Tap it for **the zone map**, the whole zone north up with him on it, titled with its name and level (the game waits; × closes): the forest's paths and clearings, the rock ridges, the town and the areas (their open ground lighter, the
  swamp's water blue). Its **World map** button zooms out to **the world map** (Steve 2026-12-17, as WoW's; `src/ui/worldMap.ts`):
  every zone and the city a tile where it lies (`WORLD_GRID` in `plans.ts`), the passes as roads between them, each
  with its name and level; grey till you've been (found its flight master or a place in it), a gold wing where you know the flight
  master, a gold ! on the zone the quests are in, a bar of how much is explored, and his arrow in the zone he's in. Tap a
  zone for its map: its passes, its flight master once found, and its fog from your exploring.

## Combat
WoW-style, protection warrior: **auto attack** plus instant abilities on a **global cooldown**. Nothing is timed: no
block button, no parry window.
- **Auto attack** has no button: it starts by itself when an enemy fighting you comes within reach, when one attacks
  you (even an archer), or when you use an ability; a ring marks your target. You swing on the weapon's timer **while
  the target is in reach**; you never walk to it yourself. When it dies, auto attack turns to the nearest enemy
  fighting you (within 4.5 m), or stops. A red arrow bobs slowly over your target. A thin white line under the rage bar fills up
  to your next swing. **Tap an enemy** to make it your target (auto attack turns on at it). A red
  glow breathes round the screen's edge while it's on.
- **Moving** (Steve 2026-12-19, snappier): he runs at 6.2 m/s, full speed in about 0.07 s, stops in about 0.06 s and
  turns about in 0.1 s. Swings, instant abilities and Thunder Clap **never root him**, as WoW: pushing the stick, he
  runs on (facing the way he goes) while they play out on his upper body, his legs running; stood still, he turns to
  his target to swing. Only Charge and the moment after it stop him.
- **Next and previous target** (two bare chevrons either side of the screen's middle, over his head; Tab and
  Shift+Tab on a keyboard): as a tap on the next enemy round you clockwise (to the right on screen), or the previous one. They go
  round every enemy you could keep as a target (14 m, the ranged classes' 20 m) but only those fighting you while any
  are, ordered by bearing from you, not distance, so the order holds as you turn; each once, then back to the first.
  With no target, either takes the nearest. Shown only while there's someone other than your target to go to.
- **Auto attack by style** (sword; damage at level 1, before level power and gear):

| Style | Swing | Damage | Damage a second |
|---|---|---|---|
| With a shield | 1.8 s | 43 | 24 |
| With a two-hander | 2.8 s | 67 | 24, and a second enemy in reach takes half |
| Dual wielding | 1.8 s | 29 main hand, 14.5 off hand | 24 |

- Reach **1.7 m**; a swing's blow lands 0.16 s in.
- **The global cooldown:** **1.2 s** after Charge, Rend, Thunder Clap, Overpower or Execute, none of them can be used
  (Heroic Strike and Cleave aren't on it). The buttons show it as a sweep.
- **Your hit table** against an enemy's blow: **dodge** 5% + 0.1% per Agility; **parry** by style (shield 5%,
  two-handed 8%, dual wield 6%) + 0.05% per Strength (talents add); each at most **30%**. A parry staggers the attacker
  for 0.5 s. With a **shield**, **block** 10% + 1% per class of the shield (Recruit's 10% … Iron Vow 15%; talents add),
  at most 50%: a blocked hit loses **60%** of its damage. Shots can be dodged or blocked, never parried.
- **Enemies' hit table** against your swings, Rend, Sunder Armour and Execute, as Classic WoW's (Steve 2026-12-18;
  `LEVEL_GAP` in `tuning.ts`, a level counted as 5 points of weapon skill against defence):

  | Enemy's level over yours | 0 | +1 | +2 | +3 | +4 | +5 |
  |---|---|---|---|---|---|---|
  | You **miss** | 5% | 5.5% | 6% | 8% | 10% | 12% |
  | It **dodges** | 5% | 5.5% | 6% | 6.5% | 7% | 7.5% |
  | It **parries** (armed: goblins, skeletons, guards, the bosses) | 5% | 5.5% | 6% | 14% | 15.5% | 17% |
  | A caster's spell is **resisted** (never dodged or parried) | 4% | 5% | 6% | 17% | 28% | 39% |
  | Your auto-attack swing **glances** (never crits) | 10% | 20% | 30% | 40% | 50% | 60% |
  | A glancing blow does (rolled between) | 91–99% | 91–99% | 80–90% | 55–75% | 30–60% | 5–45% |
  | Its blow **crushes** you (×1.5) | — | — | — | 15% | 25% | 35% |

  Below you, miss, dodge and parry ease off by the same steps (dodge at least 3% however far below; no glancing below
  you), and the Hunter's arrows can be dodged but not parried. Your crits come 1% less per level it's above you, and
  your own dodge, parry and block 0.2% less. A crushing blow can't come through a dodge, parry or block. A dodge or
  parry readies **Overpower** (once learned); a miss doesn't. Overpower, Charge and Thunder Clap can't be missed,
  dodged or parried. On top of the table, the level gap still scales the damage each way (×1.12 a level, `MOB.step`).
- At most **three** melee enemies attack you at once; the rest circle at 2.8 m, waiting their turn. Ranged enemies
  don't wait.
- Every enemy attack has a wind-up shown by a red wedge on the ground where it will land, filling as it winds up.
- Light enemies (goblins, skeletons, archers, skeleton mages) flinch out of their wind-up when hit. Brutes and the
  bosses have **poise**: they finish their swing whatever you do.
- **Enemy spells** (Steve 2026-12-18, the WoW way): a caster's spell (its shot a fireball, shadow bolt, hex, lightning,
  frostbolt, moonfire or stone bolt; not arrows, spears, axes, a beast's breath or a flask) winds up **twice** its
  type's wind-up (the extra comes off its cooldown, so it hurts no harder over a fight), in a **cast bar** under its
  nameplate, the spell's name on it. Hits don't break it off: each pushes it back **0.35 s** (never past its start). A
  stun, a stagger or an **interrupt** (Pummel and its twins, popping up at level 12 while your target casts) breaks it
  off ("Interrupted" in red on its cast bar); an interrupt also locks it out of its spells for **6 s**, and it fights in
  melee meanwhile.
- **Nameplates** (Classic WoW's): your target's lit, the others within 24 m dimmed (at most 10, nearest first, stacked
  clear of each other); each its name, health, level, the quest sword, its debuffs over it and its cast bar under it.
  Settings → Interface → Nameplates: All enemies (the default) or Target only.
- **Crits** (from Cruelty and Agility) double a hit's damage (more with Impale).
- Hits have hit-stop: 50 ms (a swing), 80 ms (Charge), 100–160 ms (abilities), 70 ms on a crit.

## Warrior
Abilities open by level and are then **trained** at the class's trainer for coins (see Money; the button appears once trained): **Charge is the big button** in the corner (dragging it
walks, as dragging anywhere does), the rest in an arc round it; **Overpower** and **Execute** pop up, gold, **over the warrior's head** (side by side when both are ready)
only while they can be used. An ability pressed without the rage shakes and nothing happens. Their damage is
in units of a normal swing (43 at level 1): ×1 with a shield, ×1.3 two-handed, ×0.85 dual wield.

| Ability | Level | Rage | Effect |
|---|---|---|---|
| Heroic Strike | 2 | 15 | A blow of its own at once (the trail burns red, with red slashes down): a main-hand swing for +0.9 units more, at a target in reach; it gives no rage. On the GCD; the swing timer carries on |
| Charge | 1 | +15 | His first move, the rage builder: costs none, gives 15 (from level 2, when there's Heroic Strike to spend it on). Rushes an enemy up to 14 m away (however close) at 24 m/s (invulnerable), 30 damage and a 1.1 s stun to everything within 1.6 m of the impact; starts auto attack. 5 s cooldown |
| Cleave | 22 | 20 | A blow of its own at once (a green trail and a wide green sweep): a main-hand swing at two enemies within 2.6 m for +0.4 units more; it gives no rage. On the GCD |
| Rend | 4 | 10 | A bleed on your target (Rend's icon as a debuff over its health bar while it lasts): 3 ticks of 0.4 units, the first at once, then every 3 s |
| Sunder Armour | 14 | 0 | A passive (no button): every Heroic Strike cracks its target's armour: it takes 15% more from everything for 20 s (its icon a debuff over its health bar; a fresh one starts it again) |
| Overpower | 12 | 5 | Ready once your target dodges or parries (it keeps till used, or till nothing is fighting you): 1.6 units, +25% chance to crit |
| Thunder Clap | 6 | 20 | 0.9 units to everything within 5 m, and they act at 55% speed for 10 s. 4 s cooldown |
| Execute | 34 | 15 | Only on a target under 20% health: 3 units |
| Pummel | 26 | 10 | Pops up while your target is casting a spell (see Enemy spells) in your reach: breaks it off, and its caster can't cast for 6 s (it comes at you in melee meanwhile). No damage, one rank |

- **Learning something** at a level up (an ability, a fighting style, the horse) pauses the game on a card: its
  icon, name, one line, and the next thing to come ("Next move learned at level 12: Overpower"); × or OK carries on.
- **Eight buttons a class at most**: the Warrior's Charge (big), Heroic Strike, Cleave, Rend, Thunder Clap,
  and Overpower, Execute and Pummel popping up; the Hunter's Concussive Shot (big), Arcane Shot, Multi-Shot, Poison Sting, Frost
  Trap, and Rapid Fire, Kill Shot and Scatter Shot popping up. Sunder Armour and Hunter's Mark come with Heroic Strike and Arcane Shot.
- **Debuffs** (Rend, Sunder Armour) show as their icons in a row over the enemy's health bar, in the order they went
  on.
- **Fighting styles** are learned too: **two-handed at level 10**, **dual wield at level 16**. **The horse** at level 20.
- **No on-next-attack moves**: every ability goes off at once, on the global cooldown, paid when used. Its button is lit
  only with the rage (or Focus) for it **and an enemy in range** (in reach for the Warrior's blows, Thunder Clap's radius,
  Charge's range, bow range for the Hunter's shots; Frost Trap any time), dim otherwise; used, it glows and throws out a
  ring in its own colour.

## Hunter
The second class: a separate character (Change character → New character → Warrior, Hunter or Mage), with her own level, gear, bag
and talents. She wears **leather** (60% of plate's armour) and fights only from range, with a **bow or crossbow**;
**no melee moves or weapons**. Her main attribute is **Agility** (below, Gear). Her rage is called **Focus** (the same
bar and rules, its own colour). Drawn with the KayKit Rogue: her hood is her helm.

- **Auto Shot** is her auto attack: an arrow at her target **anywhere within 16 m, close up too**, **moving or
  standing** (a casual game: no stopping to shoot), every 2 s × the weapon's speed, each for 47.8 × the same (the same
  damage a second as a one-handed swing). It starts by itself at an enemy fighting her anywhere in range (or one
  tapped); she loses a target past 20 m. An arrow can be dodged, and gives Focus as a swing gives rage.
- Her moves are instant shots at her target anywhere in range
  (moving or not; they can be dodged, as the Warrior's blows), in units of a normal swing (43), each worth about what
  its Warrior twin is for the same rage. **Concussive Shot is her big button** (her first move, the Focus builder, as Charge is the Warrior's); **Rapid Fire** and **Kill Shot** pop up over her head as
  long as they can be used.

| Ability | Level | Rage | Effect |
|---|---|---|---|
| Arcane Shot | 2 | 15 | As Heroic Strike: an arrow of its own at once, the shot +0.9 units more; it gives no Focus. On the GCD |
| Concussive Shot | 1 | +15 | As Charge: costs none, gives 15 Focus (from level 2). 0.3 units, and the target does everything at 55% speed for 4 s ("Dazed"). 5 s cooldown |
| Multi-Shot | 6 | 20 | As Cleave: at once, an arrow each at her target and the 2 nearest others within 7 m of it, each 80% of the shot (about what Cleave gives); no Focus. On the GCD |
| Poison Sting | 4 | 10 | Poison on her target (its icon as a debuff): 3 ticks of 0.4 units, the first at once, then every 3 s |
| Hunter's Mark | 14 | 0 | A passive (no button), as Sunder Armour: every Arcane Shot marks its target: it takes 15% more from everything for 20 s (its icon a debuff) |
| Tame Beast | 10 | 0 | A passive (no button; in Piercing Shots' old place): her pet, tamed at the stable master in the city (below, The Hunter's pet) |
| Piercing Shots | 18 | 0 | No longer hers (the pet took its place); kept as what the Mage's Wand Specialization does: each shot carries on through its target into the next enemy it meets, for half |
| Frost Trap | 22 | 15 | Set at her feet (one at a time); the first enemy within 2.2 m springs it: everything within 5 m attacks (and does everything) at 55% speed for 10 s. 4 s cooldown |
| Rapid Fire | 12 | 5 | Ready once she crits (it keeps till used, or till nothing is fighting her): another instant shot, 1.6 units |
| Kill Shot | 26 | 15 | Only on a target under 20% health: 3 units |
| Scatter Shot | 34 | 10 | Pops up while her target is casting a spell in bow range: breaks it off, and its caster can't cast for 6 s (it comes at her in melee meanwhile). No damage, one rank |

- **The quiver** slot opens at level **16** (no quivers drop before); a quiver carries attributes only, half an item's
  worth (her twin of the Warrior's dual wield, which adds a choice rather than power). **The horse**
  at level 20, as the Warrior's.

## Mage
The third class (Change character → New character → Mage), her own character as the Hunter is, and **the Hunter's twin
move for move**: the same rules and numbers under Classic WoW's mage spells, so the two ranged classes match and both
match the Warrior. She wears **cloth** (60% of plate's armour, as leather), fights from range with a **staff or wand**
(no melee), and her main attribute is **Intellect** (1% damage, 0.15% crit and 0.08% dodge a point, +3 a level; the
other, Agility, a fifth of the damage). Her rage is **Mana**: a blue bar, the same rules as rage and Focus (built by her
bolts and by being hit, never draining; WoW's mana runs the other way, empty to full, but nothing here may run down with
time). Drawn as KayKit's Mage: her hat is her helm, her robe her chest piece.

- **Shoot** is her auto attack, the Hunter's Auto Shot: an arcane bolt from her wand or staff at her target **anywhere
  within 16 m**, moving or standing, every 2 s × the weapon's speed (a wand ×1, a staff ×1.35 and +3% crit, as bow and
  crossbow), each for 47.8 × the same; it can be dodged and gives Mana.
- Every spell is **instant** (no cast bars: every move in the game goes off at once) and works as its Hunter twin
  (`TWIN` in `src/engine/tuning.ts`). **Frostbolt is her big button**; **Ice Lance** and **Pyroblast** pop up over her
  head while they can be used.

| Ability | Level | Mana | Effect |
|---|---|---|---|
| Fire Blast | 2 | 15 | As Arcane Shot: an instant blast of fire, the shot +0.9 units; it gives no Mana. On the GCD |
| Frostbolt | 1 | +15 | As Concussive Shot: costs none, gives 15 Mana (from level 2). 0.3 units, and the target is **chilled**: everything it does at 55% speed for 4 s. 5 s cooldown |
| Arcane Missiles | 6 | 20 | As Multi-Shot: violet missiles at her target and the nearest others round it (3 in all), each 80% of a shot. On the GCD |
| Ignite | 4 | 10 | As Poison Sting: her target burns (its icon as a debuff), 3 ticks of 0.4 units, the first at once, then every 3 s |
| Magic Weakness | 14 | 0 | A passive, as Hunter's Mark: every Fire Blast leaves its target taking 15% more from everything (her spells and bolts alike) for 20 s |
| Wand Specialization | 26 | 0 | A passive, as Piercing Shots was: each Shoot bolt carries on through its target into the next enemy it meets, for half |
| Frost Nova | 12 | 15 | As Frost Trap, sprung at once round her (only with an enemy within 5 m): everything within 5 m at 55% speed for 10 s. 4 s cooldown |
| Ice Lance | 34 | 5 | As Rapid Fire (WoW's Fingers of Frost): ready once she crits (it keeps till used, or till nothing is fighting her), a lance of ice, 1.6 units |
| Pyroblast | 26 | 15 | As Kill Shot: a great ball of fire, only on a target under 20% health, 3 units |
| Counterspell | 22 | 10 | As Scatter Shot: breaks off her target's spell, 6 s without casting |

- **The off-hand orb** slot (her twin of the quiver) opens at level **16**: an orb carries attributes only, half an
  item's worth. **The horse** at level 20, as everyone's.

### The Hunter's pet
From level 10 (Tame Beast) the Hunter has a beast at her side. She tames it at the **stable master**, by the archery
range in the city: any family she has slain at least one of (her kills, as the achievements count them), picked and
changed there any time. It is her level and draws on her: its health is **her max health** × its family's, and each
bite (every **1.6 s**) does **35%** of her Auto Shot's damage a second × 1.6 × its family's, so gear and talents that
raise her damage raise its (crits too; a pet's crit never readies Rapid Fire).
- It **follows** her (behind, to her right), runs faster when it falls behind, and is at her side at once past 30 m
  (a flight, the Hearthstone, the horse). It **bites her target** (auto attack on, within 20 m of her), else whatever is
  fighting it, else what it was biting.
- **Growl:** a melee enemy it bites turns on the pet and fights it till the pet falls, and takes none of the three
  turns at her. Ranged enemies keep shooting her.
- Blows on it can't be dodged, parried or blocked; her armour is its armour. Its health comes back (4% a second) after
  5 s unhurt.
- **Fallen**, it lies where it fell until nothing is fighting her, then gets up with at least half its health: no
  timers. Everything that was fighting it turns back on her.

| Family | Tamed from | Model | Health | Damage | Speed | Its trait |
|---|---|---|---|---|---|---|
| Wolf | Timber Wolf, canyon wolves, Shadowmaw Worg | the Timber Wolf | ×1 | ×1 | ×1.3 | Fast |
| Bear | Highland Grizzly, Blightfur Grizzly | the grizzly | ×1.5 | ×0.8 | ×0.9 | Its bite's growl also turns everything within 3 m of its target |
| Cat | tigers, panthers, lions | the Thornstripe Tiger | ×0.85 | ×1.3 | ×1.1 | Bites hardest |
| Boar | Ridgeback Boar, Blightback Swine | the boar | ×1.15 | ×0.95 | ×1 | Its first bite on each enemy stuns it 1.1 s (not a boss) |
| Raptor | Dune Raptor, velociraptors | the raptor | ×0.95 | ×1.05 | ×1.1 | Its bites bleed (3 ticks of 15% of the bite, as Rend, if nothing bleeds it yet) |
| Spider | Shadeweb Widow, Thornleg Lurker | the widow | ×0.95 | ×1 | ×1 | Its bites slow for 3 s |
| Crab | Saltshell Crawler | the crawler | ×1.1 | ×0.9 | ×0.9 | Takes 30% less from every blow |
| Bat | Gloomfang Bat, Pallid Nightwing | the bat | ×0.85 | ×1 | ×1.2 | Each bite catches another enemy within 2 m for half |

## Rogue
The fourth class (Change character → New character → Rogue), her own character as the others are, and **the Warrior's
twin move for move**: the same rules and numbers under Classic WoW's rogue moves (`TWIN` in `src/engine/tuning.ts`), as
the Mage is the Hunter's. She wears **leather** (as the Hunter), fights in melee with **daggers, swords and maces, one-handed
only** (she starts with a Worn Dagger) (no shield, no two-handers: one blade, or a blade in each hand from **level 10**, six levels before the
Warrior), and her main attribute is **Agility** (as the Hunter's). Her rage is **Energy**: a yellow bar, the same rules
as rage (built by fighting, never draining). Drawn as KayKit's Rogue (the Hunter's figure, a blade in her hand for the
bow); her hood is her helm. She learns her abilities and talents at the **barracks** in the city, as the Warrior does (Steve 2026-12-18; it was the tavern).

- **Stealth:** out of a fight she's hard to see: a camp notices her only at **half** the usual distance (`STEALTH`), so
  she can pick her fights and open with Cheap Shot.
- One blade fights as weapon and shield does (×1 dealt and taken, 8% parry) but with **no block**.

| Ability | Level | Energy | Effect |
|---|---|---|---|
| Cheap Shot | 1 | +15 | As Charge: her big button, the Energy builder. Rushes an enemy up to 14 m away and stuns it 1.1 s. 5 s cooldown |
| Sinister Strike | 2 | 15 | As Heroic Strike: a blow at once, +0.9 units. On the GCD |
| Blade Flurry | 6 | 20 | As Cleave: two enemies within 2.6 m, +0.4 units. On the GCD |
| Garrote | 4 | 10 | As Rend: her target bleeds, 3 ticks of 0.4 units, the first at once, then every 3 s |
| Expose Armour | 14 | 0 | A passive, as Sunder Armour: every Sinister Strike leaves its target taking 15% more from everything for 20 s |
| Riposte | 26 | 5 | As Overpower: ready once her target dodges or parries (it goes when nothing is fighting her), 1.6 units, +25% chance to crit |
| Fan of Knives | 34 | 20 | As Thunder Clap: 0.9 units to everything within 5 m, and they act at 55% speed for 10 s. 4 s cooldown |
| Eviscerate | 22 | 15 | As Execute: only on a target under 20% health, 3 units |
| Kick | 12 | 10 | As Pummel: breaks off her target's spell, 6 s without casting |

## Priest
The fifth class (Change character → New character → Priest), the **Mage's sister in kind: the Hunter's twin move for
move** under Classic WoW's priest spells (`TWIN` in `src/engine/tuning.ts`), holy gold and shadow violet. **Cloth**,
a **wand or staff** (Shoot as the Mage's, gold), **Intellect**, a blue **Mana** bar filled by fighting (never draining);
the off-hand orb from 16. Drawn as the Mage's figure for now. Races: Human, Dwarf, Nightwood Elf, Deathless (and the
Troll once there is one). She learns her talents at the **church** in the city (every city has one).

| Ability | Level | Mana | Effect |
|---|---|---|---|
| Smite | 1 | +15 | Her big button and first spell, holy (Steve 2026-12-19: a holy caster, not a Warlock's twin), as Concussive Shot: gives Mana, 0.3 units, and its target **slowed** to 55% for 4 s. 5 s cooldown |
| Mind Blast | 2 | 15 | As Arcane Shot: a bolt of shadow, the shot +0.9 units. On the GCD |
| Holy Nova | 6 | 20 | As Multi-Shot: light at her target and the nearest others round it (3 in all), each 80% of a shot. On the GCD |
| Shadow Word: Pain | 4 | 10 | As Poison Sting: 3 ticks of 0.4 units, the first at once, then every 3 s |
| Shadow Weaving | 14 | 0 | A passive, as Hunter's Mark: every Mind Blast leaves its target taking 15% more from everything for 20 s |
| Power Word: Shield | 6 | 0 | A passive, in Tame Beast's place: a golden shield worth **10% of her max health**, full again whenever nothing is fighting her, kept till blows break it (it takes them before her health). No timer |
| Mind Flay | 22 | 5 | As Rapid Fire: ready once she crits (it goes when nothing is fighting her), 1.6 units |
| Psychic Scream | 12 | 15 | As Frost Trap, sprung at once round her (only with an enemy within 5 m): everything within 5 m at 55% speed for 10 s. 4 s cooldown |
| Holy Fire | 34 | 15 | As Kill Shot: only on a target under 20% health, 3 units |
| Silence | 26 | 10 | As Scatter Shot: breaks off her target's spell, 6 s without casting |

## Warlock
The seventh class, **the Hunter's twin move for move** under Classic WoW's warlock spells (`TWIN`), fel shadow and
hellfire. **Cloth**, a **wand or staff** (Shoot as the Mage's, violet), **Intellect**, a blue **Mana** bar filled by
fighting; the off-hand orb from 16. Drawn as the Mage's figure for now. Races: Human, Deathless, Orc (and the Gnome
once there is one). He learns his talents at the **Shadowed Hall** in the city (a small dark crypt tucked into a north corner by
the walls, `src/engine/town.ts`).

| Ability | Level | Mana | Effect |
|---|---|---|---|
| Death Coil | 1 | +15 | His big button, as Concussive Shot: gives Mana, 0.3 units, and its target **cowers** (slowed to 55% for 4 s). 5 s cooldown |
| Shadow Bolt | 2 | 15 | As Arcane Shot: a bolt of shadow, the shot +0.9 units. On the GCD |
| Rain of Fire | 6 | 20 | As Multi-Shot: fire on his target and the nearest others round it (3 in all), each 80% of a shot. On the GCD |
| Corruption | 4 | 10 | As Poison Sting: 3 ticks of 0.4 units, the first at once, then every 3 s |
| Shadow Vulnerability | 14 | 0 | A passive, as Hunter's Mark: every Shadow Bolt leaves its target taking 15% more from everything for 20 s |
| Summon Demon | 1 | 0 | A passive, as Tame Beast: his demon at his side, the Imp from the start and the others as he levels (below) |
| Shadowburn | 22 | 5 | As Rapid Fire (WoW's Shadow Trance): ready once he crits (it goes when nothing is fighting him), 1.6 units |
| Howl of Terror | 34 | 15 | As Frost Trap, sprung at once round him (only with an enemy within 5 m): everything within 5 m cowers at 55% speed for 10 s. 4 s cooldown |
| Drain Soul | 26 | 15 | As Kill Shot: only on a target under 20% health, 3 units |
| Spell Lock | 12 | 10 | As Scatter Shot: breaks off his target's spell, 6 s without casting |

- **His demon** works as the Hunter's pet (its health and damage drawn on his, it falls and gets up the same way), but
  is summoned, not tamed, and as in WoW each demon answers him from its own level (Steve, 2026-12-17): the **Imp** from
  level 1, by itself; the **Voidwalker** from 10, the **Succubus** from 20 and the **Felhunter** from 30, each bound at
  the Shadowed Hall ("Summon demon" under its talents; a card says so as he reaches its level), and he can swap between
  them any time there. They come on top of his spells, never in a spell's place: Summon Demon is one passive, as Tame
  Beast is the Hunter's, so his spells are hers level for level. Drawn as the Jadeblight Weald's Cackling Imp, Bound
  Voidwalker, Shadowlash Temptress and Spellmaw Felhound.

| Demon | Health | Damage | Speed | Its way |
|---|---|---|---|---|
| Imp (1) | ×0.7 | ×1.15 | ×1.1 | Keeps 8 m off and throws firebolts (18 m/s) at his target; never draws an enemy off him |
| Voidwalker (10) | ×1.6 | ×0.65 | ×0.95 | The tank: takes 25% less, and every blow's threat turns everything within 3 m of its target on it (as the bear's growl) |
| Succubus (20) | ×0.85 | ×1.35 | ×1.1 | Lash of Pain: hits hardest; Seduction: her first lash on each foe (not a boss) holds it still for 2.5 s |
| Felhunter (30) | ×1.15 | ×1 | ×1.2 | Spell Lock: its bites on a caster (a foe that fights from range) hit 1.5× and always break its wind-up, poise or not |

## Druid
The eighth class, **the Warrior's twin move for move** under Classic WoW's feral druid moves (`TWIN`). **Leather**,
**Agility**, one-handed **maces and daggers** or a two-handed **mace or spear**; no shield, no dual wield, never a
block (dodging instead, as the Rogue). **Her forms are her fighting styles**: **Bear Form** in weapon and shield's
place (one weapon; from level 1; Rage, red) and **Cat Form** in two-handed's (a two-hander; from **level 10**;
Energy, yellow), switched with the style button (a bear's head or a cat's) and drawn as the Highland Grizzly or the
Thornstripe Tiger in her place (herself again on the horse, on the Character screen and in her portrait). Races:
Nightwood Elf (and the cattle-folk once there are some). She learns her talents at the **Tree Shrine** in the city (a great old oak with a small altar under it).

| Ability | Level | Rage | Effect |
|---|---|---|---|
| Pounce | 1 | +15 | Her big button, as Charge: rushes an enemy up to 14 m away, 30 damage and a 1.1 s stun round where she lands. 5 s cooldown |
| Claw | 2 | 15 | As Heroic Strike: a blow at once, +0.9 units. On the GCD |
| Swipe | 6 | 20 | As Cleave: two enemies within 2.6 m, +0.4 units. On the GCD |
| Rake | 4 | 10 | As Rend: her target bleeds, 3 ticks of 0.4 units, the first at once, then every 3 s |
| Faerie Fire | 14 | 0 | A passive, as Sunder Armour: every Claw leaves its target taking 15% more from everything for 20 s |
| Shred | 26 | 5 | As Overpower: ready once her target dodges or parries (it goes when nothing is fighting her), 1.6 units, +25% chance to crit |
| Demoralizing Roar | 12 | 20 | As Thunder Clap: 0.9 units to everything within 5 m, and they act at 55% speed for 10 s. 4 s cooldown |
| Ferocious Bite | 22 | 15 | As Execute: only on a target under 20% health, 3 units |
| Bash | 34 | 10 | As Pummel: breaks off her target's spell, 6 s without casting |

## Paladin
The sixth class, **the Warrior's twin move for move** under Classic WoW's paladin spells (`TWIN`), holy gold. **Plate**,
**Strength**, a one-handed **mace or sword and a shield**, or a **two-hander** from level 10 (**no dual wield**: a one-hander goes in the main hand only, the Character screen offers no off hand for it, and one worn there in an old save goes back to the bag (`handsOf` in `loot.ts`); the same for the Druid); his
rage is **Mana** (a blue bar, the same rules as rage: built by fighting, never draining). Drawn as the Warrior's figure.
Races: Human or Dwarf. He learns his talents at the **church** in the city.

- **Hammer of Justice is thrown** (Steve: "paladins don't rush around"): Charge's damage, stun and Mana, but he stays
  where he is and a golden hammer flies to the target at 24 m/s (close up too); it lands as Charge does, everything
  within 1.6 m of where it strikes stunned 1.1 s. He takes 0.35 s to throw it.

| Ability | Level | Mana | Effect |
|---|---|---|---|
| Hammer of Justice | 1 | +15 | His big button, the Mana builder: thrown up to 14 m, 30 damage and a 1.1 s stun round where it strikes. 5 s cooldown |
| Judgement | 2 | 15 | As Heroic Strike: a blow at once, +0.9 units. On the GCD |
| Seal of Command | 6 | 20 | As Cleave: two enemies within 2.6 m, +0.4 units. On the GCD |
| Consecration | 4 | 10 | As Rend: holy fire under his target, 3 ticks of 0.4 units, the first at once, then every 3 s |
| Judgement of the Crusader | 14 | 0 | A passive, as Sunder Armour: every Judgement leaves its target taking 15% more from everything for 20 s |
| Reckoning | 12 | 5 | As Overpower: ready once his target dodges or parries (it goes when nothing is fighting him), 1.6 units, +25% chance to crit |
| Holy Wrath | 26 | 20 | As Thunder Clap: 0.9 units to everything within 5 m, and they act at 55% speed for 10 s. 4 s cooldown |
| Hammer of Wrath | 34 | 15 | As Execute: only on a target under 20% health, 3 units |
| Rebuke | 22 | 10 | As Pummel: breaks off his target's spell, 6 s without casting |

## Shaman
The ninth class, **the Hunter's twin move for move** under Classic WoW's elemental shaman spells (`TWIN`): storm, frost,
flame and earth. **Mail** (80% of plate's armour; its classes Ringmail, Chainmail, Scalemail, Banded, Wyrmscale,
Stormcaller's), a **staff** (he starts with a Gnarled Staff; Shoot as the Mage's, a bolt of lightning), **Intellect**,
a blue **Mana** bar filled by fighting; the off-hand orb from 16. Drawn as the Mage's figure for now, his mail her robes'
cut in steel grey. Races: Orc or Troll (and the cattle-folk once there are some). He learns his talents at the
**Tree Shrine** in the city, as the Druid (his hide tent went with the Horde, out for now; the Shaman can't be made until it's back).

| Ability | Level | Mana | Effect |
|---|---|---|---|
| Frost Shock | 1 | +15 | His big button, as Concussive Shot: gives Mana, 0.3 units, and its target **frozen** (slowed to 55% for 4 s). 5 s cooldown |
| Lightning Bolt | 2 | 15 | As Arcane Shot: the shot +0.9 units. On the GCD |
| Chain Lightning | 6 | 20 | As Multi-Shot: his target and the nearest others round it (3 in all), each 80% of a shot. On the GCD |
| Flame Shock | 4 | 10 | As Poison Sting: 3 ticks of 0.4 units, the first at once, then every 3 s |
| Stormstrike | 14 | 0 | A passive, as Hunter's Mark: every Lightning Bolt leaves its target taking 15% more from everything for 20 s |
| Searing Totem | 10 | 0 | A passive, in Tame Beast's place: a totem planted where he fights (below) |
| Earth Shock | 12 | 5 | As Rapid Fire: ready once he crits (it goes when nothing is fighting him), 1.6 units |
| Earthbind Totem | 22 | 15 | As Frost Trap: set at his feet, it springs on the first enemy within 5 m: everything within 5 m at 55% speed for 10 s |
| Elemental Mastery | 34 | 15 | As Kill Shot: only on a target under 20% health, 3 units |
| Wind Shear | 26 | 10 | As Scatter Shot: breaks off his target's spell, 6 s without casting |

- **The Searing Totem** is a pet that never moves: planted where he is when a fight starts, it throws fire (as the
  Imp's firebolts, ×1.25 a pet's damage) at his target within **12 m** of it; nothing fights it, so it never falls.
  Once nothing is fighting him (or he's more than 20 m off) it's at his side again.

## Fighting styles and weapon types
Three styles, by the weapons worn, and four weapon types. **Pick one on the Character screen** (home, or pause mid-run):
the weapon slots under the doll run Main hand, Shield, Off hand, Two-hand, with **Equip** under the shield (weapon and
shield, from level 1), the two-hander (two-handed, from level 10) and the off hand (dual wield, from level 16), once you
have that style's weapons; the one in use says Equipped. There's no style button in the game view. The style's weapons' stats come with it; health keeps its share of the most. A run starts in the style last
used. Movement is the same in every style.

**Every weapon deals the same auto-attack damage a second** at the same weapon rating, and every style's swings do
too before the style's own damage (a test checks); they differ in how it comes (above), and in what the style trades:

| Style | Parry | Block | Damage dealt | Damage taken |
|---|---|---|---|---|
| Weapon and shield | 8% | 10% + 1% per class of shield | ×1 | ×1 |
| Two-handed | 5% | none | ×1.15 | ×1.15 |
| Dual wield | 5% | none | ×1.15 | ×1.15 |

**The trade:** two-handed and dual wield hit harder (everything you deal, swings and abilities) but take more (every
hit, after armour), with less parry and no block; weapon and shield is the safe one (as WoW's Defensive stance
against Battle and Berserker).

| Weapon | Speed | Its swings |
|---|---|---|
| Sword | ×1 | +5% chance to crit |
| Axe | ×1.1 | A second enemy in reach takes half |
| Mace | ×1.2 | 10% chance to stagger what it hits for 0.8 s, poise or not (not a boss) |
| Spear | ×1 | 1.2 m more reach |
| Dagger | ×0.75 | The Rogue's only: quicker, lighter stabs, +3% chance to crit |
| Bow | ×1 | The Hunter's Auto Shot (below) |
| Crossbow | ×1.35 | The Hunter's: slower, harder shots, +3% chance to crit |
| Wand | ×1 | The Mage's Shoot (as a bow) |
| Staff | ×1.35 | The Mage's: slower, harder bolts, +3% chance to crit (as a crossbow) |

A slower weapon's swings take longer by its speed and hit harder by as much.

## Rage
- A red bar under the (green) health bar, **0–100**, empty at the start of a run. **Before level 2 there's no rage at all** (nothing spends it: the bar is hidden and Charge,
  swings and hits give none); from level 2 (Heroic Strike, or the Hunter's Arcane Shot) it shows, starting from 0.
- Built by your **main-hand swings** (3.2 per second of the swing: 5.8 a swing with a shield, 9 two-handed; the off
  hand half as much), by **being hit** (40 × the share of your max health it took: a tenth of your health gives 4,
  blocked hits too) and by **Charge** (15). Heroic Strike's and Cleave's swings give none.
- It **never drains**: what you build stays for the rest of the run (no time pressure).
- Every ability but Charge costs rage (above); Focused Rage takes 1 off each.

## Talents
Each class has its own tree; the Warrior's:

| Talent | Row | Effect per rank | Max |
|---|---|---|---|
| Cruelty | 1 | +2% chance to crit | 5 |
| Toughness | 1 | +8 max health | 5 |
| Fleet Foot | 1 | +3% move speed | 5 |
| Flurry | 2 | +4% attack speed | 5 |
| Shield Mastery | 2 | +2% chance to block | 5 |
| Focused Rage | 2 | Abilities cost 1 less rage | 3 |
| Improved Cleave | 3 | Cleave hits one more enemy | 3 |
| Blood Craze | 3 | Heal 1 per hit | 5 |
| Improved Charge | 3 | Charge cooldown 8% shorter | 5 |
| Impale | 4 | Crits deal +20% more | 5 |
| Shockwave | 4 | Charge stuns everything near where you land for 0.5 s | 3 |
| Improved Overpower | 4 | Overpower deals +15% more | 3 |
| Battle Fury | 5 | +5% damage while at half rage or more | 3 |
| Fervour | 5 | Thunder Clap heals 5% of max health | 3 |
| Momentum | 5 | Charge deals +12% more | 5 |
| Executioner | 6 | +4% damage | 5 |
| Unbreakable | 6 | +10 max health, +1% chance to block | 5 |
| Sweeping Strikes | 6 | Overpower hits everything around you, +10% damage | 3 |

- **Rows of three**, one talent in each column for a way to play: offence (left), defence and health (middle),
  movement and the rest (right).
- A **row opens once 5 points per row above it** are spent in the rows above (any of their talents count), as WoW's: row 2
  needs 5, row 4 needs 15, row 6 needs 25 (level 34). Nothing on a row waits for a level of its own (abilities, styles and the horse come by
  level instead).
- **Impale** needs all 5 ranks of Cruelty first, and **Momentum** all 5 of Improved Charge.
- A talent that only does something with an ability you haven't learned yet can still be bought.
- What can't be had yet is greyed out. A save from before the tree changed keeps what still fits and gives the rest back
  as points.
- **Shockwave:** stuns everything within 3.5 m of where you land, 0.5 s per rank. **Sweeping Strikes:** Overpower hits
  all the way round, 1 m further. Charge's cooldown can't go below 40% (2 s). All talent damage, like everything you
  deal, is then multiplied by your level and gear bonus.

**The Hunter's tree** is the Warrior's slot for slot, each talent the same kind of thing for her (rage is Focus,
blocking is dodging; Cleave, Charge, Overpower and Thunder Clap are Multi-Shot, Concussive Shot, Rapid Fire and Frost
Trap).
Toughness, Fleet Foot and Blood Craze are the same talents in both.

| Talent | Row | Effect per rank | Max | The Warrior's twin |
|---|---|---|---|---|
| Lethal Shots | 1 | +2% chance to crit | 5 | Cruelty |
| Swift Shots | 2 | +4% attack speed | 5 | Flurry |
| Evasion | 2 | +2% chance to dodge | 5 | Shield Mastery |
| Focused Aim | 2 | Abilities cost 1 less Focus | 3 | Focused Rage |
| Improved Multi-Shot | 3 | Multi-Shot hits one more enemy | 3 | Improved Cleave |
| Improved Concussive Shot | 3 | Concussive Shot cooldown 8% shorter | 5 | Improved Charge |
| Mortal Shots | 4 | Crits deal +20% more | 5 | Impale |
| Entrapment | 4 | Frost Trap stuns what it catches for 0.5 s | 3 | Shockwave |
| Improved Rapid Fire | 4 | Rapid Fire deals +15% more | 3 | Improved Overpower |
| Hunter's Fury | 5 | +5% damage while at half Focus or more | 3 | Battle Fury |
| Frost Ward | 5 | Frost Trap heals 5% of max health when it springs | 3 | Fervour |
| Concussive Force | 5 | Concussive Shot deals +12% more | 5 | Momentum |
| Marksman | 6 | +4% damage | 5 | Executioner |
| Survivalist | 6 | +10 max health, +1% chance to dodge | 5 | Unbreakable |
| Barrage | 6 | Rapid Fire hits everything near the target, +10% damage | 3 | Sweeping Strikes |

- **Mortal Shots** needs all 5 ranks of Lethal Shots, **Concussive Force** all 5 of Improved Concussive Shot. **Barrage:** everything
  within 3.5 m of Rapid Fire's target. **Entrapment** doesn't stun a boss. Concussive Shot's cooldown can't go below 40% (2 s).

**The Mage's tree** is the Hunter's slot for slot, with the same effects, under Classic WoW's mage talents' names (Mana
for Focus; Arcane Missiles, Frostbolt, Ice Lance and Frost Nova for Multi-Shot, Concussive Shot, Rapid Fire and Frost
Trap). Toughness, Fleet Foot and Blood Craze are the same talents in all three.

| Talent | Row | Effect per rank | Max | The Hunter's twin |
|---|---|---|---|---|
| Critical Mass | 1 | +2% chance to crit | 5 | Lethal Shots |
| Netherwind Presence | 2 | +4% attack speed | 5 | Swift Shots |
| Prismatic Cloak | 2 | +2% chance to dodge | 5 | Evasion |
| Arcane Focus | 2 | Spells cost 1 less Mana | 3 | Focused Aim |
| Improved Arcane Missiles | 3 | Arcane Missiles hits one more enemy | 3 | Improved Multi-Shot |
| Improved Frostbolt | 3 | Frostbolt cooldown 8% shorter | 5 | Improved Concussive Shot |
| Ice Shards | 4 | Crits deal +20% more | 5 | Mortal Shots |
| Frostbite | 4 | Frost Nova freezes what it catches for 0.5 s | 3 | Entrapment |
| Fingers of Frost | 4 | Ice Lance deals +15% more | 3 | Improved Rapid Fire |
| Arcane Power | 5 | +5% damage while at half Mana or more | 3 | Hunter's Fury |
| Ice Barrier | 5 | Frost Nova heals 5% of max health | 3 | Frost Ward |
| Piercing Ice | 5 | Frostbolt deals +12% more | 5 | Concussive Force |
| Fire Power | 6 | +4% damage | 5 | Marksman |
| Arcane Fortitude | 6 | +10 max health, +1% chance to dodge | 5 | Survivalist |
| Shatter | 6 | Ice Lance bursts on everything near the target, +10% damage | 3 | Barrage |

- **Ice Shards** needs all 5 ranks of Critical Mass, **Piercing Ice** all 5 of Improved Frostbolt. **Shatter:**
  everything within 3.5 m of Ice Lance's target. **Frostbite** doesn't freeze a boss.

**The Priest's tree** is the Hunter's slot for slot (so the Mage's too), with the same effects, under Classic WoW's
priest talents' names (Holy Nova, Mind Flay, Smite and Psychic Scream for Multi-Shot, Concussive Shot, Rapid Fire and
Frost Trap).

| Talent | Row | Effect per rank | Max | The Hunter's twin |
|---|---|---|---|---|
| Holy Specialization | 1 | +2% chance to crit | 5 | Lethal Shots |
| Divine Fury | 2 | +4% attack speed | 5 | Swift Shots |
| Martyrdom | 2 | +2% chance to dodge | 5 | Evasion |
| Mental Agility | 2 | Spells cost 1 less Mana | 3 | Focused Aim |
| Improved Holy Nova | 3 | Holy Nova hits one more enemy | 3 | Improved Multi-Shot |
| Silent Resolve | 3 | Smite cooldown 8% shorter | 5 | Improved Concussive Shot |
| Shadow Power | 4 | Crits deal +20% more | 5 | Mortal Shots |
| Improved Psychic Scream | 4 | Psychic Scream stuns what it catches for 0.5 s | 3 | Entrapment |
| Improved Mind Flay | 4 | Mind Flay deals +15% more | 3 | Improved Rapid Fire |
| Force of Will | 5 | +5% damage while at half Mana or more | 3 | Hunter's Fury |
| Inspiration | 5 | Psychic Scream heals 5% of max health | 3 | Frost Ward |
| Searing Light | 5 | Smite deals +12% more | 5 | Concussive Force |
| Darkness | 6 | +4% damage | 5 | Marksman |
| Improved Fortitude | 6 | +10 max health, +1% chance to dodge | 5 | Survivalist |
| Shadow Reach | 6 | Mind Flay bursts on everything near the target, +10% damage | 3 | Barrage |

- **Shadow Power** needs all 5 ranks of Holy Specialization, **Searing Light** all 5 of Silent Resolve. **Shadow
  Reach:** everything within 3.5 m of Mind Flay's target. **Improved Psychic Scream** doesn't stun a boss.

**The Warlock's tree** is the Hunter's slot for slot, with the same effects, under Classic WoW's warlock talents' names
(Rain of Fire, Death Coil, Shadowburn and Howl of Terror for Multi-Shot, Concussive Shot, Rapid Fire and Frost Trap).

| Talent | Row | Effect per rank | Max | The Hunter's twin |
|---|---|---|---|---|
| Devastation | 1 | +2% chance to crit | 5 | Lethal Shots |
| Bane | 2 | +4% attack speed | 5 | Swift Shots |
| Demonic Embrace | 2 | +2% chance to dodge | 5 | Evasion |
| Cataclysm | 2 | Spells cost 1 less Mana | 3 | Focused Aim |
| Improved Rain of Fire | 3 | Rain of Fire hits one more enemy | 3 | Improved Multi-Shot |
| Grim Reach | 3 | Death Coil cooldown 8% shorter | 5 | Improved Concussive Shot |
| Ruin | 4 | Crits deal +20% more | 5 | Mortal Shots |
| Improved Howl of Terror | 4 | Howl of Terror stuns what it catches for 0.5 s | 3 | Entrapment |
| Nightfall | 4 | Shadowburn deals +15% more | 3 | Improved Rapid Fire |
| Emberstorm | 5 | +5% damage while at half Mana or more | 3 | Hunter's Fury |
| Siphon Life | 5 | Howl of Terror heals 5% of max health | 3 | Frost Ward |
| Improved Death Coil | 5 | Death Coil deals +12% more | 5 | Concussive Force |
| Shadow Mastery | 6 | +4% damage | 5 | Marksman |
| Fel Stamina | 6 | +10 max health, +1% chance to dodge | 5 | Survivalist |
| Conflagrate | 6 | Shadowburn bursts on everything near the target, +10% damage | 3 | Barrage |

- **Ruin** needs all 5 ranks of Devastation, **Improved Death Coil** all 5 of Grim Reach. **Conflagrate:** everything
  within 3.5 m of Shadowburn's target. **Improved Howl of Terror** doesn't stun a boss.

**The Shaman's tree** is the Hunter's slot for slot, with the same effects, under Classic WoW's shaman talents' names
(Chain Lightning, Frost Shock, Earth Shock and Earthbind Totem for Multi-Shot, Concussive Shot, Rapid Fire and Frost
Trap).

| Talent | Row | Effect per rank | Max | The Hunter's twin |
|---|---|---|---|---|
| Thundering Strikes | 1 | +2% chance to crit | 5 | Lethal Shots |
| Flurry | 2 | +4% attack speed | 5 | Swift Shots |
| Anticipation | 2 | +2% chance to dodge | 5 | Evasion |
| Convection | 2 | Spells cost 1 less Mana | 3 | Focused Aim |
| Improved Chain Lightning | 3 | Chain Lightning hits one more enemy | 3 | Improved Multi-Shot |
| Reverberation | 3 | Frost Shock cooldown 8% shorter | 5 | Improved Concussive Shot |
| Elemental Fury | 4 | Crits deal +20% more | 5 | Mortal Shots |
| Earth's Grasp | 4 | Earthbind Totem stuns what it catches for 0.5 s | 3 | Entrapment |
| Concussion | 4 | Earth Shock deals +15% more | 3 | Improved Rapid Fire |
| Elemental Devastation | 5 | +5% damage while at half Mana or more | 3 | Hunter's Fury |
| Healing Way | 5 | Earthbind Totem heals 5% of max health when it springs | 3 | Frost Ward |
| Improved Frost Shock | 5 | Frost Shock deals +12% more | 5 | Concussive Force |
| Call of Thunder | 6 | +4% damage | 5 | Marksman |
| Ancestral Knowledge | 6 | +10 max health, +1% chance to dodge | 5 | Survivalist |
| Lightning Overload | 6 | Earth Shock bursts on everything near the target, +10% damage | 3 | Barrage |

- **Elemental Fury** needs all 5 ranks of Thundering Strikes, **Improved Frost Shock** all 5 of Reverberation.
  **Lightning Overload:** everything within 3.5 m of Earth Shock's target. **Earth's Grasp** doesn't stun a boss.

**The Rogue's tree** is the Warrior's slot for slot, with the same effects, under Classic WoW's rogue talents' names
(Energy for rage, dodging for blocking; Blade Flurry, Cheap Shot, Riposte and Fan of Knives for Cleave, Charge,
Overpower and Thunder Clap). Toughness, Fleet Foot and Blood Craze are the same talents in every tree.

| Talent | Row | Effect per rank | Max | The Warrior's twin |
|---|---|---|---|---|
| Malice | 1 | +2% chance to crit | 5 | Cruelty |
| Lightning Reflexes | 2 | +4% attack speed | 5 | Flurry |
| Deflection | 2 | +2% chance to dodge | 5 | Shield Mastery |
| Relentless Strikes | 2 | Moves cost 1 less Energy | 3 | Focused Rage |
| Improved Blade Flurry | 3 | Blade Flurry hits one more enemy | 3 | Improved Cleave |
| Improved Cheap Shot | 3 | Cheap Shot cooldown 8% shorter | 5 | Improved Charge |
| Lethality | 4 | Crits deal +20% more | 5 | Impale |
| Kidney Shot | 4 | Cheap Shot stuns everything near where you land for 0.5 s | 3 | Shockwave |
| Improved Riposte | 4 | Riposte deals +15% more | 3 | Improved Overpower |
| Aggression | 5 | +5% damage while at half Energy or more | 3 | Battle Fury |
| Recuperate | 5 | Fan of Knives heals 5% of max health | 3 | Fervour |
| Initiative | 5 | Cheap Shot deals +12% more | 5 | Momentum |
| Murder | 6 | +4% damage | 5 | Executioner |
| Endurance | 6 | +10 max health, +1% chance to dodge | 5 | Unbreakable |
| Adrenaline Rush | 6 | Riposte hits everything around you, +10% damage | 3 | Sweeping Strikes |

- **Lethality** needs all 5 ranks of Malice, **Initiative** all 5 of Improved Cheap Shot.

**The Paladin's tree** is the Warrior's slot for slot, with the same effects, under Classic WoW's paladin talents'
names (Mana for rage; he has a shield, so blocking stays; Seal of Command, Hammer of Justice, Reckoning and Holy Wrath
for Cleave, Charge, Overpower and Thunder Clap). Pursuit of Justice is Fleet Foot under his name.

| Talent | Row | Effect per rank | Max | The Warrior's twin |
|---|---|---|---|---|
| Conviction | 1 | +2% chance to crit | 5 | Cruelty |
| Pursuit of Justice | 1 | +3% move speed | 5 | Fleet Foot |
| Vindication | 2 | +4% attack speed | 5 | Flurry |
| Redoubt | 2 | +2% chance to block | 5 | Shield Mastery |
| Benediction | 2 | Abilities cost 1 less Mana | 3 | Focused Rage |
| Improved Seal of Command | 3 | Seal of Command hits one more enemy | 3 | Improved Cleave |
| Guardian's Favor | 3 | Hammer of Justice cooldown 8% shorter | 5 | Improved Charge |
| Vengeance | 4 | Crits deal +20% more | 5 | Impale |
| Hammer of the Righteous | 4 | Hammer of Justice stuns everything near where it strikes for 0.5 s | 3 | Shockwave |
| Improved Reckoning | 4 | Reckoning deals +15% more | 3 | Improved Overpower |
| Sanctity Aura | 5 | +5% damage while at half Mana or more | 3 | Battle Fury |
| Healing Light | 5 | Holy Wrath heals 5% of max health | 3 | Fervour |
| Improved Hammer of Justice | 5 | Hammer of Justice deals +12% more | 5 | Momentum |
| Two-Handed Weapon Specialization | 6 | +4% damage | 5 | Executioner |
| Improved Devotion Aura | 6 | +10 max health, +1% chance to block | 5 | Unbreakable |
| Repentance | 6 | Reckoning hits everything around you, +10% damage | 3 | Sweeping Strikes |

- **Vengeance** needs all 5 ranks of Conviction, **Improved Hammer of Justice** all 5 of Guardian's Favor. **Hammer of
  the Righteous** stuns round where the hammer strikes (as Shockwave round where Charge lands).

**The Druid's tree** is the Warrior's slot for slot, with the same effects, under Classic WoW's feral druid talents'
names (no shield in her forms: dodging for blocking, as the Rogue's; Swipe, Pounce, Shred and Demoralizing Roar for
Cleave, Charge, Overpower and Thunder Clap). Feline Swiftness is Fleet Foot under her name.

| Talent | Row | Effect per rank | Max | The Warrior's twin |
|---|---|---|---|---|
| Sharpened Claws | 1 | +2% chance to crit | 5 | Cruelty |
| Feline Swiftness | 1 | +3% move speed | 5 | Fleet Foot |
| Blood Frenzy | 2 | +4% attack speed | 5 | Flurry |
| Feral Instinct | 2 | +2% chance to dodge | 5 | Shield Mastery |
| Ferocity | 2 | Moves cost 1 less Rage or Energy | 3 | Focused Rage |
| Improved Swipe | 3 | Swipe hits one more enemy | 3 | Improved Cleave |
| Feral Charge | 3 | Pounce cooldown 8% shorter | 5 | Improved Charge |
| Primal Fury | 4 | Crits deal +20% more | 5 | Impale |
| Brutal Impact | 4 | Pounce stuns everything near where you land for 0.5 s | 3 | Shockwave |
| Improved Shred | 4 | Shred deals +15% more | 3 | Improved Overpower |
| Savage Fury | 5 | +5% damage while at half Rage or Energy or more | 3 | Battle Fury |
| Furor | 5 | Demoralizing Roar heals 5% of max health | 3 | Fervour |
| Predatory Strikes | 5 | Pounce deals +12% more | 5 | Momentum |
| Heart of the Wild | 6 | +4% damage | 5 | Executioner |
| Thick Hide | 6 | +10 max health, +1% chance to dodge | 5 | Unbreakable |
| Leader of the Pack | 6 | Shred hits everything around you, +10% damage | 3 | Sweeping Strikes |

- **Primal Fury** needs all 5 ranks of Sharpened Claws, **Predatory Strikes** all 5 of Feral Charge.

## Gear
The Warrior wears **plate**, the Hunter **leather** and the Mage **cloth**. **Every drop is made for your class**
(2026-12-15: other classes' gear no longer drops; any already in a bag shows a red ✕ and "Warrior only", "Hunter only"
or "Mage only" on its card, and can't be worn). **Drops fill in your set:** each kind of piece you don't yet hold (worn
or in the bag, or picked up this run) in the class of the item dropping is **3×** as likely, so a tier's pieces come
in before the next tier's (`LOOT.missing`, `haveOf`). **Helms and shoulders come later**, as WoW's (Steve 2026-12-18): none drop, nor are a quest's reward, before level **20** (`KIND_LEVEL`), so the first two sets are four armour pieces and the weapons. Below level **6**, a quest's rewards (all three on offer) are always pieces of the first
class (Recruit's, Scout's, Linen) you don't yet hold, while any are missing (`LOOT.starterBelow`). The Character screen
shows the set to collect under your level: your level's class and how many of the kinds that drop for you then you
hold in it or better ("Iron set 5/8", green when full; `setProgress`). The Warrior's weapons are swords, axes, maces, polearms and
shields; the Hunter's bows, crossbows and quivers; the Mage's staves, wands and off-hand orbs. The Rogue shares the
Hunter's leather and the Warrior's one-handed swords and maces, and has daggers of her own (a card names every class that can use it: "Warrior or
Rogue only"); her drops are leather, daggers and one-handed blades. Leather's classes:
Scout's, Redmask, Serpentcoil, Tyranthide, Ossuary, then each class's own (Rogue Nightstitch, Hunter Wildtracker, Druid Feathermantle), as plate's, every five levels. Cloth's, after WoW's best-remembered cloth sets (the looks: Cloth sets, below); the last class is the Mage's
Spellwarden's, the Priest's Faithful or the Warlock's Nightwhisper:

| Cloth class | Item levels |
|---|---|
| Linen | 1–10 |
| Skysilk | 11–20 |
| Duskweave | 21–30 |
| Umbral | 31–40 |
| Boneshroud | 41–50 |
| Spellwarden's | 51–60 |
| Faithful | 51–60 |
| Nightwhisper | 51–60 |

Cloth's names: the class, then Cowl, Mantle, Robe, Gloves, Leggings or Slippers; Staff, Wand or Orb.

The Shaman's **mail** (80% of plate's armour), after WoW's mail:

| Mail class | Item levels |
|---|---|
| Ringmail | 1–10 |
| Chainmail | 11–20 |
| Scalemail | 21–30 |
| Banded | 31–40 |
| Wyrmscale | 41–50 |
| Stormcaller's | 51–60 |

**Attributes by class:** each class's main attribute gives **1% damage** a point (the Warrior's Strength, the Hunter's
Agility, the Mage's Intellect) and grows by 3 a level; the other grows by 1 and does far less (a Warrior's Agility: 0.2% crit and 0.1% dodge;
a Hunter's Strength: 0.2% damage). A Hunter's Agility also gives 0.15% crit and 0.08% dodge. Stamina (2 health) and
Spirit (regen) are the same for both.

The Warrior's gear: Greens (uncommon) and blues (rare) for now; no prefixes, epics or set bonuses yet. An item
has a kind (an armour piece, a one-handed weapon, a shield or a two-handed weapon), an item level, a **class** by its
item level, a base, and suffixes. Item levels: from two below the quest level (yours, within the zone's band) up to five above that, at most 30 (`rollItem` in loot.ts).

**Slots:** six armour pieces (helm, shoulders, chest, gloves, leggings, boots), always worn, and the weapon slots of
the three fighting styles: **main hand**, **off hand**, **shield** and **two-handed**. A one-handed weapon goes in
either hand. Only the style in use counts its weapons (armour always counts).

**Classes**, a new one every five item levels, each with its own look on the warrior (below) and its own name:

| Class | Item levels |
|---|---|
| Recruit's | 1–10 |
| Greenforged | 11–20 |
| Crimson Vigil | 21–30 |
| Highguard | 31–40 |
| Gravebone | 41–50 |
| Iron Vow | 51–60 |

(The Paladin's last class is his own, **Sunforged**, in place of Iron Vow: `PALADIN_BRACKETS`.)

Names: the class, then the piece: Helm, Pauldrons, Breastplate, Gauntlets, Legplates, Sabatons, Shield; one-handed
Sword, Axe or Mace; two-handed Greatsword, Greataxe, Maul or Spear (spears are two-handed only). A green adds its
suffix ("Crimson Vigil Breastplate of the Bear").

**Bases:** armour pieces and shields have **armour** = share × 8 × 1.5^((item level − 1) / 6), rounded; shares: chest
1, leggings 0.8, helm and shoulders 0.6, gloves and boots 0.5, shield 1.2 (counted only in the weapon and shield
style). Weapons have a **damage** rating = 10 × 1.5^((item level − 1) / 6). Everything you deal is multiplied by the
square root of your weapon's rating over the rating of a weapon of your level (between ×0.6 and ×1.3; dual wield
averages the two blades), so an old weapon falls behind as you level and a new class is a real upgrade. With no main
hand weapon he fights with his own sword (rating 10) and shield.

**Armour** cuts a hit by armour / (armour + 128 × 1.5^((attacker level − 1) / 6)): a full set of your level's armour
takes off about a fifth.

**Suffixes** give attributes: an item has `1 + round(0.6 × item level)` points (one-handed weapons and shields ×1.3,
two-handed weapons ×2.6, so every style's weapons add up to the same), split between the suffix's attributes (35–65%
to the first). One pool for armour and weapons:

| Suffix | Stats |
|---|---|
| of Strength | Strength |
| of Stamina | Stamina |
| of Agility | Agility |
| of Spirit | Spirit |
| of the Bear | Strength, Stamina |
| of the Tiger | Strength, Agility |
| of the Monkey | Agility, Stamina |
| of the Boar | Strength, Spirit |
| of the Whale | Stamina, Spirit |
| of the Wolf | Agility, Spirit |

The Mage's gear (cloth, staves, wands, orbs) has its own pool, the same with **Intellect** for Strength (Strength never
comes on her gear, Intellect only on hers):

| Suffix | Stats |
|---|---|
| of Intellect | Intellect |
| of the Eagle | Intellect, Stamina |
| of the Falcon | Intellect, Agility |
| of the Owl | Intellect, Spirit |

(and of Stamina, of Agility, of Spirit, of the Monkey, of the Whale and of the Wolf, as above).

| Attribute | One point gives |
|---|---|
| Strength | +1% damage |
| Stamina | +2 max health |
| Agility | +0.4% chance to crit |
| Spirit | Health comes back 3% faster (and a little sooner) |

**Blues:** a quest's reward is a blue **10%** of the time instead of a green. A blue has **two different suffixes**
(each with half of 1.5× a green's points) and a name of its own: its class's word and a word for the piece
("Gravewatch Helm", "Bonesplitter"). Blues show in blue (names, icon frames, beam, sky trail) and go only if you Sell
all.

Items saved before plate keep their slot (the old weapon slot is the main hand), item level and attribute points, and
get their class's base. Items from the brief spell of direct stats (9 December) turn back into attributes (Damage →
Strength, Health, Armour, Damage reduction and Block → Stamina, Crit and Attack speed → Agility, Regen → Spirit).

## Epic sets (the BiS hunt)
Steve, 2026-12-15: each class has **one epic (purple) set**, the best there is, **one piece of each kind it wears**
(`EPIC_SETS` in `loot.ts`), something to hunt for at the top. Blues stay as they are.

| Class | Set | Pieces |
|---|---|---|
| Warrior | Battlegear of the Ashen Crown | helm, pauldrons, breastplate, gauntlets, legplates, sabatons, Kingsbane (sword), Bulwark (shield), Ashfall (two-handed) |
| Hunter | Stormrunner's Harness | mask, spaulders, tunic, grips, leggings, treads, Thunderstring (bow), quiver |
| Mage | Regalia of the Starweaver | circlet, mantle, robe, gloves, leggings, slippers, Astralis (staff), Heart of the Starweaver (orb) |
| Rogue | Shadowveil Garb | hood, shoulderpads, jerkin, gloves, breeches, boots, Nightsting (dagger) |

- Item level **30**, fixed stats: **2×** a green's points (`EPIC.budget`), 60% your main attribute and 40% Stamina; the
  level's armour or weapon rating.
- **Only at level 60** (Diablo III-style, Steve): **any kill** has a **0.4%** chance (`EPIC.kill`), a **rare elite 10%**
  (`EPIC.rare`), and a quest **offered at level 60** has a **5%** chance (`EPIC.quest`) that one of its three rewards is the
  piece, shown on its card from the start. About 150 kills and 8 quests an hour make that roughly **one piece an hour**,
  a full set in about 8 to 10 hours at 30.
- **Never twice:** a piece you hold (worn, in the bag or picked up this run; or lying on the ground or in a body, or on a quest's
  card) is out of the pool, as the first set's pieces are (`epicsLeft`, `heldBracket`: an epic counts as a class above
  every other). Sold, it goes back in the pool.
- It goes into the body like any other item, the body glittering purple, with a
  banner ("[name] · Epic!"), the golden flash and a sound of its own (`sfx.epicDrop`); its name floats up in purple as you loot it.

## Transmog (the wardrobe)
A card explains it once per character (Steve, 2026-12-17; `mogCard` on the character): the first time they come into
their city (flown, hearthed or setting out) after spending a talent point, so never on the visit they spent it.
Steve, 2026-12-15: every armour piece of your own kind (plate, leather or cloth) you pick up **collects its look for good**
(`looks` on the character: the slot and its class, Recruit's to Champion's; an epic counts as the top class), even once
it's sold or discarded; what's worn and in the bag count too. **Tap the city's blacksmith** (every city has one: the
Wizard's Sanctum never takes its place) for the **Wardrobe**: the doll, "Looks collected: N / 36", and for each armour
slot its own look and every look collected for it; tap one and it shows over what's worn there (`mog`), on the doll and
in the game at once. Only how it looks: the stats are the piece's own. As WoW, a look shows only over something worn in
that slot. Looks are **each character's own** (Steve): they're kept on the character, so another character, even of the
same class, starts with none.

**Loot pools** (Steve, 2026-12-15): nothing a class can't use ever drops for it (no plate for the Mage, no bow for the
Warrior): camp drops, rare elites' blues, quest rewards, epics and starting gear all come from the class's own tables
(`DROPS`, `CLASS_GEAR`, `EPIC_SETS`); `lootpool.test.ts` rolls every class's pools to check.

## Wanted outlaws
Steve, 2026-12-18, from a WoW clip's "Bounty on Garrick Padfoot": a **Wanted** quest (`QuestDef.outlaw`) is to kill a
named outlaw who is always to be found at one of the zone's landmarks, one guard by him, no summoning: **Edric Vane**
(Redmask Cutthroat) at the Goldmeadows' old windmill, and **Silas Dunmore** (Dune Bandit) at the Sunscorch Expanse's
ruins. He stands there as you come within sight (`CAMP.wake`) and goes once you're well away and he's unhurt; he's
**1 level** over the quests' level with **2.4×** the health and **1.25×** the blows, drawn **1.1×** bigger, a lit torch in his
off hand (`WANTED`); his guard is one of the zone's own at its level. His body holds his head (or signet), looted to
finish the quest. Its card shows a Wanted poster with his name. One in three of the outlaws (cutthroats, bandits,
footpads) carry a torch as well.

## Rare elites
Steve, 2026-12-15: a camp waking has a **5%** chance (`RARE.chance`) that one of its mobs (not a boss or his guards, nor a
beast that leaves you be) is a **rare elite**: a name of its own ("Gorefang", "Old Vicejaw"…), **1 level** above the rest,
**3×** the health and **1.35×** the blows, drawn **1.2×** bigger, with a **silver** winged frame on its portrait (as WoW's
rares; bosses' are gold); no banner or map mark gives it away (Steve, 2026-12-18): you come upon it. It **always drops a blue**, and at level 60 has a **10%** chance of an
epic piece (25× a common mob's).
Which camps hold one is decided as the zone is laid out (and again each time a cleared camp comes back), from numbers of
its own.

## Gear you can see
Each armour piece worn shows on the warrior in its class's colours: the knight's own plate with its metal recoloured
(by class, from Recruit's to the last: worn rust-brown iron, dull iron, bright steel, blued steel, blackened steel,
gold; under the plate sets below) and its cloth too (drab, green, red, royal blue, crimson, white). The arms split at the elbow
(shoulders, gloves) and the legs at the knee (leggings, boots), so every piece shows on its own; an empty slot shows
his own steel. He holds the weapons of the style in use (sword and shield: main hand and shield; two-handed; dual
wield: a blade in each hand), a model for each class and weapon type, tinted to the class's metal
(`src/ui/gearLook.ts`): from the KayKit packs (Adventurers 2.0's coloured shields and bow too) and Quaternius's Medieval Weapons (2026-12-15),
most classes with two or three models for each kind (swords, axes, maces, polearms, daggers, bows, shields), each item one or the other (by its id),
so a tier's finds don't all look alike: plain steel and wood early on, a big sword, a claymore, a double axe, a scythe
and an evil red bow in the dark Reinforced class, a golden sword, bow and celtic shield in Champion's. In the run and on the paper doll.

**Weapon looks** (2026-12-17, Steve: the census "for weapons" too): from the second class on, each kind of weapon
is a model of our own after one of WoW Classic's best-remembered weapons of about those levels (`scripts/blender/weapons.py`,
props `gw_*`, our own names; their own colours, no class tint); the first class keeps the packs' plain ones, and
crossbows, quivers and orbs keep the packs'. Each class's epic weapons and shields are models of their own too
(`EPIC_LOOK`). The Mage's staff and wand (and the other casters') are these models from the second class on.

| Kind | 11–20 | 21–30 | 31–40 | 41–50 | 51–60 |
|---|---|---|---|---|---|
| Sword | Redmask Barb (Cruel Barb) | Silversong (Mirah's Song) | Sandfang (Jang'thraze) | Warchief's Edge (Dal'Rend's) | Moonsong (Quel'Serrar) |
| Axe | Foreman's Reaver (Smite's Reaver) | Crimson Hatchet (Scarlet Crusade) | Bonecleaver (Zul'Farrak) | Sunderer (Annihilator) | Deepwood Axe (Axe of the Deep Woods) |
| Mace | Cook's Mallet (Cookie's Tenderizer) | Vigil Mace (Scarlet Crusade) | Troll Skullcrusher (Zul'Farrak) | Anvilbreaker (Ironfoe) | Lightstone Hammer (Aurastone Hammer) |
| Dagger | Thief's Knife (Defias) | Scarlet Kris | Crystalfang (Fang of the Crystal Spider) | Emberedge (Alcor's Sunrazor) | Cinderfang (Perdition's Blade) |
| Greatsword | Ironbound Claymore | Silverwrought Champion (Truesilver Champion) | Sandlash (Sul'thraze) | Gravelord's Runeblade (Rivendare's) | Dawnward (the Ashbringer) |
| Greataxe | Corpsehewer (Corpsemaker) | Whirling Reaper (Ravager) | Bonesplitter Greataxe | Headsman's Cleaver (Executioner's Cleaver) | Runeglass Reaper (Arcanite Reaper) |
| Maul | Foreman's Maul (Smite's Mighty Hammer) | Vigil Maul (Mograine's Might) | Troll Skullcrusher | Earthshaker Maul (Hammer of the Titans) | Emberhand Maul (Hand of Ragnaros) |
| Polearm | Tribal Spear | Crimson Halberd | Frostbarb Spear (Ice Barbed Spear) | Smiting Halberd (Halberd of Smiting) | Dunebarb (Barb of the Sand Reaver) |
| Staff | Gnarled Staff | Silverspire Staff (Staff of Jordan) | Glamour Rod (Illusionary Rod) | Scholar's Charge (Headmaster's Charge) | Dominion Staff (Staff of Dominance) |
| Wand | Starshard Wand (Lesser Magic Wand) | Gravestone Rod (Gravestone Scepter) | Frostsnap Wand (Cold Snap) | Ghastgrip Wand (Skul's Ghastly Touch) | Cinderglass Wand |
| Bow | Ash Shortbow | Thornbough Longbow | Venomspit Bow (Venomstrike) | Bonewing Bow (Ancient Bone Bow) | Strikeshot Bow (Striker's Mark) |
| Shield | Redmask Buckler | Vigil Heater (Scarlet Crusade) | Highguard Heater (Imperial Plate) | Skullfire Shield (Skullflame Shield) | Drillspike Disk (Drillborer Disk) |

Epics: Kingsbane (after Thunderfury), Ashfall (after Doomhammer), the Bulwark (Might's shield), Dawnmaul and Dawnforge
(Lawbringer's hammers), the Aegis (a sun-faced kite), Nightsting, Thunderstring (after Rhok'delar), Thornclaw and
Moonbough, Astralis (after Atiesh), Lightbinder (after Benediction), Soulwick and Stormroot.

**Plate sets** (2026-12-15; remade 2026-12-17 after WoW's best-remembered sets, Steve): over those colours, every plate
piece shows its class's own model, so each class looks different, piece by piece (our own low-poly sets, our own
names, `scripts/blender/plate.py`, built into the Warrior's model and each race's). The last class and the epics are
each class's own (`CLASS_SETS` in `src/ui/gearLook.ts`): Tier 0 looks for levels 26–30, Tier 1 for the epics (Steve:
Tier 2 and up are kept for later content).

| Set | After (WoW) | Helm | Shoulders | Chest | Gloves | Leggings | Boots |
|---|---|---|---|---|---|---|---|
| Recruit's (1–5) | starting gear | padded leather cap with ear flaps | leather caps | quilted gambeson, belt (no cape) | leather wraps | cloth, leather knee pads | leather boots, turned-down cuffs |
| Greenforged (6–10) | Green Iron | closed green helm, gold bands and nasal | green domes, gold rims, small gold spikes | green scale, gold belt | green gauntlets, gold cuffs | green scale | green sabatons, gold cuffs |
| Crimson Vigil (11–15) | Chain of the Scarlet Crusade | open red war-cap, mail aventail, gold band | red domes, gold rims | red plate under a white tabard with a red flame, a belt of gold rings | big flared red gauntlets | mail, red knee cops | big flared red boots |
| Highguard (16–20) | Imperial Plate | white-silver closed helm, blue crest and temple fins | swept blue six-sided pauldrons | silver plate, gold belt | silver, blue cuffs | silver, gold knees | blue boots, gold cuffs |
| Gravebone (21–25) | Deathbone Guardian | dark hood-helm, a glowing ember slit | dark angular plates, bone spines | a sculpted ribcage, skull buckle | bone-clawed gauntlets | dark, spiked knees | dark pointed sabatons |
| Iron Vow (Warrior, 26–30) | Battlegear of Valor | gunmetal helm, gold bands and wings, green gem | round gunmetal pauldrons, heavy gold rims, green gems | gunmetal, gold bands, green gems | heavy gold cuffs | big gold knee cops | gold-cuffed sabatons |
| Sunforged (Paladin, 26–30) | Lightforge Armor | open gold crown-helm | two-tier gold pauldrons | gold cuirass over crimson, a crimson tabard with a gold sun | gold gauntlets | crimson, gold knees | gold sabatons |
| Ashen Crown (Warrior epic) | Battlegear of Might (Tier 1) | blued helm, two great horns | huge two-tier pauldrons, gold rims, a bristle of curved spikes | gunmetal, blue panels framed in gold | spiked gold cuffs | spiked gold knees | gold-cuffed sabatons |
| Sunward Oath (Paladin epic) | Lawbringer Armor (Tier 1) | gold helm, T visor, swept gold fins | flared gold pauldrons sweeping up into fins | gold plate, white-steel panels, white loincloth | gold gauntlets | gold, white knees | gold sabatons |

The Warrior's helm (a set's) is always closed or worn; a leather or cloth piece on him shows only as the colours.

**Leather sets** (2026-12-17): the Hunter's, the Rogue's and the Druid's leather likewise, a set per class over the
recoloured leather (`scripts/blender/leather.py`, built into the Rogue model and each race's), each after one of WoW's
best-remembered leather sets (our own names and models); her own hood stays off, the set's helm in its place. The
last class and the epics are each class's own (`CLASS_SETS`), and so are their names (Rogue Nightstitch, Hunter
Wildtracker, Druid Feathermantle; `namer` in `src/engine/loot.ts`).

| Set | After (WoW) | Look |
|---|---|---|
| Scout's (1–5) | starting gear | linen headband and feather, linen caps, tunic, wraps, ankle ties |
| Redmask (6–10) | Defias Leather | dark grey-green leathers, crossed straps, a red bandana over the face |
| Serpentcoil (11–15) | Embrace of the Viper | violet leather coiled with gold, a serpent rearing from the brow, serpent-headed pads |
| Tyranthide (16–20) | Devilsaur Leather | ochre scaled hide banded in brown, a crown of the beast's teeth, fur, claws |
| Ossuary (21–25) | Cadaverous Garb | black leather striped grey, a hood, round steel pauldrons, a red gem |
| Nightstitch (Rogue, 26–30) | Shadowcraft (Tier 0) | violet-grey, a dark hood and mask, green gems |
| Wildtracker (Hunter, 26–30) | Beaststalker (Tier 0) | gold-brown scale, a horned beast's skull for a helm, white fur |
| Feathermantle (Druid, 26–30) | Wildheart (Tier 0) | a violet robe, teal feather mantles and crest |
| Shadowveil (Rogue epic) | Nightslayer (Tier 1) | black and blood red, a closed helm with a red guard, a skull |
| Stormrunner's (Hunter epic) | Giantstalker (Tier 1) | steel scale, a mail coif, tall gold-framed slab pauldrons |
| Grovewarden (Druid epic) | Cenarion (Tier 1) | a bark-scaled robe, leafy mantles, antlers and leaves |


**Cloth sets** (2026-12-17): the Mage's, the Priest's and the Warlock's cloth likewise, a set per class over the
recoloured cloth (`scripts/blender/cloth.py`, built into the Mage model and each race's), each after one of WoW's
best-remembered cloth sets (our own names and models); the set's helm takes the place of her own hat. The last class
and the epics are each class's own (`CLASS_SETS`). The Shaman's mail is drawn on the same body: only his own Tier 0
and Tier 1 sets show as sets (mail's shared classes are its colours till mail has looks of its own).

| Set | After (WoW) | Look |
|---|---|---|
| Linen (1–5) | starting gear | a headwrap, small linen caps, a tunic to mid-thigh, a rope belt |
| Skysilk (6–10) | Azure Silk | a sky-blue robe trimmed white, a silk hood, tasselled pads, turned-up slippers |
| Duskweave (11–15) | Black Mageweave | black cloth to the knee, split, silver trim, angular pads with silver blades |
| Umbral (16–20) | Shadoweave | a violet robe, black side panels, a black hood and violet mask, a gold belt |
| Boneshroud (21–25) | Necropile | a black-teal shroud, bone ribs across the breast, bone spines on the pads |
| Spellwarden's (Mage, 26–30) | Magister's (Tier 0) | crimson and violet, gold-rimmed, a great collar fanned up behind the head |
| Faithful (Priest, 26–30) | Devout (Tier 0) | a lavender robe, a tall mitre, stepped square mantles |
| Nightwhisper (Warlock, 26–30) | Dreadmist (Tier 0) | a violet hood and mask crowned with spikes, glowing eyes, beasts' skulls on the shoulders |
| Stormcaller's (Shaman, 26–30, mail) | The Elements (Tier 0) | blue mail, bronze, a horned cap, a forked totem standing off each shoulder |
| Starweaver (Mage epic) | Arcanist (Tier 1) | violet and gold, a flame-red front panel, a finned circlet |
| Dawnchoir (Priest epic) | Prophecy (Tier 1) | grey-blue, red and gold, two red panels standing above the head |
| Hollow Pact (Warlock epic) | Felheart (Tier 1) | crimson and gold, fel-green gems, great horns, horned shoulders, a skull |
| Earthcaller (Shaman epic, mail) | Earthfury (Tier 1) | violet-black mail veined with lava, huge stone pauldrons |


## Achievements
Each character earns its own (Character → **Achievements**, under Talents; they replaced the Stats screen). They give
no points: each category shows how many of its achievements are earned, time played is at the top, and tapping one not
yet earned shows a bar of how far along it is (an earned one shows the date). An earned one is announced in the banner
mid-run. Progress comes from the character's lifetime stats (`src/ui/stats.ts`), so kills, bosses, crits,
items and levels counted before achievements came in count towards them. Defined in `src/ui/achievements.ts`.

| Category | Achievements |
|---|---|
| Character | Reach level 5, 10, 15, 20, 25 and 30 |
| Exploration | Discover 10, 50 and 200 places; explore each wild zone (every place of it, kept over visits: "Explore [zone]") and all of them ("Seasoned Explorer") (flying to each zone went, 2026-12-15) |
| Quests | Hand in 1, 10, 25, 50, 100 and 250 quests; a quest for every zone; 25 quests in each zone ("Friend of the [zone]") |
| Bosses | Defeat each of the 11 bosses, all of them, 10 and 50 bosses |
| Slayer | Defeat 100, 1,000, 5,000 and 10,000 enemies; 100 of each family (beasts, vermin, goblins and kobolds, quillbacks, bandits and raiders, undead, monsters, elementals and oozes, sea folk, dragonkin, gnolls, leper gnomes, harvest golems, dinosaurs); one of every kind of foe |
| Combat | 100 and 1,000 critical hits; dodge 100 and 1,000 blows; deal 100,000 and 1,000,000 damage; clear 10, 100 and 500 camps |
| Loot | Pick up 10, 100 and 500 items; 1, 10 and 50 rare (blue) items; wear blue armour in all six armour slots; buy each bag (Linen Pouch, Woollen Satchel, Traveller's Pack, Silk Haversack: one each) |

## Treasure chests
Every wild zone has 6 set spots where a treasure chest may stand (`chestSpots` in `src/engine/chests.ts`: open ground at the middle of a mob area, so it's guarded, kept off the roads, water, landmarks, the boss's lair, passes and the settlement, at least 45 m apart). At most one chest stands in a zone at a time (`State.chests`, kept with the character).
- Coming to a zone for the first time, and each time its wait runs out: a 60% chance a chest appears at one of its spots (never the spot the last one stood at), else another wait.
- Opening it (Loot within 3.2 m, or tap it): one item, a green, or a blue 35% of the time, at your level, straight into your bag. With the bag full it stays shut.
- Then the wait: 420 s, give or take 30%, counted wherever you are.
All in `CHEST` (`src/engine/tuning.ts`).

## Enemies
| Enemy | Health | Hit | Wind-up | XP | Notes |
|---|---|---|---|---|---|
| Goblin Prospector | 84 | 6 | 0.85 s | 2 | The jungle's (Venture Co., moved from the forest 2026-12-15, then from the red canyons 2026-12-17): a wiry green goblin with huge ears, a hooked nose and a toothy grin, in a mustard work vest, swinging a pickaxe; fast, in crews. Hitting it interrupts its swing |
| Goblin Fireslinger | 90 | 13 | 1 s | 3 | The goblin crews' caster (rust-orange vest, goggles, a satchel of bombs): keeps about 9 m away and hurls fireballs. Hitting it interrupts it |
| Timber Wolf | 66 | 5 | 0.7 s | 2 | The Highbough Wilds': grey, very fast, in packs, a short bite. Hitting it interrupts it |
| Rat | 45 | 4 | 0.6 s | 1 | The cave's: quick, in swarms, a nip. Hitting it interrupts it |
| Dustwhirl Elemental | 200 | 13 | 0.85 s | 4 | The desert's air elementals: a hooded body of dust-laden wind on a vortex, streaks of wind wound round it, yellow eyes, clawed fists in iron bracers; quick, in twos and threes from the second tier on, a hard punch. Hitting it interrupts it |
| Windfang Serpent | 120 | 10 | 0.8 s | 3 | The red canyons' wind serpents, in twos and threes: always on the wing, a long green serpent hanging upright under big wings of scale-feathers paling to gold, a pale ridged belly, a crown of spiky plumes; it rears back and strikes in with a bite (1.7 m). Hitting it interrupts it |
| Elder Skycoil | 250 | 18 | 1.1 s | 6 | The wind serpent drawn half as big again in lilac and white, among the serpents from the second tier on: keeps about 9 m away and breathes lightning. Can't be interrupted |
| Cliffwing Chimaera | 320 | 18 | 1 s | 6 | The red canyons' chimaeras, one at first, then twos and threes: two-headed beasts always on the wing, as Stonetalon's, a black mane over the shoulders, long ridged horns, orange hide, cream fur and broad gold wings ragged at the edge; they rear back, then lunge, both heads snapping (2.4 m). Can't be interrupted |
| Stormback Thunder Lizard | 300 | 16 | 0.95 s | 5 | The Barrens' thunder lizards, in twos and threes: a heavy rhino of a lizard covered in big domed blue scales, with a double row of jade crystal plates down the back, a great horn on the nose, tusks and a spiked tail; lowers its head and butts (a 2.4 m reach), and from further off (up to 11 m) throws lightning from its horn as it comes on, never backing away. Hard to knock back. Can't be interrupted |
| Ashback Kodo | 360 | 18 | 1.05 s | 6 | The red canyons' kodos, in herds of two to four: huge and slow, a hump over the shoulders, a long low head with a great nose horn, two horns sweeping forward and the mouth hanging open; they leave you be until one of the herd is hit, then lower the head and swing the horns (a 2.6 m reach). Hard to knock back. Can't be interrupted |
| Cliffwing Chimaera | 320 | 18 | 1 s | 6 | The red canyons' chimaeras, one at first, then twos and threes: two-headed beasts always on the wing, as Stonetalon's, a black mane over the shoulders, long ridged horns, orange hide, cream fur and broad gold wings ragged at the edge; they rear back, then lunge, both heads snapping (2.4 m). Can't be interrupted |
| Crystalback Basilisk | 260 | 16 | 1 s | 4 | The red canyons' basilisks, in twos to fours: a low six-legged lizard under a high dark shell spotted gold, teal crystals growing from it; rears back and snaps its jaws shut in a lunge (a 1.9 m reach). Slow. Can't be interrupted |
| Rimrock Giant | 760 | 32 | 1.45 s | 9 | The Sorrowtide Coast's mountain giants (the red canyons' until 2026-12-17), an elite: a hunched hulk of light grey stone over twice the knight's height, a long stone face under a fluted crown (deep sockets, a grimace of teeth, a beard in great locks down its chest), shaggy yellow-green moss over the shoulders and back and round the face, long arms ending in huge fists; always alone, and passive: it leaves you be until you strike it (Steve). Very slow; a huge overhead two-fisted slam (a 2.7 m reach), barely moved by knockback. Can't be interrupted |
| Ridgesail Basker | 250 | 15 | 0.9 s | 4 | Emberfern Crater's sail-backed lizards, as Un'Goro's diemetradons (2026-12-17), in pairs and threes: squat and heavy on four sprawled legs, yellow-green blotched darker, a tall red-brown sail on stiff spines from the shoulders to the hips and a low fin down the tail, a blunt head with two pale tusks; bites (`scripts/blender/sailback.py`, the crocolisk's road). |
| Blackpitch Lurker | 260 | 16 | 1.1 s | 4 | The jungle's tar beasts (Un'Goro's, parked by the Tar Pits until an Un'Goro zone ships), alone at first, in twos further in: a hunched hulk of glossy blue-black tar 3 m tall, cords round its forearms and thighs, green moss only on top (head, shoulders and back) sprouting pale flowers, a small sunken face with pale eyes and a beard of moss tendrils, long arms ending in three great hooked claws; a normal mob, not an elite: a slow two-armed clawing slam. Hitting it interrupts it |
| Sludgeroot Creeper | 260 | 16 | 1.1 s | 4 | The Weeping Fen's bog beasts, as the Wetlands' fen creepers (2026-12-17): the tar beast's body in deep blue with a teal mane of moss (a re-colour, `tarbeast-fen`). |
| Rotroot Flayer | 520 | 25 | 1.3 s | 7 | A bog beast (Dire Maul's Warpwood moss flayers, Felwood's corrupted bog beasts), in the Jadeblight Weald: the tar beast's hunched hulk, 2.4 m (Steve: smaller) in a dark mossy hide, a deep green mane over its head and back with yellow flowers, a small sunken face with a moss beard, and great shards of crimson bark plating its arms and legs; a slow, heavy slam (1.8 m). Alone at first, then in pairs. Staggers only now and then |
| Mirejaw Crocolisk | 210 | 14 | 0.9 s | 4 | The swamp's crocolisks, in twos and threes: long and low on six legs, green-grey down the sides, a duller green ribbed back between rows of tan spikes, a pale belly, a scowling head with whiskered jaws that lunge and snap (a 1.9 m reach). Can't be interrupted |
| Reefclaw Pincher | 200 | 13 | 0.85 s | 3 | The pirate cove's makrura, two to four together on the sand: lobster-men, squat on four splayed pointed legs under a great red-orange carapace spotted cream, a pale ridged belly, small hooded stalked eyes, horn-like antennae and a beard of feelers, two huge claws held low in front; crushes with both claws at once (1.7 m). Hitting it interrupts it |
| Reefclaw Shellback | 290 | 17 | 1 s | 5 | The Reefclaws' heavy-shelled kind among the later camps, as the old world's horned makrura: a maroon shell ringed with spiked plates, great red horn antennae with glowing tips, small glowing eyes, four glowing tendrils hanging from the mouth, long hooked claws; slower, tougher, a longer crushing reach (1.9 m). Can't be interrupted |
| Shoalback Snapjaw | 300 | 16 | 1 s | 5 | The pirate cove's snapjaw turtles, in twos and threes on the sand: blue and scaly under a tall yellow shell ringed by one pale ribbed roll and crowned with tiers of big triangular plates; a tall scowling head with an upturned nose, a gaping jaw with two splayed tusks and a chin spike, a lunging snap (1.9 m). Slow, and the shell shrugs off most knockback. Can't be interrupted |
| Sandhive Burrower | 150 | 11 | 0.85 s | 3 | The desert's silithid burrowers, in swarms of three and four: one great domed shell of overlapping orange bands with deep-blue flame markings, short chunky legs of serrated chitin plates, its head tucked under the front with hooked mandibles; a bladed stab (1.7 m). Hitting it interrupts it |
| Sandhive Ambusher | 320 | 19 | 1.05 s | 6 | The silithids' ambusher, leading the bigger swarms from the second tier on: high on long legs of broad serrated crimson chitin plates, wing covers standing in a tall spiked triangle, striped black, two serrated scythes held up like a mantis's; a slow, wide double cut (2.1 m). Can't be interrupted |
| Sandhive Stinger | 85 | 8 | 0.7 s | 2 | The silithids' wasp, hovering over the swarms: upright, facing you, its head on top, four spotted orange wings raised in a V, green flared shoulder plates over long black bladed arms spread wide, a dark banded abdomen hanging straight down to a needle sting; quick, darts in and stings. Hitting it interrupts it |
| Sandsting Scorpid | 230 | 15 | 0.95 s | 4 | The desert's scorpids, in twos to fours: lilac shell with dark spots, huge pincers, the sting whipping over its head (a 1.6 m reach). Can't be interrupted |
| Shadeweb Widow | 200 | 14 | 1 s | 4 | Highbough's spider (the cave's until 2026-12-16): glossy blue-black, red marks on its back; a slow venomous lunge. Can't be interrupted |
| Thornleg Lurker | 260 | 16 | 0.95 s | 5 | Moonwood's spider, in nests: banded lime and cream, its thick legs bristling with short spines; about the widow's size, a heavy lunge (1.6 m). Can't be interrupted |
| Bog Frog | 70 | 6 | 0.7 s | 1 | The swamp's: hops in, a tongue-lash. Hitting it interrupts it |
| Marsh Wasp | 50 | 5 | 0.55 s | 2 | The swamp's: very fast and fragile, a sting. Hitting it interrupts it |
| Bogscale Adder | 140 | 13 | 0.95 s | 4 | The swamp's adders, in twos and threes: a long banded ground snake (brick red, cream rings edged black), the front raised, a broad viper's head; draws back and lunges (a 1.9 m reach). Hitting it interrupts it |
| Bogscale Serpent | 250 | 17 | 1 s | 5 | The swamp's hooded serpents, one or two with the adders: rears 2.6 m tall into a huge ribbed hood edged with a flame-coloured frill of spines, a crested lizard's head on top; draws the hood back and strikes down (a 2.3 m reach). Can't be interrupted |
| Mouldering Dead | 150 | 11 | 1 s | 3 | The zombie, the Plaguelands': slow and sturdy, shambling, both fists brought down overhead. Hitting it interrupts it |
| Gravegnaw Ghoul | 100 | 9 | 0.7 s | 3 | The ghoul, the crypt's: quick and frail, hunched and long-armed, in packs; it lopes in and rakes with both claws (1.5 m). Lies on the floor in the crypt till you come close. Hitting it interrupts it |
| Dune Bandit | 95 | 8 | 0.8 s | 2 | The desert's: the Redmask Cutthroat in sun-bleached sand and rust, quick, in gangs, a short sword. Hitting it interrupts it |
| Prickling | 60 | 5 | 0.65 s | 1 | The desert's: a small biting cactus. Hitting it interrupts it |
| Thornhulk | 330 | 20 | 1.2 s | 5 | The desert's heavy: a hulking cactus with a slow punch. Can't be interrupted |
| Sandscour Vulture | 90 | 8 | 0.75 s | 2 | The desert's carrion birds, in flocks: always on the wing, hovering on huge black wings, a bald red head over a cream ruff, long red legs; it rears up, then swoops in and rakes with its talons (1.6 m). Hitting it interrupts it |
| Sunscorch Roc | 280 | 17 | 1 s | 5 | The vulture drawn half as big again in crimson, from the third tier on, among the vulture flocks: a heavier, wider rake (2.1 m). Can't be interrupted |
| Oldbough Stomper | 400 | 22 | 1.2 s | 6 | The Highbough Wilds' treants, in groves of two to four: a walking tree the knight's height (Steve, 2026-12-15), olive-gold bark in long ridges, the trunk flaring at the foot into clawed roots, a long calm face of wood with glowing pale eyes in deep sockets and a beard of bark ridges round a small mouth, bare crooked branches rising from its crown, twigs at its wrists, three long claws on each hand, an amulet on a cord; slow, a clawed swipe (1.6 m). Can't be interrupted |
| Oldbough Tangler | 300 | 18 | 1.15 s | 6 | The groves' casters, from the second tier on: the stomper's build in dark brown bark, in leaf (violet clumps on its branches and wrists), amber eyes, glowing green vines wound round its arms; keeps back and hurls green bolts of the wild (10 m). Can't be interrupted |
| Timbergrinder Shredder | 460 | 26 | 1.2 s | 7 | The goblin crews' logging walker, with them in the jungle from the first tier on (two in the last), as Classic's Stonetalon and Ashenvale shredders: a squat riveted tan cabin with a scowling face (a V brow, green lamp eyes, a glowing furnace grille with ivory tusks), a goblin pilot in the hatch on top, two exhaust stacks, horned shoulder pods with green lamps, a buzz saw on the right arm and a three-hook grapple on the left, huge pointed feet. Slow; a long, heavy saw chop (2.4 m). Can't be interrupted |
| Goblin Bruiser | 360 | 22 | 1.25 s | 5 | The goblins' heavy, the crew's hired muscle: drawn bigger, in spiked iron pauldrons and a breastplate, a spiked mace and a buckler. Can't be interrupted |
| Redmask Cutthroat | 95 | 8 | 0.8 s | 2 | The forest's outlaws: a red cloth mask over the lower face, a brown leather jerkin, studded pauldrons, a broad short sword; quick, in gangs. Hitting it interrupts it |
| Blackveil Footpad | 95 | 8 | 0.8 s | 2 | The Verdant Fells' outlaws, as Arathi's Syndicate (2026-12-17): the Redmask Cutthroat in navy-black leathers and an orange mask (`human-syndicate`). |
| Crimson Oath Crusader | 130 | 11 | 0.85 s | 4 | The Blighted Marches' zealot crusaders (the Scarlet Crusade), in their own area and at the Crimson Bastion: bare-faced, crimson tunic and pauldrons, a long white tabard with a crimson rising sun, a longsword. Hitting it interrupts it |
| Crimson Oath Inquisitor | 100 | 14 | 1 s | 4 | With the crusaders: a crimson robe with a white panel and tabard, a pale staff; keeps about 9 m back and throws holy fire. Hitting it interrupts it |
| Redwake Buccaneer | 110 | 10 | 0.8 s | 3 | The Sorrowtide Coast's pirates (the Bloodsail), in their own area and at Redwake Landing: a spotted crimson headscarf, an eye patch, a white shirt, crimson sash and breeches, a cutlass. Hitting it interrupts it |
| Redwake Magus | 95 | 13 | 1 s | 3 | With the buccaneers: a black robe with a crimson panel and gold, the headscarf, a driftwood staff with a sea-green orb; throws bolts of brine from about 9 m. Hitting it interrupts it |
| Redmask Firebrand | 90 | 13 | 1 s | 3 | The outlaws' renegade fire mages, with the cutthroats from the second tier on and at the mill: a crimson robe with a black panel, the red mask, a staff holding an ember; keep about 9 m back and throw fireballs. Hitting it interrupts it |
| Blackveil Mystic | 90 | 13 | 1 s | 3 | The Blackveil's casters, as the Syndicate's shadow mages (2026-12-17): the Redmask Firebrand in the Blackveil's colours (`human-syndicate-mage`). |
| Ogre Bruiser | 720 | 34 | 1.45 s | 10 | The forest's heaviest, worth two goblin bruisers: very slow, a huge, wide swing of an iron-bound maul; barely moved by knockback. Can't be interrupted |
| Ogre Twinmage | 420 | 22 | 1.2 s | 8 | The ogres' two-headed magi, with the ogres in the last tier and at the tower: slow, keep about 10 m back and hurl fireballs. Hitting it interrupts it |
| Amberwing Pterrordax | 130 | 10 | 0.8 s | 3 | The jungle's pterrordaxes, in twos to fours: always on the wing, hovering on great tan membrane wings, burnt-orange skin over a cream belly, a tall swept-back crest and a long toothy beak gaping; it rears back with its wings high, then lunges in and snaps (1.8 m). Hitting it interrupts it |
| Gloomfang Bat | 80 | 7 | 0.7 s | 2 | The haunted woods' bats (the cave's until 2026-12-16), in flocks: always on the wing, hovering on huge wine-brown membrane wings, russet fur and a dark mane, tall ears, a pug snout and a gaping mouth of fangs; it rears back with its wings high, then lunges in and bites (1.5 m). Hitting it interrupts it |
| Pallid Nightwing | 240 | 15 | 0.9 s | 5 | The bat drawn bigger in ash grey with pale pink wings, from the third tier on, among the bat flocks and in pairs: a heavier bite (1.9 m). Can't be interrupted |
| Skeleton Rattler | 120 | 9 | 0.95 s | 2 | The crypt's bare skeletons, a rusty sword in hand. Rise from the ground. Hitting it interrupts its swing |
| Skeleton Warrior | 390 | 24 | 1.3 s | 5 | The crypt's heavy: a bigger skeleton in a horned helm, spiked pauldrons and a navy tabard, a leaping falchion chop. Can't be interrupted: block, parry or charge it |
| Snowling | 60 | 5 | 0.65 s | 1 | The snowfields': a little yeti, in swarms, a bite. Hitting it interrupts it |
| Canyon Wolf | 80 | 6 | 0.7 s | 2 | The red canyons': the timber wolf in light brown, very fast, in packs, a little tougher than the forest's. Hitting it interrupts it |
| Silvermane Wolf | 90 | 7 | 0.7 s | 2 | The Verdant Fells' (the Hinterlands' wolves): the timber wolf in silver-white, very fast, in packs, a touch tougher than the canyons'. Hitting it interrupts it |
| Frost Raider | 110 | 9 | 0.85 s | 2 | The snowfields': axe-men in war parties. Hitting it interrupts it |
| Shadowmaw Worg | 200 | 13 | 0.75 s | 4 | The haunted woods' worgs, in packs of two to four: a wolf grown huge, a great black mane, long legs, jaws agape, pale glowing eyes; quick, a lunging bite. Hitting it interrupts it |
| Runescar Plaguehound | 170 | 12 | 0.7 s | 4 | The Plaguelands' plague dogs (its darkhounds), in packs of two to four: a lean, deep-chested slate-grey hound on long legs, a long snout bared in a grin of teeth, tall swept-back ears, a ragged bone-white mane, glowing green rune circles on its shoulders and haunches, its paws wrapped in green plague fire; a snapping bite. Hitting it interrupts it |
| Spellmaw Felhound | 210 | 14 | 0.75 s | 5 | The Jadeblight Weald's demon hounds, in pairs, threes further in: a low orange-red scaly hound netted with dark cracks, an eyeless jaw full of teeth, two bone horns sweeping forward, a black-and-bone banded back with a fringe of quills and two tentacles arching over its head, each ending in a red star; quick, a savage bite. Hitting it interrupts it |
| Gutstitch Butcher | 420 | 26 | 1.3 s | 6 | The abomination: a 3 m hulk of stitched dead flesh, its belly split open (ribs across the gash, guts spilling, an iron band riveted over it), a cleaver, a meat hook and a third arm with another cleaver; slow, with a heavy chop (2.1 m). The Plaguelands' brute, leading zombies. Staggers only a little when hit |
| Gutstitch Spewer | 340 | 20 | 1.2 s | 6 | The Butcher's bile-bloated kin: sallow green hides, the gash and the boils on its back full of glowing bile; keeps about 9 m back and spits bile. Among the later abomination camps |
| Mossrot Shambler | 170 | 13 | 0.85 s | 4 | A risen troll of the Mossrot tribe (the Plaguelands' Zul'Mashar trolls): hunched, bleached parchment skin bound in grave wraps, a dead-white mohawk and muttonchops, moss-green feet, a mossy hide over one shoulder, eyes a dim green glow; rakes with both claws (1.6 m). Hitting it interrupts it |
| Mossrot Cannibal | 120 | 16 | 1.05 s | 3 | One of the Mossrot living: the troll witch doctor in yellow-green with a crimson crest; casts bolts of green hex from about 9 m behind the shamblers. Hitting it interrupts it |
| Grimhowl Ripper | 190 | 14 | 0.8 s | 4 | The haunted woods' worgen: hunched blue-slate wolf-men with a pale crest, huge clawed hands and a gold loincloth, in bands of two to five; a two-claw rake. Hitting it interrupts it |
| Grimhowl Nightcaller | 140 | 15 | 1 s | 4 | The Grimhowl's shadow-weavers: pale silver-furred, a tattered violet mantle, orbs of shadow in both hands; keeps about 9 m back and hurls bolts of shadow. Hitting it interrupts it |
| Gloamfeather Owl | 150 | 13 | 0.8 s | 3 | Moonwood's owls, in parliaments: always on the wing, hovering upright on long snowy wings barred grey-green, a big round head with a pale face, two glowing yellow eyes, white brows sweeping up into ear tufts and a big amber hooked beak, pale streamers under the tail; it rears back, then swoops and rakes with its talons (1.7 m). Hitting it interrupts it |
| Glimmerwing Darter | 110 | 11 | 0.75 s | 3 | Moonwood's faerie dragons, in flights, leaving you be until one of the flight is hit: always on the wing, a little turquoise lizard with spotted back, yellow belly and a round frog-like head with big glossy eyes, orange cheek frills and crest, a curled spiral tail, on huge butterfly wings (orange-red to rose, a navy border with yellow spots and a crescent moon); rears back and darts in to bite. Hitting it interrupts it |
| Bound Voidwalker | 260 | 13 | 1.05 s | 5 | Classic's voidwalker, called up by the Jadeblight Weald's satyr hellcallers (one beside each hellcaller, two and two further in; the Fel Circle's guards): a hulking demon of deep-blue shadow with no legs, its waist running down into a tail of smoke that floats it over the ground, a great humped back with the shoulders rising round a small low head (two pale eyes under a heavy brow), long thick arms with three-taloned hands, chunky bronze bracers set with green stones; slow and hard to shift, it clubs down with both fists (2.5 m). It finishes its swing when hit (poise) |
| Starfallen Apparition | 150 | 13 | 0.75 s | 4 | Moonwood's Highborne ghosts, made of light rather than flesh (Steve: "more like energy"): a tall peaked cowl with no face, only two glowing eyes, a body of cyan light streaked in spirals and wound round with ribbons of light (Steve: "more swirly, but not like an elemental") drawn in at the waist and running down into a tail bound by three glowing bands that sweeps back low over the ground and curls up to a point like a wisp of smoke (it floats; no legs), long thin arms of light trailing streamers and ending in long talons; drawn self-lit and see-through; two to five together; a two-talon rake. Hitting it interrupts it |
| Gravespinner Fiend | 300 | 18 | 0.95 s | 6 | The Plaguelands' crypt fiends (the Scourge's raised nerubians, of the Plaguelands, Stratholme, Razorfen Downs and Naxxramas), alone, in pairs and threes: a gaunt hunched torso standing up out of a spider's body, six banded legs with round bone knee caps and hooked feet, a great dark shaggy abdomen behind, a grey hooded head of its own on a neck (a flat face, a cluster of six dark spider's eyes glowing green, a gem on the brow, two long furred mandibles hanging over the chest, a dark mane down its back); purple wrappings, an olive ribbed belly, a gold sash; big and slow to turn, a lunging rake of both talons |
| Blightwing Gargoyle | 210 | 14 | 0.85 s | 4 | The Plaguelands' gargoyles (the Scourge's, of the Plaguelands, Stratholme and Naxxramas), in roosts of two to four: gaunt, hunched, long-armed fiends of cracked blue-grey stone, great dusky bat's wings held high, a bat's pug-nosed face with an underbite of fangs, big pointed ears, plague-green eyes, a shaggy white mane, a whip of a tail with a spade; quick on the ground, a two-claw rake |
| Mournveil Banshee | 150 | 13 | 0.75 s | 4 | The Plaguelands' banshees: the pale blue-white ghost of an elven woman, a great upswept mane of icy hair, long ears, a white gown flaring to the ground in tatters and fading to a cold glow (she floats; no legs), long bell sleeves, clawed hands; in choirs of two to four; a two-claw rake. Hitting it interrupts it |
| Duskplume Hippogryph | 230 | 15 | 0.9 s | 5 | Moonwood's hippogryphs, in flocks of two to four: a great raptor's head with a hooked beak, a swept crest and antlers, sapphire plumage on the neck and breast, green wings held high, taloned forelegs and a stag's tan hindquarters; a stabbing peck (2.1 m). Hitting it interrupts it |
| Sniggerjaw Hyena | 130 | 9 | 0.65 s | 3 | The Barrens' pack hunters, in packs of three to five: lanky and sloping, tawny with dark spots, a stiff dark crest down the neck, a black muzzle snarling with white teeth, dark stockings; weak alone, quick, a snapping bite. Hitting it interrupts it |
| Sunhide Lion | 210 | 14 | 0.8 s | 4 | The Barrens' maned lions, leading the later prides: a golden cat with a great shaggy dark-brown mane of pointed locks running down the spine, a tufted tail, long sabre fangs and hooked claws; a pouncing bite. Hitting it interrupts it |
| Sunhide Huntress | 160 | 11 | 0.7 s | 3 | The Barrens' lionesses, in prides of two to four: lean, tawny gold with a browner back and cream belly, sabre-fanged; quick, a pouncing bite. Hitting it interrupts it |
| Thornstripe Tiger | 190 | 13 | 0.75 s | 4 | The jungle's tigers, in pairs and threes: a lean orange cat striped black, white-bellied, prowling low with long sabre fangs and hooked claws; a pouncing bite. Hitting it interrupts it |
| Icepelt Sabercat | 190 | 13 | 0.75 s | 4 | Dun Khaldar's big cats, as Winterspring's frostsabers (2026-12-17): the tiger's body in a pale blue-white coat with slate stripes (`bigcat-frost`). |
| Wildcrest Gryphon | 280 | 17 | 0.95 s | 5 | The Verdant Fells' gryphons, round the crags (by the Aerie and the standing stones): eagle before, lion behind, a white shaggy head and great golden beak, brown wings held high in a V; it rears up, wings thrown high, and lunges with beak and talons (a 2 m reach). Can't be interrupted |
| Duskclaw Panther | 150 | 10 | 0.7 s | 3 | The jungle's panthers, in pairs and threes (more further in): a sabre-fanged black cat with a blue sheen, prowling low, quick to close; a pouncing bite and swipe. Hitting it interrupts it |
| Mosscrest Gorilla | 240 | 15 | 0.85 s | 4 | The jungle's gorillas, in troops of two or three: a blue-black ape with a colossal hump of shoulders, the small head sunk low before it under a tall crest of fur, a bare grey face of heavy brow, broad flat nose and an underbite of two great tusks; huge long arms shaggy at the forearms, pale knuckled hands; a big swinging punch. Hitting it interrupts it |
| Mosscrest Silverback | 400 | 24 | 1.2 s | 6 | The gorillas' elders, leading the later troops: bigger, charcoal with a silver saddle over the hump and back, a white crest, beard and sideburns; brings both fists down in a slow crushing smash and finishes it whatever you do (poise) |
| Highland Grizzly | 260 | 16 | 0.85 s | 5 | The snowfields' bears, in pairs and threes: a great brown grizzly, hump-shouldered, snarling, quick for its bulk; a lunging bite. Hitting it interrupts it |
| Blightfur Grizzly | 280 | 16 | 0.85 s | 5 | The Plaguelands' diseased bears, in pairs and threes: the grizzly in a sickly mauve-grey coat, crusted with blistered sores and raked down the flanks to the ribs, a little tougher; a lunging bite. Hitting it interrupts it |
| Rimehorn Yeti | 380 | 22 | 1.25 s | 5 | The snowfields' heavy, in twos and threes: a hulking white-furred ape with a bare blue face, chest and hands, a white beard, long ridged horns swept out sideways; a slow two-fisted smash. Can't be interrupted |
| Orc Grunt | 170 | 13 | 0.95 s | 3 | The forest's: hulking green orcs in Horde-red harness, a war axe and a round shield, in warbands with the wolves they keep (the farmstead's squatters later on); an overhead chop (1.6 m). Hitting it interrupts it |
| Orc Doomcaller | 125 | 15 | 1.05 s | 3 | The orcs' warlocks, one in each warband: a maroon robe, a horned-skull staff with a violet orb; keep about 9 m back and hurl shadow bolts. Hitting it interrupts it |
| Leper Gnome Scrapper | 80 | 8 | 0.75 s | 2 | The snowfields': small, sickly green gnomes in goggles, in gangs; quick and frail, an oversized spanner brought down overhead (1.3 m). Hitting it interrupts it |
| Leper Gnome Sparkwright | 85 | 12 | 1 s | 3 | The leper gnomes' engineers, in the later gangs: red-bearded, in leather aprons, keep about 9 m back and throw crackling sparks from a coil-wound rod. Hitting it interrupts it |
| Leper Gnome Radguard | 170 | 11 | 0.95 s | 3 | The leper gnomes' armoured ones, from the second gang on: sealed in padded red rad suits under a round diving-bell helmet with a glowing green window; tougher and slower, a short sword's diagonal slash (1.4 m). Hitting it interrupts it |
| Gnoll Scavenger | 110 | 10 | 0.85 s | 2 | The forest's: hunched hyena-men with a crude cleaver, in packs of their own; an overhead chop (1.5 m). Hitting it interrupts it |
| Gnoll Spirithowler | 95 | 13 | 1 s | 3 | The gnolls' shamans, in the later packs: hooded and feathered, keep about 9 m back and call down bolts of lightning. Hitting it interrupts it |
| Gnoll Mauler | 280 | 19 | 1.15 s | 5 | The gnolls' brutes, leading the later packs: bigger, in spiked iron, a two-handed maul brought down hard (2 m). Can't be interrupted |
| Nightwood Sentinel | 150 | 12 | 0.85 s | 4 | Moonwood's night elves, in patrols and war bands: quick, silver-plated, a crescent glaive swept down across (1.8 m). Hitting it interrupts it |
| Nightwood Druid | 110 | 14 | 1 s | 4 | The night elves' casters, in brown hooded robes with long green hair and a leafy staff, with the sentinels: keep about 9 m back and call down bolts of lightning. Hitting it interrupts it |
| Moonkin Thrasher | 240 | 15 | 0.95 s | 5 | Moonwood's moonkin, in roosts: great pear-shaped owlbeasts on short legs, brown with a cream belly of scaled feathers, an owl's face, a hooked yellow beak and tall antlers; wings hung with long white-tipped feathers, raking with the talons of both hands (2.9 m to the antler tips). Hitting it interrupts it |
| Highland Owlbeast | 360 | 20 | 1.05 s | 7 | The Verdant Fells' owlbeasts: the moonkin's body drawn bigger (3.4 m to the antler tips) in the Hinterlands' red and black, as Classic's Primitive and Vicious Owlbeasts: a blue-black mantle, face and antlers, flame-red arms and legs, a gold-to-orange belly, bone-white charms. A heavier, slower two-talon rake; hits barely shift it. Hitting it interrupts it |
| Moonkin Starcaller | 150 | 15 | 1.05 s | 4 | The moonkin's oracles, blue and pale cyan with teal antlers and glowing charms, a moon orb in each hand, in the later roosts: keep about 9 m away and call down moonfire. Hitting it interrupts it |
| Shadehorn Ravager | 150 | 12 | 0.8 s | 4 | The Jadeblight Weald's Shadehorn satyrs, in covens: crimson goat-legged demons with tall ridged horns, long ears, a goatee and big clawed hands, raking with both claws (2.3 m to the horn tips). Hitting it interrupts it |
| Cackling Imp | 80 | 11 | 0.85 s | 3 | Small pale-grey demons with long ridged horns swept back, broad ears and a grin of little teeth, their legs wreathed in yellow fire and a flame in one hand; in the Jadeblight Weald's later covens, by the satyrs' fel circle (a hellcaller with them, or a pack on their own): keep about 9 m away and throw firebolts. Hitting it interrupts it |
| Shadehorn Hellcaller | 115 | 14 | 1 s | 4 | The satyrs' casters, violet-skinned with hellfire in one hand, in the later covens: keep about 9 m away and hurl fireballs. Hitting it interrupts it |
| Grovewild Spearmaiden | 120 | 13 | 0.9 s | 4 | Moonwood's dryads, in glades: lilac-skinned maidens to the waist on a spotted fawn's body, mossy curls, long ears, leaf bra and pauldrons, woven shin wraps over cloven hooves. Keeps about 9 m away and throws spears. Hitting it interrupts it |
| Grovewild Thornguard | 150 | 13 | 0.8 s | 4 | The dryads' fighters, moss-green as Maraudon's, among the later glades: closes in and stabs with her long spear. Hitting it interrupts it |
| Duskmantle Dreadlord | 640 | 26 | 1 s | 9 | A dreadlord, one of the Legion's nathrezim lords, in the Jadeblight Weald, each with felguards at his command: tall and lean, great violet bat's wings held high, long horns swept back from a gaunt pale lilac face with glowing green eyes and fangs, long pointed ears; dark teal plate (huge spiked pauldrons with green gems, a high collar, bracers), a violet tabard with a skull, goat legs on cloven hooves. Rakes with long claws, both hands (2.3 m). Shrugs off most knockback; hitting him doesn't interrupt him |
| Felsworn Legionnaire | 420 | 24 | 1.2 s | 6 | A felguard, the Burning Legion's foot soldier, Felwood's to come and by the Jadeblight Weald's fel circle for now: a tall, athletic blue demon (a tall waist plate up to his pecs) with glowing green eyes, a crest of red horns and two great spines rising behind his head, in blood-red plate trimmed in jagged gold (a huge spiked pauldron, spiked knees, flared greaves); a great glaive brought down two-handed (2.4 m, a wide arc). Shrugs off most knockback; hitting him doesn't interrupt him |
| Shadowlash Temptress | 130 | 12 | 0.8 s | 4 | A succubus of the Burning Legion, in the Jadeblight Weald: lavender skin, great curved horns, bat wings, a black leather top and high-cut bottom (bare midriff, shoulders and thighs), spiked greaves on cloven hooves and a spined tail; a long whip cracked down across from her shoulder (2.6 m, a narrow arc). Hitting it interrupts it |
| Ebonpact Warlock | 115 | 15 | 1.05 s | 4 | The Ebonpact's warlocks (our Shadow Council), in the Jadeblight Weald, often by the Fel Circle: men in long violet-black robes with a ragged hem and green runes, a high fan of black spikes behind the neck, horned iron pauldrons, green-glowing eyes and a staff of two horns round a fel-green orb: keep about 9 m away and hurl shadow bolts. Hitting it interrupts it |
| Ebonpact Enforcer | 150 | 12 | 0.85 s | 5 | The Ebonpact's heavies: charcoal leathers, a violet cloth mask, spiked iron pauldrons, a violet tabard with the cult's green eye, swinging a flanged, spiked mace. Hitting it interrupts it |
| Shadehorn Nightstalker | 125 | 11 | 0.75 s | 4 | The satyrs' rogues, slate-blue with ochre fur and a curved dagger in each hand, in the later covens: quick, stabbing with both blades. Hitting it interrupts it |
| Furbolg Ravager | 230 | 15 | 1 s | 4 | Moonwood's furbolgs, in dens: hunched brown bear-folk with teal-and-orange feathers behind the ears, a claw necklace and a spiked wooden club, brought down overhead (1.9 m). Hitting it interrupts it |
| Rotpelt Furbolg | 230 | 15 | 1 s | 4 | The Jadeblight Weald's corrupted furbolgs, as Felwood's Deadwood tribe (2026-12-17): the Ravager in dark grey-brown fur with fel-green trim (`furbolg-deadwood`). |
| Furbolg Totemcaller | 140 | 14 | 1.05 s | 4 | The furbolgs' shamans, a crest of feathers and a totem staff with a green crystal, in the later dens: keep about 9 m away and hurl lightning. Hitting it interrupts it |
| Duskhorn Stag | 190 | 15 | 1.05 s | 4 | Moonwood's deer, in herds of their own: a slim russet stag with a dark shaggy mane hanging from the throat, a long face with big dark eyes and a great bushy crown of leaf-bladed antlers; fast, a hard antler charge. Leaves you be till one of its herd is hit. Can't be interrupted |
| Fox | 50 | 4 | 0.6 s | 1 | Moonwood's: quick and weak, in skulks of their own. Hitting it interrupts it |
| Dune Raptor | 90 | 7 | 0.65 s | 2 | The red canyons': very fast biters, in packs. Hitting it interrupts it |
| Bog Ooze | 120 | 9 | 0.85 s | 3 | The swamp's oozes, in twos and threes: a slumped, glossy green mound leaning forward like a slug over a wide lobed puddle, a fanged skull half-sunk in its crown, bone spines down its back, a sword hilt and arrows stuck in it from those it ate; rears back and slams down (a 1.6 m reach). Slow. Hitting it interrupts it |
| Emerald Ooze | 120 | 9 | 0.85 s | 3 | The Verdant Fells' oozes, as the Hinterlands' jade oozes (2026-12-17): the Bog Ooze in bright jade (`ooze-jade`). |
| Tar Ooze | 170 | 12 | 0.9 s | 4 | The Bog Ooze in black, banded silver, a little bigger and tougher: among the swamp's oozes from the second tier on. Hitting it interrupts it |
| Spiked Ooze | 110 | 9 | 0.8 s | 2 | The cave's: spiny blobs, in clusters. Hitting it interrupts it |
| Mushnub | 55 | 5 | 0.65 s | 1 | The cave's: little fungi, in clumps. Hitting it interrupts it |
| Grown Mushnub | 340 | 20 | 1.2 s | 5 | The cave's heavy fungus, with mushnubs round it. Can't be interrupted |
| Murloc Shorerunner | 95 | 8 | 0.8 s | 2 | The swamp's: hunched frog-fish folk with a crest of fins and a mouthful of needle teeth, in shoals of three to six; a quick jab of a fishing spear (1.5 m). Hitting it interrupts it |
| Murloc Tideseer | 95 | 12 | 1 s | 3 | The murlocs' casters, in the later shoals: blue, with a clam-topped staff and a glowing pearl; keep about 9 m away and fling bolts of seawater. Hitting it interrupts it |
| Mirefin | 120 | 9 | 0.85 s | 2 | The swamp's: fishmen in shoals, a club. Hitting it interrupts it |
| Ghost | 100 | 9 | 0.9 s | 2 | The haunted woods': drifting spirits, a cold touch. Hitting it interrupts it |
| Wraith | 220 | 16 | 1.1 s | 4 | The haunted woods': a flying skull wreathed in spirit, a hard butt. Can't be interrupted |
| Dragon Whelp | 85 | 11 | 0.95 s | 3 | The dragon peaks': small dragons that keep about 8 m away and spit fire |
| Blackscale Whelp | 85 | 11 | 0.95 s | 3 | The Ashen Steppes' whelps since 2026-12-17 (Steve: black there, as Blackrock's brood; the red ones went to the Weeping Fen, as Grim Batol's): the whelp in black scales (`whelp-black`). |
| Harpy Raider | 120 | 10 | 0.85 s | 2 | The red canyons': winged women in flocks, a wide two-winged swipe. Hitting it interrupts it |
| Harpy Stormcaller | 105 | 14 | 1 s | 3 | The harpies' casters: keeps about 9 m back among the flock and throws bolts of lightning |
| Drake | 400 | 23 | 1.25 s | 5 | The dragon peaks' heavy: a hard, wide bite. Can't be interrupted |
| Blackscale Drake | 400 | 23 | 1.25 s | 5 | The Ashen Steppes' drakes, black as Blackrock's brood (2026-12-17; `drake-black`). |
| Drakonid Broodguard | 300 | 19 | 1.15 s | 5 | The dragon peaks': hulking dragonkin in pairs and threes further in, a wide glaive cut. Can't be interrupted |
| Blackscale Broodguard | 300 | 19 | 1.15 s | 5 | The Ashen Steppes' drakonids, black as Blackrock's (2026-12-17; `drakonid-black`). |
| Drakonid Flamecaller | 170 | 18 | 1.1 s | 4 | The broodguards' casters: hooded, a staff with a burning orb; keep back and cast fireballs from range |
| Blackscale Flamecaller | 170 | 18 | 1.1 s | 4 | The Ashen Steppes' drakonid casters, black as Blackrock's (2026-12-17; `drakonidcaster-black`). |
| Embervein Ironguard | 280 | 17 | 1.1 s | 5 | The dragon peaks' dwarves: short and broad in blackened plate, a shield and a heavy hammer; barely knocked back. Hitting it interrupts it |
| Embervein Firebinder | 150 | 16 | 1.05 s | 4 | The ironguards' fire priests: a crimson robe, a caged-ember staff; keep back and cast fireballs from range |
| Ember Elemental | 190 | 12 | 0.9 s | 2 | The dragon peaks': a brute of living flame (a broad burning chest, black-bronze bracers, a tail of fire), in twos and threes; a hard punch. Hitting it interrupts it |
| Magma Behemoth | 460 | 26 | 1.4 s | 5 | The dragon peaks': floating slabs of basalt veined with lava, further in; a slow two-fisted slam, very hard to move. Can't be interrupted |
| Shardfall Infernal | 420 | 24 | 1.3 s | 6 | The Jadeblight Weald's, often by the Infernal Crater: a demon of separate grey boulders held together by fel fire, each stone glowing green where it faces the joint, a small skull sunk between huge shoulder stones under a crown of green flame, a Y of fel light down its chest; one alone at first, then beside the satyrs' hellcallers, two together further in. A slow two-fisted smash; can't be interrupted |
| Hedge Witch | 115 | 14 | 1 s | 3 | The haunted woods': keeps about 9 m away and hurls fire |
| Deathless Warden | 160 | 13 | 0.95 s | 3 | The haunted woods': the free risen dead, gaunt and rotting, in a blackened iron helm and heavy spiked pauldrons over a ragged lavender shawl and grey scale mail, bones breaking through at elbow and knee; a cleaver of an axe (1.6 m), in bands of three or more. Hitting it interrupts it |
| Blightsworn Necromancer | 120 | 15 | 1.05 s | 4 | A living cultist of the plague (after Classic's Cult of the Damned), among the Plaguelands' skeletons and zombies: a black robe to the ground, a tall pointed hat, spiked pauldrons, a staff with a glowing green crystal. He stands among the dead he raised (they lie in the ground, he doesn't), keeps about 9 m back and throws shadow bolts. Hitting it interrupts it |
| Deathless Plaguebrewer | 115 | 15 | 1 s | 3 | The deathless's casters, in the later bands: a long dark-green hooded robe, glowing vials at the belt; keep about 9 m away and throw flasks of green plague. Hitting it interrupts it |
| Deathless Deathstalker | 125 | 11 | 0.75 s | 3 | The deathless's rogues, from the first bands on: a peaked dark-plum hood, studded leathers, a dagger in each hand; quick, a quick stab. Hitting it interrupts it |
| Wild Bull | 380 | 22 | 1.2 s | 5 | the Goldmeadows' heavy: fast, a heavy charge. Can't be interrupted |
| Centaur Warhoof | 240 | 16 | 1 s | 5 | The Barrens': a man's torso on a horse's body, in war bands; rears up as the axe goes back and stamps down as it lands (2.1 m, a wide arc). Quick. Can't be interrupted |
| Centaur Windseer | 150 | 15 | 1 s | 4 | The centaurs' casters, in the later war bands: pale, blonde, a tall blue plume and a golden staff with a storm orb; keep about 9 m away and hurl bolts of lightning. Hitting it interrupts it |
| Centaur Ironhoof | 340 | 24 | 1.2 s | 7 | The centaurs' brutes, in the later war bands: a red leather cap with a spike, red plate on the torso, the horse's chest and every leg, and a great two-handed warhammer; rears as it goes up and slams it down (2.3 m, a wide arc). Slow. Can't be interrupted |
| Haybound Thresher | 220 | 15 | 0.95 s | 4 | the Goldmeadows' rogue harvest golems, in twos and threes: a stout iron farm machine dressed as a scarecrow (patched olive burlap shirt, green trousers, a stiff mustard yoke, a floppy hat, glowing red eyes) with three long scythe claws on each hand; a slow, wide two-claw slash |
| Haybound Scarewatch | 320 | 20 | 1.05 s | 6 | The bigger, tougher harvest golem, among the later threshers: the same machine in a brick-red shirt and plum trousers; a heavier slash, and it doesn't flinch |
| Ridgeback Boar | 125 | 10 | 0.85 s | 2 | the Goldmeadows': low, heavy-fronted boars with a tall black crest and a great pair of tusks, in sounders of three to five; a dip of the head and a hooking toss of the tusks. Hitting it interrupts it |
| Charnel Grub | 150 | 11 | 0.95 s | 3 | The Plaguelands' carrion grubs, in broods of three and four: a fat golden maggot about 1.4 m long and knee-high, eleven ridged segments, a blunt eyeless head with a round pink sucker of a mouth ringed with teeth and two hooked mandibles; slow, rears up and lunges with a bite. The Plaguelands' grubs, here till that zone ships. Hitting it interrupts it |
| Charnel Devourer | 260 | 17 | 1 s | 5 | The bigger, tougher grub among the later broods: the same maggot half as big again, in amber and blood-brown. Hitting it interrupts it |
| Blightback Swine | 140 | 10 | 0.85 s | 2 | The Plaguelands' plagued boars, in sounders of three to five: the boar corpse-grey, dark hollows round its eyes, its ribs bare through rotted hide, a few sores; a dip of the head and a hooking toss of the tusks. Hitting it interrupts it |
| Tallgrass Strider | 115 | 9 | 0.85 s | 2 | The Barrens' plainstriders: big flightless birds, an egg of a body on long banded legs, a long red-and-blue neck, a tall blue casque and a hooked beak, in flocks of two to five; leave you be till one of their flock is hit, then rear the neck back and stab down with the beak (1.6 m). Hitting it interrupts it |
| Armabee | 90 | 7 | 0.7 s | 2 | The jungle's: armoured bees, quick, in swarms. Hitting it interrupts it |
| Vinefang Headhunter | 140 | 12 | 0.9 s | 3 | The jungle's trolls: lanky, hunched and tusked, sky-blue with a red crest, in war bands of three to six; a long spear that reaches 2.2 m. Hitting it interrupts it |
| Vinefang Axe Thrower | 110 | 12 | 0.9 s | 3 | In the Vinefang war bands: keeps about 8 m away and hurls spinning axes. Hitting it interrupts it |
| Vinefang Witch Doctor | 110 | 15 | 1.05 s | 3 | In the later Vinefang war bands: a carved mask and a grass skirt; keeps about 9 m away and casts bolts of green hex from a staff with a shrunken head. Hitting it interrupts it |
| Mossjaw Headhunter | 150 | 13 | 0.9 s | 3 | The Verdant Fells' forest trolls (green, an orange crest): the Vinefang headhunter, a little tougher. Hitting it interrupts it |
| Mossjaw Axe Thrower | 120 | 13 | 0.9 s | 3 | With the Mossjaw headhunters: hurls spinning axes from about 8 m. Hitting it interrupts it |
| Mossjaw Witch Doctor | 120 | 15 | 1.05 s | 3 | The Verdant Fells', from the second tier on: the Vinefang witch doctor in the forest tribe's colours, casting hexes from about 9 m. Hitting it interrupts it |
| Dustmane Headhunter | 150 | 13 | 0.85 s | 3 | The desert's trolls (sand-pale, a blue-black crest), from the second tier on: quicker spears. Hitting it interrupts it |
| Dustmane Hexer | 120 | 16 | 1.05 s | 3 | With the Dustmane headhunters: casts bolts of green hex from about 9 m. Hitting it interrupts it |
| Icetusk Headhunter | 150 | 13 | 0.85 s | 3 | Dun Khaldar's ice trolls (Frostmane), in their own area and at Icetusk Hollow: the troll in deep cobalt with a navy crest, plum cloth and frost-white trim, spears. Hitting it interrupts it |
| Icetusk Seer | 120 | 15 | 1.05 s | 3 | With the Icetusk headhunters: the witch doctor in the ice tribe's colours, throwing bolts of frost from about 9 m. Hitting it interrupts it |
| Jungle Tribesman | 130 | 10 | 0.85 s | 2 | The jungle's: spearmen in war parties. Hitting it interrupts it |
| Monkroose | 370 | 22 | 1.25 s | 5 | The jungle's heavy: a big, wide swipe. Can't be interrupted |
| Shrikebill | 60 | 5 | 0.6 s | 1 | The jungle's: quick, fragile pecking birds, in flocks. Hitting it interrupts it |
| Velociraptor | 95 | 7 | 0.65 s | 2 | The jungle's: quick hunters in packs, a snapping lunge. Hitting it interrupts it |
| Tyrant Devilsaur | 540 | 28 | 1.3 s | 8 | The jungle's: a hunter, alone or leading raptors; a slow, huge bite. Can't be interrupted |
| Parasaurolophus | 110 | 8 | 0.85 s | 2 | The jungle's: crested plant-eaters in herds; leaves you be until its herd is hit. Hitting it interrupts it |
| Triceratops | 340 | 20 | 1.15 s | 5 | The jungle's: a hard horn butt; leaves you be until its herd is hit. Can't be interrupted |
| Stegosaurus | 330 | 18 | 1.2 s | 5 | The jungle's: a wide sweep of its spiked tail; leaves you be until its herd is hit. Can't be interrupted |
| Apatosaurus | 680 | 30 | 1.5 s | 10 | The jungle's: enormous and slow, a crushing stamp; leaves you be until its herd is hit. Can't be interrupted |
| Corsair | 115 | 9 | 0.85 s | 2 | The pirate cove's: axe-women in crews. Hitting it interrupts it |
| Finback | 90 | 7 | 0.75 s | 2 | The pirate cove's: shark-folk deckhands, quick, in gangs, a cutlass. Hitting it interrupts it |
| Reef Brute | 390 | 22 | 1.25 s | 5 | The pirate cove's heavy: a hulking shark-man with a cleaver, leading the later crews. Can't be interrupted |
| Drowned Sailor | 120 | 9 | 0.9 s | 2 | The pirate cove's: skeletons with daggers. Hitting it interrupts it |
| Headless Gunner | 110 | 14 | 1 s | 3 | The pirate cove's: a headless skeleton that keeps about 9 m away and lobs lit bombs |
| Blackmane Hornbreaker | 300 | 20 | 1.15 s | 4 | The red canyons': hulking, hunched bull-folk (Classic's Grimtotem) with charcoal fur, a bone-white painted face, great horns and a painted totem maul, in twos to fives; a huge overhead two-handed slam (2.1 m). Can't be interrupted |
| Blackmane Spiritcaller | 170 | 16 | 1.05 s | 4 | The red canyons' tauren shamans, in green robes with a horned-skull staff, in the later Blackmane bands: keep about 9 m away and hurl lightning. Hitting it interrupts it |
| Quillback Tusker | 120 | 11 | 0.9 s | 3 | The red canyons': hunched boar-folk brutes with a crest of quills, tusks and a thorn club, in war bands of three to six; an overhead club chop (1.5 m). Hitting it interrupts it |
| Quillback Earthcaller | 110 | 14 | 1 s | 3 | The red canyons' quillback casters, in red robes, in the later war bands: keep about 9 m away and hurl glowing rocks. Hitting it interrupts it |
| Gravelback Skullbasher | 130 | 12 | 0.95 s | 3 | The cave's troggs: hunched, scrawny, long-armed brutes in tan hide crusted with stone shards (a crest down the skull, growths on shoulders, elbows and calves), a hooked nose and an underbite of jagged teeth, a stone-studded club; in bands of three to six; an overhead club chop (1.6 m) |
| Gravelback Geomancer | 105 | 13 | 1 s | 3 | The troggs' earth-casters, slate-blue with white stone, a hide mantle and a rough stone in the fist, in the later trogg bands: keep about 9 m away and hurl rocks. Hitting it interrupts it |
| Kobold Digger | 85 | 8 | 0.85 s | 2 | The cave's: small, hunched, pink-skinned rat-folk with a candle on a tin cap and a pickaxe, quick, in gangs of three to six; an overhead pick chop (1.35 m). Hitting it interrupts it |
| Cragfist Elemental | 330 | 20 | 1.25 s | 5 | The cave's living stone: floating slabs of sandstone, a little head crowned with a flame, great stone forearms banded with glowing runes; in ones to threes further in, a slow overhead slam. Can't be interrupted |
| Kobold Rockcaller | 90 | 12 | 1 s | 3 | The cave's kobold casters, in the later kobold gangs: keep about 9 m away and hurl glowing rocks. Hitting it interrupts it |
| Brinecrest Elemental | 240 | 15 | 0.95 s | 4 | The pirate cove's water elementals, in the shallows: a heavy-shouldered body of sea water on a spout, crests breaking off it, gold bracers; in twos and threes, a hard punch. Can't be interrupted |
| Naga Tidecaller | 120 | 15 | 1.05 s | 3 | The pirate cove's: naga sirens with a staff and a fin hood among the tidewardens; keep about 9 m away and hurl bolts of seawater |
| Saltshell Crawler | 190 | 13 | 0.9 s | 3 | The pirate cove's crabs, in twos and threes on the sand: a small, chunky, glossy blue shell on short thick legs, eyestalks, a big crusher claw and a fat cutter that snap down together (a 1.6 m reach). Passive: they leave you be until you hit one (then its camp comes). Can't be interrupted |
| Naga Tidewarden | 150 | 12 | 0.95 s | 3 | The pirate cove's: serpent-folk on coiled tails, in twos to fours out in the shallows, a long trident thrust (1.9 m). Hitting it interrupts it |
| Sea Tentacle | 300 | 18 | 1.15 s | 4 | The pirate cove's: rooted in the shallows (never moves, can't be pushed or knocked back; you go to it), a long, sweeping slap (3.4 m). Sinks back under when it dies. Can't be interrupted |
| Captain Redbrine | 1300 | 27 | 1.1 s | 60 | The pirate cove's boss: quick on his feet, a wide cutlass sweep; two reef brutes rise with him. Can't be interrupted |
| The Night Warden | 1250 | 27 | 1.05 s | 60 | Moonwood's boss: the sentinels' captain, a sentinel drawn 3.8 m tall, a long sweeping glaive slash (3.2 m); two sentinels rise with her. Can't be interrupted |
| The Tyrant King | 1450 | 34 | 1.45 s | 60 | Emberfern Crater's boss: the oldest devilsaur in the crater, a Tyrant Devilsaur drawn 6.2 m tall, a slow sweeping bite (4 m); two velociraptors rise with him. Can't be interrupted |
| The Mossjaw Warlord | 1300 | 30 | 1.15 s | 60 | The Verdant Fells' boss: the forest trolls' warlord, a headhunter drawn 3.8 m tall, a long, heavy spear thrust (3.4 m) in a narrow arc: step aside and it misses; two headhunters rise with him. Can't be interrupted |
| The Jadefire Lord | 1300 | 28 | 1 s | 62 | The Jadeblight Weald's boss: the satyrs' lord, a Shadehorn Ravager drawn 3.8 m tall, both claws raked through a wide arc (3 m); two satyrs rise with him. Can't be interrupted |
| The Storm Matriarch | 1150 | 24 | 1 s | 60 | The red canyons' boss: the harpies' queen, keeping her distance and hurling lightning; two harpy raiders rise with her. Can't be interrupted |
| The Ember Wyrm | 1550 | 36 | 1.6 s | 60 | The dragon peaks' boss: the hardest hitter, a huge, wide bite. Can't be interrupted |
| The Hollow Hag | 1050 | 20 | 0.9 s | 60 | The haunted woods' boss: keeps about 8 m away and throws fire quickly. Can't be interrupted |
| Old Thunderhoof | 1350 | 30 | 1.2 s | 60 | The Barrens' boss: a great bull that charges in from far off, often. Can't be interrupted |
| The Witch Doctor | 1250 | 26 | 1.1 s | 60 | The jungle's boss: quick for his size, a wide sweep. Can't be interrupted |
| Chieftain | 1300 | 30 | 1.4 s | 60 | The forest's boss: waits in the ruins for his quest. Can't be interrupted |
| The Hollow King | 1400 | 32 | 1.6 s | 60 | The cave's boss: a huge, wide slam. Can't be interrupted |
| The Lich | 1000 | 26 | 1.2 s | 60 | The crypt's boss: keeps about 9 m away and hurls fireballs. Can't be interrupted |
| The Bog Tyrant | 1300 | 30 | 1.3 s | 60 | The swamp's boss: a long, narrow lunge. Can't be interrupted |
| The Sand Reaver | 1150 | 22 | 0.95 s | 60 | The desert's boss: quick, short wind-ups, often. Can't be interrupted |
| The Rime Fiend | 1500 | 34 | 1.5 s | 60 | The snowfields' boss: the toughest, a wide, crushing blow. Can't be interrupted |
| Chieftain's Guard | 480 | 18 | 1.2 s | 10 | Two rise with the Chieftain, either side of him (the other bosses bring two of their ground's toughest, with at least as much health). Can't be interrupted |
| Skeleton Archer | 102 | 8 | 0.9 s | 2 | Keeps about 8 m away and fires crossbow bolts |
| Skeleton Mage | 135 | 16 | 1.1 s | 3 | Keeps about 9 m away and throws slow, heavy fireballs |

- **Mob levels**, as in WoW. A camp's mobs are the zone's band's bottom (its level and the difficulty's) near the flight point up to 8 above
  for the furthest camps (heavies one more, within the band); a boss is 3 above his quest's level and his escort 2. Each level gives ×1.5 health, ×1.35 damage and ×1.6 XP every six levels. The level shows to the left of the
  health bar (always shown while it's up; a quest-yellow sword beside it marks the mobs the quest you're on asks for, or
  the boss while he's up), coloured by the gap to yours, and the gap changes the fight both ways by
  **12% a level** (your damage × 1.12^(you − it), its damage to you × 1.12^(it − you)):

  | Colour | Its level | Your damage | Its damage | XP |
  |---|---|---|---|---|
  | Grey | 10+ below | up to ×3 | down to ×0.25 | none (a grey quest gives a twentieth) |
  | Green | 3–9 below | ×1.4–2.8 | ×0.36–0.71 | much less (−12% a level, to a tenth) |
  | White | within 2 | ×0.8–1.25 | ×0.8–1.25 | about the same |
  | Red | 3–9 above | ×0.36–0.71 | ×1.4–2.8 | a little more (+5% a level, to ×1.3) |
  | Skull (no number) | 10+ above | ×0.25 | ×4 | — you won't live to see it |

  With your level's power keeping pace (×1.5 damage every six levels) and the mobs following your level, a fight takes
  about the same hits at every level. Camp mobs have three times the health they had; the Chieftain and his guards
  twice. Quests have the level of the middle of the band, and their XP falls away the same way.

- At most **three** enemies attack at once; the rest circle, waiting their turn.
- Every attack shows a red wedge on the ground where it will land.

