/* js/gi/cards.js — the dashboard's own card types (charts come from js/assistant/charts.js)
   kcard · funnelCard · pipelineCard · stockCard */
(() => {
  const { esc, C, pct } = GI;

  /* KPI: label · big value · ▲▼ vs the previous period of the same length · small monthly trend */
  function kcard({ label, value, cur, prev, spark, color, sub, lowerIsBetter }) {
    let delta = '';
    if (prev != null && prev > 0 && cur != null) {
      const d = (cur - prev) / prev, good = lowerIsBetter ? d < 0 : d > 0;
      delta = `<span class="kc-d ${Math.abs(d) < 0.005 ? '' : good ? 'up' : 'down'}" title="ช่วงก่อนหน้า ${fmtNum(prev)}">${d >= 0 ? '▲' : '▼'} ${Math.abs(d * 100).toLocaleString('th-TH', { maximumFractionDigits: 0 })}%</span>`;
    }
    let sp = '';
    if (spark && spark.length > 1) {
      const mx = Math.max(...spark, 1), w = 96, h = 28, x = i => (i * w / (spark.length - 1)).toFixed(1), y = v => (h - 2 - (h - 4) * v / mx).toFixed(1);
      const pts = spark.map((v, i) => `${x(i)},${y(v)}`).join(' ');
      sp = `<svg class="kc-sp" viewBox="0 0 ${w} ${h}" aria-hidden="true"><polygon points="0,${h} ${pts} ${w},${h}" fill="${color}" fill-opacity=".12"/>`
        + `<polyline points="${pts}" fill="none" stroke="${color}" stroke-width="1.8" stroke-linejoin="round"/>`
        + `<circle cx="${x(spark.length - 1)}" cy="${y(spark[spark.length - 1])}" r="2.6" fill="${color}"/></svg>`;
    }
    return `<div class="kc" style="--kc:${color}"><div class="kc-top"><span class="k">${label}</span>${delta}</div>`
      + `<div class="kc-mid"><span class="v">${value}</span>${sp}</div>${sub ? `<span class="s">${sub}</span>` : ''}</div>`;
  }

  const head = (title, sub) => `<figcaption class="cc-head"><div class="cc-ht"><b class="cc-title">${title}</b><span class="cc-sub">${sub}</span></div></figcaption>`;
  const figure = (cls, inner) => { const el = document.createElement('figure'); el.className = 'cc-card ' + cls; el.innerHTML = inner; return el; };

  /* funnel: each step's bar relative to the first · the ratio to the step before */
  function funnelCard(rows, sub) {
    const top = Math.max(1, rows[0][1]);
    return figure('fn-card', head('เส้นทางการขาย', `${esc(sub)} · นับแต่ละขั้นในช่วงเดียวกัน (ไม่ใช่การตามคนเดียวกัน)`)
      + '<div class="fn">' + rows.map(([lab, n], i) => `<div class="fn-row"><span class="fn-lab">${esc(lab)}</span>`
        + `<span class="fn-bar"><i style="width:${Math.max(2, 100 * n / top)}%"></i></span><b class="num">${fmtNum(n)}</b>`
        + `<span class="fn-r">${i ? pct(n, rows[i - 1][1]) + ' ของขั้นก่อน' : ''}</span></div>`).join('') + '</div>');
  }

  /* taxi applications as a pipeline in process order — the steps that leave the process shown apart */
  const TAXI_STEPS = [['Wait', 'รอติดต่อ / เอกสาร'], ['pre_approve', 'ผ่านเบื้องต้น'], ['Approve', 'อนุมัติ'], ['wait_match_car', 'รอจับคู่รถ'],
    ['wait_contract', 'รอทำสัญญา'], ['check_slip_delivery', 'ตรวจสลิปก่อนส่งมอบ'], ['delivery', 'ส่งมอบแล้ว']];
  const TAXI_OUT = [['Rework', 'ส่งกลับแก้เอกสาร'], ['Reject', 'ไม่ผ่าน'], ['Not_interest', 'ไม่สนใจแล้ว']];
  function pipelineCard(rows, sub) {
    const m = Object.fromEntries(rows), total = rows.reduce((s, r) => s + (r[1] || 0), 0);
    const known = new Set([...TAXI_STEPS, ...TAXI_OUT].map(x => x[0]));
    const other = rows.filter(r => !known.has(r[0]));
    const step = ([k, lab], cls) => `<div class="pl-step ${cls || ''} ${m[k] ? '' : 'zero'}"><b class="num">${fmtNum(m[k] || 0)}</b><span>${lab}</span><small>${pct(m[k] || 0, total)}</small></div>`;
    return figure('pl-card', head('ใบสมัครแท็กซี่อยู่ขั้นไหน', `${esc(sub)} · สถานะปัจจุบันของใบที่สมัครในช่วงนี้ · รวม ${fmtNum(total)} ใบ`)
      + `<div class="pl">${TAXI_STEPS.map(s => step(s, s[0] === 'delivery' ? 'done' : '')).join('<span class="pl-arr" aria-hidden="true">›</span>')}</div>`
      + `<div class="pl-out"><span class="muted small">ออกจากกระบวนการ</span>${TAXI_OUT.map(s => step(s, 'out')).join('')}${other.map(r => step([r[0], r[0]], 'out')).join('')}</div>`);
  }

  /* stock: one segmented bar of today's cars by status */
  const STOCK_COL = { Available: C.aion, Matched: C.taxi, Fleet: C.lead, Unavailable: C.mute, Delivered: C.warn };
  const STOCK_TH = { Available: 'พร้อมขาย', Matched: 'จับคู่ลูกค้าแล้ว', Fleet: 'กันไว้ fleet', Unavailable: 'ยังขายไม่ได้', Delivered: 'ส่งมอบแล้ว' };
  function stockCard(rows, sub) {
    const total = rows.reduce((s, r) => s + r[1], 0) || 1;
    const col = k => STOCK_COL[k] || C.mute, th = k => esc(STOCK_TH[k] || k);
    return figure('st-card', head(`สต็อกรถวันนี้ ${fmtNum(total)} คัน`, esc(sub))
      + `<div class="st-bar">${rows.map(([k, n]) => `<i style="flex:${n} 1 0;background:${col(k)}" title="${th(k)} ${fmtNum(n)} คัน">${n / total >= 0.09 ? pct(n, total) : ''}</i>`).join('')}</div>`
      + `<div class="st-leg">${rows.map(([k, n]) => `<span><i style="background:${col(k)}"></i>${th(k)} <b class="num">${fmtNum(n)}</b> <small>${pct(n, total)}</small></span>`).join('')}</div>`);
  }

  Object.assign(GI, { kcard, funnelCard, pipelineCard, stockCard });
})();
