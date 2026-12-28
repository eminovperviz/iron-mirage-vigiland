// An airfield and rescue station high in the mountains, at a frozen lake, in deep winter. The same handles as boneyard.js, see map.js. Nothing of it is downloaded for another arena.
import * as THREE from 'three';
import { fbm2, noise2, smooth, clamp, rng, TAU } from '../util.js';
import { PAINT } from '../config.js';
import { height, cards } from '../terrain.js';
import { Herd, Item } from '../lod.js';
import { Kit } from '../kit.js';
import { atmo } from '../gfx.js';
import { hasModel, model } from '../models.js';
import { BODY, NRM } from '../textures.js';

// ---- the land -------------------------------------------------------------
const RUN = { x: 0, z: -92, a: 1.5, len: 330, w: 27 }, rs = Math.sin(RUN.a), rc = Math.cos(RUN.a);
const runLocal = (x, z) => { const dx = x - RUN.x, dz = z - RUN.z; return [dx * rc - dz * rs, dx * rs + dz * rc]; }; // [across, along]
const runWorld = (a, l) => [RUN.x + a * rc + l * rs, RUN.z - a * rs + l * rc];
const LAKE = { x: -88, z: 58, rx: 84, rz: 66, y: -1.5 }; // the ice; its shore winds in and out
const shore = a => 1 + .11 * Math.sin(2 * a + .6) + .07 * Math.sin(3 * a + 2.1) + .04 * Math.sin(5 * a + .7);
const onLake = (x, z) => { const u = (x - LAKE.x) / LAKE.rx, v = (z - LAKE.z) / LAKE.rz, q = u * u + v * v; return q > 2.2 ? 9 : Math.sqrt(q) / shore(Math.atan2(v, u)); }; // 1 on the shore
// flat places: x, z, half-x, half-z, feather, height
const PADS = [[84, 2, 50, 52, 13, 0], [118, 140, 36, 26, 15, 2.4], [164, 66, 20, 17, 13, 1.2], [142, -156, 34, 24, 13, 0]];
const HILL = { x: -128, z: -152, r: 15, h: 8.5 }; // the radar stands on it
const ROADS = [ // half width, points
  [6.5, [[74, -46], [72, -84]]], [6.5, [[38, 4], [14, -14], [-8, -46], [-18, -84]]], [4.6, [[96, 48], [100, 76], [108, 102], [112, 118]]], [4.6, [[128, 18], [142, 40], [152, 62]]], [5.5, [[152, -88], [158, -112], [150, -136]]],
  [4.4, [[92, 148], [48, 168], [-6, 172], [-64, 158], [-118, 156], [-164, 134], [-186, 92], [-190, 40], [-188, -18], [-182, -66], [-164, -98]]], [4.4, [[-120, -96], [-104, -118], [-102, -142], [-118, -153]]], [4.4, [[40, 26], [16, 42], [-6, 50]]],
];
const WAYS = ROADS.map(([w, p]) => [w, new THREE.CatmullRomCurve3(p.map(q => new THREE.Vector3(q[0], 0, q[1]))).getSpacedPoints(Math.ceil(p.length * 26)).map(v => [v.x, v.z])]);
const G = 241, near = new Float32Array(G * G).fill(20); // how far the edge of the next road is, every two metres: asked for with every height
for (const [w, L] of WAYS) for (const [x, z] of L) { const i = Math.round(x / 2) + 120, j = Math.round(z / 2) + 120; for (let b = -12; b <= 12; b++) for (let a = -12; a <= 12; a++) { const u = i + a, v = j + b; if (u < 0 || v < 0 || u >= G || v >= G) continue; const o = v * G + u; near[o] = Math.min(near[o], Math.hypot(u * 2 - 240 - x, v * 2 - 240 - z) - w); } }
const toRoad = (x, z) => { const u = x / 2 + 120, v = z / 2 + 120, i = Math.floor(u), j = Math.floor(v); if (i < 0 || j < 0 || i >= G - 1 || j >= G - 1) return 20; const a = u - i, b = v - j, o = j * G + i; return (near[o] * (1 - a) + near[o + 1] * a) * (1 - b) + (near[o + G] * (1 - a) + near[o + G + 1] * a) * b; };
// Drifts: the wind has blown them up slowly on one side, on the other they break off. x, z, way of the wind, half length, half width, height
const DRIFTS = [
  [-150, 30, .9, 13, 9, 2.3], [-46, 96, 2.6, 12, 9, 2.2], [-104, 104, 1.6, 11, 8, 1.9], [-44, 34, -.8, 11, 8, 1.8], // on the lake
  [20, 96, 2.2, 15, 11, 3], [-20, -128, 1.4, 15, 10, 3], [60, -140, -1.3, 14, 10, 2.8], [-70, -40, -.4, 16, 11, 3.2], [-150, -58, 2.4, 14, 10, 2.8], [12, 20, .5, 13, 9, 2.4], [160, 104, -2.6, 13, 9, 2.6], [40, 128, -1.9, 14, 10, 2.8], [-96, 178, 1.2, 14, 10, 2.8], [176, -40, .2, 15, 10, 3], [-40, -160, 1.9, 14, 10, 2.8], [180, 150, 2.8, 13, 9, 2.6],
].map(d => [...d, Math.sin(d[2]), Math.cos(d[2])]);
const within = (a, b, r) => a * a + b * b < r * r;
const WEST = 236 * Math.PI / 180, turn = (a, b) => { const d = Math.abs(a - b) % TAU; return d > Math.PI ? TAU - d : d; }; // the valley opens where the sun goes down
const HORNS = [[-1010, -330, 430, 560, .4], [-420, -1000, 500, 640, 1.1], [420, -820, 330, 460, 2.2], [980, -240, 400, 560, .2], [860, 520, 360, 500, 1.7], [120, 980, 380, 540, .8], [-1220, 420, 300, 520, 2.6]]; // the great peaks: x, z, height, reach, turn
const ridge = (x, z, o) => 1 - Math.abs(fbm2(x, z, o) * 2 - 1);

