/* js/assistant/charts.js — draws the assistant's show_chart specs and the GI dashboard's cards, no library
   spec: { kind: line|bar|hbar|kpi|table, title, subtitle?, unit?, labels[], series[{name, values[], color?}], columns[], rows[][] }
   provides: renderChart(spec, opts) → HTMLElement · fmtNum(v, unit) · CHART_COLORS
   rules (dataviz skill): categorical hues in fixed order, never by rank · palette checked with validate_palette.js (light, #fff):
   all PASS · one y axis · bars ≤ 24px, 4px rounded data-end, square at the baseline, 2px gaps · 2px lines · end dot r4 + 2px ring ·
   values/labels in text ink, never series colour · hover guide + tooltip on line/bar · every chart can switch to a table */

const CHART_COLORS = ['#00a332', '#0d93d6', '#d97706', '#7c3aed', '#c2255c'];
const CHART_OTHER = '#9aa6a0';          // "other / remaining" rows only — not a categorical slot

function fmtNum(v, unit) {
  if (v == null || v === '' || Number.isNaN(+v)) return v == null ? '–' : String(v);
  const n = +v, u = unit || '';
  if (/บาท|฿|thb/i.test(u) && Math.abs(n) >= 1e6) return (n / 1e6).toLocaleString('th-TH', { maximumFractionDigits: Math.abs(n) < 1e7 ? 2 : 1 }) + ' ล้านบาท';
  const s = Math.abs(n) >= 100 ? Math.round(n).toLocaleString('th-TH') : n.toLocaleString('th-TH', { maximumFractionDigits: 1 });
  return u === '%' ? s + '%' : u ? `${s} ${u}` : s;
}

function _el(tag, cls, html) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
function _esc(s) { return String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]); }
function _nice(max) {          // a round top for the y axis and 4 steps
  if (!(max > 0)) return { top: 1, step: 0.25 };
  const raw = max / 4, mag = 10 ** Math.floor(Math.log10(raw)), f = raw / mag;
  const step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * mag;
  return { top: step * Math.ceil(max / step), step };
}
function _short(v) {
  const a = Math.abs(v);
  return a >= 1e6 ? (v / 1e6).toLocaleString('th-TH', { maximumFractionDigits: 1 }) + 'M'
    : a >= 1e4 ? (v / 1e3).toLocaleString('th-TH', { maximumFractionDigits: 0 }) + 'k' : v.toLocaleString('th-TH');
}
const _col = (ser, k, label) => ser.color || (/^(อื่นๆ|รวมที่เหลือ|other)/i.test(label || '') ? CHART_OTHER : CHART_COLORS[k % CHART_COLORS.length]);

function renderChart(spec, opts = {}) {
  const card = _el('figure', 'cc-card cc-kind-' + spec.kind);      // not 'cc-' + kind: .cc-hbar / .cc-kpi / .cc-table are inner parts
  const head = _el('figcaption', 'cc-head');
  const tt = _el('div', 'cc-ht');
  tt.appendChild(_el('b', 'cc-title', _esc(spec.title)));
  if (spec.subtitle) tt.appendChild(_el('span', 'cc-sub', _esc(spec.subtitle)));
  head.appendChild(tt);
  card.appendChild(head);
  const body = _el('div', 'cc-body');
  card.appendChild(body);
  const draw = () => {
    body.innerHTML = '';
    try { ({ kpi: _kpi, hbar: _hbar, table: _table, line: _xy, bar: _xy, stacked: _xy, donut: _donut, sunburst: _sunburst, heatmap: _heatmap })[spec.kind](body, spec); }
    catch (e) { body.appendChild(_el('p', 'cc-err', 'วาดกราฟไม่ได้: ' + _esc(e.message))); }
  };
  if (!['kpi', 'table'].includes(spec.kind)) {                // table view: values without relying on colour or hover
    const tb = _el('button', 'cc-tab', 'ตาราง');
    tb.type = 'button'; tb.setAttribute('aria-pressed', 'false');
    tb.onclick = () => {
      const on = tb.getAttribute('aria-pressed') !== 'true';
      tb.setAttribute('aria-pressed', String(on)); tb.textContent = on ? 'กราฟ' : 'ตาราง';
      if (!on) return draw();
      body.innerHTML = '';
      _table(body, _asTable(spec));
    };
    head.appendChild(tb);
  }
  draw();
  if (opts.actions) card.appendChild(opts.actions);
  return card;
}

