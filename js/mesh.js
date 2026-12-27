// Reads the meshes written by tools/pack.mjs (assets/mesh/<name>.bin): bytes in, typed arrays out. No three.js, so that a worker can do it as well as the page.
//
// A layer is a row of connected pieces (a bolt, a leg, a plate). Of every shape the file holds one piece: its points, its looks (a point as one side shows it: normal, occlusion, place in the picture; where
// faces meet at an edge a point has several) and its triangles, in full and in coarser versions, which use the same points and now and then one of the piece beside it. The other pieces of that shape are movements of it.
// Stored is only the small difference from what one would expect: a point from the fourth corner of a parallelogram, a normal from the faces around it. Each kind of difference is a row of bytes of its own; gzip makes them short.
export const ROWS = ['piece', 'count', 'run', 'big', 'tri', 'look', 'far', 'low', 'high', 'normal', 'steep', 'dark', 'use', 'copy', 'map', 'ulow', 'uhigh', 'stain', 'mlow', 'mhigh', 'mdark'];
const [PIECE, COUNT, RUN, BIG, TRI, LOOK, FAR, LOW, HIGH, NORMAL, STEEP, DARK, USE, COPY, MAP, ULOW, UHIGH, STAIN, MLOW, MHIGH, MDARK] = ROWS.keys();
export const DARK_STEP = 9, TINT_STEP = 5, NORMAL_STEP = [.014, .005, .0018]; // of the occlusion and of a stained colour, of 255 in the scale of the eye; of a normal, in radians: dull things, polished metal, paint and glass, which mirror the sky
export const smooth = (layer, c) => layer === 'body' || layer === 'glass' ? 2 : c[3] < 90 && c[4] > 100 ? 1 : 0; // which of them
const AXES = [[0, 1, 2], [0, 2, 1], [1, 0, 2], [1, 2, 0], [2, 0, 1], [2, 1, 0]], byte = x => x < 0 ? 0 : x > 255 ? 255 : x;
export function turn(way, q) { // -> matrix: one of the 48 ways to turn and mirror by right angles, or a quaternion in steps, mirrored when the way is 49
  if (way < 48) { const m = new Float64Array(9); for (let a = 0; a < 3; a++) m[a * 3 + AXES[way >> 3][a]] = way >> a & 1 ? -1 : 1; return m; }
  const [x, y, z] = q.map(v => v / 32767), w = Math.sqrt(Math.max(0, 1 - x * x - y * y - z * z)); return Float64Array.of(1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)).map(v => way > 48 ? -v : v);
}
export const flips = ([a, b, c, d, e, f, g, h, i]) => a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g) < 0;
export function across(a, b, c) { const y = Math.abs(b) < .8, l = 1 / Math.sqrt(y ? a * a + c * c : b * b + c * c), t = y ? [c * l, 0, -a * l] : [0, -c * l, b * l]; return [...t, b * t[2] - c * t[1], c * t[0] - a * t[2], a * t[1] - b * t[0]]; } // two directions at right angles to a normal

