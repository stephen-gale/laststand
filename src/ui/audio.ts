// Sound: recorded effects (public/sounds/, built by scripts/build-sounds.py from CC0 packs: Kenney's hits, thuds,
// leather and coins; real sword swings and blade clashes; footsteps for each kind of ground; hooves), layered with
// synthesised rumbles and chimes (Web Audio) for what the packs don't have, and quiet music now and then for each kind
// of ground (`setMusic`). A short reverb gives the hits some space. Starts on the first touch.
let ctx: AudioContext | null = null;
let master: GainNode;
let reverb: GainNode; // send to the reverb
let noise: AudioBuffer;
import { VOICE } from './voices';
import { asset } from './asset';

const VOLUME = 0.6;

/** Mute: all the game's sound off (remembered between visits). */
let muted = (() => { try { return localStorage.getItem('warrior-muted') === '1'; } catch { return false; } })();
export const isMuted = () => muted;
export function setMuted(on: boolean) {
  muted = on;
  try { localStorage.setItem('warrior-muted', on ? '1' : '0'); } catch { /* storage unavailable */ }
  if (ctx) master.gain.setTargetAtTime(on ? 0 : VOLUME, ctx.currentTime, 0.02);
}

/** Each sound and its recorded variations (one is picked at random each time). */
const n = (name: string, k: number) => Array.from({ length: k }, (_, i) => `${name}_${String(i).padStart(2, '0')}`);
const SAMPLES: Record<string, string[]> = {
  punch: [0, 1, 2, 3, 4].map(k => `impact_punch_medium_00${k}`),
  punchHeavy: [0, 1, 2, 3, 4].map(k => `impact_punch_heavy_00${k}`),
  plate: [0, 1, 2, 3, 4].map(k => `impact_plate_medium_00${k}`),
  plateHeavy: [0, 1, 2].map(k => `impact_plate_heavy_00${k}`),
  metal: [0, 1, 2, 3, 4].map(k => `impact_metal_medium_00${k}`),
  metalHeavy: [0, 1, 2].map(k => `impact_metal_heavy_00${k}`),
  bell: [0, 1, 2].map(k => `impact_bell_heavy_00${k}`),
  body: [0, 1, 2, 3, 4].map(k => `impact_soft_heavy_00${k}`),
  stone: [0, 1, 2, 3, 4].map(k => `impact_mining_00${k}`),
  wood: [0, 1, 2].map(k => `impact_wood_heavy_00${k}`),
  step: [0, 1, 2, 3, 4].map(k => `footstep_grass_00${k}`),
  leather: ['handle_small_leather', 'handle_small_leather_2'],
  coins: ['handle_coins', 'handle_coins_2'],
  cloth: ['cloth_1', 'cloth_2', 'cloth_3'],
  belt: ['belt_handle_1'],
  book: ['book_place_1', 'book_flip_1'],
  click: ['metal_click'],
  draw: ['draw_knife_1', 'draw_knife_2'],
  chop: ['chop'],
  swing: n('swing', 8), swingHeavy: n('swingheavy', 6), clash: n('clash', 8), shield: n('shield', 5), slice: n('slice', 2),
  rush: n('rush', 1), grunt: n('grunt', 6), armour: n('armour', 4), hoof: n('hoof', 8),
  step_stone: n('step_stone', 6), step_sand: n('step_sand', 6), step_leaves: n('step_leaves', 2), step_gravel: n('step_gravel', 4),
  step_mud: n('step_mud', 5), step_snow: n('step_snow', 7), step_concrete: n('step_concrete', 5),
};
/** What's underfoot: the footsteps for each kind of ground (with a second, quieter layer of some). */
export type Ground = 'town' | 'forest' | 'cave' | 'crypt' | 'swamp' | 'desert' | 'snow' | 'peaks' | 'haunted' | 'plains' | 'jungle' | 'cove' | 'canyons' | 'moonwood' | 'crater' | 'plague' | 'hinterlands' | 'barrens' | 'felwood';
/** The ground of a place (`State.place`: an area's kind, 'town', or `forest:N`). */
export const groundOf = (place: string | null): Ground => !place || place.startsWith('forest') ? 'forest' : place as Ground;
const STEPS: Record<Ground, [string, number, string?, number?]> = {
  // (Levels matched by ear-ish: each set's loudness measured and brought to about the grass's.)
  town: ['step_stone', 0.06], forest: ['step', 0.36, 'step_leaves', 0.06], cave: ['step_gravel', 0.24, 'step_stone', 0.05],
  crypt: ['step_concrete', 0.09], swamp: ['step_mud', 0.2, 'step', 0.1], desert: ['step_sand', 0.22], snow: ['step_snow', 0.15],
  peaks: ['step_gravel', 0.24], haunted: ['step', 0.36, 'step_leaves', 0.1], plains: ['step', 0.36, 'step_leaves', 0.04], jungle: ['step_mud', 0.14, 'step_leaves', 0.08], cove: ['step_sand', 0.22], canyons: ['step_gravel', 0.14, 'step_sand', 0.12], moonwood: ['step', 0.34, 'step_leaves', 0.12], crater: ['step_mud', 0.14, 'step_leaves', 0.06], plague: ['step', 0.36, 'step_gravel', 0.08], hinterlands: ['step', 0.36, 'step_gravel', 0.05], barrens: ['step', 0.3, 'step_sand', 0.1], felwood: ['step', 0.34, 'step_leaves', 0.08],
};
const buffers: Record<string, AudioBuffer[]> = {};
let voices = 0;

