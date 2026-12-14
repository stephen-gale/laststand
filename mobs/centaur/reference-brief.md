# Centaur: reference brief

Rank 8 on Steve's list (`docs/mobs.csv`: Humanoid, "Hybrid: Barbarian torso + no KayKit horse body", Quaternius Horse
fallback, "needs quadruped lower body and new leg rig", difficulty High).

## Sources actually opened
- warcraft.wiki.gg/wiki/Centaur and warcraft.wiki.gg/wiki/Kolkar_clan (read through WebFetch: text and image file names).
- WebSearch results for Kolkar / Galak / Gelkis / Magram / Maraudine centaur pages (warcraft.wiki.gg NPC pages, wowclassicdb).
- Images, downloaded from the wiki's image host (static.wikia.nocookie.net/wowpedia/images/...) and sheeted side by side
  (not committed: Blizzard's): in-game Classic screenshots `Kolkar_Centaur.jpg`, `Kolkar_Marauder.jpg`,
  `Kolkar_Pack_Runner.jpg`, `Kolkar_Wrangler.jpg`, `Kolkar_Outrunner.jpg`, `Kolkar_Stormer.jpg`, `Kolkar_Stormseer.jpg`,
  `Kolkar_Windchaser.jpg`, `Galak_Scout.jpg`, `Galak_Windchaser.jpg`, `Gelkis_Earthcaller.jpg`, `Gelkis_Stamper.jpg`,
  `Magram_Outrunner.jpg`, `Magram_Wrangler.jpg`, `Verog_the_Dervish.jpg`, `Barak_Kodobane.jpg`; the model-viewer
  `Centaur.png`; official art `Barak_Kodobane_HS.jpg` (Hearthstone, the archer), `Centaur_in_art_for_Reforged.jpg`,
  `Centaur_cannibalism.jpg` (comic); scenery `KolkarBarrens.jpg`, `Kolkar_Village.jpg`.
- Not reachable: wowhead.com and wowpedia.fandom.com pages (network allowlist); no model viewer could be opened live.

## Where and what
- Vanilla: the Barrens (Kolkar), Desolace (Kolkar, Gelkis, Magram, Maraudon), Thousand Needles (Galak). Hostile
  humanoids in clans, camps of hide tents, spiked palisades and clan banners, with hyenas.
- Creature type: humanoid. In Questfall: the wild plains (the Barrens' savanna), in camps.

## Must survive at phone distance
1. The silhouette: a man's torso standing up out of the front of a horse's body, four legs, much taller than the hero.
2. The horse half: near-black brown hide with a purple sheen, a stout barrel and short, thick, sturdy legs.
3. Huge shaggy "feathering" round every fetlock: bell-bottom tufts of hair hiding the hooves (the most distinctive bit).
4. Bone-white zigzag war paint down each flank (a lightning / rib pattern).
5. Red leather armour: segmented greaves on all four upper legs, big red layered pauldrons, red bracers, a studded band
   where man meets horse.
6. A short upright tail dock ending in a dark tuft.
7. The man: tanned brown, broad and bare-chested, heavy brow and jutting jaw (an ugly, brutish face), bald with a
   black topknot; a headband of thorns/spikes; a crossed leather strap.
8. An oversized one-handed weapon: a big axe (also swords and spears in the shots).

## Silhouette notes
- Head small on a thick neck, set forward; heavy brow; topknot sweeping back.
- Shoulders wide with the pauldrons; arms long and strong.
- Horse barrel compact (not a long racehorse), rump rounded, belly fairly low; legs straight and pillar-like, knees
  thick, feathering flaring out to ground. Hind hocks angle back a little.
- Posture: upright torso, chest out; the horse stands square.

## Colours
- Main: very dark brown-black hide (purple sheen on top).
- Supporting: tanned brown skin; near-black hair.
- Accent: Kolkar red leather armour with iron studs; bone-white flank paint and spikes.
- Clan palettes seen: Kolkar (brown skin, dark horse, red armour), Galak (purple-pink skin, purple armour),
  Gelkis (green-blue skin, dark horse, blue/silver), Magram (green skin, chestnut-orange horse).

## Variants
- Colour variants (same model): Galak-like (violet skin and armour) and Magram-like (green skin, chestnut horse).
- Role variants (own models), each given its own `docs/mobs.csv` row:
  - Caster: the Stormer / Windchaser / Stormseer, female, blonde hair, bare midriff with a bone bra, a staff with a
    glowing orb (air magic); blue feather spikes on the hocks.
  - Archer: the Outrunner / Scout and Barak Kodobane's Hearthstone art: a bow, quiver, lighter armour.
  - Khan (elite / boss): bigger, tusks at the sides of the mouth, heavier armour (the wiki: "many khans have large tusks").

## Poses and animations
- Idle: standing square, breathing, tail flicking.
- Run: a trot / gallop on all fours, the man upright, weapon carried.
- Attack: rears up on the hind legs while winding the axe back, then slams down with the front hooves as the axe chops.
- Hit: a jolt back. Death: the legs fold, the horse body sinks and rolls, the man slumps.

## Familiarity outside WoW
Centaurs are a classic Greek-myth creature: anyone reads "half man, half horse" at once. The brutish face, red armour,
war paint and feathered hooves make it a savage nomad raider rather than a noble forest centaur.

## What was changed to stay original
Own name (the Scarhoof clan, not Kolkar), own mesh built from KayKit parts and new geometry, our own zigzag paint
design, KayKit's axe, no Blizzard texture or model used.

## Base choice (scores 1-5: body plan, proportions, rig, animations, parts, props, little new geometry)
| Base | Plan | Prop. | Rig | Anims | Parts | Props | New geo | Total |
|---|---|---|---|---|---|---|---|---|
| KayKit Barbarian torso + new horse body on new leg bones (chosen) | 4 | 4 | 5 | 4 | 5 | 4 | 2 | 28 |
| Quaternius Horse (animals/glTF/Horse.gltf) + KayKit torso | 4 | 3 | 1 | 2 | 2 | 3 | 4 | 19 |
| dragonkit.py custom quadruped rig + new torso | 3 | 3 | 2 | 2 | 2 | 1 | 1 | 14 |
KayKit has no horse body. The Quaternius horse would need two rigs merged (its clips can't play with the KayKit
upper body's clips in one action set, and the game plays one clip per model); its proportions are a slim chibi pony.
So the KayKit Barbarian rig is kept whole (every Adventurers clip for the man) and the horse half is new geometry on
new bones (`barrel`, four three-bone legs, a two-bone tail) whose motion is keyed procedurally (feet planted by a
two-bone IK solve) into the five clips the game plays.

## Variant census (35 named centaurs, images from the wiki's image host, sheeted in `census.png`, not committed)
Read by gear: bare or light armour and a one-hander = warrior; full plate and a helm = mauler; staff or orb (female,
blonde) = caster; bow = archer; named leaders = khan.
- Warriors: Kolkar Drudge, Invader, Scout, Destroyer, Pack Runner, Marauder, Wrangler; Galak Outrunner, Messenger;
  Maraudine Scout; Warug. **Built: the Centaur Warhoof.**
- Maulers (helmed, full red/purple plate, warhammers and great axes): Kolkar Mauler, Battle Lord, Warmonger,
  Bloodcharger, Ambusher; Gelkis Mauler, Outrunner, Stamper; Magram Mauler; Maraudine Marauder. Row: Centaur (mauler).
- Casters (female, blonde, bone bra, staff or orb, lightning): Kolkar Stormer, Stormseer, Windchaser, Waylayer;
  Galak Windchaser; Gelkis Windchaser, Earthcaller; Magram Windchaser; Maraudine Stormer, Priest. Row: Centaur (caster).
- Archers: Galak Wrangler (bow), Magram Scout (bow), Barak Kodobane's Hearthstone art. Row: Centaur (archer).
- Khans and named leaders: Khan Hratha, Khan Dez'hepah, Khan Jehn (shield), Khan Shaka, Hezrul Bloodmark, Warlord
  Kolkanis, Barak Kodobane, Verog the Dervish. Row: Centaur (khan).
- Pets: Magram and Maraudine Bonepaws (hyenas) run with the wranglers: a hyena family of their own, not a centaur.

## Checks
- Renders compared with the sheet: dark hide with purple sheen, bone-white zigzag flank paint, feathered fetlocks,
  red greaves and pauldrons, bare tanned torso, topknot, thorn band, big axe, tail tuft all present. The face is the
  shared head (Steve's rule), so not as brutish as Classic's; the feathering is a lobed bell rather than loose hair.
- In game (wild plains), beside the Knight: about twice his height, as the screenshots' centaurs tower over players.
