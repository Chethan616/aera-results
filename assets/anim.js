/* Presentation animations for the AERA results site.
   Every component shows its finished state at rest and plays when it scrolls into view or a button is pressed.
   With prefers-reduced-motion, components jump straight to the finished state. */
(function () {
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  const fmt = n => Math.round(n).toLocaleString('en-US');
  const NS = 'http://www.w3.org/2000/svg';
  function sv(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
  function onView(el, fn) {
    if (!('IntersectionObserver' in window)) return;
    const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { io.disconnect(); fn(); } }), { threshold: 0.35 });
    io.observe(el);
  }
  function tween(ms, step, done) {
    if (reduce) { step(1); if (done) done(); return () => {}; }
    let t0 = null, stop = false;
    function f(t) { if (stop) return; if (t0 === null) t0 = t; const p = Math.min(1, (t - t0) / ms); step(p); if (p < 1) requestAnimationFrame(f); else if (done) done(); }
    requestAnimationFrame(f);
    return () => { stop = true; };
  }
  const ease = p => 1 - Math.pow(1 - p, 3);
  function shuffle(n, seed) { const a = [...Array(n).keys()]; let s = seed || 7; for (let i = n - 1; i > 0; i--) { s = (s * 9301 + 49297) % 233280; const j = Math.floor(s / 233280 * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }

  // ------------------------------------------------------------------ count-up numbers
  document.querySelectorAll('[data-count]').forEach(el => {
    const target = parseFloat(el.dataset.count), dec = parseInt(el.dataset.dec || '0', 10), suf = el.dataset.suffix || '';
    const show = v => { el.textContent = (dec ? v.toFixed(dec) : fmt(v)) + suf; };
    show(target);
    onView(el, () => tween(parseInt(el.dataset.dur || '1400', 10), p => show(target * ease(p))));
  });

  // ------------------------------------------------------------------ 1,024 parts -> 1,048,576 comparisons
  document.querySelectorAll('[data-anim="grid1024"]').forEach(root => {
    const img = root.querySelector('canvas.img'), mat = root.querySelector('canvas.mat');
    const counter = root.querySelector('.counter'), btn = root.querySelector('button');
    const ci = img.getContext('2d'), cm = mat.getContext('2d');
    const N = 32, C = img.width / N;
    // a hand-written-looking "3" as the image content
    const off = document.createElement('canvas'); off.width = off.height = N;
    const oc = off.getContext('2d'); oc.fillStyle = '#000'; oc.font = 'bold 30px Georgia, serif'; oc.textAlign = 'center'; oc.textBaseline = 'middle'; oc.fillText('3', 16, 17);
    const alpha = oc.getImageData(0, 0, N, N).data;
    const inten = i => alpha[i * 4 + 3] / 255;
    const ink = css('--ink'), soft = css('--soft'), acc = css('--accent'), ours = css('--ours');
    function drawImage(cur) {
      ci.clearRect(0, 0, img.width, img.height);
      for (let i = 0; i < N * N; i++) {
        const x = (i % N) * C, y = Math.floor(i / N) * C, v = inten(i);
        ci.fillStyle = v > 0.05 ? ink : soft; ci.globalAlpha = v > 0.05 ? 0.25 + 0.75 * v : 1;
        ci.fillRect(x + 0.5, y + 0.5, C - 1, C - 1);
      }
      ci.globalAlpha = 1;
      if (cur >= 0 && cur < N * N) {
        const cx = (cur % N) * C + C / 2, cy = Math.floor(cur / N) * C + C / 2;
        ci.strokeStyle = acc; ci.globalAlpha = 0.07; ci.lineWidth = 1;
        ci.beginPath();
        for (let j = 0; j < N * N; j += 1) { ci.moveTo(cx, cy); ci.lineTo((j % N) * C + C / 2, Math.floor(j / N) * C + C / 2); }
        ci.stroke(); ci.globalAlpha = 1;
        ci.fillStyle = ours; ci.fillRect((cur % N) * C, Math.floor(cur / N) * C, C, C);
      }
    }
    function drawMatrix(rows) {
      const M = mat.width;
      cm.fillStyle = soft; cm.fillRect(0, 0, M, M);
      cm.fillStyle = acc;
      const px = Math.floor(rows / (N * N) * M);
      cm.globalAlpha = 0.85; cm.fillRect(0, 0, M, px); cm.globalAlpha = 1;
      if (rows > 0 && rows < N * N) { cm.fillStyle = ours; cm.fillRect(0, px, M, 2); }
    }
    let stop = () => {};
    function finish() { drawImage(-1); drawMatrix(N * N); counter.textContent = fmt(N * N * N * N); }
    function play() {
      stop();
      stop = tween(6500, p => {
        const k = Math.min(N * N, Math.floor(p * N * N));
        drawImage(k < N * N ? k : -1); drawMatrix(k); counter.textContent = fmt(k * N * N);
      }, finish);
    }
    finish();
    btn.addEventListener('click', play);
    onView(root, play);
  });

  // ------------------------------------------------------------------ how the work grows
  document.querySelectorAll('[data-anim="quad"]').forEach(root => {
    const sizes = [256, 1024, 4096, 16384, 65536, 262144];
    const names = ['a short sentence', 'one image in our tests', 'a long article', 'a long document', 'a short book', 'a very long chat history'];
    const input = root.querySelector('input'), out = k => root.querySelector('[data-out="' + k + '"]');
    const bar = root.querySelector('.qbar i');
    function time(n) {
      const s = n * n / 1e9;
      if (s < 1e-3) return (s * 1e6).toFixed(0) + ' microseconds';
      if (s < 1) return (s * 1e3).toFixed(s < 0.01 ? 1 : 0) + ' milliseconds';
      return s.toFixed(s < 10 ? 1 : 0) + ' seconds';
    }
    function upd() {
      const i = parseInt(input.value, 10), n = sizes[i];
      out('n').textContent = fmt(n); out('what').textContent = names[i];
      out('c').textContent = fmt(n * n); out('t').textContent = time(n);
      out('x').textContent = i ? '4× the work of the size before it, for 4× the input' : 'the smallest size here';
      const frac = Math.log10(n * n) / Math.log10(262144 * 262144);
      bar.style.width = (frac * 100).toFixed(1) + '%';
    }
    input.addEventListener('input', upd); upd();
  });

  // ------------------------------------------------------------------ skip vs average vs AERA
  document.querySelectorAll('[data-anim="shortcut"]').forEach(root => {
    const svg = root.querySelector('svg'), res = root.querySelector('.res'), btns = root.querySelectorAll('[data-mode]');
    const G = 16, star = 11;
    const guess = [0.35, 0.5, 0.9, 0.4, 0.3, 0.8, 0.45, 0.3, 0.25, 0.85, 0.4, 0.3, 0.35, 0.2, 0.45, 0.3];
    const unsure = [0.15, 0.2, 0.55, 0.12, 0.1, 0.6, 0.18, 0.1, 0.12, 0.3, 0.15, 0.95, 0.1, 0.08, 0.2, 0.12];
    const W = 640, gw = 64, gh = 70, gap = 12, x0 = 20, y0 = 14;
    const groups = [];
    for (let g = 0; g < G; g++) {
      const col = g % 8, row = Math.floor(g / 8);
      const x = x0 + col * (gw + gap), y = y0 + row * (gh + 46);
      const box = sv('rect', { x, y, width: gw, height: gh, rx: 8, class: 'grp', fill: '#FFFFFF', stroke: '#DDE6E2', 'stroke-width': 1.5 }, svg);
      for (let k = 0; k < 8; k++) {
        const isStar = g === star && k === 5;
        sv('circle', { cx: x + 14 + (k % 4) * 12, cy: y + 24 + Math.floor(k / 4) * 20, r: isStar ? 5.5 : 3.5, class: isStar ? 'item star' : 'item', fill: isStar ? '#D2462A' : '#8A9B96' }, svg);
      }
      const track = sv('rect', { x, y: y + gh + 8, width: gw, height: 6, rx: 3, class: 'trk', fill: '#EAF0EE' }, svg);
      const fill = sv('rect', { x, y: y + gh + 8, width: 0, height: 6, rx: 3, class: 'fil', fill: '#C2922F' }, svg);
      groups.push({ box, fill });
    }
    const legend = sv('text', { x: W / 2, y: 2 * (gh + 46) + y0 + 6, 'text-anchor': 'middle' }, svg);
    svg.setAttribute('viewBox', `0 0 ${W} ${2 * (gh + 46) + y0 + 14}`);
    const MODES = {
      skip: { bar: guess, label: 'Bar: how important each group looks from a quick guess', read: order(guess).slice(0, 3),
        cls: 'bad', text: '<b>Answer changed, and nobody knows.</b> The shortcut read the 3 groups that looked most important. The key item was in a group that looked ordinary, so it was skipped.' },
      avg: { bar: guess, label: 'Bar: how important each group looks from a quick guess', read: order(guess).slice(0, 3),
        cls: 'warn', text: '<b>Answer close, but how close is unknown.</b> Same 3 groups read. The others are filled in with their average, which hides the one key item.' },
      aera: { bar: unsure, label: 'Bar: how unsure the group summary is', read: order(unsure).slice(0, 3),
        cls: 'good', text: '<b>Within the limit, guaranteed.</b> Also only 3 groups read, but AERA reads the groups its summaries are least sure about. The group with the key item is one of them.' },
      messy: { bar: unsure.map(() => 0.9), label: 'Bar: how unsure the group summary is (messy data: unsure everywhere)', read: [...Array(G).keys()],
        cls: 'warn', text: '<b>Exact answer, by the full calculation.</b> On messy data no summary is precise enough, so AERA reads every group. Slower, but never wrong.' }
    };
    function order(a) { return [...a.keys()].sort((i, j) => a[j] - a[i]); }
    let timers = [];
    function show(mode, animate) {
      timers.forEach(clearTimeout); timers = [];
      const m = MODES[mode];
      btns.forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === mode ? 'true' : 'false'));
      legend.textContent = m.label;
      groups.forEach((g, i) => { g.box.classList.remove('read'); g.fill.setAttribute('width', (m.bar[i] * gw).toFixed(1)); });
      res.className = 'res'; res.innerHTML = '<span class="muted">Reading groups…</span>';
      const fin = () => { res.className = 'res ' + m.cls; res.innerHTML = m.text; };
      if (!animate || reduce) { m.read.forEach(i => groups[i].box.classList.add('read')); fin(); return; }
      const step = mode === 'messy' ? 110 : 450;
      m.read.forEach((i, k) => timers.push(setTimeout(() => groups[i].box.classList.add('read'), 400 + k * step)));
      timers.push(setTimeout(fin, 600 + m.read.length * step));
    }
    btns.forEach(b => b.addEventListener('click', () => show(b.dataset.mode, true)));
    show('aera', false);
    onView(root, () => show('skip', true));
  });

  // ------------------------------------------------------------------ 15,000 proved predictions
  document.querySelectorAll('[data-anim="dots"]').forEach(root => {
    const cv = root.querySelector('canvas'), cx = cv.getContext('2d');
    const cols = parseInt(root.dataset.cols, 10), rows = parseInt(root.dataset.rows, 10), n = cols * rows;
    const s = cv.width / cols, good = css('--good'), soft = css('--line');
    const order = shuffle(n, 11);
    function draw(k) {
      cx.clearRect(0, 0, cv.width, cv.height);
      for (let i = 0; i < n; i++) { cx.fillStyle = soft; cx.fillRect((i % cols) * s + 0.5, Math.floor(i / cols) * s + 0.5, s - 1, s - 1); }
      cx.fillStyle = good;
      for (let j = 0; j < k; j++) { const i = order[j]; cx.fillRect((i % cols) * s + 0.5, Math.floor(i / cols) * s + 0.5, s - 1, s - 1); }
    }
    draw(n);
    const play = () => tween(3000, p => draw(Math.floor(n * p)));
    onView(root, play);
    const b = root.querySelector('button'); if (b) b.addEventListener('click', play);
  });

  // ------------------------------------------------------------------ weather-forecast analogy
  document.querySelectorAll('[data-anim="forecast"]').forEach(root => {
    const svg = root.querySelector('svg'), W = 640, l = 150, r = 20, lo = -10, hi = 50;
    const X = v => l + (v - lo) / (hi - lo) * (W - l - r);
    svg.setAttribute('viewBox', `0 0 ${W} 200`);
    for (let v = -10; v <= 50; v += 10) { sv('line', { x1: X(v), x2: X(v), y1: 20, y2: 160, class: 'gridl', stroke: '#EAF0EE' }, svg); const t = sv('text', { x: X(v), y: 180, 'text-anchor': 'middle' }, svg); t.textContent = v + ' °C'; }
    const rows = [{ y: 55, half: 30, cls: 'fz', name: 'Older error limit', lab: '20 °C, give or take 30' }, { y: 115, half: 1, cls: 'fo', name: 'AERA', lab: '20 °C, give or take 1' }];
    const bars = rows.map(rw => {
      const t = sv('text', { x: 10, y: rw.y + 5, class: 't-strong' }, svg); t.textContent = rw.name;
      const b = sv('rect', { x: X(20), y: rw.y - 9, width: 0, height: 18, rx: 9, class: rw.cls, fill: rw.cls === 'fo' ? '#D2462A' : '#C2922F' }, svg);
      const lab = sv('text', { x: X(lo) + 2, y: rw.y - 16, 'text-anchor': 'start' }, svg); lab.textContent = rw.lab;
      return { b, rw };
    });
    sv('line', { x1: X(20.6), x2: X(20.6), y1: 30, y2: 150, class: 'truth', stroke: '#16231F', 'stroke-width': 2 }, svg);
    const tt = sv('text', { x: X(20.6) + 6, y: 150, class: 't-strong' }, svg); tt.textContent = 'real: 20.6 °C';
    function draw(p) { bars.forEach(({ b, rw }) => { const a = Math.max(lo, 20 - rw.half * p), z = Math.min(hi, 20 + rw.half * p); b.setAttribute('x', X(a)); b.setAttribute('width', Math.max(X(z) - X(a), 2)); }); }
    draw(1);
    onView(root, () => tween(1400, p => draw(ease(p))));
  });

  // ------------------------------------------------------------------ groups read before / after training
  document.querySelectorAll('[data-anim="groups"]').forEach(root => {
    root.querySelectorAll('.ggrid').forEach(gr => {
      const k = parseInt(gr.dataset.read, 10), cells = [];
      for (let i = 0; i < 64; i++) { const c = document.createElement('i'); gr.appendChild(c); cells.push(c); }
      const order = shuffle(64, k + 3);
      const draw = m => cells.forEach((c, i) => c.classList.toggle('on', order.indexOf(i) < m));
      draw(k);
      gr._play = () => tween(1800, p => draw(Math.round(k * p)));
    });
    const play = () => root.querySelectorAll('.ggrid').forEach(g => g._play());
    onView(root, play);
    const b = root.querySelector('button'); if (b) b.addEventListener('click', play);
  });

  // ------------------------------------------------------------------ changed predictions out of 1,000
  document.querySelectorAll('[data-anim="flips"]').forEach(root => {
    const data = { 1: [120, 46, 46], 2: [48, 20, 15], 4: [20, 11, 5] };
    const panels = [...root.querySelectorAll('.fpanel')], btns = root.querySelectorAll('[data-budget]');
    const cols = 40, rows = 25, n = cols * rows, bad = css('--bad'), soft = css('--line');
    const orders = panels.map((_, i) => shuffle(n, 5 + i * 17));
    function draw(panel, k, order) {
      const cv = panel.querySelector('canvas'), cx = cv.getContext('2d'), s = cv.width / cols;
      cx.clearRect(0, 0, cv.width, cv.height);
      for (let i = 0; i < n; i++) { cx.fillStyle = soft; cx.beginPath(); cx.arc((i % cols) * s + s / 2, Math.floor(i / cols) * s + s / 2, s * 0.36, 0, 7); cx.fill(); }
      cx.fillStyle = bad;
      for (let j = 0; j < k; j++) { const i = order[j]; cx.beginPath(); cx.arc((i % cols) * s + s / 2, Math.floor(i / cols) * s + s / 2, s * 0.42, 0, 7); cx.fill(); }
    }
    let stops = [];
    function show(b, animate) {
      stops.forEach(f => f()); stops = [];
      btns.forEach(x => x.setAttribute('aria-pressed', x.dataset.budget === String(b) ? 'true' : 'false'));
      panels.forEach((p, i) => {
        const k = data[b][i]; p.querySelector('.fnum').textContent = k + ' of 1,000';
        if (!animate) { draw(p, k, orders[i]); return; }
        stops.push(tween(1500, q => draw(p, Math.round(k * q), orders[i])));
      });
    }
    btns.forEach(x => x.addEventListener('click', () => show(x.dataset.budget, true)));
    show(1, false);
    onView(root, () => show(1, true));
  });

  // ------------------------------------------------------------------ race
  document.querySelectorAll('[data-anim="race"]').forEach(root => {
    const lanes = root.querySelectorAll('.lane i'), labs = root.querySelectorAll('.lane b'), btns = root.querySelectorAll('[data-speed]');
    const start = root.querySelector('.go'), res = root.querySelector('.res');
    let speed = 6.41, stop = () => {};
    const FULL = 4000;
    function finishText() {
      res.innerHTML = speed >= 1 ? `<b>AERA finished ${speed}× faster</b>, with the same guaranteed error limit.`
        : `<b>Full attention won this one.</b> Random data has no structure, so AERA reads everything. It is ${(1 / speed).toFixed(2)}× slower, but its answer is still within the limit.`;
      res.className = 'res ' + (speed >= 1 ? 'good' : 'warn');
    }
    function setDone() { lanes.forEach(l => l.style.width = '100%'); labs[0].textContent = 'done'; labs[1].textContent = 'done'; finishText(); }
    function run() {
      stop(); res.className = 'res'; res.innerHTML = '<span class="muted">Racing…</span>';
      const tA = FULL / speed;
      const total = Math.max(FULL, tA);
      stop = tween(total, p => {
        const ms = p * total;
        lanes[0].style.width = Math.min(100, ms / FULL * 100) + '%';
        lanes[1].style.width = Math.min(100, ms / tA * 100) + '%';
        labs[0].textContent = ms >= FULL ? 'done' : ''; labs[1].textContent = ms >= tA ? 'done' : '';
      }, finishText);
    }
    btns.forEach(b => b.addEventListener('click', () => { speed = parseFloat(b.dataset.speed); btns.forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false')); run(); }));
    start.addEventListener('click', run);
    setDone();
    onView(root, run);
  });

  // ------------------------------------------------------------------ chart entrance (bars grow, lines draw)
  document.querySelectorAll('figure .chart').forEach(ch => onView(ch, () => { if (!reduce) ch.classList.add('play'); }));

  // ------------------------------------------------------------------ arrow keys move between pages, like slides
  document.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    const tag = (e.target.tagName || '').toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
    const pager = document.querySelector('.pager');
    let link = null;
    if (e.key === 'ArrowRight') link = pager ? pager.querySelector('a.next') : document.querySelector('a.start');
    if (e.key === 'ArrowLeft' && pager) { const a = pager.querySelector('a:not(.next)'); link = a; }
    if (link) { e.preventDefault(); location.href = link.getAttribute('href'); }
  });
})();
