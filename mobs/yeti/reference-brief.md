# Yeti reference brief (2026-12-14)

## Sources opened
- warcraft.wiki.gg/wiki/Yeti (via WebFetch: appearance, named yetis, image file names). Search results also listed the
  Rage Scar Yeti, Ice Thistle, Feral Scar, Ferocious/Elder Rage Scar and Wendigo pages (not opened: wowpedia/wiki.gg
  blocked from the shell).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), 29 resolved, sheeted in project files
  yeti/census.png (not committed: Blizzard's).

## Census (one line per image; role from what it holds and wears)
| Image | Role |
|---|---|
| Yeti_Original_Model, Yeti | base (Classic model) |
| Mountain_Yeti, Alterac_Yeti, Cave_Yeti, Ferocious_Yeti | base (coats: white, blue, teal-brown, red-brown) |
| Ice_Thistle_Yeti | base (violet coat) |
| Ice_Thistle_Matriarch, Ice_Thistle_Patriarch | elite (patriarch) |
| Rage_Scar_Yeti, Feral_Scar_Yeti | base (green coats, Feralas) |
| Giant_Yeti | elite (black, bigger) |
| Young_Wendigo, Wendigo | base (Dun Morogh; later wendigo model) |
| Frostmaw, Old_Icebeard, Vagash, Bloodroar_the_Stalker, Skhowl, Mezzir_the_Howler | named rares/bosses (base form; Frostmaw holds a club) |
| Hungry_Yeti, Kafa-Crazed_Yeti, Whomper | later expansions (not Classic) |
| Mangeclaw | a bear (filed with Dun Morogh's yetis), not a yeti |
| Yeti_Concept_1/2, Yeti_concept, Giant_Yeti_concept, Wendigo_concept | concept art |

Counts: base form ~19, elite ~3, no casters, no archers. **Core: the base yeti only** (one form in many coats, as the
bear). Extra: Yeti (patriarch). Coats are palettes: variant-a Ice Thistle violet, variant-b Feral Scar green.

## Vanilla
Alterac Mountains, Hillsbrad (Alterac/Mountain/Cave/Giant Yeti), Winterspring (Ice Thistle), Feralas (Rage Scar,
Feral Scar), Dun Morogh (wendigo). Beasts, hostile, melee.

## Must survive at phone distance
1. Long ridged horns swept straight out sideways, tips turning up (handlebars), wider than the shoulders.
2. A small blue ape's face set low between huge shoulders: heavy brow, flat wide nose, mouth gaping on teeth.
3. White beard and ruff under the face.
4. Bare blue chest and belly with a long white tuft of fur down the middle.
5. Huge long arms, big blue hands with dark claws; short legs, great blue clawed feet.
6. Shaggy white coat, ragged at forearms, flanks and shins.
7. Hulking, slightly stooped posture.

## Colours
Main: white fur shaded cool blue-grey. Supporting: slate-blue skin (paler blue on chest). Accent: tan horns darkening to
the tips, ivory teeth and toenails, dark claws.

## Base choice (1-5: body plan, proportions, rig, anims, parts, props, little new geometry)
- KayKit Barbarian rig + new metaball body (worgen.py's method): 5,3,5,5,2,1,2 = 23. **Chosen**: humanoid rig shares
  the Knight's clips; the bulk and face can't come from his meshes.
- KayKit Barbarian reshaped (furbolg.py's way): 5,2,5,5,3,1,3 = 24 on paper, but the bulky ape body and fur would be
  stuck-on parts round a slim man (Steve rejects stuck-on faces); the smooth body wins.
- Quaternius Ultimate Monsters "big Yeti" (the old one): 4,3,2,2,1,1,5 = 18; flat, not WoW-like, own clip set.

## Poses
Idle (arms hanging), Walking_A (lumbering), 2H_Melee_Attack_Chop (two-fisted smash; impact about 56%), Hit_A, Death_A.

## Familiarity / originality
Reads as "yeti" to anyone. Our own build: name Rimehorn Yeti, own proportions and paint; nothing taken from
Blizzard's models or textures.
