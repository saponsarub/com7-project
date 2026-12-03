/* js/assistant/chat.js — the chat drawer: messages · example questions · [[car:<id>]] → clickable plate
   uses: agent.js
   provides: Chat (init · open · close · send · reset · remember · restore · hasTalk) · ASK_EXAMPLES */

const ASK_EXAMPLES = [
  'How many cars are in Phuket now?',
  'Fleet overview right now',
  'Which cars left the zone today?',
  'EV chargers near Siam',
  'รถว่างแถวบางนามีกี่คัน',
  'ที่ชาร์จใกล้หาดใหญ่',
  'When are the most cars on a trip?',
];
const Chat = {
  busy: false,
  saved: null,            // the map before the assistant changed it — closing the chat puts it back
  init() {
    $('#askBtn').innerHTML = `${ICON.spark}<span>Ask</span>`;
    $('#askBtn').onclick = () => document.body.classList.contains('chat-open') ? this.close() : this.open();
    $('#chatX').innerHTML = ICON.x;
    $('#chatX').onclick = () => this.close();
    $('#chatReset').onclick = () => { if (!this.restore()) UI_ACT.clear(); this.reset(); renderLegend(); };
    $('#chatSend').innerHTML = ICON.send;
    const ta = $('#chatQ');
    ta.addEventListener('input', () => { ta.style.height = 'auto'; ta.style.height = Math.min(120, ta.scrollHeight) + 'px'; });
    ta.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); $('#chatForm').requestSubmit(); } });
    $('#chatForm').onsubmit = e => { e.preventDefault(); const q = ta.value.trim(); if (q) { ta.value = ''; ta.style.height = 'auto'; this.send(q); } };
    $('#chatLog').addEventListener('click', e => {
      const b = e.target.closest('[data-car]'); if (b) { this.remember(); selectVehicle(+b.dataset.car, true); }
      const s = e.target.closest('[data-ask]'); if (s) this.send(s.dataset.ask);
    });
    this.hello();
    Agent.detect().then(m => this.badge(m));
    this.badge('offline');
  },
  /* forget the conversation (the AI's history too) and start over with the welcome message */
  reset() { Agent.reset(); $('#chatLog').innerHTML = ''; this.saved = null; this.hello(); },
  /* before the first answer moves the map: note what the user was looking at (once per chat session) */
  remember() {
    if (this.saved) return;
    const c = map.getCenter();
    this.saved = { a: S.a, b: S.b, bEnd: S.b >= D.meta.tmax, T: S.T, live: isLive(), zone: S.zone, ev: S.ev, choro: S.choro,
      pt: S.pt, basemap: S.basemap, panel: S.panel, sel: S.sel, others: S.others, trk: S.trk, trkFrom: S.trkFrom,
      cam: { center: [c.lng, c.lat], zoom: map.getZoom(), bearing: map.getBearing(), pitch: map.getPitch() } };
  },
  /* put the map back as it was before the chat: time · period · zone · layers · selected car · panel · camera
     returns false when the chat never changed the map */
  restore() {
    const s = this.saved;
    this.saved = null;
    if (!s) return false;
    S.highlight = null; EV_FOCUS = [];
    if (S.zone !== s.zone) { S.zone = s.zone; buildZoneGeo(); const z = $('#zoneSel'); if (z) z.value = s.zone; }
    S.ev = s.ev; S.choro = s.choro; S.pt = s.pt;
    if (S.basemap !== s.basemap) setBasemap(s.basemap);
    S.a = s.a; S.b = s.bEnd ? D.meta.tmax : s.b;          // live data may have grown while the chat was open
    S.trk = s.trk;
    selectVehicle(s.sel, false, s.others);
    S.trkFrom = s.trkFrom;
    if (S.panel !== s.panel) openPanel(s.panel);
    refresh('range');
    if (s.live) goLive(); else setT(s.T);
    map.jumpTo(s.cam);           // a jump, not an animation: a late resize or an answer still flying could cut an animation short
    syncMapTools(); renderLegend();
    return true;
  },
  hasTalk: () => !!$('#chatLog .msg.me'),
  badge(m) {
    const b = $('#aiMode');
    b.textContent = m === 'ai' ? 'AI agent' : 'Offline';
    b.className = 'badge ' + (m === 'ai' ? 'ai' : '');
    b.title = m === 'ai' ? 'Answers by Claude through your server. Plates are replaced by codes before sending.'
      : 'Rule-based answers computed in this browser. No data leaves the page.';
  },
  hello() {
    this.add('bot', `Hi — I answer questions about the fleet in English or Thai, and show the answer on the map.\n`
      + `I can't control vehicles. Try one of these:`, ASK_EXAMPLES.slice(0, 6));
  },
  open(q) {
    document.body.classList.add('chat-open');
    $('#chat').hidden = false;
    $('#askBtn').setAttribute('aria-expanded', 'true');
    if (map) requestAnimationFrame(() => map.resize());       // the map just got narrower (chat column) — size it before any answer moves it
    if (q) this.send(q); else setTimeout(() => $('#chatQ').focus(), 50);
  },
  /* leaving the chat ends the session: the map goes back to how it was before the first question, the conversation starts over */
  close() {
    document.body.classList.remove('chat-open');
    $('#chat').hidden = true;
    $('#askBtn').setAttribute('aria-expanded', 'false');
    $('#askBtn').focus();
    if (map) map.resize();       // the map just got wider (no chat column) — size it now, or the move back is cut short
    if (this.restore() || this.hasTalk()) this.reset();
  },
  add(who, text, sugg, note) {
    const el = document.createElement('div');
    el.className = 'msg ' + who;
    el.innerHTML = (who === 'me' ? esc(text).replace(/\n/g, '<br>') : richText(text))
      + (note ? `<div class="note">${esc(note)}</div>` : '')
      + (sugg ? `<div class="chips">${sugg.map(s => `<button type="button" class="chip" data-ask="${esc(s)}">${esc(s)}</button>`).join('')}</div>` : '');
    $('#chatLog').appendChild(el);
    el.scrollIntoView({ block: 'end', behavior: 'smooth' });
    return el;
  },
  async send(q) {
    if (this.busy) return;
    if (!document.body.classList.contains('chat-open')) this.open();
    this.busy = true; $('#chatSend').disabled = true;
    this.remember();
    this.add('me', q);
    const wait = this.add('bot wait', '');
    wait.innerHTML = '<span class="typing" aria-hidden="true"><i></i><i></i><i></i></span><span class="wait-t">Thinking…</span>';
    const t0 = Date.now();
    const tick = setInterval(() => { wait.querySelector('.wait-t').textContent = `Thinking… ${Math.round((Date.now() - t0) / 1000)} s`; }, 1000);
    try {
      const r = await Agent.ask(q);
      wait.remove();
      const el = this.add('bot', r.text, null, r.note);
      if (r.charts && typeof renderChart === 'function') r.charts.forEach(c => el.appendChild(renderChart(c)));
    } catch (e) {
      wait.remove();
      this.add('bot', 'Something went wrong: ' + e.message);
      showErr('assistant', e);
    } finally {
      clearInterval(tick);
      this.busy = false; $('#chatSend').disabled = false;
      renderLegend();
    }
  },
};
/* assistant text → HTML: escape, then **bold**, line breaks, [[car:<id>]] → plate button */
function richText(s) {
  return esc(s)
    .replace(/\[\[car:(\d+)\]\]/g, (_, v) => +v < NV ? `<button type="button" class="carchip" data-car="${v}" title="Show this vehicle">${esc(plateOf(+v))}</button>` : 'unknown vehicle')
    .replace(/\*\*(.+?)\*\*/g, '<b>$1</b>')
    .replace(/\n/g, '<br>');
}
