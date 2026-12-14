# Basilisk: reference brief (2026-12-14)

## Sources actually opened
- warcraft.wiki.gg/wiki/Basilisks (via WebFetch: appearance, zones, notable list, image file names)
- warcraft.wiki.gg/wiki/Category:Basilisks (via WebFetch: 193 page names, used to guess image files)
- Wiki image host (static.wikia.nocookie.net/wowpedia/images/<a>/<ab>/<File>): 33 images downloaded and sheeted
  (project files basilisk/census.png). Not committed (Blizzard's).
- wowhead, the WoW model viewer and warcraft.wiki.gg in bash are blocked; nothing else opened.

## Vanilla zones, creature type
Beast (basilisk). Stranglethorn (Crystal Spine, Cold Eye), Badlands, Blasted Lands (Redstone Basilisk, Redstone
Crystalhide, Scorched Basilisk, Deatheye), Desolace (Hissperak), Tanaris (Glasshide Basilisk / Gazer / Petrifier),
Thousand Needles (Saltstone Basilisk / Gazer / Crystalhide), Uldaman (Jadespine), Stonetalon (Greystone?).
Ours: **Crystalback Basilisk, the red canyons** (Badlands / Blasted Lands / Desolace country; one zone per kind).

## Features that must survive at phone distance
1. Six short, thick, splayed legs with clawed feet; the body low to the ground.
2. A high domed shell over the shoulders, darker than the body, with round spots.
3. Clusters of teal crystals growing from the shell: a tall crown over the shoulders, smaller down the spine and flanks.
4. A broad, flat, wide-mouthed head with jagged teeth showing.
5. Small glowing pale eyes under a heavy brow.
6. Whisker-like fins/barbels sweeping back from the cheeks.
7. A long tail tapering to the ground, a ridge of small spikes on it.

## Silhouette
Head: wide and flat, lower than the shell. Shoulders: the shell's dome and crystal crown are the highest point.
Limbs: elbows out, knees up, feet planted wide. Tail: long, low, straight back. No wings, no weapons. Posture: crouched.

## Colours (main skin)
Main: near-black green shell with olive-gold spots. Supporting: slate-teal scales with pale edges, a pale jade belly.
Accent: bright teal crystals and claws, white glowing eyes.

## Variant census (33 images)
| Image | Role |
|---|---|
| Basilisk (art) | base |
| Blackened Basilisk | base (dark skin) |
| Cave Basilisk | base (dark, later) |
| Chomper (Gnomeregan) | base (white, named) |
| Cold Eye Basilisk | base (green) |
| Craghide Basilisk | base (violet, later) |
| Crystal Spine Basilisk | base (red-brown shell) |
| Crystal Spine Matriarch | matriarch (bigger) |
| Deatheye | base (named, dark, blue crystals) |
| Dreadeye | base (named, black) |
| Glasshide Basilisk | base (orange) |
| Glasshide Gazer | base (yellow-green) |
| Glasshide Petrifier | base (orange) |
| Greystone Basilisk | base (dark) |
| Hissperak | base (named, dark) |
| Ironjaw Basilisk | base (green-blue) |
| Jadespine Basilisk | base (green) |
| Krystal | base (named, dark with yellow spots) |
| Lurking Basilisk | base (yellow, violet crystals) |
| Redstone Basilisk | base (red) |
| Redstone Crystalhide | base (dark red, blue crystals) |
| Rockhide the Immovable | matriarch/named (violet) |
| Saltstone Basilisk / Gazer / Crystalhide | base (white, pale blue) |
| Sandhide Watcher | base (orange, later) |
| Scalded Basilisk | base (red, later) |
| Scale Belly | base (named, green-blue) |
| Scorched Basilisk | base (dark with yellow spots) |
| Spinesever | base (orange-black, later) |
| Stoneskin Basilisk | base (yellow, later) |
| Stonespine Gazer | base (violet, later) |
| Thrashtail Basilisk | base (green) |

"Gazer", "Petrifier" and "Crystalhide" are names on the same model, not roles: there are no casters, archers or
armoured brutes. Counts: base form 31, matriarch/named big 2. **Core: the base form** (one form in many skins, like
the scorpids and raptors). **Extra: matriarch** (drawn bigger, more crystals). Most common skin: dark shell with
yellow spots and teal crystals (Blackened, Greystone, Hissperak, Krystal, Scorched, Deatheye) -> our main skin.
Colour variants written as textures: -variant-a red-brown (Crystal Spine, Stranglethorn), -variant-b orange
(Glasshide, Tanaris).

## Base choice
| Base | Body plan | Proportions | Rig | Clips | Parts | Props | New geo | Total |
|---|---|---|---|---|---|---|---|---|
| Quaternius Easy Enemy spider (Spider.glb) | 4 (8 legs, use 6) | 3 | 4 | 4 | 3 | 2 | 2 | 22 |
| Quaternius Triceratops | 3 (4 legs) | 3 | 4 | 4 | 3 | 2 | 2 | 21 |
| Quaternius Velociraptor | 1 (biped) | 2 | 4 | 4 | 3 | 2 | 2 | 18 |
KayKit has no quadruped or lizard rig, so it scored nothing. The spider won: six-plus splayed legs that already walk
with planted feet and lift the front pair to attack (a rear-up for the bite); the triceratops would need two new legs
with hand-keyed walks. Clips: Spider_Idle, _Walk, _Attack, _Jump (as the hit), _Death.

## Poses / animation
Idle: breathing, jaw working, tail swaying. Walk: tail swinging with the stride. Attack: rears back with jaws gaping,
lunges and snaps shut. Hit: head thrown up and aside. Death: slumps on its belly, head down, jaw open.

## Familiarity to non-WoW players
A crystal-backed lizard with a toothy mouth reads as a fantasy basilisk at once; the six legs and crystals sell it.

## Kept original
Our own name (Crystalback Basilisk), our own proportions and shapes (round smooth dome, our crystal clusters, our
whisker-fins), our own painted atlas; no Blizzard meshes, textures or exact designs.