function land(x, z, seen) {
  const d = Math.sqrt(Math.sqrt(x * x * x * x + z * z * z * z)), [across, along] = runLocal(x, z), A = Math.abs(across), end = smooth(178, 164, Math.abs(along)); // distance on a rounded square
  let flat = (1 - smooth(15, 30, A)) * end, pad = 0, top = 0; for (const p of PADS) { const k = 1 - smooth(0, p[4], Math.max(Math.abs(x - p[0]) - p[2], Math.abs(z - p[1]) - p[3])); if (k > pad) { pad = k; top = p[5]; } } flat = Math.max(flat, pad);
  let h = (fbm2(x * .017 + 15, z * .017 + 4, 4) - .42) * 5 + (noise2(x * .045 + z * .02, z * .13 - x * .05) - .5) * .7; h = h * (1 - flat) + top * pad;
  const road = d < 236 ? toRoad(x, z) : 20; if (road < 9 && road > -1) { const b = (road - 2.6) / 1.7; h += .75 * Math.exp(-b * b) * (1 - flat) * (.55 + .7 * noise2(x * .11, z * .11)); } // what the plough has pushed aside
  if (A > 13 && A < 26 && road > 1) { const b = (A - 18.6) / 2.3; h += 1.05 * Math.exp(-b * b) * end * (1 - pad) * smooth(1, 6, road) * (.5 + .75 * noise2(x * .07 + 9, z * .07)); }
  if (within(x - HILL.x, z - HILL.z, 62)) { const u = x - HILL.x, v = z - HILL.z, q = Math.hypot(u, v), s = (u + v * .4) / (q + .01); h += (HILL.h - h) * (1 - smooth(HILL.r, HILL.r + 24 + 18 * smooth(.1, .9, s), q)); } // steep behind, a ramp in front
  const l = within(x - LAKE.x, z - LAKE.z, 128) ? onLake(x, z) : 9; if (l < 1.16) { h += .9 * Math.exp(-(((l - 1.07) / .05) ** 2)) * smooth(.4, 3, road); h += (LAKE.y - h) * (1 - smooth(.965, 1.06, l)); }
  for (const p of DRIFTS) { const a = x - p[0], b = z - p[1]; if (!within(a, b, p[3] + 6)) continue; const v = (a * p[6] + b * p[7]) / p[3], u = Math.abs(a * p[7] - b * p[6]) / p[4] * (1 + .25 * v); if (Math.abs(v) < 1 && u < 1) h += p[5] * smooth(-1, .5, v) * smooth(1, .5, v) * smooth(1, .35, u); }
  if (d < 186) return h;
  const R = Math.hypot(x, z), at = Math.atan2(x, z), open = 1 - .82 * Math.exp(-((turn(at, WEST) / .36) ** 2)), rim = smooth(186, 246, d);
  h += rim * (1 - pad) * (12 + 26 * fbm2(x * .013 + 40, z * .013 + 3, 4)) * (.35 + .65 * open);
  if (R > 236) {
    const o = smooth(236, 620, R), wx = x + 60 * (noise2(x * .006, z * .006) - .5), wz = z + 60 * (noise2(x * .006 + 7, z * .006 + 3) - .5), r1 = ridge(wx * .0031 + 3, wz * .0031 + 8, 5), r2 = ridge(wx * .0088 + 1, wz * .0088, 3); let m = (40 + 250 * r1 * r1 * r1) * (.55 + .45 * r2) + 26 * r2 * r2;
    for (const [X, Z, H, L, t] of HORNS) { const u = (wx - X) / L, v = (wz - Z) / L; if (u * u + v * v > 1.4) continue; const c = Math.cos(t), s = Math.sin(t), p = u * c - v * s, q = u * s + v * c; let f = Math.max(p, -p * .8 + q * .62, -p * .9 - q * .55, q * .9 + p * .3, -q * .95 + p * .35); f = f + .085 * (r2 - .6) + .12 * (r1 - .6); m = Math.max(m, H * (1 - f * 1.25) * (1 - .25 * smooth(0, .5, f)) + (m - 120) * .25); } // a pyramid: the highest of five slopes
    h += o * m * open + 40 * smooth(700, 1700, R) * open;
  }
  return h;
}
// The mountains close up: gullies and ribs that run down the slopes
function crag(x, z, y, k) { const up = smooth(16, 60, y), g = ridge(x * .019 + 40, z * .019 + 7, 4), e = ridge(x * .046 + 9, z * .046 + 21, 3); return y + k * up * ((g - .66) * 30 * smooth(20, 200, y) + (e - .66) * 9 + (noise2(x * .11, z * .11) - .5) * 4); }

// ---- painted masks --------------------------------------------------------
const ICE = [[-120, 4, 9, 4], [-86, -5, 12, 5], [-34, 6, 10, 4.5], [8, -3, 13, 5], [58, 5, 9, 4], [104, -5, 12, 5], [140, 4, 8, 4]].map(([l, a, rx, rz]) => [...runWorld(a, l), rx, rz, Math.PI / 2 - RUN.a]).concat([[96, -20, 9, 6, .4], [58, 24, 8, 5, 1.2], [112, 30, 7, 5, .2], [70, -36, 6, 4, 2]]); // frozen puddles on the runway and the apron: x, z, half axes, turn
const line = (g, L, w, c) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); L.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
const page = (g, S, y) => { const k = S / PAINT; g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.setTransform(k, 0, 0, k, S / 2, S / 2 - y); g.lineJoin = 'round'; g.lineCap = 'butt'; };
// Both are drawn in strips of STRIP rows, from row y on
function paint(g, S, y) { // R cleared asphalt  G ice  B white paint
  page(g, S, y); g.globalCompositeOperation = 'lighten';
  g.lineCap = 'round'; for (const [w, L] of WAYS.slice(0, 5)) line(g, L, w * 1.7, '#d00'); g.lineCap = 'butt';
  for (let i = 5; i >= 0; i--) { const e = i * .7; g.fillStyle = `rgb(${255 - i * 45},0,0)`; for (const [x, z, w, d] of [[36, -46, 96, 96], [94, 120, 46, 36], [118, -174, 48, 36]]) g.fillRect(x - e, z - e, w + 2 * e, d + 2 * e); }
  for (let i = 7; i >= 0; i--) { const f = .94 + i * .012; g.fillStyle = `rgb(0,${255 - i * 34},0)`; g.beginPath(); for (let a = 0; a < TAU; a += .04) { const r = shore(a) * f; g.lineTo(LAKE.x + Math.cos(a) * r * LAKE.rx, LAKE.z + Math.sin(a) * r * LAKE.rz); } g.fill(); }
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); g.fillStyle = '#f00'; g.fillRect(-RUN.w / 2 - 1.5, -RUN.len / 2, RUN.w + 3, RUN.len);
  g.globalCompositeOperation = 'lighter'; g.fillStyle = '#00f'; for (const s of [-1, 1]) g.fillRect(s * (RUN.w / 2 - .9) - .45, -RUN.len / 2 + 4, .9, RUN.len - 8);
  for (let z = -RUN.len / 2 + 58; z < RUN.len / 2 - 56; z += 15) g.fillRect(-.45, z, .9, 9);
  for (const e of [-1, 1]) { for (let i = 0; i < 6; i++) for (const s of [-1, 1]) g.fillRect(s * (2.4 + i * 1.7) - .5, e * (RUN.len / 2 - 14) - 9, 1, 18); g.save(); g.translate(0, e * (RUN.len / 2 - 38)); if (e < 0) g.rotate(Math.PI); g.scale(1, 1.7); g.font = '700 10px "Saira Condensed", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(e > 0 ? '27' : '09', 0, 0); g.restore(); }
  g.restore(); g.strokeStyle = '#00f'; g.lineWidth = .7; g.beginPath(); g.arc(75, 20, 11, 0, TAU); g.stroke(); g.lineWidth = .35; g.beginPath(); g.moveTo(74, -46); g.lineTo(74, 4); g.moveTo(38, 4); g.lineTo(60, 14); g.stroke(); g.font = '700 13px "Saira Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#00f'; g.fillText('H', 75, 20.9);
  g.globalCompositeOperation = 'lighten'; for (const [x, z, a, b, t] of ICE) for (let i = 4; i >= 0; i--) { g.fillStyle = `rgb(0,${255 - i * 50},0)`; g.beginPath(); g.ellipse(x, z, a * (.7 + i * .09), b * (.7 + i * .09), t, 0, TAU); g.fill(); }
}
function wear(g, S, y, STRIP) { // R earth blown bare  G dark: soot, oil, rubber  B driven hard
  const k = S / PAINT, R = rng(23), top = (y - S / 2) / k, end = top + STRIP / k; page(g, S, y); g.globalCompositeOperation = 'lighter';
  const blob = (x, z, r, c, a, s = 1) => { if (z + r < top || z - r > end) return; g.save(); g.translate(x, z); g.rotate(.4); g.scale(1, s); const q = g.createRadialGradient(0, 0, 0, 0, 0, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(-r, -r, 2 * r, 2 * r); g.restore(); };
  for (let i = 0; i < 60; i++) blob(R.range(-215, 215), R.range(-215, 215), R.range(7, 20), '255,0,0', R.range(.25, .7), R.range(.3, .7));
  for (const [w, L] of WAYS) { line(g, L, w * 2.1, 'rgba(0,0,255,.55)'); line(g, L, w * 1.5, 'rgba(0,0,255,.4)'); }
  for (const p of PADS) { g.fillStyle = 'rgba(0,0,255,.6)'; g.fillRect(p[0] - p[2] - 3, p[1] - p[3] - 3, p[2] * 2 + 6, p[3] * 2 + 6); } blob(HILL.x, HILL.z, 24, '0,0,255', .9);
  g.lineCap = 'round'; const tracks = (L, a) => { for (const e of [-1, 1]) { const M = L.map((p, i) => { const q = L[Math.min(i + 1, L.length - 1)], o = L[Math.max(i - 1, 0)], dx = q[0] - o[0], dz = q[1] - o[1], l = Math.hypot(dx, dz) || 1; return [p[0] - dz / l * .85 * e, p[1] + dx / l * .85 * e]; }); line(g, M, .5, `rgba(0,0,255,${a})`); line(g, M, .34, `rgba(0,90,0,${a})`); } };
  for (let i = 0; i < 64; i++) { let x = R.range(-190, 190), z = R.range(-190, 190), a = R() * TAU, da = 0; const L = []; for (let s = 0; s < 80; s++) { da = clamp(da + R.range(-.03, .03), -.09, .09); a += da; x += Math.cos(a) * 1.8; z += Math.sin(a) * 1.8; L.push([x, z]); } tracks(L, R.range(.35, .8)); } // where somebody has been before
  for (const [, L] of WAYS) for (let i = 0; i < 3; i++) { const o = R.range(-1.6, 1.6); tracks(L.map(([x, z], j) => [x + o * Math.sin(j * .11 + i), z + o * Math.cos(j * .09 + i)]), .8); }
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); for (let i = 0; i < 60; i++) { const e = R() < .5 ? -1 : 1, x = (R() < .5 ? -1 : 1) * R.range(1.4, 4.6), z = e * R.range(60, 135), l = R.range(14, 40); g.fillStyle = `rgba(0,255,0,${R.range(.06, .16)})`; g.fillRect(x - .22, z - l / 2, .44, l); } g.restore();
  for (let i = 0; i < 40; i++) blob(R.range(40, 130), R.range(-44, 48), R.range(.8, 3), '0,255,0', R.range(.3, .7)); for (let i = 0; i < 16; i++) blob(R.range(120, 164), R.range(-172, -140), R.range(1, 4), '0,255,0', R.range(.4, .8));
}

