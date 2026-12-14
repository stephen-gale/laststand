# Kobold: reference brief and build report (2026-12-14, redone to the mob build prompt)

## Sources actually opened
- warcraft.wiki.gg/wiki/Kobold (text): ~4 ft tall, "rat-like", candles worn on the head (central to their identity), mining picks, fight in groups, tails whip when agitated; geomancers (earth magic), WC3 Kobold / Tunneler / Taskmaster / Geomancer.
- Classic in-game screenshots and the Tunneler concept sketch (wowpedia images on static.wikia.nocookie.net: Kobold.jpg, Kobold.png, Kobold_Tunneler.jpg, Kobold_Miner.jpg, Kobold_Geomancer.jpg, Kobold_Vermin.jpg, Kobold_Laborer.jpg). Looked at for proportions, silhouette and palette only; nothing copied.
- Blocked or unreadable: Wowhead (network), the wiki's image pages (only the image files themselves load).

## Classic zones, type
Humanoid. Elwynn Forest, Westfall, Redridge, Loch Modan (Tunnel Rats), Arathi (Drywhiskers), Alterac (Whitewhiskers), Thousand Needles (Gravelsnouts), Stonetalon (Windshears), Tirisfal.

## Features that must read at phone distance
1. Very hunched, head thrust forward and low.
2. Bare, wrinkled, pinkish skin (head, arms, hands, feet, tail), little fur.
3. Broad, blunt, wrinkled muzzle with a flat pig-like nose pad (not a pointed rat snout).
4. Open snarl with rows of yellow teeth.
5. Long whiskers.
6. A candle on the head (on a hat or helm).
7. Straggly straw-coloured fur: beard under the jaw, wisps on the crown.
8. Round pink ears; small beady eyes.
9. Long bare tail; big hands and feet.
10. A pick or digging tool; crude cloth and leather.

## Silhouette
Short and squat, hunched almost horizontal at the shoulders, the head out in front and the candle the highest point; tail trailing on the ground; a load on the back.

## Palette
Main: pink-grey skin. Supporting: faded cloth (ours indigo; Classic uses orange and blue) and straw fur. Accent: candle wax and flame.

## Variants found
- Roles: **digger/tunneler/miner** (melee, pick: built), **geomancer** (caster: built as the Kobold Rockcaller), **taskmaster/overseer** (elite leader: to do), **vermin** (runts: to do). See the census below.
- Colour: cloth colour by group (orange, blue, green); skin shade. Two material variants made: `kobold-variant-a_texture.png` (rust-red rags), `kobold-variant-b_texture.png` (moss rags).

## Variant census (2026-12-14)
40 named Classic kobolds were checked on the census sheet `census.png` (images from the wiki's image host): the Elwynn mines, the Tunnel Rats (Loch Modan), Drywhisker (Arathi), Whitewhisker (Alterac Valley), Gogger/Boulderslide and Windshear (Stonetalon) and Gravelsnout (Thousand Needles). Nimsy, Whitewhisker Overseer and a plain "Kobold Taskmaster" have no image there.

| Name | Role (from what it holds and wears) |
|---|---|
| Kobold Vermin, Tunnel Rat Vermin | vermin (small runt, no sack or tool) |
| Kobold Worker, Laborer, Miner, Tunneler, Digger; Master Digger | base (pick or knife, sack, candle) |
| Tunnel Rat Kobold, Digger, Forager, Scout, Surveyor | base (Tunnel Rats in blue overalls) |
| Drywhisker Kobold, Digger, Surveyor | base |
| Whitewhisker Digger; Windshear Digger, Tunnel Rat, Stonecutter | base |
| Gravelsnout Digger, Forager, Surveyor | base |
| Gogger Rock Keeper, Gogger Stonepounder | base (guards) |
| Ruklar the Trapper, Gug Fatcandle, Goldtooth, Gibblesnik | base form, named (rares/quest targets) |
| Kobold Geomancer; Tunnel Rat, Whitewhisker, Windshear and Gogger Geomancers; Geomancer Flintdagger | caster (staff, glowing rock or fire hands): built as the Kobold Rockcaller |
| Narg the Taskmaster, Taskmaster Snivvle, Windshear Overlord | taskmaster (elite brute: heavy axe or cleaver, more armour) |

Roles and mobs.csv rows: digger (done), rockcaller (done), taskmaster (to do), vermin (to do). No archer role exists. Surveyors, scouts and foragers carry the same tools as the diggers, so they are the base form, not a role.

## Poses and animations
Hunched idle, scurrying run, overhead pick chop, flinch, fall backwards.

## Familiarity
High: a candle-headed rat-man reads to anyone as a cave goblin/rat-folk.

## Kept original
Our own head and face built from scratch, a dented tin miner's cap (not the Classic lumpy hat), indigo rags, a sack instead of a backpack, our own name (Kobold Digger), our own textures.

## Base shortlist (1-5: body plan, proportions, rig, animations, swappable parts, props, little new geometry)
| Base | Scores | Total |
|---|---|---|
| KayKit Rogue (chosen) | 5, 3, 5, 5, 5, 3, 3 | 29 |
| KayKit Barbarian | 5, 2, 5, 5, 5, 2, 3 | 27 |
| Quaternius Easy Enemy rat | 2, 3, 2, 2, 1, 1, 2 | 13 |
The Rogue's slight body takes the hunch best; the Quaternius rat is a quadruped with few clips.

## Build report
- Script: `scripts/blender/kobold.py`. GLB: `mobs/kobold/kobold.glb`; game: `public/models/kobold.glb`. Renders: `mobs/kobold/renders/`.
- Base: KayKit Character Pack Adventures 1.0, `Characters/gltf/Rogue.glb` (rig, body, arms, legs; head, cape and weapons set aside in `removed-original-parts`).
- Triangles: 6,590. Texture: one 1024 atlas (8 x 4 swatches), 2 materials (`kobold`, `kobold_flame_glow`).
- Bones: 41 (the KayKit rig, names unchanged; the hunch applied as the rest pose). Clips: all 76; the game uses Idle, Running_A, 1H_Melee_Attack_Chop, Hit_A, Death_A. None missing.
- Problems fixed: the importer's leftover clip was being baked into the rest pose with the hunch (cleared, pose reset first); pose renders past the clips' ~25 frames showed nothing (frames fixed); the first snout was a pointed rat's, not the references' blunt muzzle (rebuilt).
- Needs Steve's judgement: the cloth colour (indigo vs Classic's orange/blue), and whether the taskmaster is wanted soon.
