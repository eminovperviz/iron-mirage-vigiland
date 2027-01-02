// Every tuning value of the game lives here.
export const VERSION = '1.27'; // on the main menu; the same number as in the apps
// px = lines rendered on the short side of the screen, never more than the display has. fine = surfaces and plants from the large pictures.
const Q = {
  low:    { light: true, px: 720, fine: false, lod: 16, samples: 2, shadow: 1024, staticShadow: 2048, paint: 2048, tex: 512,  livery: 1024, sky: [2048, 512], grass: 1500, godrays: false, particles: 700 },
  medium: { px: 1080, fine: true, lod: 30, samples: 4, shadow: 1024, staticShadow: 4096, paint: 4096, tex: 1024, livery: 2048, sky: [4096, 800], grass: 5000, godrays: true,  particles: 1300 },
  high:   { px: 1600, fine: true, lod: 55, samples: 4, shadow: 2048, staticShadow: 4096, paint: 4096, tex: 1024, livery: 3072, sky: [4096, 1024], grass: 10000, godrays: true,  particles: 2000 },
};

// Phones draw the same picture in a way that keeps them cool: no multisampling (the last pass smooths the edges), 30 frames a second, and fewer lines than their fine screens have (small; a tablet gets more with its size, up to px).
// The browser stretches the picture and the last pass sharpens it for that; panels and letters keep every point of the screen.
const ask = k => typeof location === 'object' ? new URLSearchParams(location.search).get(k) : null, UA = typeof navigator === 'object' ? navigator.userAgent : '';
// The browser of a television: a large screen on the graphics of a small phone, with a remote control in front of it. It gets the picture of a phone and asks for one as the controller.
export const TV = ask('tv') ? ask('tv') === '1' : /SMART-TV|Smart ?TV|Tizen|Web0S|webOS|NetCast|HbbTV|BRAVIA|Android TV|Google ?TV|\bAFT[A-Z]|CrKey|VIDAA/.test(UA);
export const PHONE = ask('phone') ? ask('phone') === '1' : TV || typeof matchMedia === 'function' && (matchMedia('(pointer: coarse)').matches || /Android|iPhone|iPad|Mobile/i.test(UA));
// An iPhone ends a page that takes too much memory, in the middle of a battle and without a word. The paint of six cars is what grows most, so it is finer than the screen needs there, but not finer than that. An iPad calls itself a Mac.
export const APPLE = PHONE && /iPhone|iPad|iPod|Macintosh/.test(UA);
export const QUALITY = PHONE ? Object.fromEntries(Object.entries(Q).map(([k, v]) => [k, { ...v, phone: true, samples: 0, px: Math.min(v.px, 1440), small: { low: 600, medium: 720, high: 810 }[k], aniso: 4, shadow: Math.min(v.shadow, 1536), livery: APPLE ? Math.min(2048, v.livery * .75) : v.livery }])) : Q;
export const FPS = PHONE ? [30, 60] : [60]; // the first one is the default

export const PHYS = {
  gravity: 16, step: 1 / 60,
  suspRest: 0.42, suspStiff: 46, suspDamp: 5.2,
  steerRate: 5.5, airControl: 2.4, arenaRadius: 206,
};
// Who meets whom, as [what I am, what I touch] in one number: everything touches everything, only questions leave something out. What has no group is in all of them
export const GROUP = { car: 0x0002ffff, floor: 0x0004ffff, noCars: 0xffff0005, solid: 0xffff0001 };

