# Crimson Oath (Scarlet Crusade stand-ins): reference brief

Built 2026-12-16 (Steve: "Add ones that are missing due to mobs and add the mobs"): the census's Scarlet Crusade landmark
needed its people. Census sheet: `mobs/human/census-scarlet.png` (24 wiki images, `Scarlet_<Role>.jpg` on the wowpedia image host).

## Census gate
- Excluded: Scarlet Abbot, Scarlet Commander Mograine (bosses / named leaders). 22 left.
- Melee look (white tabard with the red crest over red cloth or plate, sword; often a buckler): Crusader, Defender, Centurion,
  Warrior, Bodyguard, Champion, Convert, Zealot, Missionary, Initiate, Myrmidon, Hunter, Scout = 13 (over half).
- Caster look (long red robe, white front panel, staff or wand): Sorcerer, Wizard, Diviner, Evoker, Adept, Chaplain, Neophyte = 7.
- Monks (Monk, Friar: robe, fists) = 2, extra.
- Core: the crusader (13) and the caster (7). Monk row stays extra.

## Phone-distance features
Bare head; crimson tunic and trousers; crimson pauldrons; a long WHITE tabard to the knees with a crimson crest and crimson edge;
a bright longsword. Caster: long crimson robe with a white front panel and gold trim, a white chest tabard, a staff with a light.

## Originality
Our crest is a rising sun (half disc, bar, fanned rays), not the Scarlet flame-sigil. Name: the Crimson Oath.

## Build
`scripts/blender/crusade.py <dir with human.blend + human_caster.blend> <out> crusader|inquisitor` (on the Redmask Cutthroat:
mask set aside; tabard fitted by raycast to the body, `humankit.py`). Crusader 4.9k tris, Inquisitor 4.8k, one 1024 atlas each,
Inquisitor + a glow material. Clips: Idle, Running_A, 1H_Melee_Attack_Chop / Spellcast_Shoot, Hit_A, Death_A (all KayKit, none missing).
In game: `crusader` Crimson Oath Crusader, `inquisitor` Crimson Oath Inquisitor (fireball), Blighted Marches, the Crimson Bastion.
