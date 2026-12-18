# Builds src/ui/gameIcons.ts from game-icons.net (CC BY 3.0: credited in the game's Credits). Each entry is the icon's
# glyph path (the black background square is dropped), drawn on a 512 × 512 view box.
#   python3 scripts/icons.py <path to a clone of github.com/game-icons/icons>
import re, subprocess, sys, json
REPO = sys.argv[1]
ICONS = {
  # Abilities
  'strike': 'lorc/broadsword', 'block': 'lorc/checked-shield', 'overpower': 'lorc/sword-clash', 'thunderclap': 'lorc/earth-crack', 'whirlwind': 'lorc/spinning-sword', 'skull': 'lorc/skull-crack',
  # Talents
  'cruelty': 'lorc/ragged-wound', 'toughness': 'zeromancer/heart-plus', 'impCharge': 'delapouite/charging-bull', 'bloodCraze': 'lorc/dripping-sword',
  'shieldMastery': 'delapouite/armor-upgrade', 'impOverpower': 'lorc/sword-slice', 'flurry': 'lorc/sword-spin', 'cleave': 'lorc/axe-swing',
  'spiked': 'delapouite/spiked-shield', 'impale': 'lorc/piercing-sword', 'shockwave': 'lorc/heavy-fall', 'secondWind': 'delapouite/heart-beats',
  'fleet': 'lorc/run', 'sweep': 'lorc/whirlwind', 'wrath': 'delapouite/angry-eyes', 'focus': 'delapouite/crosshair', 'battleFury': 'lorc/muscle-up',
  'fervour': 'lorc/heartburn', 'rampage': 'delapouite/barbarian', 'reserves': 'lorc/fire-bottle', 'momentum': 'delapouite/charging-bull', 'riding': 'delapouite/cavalry', 'executioner': 'delapouite/executioner-hood', 'unbreakable': 'delapouite/heart-armor', 'juggernaut': 'darkzaitzev/ram',
  # Gear slots
  'weapon': 'lorc/broadsword', 'head': 'lorc/visored-helm', 'chest': 'lorc/breastplate', 'hands': 'delapouite/gauntlet', 'legs': 'delapouite/leg-armor', 'feet': 'lorc/boots',
  'shoulders': 'skoll/pauldrons', 'shield': 'lorc/checked-shield', 'one_axe': 'lorc/stone-axe', 'two_axe': 'lorc/battle-axe', 'one_mace': 'delapouite/flanged-mace', 'one_dagger': 'lorc/plain-dagger',
  'two_mace': 'lorc/spiked-mace', 'two_sword': 'lorc/relic-blade', 'two_spear': 'lorc/barbed-spear',
  # The Archer's: bows and crossbows, and leather
  'ranged_bow': 'lorc/pocket-bow', 'ranged_crossbow': 'carl-olsen/crossbow',
  'l_head': 'lorc/hood', 'l_chest': 'lorc/leather-vest', 'l_hands': 'delapouite/gloves', 'l_legs': 'lorc/trousers', 'l_feet': 'lorc/leather-boot', 'l_shoulders': 'delapouite/shoulder-armor',
  # The Archer's moves
  'ab_arcane': 'lorc/broadhead-arrow', 'ab_concussive': 'lorc/heavy-arrow', 'ab_multishot': 'lorc/striking-arrows', 'ab_sting': 'lorc/scorpion-tail',
  'ab_pet': 'lorc/paw', 'ab_mark': 'lorc/arrow-scope', 'ab_rapidfire': 'lorc/fast-arrow', 'ab_pierce': 'lorc/arrow-flights', 'ab_trap': 'lorc/snowflake-1', 'quiver': 'delapouite/quiver', 'ab_killshot': 'lorc/supersonic-arrow',
  # The Hunter's pets, by family
  'pet_wolf': 'lorc/wolf-head', 'pet_bear': 'delapouite/bear-head', 'pet_cat': 'delapouite/saber-toothed-cat-head', 'pet_boar': 'caro-asercion/boar',
  'pet_raptor': 'delapouite/velociraptor', 'pet_spider': 'carl-olsen/spider-face', 'pet_crab': 'lorc/crab', 'pet_bat': 'delapouite/bat', 'pet_imp': 'lorc/imp', 'pet_voidwalker': 'lorc/spectre', 'pet_searing': 'lorc/totem-head',
  'pet_succubus': 'delapouite/evil-love', 'pet_felhound': 'lorc/hound',
  # The Archer's talents
  'lethalShots': 'lorc/arrowhead', 'swiftShots': 'lorc/fast-arrow', 'evasion': 'lorc/dodging', 'focusedAim': 'lorc/archery-target',
  'impMultishot': 'lorc/arrow-cluster', 'impConcussive': 'lorc/heavy-arrow', 'mortalShots': 'lorc/broadhead-arrow', 'entrapment': 'lorc/frozen-block',
  'impRapidFire': 'lorc/arrowed', 'huntersFury': 'lorc/bowman', 'frostWard': 'lorc/ice-shield', 'concussiveForce': 'lorc/arrow-dunk',
  'marksman': 'delapouite/bow-arrow', 'survivalist': 'delapouite/heart-wings', 'barrage': 'lorc/striking-arrows',
  # The Mage's: staves and wands, orbs, and cloth
  'ranged_staff': 'lorc/wizard-staff', 'ranged_wand': 'lorc/fairy-wand', 'orb': 'lorc/crystal-ball',
  'c_head': 'lorc/pointy-hat', 'c_chest': 'lorc/robe', 'c_hands': 'delapouite/gloves', 'c_legs': 'lorc/trousers', 'c_feet': 'delapouite/sandal', 'c_shoulders': 'delapouite/cape',
  # The Mage's spells (Classic WoW's)
  'ab_fireblast': 'lorc/fire-wave', 'ab_frostbolt': 'lorc/ice-bolt', 'ab_missiles': 'lorc/energy-arrow', 'ab_ignite': 'lorc/burning-dot',
  'ab_weakness': 'lorc/cracked-shield', 'ab_wandspec': 'lorc/fairy-wand', 'ab_nova': 'lorc/snowflake-2', 'ab_icelance': 'lorc/ice-spear', 'ab_pyroblast': 'lorc/burning-meteor',
  # The Mage's talents
  'criticalMass': 'lorc/sun-radiations', 'netherwind': 'lorc/magic-swirl', 'prismaticCloak': 'lorc/magic-shield', 'arcaneFocus': 'lorc/third-eye',
  'impExplosion': 'lorc/star-swirl', 'impFrostbolt': 'lorc/frozen-arrow', 'iceShards': 'lorc/crystal-growth', 'frostbite': 'lorc/frozen-block',
  'hotStreak': 'lorc/fire-ray', 'arcanePower': 'lorc/beams-aura', 'iceBarrier': 'lorc/ice-shield', 'piercingIce': 'lorc/ice-cube',
  'firePower': 'lorc/flame-spin', 'arcaneFortitude': 'lorc/brain', 'combustion': 'lorc/fire-bomb',
  # The Rogue's moves (Classic WoW's)
  'ab_cheapshot': 'lorc/punch', 'ab_sinister': 'lorc/stiletto', 'ab_bladeflurry': 'lorc/spinning-blades', 'ab_garrote': 'lorc/bleeding-wound',
  'ab_expose': 'lorc/broken-shield', 'ab_riposte': 'lorc/quick-slash', 'ab_fanofknives': 'lorc/thrown-daggers', 'ab_eviscerate': 'lorc/dripping-knife',
  # The Rogue's talents
  'malice': 'lorc/backstab', 'lightningReflexes': 'lorc/lightning-helix', 'deflection': 'lorc/shield-reflect', 'relentless': 'lorc/daggers',
  'impBladeFlurry': 'lorc/sword-spade', 'impCheapShot': 'lorc/fist', 'lethality': 'lorc/assassin-pocket', 'kidneyShot': 'lorc/knife-thrust',
  'impRiposte': 'lorc/sword-clash', 'aggression': 'delapouite/robber-mask', 'recuperate': 'lorc/heart-bottle', 'initiative': 'lorc/two-shadows',
  'murder': 'lorc/bloody-stash', 'endurance': 'lorc/sprint', 'adrenaline': 'lorc/energise',
  # The classes
  'cls_knight': 'lorc/visored-helm', 'cls_archer': 'lorc/high-shot', 'cls_mage': 'lorc/crystal-ball', 'cls_rogue': 'lorc/plain-dagger',  # (the Rogue's dagger gets its drops below: DRIPPING)
  # The Priest's spells (Classic WoW's)
  'ab_mindblast': 'lorc/psychic-waves', 'ab_mindflay': 'lorc/brain-freeze', 'ab_holynova': 'lorc/sun-radiations', 'ab_swpain': 'lorc/shadow-grasp',
  'ab_weaving': 'lorc/divided-spiral', 'ab_pwshield': 'lorc/shield-echoes', 'ab_psychicscream': 'lorc/screaming', 'ab_smite': 'lorc/sunbeams', 'ab_holyfire': 'lorc/fire-ray',
  # The Warlock's
  'ab_shadowbolt': 'lorc/skull-bolt', 'ab_deathcoil': 'lorc/dread-skull', 'ab_rainoffire': 'lorc/meteor-impact', 'ab_corruption': 'lorc/tentacles-skull',
  'ab_shadowvuln': 'lorc/burning-eye', 'ab_demon': 'lorc/imp-laugh', 'ab_howl': 'lorc/haunting', 'ab_shadowburn': 'skoll/burning-skull', 'ab_drainsoul': 'delapouite/soul-vessel',
  # The Shaman's
  'ab_lightningbolt': 'lorc/lightning-arc', 'ab_frostshock': 'lorc/frozen-orb', 'ab_chainlightning': 'willdabeast/chain-lightning', 'ab_flameshock': 'lorc/fire-zone',
  'ab_stormstrike': 'lorc/lightning-trio', 'ab_searing': 'lorc/totem-head', 'ab_earthbind': 'delapouite/totem', 'ab_earthshock': 'lorc/earth-spit', 'ab_elemastery': 'lorc/lightning-storm',
  # The Paladin's
  'ab_judgement': 'lorc/shining-sword', 'ab_hammerjustice': 'delapouite/thor-hammer', 'ab_sealcommand': 'lorc/winged-sword', 'ab_consecration': 'lorc/aura',
  'ab_crusader': 'lorc/mailed-fist', 'ab_reckoning': 'lorc/shield-reflect', 'ab_holywrath': 'lorc/sun', 'ab_hammerwrath': 'lorc/flat-hammer',
  # The Druid's
  'ab_claw': 'lorc/claw-slashes', 'ab_pounce': 'lorc/paw-print', 'ab_swipe': 'lorc/flaming-claw', 'ab_rake': 'sbed/claw',
  'ab_faeriefire': 'lorc/dripping-star', 'ab_shred': 'lorc/bestial-fangs', 'ab_roar': 'lorc/wolf-howl', 'ab_bite': 'skoll/fangs',
  # The interrupts (2026-12-18)
  'ab_pummel': 'lorc/fist', 'ab_kick': 'lorc/boot-kick', 'ab_rebuke': 'lorc/hand', 'ab_bash': 'lorc/paw', 'ab_scatter': 'lorc/divert',
  'ab_counterspell': 'lorc/interdiction', 'ab_silence': 'delapouite/silenced', 'ab_spelllock': 'lorc/padlock', 'ab_windshear': 'lorc/whirlwind',
  'style_bear': 'delapouite/bear-head', 'style_cat': 'lorc/cat',
  # Mail (the Shaman's)
  'm_head': 'lorc/visored-helm', 'm_chest': 'lorc/scale-mail', 'm_hands': 'delapouite/gauntlet', 'm_legs': 'delapouite/leg-armor', 'm_feet': 'lorc/boots', 'm_shoulders': 'skoll/pauldrons',
  'cls_priest': 'delapouite/sun-priest', 'cls_warlock': 'lorc/cultist', 'cls_paladin': 'lorc/sunbeams', 'cls_shaman': 'lorc/totem-head', 'cls_druid': 'delapouite/bear-head',
  # Abilities (the WoW-style kit)
  'heroic': 'lorc/sword-wound', 'cleaveAbility': 'lorc/axe-swing', 'rend': 'lorc/bleeding-wound', 'execute': 'lorc/decapitation',
  # Fighting styles (the style button)
  'style_shield': 'lorc/checked-shield', 'style_two': 'lorc/broadsword', 'style_dual': 'lorc/crossed-swords',
  # The factions (above each race's name on New character): a lion for the Alliance, crossed axes for the Horde
  'faction_alliance': 'lorc/lion', 'faction_horde': 'lorc/crossed-axes',
  # The zones (their painted icons on the flight master's list: scripts/blender/zone_icons.py)
  'zone_plains': 'lorc/wheat', 'zone_barrens': 'delapouite/oasis', 'zone_haunted': 'lorc/wolf-howl', 'zone_canyons': 'lorc/harpy', 'zone_moonwood': 'lorc/owl',
  'zone_jungle': 'delapouite/tiger-head', 'zone_swamp': 'lorc/frog', 'zone_hinterlands': 'delapouite/griffin-symbol', 'zone_forest': 'lorc/oak', 'zone_desert': 'lorc/scorpion',
  'zone_cove': 'lorc/anchor', 'zone_crater': 'lorc/dinosaur-rex', 'zone_felwood': 'lorc/burning-tree', 'zone_peaks': 'faithtoken/dragon-head', 'zone_plague': 'sbed/death-skull', 'zone_snow': 'lorc/snowflake-1',
  # Menus
  'settings': 'lorc/cog', 'stats': 'delapouite/histogram', 'sound': 'delapouite/speaker', 'muted': 'delapouite/speaker-off', 'start': 'lorc/crossed-swords', 'cloud': 'delapouite/cloud-upload', 'credits': 'delapouite/scroll-quill', 'camera': 'delapouite/video-camera', 'waypoint': 'delapouite/position-marker', 'map': 'lorc/treasure-map', 'trash': 'delapouite/trash-can',
  # Money and the merchant: coins, bags; grey junk from mobs, by what it is (`JUNK` in src/engine/tuning.ts)
  'coins': 'delapouite/two-coins', 'bag': 'lorc/knapsack',
  'j_fang': 'lorc/tooth', 'j_hide': 'delapouite/animal-hide', 'j_claw': 'delapouite/claws', 'j_bone': 'lorc/broken-bone', 'j_feather': 'lorc/feather',
  'j_shell': 'faithtoken/nautilus-shell', 'j_chitin': 'lorc/beetle-shell', 'j_cloth': 'delapouite/rolled-cloth', 'j_trinket': 'delapouite/earrings',
  'j_shard': 'lorc/crystal-growth', 'j_slime': 'delapouite/slime', 'j_leaf': 'delapouite/chestnut-leaf', 'j_gear': 'lorc/gears', 'j_horn': 'lorc/bull-horns',
  'j_scale': 'lorc/dorsal-scales', 'j_vial': 'caro-asercion/round-potion', 'j_mushroom': 'delapouite/mushrooms',
}
# Icons made from one: the dagger, shrunk into the top left, with a drop sliding off its tip and another falling below
# (Steve, 2026-12-15: the Rogue's). Needs svgelements (pip install svgelements).
DRIPPING = {'cls_rogue'}
def dripping(d):
    import math
    from svgelements import Path, Matrix
    p = Path(d); x0, y0, x1, y1 = p.bbox()
    k = 320 / (y1 - y0)
    for m in (f'translate({-(x0 + x1) / 2 - 40} {-y0})', f'scale({k})', 'translate(256 10)'): p = p * Matrix(m)
    p.reify()
    tx, ty = max(((s.end.x, s.end.y) for s in p if s.end is not None), key=lambda q: q[1])
    def drop(cx, top, r, h):  # a teardrop: its point at (cx, top), its round bulb of radius r centred h below
        a = math.asin(r / h); sx, sy = r * math.cos(a), top + h - r * math.sin(a)
        return (f'M{cx:.1f} {top:.1f}C{cx + r * .15:.1f} {top + h * .35:.1f} {cx + sx:.1f} {sy - h * .12:.1f} {cx + sx:.1f} {sy:.1f}'
                f'A{r:.1f} {r:.1f} 0 1 1 {cx - sx:.1f} {sy:.1f}C{cx - sx:.1f} {sy - h * .12:.1f} {cx - r * .15:.1f} {top + h * .35:.1f} {cx:.1f} {top:.1f}z')
    q = Path(p.d() + ' ' + drop(tx, ty - 10, 21, 58) + ' ' + drop(tx, 400, 30, 78)); X0, Y0, X1, Y1 = q.bbox()
    for m in (f'translate({-(X0 + X1) / 2} {-(Y0 + Y1) / 2})', f'scale({484 / max(X1 - X0, Y1 - Y0)})', 'translate(256 256)'): q = q * Matrix(m)
    q.reify()
    return re.sub(r'(\d+\.\d)\d+', r'\1', q.d().replace(' ', ' ')).replace(', ', ',')

