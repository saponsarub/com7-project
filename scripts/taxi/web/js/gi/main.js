/* js/gi/main.js — GI Sales Pulse: period → GET /api/gi/dashboard → header + board · then wire the chat (loaded last) */
(() => {
  const { $, esc, state, thDate } = GI;

  /* ── period ───────────────────────────────────────────────────── */
  function setPreset(btn) {
    document.querySelectorAll('#presets button').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
    const to = state.bounds ? state.bounds.to : null, d = btn.dataset.days;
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

  /* loading = skeleton tiles in the default layout's shape, so the page doesn't jump */
  function skeleton() {
    $('#board').innerHTML = GI.DEFAULT_LAYOUT.map(x => `<div class="tile sk" data-w="${x.w}"><div class="sk-card ${x.w === 1 ? 'kpi' : ''}"></div></div>`).join('');
  }

  async function load(q) {
    if (!state.data) skeleton(); else $('#board').classList.add('loading');
    const url = '/api/gi/dashboard?' + new URLSearchParams(Object.fromEntries(Object.entries(q).map(([k, v]) => [k, String(v)])));
    let j;
    try { const r = await fetch(url); j = await r.json(); if (!r.ok || j.error) throw new Error(j.error || r.status); }
    catch (e) {
      $('#board').classList.remove('loading');
      $('#board').innerHTML = `<p class="gi-msg">โหลดข้อมูลไม่ได้: ${esc(e.message)}<br><small>ต้องเปิดผ่านเซิร์ฟเวอร์ (run_local.bat) และรัน sync_gicore.py ก่อน</small></p>`;
      return;
    }
    state.data = j; state.bounds = j.bounds; state.from = j.period.from; state.to = j.period.to;
    $('#dFrom').value = j.period.from; $('#dTo').value = j.period.to;
    $('#dFrom').min = $('#dTo').min = j.bounds.from; $('#dFrom').max = $('#dTo').max = j.bounds.to;
    $('#synced').textContent = `GI Core · ดึงล่าสุด ${j.meta.synced_at || '?'}`;
    render(j);
    $('#board').classList.remove('loading');
  }

  function render(j) {
    const days = j.period.days;
    $('#pTitle').textContent = `ภาพรวม ${days.toLocaleString('th-TH')} วัน`;
    $('#pSub').innerHTML = `${thDate(j.period.from)} – ${thDate(j.period.to)}`
      + (j.prev_period ? ` <span class="dot">·</span> ▲▼ เทียบ ${days} วันก่อนหน้า (${thDate(j.prev_period.from)} – ${thDate(j.prev_period.to)})` : '');
    GI.board.render(GI.buildTiles(j));
    $('#foot').innerHTML = `ที่มา: GI Core (MySQL aion) · ยอดรวมรายวัน/รายเดือน ไม่มีข้อมูลส่วนบุคคล · เวลาไทย · ดึง ${esc(j.meta.synced_at || '?')} · ข้อมูลมีตั้งแต่ ${esc(j.bounds.from)}`
      + `<br>สัญญาและเหตุผลยกเลิกนับเป็นรายเดือน (ใช้ทั้งเดือนที่ทับช่วงวันที่) · ใบจอง/แท็กซี่/lead นับรายวัน · การจัดหน้าเก็บในเบราว์เซอร์นี้`;
  }

  document.querySelectorAll('#presets button').forEach(b => b.onclick = () => setPreset(b));
  $('#dFrom').onchange = $('#dTo').onchange = customRange;
  GI.board.wire();
  GI.chat.wire();
  load({ days: 90 });
})();
