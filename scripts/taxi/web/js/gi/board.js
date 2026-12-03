/* js/gi/board.js — the board: every chart is a tile · drag ⠿ to move · ¼ ½ ¾ full · hide · add back from the library · pin from chat
   the layout [{id, w}] and pinned charts are per-viewer conveniences kept in localStorage (data always comes from the server) */
(() => {
  const { $, esc, store } = GI;
  const LAYOUT_KEY = 'gi.layout.v2', PIN_KEY = 'gi.pins.v1';
  const SIZE_TXT = { 1: '¼', 2: '½', 3: '¾', 4: 'เต็ม' };
  let TILES = {};

  const layout = () => store.get(LAYOUT_KEY, null) || GI.DEFAULT_LAYOUT.map(x => ({ ...x }));
  const saveLayout = l => store.set(LAYOUT_KEY, l);
  GI.pins = () => store.get(PIN_KEY, []);

  function tileEl(x, t, card) {
    const tile = document.createElement('div');
    tile.className = 'tile'; tile.dataset.id = x.id; tile.dataset.w = x.w; tile.dataset.g = t.group;
    tile.innerHTML = `<div class="t-bar"><button type="button" class="t-grip" title="ลากเพื่อย้าย" aria-label="ย้าย ${esc(t.title)}">⠿</button>`
      + `<button type="button" class="t-size" title="เปลี่ยนความกว้าง" aria-label="ความกว้าง ${SIZE_TXT[x.w]}">${SIZE_TXT[x.w]}</button>`
      + `<button type="button" class="t-x" title="ซ่อน (เพิ่มกลับได้ที่ ＋ เพิ่มกราฟ)" aria-label="ซ่อน ${esc(t.title)}">×</button></div>`;
    tile.appendChild(card);
    return tile;
  }

  function render(tiles) {
    if (tiles) TILES = tiles;
    const board = $('#board');
    board.innerHTML = '';
    layout().filter(x => TILES[x.id]).forEach(x => {
      let card = null;
      try { card = TILES[x.id].make(); } catch (e) { card = null; }
      if (card) board.appendChild(tileEl(x, TILES[x.id], card));        // no data for this period → skip quietly
    });
    if (!board.children.length) board.innerHTML = '<p class="gi-msg">ยังไม่มีกราฟบนหน้า — กด ＋ เพิ่มกราฟ</p>';
    if (window.Sortable && !board._sortable) {
      board._sortable = Sortable.create(board, { handle: '.t-grip', animation: 160, ghostClass: 'tile-ghost', chosenClass: 'tile-chosen',
        onEnd: () => {
          const all = layout(), byId = new Map(all.map(x => [x.id, x]));
          const shown = [...board.querySelectorAll('.tile')].map(e => e.dataset.id);
          saveLayout(shown.map(id => byId.get(id)).concat(all.filter(x => !shown.includes(x.id))));   // keep tiles that had no data in this period
        } });
    }
  }

  function onBoardClick(e) {
    const tile = e.target.closest('.tile'); if (!tile) return;
    const id = tile.dataset.id, l = layout(), x = l.find(y => y.id === id);
    if (e.target.closest('.t-size') && x) {
      x.w = x.w % 4 + 1; saveLayout(l);
      tile.dataset.w = x.w;
      const b = tile.querySelector('.t-size'); b.textContent = SIZE_TXT[x.w]; b.setAttribute('aria-label', 'ความกว้าง ' + SIZE_TXT[x.w]);
    } else if (e.target.closest('.t-x')) {
      saveLayout(l.filter(y => y.id !== id)); tile.remove();
    }
  }

  /* library: every tile by group, tick = on the page */
  function openLibrary() {
    const on = new Set(layout().map(x => x.id)), by = {};
    Object.entries(TILES).forEach(([id, t]) => (by[t.group] = by[t.group] || []).push([id, t]));
    $('#libList').innerHTML = Object.keys(GI.GROUPS).filter(g => by[g]).map(g => `<fieldset data-g="${g}"><legend>${GI.GROUPS[g]}</legend>`
      + by[g].map(([id, t]) => `<label><input type="checkbox" id="lib-${esc(id)}" data-id="${esc(id)}" ${on.has(id) ? 'checked' : ''}> ${esc(t.title)}</label>`).join('') + '</fieldset>').join('');
    $('#lib').showModal();
  }
  function onLibraryChange(e) {
    const c = e.target.closest('input[data-id]'); if (!c) return;
    const id = c.dataset.id, l = layout();
    saveLayout(c.checked ? l.filter(x => x.id !== id).concat([{ id, w: TILES[id].w }]) : l.filter(x => x.id !== id));
    render();
  }

  /* a chart from the chat becomes a tile */
  function pin(spec) {
    const p = GI.pins();
    if (p.some(x => x.id && x.id === spec.id)) return false;
    const s = Object.assign({}, spec, { subtitle: (spec.subtitle ? spec.subtitle + ' · ' : '') + 'ปักเมื่อ ' + new Date().toLocaleDateString('th-TH') });
    p.push(s); store.set(PIN_KEY, p);
    TILES['pin:' + s.id] = { group: 'pin', title: s.title, w: 2, make: () => renderChart(s) };
    saveLayout(layout().concat([{ id: 'pin:' + s.id, w: 2 }]));
    render();
    return true;
  }

  function reset() {
    if (confirm('คืนหน้าเป็นแบบเริ่มต้น? (กราฟที่ปักจากแชทยังอยู่ในรายการ ＋ เพิ่มกราฟ)')) { saveLayout(GI.DEFAULT_LAYOUT.map(x => ({ ...x }))); render(); }
  }

  function wire() {
    $('#board').addEventListener('click', onBoardClick);
    $('#libBtn').onclick = openLibrary;
    $('#libX').onclick = () => $('#lib').close();
    $('#lib').addEventListener('click', e => { if (e.target === $('#lib')) $('#lib').close(); });     // click outside = close
    $('#libList').addEventListener('change', onLibraryChange);
    $('#resetBtn').onclick = reset;
  }

  GI.board = { render, pin, wire };
})();
