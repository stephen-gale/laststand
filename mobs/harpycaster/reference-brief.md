# Harpy caster: reference brief

Our name (proposed): **Harpy Stormcaller**. It's a role variant of the Harpy (`mobs/harpy/`), built later as `scripts/blender/harpy_caster.py` (built 2026-12-14; files under `mobs/harpycaster/`), layered on `harpy.blend`.

## Sources opened (2026-12-14)
- warcraft.wiki.gg pages, read as text:
  - [Witchwing Windcaller](https://warcraft.wiki.gg/wiki/Witchwing_Windcaller)
  - [Windfury Wind Witch](https://warcraft.wiki.gg/wiki/Windfury_Wind_Witch)
  - [Bloodfury Windcaller](https://warcraft.wiki.gg/wiki/Bloodfury_Windcaller)
  - [Bloodfury Storm Witch](https://warcraft.wiki.gg/wiki/Bloodfury_Storm_Witch)
  - [Witchwing](https://warcraft.wiki.gg/wiki/Witchwing)
  - [Northspring](https://warcraft.wiki.gg/wiki/Northspring)
  - [Harpy](https://warcraft.wiki.gg/wiki/Harpy)
  - [Harpy Storm-hag](https://warcraft.wiki.gg/wiki/Harpy_Storm-hag) (Warcraft III)
  - [Template:Harpies](https://warcraft.wiki.gg/wiki/Template:Harpies)
- Couldn't open:
  - The pages' images: the fetch gives text only, and several images are placeholders.
  - Wowhead and the Classic databases: they redirect off the allowlist.
- So nothing here comes from in-game screenshots. Treat the look below as our own design.

## What the references say
- **Every Classic harpy clan has a caster:**
  - Windcallers (Witchwing in the Barrens, levels 5 to 30; Bloodfury in Stonetalon, 24 to 25; Northspring in Feralas);
  - Wind Witches (Windfury in Mulgore);
  - Storm Witches (Bloodfury, 26 to 27).
- **Their spells are all wind and lightning:**
  - Lightning Bolt;
  - Enveloping Winds (a cyclone holds you until you take damage);
  - Air Blast;
  - Lightning Cloud (damage over an area, ticking);
  - Windfury (faster attacks and casts).
- **Warcraft III's Storm-hag** had a curse (attacks miss) and Sleep.
- **Other role variants:**
  - Slayers: lieutenants who lead the others, and wear rings;
  - Ambushers and Roguefeathers: skirmishers;
  - a queen or matriarch leading each clan;
  - Harpy Younglings (critters).
- **Clan colours:** Witchwing are black-plumaged and Northspring pink-red. Nothing else is described in words.
- **Body:** a night-elf-like woman crossed with a hunting bird, with wings for arms and long talons for feet.
- **Zones and faction:** Kalimdor's Barrens, Mulgore, Stonetalon, Feralas and Thousand Needles. Humanoid; hostile clans.

## Features that must survive at phone distance
1. The harpy's own silhouette: arm-wings, crest, tail fan and taloned bird legs.
2. A visibly different, taller headdress, swept up like a storm crown.
3. A glowing storm charm (a disc or totem) at the chest or brow, the one bright point.
4. Storm-coloured wing tips: pale electric blue in place of crimson, with a faint glow.
5. A casting pose: wings raised, lightning gathering between them (the Spellcast clips).
6. Keeps her distance: reads as "the one at the back throwing lightning".

## Silhouette
- Same body and rig as the Harpy.
- The head is taller, with the crest swept upward rather than back.
- Bead strings or feathers hang from the wrists.
- Slightly longer primaries, so the raised wings look grand when casting.
- No weapon.

## Colours
- **Main:** deep storm violet plumage.
- **Supporting:** slate-indigo.
- **Accent:** electric cyan-white (charm, wing tips, runes), with a slight glow on a second, emissive material.
- Being cooler and darker than the melee harpy's teal, she reads as a different mob at a glance.

## Animations
- **Idle, run, hit and death:** the harpy's clips.
- **Attack:** KayKit `Spellcast_Shoot`, which the Mage already uses, wings thrusting forward.
- **Alternative:** `Spellcast_Raise` for a cloud spell.
- **In game:**
  - a ranged attacker like the whelp and the witch, keeping about 8 m back;
  - a lightning projectile, a new kind of shot beside `bolt` and `fireball`.
- Enveloping Winds or a cyclone is left out: holding the player in place for seconds feels twitchy and isn't in our design.

## Familiarity
- High: a winged witch throwing lightning is broad fantasy.
- Non-WoW players will read her as a storm harpy at once.

## Kept original
- Our own name, palette, headdress and charm design.
- Nothing taken from Blizzard models or textures.
- No exact WoW names: Windcaller, Wind Witch and Storm Witch are the WoW mob names; ours is Stormcaller.