/** Load the recordings (in the background; until they arrive, only the synthesised layers play). */
function loadSamples(c: AudioContext) {
  const base = (f: string) => asset(`sounds/${f}`);
  for (const [key, files] of Object.entries(SAMPLES)) {
    buffers[key] = [];
    for (const f of files) {
      fetch(base(`${f}.ogg`)).then(r => r.arrayBuffer()).then(b => c.decodeAudioData(b)).then(buf => { buffers[key].push(buf); }).catch(() => {});
    }
  }
  // The premium recordings (scripts/build-sfx.py): one sprite, each cue's takes cut back out of it by sfx.json.
  Promise.all([fetch(base('sfx.json')).then(r => r.json() as Promise<Record<string, [number, number][]>>),
    fetch(base('sfx.ogg')).then(r => r.arrayBuffer()).then(b => c.decodeAudioData(b))]).then(([index, sprite]) => {
    const data = sprite.getChannelData(0), sr = sprite.sampleRate;
    const cut = new Map<string, AudioBuffer>(); // (aliases share their takes)
    for (const [cue, takes] of Object.entries(index)) {
      buffers[cue] = takes.map(([at, len]) => {
        const k = `${at}`;
        if (!cut.has(k)) {
          const a = Math.round(at * sr), n = Math.max(1, Math.round(len * sr));
          const buf = c.createBuffer(1, n, sr); buf.copyToChannel(data.subarray(a, a + n), 0); cut.set(k, buf);
        }
        return cut.get(k)!;
      });
    }
  }).catch(() => {});
}

/** Level trims for the recorded spells and moves (Steve, 2026-12-17: Death Coil too loud; the spells were 5-13 dB louder
 *  than a sword hit). Each cue's loudest 0.4 s in sfx.ogg was measured and brought down to its kind's level: casts to
 *  -21 dB, landings to -20 (the big fire ones -18), the bigger warrior moves to about -19.5 (Thunder Clap -17), all
 *  as loud as a sword hit's -22 or near it. Re-measure after rebuilding the sprite. */
const TRIM: Record<string, number> = { cast_arcaneBolt: 0.62, cast_fireBlast: 0.45, cast_fireball: 0.45, cast_frostbolt: 0.37, cast_hammer: 0.41, cast_hex: 0.73, cast_holy: 0.44, cast_iceLance: 0.41, cast_ignite: 0.39, cast_lightning: 0.35, cast_missiles: 0.49, cast_moonfire: 0.44, cast_pyroblast: 0.51, cast_rock: 0.62, cast_shadow: 0.42, cast_waterbolt: 0.36, land_arcaneBolt: 0.80, land_arcaneShot: 0.80, land_fireBlast: 0.35, land_fireball: 0.35, land_hammer: 0.45, land_hex: 0.52, land_ignite: 0.64, land_missiles: 0.55, land_pyroblast: 0.52, land_shadow: 0.74, land_waterbolt: 0.46, p_block: 0.88, p_charge: 0.50, p_hammerJustice: 0.47, p_parry: 0.84, p_swingHeavy: 0.46, p_thunderclap: 0.61, p_whirlwind: 0.83 };

/** Play one of a sound's recordings: `vol`, slightly varied pitch, `wet` of it to the reverb, `lp` (Hz) to soften it. */
function play(key: string, vol: number, { rate = 1, vary = 0.06, wet = 0.15, delay = 0, lp = 0 } = {}) {
  const list = buffers[key];
  held = null;
  if (!ctx || !list?.length || muted || voices >= 16) return; // (at most 16 recordings at once)
  const src = ctx.createBufferSource();
  src.buffer = list[Math.floor(Math.random() * list.length)];
  src.playbackRate.value = rate * (1 + (Math.random() * 2 - 1) * vary);
  const g = ctx.createGain(); g.gain.value = vol * (TRIM[key] ?? 1);
  if (lp) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = lp; src.connect(f).connect(g); } else src.connect(g);
  g.connect(master);
  if (wet > 0) { const w = ctx.createGain(); w.gain.value = wet; g.connect(w).connect(reverb); }
  voices++; src.onended = () => { voices--; };
  src.start(ctx.currentTime + delay);
  held = { src, g };
}

/** The recording play() started last (the Hearthstone's cast swell, faded out if the cast is broken). */
type Held = { src: AudioBufferSourceNode; g: GainNode };
let held: Held | null = null;
let hearthHum: Held | null = null;

/** All sound held while the app's in the background, and back when it returns. */
export function hushAudio(on: boolean) {
  if (!ctx) return;
  if (on) { void ctx.suspend(); track?.el.pause(); } else { void ctx.resume(); void track?.el.play().catch(() => {}); }
}

export function unlockAudio() {
  if (ctx) { if (ctx.state === 'suspended') void ctx.resume(); return; }
  ctx = new AudioContext();
  master = ctx.createGain();
  master.gain.value = muted ? 0 : VOLUME;
  const comp = ctx.createDynamicsCompressor();
  master.connect(comp).connect(ctx.destination);
  noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
  const d = noise.getChannelData(0);
  for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
  // A little space round the hits: a short, dark echo (a delay feeding back through a low-pass), far cheaper on a
  // phone than a convolution reverb.
  reverb = ctx.createGain(); reverb.gain.value = 0.5;
  const delay = ctx.createDelay(0.5); delay.delayTime.value = 0.09;
  const fb = ctx.createGain(); fb.gain.value = 0.35;
  const dark = ctx.createBiquadFilter(); dark.type = 'lowpass'; dark.frequency.value = 2200;
  reverb.connect(delay).connect(dark).connect(fb).connect(delay);
  dark.connect(master);
  loadSamples(ctx);
}

function burst(filter: BiquadFilterType, from: number, to: number, dur: number, vol: number, q = 1) {
  if (!ctx) return;
  const t = ctx.currentTime;
  const src = ctx.createBufferSource(); src.buffer = noise;
  const f = ctx.createBiquadFilter(); f.type = filter; f.Q.value = q;
  f.frequency.setValueAtTime(from, t); f.frequency.exponentialRampToValueAtTime(to, t + dur);
  const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  src.connect(f).connect(g).connect(master);
  src.start(t, Math.random() * 0.5); src.stop(t + dur);
}

function tone(type: OscillatorType, from: number, to: number, dur: number, vol: number, delay = 0) {
  if (!ctx) return;
  const t = ctx.currentTime + delay;
  const o = ctx.createOscillator(); o.type = type;
  o.frequency.setValueAtTime(from, t); o.frequency.exponentialRampToValueAtTime(to, t + dur);
  const g = ctx.createGain(); g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  o.connect(g).connect(master);
  o.start(t); o.stop(t + dur);
}