// ---- how it looks ---------------------------------------------------------
const GROUNDS = {
  snow: [`
    vec2 w = u + (vec2(fbm(u,3.,4),fbm(u+.37,3.,4))-.5)*.10; float dune = fbm(u,3.,5), g = fbm(u,200.,3), m = smoothstep(.40,.66,fbm(u+.2,4.,3));
    float rip = pow(.5+.5*sin((w.y*13.+w.x*3.+fbm(u,3.,4)*2.6)*6.2831853), 1.6), lip = pow(.5+.5*sin((w.y*31.-w.x*5.+fbm(u+.4,5.,4)*3.)*6.2831853), 2.4);
    vec3 v = vor(w+.2,26.,.95); float crust = smoothstep(.0,.16,v.y-v.x);
    h = .16 + dune*.46 + rip*.20*m + lip*.08*(1.-m) + g*.055 + (1.-crust)*-.05*smoothstep(.5,.7,fbm(u+.7,5.,4));
    a = vec3(.80 + .16*dune + .06*rip*m + (g-.5)*.10);`, 4.2],
  pack: [`
    float n = fbm(u,6.,5), g = fbm(u,190.,3); vec2 w = u + (vec2(fbm(u,8.,4),fbm(u+.5,8.,4))-.5)*.03; vec3 v = vor(w,22.,.9), c = vor(w+.13,58.,.95);
    float lump = smoothstep(.5,.1,v.x)*step(.45,v.z), bit = smoothstep(.42,.1,c.x)*step(.55,c.z);
    h = .24 + n*.34 + lump*.20*smoothstep(.45,.65,fbm(u+.6,5.,4)) + bit*.13 + g*.07;
    a = vec3(.62 + .22*n + .12*lump + .08*bit + (g-.5)*.12); a *= mix(1., .80, smoothstep(.52,.70,fbm(u+.8,5.,5)));`, 5.2],
  asphalt: [BODY.asphalt, NRM.asphalt],
  ice: [`
    vec2 w = u + (vec2(fbm(u,5.,5),fbm(u+.4,5.,5))-.5)*.16; vec3 c = vor(w,3.,.98), d = vor(w+.31,7.,.98), e = vor(w+.17,19.,.98); float n = fbm(u,4.,6), f = fbm(u+.6,11.,4), g = fbm(u,150.,3);
    float a1 = smoothstep(.030,.0,c.y-c.x), h1_ = smoothstep(.17,.0,c.y-c.x), a2 = smoothstep(.030,.0,d.y-d.x)*step(.35,d.z), h2_ = smoothstep(.13,.0,d.y-d.x)*step(.35,d.z), a3 = smoothstep(.05,.0,e.y-e.x)*smoothstep(.5,.66,f);
    vec3 b = vor(u+.2,70.,.9); float bub = smoothstep(.30,.16,b.x)*step(.55,b.z)*smoothstep(.55,.68,fbm(u+.15,5.,4));
    float k = .10 + .26*smoothstep(.3,.75,n) + .20*h1_*(.4+.8*f) + .12*h2_ + .55*a1 + .38*a2 + .30*a3 + .35*bub;
    h = .5 + n*.10 + g*.02 - a1*.30 - a2*.16 - a3*.08; a = vec3(clamp(k + (g-.5)*.05, 0., 1.));`, 3.0],
};
// Every ground layer is read only where it shows. EYE, LINE and HAND as in boneyard.js; SORT tells how much of each of the four grounds there is
const PARS = /* glsl */`
        varying vec3 vW; varying vec3 vWN; uniform sampler2D tRk,tRn,tPaint,tWear,tNz; uniform highp sampler2DArray gH;
        #define SNOW 0.
        #define PACK 1.
        #define ASPHALT 2.
        #define ICE 3.
        #define OF_SNOW SNOW, vec3(.02,.05,.10), vec3(.70,.70,.68), .86
        #define OF_PACK PACK, vec3(.01,.045,.09), vec3(.72,.75,.76), .62
        #define OF_ASPHALT ASPHALT, vec3(-.0095,.002,.0165), vec3(.95,.93,.92), .80
        #define OF_ICE ICE, vec3(-.006,.030,.052), vec3(.50,.66,.72), .16
        vec3 gN; float gR, gAO; float luma3(vec3 c){ return dot(c, vec3(.3,.6,.1)); }
        struct L { vec3 a; vec4 n; };
        L smp(float i, vec3 c0, vec3 c1, float r, vec2 p, float s1, float s2, float k){ vec4 n1 = texture(gH,vec3(p/s1,i)), n2 = texture(gH,vec3(p.yx/s2+.37,i)); return L(max(c0 + c1*mix(n1.a*n1.a, n2.a*n2.a, k), 0.), vec4(mix(n1.xy,n2.yx,k*.6)*2.-1., mix(n1.b,n2.b,k), r)); }
        void mixL(inout L a, L b, float w){ a.a=mix(a.a,b.a,w); a.n=mix(a.n,b.n,w); }
        float glint(vec2 p, vec3 v, float s){ vec2 c = floor(p*s); float r = fract(sin(dot(c,vec2(12.9898,78.233)))*43758.5453), a = fract(r*37.7 + dot(v,vec3(9.1,5.3,7.7))*(2.+r)); return step(.90,r)*smoothstep(.90,1.,a)*smoothstep(.5,.1,length(fract(p*s)-.5)); }`;