// speed m/s, accel m/s2, turn rad/s, grip 0..1, armor = hit points, mass kg
export const CARS = [
  { id: 'wolf',   speed: 40, accel: 19, turn: 2.15, grip: 7.0, armor: 100, mass: 1500, special: 'arc' },
  { id: 'nomad',  speed: 35, accel: 17, turn: 2.05, grip: 7.5, armor: 120, mass: 2000, special: 'strike' },
  { id: 'hornet', speed: 30, accel: 13, turn: 1.65, grip: 7.0, armor: 165, mass: 4200, special: 'swarm' },
  { id: 'fox',    speed: 43, accel: 23, turn: 2.45, grip: 6.2, armor: 92,  mass: 900,  special: 'twister', locked: true },
  { id: 'tanker', speed: 32, accel: 14, turn: 1.7,  grip: 7.2, armor: 150, mass: 3800, special: 'flame' },
  { id: 'frost',  speed: 34, accel: 16, turn: 1.95, grip: 7.0, armor: 125, mass: 2200, special: 'freeze' },
  { id: 'simoom', speed: 45, accel: 21, turn: 2.2,  grip: 7.4, armor: 95,  mass: 1100, special: 'ram' },
  { id: 'camel',  speed: 33, accel: 15, turn: 1.9,  grip: 7.0, armor: 135, mass: 2700, special: 'gas' },
  { id: 'ibex',   speed: 36, accel: 19, turn: 2.25, grip: 7.6, armor: 105, mass: 1500, special: 'rain' },
  { id: 'hedgehog', speed: 38, accel: 20, turn: 2.4, grip: 7.2, armor: 100, mass: 1250, special: 'quills' },
  { id: 'cosmos', speed: 35, accel: 16, turn: 2.0,  grip: 7.0, armor: 120, mass: 2100, special: 'hole' },
  { id: 'avalanche', speed: 37, accel: 18, turn: 2.0, grip: 7.8, armor: 138, mass: 3600, special: 'blizzard', locked: true },
  { id: 'requiem', speed: 43, accel: 21, turn: 2.2,  grip: 7.4, armor: 110, mass: 2300, special: 'souls', locked: true },
];

// The four figures of the garage, and the room above them. A player's car has a level for each, 0 from the factory and `top` at the most, and every level adds its `step` of the factory
// figure. js/player.js reads the levels from what was bought; nothing sells them yet. Computer drivers always have factory cars
export const STATS = ['speed', 'accel', 'turn', 'armor'], TUNE = { top: 5, step: { speed: .02, accel: .04, turn: .03, armor: .04 } };
export const tuned = (car, up) => up?.some(n => n > 0) ? { ...car, ...Object.fromEntries(STATS.map((k, i) => [k, car[k] * (1 + TUNE.step[k] * Math.min(TUNE.top, up[i] || 0))])) } : car;

export const WEAPONS = {
  gun:    { dmg: 1.15, rate: 0.075, speed: 190, range: 95, spread: 0.012, cone: 0.36, heat: 0.021, cool: 0.42 },
  homing: { dmg: 17, rate: 0.55, speed: 52, turn: 3.0, life: 4.5, radius: 5, ammo: 4 },
  rocket: { dmg: 9,  rate: 0.75, speed: 78, turn: 0, life: 2.2, radius: 4, ammo: 4, burst: 4 },
  mortar: { dmg: 28, rate: 1.1,  speed: 34, turn: 0, life: 6, radius: 10, ammo: 3 },
  mine:   { dmg: 26, rate: 0.6,  speed: 0, turn: 0, life: 60, radius: 7, ammo: 3 },
  arc:    { dmg: 20, rate: 1.1,  range: 36, jumps: 1, keep: 0.6, ammo: 3 },
  cannon: { dmg: 40, rate: 1.4,  speed: 88, turn: 0, life: 2, radius: 5, ammo: 2 },
  flame:  { dmg: 14, rate: 1.9,  time: 1.7, range: 18, cone: 0.36, ammo: 3 },
};
export const WEAPON_ORDER = ['homing', 'rocket', 'mortar', 'mine', 'arc', 'cannon', 'flame']; // the last three are the lightning and the flames of two cars in a smaller size, and a big gun