/** What a projectile is, for its sound: the Mage's spells and bolt, the Hunter's arrows, and the enemies' throws
 *  and spells. Each has a cast and a landing; until its recordings are in, the old synthesised sound stands in. */
export type Missile = 'arcaneBolt' | 'fireBlast' | 'frostbolt' | 'missiles' | 'ignite' | 'iceLance' | 'pyroblast'
  | 'bow' | 'arcaneShot' | 'killShot' | 'throw' | 'fireball' | 'waterbolt' | 'lightning' | 'shadow' | 'hex' | 'moonfire' | 'rock'
  | 'holy' | 'hammer';
/** The casters' spells, by the Hunter ability each is the twin of ('' is the auto attack's bolt). */
const SPELLS: Record<string, Record<string, Missile>> = {
  mage: { '': 'arcaneBolt', arcane: 'fireBlast', concussive: 'frostbolt', multishot: 'missiles', sting: 'ignite', rapidfire: 'iceLance', killshot: 'pyroblast' },
  priest: { '': 'holy', arcane: 'shadow', concussive: 'shadow', multishot: 'holy', sting: 'shadow', rapidfire: 'holy', killshot: 'holy' },
  warlock: { '': 'shadow', arcane: 'shadow', concussive: 'shadow', multishot: 'fireBlast', sting: 'shadow', rapidfire: 'shadow', killshot: 'shadow' },
  shaman: { '': 'lightning', arcane: 'lightning', concussive: 'frostbolt', multishot: 'lightning', sting: 'ignite', rapidfire: 'rock', killshot: 'pyroblast' },
};
/** A shot's sound, from its kind and ability (see `Shot` in the engine), and for the casters' spells, whose they are. */
export function missileOf(kind: string, ability?: string, cls = 'mage'): Missile {
  if (kind === 'spell') { const t = SPELLS[cls] ?? SPELLS.mage; return t[ability ?? ''] ?? t['']; }
  if (kind === 'arrow') return ability === 'arcane' ? 'arcaneShot' : ability === 'killshot' ? 'killShot' : 'bow';
  if (kind === 'bolt' || kind === 'axe' || kind === 'spear') return 'throw';
  return kind as Missile;
}
/** Has a sound got recordings loaded? */
const has = (key: string) => !!buffers[key]?.length;
/** Each missile's recorded cast and landing: [sound, volume] layers (sounds in SAMPLES, `cast_<missile>` and
 *  `land_<missile>`, when they're there). */
const castOf = (m: Missile) => `cast_${m}`, landOf = (m: Missile) => `land_${m}`;

let voiceAt = 0; // (when the last mob voice started: at most one every VOICE_GAP s, so a fight isn't a choir)
const VOICE_GAP = 0.45;

