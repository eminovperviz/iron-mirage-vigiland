// The guide: what every weapon, special and bonus does, how many hit points it takes, and what each car is like.
// No number is typed here: all of them are worked out from the values the battle itself uses.
import { CARS, WEAPONS as W, WEAPON_ORDER, SPECIAL as S, BOOST, GLOW, RULES, STATS, TUNE, tuned } from './config.js';
import { icon, sil } from './hud.js';
import { levels, specialOf } from './player.js';
import { t } from './i18n.js';

// hit points and sums read from left to right in every language
const ltr = s => `\u2066${s}\u2069`, num = v => String(Math.round(v * 10) / 10), pct = v => Math.round(v * 100) + '%', hp = v => ltr(`${Math.round(v)} HP`), minus = s => ltr('−' + s);
const sec = v => t('sk.sec', { n: num(v) }), rate = v => ltr(t('sk.rate', { n: num(v) })), far = v => t('sk.range', { n: num(v) }), wide = v => t('sk.blast', { n: num(v) });
const each = (n, d) => ltr(`${n} × ${num(d)} HP`), hold = (d, s, end = '') => ltr(`${rate(d)} × ${ltr(sec(s))}${end}`), hail = (q, ...more) => [q.lands * q.dmg, `${each(q.count, q.dmg)}, ${t('sk.lands', { n: q.lands })}`, ...more];

// what one use usually takes from one car, how that adds up, how far it goes
const HIT = {
  homing: () => [W.homing.dmg], rocket: () => [W.rocket.burst * W.rocket.dmg, each(W.rocket.burst, W.rocket.dmg)], mortar: () => [W.mortar.dmg, wide(W.mortar.radius)], mine: () => [W.mine.dmg, wide(W.mine.radius)], cannon: () => [W.cannon.dmg, wide(W.cannon.radius)],
  arc: q => [q.dmg, ltr(Array.from({ length: q.jumps + 1 }, (_, i) => Math.round(q.dmg * q.keep ** i)).join(' → ') + ' HP'), far(q.range)], freeze: q => [q.dmg, t('sk.ice', { n: num(q.time) }), far(q.range)], ram: q => [q.dmg], blizzard: q => [q.dmg, t('sk.ice', { n: num(q.time) }), far(q.range)],
  strike: q => hail(q), swarm: q => hail(q), gas: q => hail(q), rain: q => hail(q), quills: q => hail(q, far(q.range)), souls: q => hail(q, far(q.range)),
  twister: q => [q.dmg * q.holds, hold(q.dmg, q.holds)], flame: q => [q.dmg * q.time, hold(q.dmg, q.time), far(q.range)], hole: q => [q.pull * q.time + q.dmg, hold(q.pull, q.time, ` + ${hp(q.dmg)}`), far(q.range)],
};
const hit = (k, L = S) => HIT[k](L[k]); // lightning and flames are there twice: as the special of a car, and smaller for everybody
export const loss = k => minus(hp(hit(k)[0])); // on the garage screen too
export const body = (c, heal) => [hp(c.armor * RULES.hpScale[heal]), t('sk.kmh', { n: Math.round(c.speed * 3.6) })];

const line = (pic, name, big, text, more = [], cls = 'dmg', glow, film) => `<div class="en"><${film ? `button type="button" data-watch="${film}" aria-label="${t('sk.watch')}: ${name}"` : 'div'} class="pi"${glow ? ` style="color:#${glow.toString(16).padStart(6, '0')}"` : ''}>${pic}</${film ? 'button' : 'div'}><h3>${name}</h3><b class="${cls}">${big}</b><p>${text}</p>${more.length ? `<p class="how">${more.map(x => `<span>${x}</span>`).join('')}</p>` : ''}</div>`;
const card = (html, mine, shut) => `<article class="sk${mine ? ' own' : ''}${shut ? ' prime' : ''}" tabindex="0">${html}</article>`, note = (...s) => `<p class="note">${s.join(' ')}</p>`; // eight weapons, thirteen cars: with three columns a note fills the last place, with two it takes a line of its own where it would be alone

const home = k => CARS.find(c => c.special === k).id; export const named = k => t(`car.${home(k)}.special`), does = k => t(`car.${home(k)}.specialText`); // a special has its words from the car it comes with
const spec = k => { const [, ...more] = hit(k); return [icon(k), named(k), loss(k), does(k), more]; };
export const special = (i, k = CARS[i].special, film = true) => line(...spec(k), 'dmg', undefined, film && 's-' + k); // also something to read while a battle loads
const arm = k => { if (k === 'gun') return [icon('gun'), t('w.gun'), minus(rate(Math.round(W.gun.dmg / W.gun.rate))), t('sk.gun', { n: Math.round(W.gun.rate / W.gun.heat) }), [far(W.gun.range)], 'dmg', undefined]; const [d, ...more] = hit(k, W); return [icon(k), t('w.' + k), minus(hp(d)), t('sk.' + k, { n: W[k].life }), [...more, t('sk.pack', { n: W[k].ammo })], 'dmg', GLOW[k]]; };

