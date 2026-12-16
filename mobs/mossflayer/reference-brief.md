# Mossrot trolls (Steve's "moss flayers") — reference brief, 2026-12-16

## Sources opened
- warcraft.wiki.gg (via WebFetch): Category:Mossflayer_tribe (17 pages), Mossflayer_Cannibal.
- Wiki image host (static.wikia.nocookie.net/wowpedia/images), 16 images downloaded and sheeted (census.png, project files
  mossflayer/): Forest_troll.jpg, Infected_Mossflayer.jpg, Infiltrator_Hameya.jpg, Mossflayer_Abducter.jpg,
  Mossflayer_Cannibal.jpg, Mossflayer_Rogue.jpg, Mossflayer_Scout.jpg, Mossflayer_Shadowhunter.jpg, Mossflayer_Speaker.jpg,
  Mossflayer_Zombie.jpg, Unliving_Mossflayer.jpg, Vex'tul.png, Warlord_Thresh'jin.jpg, Zaeldarr_the_Outcast.jpg,
  Zul'Brin_Warpbranch.jpg, Zul'Mashar.jpg. Not found on the host: Mossflayer_Berserker, Mossflayer_Mourner.
  (Blizzard's images: not committed; file names only.)
- wowpedia.fandom.com and warcraft.wiki.gg pages are blocked from bash.

## The family
Forest trolls of the Mossflayer tribe, Zul'Mashar in the north of the Eastern Plaguelands (Vanilla levels ~57-60).
Humanoid (the living) and undead (the risen: the Scourge's plague took much of the tribe). Hostile to both factions.

## Census
| Image | Group | Role (from what it holds and wears) |
|---|---|---|
| Infected Mossflayer | risen | hunched, bleached, wrapped, white hair and beard; claws |
| Mossflayer Abducter | risen | pale, bandaged, hide on one shoulder, red bracers; claws |
| Mossflayer Rogue | risen | pale wrapped, white crest, a dagger |
| Mossflayer Zombie | risen | pale wrapped, hide pad, white crest; claws |
| Unliving Mossflayer | risen | very hunched, white hair and whiskers, green feet; claws |
| Vex'tul | risen (named) | pale, white beard, fur vest, green feet |
| Mossflayer Cannibal | living | green skin, red crest, orange fur pads, dagger; Hex, Drain Life (caster) |
| Mossflayer Scout | living | green, orange pads, a blade (bow in Classic) |
| Mossflayer Shadowhunter | living | green, blue crest, violet-green armour, a glaive |
| Infiltrator Hameya | living (named) | pale-green, green crest, orange pads, a glaive |
| Zul'Brin Warpbranch | living (named) | robed caster, green crest |
| Excluded: Forest_troll | another subject (generic art) | |
| Excluded: Zul'Mashar | a place | |
| Excluded: Mossflayer Speaker | group shot, unreadable | |
| Excluded: Warlord Thresh'jin | boss | |
| Excluded: Zaeldarr the Outcast | boss, another look (blue undead) | |

Excluded 5 of 16 (31%, under a third). Groups by look: **risen 6 of 11** (holds over half, at least 5), living 5
(2 glaives, 2 casters, 1 scout). Gate passed.

## Core forms
- **Risen (6): the Mossrot Shambler** — the tribe's signature look. Phone-distance features seen in most of the group:
  hunched, long-armed; bleached parchment/cream skin; banded wraps on arms, legs and trunk; dead-white shaggy crest;
  white whiskers or beard; brown hide or fur on a shoulder; dark red-brown bracers or pads; greenish feet; empty clawed hands.
- **Living (5, close behind): the Mossrot Cannibal** — the caster (the Cannibal hexes), as the troll witch doctor in the
  tribe's colours: yellow-green skin, crimson crest, rust-orange cloth.
- Extras: shadowhunter (glaive), warlord (bosses). Mossflayer Scouts are already on the Troll (scout) row.

## Silhouette
Head: the troll's long nose, tusks, swept ears; crest tall and white; beard locks hanging below the jaw. Shoulders: one
lumpy hide pad. Limbs: long arms hanging forward, big clawed hands, bare two-toed feet. Posture: deeper hunch than the
living trolls. No weapon.

## Colours
Main: bleached parchment (196,180,140). Supporting: grave-wrap linen and dark seams, brown hide. Accent: moss-green feet
and moss on the hide, rust-red bracers and rags, dim green eye glow.

## Variants
Colour: none needed (the living are already a palette). Role: shambler, cannibal (built), shadowhunter, warlord (extra).

## Poses and animations
Idle hunched, loping run, two-claw rake (Dualwield_Melee_Attack_Slice), hit, death: all from the KayKit Barbarian rig.

## Familiarity
Reads at once as an undead troll (a zombie troll) to anyone; the living one as a tribal witch doctor.

## Original choices
Our own tribe name (Mossrot), our own troll build (troll.py), moss growing on the hide and feet, glowing eyes, no
copied textures or meshes.

## Base
| Base | Body plan | Silhouette | Rig | Clips | Parts | Props | New geometry | Total |
|---|---|---|---|---|---|---|---|---|
| troll.blend (our troll on KayKit Barbarian) | 5 | 5 | 5 | 5 | 5 | 4 | 5 | 34 |
| ghoul.blend (Barbarian) | 4 | 3 | 5 | 5 | 4 | 3 | 3 | 27 |
| zombie (Barbarian + Knight head) | 4 | 2 | 5 | 5 | 3 | 3 | 2 | 24 |
The troll build wins: same body, head and clips as the living trolls, so only paint, hair and a few parts are new.
