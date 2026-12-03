/* js/gi/util.js — shared helpers of the GI page (loaded first) · everything hangs on window.GI
   files: util → cards → tiles → board → chat → main */
window.GI = (() => {
  const $ = s => document.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  // per-viewer conveniences only (layout, pins) — the data always comes from the server
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
  };
  // validated with the dataviz skill's validate_palette.js (light, #fff): each pair drawn together passes CVD, lightness and contrast
  const C = { aion: '#00a332', aion2: '#0a6b2e', taxi: '#0d93d6', taxi2: '#0a5f8c', lead: '#7c3aed', warn: '#d97706', bad: '#d93a40', mute: '#9aa6a0' };
  const TH_M = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.'];
  const thDate = s => { const [y, m, d] = s.split('-'); return `${+d} ${TH_M[+m - 1]} ${y}`; };
  const thMonth = s => { const [y, m] = s.split('-'); return `${TH_M[+m - 1]} ${y.slice(2)}`; };
  const pct = (a, b) => b ? (100 * a / b).toLocaleString('th-TH', { maximumFractionDigits: 1 }) + '%' : '–';
  const html = h => { const d = document.createElement('div'); d.innerHTML = h.trim(); return d.firstElementChild; };
  return { $, esc, store, C, TH_M, thDate, thMonth, pct, html, state: { from: null, to: null, bounds: null, data: null } };
})();
