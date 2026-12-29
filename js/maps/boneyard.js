// The aircraft boneyard in the desert: shape of the land, paint on the ground, what stands where. Another map (whiteout.js) has the same handles, see map.js.
import * as THREE from 'three';
import { fbm2, noise2, smooth, clamp, rng, TAU } from '../util.js';
import { PAINT, TIMES } from '../config.js';
import { height } from '../terrain.js';
import { hasModel, model } from '../models.js';

const RUN = { x: -20, z: 0, a: 0.17, len: 372, w: 30 };
const rs = Math.sin(RUN.a), rc = Math.cos(RUN.a);
const runLocal = (x, z) => { const dx = x - RUN.x, dz = z - RUN.z; return [dx * rc - dz * rs, dx * rs + dz * rc]; }; // [across, along]
const runWorld = (a, l) => [RUN.x + a * rc + l * rs, RUN.z - a * rs + l * rc];

// flat pads: x, z, half-x, half-z, feather
const PADS = [[110, -20, 63, 74, 16], [122, 140, 42, 30, 14], [135, -152, 48, 34, 14], [78, 62, 16, 14, 10]];
const MOUNDS = [ // x, z, radius, height
  [-120, -150, 17, 4.2], [-62, 120, 13, 3.2], [40, 118, 12, 3.0], [45, -120, 14, 3.6], [-165, 40, 15, 3.4], [185, 60, 13, 3.2], [60, 185, 13, 3], [-95, 30, 10, 2.4],
];
const PIT = { x: -130, z: 142, r: 30, d: 5.2, rim: 3.4 };

// Landmarks: outline (from .. to along its length, half width), sand pushed up around it, places as x, z, heading; posts: the few spots of a wide open one where a car cannot pass
const SITES = {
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
  [-66, 8, -.7, -7, 7, 3, 0], [-56, 62, 2.5, -7, 7, 3, .3], [28, 84, 1.1, -7, 7, 3, 0], [-70, -150, .2, -7, 7, 3, .3]];
const within = (a, b, r) => a * a + b * b < r * r; // asked for half a million times at the start: the slow functions only run where they matter

// Shape of the ground without its landmarks. seen: for the eye only, the last bit may differ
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
// The cliffs beyond the arena: terraced and gullied. y: height there, k: how much of it, 0 to 1
function crag(x, z, y, k) { const up = smooth(9, 28, y), g = 1 - Math.abs(fbm2(x * .021 + 40, z * .021 + 7, 4) * 2 - 1), c = 15 + 5 * noise2(x * .004, z * .004), f = y / c, t = (Math.floor(f) + smooth(.12, .62, f - Math.floor(f))) * c; const e2 = 1 - Math.abs(fbm2(x * .034 + 9, z * .034 + 21, 4) * 2 - 1); y -= k * (1 - up * .75) * (e2 ** 4) * 13; y += k * up * ((t - y) * .72 - (g ** 3) * 17 + (noise2(x * .075, z * .075) - .5) * 6); return y; }

// ---- painted masks -------------------------------------------------------
const ROAD = new THREE.CatmullRomCurve3([[228, 172], [190, 168], [150, 166], [110, 168], [70, 160], [36, 168], [10, 176]].map(p => new THREE.Vector3(p[0], 0, p[1]))).getPoints(60).map(p => [p.x, p.z]);
const onRoad = (x, z, r = 0) => x < 200 && ROAD.some(p => Math.hypot(p[0] - x, p[1] - z) < 5.2 + r);

