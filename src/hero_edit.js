<script>/* [BUILD CHANGE 28] Hero editor + "what this hero needs next" (ported from doomsday-quest EditHero + advisor).
   One editor for every page: level, stars, skill levels, awakened, Might, DMG/DEF/HP.
   Saves to localStorage dls-hero-levels {slug: {level, stars, skills, might, damage, defense, hp}} and marks the hero owned.
   Needs window.DLS_HMETA {slug: [name, tier, role, rarity, squadType, example]} (build.py). */
(function () {
  const M = () => window.DLS_HMETA || {};
  const read = (k, d) => { try { return JSON.parse(localStorage.getItem(k) || 'null') ?? d; } catch (e) { return d; } };
  const esc = t => String(t ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const n = v => Number(v).toLocaleString('en-US');
  const compact = v => v >= 1e6 ? (v / 1e6).toFixed(1).replace(/\.0$/, '') + 'M' : v >= 1e3 ? Math.round(v / 1e3) + 'k' : String(v);

  /* ---------- game numbers (Costs page) ---------- */
  const STAR_UNLOCKS = { 2: 'Opens Skill 2.', 3: 'Opens Skill 3 and lets the hero serve as a deputy.', 4: 'Opens Skill 4.', 5: '+5 talent points.', 6: '+10 talent points.' };
  const STAR_LEVEL_GATE = { 2: 10, 3: 20, 4: 30, 5: 40, 6: 50 };
  const MAX_LEVEL = 60;
  const STEP = { L: [[10, 10, 15, 15], [25, 30, 35, 40], [40, 45, 50, 55], [70, 75, 80, 85]],       // Legendary fragments per skill step
                 E: [[10, 10, 10, 20], [20, 20, 20, 30], [30, 30, 30, 40], [40, 40, 40, 50]] };     // Elite
  const DOUBLE = new Set(['marco-eri']);                                                           // collaboration heroes pay double
  const EXP = [100, 400, 1000, 1900, 3100, 4700, 6800, 9800, 14800, 20000, 25000, 30000, 35000, 40000, 46000, 53000, 61000, 70000, 80000, 90000, 100000, 110000, 120000, 130000, 140000, 150000, 160000, 170000, 180000, 194000, 212000, 234000, 260000, 290000, 324000, 362000, 404000, 450000, 500000, 580000, 700000, 860000, 1060000, 1300000, 1580000, 1900000, 2260000, 2660000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000, 3100000];
  const RANK_PTS = { 2: 500, 3: 1500, 4: 5000, 5: 24000, 6: 60000 };                               // Legendary rank (star) points, 1 S badge ≈ 160
  const expBetween = (a, b = MAX_LEVEL) => EXP.slice(Math.max(1, a) - 1, b - 1).reduce((x, y) => x + y, 0);
  const KEYS = ['skill1', 'skill2', 'skill3', 'skill4'];
  const openSkills = s => Math.min(4, Math.max(1, s));
  function cleanSkills(stars, sk) {
    sk = sk || {}; const o = {};
    KEYS.forEach((k, i) => o[k] = i < openSkills(stars) ? Math.min(5, Math.max(1, Number(sk[k]) || 1)) : 0);
    o.awakened = Math.min(5, Math.max(0, Number(sk.awakened) || 0)); return o;
  }

  /* ---------- hero = meta + your saved state ---------- */
  function hero(slug, state) {
    const m = M()[slug] || [slug, '', '', 'Legendary', '', {}], ex = m[5] || {};
    const s = state || read('dls-hero-levels', {})[slug] || null;
    const base = s || { level: ex.level || 1, stars: ex.stars || 1, skills: ex.skills || {} };
    return { slug, name: m[0], tier: m[1], role: m[2] || '', rar: m[3] === 'Legendary' ? 'L' : 'E', rarity: m[3], squad: m[4], set: !!s,
      level: base.level || 1, stars: base.stars || 1, skills: cleanSkills(base.stars || 1, base.skills), might: s && s.might, damage: s && s.damage, defense: s && s.defense, hp: s && s.hp, awakenedFlag: s && s.isAwakened };
  }
  const isAwakened = h => h.awakenedFlag === true || (h.skills.awakened || 0) >= 1;
  const stepCost = (h, skill, lv) => lv < 1 || lv >= 5 ? 0 : (STEP[h.rar][skill - 1][lv - 1]) * (DOUBLE.has(h.slug) ? 2 : 1);
  const costBetween = (h, sk, a, b) => { let s = 0; for (let l = Math.max(1, a); l < b; l++) s += stepCost(h, sk, l); return s; };
  const costToMax = (h, sk, from) => costBetween(h, sk, from, 5);
  const costToAwaken = h => isAwakened(h) ? 0 : KEYS.reduce((s, k, i) => s + costToMax(h, i + 1, h.skills[k] || 1), 0);
  const gatherer = h => h.squad === 'Gathering' || /\bgather/i.test(h.role);
  function seat(h) {
    const top = h.tier === 'S+' || h.tier === 'S', leads = /rally|lead|attack|siege|field|garrison|defen|tank|dps|burst|skill/i.test(h.role);
    return !gatherer(h) && top && leads && h.level >= 40
      ? { role: 'Primary', reason: 'Strong enough to lead a march. Only the lead hero’s talents count for the march, so take it to max level.', target: 60 }
      : { role: 'Deputy', reason: 'Works best as a deputy (needs 3★): only its skills fire, its talents and gear are ignored. Stop around Lv 30–40 and save EXP for your leads.', target: h.stars >= 5 || h.tier === 'S+' ? 40 : 30 };
  }
  const extraDeputyExp = h => { const t = seat(h); return t.role === 'Deputy' && h.level > t.target ? expBetween(t.target, h.level) : 0; };
  /* the single most useful next step (same order as doomsday-quest's advisor) */
  function nextStep(h) {
    if (isAwakened(h)) return null;
    const S = seat(h), sk = h.skills, open = openSkills(h.stars);
    if (sk.skill1 < 5) { const need = costToMax(h, 1, sk.skill1); return { title: `Max Skill 1 to 5`, benefit: 'Skill 1 is the rage skill. Most players finish it before the passives.', res: `${need} hero fragments` }; }
    if (S.role === 'Primary' && h.level < MAX_LEVEL && h.level >= 40) return { title: `Push to Lv 60`, benefit: 'A lead hero earns talent points as it levels, so max level means the most talents.', res: `${compact(expBetween(h.level))} EXP` };
    for (let i = 1; i < open; i++) { const k = KEYS[i]; if (sk[k] >= 5) continue; const need = costToMax(h, i + 1, sk[k]);
      return { title: `Raise Skill ${i + 1} to 5`, benefit: i === 1 ? 'Finishes the 5/5 checkpoint before later skill slots.' : `Moves toward 5/5/5/5, which awakening needs.`, res: `${need} hero fragments` }; }
    if (open === 4 && KEYS.every(k => sk[k] === 5)) return { title: 'Awaken the hero', benefit: '5/5/5/5 done. Awakening adds the Awakened Skill.', res: 'Awakening materials' };
    if (h.stars < 6) { const nx = h.stars + 1, gate = STAR_LEVEL_GATE[nx];
      if (h.level < gate) return { title: `Level to ${gate}`, benefit: `${nx}★ needs hero Level ${gate}${S.role === 'Deputy' && gate >= 30 ? '. Lv 30–40 is the sweet spot for deputies.' : '.'}`, res: `${compact(expBetween(h.level, gate))} EXP` };
      return { title: `Star up to ${nx}★`, benefit: `Next star: ${STAR_UNLOCKS[nx]} It also raises the level cap.`, res: h.rar === 'L' ? `${n(RANK_PTS[nx])} rank points (≈ ${Math.round(RANK_PTS[nx] / 160)} Legendary Badge S)` : 'Elite badges (amount shown in game)' }; }
    return null;
  }
  function advice(slug, state) {
    const h = hero(slug, state), st = nextStep(h), S = seat(h), wasted = extraDeputyExp(h), lv = KEYS.map(k => h.skills[k]);
    return `<div class="dls-adv"><div class="dls-adv-k">What this hero needs next${h.set ? '' : ' <span class="dls-dim">(example levels: press Edit to set yours)</span>'}</div>
      <b>${st ? esc(st.title) : isAwakened(h) ? 'Fully awakened. Nothing left to upgrade.' : 'No urgent upgrade. Hold resources.'}</b>
      ${st ? `<div class="dls-dim">${esc(st.benefit)} <span class="dls-amber">${esc(st.res)}</span></div>` : ''}
      <div class="dls-adv-line"><b>${S.role === 'Primary' ? 'Primary (lead)' : 'Deputy'}</b> · target Lv ${S.target} <span class="dls-dim">· ${esc(S.reason)}</span></div>
      ${wasted ? `<div class="dls-warn">About ${n(wasted)} EXP went into levels a deputy doesn’t need.</div>` : ''}
      <div class="dls-adv-line">Skills ${lv.join('/')} · <b>${n(costToAwaken(h))}</b> fragments to 5/5/5/5${h.level < MAX_LEVEL ? ` · <b>${compact(expBetween(h.level))}</b> EXP to Lv 60` : ''}</div></div>`;
  }
  const yours = slug => { const s = read('dls-hero-levels', {})[slug]; if (!s) return ''; const sk = cleanSkills(s.stars || 1, s.skills);
    return `Lv ${s.level} · ${s.stars}★ · ${KEYS.map(k => sk[k] || '–').join('/')}${sk.awakened ? ' · AW' : ''}${s.might ? ` · ⚡ ${compact(s.might)}` : ''}`; };

  /* ---------- the editor dialog ---------- */
  function parseNum(t) { t = String(t || '').trim().replace(/[\s,_]/g, '').toLowerCase(); if (!t) return undefined; const m = /^(\d+(?:\.\d+)?)(k|m)?$/.exec(t); if (!m) return NaN;
    const v = Math.round(Number(m[1]) * (m[2] === 'm' ? 1e6 : m[2] === 'k' ? 1e3 : 1)); return v <= 999999999 ? v : NaN; }
  const CSS = `.dls-ed{border:1px solid #302840;border-radius:12px;background:#111118;color:#e8e0f0;padding:0;width:min(640px,94vw);font:15px/1.5 system-ui,sans-serif}
    .dls-ed::backdrop{background:#0008}.dls-ed form{display:grid;gap:12px;padding:18px}.dls-ed h3{margin:0;font-size:1.15rem}.dls-ed .g2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
    .dls-ed label{display:grid;gap:4px;font-size:.8rem;color:#a098b0}.dls-ed .stp{display:flex;gap:6px}.dls-ed .stp button{width:40px}
    .dls-ed input{background:#161624;color:#e8e0f0;border:1px solid #5a5068;border-radius:6px;padding:7px 9px;font:inherit;min-width:0;width:100%;text-align:center}
    .dls-ed button{background:#161624;color:#e8e0f0;border:1px solid #5a5068;border-radius:6px;padding:7px 10px;cursor:pointer;font:inherit}
    .dls-ed .sk{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px}.dls-ed .chips{display:flex;gap:4px}.dls-ed .chips button{flex:1;padding:5px 0}
    .dls-ed .chips button.on{background:#ffe04a;color:#1a1205;border-color:#ffe04a}.dls-ed .off{opacity:.4}.dls-ed .g3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}
    .dls-ed .row{display:flex;gap:8px;flex-wrap:wrap}.dls-ed .pri{background:#00ffcc;color:#0a0a12;border-color:#00ffcc;font-weight:800;flex:1}.dls-ed .bad{color:#ff6b6b;font-size:.75rem}
    .dls-ed .hint{font-size:.72rem;color:#a098b0}.dls-adv{border:1px solid #06b6d466;border-radius:10px;padding:12px 14px;display:grid;gap:6px;background:#0d1a1f;font-size:.88rem}
    .dls-adv-k{font:800 .66rem/1 ui-monospace,monospace;letter-spacing:.1em;text-transform:uppercase;color:#06b6d4}.dls-dim{color:#a098b0;font-weight:400}.dls-amber{color:#ffb84d}
    .dls-warn{border:1px solid #ff6b4a66;background:#ff6b4a14;border-radius:6px;padding:6px 9px}.dls-adv-line{font-size:.84rem}
    .dls-edbtn{font:700 .86rem/1 system-ui;padding:9px 14px;border-radius:8px;border:1px solid #00ffcc;background:#00ffcc1a;color:#e8fffa;cursor:pointer}.dls-edbtn:hover{background:#00ffcc33}
    .dls-yours{font:700 .78rem/1.3 ui-monospace,monospace;color:#ffe04a}`;
  function ensureCss() { if (document.getElementById('dls-ed-css')) return; const s = document.createElement('style'); s.id = 'dls-ed-css'; s.textContent = CSS; document.head.appendChild(s); }
  function open(slug, opt) {
    opt = opt || {}; ensureCss();
    const m = M()[slug]; if (!m) return;
    const saved = read('dls-hero-levels', {})[slug], h = hero(slug);
    let st = { level: h.level, stars: h.stars, skills: { ...h.skills }, aw: isAwakened(h) };
    const txt = { might: saved && saved.might != null ? String(saved.might) : '', damage: saved && saved.damage != null ? String(saved.damage) : '', defense: saved && saved.defense != null ? String(saved.defense) : '', hp: saved && saved.hp != null ? String(saved.hp) : '' };
    let d = document.getElementById('dls-ed'); if (d) d.remove();
    d = document.createElement('dialog'); d.id = 'dls-ed'; d.className = 'dls-ed'; document.body.appendChild(d);
    const draft = () => ({ level: st.level, stars: st.stars, skills: { ...cleanSkills(st.stars, st.skills), awakened: st.aw ? Math.max(1, st.skills.awakened || 1) : 0 } });
    function paint() {
      const gate = STAR_LEVEL_GATE[st.stars + 1], sk = cleanSkills(st.stars, st.skills);
      const bad = k => txt[k].trim() !== '' && Number.isNaN(parseNum(txt[k]));
      d.innerHTML = `<form method="dialog"><h3>${saved ? 'Edit' : 'Set'} ${esc(m[0])} <span class="hint">${esc([m[1], m[3], m[4]].filter(Boolean).join(' · '))}</span></h3>
        <div class="g2"><label>Level<span class="stp"><button type="button" data-d="level" data-v="-1">−</button><input data-f="level" inputmode="numeric" value="${st.level}"><button type="button" data-d="level" data-v="1">+</button></span><span class="hint">${gate ? `${st.stars + 1}★ needs Lv ${gate}` : 'Max stars reached'}</span></label>
          <label>Stars<span class="stp"><button type="button" data-d="stars" data-v="-1">−</button><input data-f="stars" inputmode="numeric" value="${st.stars}"><button type="button" data-d="stars" data-v="1">+</button></span><span class="hint">Skill 2 opens at 2★, Skill 3 at 3★, Skill 4 at 4★</span></label></div>
        <div class="sk">${[1, 2, 3, 4].map(i => { const locked = i > openSkills(st.stars), v = sk['skill' + i];
          return `<label class="${locked ? 'off' : ''}">Skill ${i}${i === 1 ? ' (rage)' : ''}${locked ? ` · opens at ${i}★` : ''}<span class="chips">${[1, 2, 3, 4, 5].map(x => `<button type="button" data-sk="${i}" data-x="${x}" class="${!locked && v >= x ? 'on' : ''}" ${locked ? 'disabled' : ''}>${x}</button>`).join('')}</span></label>`; }).join('')}</div>
        <label style="display:flex;gap:8px;align-items:center;color:#e8e0f0;font-size:.88rem"><input type="checkbox" data-aw style="width:auto" ${st.aw ? 'checked' : ''}> Awakened</label>
        <label>Might (from the hero screen, e.g. 176,200 or 176.2k)<input data-t="might" value="${esc(txt.might)}" placeholder="Optional" style="text-align:left">${bad('might') ? '<span class="bad">That doesn’t look like a Might number.</span>' : ''}</label>
        <div class="g3">${[['damage', 'Damage (DMG)'], ['defense', 'Defense (DEF)'], ['hp', 'Health (HP)']].map(([k, l]) => `<label>${l}<input data-t="${k}" value="${esc(txt[k])}" placeholder="Optional">${bad(k) ? '<span class="bad">Not a number.</span>' : ''}</label>`).join('')}</div>
        ${advice(slug, draft())}
        <div class="row"><button type="button" class="pri" data-save ${['might', 'damage', 'defense', 'hp'].some(bad) ? 'disabled' : ''}>${saved ? 'Save changes' : 'Save to my roster'}</button>
          ${saved ? '<button type="button" data-clear title="Forget the levels you set (the hero stays owned)">Clear levels</button>' : ''}<button type="button" data-cancel>Cancel</button></div>
        <span class="hint">Saved in your browser for the active profile, shared with Hero Compare, the Lineup Builder and Focus. Saving also marks the hero as owned.</span></form>`;
    }
    const clamp = (k, v) => k === 'level' ? Math.min(MAX_LEVEL, Math.max(1, v)) : Math.min(6, Math.max(1, v));
    function setStars(v) { v = clamp('stars', v); const sk = { ...st.skills }; for (let i = 1; i <= 4; i++) if (i <= openSkills(v) && !(sk['skill' + i] >= 1)) sk['skill' + i] = 1; st.stars = v; st.skills = sk; }
    d.addEventListener('click', e => {
      const b = e.target.closest('button'); if (!b) return;
      if (b.dataset.d) { const k = b.dataset.d, v = st[k] + Number(b.dataset.v); if (k === 'stars') setStars(v); else st.level = clamp('level', v); paint(); return; }
      if (b.dataset.sk) { st.skills['skill' + b.dataset.sk] = Number(b.dataset.x); paint(); return; }
      if ('cancel' in b.dataset) { d.close(); return; }
      if ('clear' in b.dataset) { const L = read('dls-hero-levels', {}); delete L[slug]; try { localStorage.setItem('dls-hero-levels', JSON.stringify(L)); } catch (er) {} d.close(); opt.onSave && opt.onSave(); return; }
      if ('save' in b.dataset) {
        const L = read('dls-hero-levels', {}), dr = draft(), rec = { level: dr.level, stars: dr.stars, skills: dr.skills };
        ['might', 'damage', 'defense', 'hp'].forEach(k => { const v = parseNum(txt[k]); if (typeof v === 'number' && !Number.isNaN(v)) rec[k] = v; });
        if (st.aw) rec.isAwakened = true;
        L[slug] = rec;
        const own = new Set(read('dls-owned', [])); own.add(slug);
        try { localStorage.setItem('dls-hero-levels', JSON.stringify(L)); localStorage.setItem('dls-owned', JSON.stringify([...own])); } catch (er) {}
        d.close(); opt.onSave && opt.onSave();
      }
    });
    d.addEventListener('change', e => {
      const t = e.target;
      if (t.dataset.f) { const v = parseInt(t.value, 10); if (!Number.isNaN(v)) { if (t.dataset.f === 'stars') setStars(v); else st.level = clamp('level', v); } paint(); }
      if ('aw' in t.dataset) { st.aw = t.checked; paint(); }
      if (t.dataset.t) { txt[t.dataset.t] = t.value; paint(); }
    });
    d.addEventListener('close', () => d.remove());
    paint(); d.showModal();
  }
  window.dlsHeroEdit = open; window.dlsHeroAdvice = advice; window.dlsHeroYours = yours; window.dlsHeroCss = ensureCss;
})();
</script>
