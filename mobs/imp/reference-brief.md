# Imp: reference brief (2026-12-15)

## Sources opened
- warcraft.wiki.gg (via WebFetch, text only): `Category:Imps` (219 pages, the family's named mobs), `imp` (the race page).
- Wiki image host (static.wikia.nocookie.net/wowpedia), 22 images downloaded and sheeted (not committed: Blizzard's):
  Imp.jpg, Imp_Minion.jpg, Vile_Familiar.jpg, Fizzle.jpg, Xorothian_Imp_(Dire_Maul).jpg, Pusillin.jpg, Pimgib.jpg,
  Impsy.jpg, Keb'ezil.jpg, Zggi.jpg, Gazakroth.jpg, Lesser_Imp.jpg, Felfire_Imp.jpg, Plague_Imp.jpg, Wildspawn_Imp.jpg,
  Kil'rek.jpg, Fiendish_Imp.jpg, Imp_in_a_Jar.jpg, Imp_by_Samwise.jpg (concept, line art), Imp_Samwise_Art.jpg
  (concept), WoW_10.1.5_imp_model.png (modern), Felhunter.jpg (for the demon family, not an imp).
- Not found on the host: Jadefire_Imp, Burning_Imp, Imp_Servant, Firestarter_Imp, Fel_Imp, Shadow_Imp.
- Wowhead, Wowpedia pages and model viewers are outside the network allowlist.

## Vanilla
- Creature type Demon (Burning Legion). The Warlock's first demon (Summon Imp, level 1). Hostile imps: Durotar and
  Ragefire Chasm (Burning Blade's Imp Minions, Vile Familiars), Felwood, Ashenvale, Desolace, Dire Maul (Wildspawn and
  Xorothian imps, Pusillin), Blasted Lands; summoned by cultists and satyr hellcallers.
- Fights at range: Firebolt. Small (about knee to waist high), cackling, mischievous.

## Must survive at phone distance
1. Small, wiry, hunched body; thin limbs; long arms ending in big clawed hands.
2. Big head: round skull, heavy slanted brow, small glowing yellow eyes.
3. A huge grin from ear to ear full of small pointed teeth; pointed chin; snub nose.
4. Two long ridged horns rising from the brow and sweeping back (the signature silhouette).
5. Broad flat pointed ears out to the sides, wider than the shoulders.
6. Legs wreathed in fire from the knees down (yellow-orange in Classic, green on fel imps).
7. Fur at the hips (a shaggy kilt or furred thighs), bare red skin elsewhere.
8. A thin tail; a flame held ready to throw.

## Silhouette notes
Head and horns take a third of the height; ears make a wide T with the horns rising out of it; shoulders narrow; arms
hang to the knees; legs short with clawed feet hidden in fire; the tail curls behind.

## Colours
- Main: brick red skin (the Warlock's imp; Kil'rek orange).
- Supporting: dark-brown fur and leather; horns near-black, banded, paling to bone at the tips.
- Accent: yellow-orange glow (eyes, fire).
- Colour variants seen: fel green (Lesser Imp, Keb'ezil, Impsy, Xorothian), grey-white (Imp.jpg, Felfire Imp),
  violet (Gazakroth), slate blue (Vile Familiar), dark red (Plague Imp).

## Variant census (22 images, imp family)
| Image | Role |
|---|---|
| Imp | base (firebolt) |
| Imp Minion | base |
| Vile Familiar | base (blue palette) |
| Fizzle | base (named) |
| Lesser Imp | base (green) |
| Felfire Imp | base (grey) |
| Plague Imp | base (dark red) |
| Wildspawn Imp | base (Dire Maul; leather harness) |
| Xorothian Imp (Dire Maul) | base (green) |
| Pusillin | base, named (Dire Maul runner) |
| Pimgib | base (warlock quest) |
| Keb'ezil | base (green) |
| Zggi | base |
| Gazakroth | base, named (violet) |
| Impsy | base (Felwood, Niby's imp; fel green) |
| Fiendish Imp | base (pink, satyr charm) |
| Imp in a Jar | base (inside a jar) |
| Kil'rek | winged imp (TBC, Karazhan) |
| Imp by Samwise / Imp Samwise Art | concept art |
| WoW 10.1.5 imp model | modern remodel (reference only) |
| Felhunter | not an imp (the demon family) |

Counts: base imp 17, winged 1 (TBC), concept/modern 3. Every Classic imp is the same model; only the palette changes.
- **Core:** the base imp (one form). Named **Cackling Imp** (the wiki calls them "small, cackling").
- **Extras:** Imp (fel imp), winged and bigger-horned (TBC-era); Imp (lord), a named bigger imp (Pusillin, Kil'rek).
- Colour variants: fel green (imp-variant-a), slate blue (imp-variant-b), unwired.

## Poses and animations
Idle hunched with hands low; quick scuttling run; cast (Spellcast_Shoot) flinging a firebolt; hit; death.

## Familiarity to non-WoW players
Reads at once as a little devil or fire imp: horns, red skin, grin, tail, fire.

## Kept original
Own head shape and grin, own horn curve, fur kilt on a leather belt, tail with a three-barbed tip, flames as tongues
round the shins; no Blizzard meshes, textures or exact designs.

## Base choice (scored 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Barbarian (goblin.py's road: slimmed, own head) | 5, 4, 5, 5, 4, 3, 4 | 30 |
| KayKit Rogue scaled tiny (the CSV's plan) | 5, 3, 5, 5, 3, 2, 3 | 26 |
| Quaternius Easy Enemy goblin-like rig | 4, 4, 2, 2, 2, 1, 3 | 18 |
The Barbarian won: the goblin build already proved a big-headed, long-armed small demon-shaped body on his rig, and
he shares the Knight's clips (Spellcast_Shoot for the firebolt).
