// Place names: each wild zone has one name, in WoW's style and with the mood of the WoW zone it's closest to (Steve: no
// names drawn afresh each visit; familiar, but genuine alternatives, not parodies), and so does its settlement. Only your city has a name of its
// own (in town.ts, kept from run to run).

/** Each zone's name: in the spirit of the WoW zone it is closest to (the graveyard, folded into the haunted woods, is never flown to). */
export const BIOME_LABEL: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood' | 'town' | 'settlement', string> = {
  forest: 'The Highbough Wilds', cave: 'Ironvault Deeps', crypt: 'Ravenhold Cemetery', swamp: 'The Weeping Fen', desert: 'The Sunscorch Expanse', snow: 'Dun Khaldar',
  peaks: 'The Ashen Steppes', haunted: 'Duskpine Forest', plains: 'Brightwood Forest', jungle: 'Thornmaw Jungle', cove: 'The Sorrowtide Coast',
  canyons: 'The Skyspire Canyons', moonwood: 'Mistvale', crater: 'Emberfern Crater', plague: 'The Blighted Marches', hinterlands: 'The Verdant Fells', barrens: 'The Sunparched Wilds', felwood: 'The Jadeblight Weald', town: 'City', settlement: 'Settlement',
};

/** The settlement where you land in each zone: in the spirit of that zone's best-known town in WoW. */
export const SETTLEMENT_NAME: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood', string> = {
  forest: 'Starplume Hold', cave: 'Stonebeard Dig', crypt: 'Darkholme', swamp: 'Blackfen Hold', desert: 'Rustwater', snow: 'Brewhold',
  peaks: 'Cinderwatch', haunted: 'The Ossuary', plains: 'Lionsford', jungle: "Smuggler's Hook", cove: 'Moonspray Point',
  canyons: 'Windcrest Post', moonwood: 'Elunara', crater: "Pathfinder's Refuge", plague: "Dawn's Vigil", hinterlands: 'Gryphonroost', barrens: 'Southwind Crossing', felwood: 'Thornbough Glade',
};
