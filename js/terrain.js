// Height field, painted ground (runway, roads, tracks), splat shader and scrub.
import * as THREE from 'three';
import { fbm2, noise2, smooth, lerp, clamp, rng, TAU } from './util.js';
import { FSPass, light, atmo, paced } from './gfx.js';
import { groundMaterial, lightMaterial } from './light.js';
import { Batch, Herd, Item, boxOf, viewNow } from './lod.js';

export const SIZE = 480, HALF = 240, N = 240;
export const RUN = { x: -20, z: 0, a: 0.17, len: 372, w: 30 };
const rs = Math.sin(RUN.a), rc = Math.cos(RUN.a);
export const runLocal = (x, z) => { const dx = x - RUN.x, dz = z - RUN.z; return [dx * rc - dz * rs, dx * rs + dz * rc]; }; // [across, along]
export const runWorld = (a, l) => [RUN.x + a * rc + l * rs, RUN.z - a * rs + l * rc];

// flat pads: x, z, half-x, half-z, feather
const PADS = [[110, -20, 63, 74, 16], [122, 140, 42, 30, 14], [135, -152, 48, 34, 14], [78, 62, 16, 14, 10]];
const MOUNDS = [ // x, z, radius, height
  [-120, -150, 17, 4.2], [-62, 120, 13, 3.2], [40, 118, 12, 3.0], [45, -120, 14, 3.6], [-165, 40, 15, 3.4], [185, 60, 13, 3.2], [60, 185, 13, 3], [-95, 30, 10, 2.4],
];
const PIT = { x: -130, z: 142, r: 30, d: 5.2, rim: 3.4 };

// Landmarks: outline (from .. to along its length, half width), sand pushed up around it, places as x, z, heading; posts: the few spots of a wide open one where a car cannot pass
export const SITES = {
  crane:       { hull: [-4.7, 4.6, 2.2], sand: 0, at: [[-88, -126, 1.2]] },
  silver_tail: { hull: [-7.4, 6.6, 4.4], sand: .35, at: [[-112, -106, .9], [-114, -140, 2.2], [-86, 134, -2.1], [-166, 60, -.5]] },
  wing_gear:   { hull: [-3.9, 4.2, 6.6], sand: .2, at: [[-90, -152, .5], [-62, 128, 2.5]] },
  substation:  { hull: [-4.7, 5.2, 6.6], sand: 0, at: [[36, -80, -Math.PI / 2]] },
  mast:        { hull: [-10, 5.6, 9], sand: 0, at: [[28, -16, -.5]], posts: [[0, 0, 1.6], [-3.15, -1.9, 2.3], [0, -9, 1.5], [7.8, 4.5, 1.5], [-7.8, 4.5, 1.5]] },
  caravan:     { hull: [-3.4, 3.2, 1.3], sand: 0, at: [[113, 88, .35], [168, 62, 2.3], [-104, 170, 1.1], [18, -164, -.7]] },
  mobilehome:  { hull: [-6.6, 7.2, 2.3], sand: 0, at: [[126, 70, -1.62], [146, 68, -1.5], [134, 99, 1.5], [155, 101, 1.66]] },
};
const WRECKS = [ // x, z, heading, hull from .. to along its length, half width, height of the sand pushed up around it: the ground is level under each
  [-96, -78, .55, -17, 17, 2.4, .7], [-176, -138, .5, -20, 19, 2.6, .8], [-196, 78, .12, -20, 19, 2.6, .8], [-122, 76, 1.42, -20, 19, 9, 0],
  [-66, 8, -.7, -7, 7, 3, 0], [-56, 62, 2.5, -7, 7, 3, .3], [28, 84, 1.1, -7, 7, 3, 0], [-70, -150, .2, -7, 7, 3, .3],
  ...Object.values(SITES).flatMap(({ hull, sand, at }) => at.map(p => [...p, ...hull, sand]))].map(w => [...w, Math.sin(w[2]), Math.cos(w[2]), null]);
const WX = Float64Array.from(WRECKS, w => w[0]), WZ = Float64Array.from(WRECKS, w => w[1]), within = (a, b, r) => a * a + b * b < r * r; // asked for half a million times at the start: the slow functions only run where they matter
// seen: for the eye only, the last bit may differ
export function height(x, z, seen) {
  let h = land(x, z, seen);
  for (let i = 0; i < WX.length; i++) {
    const dx = x - WX[i], dz = z - WZ[i]; if (dx * dx + dz * dz > 1100) continue;
    const w = WRECKS[i], u = dx * w[8] - dz * w[7], v = dx * w[7] + dz * w[8], q = v - clamp(v, w[3], w[4]); if (!within(u, q, w[5] + 12.01)) continue; const d = Math.hypot(u, q) - w[5]; if (d > 12) continue;
    w[9] ??= land(w[0], w[1]); const k = 1 - smooth(1, 12, d); h += (w[9] - h) * k;
    if (w[6]) h += w[6] * Math.exp(-(((d - 1.6) / 1.9) ** 2)) * (.45 + .9 * noise2(x * .22 + 4, z * .22)) * (1 + .7 * smooth(w[4] - 6, w[4], v)) * smooth(w[3], w[3] + 8, v);
  }
  return h;
}
function land(x, z, seen) {
  const e = Math.sqrt(Math.sqrt(x * x * x * x + z * z * z * z)), d = seen || e < 59 || (e > 151 && e < 189) ? e : Math.pow(x ** 4 + z ** 4, 0.25), [across, along] = runLocal(x, z); // distance on a rounded square; in the middle and between the two rings only its size matters
  let flat = 1 - smooth(20, 34, Math.abs(across)); if (Math.abs(along) > 205) flat *= 0.7;
  let pad = 0; for (const p of PADS) { const e = Math.max(Math.abs(x - p[0]) - p[2], Math.abs(z - p[1]) - p[3]); pad = Math.max(pad, 1 - smooth(0, p[4], e)); } flat = Math.max(flat, pad);
  let h = (fbm2(x * 0.021 + 5, z * 0.021 + 9, 4) - 0.42) * 4.2 * (1 - flat) * (1 - 0.35 * smooth(150, 60, d));
  for (const m of MOUNDS) { const a = x - m[0], b = z - m[1]; if (!within(a, b, m[2] + .01)) continue; const q = Math.hypot(a, b) / m[2]; if (q < 1) { const c = Math.cos(q * Math.PI) * 0.5 + 0.5; h += m[3] * c * c * (0.92 + 0.16 * noise2(x * 0.3, z * 0.3)); } }
  if (within(x - PIT.x, z - PIT.z, 1.71 * PIT.r)) { const q = Math.hypot(x - PIT.x, z - PIT.z) / PIT.r; if (q < 1.7) h += PIT.rim * Math.exp(-(((q - 1) / 0.2) ** 2)) - PIT.d * (1 - smooth(0.35, 0.95, q)); }
  const rim = smooth(190, 248, d);
  if (rim > 0) h += rim * (1 - pad) * (15 + 22 * fbm2(x * 0.012 + 40, z * 0.012 + 3, 4)) + Math.max(0, d - 236) * 0.15;
  if (d > 262) { // mesas and ridges beyond the bowl
    const o = smooth(262, 520, d), n = fbm2(x * 0.0032 + 11, z * 0.0032 + 7, 5), ridge = 1 - Math.abs(fbm2(x * 0.0055 + 3, z * 0.0055, 4) * 2 - 1);
    let m = smooth(0.50, 0.565, n) * 88 + smooth(0.60, 0.635, n) * 46; m *= 0.86 + 0.28 * noise2(x * 0.03, z * 0.03);
    h += o * (m + ridge * ridge * 30 - 16) * smooth(280, 640, d);
  }
  return h;
}
// The ground as it is drawn and as the wheels feel it: flat between corners two metres apart. Once the arena stands this answers in no time, while height() has to work its hills out anew.
let corners = null; export const keepHeights = h => { corners = h; };
export function ground(x, z) {
  const u = (x + HALF) * N / SIZE, v = (z + HALF) * N / SIZE, i = Math.floor(u), j = Math.floor(v); if (!corners || !(i >= 0 && j >= 0 && i < N && j < N)) return height(x, z);
  const h = corners, o = j * (N + 1) + i, a = u - i, b = v - j, p = h[o + 1], q = h[o + N + 1]; return a + b < 1 ? h[o] + (p - h[o]) * a + (q - h[o]) * b : h[o + N + 2] * (a + b - 1) + q * (1 - a) + p * (1 - b);
}
export function normalAt(x, z, out, seen) { const e = 0.8; return out.set(height(x - e, z, seen) - height(x + e, z, seen), 2 * e, height(x, z - e, seen) - height(x, z + e, seen)).normalize(); }