export const sfx = {
  /** A mob's voice: `a` its camp spotting you, `x` winding up a blow, `d` dying. The ones it lacks fall back on
   *  another (a death on its call pitched down); families with none of a kind stay quiet for it. */
  voice(type: string, kind: 'a' | 'x' | 'd') {
    if (!ctx || ctx.currentTime - voiceAt < (kind === 'd' ? 0.15 : VOICE_GAP)) return;
    const [fam, rate] = VOICE[type] ?? ['monster', 1];
    let key = `v_${fam}_${kind}`, r = rate;
    if (!has(key)) { if (kind === 'd' && has(`v_${fam}_a`)) { key = `v_${fam}_a`; r *= 0.8; } else if (kind === 'x' && has(`v_${fam}_a`)) key = `v_${fam}_a`; else return; }
    voiceAt = ctx.currentTime;
    play(key, kind === 'x' ? 0.45 : 0.6, { rate: r, vary: 0.07, wet: 0.12 });
  },
  /** The swing: a soft, low whoosh (the finisher a little deeper and longer). */
  swing(step: number) {
    if (has('p_swing')) { if (step === 2) play('p_swingHeavy', 0.6, { rate: 0.97, wet: 0.08 }); else play('p_swing', 0.5, { rate: 1 - step * 0.04, vary: 0.07, wet: 0.06 }); return; }
    if (step === 2) play('swingHeavy', 0.7, { rate: 0.95, wet: 0.08 }); else play('swing', 0.55, { rate: 1 - step * 0.05, vary: 0.08, wet: 0.06 }); },
  /** A sword hit: a meaty punch with the blade's bite (heavy: a heavier one with an armour clank). */
  hit(heavy: boolean, vol = 1) {
    if (has('p_hit')) { play(heavy ? 'p_hitHeavy' : 'p_hit', (heavy ? 0.95 : 0.8) * vol, { vary: 0.07, wet: 0.08 }); play(heavy ? 'punchHeavy' : 'punch', 0.35 * vol, { rate: 0.85 }); return; }
    play(heavy ? 'punchHeavy' : 'punch', heavy ? 1.2 : 1.0, { rate: heavy ? 0.9 : 1 });
    play('slice', heavy ? 0.4 : 0.3, { rate: heavy ? 0.85 : 1, vary: 0.1, wet: 0.05 });
    if (heavy) play('plate', 0.55, { rate: 0.85 });
  },
  kill() { play('body', 1.2, { rate: 0.85 }); play('cloth', 0.4); },
  /** The charge: a grunt, a rush of air and armour rattling as he goes. */
  charge() {
    if (has('p_charge')) { play('p_charge', 0.8, { vary: 0.05, wet: 0.1 }); play('armour', 0.15, { delay: 0.05 }); play('armour', 0.12, { delay: 0.2 }); return; }
    play('grunt', 0.3, { vary: 0.04, wet: 0.05 }); play('rush', 0.8, { vary: 0.08, wet: 0.1 }); play('armour', 0.15, { delay: 0.05 }); play('armour', 0.12, { delay: 0.2 }); },
  /** Slamming into them: a heavy body blow, the shield and a thump. */
  chargeHit() {
    if (has('p_chargeHit')) { play('p_chargeHit', 1.0, { rate: 0.9, wet: 0.15 }); play('shield', 0.4, { rate: 0.9, wet: 0.2 }); return; }
    play('punchHeavy', 1.4, { rate: 0.8 }); play('shield', 0.7, { rate: 0.9, wet: 0.2 }); play('wood', 0.6, { rate: 0.75 }); },
  /** A blow caught on the shield. */
  blocked() { if (has('p_block')) { play('p_block', 0.85, { wet: 0.2 }); return; } play('shield', 1.0, { wet: 0.2 }); play('metal', 0.5); },
  /** A parry: blade rings on blade, and a bright bell. */
  parry() { if (has('p_parry')) { play('p_parry', 0.8, { wet: 0.3 }); return; } play('clash', 1.2, { wet: 0.3 }); play('bell', 0.55, { rate: 1.15, wet: 0.35 }); },
  /** Overpower ready: a blade scraped bright (recorded; the old noise burst until the sprite loads). */
  overpower() { if (has('u_scrape')) play('u_scrape', 0.45, { rate: 1.1, wet: 0.1 }); else burst('bandpass', 380, 1600, 0.2, 0.25, 1); play('draw', 2); },
  hurt() { play('punch', 1.1, { rate: 0.75 }); play('cloth', 0.5); },
  /** A footstep on whatever's underfoot (the view calls this as the warrior walks). */
  step(ground: Ground) {
    const [a, va, b, vb] = STEPS[ground];
    play(a, va, { vary: 0.1, wet: ground === 'cave' || ground === 'crypt' ? 0.2 : 0.04, lp: ground === 'town' ? 1800 : 0 }); // (the city's cobbles a soft scuff, not a clack: Steve)
    if (b) play(b, vb!, { vary: 0.12, wet: 0.03 });
  },
  /** Hooves: a clop on the ground, with the ground's own footstep under it. */
  hoof(ground: Ground) { play('hoof', ground === 'town' ? 0.12 : 0.25, { vary: 0.08, wet: 0.05, lp: ground === 'town' ? 2400 : 0 }); const [a, va] = STEPS[ground]; play(a, va * 0.5, { rate: 0.75, vary: 0.1 }); },
  mount() { play('leather', 0.9); play('cloth', 0.5, { delay: 0.04 }); play('belt', 0.5, { delay: 0.08 }); },
  dismount() { play('cloth', 0.6); play('step', 0.5, { rate: 0.8, delay: 0.06 }); },
  /** Menus: putting an item on, learning a talent, a button. */
  equip() { if (has('u_equip')) { play('u_equip', 0.6, { wet: 0 }); play('belt', 0.4, { delay: 0.05 }); return; } play('belt', 0.6); play('cloth', 0.35, { delay: 0.05 }); },
  /** Copper looted off bodies: a few coins, softly. */
  coin() { play('coins', 0.45, { rate: 1.15, vary: 0.06 }); },
  sell() { if (has('u_sell')) { play('u_sell', 0.7, { wet: 0 }); return; } play('coins', 0.8); play('leather', 1); },
  learn() { play(has('u_learn') ? 'u_learn' : 'book', 0.6, { wet: 0 }); if (!has('u_learn')) tone('triangle', 660, 990, 0.12, 0.08, 0.05); },
  /** The parry window opening: a short bright tick. */
  cue() { tone('sine', 1320, 1320, 0.06, 0.12); },
  /** A skeleton brute winding up: its blade dragged back, low (recorded; a rising tone until the sprite loads). */
  windup() { if (has('u_scrape')) play('u_scrape', 0.35, { rate: 0.8, wet: 0.15, lp: 3000 }); else tone('sine', 220, 330, 0.25, 0.06); },
  /** Level-up: our own fanfare in the spirit of WoW's: a deep boom, a swelling brass-and-choir major chord that
   *  opens up, a rising run of bells shimmering over it, all in a big reverb. About 3 s. */
  ding() {
    if (has('u_levelUp')) { play('u_levelUp', 0.75, { vary: 0, wet: 0.35 }); return; } // (a gong, a soaring chord and a bright shimmer: recorded)
    if (!ctx) return;
    const t0 = ctx.currentTime;
    // The boom underneath.
    tone('sine', 110, 40, 0.8, 0.7);
    // Brass: detuned saws through a filter that opens as the chord swells, held, then fading.
    const brass = (f: number, vol: number, at: number, dur: number) => {
      const f2 = ctx!.createBiquadFilter(); f2.type = 'lowpass'; f2.Q.value = 2;
      f2.frequency.setValueAtTime(300, t0 + at); f2.frequency.exponentialRampToValueAtTime(3200, t0 + at + 0.35); f2.frequency.exponentialRampToValueAtTime(1200, t0 + at + dur);
      const g = ctx!.createGain();
      g.gain.setValueAtTime(0.0001, t0 + at); g.gain.exponentialRampToValueAtTime(vol, t0 + at + 0.12); g.gain.setValueAtTime(vol, t0 + at + dur * 0.5); g.gain.exponentialRampToValueAtTime(0.0001, t0 + at + dur);
      f2.connect(g); g.connect(master); const w = ctx!.createGain(); w.gain.value = 0.5; g.connect(w).connect(reverb);
      for (const d of [-7, 7]) { const o = ctx!.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f; o.detune.value = d; o.connect(f2); o.start(t0 + at); o.stop(t0 + at + dur); }
    };
    // Choir: soft vowels (filtered triangles with a slow vibrato).
    const choir = (f: number, vol: number, at: number, dur: number) => {
      const o = ctx!.createOscillator(); o.type = 'triangle'; o.frequency.value = f;
      const lfo = ctx!.createOscillator(), depth = ctx!.createGain(); lfo.frequency.value = 5.2; depth.gain.value = f * 0.008; lfo.connect(depth).connect(o.frequency);
      const bp = ctx!.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = 900; bp.Q.value = 0.8;
      const g = ctx!.createGain(); g.gain.setValueAtTime(0.0001, t0 + at); g.gain.exponentialRampToValueAtTime(vol, t0 + at + 0.35); g.gain.exponentialRampToValueAtTime(0.0001, t0 + at + dur);
      o.connect(bp).connect(g); g.connect(master); const w = ctx!.createGain(); w.gain.value = 0.7; g.connect(w).connect(reverb);
      o.start(t0 + at); lfo.start(t0 + at); o.stop(t0 + at + dur); lfo.stop(t0 + at + dur);
    };
    // A quick pickup into the chord, then the chord (C major), lifting to the octave.
    [262, 330, 392].forEach((f, k) => brass(f, 0.07, k * 0.07, 0.35));
    [262, 330, 392, 523].forEach(f => brass(f, 0.075, 0.22, 2.4));
    [131, 196].forEach(f => brass(f, 0.06, 0.22, 2.4));
    [523, 659, 784].forEach(f => choir(f, 0.09, 0.25, 2.6));
    // Bells: a rising run, each with a metallic overtone, shimmering on top.
    [1047, 1319, 1568, 2093, 2637, 3136].forEach((f, k) => {
      const at = 0.3 + k * 0.08;
      tone('triangle', f, f, 1.2, 0.06, at); tone('sine', f * 2.76, f * 2.76, 0.6, 0.02, at);
    });
    burst('highpass', 6000, 9000, 1.6, 0.05, 1); // a fine shimmer of air
  },
  twang() { tone('triangle', 220, 140, 0.09, 0.18); burst('highpass', 3000, 1500, 0.06, 0.12); },
  fireball() { burst('lowpass', 600, 1800, 0.4, 0.35); },
  /** Thunderclap: the slam on stone and wood, a crack, and a long rumble. */
  thunderclap() {
    if (has('p_thunderclap')) { play('p_thunderclap', 1.0, { vary: 0.04, wet: 0.35 }); burst('lowpass', 700, 50, 1.0, 0.25); return; }
    play('stone', 1.4, { rate: 0.7, wet: 0.4 }); play('wood', 1.1, { rate: 0.6, wet: 0.3 }); play('punchHeavy', 1.1, { rate: 0.6 });
    burst('lowpass', 900, 50, 1.0, 0.45); // the rumble after
  },
  /** Whirlwind: a whoosh for each turn of the blade, rising a little each time. */
  whirlwind(hit: number) {
    if (has('p_whirlwind')) { play('p_whirlwind', 0.7, { rate: 1 + hit * 0.08, vary: 0.03 }); play('draw', 0.6, { rate: 1 + hit * 0.08 }); return; }
    burst('bandpass', 420 + hit * 90, 1500 + hit * 200, 0.28, 0.3, 1.2); play('draw', 0.9, { rate: 1 + hit * 0.08 }); },
  /** A skeleton getting up off the crypt floor: a dry rattle of bones. */
  awaken() { play('wood', 0.45, { rate: 1.9, vary: 0.15 }); play('stone', 0.3, { rate: 1.6, delay: 0.12, vary: 0.2 }); },
  /** A quest item: a soft rising chime (the last one's flourish is questReady's, which comes with it). */
  questItem(last: boolean) {
    if (has('u_questItem')) { play('u_questItem', 0.3, { rate: 1.12, vary: 0.03, wet: 0.1 }); return; } // (a small hand bell, softly)
    tone('sine', 880, 1175, 0.12, 0.08); if (last && !has('u_questReady')) [988, 1319, 1568].forEach((f, k) => tone('triangle', f, f, 0.35, 0.09, k * 0.09)); },
  /** All of a quest's objectives done: a harp's glissando ringing out (Steve, 2026-12-18: the synth arpeggio it
   *  replaces sounded like a mobile game); the old arpeggio if the sprite hasn't loaded. */
  questReady() { if (has('u_questReady')) play('u_questReady', 0.6, { vary: 0, wet: 0.25 }); else this.questItem(true); },
  /** Not enough rage (or mana, energy): a dull knock of wood, not a buzzer. */
  noRage() { play('wood', 0.35, { rate: 0.7, wet: 0, lp: 1500 }); },
  /** A quest taken: a page turned and a faint rising chime (quieter: Steve, 2026-12-17). */
  questAccept() {
    if (has('u_questAccept')) { play('u_questAccept', 0.5, { vary: 0.03, wet: 0.05, lp: 4500 }); return; } // (an old book's page turned)
    play('book', 0.3, { wet: 0.05, lp: 3500 }); [587, 784, 988].forEach((f, k) => tone('sine', f, f, 0.22, 0.03, 0.05 + k * 0.08)); },
  /** Speaking to someone (a quest giver, the flight master, a trainer, the smith): a soft rustle of cloth and paper, as
   *  they turn to you (Steve, 2026-12-17: not the learning chime it was). */
  talk() { play('cloth', 0.35, { wet: 0, lp: 3000 }); play('book', 0.15, { delay: 0.06, wet: 0, lp: 2500, rate: 1.1 }); },
  /** A quest handed in: coins and a bright little fanfare. */
  questDone() {
    if (has('u_questDone')) { play('u_questDone', 0.9, { vary: 0, wet: 0.2 }); return; } // (a sack of coins and a hand bell ringing out)
    play('coins', 0.8); [523, 659, 784, 1047, 1319].forEach((f, k) => tone('triangle', f, f, 0.4, 0.1, k * 0.07)); tone('sine', 2093, 2093, 0.8, 0.03, 0.35); },
  /** The Hearthstone's cast: a soft hum that rises with it; stopped short, it drops away. */
  hearth(on: boolean) {
    if (has('u_hearthCast')) {
      // A low swell rising with the cast (recorded); stopped short, it fades away.
      if (on) { play('u_hearthCast', 0.4, { vary: 0, wet: 0.2 }); hearthHum = held; }
      else if (hearthHum && ctx) { const { src, g } = hearthHum; g.gain.setTargetAtTime(0, ctx.currentTime, 0.12); src.stop(ctx.currentTime + 0.6); hearthHum = null; }
      return;
    }
    if (on) { tone('sine', 220, 440, 2.5, 0.06); tone('triangle', 660, 880, 2.5, 0.025, 0.3); } else tone('sine', 330, 160, 0.25, 0.06); },
  /** Arriving home: a bright shimmer and a whoosh. */
  /** Enter world: a drum struck with a dragon's roar rising out of it (recorded; a deep boom until the sprite loads). */
  enterWorld() {
    if (has('u_enterWorld')) { play('u_enterWorld', 0.8, { vary: 0, wet: 0.3 }); return; }
    tone('sine', 90, 35, 1.2, 0.8);
  },
  hearthed() {
    if (has('u_hearthed')) { play('u_hearthed', 0.75, { vary: 0, wet: 0.3 }); return; }
    burst('bandpass', 400, 3000, 0.7, 0.3, 1.2); [784, 1047, 1319, 1568].forEach((f, k) => tone('sine', f, f, 0.7, 0.06, 0.05 + k * 0.05)); },
  /** A projectile let go: its own recording, else the old twang or whoosh. */
  cast(m: Missile) {
    if (has(castOf(m))) { play(castOf(m), 0.6, { vary: 0.05, wet: 0.12 }); return; }
    if (m === 'bow' || m === 'arcaneShot' || m === 'killShot' || m === 'throw' || m === 'hammer') this.twang(); else this.fireball();
  },
  /** A projectile landing (only recorded: the sparks carry it until then). */
  land(m: Missile) { if (has(landOf(m))) play(landOf(m), 0.7, { vary: 0.05, wet: 0.15 }); },
  /** A holy chime (a quest's blessing). */
  holy() {
    if (has('u_shrine')) { play('u_shrine', 0.7, { vary: 0, wet: 0.3 }); return; }
    [523, 659, 784, 1047].forEach((f, k) => tone('sine', f, f, 0.6, 0.12, k * 0.07)); burst('bandpass', 800, 3000, 0.6, 0.2, 2); },
  drop() { if (has('u_drop')) { play('u_drop', 0.5, { vary: 0.08, wet: 0.1 }); return; } tone('sine', 880, 1320, 0.25, 0.12); tone('triangle', 1320, 1760, 0.3, 0.08, 0.08); },
  /** An epic (the BiS set) dropping: a deep boom, a bright rising swell and magic bells ringing out (recorded; the
   *  synthesised one stands in until it loads). */
  epicDrop() {
    if (has('u_epicDrop')) { play('u_epicDrop', 1.0, { vary: 0, wet: 0.35 }); return; }
    burst('lowpass', 400, 50, 1.2, 0.7); tone('sine', 65, 45, 1.2, 0.3);
    [392, 494, 587, 784, 988, 1175].forEach((f, k) => { tone('triangle', f, f, 1.6 - k * 0.1, 0.09, 0.15 + k * 0.09); tone('sine', f * 2, f * 2, 1.0, 0.025, 0.15 + k * 0.09); });
    burst('highpass', 5000, 9000, 1.8, 0.06, 0.8);
  },
  /** Picking up an item: leather and a jingle, and a little chime. */
  pickup() { if (has('u_pickup')) { play('u_pickup', 0.55, { wet: 0 }); play('leather', 0.9); return; } play('leather', 1.4); play('coins', 0.3, { delay: 0.04 }); tone('triangle', 990, 1320, 0.15, 0.06, 0.06); },
  blast() { play('stone', 1.2, { rate: 0.8, wet: 0.3 }); burst('lowpass', 900, 60, 0.6, 0.35); },
  /** Another character picked on the character select: they step up to the dais, a soft shuffle of cloth and gear with
   *  a low, warm note under it (Steve, 2026-12-17: not the menu beep). */
  select() { play('cloth', 0.4, { wet: 0.1, lp: 3500 }); play('armour', 0.1, { delay: 0.06, wet: 0.1, lp: 3000 }); if (has('u_click')) return; /* (recorded set loaded: no tones) */ tone('sine', 392, 392, 0.7, 0.035, 0.02); tone('sine', 587, 587, 0.6, 0.02, 0.06); },
  /** A flight chosen at the flight master: the creak of the saddle and a soft rush of wings, with a gentle rising
   *  note (Steve, 2026-12-17: not the menu beep). */
  fly() { play('leather', 0.4, { wet: 0.05, lp: 3000 }); if (has('u_fly')) { play('u_fly', 0.5, { vary: 0.03, wet: 0.1, lp: 3000, delay: 0.05 }); return; } burst('bandpass', 350, 1300, 0.7, 0.07, 0.8); tone('sine', 440, 440, 0.5, 0.025, 0.05); tone('sine', 659, 659, 0.7, 0.025, 0.18); },
  /** A button: a soft, worn click (recorded; the old beep until the sprite loads). */
  pick() { if (has('u_click')) play('u_click', 0.7, { vary: 0.04, wet: 0 }); else tone('triangle', 660, 990, 0.12, 0.2); },
  /** The Chieftain rising: a low rumble and a horn-like swell. */
  bossRises() {
    if (has('u_bossRises')) { play('u_bossRises', 0.9, { vary: 0, wet: 0.3 }); return; }
    burst('lowpass', 300, 60, 1.6, 0.9); tone('sawtooth', 82, 98, 1.4, 0.18); tone('sawtooth', 123, 147, 1.4, 0.1); },
  /** A camp cleared, an achievement earned: an old horn blown (recorded). */
  clear() { if (has('u_clear')) { play('u_clear', 0.45, { vary: 0, wet: 0.3 }); return; } [523, 659, 784, 1047].forEach((f, k) => tone('triangle', f, f, 0.35, 0.18, k * 0.09)); },
  die() {
    if (has('u_die')) { play('u_die', 0.8, { vary: 0, wet: 0.3 }); play('plateHeavy', 0.8, { rate: 0.8, delay: 0.35 }); return; }
    play('body', 1.3, { rate: 0.7, wet: 0.3 }); play('plateHeavy', 0.9, { rate: 0.8, delay: 0.25 }); },
  /** Release Spirit: a soft airy fall of high, hollow notes (synthesised). */
  release() { if (has('u_release')) { play('u_release', 0.45, { vary: 0, wet: 0.3 }); return; } burst('bandpass', 1800, 600, 1.4, 0.12); [1175, 988, 784, 587].forEach((f, k) => tone('sine', f, f * 0.98, 0.9, 0.07, k * 0.16)); },
  /** Resurrect: a warm rising chord, back among the living. */
  revive() { if (has('u_revive')) { play('u_revive', 0.5, { vary: 0, wet: 0.3 }); return; } burst('lowpass', 500, 1600, 0.8, 0.15); [392, 494, 587, 784].forEach((f, k) => tone('triangle', f, f, 0.7, 0.12, k * 0.07)); },
};

