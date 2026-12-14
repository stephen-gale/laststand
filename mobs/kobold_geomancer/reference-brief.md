# Kobold Rockcaller (the kobolds' geomancer): build report (2026-12-14)

The role variant listed in `mobs/kobold/reference-brief.md`. Classic's geomancer carries a wooden staff; the wiki gives kobold geomancers earth magic (WC3: Slow, Abolish Magic).

- Script: `scripts/blender/kobold_geomancer.py`, which opens the kobold's `kobold.blend`, so a redo of the kobold carries over.
- Changes from the digger: the pickaxe set aside; a gnarled staff with three roots clutching a glowing green crystal (`kobold_geomancer_crystal_glow`, keeps its light in game); a string of rune-stones; rags dyed moss green-brown.
- In game: Kobold Rockcaller, in the cave's later kobold gangs; keeps about 9 m away and hurls glowing rocks (a new `rock` shot). Clips: Idle, Running_A, Spellcast_Shoot, Hit_A, Death_A.
- Triangles: 6,695. Materials: 3 (atlas, candle flame, crystal).
- Problem fixed: the staff first came out upside down (the hand slot's axis points down when the arm hangs); flipped, lengthened and leant out so it reads.
- Our own name, not the Classic one.