// lands, holds: how many of them usually hit one car, how long a car is usually held. Measured, only harm() needs them.
export const SPECIAL = {
  ammo: 2, max: 3, recharge: 32,
  arc:     { dmg: 34, range: 42, jumps: 3, keep: 0.62 },
  strike:  { dmg: 17, count: 7, radius: 9, lands: 2 },
  swarm:   { dmg: 5, count: 12, speed: 40, turn: 4.6, radius: 3, lands: 9 },
  twister: { dmg: 11, life: 7, speed: 19, radius: 9, holds: 4.6 },
  flame:   { dmg: 15, time: 3.2, range: 24, cone: 0.36 },
  freeze:  { dmg: 12, time: 3.6, range: 48 },
  ram:     { dmg: 34, time: 1.1, speed: 72 },
  gas:     { dmg: 15, count: 6, radius: 6.5, fuse: 3.2, lands: 2 },
  rain:    { dmg: 9, count: 12, radius: 6, spread: 6.5, grav: 26, lands: 4 },
  quills:  { dmg: 9, count: 24, speed: 66, range: 32, lands: 4 },
  hole:    { dmg: 30, pull: 5, time: 3.6, range: 46, radius: 17 },
  blizzard: { dmg: 24, time: 2, range: 40, width: 12, speed: 26 },
  souls:   { dmg: 8, count: 5, speed: 30, turn: 3.4, life: 5, range: 70, lands: 4 },
};

// The HP one use usually takes from one car: Skills shows it, and it makes the price of a special. The weakest one that is for sale costs BOLTS.swap.from, every HP more BOLTS.swap.hp
const HARM = { twister: q => q.dmg * q.holds, flame: q => q.dmg * q.time, hole: q => q.pull * q.time + q.dmg };
export const harm = (k, q = SPECIAL[k]) => HARM[k]?.(q) ?? q.dmg * (q.lands || q.burst || 1);
export const swaps = CARS.filter(c => !c.locked).map(c => c.special), swapPrice = k => Math.round((BOLTS.swap.from + BOLTS.swap.hp * (harm(k) - Math.min(...swaps.map(k => harm(k))))) / 50) * 50;

// Found on the road, they last a while: a shield that takes hits worth this share of the car's armour, double damage, and a jammer that homing weapons cannot follow.
export const BOOST = { shield: { share: 0.45, time: 22 }, power: { mul: 2, time: 12 }, jam: { time: 15 } };

// Everything that lies on the road glows in a colour of its own.
export const GLOW = { homing: 0xff5a2a, rocket: 0xffb02a, mortar: 0x8fd04a, mine: 0xd0483a, repair: 0x4fe07a, nitro: 0x47b8ff, special: 0xff4fd0, shield: 0x4ff2e0, power: 0xff3b30, jam: 0xf4ff3a, arc: 0x9d6bff, cannon: 0xf2e2b8, flame: 0xff7a1e };

export const RULES = {
  nitroMax: 100, nitroDrain: 34, nitroRegen: 3.5, nitroBoost: 1.45, nitroMin: 10, // an empty tank fills up this far before it burns again, not in every other step
  hpScale: { on: 4, off: 7 }, // healing on or off: without repairs the cars start with more armour, so that a battle still takes about five minutes
  ramDamage: 0.7, ramMax: 24, barrelDmg: 17, barrelRadius: 9,
  pickupRespawn: 14, repair: 0.35, waveRepair: 0.3, nitroPick: 60, // repairs are shares of the full armour
  diff: { easy: { aim: 0.5, fire: 0.5, dmg: 0.23 }, normal: { aim: 0.78, fire: 0.8, dmg: 0.325 }, hard: { aim: 1, fire: 1.15, dmg: 0.44 } }, // dmg: share of a rival's hit that reaches a player
  ownDmg: 0.65, // the same for a player's own blasts and crashes
};

