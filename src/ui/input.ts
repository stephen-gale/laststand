// One-thumb touch controls. The big Charge button doubles as the movement wheel: tap it to Charge, or press and drag
// it to walk that way. Dragging anywhere else below the top of his head also moves (a floating stick appears under
// your thumb); swiping left or right above him turns the camera round him instead (he stays put): swipe right and the
// view turns right (not dragged like a map, Steve 2026-12-18). The ability buttons are taps
// (they go off as the thumb lifts); holding one (or Charge, without dragging) for HOLD_MS shows its tooltip instead, gone
// as the thumb lifts, with nothing used. The next and previous target buttons act as they're touched. Keyboard for
// testing on a computer (WASD move, J attack, 1–7 the abilities in ABILITY_IDS order, O the style button, Tab and
// Shift+Tab the next and previous target, Num Lock auto-run). Auto-run (its own button, as WoW's Num Lock): on, he runs
// on the way the camera looks till it's tapped off, you push to move, or the Hearthstone is cast; swiping above him,
// or over him (down to his feet), steers it: swipe right and he heads right.
import type { Input, Vec } from '../engine/types';
import { ABILITY_IDS, type AbilityId } from '../engine/tuning';

/** How far the camera turns for a swipe across the whole screen (radians). */
export const LOOK_SWIPE = Math.PI * 1.1;
/** Pixels the thumb must move before the warrior runs (then always at full speed). */
const STICK_DEAD = 8;
const STICK_R = 56; // px the knob can travel
/** How long a button is held before its tooltip shows (ms); lifting sooner is a tap. */
export const HOLD_MS = 420;

export class Controls {
  private move: Vec = { x: 0, z: 0 };
  private stickId: number | null = null;
  private origin = { x: 0, y: 0 };
  private held = { strike: false };
  private pressed = { style: false, strike: false };
  private ability: AbilityId | null = null; // (the last tapped, kept until a tick uses it)
  private target: number | null = null; // (an enemy tapped, kept until a tick uses it)
  private cycle: 1 | -1 | null = null; // (the next or previous target button, kept until a tick uses it)
  private tapAt = { x: 0, y: 0, t: 0 };
  /** A tap on the world (not a drag): the enemy there, if any (main.ts finds it on screen). */
  enemyAt: (x: number, y: number) => number | null = () => null;
  /** A tap on the world: a quest giver there? (main.ts speaks to them and says so; then it's not a tap on an enemy.) */
  npcAt: (x: number, y: number) => boolean = () => false;
  /** The screen height above which a drag turns the camera (the top of his head; main.ts finds it on screen). */
  lookAbove: () => number = () => innerHeight * 0.45;
  /** While auto-running, touches that start above this screen y (just below his feet) steer too, not the stick. */
  lookAboveAuto: () => number = () => -1;
  /** Called with how far to turn the camera (radians) as a swipe above him goes. */
  onLook: (dYaw: number) => void = () => {};
  private looking = false; private lookX = 0;
  // Strike's wheel: 'pending' until the thumb either lifts (a tap), stays put (a held combo) or drags (walking).
  private wheel: { id: number; x: number; y: number; t: number; mode: 'pending' | 'tip' | 'move' } | null = null;
  /** Holding a button: its timer till the tooltip shows, and whether it has. */
  private holdTimer = 0; private tipShown = false;
  /** Show a button's tooltip (held: `big` is Charge's, else the ability's id), and hide it. */
  onHold: (name: string, el: HTMLElement) => void = () => {};
  onHoldEnd: () => void = () => {};
  private wheelMove: Vec = { x: 0, z: 0 };
  private keys = new Set<string>();
  /** Auto-run: on, he runs the way the camera looks with no thumb on the screen (main.ts steers it by the camera). */
  autoRun = false;
  /** Called as auto-run turns on or off (main.ts lights its button). */
  onAutoRun: (on: boolean) => void = () => {};
  /** Turn auto-run on or off. */
  setAutoRun(on: boolean) { if (this.autoRun === on) return; this.autoRun = on; this.onAutoRun(on); }
  onFirstTouch: () => void = () => {};