// Every special and every weapon in action, as a short film without sound (watch.js). s- is the special of a car, w- a weapon for everybody
export const FILMS = [...[...CARS].sort((a, b) => !!a.locked - !!b.locked).map(c => 's-' + c.special), ...['gun', ...WEAPON_ORDER].map(k => 'w-' + k)];
export const film = f => { const k = f.slice(2), a = f[0] === 's' ? spec(k) : arm(k); return { name: a[1], big: a[2], html: line(...a), from: f[0] === 's' ? t(`car.${home(k)}.name`) : '' }; };
const still = f => { const { name, big } = film(f); return `<button type="button" class="clip" data-watch="${f}"><img src="assets/clips/${f}.webp" alt="" loading="lazy" draggable="false"><b>${name}</b><i>${big}</i></button>`; };

const PART = { // drawings of the four figures of a car
  speed: '<path d="M14 27a18 18 0 1 1 36 0M32 26 43 12M19 18l3 1.500M32 9v3.500M45 19l-3 1.500" class="th" stroke-width="2.6"/><circle cx="32" cy="26" r="3"/>', accel: '<path d="M8 6 22 16 8 26h8l14-10L16 6zM28 6l14 10-14 10h8l14-10L36 6z"/>',
  turn: '<path d="M16 28V18q0-9 9-9h18" class="th" stroke-width="4"/><path d="m40 1 13 8-13 8z"/>', armor: '<path d="M10 4h20v11H10zM34 4h20v11H34zM10 18h20v11H10zM34 18h20v11H34z"/><path d="M14 8h.1M50 8h.1M14 25h.1M50 25h.1" class="th" stroke="#0b1415" stroke-width="3"/>',
};
export const upgrade = (i, k, up, heal) => { // how far a figure of this car has been raised, and what it is with one more level
  const n = up[STATS.indexOf(k)], to = (f, u = '') => ltr([n, n + 1].filter(x => x <= TUNE.top).map(f).join(' → ') + u), at = x => CARS[i][k] * (1 + TUNE.step[k] * x), now = k === 'speed' ? t('sk.kmh', { n: to(x => Math.round(at(x) * 3.6)) }) : k === 'armor' ? to(x => Math.round(at(x) * RULES.hpScale[heal]), ' HP') : to(x => '+' + pct(TUNE.step[k] * x));
  return line(`<svg class="ico" viewBox="0 0 64 32" aria-hidden="true">${PART[k]}</svg>`, t('stat.' + k), ltr(`${n}/${TUNE.top}`), `<span class="lv" aria-hidden="true">${Array.from({ length: TUNE.top }, (_, j) => `<i class="${j < n ? 'f' : ''}"></i>`).join('')}</span>`, [now], 'life');
};

export const TABS = ['watch', 'arms', 'cars', 'bonus'];
export function page(tab, { heal, diff }, mine) { // mine: the cars of the players, they come first, the locked ones last
  const less = t('sk.less', { d: t('opt.' + diff), n: Math.round(RULES.diff[diff].dmg * 100) });
  if (tab === 'watch') return ['s', 'w'].map(x => `<h3 class="ch">${t(x === 's' ? 'stat.special' : 'sk.arms')}</h3>${FILMS.filter(f => f[0] === x).map(still).join('')}`).join('');
  if (tab === 'arms') {
    return ['gun', ...WEAPON_ORDER].map(k => card(line(...arm(k), 'w-' + k))).join('') + note(t('sk.armsNote', { a: RULES.ramMax, b: RULES.barrelDmg }), less);
  }
  if (tab === 'cars') return [...mine, ...[...CARS.keys()].sort((a, b) => !!CARS[a].locked - !!CARS[b].locked)].filter((i, n, a) => a.indexOf(i) === n).map(i => {
    const c = CARS[i], T = x => t(`car.${c.id}.${x}`), own = mine.includes(i), [life, fast] = body(own ? tuned(c, levels(c.id)) : c, heal);
    return card(line(sil(c.id), T('name'), life, `${T('kind')} · ${fast}`, [], 'life') + special(i, own ? specialOf(c.id) : undefined), own, c.locked);
  }).join('') + note(t('sk.carsNote', { a: S.ammo, s: S.recharge, b: S.max }), less);
  const B = { shield: [ltr(`+${pct(BOOST.shield.share)} HP`), BOOST.shield.time], power: [ltr('×' + BOOST.power.mul), BOOST.power.time], jam: [sec(BOOST.jam.time)], special: [ltr('+1')], nitro: [ltr('+' + pct(RULES.nitroPick / RULES.nitroMax))], repair: [ltr(`+${pct(RULES.repair)} HP`)] };
  return Object.entries(B).map(([k, [big, time]]) => card(line(icon(k), t('w.' + k), big, t('sk.' + k), time ? [sec(time)] : [], 'life', GLOW[k]))).join('') + note(t('sk.bonusNote'));
}
