# Orc: reference brief (2026-12-14)

Built: **Orc Grunt** (`orc`, scripts/blender/orc.py) and **Orc Doomcaller** (`orccaster`, scripts/blender/orc_caster.py), in Gloomwood's orc warbands.

## Sources opened
- Wiki image host (static.wikia.nocookie.net/wowpedia/images/<md5>/…): 50 orc NPC images, listed in the census below. They are Blizzard's: not committed, only named here. The census sheet is in the project files (orc/variant-census.png).
- Not reachable here: wowhead.com, warcraft.wiki.gg pages (blocked in bash). Names of the Classic orc groups taken from memory of the Classic zones (Burning Steppes, Redridge, Wetlands, Durotar, Ragefire Chasm, Blackrock Spire) and checked by whether the wiki had an image under that name.

## Vanilla context
Humanoid; hostile clans Blackrock (Burning Steppes, Redridge, Blackrock Spire), Dragonmaw (Wetlands), Burning Blade and Searing Blade (Durotar, Ragefire, Desolace), Bloodaxe and Blackhand (Blackrock Spire), Shadowsworn (Blasted Lands); friendly Horde orcs (Warsong, Frostwolf, Orgrimmar grunts).

## Must survive at phone distance
1. Hulking upper body: huge shoulders, trapezius rising round the neck, huge forearms and fists; short bowed legs.
2. Small head set low and forward between the shoulders (a light hunch).
3. Heavy scowling brow ridge over small eyes; broad flat nose.
4. Underbite: a great jutting lower jaw with two tusks curving up.
5. Small pointed ears swept back.
6. Black hair: mohawk or topknot with a tail.
7. Green skin (grey-green for Blackrock, slate-violet for Dragonmaw).
8. The Horde's red: harness straps crossing the bare chest, a broad belt, bracers, a red war-cloth.
9. Bare, clawed feet.
10. Grunt: a big axe and a round shield; caster: a robe, a staff, violet shadow magic in the hands.

## Silhouette
Head: low, broad, flat-topped, the jaw wider than the skull. Shoulders: as wide as the hips are twice over, one spiked pauldron. Limbs: forearms thicker than upper arms, fists like hammers. Posture: chest forward, head up. Weapons: oversized.

## Colours
Main: green skin (108,146,60). Supporting: black hair and leather, dark brown trousers. Accent: Horde red (164,36,28), ivory tusks, amber eyes, iron; the caster's maroon robe and violet glow.

## Census (50 images)
| Image | Role read |
|---|---|
| Blackhand Assassin | assassin (mask, curved blades) |
| Blackhand Dreadweaver | caster (robe, staff, violet glow) |
| Blackhand Elite | elite (heavy armour, mace) |
| Blackhand Iron Guard | elite (plate, axe) |
| Blackhand Summoner | caster (glow, staff) |
| Blackhand Veteran | elite (mace and shield, armour) |
| Blackrock Battlemaster | elite (red plate, helm) |
| Blackrock Champion | elite (spiked shoulders, sword) |
| Blackrock Gladiator | berserker (two-handed sword) |
| Blackrock Grunt | base melee (axe, harness) |
| Blackrock Hunter | tracker |
| Blackrock Outrunner | base melee (sword and shield) |
| Blackrock Raider | elite (red plate, helm) |
| Blackrock Renegade | base melee (shield) |
| Blackrock Sentry | base melee (axe and shield) |
| Blackrock Shadowcaster | caster (robe) |
| Blackrock Soldier | base melee, armoured |
| Blackrock Summoner | caster (robe) |
| Blackrock Tracker | tracker (spear) |
| Bloodaxe Raider | elite (red plate, great axe) |
| Bloodaxe Summoner | caster (robe, wand) |
| Bloodaxe Veteran | base melee (two blades) |
| Bloodaxe Warmonger | elite |
| Burning Blade Acolyte | base melee (sword) |
| Burning Blade Apprentice | caster (robe) |
| Burning Blade Cultist | caster (robe) |
| Burning Blade Fanatic | base melee (blade) |
| Burning Blade Neophyte | caster (violet glow) |
| Burning Blade Summoner | caster (violet glow) |
| Burning Blade Thug | base melee (club) |
| Dragonmaw Battlemaster | elite |
| Dragonmaw Bonewarder | shaman (bones, glow) |
| Dragonmaw Centurion | berserker (two-handed pick) |
| Dragonmaw Grunt | base melee (mace) |
| Dragonmaw Raider | base melee (hammer) |
| Dragonmaw Shadowwarder | caster (robe) |
| Dragonmaw Swamprunner | assassin (two blades) |
| Frostwolf Guardian | base melee (female) |
| Frostwolf Legionnaire | elite |
| Orc Grunt | base melee (spiked pauldrons) |
| Orc Shaman | shaman |
| Orc Warlock | caster (warlock) |
| Searing Blade Cultist | base melee |
| Searing Blade Enforcer | base melee (mace and shield) |
| Searing Blade Warlock | caster (with a voidwalker) |
| Shadowsworn Cultist | caster (not an orc: a blood elf) |
| Shadowsworn Thug | base melee |
| Shadowsworn Warlock | caster |
| Warsong Grunt | base melee (friendly) |
| Grom Hellscream | named hero (concept art; not a role) |

Roles: base melee (~20) and warlock-type casters (~14) are by far the commonest, so they are the core forms (Steve: whatever is commonplace and iconic in Classic). Extras on the mob list: warlord (elite plate, ~10), shaman (2), assassin (2), tracker (2), berserker (2). Related: worgs (Bloodaxe Worg; the game's wolves run with the orcs), ogres (Spirestone, own thread). Colour variants: grey-green (Blackrock), slate-violet (Dragonmaw), bright green (Burning Blade, Horde).

## Poses and animation
Grunt: an overhead axe chop (1H_Melee_Attack_Chop). Caster: Spellcast_Shoot, the staff raised. Both: KayKit's Idle, Running_A, Hit_A, Death_A.

## Familiarity
Green skin + tusks + huge shoulders reads "orc" to anyone (Tolkien, Warhammer, Warcraft).

## Kept original
Our own names (Orc Grunt, Orc Doomcaller), no clan names or sigils; our own shield marking (three claw slashes), our own axe and staff shapes; built from scratch on KayKit's Barbarian, no Blizzard geometry or textures.

## Base chosen
| Base | Body plan | Proportions | Rig | Anims | Parts | Props | Little new geo |
|---|---|---|---|---|---|---|---|
| KayKit Barbarian | 5 | 4 | 5 | 5 | 5 | 4 (strap, belt, bracers) | 4 |
| KayKit Knight | 5 | 3 | 5 | 5 | 4 | 2 | 3 |
| Quaternius Ultimate Monsters Orc_Skull (the old model) | 5 | 3 | 2 | 3 | 1 | 2 | 5 |
The Barbarian wins: the burliest KayKit body, already with a harness, and the Knight's animation library.
