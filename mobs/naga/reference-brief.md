# Naga: reference brief and build report (2026-12-14, redone to the mob build prompt)

## Sources actually opened
- warcraft.wiki.gg/wiki/naga (text): scaled humanoids on serpent tails; males bigger and bestial, with heads like a dragon's (low, reptilian, jutting crocodile teeth, deep-set narrow eyes, spear-like crests and fins, darker gold and brown crests); females slender, often four-armed; scimitars and tridents; subtypes myrmidon, siren, sea witch, royal guard, naga brute, naga lord.
- Screenshots (wowpedia images on static.wikia.nocookie.net: Naga.jpg (Hearthstone art), Naga_Explorer.jpg, Slitherblade_Myrmidon.jpg). Used for proportions, silhouette and palette only.
- Blocked: Wowhead.

## Classic zones, type
Humanoid (naga). Darkshore, Ashenvale, Desolace (Slitherblade), Feralas, Dustwallow, Azshara, Hillsbrad, Arathi, Stranglethorn.

## Features that must read at phone distance
1. A reptile's head: long, low snout, open jaw full of fangs.
2. A tall webbed crest of spines over the head and fins swept back from the jaw: gold and orange.
3. Deep-set, glowing yellow eyes.
4. A thick serpent tail in place of legs, with a pale, banded belly.
5. Hunched, heavy shoulders and long arms.
6. Blue-green or teal scales.
7. Chin tendrils.
8. A trident (or scimitar).

## Silhouette
Upright column of tail with the body hunched forward over it, the crest the highest point, the tail coiling out behind.

## Palette
Main: teal scales. Supporting: deep sea-blue and the tan-orange belly. Accent: gold-orange fins with crimson edges.

## Variants found
- Roles: **myrmidon/warrior** (melee, trident: built, the Naga Tidewarden), **siren/sea witch** (caster: built by the Naga thread as the Naga Tidecaller, on this build's naga.blend), **royal guard/brute** (elite: not yet in the list; to add).
- Colour: green, blue, teal and purple scale shades by group.

## Kept original
Our own head and fin geometry, coral-knotted bronze trident and shell pauldrons, our own names and textures.

## Base shortlist
| Base | Scores | Total |
|---|---|---|
| KayKit Knight (chosen) | 3, 4, 5, 5, 5, 3, 2 | 27 |
| KayKit Barbarian | 3, 4, 5, 5, 5, 2, 2 | 26 |
| Quaternius snake (Easy Enemy) | 2, 2, 2, 2, 1, 1, 2 | 12 |
The Knight's bulk suits the male naga; the tail is our own on new `tail_*` bones.

## Build report
- Script: `scripts/blender/naga.py`. GLB: `mobs/naga/naga.glb`; game: `public/models/naga.glb`. Renders: `mobs/naga/renders/`.
- Base: KayKit Adventures `Knight.glb`: rig, body and arms kept; legs, cape, helmet, shields, swords and now the head set aside.
- Triangles: 8,016 (elite budget; a mob in camps of 2-4). Texture: one 1024 atlas, 1 material (`naga`).
- Bones: 49 (KayKit's plus 8 `tail_*`). Clips: all 76, tail sway keyed into Idle, 2H_Melee_Idle, Running_A, the stab, Hit_A, Death_A. None missing.
- Changes in the redo: a reptile head (Naga_Head, own geometry; no shared head; not in CHARACTERS so the game doesn't shrink it), a webbed crest and jaw fins, fangs and chin tendrils, hunch, gold fins, an orange-tan banded belly.
- Problems fixed: the human KayKit face didn't read as naga at all.
- Needs Steve's judgement: the fin colour (gold, close to Classic, vs the earlier violet).
