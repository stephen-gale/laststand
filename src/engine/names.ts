// Place names: each wild zone goes by a twist on the WoW zone it's closest to (Steve: no made-up names drawn afresh
// each visit; familiar but slightly different, as the zones aren't replicas), and so does its settlement, after that zone's town. Only your city has a name of its
// own (in town.ts, kept from run to run).

/** Each zone's name: a near-miss on the WoW zone it is closest to (the graveyard, folded into the haunted woods, is never flown to). */
export const BIOME_LABEL: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'town' | 'settlement', string> = {
  forest: 'Elderwyn Forest', cave: 'Uldamar', crypt: 'Ravenhold Cemetery', swamp: 'Mire of Sorrows', desert: 'Tanarys', snow: 'Dun Morrow',
  peaks: 'Blazing Steppes', haunted: 'Silverfir Forest', plains: 'The Barrowlands', jungle: 'Strangleroot Vale', cove: 'Azsharan Shore',
  canyons: 'Thousand Spires', moonwood: 'Ashenglade', town: 'City', settlement: 'Settlement',
};

/** The settlement where you land in each zone: a twist on that zone's best-known town in WoW. */
export const SETTLEMENT_NAME: Record<'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood', string> = {
  forest: 'Goldmere', cave: "Hammerstone Digsite", crypt: 'Darkholme', swamp: 'Stonehold', desert: 'Gizmoport', snow: 'Kharas',
  peaks: "Morgan's Watch", haunted: 'Sepulchre Hill', plains: 'The Crosspaths', jungle: 'Plunder Bay', cove: 'Talrend Point',
  canyons: 'Highwind Post', moonwood: 'Astrael',
};
