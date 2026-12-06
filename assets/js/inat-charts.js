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