function _kpi(body, s) {
  const vals = (s.series && s.series[0] && s.series[0].values) || [];
  const cmp = s.series && s.series[1];
  const grid = _el('div', 'cc-kpis');
  (s.labels || []).forEach((lab, i) => {
    const t = _el('div', 'cc-kpi');
    t.appendChild(_el('span', 'cc-kpi-k', _esc(lab)));
    t.appendChild(_el('span', 'cc-kpi-v', _esc(fmtNum(vals[i], s.unit))));
    if (cmp && cmp.values[i] != null) t.appendChild(_el('span', 'cc-kpi-c', `${_esc(cmp.name)} ${_esc(fmtNum(cmp.values[i], s.unit))}`));
    grid.appendChild(t);
  });
  body.appendChild(grid);
}

function _hbar(body, s) {
  const many = s.series.length > 1;
  const max = Math.max(1e-9, ...s.series.flatMap(x => x.values.map(v => +v || 0)));
  if (many) body.appendChild(_legend(s.series));
  const list = _el('div', 'cc-hbars');
  s.labels.forEach((lab, i) => {
    const row = _el('div', 'cc-hrow');
    row.title = `${lab}: ` + s.series.map(ser => (many ? ser.name + ' ' : '') + fmtNum(ser.values[i], s.unit)).join(' · ');
    row.appendChild(_el('span', 'cc-hlab', _esc(lab)));
    const bars = _el('span', 'cc-htrack');
    s.series.forEach((ser, k) => {
      const b = _el('i', 'cc-hbar');
      b.style.width = Math.max(0.6, 100 * (+ser.values[i] || 0) / max) + '%';
      b.style.background = _col(ser, k, lab);
      bars.appendChild(b);
    });
    row.appendChild(bars);
    row.appendChild(_el('span', 'cc-hval', s.series.map(ser => _esc(fmtNum(ser.values[i], s.unit))).join(' · ')));
    list.appendChild(row);
  });
  body.appendChild(list);
}

function _table(body, s) {
  const wrap = _el('div', 'cc-tablewrap');
  const t = _el('table', 'cc-table');
  t.innerHTML = '<thead><tr>' + s.columns.map(c => `<th>${_esc(c)}</th>`).join('') + '</tr></thead><tbody>'
    + s.rows.map(r => '<tr>' + r.map(v => `<td class="${typeof v === 'number' ? 'n' : ''}">${_esc(typeof v === 'number' ? fmtNum(v) : v)}</td>`).join('') + '</tr>').join('')
    + '</tbody>';
  wrap.appendChild(t);
  body.appendChild(wrap);
}

function _legend(series) {
  const lg = _el('div', 'cc-legend');
  series.forEach((ser, k) => lg.appendChild(_el('span', '', `<i style="background:${_col(ser, k)}"></i>${_esc(ser.name)}`)));
  return lg;
}

function _asTable(s) {
  const u = s.unit ? ` (${s.unit})` : '';
  if (s.kind === 'donut') { const v = s.series[0].values, t = v.reduce((a, b) => a + (+b || 0), 0) || 1;
    return { columns: ['', 'จำนวน' + u, '%'], rows: s.labels.map((l, i) => [l, v[i], (100 * v[i] / t).toFixed(1) + '%']) }; }
  if (s.kind === 'sunburst') return { columns: ['กลุ่ม', 'ย่อย', 'จำนวน' + u], rows: s.tree.flatMap(p => (p.children || []).map(c => [p.name, c.name, c.value])) };
  if (s.kind === 'heatmap') return { columns: ['', ...s.labels], rows: s.y_labels.map((y, j) => [y, ...s.matrix[j]]) };
  return { columns: ['', ...s.series.map(x => x.name + u)], rows: s.labels.map((l, i) => [l, ...s.series.map(x => x.values[i])]) };
}

