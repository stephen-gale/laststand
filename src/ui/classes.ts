// What the UI needs to know about each class, in one place: its buttons (from its moves, in its twin's order), where it
// learns its talents in the city, its bar's colour, its weapon slots and how they make its styles, and the words its
// procs and slows show. The engine's side is in src/engine/loot.ts (BASE_OF, CLASS_GEAR) and tuning.ts (TWIN).
import { CLASS_ABILITIES, type AbilityId } from '../engine/tuning';
import type { ClassId, GearSlot, Style } from '../engine/loot';

/** A class's eight buttons, in its twin's order (Heroic Strike, Charge, Cleave, Rend, Thunder Clap, Overpower,
 *  Execute, Pummel; or Arcane Shot, Concussive Shot, Multi-Shot, Poison Sting, Frost Trap, Rapid Fire, Kill Shot,
 *  Scatter Shot): the second is the big button, the last three pop up, the rest fan out round the big one. */
const ids = (c: ClassId) => CLASS_ABILITIES[c] as readonly AbilityId[];
export const bigOf = (c: ClassId): AbilityId => ids(c)[1];
export const arcOf = (c: ClassId): AbilityId[] => [ids(c)[0], ids(c)[2], ids(c)[3], ids(c)[4]];
export const popsOf = (c: ClassId): AbilityId[] => [ids(c)[5], ids(c)[6], ids(c)[7]];

export interface ClassUi {
  /** The city building where it learns its talents: the start of its town piece's kind, and its name. */
  trainer: { piece: string; name: string };
  /** On the New character screen. */
  blurb: string;
  /** Its bar: rage red, Focus, Mana blue, Energy yellow. */
  bar: 'rage' | 'focus' | 'mana' | 'energy';
  /** The weapon slots under the doll, and which make each style. */
  weapons: GearSlot[];
  uses: Record<Style, GearSlot[]>;
  /** The quiver slot's name for it (the casters' off-hand orb). */
  quiver?: string;
  /** Floating words: a pop-up move coming ready, and its big button's slow. */
  proc: string; daze: string;
  /** Its spells' colour (the casters' bolts). */
  spell?: number;
}

const RANGED_USES = { shield: ['ranged', 'quiver'], two: ['ranged', 'quiver'], dual: ['ranged', 'quiver'] } as Record<Style, GearSlot[]>;
export const CLASS_UI: Record<ClassId, ClassUi> = {
  knight: { trainer: { piece: 't_barracks_', name: 'barracks' }, blurb: 'Plate · Strength · melee', bar: 'rage', weapons: ['main', 'shield', 'off', 'two'],
    uses: { shield: ['main', 'shield'], two: ['two'], dual: ['main', 'off'] }, proc: 'Overpower!', daze: 'Dazed' },
  archer: { trainer: { piece: 't_archery_', name: 'archery range' }, blurb: 'Leather · Agility · bow', bar: 'focus', weapons: ['ranged', 'quiver'], uses: RANGED_USES, quiver: 'Quiver', proc: 'Rapid Fire!', daze: 'Dazed' },
  mage: { trainer: { piece: 't_sanctum', name: "Wizard's Sanctum" }, blurb: 'Cloth · Intellect · spells', bar: 'mana', weapons: ['ranged', 'quiver'], uses: RANGED_USES, quiver: 'Off hand', proc: 'Fingers of Frost!', daze: 'Chilled', spell: 0x9ae4ff },
  rogue: { trainer: { piece: 't_barracks_', name: 'barracks' }, blurb: 'Leather · Agility · blades', bar: 'energy', weapons: ['main', 'off'],
    uses: { shield: ['main'], two: [], dual: ['main', 'off'] }, proc: 'Riposte!', daze: 'Dazed' },
  priest: { trainer: { piece: 't_church_', name: 'church' }, blurb: 'Cloth · Intellect · holy and shadow', bar: 'mana', weapons: ['ranged', 'quiver'], uses: RANGED_USES, quiver: 'Off hand', proc: 'Surge of Light!', daze: 'Slowed', spell: 0xfff0b0 },
  warlock: { trainer: { piece: 't_hall_', name: 'Shadowed Hall' }, blurb: 'Cloth · Intellect · curses and a demon', bar: 'mana', weapons: ['ranged', 'quiver'], uses: RANGED_USES, quiver: 'Off hand', proc: 'Shadow Trance!', daze: 'Cowering', spell: 0xb070ff },
  paladin: { trainer: { piece: 't_church_', name: 'church' }, blurb: 'Plate · Strength · holy might', bar: 'mana', weapons: ['main', 'shield', 'two'],
    uses: { shield: ['main', 'shield'], two: ['two'], dual: ['main'] }, proc: 'Reckoning!', daze: 'Stunned' },
  shaman: { trainer: { piece: 't_grove_', name: 'Tree Shrine' }, blurb: 'Mail · Intellect · storms and totems', bar: 'mana', weapons: ['ranged', 'quiver'], uses: RANGED_USES, quiver: 'Off hand', proc: 'Clearcasting!', daze: 'Frozen', spell: 0x8ad0ff },
  druid: { trainer: { piece: 't_grove_', name: 'Tree Shrine' }, blurb: 'Leather · Agility · bear and cat', bar: 'rage', weapons: ['main', 'two'],
    uses: { shield: ['main'], two: ['two'], dual: ['main'] }, proc: 'Shred!', daze: 'Dazed' },
};
/** The class's bar in a style (the Druid's: Rage as a bear, Energy as a cat). */
/** Each class's colour, as WoW's: their name on the character select, and the light round their feet there. */
export const CLASS_COLOUR: Record<ClassId, string> = {
  knight: '#c69b6d', archer: '#aad372', mage: '#3fc7eb', rogue: '#fff468', priest: '#f4f4f4', paladin: '#f48cba', warlock: '#8788ee', druid: '#ff7c0a', shaman: '#3a8cf0',
};
export const barOf = (c: ClassId, style: Style) => (c === 'druid' && style === 'two' ? 'energy' : CLASS_UI[c].bar);