// ---- painted masks -------------------------------------------------------
const PW = 460; // world metres covered by the paint maps
const ROAD = new THREE.CatmullRomCurve3([[228, 172], [190, 168], [150, 166], [110, 168], [70, 160], [36, 168], [10, 176]].map(p => new THREE.Vector3(p[0], 0, p[1]))).getPoints(60).map(p => [p.x, p.z]);
export const onRoad = (x, z, r = 0) => x < 200 && ROAD.some(p => Math.hypot(p[0] - x, p[1] - z) < 5.2 + r);
// Both are drawn in strips of this many rows, from row y on
const STRIP = 256;
function paintMain(g, S, y) { // R asphalt  G concrete  B white paint
  const k = S / PW, R = rng(7); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighter';
  g.setTransform(k, 0, 0, k, S / 2, S / 2 - y);
  const road = (pts, w, c = '#f00') => { g.strokeStyle = c; g.lineWidth = w; g.lineJoin = 'round'; g.lineCap = 'butt'; g.beginPath(); pts.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); };
  g.globalCompositeOperation = 'lighten';
  const curve = ROAD.filter(p => p[0] < 200), sand = g.createLinearGradient(196, 0, 166, 0); sand.addColorStop(0, '#000'); sand.addColorStop(1, '#f00'); // the desert has swallowed the end of the road
  road([runWorld(8, -18), [53, -18]], 13); road([runWorld(8, 66), [67, 62]], 11); road(curve, 9.5, sand); road([[100, 47], [104, 90], [112, 119]], 8); road([[108, -87], [118, -127]], 8);
  for (let i = 9; i >= 0; i--) { const e = i * .32; g.fillStyle = `rgb(0,${255 - i * 26},0)`; for (const [x, z, w, d] of [[52, -88, 118, 136], [84, 118, 78, 44], [98, -180, 72, 54], [66, 52, 26, 20]]) g.fillRect(x - e, z - e, w + e * 2, d + e * 2); } // soft rims: the shader breaks them up
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); // canvas y = world z
  g.fillStyle = '#f00'; g.fillRect(-RUN.w / 2 - 2.5, -RUN.len / 2, RUN.w + 5, RUN.len);
  g.globalCompositeOperation = 'lighter'; g.fillStyle = '#00f';
  for (const s of [-1, 1]) g.fillRect(s * (RUN.w / 2 - 0.9) - 0.45, -RUN.len / 2 + 4, 0.9, RUN.len - 8);
  for (let z = -RUN.len / 2 + 62; z < RUN.len / 2 - 60; z += 15) g.fillRect(-0.45, z, 0.9, 9);
  for (const e of [-1, 1]) {
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) g.fillRect(s * (2.6 + i * 1.85) - 0.55, e * (RUN.len / 2 - 14) - 9, 1.1, 18);
    for (const s of [-1, 1]) for (let i = 0; i < 3; i++) { g.fillRect(s * 7.5 - 1.6 + i * 1.2, e * (RUN.len / 2 - 78) - 8, 0.8, 16); g.fillRect(s * 7 - 1.8, e * (RUN.len / 2 - 112) - 11, 3.4, 22); break; }
    g.save(); g.translate(0, e * (RUN.len / 2 - 40)); if (e > 0) g.rotate(0); else g.rotate(Math.PI); g.scale(1, 1.7); g.font = '700 11px "Saira Condensed", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(e > 0 ? '08' : '26', 0, 0); g.restore();
  }
  g.restore();
  // apron lead-in lines and parking bays
  g.strokeStyle = '#00f'; g.lineWidth = 0.35; g.beginPath(); g.moveTo(...runWorld(12, -18)); g.lineTo(140, -18); g.moveTo(100, -80); g.lineTo(100, 42); g.stroke();
  for (let i = 0; i < 5; i++) { g.beginPath(); g.arc(128, -70 + i * 26, 7, Math.PI * .5, Math.PI * 1.5); g.stroke(); }
  g.lineWidth = 0.18; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(88 + i * 3.4, 121); g.lineTo(88 + i * 3.4, 127); g.stroke(); }
  g.setLineDash([3, 4]); g.lineWidth = 0.22; g.beginPath(); curve.filter(p => p[0] < 172).forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); g.setLineDash([]);
  g.lineWidth = 0.5; g.beginPath(); g.arc(75, 20, 9, 0, TAU); g.stroke(); g.font = '700 9px "Saira Condensed"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#00f'; g.fillText('H', 75, 20.6);
}
function paintWear(g, S, y) { // R scrub  G dark wear (tracks, oil, burns)  B bare dirt
  const k = S / PW, R = rng(21), top = (y - S / 2) / k, end = top + STRIP / k; g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.setTransform(k, 0, 0, k, S / 2, S / 2 - y); g.globalCompositeOperation = 'lighter';
  const blob = (x, z, r, c, a) => { if (z + r < top || z - r > end) return; const q = g.createRadialGradient(x, z, 0, x, z, r); q.addColorStop(0, `rgba(${c},${a})`); q.addColorStop(1, `rgba(${c},0)`); g.fillStyle = q; g.fillRect(x - r, z - r, r * 2, r * 2); };
  for (let i = 0; i < 170; i++) { const x = R.range(-225, 225), z = R.range(-225, 225); blob(x, z, R.range(8, 26), '255,0,0', R.range(.12, .4)); }
  for (let i = 0; i < 110; i++) blob(R.range(-215, 215), R.range(-215, 215), R.range(10, 34), '0,0,255', R.range(.15, .45));
  for (const m of MOUNDS) blob(m[0], m[1], m[2] * 1.3, '0,0,255', .95); blob(PIT.x, PIT.z, PIT.r * 1.5, '0,0,255', 1);
  // winding tyre tracks
  for (let i = 0; i < 46; i++) {
    let x = R.range(-190, 190), z = R.range(-190, 190), a = R() * TAU, da = 0; const L = [[], []];
    for (let s = 0; s < 70; s++) { da = clamp(da + R.range(-.03, .03), -.09, .09); a += da; x += Math.cos(a) * 1.8; z += Math.sin(a) * 1.8; for (const e of [0, 1]) L[e].push([x - Math.sin(a) * (e ? .85 : -.85), z + Math.cos(a) * (e ? .85 : -.85)]); }
    g.strokeStyle = `rgba(0,255,0,${R.range(.12, .34)})`; g.lineWidth = R.range(.28, .46); for (const l of L) { g.beginPath(); l.forEach((p, j) => j ? g.lineTo(...p) : g.moveTo(...p)); g.stroke(); }
  }
  // rubber on the runway touchdown zones
  g.save(); g.translate(RUN.x, RUN.z); g.rotate(-RUN.a); for (let i = 0; i < 90; i++) { const e = R() < .5 ? -1 : 1, x = (R() < .5 ? -1 : 1) * R.range(1.4, 4.6), z = e * R.range(70, 150), l = R.range(14, 46); const q = g.createLinearGradient(0, z, 0, z + l); q.addColorStop(0, 'rgba(0,255,0,0)'); q.addColorStop(.3, 'rgba(0,255,0,.26)'); q.addColorStop(1, 'rgba(0,255,0,0)'); g.fillStyle = q; g.fillRect(x, z, R.range(.3, .8), l); }
  g.restore();
  for (let i = 0; i < 60; i++) blob(R.range(55, 148), R.range(-86, 46), R.range(.8, 3.6), '0,255,0', R.range(.3, .75));
  for (let i = 0; i < 24; i++) blob(R.range(88, 158), R.range(122, 160), R.range(.6, 2.6), '0,255,0', R.range(.4, .8));
  for (let i = 0; i < 26; i++) blob(R.range(100, 168), R.range(-178, -128), R.range(1, 5), '0,255,0', R.range(.4, .9));
  for (let i = 0; i < 12; i++) blob(R.range(-190, -60), R.range(-170, 110), R.range(4, 10), '0,255,0', R.range(.3, .7));
}

