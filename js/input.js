// Keyboard, mouse, touch, gamepads and phones, all turned into one car.input shape: out[0] for player 1, out[1] for player 2.
// One player drives with everything at once, a phone among it. Two players hold one device each: keysL, keysR, pad0..pad3 or phone:<id>.
import { clamp } from './util.js';
import { WEAPON_ORDER, TV } from './config.js';
import { bindTouch } from './touch.js';

const PREVENT = new Set(['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Tab']);
const ALL = { up: ['KeyW', 'ArrowUp'], down: ['KeyS', 'ArrowDown'], left: ['KeyA', 'ArrowLeft'], right: ['KeyD', 'ArrowRight'], handbrake: ['Space'], nitro: ['ShiftLeft', 'ShiftRight'], gun: ['KeyJ', 'ControlRight'], fire: ['KeyK', 'Enter'], special: ['KeyF', 'KeyL'], look: ['KeyB', 'KeyV'], prev: ['KeyQ'], next: ['KeyE'], camera: ['KeyC'], reset: ['KeyR'] };
// one keyboard for two: no Ctrl or Alt here, the other player's W would close the page
export const HALF = {
  keysL: { up: ['KeyW'], down: ['KeyS'], left: ['KeyA'], right: ['KeyD'], handbrake: ['Space'], nitro: ['ShiftLeft'], gun: ['KeyF'], fire: ['KeyG'], special: ['KeyH'], look: ['KeyV'], prev: ['KeyQ'], next: ['KeyE'], camera: ['KeyC'], reset: ['KeyR'] },
  keysR: { up: ['ArrowUp'], down: ['ArrowDown'], left: ['ArrowLeft'], right: ['ArrowRight'], handbrake: ['Enter', 'NumpadEnter'], nitro: ['ShiftRight'], gun: ['Comma'], fire: ['Period'], special: ['Slash'], look: ['KeyN'], prev: ['KeyI'], next: ['KeyM'], camera: ['KeyO'], reset: ['KeyL'] },
};
const HALF_KEYS = new Set(Object.values(HALF).flatMap(K => Object.values(K).flat())), HOLD = ['handbrake', 'nitro', 'gun', 'fire', 'special', 'look'];
const idle = () => ({ throttle: 0, steer: 0, handbrake: false, nitro: false, gun: false, fire: false, special: false, look: false });