const KINDS = /* glsl */`
        { vec2 p = vW.xz, q = p/${PAINT}.0 + .5; float D = EYE, far = smoothstep(25.,160.,D), slope = 1.-vWN.y;
          vec4 nz = texture2D(tNz, p/61.), nf = texture2D(tNz, p/9.), nw = texture2D(tNz, vec2(p.x*.0047+p.y*.0021, p.y*.021-p.x*.0093)); // the last one combed by the wind
          float ins = step(max(abs(p.x),abs(p.y)), ${PAINT / 2 - 1}.0);
          vec4 pt = texture2D(tPaint, vec2(q.x,1.-q.y))*ins, wr = texture2D(tWear, vec2(q.x,1.-q.y)); gAO = mix(1., wr.a, ins); wr *= ins;
          float ed = (nf.g-.5)*.5 + (nz.b-.5)*.2, blow = nw.r*.62 + nf.g*.22 + nz.g*.16, cl = smoothstep(.20,.42, slope + (nf.r-.5)*.10 + (nz.g-.5)*.16);
          float wi = smoothstep(.40,.60, pt.g + ed*.5)*(p.x < 2. && p.y > -14. ? smoothstep(${(LAKE.y + .5).toFixed(2)},${(LAKE.y + .12).toFixed(2)},vW.y + (nf.g-.5)*.2) : 1.), wa = smoothstep(.40,.60, pt.r + ed*.55)*(1.-wi), wc = wi*(1.-smoothstep(.56,.72, blow + (1.-pt.g)*.5)*.94); wa *= 1.-smoothstep(.56,.74, nw.r*.66 + nw.g*.22 + nf.g*.12 + (.85-pt.r)*.6)*.94;
          L g; g.a = vec3(0.); g.n = vec4(0.,0.,.5,.9); vec3 rN = vec3(0.); float hard = clamp(wa+wc,0.,1.), wd = clamp(wr.b*1.05 + (nf.g-.5)*.35, 0., 1.);
          if(hard < .996 && cl < .995){
            g = smp(OF_SNOW,p,7.,29.,mix(.35,.6,far));
            if(wd > .05){ L d = smp(OF_PACK,p,5.,23.,mix(.3,.55,far)); mixL(g, d, smoothstep(.08,.62, wd + (d.n.b-g.n.b)*.35)); }
            float bare = smoothstep(.62,.86, wr.r*.9 + (nf.r-.5)*.7 + (nz.r-.5)*.5 + (.5-g.n.b)*.5); g.a = mix(g.a, vec3(.105,.090,.078)*(.6+.8*nf.g), bare*.85); g.n.a = mix(g.n.a, .95, bare); // stones and frozen earth look out
            g.a *= mix(vec3(.90,.95,1.02), vec3(1.03,1.01,.98), nz.r);
            #ifdef GLINTS
            if(D < 22.){ vec3 v = normalize(vW-cameraPosition); g.a += (glint(p,v,31.) + glint(p.yx+3.7,v,57.))*3.2*(1.-smoothstep(9.,22.,D))*(1.-bare)*(1.-wd*.5); }
            #endif
          }
          if(cl > .01){ // rock where it is too steep for snow, seen from the side
            float st = texture2D(tNz, vec2(vW.y*.031 + nz.r*.14, .3)).r; vec3 rock = mix(vec3(.066,.070,.086), vec3(.150,.146,.152), st)*(.7+.5*nf.r);
            vec2 bw = vWN.xz*vWN.xz; bw *= bw; bw = max(bw/(bw.x+bw.y+1e-6) - .06, 0.); bw = bw.x+bw.y > 0. ? bw/(bw.x+bw.y) : vec2(1.,0.);
            vec3 k2 = vec3(0.), k3 = k2; vec4 n2 = vec4(0.);
            #define SIDE(W, X) if(W > 0.){ vec2 u = vec2(X,vW.y); k2 += texture2D(tRk,u/41.+.3).rgb*W; k3 += texture2D(tRk,u/173.+.1).rgb*W; n2 += texture2D(tRn,u/41.+.3)*W; }
            SIDE(bw.x, p.y) SIDE(bw.y, p.x)
            float gul = texture2D(tNz,vec2((p.x*bw.y+p.y*bw.x)/52., vW.y/300.)).g, l2 = luma3(k2), l3 = luma3(k3);
            rock *= mix(.55,1.5,smoothstep(.10,.5,l2))*mix(.6,1.4,smoothstep(.12,.42,l3))*mix(.75,1.2,smoothstep(.3,.62,gul));
            float ledge = smoothstep(.36,.60, l2*.55 + l3*.55 + gul*.35 + (nz.r-.5)*.3 + (.42-slope)*1.1); rock = mix(rock, vec3(.66,.72,.80), ledge*.92); // it holds on to every ledge
            vec2 a1 = (n2.xy*2.-1.)*1.5; rN = vec3(a1.x*bw.y, a1.y, a1.x*bw.x)*cl; g.a = mix(g.a, rock, cl); g.n.xy *= 1.-cl; g.n.a = mix(g.n.a, .9, cl);
          }
          if(wa > .002){ L t = smp(OF_ASPHALT,p,8.,29.,mix(.25,.5,far)); t.a *= vec3(.60,.63,.70); float rime = smoothstep(.34,.72, nw.r*.75 + nf.g*.22 + (t.n.b-.5)*.5 - wr.g*.4); t.a = mix(t.a, vec3(.56,.62,.70), rime*.62); t.n.a = mix(t.n.a, .9, rime); mixL(g, t, wa); }
          if(wc > .002){ L c = smp(OF_ICE,p,19.,47.,.38); 
            #ifdef GLINTS
            if(D < 60.){ vec3 v = normalize(vW-cameraPosition); vec2 o = v.xz/max(-v.y,.12)*.5; float deep = texture(gH,vec3((p+o)/27.+.13,ICE)).a; c.a += vec3(.05,.12,.14)*smoothstep(.35,.85,deep)*(1.-smoothstep(30.,60.,D)); } // a second net of cracks half a metre down
            #endif
            float frost = smoothstep(.40,.66, blow + (nf.g-.5)*.5); c.a = mix(c.a, vec3(.60,.70,.77), frost*.42); c.n.a = mix(c.n.a, .5, frost*.8); c.n.xy *= .5; c.n.a = max(c.n.a, .34); mixL(g,c,wc); }
          if(pt.b > .35 && wa > 0.){ float pn = smoothstep(.35,.6,pt.b) * smoothstep(.34,.56, nf.g*.6+texture2D(tNz,p/2.3).g*.5+.02) * wa; LINE(vec3(.62,.62,.60)*(.75+.35*nf.r), pn*.85) }
          float soot = wr.g*smoothstep(.2,.6,nf.r*.6+nf.g*.5+wr.g*.4); g.a *= mix(vec3(1.), mix(vec3(.62,.68,.76), vec3(.25), hard), clamp(soot,0.,1.));
          gAO = mix(gAO,1.,.10); g.a *= mix(.93,1.05,nz.r) * mix(1.,gAO,.3);
          float ns = mix(1.,.35,far); vec3 N = normalize(vWN); gN = normalize(vec3(N.x + g.n.x*ns, N.y, N.z + g.n.y*ns) + rN*(1.-hard)*mix(1.,.7,far)); gR = g.n.a; diffuseColor.rgb = g.a; HAND }`;
