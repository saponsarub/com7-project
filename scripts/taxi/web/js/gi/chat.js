/* js/gi/chat.js — AI chat of the GI page (POST /api/agent, page "gi")
   The conversation lives here and is sent whole each time; the server answers with the new messages to append.
   Charts the assistant draws can be pinned to the board (GI.board.pin). */
(() => {
  const { $, esc, state } = GI;
  const chat = { history: [], busy: false, abort: null };
  const KEEP_QUESTIONS = 6;
  const EXAMPLES = [
    'สรุปภาพรวมช่วงนี้เป็น KPI ให้หน่อย',
    'ทำแดชบอร์ดใบสมัครแท็กซี่ 6 เดือนล่าสุด',
    'รุ่นไหนยอดจองสูงสุดปีนี้ และอัตรายกเลิกแต่ละรุ่น',
    'ไฟแนนซ์เจ้าไหนปล่อยมากสุด เทียบปีที่แล้ว',
    'status_match แต่ละขั้นหมายถึงอะไร',
    'ทำไมใบสมัครแท็กซี่ส่วนใหญ่ค้างที่ Wait',
  ];

  /* the answer's small markdown: **bold** · `code` · - lists · # headings · | tables | (fallback) */
  function md(s) {
    const lines = esc(s).split('\n');
    let out = '', inList = false, tbl = null;
    const cells = ln => ln.trim().replace(/^\||\|$/g, '').split('|').map(c => c.trim());
    const flushTbl = () => { if (tbl) { out += '<div class="cc-tablewrap"><table class="cc-table">' + tbl.map((r, i) => '<tr>' + r.map(c => i ? `<td>${c}</td>` : `<th>${c}</th>`).join('') + '</tr>').join('') + '</table></div>'; tbl = null; } };
    for (const ln of lines) {
      if (/^\s*\|.*\|\s*$/.test(ln)) { if (!/^\s*\|[\s:|-]+\|\s*$/.test(ln)) (tbl = tbl || []).push(cells(ln)); continue; }
      flushTbl();
      const li = ln.match(/^\s*(?:[-•*]|\d+\.)\s+(.*)/);
      if (li) { if (!inList) { out += '<ul>'; inList = true; } out += `<li>${li[1]}</li>`; continue; }
      if (inList) { out += '</ul>'; inList = false; }
      const h = ln.match(/^#{1,4}\s+(.*)/);
      out += h ? `<b>${h[1]}</b><br>` : ln + '<br>';
    }
    flushTbl();
    if (inList) out += '</ul>';
    return out.replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/`([^`]+)`/g, '<code>$1</code>').replace(/(<br>)+$/, '').replace(/^(<br>)+/, '');
  }

  function addMsg(who, inner, extra) {
    const el = document.createElement('div');
    el.className = 'msg ' + who;
    el.innerHTML = inner;
    (extra || []).forEach(x => el.appendChild(x));
    $('#chatLog').appendChild(el);
    el.scrollIntoView({ block: 'end', behavior: 'smooth' });
    return el;
  }
  function hello() {
    const chips = EXAMPLES.map(q => `<button type="button" class="chip" data-ask="${esc(q)}">${esc(q)}</button>`).join('');
    addMsg('bot hello', '<b>ถามเรื่องยอดจอง สัญญา แท็กซี่ EV7 หรือสต็อกได้เลย</b><br>สั่ง “ทำแดชบอร์ด …” แล้วกด <b>ปักไว้</b> ใต้กราฟ เพื่อเก็บไว้บนหน้านี้<div class="chips">' + chips + '</div>');
  }
  function chartEl(spec) {
    const act = document.createElement('div'); act.className = 'cc-actions';
    const b = document.createElement('button'); b.type = 'button'; b.textContent = '📌 ปักไว้บนแดชบอร์ด';
    b.onclick = () => { b.textContent = GI.board.pin(spec) ? 'ปักแล้ว ✓' : 'ปักไว้แล้ว'; b.disabled = true; };
    act.appendChild(b);
    return renderChart(spec, { actions: act });
  }
  function copyBtn(text) {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'msg-copy'; b.textContent = 'คัดลอก';
    b.onclick = async () => { try { await navigator.clipboard.writeText(text); b.textContent = 'คัดลอกแล้ว ✓'; } catch (e) { b.textContent = 'คัดลอกไม่ได้'; } };
    return b;
  }

  const isQuestion = m => m.role === 'user' && typeof m.content === 'string';
  function trim() {          // keep the last questions; cut only at a plain question so tool pairs stay together
    const starts = chat.history.map((m, i) => isQuestion(m) ? i : -1).filter(i => i >= 0);
    if (starts.length > KEEP_QUESTIONS) chat.history = chat.history.slice(starts[starts.length - KEEP_QUESTIONS]);
  }
  function setBusy(on) {
    chat.busy = on;
    const b = $('#chatSend');
    b.classList.toggle('stop', on);
    b.setAttribute('aria-label', on ? 'หยุด' : 'ส่ง');
    b.title = on ? 'หยุดคำถามนี้' : 'ส่ง (Enter)';
  }

  async function ask(q) {
    if (chat.busy || !q) return;
    setBusy(true);
    addMsg('me', esc(q).replace(/\n/g, '<br>'));
    const t0 = Date.now();
    const wait = addMsg('bot wait', '<span class="typing" aria-hidden="true"><i></i><i></i><i></i></span><span class="wait-t">กำลังดูข้อมูล…</span>');
    const tick = setInterval(() => { wait.querySelector('.wait-t').textContent = `กำลังดูข้อมูล… ${Math.round((Date.now() - t0) / 1000)} วิ`; }, 1000);
    const mark = chat.history.length;
    // page context in compact English (Thai costs 2–3× the tokens) — sent once inside the question, so earlier turns never change
    chat.history.push({ role: 'user', content: `[page: period ${state.from || '?'} → ${state.to || '?'}]\n${q}` });
    const texts = [], charts = [];
    let cost = 0, left = null;
    try {
      for (let step = 0; step < 4; step++) {
        chat.abort = new AbortController();
        const t = setTimeout(() => chat.abort.abort('timeout'), 150000);
        const r = await fetch('/api/agent', { method: 'POST', headers: { 'Content-Type': 'application/json' }, signal: chat.abort.signal,
          body: JSON.stringify({ page: 'gi', messages: chat.history }) }).finally(() => clearTimeout(t));
        let j = null; try { j = await r.json(); } catch (e) { /* not json */ }
        if (!r.ok || !j || j.error) throw new Error((j && j.error) || 'server ' + r.status);
        chat.history.push(...j.messages);
        j.messages.filter(m => m.role === 'assistant').forEach(m => m.content.forEach(b => { if (b.type === 'text' && b.text.trim()) texts.push(b.text.trim()); }));
        charts.push(...(j.charts || []));
        cost += j.cost_usd || 0; left = j.budget_left_usd;
        if (j.stop_reason !== 'tool_use') { if (j.stop_reason === 'refusal' && !texts.length) texts.push('ผู้ช่วยตอบคำถามนี้ไม่ได้'); break; }
      }
      trim();
      const text = texts.join('\n\n') || '…';
      const meta = document.createElement('div'); meta.className = 'msg-meta';
      meta.innerHTML = `<span>~$${cost.toFixed(3)} · ${Math.round((Date.now() - t0) / 1000)} วิ${left != null ? ` · งบวันนี้เหลือ $${left.toFixed(2)}` : ''}</span>`;
      meta.appendChild(copyBtn(text));
      wait.remove();
      addMsg('bot', md(text), charts.map(chartEl).concat([meta]));
    } catch (e) {
      chat.history.length = mark;                 // forget the failed question entirely
      wait.remove();
      // abort(reason) rejects fetch with the reason itself ('timeout' / 'stop'); older browsers throw an AbortError
      const reason = typeof e === 'string' ? e : e && e.name === 'AbortError' ? 'stop' : null;
      if (reason === 'stop') addMsg('bot err', 'หยุดคำถามนี้แล้ว');
      else addMsg('bot err', 'ตอบไม่ได้: ' + esc(reason === 'timeout' ? 'หมดเวลา — ลองถามให้แคบลง' : (e && e.message) || String(e)));
    } finally {
      clearInterval(tick); chat.abort = null; setBusy(false);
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

  function toggle(open) {
    document.body.classList.toggle('chat-closed', !open);
    $('#askBtn').setAttribute('aria-expanded', String(open));
    if (open) setTimeout(() => $('#chatQ').focus(), 30);
  }

  function wire() {
    const ta = $('#chatQ');
    $('#askBtn').onclick = () => toggle(document.body.classList.contains('chat-closed'));
    $('#chatX').onclick = () => toggle(false);
    $('#chatReset').onclick = () => { if (chat.busy) return; chat.history = []; $('#chatLog').innerHTML = ''; hello(); ta.focus(); };
    ta.addEventListener('input', () => { ta.style.height = 'auto'; ta.style.height = Math.min(140, ta.scrollHeight) + 'px'; });
    ta.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('#chatForm').requestSubmit(); } });
    $('#chatForm').onsubmit = e => {
      e.preventDefault();
      if (chat.busy) { if (chat.abort) chat.abort.abort('stop'); return; }       // the send button is a stop button while busy
      const q = ta.value.trim(); ta.value = ''; ta.style.height = 'auto'; ask(q);
    };
    $('#chatLog').addEventListener('click', e => { const s = e.target.closest('[data-ask]'); if (s) ask(s.dataset.ask); });
    document.addEventListener('keydown', e => {                                   // "/" = jump to the question box
      if (e.key === '/' && !/^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement.tagName)) { e.preventDefault(); toggle(true); }
    });
    if (matchMedia('(max-width: 900px)').matches) toggle(false);
    hello(); detect();
  }

  GI.chat = { wire, ask };
})();
