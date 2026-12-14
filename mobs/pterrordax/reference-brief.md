# Pterrordax: reference brief (2026-12-14)

Steve's ask: "Pterrodax", one of fifteen WoW-style mob threads. The jungle (our Un'Goro) is its home.

## Sources opened
- warcraft.wiki.gg (through WebFetch): `Pterrordax` (the family page and its list of named mobs), `Pterrordax (Un'Goro Crater)`,
  `Frenzied Pterrordax`. Wowhead and wowclassicdb only as search result text (quest "Beware of Pterrordax", 4501: slay
  Frenzied Pterrordaxes and Pterrordaxes; "Shizzle's Flyer": collect Webbed Pterrordax Scales).
- Images from the wiki's image host (static.wikia.nocookie.net/wowpedia), 15 resolved, sheeted and compared against
  the renders (not committed): Pterrordax_(old).png (the Classic model), Pterrordax_(Un'Goro_Crater).jpg,
  Frenzied_Pterrordax.jpg, Pterrordax.png, Pterrordax_concept.jpg, Fledgling_Pterrordax.jpg, Pterrordax_Scavenger.jpg,
  Skyscreamer.png, Hatchling_Skyscreamer.jpg, Juvenile_Skyscreamer.jpg, Pterrorwing.jpg, Pterrorwing_Skyscreamer.jpg,
  Elder_Pterrorwing.jpg, Ripi.jpg, Thunderwing.jpg. Not found: Young_Pterrorwing, Feasting_Skyscreamer,
  Young_Skyscreamer, Zandalari_Pterrordax.

## Vanilla
- Un'Goro Crater only; beasts, hostile, flying low over the crater (levels 49-54 in Classic). Two kinds: Pterrordax
  and Frenzied Pterrordax.

## Features that must read at phone distance
1. Huge leathery wings, tan to orange, on one long finger; a thick green arm along the leading edge.
2. Big hooked claws at the wrists (on top of the raised wings).
3. A long, narrow beak gaping open, red inside, rows of pale pointed teeth.
4. A tall crest swept up and back from the skull, about as long as the beak.
5. Small eyes under a heavy brow.
6. A long S-curved neck and a small body; thin legs dangling with hooked claws.
7. A long thin tail.
8. Green skin, a paler belly; the frenzied ones yellower.

## Silhouette
- Head: wedge of beak + blade of crest, a long T from the side. Wings: broad triangles, trailing edge curving in from
  the tip to the ankle. Posture: hovering, body tilted forward, legs and tail trailing.

## Colours
- Main: leaf green (skin). Supporting: dark green back stripes, pale yellow-green belly. Accent: tan-orange wings and
  crest, red mouth, yellow eyes, cream teeth and claws.

## Census (15 images)
| Image | Name | Role |
|---|---|---|
| Pterrordax_(old).png | Pterrordax (Classic model) | base |
| Pterrordax_(Un'Goro_Crater).jpg | Pterrordax | base |
| Frenzied_Pterrordax.jpg | Frenzied Pterrordax | base (fiercer, yellower skin) |
| Pterrordax.png | Pterrordax (modern) | base |
| Pterrordax_concept.jpg | concept art | base |
| Fledgling_Pterrordax.jpg | Fledgling Pterrordax | base (young) |
| Pterrordax_Scavenger.jpg | Pterrordax Scavenger | base |
| Skyscreamer.png | Skyscreamer | base, later land |
| Hatchling_Skyscreamer.jpg | Hatchling Skyscreamer | young, later land |
| Juvenile_Skyscreamer.jpg | Juvenile Skyscreamer | young, later land |
| Pterrorwing.jpg | Pterrorwing | armoured/tusked (pterrorwing) |
| Pterrorwing_Skyscreamer.jpg | Pterrorwing Skyscreamer | armoured/tusked |
| Elder_Pterrorwing.jpg | Elder Pterrorwing | armoured/tusked, elite |
| Ripi.jpg | Ripi | armoured/tusked, named |
| Thunderwing.jpg | Thunderwing | armoured/tusked, named |

No casters, archers or riders: a beast family. Counts: base winged form 10 (of them the two Classic kinds), the later
lands' tusked "pterrorwing" 5. **Core**: the Pterrordax and the Frenzied Pterrordax, the only Classic forms and the
commonest images (ours: Jadecrest Pterrordax, Frenzied Ragewing). **Extra**: Pterrordax (pterrorwing), post-Classic.

## Base choice (1-5: body plan, proportions, rig, clips, parts, props, little new geometry)
| Base | Score | Notes |
|---|---|---|
| KayKit (any) | 1,1,1,1,1,1,1 = 7 | no flyer, no wing rig |
| Quaternius Animated Dinosaurs | 1,1,2,1,1,1,1 = 8 | no pterosaur in the pack; quadruped rigs only |
| Own rig on the bat's/dragon kit's pipeline | 4,5,4,4,3,2,3 = 25 | membrane wings, metaball skin, keyed clips already proven |
KayKit lost on body plan (no wings, no flyer); Quaternius has no pterosaur. Built on its own rig (`scripts/blender/pterrordax.py`), clips Idle/Fly/Bite/Hit/Death.

## Poses
- Idle: hovering, one slow deep beat a loop, head turning, beak working. Attack: rear back with wings high and beak
  gaping, lunge and snap. Death: drops flat with the wings open on the ground.

## Familiarity and originality
- Anyone reads it as a pterodactyl at once. Ours: own proportions and palette, a diamond tail vane, our own names
  (Jadecrest Pterrordax, Frenzied Ragewing); no Blizzard mesh, texture or exact design used.

## Variants
- Colour: ragewing (ochre, red crest, rust wings: in game), variant-a (blue body, red wings: the skyscreamers'),
  variant-b (crimson, dark wings).