const SORT = 'float s_ = (1.-wa)*(1.-wc), d_ = max(smoothstep(.08,.62,wd), cl); gl_FragColor = vec4(s_*(1.-d_), s_*d_, wa, wc);';

// ---- pines ----------------------------------------------------------------
// One metre high here, every tree has its own size. level 0: boughs cut out of a picture, a heap of snow on each; 1: flat boughs; 2: three cards that show a whole tree. All of it is one piece with one material (assets/tex/pines.webp)
function pine(level, slim) {
  const p = [], n = [], u = [], c = [], w = [], id = [], R = rng(slim ? 41 : 17), WHITE = [2.51 / 4, .434], v = new THREE.Vector3();
  const at = (x, y, z, nx, ny, nz, U, V, k, s = 0) => { v.set(nx, ny, nz).normalize(); p.push(x, y, z); n.push(v.x, v.y, v.z); u.push(U, V); c.push(...(k.length ? k : [k, k, k])); w.push(s); return p.length / 3 - 1; }, face = (...q) => id.push(...q);
  const net = (b, rows, cols) => { for (let y = 0; y < rows - 1; y++) for (let x = 0; x < cols - 1; x++) { const k = b + y * cols + x; face(k, k + 1, k + cols + 1, k, k + cols + 1, k + cols); } };
  if (level > 1) {
    for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3 + .3, C = Math.cos(a), S = Math.sin(a), b = p.length / 3, h = slim ? .40 : .51; for (const y of [0, 1]) for (const x of [-1, 1]) at(C * x * h, y * 1.02 - .01, S * x * h, C * x * .6, .55, S * x * .6, (3.004 + (i & 1 ? 1 - x : 1 + x) / 2 * .992) / 4, y * .985 + .004, y ? 1.05 : .72, .15 * y); face(b, b + 1, b + 3, b, b + 3, b + 2); }
  } else {
    for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3 + .1, C = Math.cos(a), S = Math.sin(a), b = p.length / 3, h = slim ? .27 : .34; for (const y of [0, 1]) for (const x of [-1, 1]) at(C * x * h, .10 + y * .86, S * x * h, C * x * .6, .55, S * x * .6, (3.004 + (1 + x) / 2 * .992) / 4, .10 + y * .88, .5 + .3 * y, .15 * y); face(b, b + 1, b + 3, b, b + 3, b + 2); } // the thicket around the trunk: the picture of a whole tree, a size smaller
    { const T = level ? 3 : 6, b = p.length / 3; for (const [y, r] of [[-.03, .019], [.9, .004]]) for (let i = 0; i <= T; i++) { const a = i / T * TAU; at(Math.cos(a) * r, y, Math.sin(a) * r, Math.cos(a), .1, Math.sin(a), ...WHITE, [.045, .034, .028], .15 * y); } for (let i = 0; i < T; i++) face(b + i, b + T + 1 + i, b + T + 2 + i, b + i, b + T + 2 + i, b + i + 1); }
    const N = slim ? 15 : 13; let turn = 0;
    for (let i = 0; i < N; i++) {
      const t = i / (N - 1), y0 = .13 + .83 * t ** .82, L = ((slim ? .185 : .235) * (1 - t) ** .78 + .035) * (i % 2 ? 1 : .88), K = Math.round(7.4 - 3.6 * t); turn += 2.1;
      for (let j = 0; j < K; j++) {
        const a = turn + (j + R() * .4) / K * TAU, C = Math.cos(a), S = Math.sin(a), l = L * R.range(.86, 1.14), fall = (slim ? .60 : .46) - .85 * t * t + R.range(-.12, .12), dark = .55 + .45 * t, b = p.length / 3, X = level ? 1 : 2, Y = level ? 1 : 2, W = l * (.52 + .12 * t);
        for (let y = 0; y <= Y; y++) for (let x = 0; x <= X; x++) { const f = y / Y, q = x / X * 2 - 1, d = l * f, h = y0 + l * (.10 * f - fall * f * f) - Math.abs(q) * l * (level ? .10 : .16) * (.4 + f); at(C * d - S * q * W, h, S * d + C * q * W, C * (.35 + fall * f) - S * q * .5, 1, S * (.35 + fall * f) + C * q * .5, (2.004 + (x / X) * .992) / 4, f * .985 + .004, (.42 + .58 * f) * dark + .12, .15 * h); }
        net(b, Y + 1, X + 1); if (level || R() < .3) continue;
        const e = p.length / 3, m = R.range(.12, .19) * l, H = R.range(.07, .11) * l, o = R.range(-.08, .08) * l; // the heap
        for (let y = 0; y < 4; y++) for (let x = 0; x < 3; x++) { const f = [.22, .45, .72, .94][y], q = x - 1, d = l * f, k = [0, 1, .85, 0][y], h = y0 + l * (.10 * f - fall * f * f) + (q ? -.05 * l : H * k); at(C * d - S * (o + q * m * (y % 3 ? 1 : .35)), h, S * d + C * (o + q * m * (y % 3 ? 1 : .35)), C * ([-.5, 0, .3, .9][y] + .3) - S * q * .9, .9, S * ([-.5, 0, .3, .9][y] + .3) + C * q * .9, ...WHITE, [.93 * dark + .1, .95 * dark + .1, .97 * dark + .1], .15 * h); }
        net(e, 4, 3);
      }
    }
  }
  const g = new THREE.BufferGeometry(); for (const [k, L, z] of [['position', p, 3], ['normal', n, 3], ['uv', u, 2], ['color', c, 3], ['sway', w, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(L, z)); g.setIndex(id); return g;
}
const COPSES = [[22, 128, 16, 13], [-30, 148, 14, 11], [-150, 112, 13, 10], [154, 98, 11, 7], [70, 108, 10, 7], [-8, -148, 15, 12], [-68, -128, 13, 10], [92, -138, 11, 8], [-150, -84, 13, 10], [-60, -52, 11, 8], [6, 76, 9, 6], [186, -96, 12, 9], [158, 172, 14, 11], [-172, 10, 9, 6], [84, 186, 13, 10], [150, -44, 7, 4]]; // x, z, reach, trees
// Where they stand: copses among the drifts, the edge of the forest all around and the slopes above it. [x, z, height, turn, slim]
function forest(free) {
  const R = rng(64), T = [], add = (x, z, h, gap) => { if (T.some(t => within(t[0] - x, t[1] - z, gap)) || !free(x, z)) return 0; T.push([x, z, h, R() * TAU, R() < .4 ? 1 : 0]); return 1; }, deep = (x, z) => Math.sqrt(Math.sqrt(x ** 4 + z ** 4));
  for (const [x, z, r, n] of COPSES) for (let i = 0, k = 0; i < n && k < 90; k++) { const a = R() * TAU, q = Math.sqrt(R()) * r; i += add(x + Math.cos(a) * q, z + Math.sin(a) * q, R.range(5, 12) * (1.15 - q / r * .4), 4.6); }
  for (let i = 0, k = 0; i < 120 && k < 4000; k++) { const x = R.range(-206, 206), z = R.range(-206, 206), d = deep(x, z); if (d > 180 && d < 206 && fbm2(x * .021 + 5, z * .021, 3) > .50) i += add(x, z, R.range(5.5, 13), 4.2); }
  const inner = T.length;
  for (let i = 0, k = 0; i < 300 && k < 9000; k++) { const a = R() * TAU, r = 214 + 190 * R() ** 1.5, x = Math.sin(a) * r, z = Math.cos(a) * r; if (deep(x, z) < 208 || fbm2(x * .013 + 5, z * .013, 3) < .47) continue; const y = height(x, z); if (y > 95 || Math.hypot(height(x + 2, z) - y, height(x, z + 2) - y) > 2.6) continue; i += add(x, z, R.range(7, 14), 4.5); }
  return { T, inner };
}
function trees(gfx, pic, W) {
  const mat = cards(gfx, pic, true), M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), R = rng(8), out = [];
  for (const slim of [0, 1]) {
    const L = W.trees.filter(t => t[4] === slim), h = new Herd(gfx, gfx.scene, { levels: [0, 1, 2].map(k => ({ p: pine(k, slim) })), err: [0, .0026, .0075], mat: () => mat, n: L.length, r: .56, up: .5, cast: 'still', shade: { p: pine(2, slim).scale(.62, .97, .62) }, tint: true }); out.push(h); // a slimmer one throws the shadow, or the boughs would stand in their own
    L.forEach(([x, z, s, a], i) => { q.setFromAxisAngle(up, a); h.put(i, M.compose(new THREE.Vector3(x, height(x, z) - .02 * s, z), q, new THREE.Vector3(s * R.range(.92, 1.15), s, s * R.range(.92, 1.15))), c.setScalar(R.range(.86, 1.04))); });
  }
  return out;
}