// Every ground layer is read only where it shows. Each `if` closes where its layer has faded to nothing, so the seams cannot be seen.
// EYE: how far away the viewer is, LINE(colour, how much): the white lines, HAND: what else the caller wants to have
const PARS = /* glsl */`
        varying vec3 vW; varying vec3 vWN; uniform sampler2D tRk,tRn,tPaint,tWear,tNz; uniform highp sampler2DArray gH;
        #define SAND 0.
        #define DIRT 1.
        #define ASPHALT 2.
        #define CONCRETE 3.
        // KINDS: colour = first + second * brightness, and the roughness
        #define OF_SAND SAND, vec3(.0023,-.0038,.0157), vec3(1.2495,.9427,.5954), .927
        #define OF_DIRT DIRT, vec3(.0125,-.0039,-.0139), vec3(1.2447,.9331,.6674), .92
        #define OF_ASPHALT ASPHALT, vec3(-.0095,.002,.0165), vec3(1.1053,.9745,.837), .835
        #define OF_CONCRETE CONCRETE, vec3(.0253,-.0074,-.0315), vec3(1.0006,1.0067,.9582), .86
        vec3 gN; float gR, gAO; float luma3(vec3 c){ return dot(c, vec3(.3,.6,.1)); }
        struct L { vec3 a; vec4 n; };
        L smp(float i, vec3 c0, vec3 c1, float r, vec2 p, float s1, float s2, float k){ vec4 n1 = texture(gH,vec3(p/s1,i)), n2 = texture(gH,vec3(p.yx/s2+.37,i)); return L(max(c0 + c1*mix(n1.a*n1.a, n2.a*n2.a, k), 0.), vec4((n1.xy*2.-1.)*(1.-k*.4) + (n2.yx*2.-1.)*k, mix(n1.b,n2.b,k), r)); }
        L one(float i, vec3 c0, vec3 c1, float r, vec2 p){ vec4 n = texture(gH,vec3(p,i)); return L(max(c0 + c1*n.a*n.a, 0.), vec4(n.xy*2.-1., n.b, r)); }
        void mixL(inout L a, L b, float w){ a.a=mix(a.a,b.a,w); a.n=mix(a.n,b.n,w); }`;