export function* pieces(H, S) { // for unpack() below, and for tools/pack.mjs, which reads back what it has written
  // P: points in steps. By look: its point, the next look of that point (a ring), the look that has its values, the corner it came with, normal, occlusion, stained colour with roughness and metal, place in the picture, which way there. By point: the look used last. I: triangles of all versions, as looks
  const [pn, wn, tn] = H.n, nl = H.err.length, [lx, ly, lz] = H.lo, P = new Int32Array(pn * 3), at = new Uint32Array(wn), ring = new Uint32Array(wn), as = new Uint32Array(wn), born = new Uint32Array(wn), N = new Float32Array(wn * 3), dark = new Uint8Array(wn), rgb = H.tint ? new Uint8Array(wn * 5) : null, uv = H.pic ? new Float32Array(wn * 2) : null, map = new Uint8Array(wn), cur = new Uint32Array(pn), I = new Uint32Array(tn * 3);
  const E = new Int32Array(16), V = new Int32Array(16), used = new Uint32Array(pn), pcs = [], firsts = [], vs = []; let np = 0, nw = 0, ni = 0, ne = 0, nv = 0, nu = 0, near = 0, src = 0, x = 0, y = 0, z = 0, dx = 0, dy = 0, dz = 0; // E, V: the last 16 edges of a version, as the corners they start from, and its last 16 points; used: all its points
  const o = new Uint32Array(S.length), get = r => S[r][o[r]++], count = r => { const v = S[r][o[r]++]; if (v < 255) return v; const B = S[BIG], p = o[BIG]; o[BIG] = p + 3; return B[p] | B[p + 1] << 8 | B[p + 2] << 16; }, num = r => { const v = count(r); return v >> 1 ^ -(v & 1); }, two = (a, b) => { const v = S[a][o[a]++] | S[b][o[b]++] << 8; return v >> 1 ^ -(v & 1); }; // most numbers are small and fit into a byte

  // ---- triangles ----
  function other(l, r, full) { // which look of a point: 0 the neighbour's or the one used last, 1 a new one, 2 the next in the ring, 3 one further on
    if (r === 1) { const n = nw++; at[n] = at[l]; ring[n] = ring[l]; ring[l] = n; as[n] = full ? n : src += num(COPY); l = n; } else for (let k = r > 2 ? get(FAR) : r >> 1; k; k--) l = ring[l]; return cur[at[l]] = l;
  }
  function corner(v, r, full) { // 0 a point that is new here, 1 to 14 one of the last, 15 an older one. A coarser version may need a place that only the piece beside it has
    let p; if (v && v < 15) p = V[nv - v & 15]; else { if (v) p = used[nu - 1 - count(FAR)]; else if (full || (p = near += num(USE)) === np) { p = np++; const i = p * 3, n = nw++; P[i] = x = (x + two(LOW, HIGH) - lx & 65535) + lx; P[i + 1] = y = (y + two(LOW, HIGH) - ly & 65535) + ly; P[i + 2] = z = (z + two(LOW, HIGH) - lz & 65535) + lz; at[n] = p; ring[n] = cur[p] = n; as[n] = full ? n : src += num(COPY); } if (!v) used[nu++] = p; V[nv++ & 15] = p; }
    return other(cur[p], r, full);
  }
  function version(n, l) { // every triangle lies on one of the last edges, or starts anew
    const full = !l; vs.push([ni, n, l]); ne = nv = nu = 0; for (; n--; ni += 3) {
      const c = get(TRI), r = get(LOOK), e = c >> 4; if (e < 15) {
        const f = E[ne - 1 - e & 15], a = I[f], b = I[f % 3 === 2 ? f - 2 : f + 1]; if (full && !(c & 15)) { const i = at[a] * 3, j = at[b] * 3, k = at[I[f % 3 ? f - 1 : f + 2]] * 3; x = P[i] + P[j] - P[k]; y = P[i + 1] + P[j + 1] - P[k + 1]; z = P[i + 2] + P[j + 2] - P[k + 2]; }
        I[ni] = r & 3 ? other(b, r & 3, full) : b; I[ni + 1] = r & 12 ? other(a, r >> 2 & 3, full) : a; I[ni + 2] = corner(c & 15, r >> 4, full);
      } else { const d = get(TRI); I[ni] = corner(c & 15, r & 3, full); I[ni + 1] = corner(d & 15, r >> 2 & 3, full); I[ni + 2] = corner(d >> 4, r >> 4, full); E[ne++ & 15] = ni; }
      E[ne++ & 15] = ni + 2; E[ne++ & 15] = ni + 1;
    }
  }

  // ---- looks ----
  function normals(i, w0, step) { // where the faces around a look are turned, large ones count more; and the difference, on an octahedron around that
    for (; i < ni; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, p = at[I[i]] * 3, q = at[I[i + 1]] * 3, r = at[I[i + 2]] * 3, ux = P[q] - P[p], uy = P[q + 1] - P[p + 1], uz = P[q + 2] - P[p + 2], vx = P[r] - P[p], vy = P[r + 1] - P[p + 1], vz = P[r + 2] - P[p + 2], X = uy * vz - uz * vy, Y = uz * vx - ux * vz, Z = ux * vy - uy * vx; N[a] += X; N[a + 1] += Y; N[a + 2] += Z; N[b] += X; N[b + 1] += Y; N[b + 2] += Z; N[c] += X; N[c + 1] += Y; N[c + 2] += Z; }
    for (let j = w0 * 3; j < nw * 3; j += 3) { let a = N[j], b = N[j + 1], c = N[j + 2], l = Math.sqrt(a * a + b * b + c * c); if (l) { a /= l; b /= l; c /= l; } else b = 1; const d = get(NORMAL);
      if (d) { const [d0, d1, d2, e0, e1, e2] = across(a, b, c); let u = (d < 226 ? ((d - 1) / 15 | 0) - 7 : num(STEEP)) * step, v = (d < 226 ? (d - 1) % 15 - 7 : num(STEEP)) * step, h = 1 - Math.abs(u) - Math.abs(v); if (h < 0) { const t = u; u = (1 - Math.abs(v)) * (u < 0 ? -1 : 1); v = (1 - Math.abs(t)) * (v < 0 ? -1 : 1); } a = u * d0 + v * e0 + h * a; b = u * d1 + v * e1 + h * b; c = u * d2 + v * e2 + h * c; l = Math.sqrt(a * a + b * b + c * c); a /= l; b /= l; c /= l; }
      N[j] = a; N[j + 1] = b; N[j + 2] = c; }
  }
  function picture(n, e, g, maps) { // most pictures lie flat on the pieces: a scale and a shift along two axes. g: the way that is likely. 0: told by itself, from the neighbour's place
    const r = get(MAP); if (r) g = r - 1; map[n] = g; if (g) { const [a, s, u, b, t, v] = maps[g - 1], p = at[n] * 3; uv[n * 2] = P[p + a] * s + u; uv[n * 2 + 1] = P[p + b] * t + v; } else for (let a = 0; a < 2; a++) { const d = two(ULOW, UHIGH); uv[n * 2 + a] = ((e < 0 ? 0 : Math.round(uv[e * 2 + a] * 4096)) + (d > -32768 ? d : num(ULOW))) / 4096; } return g; // over a large wall a picture repeats more than eight times
  }
  function stain(n, e, c, how) { // 1: grime makes a colour lighter here and darker there, 2: rust changes everything
    n *= 5; e *= 5; if (how < 2) { const t = c[0] >= c[1] && c[0] >= c[2] ? 0 : c[1] >= c[2] ? 1 : 2, v = how ? byte((e < 0 ? c[t] : rgb[e + t]) + num(STAIN) * TINT_STEP) / c[t] : 1; for (let a = 0; a < 5; a++) rgb[n + a] = a < 3 ? Math.min(255, c[a] * v + .5) : c[a]; } else for (let a = 0; a < 5; a++) rgb[n + a] = byte((e < 0 ? c[a] : rgb[e + a]) + num(STAIN) * TINT_STEP);
  }
  const mate = n => { const t = born[n], a = I[t % 3 === 2 ? t - 2 : t + 1], b = I[t % 3 ? t - 1 : t + 2]; return a < n ? a : b < n ? b : -1; }, mate2 = (n, e) => { const t = born[n], b = I[t % 3 ? t - 1 : t + 2]; return b < n ? b : e; }; // neighbours that were there before it

  // ---- pieces ----
  function whole(p, more, m, step) {
    const i = ni; version(count(COUNT), 0); p.wf = nw; for (let t = ni; t-- > i;) born[I[t]] = t; normals(i, p.w0, step);
    for (let n = p.w0; n < nw; n++) { const e = mate(n); if (m.k !== 'col') dark[n] = byte((e < 0 ? 255 : dark[e] + dark[mate2(n, e)] + 1 >> 1) + num(DARK) * DARK_STEP); if (m.maps) picture(n, e, e < 0 ? 1 : map[e], m.maps); if (rgb) stain(n, e, p.c, p.how); }
    near = p.p0; src = p.w0; while (more--) version(count(COUNT), get(PIECE)); p.p1 = np; p.w1 = nw; p.v1 = vs.length; firsts.push(p);
  }
  function movement(p, m) {
    const q = p.of = firsts[firsts.length - 1 - count(COUNT)], way = get(PIECE), M = turn(way, way > 47 ? [two(MLOW, MHIGH), two(MLOW, MHIGH), two(MLOW, MHIGH)] : 0), [a, b, c, d, e, f, g, h, i] = M, j = q.p0 * 3, x0 = P[j], y0 = P[j + 1], z0 = P[j + 2]; p.flip = flips(M); p.v0 = q.v0; p.v1 = q.v1;
    const X = (Math.floor(a * x0 + b * y0 + c * z0 + .5) + (dx += two(MLOW, MHIGH)) - lx & 65535) + lx, Y = (Math.floor(d * x0 + e * y0 + f * z0 + .5) + (dy += two(MLOW, MHIGH)) - ly & 65535) + ly, Z = (Math.floor(g * x0 + h * y0 + i * z0 + .5) + (dz += two(MLOW, MHIGH)) - lz & 65535) + lz; // the shift: often that of the piece before
    for (let s = j, t = np * 3; s < q.p1 * 3; s += 3, t += 3) { const x = P[s] - x0, y = P[s + 1] - y0, z = P[s + 2] - z0; P[t] = X + Math.floor(a * x + b * y + c * z + .5); P[t + 1] = Y + Math.floor(d * x + e * y + f * z + .5); P[t + 2] = Z + Math.floor(g * x + h * y + i * z + .5); }
    const way2 = m.maps && Uint8Array.from({ length: 256 }, (_, i) => i), dw = nw - q.w0, dp = np - q.p0; for (let r = q.w0; r < q.w1; r++) { const n = nw++, s = r * 3, t = n * 3; at[n] = at[r] + dp; as[n] = as[r] + dw; if (r >= q.wf) continue;
      const u = N[s], v = N[s + 1], w = N[s + 2], k = mate(r); N[t] = a * u + b * v + c * w; N[t + 1] = d * u + e * v + f * w; N[t + 2] = g * u + h * v + i * w; if (m.k !== 'col') dark[n] = byte(byte(dark[r] + (k < 0 ? 0 : dark[k + dw] - dark[k])) + num(MDARK) * DARK_STEP); if (m.maps) way2[map[r]] = picture(n, k < 0 ? -1 : k + dw, way2[map[r]], m.maps); if (rgb) stain(n, k < 0 ? -1 : k + dw, p.c, p.how); }
    np += q.p1 - q.p0; p.w1 = nw;
  }
  for (const m of H.layers) { m.from = pcs.length; for (let i = 0; i < m.n; i++) {
    const k = get(PIECE), p = { p0: np, w0: nw, v0: vs.length, run: new Int32Array(nl).fill(-1), c: H.pal[count(COUNT)], how: rgb ? get(PIECE) : 0 }; if (k) whole(p, k - 1, m, NORMAL_STEP[smooth(m.k, p.c)]); else movement(p, m);
    p.run[0] = p.v0; for (let l = 1, v = p.v0; m.far && l < nl; l++) { const s = get(RUN); if (s > 254) break; p.run[l] = v += s; } pcs.push(p); yield; } } // which version to draw at which level: often that of the level before, 255: nothing any more
  return { P, at, as, N, dark, uv, rgb, I, pcs, vs, nw };
}