// ---- falling snow: one draw of points in a box that goes with the eye, all of it moved on the graphics card ----
function weather(W) {
  const { gfx, fx } = W.G, n = Math.round(gfx.q.particles * 1.7), R = rng(3), g = new THREE.BufferGeometry(), u = { eye: { value: new THREE.Vector3() }, px: { value: 1 }, atmo: { value: atmo }, sun: fx.uSun, amb: fx.uAmb };
  g.setAttribute('position', new THREE.Float32BufferAttribute(Float32Array.from({ length: n * 3 }, () => R()), 3)); g.setAttribute('k', new THREE.Float32BufferAttribute(Float32Array.from({ length: n * 2 }, () => R()), 2));
  const m = new THREE.ShaderMaterial({ transparent: true, premultipliedAlpha: true, depthWrite: false, uniforms: u, vertexShader: /* glsl */`
    uniform vec3 eye, sun, amb; uniform float px; uniform vec4 atmo[4]; attribute vec2 k; varying vec4 vC;
    void main(){
      float t = atmo[3].x; vec3 box = vec3(38.,19.,38.), p = position*box + vec3(2.3,-1.25-.9*k.x,.9)*t + vec3(sin(t*(.7+k.x)+k.y*40.), 0., cos(t*(.6+k.y)+k.x*40.))*.45; p = mod(p - eye, box) - box*.5 + eye;
      vec4 q = viewMatrix*vec4(p,1.); float d = max(-q.z, .1), s = px*(.011 + .016*k.y*k.y)/d; gl_Position = projectionMatrix*q; gl_PointSize = clamp(s, 1.6, 22.);
      vC = vec4((amb*1.5 + sun*.34)*.86, min(s/1.6, 1.)*smoothstep(18.5,12.,distance(p,eye))*smoothstep(.7,2.4,d)*.85);
    }`, fragmentShader: /* glsl */`varying vec4 vC; void main(){ vec2 c = gl_PointCoord*2.-1.; float a = smoothstep(1.,.25,dot(c,c))*vC.a; gl_FragColor = vec4(vC.rgb*a, a); }` });
  const o = new THREE.Points(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.renderOrder = 49; o.name = 'snow'; gfx.scene.add(o); gfx.onView.push((eye, focus, view) => { u.eye.value.copy(eye); u.px.value = gfx.rt.height * view.cam.projectionMatrix.elements[5] / 2; });
}

// ---- what stands where ----------------------------------------------------
const SITES = { // a model, its hull from .. to along its length, half width, snow pushed up around it, places; posts: where the drivers must not go when they can drive through
  lodge:        { hull: [-7, 8.6, 6.1], sand: .2, at: [[118, 142, -2.5]] },
  cablestation: { hull: [-7.6, 7.6, 6.2], sand: 0, at: [[166, 66, -1.5]], posts: [-6, -2, 2, 6].flatMap(z => [[5.1, z, 1.5], [-5.1, z, 1.5]]) },
  radome:       { hull: [-4, 4, 4], sand: 0, at: [[-131, -155, .75]] },
  pylon:        { hull: [-2.3, 2.3, 2.3], sand: .2, at: [[60, 73.5, 1.62], [-70, 83, 1.62]] },
  gallery:      { hull: [-12, 12, 5], sand: 0, at: [[-189.6, 12, .03]], posts: [-10, -5, 0, 5, 10].flatMap(z => [[4.6, z, 1.1], [-5.6, z, 1.9]]) },
  skiplane:     { hull: [-7.6, 7.6, 1.6], sand: .25, at: [[-98, 26, 2.5]] },
  bomber:       { hull: [-9, 9, 2.4], sand: .45, at: [[34, -146, 2.1]] },
  snowcat:      { hull: [-3.6, 3.6, 2.1], sand: .2, at: [[92, 128, .5], [-28, -112, 1.9]] },
  chopper:      { hull: [-5, 5, 1.6], sand: 0, at: [[104, 32, -2.3]] },
  container:    { hull: [-3.1, 3.1, 1.3], sand: .25, at: [[116, -38, .1], [120, -37.4, .2], [60, -42, 1.5], [168, -160, .1], [122, -170, 1.4], [-146, -134, 2.3], [138, 122, .4]] },
  iceblocks:    { hull: [-1.5, 1.5, 4.2], sand: .15, at: [[-122, 44, .5], [-52, 62, 1.9], [-104, 108, .1], [-148, 72, 1.3], [-78, 52, .9]] },
}, WRECKS = [];
const isHard = (x, z) => { const [a, l] = runLocal(x, z); return (Math.abs(a) < RUN.w / 2 + 1 && Math.abs(l) < RUN.len / 2) || (x > 36 && x < 132 && z > -46 && z < 50) || (x > 118 && x < 166 && z > -174 && z < -138); };
const onIce = (x, z) => (x < 0 && onLake(x, z) < .97) || ICE.some(([X, Z, a, b, t]) => { const c = Math.cos(t), s = Math.sin(t), dx = x - X, dz = z - Z; return ((dx * c + dz * s) / a) ** 2 + ((dz * c - dx * s) / b) ** 2 < .8; });
const onRoad = (x, z, r = 0) => toRoad(x, z) < r;
const bare = (x, z) => isHard(x, z) || onRoad(x, z, 1) || PADS.some(p => Math.abs(x - p[0]) < p[2] - 2 && Math.abs(z - p[1]) < p[3] - 2) || onLake(x, z) < 1.02;
const SURFACES = ['tex:paintmetal', 'skin:signs', 'skin:mil', 'skin:liner', 'tex:concrete', 'tex:planks', 'tex:rock', 'tex:corrugated', 'tex:rustmetal', 'tex:asphalt'];
const MODELS = ['hangar', 'chopper', 'bomber', 'container', 'barrel', 'crate', 'rocks', 'floodmast', 'fueltank', 'windsock', 'barrier', 'lodge', 'cablestation', 'pylon', 'cabin', 'radome', 'gallery', 'skiplane', 'snowcat', 'iceblocks', 'fence', 'avabar', 'drift', 'hut'];
// Rows of fences (x, z, way they face, how many) and of avalanche barriers
const FENCES = [[24, -64, 1.52, 6], [-70, -66, 1.5, 7], [100, -118, 1.5, 6], [-34, -122, 1.55, 5], [34, 104, .7, 5], [-10, 28, .9, 5], [150, 150, -.6, 5], [-140, 144, .4, 5], [188, 20, 0, 5], [70, 150, 1.7, 4], [-160, -30, .2, 5]];
const BARS = [[-164, -128, -2.2, 4], [-92, -182, 3.1, 4], [48, -186, 3.1, 4], [190, -58, 1.5, 4], [184, 118, 1.1, 3], [16, 192, .1, 4], [-120, 190, -.2, 4], [-196, 70, -1.5, 3]];
const ROPE = 2.9, LINE = [[158.6, 66.55, 11.6], [60, 73.5, 20.4], [-70, 83, 20.4], [-262, 97, 62]]; // the cable car: x, z, height above the ground of its ropes
function cableway(W) {
  const P = LINE.map(([x, z, h], i) => new THREE.Vector3(x, i > 2 ? height(x, z) + 6 : (SITES.pylon.at[i - 1] || [0, 0])[0] === x ? height(x, z) + h : height(x, z) + h, z)), out = [], way = new THREE.Vector3(), v = new THREE.Vector3(), N = [], T = [0]; // along it: points of one rope, and how far each is
  for (let i = 0; i < P.length - 1; i++) for (let k = i ? 1 : 0; k <= 24; k++) { const t = k / 24; v.lerpVectors(P[i], P[i + 1], t); v.y -= Math.sin(t * Math.PI) * P[i].distanceTo(P[i + 1]) * .028; N.push(v.clone()); }
  for (let i = 1; i < N.length; i++) T.push(T[i - 1] + N[i].distanceTo(N[i - 1]));
  way.subVectors(P[1], P[0]).setY(0).normalize(); const side = [way.z * ROPE, -way.x * ROPE], kit = new Kit(); for (const s of [-1, 1]) kit.tube(N.map(p => [p.x + side[0] * s, p.y, p.z + side[1] * s]), .035, { c: 0x15171a, seg: 4, per: 1 });
  const g = kit.geo('vp'), rope = new Item(new THREE.Matrix4(), (g.computeBoundingBox(), g.boundingBox), [0], -1); W.placer.items.push(rope); W.placer.lot('vp', [g], rope, new THREE.Matrix4());
  const L = T.at(-1), n = 6, cars = Array.from({ length: n }, () => W.placer.moving('cabin')), at = d => { let i = 1; while (i < T.length - 1 && T[i] < d) i++; return [i, (d - T[i - 1]) / (T[i] - T[i - 1])]; };
  W.anim.push(t => cars.forEach((c, j) => { let d = (t * 4.2 + (j + .35) / n * 2 * L) % (2 * L); const s = d < L ? 1 : -1; if (d > L) d = 2 * L - d; const [i, k] = at(d), a = N[i - 1], b = N[i]; v.lerpVectors(a, b, k); c.position.set(v.x + side[0] * s, v.y, v.z + side[1] * s); c.rotation.set(Math.sin(t * .9 + j * 2) * .035, Math.atan2(way.x, way.z), Math.sin(t * .7 + j) * .05, 'YXZ'); }));
}
function* statics({ W, R, obs, along, put, landmarks, rock, mov, post }) {
  yield; put('hangar', 128, -14, Math.PI / 2); for (const s of [-1, 1]) along(128, -14 + s * 15, Math.PI / 2, 32, 1.6, 7);
  yield* landmarks(); cableway(W); yield;
  // snow that the wind has left against things
  for (const [x, z, a, k] of [[141.6, -20, Math.PI / 2, 1.3], [141.8, -8, Math.PI / 2, 1.2], [122, -30.6, Math.PI, 1.2], [132, -30.8, Math.PI, 1.4], [122, 2.6, 0, 1.2], [113, -38, -1.5, .8], [168.6, -157, 1.6, .9], [-126, -156, 1.6, 1.1], [175.6, 72, 1.6, 1.1]]) put('drift', x, z, a, -.05, 0, 0, { s: k });
  for (const [x, z, a, n] of FENCES) for (let i = 0; i < n; i += 2) { const o = (i - n / 2 + 1) * 4.15, X = x + Math.cos(a) * o, Z = z - Math.sin(a) * o; put('drift', X, Z, a, -.55, 0, 0, { s: 1.25 }); }
  for (const [x, z, a, n] of BARS) for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * 4.6, X = x + Math.cos(a) * o, Z = z - Math.sin(a) * o; put('drift', X + Math.sin(a) * .5, Z + Math.cos(a) * .5, a, -.1, 0, 0, { s: .95 }); }
  yield;
  for (const [x, z, a] of [[-20, -86, 1.7], [-18, -98, 1.4], [44, -92, 1.6], [-96, -88, 1.45], [-94, -99, 1.7], [110, -96, 1.5], [40, -20, .3], [118, 20, 1.2]]) { put('barrier', x, z, a); obs(x, z, 1.6); }
  W.lamps = [[40, -40, .8], [36, 46, 2.4], [128, 40, -2.4], [118, -146, 1.9], [129, 122, -.9]]; for (const [x, z, a] of W.lamps) { put('floodmast', x, z, a); obs(x, z, .8); post(x, z, 3, .22); }
  { const [x, z] = runWorld(-22, 60), m = mov('windsock', x, height(x, z), z, 0); post(x, z, 3, .16); obs(x, z, .8); W.anim.push(t => { m.rotation.y = .9 + Math.sin(t * .7) * .25 + Math.sin(t * 2.3) * .08; }); }
  // boulders: some to hide behind, more at the foot of the slopes
  for (const [x, z, r] of [[-26, -44, 2.6], [-32, -40, 1.7], [18, 58, 2.4], [-130, -112, 2.8], [58, 132, 2.5], [170, 130, 2.6], [-158, 150, 2.8], [-6, 118, 2.2], [160, -78, 2.4], [-186, -112, 3], [30, -172, 2.6], [96, 78, 1.8]]) { rock(x, z, r, R() * 6, .1); obs(x, z, r * 1.1); }
  for (let i = 0, k = 0; i < 26 && k < 900; k++) { const a = R() * TAU, q = R.range(196, 214), c = Math.cos(a), t = Math.sin(a), f = q / Math.pow(c ** 4 + t ** 4, .25), x = c * f, z = t * f; if (onRoad(x, z, 5) || onLake(x, z) < 1.1 || BARS.some(b => within(b[0] - x, b[1] - z, 14)) || within(x + 190, z - 12, 22)) continue; const r = R.range(1.8, 5.2); rock(x, z, r, R() * 6, 0); obs(x, z, r * 1.05); i++; if (i % 6 < 1) yield; }
  // the forest
  const S = SITES.pylon.at.concat(...Object.values(SITES).map(s => s.at)), F = forest((x, z) => !(bare(x, z) || onRoad(x, z, 3) || onLake(x, z) < 1.12 || Math.abs(runLocal(x, z)[0]) < 24 && Math.abs(runLocal(x, z)[1]) < 190 || PADS.some(p => Math.abs(x - p[0]) < p[2] + 5 && Math.abs(z - p[1]) < p[3] + 5) || within(x - HILL.x, z - HILL.z, 26) || S.some(p => within(p[0] - x, p[1] - z, 11)) || W.obstacles.some(o => within(o.x - x, o.z - z, o.r + 2)) || [...FENCES, ...BARS].some(b => within(b[0] - x, b[1] - z, b[3] * 2.2 + 3))));
  W.trees = F.T; F.T.forEach(([x, z, h], i) => { if (i < F.inner) { post(x, z, 2, .022 * h + .06); obs(x, z, .9); } }); yield;
  W.spawnPoints = [[runWorld(0, 120), Math.PI + RUN.a], [runWorld(0, -120), RUN.a], [[86, -18], -1.57], [[-52, 84], -1.4], [[34, 158], -1.6], [[142, -156], -2.4], [[-104, -40], 1.9], [[-60, 164], 1.6], [[146, 56], -2.6], [[-184, 52], 3.1]].map(([p, a]) => ({ x: p[0], z: p[1], a }));
}
function* things({ W, R, pos, ent, mesh, fixed, shape, drum, obs, wires, inst, cluster }) {
  // fall: how far it reaches when it goes over, smash: how fast a car must be to run it down, burst: what flies up
  for (const [x, z, a, n] of FENCES) { yield; for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * 4.15, X = x + Math.cos(a) * o, Z = z - Math.sin(a) * o; const e = ent({ kind: 'fence', hp: 5, pos: pos(X, Z), r: 1.6, smash: 4, fall: 1.5, burst: 0x9a8a74, mesh: mesh('fence', X, Z, a) }); fixed(e, [2.02, .75, .1], .75, a); } }
  for (const [x, z, a, n] of BARS) { yield; for (let i = 0; i < n; i++) { const o = (i - (n - 1) / 2) * 4.6, X = x + Math.cos(a) * o, Z = z - Math.sin(a) * o; const e = ent({ kind: 'avabar', hp: 34, pos: pos(X, Z), r: 2, smash: 13, fall: 3.2, burst: 0x8b6a4a, mesh: mesh('avabar', X, Z, a) }); fixed(e, [2.2, 1.6, .35], 1.6, a); obs(X, Z, 1.9); } }
  for (const [x, z, a] of [[-128, 74, .6], [-112, 84, 2.2], [-60, 104, -1], [-74, 34, 1.4], [-140, 34, 3.6]]) { const e = ent({ kind: 'hut', hp: 12, pos: pos(x, z), r: 1.7, smash: 7, burst: 0x3f708a, mesh: mesh('hut', x, z, a) }); fixed(e, [1.25, 1.25, 1.1], 1.25, a); obs(x, z, 1.8); }
  yield; [[152, -166, 0xffffff], [152, -150, 0xe8ecef]].forEach(([x, z, c], i) => { const e = ent({ kind: 'tank', hp: 95, pos: pos(x, z), explosive: true, r: 4, size: 3, mesh: mesh('fueltank', x, z, i * 2, 0, { tint: c }) }); drum(e, 3.6, 3.5); obs(x, z, 4.6); });
  const bl = [], cl = [];
  for (const [x, z, n] of [[60, 44, 4], [110, -28, 3], [136, -142, 4], [128, -164, 4], [158, -140, 3], [100, 138, 3], [-104, -146, 3], [150, 78, 3], [-86, 36, 2], [22, -140, 3], [-170, 30, 2], [-40, -72, 2]]) cluster(bl, x, z, n, 1.9, .7);
  for (const [x, z, n] of [[50, -32, 4], [112, 6, 3], [132, 132, 4], [94, 44, 3], [-122, -132, 3], [46, -156, 3], [-106, 34, 3], [172, -148, 3]]) cluster(cl, x, z, n, 2.6, 1.75);
  inst('barrel', bl, 'barrel', 7, [.3, .475, .3], { explosive: true, size: 1.25, mass: 60 }); yield; inst('crate', cl, 'crate', 9, [.58, .58, .58], { mass: 70 });
}