/* shared hover box for marks that carry data-tip (donut · sunburst · heatmap) */
function _tips(wrap) {
  const tip = _el('div', 'cc-tip'); tip.hidden = true; wrap.appendChild(tip);
  wrap.addEventListener('pointermove', e => {
    const m = e.target.closest('[data-tip]');
    if (!m) { tip.hidden = true; return; }
    tip.innerHTML = m.dataset.tip; tip.hidden = false;
    const r = wrap.getBoundingClientRect();
    tip.style.left = Math.min(Math.max(0, e.clientX - r.left + 12), r.width - tip.offsetWidth) + 'px';
    tip.style.top = Math.max(0, e.clientY - r.top - tip.offsetHeight - 10) + 'px';
  });
  wrap.addEventListener('pointerleave', () => { tip.hidden = true; });
}
function _mix(hex, t) {          // hex toward white by t (0 = hex, 1 = white)
  const n = parseInt(hex.slice(1), 16), c = [n >> 16, (n >> 8) & 255, n & 255].map(v => Math.round(v + (255 - v) * t));
  return '#' + c.map(v => v.toString(16).padStart(2, '0')).join('');
}
function _arc(cx, cy, r0, r1, a0, a1) {
  const p = (r, a) => [cx + r * Math.sin(a), cy - r * Math.cos(a)];
  const big = a1 - a0 > Math.PI ? 1 : 0, [x0, y0] = p(r1, a0), [x1, y1] = p(r1, a1), [x2, y2] = p(r0, a1), [x3, y3] = p(r0, a0);
  return `M${x0},${y0} A${r1},${r1} 0 ${big} 1 ${x1},${y1} L${x2},${y2} A${r0},${r0} 0 ${big} 0 ${x3},${y3} Z`;
}

/* donut: one whole split into ≤ 6 parts (the rest folds into "รวมที่เหลือ") · total in the middle · legend carries name, value, share */
function _donut(body, s) {
  const isRest = l => /^(อื่นๆ|รวมที่เหลือ|-$|other)/i.test(String(l));
  const all = s.labels.map((l, i) => [l, +s.series[0].values[i] || 0, s.colors && s.colors[i]]).filter(r => r[1] > 0);
  let rows = all.filter(r => !isRest(r[0])).sort((a, b) => b[1] - a[1]);
  let rest = all.filter(r => isRest(r[0]));
  if (rows.length > 5) { rest = rest.concat(rows.slice(5)); rows = rows.slice(0, 5); }       // ≤ 5 named parts + one grey "rest" — hues never repeat
  if (rest.length) rows.push([`รวมที่เหลือ${rest.length > 1 ? ` (${rest.length})` : ''}`, rest.reduce((t, r) => t + r[1], 0), CHART_OTHER]);
  s = Object.assign({}, s, { colors: rows.map(r => r[2]) });
  const tot = rows.reduce((t, r) => t + r[1], 0) || 1, R = 92, r0 = 58, cx = 100, cy = 100;
  let a = 0, g = '';
  rows.forEach(([l, v], k) => {
    const da = 2 * Math.PI * v / tot, col = _col({ color: s.colors && s.colors[k] }, k, l);
    const path = da >= 2 * Math.PI - 1e-6 ? _arc(cx, cy, r0, R, 0, 2 * Math.PI - 1e-4) : _arc(cx, cy, r0, R, a, a + da);
    g += `<path d="${path}" fill="${col}" stroke="var(--panel,#fff)" stroke-width="2" data-tip="<b>${_esc(l)}</b><span>${_esc(fmtNum(v, s.unit))} · ${(100 * v / tot).toFixed(1)}%</span>"/>`;
    a += da;
  });
  g += `<text x="${cx}" y="${cy - 2}" text-anchor="middle" class="cc-dn-v">${_esc(_short(tot))}</text><text x="${cx}" y="${cy + 17}" text-anchor="middle" class="cc-dn-k">${_esc(s.center || 'รวม' + (s.unit ? ' (' + s.unit + ')' : ''))}</text>`;
  const box = _el('div', 'cc-dn');
  const wrap = _el('div', 'cc-svg cc-dn-svg', `<svg viewBox="0 0 200 200" role="img" aria-label="${_esc(s.title)}">${g}</svg>`);
  _tips(wrap);
  box.appendChild(wrap);
  box.appendChild(_el('div', 'cc-dn-leg', rows.map(([l, v], k) => `<span><i style="background:${_col({ color: s.colors && s.colors[k] }, k, l)}"></i><span class="l">${_esc(l)}</span><b>${_esc(fmtNum(v))}</b><small>${(100 * v / tot).toFixed(0)}%</small></span>`).join('')));
  body.appendChild(box);
}

