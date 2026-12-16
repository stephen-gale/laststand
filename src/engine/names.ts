// Place names: each wild zone goes by the WoW zone it's closest to (Steve: no made-up names drawn afresh each visit),
// and so does the settlement you land in there, after that zone's best-known town. Only your city has a name of its
// own (in town.ts, kept from run to run).

/** Each zone's name: the WoW zone it is closest to (the graveyard, folded into the haunted woods, is never flown to). */
export const BIOME_LABEL: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'town' | 'settlement', string> = {
  forest: 'Elwynn Forest', cave: 'Uldaman', crypt: 'Raven Hill Cemetery', swamp: 'Swamp of Sorrows', desert: 'Tanaris', snow: 'Dun Morogh',
  peaks: 'Burning Steppes', haunted: 'Silverpine Forest', plains: 'The Barrens', jungle: 'Stranglethorn Vale', cove: 'Azshara',
  canyons: 'Thousand Needles', moonwood: 'Ashenvale', town: 'City', settlement: 'Settlement',
};

/** The settlement where you land in each zone: that zone's best-known town in WoW. */
export const SETTLEMENT_NAME: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood', string> = {
  forest: 'Goldshire', cave: "Hammertoe's Digsite", crypt: 'Darkshire', swamp: 'Stonard', desert: 'Gadgetzan', snow: 'Kharanos',
  peaks: "Morgan's Vigil", haunted: 'The Sepulcher', plains: 'The Crossroads', jungle: 'Booty Bay', cove: 'Talrendis Point',
  canyons: 'Freewind Post', moonwood: 'Astranaar',
};
