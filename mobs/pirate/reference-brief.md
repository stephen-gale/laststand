# Redwake (Bloodsail Buccaneer stand-ins): reference brief

Built 2026-12-16 with the census's pirate landmark (Lost Rigger Cove / the Bloodsail camps). Census sheet:
`mobs/human/census-other.png` (the Bloodsail row: 8 images, `Bloodsail_<Role>.jpg`).

## Census gate
- Melee (red bandana or headscarf, loose white or blue shirt, red sash, red or striped breeches, cutlass): Deckhand, Raider, Sea Dog,
  Swabby, Swashbuckler = 5.
- Casters (red and black robes, gold): Mage, Elder Magus, Warlock = 3.
- Core: buccaneer (5) and magus (3, the family's signature caster). Dalaran/Defias images on the same sheet are other families.

## Phone-distance features
Crimson headscarf knotted behind (white spots), eye patch, loose white shirt, crimson sash and breeches, black boots, curved cutlass
with a brass guard. Magus: black robe with a crimson panel and gold, the headscarf, a driftwood staff with a sea-green orb.

## Build
`scripts/blender/pirate.py <dir with human.blend + human_caster.blend> <out> buccaneer|magus` (headscarf = a cap raycast over the
grounded head, `humankit.py`). Buccaneer 4.8k tris, Magus 5.2k; one atlas each (+ glow for the magus). Same KayKit clips as the
Redmask. In game: `buccaneer` Redwake Buccaneer, `magus` Redwake Magus (waterbolt), Sorrowtide Coast, Redwake Landing.
