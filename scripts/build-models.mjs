// Builds public/models/*.glb from the CC0 model packs shared with Dungeon Healer (KayKit Adventurers and Skeletons,
// Quaternius monsters). Unlike the healer build, each model keeps the clips it needs under their own names, so the
// knight keeps his whole combo, block and dodge set.
//
//   node scripts/build-models.mjs <quaternius raw dir> <KayKit Adventurers dir> <KayKit Skeletons dir> \
//     <KayKit Medieval Hexagon dir> <KayKit Dungeon Remastered dir> <KayKit Forest Nature Pack dir> [keys...]
//
// Scenery (the PROPS list) goes to public/models/props/: trees, rocks and camp bits from Medieval Hexagon, ruins from
// Dungeon Remastered, and every tree, bush, rock and grass tuft from the Forest Nature Pack (as `f_<name>`; the raw zip
// is on this repo's `models` branch).
//
// Raw Quaternius files live on the healer repo's `models` branch; the KayKit packs are on GitHub. The wolf comes from
// Quaternius's Ultimate Animated Animals (CC0; the glTF folder is on this repo's `models` branch under
// animals/): point the ANIMALS environment variable at it.
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { copyToDocument, dedup, meshopt, prune, resample, simplify, simplifyPrimitive, textureCompress, unpartition, weld } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import sharp from 'sharp';
import { readFileSync, statSync } from 'node:fs';
import { addUal, isKayKit, ualFor } from './ual.mjs';

const [RAW, ADV, SKEL, HEX, DUN, FOREST] = process.argv.slice(2, 8);
const raw = n => `${RAW}/${n}`;
const animal = n => `${process.env.ANIMALS ?? 'animals'}/glTF/${n}.gltf`;
// Quaternius's Easy Animated Enemy Pack (CC0), on this repo's `models` branch as easy_enemy/ (FBX, plus glb converted
// with FBX2glTF: npm i fbx2gltf, then FBX2glTF --binary --input X.fbx --output X): point EASY at easy_enemy/glb.
const easy = n => `${process.env.EASY ?? 'easy_enemy/glb'}/${n}.glb`;
// Quaternius's Nature Crops Pack (CC0), the models the swamp uses, on the `models` branch as nature_crops/ (converted
// the same way): point CROPS at nature_crops/glb.
const crop = n => `${process.env.CROPS ?? 'nature_crops/glb'}/${n}.glb`;
// Quaternius's Fantasy Props MegaKit (CC0): the props the game uses are on the `models` branch as props_megakit/ (the
// glTF, their .bin and the trim sheets' base colours; the normal and ORM maps are left out, too heavy for a phone):
// point MEGA at it. Its trim sheets are big, so they're cut to 256 px, lossy.
const mk = n => `${process.env.MEGA ?? 'props_megakit'}/${n}.gltf`;
// Quaternius's Ultimate Nature Pack (CC0): the forest's oaks, birches, pines and willows, dead trees, a stump and a
// log, on the `models` branch as ultimate_nature/ (FBX converted with FBX2glTF): point NATURE at ultimate_nature/glb.
const town = n => `${process.env.TOWN ?? 'medieval_hexagon'}/gltf/buildings/${n}.gltf`, townDeco = n => `${process.env.TOWN ?? 'medieval_hexagon'}/gltf/decoration/props/${n}.gltf`;
const nat = n => `${process.env.NATURE ?? 'ultimate_nature/glb'}/${n}.glb`;
const nats = (key, n, count) => Object.fromEntries(Array.from({ length: count }, (_, k) => [`${key}_${k + 1}`, nat(`${n}_${k + 1}`)]));
const crops = (key, n, count) => Object.fromEntries(Array.from({ length: count }, (_, k) => [`${key}_${k + 1}`, crop(`${n}_${k + 1}`)]));
// KayKit Resource Bits (the zip is on this repo's `models` branch): point RESOURCE at the unzipped folder.
// KayKit Halloween Bits and Fantasy Weapons Bits (zips on the `models` branch): HALLOWEEN and WEAPONS point at them.
const hw = n => `${process.env.HALLOWEEN ?? 'halloween'}/KayKit_HalloweenBits_1.0_FREE/Assets/gltf/${n}.gltf`;
const fw = n => `${process.env.WEAPONS ?? 'weapons'}/KayKit_FantasyWeaponsBits_1.0_FREE/Assets/gltf/${n}.gltf`;
// Quaternius's LowPoly Medieval Weapons (CC0; the zip on the `models` branch as quaternius_weapons/, converted to the
// Fantasy Weapons' layout by scripts/blender/qweapons.py into quaternius_weapons/glb): point QWEAPONS at it.
// KayKit Adventurers 2.0 (CC0; the zip on the `models` branch): its new weapons and shields, laid out as 1.0's (so held
// as the `aw_` ones): point ADV2 at the unzipped folder.
const adv2 = n => `${process.env.ADV2 ?? 'adventurers2'}/KayKit_Adventurers_2.0_FREE/Assets/gltf/${n}.gltf`;
const qw = n => `${process.env.QWEAPONS ?? 'quaternius_weapons'}/glb/${n}.glb`;
const res = n => `${process.env.RESOURCE ?? 'resource'}/KayKit_ResourceBits_1.0_FREE/Assets/gltf/${n}.gltf`;
// Mobs built in Blender (scripts/blender/*.py), on this repo's `models` branch as mobs/<name>/<name>.glb, each with every
// KayKit clip: point MOBS at mobs/.
const mob = n => `${process.env.MOBS ?? 'mobs'}/${n}/${n}.glb`;
// Quaternius's Animated Dinosaur Pack (CC0), on the `models` branch as dinosaurs/ (FBX, Blends, and glb converted with
// FBX2glTF as above): point DINOS at dinosaurs/glb.
const dino = n => `${process.env.DINOS ?? 'dinosaurs/glb'}/${n}.glb`;
const DINO_COLOURS = { LightBrown: [0.55, 0.36, 0.18], Brown: [0.3, 0.15, 0.06], DarkBrown: [0.13, 0.06, 0.025], Black: [0.015, 0.015, 0.015], LightYellow: [0.72, 0.58, 0.3],
  Green: [0.12, 0.22, 0.06], LightGreen: [0.34, 0.48, 0.15], Red: [0.5, 0.06, 0.05], Purple: [0.22, 0.09, 0.24] };
const DINO_OWN = { apatosaurus: { Material: [0.42, 0.44, 0.3], Brown: [0.2, 0.26, 0.12] } };
// Quaternius's Pirate Kit (CC0), on this repo's `models` branch as pirate_kit/ (self-contained glTF): point PIRATE at it.
// The pirate cove's crew, the drowned, the tentacles and Captain Redbrine (each with the weapon the kit gives them), and
// its scenery as `pk_*`.
const pk = n => `${process.env.PIRATE ?? 'pirate_kit'}/glTF/${n}.gltf`;
const adv = n => `${ADV}/addons/kaykit_character_pack_adventures/Characters/gltf/${n}.glb`;
const advAsset = n => `${ADV}/addons/kaykit_character_pack_adventures/Assets/gltf/${n}.gltf`;
const skel = n => `${SKEL}/addons/kaykit_character_pack_skeletons/Characters/gltf/${n}.glb`;
const skelAsset = n => `${SKEL}/addons/kaykit_character_pack_skeletons/Assets/gltf/${n}.gltf`;
const hex = n => `${HEX}/addons/kaykit_medieval_hexagon_pack/Assets/gltf/decoration/${n}.gltf`;
const dun = n => `${DUN}/addons/kaykit_dungeon_remastered/Assets/gltf/${n}.gltf.glb`;