const KINDS = /* glsl */`
        { vec2 p = vW.xz, q = p/${PW}.0 + .5; float D = EYE, far = smoothstep(25.,160.,D), slope = 1.-vWN.y, cl = smoothstep(.17,.42,slope);
          vec4 nz = texture2D(tNz, p/61.), nf = texture2D(tNz, p/9.);
          float ins = step(max(abs(p.x),abs(p.y)), ${PW / 2 - 1}.0);
          vec4 pt = texture2D(tPaint, vec2(q.x,1.-q.y))*ins, wr = texture2D(tWear, vec2(q.x,1.-q.y)); gAO = mix(1., wr.a, ins); wr *= ins;
          float ed = (nf.g-.5)*.55 + (nz.b-.5)*.25, cb = pt.g + ed*.7*(1.-smoothstep(.85,1.,pt.g)*.55), wc = 0.;
          float wa = smoothstep(.42,.58, pt.r + ed*.75 - .06) * (1.-smoothstep(.60,.80, nz.r*.7+nf.g*.42)*.36);
          L g; g.a = vec3(0.); g.n = vec4(0.,0.,.5,.94); vec3 rN = vec3(0.);
          if(wa < .996 && cb < .73 && cl < .995){
            float wd = clamp(wr.b*1.1 + (nz.r-.5)*.9 + smoothstep(.10,.35,slope)*.7, 0., 1.); bool mostly = wd > .93;
            if(!mostly) g = smp(OF_SAND,p,5.5,23.,mix(.35,.6,far));
            if(wd + (.9-g.n.b)*.5 > .32){ L d = smp(OF_DIRT,p,6.5,31.,mix(.3,.6,far)); mixL(g, d, mostly ? 1. : smoothstep(.32,.68, wd + (d.n.b-g.n.b)*.5)); }
            g.a *= vec3(.47,.475,.47); // brown earth under thin, half-dry grass
            float scrub = clamp(wr.r*1.2 + .52 + (nz.g-.5)*.9, 0., 1.)*(1.-smoothstep(.1,.3,slope)), tuft = mix(texture2D(tNz, p/1.9).g, .5, far); scrub = smoothstep(.40,.86, scrub + (nf.g-.5)*.8 + (tuft-.5)*.7 + (g.n.b-.5)*.3);
            g.a = mix(g.a, (g.a*.8+luma3(g.a)*.5)*mix(vec3(.42,.50,.25), vec3(.70,.64,.35), smoothstep(.3,.7,nf.r))+vec3(.006,.007,.001), scrub*.78); g.n.a = mix(g.n.a, .98, scrub); g.n.xy *= 1. - scrub*.55;
            g.a = mix(g.a, g.a*vec3(1.06,.90,.74)*1.02, nz.r*.55);
          }
          if(cl > .01){ // strata on cliffs, seen from the side
            float st = texture2D(tNz, vec2(vW.y*.035 + nz.r*.12, .3)).r, st2 = texture2D(tNz, vec2(p.x*.006+p.y*.006, vW.y*.05)).a; vec3 rock = mix(vec3(.30,.155,.085), vec3(.50,.315,.19), st)*(.62+.6*st2)*(.8+.4*nf.r);
            vec2 bw = vWN.xz*vWN.xz; bw *= bw; bw = max(bw/(bw.x+bw.y+1e-6) - .06, 0.); bw = bw.x+bw.y > 0. ? bw/(bw.x+bw.y) : vec2(1.,0.); float near = 1.-smoothstep(320.,440.,D);
            vec4 r1 = vec4(0.), r2 = r1, n1 = vec4(.5), n2 = r1; vec3 k1 = textureLod(tRk, vec2(.5), 20.).rgb, k2 = vec3(0.); if(near > 0.){ k1 *= 1.-near; n1 *= 1.-near; }
            #define SIDE(W, X) if(W > 0.){ vec2 u = vec2(X,vW.y); r1 += texture(gH,vec3(u/9.,DIRT))*W; r2 += texture(gH,vec3(u.yx/vec2(16.,46.),CONCRETE))*W; k2 += texture2D(tRk,u/41.+.3).rgb*W; n2 += texture2D(tRn,u/41.+.3)*W; if(near > 0.){ k1 += texture2D(tRk,u/7.).rgb*W*near; n1 += texture2D(tRn,u/7.)*W*near; } }
            SIDE(bw.x, p.y) SIDE(bw.y, p.x)
            float gul = texture2D(tNz,vec2((p.x*bw.y+p.y*bw.x)/38., vW.y/260.)).g, ban = texture2D(tNz,vec2(.7,vW.y*.021+nz.g*.05)).b;
            rock *= (.50+.85*r1.b)*mix(.72,1.18,smoothstep(.3,.62,gul))*mix(.66,1.12,smoothstep(.36,.52,ban)); rock = mix(rock, vec3(luma3(rock))*vec3(1.05,.97,.92), .22)*vec3(.44,.40,.44);
            rock *= mix(1., luma3(k1)*2.9, mix(.85,.35,far))*mix(.55,1.45,smoothstep(.12,.5,luma3(k2)));
            vec2 a1 = (r1.xy*2.-1.)*.5 + (n1.xy*2.-1.)*1.3*(1.-far*.7) + (n2.xy*2.-1.)*1.5 + (r2.yx*2.-1.)*.5; rN = vec3(a1.x*bw.y, a1.y, a1.x*bw.x)*cl;
            g.a = mix(g.a, rock, cl); g.n.xy *= 1.-cl;
          }
          if(cb > .42 && wa < .996){ L c = one(OF_CONCRETE,p/12.); wc = smoothstep(.42,.60, cb - g.n.b*.12); mixL(g,c,wc); }
          if(wa > .002){ L t = smp(OF_ASPHALT,p,8.,29.,mix(.25,.5,far)); t.a *= vec3(.47,.48,.53); mixL(g, t, wa); }
          float hard = max(wa,wc);
          if(pt.b > .35 && hard > 0.){ float pn = smoothstep(.35,.6,pt.b) * smoothstep(.34,.56, nf.g*.6+texture2D(tNz,p/2.3).g*.5+.02) * smoothstep(.25,.5,g.n.b+.12) * hard; LINE(vec3(.56,.53,.46)*(.75+.35*nf.r), pn*.88) g.n.a = mix(g.n.a,.62,pn); }
          float wear = wr.g; g.a *= mix(vec3(1.), mix(vec3(.55,.50,.46), vec3(.20,.19,.19), hard), clamp(wear*1.15,0.,1.)); g.n.a = mix(g.n.a, mix(.95,.42,hard), wear*.55*smoothstep(.4,.7,nf.r+.1));
          gAO = mix(gAO,1.,.12); g.a *= mix(.86,1.12,nz.r) * mix(1.,gAO,.35);
          float ns = mix(1.,.35,far); vec3 N = normalize(vWN); gN = normalize(vec3(N.x + g.n.x*ns, N.y, N.z + g.n.y*ns) + rN*(1.-hard)*mix(1.,.6,far)); gR = g.n.a; diffuseColor.rgb = g.a; HAND }`;