/** Music (scripts/build-music.py), as WoW's (Steve, 2026-12-17: "very subtle and can sometimes be mistaken for just
 *  ambience"): slow, soft, drum-free pieces, two or three to each kind of ground, played quietly one at a time with long
 *  silences between. A little while after you arrive somewhere one fades in, plays through once and ends; the next
 *  comes a minute or few later. Walking into another ground fades the piece out; that ground's own starts after a
 *  pause. Ducked while paused or fallen; none on the home screens. Each is fetched the first time it's needed. */
let musicGain: GainNode | null = null;
let track: { key: string; el: HTMLAudioElement; gain: GainNode } | null = null;
/** The music's loudness at Normal (Settings → Music scales it), well under the ambience's beds. */
const MUSIC_VOLUME = 0.45; // (0.2 at first: lost under the ambience; Steve, 2026-12-17: "I don't hear any music")
/** Seconds of quiet before the first piece on arriving, and between one piece and the next. */
const MUSIC_FIRST: [number, number] = [3, 8], MUSIC_GAP: [number, number] = [45, 110];
/** Settings → Music: how loud, or off. */
export const MUSIC_LEVELS = [{ name: 'Off', k: 0 }, { name: 'Quiet', k: 0.5 }, { name: 'Normal', k: 1 }, { name: 'Louder', k: 1.7 }];
const MUSIC_KEY = 'questfall-music';
let musicLevel = (() => { try { const i = Number(localStorage.getItem(MUSIC_KEY) ?? 2); return i >= 0 && i < MUSIC_LEVELS.length ? i : 2; } catch { return 2; } })();
export const musicSetting = () => musicLevel;
export function setMusicSetting(i: number) {
  musicLevel = i; try { localStorage.setItem(MUSIC_KEY, String(i)); } catch { /* private mode */ }
  if (!MUSIC_LEVELS[i].k && track) { const old = track; track = null; fadeOut(old, 1.5); }
}
/** How many pieces a ground has (music_<key>.ogg, then music_<key>_2.ogg and so on). */
const TRACKS: Partial<Record<Ground, number>> = {
  town: 2, plains: 3, forest: 3, moonwood: 3, cave: 2, crypt: 2, haunted: 3, swamp: 2, desert: 2, snow: 3, peaks: 2,
  jungle: 2, cove: 2, canyons: 2, hinterlands: 2, felwood: 2,
};
/** The grounds still without their own borrow a neighbour's. */
const BORROW: Partial<Record<Ground, Ground>> = { crater: 'jungle', plague: 'crypt', barrens: 'desert' };
const nextTrack: Partial<Record<string, number>> = {};
let musicKey: Ground | null = null, musicAt = 0;
const between = ([a, b]: [number, number]) => a + Math.random() * (b - a);
function fadeOut(old: NonNullable<typeof track>, fade: number) {
  const t = ctx!.currentTime;
  old.gain.gain.cancelScheduledValues(t); old.gain.gain.setValueAtTime(old.gain.gain.value, t); old.gain.gain.linearRampToValueAtTime(0, t + fade);
  setTimeout(() => { old.el.pause(); old.el.src = ''; old.gain.disconnect(); }, fade * 1000 + 200);
}
function startTrack(key: Ground) {
  if (!ctx || !musicGain) return;
  const n = TRACKS[key] ?? 1, k = (nextTrack[key] ??= Math.floor(Math.random() * n)) % n;
  nextTrack[key] = k + 1;
  const el = new Audio(asset(`sounds/music_${key}${k ? `_${k + 1}` : ''}.ogg`));
  el.crossOrigin = 'anonymous';
  const t = ctx.currentTime, gain = ctx.createGain(); gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(1, t + 6);
  ctx.createMediaElementSource(el).connect(gain).connect(musicGain);
  const mine = { key, el, gain };
  // (At its end, quiet for a while: the next is due after the gap.)
  const done = () => { if (track !== mine) return; gain.disconnect(); track = null; musicAt = ctx!.currentTime + between(MUSIC_GAP); };
  el.addEventListener('ended', done); el.addEventListener('error', done);
  void el.play().catch(done);
  track = mine;
}
/** Each frame: the ground you're on (null: no music, as on the home screens) and whether it's hushed. */
export function setMusic(ground: Ground | null, ducked = false) {
  if (!ctx) return;
  if (!musicGain) { musicGain = ctx.createGain(); musicGain.gain.value = 0; musicGain.connect(master); }
  const level = MUSIC_LEVELS[musicLevel].k;
  musicGain.gain.setTargetAtTime(MUSIC_VOLUME * level * (ducked ? 0.35 : 1), ctx.currentTime, 0.3);
  const key = ground ? BORROW[ground] ?? ground : null, t = ctx.currentTime;
  if (key !== musicKey) {
    musicKey = key; musicAt = t + between(MUSIC_FIRST);
    if (track) { const old = track; track = null; fadeOut(old, 4); }
  }
  if (key && !track && level && !ducked && t > musicAt) startTrack(key);
}