export const PAINT = 460; // metres of the arena covered by the painted ground
// sun: azimuth deg (0 = +Z, 90 = +X), elevation deg. Colours are linear-ish HDR multipliers.
// Bolts, js/player.js. A win over the usual five rivals brings 30, 40 or 60. Every rival more is worth more than the one before, because they all drive and shoot at the same time: n rivals count
// n * (n + 5) / 50. Only bots count: nobody can tell an honest duel of two friends from one that was agreed. part: what the winner has done for it. Who has taken less than half a car of armour
// (own: 50 of about 100) from the bots gets less in proportion, because on Hard the bots wreck each other now and then while somebody just stands there.
// One hundred wins over five on Easy, 75 on Normal or 50 on Hard, in any mix, make 3,000. The server counts with the same figures (relay/players.js)
export const BOLTS = { win: { easy: 30, normal: 40, hard: 60 }, most: 7, own: 50, wave: .5, swap: { from: 600, hp: 25 }, up: [100, 150, 200, 250, 300], cars: { fox: 1800, avalanche: 3000, requiem: 3600 }, sale: [500, 1800, 3800, 8000] };
// sale: how many one can buy at once with money, in the Android app. Google Play knows them as bolts_500 and so on and has their prices. A size that was ever sold stays in the list
export const prize = (diff, n, part = 1) => Math.round((BOLTS.win[diff] || 0) * n * (n + 5) / 50 * part);
// Waves go on for as long as the player lasts, and what they have brought stays when it ends. So a wave that was held brings a share (BOLTS.wave) of the prize for as many rivals. part: as above, within this wave
export const waveSize = (players, wave) => Math.min(6, 1 + players + wave), held = (diff, n, part = 1) => Math.round(prize(diff, n) * BOLTS.wave * part);

// Supporter packs, bought with money in the Android app: a coat of paint for every car, a nitro flame of that colour and a badge. Each holds the ones before it, is always paid in full, and none
// makes a car stronger. Google Play knows them as pack_crimson, pack_gold and pack_onyx and has their prices. PLAY: the page of the app in the store, empty until it is there
export const COATS = ['crimson', 'gold', 'onyx'], PLAY = '';

export const TIMES = {
  dusk: {
    az: 236, el: 11, sun: [1.0, 0.72, 0.47], sunI: 6.2, zenith: [0.045, 0.075, 0.14], mid: [0.12, 0.155, 0.225], horizon: [1.35, 0.66, 0.21], ring: [0.8, 0.68, 0.55, 0.56],
    cloud: 1.18, cloudAmb: [0.09, 0.115, 0.17], look: [0.05, 0.03, 0.95, 0.12], fog: [0.21, 0.21, 0.26], fogSun: [1.1, 0.62, 0.28], fogD: 0.00105, env: 1.1, exposure: 1.0, stars: 0, lamps: 0.5,
  },
  noon: {
    az: 215, el: 43, sun: [1.0, 0.93, 0.80], sunI: 6.6, zenith: [0.09, 0.24, 0.62], mid: [0.32, 0.52, 0.86], horizon: [0.95, 0.98, 0.98], ring: [0.42, 0.40, 0.62, 0.34],
    cloud: 1.0, cloudAmb: [0.52, 0.60, 0.74], look: [0.34, 0.32, 1.0, 0.8], fog: [0.72, 0.72, 0.70], fogSun: [1.25, 1.12, 0.9], fogD: 0.0011, env: 0.85, exposure: 0.78, stars: 0, lamps: 0,
  },
  night: {
    az: 225, el: 32, sun: [0.50, 0.66, 1.0], sunI: 1.55, zenith: [0.006, 0.012, 0.034], mid: [0.018, 0.034, 0.075], horizon: [0.085, 0.075, 0.105], ring: [0.42, 0.40, 0.62, 0.34],
    cloud: 1.0, cloudAmb: [0.012, 0.018, 0.036], look: [0.34, 0.20, 1.0, 0.6], fog: [0.030, 0.038, 0.066], fogSun: [0.10, 0.13, 0.20], fogD: 0.0015, env: 1.25, exposure: 1.5, stars: 1, lamps: 1,
  },
};
