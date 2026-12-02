<script>/* [BUILD CHANGE 19] Talent trees drawn like the game: hero at the bottom centre, RED tree grows up, YELLOW grows left,
   BLUE grows right. Same node graph as strategy.json; within each tree the first branch (lowest node ids) sits on the
   left of the red tree and on top of the yellow and blue trees, as in game.
   dlsTalentTree({ trees: [[treeObj, 'red'|'yellow'|'blue'], ...], info: (tree, node) => ({ on, badge, attrs }), hero: { img, name } }) -> SVG html */
window.dlsTalentTree = function (cfg) {
  const COL = { red: '#ff4d4d', yellow: '#ffb84d', blue: '#4da6ff' }, STEP = 74, R0 = 112, W = 1180, H = 840, cy = 650, cx = W / 2;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const lay = t => { const byD = {}; t.nodes.forEach(n => (byD[n.depth] = byD[n.depth] || []).push(n)); const X = {};
    Object.keys(byD).map(Number).sort((a, b) => a - b).forEach(d => { const row = byD[d];
      row.sort((a, b) => { const m = n => n.front.length ? n.front.reduce((s, f) => s + (X[f] ?? 0), 0) / n.front.length : 0; return m(a) - m(b) || a.id - b.id; });
      row.forEach((n, i) => { X[n.id] = (i - (row.length - 1) / 2) * (row.length > 3 ? 62 : 84); }); });
    return X; };
  const pos = (pool, lat, d) => pool === 'red' ? [cx + lat, cy - R0 - d * STEP] : pool === 'yellow' ? [cx - R0 - d * STEP, cy - 30 + lat * 1.35] : [cx + R0 + d * STEP, cy - 30 + lat * 1.35];
  let lines = '', nodes = '', heads = '';
  for (const [t, pool] of cfg.trees) {
    if (!t) continue;
    const X = lay(t), P = {}, c = COL[pool], I = {};
    t.nodes.forEach(n => { P[n.id] = pos(pool, X[n.id], n.depth); I[n.id] = cfg.info ? cfg.info(t, n) || {} : {}; });
    t.nodes.forEach(n => n.front.forEach(f => { const on = I[f].on && I[n.id].on;
      lines += `<line x1="${P[f][0]}" y1="${P[f][1]}" x2="${P[n.id][0]}" y2="${P[n.id][1]}" stroke="${on ? c : '#3a3248'}" stroke-opacity="${on ? .85 : 1}" stroke-width="${on ? 3 : 2}"/>`; }));
    const root = t.nodes.find(n => !n.front.length);
    if (root) lines += `<line x1="${cx + (pool === 'red' ? 0 : pool === 'yellow' ? -44 : 44)}" y1="${cy + (pool === 'red' ? -14 : 24)}" x2="${P[root.id][0]}" y2="${P[root.id][1]}" stroke="${c}" stroke-opacity=".5" stroke-width="2"/>`;
    t.nodes.forEach(n => { const [x, y] = P[n.id], i = I[n.id], sk = n.kind === 'skill', r = sk ? 23 : n.icon ? 19 : 12;
      const pct = n.max_effect && /%/.test(n.max_effect) ? (n.max_effect.match(/[+-]?[\d.]+%/) || [''])[0] : '';
      const img = n.icon ? `<image href="${(cfg.asset || '') + (i.on ? n.icon : (n.icon_locked || n.icon))}" x="${x - r + 3}" y="${y - r + 3}" width="${2 * r - 6}" height="${2 * r - 6}" onerror="this.remove()"/>` : `<text x="${x}" y="${y + 3}" text-anchor="middle" class="tpc">${esc(pct)}</text>`;
      const lab = sk || n.icon ? `<text x="${x}" y="${y + r + 11}" text-anchor="middle" class="tnm">${esc(n.name.length > 16 ? n.name.slice(0, 15) + '…' : n.name)}</text>` : '';
      nodes += `<g class="tnd${i.on ? ' on' : ''}" ${i.attrs || ''}><title>${esc(n.name)} · max level ${n.max_level}\n${esc(n.max_effect || '')}</title>
        <circle cx="${x}" cy="${y}" r="${r}" fill="${sk ? '#2a2038' : '#1a1626'}" stroke="${i.on ? c : '#5a5068'}" stroke-width="${i.on ? 3 : 2}"/>${img}${lab}
        ${i.badge ? `<text x="${x}" y="${y - r - 5}" text-anchor="middle" class="tbg" fill="${i.on ? c : '#a098b0'}">${esc(i.badge)}</text>` : ''}</g>`; });
    const hp = pool === 'red' ? [cx, cy - 22] : pool === 'yellow' ? [cx - 92, cy + 44] : [cx + 92, cy + 44];
    heads += `<g><title>${esc(t.name)} (${pool} tree)</title>${t.icon ? `<image href="${(cfg.asset || '') + t.icon}" x="${hp[0] - 13}" y="${hp[1] - 30}" width="26" height="26" onerror="this.remove()"/>` : ''}<text x="${hp[0]}" y="${hp[1] + 8}" text-anchor="middle" class="thd" fill="${c}">${esc(t.name)}${cfg.sum && cfg.sum[t.name] ? ' · ' + cfg.sum[t.name] : ''}</text></g>`;
  }
  const hero = cfg.hero || {};
  const hub = `<circle cx="${cx}" cy="${cy + 30}" r="44" fill="#1a1626" stroke="#5a5068" stroke-width="2"/>
    <clipPath id="hubclip"><circle cx="${cx}" cy="${cy + 30}" r="41"/></clipPath>${hero.img ? `<image href="${hero.img}" x="${cx - 41}" y="${cy - 11}" width="82" height="82" clip-path="url(#hubclip)" preserveAspectRatio="xMidYMid slice" onerror="this.remove()"/>` : ''}`;
  return `<svg class="dls-ttree" viewBox="0 0 ${W} ${H}" role="img" aria-label="Talent trees">
    <style>.dls-ttree text{font-family:system-ui,sans-serif}.dls-ttree .tnm{font-size:9px;font-weight:700;fill:#a098b0}.dls-ttree .tnd.on .tnm{fill:#e8e0f0}
    .dls-ttree .tpc{font:700 8px ui-monospace,monospace;fill:#a098b0}.dls-ttree .tbg{font:800 9px ui-monospace,monospace}.dls-ttree .thd{font:800 11px ui-monospace,monospace;letter-spacing:.04em}
    .dls-ttree .tnd{cursor:${cfg.clickable ? 'pointer' : 'default'}}.dls-ttree .tnd:not(.on){opacity:${cfg.dimOff ? .5 : 1}}</style>
    ${lines}${nodes}${hub}${heads}</svg>`;
};
</script>