const PROPS = {
  tree_a: hex('nature/tree_single_A'), tree_b: hex('nature/tree_single_B'),
  trees_a_large: hex('nature/trees_A_large'), trees_a_medium: hex('nature/trees_A_medium'), trees_a_small: hex('nature/trees_A_small'),
  trees_b_large: hex('nature/trees_B_large'), trees_b_medium: hex('nature/trees_B_medium'), trees_b_small: hex('nature/trees_B_small'),
  tree_cut: hex('nature/tree_single_A_cut'),
  rock_a: hex('nature/rock_single_A'), rock_b: hex('nature/rock_single_B'), rock_c: hex('nature/rock_single_C'), rock_d: hex('nature/rock_single_D'), rock_e: hex('nature/rock_single_E'),
  mountain: hex('nature/mountain_A_grass_trees'), hill: hex('nature/hills_A_trees'),
  tent: hex('props/tent'), crate: hex('props/crate_A_big'), barrel: hex('props/barrel'), sack: hex('props/sack'),
  fence: hex('../buildings/neutral/fence_wood_straight'), weaponrack: hex('props/weaponrack'), lumber: hex('props/resource_lumber'), flag: hex('props/flag_red'),
  ruin_house: hex('../buildings/neutral/building_destroyed'),
  wall: dun('wall'), wall_broken: dun('wall_broken'), wall_arched: dun('wall_arched'), pillar: dun('pillar'), pillar_dec: dun('pillar_decorated'),
  rubble: dun('rubble_large'), rubble_half: dun('rubble_half'), column: dun('column'), banner: dun('banner_patternA_red'),
  torch: dun('torch_lit'), floor_tile: dun('floor_tile_large'), barrier: dun('barrier'), chest: dun('chest').replace('.gltf.glb', '.glb'),
  bones_sword: dun('sword_shield_broken'),
  // Cave dressing from Resource Bits: ore glinting in the rock, rubble and old timber.
  rb_stone_l: res('Stone_Chunks_Large'), rb_stone_s: res('Stone_Chunks_Small'),
  rb_gold: res('Gold_Nuggets'), rb_silver: res('Silver_Nuggets'), rb_iron: res('Iron_Nuggets'), rb_copper: res('Copper_Nuggets'),
  rb_gold_l: res('Gold_Nugget_Large'), rb_iron_l: res('Iron_Nugget_Large'),
  rb_logs: res('Wood_Log_Stack'), rb_planks: res('Wood_Planks_Stack_Small'), rb_pallet: res('Pallet_Wood'),
  // Bones, skulls, candles and coffins from Halloween Bits, for the skeletons' caves.
  hw_bone_a: hw('bone_A'), hw_bone_b: hw('bone_B'), hw_bone_c: hw('bone_C'), hw_ribcage: hw('ribcage'), hw_skull: hw('skull'),
  hw_skull_candle: hw('skull_candle'), hw_candles: hw('candle_triple'), hw_candle_melted: hw('candle_melted'), hw_coffin: hw('coffin'),
  hw_lantern: hw('lantern_standing'),
  // The graveyard round the crypt's mausoleum.
  hw_crypt: hw('crypt'), hw_grave_a: hw('grave_A'), hw_grave_b: hw('grave_B'), hw_grave_broken: hw('grave_A_destroyed'), hw_gravestone: hw('gravestone'),
  hw_marker_a: hw('gravemarker_A'), hw_marker_b: hw('gravemarker_B'), hw_fence: hw('fence'), hw_fence_broken: hw('fence_broken'), hw_fence_pillar: hw('fence_pillar'),
  hw_dead_l: hw('tree_dead_large'), hw_dead_m: hw('tree_dead_medium'), hw_dead_s: hw('tree_dead_small'), hw_post_lantern: hw('post_lantern'), hw_post_skull: hw('post_skull'),
  // Weapons the warrior can wield (shown in his hand by the weapon he has on).
  fw_sword_a: fw('sword_A'), fw_sword_b: fw('sword_B'), fw_sword_c: fw('sword_C'), fw_sword_d: fw('sword_D'), fw_sword_e: fw('sword_E'),
  // The gear's weapons and shields (src/ui/gearLook.ts picks one per class and type): the rest of Fantasy Weapons Bits,
  // and the Adventurers and Skeletons packs' own weapons and shields.
  fw_spear: fw('spear_A'), fw_halberd: fw('halberd'), fw_shield_a: fw('shield_A'), fw_shield_b: fw('shield_B'), fw_shield_c: fw('shield_C'),
  aw_sword_1h: advAsset('sword_1handed'), aw_sword_2h: advAsset('sword_2handed'), aw_sword_2h_c: advAsset('sword_2handed_color'),
  aw_axe_1h: advAsset('axe_1handed'), aw_axe_2h: advAsset('axe_2handed'), aw_dagger: advAsset('dagger'), // (the Rogue's daggers)
  aw_shield_round: advAsset('shield_round'), aw_shield_square: advAsset('shield_square'), aw_shield_badge: advAsset('shield_badge'), aw_shield_spikes: advAsset('shield_spikes'),
  sk_axe: skelAsset('Skeleton_Axe'), sk_shield_a: skelAsset('Skeleton_Shield_Large_A'), sk_shield_b: skelAsset('Skeleton_Shield_Large_B'),
  // The Archer's: bows and crossbows.
  fw_bow_a: fw('bow_A_withString'), fw_bow_b: fw('bow_B_withString'),
  aw_quiver: advAsset('quiver'), aw_crossbow_1h: advAsset('crossbow_1handed'), aw_crossbow_2h: advAsset('crossbow_2handed'), sk_crossbow: skelAsset('Skeleton_Crossbow'),
  fw_axe_a: fw('axe_A'), fw_axe_b: fw('axe_B'), fw_axe_c: fw('axe_C'), fw_hammer_a: fw('hammer_A'), fw_hammer_b: fw('hammer_B'), fw_hammer_c: fw('hammer_C'),
  // Adventurers 2.0's coloured shields and its bow.
  aw_shield_round_color: adv2('shield_round_color'), aw_shield_square_color: adv2('shield_square_color'), aw_shield_badge_color: adv2('shield_badge_color'), aw_shield_spikes_color: adv2('shield_spikes_color'),
  aw_shield_round_barbarian: adv2('shield_round_barbarian'), kb_bow: adv2('bow_withString'), // (kb_: turned to lie as Fantasy Weapons' bows do, and held as they are)
  // Quaternius's Medieval Weapons, as qw_*.
  qw_sword: qw('sword'), qw_sword_2: qw('sword_2'), qw_sword_big: qw('sword_big'), qw_sword_golden: qw('sword_golden'), qw_claymore: qw('claymore'), qw_dagger: qw('dagger'), qw_dagger_2: qw('dagger_2'), qw_axe: qw('axe'), qw_axe_small: qw('axe_small'), qw_axe_double: qw('axe_double'), qw_hammer_small: qw('hammer_small'), qw_hammer_double: qw('hammer_double'), qw_spear: qw('spear'), qw_scythe: qw('scythe'), qw_bow_wooden: qw('bow_wooden'), qw_bow_wooden2: qw('bow_wooden2'), qw_bow_golden: qw('bow_golden'), qw_bow_evil: qw('bow_evil'), qw_shield_round: qw('shield_round'), qw_shield_round_2: qw('shield_round_2'), qw_shield_heater: qw('shield_heater'), qw_shield_heater_2: qw('shield_heater_2'), qw_shield_celtic_golden: qw('shield_celtic_golden'),
  hw_dirt_grave: hw('floor_dirt_grave'),
  // The swamp: reeds (rice), bamboo, berry bushes, mushrooms, palms, grass, flowers and a vine.
  ...crops('sw_reed', 'Rice', 4), ...crops('sw_bamboo', 'Bamboo', 4), ...crops('sw_bush', 'BushBerries', 4), ...crops('sw_mush', 'Mushroom', 4),
  ...crops('sw_palm', 'PalmTree', 4), ...crops('sw_grass', 'Grass', 4), ...crops('sw_flower', 'Flower', 4), sw_vine: crop('Pumpkin_Crop'),
  // Dressing from the Props MegaKit: crates, barrels and a weapon stand for camps, the cave's wall lanterns, an anvil
  // and chains, the crypt's cages, candle stands and chests, a banner, and a cauldron and pot for the swamp.
  mk_crate: mk('Crate_Wooden'), mk_barrel: mk('Barrel'), mk_weaponstand: mk('WeaponStand'), mk_lantern: mk('Lantern_Wall'), mk_anvil: mk('Anvil'),
  mk_chain: mk('Chain_Coil'), mk_cage: mk('Cage_Small'), mk_candles: mk('CandleStick_Stand'), mk_chest: mk('Chest_Wood'), mk_banner: mk('Banner_1'),
  mk_cauldron: mk('Cauldron'), mk_pot: mk('Pot_1'),
  // The forest's trees (Ultimate Nature Pack).
  // (Its oaks, pines and dead trees gave way to the Stylized Nature MegaKit's, `sz_*`, 2026-12-16.)
  ...nats('un_birch', 'BirchTree', 5), ...nats('un_willow', 'Willow', 5), un_willow_dead: nat('Willow_Dead_1'), un_stump: nat('TreeStump_Moss'), un_log: nat('WoodLog_Moss'),
  // The town you set out from (the Medieval Hexagon pack's buildings, from the zip on the models branch: `medieval_hexagon/`),
  // in each of its four roof colours, and its walls, gate (doors swung open), corner towers and clutter.
  ...Object.fromEntries(['blue', 'red', 'green', 'yellow'].flatMap(c => [
    ['home_A', 'home_a'], ['home_B', 'home_b'], ['tavern', 'tavern'], ['blacksmith', 'blacksmith'], ['church', 'church'], ['market', 'market'], ['well', 'well'], ['windmill', 'windmill'], ['tower_base', 'tower'], ['lumbermill', 'lumbermill'],
    ['barracks', 'barracks'], ['archeryrange', 'archery'], ['tower_B', 'watch'], ['tower_catapult', 'catapult'],
  ].map(([n, k]) => [`t_${k}_${c}`, town(`${c}/building_${n}_${c}`)]).concat([[`t_flag_${c}`, townDeco(`flag_${c}`)]]))),
  // The towns' houses, inn and watchtowers, put together from Quaternius's Medieval Village MegaKit (CC0; the glTF on the
  // `models` branch as medieval_village/) by scripts/blender/village.py: its GLBs (and the roof tiles in the towns' other
  // colours, v_roof_<colour>.png) on the `models` branch as mobs/village/: point VILLAGE at it.
  ...Object.fromEntries(['v_cottage', 'v_house', 'v_house_b', 'v_inn', 'v_tower'].map(k => [k, `${process.env.VILLAGE ?? 'village'}/${k}.glb`])),
  t_wall: town('neutral/wall_straight'), t_gate: town('neutral/wall_straight_gate'), t_gate_shut: town('neutral/wall_straight_gate'), t_fence: town('neutral/fence_wood_straight'), t_stage: town('neutral/building_stage_A'),
  t_barrel: townDeco('barrel'), t_crate: townDeco('crate_A_big'), t_crate_b: townDeco('crate_B_small'), t_sack: townDeco('sack'), t_bucket: townDeco('bucket_water'), t_lumber: townDeco('resource_lumber'), t_crates_long: townDeco('crate_long_A'), t_wheelbarrow: townDeco('wheelbarrow'), t_tent: townDeco('tent'), t_weaponrack: townDeco('weaponrack'), t_target: townDeco('target'), t_stage_b: town('neutral/building_stage_B'),
  // The snowfields: the same pack's snowy pines, oaks, birches, dead trees, rocks, bushes, a stump and a log.
  ...nats('sn_pine', 'PineTree_Snow', 5), sn_oak_1: nat('CommonTree_Snow_1'), sn_oak_3: nat('CommonTree_Snow_3'), sn_birch_1: nat('BirchTree_Snow_1'), sn_birch_2: nat('BirchTree_Snow_2'),
  sn_dead_1: nat('CommonTree_Dead_Snow_1'), sn_dead_3: nat('CommonTree_Dead_Snow_3'), ...nats('sn_rock', 'Rock_Snow', 4), ...nats('sn_bush', 'Bush_Snow', 2), sn_stump: nat('TreeStump_Snow'), sn_log: nat('WoodLog_Snow'),
  // The desert: cacti and dry grass (wheat).
  // The pirate cove: palms, rocks and sea cliffs, shacks, jetties, ships, bones and a pirate's clutter.
  pk_palm_1: pk('Environment_PalmTree_1'), pk_palm_2: pk('Environment_PalmTree_2'), pk_palm_3: pk('Environment_PalmTree_3'),
  ...Object.fromEntries([1, 2, 3, 4, 5].map(k => [`pk_rock_${k}`, pk(`Environment_Rock_${k}`)])), pk_cliff_2: pk('Environment_Cliff2'), pk_cliff_3: pk('Environment_Cliff3'), pk_cliff_4: pk('Environment_Cliff4'),
  pk_house_2: pk('Environment_House2'), pk_house_3: pk('Environment_House3'), pk_dock: pk('Environment_Dock'), pk_dock_broken: pk('Environment_Dock_Broken'), pk_dock_pole: pk('Environment_Dock_Pole'),
  pk_ship_large: pk('Ship_Large'), pk_ship_small: pk('Ship_Small'), pk_bones: pk('Environment_LargeBones'), pk_skulls: pk('Environment_Skulls'),
  pk_anchor: pk('Prop_Anchor'), pk_barrel: pk('Prop_Barrel'), pk_bomb: pk('Prop_Bomb'), pk_bucket: pk('Prop_Bucket'), pk_cannon: pk('Prop_Cannon'), pk_cannonball: pk('Prop_CannonBall'),
  pk_chest: pk('Prop_Chest_Closed'), pk_chest_gold: pk('Prop_Chest_Gold'), pk_coins: pk('Prop_Coins'), pk_goldbag: pk('Prop_GoldBag'), pk_skull: pk('Prop_Skull'),
  ...crops('ds_cactus', 'Cactus', 4), ds_cactus_5: crop('Cactus_Crop'), ...crops('ds_grass', 'Wheat', 4), hw_pumpkin: hw('pumpkin_orange_jackolantern'), hw_pine_o: hw('tree_pine_orange_medium'), hw_pine_y: hw('tree_pine_yellow_medium'),
};
// Quaternius's Stylized Nature MegaKit (CC0), on the `models` branch as stylized_nature/ (glTF): point STYLIZED at its
// glTF folder. Every model, as `sz_*`: the broadleaves, pines, dead trees and great twisted trees (the zones' trees,
// recoloured per zone by ui/world.ts's ALIAS), boulders, bushes, ferns, plants, flowers, grass, mushrooms, pebbles,
// path stones and fallen petals. SZ gives each its file and the size it's baked at (`k`: the trees cut down to the
// Ultimate Nature trees' size, so they take their places and scales).
const sz = n => `${process.env.STYLIZED ?? 'stylized_nature/glTF'}/${n}.gltf`;
const SZ = {
  ...Object.fromEntries([1, 2, 3, 4, 5].flatMap(k => [[`sz_oak_${k}`, ['CommonTree_' + k, 0.4]], [`sz_pine_${k}`, ['Pine_' + k, 0.4]], [`sz_dead_${k}`, ['DeadTree_' + k, 0.22]], [`sz_twisted_${k}`, ['TwistedTree_' + k, 0.4]]])),
  ...Object.fromEntries([1, 2, 3].map(k => [`sz_rock_${k}`, [`Rock_Medium_${k}`, 0.3]])), // (about the Forest Nature Pack's boulders' size, a metre across)
  ...Object.fromEntries([1, 2, 3].map(k => [`sz_drock_${k}`, [`Rock_Medium_${k}`, 0.3]])), // (the same in the pack's sandstone: Rocks_Desert_Diffuse)
  // (The undergrowth at about the Forest Nature Pack's size, half a metre or so; mushrooms, pebbles, petals and path stones nearer their own.)
  sz_bush: ['Bush_Common', 0.35], sz_bush_flowers: ['Bush_Common_Flowers', 0.35], sz_fern: ['Fern_1', 0.35], sz_clover_1: ['Clover_1', 0.35], sz_clover_2: ['Clover_2', 0.35],
  sz_flower_3: ['Flower_3_Group', 0.35], sz_flower_3s: ['Flower_3_Single', 0.35], sz_flower_4: ['Flower_4_Group', 0.35], sz_flower_4s: ['Flower_4_Single', 0.35],
  sz_grass_short: ['Grass_Common_Short', 0.35], sz_grass_tall: ['Grass_Common_Tall', 0.35], sz_wispy_short: ['Grass_Wispy_Short', 0.35], sz_wispy_tall: ['Grass_Wispy_Tall', 0.35],
  sz_mush: ['Mushroom_Common', 0.5], sz_shelf: ['Mushroom_Laetiporus', 0.5], sz_plant: ['Plant_1', 0.35], sz_plant_big: ['Plant_1_Big', 0.35], sz_plant_low: ['Plant_7', 0.35], sz_plant_low_big: ['Plant_7_Big', 0.35],
  ...Object.fromEntries([1, 2, 3, 4, 5].map(k => [`sz_pebble_r${k}`, [`Pebble_Round_${k}`, 1]])), ...Object.fromEntries([1, 2, 3, 4, 5, 6].map(k => [`sz_pebble_s${k}`, [`Pebble_Square_${k}`, 1]])),
  ...Object.fromEntries([1, 2, 3, 4, 5].map(k => [`sz_petal_${k}`, [`Petal_${k}`, 0.5]])),
  ...Object.fromEntries(['Round', 'Square'].flatMap(s => ['Small_1', 'Small_2', 'Small_3', 'Thin', 'Wide'].map(w => [`sz_path_${s[0].toLowerCase()}_${w.toLowerCase().replace('small_', 's')}`, [`RockPath_${s}_${w}`, 1]]))),
};
for (const [key, [file]] of Object.entries(SZ)) PROPS[key] = sz(file);
// Their leaves are cards in a white leaf texture (the `_C` ones are the same in one green), so a zone can tint them any
// colour: here each kind's own green. (Linear colours.)
const SZ_LEAF = { Leaves_NormalTree: ['Leaves_NormalTree.png', [0.16, 0.36, 0.03]], Leaves_Pine: ['Leaf_Pine.png', [0.05, 0.15, 0.02]], Leaves_TwistedTree: ['Leaves_TwistedTree.png', [0.1, 0.3, 0.025]] };
// The Forest Nature Pack: every model except the bare grass meshes and single-sided duplicates.
import { readdirSync } from 'node:fs';
const forestDir = `${FOREST}/KayKit_Forest_Nature_Pack_1.0_FREE/Assets/gltf`;
for (const f of readdirSync(forestDir)) {
  if (!f.endsWith('.gltf') || /_Mesh|Singlesided/i.test(f)) continue;
  PROPS[`f_${f.replace('_Color1.gltf', '').toLowerCase()}`] = `${forestDir}/${f}`;
}