// Both are drawn in strips of STRIP rows, from row y on
function paintMain(g, S, y) { // R asphalt  G concrete  B white paint
  const k = S / PAINT, R = rng(7); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighter';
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
function paintWear(g, S, y, STRIP) { // R scrub  G dark wear (tracks, oil, burns)  B bare dirt
  const k = S / PAINT, R = rng(21), top = (y - S / 2) / k, end = top + STRIP / k; g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.setTransform(k, 0, 0, k, S / 2, S / 2 - y); g.globalCompositeOperation = 'lighter';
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
export const PARS = /* glsl */`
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
        { vec2 p = vW.xz, q = p/${PAINT}.0 + .5; float D = EYE, far = smoothstep(25.,160.,D), slope = 1.-vWN.y, cl = smoothstep(.17,.42,slope);
          vec4 nz = texture2D(tNz, p/61.), nf = texture2D(tNz, p/9.);
          float ins = step(max(abs(p.x),abs(p.y)), ${PAINT / 2 - 1}.0);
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

const SORT = 'float soft = (1.-wa)*(1.-wc), dd = max(smoothstep(.32,.68, wr.b*1.1 + (nz.r-.5)*.9 + smoothstep(.10,.35,slope)*.7), cl); gl_FragColor = vec4(soft*(1.-dd), soft*dd, wa, (1.-wa)*wc);'; // for the light way: how much of each of the four kinds there is

// Desert plants: pictures of real 3D plants (assets/tex/plants.webp, four cells) on bent, crossed cards.
const PLANTS = [ // cell, card size in metres, share, smallest, largest, cards, wind
  [0, 1.55, .62, .55, 1.15, 4, 1], [1, 1.5, .20, .7, 1.35, 5, .3], [2, 1.9, .11, .7, 1.45, 5, .35], [3, 1.17, .07, .5, 1.0, 4, .1]];

// floors and ramps of the open wrecks: x, z, yaw, half width, local z range
const SHELTER = [[-146, -22, .3, 3.4, -9, 8], [-66, 8, -.7, 2.6, -11, 8], [-56, 62, 2.5, 2.6, -11, 8], [28, 84, 1.1, 2.6, -11, 8], [-70, -150, .2, 2.6, -11, 8],
  [6, -96, .17, 4.6, -17, 17], [-46, 96, Math.PI + .17, 4.6, -17, 17], [-30, -8, .17, 4.6, -17, 17], [86, -100, -1.2, 4.6, -17, 17], [186, -20, 0, 4.6, -17, 17], [-78, 104, .9, 4.6, -17, 17], // jump ramps with their run-up
  [-52, -44, .4, 9, -4, 4], [14, -128, 2.2, 9, -4, 4], [-176, -138, .5, 3, -22, 21], [-176, -138, .5, 9.5, -22, -13], [-196, 78, .12, 3, -22, 21], [-196, 78, .12, 9.5, -22, -13], [-122, 76, 1.42, 9.5, -22, -13], [-96, -78, .55, 3, -19, 19], [-96, -78, .55, 7.5, -20, -12],
  [-112, 12, -.75, 7.5, -20, -4], [-168, -66, 1.2, 3, 3, 20], [44, 44, .3, 4.6, -4.6, 4.6],
  ...Object.values(SITES).flatMap(({ hull: [z0, z1, w], at }) => at.map(p => [...p, w + .5, z0 - .5, z1 + .5]))];
const isHard = (x, z) => { const [a, l] = runLocal(x, z); return (Math.abs(a) < RUN.w / 2 + 2 && Math.abs(l) < RUN.len / 2) || (x > 52 && x < 170 && z > -88 && z < 48) || (x > 84 && x < 162 && z > 118 && z < 172); };
const bare = (x, z) => SHELTER.some(([X, Z, a, w, z0, z1]) => { const c = Math.cos(a), n = Math.sin(a), dx = x - X, dz = z - Z, u = dx * c - dz * n, v = dx * n + dz * c; return Math.abs(u) < w && v > z0 && v < z1; }) || isHard(x, z) || onRoad(x, z, 1.5) || (x > 97 && x < 171 && z > -181 && z < -125) || (x > 65 && x < 93 && z > 51 && z < 73); // nothing grows on the slabs

const MODELS = ['airliner', 'air_nose', 'air_mid', 'air_tail', 'bomber', 'bomber_belly', 'chopper', 'wing_ramp', 'scrap', 'hangar', 'tower', 'station', 'pumpjack_base', 'pumpjack_beam', 'pumpjack_rod', 'pumpjack_crank', 'pumpjack_pitman', 'container', 'ramp', 'barrier', 'floodmast', 'tyres', 'rocks', 'radar', 'windsock', 'lightplane', 'pump', 'fueltank', 'watertower', 'billboard', 'pole', 'barrel', 'crate', 'pipeline', 'pipe_end', ...Object.keys(SITES)];
const BOARDS = [[0, .75, .5, .25], [.5, .75, .5, .25], [0, .5, .5, .25], [.5, .5, .5, .25], [0, .25, .5, .25]]; // cells of assets/tex/signs, see tools/blender/signs.py
function* statics({ W, R, obs, along, put, landmarks, rock, mov, post }) { // in steps, as all that follows
  yield; let num = 0; // the graveyard
  put('airliner', -96, -78, .55, -.25, 0, .02); along(-96, -78, .55, 34, 3.6, 6); { const c = Math.cos(.55), s = Math.sin(.55); for (const d of [-1, 1]) for (const q of [6, 11]) obs(-96 + c * d * q + s * -2, -78 - s * d * q + c * -2, 3); }
  put('air_nose', -168, -66, 1.2, -.5, .03, .22); along(-160, -62, 1.2, 14, 3.6, 3);
  put('air_mid', -146, -22, .3, -.2); for (const s of [-1, 1]) along(-146 + s * 3.3 * Math.cos(.3), -22 - s * 3.3 * Math.sin(.3), .3, 12, 1.2, 4);
  put('air_tail', -112, 12, -.75, -.3, -.05, -.12); along(-103, 2, -.75, 14, 3.6, 3);
  put('bomber', -122, 76, 1.42); along(-122, 76, 1.42, 40, 2.4, 7); for (const s of [-1, 1]) for (const q of [7, 13]) obs(-122 + 2, 76 + s * q, 2.6);
  put('bomber_belly', -176, -138, .5, 0, 0, .05, { n: 0 }); along(-176, -138, .5, 40, 2.6, 7);
  put('bomber_belly', -196, 78, .12, -.2, 0, -.06, { n: 1 }); along(-196, 78, .12, 40, 2.6, 7);
  for (const [x, z, a, dy, t, l] of [[-66, 8, -.7, 0, 0, 0], [-56, 62, 2.5, -.12, 0, .05], [28, 84, 1.1, 0, 0, 0], [-70, -150, .2, -.2, .02, -.09]]) { put('chopper', x, z, a, dy, t, l, { n: num++ }); along(x, z, a, 13, 2.6, 3); }
  yield* landmarks(); // SITES, each as a row of circles for the drivers
  yield; // loose wings used as ramps, and scrap
  put('wing_ramp', -52, -44, .4); put('wing_ramp', 14, -128, 2.2, .12);
  for (const [x, z, a] of [[-84, -28, 1], [-140, 24, 2.4], [-182, 10, .3], [-36, -168, 1.2], [60, -140, 2]]) { put('scrap', x, z, a); obs(x, z, 2.6); }
  // hangars, tower, station, oil field
  for (const z of [-52, 4]) { put('hangar', 151, z, Math.PI / 2, 0, 0, 0, { uv: z < 0 ? [.5, .375, .5, .125] : [.5, .25, .5, .125] }); for (const s of [-1, 1]) { along(151, z + s * 15, Math.PI / 2, 32, 1.6, 7); for (const e of [-1, 1]) obs(151 + e * 17, z + s * 12.6, 2.2); } }
  put('tower', 78, 62, 0); obs(78, 62, 5.4); along(69, 62, Math.PI / 2, 10, 4.6, 3);
  put('station', 122, 142, 0); along(122, 128, Math.PI / 2, 16, 5, 4); for (const x of [116.5, 127.5]) for (const z of [139.6, 144.4]) obs(x, z, .8); obs(118.4, 142, 1.8); obs(125.6, 142, 1.8); for (const s of [-1, 1]) obs(137 + s * 1.5, 151 + s * .8, .8);
  W.jacks = [[112, -168, .4], [132, -176, .2], [112, -140, 1.3]]; for (const [x, z, a] of W.jacks) { put('pumpjack_base', x, z, a); obs(x, z, 3.8); }
  for (let i = 0; i < 6; i++) { put('pipeline', 130 + i * 4.5, -182, Math.PI / 2); obs(130 + i * 4.5, -182, 1.4); } put('pipe_end', 130 + 5.5 * 4.5, -182, Math.PI / 2); put('pipe_end', 130 - 2.25, -182, -Math.PI / 2);
  const cc = [0xc8583a, 0x6aa0a4, 0xe0b45a, 0x93a878, 0xb8a894]; [[56, 96, .1, 0, 0], [59.2, 96.4, .12, 1, 0], [57.6, 96.2, .16, 2, 1], [70, 104, 1.5, 3, 0], [84, 92, .7, 4, 0], [44, -44, 1.62, 2, 0], [44, -41, 1.55, 0, 0], [44, -42.5, 1.6, 1, 1], [168, 40, .3, 3, 0], [20, 128, .4, 4, 0]].forEach(c => { put('container', c[0], c[1], c[2], c[4] * 2.72, 0, 0, { tint: cc[c[3]] }); if (!c[4]) along(c[0], c[1], c[2], 4, 2.2, 2); });
  for (const [x, z, a] of [[6, -96, .17], [-46, 96, Math.PI + .17], [-30, -8, .17], [86, -100, -1.2], [186, -20, 0], [-78, 104, .9]]) { put('ramp', x, z, a); obs(x, z, 0.1); }
  for (let i = 0; i < 7; i++) { const a = runWorld(19, -70 + i * 3.6); put('barrier', a[0], a[1], RUN.a); obs(a[0], a[1], 1.6); } for (const [x, z, a] of [[60, 34, .5], [64, 36, .5], [56, -84, 1.2], [96, 114, 1.57], [101, 114, 1.57]]) { put('barrier', x, z, a); obs(x, z, 1.6); }
  W.lamps = [[54, -60, 1.6], [54, 20, 1.6], [164, -82, -1.2], [168, 30, -1.8], [96, 158, 2.6]]; for (const [x, z, a] of W.lamps) { put('floodmast', x, z, a); obs(x, z, .8); }
  W.tyres = []; for (let i = 0; i < 9; i++) { const x = R.range(60, 165), z = R() < .5 ? R.range(-84, -72) : R.range(30, 46), n = R.int(2, 4); for (let j = 0; j < n; j++) W.tyres.push([x + R.range(-.06, .06), z + R.range(-.06, .06), j * .315]); }
  yield; // rocks around the bowl
  for (let i = 0; i < 54; i++) { const a = i / 54 * TAU + R() * .1, q = R.range(196, 224), c = Math.cos(a), s = Math.sin(a), d = q / Math.pow(c ** 4 + s ** 4, .25), x = c * d, z = s * d, r = R.range(2, 7.5); if (onRoad(x, z, r) || bare(x, z)) continue; rock(x, z, r, R() * 6, 0, R.pick([0xffe0c8, 0xfff0e0, 0xf0d0b4])); obs(x, z, r); }
  for (const [x, z, r] of [[-20, 196, 3], [-80, -186, 4], [186, 110, 4.4], [-188, -14, 3.6], [46, -178, 3.4], [-158, 110, 3], [90, -186, 3], [188, -96, 4]]) { rock(x, z, r, x, 0, 0xffe6d0); obs(x, z, r); }
  yield; // moving parts
  for (const [x, z, a] of W.jacks) { // a real four-bar linkage, same numbers as tools/blender/jack.py: beam pivot (0, 5.1, 0), crank shaft (0, 1.9, -2.6), radius .7, tail bearing (.02, -3.02) on the beam
    const y = height(x, z), g = new THREE.Group(), [beam, crank, pit, rod] = ['pumpjack_beam', 'pumpjack_crank', 'pumpjack_pitman', 'pumpjack_rod'].map(n => { const m = mov(n, 0, 0, 0, 0); g.add(m); return m; }); g.position.set(x, y, z); g.rotation.y = a; beam.position.set(0, 5.1, 0); crank.position.set(0, 1.9, -2.6);
    const ty = .02, tz = -3.02, L = Math.hypot(5.12 - 1.9, tz + 2.6), A = Math.hypot(ty, tz), o = R() * 6; W.anim.push(t => {
      const f = t * .9 + o, py = 1.9 + .7 * Math.cos(f), pz = -2.6 + .7 * Math.sin(f), dy = py - 5.1, D = Math.hypot(dy, pz); let q = Math.atan2(pz, dy) + Math.acos((A * A + D * D - L * L) / (2 * A * D)) - Math.atan2(tz, ty); q = Math.atan2(Math.sin(q), Math.cos(q));
      const c = Math.cos(q), w = Math.sin(q); beam.rotation.x = q; crank.rotation.x = f; pit.position.set(0, py, pz); pit.rotation.x = Math.atan2(ty * w + tz * c - pz, 5.1 + ty * c - tz * w - py); rod.position.set(0, 5.2 - w * 4.2, 4.3); });
  }
  { const m = mov('radar', 69, height(69, 58) + 4.2, 60, 0); W.anim.push(t => { m.rotation.y = t * .55; }); }
  { const [x, z] = runWorld(-24, 60), m = mov('windsock', x, height(x, z), z, 0); post(x, z, 3, .16); obs(x, z, .8); W.anim.push(t => { m.rotation.y = .9 + Math.sin(t * .7) * .25 + Math.sin(t * 2.3) * .08; }); }
  W.spawnPoints = [[runWorld(0, 120), Math.PI + RUN.a], [runWorld(0, -140), RUN.a], [[86, -18], -1.57], [[-150, 14], 1.2], [[90, 166], -1.7], [[86, -150], -2.4], [[-60, -104], 1.9], [[-44, 172], 2.6], [[178, 86], -1.6], [[-184, -96], 1.0]].map(([p, a]) => ({ x: p[0], z: p[1], a }));
}
function* things({ W, R, pos, ent, mesh, fixed, shape, drum, obs, wires, inst, cluster }) { // what breaks
  [[104, -72, -1.2, 0xffffff], [104, -46, -1.5, 0xffdc8a], [118, -18, -1.57, 0xbfe0dc], [84, 36, -2.6, 0xffffff], [152, -52, -1.57, 0xffb8a4]].forEach(([x, z, a, tint]) => { const e = ent({ kind: 'plane', hp: 42, pos: pos(x, z), explosive: true, r: 4, size: 1.7, mesh: mesh('lightplane', x, z, a, 0, { tint }) }); fixed(e, [.8, 1.1, 3.4], 1.1, a); obs(x, z, 3.6); }); yield;
  [[118.4, 141.4], [118.4, 142.9], [125.6, 141.4], [125.6, 142.9]].forEach(([x, z]) => { const e = ent({ kind: 'pump', hp: 18, pos: pos(x, z), explosive: true, r: 1, size: 1.3, mesh: mesh('pump', x, z, Math.PI / 2, .2) }); fixed(e, [.35, 1, .5], 1.1, 0); });
  [[152, -166, 0xffffff], [152, -152, 0xffffff], [140, -160, 0xe0d8c4]].forEach(([x, z, c], i) => { const e = ent({ kind: 'tank', hp: 95, pos: pos(x, z), explosive: true, r: 4, size: 3, mesh: mesh('fueltank', x, z, i * 2, 0, { tint: c }) }); drum(e, 3.6, 3.5); obs(x, z, 4.6); });
  if (hasModel('watertower')) { const x = 44, z = 44, e = ent({ kind: 'tower', hp: 60, pos: pos(x, z), r: 3, mesh: mesh('watertower', x, z, .3) }); shape(e, 'watertower', .3); obs(x, z, 3.6); }
  if (hasModel('billboard')) [[64, 176, 2.9, 0], [1, 189, -2.9, 1], [168, 178, 3.4, 4], [-4, -186, .3, 3], [-190, 118, 1.6, 2], [196, 20, -1.57, 1]].forEach(([x, z, a, i]) => { const e = ent({ kind: 'board', hp: 40, pos: pos(x, z), r: 3, mesh: mesh('billboard', x, z, a, 0, { uv: BOARDS[i % BOARDS.length] }) }); shape(e, 'billboard', a); for (const s of [-3, 0, 3]) obs(x + Math.cos(a) * s, z - Math.sin(a) * s, 1.3); });
  yield; // power line along the road
  const pts = [[206, 178], [182, 175], [158, 173.5], [134, 174], [110, 176], [86, 173], [62, 168], [38, 176], [14, 184], [-12, 178]]; let prev = null;
  for (const [i, [x, z]] of pts.entries()) { yield; const nx = pts[Math.min(i + 1, pts.length - 1)], pv = pts[Math.max(i - 1, 0)], a = Math.atan2(nx[0] - pv[0], nx[1] - pv[1]); const e = ent({ kind: 'pole', hp: 10, pos: pos(x, z), r: 1, a, wires: [], mesh: mesh('pole', x, z, a) }); fixed(e, [.18, 4.5, .18], 4.5, a); obs(x, z, .8);
    if (prev) wires(prev, e); prev = e; } yield;
  const bl = [], cl = [];
  for (const [x, z, n] of [[136, -138, 4], [126, -164, 3], [146, -146, 3], [96, -84, 3], [168, -30, 3], [66, 44, 3], [104, 132, 3], [140, 134, 2], [-74, -58, 3], [-128, -40, 3], [-90, 52, 3], [-150, -108, 3], [22, -60, 2], [-40, 40, 2], [36, 100, 3], [-10, 130, 3]]) cluster(bl, x, z, n, 1.9, .7);
  for (const [x, z, n] of [[88, -78, 4], [160, -44, 3], [160, 12, 3], [62, 88, 4], [48, -52, 3], [-60, -70, 3], [-160, -40, 3], [-30, 110, 3], [92, 40, 3]]) cluster(cl, x, z, n, 2.6, 1.75);
  inst('barrel', bl, 'barrel', 7, [.3, .475, .3], { explosive: true, size: 1.25, mass: 60 }); yield; inst('crate', cl, 'crate', 9, [.58, .58, .58], { mass: 70 });
  yield; if (hasModel('tyres')) { const b = new THREE.Box3().setFromBufferAttribute(Object.values(model('tyres').lods[0])[0].attributes.position), r = b.max.x; inst('tyres', W.tyres, 'tyre', 1e9, [r, .155, r], { mass: 22 }); }
}

export default { id: 'boneyard', times: TIMES, models: MODELS, land, crag, wrecks: WRECKS, sites: SITES, isHard, onRoad, bare, kinds: KINDS, pars: PARS, sort: SORT, paint: paintMain, wear: paintWear, statics, things,
  plants: { pic: 'plants', kinds: PLANTS, clear: (x, z) => Math.abs(runLocal(x, z)[0]) < 17 }, // clear: nothing at all grows here
  soil: { dust: [.52, .44, .345], blast: [.50, .42, .33], dirt: [.30, .215, .14], rim: 'vec3(.30,.205,.13)', skid: 'vec3(.028,.024,.021)', twist: 'vec3(.22,.17,.125),vec3(.50,.415,.32)', grime: 'vec3(.42,.30,.19)', bits: 0x7b6a52 }, // colours of what flies up, of craters and tyre marks, of the dust on everything
  albedo: [0.25, 0.18, 0.115], // of the ground, for the light it throws back
  pools: [[122, 142, 12], [122, 131, 8], [131, -52, 9], [131, 4, 9], [78, 70, 7], [137, 155, 7]] }; // light on the ground below lamps that belong to buildings: x, z, radius