const TIMES = {
  dusk: {
    az: 236, el: 12, sun: [1.0, 0.72, 0.63], sunI: 6.4, zenith: [0.05, 0.10, 0.21], mid: [0.13, 0.20, 0.33], horizon: [1.25, 0.66, 0.30], ring: [0.72, 0.62, 0.78, 0.50],
    cloud: 0.92, cloudAmb: [0.10, 0.13, 0.20], look: [0.05, 0.04, 1.0, 0.16], fog: [0.23, 0.26, 0.36], fogSun: [1.0, 0.60, 0.34], fogD: 0.00062, env: 1.05, exposure: 0.92, stars: 0, lamps: 0.6,
  },
  noon: {
    az: 215, el: 33, sun: [0.97, 0.965, 0.98], sunI: 5.8, zenith: [0.06, 0.19, 0.58], mid: [0.24, 0.46, 0.88], horizon: [0.80, 0.92, 1.05], ring: [0.62, 0.66, 0.80, 0.30],
    cloud: 0.80, cloudAmb: [0.50, 0.60, 0.78], look: [0.30, 0.32, 1.0, 0.8], fog: [0.56, 0.68, 0.86], fogSun: [1.05, 1.08, 1.1], fogD: 0.00055, env: 0.82, exposure: 0.68, stars: 0, lamps: 0,
  },
  night: {
    az: 225, el: 30, sun: [0.52, 0.68, 1.0], sunI: 1.15, zenith: [0.006, 0.013, 0.036], mid: [0.016, 0.034, 0.075], horizon: [0.045, 0.075, 0.115], ring: [0.6, 0.7, 0.8, 0.34],
    cloud: 0.55, cloudAmb: [0.012, 0.018, 0.036], look: [0.34, 0.20, 1.0, 0.6], fog: [0.026, 0.040, 0.072], fogSun: [0.08, 0.12, 0.20], fogD: 0.00085, env: 1.2, exposure: 1.15, stars: 1, lamps: 1, aurora: .9,
  },
};

export default { id: 'whiteout', times: TIMES, models: MODELS, grounds: GROUNDS, land, crag, wrecks: WRECKS, sites: SITES, isHard, onRoad, bare, kinds: KINDS, pars: PARS, sort: SORT, paint, wear, statics, things,
  trees, weather, plants: { pic: 'pines', kinds: [[0, 1.25, .30, .5, 1.0, 4, 1], [1, 1.9, .13, .7, 1.5, 5, .2]], clear: () => false }, soil: { dust: [.78, .83, .90], blast: [.80, .85, .92], dirt: [.62, .68, .76], rim: 'vec3(.70,.76,.84)', skid: 'vec3(.11,.135,.17)', twist: 'vec3(.42,.47,.55),vec3(.80,.85,.92)', grime: 'vec3(.66,.72,.80)', bits: 0xc8d2dc }, snow: 1, surfaces: SURFACES,
  grip: (x, z) => onIce(x, z) ? .4 : 1, albedo: [.62, .66, .72], pools: [] };
