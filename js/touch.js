// Thumb controls: a floating stick and round buttons. The game lays them over the fight, the phone controller (pad.js) fills a whole screen with them.
import { stage } from './stage.js';

const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const dead = v => Math.abs(v) < .14 ? 0 : clamp((Math.abs(v) - .14) / .7, 0, 1) * Math.sign(v);

// state { x, y, gun, fire, special, nitro, brake, gas, rev } is changed in place: x + = right, y + = down (towards the thumb's owner). flat(): the stick only steers, for those who drive with pedals.
// Every button has data-b: a name that state knows is held, any other one calls press(name) once per touch.
// clear() lets go of everything; a finger that is still down has to touch again.
export function bindTouch({ zone, stick, buttons = [], state, press, flat }) {
  let id = null, cx = 0, cy = 0, R = 52, rot = false; const dot = stick.querySelector('i');
  const knob = (x, y) => { dot.style.transform = `translate(${x}px,${y}px)`; }; // on a layer of its own: nothing is painted anew while the thumb moves
  const grab = (el, e) => { e.preventDefault(); try { el.setPointerCapture(e.pointerId); } catch { /* synthetic pointers */ } };
  const rest = () => { id = null; state.x = state.y = 0; stick.classList.remove('live'); stick.style.left = stick.style.top = ''; knob(0, 0); };
  const move = e => {
    if (stage.rot !== rot) { rest(); return; } // the phone was turned under the thumb: the middle is somewhere else now
    const [px, py] = stage.point(e.clientX, e.clientY); let x = (px - cx) / R, y = flat?.() ? 0 : (py - cy) / R; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; }
    knob(x * R, y * R); state.x = dead(x); state.y = dead(y);
  };
  zone.addEventListener('pointerdown', e => {
    if (id !== null && !e.isPrimary) return; // a primary finger means no other one is down: the old one was lost without a word
    grab(zone, e); id = e.pointerId; rot = stage.rot; const r = stage.rect(zone), [px, py] = stage.point(e.clientX, e.clientY), h = stick.offsetWidth / 2, hy = stick.offsetHeight / 2; R = stick.offsetWidth * .36;
    cx = clamp(px, r.left + h, r.right - h); cy = clamp(py, r.top + hy, r.bottom - hy); stick.style.left = cx - r.left + 'px'; stick.style.top = cy - r.top + 'px'; stick.classList.add('live'); move(e);
  });
  zone.addEventListener('pointermove', e => { if (e.pointerId === id) move(e); });
  for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) zone.addEventListener(v, e => { if (e.pointerId === id) rest(); });
  const held = new Map(), show = () => { for (const b of buttons) { const n = b.dataset.b, v = [...held.values()].some(h => h.has(n)); b.classList.toggle('on', v); if (n in state) state[n] = v; } }; // finger → what it holds
  const slide = [...buttons].filter(b => ['gas', 'rev', 'gun'].includes(b.dataset.b)), under = e => { const [x, y] = stage.point(e.clientX, e.clientY); return slide.find(b => { const r = stage.rect(b); return x > r.left && x < r.right && y > r.top && y < r.bottom; })?.dataset.b; };
  for (const b of buttons) {
    const n = b.dataset.b;
    b.addEventListener('pointerdown', e => { grab(b, e); if (e.isPrimary) held.clear(); for (const h of held.values()) h.delete(n); held.set(e.pointerId, new Set([n])); show(); if (!(n in state)) press?.(n); }); // of two on one button the later one counts
    if (slide.includes(b)) b.addEventListener('pointermove', e => { // one thumb drives and shoots: from a pedal onto the gun it keeps the pedal, from pedal to pedal it changes
      const h = flat?.() && held.get(e.pointerId), u = h && under(e); if (!u || h.has(u) && (u === 'gun' || h.size === 1)) return; if (u !== 'gun') h.clear(); h.add(u); show();
    });
    for (const v of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(v, e => { if (held.delete(e.pointerId)) show(); });
  }
  return { clear() { rest(); held.clear(); for (const b of buttons) b.classList.remove('on'); for (const n in state) state[n] = typeof state[n] === 'number' ? 0 : false; } };
}