export class Input {
  constructor(G, cb = {}) {
    this.G = G; this.cb = cb; this.k = new Set(); this.mouse = { gun: false, fire: false, look: false }; this.out = [idle(), idle()]; this.pad = []; this.pads = 0; this.buzzed = [0, 0];
    this.touch = { x: 0, y: 0, gun: false, fire: false, special: false, nitro: false, brake: false, gas: false, rev: false }; this.touched = !TV && matchMedia('(pointer: coarse)').matches; this.hand = -1e9; // when one player last did something on the phone
    const play = () => G.state === 'play', call = (n, ...a) => this.cb[n]?.(...a);
    addEventListener('keydown', e => {
      if (e.ctrlKey || e.metaKey || e.altKey) return; if (!e.repeat && (play() || e.isTrusted)) this.k.add(e.code); // held before the battle begins counts as well; what a gamepad sends to the menus never goes up
      if (e.defaultPrevented || !play()) return;
      const S = this.seats; if (PREVENT.has(e.code) || S && HALF_KEYS.has(e.code)) e.preventDefault();
      if (e.repeat) return;
      if (e.code === 'Escape' || e.code === 'KeyP') { e.preventDefault(); this.clear(); call('pause'); return; }
      const act = (K, i) => { if (K.prev.includes(e.code)) call('cycle', -1, i); else if (K.next.includes(e.code)) call('cycle', 1, i); else if (K.camera.includes(e.code)) call('camera', i); else if (K.reset.includes(e.code)) call('reset', i); };
      if (S) { S.forEach((d, i) => HALF[d] && act(HALF[d], i)); return; }
      const w = WEAPON_ORDER[/^(?:Digit|Numpad)([1-9])$/.exec(e.code)?.[1] - 1];
      if (w) call('select', w); else if (e.code === 'KeyM') call('mute'); else act(ALL, 0);
    });
    addEventListener('keyup', e => { this.k.delete(e.code); if (e.key === 'Meta') this.k.clear(); if (!e.shiftKey) for (const c of ['ShiftLeft', 'ShiftRight']) this.k.delete(c); }); // a key that goes up while Cmd is down is not reported on a Mac, nor the first of two Shift keys on Windows
    addEventListener('blur', () => this.clear());
    document.addEventListener('visibilitychange', () => { if (document.hidden) { this.clear(); if (play()) call('pause'); } });
    addEventListener('gamepaddisconnected', e => { if (this.seats?.includes('pad' + e.gamepad.index)) call('gone', 'pad' + e.gamepad.index); }); addEventListener('gamepadconnected', e => call('back', 'pad' + e.gamepad.index));
    addEventListener('pointerdown', e => {
      if (e.pointerType === 'touch') { if (!this.touched) { this.touched = true; G.resize(); } return; }
      if (!play() || this.seats || e.target.closest?.('button,input,a')) return;
      if (e.button === 0) this.mouse.gun = true; if (e.button === 2) this.mouse.fire = true; if (e.button === 1) { this.mouse.look = true; e.preventDefault(); }
    });
    addEventListener('pointerup', e => { if (e.pointerType === 'touch') return; if (e.button === 0) this.mouse.gun = false; if (e.button === 2) this.mouse.fire = false; if (e.button === 1) this.mouse.look = false; });
    // two buttons held together fire pointermove, not pointerdown
    addEventListener('mousedown', e => { if (play() && !this.seats && !e.target.closest?.('button,input,a')) { if (e.button === 0) this.mouse.gun = true; if (e.button === 2) this.mouse.fire = true; } });
    addEventListener('mouseup', e => { if (e.button === 0) this.mouse.gun = false; if (e.button === 2) this.mouse.fire = false; });
    addEventListener('contextmenu', e => { if (play()) e.preventDefault(); });
    // The page never zooms. style.css forbids it to fingers (touch-action); in a battle the touch is swallowed as well, for phones that zoom every page.
    // A trackpad (pinch, or a double tap with two fingers) asks with a wheel event that has ctrlKey set, Safari with gesturestart.
    addEventListener('touchstart', e => { if (play() && !e.target.closest?.('[data-a]')) e.preventDefault(); }, { passive: false });
    addEventListener('gesturestart', e => e.preventDefault());
    let wheel = 0; addEventListener('wheel', e => { if (e.ctrlKey) { e.preventDefault(); return; } if (!play() || this.seats) return; const n = performance.now(); if (n - wheel > 140 && Math.abs(e.deltaY) > 4) { wheel = n; call('cycle', e.deltaY > 0 ? 1 : -1); } }, { passive: false });
    this.stick = bindTouch({ zone: document.getElementById('stickZone'), stick: document.getElementById('stick'), buttons: document.querySelectorAll('#touch [data-b]'), state: this.touch, press: n => { if (n === 'swap') call('cycle', 1); }, flat: () => document.documentElement.classList.contains('pedals') });
  }
  get seats() { return this.G.two ? this.G.ui.lobby.dev : null; } // who holds what, when two play
  get phones() { return this.G.ui.lobby.phones; }
  get phone() { const L = this.G.ui.lobby, d = L.dev[0]; return d && L.phones ? L.phones.read(d.slice(6)) : null; } // the one of a single player: nothing else takes a seat then
  clear() { this.k.clear(); this.mouse.gun = this.mouse.fire = this.mouse.look = false; this.stick.clear(); }