def absolute(d):
    """A zone's path in absolute cubics only (no arcs or shorthand): Blender's SVG importer misreads some of those into
    a spike, a stray line across the painted icon (scripts/blender/zone_icons.py). Needs svgelements."""
    from svgelements import Path
    p = Path(d); p.approximate_arcs_with_cubics()
    return re.sub(r'\d+\.\d+', lambda m: f'{float(m.group()):.3f}'.rstrip('0').rstrip('.'), p.d(relative=False, smooth=False)).replace(', ', ',')

out, authors = {}, set()
for key, path in ICONS.items():
    svg = subprocess.run(['git', '-C', REPO, 'show', f'HEAD:{path}.svg'], capture_output=True, text=True, check=True).stdout
    ds = [d for d in re.findall(r'<path[^>]*\sd="([^"]+)"', svg) if d != 'M0 0h512v512H0z']
    out[key] = ' '.join(ds)
    if key in DRIPPING: out[key] = dripping(out[key])
    if key.startswith('zone_'): out[key] = absolute(out[key])
    authors.add(path.split('/')[0])
lines = ['// Icons from game-icons.net (CC BY 3.0), by ' + ', '.join(sorted(authors)) + '. Built by scripts/icons.py; credited in the game.',
         '// Each is a glyph path on a 512 × 512 view box, drawn in whatever colour the button wants.',
         f'export const ICON_AUTHORS = {json.dumps(sorted(authors))};',
         'export const GAME_ICONS: Record<string, string> = {']
