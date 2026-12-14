# Naga caster (Naga Tidecaller): reference brief

A role variant of the Naga: its spellcaster. Rebuilt 2026-12-14 on the redone Naga (reptile head, hunch). It is built on the Naga's own build (`scripts/blender/naga_caster.py`
opens `naga.blend`), so the Naga's reference brief (`mobs/naga/reference-brief.md`, written in the Naga redo) covers
the body. This brief covers what makes the caster distinct.

## Sources opened (2026-12-14)
- Vanilla WoW Wiki, "Siren" (vanilla-wow-archive.fandom.com/wiki/Siren): fetched, text only.
- warcraft.wiki.gg, "sea witch" (warcraft.wiki.gg/wiki/sea_witch): fetched, text only.
- WoWWiki, "Naga siren" (wowwiki.fandom.com/wiki/Naga_siren): fetched, text only.
- warcraft.wiki.gg, "Slitherblade Siren" (warcraft.wiki.gg/wiki/Slitherblade_Siren): fetched, text only.
- warcraft.wiki.gg, "naga" (warcraft.wiki.gg/wiki/naga): fetched, the first 100,000 characters.
- Search results only (not opened): Wowhead Classic NPC pages, and the Darkcrest, Spitelash and Farscale Siren and
  Blackfathom Sea Witch pages on warcraft.wiki.gg.
- No images could be viewed. The image hosts and Wowhead's model viewer are outside the network allowlist, so this
  brief is built from the text and from general knowledge of the creature type.

## What the sources say
- Vanilla: female naga casters are "sirens" (common) and "sea witches" (rarer and stronger). Slitherblade Sirens
  (Desolace, levels 10 to 30) cast **Water Bolt** and **Slitherstrike** (tainted water, frost damage). Spitelash
  Sirens and Witches are in Azshara, Darkcrest and Farscale Sirens elsewhere, and Blackfathom Sea Witches in
  Blackfathom Deeps. They are hostile to both factions and use mana.
- Female naga are "tall and slender, with fine scales and angular features, and often have at least four arms";
  their faces keep the "long, narrow design of night elves", with "long, taloned fingers".
- Role: support and control. Frost Shield, whirlpools and Parasite; frost and storm magic; they stand behind the
  myrmidons and "weave arcane energy" with their spare arms.

## Features that must read at phone distance
1. The Naga's serpent tail and upright torso: the same creature as the Tidewarden.
2. A staff instead of a trident, topped with a **glowing orb**: the caster's tell, lit even in the dark strip.
3. A second, smaller glowing orb held up in the off hand ("weaving" magic).
4. A tall, fanned **fin hood** behind the head: a sea-witch silhouette, wider at the top than the Tidewarden's.
5. A skirt of kelp strands over the tail: a robe's outline, and no armoured look.
6. A violet accent in place of the Tidewarden's gold and orange, so the two tell apart in a mixed camp.
7. It stands off and throws bolts of seawater, with a raised-staff cast (Spellcast_Shoot).

## Silhouette
The head and hood form a wide fan from the shoulders up. The staff rises above the head in idle and points forward
on the cast. The body is the Naga's: torso, tail column and coil, with dorsal spines.

## Colours
- Main: the Naga's scales, pushed towards sea-blue.
- Supporting: deep violet fins, and the hood's membrane.
- Accent: pale cyan glow on the orbs and on the hood's painted eye-spots; pearl rings on bleached driftwood.

## Variants
- Sirens (common) and sea witches (elite, more arms, sometimes snake-hair). Only the siren-weight caster is built.
- A sea-witch elite (four arms, snake-headed hair) needs new geometry and new arm bones with no animation, so it is
  left as future work.

## Poses and animations
Idle (the KayKit Idle), Running_A, **Spellcast_Shoot** as the cast (the staff thrust forward, with the bolt leaving
at the clip's midpoint), Hit_A, and Death_A (the Naga's hips drop to the ground). The tail's sway is keyed into
Spellcast_Shoot as well as the Naga's clips.

## How familiar it will be
"A snake-person witch with a glowing staff" reads at once, even for someone who has never played WoW (Medusa and
lamia folklore, sea witches).

## Kept original
- No four arms and no snake-hair; the hood is our own fan of fins with painted cyan eye-spots.
- The staff is driftwood with coral prongs, not any WoW staff.
- The name is our own: Naga Tidecaller. No Blizzard model, texture or icon was used.

## Base scoring (1 to 5)
| Base | Body plan | Silhouette | Rig | Clips | Parts | Props | Little new geometry | Total |
|---|---|---|---|---|---|---|---|---|
| **The Naga build (KayKit Knight + tail bones)** | 5 | 4 | 5 | 5 | 5 | 3 | 5 | **32** |
| KayKit Mage + a new tail | 4 | 4 | 5 | 5 | 4 | 4 | 2 | 28 |
| KayKit Rogue + a new tail | 4 | 3 | 5 | 5 | 4 | 2 | 2 | 25 |

The Naga build wins. It shares the tail, its bones and its sway with the Tidewarden, and any rebuild of the Naga
carries over. The Mage has a staff and robes, but it would need the tail built again and would drift from the Naga.
