/* js/gi/tiles.js — every tile the dashboard can show, built from one /api/gi/dashboard response
   GI.buildTiles(j) → { id: { group, title, w, make() } } · make() returns an element, or nothing when the period has no data
   Add a tile: one line here (+ its numbers in server/gi_store.dashboard if they are new) */
(() => {
  const { esc, C, pct, html, thDate, thMonth, kcard, funnelCard, pipelineCard, stockCard } = GI;

  GI.GROUPS = { aion: 'ขายรถ Aion', taxi: 'แท็กซี่ EV7', lead: 'ลีดและสต็อก', pin: 'ปักจากแชท' };
  // what a first visit shows: the overall picture in 11 tiles (the library has the rest)
  GI.DEFAULT_LAYOUT = [
    ['kpi-bookings', 1], ['kpi-contracts', 1], ['kpi-taxi', 1], ['kpi-delivered', 1],
    ['line-sales', 2], ['funnel', 2],
    ['pipeline', 4],
    ['sun-booking', 2], ['stack-contract', 2],
    ['bar-taxi', 2], ['stock', 2],
  ].map(([id, w]) => ({ id, w }));

  // [[parent, child, n]] → sunburst tree
  const tree = rows => { const m = new Map(); rows.forEach(([p, c, n]) => { if (!m.has(p)) m.set(p, []); m.get(p).push({ name: c, value: n }); });
    return [...m].map(([name, children]) => ({ name, children })); };
  // [[ym, category, n]] → heatmap (rows = categories by total, columns = months)
  const heat = rows => { const ms = [...new Set(rows.map(r => r[0]))].sort(), tot = new Map();
    rows.forEach(([, c, n]) => tot.set(c, (tot.get(c) || 0) + n));
    const ys = [...tot].sort((a, b) => b[1] - a[1]).map(x => x[0]);
    const at = new Map(rows.map(([m2, c, n]) => [m2 + '|' + c, n]));
    return { labels: ms.map(thMonth), y_labels: ys, matrix: ys.map(c => ms.map(m2 => at.get(m2 + '|' + c) || 0)) }; };

  GI.buildTiles = j => {
    const k = j.kpi, p = j.kpi_prev || {}, m = j.monthly;
    const sub = `${thDate(j.period.from)} – ${thDate(j.period.to)}`;
    const months = m.months.map(thMonth);
    const hb = (title, rows, unit, color) => renderChart({ kind: 'hbar', title, subtitle: sub, unit, labels: rows.map(r => r[0]), series: [{ name: title, values: rows.map(r => r[1]), color }] });
    const donut = (title, rows, unit, s2, colors) => renderChart({ kind: 'donut', title, subtitle: s2, unit, labels: rows.map(r => r[0]), series: [{ name: title, values: rows.map(r => r[1]) }], colors });
    const kpi = o => html(kcard(o));
    const cmm = j.contract_mode_monthly, cms = [...new Set(cmm.map(r => r[0]))].sort();
    const cmv = mode => cms.map(ym => (cmm.find(r => r[0] === ym && r[1] === mode) || [0, 0, 0])[2]);
    const wait = (j.taxi_by_status.find(r => r[0] === 'Wait') || [0, 0])[1];
    const assess = j.taxi_assessment.filter(r => r[0] !== '-');
    const T = (group, title, w, make) => ({ group, title, w, make });

    const tiles = {
      // ── Aion car sales
      'kpi-bookings': T('aion', 'ตัวเลข · ใบจองรถ', 1, () => kpi({ label: 'ใบจองรถ', value: fmtNum(k.bookings), cur: k.bookings, prev: p.bookings, spark: m.bookings, color: C.aion,
        sub: `ยกเลิก ${pct(k.bookings_cancelled, k.bookings)} · fleet ${fmtNum(k.fleet_bookings)}` })),
      'kpi-contracts': T('aion', 'ตัวเลข · สัญญา (ยอดขาย)', 1, () => kpi({ label: 'สัญญา (ยอดขาย)', value: fmtNum(k.contracts), cur: k.contracts, prev: p.contracts, spark: m.contracts, color: C.aion2,
        sub: `ไฟแนนซ์ ${pct(k.contracts_leasing, k.contracts)} · เงินสด ${pct(k.contracts - k.contracts_leasing, k.contracts)}` })),
      'kpi-price': T('aion', 'ตัวเลข · ราคารถเฉลี่ย', 1, () => kpi({ label: 'ราคารถเฉลี่ย / สัญญา', value: k.avg_price ? fmtNum(k.avg_price) : '–',
        cur: k.avg_price, prev: p.avg_price, color: C.aion, sub: 'บาท · เฉพาะสัญญาที่กรอกราคา' })),
      'kpi-deposit': T('aion', 'ตัวเลข · มัดจำรวม', 1, () => kpi({ label: 'มัดจำรวม', value: fmtNum(k.deposit, 'บาท'), cur: k.deposit, prev: p.deposit, color: C.aion, sub: 'จากใบจองในช่วงนี้' })),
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
      'kpi-taxi': T('taxi', 'ตัวเลข · ใบสมัครแท็กซี่', 1, () => kpi({ label: 'ใบสมัครแท็กซี่', value: fmtNum(k.taxi_apps), cur: k.taxi_apps, prev: p.taxi_apps, spark: m.taxi_apps, color: C.taxi,
        sub: `อนุมัติขึ้นไป ${pct(k.taxi_approved_or_later, k.taxi_apps)}` })),
      'kpi-approved': T('taxi', 'ตัวเลข · ผ่านอนุมัติขึ้นไป', 1, () => kpi({ label: 'ผ่านอนุมัติขึ้นไป', value: fmtNum(k.taxi_approved_or_later), cur: k.taxi_approved_or_later, prev: p.taxi_approved_or_later, color: C.taxi,
        sub: `${pct(k.taxi_approved_or_later, k.taxi_apps)} ของใบที่สมัคร` })),
      'kpi-delivered': T('taxi', 'ตัวเลข · แท็กซี่ส่งมอบแล้ว', 1, () => kpi({ label: 'แท็กซี่ส่งมอบแล้ว', value: fmtNum(k.taxi_delivered), cur: k.taxi_delivered, prev: p.taxi_delivered, spark: m.taxi_delivered, color: C.taxi2,
        sub: `${pct(k.taxi_delivered, k.taxi_apps)} ของใบที่สมัคร · ยังรอ ${fmtNum(wait)}` })),
      'kpi-wait': T('taxi', 'ตัวเลข · ยังรอติดต่อ / เอกสาร', 1, () => kpi({ label: 'ยังรอติดต่อ / เอกสาร', value: fmtNum(wait), color: C.warn, sub: 'ใบที่ยังอยู่ขั้นแรก' })),
      'pipeline': T('taxi', 'ใบสมัครแท็กซี่อยู่ขั้นไหน (pipeline)', 4, () => pipelineCard(j.taxi_by_status, sub)),
      'bar-taxi': T('taxi', 'ใบสมัครแท็กซี่รายเดือน', 2, () => months.length > 1 && renderChart({ kind: 'bar', title: 'ใบสมัครแท็กซี่รายเดือน', subtitle: 'ส่งมอบ = สถานะปัจจุบันของใบที่สมัครเดือนนั้น', unit: 'ใบ', labels: months,
        series: [{ name: 'สมัคร', values: m.taxi_apps, color: C.taxi }, { name: 'ส่งมอบแล้ว', values: m.taxi_delivered, color: C.taxi2 }] })),
      'sun-taxi': T('taxi', 'ผู้สมัครแท็กซี่มาจากไหน (sunburst)', 2, () => j.taxi_tree.length && renderChart({ kind: 'sunburst', title: 'ผู้สมัครแท็กซี่มาจากไหน', subtitle: sub + ' · วงใน = แหล่ง · วงนอก = ช่องทาง', unit: 'ใบ', tree: tree(j.taxi_tree) })),
      'donut-assess': T('taxi', 'ความสนใจที่ sales ประเมิน (donut)', 2, () => assess.length && donut('ความสนใจที่ sales ประเมิน', assess, 'ใบ', sub + ' · HOT = พร้อมสุด',
        assess.map(r => ({ HOT: '#c2255c', WARM: '#d97706', COOL: '#0d93d6', LOST: '#9aa6a0' })[r[0]]))),
      // ── leads & stock
      'kpi-interest': T('lead', 'ตัวเลข · ความสนใจ (lead)', 1, () => kpi({ label: 'ความสนใจ (lead)', value: fmtNum(k.interests), cur: k.interests, prev: p.interests, color: C.lead, sub: `ทดลองขับ ${fmtNum(k.testdrives)}` })),
      'kpi-stock': T('lead', 'ตัวเลข · สต็อกพร้อมขาย', 1, () => kpi({ label: 'สต็อกพร้อมขาย', value: fmtNum(k.stock_available), color: C.aion, sub: `จาก ${fmtNum(k.stock_total)} คัน · ณ วันที่ดึง` })),
      'donut-interest': T('lead', 'ลูกค้าที่สนใจมาจากช่องทางไหน (donut)', 2, () => donut('ลูกค้าที่สนใจรถ มาจากช่องทางไหน', j.interest_by_channel, 'ราย', sub,
        j.interest_by_channel.map((r, i) => /^(อื่นๆ|รวมที่เหลือ)/.test(r[0]) ? '#9aa6a0' : ['#7c3aed', '#00a332', '#0d93d6', '#d97706', '#c2255c'][i]))),   // order passes validate_palette.js incl. the wrap-around pair
      'heat-interest': T('lead', 'ความสนใจรายเดือน × ช่องทาง (heatmap)', 2, () => j.interest_heat.length && renderChart(Object.assign({ kind: 'heatmap', title: 'ความสนใจรายเดือน × ช่องทาง', subtitle: 'สีเข้ม = มาก', unit: 'ราย', color: C.lead }, heat(j.interest_heat)))),
      'stock': T('lead', 'สต็อกรถวันนี้', 2, () => stockCard(j.stock_by_status, `ณ วันที่ดึงข้อมูล ${j.meta.synced_at || ''} (ไม่ขึ้นกับช่วงวันที่)`)),
    };
    GI.pins().forEach(spec => { tiles['pin:' + spec.id] = T('pin', spec.title, 2, () => renderChart(spec)); });
    return tiles;
  };
})();
