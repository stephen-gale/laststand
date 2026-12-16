# Raw model packs

Original CC0 packs kept so models can be rebuilt (see scripts/build-models.mjs on main).

- KayKit Forest Nature Pack 1.0 (free), from https://kaylousberg.itch.io/kaykit-forest

- mobs/: mobs built headlessly in Blender by scripts/blender/<name>.py on main (from the KayKit packs), each as
  <name>.glb (every clip; build-models.mjs keeps the game's), the working <name>.blend, its texture and renders.

- modular_men/: Quaternius's Ultimate Modular Men (CC0, from Quaternius's public Google Drive folder): the eleven
  "Individual Characters" glTFs (each has the shared rig, its outfit's Head/Body/Legs/Feet meshes and 24 clips), so
  any head, body, legs and feet can be put together. Used by scripts/blender/modmen.py for townsfolk and human mobs.
