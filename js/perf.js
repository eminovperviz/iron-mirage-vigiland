// ?perf=1: what the game costs on this device. Loaded only when asked for.
export function perf(G) {
  const el = document.createElement('pre'), gl = G.gfx.renderer.getContext(), ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'), draw = G.frame.bind(G), t0 = performance.now(), Q = [];
  el.style.cssText = 'position:fixed;left:50%;top:0;transform:translateX(-50%);z-index:99;margin:0;padding:4px 10px;font:' + Math.max(12, innerHeight / 54 | 0) + 'px/1.35 monospace;color:#bff5df;background:#000b;pointer-events:none;white-space:pre'; document.body.append(el);
  let n = 0, cpu = 0, gpu = 0, gn = 0, since = t0, bat = null, b0 = 0;
  navigator.getBattery?.().then(b => { bat = b; b0 = b.level; }).catch(() => {});
  G.frame = raw => {
    const a = performance.now(), before = G.gfx.renderer.info.render.frame, q = ext && Q.length < 4 ? gl.createQuery() : null; if (q) gl.beginQuery(ext.TIME_ELAPSED_EXT, q);
    draw(raw); if (q) { gl.endQuery(ext.TIME_ELAPSED_EXT); Q.push(q); } if (G.gfx.renderer.info.render.frame !== before) { n++; cpu += performance.now() - a; }
    while (Q.length && gl.getQueryParameter(Q[0], gl.QUERY_RESULT_AVAILABLE)) { const o = Q.shift(), ms = gl.getQueryParameter(o, gl.QUERY_RESULT) / 1e6; gl.deleteQuery(o); if (ms > .05 && !gl.getParameter(ext.GPU_DISJOINT_EXT)) { gpu += ms; gn++; } }
  };
  const at = n => (performance.getEntriesByName(n)[0]?.startTime / 1000 || 0).toFixed(1), mb = () => (performance.getEntriesByType('resource').reduce((s, e) => s + (e.transferSize || 0), 0) / 1e6).toFixed(1);
  setInterval(() => {
    const now = performance.now(), s = (now - since) / 1000, S = G.gfx.stats || {}, c = G.gfx.renderer.domElement, m = (now - t0) / 60000; since = now;
    el.textContent = `${(n / s).toFixed(0)} fps   cpu ${n ? (cpu / n).toFixed(1) : 0} ms   gpu ${gn ? (gpu / gn).toFixed(1) + ' ms' : '-'}\n${S.calls || 0} draws   ${((S.tris || 0) / 1000).toFixed(0)}k tris   ${c.width}x${c.height}${G.gfx.scale < 1 ? ' x' + G.gfx.scale.toFixed(2) : ''}\n${m.toFixed(1)} min   battery ${bat ? Math.round(bat.level * 100) + '% (' + Math.round((bat.level - b0) * 100) + ')' : '-'}\nmenu after ${at('title')} s   arena after ${at('arena')} s   ${mb()} MB\n${G.set.quality} ${G.fps}   ${navigator.hardwareConcurrency || '?'} cores   ${navigator.deviceMemory || '?'} GB   ${(window.gpu || '?').slice(0, 60)}`;
    n = cpu = gpu = gn = 0;
  }, 1000);
}
