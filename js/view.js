// One player's window on the battle: the camera, the score and everything on the screen that is theirs alone. One, or two on one screen.
import { V3, clamp, damp } from './util.js';
import { ground } from './terrain.js';

const a = V3(), b = V3(), c = V3(), SEAT = [[4.6, 1.75, 1.0], [7.6, 3.1, .8], [2.2, 1.0, 1.4]]; // near, far, close: distance, height, how high it looks

const NOBODY = { feed() {}, announce() {}, hurt() {}, hit() {} }; // the instruments of a player who sits somewhere else
export class View {
  far = false; // the friend's, in a battle over the net: a car and a score, but no picture here
  constructor(G, i) { this.G = G; this.i = i; this.cam = G.gfx.cams[i]; this.panel = null; this.focus = V3(); this.reset(); }
  get hud() { return this.far ? NOBODY : this.panel; } set hud(h) { this.panel = h; }
  reset() { this.car = null; this.stats = { kills: 0, dmg: 0, taken: 0, time: 0, wave: 1, score: 0, shots: 0, hits: 0, work: 0 }; this.hurt = this.turbo = this.frost = this.shake = this.hitSnd = 0; this.mode = 0; this.won = false; this.cut(); }
  cut() { this.yaw = this.y = null; } // the camera starts behind the car instead of flying there
  bump(p, max = 1.4) { if (this.far) return; this.shake = Math.min(max, this.shake + p); if (p > .1) this.G.input.rumble(this.i, p); }

  // how the car feels, for the edges of the picture
  feel(dt) {
    const k = this.car, G = this.G; this.hurt = damp(this.hurt, k && G.state === 'play' ? clamp(.32 - k.hp / k.maxHp, 0, .32) : 0, 3, dt);
    this.turbo = damp(this.turbo, k && (k.nitroOn || G.weapons.ramming(k)) ? 1 : 0, 6, dt); this.frost = damp(this.frost, k?.frozen > 0 ? 1 : 0, 5, dt);
  }

  // the chase camera
  follow(dt, sdt) {
    const G = this.G, C = this.cam, k = this.car, g = k.group, L = k.spec.half[2], H = k.spec.cy + k.spec.half[1], back = k.input.look ? Math.PI : 0, f = a.set(0, 0, 1).applyQuaternion(g.quaternion), sp = Math.hypot(k.vel.x, k.vel.z); this.shake = Math.max(0, this.shake - dt * 1.9);
    let y = Math.atan2(f.x, f.z); if (sp > 6 && k.airTime > .3 && k.speed > 0) y = Math.atan2(k.vel.x, k.vel.z); this.yaw ??= y; let d = y - this.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); this.yaw += d * (1 - Math.exp(-(k.alive ? 5.2 : .4) * sdt)); if (!k.alive || this.won && G.state === 'end') this.yaw += dt * .35;
    const [D0, H0, look] = SEAT[this.mode], narrow = C.aspect < 1, wide = C.aspect > 2.6, tall = this.mode === 2 ? 0 : Math.max(0, H - 1.5), D = (D0 + L + tall * 1.5 + this.turbo * .9) * (narrow ? 1.35 : wide ? 1.35 : 1), Y = this.yaw + back, S = Math.sin(Y), Z = Math.cos(Y);
    this.y = damp(this.y ?? g.position.y, g.position.y, 9, sdt); b.set(g.position.x, this.y + H + tall * .4 + (k.spec.eye || 0) + H0 * (k.alive ? 1 : 1.8), g.position.z); b.x -= S * D; b.z -= Z * D; b.y = Math.max(b.y, ground(b.x, b.z) + 1.1);
    c.set(g.position.x + S * 7, this.y + H * .8 + look * .6 - .95 - G.lift * (1 + tall * 1.3), g.position.z + Z * 7); C.position.copy(b); G.unclip(b.set(g.position.x, this.y + H + .5, g.position.z), C.position);
    const s = this.shake * this.shake, T = G.time; C.position.x += (Math.sin(T * 71) + Math.sin(T * 113)) * s * .16; C.position.y += (Math.sin(T * 83) + Math.sin(T * 127)) * s * .15; C.lookAt(c); C.rotateZ(Math.sin(T * 67) * s * .022 - clamp(k.steer * sp * .0009, -.03, .03)); this.focus = k.pos;
    this.lens(62 + clamp(sp / 40, 0, 1) * 9 + (k.nitroOn ? 9 : 0), G.state === 'play' ? 5 : 40, dt, narrow && G.state === 'play' ? 1.12 : wide ? .66 : 1); // a low, wide picture would look like a fisheye
  }
  lens(fov, rate, dt, k = 1) { const C = this.cam; this.fov = damp(this.fov ?? fov, fov, rate, dt); C.fov = this.fov * k; C.updateProjectionMatrix(); C.updateMatrixWorld(); }
}