const GROUND = 800; // drawn after everything that stands on it, so covered ground is never shaded
// Squares of a grid as two triangles each: from point `at` w across and h down, W points in a row; the corners go a, x, y and y, x, the last one
const squares = (at, w, h, W, x, y) => { const I = new Uint32Array(w * h * 6); let o = 0; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const a = at + j * W + i; I[o] = a; I[o + 1] = I[o + 4] = a + x; I[o + 2] = I[o + 3] = a + y; I[o + 5] = a + W + 1; o += 6; } return new THREE.BufferAttribute(I, 1); };
// The same tile of w x w squares with bigger ones, k squares wide, for the light way: along its edge it keeps every point, so that it fits its neighbours whatever they show
const coarse = (at, w, k, W) => {
  const I = [], P = (i, j) => at + j * W + i; for (let b = 0; b < w; b += k) for (let a = 0; a < w; a += k) {
    const l = !a, r = a + k === w, t = !b, d = b + k === w; if (!(l || r || t || d)) { I.push(P(a, b), P(a, b + k), P(a + k, b), P(a + k, b), P(a, b + k), P(a + k, b + k)); continue; }
    const R = [], go = (x, z, X, Z, all) => { for (let i = 0; i < k; i += all ? 1 : k) R.push(P(x + X * i, z + Z * i)); }, m = P(a + k / 2, b + k / 2); go(a, b, 0, 1, l); go(a, b + k, 1, 0, d); go(a + k, b + k, 0, -1, r); go(a + k, b, -1, 0, t); R.forEach((p, i) => I.push(m, p, R[(i + 1) % R.length])); // a fan
  } return new THREE.BufferAttribute(new Uint32Array(I), 1);
};
const piece = (position, normal, uv, index) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', position); g.setAttribute('normal', normal); if (uv) g.setAttribute('uv', uv); g.setIndex(index); return g; };
export class Terrain {
  // In short steps: tick(p) from 0 to 1
  static async make(gfx, tex, mats, tick) { const t = new Terrain(gfx, tex, mats); await t.#ground(paced(tick)); return t; }
  constructor(gfx, tex, mats) {
    this.gfx = gfx; const P = gfx.q.paint, sheet = (S, aniso, type) => { const t = new THREE.Texture({ width: S, height: S }); t.source.dataReady = false; t.anisotropy = aniso; t.type = type; t.needsUpdate = true; return t; }; // empty until bakeAO()
    this.paint = sheet(P, gfx.maxAniso, THREE.UnsignedShort5551Type); this.wear = sheet(P / 2, 4, THREE.UnsignedByteType); // three masks with hard edges: the small type does, 43 instead of 85 MB
    this.#ask();
    this.marks = new THREE.WebGLRenderTarget(P / 2, P / 2, { depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.marks.texture.anisotropy = Math.min(4, gfx.maxAniso); // wear + contact shade, filled by bakeAO()
    const U = { tPaint: { value: this.paint }, tWear: { value: this.marks.texture }, tNz: { value: tex.noise }, gH: { value: tex.ground } }, pics = () => { const { map, normalMap } = mats['tex:rock']; return Object.assign(U, { tRk: { value: map }, tRn: { value: normalMap || tex.noise } }); }; // its pictures may arrive after the ground is made
    if (light.on) return this.#flat(pics, tex.ground);
    const m = this.mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
    m.onBeforeCompile = s => {
      Object.assign(s.uniforms, pics());
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; varying vec3 vWN;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vW = position; vWN = normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        #define EYE length(vW-cameraPosition)
        #define LINE(C, K) g.a = mix(g.a, C, K);
        #define HAND
${PARS}`)
        .replace('#include <map_fragment>', `
${KINDS}`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(gR,.2,1.);')
        .replace('#include <normal_fragment_maps>', 'normal = normalize((viewMatrix*vec4(gN,0.)).xyz);')
        .replace('#include <lights_fragment_maps>', `#ifdef USE_ENVMAP // so rough that it mirrors what lights it: one read for both, except on oil
          iblIrradiance += getIBLIrradiance(geometryNormal); radiance += iblIrradiance*RECIPROCAL_PI; { float oil = smoothstep(.78,.62,material.roughness); if(oil > 0.) radiance = mix(radiance, getIBLRadiance(geometryViewDir, geometryNormal, material.roughness), oil); }
          #endif`)
        .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= gAO; reflectedLight.indirectSpecular *= gAO*.8; reflectedLight.directDiffuse *= mix(.72,1.,gAO);');
    };
  }
  // The light way: the shader above paints one picture of the ground when everything is in place: the inner square and, in the last fifth, the ring around it unrolled. A second picture tells how much of
  // each kind of ground is where, a third one is their grain, lit by the sun of the hour: only what is too small for the first picture, in two sizes so that it does not repeat.
  #flat(pics, stones) {
    const to = (w, h, o) => new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, wrapS: THREE.RepeatWrapping, ...o }), fine = { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: Math.min(4, this.gfx.maxAniso) }, S = Math.log2(stones.image.width);
    const base = to(2048, 2560, { ...fine, colorSpace: THREE.SRGBColorSpace }), kinds = to(256, 320, {}), grain = to(1024, 1024, { ...fine, wrapT: THREE.RepeatWrapping }), shine = new FSPass(`varying vec2 vUv; uniform highp sampler2DArray gH; uniform vec3 L;
      float of(float i, float s, float k){ vec2 p = vUv*s, q = p.yx*.5 + .37; float l = ${(S + Math.log2(.234 / 11)).toFixed(2)} + log2(s); vec4 a = texture(gH,vec3(p,i)), b = texture(gH,vec3(q,i)), c = textureLod(gH,vec3(p,i),l), d = textureLod(gH,vec3(q,i),l-1.);
        vec2 n = (a.xy-c.xy)*1.6 + (b.yx-d.yx)*k*2.; return mix(a.a*a.a, b.a*b.a, k)/max(mix(c.a*c.a, d.a*d.a, k), .02)*max(dot(normalize(vec3(n.x,1.,n.y)), L), 0.)/max(L.y,.16)*.4; }
      void main(){ gl_FragColor = vec4(of(0.,2.,.25), of(1.,2.,.15), of(2.,2.,.3), of(3.,1.,0.)); }`, { gH: { value: stones }, L: { value: new THREE.Vector3() } });
    this.mat = groundMaterial(base.texture, kinds.texture, grain.texture); this.rim = groundMaterial(base.texture, kinds.texture, grain.texture, this.cliff = { value: null }); this.shine = () => { shine.u.L.value.copy(this.gfx.sunDir); return this.gfx.paint(shine, grain); };
    this.bake = async (tiles, step) => {
      const u = { ...pics(), eye: { value: 0 }, sort: { value: 0 } }, cam = new THREE.Camera(), r = this.gfx.renderer, s = new THREE.Scene(), mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, depthTest: false, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 vW, vWN; void main(){ vW = position; vWN = normal; gl_Position = vec4(uv*2.-1.,0.,1.); }', fragmentShader: `uniform float eye, sort;
        #define EYE eye
        #define LINE(C, K) white = K;
        #define HAND if(sort < .5) gl_FragColor = vec4(g.a*mix(.45,1.,gAO), white); else { float soft = (1.-wa)*(1.-wc), dd = max(smoothstep(.32,.68, wr.b*1.1 + (nz.r-.5)*.9 + smoothstep(.10,.35,slope)*.7), cl); gl_FragColor = vec4(soft*(1.-dd), soft*dd, wa, (1.-wa)*wc); }
        ${PARS}
        void main(){ float white = 0.; vec4 diffuseColor = vec4(0.); ${KINDS} }` }), all = tiles.map(g => new THREE.Mesh(g, mat)); for (const o of all) o.frustumCulled = false;
      this.cliff.value = u.tRk.value; await this.gfx.ready([all[0], shine]);
      for (const [sort, t] of [[0, base], [1, kinds]]) for (const [i, o] of all.entries()) { u.sort.value = sort; u.eye.value = i < 36 ? 60 : 400; t.texture.generateMipmaps = t === base && i === all.length - 1; s.children = [o]; r.setRenderTarget(t); r.render(s, cam); r.setRenderTarget(null); if (!sort) await this.gfx.done(); await step(0); }
      mat.dispose(); await this.shine();
    };
  }
  // The shaders of bakeAO(), long before it needs them
  #ask() {
    const mat = new THREE.ShaderMaterial({ side: THREE.DoubleSide, vertexShader: `#include <batching_pars_vertex>
varying float h; void main(){
#include <batching_vertex>
 vec4 w = vec4(position,1.);
#ifdef USE_BATCHING
 w = batchingMatrix*w;
#endif
 w = modelMatrix*w; h = w.y; gl_Position = projectionMatrix*viewMatrix*w; }`, fragmentShader: `varying float h; void main(){ gl_FragColor = vec4(clamp(1.-h*.24,0.,1.)); }`, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, depthTest: false });
    const t = () => ({ value: null }), blur = new FSPass(`varying vec2 vUv; uniform sampler2D t; uniform vec2 d; void main(){ float s=0.,w=0.; for(int i=-8;i<=8;i++){ float k=exp(-float(i*i)/26.); s+=texture2D(t,vUv+d*float(i)).r*k; w+=k; } gl_FragColor=vec4(s/w); }`, { t: t(), d: { value: new THREE.Vector2() } });
    const turn = new FSPass(`varying vec2 vUv; uniform sampler2D t; void main(){ float v=texture2D(t,vec2(1.-vUv.x,vUv.y)).r; gl_FragColor=vec4(1.-min(v*1.25,.88)); }`, { t: t() });
    const both = new FSPass(`varying vec2 vUv; uniform sampler2D w, t; void main(){ gl_FragColor = vec4(texture2D(w, vUv).rgb, texture2D(t, vec2(vUv.x, 1.-vUv.y)).r); }`, { t: t(), w: { value: this.wear } });
    const thing = { isMesh: true, isBatchedMesh: true, geometry: new THREE.BufferGeometry(), material: mat, _colorsTexture: null, traverse(f) { f(this); }, traverseVisible() {} };
    this.ao = { mat, blur, turn, both }; this.shaders = this.gfx.ready([blur, turn, both, thing, { ...thing, _colorsTexture: {} }]);
  }
  async #ground(step) {
    const inner = await this.#inner(step), tiles = [...inner, ...(await this.#outer(step)).map(g => [g])], items = []; if (light.on) this.tiles = tiles.map(L => L[0]); for (const L of tiles) { items.push(new Item(new THREE.Matrix4(), boxOf(L[0]), L.err || [0], -1)); await step(.95); }
    const at = new THREE.Matrix4(); let was; for (const [from, to, mat] of light.on ? [[0, inner.length, this.mat], [inner.length, tiles.length, this.rim]] : [[0, tiles.length, this.mat]]) { const L = tiles.slice(from, to), b = new Batch(L, L.length, mat); b.renderOrder = GROUND; this.gfx.scene.add(b); L.forEach((K, i) => b.add(K, items[from + i], at)); b.kinds.clear(); } this.gfx.onView.push(() => { if (was !== (was = viewNow())) for (const o of items) o.look(); }); // one draw call (the light way: two), only the tiles in view
  }
  async #inner(step) {
    const n = N + 1, pos = new Float32Array(n * n * 3), nor = new Float32Array(n * n * 3), h = this.h = new Float32Array(n * n), v = new THREE.Vector3(), c = SIZE / N; let o = 0;
    for (let j = 0; j < n; j++) { for (let i = 0; i < n; i++, o++) { const x = -HALF + i * c, z = -HALF + j * c; pos[o * 3] = x; pos[o * 3 + 1] = h[o] = height(x, z); pos[o * 3 + 2] = z; normalAt(x, z, v, true).toArray(nor, o * 3); } await step(j / n * .5); }
    const K = 6, s = N / K, p = new THREE.BufferAttribute(pos, 3), q = new THREE.BufferAttribute(nor, 3), u = light.on && new THREE.BufferAttribute(Float32Array.from({ length: n * n * 2 }, (_, k) => k & 1 ? Math.floor((k >> 1) / n) / N * .8 : (k >> 1) % n / N), 2); // 6x6 chunks for culling
    return Array.from({ length: K * K }, (_, i) => { const at = Math.floor(i / K) * s * n + i % K * s, L = [piece(p, q, u, squares(at, s, s, n, n, 1))]; if (light.on) { L.err = [0]; for (const k of [2, 4, 8]) { L.push(piece(p, q, u, coarse(at, s, k, n))); L.err.push(this.#off(at, s, k, n)); } } return L; });
  }
  #off(at, w, k, n) { // how far the ground is from such a bigger square, at most
    const h = this.h; let e = 0; for (let j = 0; j < w; j++) for (let i = 0; i < w; i++) { const a = i % k / k, b = j % k / k, o = at + (j - j % k) * n + i - i % k; e = Math.max(e, Math.abs(h[at + j * n + i] - (h[o] * (1 - a) + h[o + k] * a) * (1 - b) - (h[o + k * n] * (1 - a) + h[o + k * n + k] * a) * b)); } return e;
  }
  async #outer(step) { // polar skirt out to the mesas: terraced, gullied cliffs, cut in sectors so that only the visible ones are drawn
    const [A, B, S, D] = light.on ? [384, 78, 16, 2] : [640, 104, 10, 1], W = A + 1, pos = new Float32Array(W * (B + 1) * 3), v = new THREE.Vector3(), turn = f => Float64Array.from({ length: W }, (_, i) => f((i % A) / A * TAU)), C = turn(Math.cos), Q = turn(Math.sin); let o = 0;
    for (let j = 0; j <= B; j++) { const r = 236 + Math.pow(j / B, 1.9) * 1500, k = smooth(252, 330, r); for (let i = 0; i <= A; i++) {
      const x = C[i] * r, z = Q[i] * r; let y = height(x, z, true);
      if (k > 0) { const up = smooth(9, 28, y), g = 1 - Math.abs(fbm2(x * .021 + 40, z * .021 + 7, 4) * 2 - 1), c = 15 + 5 * noise2(x * .004, z * .004), f = y / c, t = (Math.floor(f) + smooth(.12, .62, f - Math.floor(f))) * c; const e2 = 1 - Math.abs(fbm2(x * .034 + 9, z * .034 + 21, 4) * 2 - 1); y -= k * (1 - up * .75) * (e2 ** 4) * 13; y += k * up * ((t - y) * .72 - (g ** 3) * 17 + (noise2(x * .075, z * .075) - .5) * 6); }
      if (Math.max(Math.abs(x), Math.abs(z)) < HALF - 3) y -= 2.5; pos[o++] = x; pos[o++] = y; pos[o++] = z; } await step(.5 + j / B * .4); }
    const nor = new Float32Array(pos.length), up = (a, b, c) => { // adds the direction of one triangle to its corners
      a *= 3; b *= 3; c *= 3; const x = pos[c] - pos[b], y = pos[c + 1] - pos[b + 1], z = pos[c + 2] - pos[b + 2], X = pos[a] - pos[b], Y = pos[a + 1] - pos[b + 1], Z = pos[a + 2] - pos[b + 2], p = y * Z - z * Y, q = z * X - x * Z, r = x * Y - y * X; nor[a] += p; nor[a + 1] += q; nor[a + 2] += r; nor[b] += p; nor[b + 1] += q; nor[b + 2] += r; nor[c] += p; nor[c + 1] += q; nor[c + 2] += r; };
    for (let j = 0; j <= B; j++) {
      if (j < B) for (let i = 0; i < A; i++) { const a = j * W + i, b = a + W; up(a, a + 1, b); up(b, a + 1, b + 1); }
      for (let i = 0; i <= A; i++) { const o = (j * W + i) * 3; if (j) v.fromArray(nor, o).normalize(); else normalAt(pos[o], pos[o + 2], v, true); v.toArray(nor, o); }
      if (j) { const a = j * W * 3, b = a + A * 3; v.set(nor[a] + nor[b], nor[a + 1] + nor[b + 1], nor[a + 2] + nor[b + 2]).normalize().toArray(nor, a); v.toArray(nor, b); } await step(.9 + j / B * .05); // where the ring closes
    }
    const w = A / S, h = B / D, p = new THREE.BufferAttribute(pos, 3), q = new THREE.BufferAttribute(nor, 3), u = light.on && new THREE.BufferAttribute(Float32Array.from({ length: W * (B + 1) * 2 }, (_, k) => k & 1 ? .8 + Math.floor((k >> 1) / W) / B * .2 : (k >> 1) % W / A), 2); return Array.from({ length: S * D }, (_, s) => piece(p, q, u, squares(Math.floor(s / S) * h * W + s % S * w, w, h, W, 1, W)));
  }
  // A drawing goes to the graphics card strip by strip: the whole canvas at once would take 64 MB here, and stop the page on its way
  async #draw(t, paint, step) {
    const r = this.gfx.renderer, S = t.image.width, c = document.createElement('canvas'), from = new THREE.Texture(c); r.initTexture(t);
    for (let y = 0; y < S; y += STRIP) { c.width = S; c.height = STRIP; paint(c.getContext('2d'), S, y); t.generateMipmaps = y + STRIP >= S; r.copyTextureToTexture(from, t, null, new THREE.Vector2(0, S - STRIP - y)); await this.gfx.done(); await step(0); } c.width = c.height = 0; // the card counts from the bottom, and makes the small versions once
  }
  // The paint on the ground, and its contact darkening: what stands within 2.6 m of the ground, blurred. One thing after the other, because its shape goes to the graphics card with it
  async bakeAO(objects, tick) {
    const g = this.gfx, r = g.renderer, step = paced(tick), { mat, blur, turn, both } = this.ao, s = new THREE.Scene(), cam = new THREE.OrthographicCamera(-PW / 2, PW / 2, PW / 2, -PW / 2, 0.1, 40), a = new THREE.WebGLRenderTarget(1024, 1024, { depthBuffer: false }), b = a.clone(), ao = a.clone();
    await this.#draw(this.paint, paintMain, step); await this.#draw(this.wear, paintWear, step); await this.shaders; // as late as possible: the numbers on the runway need their font
    cam.position.set(0, 20, 0); cam.up.set(0, 0, 1); cam.lookAt(0, 0, 0); s.overrideMaterial = mat; r.setRenderTarget(a); r.clear(); let n = 0; // looking down, +z up in the image => flip x below
    for (const o of objects) { await g.send(o.geometry); s.children = [o]; o.visible = true; r.setRenderTarget(a); r.render(s, cam); r.setRenderTarget(null); await g.done(); await step(++n / objects.length); }
    for (const [p, t, to, d] of [[blur, a, b, [1.1 / 1024, 0]], [blur, b, a, [0, 1.1 / 1024]], [turn, a, ao], [both, ao, this.marks]]) { p.u.t.value = t.texture; if (d) p.u.d.value.set(...d); await g.paint(p, to); }
    if (light.on) { await this.bake(this.tiles, step); this.tiles = null; this.paint.dispose(); this.marks.dispose(); }
    for (const t of [a, b, ao, this.wear, mat, blur, turn, both]) t.dispose(); this.ao = null;
  }
  isHard(x, z) { const [a, l] = runLocal(x, z); return (Math.abs(a) < RUN.w / 2 + 2 && Math.abs(l) < RUN.len / 2) || (x > 52 && x < 170 && z > -88 && z < 48) || (x > 84 && x < 162 && z > 118 && z < 172); }
}

// Desert plants: pictures of real 3D plants (assets/tex/plants.webp, four cells) on bent, crossed cards.
const PLANTS = [ // cell, card size in metres, share, smallest, largest, cards, wind
  [0, 1.55, .62, .55, 1.15, 4, 1], [1, 1.5, .20, .7, 1.35, 5, .3], [2, 1.9, .11, .7, 1.45, 5, .35], [3, 1.17, .07, .5, 1.0, 4, .1]];
export async function buildScrub(gfx, pic, blocked, step) {
  const R = rng(99), out = [], M = new THREE.Matrix4(), q = new THREE.Quaternion(), up = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), V = (x, y, z) => new THREE.Vector3(x, y, z);
  const mat = light.on ? lightMaterial(null, { map: pic, alphaTest: .36, side: THREE.DoubleSide, metal: 0 }, { dust: 0, sway: true }) : new THREE.MeshStandardMaterial({ map: pic, alphaTest: .36, side: THREE.DoubleSide, roughness: .92, metalness: 0, alphaToCoverage: gfx.q.samples > 0 });
  if (!light.on) mat.onBeforeCompile = s => {
    s.uniforms.atmo2 = { value: atmo };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform vec4 atmo[4]; attribute float sway; varying float vH;').replace('#include <begin_vertex>', `#include <begin_vertex>\n vH = uv.y; { vec3 ip = instanceMatrix[3].xyz; float t = atmo[3].x; transformed.xz += sway*position.y*position.y*.10*vec2(sin(t*2.1+ip.x*.35)+.5*sin(t*4.7+ip.z), cos(t*1.8+ip.z*.4)); }`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH;').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal = normalize(vNormal);').replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n material.specularColor = vec3(0.); material.specularF90 = 0.;') // leaves do not shine: against a low sun they would turn pale
     
      .replace('#include <map_fragment>', '#include <map_fragment>\n { vec2 sz = vec2(textureSize(map,0)); vec2 dx = dFdx(vMapUv)*sz, dy = dFdy(vMapUv)*sz; diffuseColor.a *= 1. + .28*max(0., .25*log2(max(dot(dx,dx)*dot(dy,dy), 1e-6))); vec3 fn = cross(dFdx(vViewPosition), dFdy(vViewPosition)); diffuseColor.a *= smoothstep(.26, .66, abs(dot(fn, vViewPosition))*inversesqrt(max(dot(fn,fn)*dot(vViewPosition,vViewPosition), 1e-20))); } diffuseColor.rgb *= mix(.42,1.08,smoothstep(0.,.55,vH));'); // thin twigs keep their weight in the distance; a card seen from its edge would be a smear, the others show the plant
  };
  const card = ([cell, w, , , , n, sway], far) => { // curved crossed cards, normals lean outwards for soft round shading; from far away each card is one flat piece
    const p = [], u = [], nn = [], sw = [], id = [], X = far ? 1 : 2, Y = X, R = rng(cell + 7);
    for (let i = 0; i < n; i++) { const a = (i + R() * .3) / n * Math.PI, ca = Math.cos(a), sa = Math.sin(a), off = R.range(-.08, .08) * w, bend = R.range(-.12, .12) * w, m = i % 2, b = p.length / 3;
      for (let y = 0; y <= Y; y++) for (let x = 0; x <= X; x++) { const s = (x / X - .5) * w, h = y / Y * w * .94, o = off + bend * (y / Y) ** 2 + (x === 1 && !far ? .05 * w : 0); p.push(ca * s - sa * o, h, sa * s + ca * o); const N = V(ca * s * .5 - sa * o * .5, w * .55 + h * .5, sa * s * .5 + ca * o * .5).normalize(); nn.push(N.x, N.y, N.z); u.push((cell + .004 + (m ? 1 - x / X : x / X) * .992) / 4, y / Y * .985 + .004); sw.push(sway); }
      for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) { const k = b + y * (X + 1) + x; id.push(k, k + 1, k + X + 2, k, k + X + 2, k + X + 1); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.setAttribute('sway', new THREE.Float32BufferAttribute(sw, 1)); g.setIndex(id); return g;
  };
  for (const [kind, P] of PLANTS.entries()) {
    const n = Math.floor(gfx.q.grass * P[2]), h = new Herd(gfx, gfx.scene, { levels: [{ p: card(P) }, { p: card(P, true) }], err: [0, .035], mat: () => mat, n, r: P[1] * .68, up: P[1] * .46, tint: true, order: GROUND - 50 }); let k = 0, guard = 0; out.push(h);
    while (k < n && guard++ < n * 14) {
      if (guard % 8 < 1) await step();
      const x = R.range(-226, 226), z = R.range(-226, 226), den = fbm2(x * .035 + 3 + kind * 7, z * .035 + 8, 3); if (den < .40 + R() * .22 || blocked(x, z)) continue;
      const s = R.range(P[3], P[4]); q.setFromAxisAngle(up, R() * TAU); M.compose(V(x, height(x, z) - .03 * s, z), q, V(s, s * R.range(.75, 1.1), s)); c.setRGB(R.range(.78, 1.05), R.range(.80, 1.0), R.range(.70, .95));
      h.put(k++, M, c);
    }
  }
  return out;
}