/** Ambience (scripts/build-sfx.py): a looping bed for each kind of ground under the music (amb_<ground>.ogg, loaded when
 *  first wanted), a camp's fire crackling louder as you near it, the abbey's bells now and then in the city (louder by
 *  the church), and thunder rolling over the haunted woods' storm. */
const AMB_VOLUME = 0.28, FIRE_NEAR = 16; // (halved 2026-12-17: Steve, still too loud)
/** Calm places (the city and the home screens; Steve, 2026-12-17: "everything calmer and more subtle"): the ambience
 *  at `level` of its usual loudness, its highs rolled off above `lp` Hz (no buzzing insects or snapping fire up
 *  front), a fire's crackle no louder than `fire`. Elsewhere only the harshest highs go. */
const CALM = { level: 0.6, lp: 2200, fire: 0.08 }, WILD_LP = 8000;
/** Grounds that borrow another's bed. The city and the Goldmeadows had a countryside bed full of buzzing insects
 *  (Steve, 2026-12-17: "sounds like there's bees. Remove that sound"): both now have the forest's gentle wind in the leaves. */
const AMB_OF: Partial<Record<Ground, string>> = { crypt: 'haunted', town: 'forest', plains: 'forest' };
/** Grounds that hear only the wind of their bed, everything above `lp` Hz gone: no birdsong in the Goldmeadows or the
 *  city (Steve, 2026-12-17: "The birdsong in the first zone is annoying"). */
