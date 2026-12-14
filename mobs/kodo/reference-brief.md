# Kodo: reference brief

## Sources opened
- warcraft.wiki.gg/wiki/Kodo_beast and Category:Kodo (read through WebFetch: appearance text, the 110 kodo pages, image file names).
- 34 images from the wiki image host (static.wikia.nocookie.net/wowpedia), sheeted in project files kodo/census.png. Not committed (Blizzard's).
- wowpedia.fandom.com, Wowhead and model viewers were not opened (blocked here).

## The creature
- Classic zones: the Barrens, Desolace (the Kodo Graveyard), Mulgore, Thousand Needles. Beast. Barrens kodos neutral, grazing in herds.
- Must survive at phone distance: the hump over the shoulders, the back falling to a low rump and a thick tapering tail; head carried low, long, broad and blunt; one great nose horn curving up and back with a lesser horn behind; horns sweeping forward from the sides of the skull; the mouth hanging open (pink tongue); small eyes under a heavy brow; short pillar legs on round feet with big pale toenails; plated, cracked hide.
- Colours: Barrens tawny orange with dark umber mottling; Desolace grey and grey-teal (Aged, Dying, Lakota'mani); violet-grey bulls; albino white. Accent: ivory horns and nails, pink mouth.
- Poses: grazing head-low idle, lumbering walk, a horn swing (headbutt), a heavy collapse on death.

## Census (34 images)
| Image | Role |
|---|---|
| Barrens_Kodo, Kodo_Bull, Kodo_Matriarch, Kodo_Calf, Aged_Kodo, Ancient_Kodo, Dying_Kodo, Greater_Barrens_Kodo, Lost_Barrens_Kodo, Brontus, Lakota'mani, Arra'chea, Frightened_Kodo, Infected_Kodo_Beast, Disease_Ridden_Kodo, Wooly_Kodo, Kodo_Spirit, Kodobeast | wild kodo (base form), 18 |
| Gizelton_Caravan_Kodo, Supply_Kodo, Kodo (harnessed), Kodo_Beast_and_Riding_Kodo, Brown/Gray/Green/Teal/White_Kodo | pack, caravan and riding kodos, 9 |
| War_Kodo, War_Party_Kodo, Black_War_Kodo, Great_Brown/Gray/White_Kodo | armoured war kodos, 6 |
| Kodograveyard | the landmark (bones) |
- Core: the wild kodo (18 of 33 creature images, and the only hostile-able wild form). Extras (rows in docs/mobs.csv): Kodo (pack), Kodo (war), Kodo (matriarch) for the big named and ancient ones. Colour variants are palettes.

## Base (scored 1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
- Quaternius Ultimate Animated Animals Bull.gltf: 5,3,5,5,2,1,3 = 24. Chosen: a heavy quadruped rig with Idle, Walk, Gallop, Attack_Headbutt (a horn swing), Idle_HitReact and Death, 7 tail bones.
- Quaternius Triceratops.blend (dinosaurs): 4,3,4,3,2,1,3 = 20 (no hit clip, no jaw).
- Quaternius Wolf.gltf (the bear's rig): 4,2,5,4,2,1,3 = 21 (too small and light, a carnivore's clips).
- KayKit: no quadruped at all.

## Originality
New mesh (metaballs round the bones), own horn layout and painting; no Blizzard model, texture or exact design used. Name our own: Ashback Kodo.

## Built
- In game: Ashback Kodo, the red canyons (the zone is partly Desolace), Desolace slate grey (tawny orange sank into the red rock in game). Variants a (Barrens tawny) and b (dusk violet) as textures, unwired.
- ~10.6k tris (an elite-sized beast), one 512 atlas, one material. Clips: all 13 of the bull's kept.