/* sunburst: inner ring = groups, outer ring = their parts (tints of the group's hue) · labels only where the slice is wide enough */
function _sunburst(body, s) {
  let tree = (s.tree || []).map(p => { const ch = (p.children || []).filter(c => +c.value > 0).sort((a, b) => b.value - a.value);
    return { name: p.name, children: ch, value: ch.length ? ch.reduce((t, c) => t + +c.value, 0) : +p.value || 0 }; })
    .filter(p => p.value > 0).sort((a, b) => b.value - a.value);
  if (tree.length > 5) {            // ≤ 5 coloured groups · the rest become one grey group whose ring shows each of them
    const rest = tree.slice(4);
    tree = tree.slice(0, 4).concat([{ name: `รวมที่เหลือ (${rest.length})`, value: rest.reduce((t, p) => t + p.value, 0),
      children: rest.map(p => ({ name: p.name, value: p.value })) }]);
  }
  const tot = tree.reduce((t, p) => t + p.value, 0) || 1, cx = 130, cy = 130, R0 = 44, R1 = 86, R2 = 124;
  let a = 0, g = '';
  tree.forEach((p, k) => {
    const col = _col({}, k, p.name), da = 2 * Math.PI * p.value / tot, mid = a + da / 2;
    g += `<path d="${_arc(cx, cy, R0, R1, a, a + da - 1e-4)}" fill="${col}" stroke="var(--panel,#fff)" stroke-width="2" data-tip="<b>${_esc(p.name)}</b><span>${_esc(fmtNum(p.value, s.unit))} · ${(100 * p.value / tot).toFixed(1)}%</span>"/>`;
    if (da > 0.42) g += `<text x="${cx + (R0 + R1) / 2 * Math.sin(mid)}" y="${cy - (R0 + R1) / 2 * Math.cos(mid) + 4}" text-anchor="middle" class="cc-sb-l">${_esc(String(p.name).replace(/^(AION|GAC)\s+/i, '').slice(0, 10))}</text>`;
    let b = a;
    p.children.forEach((c, j) => {
      const dc = da * c.value / p.value, t = 0.18 + 0.5 * j / Math.max(1, p.children.length);
      g += `<path d="${_arc(cx, cy, R1 + 2, R2, b, b + dc - 1e-4)}" fill="${_mix(col, t)}" stroke="var(--panel,#fff)" stroke-width="2" data-tip="<b>${_esc(p.name)} › ${_esc(c.name)}</b><span>${_esc(fmtNum(c.value, s.unit))} · ${(100 * c.value / tot).toFixed(1)}% ของทั้งหมด · ${(100 * c.value / p.value).toFixed(0)}% ของกลุ่ม</span>"/>`;
      b += dc;
    });
    a += da;
  });
  g += `<text x="${cx}" y="${cy + 2}" text-anchor="middle" class="cc-dn-v">${_esc(_short(tot))}</text><text x="${cx}" y="${cy + 19}" text-anchor="middle" class="cc-dn-k">${_esc(s.unit || 'รวม')}</text>`;
  const box = _el('div', 'cc-dn');
  const wrap = _el('div', 'cc-svg cc-sb-svg', `<svg viewBox="0 0 260 260" role="img" aria-label="${_esc(s.title)}">${g}</svg>`);
  _tips(wrap);
  box.appendChild(wrap);
  box.appendChild(_el('div', 'cc-dn-leg', tree.slice(0, 8).map((p, k) => `<span><i style="background:${_col({}, k, p.name)}"></i><span class="l">${_esc(p.name)}</span><b>${_esc(fmtNum(p.value))}</b><small>${(100 * p.value / tot).toFixed(0)}%</small></span>`
    + (p.children.length > 1 ? `<span class="sub">${p.children.slice(0, 3).map(c => `${_esc(c.name)} ${_esc(fmtNum(c.value))}`).join(' · ')}${p.children.length > 3 ? ' …' : ''}</span>` : '')).join('')));
  body.appendChild(box);
}

