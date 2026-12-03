/* js/gi/app.js — GI Sales Pulse: dashboard (GET /api/gi/dashboard) + AI chat (POST /api/agent, page "gi")
   uses: charts.js (renderChart · fmtNum)
   The conversation lives here and is sent whole each time; the server answers with the new messages to append.
   Charts the assistant draws can be pinned → kept in localStorage (this browser only). */
(() => {
  const $ = s => document.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
  };
  const PIN_KEY = 'gi.pins.v1';
  const state = { from: null, to: null, bounds: null, data: null, history: [], busy: false };

  /* ── period ───────────────────────────────────────────────────── */
  function setPreset(btn) {
    document.querySelectorAll('#presets button').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    const to = state.bounds ? state.bounds.to : null;
    const d = btn.dataset.days;
    if (!to) return load({ days: d === 'all' ? 3650 : d === 'ytd' ? 365 : +d });
    if (d === 'all') return load({ start: state.bounds.from, end: to });
    if (d === 'ytd') return load({ start: to.slice(0, 4) + '-01-01', end: to });
    const s = new Date(to); s.setDate(s.getDate() - (+d - 1));
    load({ start: s.toISOString().slice(0, 10), end: to });
  }
  function customRange() {
    const a = $('#dFrom').value, b = $('#dTo').value;
    if (a && b && a <= b) { document.querySelectorAll('#presets button').forEach(x => x.setAttribute('aria-pressed', 'false')); load({ start: a, end: b }); }
  }

  async function load(q) {
    if (!state.data) $('#board').innerHTML = '<p class="gi-msg">กำลังโหลด…</p>';
    const url = '/api/gi/dashboard?' + new URLSearchParams(Object.fromEntries(Object.entries(q).map(([k, v]) => [k, String(v)])));
    let j;
    try { const r = await fetch(url); j = await r.json(); if (!r.ok || j.error) throw new Error(j.error || r.status); }
    catch (e) { $('#board').innerHTML = `<p class="gi-msg">โหลดข้อมูลไม่ได้: ${esc(e.message)}<br><small>ต้องเปิดผ่านเซิร์ฟเวอร์ (run_local.bat) และรัน sync_gicore.py ก่อน</small></p>`; return; }
    state.data = j; state.bounds = j.bounds; state.from = j.period.from; state.to = j.period.to;
    $('#dFrom').value = j.period.from; $('#dTo').value = j.period.to;
    $('#dFrom').min = $('#dTo').min = j.bounds.from; $('#dFrom').max = $('#dTo').max = j.bounds.to;
    $('#synced').textContent = `GI Core · ดึงล่าสุด ${j.meta.synced_at || '?'}`;
    render(j);
  }

  /* ── dashboard ────────────────────────────────────────────────── */
  // validated with the dataviz skill's validate_palette.js (light, #fff): each pair drawn together passes CVD, lightness and contrast
  const C = { aion: '#00a332', aion2: '#0a6b2e', taxi: '#0d93d6', taxi2: '#0a5f8c', lead: '#7c3aed', warn: '#d97706', bad: '#d93a40', mute: '#9aa6a0' };
  const TH_M = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'];
  const thDate = s => { const [y, m, d] = s.split('-'); return `${+d} ${TH_M[+m - 1]} ${y}`; };
  const thMonth = s => { const [y, m] = s.split('-'); return `${TH_M[+m - 1]} ${y.slice(2)}`; };
  const pct = (a, b) => b ? (100 * a / b).toLocaleString('th-TH', { maximumFractionDigits: 1 }) + '%' : '–';

  /* card: label · big value · ▲▼ vs the previous period of the same length · tiny monthly trend */
  function kcard({ label, value, cur, prev, spark, color, sub, lowerIsBetter }) {
    let delta = '';
    if (prev != null && prev > 0 && cur != null) {
      const d = (cur - prev) / prev, good = lowerIsBetter ? d < 0 : d > 0;
      delta = `<span class="kc-d ${Math.abs(d) < 0.005 ? '' : good ? 'up' : 'down'}" title="ช่วงก่อนหน้า ${fmtNum(prev)}">${d >= 0 ? '▲' : '▼'} ${Math.abs(d * 100).toLocaleString('th-TH', { maximumFractionDigits: 0 })}%</span>`;
    }
    let sp = '';
    if (spark && spark.length > 1) {
      const mx = Math.max(...spark, 1), w = 96, h = 26, x = i => (i * w / (spark.length - 1)).toFixed(1), y = v => (h - 2 - (h - 4) * v / mx).toFixed(1);
      const pts = spark.map((v, i) => `${x(i)},${y(v)}`).join(' ');
      sp = `<svg class="kc-sp" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polygon points="0,${h} ${pts} ${w},${h}" fill="${color}" fill-opacity=".12"/><polyline points="${pts}" fill="none" stroke="${color}" stroke-width="1.8" stroke-linejoin="round"/><circle cx="${x(spark.length - 1)}" cy="${y(spark[spark.length - 1])}" r="2.6" fill="${color}"/></svg>`;
    }
    return `<div class="kc" style="--kc:${color}"><div class="kc-top"><span class="k">${label}</span>${delta}</div><div class="kc-mid"><span class="v">${value}</span>${sp}</div>${sub ? `<span class="s">${sub}</span>` : ''}</div>`;
  }

  /* funnel: each step's bar relative to the first · the ratio to the step before */
  function funnelCard(rows, sub) {
    const top = Math.max(1, rows[0][1]);
    const el = document.createElement('figure'); el.className = 'cc-card fn-card';
    el.innerHTML = `<figcaption class="cc-head"><div class="cc-ht"><b class="cc-title">เส้นทางการขาย</b><span class="cc-sub">${esc(sub)} · นับแต่ละขั้นในช่วงเดียวกัน (ไม่ใช่การตามคนเดียวกัน)</span></div></figcaption>`
      + '<div class="fn">' + rows.map(([lab, n], i) => `<div class="fn-row"><span class="fn-lab">${esc(lab)}</span>`
        + `<span class="fn-bar"><i style="width:${Math.max(2, 100 * n / top)}%"></i></span><b class="num">${fmtNum(n)}</b>`
        + `<span class="fn-r">${i ? pct(n, rows[i - 1][1]) + ' ของขั้นก่อน' : ''}</span></div>`).join('') + '</div>';
    return el;
  }

  /* taxi applications as a pipeline, in process order — the steps that leave the process shown apart */
  const TAXI_STEPS = [['Wait', 'รอติดต่อ / เอกสาร'], ['pre_approve', 'ผ่านเบื้องต้น'], ['Approve', 'อนุมัติ'], ['wait_match_car', 'รอจับคู่รถ'],
    ['wait_contract', 'รอทำสัญญา'], ['check_slip_delivery', 'ตรวจสลิปก่อนส่งมอบ'], ['delivery', 'ส่งมอบแล้ว']];
  const TAXI_OUT = [['Rework', 'ส่งกลับแก้เอกสาร'], ['Reject', 'ไม่ผ่าน'], ['Not_interest', 'ไม่สนใจแล้ว']];
  function pipelineCard(rows, sub) {
    const m = Object.fromEntries(rows), total = rows.reduce((s, r) => s + (r[1] || 0), 0);
    const known = new Set([...TAXI_STEPS, ...TAXI_OUT].map(x => x[0]));
    const other = rows.filter(r => !known.has(r[0]));
    const el = document.createElement('figure'); el.className = 'cc-card pl-card';
    const step = ([k, lab], cls) => `<div class="pl-step ${cls || ''} ${m[k] ? '' : 'zero'}"><b class="num">${fmtNum(m[k] || 0)}</b><span>${lab}</span><small>${pct(m[k] || 0, total)}</small></div>`;
    el.innerHTML = `<figcaption class="cc-head"><div class="cc-ht"><b class="cc-title">ใบสมัครแท็กซี่อยู่ขั้นไหน</b><span class="cc-sub">${esc(sub)} · สถานะปัจจุบันของใบที่สมัครในช่วงนี้ · รวม ${fmtNum(total)} ใบ</span></div></figcaption>`
      + `<div class="pl">${TAXI_STEPS.map(s => step(s, s[0] === 'delivery' ? 'done' : '')).join('<span class="pl-arr" aria-hidden="true">›</span>')}</div>`
      + `<div class="pl-out"><span class="muted small">ออกจากกระบวนการ</span>${TAXI_OUT.map(s => step(s, 'out')).join('')}${other.map(r => step([r[0], r[0]], 'out')).join('')}</div>`;
    return el;
  }

  /* stock: one stacked bar of today's cars by status */
  const STOCK_COL = { Available: C.aion, Matched: C.taxi, Fleet: C.lead, Unavailable: C.mute, Delivered: C.warn };
  const STOCK_TH = { Available: 'พร้อมขาย', Matched: 'จับคู่ลูกค้าแล้ว', Fleet: 'กันไว้ fleet', Unavailable: 'ยังขายไม่ได้', Delivered: 'ส่งมอบแล้ว' };
  function stockCard(rows, sub) {
    const total = rows.reduce((s, r) => s + r[1], 0) || 1;
    const el = document.createElement('figure'); el.className = 'cc-card st-card';
    el.innerHTML = `<figcaption class="cc-head"><div class="cc-ht"><b class="cc-title">สต็อกรถวันนี้ ${fmtNum(total)} คัน</b><span class="cc-sub">${esc(sub)}</span></div></figcaption>`
      + `<div class="st-bar">${rows.map(([k, n]) => `<i style="flex:${n} 1 0;background:${STOCK_COL[k] || C.mute}" title="${esc(STOCK_TH[k] || k)} ${fmtNum(n)} คัน">${n / total >= 0.09 ? pct(n, total) : ''}</i>`).join('')}</div>`
      + `<div class="st-leg">${rows.map(([k, n]) => `<span><i style="background:${STOCK_COL[k] || C.mute}"></i>${esc(STOCK_TH[k] || k)} <b class="num">${fmtNum(n)}</b> <small>${pct(n, total)}</small></span>`).join('')}</div>`;
    return el;
  }

  /* ── board: every chart is a tile — drag to move (⠿), resize ¼ … full, hide, add back from the library ──
     the layout [{id, w}] is a per-viewer convenience kept in localStorage (the data itself always comes from the server) */
  const LAYOUT_KEY = 'gi.layout.v2';
  const DEFAULT_LAYOUT = [
    ['kpi-bookings', 1], ['kpi-contracts', 1], ['kpi-taxi', 1], ['kpi-delivered', 1],
    ['line-sales', 2], ['funnel', 2],
    ['pipeline', 4],
    ['sun-booking', 2], ['stack-contract', 2],
    ['bar-taxi', 2], ['stock', 2],
  ].map(([id, w]) => ({ id, w }));
  const GROUPS = { aion: 'ขายรถ Aion', taxi: 'แท็กซี่ EV7', lead: 'ลีดและสต็อก', pin: 'ปักจากแชท' };
  const SIZE_TXT = { 1: '¼', 2: '½', 3: '¾', 4: 'เต็ม' };
  const layout = () => store.get(LAYOUT_KEY, null) || DEFAULT_LAYOUT.map(x => ({ ...x }));
  const saveLayout = l => store.set(LAYOUT_KEY, l);
  let TILES = {};                        // id → { title, group, w, make() } for the current data

  function render(j) {
    const k = j.kpi, p = j.kpi_prev || {}, m = j.monthly, days = j.period.days;
    const sub = `${thDate(j.period.from)} – ${thDate(j.period.to)}`;
    $('#pTitle').textContent = `ภาพรวม ${days} วัน`;
    $('#pSub').innerHTML = `${sub}${j.prev_period ? ` · ▲▼ เทียบกับ ${days} วันก่อนหน้า (${thDate(j.prev_period.from)} – ${thDate(j.prev_period.to)})` : ''} · ข้อมูล GI Core ดึงล่าสุด ${esc(j.meta.synced_at || '?')}`;
    const months = m.months.map(thMonth);
    const pair = rows => ({ labels: rows.map(r => r[0]), values: rows.map(r => r[1]) });
    const hb = (title, rows, unit, color, s) => { const q = pair(rows); return renderChart({ kind: 'hbar', title, subtitle: s || sub, unit, labels: q.labels, series: [{ name: title, values: q.values, color }] }); };
    const html = h => { const d = document.createElement('div'); d.innerHTML = h; return d.firstElementChild; };
    // [[parent, child, n]] → sunburst tree
    const tree = rows => { const m = new Map(); rows.forEach(([p, c, n]) => { if (!m.has(p)) m.set(p, []); m.get(p).push({ name: c, value: n }); });
      return [...m].map(([name, children]) => ({ name, children })); };
    // [[ym, category, n]] → heatmap (rows = categories by total, columns = months)
    const heat = rows => { const ms = [...new Set(rows.map(r => r[0]))].sort(), tot = new Map();
      rows.forEach(([, c, n]) => tot.set(c, (tot.get(c) || 0) + n));
      const ys = [...tot].sort((a, b) => b[1] - a[1]).map(x => x[0]);
      const at = new Map(rows.map(([m2, c, n]) => [m2 + '|' + c, n]));
      return { labels: ms.map(thMonth), y_labels: ys, matrix: ys.map(c => ms.map(m2 => at.get(m2 + '|' + c) || 0)) }; };
    const donut = (title, rows, unit, s2, colors) => renderChart({ kind: 'donut', title, subtitle: s2 || sub, unit, labels: rows.map(r => r[0]), series: [{ name: title, values: rows.map(r => r[1]) }], colors });
    const cmm = j.contract_mode_monthly, cms = [...new Set(cmm.map(r => r[0]))].sort();
    const cmv = mode => cms.map(ym => (cmm.find(r => r[0] === ym && r[1] === mode) || [0, 0, 0])[2]);

    const wait = (j.taxi_by_status.find(r => r[0] === 'Wait') || [0, 0])[1];
    const assess = j.taxi_assessment.filter(r => r[0] !== '-');
    const T = (group, title, w, make) => ({ group, title, w, make });
    TILES = {
      // ── Aion car sales
      'kpi-bookings': T('aion', 'ตัวเลข · ใบจองรถ', 1, () => html(kcard({ label: 'ใบจองรถ', value: fmtNum(k.bookings), cur: k.bookings, prev: p.bookings, spark: m.bookings, color: C.aion,
        sub: `ยกเลิก ${pct(k.bookings_cancelled, k.bookings)} · fleet ${fmtNum(k.fleet_bookings)}` }))),
      'kpi-contracts': T('aion', 'ตัวเลข · สัญญา (ยอดขาย)', 1, () => html(kcard({ label: 'สัญญา (ยอดขาย)', value: fmtNum(k.contracts), cur: k.contracts, prev: p.contracts, spark: m.contracts, color: C.aion2,
        sub: `ไฟแนนซ์ ${pct(k.contracts_leasing, k.contracts)} · เงินสด ${pct(k.contracts - k.contracts_leasing, k.contracts)}` }))),
      'kpi-price': T('aion', 'ตัวเลข · ราคารถเฉลี่ย', 1, () => html(kcard({ label: 'ราคารถเฉลี่ย / สัญญา', value: k.avg_price ? fmtNum(k.avg_price) : '–',
        cur: k.avg_price, prev: p.avg_price, color: C.aion, sub: 'บาท · เฉพาะสัญญาที่กรอกราคา' }))),
      'kpi-deposit': T('aion', 'ตัวเลข · มัดจำรวม', 1, () => html(kcard({ label: 'มัดจำรวม', value: fmtNum(k.deposit, 'บาท'), cur: k.deposit, prev: p.deposit, color: C.aion, sub: 'จากใบจองในช่วงนี้' }))),
      'line-sales': T('aion', 'ใบจอง และ สัญญา รายเดือน', 2, () => months.length > 1 && renderChart({ kind: 'line', title: 'ใบจอง และ สัญญา รายเดือน', subtitle: 'เดือนแรก/สุดท้ายอาจไม่เต็มเดือน', unit: 'ใบ', labels: months,
        series: [{ name: 'ใบจอง', values: m.bookings, color: C.aion }, { name: 'สัญญา', values: m.contracts, color: C.aion2 }] })),
      'funnel': T('aion', 'เส้นทางการขาย (funnel)', 2, () => funnelCard(j.funnel, sub)),
      'sun-booking': T('aion', 'ใบจองตามรุ่น (sunburst)', 2, () => j.booking_tree.length && renderChart({ kind: 'sunburst', title: 'ใบจองตามรุ่น', subtitle: sub + ' · วงใน = กลุ่มรุ่น · วงนอก = รุ่นย่อย', unit: 'ใบ', tree: tree(j.booking_tree) })),
      'stack-contract': T('aion', 'สัญญารายเดือน เงินสด vs ไฟแนนซ์', 2, () => cms.length && renderChart({ kind: 'stacked', title: 'สัญญารายเดือน · เงินสด vs ไฟแนนซ์', subtitle: 'ตามเดือนที่ทำสัญญา', unit: 'สัญญา', labels: cms.map(thMonth),
        series: [{ name: 'ไฟแนนซ์ (leasing)', values: cmv('leasing'), color: C.aion }, { name: 'เงินสด', values: cmv('cash'), color: C.taxi }] })),
      'hbar-finance': T('aion', 'บริษัทไฟแนนซ์ที่ปล่อยมากสุด', 2, () => hb('บริษัทไฟแนนซ์ที่ปล่อยมากสุด', j.finance_companies, 'สัญญา', C.aion2)),
      'heat-booking': T('aion', 'ใบจองรายเดือน × รุ่น (heatmap)', 2, () => j.booking_heat.length && renderChart(Object.assign({ kind: 'heatmap', title: 'ใบจองรายเดือน × รุ่น', subtitle: '8 รุ่นที่จองมากสุด · สีเข้ม = จองมาก', unit: 'ใบ', color: C.aion }, heat(j.booking_heat)))),
      'cancel': T('aion', 'เหตุผลยกเลิกการจอง', 2, () => j.cancel_reasons.length && hb('เหตุผลยกเลิกการจอง', j.cancel_reasons, 'ใบ', C.bad)),
      // ── EV7 taxi
      'kpi-taxi': T('taxi', 'ตัวเลข · ใบสมัครแท็กซี่', 1, () => html(kcard({ label: 'ใบสมัครแท็กซี่', value: fmtNum(k.taxi_apps), cur: k.taxi_apps, prev: p.taxi_apps, spark: m.taxi_apps, color: C.taxi,
        sub: `อนุมัติขึ้นไป ${pct(k.taxi_approved_or_later, k.taxi_apps)}` }))),
      'kpi-approved': T('taxi', 'ตัวเลข · ผ่านอนุมัติขึ้นไป', 1, () => html(kcard({ label: 'ผ่านอนุมัติขึ้นไป', value: fmtNum(k.taxi_approved_or_later), cur: k.taxi_approved_or_later, prev: p.taxi_approved_or_later, color: C.taxi,
        sub: `${pct(k.taxi_approved_or_later, k.taxi_apps)} ของใบที่สมัคร` }))),
      'kpi-delivered': T('taxi', 'ตัวเลข · แท็กซี่ส่งมอบแล้ว', 1, () => html(kcard({ label: 'แท็กซี่ส่งมอบแล้ว', value: fmtNum(k.taxi_delivered), cur: k.taxi_delivered, prev: p.taxi_delivered, spark: m.taxi_delivered, color: C.taxi2,
        sub: `${pct(k.taxi_delivered, k.taxi_apps)} ของใบที่สมัคร · ยังรอ ${fmtNum(wait)}` }))),
      'kpi-wait': T('taxi', 'ตัวเลข · ยังรอติดต่อ / เอกสาร', 1, () => html(kcard({ label: 'ยังรอติดต่อ / เอกสาร', value: fmtNum(wait), color: C.warn, sub: 'ใบที่ยังอยู่ขั้นแรก' }))),
      'pipeline': T('taxi', 'ใบสมัครแท็กซี่อยู่ขั้นไหน (pipeline)', 4, () => pipelineCard(j.taxi_by_status, sub)),
      'bar-taxi': T('taxi', 'ใบสมัครแท็กซี่รายเดือน', 2, () => months.length > 1 && renderChart({ kind: 'bar', title: 'ใบสมัครแท็กซี่รายเดือน', subtitle: 'ส่งมอบ = สถานะปัจจุบันของใบที่สมัครเดือนนั้น', unit: 'ใบ', labels: months,
        series: [{ name: 'สมัคร', values: m.taxi_apps, color: C.taxi }, { name: 'ส่งมอบแล้ว', values: m.taxi_delivered, color: C.taxi2 }] })),
      'sun-taxi': T('taxi', 'ผู้สมัครแท็กซี่มาจากไหน (sunburst)', 2, () => j.taxi_tree.length && renderChart({ kind: 'sunburst', title: 'ผู้สมัครแท็กซี่มาจากไหน', subtitle: sub + ' · วงใน = แหล่ง · วงนอก = ช่องทาง', unit: 'ใบ', tree: tree(j.taxi_tree) })),
      'donut-assess': T('taxi', 'ความสนใจที่ sales ประเมิน (donut)', 2, () => assess.length && donut('ความสนใจที่ sales ประเมิน', assess, 'ใบ', sub + ' · HOT = พร้อมสุด',
        assess.map(r => ({ HOT: '#c2255c', WARM: '#d97706', COOL: '#0d93d6', LOST: '#9aa6a0' })[r[0]]))),
      // ── leads & stock
      'kpi-interest': T('lead', 'ตัวเลข · ความสนใจ (lead)', 1, () => html(kcard({ label: 'ความสนใจ (lead)', value: fmtNum(k.interests), cur: k.interests, prev: p.interests, color: C.lead, sub: `ทดลองขับ ${fmtNum(k.testdrives)}` }))),
      'kpi-stock': T('lead', 'ตัวเลข · สต็อกพร้อมขาย', 1, () => html(kcard({ label: 'สต็อกพร้อมขาย', value: fmtNum(k.stock_available), color: C.aion, sub: `จาก ${fmtNum(k.stock_total)} คัน · ณ วันที่ดึง` }))),
      'donut-interest': T('lead', 'ลูกค้าที่สนใจมาจากช่องทางไหน (donut)', 2, () => donut('ลูกค้าที่สนใจรถ มาจากช่องทางไหน', j.interest_by_channel, 'ราย', sub,
        j.interest_by_channel.map((r, i) => /^(อื่นๆ|รวมที่เหลือ)/.test(r[0]) ? '#9aa6a0' : ['#7c3aed', '#00a332', '#0d93d6', '#d97706', '#c2255c'][i]))),   // order passes validate_palette.js incl. the wrap-around pair
      'heat-interest': T('lead', 'ความสนใจรายเดือน × ช่องทาง (heatmap)', 2, () => j.interest_heat.length && renderChart(Object.assign({ kind: 'heatmap', title: 'ความสนใจรายเดือน × ช่องทาง', subtitle: 'สีเข้ม = มาก', unit: 'ราย', color: C.lead }, heat(j.interest_heat)))),
      'stock': T('lead', 'สต็อกรถวันนี้', 2, () => stockCard(j.stock_by_status, `ณ วันที่ดึงข้อมูล ${j.meta.synced_at || ''} (ไม่ขึ้นกับช่วงวันที่)`)),
    };
    store.get(PIN_KEY, []).forEach(spec => { TILES['pin:' + spec.id] = T('pin', spec.title, 2, () => renderChart(spec)); });
    renderBoard();
    $('#foot').innerHTML = `ที่มา: GI Core (MySQL aion) · ยอดรวมรายวัน/รายเดือน ไม่มีข้อมูลส่วนบุคคล · เวลาไทย · ดึง ${esc(j.meta.synced_at || '?')} · ข้อมูลมีตั้งแต่ ${esc(j.bounds.from)}`
      + `<br>สัญญาและเหตุผลยกเลิกนับเป็นรายเดือน (ใช้ทั้งเดือนที่ทับช่วงวันที่) · ใบจอง/แท็กซี่/lead นับรายวัน · การจัดหน้าเก็บในเบราว์เซอร์นี้`;
  }

  function renderBoard() {
    const board = $('#board');
    board.innerHTML = '';
    const l = layout().filter(x => TILES[x.id]);
    l.forEach(x => {
      const t = TILES[x.id];
      let card = null;
      try { card = t.make(); } catch (e) { card = null; }
      if (!card) return;                                   // no data for this period → skip quietly
      const tile = document.createElement('div');
      tile.className = 'tile'; tile.dataset.id = x.id; tile.dataset.w = x.w; tile.dataset.g = t.group;
      tile.innerHTML = `<div class="t-bar"><button type="button" class="t-grip" title="ลากเพื่อย้าย" aria-label="ย้าย ${esc(t.title)}">⠿</button>`
        + `<button type="button" class="t-size" title="เปลี่ยนความกว้าง" aria-label="ความกว้าง ${SIZE_TXT[x.w]}">${SIZE_TXT[x.w]}</button>`
        + `<button type="button" class="t-x" title="ซ่อน (เพิ่มกลับได้ที่ ＋ เพิ่ม/ซ่อนกราฟ)" aria-label="ซ่อน ${esc(t.title)}">×</button></div>`;
      tile.appendChild(card);
      board.appendChild(tile);
    });
    if (!board.children.length) board.innerHTML = '<p class="gi-msg">ยังไม่มีกราฟบนหน้า — กด ＋ เพิ่ม/ซ่อนกราฟ</p>';
    if (window.Sortable && !board._sortable) {
      board._sortable = Sortable.create(board, { handle: '.t-grip', animation: 160, ghostClass: 'tile-ghost', chosenClass: 'tile-chosen',
        onEnd: () => { const w = new Map(layout().map(x => [x.id, x])); const shown = [...board.querySelectorAll('.tile')].map(e => e.dataset.id);
          const hidden = layout().filter(x => !shown.includes(x.id));          // keep tiles that had no data in this period
          saveLayout(shown.map(id => w.get(id)).concat(hidden)); } });
    }
  }
  $('#board').addEventListener('click', e => {
    const tile = e.target.closest('.tile'); if (!tile) return;
    const id = tile.dataset.id, l = layout(), x = l.find(y => y.id === id);
    if (e.target.closest('.t-size') && x) {
      x.w = x.w % 4 + 1; saveLayout(l);
      tile.dataset.w = x.w; const b = tile.querySelector('.t-size'); b.textContent = SIZE_TXT[x.w]; b.setAttribute('aria-label', 'ความกว้าง ' + SIZE_TXT[x.w]);
    } else if (e.target.closest('.t-x')) {
      saveLayout(l.filter(y => y.id !== id)); tile.remove();
    }
  });

  /* library: every tile, tick = on the page */
  function openLibrary() {
    const on = new Set(layout().map(x => x.id));
    const by = {};
    Object.entries(TILES).forEach(([id, t]) => (by[t.group] = by[t.group] || []).push([id, t]));
    $('#libList').innerHTML = Object.keys(GROUPS).filter(g => by[g]).map(g => `<fieldset><legend>${GROUPS[g]}</legend>`
      + by[g].map(([id, t]) => `<label><input type="checkbox" id="lib-${esc(id)}" data-id="${esc(id)}" ${on.has(id) ? 'checked' : ''}> ${esc(t.title)}</label>`).join('') + '</fieldset>').join('');
    $('#lib').showModal();
  }
  $('#libList').addEventListener('change', e => {
    const c = e.target.closest('input[data-id]'); if (!c) return;
    const id = c.dataset.id, l = layout();
    saveLayout(c.checked ? l.filter(x => x.id !== id).concat([{ id, w: TILES[id].w }]) : l.filter(x => x.id !== id));
    renderBoard();
  });

  /* ── pins: a chart from the chat becomes a tile ─────────────────── */
  function pin(spec) {
    const p = store.get(PIN_KEY, []);
    if (p.some(x => x.id && x.id === spec.id)) return false;
    const s = Object.assign({}, spec, { subtitle: (spec.subtitle ? spec.subtitle + ' · ' : '') + 'ปักเมื่อ ' + new Date().toLocaleDateString('th-TH') });
    p.push(s); store.set(PIN_KEY, p);
    TILES['pin:' + s.id] = { group: 'pin', title: s.title, w: 2, make: () => renderChart(s) };
    saveLayout(layout().concat([{ id: 'pin:' + s.id, w: 2 }]));
    renderBoard();
    return true;
  }

  /* ── chat ─────────────────────────────────────────────────────── */
  const EXAMPLES = [
    'สรุปภาพรวมช่วงนี้เป็น KPI ให้หน่อย',
    'ทำแดชบอร์ดใบสมัครแท็กซี่ 6 เดือนล่าสุด',
    'รุ่นไหนยอดจองสูงสุดปีนี้ และอัตรายกเลิกแต่ละรุ่น',
    'ไฟแนนซ์เจ้าไหนปล่อยมากสุด เทียบปีที่แล้ว',
    'status_match แต่ละขั้นหมายถึงอะไร',
    'ทำไมใบสมัครแท็กซี่ส่วนใหญ่ค้างที่ Wait',
  ];
  function md(s) {
    const lines = esc(s).split('\n');
    let html = '', inList = false, tbl = null;
    const cells = ln => ln.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
    const flushTbl = () => { if (tbl) { html += '<div class="cc-tablewrap"><table class="cc-table">' + tbl.map((r, i) => '<tr>' + r.map(c => i ? `<td>${c}</td>` : `<th>${c}</th>`).join('') + '</tr>').join('') + '</table></div>'; tbl = null; } };
    for (const ln of lines) {
      if (/^\s*\|.*\|\s*$/.test(ln)) {                       // markdown table (fallback — the prompt asks for show_chart tables)
        if (/^\s*\|[\s:|-]+\|\s*$/.test(ln)) continue;
        (tbl = tbl || []).push(cells(ln)); continue;
      }
      flushTbl();
      const li = ln.match(/^\s*[-•*]\s+(.*)/);
      if (li) { if (!inList) { html += '<ul>'; inList = true; } html += `<li>${li[1]}</li>`; continue; }
      if (inList) { html += '</ul>'; inList = false; }
      const h = ln.match(/^#{1,4}\s+(.*)/);
      html += h ? `<b>${h[1]}</b><br>` : ln + '<br>';
    }
    flushTbl();
    if (inList) html += '</ul>';
    return html.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/(<br>)+$/, '');
  }
  function addMsg(who, html, extra) {
    const el = document.createElement('div');
    el.className = 'msg ' + who;
    el.innerHTML = html;
    if (extra) extra.forEach(x => el.appendChild(x));
    $('#chatLog').appendChild(el);
    el.scrollIntoView({ block: 'end', behavior: 'smooth' });
    return el;
  }
  function hello() {
    const chips = EXAMPLES.map(q => `<button type="button" class="chip" data-ask="${esc(q)}">${esc(q)}</button>`).join('');
    addMsg('bot', 'ถามเรื่องยอดจอง สัญญา แท็กซี่ EV7 สต็อก หรือความหมายของสถานะต่าง ๆ ได้เลย — สั่ง “ทำแดชบอร์ด …” แล้วกด <b>ปักไว้</b> ใต้กราฟเพื่อเก็บไว้บนหน้านี้<div class="chips">' + chips + '</div>');
  }
  function chartEl(spec) {
    const act = document.createElement('div'); act.className = 'cc-actions';
    const b = document.createElement('button'); b.type = 'button'; b.textContent = 'ปักไว้บนแดชบอร์ด';
    b.onclick = () => { b.textContent = pin(spec) ? 'ปักแล้ว ✓' : 'ปักไว้แล้ว'; b.disabled = true; };
    act.appendChild(b);
    return renderChart(spec, { actions: act });
  }
  const isQuestion = m => m.role === 'user' && typeof m.content === 'string';
  function trim() {          // keep the last 6 questions; cut only at a plain question so tool pairs stay together
    const starts = state.history.map((m, i) => isQuestion(m) ? i : -1).filter(i => i >= 0);
    if (starts.length > 6) state.history = state.history.slice(starts[starts.length - 6]);
  }

  async function ask(q) {
    if (state.busy || !q) return;
    state.busy = true; $('#chatSend').disabled = true;
    addMsg('me', esc(q).replace(/\n/g, '<br>'));
    const wait = addMsg('bot', '<span class="typing" aria-label="กำลังคิด"><i></i><i></i><i></i></span>');
    const mark = state.history.length;
    state.history.push({ role: 'user', content: `[บริบทหน้า: ช่วงที่ดูอยู่ ${state.from || '?'} ถึง ${state.to || '?'}]\n${q}` });
    const texts = [], charts = [];
    let cost = 0, left = null;
    try {
      for (let step = 0; step < 4; step++) {
        const c = new AbortController(), t = setTimeout(() => c.abort(), 150000);
        const r = await fetch('/api/agent', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: c.signal,
          body: JSON.stringify({ page: 'gi', messages: state.history }) }).finally(() => clearTimeout(t));
        let j = null; try { j = await r.json(); } catch (e) { /* not json */ }
        if (!r.ok || !j || j.error) throw new Error((j && j.error) || 'server ' + r.status);
        state.history.push(...j.messages);
        j.messages.filter(m => m.role === 'assistant').forEach(m => m.content.forEach(b => { if (b.type === 'text' && b.text.trim()) texts.push(b.text.trim()); }));
        charts.push(...(j.charts || []));
        cost += j.cost_usd || 0; left = j.budget_left_usd;
        if (j.stop_reason !== 'tool_use') { if (j.stop_reason === 'refusal' && !texts.length) texts.push('ผู้ช่วยตอบคำถามนี้ไม่ได้'); break; }
      }
      trim();
      wait.remove();
      addMsg('bot', md(texts.join('\n\n') || '…') + `<span class="cost">ค่าใช้จ่ายคำถามนี้ ~$${cost.toFixed(3)}${left != null ? ` · งบวันนี้เหลือ $${left.toFixed(2)}` : ''}</span>`,
        charts.map(chartEl));
    } catch (e) {
      state.history.length = mark;                 // forget the failed question entirely
      wait.remove();
      addMsg('bot', 'ตอบไม่ได้: ' + esc(e.name === 'AbortError' ? 'หมดเวลา — ลองถามให้แคบลง' : e.message));
    } finally {
      state.busy = false; $('#chatSend').disabled = false;
    }
  }

  async function detect() {
    try {
      const j = await (await fetch('/api/health')).json();
      $('#aiMode').textContent = j.ai ? (j.model || 'AI').replace('claude-', '') : 'ปิดอยู่';
      $('#aiMode').className = 'badge' + (j.ai ? ' ai' : '');
      if (j.budget) $('#chatFoot').textContent = `ตอบจากข้อมูลสรุป GI Core + คลังความรู้ทีม (${j.kb ? j.kb.notes : '?'} โน้ต) · ไม่มีข้อมูลส่วนบุคคล · งบวันนี้เหลือ $${j.budget.left_usd} จาก $${j.budget.limit_usd}`;
      if (!j.ai) { $('#chatQ').disabled = true; $('#chatQ').placeholder = 'ยังไม่ได้ตั้ง API key บนเซิร์ฟเวอร์'; }
    } catch (e) { $('#aiMode').textContent = 'ออฟไลน์'; }
  }

  /* ── wire up ──────────────────────────────────────────────────── */
  document.querySelectorAll('#presets button').forEach(b => b.onclick = () => setPreset(b));
  $('#libBtn').onclick = openLibrary;
  $('#libX').onclick = () => $('#lib').close();
  $('#lib').addEventListener('click', e => { if (e.target === $('#lib')) $('#lib').close(); });     // click outside = close
  $('#resetBtn').onclick = () => { if (confirm('คืนหน้าเป็นแบบเริ่มต้น? (กราฟที่ปักจากแชทยังอยู่ในรายการ ＋ เพิ่ม/ซ่อนกราฟ)')) { saveLayout(DEFAULT_LAYOUT.map(x => ({ ...x }))); renderBoard(); } };
  $('#dFrom').onchange = $('#dTo').onchange = customRange;
  const toggleChat = open => {
    document.body.classList.toggle('chat-closed', !open);
    $('#askBtn').setAttribute('aria-expanded', String(open));
    if (open) setTimeout(() => $('#chatQ').focus(), 30);
  };
  $('#askBtn').onclick = () => toggleChat(document.body.classList.contains('chat-closed'));
  $('#chatX').onclick = () => toggleChat(false);
  $('#chatReset').onclick = () => { state.history = []; $('#chatLog').innerHTML = ''; hello(); };
  const ta = $('#chatQ');
  ta.addEventListener('input', () => { ta.style.height = 'auto'; ta.style.height = Math.min(140, ta.scrollHeight) + 'px'; });
  ta.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('#chatForm').requestSubmit(); } });
  $('#chatForm').onsubmit = e => { e.preventDefault(); const q = ta.value.trim(); ta.value = ''; ta.style.height = 'auto'; ask(q); };
  $('#chatLog').addEventListener('click', e => { const s = e.target.closest('[data-ask]'); if (s) ask(s.dataset.ask); });
  if (matchMedia('(max-width: 900px)').matches) toggleChat(false);
  hello(); detect(); load({ days: 90 });
})();
