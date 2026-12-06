// Draws the Mount Pleasant growth curve and the small curves on the place tiles
// from the numbers in #inat-series (written by scripts/fetch_inat.py).
{
  const data = JSON.parse(document.getElementById('inat-series').textContent);
  const NS = 'http://www.w3.org/2000/svg';
  const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const fmt = n => n.toLocaleString('en-US');
  const day = s => { const [y, m, d] = s.split('-').map(Number); return new Date(y, m - 1, d); };
  const monthName = s => { const d = day(s); return MONTHS[d.getMonth()] + ' ' + d.getFullYear(); };
  const niceMax = v => { const step = v > 1000 ? 500 : v > 400 ? 200 : 100; return Math.ceil(v / step) * step; };

  const el = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };

  // ---- Growth curve -------------------------------------------------------
  const box = document.getElementById('growth');
  const pts = data.growth.map(([d, n]) => ({ d, t: day(d).getTime(), n }));
  let active = pts.length - 1;
  let geom = null;

  const tip = document.createElement('div');
  tip.className = 'growth__tip';
  tip.setAttribute('aria-hidden', 'true');
  const tipValue = document.createElement('strong');
  const tipLabel = document.createElement('span');
  tip.append(tipValue, tipLabel);

  function drawGrowth() {
    const W = box.clientWidth, H = box.clientHeight;
    if (!W || !H) return;
    const narrow = W < 520;
    const m = { t: 14, r: narrow ? 44 : 56, b: 28, l: narrow ? 40 : 48 };
    const t0 = pts[0].t, t1 = pts[pts.length - 1].t;
    const yMax = niceMax(pts[pts.length - 1].n);
    const x = t => m.l + (t - t0) / (t1 - t0) * (W - m.l - m.r);
    const y = n => H - m.b - n / yMax * (H - m.t - m.b);

    const svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` });
    const grid = el('g', { class: 'axis' }, svg);
    const yStep = yMax / (narrow ? 2 : 4);
    for (let v = 0; v <= yMax; v += yStep) {
      el('line', { x1: m.l, x2: W - m.r, y1: y(v), y2: y(v), class: v === 0 ? 'base' : 'grid' }, grid);
      const lab = el('text', { x: m.l - 8, y: y(v), 'text-anchor': 'end', 'dominant-baseline': 'middle' }, grid);
      lab.textContent = v >= 10000 ? (v / 1000) + 'K' : fmt(v);
    }
    const y0 = day(pts[0].d).getFullYear() + 1, y1 = day(pts[pts.length - 1].d).getFullYear();
    const every = Math.ceil((y1 - y0 + 1) / (narrow ? 3 : 9));
    for (let yr = y0; yr <= y1; yr += every) {
      const tx = x(new Date(yr, 0, 1).getTime());
      el('line', { x1: tx, x2: tx, y1: H - m.b, y2: H - m.b + 4, class: 'base' }, grid);
      const lab = el('text', { x: tx, y: H - m.b + 18, 'text-anchor': 'middle' }, grid);
      lab.textContent = yr;
    }

    const line = pts.map((p, i) => (i ? 'L' : 'M') + x(p.t).toFixed(1) + ' ' + y(p.n).toFixed(1)).join('');
    el('path', { d: `${line}L${x(t1)} ${y(0)}L${x(t0)} ${y(0)}Z`, class: 'area' }, svg);
    el('path', { d: line, class: 'line' }, svg);

    const last = pts[pts.length - 1];
    el('circle', { cx: x(last.t), cy: y(last.n), r: 4.5, class: 'dot' }, svg);
    const end = el('text', { x: x(last.t) + 10, y: y(last.n), 'dominant-baseline': 'middle', class: 'endlabel' }, svg);
    end.textContent = fmt(last.n);

    const hover = el('g', { class: 'hover' }, svg);
    const hair = el('line', { y1: m.t, y2: H - m.b, class: 'hair' }, hover);
    const hdot = el('circle', { r: 4.5, class: 'dot' }, hover);

    box.replaceChildren(svg, tip);
    geom = { x, y, hover, hair, hdot, m, W };
  }

  function show(i) {
    if (!geom) return;
    active = Math.max(0, Math.min(pts.length - 1, i));
    const p = pts[active], px = geom.x(p.t), py = geom.y(p.n);
    geom.hair.setAttribute('x1', px); geom.hair.setAttribute('x2', px);
    geom.hdot.setAttribute('cx', px); geom.hdot.setAttribute('cy', py);
    geom.hover.style.opacity = 1;
    tipValue.textContent = fmt(p.n) + ' species';
    tipLabel.textContent = 'by the end of ' + monthName(p.d);
    if (active === pts.length - 1) tipLabel.textContent = 'as of ' + monthName(p.d);
    tip.style.opacity = 1;
    const tw = tip.offsetWidth;
    const left = px + 12 + tw > geom.W ? px - 12 - tw : px + 12;
    tip.style.transform = `translate(${left}px, ${Math.max(0, py - 54)}px)`;
  }
  function hide() {
    if (!geom) return;
    geom.hover.style.opacity = 0;
    tip.style.opacity = 0;
  }
  function nearest(clientX) {
    const r = box.getBoundingClientRect();
    const px = clientX - r.left;
    let best = 0, bd = Infinity;
    pts.forEach((p, i) => { const d = Math.abs(geom.x(p.t) - px); if (d < bd) { bd = d; best = i; } });
    return best;
  }

  box.addEventListener('pointermove', e => show(nearest(e.clientX)));
  box.addEventListener('pointerleave', hide);
  box.addEventListener('focus', () => show(active));
  box.addEventListener('blur', hide);
  box.addEventListener('keydown', e => {
    const k = { ArrowLeft: -1, ArrowRight: 1, Home: -Infinity, End: Infinity }[e.key];
    if (k === undefined) return;
    e.preventDefault();
    show(k === -Infinity ? 0 : k === Infinity ? pts.length - 1 : active + k);
  });

  const growthObserver = new ResizeObserver(() => { drawGrowth(); hide(); });
  growthObserver.observe(box);

  // ---- What's out when: weeks x groups heat strip --------------------------
  const pbox = document.getElementById('pheno');
  if (pbox && data.pheno) {
    const rows = data.pheno.map(r => {
      // 3-week rolling average, wrapping around the new year, then scaled to the row's peak.
      const w = r.weeks, n = w.length;
      const smooth = w.map((_, i) => (w[(i + n - 1) % n] + w[i] + w[(i + 1) % n]) / 3);
      const peak = Math.max(...smooth) || 1;
      return { label: r.label, raw: w, level: smooth.map(v => v / peak) };
    });
    const weekStart = i => new Date(2025, 0, 1 + 7 * i);
    const weekLabel = i => {
      const a = weekStart(i), b = new Date(2025, 0, 7 + 7 * i);
      return MONTHS[a.getMonth()] + ' ' + a.getDate() + '–' + (a.getMonth() === b.getMonth() ? '' : MONTHS[b.getMonth()] + ' ') + b.getDate();
    };
    let cell = null, pg = null;
    const ptip = document.createElement('div');
    ptip.className = 'growth__tip';
    ptip.setAttribute('aria-hidden', 'true');
    const ptV = document.createElement('strong'), ptL = document.createElement('span');
    ptip.append(ptV, ptL);

    function drawPheno() {
      const W = pbox.clientWidth;
      if (!W) return;
      const narrow = W < 560;
      const lab = narrow ? 112 : 150, top = 20, gap = narrow ? 1 : 2;
      const rh = narrow ? 20 : 24;
      const cw = (W - lab) / 52;
      const H = top + rows.length * (rh + gap);
      pbox.style.height = H + 'px';
      const svg = el('svg', { width: W, height: H, viewBox: `0 0 ${W} ${H}` });
      const ax = el('g', { class: 'axis' }, svg);
      MONTHS.forEach((m, i) => {
        const doy = (new Date(2025, i, 1) - new Date(2025, 0, 1)) / 864e5;
        const x = lab + doy / 7 * cw;
        if (narrow && i % 3) return;
        const t = el('text', { x, y: 12 }, ax);
        t.textContent = m;
      });
      rows.forEach((r, ri) => {
        const y = top + ri * (rh + gap);
        const t = el('text', { x: lab - 10, y: y + rh / 2, 'text-anchor': 'end', 'dominant-baseline': 'middle', class: 'rowlabel' }, ax);
        t.textContent = narrow ? r.label.replace('Bees, wasps & ants', 'Bees & wasps').replace('Butterflies & moths', 'Moths, butterflies').replace('Plants in flower', 'In flower') : r.label;
        const g = el('g', {}, svg);
        r.level.forEach((v, wi) => {
          el('rect', { x: lab + wi * cw + gap / 2, y, width: Math.max(1, cw - gap), height: rh, rx: narrow ? 1 : 2,
                       class: 'cell', 'fill-opacity': (0.07 + 0.93 * v).toFixed(3) }, g);
        });
      });
      const hl = el('rect', { class: 'cellhl', width: Math.max(1, cw - gap) + 2, height: rh + 2, rx: 3 }, svg);
      pbox.replaceChildren(svg, ptip);
      pg = { lab, top, gap, rh, cw, W, hl };
    }

    function showCell(ri, wi) {
      if (!pg) return;
      ri = Math.max(0, Math.min(rows.length - 1, ri));
      wi = (wi + 52) % 52;
      cell = [ri, wi];
      const x = pg.lab + wi * pg.cw + pg.gap / 2, y = pg.top + ri * (pg.rh + pg.gap);
      pg.hl.setAttribute('x', x - 1); pg.hl.setAttribute('y', y - 1);
      pg.hl.style.opacity = 1;
      const n = rows[ri].raw[wi];
      ptV.textContent = fmt(n) + (n === 1 ? ' observation' : ' observations');
      ptL.textContent = rows[ri].label + ', ' + weekLabel(wi);
      ptip.style.opacity = 1;
      const tw = ptip.offsetWidth;
      const left = x + pg.cw + 8 + tw > pg.W ? x - 8 - tw : x + pg.cw + 8;
      ptip.style.transform = `translate(${left}px, ${Math.max(0, y - 46)}px)`;
    }
    function hideCell() { if (pg) { pg.hl.style.opacity = 0; ptip.style.opacity = 0; } }

    pbox.addEventListener('pointermove', e => {
      const r = pbox.getBoundingClientRect();
      const px = e.clientX - r.left, py = e.clientY - r.top;
      if (px < pg.lab || py < pg.top) return hideCell();
      showCell(Math.floor((py - pg.top) / (pg.rh + pg.gap)), Math.floor((px - pg.lab) / pg.cw));
    });
    pbox.addEventListener('pointerleave', hideCell);
    pbox.addEventListener('focus', () => showCell(...(cell || [0, 26])));
    pbox.addEventListener('blur', hideCell);
    pbox.addEventListener('keydown', e => {
      const d = { ArrowLeft: [0, -1], ArrowRight: [0, 1], ArrowUp: [-1, 0], ArrowDown: [1, 0] }[e.key];
      if (!d) return;
      e.preventDefault();
      const [ri, wi] = cell || [0, 26];
      showCell(ri + d[0], wi + d[1]);
    });
    const phenoObserver = new ResizeObserver(() => { drawPheno(); hideCell(); });
    phenoObserver.observe(pbox);
  }

  // ---- Sparklines on the place tiles --------------------------------------
  const sparks = [...document.querySelectorAll('svg.spark')];
  function drawSparks() {
    for (const s of sparks) {
      const series = data.sparks[Number(s.dataset.series)] || [];
      const W = s.clientWidth, H = s.clientHeight, pad = 5;
      if (!W || series.length < 2) continue;
      const t = series.map(([d]) => day(d).getTime());
      const max = series[series.length - 1][1] || 1;
      const x = v => pad + (v - t[0]) / (t[t.length - 1] - t[0]) * (W - 2 * pad);
      const y = n => H - pad - n / max * (H - 2 * pad);
      const line = series.map(([, n], i) => (i ? 'L' : 'M') + x(t[i]).toFixed(1) + ' ' + y(n).toFixed(1)).join('');
      s.setAttribute('viewBox', `0 0 ${W} ${H}`);
      s.replaceChildren();
      el('path', { d: `${line}L${x(t[t.length - 1])} ${H - pad}L${x(t[0])} ${H - pad}Z`, class: 'area' }, s);
      el('path', { d: line, class: 'line' }, s);
      el('circle', { cx: x(t[t.length - 1]), cy: y(max), r: 4, class: 'dot' }, s);
    }
  }
  const sparkObserver = new ResizeObserver(drawSparks);
  sparks.forEach(s => sparkObserver.observe(s));
}