for k, d in out.items(): lines.append(f"  {k}: '{d}',")
# Icons turned so every arrow flies up and to the left (the Archer's): 'turn' half way round, 'flip' mirrored left to right.
TURN = {
  'ab_arcane': 'turn', 'ab_multishot': 'turn', 'ab_rapidfire': 'turn', 'ab_killshot': 'turn', 'ab_mark': 'turn', 'ab_pierce': 'flip',
  'lethalShots': 'turn', 'swiftShots': 'turn', 'mortalShots': 'turn', 'barrage': 'turn', 'impConcussive': 'turn', 'concussiveForce': 'turn',
  'huntersFury': 'flip', 'ranged_crossbow': 'flip', 'cls_archer': 'flip', 'quiver': 'flip',
}
lines += ['};', '',
          '/** Icons turned so their arrows fly up and to the left: half way round, or mirrored left to right. */',
          f'export const ICON_TURN: Record<string, \'turn\' | \'flip\'> = {json.dumps(TURN)};',
          '/** As SVG transforms, and as matrices (for canvas: `Path2D.addPath`). */',
          'export const TURN_SVG = { turn: \'rotate(180 256 256)\', flip: \'matrix(-1 0 0 1 512 0)\' } as const;',
          'export const TURN_MATRIX = { turn: [-1, 0, 0, -1, 512, 512], flip: [-1, 0, 0, 1, 512, 0] } as const;',
          '/** An icon\'s path element (turned if it\'s one to turn). */',
          'export const iconPath = (key: string) => `<path d="${GAME_ICONS[key] ?? \'\'}"${ICON_TURN[key] ? ` transform="${TURN_SVG[ICON_TURN[key]]}"` : \'\'}/>`;',
          '/** An icon as inline SVG, filled with the current colour. */',
          'export const gameIcon = (key: string, cls = \'\') => `<svg class="gi ${cls}" viewBox="0 0 512 512">${iconPath(key)}</svg>`;', '']
open('src/ui/gameIcons.ts', 'w').write('\n'.join(lines))
print(len(out), 'icons;', 'authors:', sorted(authors), round(sum(map(len, out.values())) / 1024), 'KB of paths')