const MODELS = {
  // The Knight, the Archer and the Mage: KayKit's, their heads reshaped by the shared head (scripts/blender/head.py,
  // which writes mobs/knight, mobs/rogue, mobs/rogue_hooded and mobs/mage): grounded faces, not KayKit's chibi ones.
  knight: {
    src: mob('knight'), drop: ['Badge_Shield', 'Rectangle_Shield', 'Spike_Shield'], // (his off-hand and two-handed swords stay, hidden: where gear's weapons go)
    // His plate, a set per class (scripts/blender/plate.py writes mobs/plate/plate_N.glb): each piece added as a node of
    // its own, plate<N>_<slot>, bound to his skin; the game shows the ones worn (src/ui/gearLook.ts).
    sets: 'plate',
    clips: ['Idle', 'Running_A', '1H_Melee_Attack_Slice_Diagonal', '1H_Melee_Attack_Slice_Horizontal', '1H_Melee_Attack_Chop',
      '1H_Melee_Attack_Stab', '2H_Melee_Attack_Chop', '2H_Melee_Attack_Spin', '2H_Melee_Attack_Slice', '2H_Melee_Attack_Stab', '2H_Melee_Idle',
      'Dualwield_Melee_Attack_Chop', 'Dualwield_Melee_Attack_Slice', 'Dualwield_Melee_Attack_Stab', 'Blocking', 'Block_Hit', 'Block_Attack', 'Dodge_Forward', 'Hit_A', 'Death_A', 'Cheer', 'Sit_Chair_Pose'], // (Sit_Chair_Pose: in the saddle)
  },
  // The Archer: the Rogue, her hood (from Rogue_Hooded) added as a head of its own, shown with a helm (gearLook.ts).
  // Her knife, off-hand knife and crossbows stay, hidden: where gear's weapons go.
  rogue: {
    src: mob('rogue'), hood: mob('rogue_hooded'), drop: ['Throwable'],
    sets: 'leather', // (her leather, a set per class: scripts/blender/leather.py, mobs/leather/leather_N.glb)
    clips: ['Idle', 'Running_A', '1H_Melee_Attack_Slice_Diagonal', '1H_Melee_Attack_Slice_Horizontal', '1H_Melee_Attack_Chop',
      '1H_Melee_Attack_Stab', 'Dualwield_Melee_Attack_Chop', 'Dualwield_Melee_Attack_Slice', 'Dualwield_Melee_Attack_Stab',
      '2H_Ranged_Shoot', '2H_Ranged_Aiming', '1H_Ranged_Shoot', 'Blocking', 'Block_Hit', 'Dodge_Forward', 'Hit_A', 'Death_A', 'Cheer', 'Sit_Chair_Pose'],
  },
  // The crypt's skeletons, rebuilt WoW-style in Blender on the Skeletons pack's rig (scripts/blender/skeleton*.py): the
  // bare Skeleton Rattler, the armoured Skeleton Warrior (also the Chieftain and his guards), the Archer and the Mage.
  minion: {
    src: mob('skeleton'),
    clips: ['Idle_Combat', 'Running_C', '1H_Melee_Attack_Slice_Diagonal', 'Hit_A', 'Hit_B', 'Death_C_Skeletons', 'Spawn_Ground_Skeletons', 'Skeletons_Inactive_Floor_Pose', 'Skeletons_Awaken_Floor'],
  },
  brute: {
    src: mob('skeleton_warrior'),
    clips: ['Idle_Combat', 'Walking_D_Skeletons', '1H_Melee_Attack_Jump_Chop', 'Hit_A', 'Block_Hit', 'Death_C_Skeletons', 'Spawn_Ground_Skeletons', 'Skeletons_Inactive_Floor_Pose', 'Skeletons_Awaken_Floor', 'Taunt'],
  },
  // The wolves: Quaternius's wolf rebuilt WoW-style (hackles, claws, fangs; scripts/blender/wolf.py); the red canyons'
  // Canyon Wolf is the same model in light brown, and the Silvermane Wolf in silver-white (TINTS in src/ui/models.ts).
  // The bear: a new smooth body grown on Quaternius's wolf rig, all its clips kept (scripts/blender/bear.py).
  // The haunted woods' worgs (a new smooth body on the wolf's rig, scripts/blender/worg.py) and worgen (a new smooth body
  // on KayKit's Barbarian rig, both roles from scripts/blender/worgen.py).
  // The haunted woods' plaguehounds (a new smooth body on the wolf's rig, scripts/blender/plaguehound.py): the Plaguelands' darkhounds.
  plaguehound: { src: mob('plaguehound'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  // Moonwood's felhound (a new smooth body on the wolf's rig, scripts/blender/felhound.py): parked by the satyrs' fel circle.
  felhound: { src: mob('felhound'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  worg: { src: mob('worg'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  worgen: { src: mob('worgen'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  worgencaster: { src: `${process.env.MOBS ?? 'mobs'}/worgen/worgencaster.glb`, clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The haunted woods' Mournveil banshees (KayKit's Rogue floating on a gown, scripts/blender/banshee.py wailer).
  // The crypt fiend: a new body on Quaternius's spider rig, the arms its front legs moved up (scripts/blender/cryptfiend.py).
  cryptfiend: { src: mob('cryptfiend'), clips: ['Cryptfiend_Idle', 'Cryptfiend_Walk', 'Cryptfiend_Attack', 'Cryptfiend_Hit', 'Cryptfiend_Death'] },
  // The gargoyle: a smooth new body on KayKit's Barbarian rig with bat's wings on new bones (scripts/blender/gargoyle.py).
  gargoyle: { src: mob('gargoyle'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  banshee: { src: mob('banshee'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  // Moonwood's Starfallen Apparition (a body of light on KayKit's hooded Rogue's rig drawn out tall: scripts/blender/apparition.py).
  // The Bound Voidwalker (a body of shadow on KayKit's Barbarian's rig, hunched, with a tail of smoke: scripts/blender/voidwalker.py).
  voidwalker: { src: mob('voidwalker'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  apparition: { src: mob('apparition'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  // The big cats: a new lean cat body on the wolf's rig (scripts/blender/bigcat.py), painted as the jungle's tiger; the
  // panther's navy-black atlas (panther) is swapped in for the panthers (TINTS in src/ui/models.ts).
  // Moonwood's hippogryphs: a raptor's front on a stag's hindquarters, on the dragon kit's winged-quadruped rig
  // (scripts/blender/hippogryph.py) with its five clips.
  hippogryph: { src: mob('hippogryph'), clips: ['Idle', 'Run', 'Bite', 'Hit', 'Death'] },
  // The harvest golems (scripts/blender/harvestgolem.py, both from one build): the Thresher and the Scarewatch.
  harvestgolem: { src: mob('harvestgolem'), clips: ['Idle', 'Walking_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  harvestwatcher: { src: `${process.env.MOBS ?? 'mobs'}/harvestgolem/harvestwatcher.glb`, clips: ['Idle', 'Walking_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  // The wild plains' maned Sunhide Lion: the big cat with a mane and a tail tuft (scripts/blender/lion.py on bigcat.blend).
  lion: { src: mob('lion'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  // The Sunhide Huntress: the lions' body without the mane (lion.py writes both; the lions' own head, domed with upright ears).
  lioness: { src: `${process.env.MOBS ?? 'mobs'}/lion/lioness.glb`, clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  // The wild plains' Sniggerjaw Hyena (scripts/blender/hyena.py): the big cats' road on the wolf's rig, lanky, spotted, crested.
  hyena: { src: mob('hyena'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  tiger: { src: mob('bigcat'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'], tints: ['panther'] },
  // (The haunted woods' Blightfur Grizzly: the bear's plagued atlas, bear-plagued, swapped in (TINTS); its sores and gashes by plaguekit.py.)
  bear: { src: mob('bear'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'], tints: ['bear-plagued'] },
  wolf: { src: mob('wolf'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'], tints: ['wolf-canyon', 'wolf-silvermane'] },
  // The cave's vermin.
  rat: { src: easy('Rat'), clips: ['Rat_Idle', 'Rat_Run', 'Rat_Attack', 'Rat_Jump', 'Rat_Death'] },
  // The swamp's creatures.
  wasp: { src: easy('Wasp'), clips: ['Wasp_Flying', 'Wasp_Attack', 'Wasp_Death'] },
  // The cave's bats (scripts/blender/bat.py): a bat on a rig of its own, always on the wing: huge membrane wings held
  // high, tall cupped ears, a pug snout and a gaping mouth of fangs, a dark mane; its pallid palette (bat-pallid)
  // swapped in for the pale nightwings (TINTS).
  bat: { src: mob('bat'), clips: ['Idle', 'Fly', 'Bite', 'Hit', 'Death'], tints: ['bat-pallid'] },
  // The snakes: bodies, rigs and clips of their own (scripts/blender/serpent.py adder|serpent).
  snake: { src: mob('adder'), clips: ['Adder_Idle', 'Adder_Slither', 'Adder_Strike', 'Adder_Hit', 'Adder_Death'] },
  serpent: { src: mob('serpent'), clips: ['Serpent_Idle', 'Serpent_Slither', 'Serpent_Strike', 'Serpent_Hit', 'Serpent_Death'] },
  frog: { src: easy('Frog'), clips: ['Frog_Idle', 'Frog_Jump', 'Frog_Attack', 'Frog_Death'] },
  // The spiders, on Quaternius's Easy Enemy spider rig (scripts/blender/spider.py): the Shadeweb Widow and the Thornleg Lurker.
  // The thunder lizard: a new smooth body on Quaternius's bull rig, its clips kept (scripts/blender/thunderlizard.py).
  thunderlizard: { src: mob('thunderlizard'), clips: ['Idle', 'Walk', 'Gallop', 'Attack_Headbutt', 'Idle_HitReact_Left', 'Death'] },
  // The kodo: a new smooth body on Quaternius's bull rig, its clips kept (scripts/blender/kodo.py).
  kodo: { src: mob('kodo'), clips: ['Idle', 'Walk', 'Gallop', 'Attack_Headbutt', 'Idle_HitReact_Left', 'Death'] },
  // The basilisk: a new six-legged body, neck, jaw and tail on the spider rig (scripts/blender/basilisk.py).
  basilisk: { src: mob('basilisk'), clips: ['Basilisk_Idle', 'Basilisk_Walk', 'Basilisk_Attack', 'Basilisk_Hit', 'Basilisk_Death'] },
  // The pirate cove's makrura (a new smooth lobster-man on KayKit's Barbarian rig, both roles from scripts/blender/makrura.py).
  makrura: { src: mob('makrura'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  makrurabrute: { src: `${process.env.MOBS ?? 'mobs'}/makrura/makrurabrute.glb`, clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The snapjaw turtle: a new body and spiked shell on the wolf rig (scripts/blender/turtle.py).
  turtle: { src: mob('turtle'), clips: ['Idle', 'Walk', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  // The crab: a new body on the spider rig (scripts/blender/crab.py).
  crab: { src: mob('crab'), clips: ['Crab_Idle', 'Crab_Walk', 'Crab_Attack', 'Crab_Hit', 'Crab_Death'] },
  // The scorpid: a new body and tail on the spider rig (scripts/blender/scorpid.py).
  // The crocolisk: a body, rig and clips of its own (scripts/blender/crocolisk.py, on the dragon kit).
  crocolisk: { src: mob('crocolisk'), clips: ['Idle', 'Run', 'Bite', 'Hit', 'Death'] },
  // The silithids: new bodies on the spider rig (scripts/blender/silithid.py drone|reaver) and the wasp rig (silithid_wasp.py).
  silithid: { src: mob('silithid'), clips: ['Silithid_Idle', 'Silithid_Walk', 'Silithid_Attack', 'Silithid_Hit', 'Silithid_Death'] },
  silithidreaver: { src: mob('silithidreaver'), clips: ['Reaver_Idle', 'Reaver_Walk', 'Reaver_Attack', 'Reaver_Hit', 'Reaver_Death'] },
  silithidwasp: { src: mob('silithidwasp'), clips: ['Stinger_Fly', 'Stinger_Attack', 'Stinger_Hit', 'Stinger_Death'] },
  scorpid: { src: mob('scorpid'), clips: ['Scorpid_Idle', 'Scorpid_Walk', 'Scorpid_Attack', 'Scorpid_Hit', 'Scorpid_Death'] },
  spider: { src: `${process.env.MOBS ?? 'mobs'}/spider/spider.glb`, clips: ['Spider_Idle', 'Spider_Walk', 'Spider_Attack', 'Spider_Jump', 'Spider_Death'] },
  spiderlurker: { src: `${process.env.MOBS ?? 'mobs'}/spider/spiderlurker.glb`, clips: ['Spider_Idle', 'Spider_Walk', 'Spider_Attack', 'Spider_Jump', 'Spider_Death'] },
  // From Quaternius's Ultimate Monsters: the desert's cactus creatures.
  // The forest's outlaws: the Redmask Cutthroat and Firebrand (scripts/blender/human.py, human_caster.py; the desert's
  // Dune Bandits are the cutthroat in sand colours, human-sand).
  woodbandit: { src: mob('human'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'], tints: ['human-sand'] },
  banditmage: { src: mob('human_caster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  crusader: { src: mob('crusader'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] }, // (scripts/blender/crusade.py)
  inquisitor: { src: mob('inquisitor'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  buccaneer: { src: mob('buccaneer'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] }, // (scripts/blender/pirate.py)
  magus: { src: mob('magus'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  ogre: { src: raw('big__Orc.gltf'), clips: ['Idle', 'Walk', 'Weapon', 'HitReact', 'Death'] },
  thornhulk: { src: raw('big__Cactoro.gltf'), clips: ['Idle', 'Walk', 'Punch', 'HitReact', 'Death'] },
  prickling: { src: raw('blob__Cactoro.gltf'), clips: ['Idle', 'Walk', 'Bite_Front', 'HitRecieve', 'Death'] },
  // The snowfields' creatures: snowlings (Ultimate Monsters' little yeti), ice wolves (the animals pack's husky), frost
  // raiders (the character pack's viking) and yetis.
  snowling: { src: raw('blob__Yeti.gltf'), clips: ['Idle', 'Walk', 'Bite_Front', 'HitRecieve', 'Death'] },
  // More of the wilds (Ultimate Monsters and the animals pack): wild stags on their own, the cave's oozes and mushnubs, the swamp's fishmen and the crypt's ghosts.
  // The newer areas' (Ultimate Monsters, the characters and the animals packs): the dragon peaks' whelps, drakes and
  // golems; the haunted woods' witches; the wild plains' bulls; the jungle's tribesmen, monkrooses, birbs
  // and armabees. Their bosses are these grown big.
  // The dragon peaks' fire elementals (scripts/blender/elemental.py fire|magma on KayKit's Barbarian rig; mobs/elemental on
  // the models branch): the Ember Elemental (type id golemling) and the Magma Behemoth (golem).
  golemling: { src: `${process.env.MOBS ?? 'mobs'}/elemental/ember.glb`, clips: ['Idle', 'Running_A', 'Unarmed_Melee_Attack_Punch_A', 'Hit_A', 'Death_A'] },
  // The red canyons' Rimrock Giant (a mountain giant): a smooth stone body on the Barbarian's rig (scripts/blender/giant.py).
  giant: { src: mob('giant'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  rockelemental: { src: `${process.env.MOBS ?? 'mobs'}/elemental/rockelemental.glb`, clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] }, // (the cave's: elemental.py earth)
  waterelemental: { src: `${process.env.MOBS ?? 'mobs'}/elemental/waterelemental.glb`, clips: ['Idle', 'Running_A', 'Unarmed_Melee_Attack_Punch_A', 'Hit_A', 'Death_A'] }, // (the cove's: elemental.py water)
  airelemental: { src: `${process.env.MOBS ?? 'mobs'}/elemental/airelemental.glb`, clips: ['Idle', 'Running_A', 'Unarmed_Melee_Attack_Punch_A', 'Hit_A', 'Death_A'] }, // (the desert's: elemental.py air)
  golem: { src: `${process.env.MOBS ?? 'mobs'}/elemental/magma.glb`, clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The Shardfall Infernal (scripts/blender/infernal.py: boulders held by fel fire on the Barbarian's rig; mobs/infernal on the models branch).
  infernal: { src: mob('infernal'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  witch: { src: raw('char__Witch.gltf'), clips: ['Idle', 'Run', 'Shoot_OneHanded', 'RecieveHit', 'Death'] },
  // The wild plains' boars (scripts/blender/boar.py on the pack's bull; mobs/boar on the models branch).
  // (The haunted woods' Blightback Swine: the boar's plagued atlas, boar-plagued, swapped in (TINTS).)
  boar: { src: mob('boar'), clips: ['Idle', 'Walk', 'Gallop', 'Attack_Headbutt', 'Idle_HitReact_Left', 'Death'], tints: ['boar-plagued'] },
  bull: { src: animal('Bull'), clips: ['Idle', 'Walk', 'Gallop', 'Attack_Headbutt', 'Idle_HitReact_Left', 'Death'] },
  // The wild plains' tallgrass striders (plainstriders; scripts/blender/strider.py on Quaternius's velociraptor rig, a
  // smooth new body; mobs/strider on the models branch).
  strider: { src: mob('strider'), clips: ['Idle', 'Run', 'Peck', 'Hit', 'Death'] },
  armabee: { src: raw('flying__Armabee.gltf'), clips: ['Flying_Idle', 'Fast_Flying', 'Headbutt', 'HitReact', 'Death'] },
  tribal: { src: raw('big__Tribal.gltf'), clips: ['Idle', 'Run', 'Weapon', 'HitReact', 'Death'] },
  monkroose: { src: raw('big__Monkroose.gltf'), clips: ['Idle', 'Run', 'Weapon', 'HitReact', 'Death'] },
  birb: { src: raw('big__Birb.gltf'), clips: ['Idle', 'Run', 'Weapon', 'HitReact', 'Death'] },
  fox: { src: animal('Fox'), clips: ['Idle', 'Walk', 'Gallop', 'Attack', 'Idle_HitReact_Left', 'Death'] },
  // Moonwood's stags, rebuilt WoW-style (scripts/blender/stag.py on the pack's stag rig; mobs/stag on the models branch).
  stag: { src: mob('stag'), clips: ['Idle', 'Walk', 'Gallop', 'Attack_Headbutt', 'Idle_HitReact_Left', 'Death'] },
  // The raptors (scripts/blender/raptor.py): Quaternius's velociraptor stood up and rebuilt the old world's way (a big
  // horned head with a gaping jaw, feathers, beads, wraps, sickle claws, stripes); violet for the red canyons, its
  // jungle palette (raptor-jungle) swapped in for the jungle's velociraptors (TINTS in src/ui/models.ts).
  // The gryphon (scripts/blender/gryphon.py): eagle before, lion behind, on a rig of its own with its own clips.
  gryphon: { src: mob('gryphon'), clips: ['Idle', 'Run', 'Strike', 'Hit', 'Death'] },
  // The desert's carrion birds (scripts/blender/vulture.py): a vulture on a rig of its own, hovering on huge wings, a bald
  // red head over a cream ruff, long banded legs; its roc palette (vulture-roc) swapped in for the rocs (TINTS).
  // The red canyons' wind serpents (scripts/blender/windserpent.py): an upright winged serpent on a rig of its own, a
  // crowned head, wings of big scale-feathers; the elders' lilac palette (windserpent-cloud) swapped in (TINTS).
  windserpent: { src: mob('windserpent'), clips: ['Idle', 'Fly', 'Bite', 'Breath', 'Hit', 'Death'], tints: ['windserpent-cloud'] },
  // The red canyons' chimaeras (scripts/blender/chimaera.py): two heads, a black mane, broad gold wings, a rig of its own.
  chimaera: { src: mob('chimaera'), clips: ['Idle', 'Fly', 'Bite', 'Hit', 'Death'] },
  // Moonwood's owls (scripts/blender/owl.py): the vulture's kind of bird rig, a smooth body grown from soft blobs, a big
  // round head with a pale face, glowing eyes, white brows, an amber beak, snowy barred plumage (one type, Steve 2026-12-15).
  // Moonwood's faerie dragons (scripts/blender/faeriedragon.py): a little lizard on butterfly wings, its own rig, always
  // on the wing.
  faerie: { src: mob('faerie'), clips: ['Idle', 'Fly', 'Bite', 'Cast', 'Hit', 'Death'] },
  owl: { src: mob('owl'), clips: ['Idle', 'Fly', 'Rake', 'Hit', 'Death'] },
  // The jungle's pterrordaxes (scripts/blender/pterrordax.py): a pterrordax on a rig of its own, always on the wing:
  // great tan membrane wings on one long finger, a long toothy beak gaping, a tall swept-back crest; one type, orange.
  pterrordax: { src: mob('pterrordax'), clips: ['Idle', 'Fly', 'Bite', 'Hit', 'Death'] },
  // The red canyons' chimaeras (scripts/blender/chimaera.py): two heads, a black mane, broad gold wings, a rig of its own.
  chimaera: { src: mob('chimaera'), clips: ['Idle', 'Fly', 'Bite', 'Hit', 'Death'] },
  vulture: { src: mob('vulture'), clips: ['Idle', 'Fly', 'Rake', 'Hit', 'Death'], tints: ['vulture-roc'] },
  raptor: { src: mob('raptor'), clips: ['Idle', 'Run', 'Bite', 'Hit', 'Death'], tints: ['raptor-jungle'] },
  // The jungle's devilsaur (scripts/blender/devilsaur.py): Quaternius's T-rex reared up and rebuilt the old world's
  // way (a huge sculpted head on a new Jaw bone, bone spikes down the spine, orange with black tiger stripes). Kept
  // under the trex key the jungle's camps already use.
  trex: { src: mob('devilsaur'), clips: ['Idle', 'Run', 'Bite', 'Hit', 'Death'] },
  // The swamp's oozes (scripts/blender/ooze.py): a skull-crowned mound on a rig of its own; the Tar Ooze is its atlas in black.
  // The carrion grubs (scripts/blender/grub.py): a fat segmented maggot on a rig of its own; the Charnel Devourer is its
  // atlas in amber, drawn bigger.
  grub: { src: mob('grub'), clips: ['Idle', 'Crawl', 'Bite', 'Hit', 'Death'], tints: ['grub-devourer'] },
  ooze: { src: mob('ooze'), clips: ['Idle', 'Walk', 'Slam', 'Hit', 'Death'], tints: ['ooze-tar'] },
  spikeooze: { src: raw('blob__GreenSpikyBlob.gltf'), clips: ['Idle', 'Walk', 'Bite_Front', 'HitRecieve', 'Death'] },
  mushnub: { src: raw('blob__Mushnub.gltf'), clips: ['Idle', 'Walk', 'Bite_Front', 'HitRecieve', 'Death'] },
  mushbrute: { src: raw('blob__Mushnub_Evolved.gltf'), clips: ['Idle', 'Walk', 'Bite_Front', 'HitRecieve', 'Death'] },
  mirefin: { src: raw('big__Fish.gltf'), clips: ['Idle', 'Run', 'Weapon', 'HitReact', 'Death'] },
  ghost: { src: raw('flying__Ghost.gltf'), clips: ['Flying_Idle', 'Fast_Flying', 'Punch', 'HitReact', 'Death'] },
  wraith: { src: raw('flying__Ghost_Skull.gltf'), clips: ['Flying_Idle', 'Fast_Flying', 'Headbutt', 'HitReact', 'Death'] },
  // The warrior's horse (the animals pack's), mounted after a few seconds' running.
  horse: { src: animal('Horse'), clips: ['Idle', 'Walk', 'Gallop'] },
  raider: { src: raw('char__Viking_Male.gltf'), clips: ['Idle', 'Run', 'SwordSlash', 'RecieveHit', 'Death'] },
  // The Rimehorn Yeti: a new smooth body on KayKit's Barbarian rig, every clip kept (scripts/blender/yeti.py).
  // The jungle's Mosscrest Gorilla and Silverback: a new smooth body on KayKit's Barbarian rig (scripts/blender/gorilla.py).
  gorilla: { src: mob('gorilla'), clips: ['Unarmed_Idle', 'Running_A', 'Unarmed_Melee_Attack_Punch_A', 'Hit_A', 'Death_A'] },
  silverback: { src: mob('silverback'), clips: ['Unarmed_Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  yeti: { src: mob('yeti'), clips: ['Idle', 'Walking_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // Each area's boss (from Ultimate Monsters): the cave's Sporeking, the swamp's Bog Tyrant, the desert's Sand Reaver and
  // the snowfields' Rime Fiend. (The forest's Chieftain and the crypt's Lich are the skeleton warrior and mage, grown.)
  sporeking: { src: raw('big__MushroomKing.gltf'), clips: ['Idle', 'Walk', 'Weapon', 'HitReact', 'Death'] },
  bogtyrant: { src: raw('big__Frog.gltf'), clips: ['Idle', 'Walk', 'Punch', 'HitReact', 'Death'] },
  sandreaver: { src: raw('big__Ninja.gltf'), clips: ['Idle', 'Run', 'Weapon', 'HitReact', 'Death'] },
  rimefiend: { src: raw('big__BlueDemon.gltf'), clips: ['Idle', 'Walk', 'Weapon', 'HitReact', 'Death'] },
  // The town's folk (Quaternius's characters): loaded when a run starts, standing about, chatting and walking the
  // streets, and a guard by the gate.
  ...Object.fromEntries([['v_chef', 'Chef_Male'], ['v_lady', 'OldClassy_Female'], ['v_workwoman', 'Worker_Female'],
    ['v_woman', 'Casual_Female'], ['v_lass', 'Casual2_Female']].map(([k, n]) => [k, { src: raw(`char__${n}.gltf`), clips: ['Idle', 'Walk', 'Victory'] }])),
  // The men of the town and the city guard: outfits put together from Quaternius's Ultimate Modular Men (CC0; models
  // branch modular_men/) by scripts/blender/modmen.py, medieval colours, the pack's own rig and clips.
  ...Object.fromEntries(['farmer', 'labourer', 'traveller', 'elder', 'townsman', 'lad', 'smith', 'guard'].map(n => [`mm_${n}`, { src: mob(`mm_${n}`), clips: ['Idle', 'Walk'] }])),
  // The dragon peaks' harpies: KayKit's Rogue rebuilt in Blender with wings, crest, tail and talons (scripts/blender/harpy.py).
  // The pirate cove's (the Pirate Kit's characters, each with the weapon it comes with): corsairs (Anne, a double axe),
  // finbacks (Sharky), reef brutes (Mako), drowned sailors and headless gunners (its two skeletons), the sea tentacle,
  // and Captain Redbrine (Captain Barbarossa, his parrot on his shoulder), grown big as the boss.
  ...Object.fromEntries([['corsair', 'Anne'], ['finback', 'Sharky'], ['jawbrute', 'Mako'], ['drowned', 'Skeleton'], ['gunner', 'Skeleton_Headless'], ['redgale', 'Captain_Barbarossa']]
    .map(([k, n]) => [k, { src: pk(`Characters_${n}`), clips: ['Idle', 'Run', 'Sword', 'Punch', 'HitReact', 'Death'], simplify: 0.5 }])),
  tentacle: { src: pk('Characters_Tentacle'), clips: ['Tentacle_Idle', 'Tentacle_Attack', 'Tentacle_Poke'] },
  // The dragon peaks' dragons, built in Blender from new geometry on a rig of their own (scripts/blender/dragonkit.py:
  // whelp.py, drake.py, dragon.py), with their own clips; the dragon is the Ember Wyrm. And the drakonid: KayKit's
  // Barbarian rebuilt with a dragon's head, a crest of horns, gold pauldrons, a tail and a glaive (drakonid.py).
  ...Object.fromEntries([['whelp', 'whelp'], ['drake', 'drake'], ['wyrm', 'dragon']].map(([k, n]) => [k, { src: mob(n), clips: ['Idle', 'Run', 'Bite', 'Hit', 'Death'] }])),
  // Gloomwood's gnolls: KayKit's Barbarian rebuilt in Blender with a hyena's head, a mane and a hump, hunched
  // (scripts/blender/gnoll.py); the Spirithowler and Mauler built on him (gnoll_mystic.py, gnoll_brute.py).
  // Gloomwood's orc warbands (scripts/blender/orc.py and orc_caster.py): the Orc Grunt (axe and shield) and the Orc
  // Doomcaller (the warlock: robe, skull staff, shadow bolts).
  orc: { src: mob('orc'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  orccaster: { src: mob('orc_caster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // Moonwood's night elves: KayKit's Rogue (the Nightwood Sentinel) and hooded Rogue (the Nightwood Druid) rebuilt in Blender with
  // long ears, violet skin and their kit (scripts/blender/nightelf.py, nightelf_druid.py).
  nightelf: { src: mob('nightelf'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Slice_Diagonal', 'Hit_A', 'Death_A'] },
  nightelfdruid: { src: mob('nightelfdruid'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // Moonwood's furbolgs: hunched bear-folk on KayKit's Barbarian, a club for the Ravager, a totem staff with a green
  // crystal for the Totemcaller (scripts/blender/furbolg.py builds both).
  // Moonwood's Grovewild dryads: KayKit's Rogue from the waist up on a fawn's body (scripts/blender/dryad.py); the
  // Thornguard's moss palette (dryad-moss) swapped in for hers (TINTS in src/ui/models.ts).
  dryad: { src: mob('dryad'), clips: ['Idle', 'Running_A', 'Throw', '1H_Melee_Attack_Stab', 'Hit_A', 'Death_A'], tints: ['dryad-moss'] },
  // Moonwood's Shadehorn satyrs: goat legs, ibex horns and claws on KayKit's Barbarian (scripts/blender/satyr.py builds
  // all three roles).
  // The succubus (the Shadowlash Temptress): KayKit's Rogue with bat wings, horns, hooves, a tail and a whip, the wings',
  // tail's and lash's motion keyed into her clips (scripts/blender/succubus.py).
  // The felguard (the Felsworn Legionnaire): KayKit's Barbarian as a horned blue demon in blood-red plate, with back
  // spines and a great glaive (scripts/blender/felguard.py).
  // The dreadlord (the Duskmantle Dreadlord): KayKit's Barbarian as a nathrezim, bat wings on new bones keyed into
  // his clips, swept horns, dark teal plate, goat legs, long claws (scripts/blender/dreadlord.py).
  dreadlord: { src: mob('dreadlord'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  felguard: { src: mob('felguard'), clips: ['2H_Melee_Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  succubus: { src: mob('succubus'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Slice_Diagonal', 'Hit_A', 'Death_A'] },
  satyr: { src: mob('satyr'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  // The moonkin: a smooth new body on KayKit's Barbarian rig (scripts/blender/moonkin.py), both roles from one script.
  moonkin: { src: `${process.env.MOBS ?? 'mobs'}/moonkin/moonkin.glb`, clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'], tints: ['moonkin-owlbeast'] }, // (and the Highland Owlbeast's red-and-black atlas)
  moonkincaster: { src: `${process.env.MOBS ?? 'mobs'}/moonkin/moonkincaster.glb`, clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The Cackling Imp: the Barbarian's rig, a head, horns, ears, claws, a fur kilt, a tail and fire of its own (scripts/blender/imp.py).
  imp: { src: mob('imp'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  satyrcaster: { src: mob('satyrcaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  pactwarlock: { src: mob('pact_warlock'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  pactenforcer: { src: mob('pact_enforcer'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  satyrrogue: { src: mob('satyrrogue'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Stab', 'Hit_A', 'Death_A'] },
  furbolg: { src: mob('furbolg'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  furbolgshaman: { src: mob('furbolgshaman'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The crypt's and the haunted woods' dead: the zombie (Mouldering Dead), KayKit's Barbarian with the Knight's bare head,
  // rotted, and the Skeletons pack's shamble (scripts/blender/zombie.py); the ghoul (Gravegnaw Ghoul), the Barbarian
  // rebuilt gaunt and hunched with a head of his own, an underbite, long claws (scripts/blender/ghoul.py).
  zombie: { src: mob('zombie'), clips: ['Idle', 'Walking_D_Skeletons', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The abominations (scripts/blender/abomination.py, both from one build): the Gutstitch Butcher (cleaver, hook, a third
  // arm) and the Gutstitch Spewer (bile).
  // The Mossrot Shambler (scripts/blender/mossflayer.py on the troll's build): a risen troll of the Mossrot tribe.
  mossflayer: { src: mob('mossflayer'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  abomination: { src: mob('abomination'), clips: ['Idle', 'Walking_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  abomspewer: { src: `${process.env.MOBS ?? 'mobs'}/abomination/abomspewer.glb`, clips: ['Idle', 'Walking_A', 'Throw', 'Hit_A', 'Death_A'] },
  ghoul: { src: mob('ghoul'), clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Slice', 'Hit_A', 'Death_A'] },
  // The snowfields' leper gnomes: KayKit's Barbarian rebuilt in Blender, small and sickly green, with goggles, huge
  // ears and a spanner (scripts/blender/gnome.py); the Sparkwright built on him (gnome_caster.py).
  gnome: { src: mob('gnome'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  sparkwright: { src: mob('sparkwright'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  radguard: { src: mob('radguard'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Slice_Diagonal', 'Hit_A', 'Death_A'] }, // (the radguard: gnome_defender.py)
  gnoll: { src: mob('gnoll'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  gnollmystic: { src: mob('gnoll_mystic'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The haunted woods' deathless: the risen dead on KayKit's rig, one script for all three (scripts/blender/forsaken.py):
  // the warden (the Knight, helmed, a cleaver), the plaguebrewer (the Mage's robe let down, a hood, vials, a flask to throw)
  // and the deathstalker (the Rogue, hooded, two daggers). Their eyes, vials and flask glow (materials whose names end _glow).
  gravewarden: { src: `${process.env.MOBS ?? 'mobs'}/forsaken/gravewarden.glb`, clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  deathstalker: { src: `${process.env.MOBS ?? 'mobs'}/forsaken/deathstalker.glb`, clips: ['Idle', 'Running_A', 'Dualwield_Melee_Attack_Stab', 'Hit_A', 'Death_A'] },
  plaguebrewer: { src: `${process.env.MOBS ?? 'mobs'}/forsaken/plaguebrewer.glb`, clips: ['Idle', 'Running_A', 'Throw', 'Hit_A', 'Death_A'] },
  // The Blightsworn Necromancer (scripts/blender/necromancer.py): the Mage in a black robe to the ground, a tall pointed hat,
  // the Knight's head, a high collar, spiked pauldrons and a staff with a glowing green crystal (necromancer_glow).
  necromancer: { src: mob('necromancer'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  gnollbrute: { src: mob('gnoll_brute'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  drakonid: { src: mob('drakonid'), clips: ['2H_Melee_Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The drakonids' caster, the same script with `caster`: a hood, a tabard and a staff with a burning orb.
  drakonidcaster: { src: mob('drakonidcaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The Embervein dwarves (scripts/blender/dwarf.py on KayKit's Barbarian, and dwarf_caster.py on its .blend).
  ironguard: { src: `${process.env.MOBS ?? 'mobs'}/dwarf/ironguard.glb`, clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  firebinder: { src: `${process.env.MOBS ?? 'mobs'}/dwarf/firebinder.glb`, clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  harpy: { src: mob('harpy'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The pirate cove's naga: KayKit's Knight rebuilt in Blender on a serpent's tail, with fins, shell pauldrons and a
  // trident (scripts/blender/naga.py); the tail sways on bones of its own, keyed into these clips.
  // The swamp's murlocs: KayKit's Rogue rig under a frog-fish body of their own, hunched, with a fishing spear
  // (scripts/blender/murloc.py); their caster, the Tideseer, built on it with a clam-topped staff (murloc_caster.py).
  murloc: { src: mob('murloc'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Stab', 'Hit_A', 'Death_A'] },
  tideseer: { src: mob('murloc_caster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The wild plains' centaurs: KayKit's Barbarian from the waist up on a horse's body of its own, its legs on new bones
  // keyed into these clips (scripts/blender/centaur.py).
  centaur: { src: mob('centaur'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // Their caster, the windseer: the Rogue from the waist up on the same horse, a staff with a storm orb (centaur_caster.py).
  centaurcaster: { src: mob('centaur_caster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // Their brute, the ironhoof: red cap, cuirass, peytral and shin plates and a great warhammer (centaur_mauler.py).
  centaurbrute: { src: mob('centaur_mauler'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The cave's kobolds: KayKit's Rogue rebuilt in Blender with a rat's head, a candle on it, a tail and a pickaxe,
  // hunched (scripts/blender/kobold.py).
  kobold: { src: mob('kobold'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The kobolds' caster, built on the kobold (scripts/blender/kobold_geomancer.py): a staff with a glowing crystal.
  // The cave's troggs (scripts/blender/trogg.py) and their geomancer built on him (trogg_caster.py).
  trogg: { src: mob('trogg'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  troggcaster: { src: mob('troggcaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  rockcaller: { src: mob('kobold_geomancer'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The wild plains' quillbacks: KayKit's Barbarian rebuilt in Blender as a hunched boar-folk brute with a crest of
  // quills, tusks, hooves and a thorn club (scripts/blender/quilboar.py), and their earthcaller in a red robe with a
  // glowing staff, built on him (scripts/blender/quilboar_caster.py).
  // The Blackmane tauren (Classic's hostile Grimtotem): charcoal-furred bull-folk with a bone-white painted face, great
  // horns, dreadlocks and a painted totem maul (scripts/blender/tauren.py), and their spiritcaller in a green robe with a
  // horned-skull staff and a storm orb, built on him (scripts/blender/tauren_caster.py).
  tauren: { src: mob('tauren'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  taurencaster: { src: mob('taurencaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  quilboar: { src: mob('quilboar'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  earthcaller: { src: mob('earthcaller'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  naga: { src: mob('naga'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Stab', 'Hit_A', 'Death_A'] },
  // The naga's casters: the Naga with a staff and orbs, a fin hood and a kelp skirt (scripts/blender/naga_caster.py,
  // run on naga.blend); its orbs glow (a material whose name ends _glow).
  // The harpies' casters: the Harpy in storm violet with a crown of plumes and glowing sparks (scripts/blender/harpy_caster.py,
  // run on harpy.blend; the sparks and charm a material whose name ends _glow).
  // The trolls: KayKit's Barbarian rig and clips, lanky and hunched, a troll's head of their own (scripts/blender/troll.py,
  // which writes all three roles from one body): the headhunter with a spear, the axe thrower, the witch doctor with a
  // mask and a staff whose charm glows. One atlas for all three; the forest and sand tribes' atlases are written beside
  // the models as webp and swapped in by the game (TINTS in src/ui/models.ts).
  troll: { src: mob('troll'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Stab', 'Hit_A', 'Death_A'], tints: ['troll-forest', 'troll-sand', 'troll-moss', 'troll-ice'] },
  trollaxe: { src: `${process.env.MOBS ?? 'mobs'}/troll/trollaxe.glb`, clips: ['Idle', 'Running_A', 'Throw', 'Hit_A', 'Death_A'] },
  // The ogres (scripts/blender/ogre.py, both from one build): the Bruiser and the two-headed Twinmage.
  ogre: { src: mob('ogre'), clips: ['Idle', 'Walking_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  ogremage: { src: `${process.env.MOBS ?? 'mobs'}/ogre/ogremage.glb`, clips: ['Idle', 'Walking_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  trollhexer: { src: `${process.env.MOBS ?? 'mobs'}/troll/trollhexer.glb`, clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  harpycaster: { src: mob('harpycaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  nagacaster: { src: mob('nagacaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The jungle's dinosaurs. They come out of FBX2glTF part metal and near black: matte, and coloured afresh by their
  // materials' names (each a little its own: a purple-frilled triceratops). (The
  // apatosaurus's death clip is named the stegosaurus's in the pack: renamed.)
  ...Object.fromEntries([['triceratops', 'Triceratops'], ['stegosaurus', 'Stegosaurus'], ['parasaurolophus', 'Parasaurolophus'], ['apatosaurus', 'Apatosaurus']]
    .map(([k, n, file]) => [k, { src: dino(file ?? n), clips: ['Idle', k === 'apatosaurus' ? 'Walk' : 'Run', 'Attack', 'Death'].map(c => `${n}_${c}`), matte: true,
      recolour: { ...DINO_COLOURS, ...DINO_OWN[k] }, rename: k === 'apatosaurus' ? { Stegosaurus_Death: 'Apatosaurus_Death' } : undefined }])),
  // The goblins (scripts/blender/goblin.py, goblin_caster.py, goblin_bruiser.py): KayKit's Barbarian rebuilt in Blender
  // as a big-eared, hook-nosed goblin prospector with a pickaxe, his fireslinger (a fireball in hand, goggles, bombs) and
  // his bruiser (iron pauldrons and breastplate, a spiked mace and a buckler).
  goblin: { src: mob('goblin'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  goblincaster: { src: mob('goblin_caster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The jungle's tar beasts (scripts/blender/tarbeast.py, Un'Goro's tar beast on the Barbarian's rig; a spare bog-beast atlas).
  // The moss flayer (tarbeast.py with FORM=flayer: the bog beast plated in crimson bark), Gloomwood's groves.
  bogbeast: { src: mob('bogbeast'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  tarbeast: { src: mob('tarbeast'), clips: ['Idle', 'Running_A', '2H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // Gloomwood's treants (scripts/blender/treant.py stomper|tangler, a walking tree on the Barbarian's rig).
  treant: { src: mob('treant'), clips: ['Idle', 'Running_A', 'Unarmed_Melee_Attack_Punch_A', 'Hit_A', 'Death_A'] },
  treantcaster: { src: mob('treantcaster'), clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Hit_A', 'Death_A'] },
  // The goblin shredder (scripts/blender/shredder.py): a logging walker on the Barbarian's rig, the saw on its right arm.
  shredder: { src: mob('shredder'), clips: ['Idle', 'Walking_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  hobgoblin: { src: mob('goblin_bruiser'), clips: ['Idle', 'Running_A', '1H_Melee_Attack_Chop', 'Hit_A', 'Death_A'] },
  // The Mage: KayKit's Mage, her staff and wand kept (hidden: gear shows the one she fights with, gearLook.ts).
  mage: {
    src: mob('mage'), drop: ['Spellbook', 'Spellbook_open'],
    sets: 'cloth', // (her cloth, a set per class: scripts/blender/cloth.py, mobs/cloth/cloth_N.glb)
    clips: ['Idle', 'Running_A', 'Spellcast_Shoot', 'Spellcast_Raise', 'Spellcast_Long', 'Blocking', 'Block_Hit', 'Dodge_Forward', 'Hit_A', 'Death_A', 'Cheer', 'Sit_Chair_Pose'], // (Sit_Chair_Pose: in the saddle)
  },
  archer: { src: mob('skeleton_archer'), clips: ['Idle_Combat', 'Running_C', '1H_Ranged_Shoot', 'Hit_A', 'Death_C_Skeletons', 'Spawn_Ground_Skeletons', 'Skeletons_Inactive_Floor_Pose', 'Skeletons_Awaken_Floor'] },
  skelmage: { src: mob('skeleton_mage'), clips: ['Idle_Combat', 'Running_C', 'Spellcast_Shoot', 'Hit_A', 'Death_C_Skeletons', 'Spawn_Ground_Skeletons', 'Skeletons_Inactive_Floor_Pose', 'Skeletons_Awaken_Floor'] },
  crossbow: { src: skelAsset('Skeleton_Crossbow'), clips: [] },
  staff: { src: skelAsset('Skeleton_Staff'), clips: [] },
  arrow: { src: skelAsset('Skeleton_Arrow'), clips: [] },
  // Weapons, attached to a hand bone in the game.
  blade: { src: skelAsset('Skeleton_Blade'), clips: [] },
  axe: { src: skelAsset('Skeleton_Axe'), clips: [] },
};

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const only = process.argv.slice(8);
import { existsSync, mkdirSync } from 'node:fs';
mkdirSync('public/models/props', { recursive: true });
for (const [key, src] of Object.entries(PROPS)) {
  if (only.length && !only.includes(key) && !only.includes('props')) continue; // `props` builds all scenery
  if (!existsSync(src)) throw new Error(`${key}: ${src} not found`);
  const doc = await io.read(src);
  for (const a of doc.getRoot().listAnimations()) a.dispose();
  // The town gate's doors stand open (swung in, a little past square), so the way out reads at a glance.
  if (key === 't_gate') for (const n of doc.getRoot().listNodes()) {
    const s = /door_left/.test(n.getName()) ? 1 : /door_right/.test(n.getName()) ? -1 : 0, a = s * 1.9 / 2;
    if (s) n.setRotation([0, Math.sin(a), 0, Math.cos(a)]);
  }
  // Adventurers 2.0's bow stands along Z: turned a quarter about Y to lie along X, as Fantasy Weapons' bows.
  if (key === 'kb_bow') for (const sc of doc.getRoot().listScenes()) {
    const pivot = doc.createNode('turn').setRotation([0, -Math.SQRT1_2, 0, Math.SQRT1_2]);
    for (const n of sc.listChildren()) { sc.removeChild(n); pivot.addChild(n); }
    sc.addChild(pivot);
  }
  // The FBX-converted nature models come out part metal (dull and dark under our light): matte, a little brighter.
  // Their leaves made a touch greener (closer to the KayKit trees beside them), and their meshes simplified to about half
  // (1,600–2,900 triangles a tree is a lot for a phone with a forest of them).
  if (key.startsWith('un_') || key.startsWith('sn_')) {
    for (const m of doc.getRoot().listMaterials()) {
      m.setMetallicFactor(0); m.setRoughnessFactor(0.95);
      const [r, g, b, a] = m.getBaseColorFactor(), leaf = /green/i.test(m.getName());
      // (The snowy ones' snow comes out a dull lilac: made white with a cold tint; their needles a deep evergreen.)
      if (key.startsWith('sn_')) { m.setBaseColorFactor(/snow/i.test(m.getName()) ? [0.86, 0.9, 0.97, a] : leaf ? [r * 1.1, g * 1.4, b * 1.2, a] : [Math.min(1, r * 1.5), Math.min(1, g * 1.5), Math.min(1, b * 1.5), a]); continue; }
      m.setBaseColorFactor(leaf ? [Math.min(1, r * 1.3), Math.min(1, g * 2.1), Math.min(1, b * 1.2), a] : [Math.min(1, r * 1.35), Math.min(1, g * 1.35), Math.min(1, b * 1.35), a]);
    }
    // (Faceted models split every corner by its normal, so nothing would merge: the normals go, the game draws them
    // flat-shaded, and the shared corners can then be simplified.)
    for (const mesh of doc.getRoot().listMeshes()) for (const prim of mesh.listPrimitives()) prim.setAttribute('NORMAL', null);
    await MeshoptSimplifier.ready;
    await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0.45, error: 0.015 }));
  }
  // The Stylized Nature MegaKit's: no normal maps (too heavy for a phone), the leaves in their white texture tinted
  // each kind's green, vertex colours only on the bark (its shading; elsewhere they're wind masks), the bark simplified
  // to a fifth or so (a tree's trunk and boughs were 1,700–7,200 triangles; its leaf cards stay as made), the path stones
  // and mushrooms to a quarter, and the whole
  // baked at its size (SZ).
  if (key.startsWith('sz_')) {
    const root = doc.getRoot(), dir = PROPS[key].replace(/[^/]*$/, '');
    for (const m of root.listMaterials()) {
      m.setNormalTexture(null); m.setMetallicFactor(0); m.setRoughnessFactor(0.95);
      const leaf = SZ_LEAF[m.getName()];
      if (key.startsWith('sz_drock') && m.getName() === 'Rocks') m.getBaseColorTexture().setImage(readFileSync(dir + 'Rocks_Desert_Diffuse.png')).setURI('Rocks_Desert_Diffuse.png');
      // (The dead trees' bark is near black: lightened to a weathered grey, so each zone can tint it.)
      if (m.getName() === 'Bark_DeadTree') { const tex = m.getBaseColorTexture(); tex.setImage(await sharp(tex.getImage()).modulate({ brightness: 2.3 }).png().toBuffer()); }
      if (leaf) {
        const tex = m.getBaseColorTexture();
        tex.setImage(readFileSync(dir + leaf[0])).setURI(leaf[0]);
        m.setBaseColorFactor([...leaf[1], 1]);
      }
    }
    await MeshoptSimplifier.ready;
    for (const mesh of root.listMeshes()) for (const prim of mesh.listPrimitives()) {
      if (/^(Bark|PathRocks)/.test(prim.getMaterial()?.getName() ?? '')) prim.setAttribute('NORMAL', null); // (flat-shaded, as the other packs' trunks and stones: and their corners can merge)
      else prim.setAttribute('COLOR_0', null);
    }
    await doc.transform(weld());
    for (const mesh of root.listMeshes()) for (const prim of mesh.listPrimitives()) {
      const bark = /^Bark/.test(prim.getMaterial()?.getName() ?? '');
      const tris = (prim.getIndices()?.getCount() ?? 0) / 3;
      // (Anything solid: the bark, and the path stones and mushrooms, 600–3,500 triangles for a few flat stones.)
      // (A pine's trunk hardly shows under its boughs: cut hardest.)
      const ratio = !bark ? 0.25 : /^sz_pine/.test(key) ? 0.14 : /^sz_dead/.test(key) ? 0.25 : 0.18;
      if ((bark || prim.getMaterial()?.getAlphaMode() !== 'MASK') && tris > 400) simplifyPrimitive(prim, { simplifier: MeshoptSimplifier, ratio, error: bark ? 0.05 : 0.02 });
    }
    // The broadleaves' and great trees' crowns thinned: every other card or so left out and the rest grown to fill the
    // gaps, so a crown reads the same for half the cards (a wood of them is a lot of cards for a phone to sort through).
    const thin = /^sz_oak/.test(key) ? [0.5, 1.28] : /^sz_twisted/.test(key) ? [0.42, 1.35] : /^sz_pine/.test(key) ? [0.75, 1.12] : null;
    if (thin) for (const mesh of root.listMeshes()) for (const prim of mesh.listPrimitives()) {
      if (!SZ_LEAF[prim.getMaterial()?.getName()]) continue;
      const ix = prim.getIndices(), idx = ix.getArray(), pos = prim.getAttribute('POSITION'), par = new Int32Array(pos.getCount()).map((_, i) => i);
      const find = i => { while (par[i] !== i) i = par[i] = par[par[i]]; return i; };
      for (let t = 0; t < idx.length; t += 3) { const a = find(idx[t]); par[find(idx[t + 1])] = a; par[find(idx[t + 2])] = a; }
      const cards = new Map(); // (a card: its corners and triangles)
      for (let t = 0; t < idx.length; t += 3) { const r = find(idx[t]); if (!cards.has(r)) cards.set(r, { tris: [], verts: new Set() }); const c = cards.get(r); c.tris.push(t); for (let j = 0; j < 3; j++) c.verts.add(idx[t + j]); }
      const keep = [], v = [0, 0, 0];
      let n = 0;
      for (const c of cards.values()) {
        if (((n++ * 0.618034) % 1) >= thin[0]) continue; // (evenly through the crown, the same every build)
        const mid = [0, 0, 0];
        for (const i of c.verts) { pos.getElement(i, v); for (let j = 0; j < 3; j++) mid[j] += v[j] / c.verts.size; }
        for (const i of c.verts) { pos.getElement(i, v); pos.setElement(i, v.map((x, j) => mid[j] + (x - mid[j]) * thin[1])); }
        for (const t of c.tris) keep.push(idx[t], idx[t + 1], idx[t + 2]);
      }
      ix.setArray(new (idx.constructor)(keep));
    }
    const k = SZ[key][1];
    if (k !== 1) for (const sc of root.listScenes()) {
      const pivot = doc.createNode('size').setScale([k, k, k]);
      for (const n of sc.listChildren()) { sc.removeChild(n); pivot.addChild(n); }
      sc.addChild(pivot);
    }
  }
  // The Pirate Kit's bigger pieces are dense for a phone (a cliff is 20,000 triangles): simplified to under half.
  if (key.startsWith('pk_')) {
    await MeshoptSimplifier.ready;
    const tris = doc.getRoot().listMeshes().flatMap(m => m.listPrimitives()).reduce((n, p) => n + (p.getIndices()?.getCount() ?? 0) / 3, 0);
    if (tris > 2500) await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: tris > 15000 ? 0.25 : 0.45, error: 0.01 }));
  }
  const big = key.startsWith('mk_') || key.startsWith('v_') || key.startsWith('sz_'); // (the MegaKits' trim sheets; the Stylized Nature MegaKit's 2,048 px bark and rock)
  await doc.transform(prune(), dedup(), weld(), textureCompress({ encoder: sharp, targetFormat: 'webp', resize: big && !key.startsWith('v_') ? [256, 256] : [512, 512], lossless: !big, quality: 80 }), prune());
  await doc.transform(meshopt({ encoder: MeshoptEncoder }));
  await io.write(`public/models/props/${key}.glb`, doc);
  // (The village's roof tiles in the towns' other colours, swapped in by the game: `maps` in src/ui/world.ts.)
  if (key === 'v_house') for (const c of ['blue', 'green', 'yellow'])
    await sharp(`${process.env.VILLAGE ?? 'village'}/v_roof_${c}.png`).webp({ quality: 80 }).toFile(`public/models/props/v_roof_${c}.webp`);
  console.log('prop', key.padEnd(14), `${(statSync(`public/models/props/${key}.glb`).size / 1024).toFixed(0)} KB`);
}
// The heroes of the other races (scripts/blender/race.py: mobs/<class>_<race>), each as its Human's entry: the same
// clips and dropped pieces, the race's own hood, and armour sets fitted to the race's body (scripts/blender/plate.py run
// on the race's Knight: mobs/plate_<race>; leather.py on the race's Rogue: mobs/leather_<race>).
for (const race of ['dwarf', 'nightelf', 'deathless', 'orc', 'troll', 'gnome', 'tauren']) {
  MODELS[`knight_${race}`] = { ...MODELS.knight, src: mob(`knight_${race}`), setsDir: `plate_${race}` };
  MODELS[`rogue_${race}`] = { ...MODELS.rogue, src: mob(`rogue_${race}`), hood: mob(`rogue_hooded_${race}`), setsDir: `leather_${race}` };
  MODELS[`mage_${race}`] = { ...MODELS.mage, src: mob(`mage_${race}`), setsDir: `cloth_${race}` };
}
// The townsfolk of the other Alliance races (dwarves, gnomes, Nightwood Elves about the city and the settlements): the
// races' heroes again, light (no armour sets, no weapons) and with only what townsfolk do, stand and walk.
const UNARMED = ['1H_Sword_Offhand', 'Badge_Shield', 'Rectangle_Shield', 'Round_Shield', 'Spike_Shield', '1H_Sword', '2H_Sword',
  'Knife_Offhand', '1H_Crossbow', '2H_Crossbow', 'Knife', 'Throwable', 'Spellbook', 'Spellbook_open', '1H_Wand', '2H_Staff'];
for (const race of ['dwarf', 'nightelf', 'gnome']) for (const cls of ['knight', 'rogue', 'mage']) {
  MODELS[`folk_${cls}_${race}`] = { src: mob(`${cls}_${race}`), drop: UNARMED, clips: ['Idle', 'Walking_A'] };
}
let total = 0, ual = null;
for (const [key, m] of Object.entries(MODELS)) {
  if (only.length && !only.includes(key)) continue;
  const doc = await io.read(m.src);
  const root = doc.getRoot();
  for (const n of root.listNodes()) if (m.drop?.includes(n.getName())) n.dispose();
  if (m.hood) {
    // The hooded head: its mesh copied in, on a node of its own bound to this rig's skin (the same rig, joint for joint).
    const hd = await io.read(m.hood), hn = hd.getRoot().listNodes().find(n => n.getName() === 'Rogue_Head_Hooded');
    const head = root.listNodes().find(n => n.getName() === 'Rogue_Head');
    const names = s => s.listJoints().map(j => j.getName()).join();
    if (names(hn.getSkin()) !== names(head.getSkin())) throw new Error('hood: rigs differ');
    const map = copyToDocument(doc, hd, [hn.getMesh()]);
    const node = doc.createNode('Rogue_Head_Hooded').setMesh(map.get(hn.getMesh())).setSkin(head.getSkin())
      .setTranslation(hn.getTranslation()).setRotation(hn.getRotation()).setScale(hn.getScale());
    head.getParentNode()?.addChild(node);
    await doc.transform(unpartition()); // (one buffer, as a .glb needs)
  }
  for (let n = 0; m.sets && n < 6; n++) {
    const pd = await io.read(`${process.env.MOBS ?? 'mobs'}/${m.setsDir ?? m.sets}/${m.sets}_${n}.glb`);
    const body = root.listNodes().find(x => x.getSkin() && x.getMesh());
    const names = sk => sk.listJoints().map(j => j.getName()).join();
    for (const pn of pd.getRoot().listNodes()) {
      if (!pn.getMesh() || !/^(Plate|Leather|Cloth)_/.test(pn.getName())) continue;
      if (names(pn.getSkin()) !== names(body.getSkin())) throw new Error(`${m.sets} ${n}: rigs differ`);
      const map = copyToDocument(doc, pd, [pn.getMesh()]);
      const node = doc.createNode(pn.getName().replace(/^(Plate|Leather|Cloth)_/, `${m.sets}${n}_`)).setMesh(map.get(pn.getMesh())).setSkin(body.getSkin())
        .setTranslation(pn.getTranslation()).setRotation(pn.getRotation()).setScale(pn.getScale());
      body.getParentNode()?.addChild(node);
    }
    await doc.transform(unpartition());
  }
  // Quaternius's people ship with their skin left near black (to be set): a warm mid tone (the townsfolk get their
  // own tones in the game).
  for (const mat of root.listMaterials()) if (mat.getName() === 'Skin' && Math.max(...mat.getBaseColorFactor().slice(0, 3)) < 0.02) mat.setBaseColorFactor([0.7, 0.42, 0.25, 1]);
  if (m.hoodCut) {
    // Triangles of the `from` material above `above` (mesh space) move to a primitive of their own, the hood.
    for (const mesh of root.listMeshes()) for (const prim of [...mesh.listPrimitives()]) {
      if (prim.getMaterial()?.getName() !== m.hoodCut.from) continue;
      const pos = prim.getAttribute('POSITION'), idx = prim.getIndices(), all = idx.getArray(), keep = [], hood = [];
      for (let t = 0; t < all.length; t += 3) {
        const y = (pos.getElement(all[t], [])[1] + pos.getElement(all[t + 1], [])[1] + pos.getElement(all[t + 2], [])[1]) / 3;
        (y > m.hoodCut.above ? hood : keep).push(all[t], all[t + 1], all[t + 2]);
      }
      if (!hood.length) continue;
      const Arr = all.constructor;
      idx.setArray(new Arr(keep));
      const hp = prim.clone(), hm = prim.getMaterial().clone().setName('Hood').setBaseColorFactor([...m.hoodCut.colour, 1]);
      hp.setIndices(doc.createAccessor().setType('SCALAR').setArray(new Arr(hood)).setBuffer(idx.getBuffer())).setMaterial(hm);
      mesh.addPrimitive(hp);
    }
  }
  for (const mat of root.listMaterials()) { const c = m.recolour?.[mat.getName()]; if (c) mat.setBaseColorFactor([...c, 1]); }
  if (m.matte) for (const mat of root.listMaterials()) mat.setMetallicFactor(0).setRoughnessFactor(0.9);
  const short = a => a.getName().replace(/^.*\|/, '');
  const anims = root.listAnimations();
  const kept = [];
  for (const a of anims) if (m.rename?.[short(a)]) a.setName(m.rename[short(a)]);
  for (const a of anims) {
    if (m.clips.includes(short(a))) { a.setName(short(a)); kept.push(a); continue; }
    // Samplers outlive their animation unless disposed too.
    a.listChannels().forEach(c => c.dispose()); a.listSamplers().forEach(x => x.dispose()); a.dispose();
  }
  const missing = m.clips.filter(c => !kept.some(a => a.getName() === c));
  if (missing.length) throw new Error(`${key}: missing clips ${missing.join(', ')}`);
  // The Universal Animation Library's clips (Quaternius, CC0; on the `models` branch as universal_animation/: point UAL
  // at it), retargeted onto a KayKit-rigged model by what it already does (scripts/ual.mjs).
  const extra = isKayKit(doc) ? ualFor(key, m.clips) : [];
  if (extra.length) { ual ??= await io.read(`${process.env.UAL ?? 'universal_animation'}/Unreal-Godot/UAL1_Standard.glb`); addUal(doc, ual, extra); }
  if (m.simplify) { await MeshoptSimplifier.ready; await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: m.simplify, error: 0.005 })); } // (the Pirate Kit's people: 10,000–15,000 triangles each)
  await doc.transform(resample(), prune(), dedup(), weld(),
    textureCompress({ encoder: sharp, targetFormat: 'webp', resize: [512, 512], lossless: true }), prune());
  await doc.transform(meshopt({ encoder: MeshoptEncoder }));
  const out = `public/models/${key}.glb`;
  await io.write(out, doc);
  const size = statSync(out).size; total += size;
  console.log(key.padEnd(8), `${(size / 1024).toFixed(0)} KB`.padStart(7), [...kept.map(a => a.getName()), ...extra].join(' '));
  // A tribe's palette: the same model's atlas painted in other colours (<mob dir>/<name>_texture.png), as the game's
  // texture would be (512 px webp), swapped in for its material's map.
  for (const t of m.tints ?? []) {
    const png = m.src.replace(/[^/]+$/, `${t}_texture.png`), to = `public/models/${t}.webp`;
    await sharp(png).resize(512, 512).webp({ lossless: true }).toFile(to);
    total += statSync(to).size;
    console.log(t.padEnd(8), `${(statSync(to).size / 1024).toFixed(0)} KB`.padStart(7), 'tint');
  }
}
console.log('total', `${(total / 1024).toFixed(0)} KB`);