const WIND_ONLY: Partial<Record<Ground, number>> = { plains: 600, town: 600 };
const beds: Record<string, Promise<AudioBuffer | null>> = {};
const bedOf = (key: string) => beds[key] ??= fetch(asset(`sounds/amb_${key}.ogg`)).then(r => r.arrayBuffer()).then(b => ctx!.decodeAudioData(b)).catch(() => null);
type Loop = { key: string; gain: GainNode; src?: AudioBufferSourceNode; dead?: boolean };
let ambGain: GainNode | null = null, ambLp: BiquadFilterNode | null = null, bed: Loop | null = null, fire: Loop | null = null, nextBells = 0, nextThunder = 0;
function loop(key: string, into: GainNode, fadeIn: number, level = 1): Loop {
  const t = ctx!.currentTime, gain = ctx!.createGain(); gain.gain.setValueAtTime(0, t); gain.gain.linearRampToValueAtTime(level, t + fadeIn); gain.connect(into);
  const l: Loop = { key, gain };
  void bedOf(key).then(buf => {
    if (!buf || !ctx || l.dead) return;
    const src = ctx.createBufferSource(); src.buffer = buf; src.loop = true; src.connect(gain);
    src.start(ctx.currentTime, Math.random() * buf.duration); l.src = src; // (from anywhere in it, so it never sounds the same twice)
  });
  return l;
}
function stop(l: Loop, fade: number) {
  l.dead = true;
  const t = ctx!.currentTime; l.gain.gain.cancelScheduledValues(t); l.gain.gain.setValueAtTime(l.gain.gain.value, t); l.gain.gain.linearRampToValueAtTime(0, t + fade);
  setTimeout(() => { try { l.src?.stop(); } catch { /* (never started) */ } l.gain.disconnect(); }, fade * 1000 + 200);
}
/** Each frame: the ground you're on (null: none), how far the nearest camp fire and church are (Infinity: none),
 *  whether it's hushed (paused or fallen), and whether it's a home screen: there only a fire crackling softly, no
 *  birdsong or wind (Steve, 2026-12-17), whatever the homeland. */