/* heatmap: rows × columns, one hue light → dark (sequential) · values in the hover box and the table view, not on every cell */
function _heatmap(body, s) {
  const xs = s.labels, ys = s.y_labels, M = s.matrix, col = s.color || CHART_COLORS[0];
  const mx = Math.max(1, ...M.flat().map(v => +v || 0));
  const grid = _el('div', 'cc-hm');
  grid.style.gridTemplateColumns = `minmax(80px,max-content) repeat(${xs.length}, minmax(26px,1fr))`;
  let h = '<span></span>' + xs.map(x => `<span class="cc-hm-x">${_esc(x)}</span>`).join('');
  ys.forEach((y, j) => {
    h += `<span class="cc-hm-y">${_esc(y)}</span>`;
    xs.forEach((x, i) => { const v = +M[j][i] || 0;
      h += `<i style="background:${v ? _mix(col, 0.92 - 0.92 * v / mx) : 'var(--panel-2)'}" data-tip="<b>${_esc(y)} · ${_esc(x)}</b><span>${_esc(fmtNum(v, s.unit))}</span>"></i>`; });
  });
  grid.innerHTML = h;
  const wrap = _el('div', 'cc-svg'); wrap.appendChild(grid); _tips(wrap);
  body.appendChild(wrap);
  body.appendChild(_el('div', 'cc-hm-scale', `<span>0</span><i style="background:linear-gradient(90deg,${_mix(col, 0.92)},${col})"></i><span>${_esc(fmtNum(mx, s.unit))}</span>`));
}

