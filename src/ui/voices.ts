/** The mobs' voices: each mob type speaks with one family's recordings (`v_<family>_*` cues in the sound sprite,
 *  `scripts/build-sfx.py`), pitched by `rate` so kin sound apart (bigger lower). docs/sounds.md lists the families. */
export type VoiceFamily = 'orc' | 'troll' | 'small' | 'murloc' | 'man' | 'woman' | 'undead' | 'ghost' | 'dog' | 'worgen' | 'cat' | 'bear'
  | 'boar' | 'herd' | 'raptor' | 'trex' | 'dragon' | 'snake' | 'bird' | 'pterro' | 'bat' | 'bug' | 'rock' | 'air' | 'water' | 'fire'
  | 'ooze' | 'tree' | 'saw' | 'mech' | 'monster';

const F = (fam: VoiceFamily, types: string, rate = 1): [string, [VoiceFamily, number]][] =>
  types.split(' ').map(t => [t, [fam, rate]]);

/** Mob type -> [family, pitch]. A type not listed speaks as a generic monster. */
export const VOICE: Record<string, [VoiceFamily, number]> = Object.fromEntries([
  ...F('orc', 'orc orccaster hobgoblin gnoll gnollbrute gnollmystic centaur centaurbrute centaurcaster tribal raider jawbrute'),
  ...F('orc', 'ogre ogremage tauren taurencaster makrurabrute', 0.8),
  ...F('orc', 'satyr satyrcaster satyrrogue makrura', 1.12),
  ...F('troll', 'troll trollaxe trollhexer foresttroll foresttrollaxe sandtroll sandtrollhexer witchdoctor'),
  ...F('small', 'goblin goblincaster kobold gnome sparkwright snowling mushnub prickling monkroose birb rat'),
  ...F('murloc', 'murloc tideseer mirefin'),
  ...F('man', 'bandit banditmage woodbandit ironguard firebinder gunner corsair guard necromancer'),
  ...F('woman', 'nightelf nightelfdruid dryad dryadthorn nightwarden witch hag succubus'),
  ...F('woman', 'naga nagacaster', 0.9),
  ...F('undead', 'zombie ghoul minion brute archer skelmage gravewarden plaguebrewer deathstalker drowned radguard'),
  ...F('undead', 'chieftain lich', 0.85),
  ...F('ghost', 'ghost wraith banshee apparition'),
  ...F('dog', 'wolf canyonwolf fox silvermane', 0.85),
  ...F('dog', 'hyena', 1.1),
  ...F('worgen', 'felhound', 0.85),
  ...F('dog', 'worg', 0.7),
  ...F('worgen', 'worgen worgencaster'),
  ...F('cat', 'tiger panther lion lioness'),
  ...F('bear', 'bear furbolg furbolgshaman moonkin moonkincaster'),
  ...F('bear', 'owlbeast', 0.9),
  ...F('bear', 'yeti rimefiend', 0.85),
  ...F('boar', 'boar quilboar'),
  ...F('herd', 'kodo thunderlizard thunderhoof bull triceratops stegosaurus parasaurolophus apatosaurus'),
  ...F('herd', 'stag', 1.5),
  ...F('raptor', 'raptor velociraptor'),
  ...F('raptor', 'basilisk crocolisk turtle', 0.75),
  ...F('trex', 'trex bogtyrant'),
  ...F('dragon', 'drake drakonid drakonidcaster chimaera'),
  ...F('dragon', 'whelp windserpent skycoil', 1.35),
  ...F('dragon', 'wyrm', 0.8),
  ...F('snake', 'snake serpent'),
  ...F('bird', 'harpy harpycaster matriarch owl vulture strider'),
  ...F('bird', 'roc gryphon hippogryph', 0.8),
  ...F('pterro', 'pterrordax'),
  ...F('bat', 'bat nightwing'),
  ...F('bat', 'faerie', 1.4),
  ...F('bug', 'spider spiderlurker scorpid silithid silithidreaver silithidwasp wasp sandreaver crab armabee'),
  ...F('rock', 'rockelemental earthcaller rockcaller golem golemling'),
  ...F('rock', 'giant', 0.75),
  ...F('air', 'airelemental redgale'),
  ...F('water', 'waterelemental'),
  ...F('ooze', 'ooze tarooze spikeooze frog'),
  ...F('tree', 'treant treantcaster thornhulk sporeking mushbrute'),
  ...F('saw', 'shredder'),
  ...F('mech', 'harvestgolem harvestwatcher'),
]);
