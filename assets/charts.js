/* Small SVG chart helpers. Colours come from CSS classes (s-base, s-zero, s-ours, s-acc). */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function txt(parent, x, y, s, attrs) {
    const t = el('text', Object.assign({ x, y }, attrs || {}), parent);
    t.textContent = s; return t;
  }
  function scale(d0, d1, r0, r1, log) {
    if (log) { const a = Math.log10(d0), b = Math.log10(d1); return v => r0 + (Math.log10(v) - a) / (b - a) * (r1 - r0); }
    return v => r0 + (v - d0) / (d1 - d0) * (r1 - r0);
  }
  function fmtPow(v) {
    if (v >= 1e4) return '10^' + Math.round(Math.log10(v));
    return String(v);
  }
  function frame(host, opt) {
    host.innerHTML = '';
    const W = opt.W || 640, H = opt.H || 300, m = Object.assign({ l: 58, r: 18, t: 16, b: 46 }, opt.m || {});
    const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, role: 'presentation' }, host);
    const x = opt.xband ? null : scale(opt.x[0], opt.x[1], m.l, W - m.r, opt.xlog);
    const y = scale(opt.y[0], opt.y[1], H - m.b, m.t, opt.ylog);
    const g = el('g', { class: 'grid' }, svg);
    opt.yTicks.forEach(v => {
      const yy = y(v);
      el('line', { x1: m.l, x2: W - m.r, y1: yy, y2: yy }, g);
      txt(svg, m.l - 8, yy + 4, opt.yFmt ? opt.yFmt(v) : fmtPow(v), { 'text-anchor': 'end' });
    });
    el('line', { class: 'axis', x1: m.l, x2: W - m.r, y1: H - m.b, y2: H - m.b }, svg);
    if (opt.xTicks && x) opt.xTicks.forEach(v => txt(svg, x(v), H - m.b + 18, opt.xFmt ? opt.xFmt(v) : String(v), { 'text-anchor': 'middle' }));
    if (opt.xLabel) txt(svg, (m.l + W - m.r) / 2, H - 6, opt.xLabel, { 'text-anchor': 'middle' });
    if (opt.yLabel) { const cy = (m.t + H - m.b) / 2; txt(svg, 14, cy, opt.yLabel, { 'text-anchor': 'middle', transform: `rotate(-90 14 ${cy})` }); }
    return { svg, x, y, W, H, m };
  }
  function lines(host, opt) {
    const f = frame(host, opt);
    if (opt.ref != null) el('line', { class: 'ref', x1: f.m.l, x2: f.W - f.m.r, y1: f.y(opt.ref), y2: f.y(opt.ref) }, f.svg);
    if (opt.refLabel) txt(f.svg, f.W - f.m.r - 4, f.y(opt.ref) - 6, opt.refLabel, { 'text-anchor': 'end' });
    opt.series.forEach(s => {
      const d = s.pts.map((p, i) => (i ? 'L' : 'M') + f.x(p[0]).toFixed(1) + ' ' + f.y(p[1]).toFixed(1)).join(' ');
      const st = s.op ? `opacity:${s.op}` : '';
      el('path', { d, class: 'line ' + s.cls + (s.dash ? ' dash' : ''), style: st }, f.svg);
      s.pts.forEach(p => el('circle', { cx: f.x(p[0]), cy: f.y(p[1]), r: 3.8, class: s.cls, style: st }, f.svg));
      if (s.endLabel) { const p = s.pts[s.pts.length - 1]; txt(f.svg, f.x(p[0]) - 6, f.y(p[1]) - 10, s.endLabel, { 'text-anchor': 'end', class: 't-strong' }); }
    });
    return f;
  }
  function bars(host, opt) {
    const f = frame(host, Object.assign({ xband: true }, opt));
    const n = opt.groups.length, k = opt.series.length;
    const span = (f.W - f.m.l - f.m.r) / n, gap = span * 0.24, bw = (span - gap) / k;
    const base = opt.ylog ? opt.y[0] : 0;
    opt.groups.forEach((gname, i) => {
      const x0 = f.m.l + i * span + gap / 2;
      txt(f.svg, f.m.l + i * span + span / 2, f.H - f.m.b + 18, gname, { 'text-anchor': 'middle' });
      opt.series.forEach((s, j) => {
        const v = s.vals[i], top = f.y(Math.max(v, base)), bot = f.y(base);
        el('rect', { x: x0 + j * bw + 1, y: top, width: Math.max(bw - 2, 1), height: Math.max(bot - top, 0.5), class: s.cls, rx: 2 }, f.svg);
        if (opt.labelFmt) txt(f.svg, x0 + j * bw + bw / 2, top - 5, opt.labelFmt(v), { 'text-anchor': 'middle', style: 'font-size:11px' });
      });
    });
    return f;
  }
  window.AeraCharts = { lines, bars };
})();
