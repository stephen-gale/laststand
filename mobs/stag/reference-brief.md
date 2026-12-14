# Stag (Duskhorn Stag): reference brief

## Sources opened
- warcraft.wiki.gg (via WebFetch): Stag, Deer (mob), Category:Stags (110 pages), Shadowhorn Stag.
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), looked at side by side on a census sheet (not committed: Blizzard's).
- wowhead / model viewers: not reachable from here.

## Vanilla
- Beasts (Stag family; tamable). Classic Ashenvale (Shadowhorn Stag, Elder Shadowhorn Stag, 20s), Darkshore, Elwynn,
  Teldrassil, Moonglade, Hillsbrad (deer and stag critters). Neutral: they leave you be till struck.
- Game home: Moonwood (our Ashenvale/Darkshore), by the one-zone rule.

## Must survive at phone distance
1. A great bushy crown of antlers, wider than the body, many flattened, leaf-like tines (the signature).
2. A dark shaggy mane over the neck, hanging from the throat as a beard.
3. A long narrow face, slightly roman-nosed, black nose.
4. Big dark eyes at the sides, a pale rim round them.
5. Big ears standing out sideways.
6. A slim, leggy body: deep chest, tucked belly, round haunches; slender dark legs, pale fetlocks, dark hooves.
7. Warm russet-orange coat, darker saddle, paler belly; a white tail.

## Silhouette
- Head carried high on a long neck; antlers sweep out and up, the crown as tall as neck and head together.
- Legs long and thin, hocks well back; tail short and upright.

## Colours
- Main: russet orange (178,104,50). Supporting: dark brown mane and legs (58,38,26 / 82,50,32). Accent: pale belly,
  eye rims, white tail, pale fetlock bands; antlers dark brown with tan tips.

## Census (21 images)
| Image | Model | Role |
|---|---|---|
| Brown_Stag, Darkshore_Stag, Great_Courser, Hill_Stag, Tallhorn_Stag, Whitetail_Stag, Wild_Buck, Dappled_Stag, Stag (png) | Classic stag | base (brown coats) |
| Shadowhorn_Stag, Elder_Shadowhorn_Stag, Tirisfal_Stag | Classic stag | base (teal-black coat) |
| Moongraze_Stag, Silvercoat_Stag, Great_Stag_Spirit | Classic stag | base (pale/spirit coats) |
| Deer, Mother_of_Bambina, Fawn | Classic deer | doe / fawn (critters) |
| Plains_Stag, Riverland_Stag, Grimhorn | later elk model | not Classic (ignored) |

Counts: the antlered stag 15 of 18 Classic images (core); doe 2 and fawn 1 (extras: rows "Deer / stag (doe)" and
"Fawn / small deer"). No caster/archer/brute roles: one form in many coats. Coats = palettes:
stag (russet, in game), variant-a (Shadowhorn teal-black), variant-b (silver spirit).

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Score | Notes |
|---|---|---|
| Quaternius Stag.gltf (Ultimate Animated Animals) | 5,4,5,5,3,1,3 = 26 | right skeleton and every clip (Idle, Walk, Gallop, Attack_Headbutt, hit reacts, Death); faceted mesh replaced |
| Quaternius Deer.gltf | 5,4,5,5,2,1,2 = 24 | doe proportions, no antlers |
| KayKit (any) | 1,1,1,1,1,1,1 = 7 | no quadruped rig in KayKit |
Quaternius won: KayKit has no quadruped.

## Poses and animation
Idle grazing stance, gallop, an antler headbutt charge, hit react, death (topple to the side). All from the pack's clips.

## Familiarity and originality
Anyone knows a stag at a glance. Ours is our own: a new metaball body, our own antler layout and palette, our own name
(Duskhorn Stag); no Blizzard mesh, texture or exact design copied.