  /** The class's moves, for the keys 1–8, and the big button's (Charge, or the Archer's Arcane Shot). */
  keyIds: readonly AbilityId[] = ABILITY_IDS;
  big: AbilityId = 'charge';
  constructor(zone: HTMLElement, private base: HTMLElement, private knob: HTMLElement, buttons: Partial<Record<'big' | 'style' | 'next' | 'prev' | AbilityId, HTMLElement>>) {
    zone.addEventListener('pointerdown', e => this.stickDown(e));
    window.addEventListener('pointermove', e => this.stickMove(e));
    window.addEventListener('pointerup', e => this.stickUp(e));
    window.addEventListener('pointercancel', e => this.stickUp(e));
    this.setupWheel(buttons.big!);
    for (const [name, el] of Object.entries(buttons) as [keyof typeof buttons, HTMLElement][]) {
      if (name === 'big') continue;
      const down = (e: PointerEvent) => {
        e.preventDefault(); this.onFirstTouch();
        el.setPointerCapture(e.pointerId);
        el.classList.add('down');
        if (name === 'next' || name === 'prev') { this.cycle = name === 'next' ? 1 : -1; return; } // (at once, no tooltip)
        this.startHold(name, el);
      };
      // Lifted before the tooltip showed: a tap, so it goes off (a cancelled touch or a held one doesn't).
      const up = (tap: boolean) => {
        if (!el.classList.contains('down')) return;
        el.classList.remove('down');
        const held = this.endHold();
        if (tap && !held && name !== 'next' && name !== 'prev') { if (name === 'style') this.pressed.style = true; else this.ability = name; }
      };
      el.addEventListener('pointerdown', down);
      el.addEventListener('pointerup', () => up(true));
      el.addEventListener('pointercancel', () => up(false));
      el.addEventListener('lostpointercapture', () => up(false));
    }
    window.addEventListener('keydown', e => {
      if (e.repeat) return;
      this.onFirstTouch();
      this.keys.add(e.code);
      const n = Number(e.key);
      if (n >= 1 && n <= this.keyIds.length) this.ability = this.keyIds[n - 1];
      if (e.code === 'KeyJ') this.pressed.strike = true;
      if (e.code === 'KeyO') this.pressed.style = true;
      if (e.code === 'Tab') { e.preventDefault(); this.cycle = e.shiftKey ? -1 : 1; }
      if (e.code === 'NumLock') this.setAutoRun(!this.autoRun);
    });
    window.addEventListener('keyup', e => this.keys.delete(e.code));
    window.addEventListener('blur', () => this.releaseAll());
    // Going to the background (minimising): a finger on the screen then never lifts as far as the game knows, so let
    // go of everything, or he'd walk off on his own once you're back.
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.releaseAll(); });
  }

  /** A tablet's fixed joystick: press anywhere on it and drag; he runs the way the knob is pushed from its centre (the
   *  same dead zone as the floating stick, then full speed). It never moves; the knob stops at `travel` px. */
  attachPad(el: HTMLElement, knob: HTMLElement, travel: number) {
    let id: number | null = null;
    const push = (e: PointerEvent) => {
      const r = el.getBoundingClientRect(), dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2), d = Math.hypot(dx, dy) || 1;
      const k = Math.min(d, travel) / d;
      knob.style.transform = `translate(${(dx * k).toFixed(1)}px, ${(dy * k).toFixed(1)}px)`;
      const mag = d < STICK_DEAD ? 0 : 1;
      if (mag) this.setAutoRun(false);
      this.padMove = { x: dx / d * mag, z: dy / d * mag };
    };
    const up = (e: PointerEvent) => {
      if (e.pointerId !== id) return;
      id = null; this.padMove = null; el.classList.remove('on'); knob.style.transform = '';
    };
    el.addEventListener('pointerdown', e => {
      e.preventDefault(); this.onFirstTouch();
      if (id !== null) return;
      id = e.pointerId; el.setPointerCapture(e.pointerId); el.classList.add('on'); push(e);
    });
    el.addEventListener('pointermove', e => { if (e.pointerId === id) push(e); });
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
    el.addEventListener('lostpointercapture', up);
    this.releasePad = () => { if (id !== null) { id = null; this.padMove = null; el.classList.remove('on'); knob.style.transform = ''; } };
  }
  private padMove: Vec | null = null;
  private releasePad = () => {};

  private setupWheel(el: HTMLElement) {
    el.addEventListener('pointerdown', e => {
      e.preventDefault(); this.onFirstTouch();
      el.setPointerCapture(e.pointerId);
      el.classList.add('down');
      this.wheel = { id: e.pointerId, x: e.clientX, y: e.clientY, t: performance.now(), mode: 'pending' };
      const w = this.wheel;
      this.startHold('big', el, () => { if (this.wheel === w && w.mode === 'pending') { w.mode = 'tip'; return true; } return false; });
    });
    el.addEventListener('pointermove', e => {
      const w = this.wheel;
      if (!w || e.pointerId !== w.id) return;
      const dx = e.clientX - w.x, dy = e.clientY - w.y, d = Math.hypot(dx, dy);
      if (w.mode !== 'move' && d > 14) { w.mode = 'move'; this.endHold(); this.held.strike = false; el.classList.add('steer'); this.setAutoRun(false); }
      if (w.mode !== 'move') return;
      const m = 1; // (once it's steering, full speed: a nudge is a run)
      this.wheelMove = { x: dx / (d || 1) * m, z: dy / (d || 1) * m };
      const k = Math.min(d, 26) / (d || 1);
      // The icon stays put; the button tilts towards the thumb and an arc on its rim points the way you're going.
      el.style.setProperty('--tx', (dx * k / 26).toFixed(3)); el.style.setProperty('--ty', (dy * k / 26).toFixed(3));
      el.style.setProperty('--wa', `${Math.atan2(dx, -dy) * 180 / Math.PI}deg`); el.style.setProperty('--wm', String(m));
    });
    const up = (e: PointerEvent) => {
      const w = this.wheel;
      if (!w || e.pointerId !== w.id) return;
      this.endHold();
      if (w.mode === 'pending') this.ability = this.big; // a tap (not a drag, nor held for its tooltip): Charge (the Archer: Concussive Shot)
      this.wheel = null; this.held.strike = false; this.wheelMove = { x: 0, z: 0 };
      el.classList.remove('down', 'steer'); for (const v of ['--tx', '--ty', '--wa', '--wm']) el.style.removeProperty(v);
    };
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
  }

  /** Start a button's hold: after HOLD_MS still down (and `still()` agreeing), its tooltip shows, with a tiny buzz. */
  private startHold(name: string, el: HTMLElement, still: () => boolean = () => el.classList.contains('down')) {
    this.endHold();
    this.holdTimer = window.setTimeout(() => {
      this.holdTimer = 0;
      if (!still()) return;
      this.tipShown = true; this.onHold(name, el);
      try { navigator.vibrate?.(8); } catch { /* not supported */ }
    }, HOLD_MS);
  }
  /** End a hold: hide its tooltip. Whether the tooltip had shown (so the lift isn't a tap). */
  private endHold(): boolean {
    if (this.holdTimer) { clearTimeout(this.holdTimer); this.holdTimer = 0; }
    const was = this.tipShown;
    if (was) { this.tipShown = false; this.onHoldEnd(); }
    return was;
  }

  private stickDown(e: PointerEvent) {
    if (this.stickId !== null) return;
    this.onFirstTouch();
    this.stickId = e.pointerId;
    this.origin = { x: e.clientX, y: e.clientY };
    this.tapAt = { x: e.clientX, y: e.clientY, t: performance.now() };
    // (Above him: a swipe turns the camera, no stick.)
    // (Auto-running, a swipe over him steers as well: Steve 2026-12-18, it was too fiddly to hit above his head.)
    const top = this.autoRun ? Math.max(this.lookAbove(), this.lookAboveAuto()) : this.lookAbove();
    if (e.clientY < top) { this.looking = true; this.lookX = e.clientX; return; }
    this.base.style.left = `${e.clientX}px`; this.base.style.top = `${e.clientY}px`;
    this.base.classList.add('on');
    this.setKnob(0, 0);
  }

  private stickMove(e: PointerEvent) {
    if (e.pointerId !== this.stickId) return;
    if (this.looking) { this.onLook(-(e.clientX - this.lookX) / innerWidth * LOOK_SWIPE); this.lookX = e.clientX; return; }
    let dx = e.clientX - this.origin.x, dy = e.clientY - this.origin.y;
    const d = Math.hypot(dx, dy);
    // Dragging past the edge pulls the stick along, so you never run out of room.
    if (d > STICK_R) {
      const over = d - STICK_R;
      this.origin.x += dx / d * over; this.origin.y += dy / d * over;
      this.base.style.left = `${this.origin.x}px`; this.base.style.top = `${this.origin.y}px`;
      dx = e.clientX - this.origin.x; dy = e.clientY - this.origin.y;
    }
    this.setKnob(dx, dy);
    // A small dead zone (a few pixels, so a resting thumb doesn't wander), then full speed: however far you push it,
    // a nudge is a run.
    const mag = Math.hypot(dx, dy) < STICK_DEAD ? 0 : 1;
    if (mag) this.setAutoRun(false); // (pushing takes over, as moving does in WoW)
    const l = Math.hypot(dx, dy) || 1;
    this.move = { x: dx / l * mag, z: dy / l * mag };
  }

  private stickUp(e: PointerEvent) {
    if (e.pointerId !== this.stickId) return;
    // A tap (hardly moved, quickly lifted) on an enemy: target it.
    if (Math.hypot(e.clientX - this.tapAt.x, e.clientY - this.tapAt.y) < 14 && performance.now() - this.tapAt.t < 350) {
      if (!this.npcAt(e.clientX, e.clientY)) {
        const id = this.enemyAt(e.clientX, e.clientY);
        if (id !== null) this.target = id;
      }
    }
    this.release();
  }

  private release() {
    this.stickId = null; this.move = { x: 0, z: 0 }; this.looking = false;
    this.base.classList.remove('on');
  }

  /** Let go of everything: the stick, a drag on Strike, held buttons and keys (the window lost focus, or the app went
   *  to the background, so no lift or key-up will come). */
  private releaseAll() {
    this.keys.clear(); this.held.strike = false; this.release(); this.setAutoRun(false);
    this.wheel = null; this.wheelMove = { x: 0, z: 0 }; this.endHold(); this.releasePad();
    document.querySelectorAll('#buttons .down, #buttons .steer').forEach(el => el.classList.remove('down', 'steer'));
  }

  private setKnob(dx: number, dy: number) { this.knob.style.transform = `translate(${dx}px, ${dy}px)`; }

  /** Whether this tick's move is auto-run's (so main.ts turns it with the camera as it goes). */
  autoMoving = false;
  /** This tick's input. Taps are kept until a tick uses them. */
  read(): Input {
    let { x, z } = this.wheel?.mode === 'move' ? this.wheelMove : this.padMove ?? this.move;
    const k = this.keys;
    if (k.size) {
      const kx = (k.has('KeyD') || k.has('ArrowRight') ? 1 : 0) - (k.has('KeyA') || k.has('ArrowLeft') ? 1 : 0);
      const kz = (k.has('KeyS') || k.has('ArrowDown') ? 1 : 0) - (k.has('KeyW') || k.has('ArrowUp') ? 1 : 0);
      if (kx || kz) { const l = Math.hypot(kx, kz); x = kx / l; z = kz / l; this.setAutoRun(false); }
    }
    // Auto-run, with no push of your own: straight up the screen, the way the camera looks.
    this.autoMoving = this.autoRun && x === 0 && z === 0;
    if (this.autoMoving) z = -1;
    const input: Input = {
      move: { x, z },
      strike: this.pressed.strike,
      ability: this.ability,
      swap: this.pressed.style,
      target: this.target,
      ...(this.cycle ? { cycle: this.cycle } : {}),
    };
    this.pressed.style = this.pressed.strike = false; this.ability = null; this.target = null; this.cycle = null;
    return input;
  }
}