/* line / vertical bar / stacked bar on one shared y scale (never two axes) · hover = guide line + tooltip with every series */
function _xy(body, s) {
  const W = 640, H = 230, L = 48, R = 16, T = 18, B = 30;
  const n = s.labels.length, iw = W - L - R, ih = H - T - B, base = T + ih;
  const stack = s.kind === 'stacked';
  const vals = stack ? s.labels.map((_, i) => s.series.reduce((t, x) => t + (+x.values[i] || 0), 0)) : s.series.flatMap(x => x.values.map(v => +v || 0));
  const { top, step } = _nice(Math.max(0, ...vals));
  const y = v => T + ih - ih * (v / top);
  const bar = s.kind === 'bar' || stack;
  const slot = iw / Math.max(1, n), x = i => bar ? L + slot * (i + 0.5) : L + (n > 1 ? iw * i / (n - 1) : iw / 2);
  let g = '';
  for (let v = 0; v <= top + 1e-9; v += step) g += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" class="${v ? 'cc-grid' : 'cc-base'}"/><text x="${L - 8}" y="${y(v) + 4}" class="cc-axis" text-anchor="end">${_short(v)}</text>`;
  const every = Math.max(1, Math.ceil(n / 8));
  s.labels.forEach((lab, i) => { if (i % every === 0 || i === n - 1) g += `<text x="${x(i)}" y="${H - 8}" class="cc-axis" text-anchor="middle">${_esc(String(lab).slice(0, 12))}</text>`; });
  const ns = s.series.length;
  g += `<line class="cc-guide" x1="0" x2="0" y1="${T}" y2="${base}" visibility="hidden"/>`;
  if (stack) {                    // one column per x · segments separated by a 2px surface gap · only the top segment is rounded
    const bw = Math.max(4, Math.min(28, slot * 0.6));
    s.labels.forEach((_, i) => {
      let acc = 0;
      const last = s.series.reduce((m, ser, k) => (+ser.values[i] || 0) > 0 ? k : m, -1);
      s.series.forEach((ser, k) => {
        const v = +ser.values[i] || 0; if (v <= 0) return;
        const y0 = y(acc), y1 = y(acc + v), bx = x(i) - bw / 2, h = y0 - y1 - (acc > 0 ? 2 : 0), yb = y1 + h;
        acc += v;
        if (h <= 0.5) return;
        const r = k === last ? Math.min(4, h, bw / 2) : 0;
        g += `<path d="M${bx},${yb} V${y1 + r} Q${bx},${y1} ${bx + r},${y1} H${bx + bw - r} Q${bx + bw},${y1} ${bx + bw},${y1 + r} V${yb} Z" fill="${_col(ser, k)}"/>`;
      });
    });
  }
  if (!stack) s.series.forEach((ser, k) => {
    const c = _col(ser, k);
    if (bar) {
      const bw = Math.max(3, Math.min(24, (slot * 0.72 - 2 * (ns - 1)) / ns));
      ser.values.forEach((v, i) => {
        const yt = y(+v || 0), h = base - yt, bx = x(i) - (ns * bw + 2 * (ns - 1)) / 2 + k * (bw + 2), r = Math.min(4, h, bw / 2);
        if (h <= 0) return;
        // 4px rounded data-end, square at the baseline
        g += `<path d="M${bx},${base} V${yt + r} Q${bx},${yt} ${bx + r},${yt} H${bx + bw - r} Q${bx + bw},${yt} ${bx + bw},${yt + r} V${base} Z" fill="${c}"/>`;
      });
    } else {
      const pts = ser.values.map((v, i) => `${x(i)},${y(+v || 0)}`).join(' ');
      if (k === 0 && n > 1) g += `<polygon points="${x(0)},${base} ${pts} ${x(n - 1)},${base}" fill="${c}" fill-opacity="0.08"/>`;
      g += `<polyline points="${pts}" fill="none" stroke="${c}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
      const lv = ser.values[n - 1];
      if (lv != null) {
        g += `<circle cx="${x(n - 1)}" cy="${y(+lv || 0)}" r="4" fill="${c}" stroke="var(--panel,#fff)" stroke-width="2"/>`;
        if (ns <= 4) g += `<text x="${x(n - 1) - 8}" y="${y(+lv || 0) - 9}" class="cc-lastval" text-anchor="end">${_short(+lv || 0)}</text>`;
      }
      g += ser.values.map((v, i) => `<circle class="cc-hdot" data-i="${i}" cx="${x(i)}" cy="${y(+v || 0)}" r="4" fill="${c}" stroke="var(--panel,#fff)" stroke-width="2" visibility="hidden"/>`).join('');
    }
  });
  // hit targets: one full-height band per x position (bigger than any mark)
  g += s.labels.map((_, i) => `<rect class="cc-hit" data-i="${i}" x="${bar ? L + slot * i : x(i) - (n > 1 ? iw / (n - 1) / 2 : iw / 2)}" y="${T}" width="${bar ? slot : n > 1 ? iw / (n - 1) : iw}" height="${ih}" fill="transparent"/>`).join('');
  if (ns > 1) body.appendChild(_legend(s.series));
  const wrap = _el('div', 'cc-svg', `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${_esc(s.title)}">${g}</svg>`);
  const tip = _el('div', 'cc-tip'); tip.hidden = true;
  wrap.appendChild(tip);
  const svg = wrap.firstChild, guide = svg.querySelector('.cc-guide');
  const show = i => {
    guide.setAttribute('x1', x(i)); guide.setAttribute('x2', x(i)); guide.setAttribute('visibility', 'visible');
    svg.querySelectorAll('.cc-hdot').forEach(d => d.setAttribute('visibility', +d.dataset.i === i ? 'visible' : 'hidden'));
    tip.innerHTML = `<b>${_esc(s.labels[i])}</b>` + s.series.map((ser, k) => `<span><i style="background:${_col(ser, k)}"></i>${_esc(ser.name)} <b>${_esc(fmtNum(ser.values[i], s.unit))}</b></span>`).join('');
    tip.hidden = false;
    const px = x(i) / W * wrap.clientWidth;
    tip.style.left = Math.min(Math.max(0, px - tip.offsetWidth / 2), wrap.clientWidth - tip.offsetWidth) + 'px';
  };
  svg.addEventListener('pointermove', e => { const h = e.target.closest('.cc-hit'); if (h) show(+h.dataset.i); });
  svg.addEventListener('pointerleave', () => { tip.hidden = true; guide.setAttribute('visibility', 'hidden'); svg.querySelectorAll('.cc-hdot').forEach(d => d.setAttribute('visibility', 'hidden')); });
  body.appendChild(wrap);
  if (s.unit) body.appendChild(_el('span', 'cc-unit', 'หน่วย: ' + _esc(s.unit)));
}