export function setAmbience(ground: Ground | null, near: { fire: number; church: number }, ducked = false, menu = false) {
  if (!ctx) return;
  if (!ambGain || !ambLp) {
    ambLp = ctx.createBiquadFilter(); ambLp.type = 'lowpass'; ambLp.frequency.value = WILD_LP; ambLp.Q.value = 0.7; ambLp.connect(master);
    ambGain = ctx.createGain(); ambGain.gain.value = AMB_VOLUME; ambGain.connect(ambLp);
  }
  const t = ctx.currentTime;
  const key = menu ? 'fire' : ground ? AMB_OF[ground] ?? ground : null, calm = menu || ground === 'town';
  ambGain.gain.setTargetAtTime(AMB_VOLUME * (ducked ? 0.35 : 1) * (calm ? CALM.level : 1), t, 0.3);
  ambLp.frequency.setTargetAtTime(!menu && ground && WIND_ONLY[ground] || (calm ? CALM.lp : WILD_LP), t, 0.3);
  if ((bed?.key ?? null) !== key) { if (bed) stop(bed, 2.5); bed = key ? loop(key, ambGain, 3) : null; }
  if (!key || menu) { if (fire) { stop(fire, 1); fire = null; } return; }
  // The fire: started on first coming near one, its level following the nearest.
  const f = Math.max(0, 1 - near.fire / FIRE_NEAR);
  if (!fire && f > 0) fire = loop('fire', ambGain, 0.5, 0);
  if (fire) fire.gain.gain.setTargetAtTime(Math.min(f * f * 0.8, calm ? CALM.fire : Infinity), t, 0.25);
  if (ducked) return;
  if (ground === 'town') {
    // (Now and then, far off: a soft toll every few minutes, never loud even by the church.)
    if (!nextBells) nextBells = t + 60 + Math.random() * 60;
    else if (t > nextBells) { nextBells = t + 150 + Math.random() * 120; play('a_bells', Math.max(0.08, Math.min(0.3, 0.3 * (1 - near.church / 90))), { vary: 0, wet: 0.35, lp: 2500 }); }
  } else nextBells = 0;
  if (key === 'haunted') {
    if (!nextThunder) nextThunder = t + 15 + Math.random() * 20;
    else if (t > nextThunder) { nextThunder = t + 25 + Math.random() * 40; play('a_thunder', 0.3, { vary: 0.1, wet: 0.2 }); }
  } else nextThunder = 0;
}

/** Short buzzes on Android (ignored where unsupported). */
export function buzz(pattern: number | number[]) {
  try { navigator.vibrate?.(pattern); } catch { /* not supported */ }
}
