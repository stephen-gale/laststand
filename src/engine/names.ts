// Place names: every run's places are named afresh (each area, each separate stretch of forest, and the town, whose
// names live in town.ts), drawn from these lists without repeats in a run. Our own names throughout.

export const PLACE_NAMES: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'plague', string[]> = {
  forest: ['Gloomwood', 'Thornwood', 'Briarholt', 'Mossvale', 'Ravenholt', 'Fernhollow', 'Ashgrove', 'Blackthorn', 'Whisperwood', 'Oldbark',
    'Hazelwick', 'Bramblewood', 'Wychwood', 'Greenmantle', 'Hollowoak', 'Shadebrook', 'Owlsreach', 'Elmshade', 'Rookwood', 'Tanglewild'],
  cave: ['The Hollows', 'Deepmaw', 'Gloamdeep', 'Stonegullet', 'The Burrows', 'Echoing Delve', 'Blackvein', 'Drip Hollow', 'Grimdelve',
    'The Underhang', 'Copperdeep', 'Shalecrawl'],
  crypt: ['Mournfield', 'Lichgate Yard', 'Greymourn Cemetery', 'Stillwater Graves', 'The Quiet Acre', 'Ashen Rest', 'Bonegate', 'Yew Hollow Cemetery',
    'Saint Corwin\'s Yard', 'Duskbarrow', 'Whitestone Graves', 'The Last Acre'],
  swamp: ['Blackwater Mire', 'Sludgemire', 'Rotfen', 'Mirefall', 'Bogmoor', 'Murkwallow', 'Stinkwater', "Toad's Edge", 'Greyfen', 'Wailing Marsh',
    'Gloomfen', 'Sallowmere'],
  desert: ['The Searing Sands', 'Sunscald', 'Dustreach', 'Bleakdune', 'Scorchwaste', 'The Salt Pans', 'Ember Flats', 'Drywell Wastes',
    'The Bonedunes', 'Glarewind', 'Redsand Expanse', 'Thirstmoor'],
  snow: ['The Frostmarch', 'Rimeholt', 'Whitepeak Fields', 'Shiverdeep', 'Icemantle', 'Frostfang Reach', 'Hoarvale', 'Snowmere', 'Glacierside',
    'The Pale Wastes', 'Brumevale', 'Coldcairn'],
  peaks: ['The Ember Peaks', 'Cindercrag', 'Wyrmrest Heights', 'Ashfang Ridge', 'The Burning Steps', 'Smoulderhorn', 'Drakescar',
    'Blackflame Tor', 'Scaldspire', 'The Molten Climb', 'Firebrood Crags', 'Slagmoor'],
  haunted: ['The Weeping Wood', 'Hollowmere', 'Grimshade', 'The Withered Grove', 'Duskhallow', 'Crowsbane Wood', 'Mournwood',
    'The Pale Thicket', 'Witchbriar', 'Ghostlight Glade', 'Sorrowmoor', 'Nightbloom Hollow'],
  plains: ['The Golden Reach', 'Windmere Plains', 'Longgrass', 'Thunder Downs', 'The Open Wold', 'Hartfield', 'Bramblemead',
    'Highmeadow', 'Sunward Steppe', 'The Rolling Leas', 'Herdsrest', 'Wildrun Vale'],
  jungle: ['The Tangle', 'Vinehollow', 'Emerald Deep', 'Drumbeat Wilds', 'Steamroot', 'The Greenmaw', 'Monsoon Reach', 'Fernshadow',
    'The Choking Green', 'Totem Vale', 'Shriekwood', 'Mossgut Thicket'],
  cove: ['Brinehollow Cove', 'Gullwreck Bay', 'Saltmarrow Strand', 'The Rumbling Shoals', 'Driftbone Beach', 'Cutlass Point',
    "Wrecker's Reach", 'Rumsand Inlet', 'Tidegrave Cove', 'The Sunken Sands', 'Parrot Rock', 'Kelpshade Bay'],
  moonwood: ['Moonshade Glade', 'The Silverleaf', 'Starfall Hollow', 'Nightsong Woods', 'Elune\'s Rest', 'Shadowthicket',
    'The Whispering Boughs', 'Moonbrook Vale', 'Duskwillow Dell', 'The Old Watch', 'Lunarglen', 'Starbreeze Wood'],
  canyons: ['The Scorchveld', 'Redmesa Canyons', 'Thornreach Flats', 'Dustwind Gulch', 'Highcrag Pass', 'Kestrel Bluffs',
    'The Ochre Wastes', 'Sunbleached Steppe', 'The Windscar', 'Rattlethorn Plain', 'Shrieking Crags', 'Talonridge'],  plague: ['The Blighted Reach', 'Rotfield', 'The Ashen Orchards', 'Corpsemoor', 'Gravenhollow Fields', 'The Sickened Vale',
    'Darrowmoor', 'Plaguewood', 'The Withering', 'Thornpall Fields', 'Blightwater Downs', 'The Pallid Marches'],
};

/** What kind of place each is, shown under its name. */
export const BIOME_LABEL: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'plague' | 'town' | 'settlement', string> = {
  forest: 'Forest', cave: 'Cave', crypt: 'Graveyard', swamp: 'Swamp', desert: 'Desert', snow: 'Snowfields', peaks: 'Dragon Peaks', haunted: 'Haunted Woods', plains: 'Wild Plains', jungle: 'Jungle', cove: 'Pirate Cove', canyons: 'Red Canyons', moonwood: 'Moonwood', plague: 'Plaguelands', town: 'City', settlement: 'Settlement',
};

/** A namer for one run: each call gives the next name of that kind, in a shuffled order, never the same twice. */
export function namer(r: () => number) {
  const left = new Map<string, string[]>();
  return (kind: keyof typeof PLACE_NAMES) => {
    let l = left.get(kind);
    if (!l || !l.length) {
      l = [...PLACE_NAMES[kind]];
      for (let i = l.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [l[i], l[j]] = [l[j], l[i]]; }
      left.set(kind, l);
    }
    return l.pop()!;
  };
}
