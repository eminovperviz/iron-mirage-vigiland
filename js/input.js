// Keyboard, mouse, touch and gamepad merged into one car.input shape.
import { clamp } from './util.js';
import { WEAPON_ORDER } from './config.js';
import { stage } from './stage.js';

const PREVENT = new Set(['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space', 'Tab']);

export class Input {
  constructor(G, cb = {}) {
    this.G = G; this.cb = cb; this.k = new Set(); this.mouse = { gun: false, fire: false, look: false };
    this.out = { throttle: 0, steer: 0, handbrake: false, nitro: false, gun: false, fire: false, special: false };
    this.touch = { x: 0, y: 0, gun: false, fire: false, special: false, nitro: false, brake: false }; this.pad = []; this.lookBack = false; this.navT = 0;
    const play = () => G.state === 'play', call = (n, a) => this.cb[n] && this.cb[n](a);
    addEventListener('keydown', e => {
      if (e.defaultPrevented || !play() || e.ctrlKey || e.metaKey || e.altKey) return;
      if (PREVENT.has(e.code)) e.preventDefault();
      if (e.repeat) return; this.k.add(e.code);
      const n = { Digit1: 0, Digit2: 1, Digit3: 2, Digit4: 3, Numpad1: 0, Numpad2: 1, Numpad3: 2, Numpad4: 3 }[e.code];
      if (n !== undefined) call('select', WEAPON_ORDER[n]);
      else switch (e.code) {
        case 'KeyQ': call('cycle', -1); break; case 'KeyE': call('cycle', 1); break; case 'KeyC': call('camera'); break; case 'KeyR': call('reset'); break; case 'KeyM': call('mute'); break;
        case 'Escape': case 'KeyP': e.preventDefault(); this.clear(); call('pause'); break;
      }
    });
    addEventListener('keyup', e => this.k.delete(e.code));
    addEventListener('blur', () => this.clear());
    document.addEventListener('visibilitychange', () => { if (document.hidden) { this.clear(); if (play()) call('pause'); } });
    addEventListener('pointerdown', e => {
      if (e.pointerType === 'touch') { if (!document.documentElement.classList.contains('touch')) { document.documentElement.classList.add('touch'); G.resize(); } return; }
      if (!play() || e.target.closest?.('button,input,a')) return;
      if (e.button === 0) this.mouse.gun = true; if (e.button === 2) this.mouse.fire = true; if (e.button === 1) { this.mouse.look = true; e.preventDefault(); }
    });
    addEventListener('pointerup', e => { if (e.pointerType === 'touch') return; if (e.button === 0) this.mouse.gun = false; if (e.button === 2) this.mouse.fire = false; if (e.button === 1) this.mouse.look = false; });
    // two buttons held together fire pointermove, not pointerdown
    addEventListener('mousedown', e => { if (play() && !e.target.closest?.('button,input,a')) { if (e.button === 0) this.mouse.gun = true; if (e.button === 2) this.mouse.fire = true; } });
    addEventListener('mouseup', e => { if (e.button === 0) this.mouse.gun = false; if (e.button === 2) this.mouse.fire = false; });
    addEventListener('contextmenu', e => { if (play()) e.preventDefault(); });
    let wheel = 0; addEventListener('wheel', e => { if (!play()) return; const n = performance.now(); if (n - wheel > 140 && Math.abs(e.deltaY) > 4) { wheel = n; call('cycle', e.deltaY > 0 ? 1 : -1); } }, { passive: true });
    if (matchMedia('(pointer: coarse)').matches) document.documentElement.classList.add('touch');
    this.#touch();
  }
  clear() { this.k.clear(); this.mouse.gun = this.mouse.fire = this.mouse.look = false; for (const n in this.touch) this.touch[n] = typeof this.touch[n] === 'number' ? 0 : false; document.querySelectorAll('#touch .on').forEach(b => b.classList.remove('on')); const s = document.getElementById('stick'); if (s) { s.classList.remove('live'); s.style.removeProperty('--x'); s.style.removeProperty('--y'); } }
  #touch() {
    const zone = document.getElementById('stickZone'), stick = document.getElementById('stick'); if (!zone) return;
    let id = null, cx = 0, cy = 0, R = 52;
    const move = e => { const [px, py] = stage.point(e.clientX, e.clientY); let x = (px - cx) / R, y = (py - cy) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } stick.style.setProperty('--x', x * R + 'px'); stick.style.setProperty('--y', y * R + 'px'); const dz = v => Math.abs(v) < .14 ? 0 : clamp((Math.abs(v) - .14) / .7, 0, 1) * Math.sign(v); this.touch.x = dz(x); this.touch.y = dz(y); };
    zone.addEventListener('pointerdown', e => { if (id !== null) return; e.preventDefault(); id = e.pointerId; try { zone.setPointerCapture(id); } catch { /* synthetic pointers */ } const r = stage.rect(zone), [px, py] = stage.point(e.clientX, e.clientY); R = stick.offsetWidth * .36; const h = stick.offsetWidth / 2; cx = clamp(px, r.left + h, r.right - h); cy = clamp(py, r.top + h, r.bottom - h); stick.style.left = cx - r.left + 'px'; stick.style.top = cy - r.top + 'px'; stick.classList.add('live'); move(e); });
    zone.addEventListener('pointermove', e => { if (e.pointerId === id) move(e); });
    const end = e => { if (e.pointerId !== id) return; id = null; this.touch.x = this.touch.y = 0; stick.classList.remove('live'); stick.style.left = stick.style.top = ''; stick.style.setProperty('--x', '0px'); stick.style.setProperty('--y', '0px'); };
    zone.addEventListener('pointerup', end); zone.addEventListener('pointercancel', end);
    document.querySelectorAll('#touch [data-b]').forEach(b => {
      const n = b.dataset.b, set = v => { b.classList.toggle('on', v); if (n in this.touch) this.touch[n] = v; };
      b.addEventListener('pointerdown', e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch { /* synthetic pointers */ } set(true); if (n === 'swap') this.cb.cycle?.(1); });
      for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(v, () => set(false));
    });
  }
  #gamepad(dt) {
    let p = null; try { p = [...(navigator.getGamepads?.() || [])].find(g => g && g.connected); } catch { /* blocked by the frame */ }
    if (!p) return null;
    const b = i => p.buttons[i]?.value || 0, edge = i => { const v = b(i) > .5, was = this.pad[i]; this.pad[i] = v; return v && !was; };
    const ax = i => { const v = p.axes[i] || 0; return Math.abs(v) < .14 ? 0 : (v - Math.sign(v) * .14) / .86; };
    const E = {}; for (const i of [0, 1, 8, 9, 12, 13, 14, 15]) E[i] = edge(i);
    if (this.G.state !== 'play') { // menus: D-pad / stick moves focus, A confirms, B goes back
      this.navT -= dt; const el = document.activeElement || document.body, key = k => el.dispatchEvent(new KeyboardEvent('keydown', { key: k, code: k, bubbles: true, cancelable: true }));
      const sx = ax(0), sy = ax(1), st = this.navT <= 0 && Math.max(Math.abs(sx), Math.abs(sy)) > .6; if (st) this.navT = .24;
      if (E[12] || (st && sy < -.6)) key('ArrowUp'); else if (E[13] || (st && sy > .6)) key('ArrowDown'); else if (E[14] || (st && sx < -.6)) key('ArrowLeft'); else if (E[15] || (st && sx > .6)) key('ArrowRight');
      if (E[0]) el.click?.(); if (E[1] || (E[9] && this.G.state === 'pause')) key('Escape'); return null;
    }
    if (E[14]) this.cb.cycle?.(-1); if (E[15]) this.cb.cycle?.(1); if (E[8]) this.cb.camera?.(); if (E[12]) this.cb.reset?.(); if (E[9]) this.cb.pause?.();
    return { throttle: b(7) - b(6), steer: -ax(0), handbrake: b(0) > .5, nitro: b(1) > .5, gun: b(2) > .5 || b(5) > .5, fire: b(4) > .5, special: b(3) > .5, look: b(11) > .5 };
  }
  update(dt) {
    const k = this.k, h = (...c) => c.some(x => k.has(x)), o = this.out, T = this.touch, g = this.#gamepad(dt);
    o.throttle = clamp((h('KeyW', 'ArrowUp') ? 1 : 0) - (h('KeyS', 'ArrowDown') ? 1 : 0) - T.y + (g?.throttle || 0), -1, 1);
    o.steer = clamp((h('KeyA', 'ArrowLeft') ? 1 : 0) - (h('KeyD', 'ArrowRight') ? 1 : 0) - T.x + (g?.steer || 0), -1, 1);
    o.handbrake = h('Space') || T.brake || !!g?.handbrake; o.nitro = h('ShiftLeft', 'ShiftRight') || T.nitro || !!g?.nitro;
    o.gun = h('KeyJ', 'ControlRight') || this.mouse.gun || T.gun || !!g?.gun; o.fire = h('KeyK', 'Enter') || this.mouse.fire || T.fire || !!g?.fire; o.special = h('KeyF', 'KeyL') || T.special || !!g?.special;
    this.lookBack = h('KeyB', 'KeyV') || this.mouse.look || !!g?.look;
    return o;
  }
}
