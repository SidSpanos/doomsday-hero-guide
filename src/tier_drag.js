/* [BUILD CHANGE 31] Drag heroes between tier rows (mouse: drag; touch: press and hold, then drag).
   Your layout is kept in localStorage per list; auto tiers still apply to heroes you haven't moved. */
(function () {
  const css = document.createElement('style');
  css.textContent = '.dls-drag-ghost{position:fixed;z-index:9999;pointer-events:none;opacity:.85;transform:translate(-50%,-50%) scale(1.08);filter:drop-shadow(0 6px 14px #000c)}'
    + '.dls-dragging{opacity:.25}.dls-drop{outline:2px dashed #ffe04a;outline-offset:-3px}.dls-own{position:absolute;bottom:22px;left:4px;font-size:.62rem}'
    + '[data-k]{touch-action:pan-y;-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}[data-k] img{-webkit-user-drag:none;user-drag:none;pointer-events:none}';
  document.head.appendChild(css);

  /* layout store: { t: {key: tier}, o: {tier: [keys in order]} } */
  window.dlsTierOwn = function (store) {
    const read = () => { try { return JSON.parse(localStorage.getItem(store) || 'null') || { t: {}, o: {} }; } catch (e) { return { t: {}, o: {} }; } };
    const write = v => { try { localStorage.setItem(store, JSON.stringify(v)); } catch (e) {} };
    return {
      moved: () => Object.keys(read().t),
      apply(rows) {   // rows: auto tiers [[key,...],...] -> your tiers
        const own = read(), auto = {}, out = rows.map(() => []);
        rows.forEach((r, t) => r.forEach((k, i) => auto[k] = [t, i]));
        Object.keys(auto).forEach(k => { const t = k in own.t && own.t[k] < rows.length ? own.t[k] : auto[k][0]; out[t].push(k); });
        out.forEach((r, t) => { const o = own.o[t] || []; r.sort((a, b) => { const x = o.indexOf(a), y = o.indexOf(b);
          return (x < 0 ? 1e6 + auto[a][1] : x) - (y < 0 ? 1e6 + auto[b][1] : y); }); });
        return out;
      },
      save(key, tier, order) { const v = read(); v.t[key] = tier; v.o[tier] = order;
        Object.keys(v.o).forEach(t => { if (+t !== tier) v.o[t] = v.o[t].filter(k => k !== key); }); write(v); },
      reset() { try { localStorage.removeItem(store); } catch (e) {} },
    };
  };

  /* box: the .tl element (rows = box.querySelectorAll('.tlr'), items = [data-k]); onDrop(key, tier, orderedKeys) */
  window.dlsTierDrag = function (box, onDrop) {
    if (box.dataset.drag) { box._onDrop = onDrop; return; }
    box.dataset.drag = 1; box._onDrop = onDrop;
    let st = null, justDragged = 0;
    const rowAt = (x, y) => { const el = document.elementFromPoint(x, y); return el && el.closest('.tlr'); };
    const begin = () => {
      st.on = true; st.el.classList.add('dls-dragging');
      const g = st.el.cloneNode(true); g.classList.add('dls-drag-ghost'); g.classList.remove('dls-dragging'); document.body.appendChild(g); st.g = g; move(st.x, st.y);
    };
    const move = (x, y) => {
      st.x = x; st.y = y; if (!st.on) return;
      st.g.style.left = x + 'px'; st.g.style.top = y + 'px';
      box.querySelectorAll('.dls-drop').forEach(r => r.classList.remove('dls-drop'));
      const r = rowAt(x, y); if (r && box.contains(r)) r.classList.add('dls-drop');
      const vh = window.innerHeight; if (y < 40) window.scrollBy(0, -12); else if (y > vh - 40) window.scrollBy(0, 12);
    };
    const end = cancel => {
      if (!st) return; clearTimeout(st.hold);
      if (st.on) {
        st.g.remove(); st.el.classList.remove('dls-dragging'); box.querySelectorAll('.dls-drop').forEach(r => r.classList.remove('dls-drop'));
        const r = !cancel && rowAt(st.x, st.y);
        if (r && box.contains(r)) {
          const rows = [...box.querySelectorAll('.tlr')], tier = rows.indexOf(r), key = st.el.dataset.k;
          const items = [...r.querySelectorAll('[data-k]')].filter(e => e !== st.el);
          let at = items.findIndex(e => { const b = e.getBoundingClientRect(); return st.y < b.top || (st.y <= b.bottom && st.x < b.left + b.width / 2); });
          if (at < 0) at = items.length;
          const order = items.map(e => e.dataset.k); order.splice(at, 0, key);
          const before = [...r.querySelectorAll('[data-k]')].map(e => e.dataset.k);   // nothing changed: don't mark as moved
          if (!(before.includes(key) && before.join() === order.join())) box._onDrop(key, tier, order);
        }
        justDragged = Date.now();
      }
      st = null;
    };
    box.addEventListener('pointerdown', e => {
      const el = e.target.closest('[data-k]'); if (!el || !box.contains(el) || e.button > 0) return;
      st = { el, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, on: false, touch: e.pointerType !== 'mouse' };
      if (st.touch) st.hold = setTimeout(() => { if (st && !st.on) { begin(); if (navigator.vibrate) navigator.vibrate(15); } }, 300);
    });
    window.addEventListener('pointermove', e => {
      if (!st) return;
      if (!st.on) { const d = Math.hypot(e.clientX - st.x0, e.clientY - st.y0);
        if (st.touch) { if (d > 8) { clearTimeout(st.hold); st = null; } return; }   // finger moved first = scrolling
        if (d > 6) begin(); }
      move(e.clientX, e.clientY);
    });
    window.addEventListener('touchmove', e => { if (st && st.on) e.preventDefault(); }, { passive: false });
    window.addEventListener('pointerup', () => end(false));
    window.addEventListener('pointercancel', () => end(!(st && st.on && st.touch)));   // a cancelled mouse drag never drops
    box.addEventListener('dragstart', e => e.preventDefault());   // stop the browser's own image drag
    window.addEventListener('contextmenu', e => { if (st) e.preventDefault(); });
    window.addEventListener('click', e => { if (Date.now() - justDragged < 350) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
  };
})();