// ---- lists for the graphics card ----
const half = new Uint16Array(256), half8 = new Uint16Array(256), light = new Uint16Array(256); { const f = new Float32Array(1), u = new Uint32Array(f.buffer), h = x => { f[0] = x; return x ? (u[0] >> 13) - 114688 : 0; }; for (let i = 0; i < 256; i++) { half[i] = h(i / 255); half8[i] = h(i / 255 * 8); light[i] = Math.round((i / 255) ** 2 * 65535); } }
// All levels of a layer share one list of vertices, the coarsest level's in front: half the memory of a list for each, and what is far away reads only the start of it.
function lists(m, H, { P, at, as, N, dark, uv, rgb, I, pcs, vs }, num, from) {
  const ps = pcs.slice(m.from, m.from + m.n), L = [], Index = ps.reduce((n, p) => n + p.w1 - p.w0, 0) < 65536 ? Uint16Array : Uint32Array; let v = 0; // L: indices of every level; null: same as the level before, undefined: nothing left to draw
  for (let l = m.far ? H.err.length : 1, e = m.far ? from : 0; l-- > e;) {
    let n = 0, own = l === e; for (const p of ps) { if (p.run[l] >= 0) n += vs[p.run[l]][1] * 3; if (l > e && p.run[l] !== p.run[l - 1]) own = true; } if (!own) { L[l] = null; continue; } if (!n) continue;
    const J = L[l] = new Index(n); n = 0; for (const p of ps) if (p.run[l] >= 0) { const [i, t] = vs[p.run[l]], d = p.of ? p.w0 - p.of.w0 : 0; for (let j = i; j < i + t * 3; j++) { const x = I[j] + d; J[n++] = (num[x] ||= ++v) - 1; } if (p.flip) for (let j = n - t * 3 + 1; j < n; j += 3) { const y = J[j]; J[j] = J[j + 1]; J[j + 1] = y; } }
  }
  const p = new Float32Array(v * 3), q = new Float32Array(v * 3), F = m.wide ? new Float32Array(v * 2) : new Uint16Array(v * 2), C = new Uint16Array(v * 4), B = new Uint16Array(v * 4), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], s = H.step;
  for (const w of ps) { const c = w.c, [r, g, b] = c.map(x => light[x]), h0 = half[c[3]], h1 = half[c[4]], h2 = half8[c[5]], h3 = half[c[6]]; for (let x = w.w0; x < w.w1; x++) {
    const i = num[x] - 1, i3 = i * 3, i4 = i * 4, j = at[x] * 3, a = as[x], a3 = a * 3, a5 = a * 5; if (i < 0) continue; p[i3] = P[j] * s; p[i3 + 1] = P[j + 1] * s; p[i3 + 2] = P[j + 2] * s; q[i3] = N[a3]; q[i3 + 1] = N[a3 + 1]; q[i3 + 2] = N[a3 + 2]; C[i4 + 3] = light[dark[a]]; B[i4 + 2] = h2; B[i4 + 3] = h3;
    if (rgb) { C[i4] = light[rgb[a5]]; C[i4 + 1] = light[rgb[a5 + 1]]; C[i4 + 2] = light[rgb[a5 + 2]]; B[i4] = half[rgb[a5 + 3]]; B[i4 + 1] = half[rgb[a5 + 4]]; } else { C[i4] = r; C[i4 + 1] = g; C[i4 + 2] = b; B[i4] = h0; B[i4 + 1] = h1; }
    if (m.maps) for (let k = 0; k < 2; k++) { const u = uv[a * 2 + k]; F[i * 2 + k] = m.wide ? u : u < 0 ? 0 : u > 1 ? 65535 : u * 65535 + .5; } } }
  for (let i = 0; i < v * 3; i += 3) for (let a = 0; a < 3; a++) { const x = p[i + a]; if (x < lo[a]) lo[a] = x; if (x > hi[a]) hi[a] = x; } const c = lo.map((x, a) => (x + hi[a]) / 2); let r = 0; for (let i = 0; i < v * 3; i += 3) r = Math.max(r, (p[i] - c[0]) ** 2 + (p[i + 1] - c[1]) ** 2 + (p[i + 2] - c[2]) ** 2);
  return { name: m.k, lod: m.l, levels: (m.far ? L.slice(from) : L).map(J => J && v < 65536 && J.BYTES_PER_ELEMENT > 2 ? new Uint16Array(J) : J), position: p, normal: q, uv: F, color: C, pbr: B, lo, hi, middle: c, radius: Math.sqrt(r) };
}
// A generator: it stops after every piece, so that the page can take a break. Wants inflated bytes; lean: levels finer than this many metres are left out, with the corners only they have. -> { err, ...what else the model has to say, layers: [as above] }
export function* unpack(b, lean = 0) {
  const e = 4 + new DataView(b.buffer, b.byteOffset).getUint32(0, true), H = JSON.parse(new TextDecoder().decode(b.subarray(4, e))); let o = e; const S = H.rows.map(n => b.subarray(o, o += n)), M = yield* pieces(H, S), num = new Uint32Array(M.nw), { rows, n, lo, step, tint, pic, pal, layers: ms, ...rest } = H, layers = []; let from = H.err.length - 1; while (from > 0 && H.err[from] > lean) from--;
  for (const m of ms) { if (m.far || !from || m.k === 'col') layers.push(lists(m, H, M, num, from)); yield; } return { ...rest, err: H.err.slice(from), layers };
}
export async function inflate(b) { // a file, as a blob -> its bytes. A server may already have unpacked it
  const h = new Uint8Array(await b.slice(0, 2).arrayBuffer()), s = b.stream(); return new Uint8Array(await new Response(h[0] === 31 && h[1] === 139 ? s.pipeThrough(new DecompressionStream('gzip')) : s).arrayBuffer());
}

// ---- this file as a worker of js/models.js: a file comes in, what unpack() gives goes out, or null ----
export const worker = () => new Worker(import.meta.url, { type: 'module' });
if (globalThis.WorkerGlobalScope) onmessage = async ({ data: [file, lean] }) => {
  let r = null; try { const job = unpack(await inflate(file), lean); do r = job.next(); while (!r.done); r = r.value; } catch { r = null; } // the page tries it itself then, and says what is wrong
  postMessage(r, r ? r.layers.flatMap(l => [l.position, l.normal, l.uv, l.color, l.pbr, ...l.levels.filter(Boolean)].map(a => a.buffer)) : []); // handed over, not copied
};
