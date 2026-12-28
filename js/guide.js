// The guide: what every weapon, special and bonus does, how many hit points it takes, and what each car is like.
// No number is typed here: all of them are worked out from the values the battle itself uses.
import { CARS, WEAPONS as W, WEAPON_ORDER, SPECIAL as S, BOOST, GLOW, RULES, tuned } from './config.js';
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
  arc: q => [q.dmg, ltr(Array.from({ length: q.jumps + 1 }, (_, i) => Math.round(q.dmg * q.keep ** i)).join(' → ') + ' HP'), far(q.range)], freeze: q => [q.dmg, t('sk.ice', { n: num(q.time) }), far(q.range)], ram: q => [q.dmg],
  strike: q => hail(q), swarm: q => hail(q), gas: q => hail(q), rain: q => hail(q), quills: q => hail(q, far(q.range)),
  twister: q => [q.dmg * q.holds, hold(q.dmg, q.holds)], flame: q => [q.dmg * q.time, hold(q.dmg, q.time), far(q.range)], hole: q => [q.pull * q.time + q.dmg, hold(q.pull, q.time, ` + ${hp(q.dmg)}`), far(q.range)],
};
const hit = (k, L = S) => HIT[k](L[k]); // lightning and flames are there twice: as the special of a car, and smaller for everybody
export const loss = k => minus(hp(hit(k)[0])); // on the garage screen too
export const body = (c, heal) => [hp(c.armor * RULES.hpScale[heal]), t('sk.kmh', { n: Math.round(c.speed * 3.6) })];

const line = (pic, name, big, text, more = [], cls = 'dmg', glow) => `<div class="en"><div class="pi"${glow ? ` style="color:#${glow.toString(16).padStart(6, '0')}"` : ''}>${pic}</div><h3>${name}</h3><b class="${cls}">${big}</b><p>${text}</p>${more.length ? `<p class="how">${more.map(x => `<span>${x}</span>`).join('')}</p>` : ''}</div>`;
const card = (html, mine, shut) => `<article class="sk${mine ? ' own' : ''}${shut ? ' prime' : ''}" tabindex="0">${html}</article>`, note = (...s) => `<p class="note">${s.join(' ')}</p>`; // eight weapons, eleven cars: with three columns a note fills the last place, with two it takes a line of its own where it would be alone

const home = k => CARS.find(c => c.special === k).id; export const named = k => t(`car.${home(k)}.special`), does = k => t(`car.${home(k)}.specialText`); // a special has its words from the car it comes with
export const special = (i, k = CARS[i].special) => { const [, ...more] = hit(k); return line(icon(k), named(k), loss(k), does(k), more); }; // also something to read while a battle loads

export const TABS = ['arms', 'cars', 'bonus'];
export function page(tab, { heal, diff }, mine) { // mine: the cars of the players, they come first
  const less = t('sk.less', { d: t('opt.' + diff), n: Math.round(RULES.diff[diff].dmg * 100) });
  if (tab === 'arms') {
    const arm = k => { const [d, ...more] = hit(k, W); return card(line(icon(k), t('w.' + k), minus(hp(d)), t('sk.' + k, { n: W[k].life }), [...more, t('sk.pack', { n: W[k].ammo })], 'dmg', GLOW[k])); };
    return card(line(icon('gun'), t('w.gun'), minus(rate(Math.round(W.gun.dmg / W.gun.rate))), t('sk.gun', { n: Math.round(W.gun.rate / W.gun.heat) }), [far(W.gun.range)])) + WEAPON_ORDER.map(arm).join('') + note(t('sk.armsNote', { a: RULES.ramMax, b: RULES.barrelDmg }), less);
  }
  if (tab === 'cars') return [...mine, ...CARS.keys()].filter((i, n, a) => a.indexOf(i) === n).map(i => {
    const c = CARS[i], T = x => t(`car.${c.id}.${x}`), own = mine.includes(i), [life, fast] = body(own ? tuned(c, levels(c.id)) : c, heal);
    return card(line(sil(c.id), T('name'), life, `${T('kind')} · ${fast}`, [], 'life') + special(i, own ? specialOf(c.id) : undefined), own, c.locked);
  }).join('') + note(t('sk.carsNote', { a: S.ammo, s: S.recharge, b: S.max }), less);
  const B = { shield: [ltr(`+${pct(BOOST.shield.share)} HP`), BOOST.shield.time], power: [ltr('×' + BOOST.power.mul), BOOST.power.time], jam: [sec(BOOST.jam.time)], special: [ltr('+1')], nitro: [ltr('+' + pct(RULES.nitroPick / RULES.nitroMax))], repair: [ltr(`+${pct(RULES.repair)} HP`)] };
  return Object.entries(B).map(([k, [big, time]]) => card(line(icon(k), t('w.' + k), big, t('sk.' + k), time ? [sec(time)] : [], 'life', GLOW[k]))).join('') + note(t('sk.bonusNote'));
}