  // Gamepads: driving in a battle, everything else is up, down, left, right, ok and back.
  // One player has the pad that is in use: others may lie around, and the list may hold one twice or things that are no pads.
  #poll(dt) {
    let L = []; try { L = navigator.getGamepads?.() || []; } catch { /* blocked by the frame */ } this.pads = 0; const S = this.seats, last = this.pad[this.main]; if (last && !S && !L[this.main]?.connected && performance.now() - last.used < 1e4) this.cb.pause(); // went away in the hands of the player
    const play = this.G.state === 'play'; this.pad.forEach((q, n) => { if (!L[n]?.connected) delete this.pad[n]; });
    for (const p of L) {
      if (!p?.connected) continue; this.pads++; const q = this.pad[p.index] ||= { on: [], wait: 0, out: idle() }, o = q.out, id = 'pad' + p.index;
      const b = n => p.buttons[n]?.value || 0, ax = n => { const v = p.axes[n] || 0; return Math.abs(v) < .14 ? 0 : (v - Math.sign(v) * .14) / .86; }, E = [], odd = p.mapping !== 'standard', hat = odd && p.axes[9] && Math.abs(p.axes[9]) <= 1.01 ? Math.round((p.axes[9] + 1) * 3.5) : -1, cross = { 12: hat === 0 || hat === 1 || hat === 7, 13: hat > 2 && hat < 6, 14: hat > 4, 15: hat > 0 && hat < 4 };
      for (let n = 0; n < 16; n++) { const v = b(n) > .5 || !!cross[n]; E[n] = v && !q.on[n]; q.on[n] = v; }
      const sx = ax(0), sy = ax(1), far = Math.max(Math.abs(sx), Math.abs(sy)) > .6, m = this.pad[this.main]; q.seen ||= !far; q.far = far && q.seen; // pedals and levers rest at one end: a stick has been in the middle before it is pushed
      if (!S && m !== q && !m?.far && !m?.on.some(Boolean) && (q.far || E.some(Boolean))) this.main = p.index; const i = S ? S.indexOf(id) : p.index === this.main ? 0 : -1;
      if (!play) {
        if (!S && i < 0) continue; q.wait -= dt; const st = q.wait <= 0 && q.far; if (st) q.wait = .24; const nav = k => this.cb.nav?.(id, k);
        if (E[12] || (st && sy < -.6)) nav('up'); else if (E[13] || (st && sy > .6)) nav('down'); else if (E[14] || (st && sx < -.6)) nav('left'); else if (E[15] || (st && sx > .6)) nav('right');
        if (E[0] || odd && (E[2] || E[3])) nav('ok'); if (E[1]) nav('back'); if (E[9]) nav('start'); continue;
      }
      if (i < 0) continue; if (E[14]) this.cb.cycle(-1, i); if (E[15]) this.cb.cycle(1, i); if (E[8]) this.cb.camera(i); if (E[12]) this.cb.reset(i); if (E[9]) { this.cb.pause(); return; }
      o.throttle = p.buttons.length < 8 ? -ax(1) : b(7) - b(6); o.steer = -ax(0); o.handbrake = b(0) > .5; o.nitro = b(1) > .5; o.gun = b(2) > .5 || b(5) > .5; o.fire = b(4) > .5; o.special = b(3) > .5; o.look = b(11) > .5; if (Object.values(o).some(Boolean)) q.used = performance.now();
    }
  }
  #keys(K, o) { const h = L => L.some(x => this.k.has(x)); o.throttle = h(K.up) - h(K.down); o.steer = h(K.left) - h(K.right); for (const n of HOLD) o[n] = h(K[n]); return o; }
  update(dt) {
    this.#poll(dt); const S = this.seats;
    if (S) { S.forEach((d, i) => { const o = this.out[i]; if (HALF[d]) this.#keys(HALF[d], o); else Object.assign(o, (d?.startsWith('pad') ? this.pad[+d.slice(3)]?.out : d && this.phones?.read(d.slice(6))) || idle()); }); return; }
    const o = this.#keys(ALL, this.out[0]), T = this.touch, M = this.mouse, g = this.pads && this.pad[this.main]?.out, f = this.phone; if (f && Object.values(f).some(Boolean)) this.hand = performance.now();
    o.throttle = clamp(o.throttle - T.y + T.gas - T.rev + (g ? g.throttle : 0) + (f ? f.throttle : 0), -1, 1); o.steer = clamp(o.steer - T.x + (g ? g.steer : 0) + (f ? f.steer : 0), -1, 1); o.handbrake ||= T.brake; o.nitro ||= T.nitro; o.gun ||= M.gun || T.gun; o.fire ||= M.fire || T.fire; o.special ||= T.special; o.look ||= M.look; if (g) for (const n of HOLD) o[n] ||= g[n]; if (f) for (const n of HOLD) o[n] ||= !!f[n];
  }
  // a knock that the hand can feel: p from 0 to 1
  rumble(i, p) {
    const S = this.seats, D = S ? [S[i]] : [this.G.ui.lobby.dev[0], this.pads && 'pad' + this.main], now = performance.now(); if (now - this.buzzed[i] < 140) return; this.buzzed[i] = now; const ms = 60 + 160 * p;
    for (const d of D) if (!d) continue; else if (d.startsWith('phone')) this.phones?.buzz(d.slice(6), Math.round(ms)); else if (d.startsWith('pad')) try { navigator.getGamepads()[+d.slice(3)]?.vibrationActuator?.playEffect('dual-rumble', { duration: ms, strongMagnitude: Math.min(1, p), weakMagnitude: Math.min(1, p * .6) })?.catch?.(() => {}); } catch { /* no motors */ }
  }
}
