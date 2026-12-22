// Every tuning value of the game lives here.
// px = lines rendered on the short side of the screen, never more than the display has.
export const QUALITY = {
  low:    { px: 720,  lod: 16, samples: 2, shadow: 1024, staticShadow: 2048, paint: 2048, tex: 1024,  livery: 1536, sky: [1024, 384], grass: 1500, godrays: false, particles: 700 },
  medium: { px: 1080, lod: 30, samples: 4, shadow: 1024, staticShadow: 4096, paint: 4096, tex: 1024, livery: 2048, sky: [2048, 640], grass: 5000, godrays: true,  particles: 1300 },
  high:   { px: 1600, lod: 55, samples: 4, shadow: 2048, staticShadow: 4096, paint: 4096, tex: 1024, livery: 3072, sky: [3072, 896], grass: 10000, godrays: true,  particles: 2000 },
};

export const PHYS = {
  gravity: 16, step: 1 / 60,
  suspRest: 0.42, suspStiff: 46, suspDamp: 5.2,
  steerRate: 5.5, airControl: 2.4, arenaRadius: 206,
};

// speed m/s, accel m/s2, turn rad/s, grip 0..1, armor = hit points, mass kg
export const CARS = [
  { id: 'wolf',   speed: 40, accel: 19, turn: 2.15, grip: 7.0, armor: 100, mass: 1500, special: 'arc' },
  { id: 'nomad',  speed: 35, accel: 17, turn: 2.05, grip: 7.5, armor: 120, mass: 2000, special: 'strike' },
  { id: 'hornet', speed: 30, accel: 13, turn: 1.65, grip: 7.0, armor: 165, mass: 4200, special: 'swarm' },
  { id: 'fox',    speed: 43, accel: 23, turn: 2.45, grip: 6.2, armor: 80,  mass: 900,  special: 'twister' },
  { id: 'tanker', speed: 32, accel: 14, turn: 1.7,  grip: 7.2, armor: 150, mass: 3800, special: 'flame' },
  { id: 'frost',  speed: 34, accel: 16, turn: 1.95, grip: 7.0, armor: 125, mass: 2200, special: 'freeze' },
];

export const WEAPONS = {
  gun:    { dmg: 1.15, rate: 0.075, speed: 190, range: 95, spread: 0.012, cone: 0.36, heat: 0.021, cool: 0.42 },
  homing: { dmg: 17, rate: 0.55, speed: 52, turn: 3.0, life: 4.5, radius: 5, ammo: 4 },
  rocket: { dmg: 9,  rate: 0.75, speed: 78, turn: 0, life: 2.2, radius: 4, ammo: 4, burst: 4 },
  mortar: { dmg: 28, rate: 1.1,  speed: 34, turn: 0, life: 6, radius: 10, ammo: 3 },
  mine:   { dmg: 26, rate: 0.6,  speed: 0, turn: 0, life: 60, radius: 7, ammo: 3 },
};
export const WEAPON_ORDER = ['homing', 'rocket', 'mortar', 'mine'];

export const SPECIAL = {
  ammo: 2, max: 3, recharge: 32,
  arc:     { dmg: 34, range: 42, jumps: 3 },
  strike:  { dmg: 17, bombs: 7, radius: 9 },
  swarm:   { dmg: 5, count: 12, speed: 40, turn: 4.6, radius: 3 },
  twister: { dmg: 11, life: 7, speed: 19, radius: 9 },
  flame:   { dmg: 15, time: 3.2, range: 24, cone: 0.36 },
  freeze:  { dmg: 12, time: 3.6, range: 48 },
};

export const RULES = {
  nitroMax: 100, nitroDrain: 34, nitroRegen: 3.5, nitroBoost: 1.45,
  hpScale: 1.7, ramDamage: 0.7, ramMax: 24, barrelDmg: 17, barrelRadius: 9,
  pickupRespawn: 14, repair: 60, nitroPick: 60,
  diff: { easy: { aim: 0.5, fire: 0.5, dmg: 0.55 }, normal: { aim: 0.78, fire: 0.8, dmg: 0.85 }, hard: { aim: 1, fire: 1.15, dmg: 1.15 } },
};

// sun: azimuth deg (0 = +Z, 90 = +X), elevation deg. Colours are linear-ish HDR multipliers.
export const TIMES = {
  dusk: {
    az: 236, el: 13, sun: [1.0, 0.63, 0.36], sunI: 6.6, zenith: [0.055, 0.15, 0.36], mid: [0.27, 0.34, 0.50], horizon: [1.25, 0.66, 0.34],
    cloud: 0.50, cloudAmb: [0.17, 0.19, 0.31], fog: [0.42, 0.35, 0.40], fogSun: [1.75, 0.92, 0.46], fogD: 0.00105, env: 1.1, exposure: 1.0, stars: 0, lamps: 0.5,
  },
  noon: {
    az: 215, el: 43, sun: [1.0, 0.93, 0.80], sunI: 6.6, zenith: [0.09, 0.24, 0.62], mid: [0.32, 0.52, 0.86], horizon: [0.95, 0.98, 0.98],
    cloud: 0.42, cloudAmb: [0.52, 0.60, 0.74], fog: [0.72, 0.72, 0.70], fogSun: [1.25, 1.12, 0.9], fogD: 0.0011, env: 0.85, exposure: 0.78, stars: 0, lamps: 0,
  },
  night: {
    az: 225, el: 32, sun: [0.50, 0.66, 1.0], sunI: 1.55, zenith: [0.006, 0.012, 0.034], mid: [0.018, 0.034, 0.075], horizon: [0.085, 0.075, 0.105],
    cloud: 0.46, cloudAmb: [0.012, 0.018, 0.036], fog: [0.030, 0.038, 0.066], fogSun: [0.10, 0.13, 0.20], fogD: 0.0015, env: 1.25, exposure: 1.5, stars: 1, lamps: 1,
  },
};
