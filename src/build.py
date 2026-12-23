import html, os
# [REPO] page sources live in src/, data + assets in the repo root; output = index.html in the root
SRC = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SRC)
os.chdir(ROOT)
srcf = lambda fn: os.path.join(SRC, fn)
# [COMBINED] Tab order — first entry opens by default
TABS = [
    ('gear',    'gear.html',    'Gear Focus',          'Gear focus',       '#00ffcc'),
    ('f2p',     'f2p.html',     'F2P Lineups',         'F2P guide',        '#f2b705'),
    ('p2plin',  'p2p.html',     'P2P Lineups',         'P2P lineups',      '#ff2d78'),
    ('roles',   'roles.html',   'Best by Role',        'Best heroes by role', '#f59e0b'),  # [BUILD CHANGE 16] Best Heroes by Role (from doomsday-quest)
    ('rules',   'rules.html',   'Squad Rules',         'Squad rules',      '#ff6b4a'),
    ('combat',  'combat.html',  'Combat',              'Combat',           '#3ddc84'),
    ('field',   'field.html',   'Open Field',          'Pairs for the open map', '#ff2d78'),  # [BUILD CHANGE 38] Open Field
    ('zombies', 'zombies.html', 'Zombies',             'Zombie hunting',   '#ff4d4d'),
    ('farming', 'farming.html', 'Farming',             'Farming',          '#ffe04a'),
    ('pverally', 'pverally.html', 'PvE Rally',          'PvE rally starters', '#ffe04a'),  # [BUILD CHANGE 17] PvE Rally starters from your roster
    ('waterwar', 'waterwar.html', 'Water War',          'Water War event', '#4dc3ff'),  # [BUILD CHANGE 21] Water War runners + interceptors from your roster
    ('bounty',  'bounty.html',  'Bounty Ground',       'Bounty Ground', '#ff9f43'),  # [BUILD CHANGE 22] Bounty Ground hit-and-run pairs from your roster
    ('leaders', 'leaders.html', 'Leaders',             'Garrison, rally and team-fight leaders', '#c084fc'),  # [BUILD CHANGE 23] Leaders: garrison, PvP rally, team fight
    ('fgear',   'fieldgear.html', 'Field Gear',        'Open-field gear blueprint', '#00ffcc'),  # [BUILD CHANGE 61] Field Gear (War Room blueprint)
    ('chips',   'chips.html',   'Beast Chips',         'Bio-Beast chip plan', '#ff2d78'),  # [BUILD CHANGE 61] Beast Chips
    ('costs',   'costs.html',   'Costs',               'Skill, rank and level costs', '#ffe04a'),  # [BUILD CHANGE 24] Costs: hero skills, rank, level with calculators
    ('raids',   'raids.html',   'Raids',               'Raid cost vs loot', '#ff6b4a'),
    ('skills',  'skills.html',  'Skills & Memory Trip', 'Every hero skill + Memory Trip lineup builder', '#3ddc84'),  # [BUILD CHANGE 31]
    ('tiers',   'tiers.html',   'Tier List',           'Overall hero tiers: power, utility, availability', '#ff4d6d'),  # [BUILD CHANGE 30]  # [BUILD CHANGE 29] Raids: troop losses vs loot (troops.json from the game data)
    ('scorecard', 'scorecard.html', 'Scorecard',       'Adjustable hero score card', '#3ddc84'),  # [BUILD CHANGE 44] Scorecard
    ('mbeasts', 'mbeasts.html', 'Meta Beasts',          'Beasts the Arena top players run', '#ff9f43'),  # [BUILD CHANGE 37] Meta Beasts (arena_auto --beasts)
    ('rank',    'rankings.html','Hero Rankings',            'Lineup rankings',  '#f2b705'),
    ('p2w',     'p2w.html',     'P2W Planner', 'P2W guide',     '#ff2d78'),
    ('legends', 'legends.html', 'Legendary Notes',         'Legendary notes',  '#ffe04a'),
    ('meta',    'meta.html',    'Arena Meta',          'Arena meta',       '#b388ff'),
    ('cutoff',  'cutoff.html',  'Cut-off',             'When to stop leveling a hero', '#ff2d78'),  # [BUILD CHANGE 62] hero replacement cut-off
    ('compare', 'compare.html', 'Hero Compare',             'Hero compare',     '#00e5ff'),  # [BUILD CHANGE 12] Hero Compare (from doomsday-quest)
    ('marches', 'marches.html', 'Lineup Builder',           'Five-march lineup builder', '#f59e0b'),  # [BUILD CHANGE 13] Five-March Lineup Builder (from doomsday-quest)
    ('roster',  'roster.html',  'Roster',                   'Heroes and beasts roster', '#00ffcc'),  # [BUILD CHANGE 33] was Hero Roster: heroes + beasts
]
import re, json, os
# [FIX 2026-12-01] Heroes that are in the game files but not in the game (unreleased). Left out
# everywhere: roster, sheets, name links, strategy lineups and obtain lists. heroes.json stays as extracted.
HIDDEN_HEROES = {1123: 'Amir Suleiman'}
def _heroes():
    return [h for h in json.load(open('heroes.json', encoding='utf-8')) if h.get('id') not in HIDDEN_HEROES]
# [BUILD CHANGE 43] Hero-id guard: every id must come from the hero's name or an alias (no "adut" for
# Ammara, no "edward" for Gwon Hana), and every data file may only use ids that exist. Build stops otherwise.
def _id_guard():
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
    L = lambda f: json.load(open(os.path.join(d, f), encoding='utf-8'))
    slug = lambda s: re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
    H = L('heroes.json'); al = L('aliases.json'); ids = {h['id'] for h in H}; bad = []
    for h in H:
        words = set(slug(h['name']).split('-'))
        for a in al.get(h['id'], []): words |= set(slug(a).split('-'))
        if not set(h['id'].split('-')) <= words: bad.append(f"id '{h['id']}' does not match name '{h['name']}'")
    files = {'skills.json': L('skills.json'), 'heroIcons.json': L('heroIcons.json'), 'aliases.json': al,
             'talents.json': L('talents.json')['heroTrees'],
             'compare-data.json': {h['id']: 1 for h in L('compare-data.json')['heroes']}}
    for f, o in files.items():
        for k in sorted(set(o) - ids): bad.append(f"{f}: unknown hero id '{k}'")
    if bad: raise SystemExit('HERO ID GUARD FAILED:\n  ' + '\n  '.join(bad))
_id_guard()
# [BUILD CHANGE 60] open-field slot rulings (Open Field page), same rules as window.dlsSlotRule. True = the pair breaks them.
_S1 = ['eileen-volt', 'rozalia', 'miyamoto-doichi', 'bodala', 'claude-le-blanc', 'sophie', 'charon', 'ethan', 'eren-yeager']; _NOS = ['janet-light', 'elena', 'daryl', 'felix']
def _slot_bad(L, A):
    if L in _NOS or A in _NOS: return (A if L in _NOS else L) != 'eren-yeager'
    return (L in ('cassius', 'boyd-warden', 'sakura', 'stella', 'rubina') or A in _S1 or (A in ('cassius', 'boyd-warden') and L not in _S1[:5])
            or (A in ('sakura', 'stella') and L not in _S1) or (A == 'rubina' and L != 'eren-yeager') or (A == 'nova' and L != 'ethan'))
def _strategy():
    st = json.load(open('strategy.json', encoding='utf-8'))
    st['lineups'] = [l for l in st.get('lineups', []) if l.get('leader') not in HIDDEN_HEROES and l.get('assistant') not in HIDDEN_HEROES]
    ids = _ids()   # [BUILD CHANGE 60] the game's open-field (Field ...) lineups that break the slot rulings are left out everywhere
    st['lineups'] = [l for l in st['lineups'] if not (str(l.get('name', '')).startswith('Field') and _slot_bad(ids.get(str(l.get('leader'))), ids.get(str(l.get('assistant')))))]
    return st
def _obtain():
    ob = json.load(open('obtain_names.json', encoding='utf-8'))
    gone = set(HIDDEN_HEROES.values())
    for k in ('names', 'heroes'):
        if isinstance(ob.get(k), dict):
            ob[k] = {kk: ([n for n in v if n not in gone] if isinstance(v, list) else v) for kk, v in ob[k].items()}
    return ob
# [COMBINED] Hero-name -> sheet link, injected into every page
_ros = open(srcf('roster.html'), encoding='utf-8').read()
NAME_MAP = {n.lower(): f for n, f in re.findall(r"name: `([^`]+)`,\s*file: `([^`]+)`", _ros)}
NAME_MAP.update({h['name'].lower(): re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', h['name'].lower().replace('&', ' '))) for h in _heroes() if h.get('hero_type') == 1 and len(h.get('tags', [])) == 3})
NAME_MAP.update({'shiranui mai': 'mai-shiranui', 'bianca': 'bianca-drake', 'seven': 'sven-schaefer', 'lee': 'lee-seung-won', 'liam': 'liam-mcfadden', 'akemi': 'akemi', 'kashima': 'akemi', 'kashima akemi': 'akemi', 'capt. russell': 'capt-russell', 'russell': 'capt-russell'})
LINKER = '''<script>/* [COMBINED] click any hero name -> character sheet */
(function () {
  const MAP = %s;
  const norm = s => s.replace(/\\(.*?\\)/g, '').replace(/^(leader|assistant|lead|assist)\\b[^a-z]*/i, '').replace(/\\s+/g, ' ').trim().toLowerCase();
  const SKIP = '[aria-hidden="true"], .pic, .mini, .mini2, .ph, .who, .lbl, .l, .role, small';
  const txt = el => { let s = ''; const w = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (w.nextNode()) { const p = w.currentNode.parentElement; if (!p.closest(SKIP) || p === el) s += w.currentNode.textContent + ' '; } return s; };
  const find = t => { if (t.closest('button, label, input, select, textarea, a, [contenteditable], #sheet')) return null;
    let el = t; for (let i = 0; i < 3 && el && el !== document.body; i++, el = el.parentElement) {
      const s = norm(txt(el)); if (s.length && s.length < 40 && MAP[s]) return [el, MAP[s]]; }
    return null; };
  document.addEventListener('click', e => { const d = e.target.closest('[data-hero]'); if (d && d.dataset.hero) { e.preventDefault(); e.stopPropagation(); (window.parent || window).postMessage({ dlsOpenSheet: d.dataset.hero }, '*'); } }, true);
  const st = document.createElement('style'); st.textContent = '[data-hero]{cursor:pointer}'; document.head.appendChild(st);
  document.addEventListener('mouseover', e => { const h = find(e.target); if (h && !h[0].dataset.sheetlink) { h[0].dataset.sheetlink = 1; h[0].style.cursor = 'pointer'; h[0].title = 'Open character sheet'; } });
  document.addEventListener('click', e => { const h = find(e.target); if (h) { e.preventDefault(); (window.parent || window).postMessage({ dlsOpenSheet: h[1] }, '*'); } });
})();</script>''' % json.dumps(NAME_MAP)
# [BUILD CHANGE 3] Shared hero art for every page: slug -> [round, portrait] from heroes.json (game assets first, icons/ fallback)
def _art():
    by = {}
    for h in _heroes():
        if h.get('hero_type') != 1 or h['id'] == 9999 or len(h.get('tags', [])) != 3: continue
        sl = SLUG_ALIAS.get(_slug(h['name']), _slug(h['name']))
        if sl in by and by[sl][0] >= h['quality']: continue
        by[sl] = (h['quality'], [p for p in (h.get('round'), h.get('portrait')) if p])
    art = {k: v[1] for k, v in by.items()}
    for a, t in {'shiranui-mai': 'mai-shiranui', 'bianca': 'bianca-drake', 'kashima-akemi': 'akemi'}.items():
        if t in art: art[a] = art[t]
    return art
def _ids():  # [BUILD CHANGE 7] game hero id -> sheet slug (incl. lower forms like Peggy 1064, Norah 1016)
    out = {}
    for g in GAME:
        out[str(g['id'])] = g['slug']
        for f in g.get('forms', []): out[str(f['id'])] = g['slug']
    return out
def _arena():  # [BUILD CHANGE 10] arena usage + pairs by sheet slug, all capture days merged (latest per player)
    days = _meta_days(); latest = {}
    for d in sorted(days):
        for p in days[d]['players']:
            if p.get('lineup'): latest[p['name']] = p
    ids = _ids(); use = {}; pairs = {}
    for p in latest.values():
        for sl in sorted({ids.get(str(x)) for x in p["lineup"]} - {None}): use[sl] = use.get(sl, 0) + 1
        for sq in p.get('squads') or []:
            if len(sq) == 2 and all(str(x) in ids for x in sq):
                k = ids[str(sq[0])] + '|' + ids[str(sq[1])]; pairs[k] = pairs.get(k, 0) + 1
    return {'N': len(latest), 'days': len(days), 'use': use, 'pairs': pairs}
def _gamepairs():
    ids = _ids(); out = {}
    for l in _strategy()['lineups']:
        a, b = ids.get(str(l['leader'])), ids.get(str(l['assistant']))
        if a and b: out.setdefault(a + '|' + b, []).append(l['name'])
    return out
def _partners():  # [BUILD CHANGE 40] partners shown on each hero's page: the game's lineups (either seat) and exploration partners
    ids = _ids(); names = {h['id']: h['name'] for h in _heroes()}; out = {}
    def put(a, b, kind, label):
        sa, sb = ids.get(str(a)), ids.get(str(b))
        if not sa or not sb or sa == sb: return
        for x, y in ((sa, sb), (sb, sa)):
            cur = out.setdefault(x, {}).get(y)
            if not cur or (cur[0] != 'game' and kind == 'game'): out[x][y] = [kind, label]
    for l in _strategy()['lineups']: put(l['leader'], l['assistant'], 'game', l['name'])
    for h in _heroes():
        for p in ((h.get('strategy') or {}).get('exploration') or {}).get('partners') or []: put(h['id'], p, 'explore', h['name'])
    return out
def _pools():
    out = {}
    for g in GAME: out[g['slug']] = g['tags']
    return out
def _tags():
    out = {}
    for h in _heroes():
        for t in h.get('tags', []): out.setdefault(t['name'], t['icon'])
    out.setdefault('Engine Squad', 'tags/icon_hero_tagname104.png')  # [BUILD CHANGE 6] Engine is no hero tag; Sid confirmed the file
    return out
HEAD_JS = None
def head_js():
    global HEAD_JS
    if HEAD_JS is None:
        HEAD_JS = ('<script>/* [COMBINED] hero art + name map from heroes.json */\n'
                   'window.DLS_ART = ' + json.dumps(_art()) + ';\n'
                   'window.DLS_SLUG = ' + json.dumps(NAME_MAP) + ';\n'
                   'window.DLS_TAG = ' + json.dumps(_tags()) + ';\n'
                   'window.DLS_POOLS = ' + json.dumps(_pools()) + ';\n'
                   'window.DLS_ID = ' + json.dumps(_ids()) + ';\n'
                   'window.DLS_HERO = ' + json.dumps({g['slug']: [g['name'], g['q']] for g in GAME}, ensure_ascii=False) + ';\n'  # [BUILD CHANGE 11] slug -> [name, quality]
                   'window.DLS_ARENA = ' + json.dumps(_arena()) + ';\n'
                   'window.DLS_GAMEPAIRS = ' + json.dumps(_gamepairs(), ensure_ascii=False) + ';\n'
                   'window.DLS_WEAPON = ' + json.dumps(_weapons(), ensure_ascii=False, separators=(',', ':')) + ';\n'  # [BUILD CHANGE 45] S badge on every weapon hero picture
                   '(function () { const W = window.DLS_WEAPON || {}, re = /heroes\\/(\\d+)\\/(?:round|portrait|card)\\.png|icons\\/([a-z0-9-]+)\\.png$/;\n'
                   '  const css = () => document.head.insertAdjacentHTML("beforeend", "<style>img.dls-ws{position:absolute!important;right:1px!important;bottom:1px!important;left:auto!important;top:auto!important;width:38%!important;max-width:34px!important;min-width:14px!important;height:auto!important;object-fit:contain!important;border:0!important;border-radius:0!important;pointer-events:none;z-index:3;filter:drop-shadow(0 1px 2px #000)}</style>");\n'
                   '  const put = img => { const p = img.parentElement; if (!p || p.querySelector(":scope > .dls-ws")) return; const r = img.getBoundingClientRect(), q = p.getBoundingClientRect();\n'
                   '    if (r.width < 26 || q.width > r.width * 1.6 || q.height > r.height * 1.6) return; if (getComputedStyle(p).position === "static") p.style.position = "relative";\n'
                   '    const m = (img.getAttribute("src") || "").match(re), sl = m && (m[1] ? (window.DLS_ID || {})[m[1]] : m[2]); if (!sl || !W[sl]) return;\n'
                   '    const b = document.createElement("img"); b.className = "dls-ws"; b.src = "icons/weapon-s.png"; b.alt = ""; b.title = "Doomsday Weapon: " + W[sl][0]; p.appendChild(b); };\n'
                   '  const io = "IntersectionObserver" in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting && e.target.naturalWidth) { io.unobserve(e.target); put(e.target); } })) : null;\n'
                   '  const chk = img => { if (img.classList.contains("dls-ws")) return; const m = (img.getAttribute("src") || "").match(re); if (!m) return; const sl = m[1] ? (window.DLS_ID || {})[m[1]] : m[2]; if (!sl || !W[sl]) return;\n'
                   '    const go = () => io ? io.observe(img) : put(img); if (img.complete && img.naturalWidth) go(); else img.addEventListener("load", go); };\n'
                   '  const scan = n => { if (n.tagName === "IMG") chk(n); else if (n.querySelectorAll) n.querySelectorAll("img").forEach(chk); };\n'
                   '  const start = () => { css(); scan(document.body); new MutationObserver(ms => ms.forEach(m => m.addedNodes.forEach(scan))).observe(document.body, { childList: true, subtree: true }); };\n'
                   '  if (document.body) start(); else document.addEventListener("DOMContentLoaded", start); })();\n'
                   'window.DLS_SCDEF = {pve:{nuke:3,atk:3,def:2,debuff:2,cut:2,hp:1,heal:1,rage:1,speed:1,dmg:1,zatk:3,zcut:2,zheal:1,tc:3,tz:3,weapon:3,skin:1,cap:1,exp:1,a10:0,a30:0,p10:0,p30:0,plist:5,s1:0,s2:0},pvp:{nuke:3,atk:3,def:2,debuff:2,cut:2,hp:1,heal:1,rage:1,speed:1,dmg:1,zatk:0,zcut:0,zheal:0,tc:3,tz:0,weapon:3,skin:1,cap:1,exp:1,a10:5,a30:3,p10:5,p30:3,plist:5,s1:5,s2:3}};\n'
                   'window.dlsPairs = () => { try { return JSON.parse(localStorage.getItem("dls-pairs") || "[]") || []; } catch (e) { return []; } };\n'  # [BUILD CHANGE 57] your pair list (browser only, no database)
                   'window.dlsSlotRule = (L, A) => { /* [BUILD CHANGE 58] open-field slot rulings (Open Field page). v: ok | warn | bad | "" (not covered) */ '
                   'const S1 = ["eileen-volt","rozalia","miyamoto-doichi","bodala","claude-le-blanc","sophie","charon","ethan","eren-yeager"], L5 = S1.slice(0, 5), NOS = ["janet-light","elena","daryl","felix"]; '
                   'const out = []; let v = ""; const put = (lv, w) => { const r = { ok: 1, warn: 2, bad: 3 }; if ((r[lv] || 0) > (r[v] || 0)) v = lv; if (w) out.push(w); }; '
                   'if (!L || !A) return { v: "", why: "" }; '
                   'if (NOS.includes(L) || NOS.includes(A)) { const o = NOS.includes(L) ? A : L, n = NOS.includes(L) ? L : A; if (o === "eren-yeager" || NOS.includes(o)) put(o === "eren-yeager" ? "ok" : "bad", o === "eren-yeager" ? "Eren\\u2019s open-field Rider lineup" : "no slot of their own: listed only with Eren"); else put("bad", "no slot of their own: listed only with Eren"); return { v, why: out.join(" \\u00b7 ") }; } '
                   'if (S1.includes(L)) put("ok", "true Slot 1 leader"); '
                   'if (["cassius","boyd-warden","sakura","stella","rubina"].includes(L)) put("bad", (L === "cassius" && A === "boyd-warden") ? "Cassius leads only in garrison defense" : "a Slot 2 hero should not lead"); '
                   'if (L === "nova") put("warn", "Nova leads only to ramp her debuff 15% \\u2192 30% fast"); '
                   'if (L === "julien") put("warn", "Julien leads only as a planned rage/buff battery"); '
                   'if (S1.includes(A)) put("bad", "a Slot 1 leader wasted as deputy"); '
                   'if (["cassius","boyd-warden"].includes(A)) L5.includes(L) ? put("ok", "deputy behind the right leader") : put("bad", "needs Eileen, Rozalia, Miyamoto, Bodala or Claude in front"); '
                   'if (["sakura","stella"].includes(A)) S1.includes(L) ? put("ok", "deputy behind a true Slot 1 leader") : put("bad", "needs a true Slot 1 leader in front"); '
                   'if (A === "rubina") L === "eren-yeager" ? put("ok", "behind a clean Rider leader") : put("bad", "needs a clean Rider leader like Eren in front"); '
                   'if (A === "nova") L === "ethan" ? put("ok", "behind Ethan") : put("bad", "needs Ethan in front"); '
                   'if (A === "julien") S1.includes(L) && L !== "claude-le-blanc" ? put("ok", "behind a skill leader") : put("warn", "needs a skill leader in front"); '
                   'return { v, why: out.filter((x, k, a) => a.indexOf(x) === k).join(" \\u00b7 ") }; };\n'
                   'window.dlsPairScore = (a, b, mode) => { if (!a || !b || a === b) return { score: 0, parts: {}, mine: false, s10: 0, s30: 0 }; const c = dlsCard(mode || "pvp"), f = (window.DLS_PAIRF || {})[[a, b].sort().join("|")] || [0, 0], mine = dlsPairs().some(p => (p.L === a && p.A === b) || (p.L === b && p.A === a));\n'
                   '  const parts = { arena10: f[0] * c.p10, arena30: f[1] * c.p30, list: mine ? c.plist : 0 }; return { score: Math.round((parts.arena10 + parts.arena30 + parts.list) * 10) / 10, parts, mine, s10: f[0], s30: f[1] }; };\n'
                   'window.dlsCard = mode => { let o = {}; try { o = (JSON.parse(localStorage.getItem("dls-scorecard") || "{}") || {})[mode] || {}; } catch (e) {} return Object.assign({}, DLS_SCDEF[mode], o); };\n'
                   'window.dlsScore = (slug, mode, opt) => { const h = (window.DLS_SCOREF || {})[slug]; if (!h) return null; const c = dlsCard(mode || "pve"), f = h.f, dep = opt && opt.deputy; let s = 0, parts = {};\n'
                   '  const add = (k, v) => { if (v) { parts[k] = (parts[k] || 0) + v; s += v; } };\n'
                   '  ["atk","def","debuff","cut","hp","heal","rage","speed","dmg","zatk","zcut","zheal","cap","exp"].forEach(k => add(k, (f[k] || 0) * c[k]));\n'
                   '  add("nuke", ((f.nukeA || 0) * (dep ? .5 : 1) + (f.nuke || 0)) * c.nuke);\n'
                   '  add("tree", h.t === "z" ? c.tz : h.t === "c" ? c.tc : 0); add("weapon", h.w * c.weapon); add("skin", h.s * c.skin); add("arena", (h.u10 || 0) * c.a10 + (h.u30 || 0) * c.a30);\n'
                   '  if (opt && opt.field) { const st = opt.seat; /* [BUILD CHANGE 59] open-field slot markers: only tools that pass {field:true} count them (never the Arena builder) */ '
                   'if (["eileen-volt","rozalia","miyamoto-doichi","bodala","claude-le-blanc","sophie","charon","ethan","eren-yeager"].includes(slug) && st !== "dep") add("slot1", c.s1 || 0); '
                   'if (["cassius","boyd-warden","sakura","stella","rubina","nova","julien"].includes(slug) && st !== "lead") add("slot2", c.s2 || 0); }\n'
                   '  return { score: Math.round(s * 10) / 10, parts }; };\n'
                   'window.DLS_PARTNERS = ' + json.dumps(_partners(), ensure_ascii=False, separators=(',', ':')) + ';\n'
                   'window.dlsPartner = (a, b) => { const x = ((window.DLS_PARTNERS || {})[a] || {})[b]; return x ? { w: x[0] === "game" ? 1 : 0.7, kind: x[0], why: x[0] === "game" ? "game lineup: " + x[1] : "exploration partner on " + x[1] + "’s page" } : null; };\n'
                   'window.dlsReport = (job, label, slugs, n, extra) => { try { const o = JSON.parse(localStorage.getItem("dls-mvp") || "{}") || {}; const v = Object.assign({ label, top: [...new Set(slugs.filter(Boolean))].slice(0, n || 3) }, extra || {}); if (JSON.stringify(o[job]) === JSON.stringify(v)) return; o[job] = v; localStorage.setItem("dls-mvp", JSON.stringify(o)); } catch (e) {} };\n'  # [BUILD CHANGE 27] pages report their top picks for Roster > Focus
                   'window.dlsUse = (name) => { const A = window.DLS_ARENA; if (!A || !A.N) return ""; const sl = dlsSlug(String(name).trim()), n = A.use[sl] || 0, v = n / A.N, t = v >= .4 ? 4 : v >= .2 ? 3 : v >= .1 ? 2 : 1; return `<span class="dls-use u${t}" title="Seen in ${n} of ${A.N} captured top Arena lineups (${Math.round(v * 100)}%)">⚔ ${Math.round(v * 100)}%</span>`; };\n'  # [BUILD CHANGE 12] arena use pill
                   'document.head.insertAdjacentHTML("beforeend", "<style>.dls-use{display:inline-flex;align-items:center;gap:3px;margin-left:6px;vertical-align:middle;font:700 .64rem/1 ui-monospace,monospace;letter-spacing:.03em;padding:3px 6px;border-radius:4px;white-space:nowrap;border:1px dashed #3d5c45;color:#9fc7a6;background:transparent}.dls-use.u4{border:1px solid #39ff6a;background:#39ff6a33;color:#39ff6a}.dls-use.u3{border:1px solid #1f9e45;background:#1f9e4526;color:#4fd17a}.dls-use.u2{border:1px solid #9fc7a6;color:#9fc7a6}</style>");\n'
                   'window.dlsPairBadges = (a, b) => { const sp = x => String(x).split("/").map(n => dlsSlug(n.trim())).filter(Boolean); const A = sp(a), B = sp(b); let g = [], ar = 0;\n'
                   '  A.forEach(x => B.forEach(y => { (DLS_GAMEPAIRS[x + "|" + y] || []).forEach(n => g.push(n)); (DLS_GAMEPAIRS[y + "|" + x] || []).forEach(n => g.push(n + " (roles swapped)")); ar += (DLS_ARENA.pairs[x + "|" + y] || 0) + (DLS_ARENA.pairs[y + "|" + x] || 0); }));\n'
                   '  g = [...new Set(g)]; return (g.length ? `<span class="dls-b g" title="In the game\'s Strategy screen: ${g.join(", ")}">★ Game lineup${g.every(n => n.endsWith("(roles swapped)")) ? " ⇄" : ""}</span>` : "") + (ar ? `<span class="dls-b a" title="Leader + assistant pair (either order) seen in ${ar} of ${DLS_ARENA.N} captured top-player lineups">⚔ Pair ${Math.round(ar / DLS_ARENA.N * 1000) / 10}% · ${ar} of ${DLS_ARENA.N}</span>` : ""); };\n'
                   'document.head.insertAdjacentHTML("beforeend", "<style>.dls-b{display:inline-flex;align-items:center;gap:4px;font:700 .62rem/1 ui-monospace,monospace;letter-spacing:.06em;text-transform:uppercase;padding:4px 6px;border-radius:3px;margin:2px 4px 2px 0;white-space:nowrap}.dls-b.g{background:#ffe04a22;color:#ffe04a;border:1px solid #ffe04a66}.dls-b.a{background:#b388ff22;color:#c9a8ff;border:1px solid #b388ff66}.dls-bs{display:flex;flex-wrap:wrap;gap:0}</style>");\n'
                   'window.dlsTroop = (t, cls) => { const n = { Infantry: "Infantry Squad", Rider: "Rider Squad", Ranged: "Ranged Squad", Engine: "Engine Squad" }[t] || t; return DLS_TAG[n] ? `<img class="${cls || "troop-ic"}" src="${DLS_TAG[n]}" alt="" onerror="this.remove()">` : ""; };\n'
                   'window.dlsSlug = n => { const k = String(n).replace(/\\(.*?\\)/g, "").replace(/\\s+/g, " ").trim().toLowerCase(); return DLS_SLUG[k] || k.replace(/&/g, " ").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, ""); };\n'
                   'window.dlsArt = slug => [...(DLS_ART[slug] || []), "icons/" + slug + ".png"];\n'
                   'window.dlsImg = (slug, alt) => { const t = dlsArt(slug); return `<img src="${t[0]}" alt="${alt || ""}" data-alt="${t.slice(1).join("|")}" onerror="const a=(this.dataset.alt||\'\').split(\'|\').filter(Boolean);if(a.length){this.dataset.alt=a.slice(1).join(\'|\');this.src=a[0]}else{this.remove()}">`; };\n'
                   '</script>')
    return HEAD_JS
# [BUILD CHANGE 44] Scorecard features: per hero, which card markers its skills hit (chance-weighted, one count per
# effect per skill, awakened "Enhances" text skipped, rally/garrison/siege/gathering clauses dropped, zombie clauses
# counted as their own markers). The page multiplies these by the adjustable card values (window.dlsScore).
_SC_R = [('nuke', r'damage factor|true dmg'),   # [BUILD CHANGE 54] 'true dmg' hits count; a shield's own factor doesn't (see below)
  ('atk', r'\batk\b|dmg increases by|squad dmg (by|\+)|increases (all )?dmg (by|for)|increases dmg dealt (?!to (infantry|rider|ranged|engine))|all dmg'),   # [BUILD CHANGE 55] general DMG up = ATK / DMG up row
  ('def', r'\bdef (by|\+|increases)|and def by'),
  ('debuff', r'cuts? (its|the) |reduce (the )?enem(y|ies)|slows?\b|silence|skill dmg received|reduce the hp of|removes? (x|\d+) rage from'),
  ('cut', r'shield(?! is active)|dmg reduction|reduce[sd]? (all )?dmg (taken|received)|cuts? .*dmg taken|dmg taken (drops|−|is reduced)|less dmg|counter dmg (received|taken)|damage taken from basic|reduce the dmg received'),
  ('heal', r'heal'), ('hp', r'\bhp (by|\+)'), ('speed', r'travel speed'),
  ('rage', r'rage (per|after|recover)|recover(s)? x rage|restores x rage|gain 50 rage|extra rage|grants? (x|\d+) rage'),
  ('dmg', r'skill dmg (by|\+|dealt)|basic attack dmg|more dmg|counter dmg (dealt )?(by|increases|\+)|counter dmg increases|increases counter dmg|burn dmg|additional basic attack|deal the dmg again|increases dmg dealt to (?!(infantry|rider|ranged|engine))'),
  ('cap', r'squad capacity'), ('exp', r'exp gained')]   # [BUILD CHANGE 49] Squad capacity + Hero EXP rows  # [BUILD CHANGE 48] more ways the game words the same effects
_SC_OUT = r'gather|siege|garrison|rall(y|ies)|research|construction|without entering battle|resource|lookout'
_SC_KEEP = r'not (in a )?rall|not garrison|isn.t rallying|when not|aren.t garrison|that aren.t'
_SC_Z = [(r'dmg (dealt )?to zombies|extra dmg if the target is a zombie|dmg to zombies', 'zatk'), (r'heal', 'zheal'), (r'dmg taken from zombies', 'zcut')]
_SC_TREE = {'General', 'Attack', 'Skills', 'Field Battle', 'Defense', 'Leader', 'Cooperation', 'Support'}
def _scorecard():
    L = lambda f: json.load(open(srcf('data/' + f), encoding='utf-8'))
    S, T, H, W, IC = L('skills.json'), L('talents.json')['heroTrees'], {h['id']: h for h in L('heroes.json')}, L('weapons.json'), L('heroIcons.json')
    skins = set()
    if os.path.isdir('skins_all'):
        for f in os.listdir('skins_all'):
            m = re.match(r'heroskin_(\d{4})', f)
            if m: skins.add(int(m.group(1)))
    A = _arena(); use, N = A['use'], max(A['N'], 1); out = {}
    # [BUILD CHANGE 56] Arena use by player rank, over every capture day: share of rank 1-10 lineups / rank 11-30 lineups with the hero
    ids = _ids(); n10 = n30 = 0; c10 = {}; c30 = {}
    for d in _meta_days().values():
        for pl in d.get('players', []):
            r, lu = pl.get('rank') or 99, {ids.get(str(x)) for x in pl.get('lineup') or []} - {None}
            if not lu or r > 30: continue
            if r <= 10: n10 += 1; [c10.__setitem__(s, c10.get(s, 0) + 1) for s in lu]
            else: n30 += 1; [c30.__setitem__(s, c30.get(s, 0) + 1) for s in lu]
    for k, sk in S.items():
        h = H.get(k)
        if not h or h.get('rarity') not in ('Legendary', 'Elite'): continue
        f = {}; ks = {}
        for v in sk['skills'].values():
            if v['type'] == 'Awakened' and v['effect'].lower().startswith('enhances'): ks[v['name'].lower()] = ['enhances']; continue   # counted through the skill it upgrades
            got = {}
            # [BUILD CHANGE 46] split "A, and B when garrisoning" so only the rally/garrison/siege/gathering half drops
            for cl in [c for s_ in re.split(r'(?<=\.)\s', v['effect'].lower()) for c in (re.split(r',? and (?=[^.]*\b(?:garrison|rall|siege|gather))', s_) if re.search(_SC_OUT, s_) else re.split(r' and (?=have an? \d+% chance)', s_))]:
                if re.search(_SC_OUT, re.sub(r'\([^)]*\)', '', cl)) and not re.search(_SC_KEEP, cl): continue   # a bracket note like '(higher when garrisoned)' doesn't make the whole effect a garrison one
                m = re.search(r'(\d+)% chance', cl); ch = max(int(m.group(1)) / 100, 0.2) if m else 1
                if 'zombie' in cl:
                    for r, n in _SC_Z:
                        if re.search(r, cl): got[n] = max(got.get(n, 0), ch)
                    cl = ' '.join(x for x in re.split(r',| plus | and |\. ', cl) if 'zombie' not in x)
                hit = [n for n, r in _SC_R if re.search(r, cl)]
                if 'nuke' in hit and re.search(r'shield (that )?absorbs', cl) and not re.search(r'true dmg|deals? (direct )?dmg|hits? ', cl): hit.remove('nuke')   # a shield's size is not a hit
                if 'debuff' in hit: hit = [n for n in hit if n not in ('atk', 'def', 'hp', 'cut', 'dmg')]
                for n in hit:
                    n2 = 'nukeA' if n == 'nuke' and v['type'] == 'Active' else n
                    got[n2] = max(got.get(n2, 0), ch)
            for n, x in got.items(): f[n] = round(f.get(n, 0) + x, 2)
            if got: ks[v['name'].lower()] = sorted(got)  # [BUILD CHANGE 47] markers per skill, for the Memory Trip chips
        tr = (T.get(k, {}).get('trees') or ['', '', ''])[1]
        slug = _ids().get(str(IC.get(k, {}).get('iconId'))) or NAME_MAP.get(h['name'].lower()) or re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', h['name'].lower()))   # [BUILD CHANGE 50] game id first, name only as fallback
        u = use.get(slug, 0)
        out[slug] = {'n': h['name'], 'r': h['rarity'], 'q': h.get('squadType'), 'tr': tr, 'f': f,
                     't': 'z' if tr == 'Zombie Hunter' else 'c' if tr in _SC_TREE else '',
                     'w': 1 if k in W else 0, 's': 1 if IC.get(k, {}).get('iconId') in skins else 0,
                     'k': ks, 'u': round(u / N * 100), 'u10': round(c10.get(slug, 0) / max(n10, 1), 3), 'u30': round(c30.get(slug, 0) / max(n30, 1), 3)}
    return out
_SCOREF_CACHE = None
def _scoref_js():  # [BUILD CHANGE 57] hero markers + arena pair data, built once per run
    global _SCOREF_CACHE
    if _SCOREF_CACHE is None:
        _SCOREF_CACHE = 'window.DLS_SCOREF = ' + json.dumps(_scorecard(), ensure_ascii=False, separators=(',', ':')) + ';window.DLS_PAIRF = ' + json.dumps(_pairf(), separators=(',', ':')) + ';'
    return _SCOREF_CACHE
def _pairf():  # [BUILD CHANGE 57] arena pairs by player rank: how often the two are fielded TOGETHER (a squad), relative to the most-fielded pair (= 1)
    ids = _ids(); c10 = {}; c30 = {}
    for d in _meta_days().values():
        for pl in d.get('players', []):
            r = pl.get('rank') or 99
            if r > 30: continue
            for sq in pl.get('squads') or []:
                if len(sq) != 2: continue
                a, b = ids.get(str(sq[0])), ids.get(str(sq[1]))
                if not a or not b or a == b: continue
                k = '|'.join(sorted((a, b))); D = c10 if r <= 10 else c30; D[k] = D.get(k, 0) + 1
    m10, m30 = max(c10.values() or [1]), max(c30.values() or [1])
    return {k: [round(c10.get(k, 0) / m10, 3), round(c30.get(k, 0) / m30, 3)] for k in set(c10) | set(c30)}
def _weapons():  # [BUILD CHANGE 45] Doomsday Weapons by sheet slug: slug -> [name, effect]
    W = json.load(open(srcf('data/weapons.json'), encoding='utf-8')); H = {h['id']: h for h in json.load(open(srcf('data/heroes.json'), encoding='utf-8'))}; out = {}
    for k, w in W.items():
        n = H.get(k, {}).get('name', k); IC = json.load(open(srcf('data/heroIcons.json'), encoding='utf-8'))
        sl = _ids().get(str(IC.get(k, {}).get('iconId'))) or NAME_MAP.get(n.lower()) or re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', n.lower()))
        out[sl] = [w['name'], w['effect']]
    return out
TREE_JS = open(srcf('talent_tree.js'), encoding='utf-8').read()  # [BUILD CHANGE 19] game-style talent tree drawing
def _hmeta():  # [BUILD CHANGE 28] slim hero facts for the shared hero editor: slug -> [name, tier, role, rarity, squadType, example]
    cd = json.load(open(srcf('data/compare-data.json'), encoding='utf-8')); ids = _ids(); out = {}
    for h in cd['heroes']:
        out[ids.get(str(h.get('icons', {}).get('iconId')), h['id'])] = [h['name'], h.get('tier') or '', h.get('role') or '', h.get('rarity') or '', h.get('squadType') or '', h.get('example') or {}]
    return out
_HE = None
# [BUILD CHANGE 30] Theory score per hero (Power / Utility / Availability, each 1-10) for the tier lists.
# Power = average of the guide tier, the published tier list and the player tier list (base).
# Utility = Rally / Garrison / Field from the hero's talent trees (specialised = 1) or skill text (usable = 0.5), + Support, niche modes.
# Availability = rarity, collab heroes low. Notes = skin / transcend / mode-restriction flags from the pasted guides.
TIER_PTS = {'SS': 10, 'S+': 9.5, 'S': 9, 'S-': 8.5, 'A+': 8, 'A': 7.5, 'A-': 7, 'B+': 6.5, 'B': 6, 'B-': 5.5, 'C+': 5, 'C': 4.5, 'C-': 4, 'D+': 3.5, 'D': 3, 'D-': 2.5}
THEORY_NOTES = {
    'miyamoto-daichi': ['skin', 'Jumps a full tier with his skin'], 'louis': ['skin', 'Jumps a full tier with his skin'],
    'cynthia': ['skin', 'Jumps a full tier with her skin'], 'catherine-calamity': ['skin', 'Jumps a full tier with her skin'],
    'boyd-warden': ['trans', 'Skill 2 must be transcended before he works in Field or Garrison'],
    'stella': ['trans', 'Skills 2 and 3 must be transcended before she works in Field or Garrison'],
    'julien': ['mode', 'His debuff does not work in Rallies or Garrison'],
}
COLLAB = {'eren-yeager', 'mai'}
_RALLY = ['rally', 'rallies', 'siege', 'lookout tower']; _GARR = ['garrison']; _FIELD = ['field', 'travel speed']
def _theory():
    c = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))['heroes']
    t = json.load(open(srcf('data/tiers.json'), encoding='utf-8'))
    tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
    ids = _ids(); out = {}
    # top-10 proof: each player once per capture day; rank-weighted share of top-10 lineups (#1 = 1.0 ... #10 = 0.55)
    t10, tw, n10 = {}, {}, 0
    for d, m in _meta_days().items():
        for pl in m['players']:
            if not pl.get('lineup') or not pl.get('rank') or pl['rank'] > 10: continue
            n10 += 1; w = 1 - (pl['rank'] - 1) * 0.05
            for gid in set(pl['lineup']):
                sl = ids.get(str(gid))
                if sl: t10[sl] = t10.get(sl, 0) + 1; tw[sl] = tw.get(sl, 0) + w
    twmax = max(tw.values()) if tw else 1
    for h in c:
        g = ids.get(str((h.get('icons') or {}).get('iconId')), h['id'])
        tiers = [x for x in (h.get('tier'), t['published'].get(h['id']), (t['player'].get(h['id']) or {}).get('base')) if x in TIER_PTS]
        P = round(sum(TIER_PTS[x] for x in tiers) / len(tiers), 1) if tiers else 5.0
        tr = (tal.get(h['id']) or {}).get('trees', [])[1:]
        txt = ' '.join(f"{s.get('name','')} {s.get('effect','')}" for s in h['skills'].values()).lower()
        def mode(tree, terms, extra=()): return 1 if (tree in tr or any(e in tr for e in extra)) else 0.5 if any(w in txt for w in terms) else 0
        rally, garr, field = mode('Siege', _RALLY), mode('Garrison', _GARR, ('Defense',)), mode('Field Battle', _FIELD, ('General',))
        core = rally + garr + field
        U = 2 + core * 2.5 + (0.5 if 'Support' in tr else 0)
        niche = [n for n, k in (('Zombies', 'Zombie Hunter'), ('Gathering', 'Gather')) if k in tr]
        if core < 1 and 'Zombie Hunter' in tr: U = max(U, 4)
        if 'Gather' in tr and core < 1: U = min(U, 2.5)
        U = round(min(10, U), 1)
        if t10.get(g):  # proven in the top 10 = proven PvP hero: at least two core modes' worth of Utility
            U = max(U, 7.0)
        U = round(min(10, U), 1)
        A = 5.0 if h['id'] in COLLAB else {'Legendary': 8.0, 'Elite': 9.0}.get(h['rarity'], 10.0)  # tie-breaker range only
        tp = t['player'].get(h['id']) or {}
        jump = tp.get('transcended') if tp.get('transcended') in TIER_PTS and TIER_PTS[tp['transcended']] - TIER_PTS.get(tp.get('base'), 0) >= 1 else None
        modes = [m for m, v in (('Rally', rally), ('Garrison', garr), ('Field', field)) if v >= 1] + [m + '?' for m, v in (('Rally', rally), ('Garrison', garr), ('Field', field)) if v == 0.5] + (['Support'] if 'Support' in tr else []) + niche
        out[g] = {'P': P, 'U': U, 'A': A, 't10': t10.get(g, 0), 'tw': round(tw.get(g, 0) / twmax, 3), 'n10': n10, 'tiers': tiers, 'modes': modes, 'squad': h.get('squadType', ''), 'rarity': h['rarity'],
                  'jump': [tp.get('base'), jump] if jump else None, 'note': THEORY_NOTES.get(h['id']), 'collab': h['id'] in COLLAB}
    return out
TIER_DRAG_JS = '<script>' + open(srcf('tier_drag.js'), encoding='utf-8').read() + '</script>'  # [BUILD CHANGE 31]
# [BUILD CHANGE 32] Farming marches preview: example lineups with each hero's farming skills (icons + max values) and the Zombie Hunter talents
FARM_LINEUP = [[('lee', ['2']), ('martin', ['3'])], [('jaden', ['2']), ('russell', ['3', '2'])], [('peggy', ['3']), ('samuel', ['3'])],   # Kris demoted (Sid): no Zombie Hunter tree
               [('cynthia', ['4']), ('park-dong-wook', ['2'])], [('catherine-calamity', ['3']), ('akemi', ['3'])]]
FARM_BOOST = [('martin', ['3']), ('russell', ['3', '2']), ('lee', ['2'])]   # EXP leads (skill boosts leader AND assistant) + Lee: full Zombie Hunter tree. Kris demoted (Sid)
FARM_TALENTS = [('Practical Experience', 'exp', 'Squad EXP from killing zombies +18%'), ('Perfect Policy', 'ps', '−8 stamina when attacking zombies'),
                ('Spoils of Battle', 'resource', '15 bonus Random Resource Pack III when spending stamina on zombies'), ('Post-War Aid', 'zombie2', 'Heals some lightly wounded after killing zombies')]
def _farm_marches():
    c = {h['id']: h for h in json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))['heroes']}
    tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
    files = {'1': 'skill_1_active', '2': 'skill_2_passive', '3': 'skill_3_passive', '4': 'skill_4_passive', 'awakened': 'skill_5_awakening'}
    def fill(sk):
        e = sk['effect']
        for comp in sk.get('components') or []:
            if comp.get('values'): v = abs(comp['values'][-1]); e = e.replace('X%', f'{v:g}%', 1) if comp.get('pct') else e.replace('X', f'{v:g}', 1)
        return e.split(' Unlocks at')[0]
    out = []
    for m in FARM_LINEUP:
        row = []
        for cid, keys in m:
            h = c[cid]; gid = h['icons']['iconId']
            row.append({'name': h['name'], 'type': h['squadType'], 'id': gid, 'zh': 'Zombie Hunter' in tal.get(cid, {}).get('trees', []),
                        'skills': [{'name': h['skills'][k]['name'], 'icon': f'heroes/{gid}/{files[k]}.png', 'text': fill(h['skills'][k])} for k in keys]})
        out.append(row)
    def one(cid, keys):
        h = c[cid]; gid = h['icons']['iconId']
        return {'name': h['name'], 'type': h['squadType'], 'id': gid, 'zh': 'Zombie Hunter' in tal.get(cid, {}).get('trees', []),
                'exp': next((comp['values'][-1] for k in keys for comp in h['skills'][k].get('components') or [] if comp.get('label') == 'EXP' or 'EXP' in h['skills'][k]['effect'] and comp.get('pct')), None),
                'skills': [{'name': h['skills'][k]['name'], 'icon': f'heroes/{gid}/{files[k]}.png', 'text': fill(h['skills'][k])} for k in keys]}
    # every hero, keyed by game slug: farming skills (zombies, EXP, stamina, resource packs), the EXP boost it gives leader + assistant, talent trees
    ids = _ids(); H = {}; FARMKW = re.compile(r'zombie|exp gained|stamina|resource pack', re.I)
    for cid, h in c.items():
        gid = h['icons']['iconId']; sl = ids.get(str(gid))
        if not sl: continue
        ks = [k for k in files if k in h['skills'] and FARMKW.search(h['skills'][k].get('effect', ''))]
        def expv(sk):   # the EXP % this skill gives the leader and assistant (max level)
            if 'EXP gained by' not in sk['effect']: return 0
            comps = [cp for cp in sk.get('components') or [] if cp.get('values')]
            cp = next((cp for cp in comps if 'EXP' in (cp.get('label') or '')), comps[0] if comps else None)
            return cp['values'][-1] if cp else 0
        exp = sum(expv(h['skills'][k]) for k in ks)
        H[sl] = {'name': h['name'], 'type': h['squadType'], 'id': gid, 'slug': sl, 'trees': tal.get(cid, {}).get('trees', [])[1:], 'exp': exp,
                 'skills': [{'name': h['skills'][k]['name'], 'icon': f'heroes/{gid}/{files[k]}.png', 'text': fill(h['skills'][k]), 'exp': 'EXP gained by' in h['skills'][k]['effect']} for k in ks]}
    boost = [ids.get(str(c[cid]['icons']['iconId'])) for cid, _ in FARM_BOOST]
    SUP = {'name': 'Recovery Pill', 'icon': 'talents/icon_talent_cure_2.png', 'text': 'Healing +10% (Support tree)'}
    return {'SUP': SUP, 'H': H, 'BS': boost, 'B': [one(cid, keys) for cid, keys in FARM_BOOST], 'L': out, 'T': [{'name': n, 'icon': f'talents/icon_talent_{i}_2.png', 'text': t} for n, i, t in FARM_TALENTS]}
# [BUILD CHANGE 42] Memory Trip verdict per skill (Sid, 2026-12-10): everything applies EXCEPT what a skill limits to rallies, garrison,
# sieges, non-combat (gathering, load, construction, stamina) or troop-type targets (zombies have no troop type). Clause level:
# a leading 'During Rallies, / When garrisoning,' covers the sentence, a trailing condition covers its own clause, 'not in a rally' is no condition.
_MT_NEG=r"\bnot (in a rally|rallying|garrison(ed|ing)?|in a garrison|during (a )?siege)|(aren't|isn't|are not|is not) (rallying|garrison(ed|ing)?|in a rally)|\bexcept\b|outside (of )?(a )?(rall|garrison)"
def _mt_cond(t):
    s=t.lower()
    if re.search(_MT_NEG,s): return ''
    if re.search(r'garrison',s): return 'garrison'
    if re.search(r'\bsiege|lookout tower',s): return 'siege'
    if re.search(r'rally capacity',s): return 'rally'
    if re.search(r'\brall(y|ies|ying)\b',s): return 'rally'
    if re.search(r'\b(to|from|against) (infantry|rider|ranged|engine) squads|vs (infantry|rider|ranged)',s): return 'vs players'
    if re.search(r'\bgather|resource node|resources? (raided|when)|shelter construction|stamina',s): return 'noncombat'
    return ''
def _mt_noncombat(cl):
    s=cl.lower()
    return bool(re.search(r'gathering speed|squad load|\bload\b|more resources|resource pack|construction speed|stamina',s)) and not re.search(r'\bhp\b|\bdef\b|\batk\b|dmg|damage|heal|squad capacity|travel speed',s)
def _mt_cats(sen):
    s=sen.lower(); out=set()
    if 'zombie' in s or 'hivemind' in s: out.add('zombie')
    if re.search(r'\bheal|recover|lightly wounded|healing',s): out.add('heal')
    if re.search(r'(dmg|damage) (taken|received)|shield|\bdef\b|\bhp\b|block|immun|removes? debuff|dodge|heavily wounded',s): out.add('survive')
    if re.search(r'\bdmg\b|damage|\batk\b|lethality|crit|damage factor|basic attack|body weapon',s): out.add('damage')
    if re.search(r'\brage\b',s): out.add('rage')
    if re.search(r'squad capacity',s): out.add('troops')
    if re.search(r'travel speed|\bslow|stun|silence|taunt|\bexp\b|cooldown|speed',s): out.add('utility')
    return out
def _mt_parts(effect):
    out=[]
    for sen in [x.strip() for x in re.split(r'(?<=\.)\s+',effect) if x.strip()]:
        lead=re.match(r'^((during|when|while|if|after|before)[^,]{0,80}),\s*(.*)$',sen,re.I)
        lc=_mt_cond(lead.group(1)) if lead else ''
        body=lead.group(3) if lead else sen
        # clauses: ", and " / " and increases|reduces|deals" / ";"
        cls=[x for x in re.split(r',\s*and\s+|;\s*|\s+and\s+(?=(increases|reduces|deals|grants|gives|heals|recovers)\b)',body) if x and x not in ('increases','reduces','deals','grants','gives','heals','recovers')]
        for i,cl in enumerate(cls):
            w=lc or _mt_cond(cl)
            if not w and _mt_noncombat(cl): w='noncombat'
            out.append((w,cl))
    return out
def _mt_verdict(effect):
    P = _mt_parts(effect.split(' Unlocks at')[0]); live = [cl for w, cl in P if not w]; drop = sorted({w for w, cl in P if w})
    cs = set().union(*[_mt_cats(cl) for cl in live]) if live else set()
    return {'in': bool(cs), 'cat': sorted(cs), 'drop': drop}
def _skills():  # [BUILD CHANGE 31] every Elite/Legendary skill with parsed numbers (max level) for the Skill list + Memory Trip builder
    c = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))['heroes']
    T = json.load(open(srcf('data/talents.json'), encoding='utf-8')); tal, trees = T['heroTrees'], T['trees']
    tv = lambda tree, name: next((t['max'] * t['per'][0] for t in trees.get(tree, {}).get('talents', []) if t['name'] == name), 0)
    TREE = {'ZH': {'zd': tv('Zombie Hunter', 'Weakness Detection') + tv('Zombie Hunter', 'Fatal Attack'), 'hf': tv('Zombie Hunter', 'Post-War Aid')},
            'SUP': {'heff': tv('Support', 'Recovery Pill'), 'dr': tv('Support', 'Special Defense')}}
    files = {'1': 'skill_1_active', '2': 'skill_2_passive', '3': 'skill_3_passive', '4': 'skill_4_passive', 'awakened': 'skill_5_awakening'}
    ids = _ids(); out = []; A = _adv(); HJ = {x['id']: x for x in _heroes()}; POS = {'1': 0, '2': 1, '3': 2, '4': 3, 'awakened': 4}
    for h in c:
        gid = h['icons']['iconId']; sl = ids.get(str(gid))
        if not sl or gid in HIDDEN_HEROES: continue
        sk = []
        for k, x in h['skills'].items():
            e = x['effect']; comps = [cp for cp in x.get('components') or [] if cp.get('values')]; pos = []
            for cp in comps:
                v = abs(cp['values'][-1]); m = re.search(r'(?<![A-Za-z])X(?![A-Za-z])', e); i = m.start() if m else -1; pos.append(i)
                if m: e = e[:i] + f'{v:g}' + e[i + 1:]
            txt = e.split(' Unlocks at')[0]; lo = txt.lower()
            # which sentence each number sits in: a number in a garrison / siege / rally-only sentence is left out of the tags
            def only_where(i):
                if i < 0: return ''
                a = lo.rfind('. ', 0, i) + 1; b = lo.find('. ', i); sen = lo[a: b if b > 0 else len(lo)]
                if re.search(r'not (in a rally or )?garrison|not rallying', sen): return ''
                return 'garrison' if 'garrison' in sen else 'siege' if 'siege' in sen else 'rally' if re.search(r'rall', sen) else ''
            ws = [only_where(i) for i in pos]
            ctx = ws[0] if ws and all(w and w == ws[0] for w in ws) else 'siege' if lo.startswith('during siege') else 'pvp' if re.search(r'defeats? (enemy )?squads', lo) else 'zombie' if 'zombie' in lo else 'any'
            hs = (HJ.get(gid) or {}).get('skills') or []; grp = hs[POS[k]].get('group') if k in POS and POS[k] < len(hs) else None; av = A.get(str(grp)) or {}
            d = {'k': k, 'adv': av.get('adv') or '', 'adv_lv': av.get('adv_lv') or [], 'kind': x.get('type', ''), 'name': x['name'], 'icon': f'heroes/{gid}/{files.get(k, "skill_1_active")}.png', 'text': txt, 'ctx': ctx,
                 'hf': 0, 'hpct': 0, 'heff': 0, 'zd': 0, 'dr': 0, 'sh': 0, 'rage': 0, 'dmg': 0, 'cl': 1 if 'removes debuff' in lo else 0, 'mt': _mt_verdict(x['effect'])}
            nb = sum(1 for cp in comps if cp['kind'] == 'DMG bonus')
            for cp, w in zip(comps, ws):
                if w and ctx not in ('garrison', 'siege', 'rally'): d['part'] = w; continue   # that number only works in garrison / siege / rally
                v = cp['values'][-1]; kd = cp['kind']; lab = (cp.get('label') or '').lower()
                if kd == 'Heal':
                    if not cp.get('pct'): d['hf'] += v
                    elif v > 0 and re.search(r'of (the|this) dmg', lo): d['hpct'] += v
                    elif v > 0 and 'healing' in lo and 'more dmg' not in lo: d['heff'] += v
                elif kd == 'DMG bonus' and ('zombie' in lab or ('zombie' in lo and nb == 1)): d['zd'] += v
                elif kd == 'DMG reduction' and v > 0 and 'taken' in lo: d['dr'] += v
                elif kd == 'Shield': d['sh'] += v
                elif kd == 'Rage': d['rage'] += v
                elif kd == 'Damage factor' and x.get('type') in ('Active', 'Awakened'): d['dmg'] = max(d['dmg'], v)
            # awakening notes without numbers are kept too (shown as the 5th icon; they carry no tags)
            sk.append(d)
        out.append({'sl': sl, 'name': h['name'], 'rar': h.get('rarity', ''), 'troop': h.get('squadType', ''), 'gid': gid, 'trees': tal.get(h['id'], {}).get('trees', []), 'skills': sk})
    return {'TREE': TREE, 'H': out}
def skills_js(): return '<script>window.DLS_SKILLS = ' + json.dumps(_skills(), ensure_ascii=False, separators=(',', ':')) + ';</script>'
def _adv():  # [BUILD CHANGE 34] Adventure text per skill group (skills_adventure.json, from the game's MultiplierSkillDesKey)
    return json.load(open('skills_adventure.json', encoding='utf-8')) if os.path.exists('skills_adventure.json') else {}
def adv_js():  # [BUILD CHANGE 35] Z-Virus Adventure: heroes in the mode, their line, and every skill's Adventure text
    if not os.path.exists('adventure_heroes.json'): return '<script>window.DLS_ADV = [];</script>'
    AH = json.load(open('adventure_heroes.json', encoding='utf-8')); line = AH['line']; repl = AH.get('repl', {}); A = _adv(); ids = _ids(); main = {str(g['id']) for g in GAME}; out = {}
    for h in sorted(_heroes(), key=lambda h: str(h['id']) not in main):
        gid = str(h['id']); sl = ids.get(gid)
        if gid not in line or not sl or sl in out: continue
        out[sl] = {'sl': sl, 'gid': h['id'], 'name': h['name'], 'q': h.get('quality', 0), 'line': line[gid], 'repl': repl.get(gid),
                   'skills': [{'g': x.get('group'), 'name': x.get('name', ''), 'icon': x.get('file', ''), 'kind': x.get('kind', ''), 'battle': x.get('description', ''),
                               'adv': (A.get(str(x.get('group'))) or {}).get('adv') or '', 'lv': (A.get(str(x.get('group'))) or {}).get('adv_lv') or []} for x in h.get('skills') or []]}
    return '<script>window.DLS_ADV = ' + json.dumps(list(out.values()), ensure_ascii=False, separators=(',', ':')) + ';</script>'
def skicons_js():  # [BUILD CHANGE 32] every hero's skill icons + text by sheet slug (main form first), for skill strips with hover text
    main = {str(g['id']) for g in GAME}; ids = _ids(); out = {}
    for h in sorted(_heroes(), key=lambda h: (str(h['id']) not in main, -len(h.get('skills') or []))):
        sl = ids.get(str(h['id']))
        if sl and sl not in out and h.get('skills'):
            A = _adv(); out[sl] = [[x.get('file', ''), x.get('name', ''), x.get('kind', ''), x.get('description', ''), (A.get(str(x.get('group'))) or {}).get('adv') or ''] for x in h['skills']]
    return '<script>window.DLS_SKICONS = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';</script>'
def theory_js(): return '<script>window.DLS_THEORY = ' + json.dumps(_theory(), ensure_ascii=False, separators=(',', ':')) + ';</script>'
def hero_edit_js():  # built on first use (needs the game data loaded below)
    global _HE
    if _HE is None: _HE = '<script>window.DLS_HMETA = ' + json.dumps(_hmeta(), ensure_ascii=False, separators=(',', ':')) + ';</script>' + open(srcf('hero_edit.js'), encoding='utf-8').read()
    return _HE
SHARE_JS = '<script>/* [BUILD CHANGE 26] share links: a 🔗 on each section heading; the outer page builds the link (#tab/section) */\n(function () {\n  if (window.top === window) return;\n  const css = document.createElement(\'style\');\n  css.textContent = \'.dls-share{margin-left:8px;border:0;background:transparent;cursor:pointer;font-size:.8em;opacity:.35;vertical-align:middle;padding:2px 4px;border-radius:4px;line-height:1}.dls-share:hover,.dls-share:focus-visible{opacity:1;background:#ffffff14}[data-sid]{scroll-margin-top:12px}\';\n  document.head.appendChild(css);\n  const slug = t => String(t).toLowerCase().replace(/&/g, \' \').replace(/[^a-z0-9]+/g, \' \').trim().split(\' \').slice(0, 4).join(\'-\');\n  function tag() {\n    document.querySelectorAll(\'section\').forEach(sec => {\n      const h = sec.querySelector(\'h2\'); if (!h || h.closest(\'section\') !== sec || h.querySelector(\'.dls-share\')) return;\n      const num = h.querySelector(\'.num\'), id = num ? num.textContent.trim() : slug(h.textContent);\n      if (!id) return;\n      sec.dataset.sid = id;\n      const b = document.createElement(\'button\'); b.type = \'button\'; b.className = \'dls-share\'; b.textContent = \'🔗\';\n      b.title = \'Copy a link to this section\'; b.setAttribute(\'aria-label\', b.title);\n      b.onclick = e => { e.stopPropagation(); window.top.postMessage({ dlsShare: id }, \'*\'); };\n      h.appendChild(b);\n    });\n    // any heading marked data-share="id" gets its own link too (e.g. meta #top10)\n    document.querySelectorAll(\'[data-share]\').forEach(h => {\n      if (h.querySelector(\'.dls-share\')) return; const id = h.dataset.share; h.dataset.sid = id;\n      const b = document.createElement(\'button\'); b.type = \'button\'; b.className = \'dls-share\'; b.textContent = \'🔗\';\n      b.title = \'Copy a link to this part\'; b.setAttribute(\'aria-label\', b.title);\n      b.onclick = e => { e.stopPropagation(); window.top.postMessage({ dlsShare: id }, \'*\'); };\n      h.appendChild(b);\n    });\n  }\n  function go(r) {\n    if (!r) return;\n    if (typeof window.dlsOnRoute === \'function\' && window.dlsOnRoute(r)) return;   // pages with their own sub-tabs\n    tag(); const el = document.querySelector(`[data-sid="${CSS.escape(r)}"]`);\n    if (el) el.scrollIntoView({ block: \'start\' });\n  }\n  window.dlsRouteSub = sub => window.top.postMessage({ dlsRouteSub: sub }, \'*\');   // a page reports its own sub-tab\n  window.addEventListener(\'message\', e => { if (e.data && \'dlsRoute\' in e.data) go(e.data.dlsRoute); });\n  if (document.readyState === \'loading\') document.addEventListener(\'DOMContentLoaded\', tag); else tag();\n  setTimeout(tag, 1200);\n})();\n</script>\n'
def with_linker(html):
    i = html.find('<head>')
    if i >= 0: html = html[:i + 6] + head_js() + (TREE_JS if 'dlsTalentTree' in html else '') + (hero_edit_js() if 'dlsHeroEdit' in html else '') + (theory_js() if 'DLS_THEORY' in html else '') + (skills_js() if 'DLS_SKILLS' in html else '') + (skicons_js() if 'DLS_SKICONS' in html else '') + (adv_js() if 'DLS_ADV' in html else '') + (TIER_DRAG_JS if 'dlsTierDrag' in html else '') + html[i + 6:]
    i = html.rfind('</body>')
    return html[:i] + LINKER + SHARE_JS + html[i:] if i >= 0 else html + LINKER + SHARE_JS

# [COMBINED] Game data from heroes.json (playable heroes only: 3 tags) -> embedded in roster
def _slug(n): return re.sub(r'^-+|-+$', '', re.sub(r'[^a-z0-9]+', '-', n.lower().replace('&', ' ')))
_raw = _heroes()
_src = json.load(open('sources.json', encoding='utf-8'))
# [BUILD CHANGE 2] all playable heroes (hero_type 1, 3 tags): Common 1 / Uncommon 2 / Elite 3 / Legendary 4.
# Zombies/bosses (hero_type 2) and the 9999 placeholder are skipped.
# Same hero in two rarities (Peggy Uncommon+Elite, Norah Elite+Legendary) -> one entry, top rarity wins, lower kept in 'forms'.
SLUG_ALIAS = {}  # Akemi now uses the game name/slug (was kashima-akemi)
_by = {}
for h in _raw:
    if h.get('hero_type') != 1 or h['id'] == 9999 or len(h.get('tags', [])) != 3: continue
    sl = _slug(h['name']); sl = SLUG_ALIAS.get(sl, sl)
    _by.setdefault(sl, []).append(h)
GAME = []
for sl, hs in _by.items():
    hs.sort(key=lambda h: (-h['quality'], -h['id']))
    h = hs[0]
    GAME.append({'id': h['id'], 'name': h['name'], 'slug': sl, 'title': h.get('title', ''), 'q': h['quality'],
                 'tags': [[t['name'], t['icon']] for t in h['tags']], 'portrait': h.get('portrait', ''), 'round': h.get('round', ''),
                 'skins': h.get('skins', []),
                 'strategy': h.get('strategy'),  # [BUILD CHANGE 8] game Strategy screen data
                 'anims': h.get('anims', []),  # [BUILD CHANGE 5] Spine 3.8 animation entries (paths, bounds, stages)
                 'skills': [[s['kind'], s['name'], s['description'], s['file']] for s in h['skills']],
                 'forms': [{'id': x['id'], 'q': x['quality'], 'title': x.get('title', ''), 'round': x.get('round', ''), 'portrait': x.get('portrait', ''), 'strategy': x.get('strategy')} for x in hs[1:]]})
# [/BUILD CHANGE 2]
GAME_JS = 'const GAME = ' + json.dumps(GAME, ensure_ascii=False) + ';\n  const GAME_SOURCES = ' + json.dumps(_src) + ';'
# [BUILD CHANGE 8] strategy.json (lineups, talent plans, talent trees) + obtain names for the sheets
_strat = _strategy()
# [BUILD CHANGE 18] Guide-made "Rally Lead · PvE" talent plan per rally-capable hero (the game has none).
# Same shape as the game's plans (trees / targets / path), so the Roster sheet and PvE Rally tab draw it on the real trees.
# Rally nodes first, then zombie value, then what the 74 points still reach. A node opens when ANY front node is maxed.
PVE_PRIORITY = [('Zombie Hunter', 'Total Destruction'), ('Leader', 'Charisma'), ('Leader', 'Inspirit'), ('Zombie Hunter', 'Fatal Attack'),
    ('Zombie Hunter', 'Weakness Detection'), ('Siege', 'Quick Rally'), ('Siege', 'Defensive Attack'), ('Zombie Hunter', 'Practical Experience'),
    ('Zombie Hunter', 'Perfect Policy'), ('Siege', 'Brave Fight'), ('Leader', 'Joint Attack'), ('Zombie Hunter', 'Spoils of Battle'), ('Zombie Hunter', 'Post-War Aid')]
RALLY_TREES = ('Zombie Hunter', 'Leader', 'Siege')
def _pve_plans(st):
    tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
    cd = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))
    ids = _ids(); byname = {t['name']: (int(tid), t) for tid, t in st['talent_trees'].items()}
    out = {}
    for h in cd['heroes']:
        slug = ids.get(str(h.get('icons', {}).get('iconId')), h['id'])
        names = tal.get(h['id'], {}).get('trees', [])
        T = {n: byname[n] for n in names if n in byname and n in RALLY_TREES}
        if not T: continue
        got, order, left = {}, [], 74
        nd = lambda tn, i: next(n for n in T[tn][1]['nodes'] if n['id'] == i)
        def path_to(tn, i, seen):
            if i in seen: return None
            n = nd(tn, i); here = [] if (tn, i) in got else [n]
            if not n['front']: return here
            best = None
            for f in n['front']:
                p = path_to(tn, f, seen | {i})
                if p is not None and (best is None or sum(x['max_level'] for x in p) < sum(x['max_level'] for x in best)): best = p
            return None if best is None else best + here
        def buy(tn, n, pts):
            nonlocal left
            got[(tn, n['id'])] = pts; left -= pts; order.append((tn, n, pts))
        for tn, nm in PVE_PRIORITY:
            if tn not in T: continue
            tgt = next((n for n in T[tn][1]['nodes'] if n['name'] == nm), None)
            if not tgt or (tn, tgt['id']) in got: continue
            p = path_to(tn, tgt['id'], frozenset())
            if p is not None and sum(x['max_level'] for x in p) <= left:
                for n in p:
                    if (tn, n['id']) not in got: buy(tn, n, n['max_level'])
        for _ in range(60):
            if left <= 0: break
            opn = [(tn, n) for tn in T for n in T[tn][1]['nodes'] if (tn, n['id']) not in got
                   and (not n['front'] or any(got.get((tn, f)) == nd(tn, f)['max_level'] for f in n['front']))]
            if not opn: break
            tn, n = min(opn, key=lambda x: x[1]['max_level'])
            buy(tn, n, min(n['max_level'], left))
        used = 74 - left
        trees_used = [T[tn][0] for tn in T if any(o[0] == tn for o in order)]
        split = ' · '.join(f"{tn} {sum(o[2] for o in order if o[0] == tn)}" for tn in T if any(o[0] == tn for o in order))
        rest = [n for n in names if n not in T]
        out['pve-' + slug] = {'id': 'pve-' + slug, 'guide': True, 'name': 'Rally Lead · PvE',
            'text': f"Built by this guide for starting PvE rallies (zombies, Hivemind, bosses): rally nodes first, then zombie damage, EXP and stamina. {used} of 74 points ({split})."
                    + (f" The other {74 - used} go into {', '.join(rest)}, which has no rally nodes." if used < 74 and rest else ''),
            'trees': trees_used,
            'targets': [{'tree': T[tn][0], 'talent': n['id'], 'points': pts} for tn, n, pts in order if n.get('kind') == 'skill' or pts < n['max_level']],
            'path': {str(T[tn][0]): [n['id'] for t2, n, _ in order if t2 == tn] for tn in T if any(o[0] == tn for o in order)},
            'order': [[T[tn][0], n['id'], pts] for tn, n, pts in order], 'points': used}
    return out
_strat['talent_plans'].update(_pve_plans(_strat))
# [BUILD CHANGE 21] Guide-made "Water War · Runner" plan per hero: carrying water costs -30% travel speed and adds DMG
# taken, so own travel speed comes first, then cuts to DMG taken and enemy slows, then HP/DEF. Siege, garrison, gathering
# and rally-only nodes score 0; Double-Edged Sword (more DMG taken) is avoided. Same plan format as the game's.
def _water_score(tree_name, n, troop):
    e, nm = (n.get('max_effect') or ''), n['name']
    if re.search(r'garrison|siege|gather|lookout|rally', e + ' ' + tree_name, re.I) or nm == 'Double-Edged Sword': return 0
    m = re.match(r'(Infantry|Rider|Ranged|Engine) Squad', e)
    if m and m.group(1) != troop: return 0.2                                       # another troop type's bonus
    if re.search(r'trvl spd|travel speed (increases|by \d)|increases? travel speed|march on', e, re.I) and not re.search(r"target's travel|enemies", e, re.I): return 3 if nm.startswith('All Squad') or m else 3.5
    if re.search(r"reduce the target's travel speed|reduces the travel speed of enemies", e, re.I): return 2
    if re.search(r'dmg taken[^,]*-|reduces? (skill |all )?dmg taken|reduce dmg taken', e, re.I): return 2.2
    if re.search(r'squad hp|squad def', e, re.I): return 1.2
    if re.search(r'squad atk|dmg', e, re.I): return 0.8
    return 0.4
def _speed_plans(st, prefix, pname, ptext, score):  # [BUILD CHANGE 22] shared by Water War and Bounty Ground
    tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
    cd = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))
    ids = _ids(); byname = {t['name']: (int(tid), t) for tid, t in st['talent_trees'].items()}
    out = {}
    for h in cd['heroes']:
        slug = ids.get(str(h.get('icons', {}).get('iconId')), h['id'])
        troop = h.get('squadType', '')
        T = {n: byname[n] for n in tal.get(h['id'], {}).get('trees', []) if n in byname}
        if not T: continue
        got, order, left = {}, [], 74
        nd = lambda tn, i: next(n for n in T[tn][1]['nodes'] if n['id'] == i)
        def path_to(tn, i, seen):
            if i in seen: return None
            n = nd(tn, i); here = [] if (tn, i) in got else [n]
            if not n['front']: return here
            best = None
            for f in n['front']:
                p = path_to(tn, f, seen | {i})
                if p is not None and (best is None or sum(x['max_level'] for x in p) < sum(x['max_level'] for x in best)): best = p
            return None if best is None else best + here
        def buy(tn, n, pts):
            nonlocal left
            got[(tn, n['id'])] = pts; left -= pts; order.append((tn, n, pts))
        # named talents first (best score per point of the whole path), then stats fill
        for _ in range(40):
            cands = []
            for tn in T:
                for n in T[tn][1]['nodes']:
                    if (tn, n['id']) in got or n['name'].startswith('All Squad') or n['name'].endswith(('Attack', 'Defense', 'HP', 'Speed')) and n['kind'] == 'stat' and not n.get('icon'): continue
                    sc = score(tn, n, troop)
                    if sc < 1.5: continue
                    p = path_to(tn, n['id'], frozenset())
                    if p is None: continue
                    cost = sum(x['max_level'] for x in p)
                    if cost > left: continue
                    val = sum(score(tn, x, troop) * x['max_level'] for x in p)
                    cands.append((val / cost, tn, p))
            if not cands: break
            cands.sort(key=lambda x: -x[0])
            _, tn, p = cands[0]
            for n in p:
                if (tn, n['id']) not in got: buy(tn, n, n['max_level'])
        for _ in range(80):
            if left <= 0: break
            opn = [(tn, n) for tn in T for n in T[tn][1]['nodes'] if (tn, n['id']) not in got
                   and (not n['front'] or any(got.get((tn, f)) == nd(tn, f)['max_level'] for f in n['front'])) and score(tn, n, troop) > 0]
            if not opn: break
            tn, n = max(opn, key=lambda x: (score(x[0], x[1], troop), -x[1]['max_level']))
            buy(tn, n, min(n['max_level'], left))
        used = 74 - left
        split = ' · '.join(f"{tn} {sum(o[2] for o in order if o[0] == tn)}" for tn in T if any(o[0] == tn for o in order))
        out[prefix + slug] = {'id': prefix + slug, 'guide': True, 'name': pname,
            'text': ptext(used, split),
            'trees': [T[tn][0] for tn in T if any(o[0] == tn for o in order)],
            'targets': [{'tree': T[tn][0], 'talent': n['id'], 'points': pts} for tn, n, pts in order if n.get('kind') == 'skill' or pts < n['max_level'] or not n['name'].startswith('All Squad')],
            'path': {str(T[tn][0]): [n['id'] for t2, n, _ in order if t2 == tn] for tn in T if any(o[0] == tn for o in order)},
            'order': [[T[tn][0], n['id'], pts] for tn, n, pts in order], 'points': used}
    return out
_strat['talent_plans'].update(_speed_plans(_strat, 'water-', 'Water War · Runner', lambda used, split: f"Built by this guide for Water War: carrying water costs -30% travel speed and adds DMG taken, so travel speed first, then DMG-taken cuts and enemy slows, then HP and DEF. Siege, garrison, gathering and rally nodes are skipped. {used} of 74 points ({split}).", _water_score))
# [BUILD CHANGE 22] "Bounty Ground · Hit-and-run": speed to engage and escape, slows to catch fleeing targets, then burst
# damage and DMG-taken cuts. Same exclusions as Water War.
def _bounty_score(tree_name, n, troop):
    e = (n.get('max_effect') or '')
    base = _water_score(tree_name, n, troop)
    if base == 0 or base == 0.2: return base
    if re.search(r"reduce the target's travel speed|reduces the travel speed of enemies", e, re.I): return 3.2
    if re.search(r'dmg taken[^,]*-|reduces? (skill |all )?dmg taken', e, re.I): return 1.6
    if re.search(r'squad atk|dmg', e, re.I): return 1.8
    return base
_strat['talent_plans'].update(_speed_plans(_strat, 'bounty-', 'Bounty Ground · Hit-and-run', lambda used, split: f"Built by this guide for Bounty Ground: travel speed first to catch targets and escape chases, then slows so fleeing enemies can't get away, then damage and DMG-taken cuts. Siege, garrison, gathering and rally nodes are skipped. {used} of 74 points ({split}).", _bounty_score))
# [BUILD CHANGE 23] Leaders page: three guide plans per hero. Garrison = garrison + DMG-taken cuts + rage when hit;
# Rally = rally capacity, Inspirit, Quick Rally, siege nodes, then Surging Rage / skill-DMG cuts / healing (the guide's Jin
# build); Team fight = Cooperation's Call to Arms and the "not Rallying or Garrisoned" nodes, then rage and stats.
def _troop_off(e, troop):
    m = re.match(r'(Infantry|Rider|Ranged|Engine) Squad', e)
    return bool(m and m.group(1) != troop)
def _garrison_score(tree_name, n, troop):
    e = n.get('max_effect') or ''
    if _troop_off(e, troop): return 0.2
    if re.search(r'gather|not rallying|rally attack|rally capacity|during siege|load', e, re.I) or n['name'] == 'Double-Edged Sword': return 0
    if re.search(r'garrison|lookout tower', e, re.I): return 3.5
    if re.search(r'dmg taken[^,]*-|reduces? (skill |all )?dmg taken|dmg reduction', e, re.I): return 2.5
    if re.search(r'rage when attacked|remaining squad size', e, re.I): return 2.2
    if re.search(r'squad def|squad hp|heal', e, re.I): return 1.6
    if re.search(r'squad atk|dmg', e, re.I): return 1
    return 0.3
def _rally_score(tree_name, n, troop):
    e = n.get('max_effect') or ''
    if _troop_off(e, troop): return 0.2
    if re.search(r'gather|garrison|not rallying', e, re.I) or n['name'] == 'Double-Edged Sword': return 0
    if re.search(r'rally capacity|rally attack is launched', e, re.I): return 4
    if re.search(r'during siege|lookout tower|counter dmg taken', e, re.I): return 3
    if re.search(r'rage after using a skill|skill dmg taken|healing effect', e, re.I): return 2.4
    if re.search(r'squad atk|squad def|squad hp', e, re.I): return 1.6
    if re.search(r'rage|dmg', e, re.I): return 1.2
    return 0.3
def _team_score(tree_name, n, troop):
    e = n.get('max_effect') or ''
    if _troop_off(e, troop): return 0.2
    if re.search(r'gather|garrison(?!ed)|during siege|rally attack|rally capacity|lookout', e, re.I) and not re.search(r'not rallying', e, re.I): return 0
    if n['name'] == 'Call to Arms': return 4.5
    if re.search(r'not rallying or garrisoned|flank', e, re.I): return 3
    if re.search(r'rage', e, re.I): return 2
    if re.search(r'squad atk|squad hp|squad def|dmg', e, re.I): return 1.4
    if re.search(r'trvl spd|travel speed', e, re.I): return 1
    return 0.3
_strat['talent_plans'].update(_speed_plans(_strat, 'garrison-', 'Garrison Leader', lambda used, split: f"Built by this guide for garrison and shelter defense: garrison nodes first, then cuts to DMG taken and rage when hit, then DEF and HP. Rally, siege and gathering nodes are skipped. {used} of 74 points ({split}).", _garrison_score))
_strat['talent_plans'].update(_speed_plans(_strat, 'rally-', 'Rally Leader · PvP', lambda used, split: f"Built by this guide for starting PvP rallies on towers and bases: rally capacity and Inspirit first, then siege nodes, then rage after skills, skill-DMG cuts and healing where points are left. Garrison and gathering nodes are skipped. {used} of 74 points ({split}).", _rally_score))
_strat['talent_plans'].update(_speed_plans(_strat, 'team-', 'Team Fight Leader', lambda used, split: f"Built by this guide for big alliance field fights: Call to Arms first, then the nodes that only work outside rallies and garrisons, then rage and stats. {used} of 74 points ({split}).", _team_score))
# [BUILD CHANGE 37] "Memory Trip" plan for every hero with the Zombie Hunter or Support tree (same order as the Memory Trip
# page's mini diagram): zombie DMG + Post-War Aid heal on Zombie Hunter, healing + skill-DMG cuts + rage on Support.
# Post-War Aid (node 14) only opens once every other Zombie Hunter node is full (Sid, 2026-12-08), so the plan fills the whole
# tree: zombie DMG first, then the rest, Post-War Aid last (47 points).
MT_PLANS = {'Zombie Hunter': [(1, 2), (2, 2), (5, 4), (4, 4), (8, 2), (9, 3), (12, 5), (3, 2), (6, 4), (7, 4), (10, 2), (11, 2), (13, 5), (14, 6)],
            'Support': [(1, 2), (3, 2), (7, 4), (2, 3), (6, 4), (5, 2), (4, 4), (10, 2), (12, 5), (11, 2), (13, 5)],
            'Support27': [(1, 2), (3, 2), (7, 4), (2, 3), (6, 4), (5, 2), (4, 4), (10, 2), (12, 4)]}   # 74 - 47 = 27 next to a full Zombie Hunter
def _mt_plans(st):
    tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
    cd = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))
    ids = _ids(); byname = {t['name']: int(tid) for tid, t in st['talent_trees'].items()}; out = {}
    for h in cd['heroes']:
        slug = ids.get(str(h.get('icons', {}).get('iconId')), h['id']); trees = tal.get(h['id'], {}).get('trees', [])
        tn = next((n for n in ('Zombie Hunter', 'Support') if n in trees and n in byname), None)
        if not tn: continue
        both = tn == 'Zombie Hunter' and 'Support' in trees and 'Support' in byname
        tid = byname[tn]; plan = [(tid, i, p) for i, p in MT_PLANS[tn]] + ([(byname['Support'], i, p) for i, p in MT_PLANS['Support27']] if both else [])
        tids = [tid] + ([byname['Support']] if both else [])
        out['mt-' + slug] = {'id': 'mt-' + slug, 'guide': True, 'name': 'Memory Trip',
            'text': f"Built by this guide for Memory Trip (zombie killing with healing, leader only): {tn} tree. " + (("Uses all 74 talent points: Zombie Hunter full (47), then 27 into Support for Recovery Pill (+10% healing, which also boosts the deputy's heals), Blazing Rage, Special Defense and Surging Rage. " if both else "") + "Zombie DMG first (Fatal Attack, Weakness Detection). Post-War Aid, which heals after every zombie kill, only opens once every other node in the tree is full, so the rest of the tree is filled on the way (47 points): Total Destruction is rally-only; Practical Experience (hero EXP), Perfect Policy (stamina) and Spoils of Battle (loot) don't add damage or healing and are there to unlock it." if tn == 'Zombie Hunter' else "Healing received +10% first, then skill-DMG cuts and Rage for more skill casts. Skip the travel-speed talents."),
            'trees': tids, 'targets': [{'tree': t, 'talent': i, 'points': p} for t, i, p in plan],
            'path': {str(t): [i for t2, i, _ in plan if t2 == t] for t in tids}, 'order': [[t, i, p] for t, i, p in plan], 'points': sum(p for _, _, p in plan)}
    return out
_strat['talent_plans'].update(_mt_plans(_strat))
_obt = _obtain()
STRAT_JS = ('const STRAT = ' + json.dumps(_strat, ensure_ascii=False) + ';\n  const OBTAIN = ' +
            json.dumps({'names': _obt.get('names', {}), 'heroes': _obt.get('heroes', {})}, ensure_ascii=False) + ';')
# [BUILD CHANGE 9] Arena meta days, built in as the fallback (the page reads meta/*.json live over http)
import glob, os
def _meta_days():
    out = {}
    for p in ['meta/meta.json'] + sorted(glob.glob('meta/days/*/meta.json')):
        if os.path.exists(p):
            m = json.load(open(p, encoding='utf-8')); out[m['day']] = m
    return out
META_JS = 'const META_BUILTIN = ' + json.dumps(_meta_days(), ensure_ascii=False) + ';'
def roster_src():
    src = open(srcf('roster.html'), encoding='utf-8').read()
    assert '/*GAME_DATA*/' in src
    bj = json.load(open('beasts.json', encoding='utf-8')) if os.path.exists('beasts.json') else {'beasts': [], 'attributes': [], 'elements': {}}  # [BUILD CHANGE 33] Beasts tab
    return src.replace('/*GAME_DATA*/', GAME_JS + '\n  ' + STRAT_JS + '\n  ' + META_JS + '\n  const BEASTS = ' + json.dumps(bj, ensure_ascii=False, separators=(',', ':')) + ';')
# [BUILD CHANGE 15] Shared "not a follow-me guide" disclaimer (Sid, 2026-12-02): pages with hand-written combos.
# Goes where a page has <!--DISCLAIMER-->, else right after its first </header>.
DISCLAIMER_PAGES = ['legends.html', 'f2p.html', 'p2p.html', 'p2w.html', 'waterwar.html', 'bounty.html', 'leaders.html']
DISCLAIMER = """<div class="dls-disc" role="note" style="border:1px dashed #ffe04a;border-radius:8px;padding:14px 16px;display:grid;gap:8px;margin:14px 0;background:color-mix(in srgb,#ffe04a 5%,#111118);font:15px/1.55 system-ui,sans-serif">
  <span style="font:800 .7rem/1 ui-monospace,Consolas,monospace;letter-spacing:.1em;text-transform:uppercase;color:#ffe04a">Read this first · not a follow-me guide</span>
  <p style="margin:0;color:#a098b0;font-size:.92rem;max-width:90ch">This guide is <strong style="color:#e8e0f0">a set of tools and guides to help you carve your own path</strong>, not a script to copy. Some combos here may be outdated, and some may no longer be viable. They stay for reference: <strong style="color:#e8e0f0">a skeleton waiting for the meat</strong>.</p>
  <p style="margin:0;color:#a098b0;font-size:.92rem;max-width:90ch">The meat is <strong style="color:#e8e0f0">your own roster</strong> and <strong style="color:#e8e0f0">how often these makeups actually show up</strong>. Right now that's tracked from <strong style="color:#e8e0f0">Arena</strong> lineups (the <span class="dls-use u2" style="margin:0">⚔ %</span> next to each hero: the share of captured top players running them). Battle makeups come next, all based on frequency of use.</p>
  <p style="margin:0;color:#a098b0;font-size:.92rem;max-width:90ch">Nobody is telling you to boil your pasta with a teaspoon of oil. Take everything with a grain of salt: <strong style="color:#e8e0f0">there is no be-all and end-all pairing or hero.</strong></p>
</div>"""
# [BUILD CHANGE 20] Corrections to the doomsday-quest compare export (Sid, 2026-12-02). The export files enemy debuffs
# (negative values: "cuts the target's ATK by X%") as the hero's own boosts, and zombie-only damage as general Extra DMG.
# Fixed here so every page (Compare, 5 Marches, Best by Role, PvE Rally) reads it right; the export itself is untouched.
DEBUFF_KIND = {'ATK': 'Enemy ATK cut', 'DEF': 'Enemy DEF cut', 'ATK+DEF': 'Enemy ATK+DEF cut', 'HP': 'Enemy HP cut',
               'DMG bonus': 'Enemy DMG cut', 'Counter DMG': 'Enemy ATK cut', 'Speed': 'Slow'}
def _compare_data():
    data = json.load(open(srcf('data/compare-data.json'), encoding='utf-8'))
    fixed = 0
    for h in data['heroes']:
        for sk in h['skills'].values():
            e = (sk.get('effect') or '')
            for c in sk.get('components') or []:
                k, neg, lab = c.get('kind'), any(v < 0 for v in c.get('values', [])), (c.get('label') or '').lower()
                if k == 'Speed' and re.search(r'gathering speed', e, re.I) and not re.search(r'travel speed', e, re.I): c['kind'] = 'Gathering speed'; fixed += 1   # Xia, Maxine: gathering, not travel speed
                elif k == 'ATK' and not c.get('pct') and neg and 'stamina' in e.lower(): c['kind'] = 'Other'; fixed += 1              # Peggy: "X less Stamina"
                elif not c.get('pct') and k in ('Speed', 'ATK', 'DEF', 'HP', 'DMG bonus') and not neg: c['kind'] = 'Damage factor'; fixed += 1   # flat 16500 etc. = a damage factor (Maxwell "if faster", Xia, Nova)
                elif k == 'Damage factor' and c.get('pct') and neg: c['kind'] = 'Slow' if re.search(r'travel speed', e, re.I) else 'Enemy DMG cut'; fixed += 1   # Maxwell: −30% travel speed
                elif neg and 'received' in lab: c['kind'] = 'Counter DMG taken cut'; fixed += 1                                       # Norah: counter DMG received -X%
                elif neg and k in DEBUFF_KIND:
                    kind = DEBUFF_KIND[k]
                    m = re.search(r'(cuts?|reduces?|reducing|lowers?|strips?)\b(.*)', e, re.I | re.S)   # which stat the debuff clause names
                    if m and kind.startswith('Enemy') and kind != 'Enemy ATK+DEF cut':
                        named = [x for x in ('ATK', 'DEF', 'HP') if re.search(r'\b' + x + r'\b', m.group(2))]
                        stat = kind.split()[1]
                        if stat in ('ATK', 'DEF', 'HP') and named and stat not in named and len(named) == 1: kind = 'Enemy ' + named[0] + ' cut'   # Jaden: "cuts the attacked Squad's DEF"
                    c['kind'] = kind; fixed += 1
                elif k == 'DMG bonus' and not neg and re.search(r'zombie', e, re.I) and ('zombie' in lab or not re.search(r'(?<!to )\bDMG (dealt )?by X', re.sub(r'(dealt )?to Zombies', '', e, flags=re.I))):
                    c['kind'] = 'Zombie DMG'; fixed += 1
    data['corrections'] = {'count': fixed, 'note': 'Enemy debuffs and zombie-only damage re-typed by the hero guide build (BUILD CHANGE 20).'}
    return data
def page_src(fn):
    if fn == 'roster.html':  # [BUILD CHANGE 53] the Roster gets the Scorecard markers too (Focus view)
        src = roster_src()
        return src.replace('/*__SCOREF__*/', _scoref_js()) if '/*__SCOREF__*/' in src else src
    src = open(srcf(fn), encoding='utf-8').read()
    if '/*META_DATA*/' in src: src = src.replace('/*META_DATA*/', META_JS)  # meta.html + rankings.html (RANK CHANGE 4)
    if '/*OBTAIN_DATA*/' in src: src = src.replace('/*OBTAIN_DATA*/', 'const OBTAIN = ' + json.dumps({'names': _obt.get('names', {}), 'heroes': _obt.get('heroes', {})}, ensure_ascii=False) + ';')  # rankings.html (RANK CHANGE 8)
    if '/*__ROLES__*/' in src:  # [BUILD CHANGE 16] talent trees + Doomsday Weapons for Best by Role
        tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']
        wep = json.load(open(srcf('data/weapons.json'), encoding='utf-8'))
        src = src.replace('/*__ROLES__*/', 'const TREES = ' + json.dumps(tal, ensure_ascii=False, separators=(',', ':')) + ';\nconst WEAPONS = ' + json.dumps(wep, ensure_ascii=False, separators=(',', ':')) + ';')
    if '/*__FARMMARCH__*/' in src:  # [BUILD CHANGE 32]
        src = src.replace('/*__FARMMARCH__*/', 'const FARM = ' + json.dumps(_farm_marches(), ensure_ascii=False, separators=(',', ':')) + ';')
    if '/*__FIELDTAL__*/' in src:  # [BUILD CHANGE 39] Open Field: each main's game talent plan + the trees it uses, for the tree preview
        tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))['heroTrees']; byname = {t['name']: int(k) for k, t in _strat['talent_trees'].items()}
        POOLS = {'red': ['Infantry Squad', 'Rider Squad', 'Ranged Squad', 'Leader', 'Overall'], 'yellow': ['Zombie Hunter', 'Gather', 'Garrison', 'Siege', 'General', 'Cooperation'], 'blue': ['Attack', 'Defense', 'Field Battle', 'Skills', 'Support']}
        pool = lambda n: next((c for c, l in POOLS.items() if n in l), 'blue'); ids = _ids(); FT = {}
        for h in _heroes():
            if h['id'] not in (1099, 1112, 1113, 1105): continue
            pl = (h.get('strategy') or {}).get('talent_plans') or []; plan = _strat['talent_plans'].get(str(pl[0])) if pl else None
            names = (tal.get(ids.get(str(h['id']), '')) or {}).get('trees') or []
            trees = [dict(_strat['talent_trees'][str(byname[n])], tag=byname[n], pool=pool(n)) for n in names if n in byname]
            FT[h['id']] = {'plan': plan, 'trees': trees}
        src = src.replace('/*__FIELDTAL__*/', 'const FIELD_TAL = ' + json.dumps(FT, ensure_ascii=False, separators=(',', ':')) + ';')
    if '/*__SCOREF__*/' in src:  # [BUILD CHANGE 44] hero score markers, only on pages that use the score
        src = src.replace('/*__SCOREF__*/', _scoref_js())
    if '/*__HEROQ__*/' in src:  # [BUILD CHANGE 62] Cut-off: every playable hero -> [name, rarity 1-4, troop tag], plus the game's level table
        HQ = {g['slug']: [g['name'], g['q'], (g['tags'][0][0] if g.get('tags') else '')] for g in GAME}
        src = src.replace('/*__HEROQ__*/', 'const HEROQ = ' + json.dumps(HQ, ensure_ascii=False, separators=(',', ':')) + ';')
        # [BUILD CHANGE 63] Cut-off: per-hero DMG/DEF/HP for levels 1-60 (Craft Anything extract), keyed by site slug
        _bs = json.load(open(srcf('data/hero-base-stats.json'), encoding='utf-8'))['heroes']; HS = {}
        for g in GAME:
            for i in [g['id']] + [f['id'] for f in g.get('forms', [])]:
                if str(i) in _bs: b = _bs[str(i)]; HS[g['slug']] = [b['dmg'], b['def'], b['hp'], b.get('sq', '')]; break
        src = src.replace('const HEROQ = ', 'const HEROSTATS = ' + json.dumps(HS, separators=(',', ':')) + ';\n  const HEROQ = ', 1)
    if '/*__FIELDARENA__*/' in src:  # [BUILD CHANGE 38] Open Field: Arena counts per pair from every captured day (small, not the whole history)
        days = _meta_days(); cnt = {}
        for m in days.values():
            hit = set()
            for pl in m.get('players', []):
                for sq in pl.get('squads') or []:
                    if len(sq) == 2:
                        k = f"{min(sq)}-{max(sq)}"; c = cnt.setdefault(k, [0, 0, 0]); c[0] += 1
                        if (pl.get('rank') or 99) <= 10: c[1] += 1
                        hit.add(k)
            for k in hit: cnt[k][2] += 1
        src = src.replace('/*__FIELDARENA__*/', 'const ARENA_PAIRS = ' + json.dumps(cnt, separators=(',', ':')) + ';\nconst ARENA_DAYS = ' + str(len(days)) + ';')
    if '/*__BEASTMETA__*/' in src:  # [BUILD CHANGE 37] Meta Beasts: meta/beasts_meta.json + beast names/heads
        bm = json.load(open('meta/beasts_meta.json', encoding='utf-8')) if os.path.exists('meta/beasts_meta.json') else None
        bj = json.load(open('beasts.json', encoding='utf-8')) if os.path.exists('beasts.json') else {'beasts': []}
        bi = {b['id']: {'name': b['name'], 'grade': b.get('grade'), 'element': b.get('element'), 'head': b.get('head')} for b in bj['beasts']}
        src = src.replace('/*__BEASTMETA__*/', 'const BMETA = ' + json.dumps(bm, ensure_ascii=False, separators=(',', ':')) + ';\nconst BINFO = ' + json.dumps(bi, ensure_ascii=False, separators=(',', ':')) + ';')
    if '/*__MTTREES__*/' in src:  # [BUILD CHANGE 36] Zombie Hunter + Support trees (game node graph) for Memory Trip's mini diagrams
        src = src.replace('/*__MTTREES__*/', 'const MT_TT = ' + json.dumps({k: v for k, v in _strat['talent_trees'].items() if v.get('name') in ('Zombie Hunter', 'Support')}, ensure_ascii=False, separators=(',', ':')) + ';')
    if '/*__TROOPS__*/' in src:  # [BUILD CHANGE 29] per-unit troop costs (doomsday-2 troops_export.py)
        src = src.replace('/*__TROOPS__*/', 'const TROOPS = ' + open(srcf('data/troops.json'), encoding='utf-8').read() + ';')
    if '/*__PVE__*/' in src:  # [BUILD CHANGE 17] PvE Rally: talent trees, hero trees, the game's talent plans
        tal = json.load(open(srcf('data/talents.json'), encoding='utf-8'))
        st = _strat  # includes the guide's Rally Lead · PvE plans
        src = src.replace('/*__PVE__*/', 'const TREES = ' + json.dumps(tal['heroTrees'], ensure_ascii=False, separators=(',', ':')) + ';\nconst TAL = ' + json.dumps(tal['trees'], ensure_ascii=False, separators=(',', ':'))
                          + ';\nconst PLANS = ' + json.dumps({'plans': {k: v for k, v in st['talent_plans'].items() if not v.get('guide') or k.startswith({'pverally.html': 'pve-', 'waterwar.html': 'water-', 'bounty.html': 'bounty-', 'leaders.html': ('garrison-', 'rally-', 'team-')}.get(fn, '-'))}, 'trees': st['talent_trees']}, ensure_ascii=False, separators=(',', ':')) + ';')  # only this page's guide plans
    if fn in DISCLAIMER_PAGES:
        if '<!--DISCLAIMER-->' in src: src = src.replace('<!--DISCLAIMER-->', DISCLAIMER, 1)
        elif '</header>' in src: src = src.replace('</header>', '</header>\n' + DISCLAIMER, 1)
    if '/*__COMPARE__*/' in src:  # [BUILD CHANGE 12/13] compare-data.json + compare.js (exports stripped) embedded (Compare, 5 Marches)
        data = _compare_data()
        js = open(srcf('data/compare.js'), encoding='utf-8').read().replace('export function', 'function').replace('export const', 'const')
        src = src.replace('/*__COMPARE__*/', 'const DATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n' + js)
    return src

PROFILE_HTML = '\n<!-- [COMBINED CHANGE 13] Profiles: several accounts in one browser. The active profile\'s data sits in the normal dls-* keys,\n     the others are parked in dls-prof:<id>. Switching = park current, load target, reload every tab. -->\n<style>\n  .bar .prof { flex: 0 0 auto; display: flex; align-items: center; gap: 6px; padding: 0 12px; border: 0; border-left: 1px solid #302840; background: #17172a; color: #ffd23f; cursor: pointer; font: 800 .72rem/1 ui-monospace, Consolas, monospace; letter-spacing: .04em; text-transform: none; max-width: 180px; }\n  .bar .prof span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }\n  #profmenu { position: fixed; top: 50px; right: 52px; z-index: 60; width: 280px; background: #111118; border: 1px solid #5a5068; border-radius: 8px; box-shadow: 0 12px 40px #000c; padding: 8px; display: none; font: 14px/1.4 system-ui, sans-serif; color: #e8e0f0; }\n  #profmenu.open { display: grid; gap: 4px; }\n  #profmenu .t { font: 700 .66rem/1 ui-monospace, monospace; letter-spacing: .1em; text-transform: uppercase; color: #a098b0; padding: 6px 8px; }\n  #profmenu .row { display: flex; align-items: center; gap: 4px; border-radius: 5px; }\n  #profmenu .row:hover { background: #1e1e30; }\n  #profmenu .row .go { flex: 1; text-align: left; background: transparent; border: 0; color: #e8e0f0; padding: 9px 8px; cursor: pointer; font: 600 .9rem/1.2 system-ui, sans-serif; }\n  #profmenu .row.on .go { color: #ffd23f; } #profmenu .row.on .go::before { content: \'● \'; }\n  #profmenu .row .ic { background: transparent; border: 0; color: #a098b0; cursor: pointer; padding: 6px; font-size: .85rem; } #profmenu .row .ic:hover { color: #fff; }\n  #profmenu .add { margin-top: 4px; background: #ffd23f; color: #0a0a12; border: 0; border-radius: 5px; padding: 10px; font: 800 .78rem/1 ui-monospace, monospace; letter-spacing: .04em; cursor: pointer; }\n  #profmenu .hint { font-size: .75rem; color: #a098b0; padding: 4px 8px 2px; }\n</style>\n<div id="profmenu" role="menu" aria-label="Profiles"></div>\n<script>\n  const PKEYS = [\'dls-owned\', \'dls-focus\', \'dls-mylineup\', \'dls-talents\', \'dls-mytree\', \'dls-skins\', \'dls-gear-focus\', \'dls-unlocks\', \'dls-march\', \'dls-farm-checks\', \'dls-farm-boosts\', \'dls-zombie-lvl\', \'dls-hero-levels\', \'dls-marches\', \'dls-focus-hide\', \'dls-pairs\', \'dls-lb-pins\', \'dls-fieldgear\', \'dls-cutoff\'];\n  function profGet() { let P = null; try { P = JSON.parse(localStorage.getItem(\'dls-profiles\') || \'null\'); } catch (e) {}\n    if (!P || !Array.isArray(P.list) || !P.list.length) P = { active: \'p1\', list: [{ id: \'p1\', name: \'Main account\' }] };\n    if (!P.list.some(x => x.id === P.active)) P.active = P.list[0].id; return P; }\n  function profSave(P) { try { localStorage.setItem(\'dls-profiles\', JSON.stringify(P)); } catch (e) {} }\n  function profPark(id) { const snap = {}; PKEYS.forEach(k => { const v = localStorage.getItem(k); if (v != null) snap[k] = v; }); localStorage.setItem(\'dls-prof:\' + id, JSON.stringify(snap)); }\n  function profLoad(id) { let nx = {}; try { nx = JSON.parse(localStorage.getItem(\'dls-prof:\' + id) || \'{}\'); } catch (e) {}\n    PKEYS.forEach(k => localStorage.removeItem(k)); Object.entries(nx).forEach(([k, v]) => localStorage.setItem(k, v)); localStorage.removeItem(\'dls-prof:\' + id); }\n  function profSwitch(id) { const P = profGet(); if (id === P.active) { profMenu(false); return; } profPark(P.active); profLoad(id); P.active = id; profSave(P); location.reload(); }\n  function profNew() { const n = (prompt(\'Name for the new profile (e.g. the account or player name):\', \'\') || \'\').trim(); if (!n) return;\n    const P = profGet(), id = \'p\' + Date.now().toString(36); P.list.push({ id, name: n.slice(0, 40) }); profSave(P);\n    if (confirm(\'Profile "\' + n + \'" created, starting empty. Switch to it now?\')) profSwitch(id); else profRender(); }\n  function profRename(id) { const P = profGet(), p = P.list.find(x => x.id === id); const n = (prompt(\'Rename profile:\', p.name) || \'\').trim(); if (!n) return; p.name = n.slice(0, 40); profSave(P); profRender(); profBtn(); }\n  function profDelete(id) { const P = profGet(), p = P.list.find(x => x.id === id); if (id === P.active) { alert(\'Switch to another profile before deleting this one.\'); return; }\n    if (!confirm(\'Delete profile "\' + p.name + \'" and everything saved in it (owned heroes, lineup, focus…)? Export it first from ⚙ if you want a backup.\')) return;\n    P.list = P.list.filter(x => x.id !== id); localStorage.removeItem(\'dls-prof:\' + id); profSave(P); profRender(); }\n  const esc = t => String(t).replace(/[&<>"]/g, c => ({ \'&\': \'&amp;\', \'<\': \'&lt;\', \'>\': \'&gt;\', \'"\': \'&quot;\' }[c]));\n  function profRender() { const P = profGet(), m = document.getElementById(\'profmenu\');\n    m.innerHTML = \'<div class="t">Profiles · accounts</div>\' + P.list.map(p => \'<div class="row\' + (p.id === P.active ? \' on\' : \'\') + \'"><button type="button" class="go" onclick="profSwitch(\\\'\' + p.id + \'\\\')">\' + esc(p.name) + \'</button>\' +\n      \'<button type="button" class="ic" title="Rename" onclick="profRename(\\\'\' + p.id + \'\\\')">✎</button>\' + (p.id === P.active ? \'\' : \'<button type="button" class="ic" title="Delete" onclick="profDelete(\\\'\' + p.id + \'\\\')">🗑</button>\') + \'</div>\').join(\'\') +\n      \'<button type="button" class="add" onclick="profNew()">+ New profile</button><div class="hint">Each profile keeps its own owned heroes, lineup, Arena focus, talents, main troop and checklists. Every tab recalculates for the active one.</div>\'; }\n  function profBtn() { const P = profGet(), p = P.list.find(x => x.id === P.active); const b = document.getElementById(\'profbtn\'); if (b) b.innerHTML = \'👤 <span>\' + esc(p.name) + \'</span> ▾\'; b.title = \'Profile: \' + p.name + \' · click to switch or add\'; }\n  function profMenu(on) { const m = document.getElementById(\'profmenu\'); if (on === undefined) on = !m.classList.contains(\'open\'); if (on) profRender(); m.classList.toggle(\'open\', on); }\n  document.addEventListener(\'click\', e => { if (!e.target.closest(\'#profmenu\') && !e.target.closest(\'#profbtn\')) profMenu(false); });\n  document.addEventListener(\'keydown\', e => { if (e.key === \'Escape\') profMenu(false); });\n  profSave(profGet()); profBtn();\n</script>\n'
SETTINGS_HTML = '\n<!-- [COMBINED CHANGE 11] Settings: export / import / reset everything the guide saves in this browser (localStorage dls-*) -->\n<style>\n  .bar .gear { flex: 0 0 auto; width: 48px; font-size: 1.15rem; text-transform: none; }\n  #settings { position: fixed; inset: 0; background: #000a; display: none; place-items: center; z-index: 50; }\n  #settings.open { display: grid; }\n  #settings .box { width: min(640px, 94vw); max-height: 88vh; overflow: auto; background: #111118; color: #e8e0f0; border: 1px solid #5a5068; border-radius: 10px; padding: 20px 22px; display: grid; gap: 14px; font: 14px/1.5 system-ui, sans-serif; }\n  #settings h2 { margin: 0; font-size: 1.2rem; display: flex; align-items: center; } #settings h2 button { margin-left: auto; }\n  #settings .row { display: flex; flex-wrap: wrap; gap: 8px; }\n  #settings button { font: 700 .75rem/1 ui-monospace, Consolas, monospace; letter-spacing: .04em; text-transform: uppercase; padding: 10px 12px; border-radius: 5px; border: 1px solid #5a5068; background: #1e1e30; color: #e8e0f0; cursor: pointer; }\n  #settings button.pri { background: #00ffcc; color: #0a0a12; border-color: transparent; } #settings button.bad { border-color: #ff6b4a; color: #ff6b4a; }\n  #settings table { width: 100%; border-collapse: collapse; font-size: .82rem; } #settings td { padding: 5px 4px; border-bottom: 1px solid #302840; } #settings td:last-child { text-align: right; color: #a098b0; font-family: ui-monospace, monospace; }\n  #settings .msg { min-height: 1.2em; font-weight: 700; color: #3ddc84; } #settings .msg.err { color: #ff6b4a; }\n  #settings .muted { color: #a098b0; font-size: .85rem; margin: 0; } #settings label.m { display: flex; gap: 8px; align-items: center; font-size: .85rem; color: #a098b0; }\n</style>\n<div id="settings" role="dialog" aria-modal="true" aria-labelledby="set-h">\n  <div class="box">\n    <h2 id="set-h">Settings · your saved data<button type="button" onclick="setOpen(false)" aria-label="Close">✕</button></h2>\n    <p class="muted">Everything you set in the guide (owned heroes, sheet edits, talent builds, main class, checklists…) lives in this browser, per address. Export it to move it between <b>localhost</b> and the file opened from disk, another browser or another PC, or to keep a backup.</p>\n    <div class="row">\n      <button type="button" class="pri" onclick="setExport(\'csv\')">⬇ Export CSV</button>\n      <button type="button" class="pri" onclick="setExport(\'json\')">⬇ Export JSON</button>\n      <button type="button" onclick="setCopy()">Copy to clipboard</button>\n      <button type="button" onclick="document.getElementById(\'set-file\').click()">⬆ Import file (CSV or JSON)</button>\n      <button type="button" onclick="setPaste()">Paste from clipboard</button>\n      <input type="file" id="set-file" accept=".json,.csv,application/json,text/csv" hidden onchange="setImportFile(this)">\n    </div>\n    <div class="row" style="align-items:center;border:1px solid #302840;border-radius:8px;padding:10px 12px"><span style="flex:1"><b>🎯 Scorecard</b><br><span class="muted">How heroes are scored for PvE and PvP. Change the values, export or import them.</span></span><button type="button" class="pri" onclick="setOpen(false); show(\'scorecard\')">Open Scorecard</button></div>  <!-- [COMBINED CHANGE 14] -->\n    <label class="m"><input type="checkbox" id="set-merge" checked> Merge on import (keep data the file doesn\'t contain). Untick to replace everything.</label>\n    <div class="msg" id="set-msg" role="status"></div>\n    <table id="set-list"></table>\n    <div class="row"><button type="button" class="bad" onclick="setReset()">Reset all saved data</button></div>\n  </div>\n</div>\n<script>\n  const SET_LABEL = { \'dls-owned\': \'Owned heroes\', \'dls-sheet-edits\': \'Character sheet edits (skills, order, pools, troop)\', \'dls-talents\': \'My talent builds\', \'dls-mytree\': \'Old screenshot-tree builds\',\n    \'dls-skins\': \'Chosen skins\', \'dls-anim\': \'Animation choices\', \'dls-anim-still\': \'Still image instead of animation\', \'dls-anim-fit\': \'Animation framing cache\', \'dls-gear-focus\': \'Main troop class\',\n    \'dls-unlocks\': \'Unlocked (Bard / Chasey / Calamity skins)\', \'dls-march\': \'P2W planner march\', \'dls-farm-checks\': \'Farming checklist\', \'dls-farm-boosts\': \'Farming boosts\',\n    \'dls-zombie-lvl\': \'Zombie calculator level\', \'dls-rank-mode\': \'Rankings mode\', \'dls-guide-tab\': \'Last open tab\', \'dls-mylineup\': \'My arena lineup (builder)\', \'dls-roster-view\': \'Roster view (roster / builder)\', \'dls-focus\': \'Focus tracking (Arena …)\', \'dls-profiles\': \'Profiles list\', \'dls-hero-levels\': \'Hero levels, stars, skills (Compare)\', \'dls-compare-pair\': \'Last compared pair\', \'dls-marches\': \'Five-march lineup\', \'dls-roles-view\': \'Best by Role view\', \'dls-scorecard\': \'Scorecard values (PvE / PvP)\', \'dls-focus-hide\': \'Unfocused heroes (Focus)\', \'dls-pairs\': \'Your pair list (Pairs)\', \'dls-lb-pins\': \'Pinned squads (Lineup builder)\', \'dls-fieldgear\': \'Field Gear progress\' };\n  const setKeys = () => { const k = []; for (let i = 0; i < localStorage.length; i++) { const x = localStorage.key(i); if (x && x.startsWith(\'dls-\')) k.push(x); } return k.sort(); };\n  const setMsg = (t, err) => { const m = document.getElementById(\'set-msg\'); m.textContent = t; m.className = \'msg\' + (err ? \' err\' : \'\'); };\n  function setList() { const k = setKeys(); document.getElementById(\'set-list\').innerHTML = k.length ? k.map(x => `<tr><td>${SET_LABEL[x] || (x.startsWith(\'dls-prof:\') ? \'Parked profile: \' + ((profGet().list.find(p => \'dls-prof:\' + p.id === x) || {}).name || x) : x)}</td><td>${(localStorage.getItem(x) || \'\').length.toLocaleString()} chars</td></tr>`).join(\'\') : \'<tr><td>Nothing saved yet.</td><td></td></tr>\'; }\n  function setOpen(on) { document.getElementById(\'settings\').classList.toggle(\'open\', on); if (on) { setList(); setMsg(\'\'); } }\n  function setDump() { const data = {}; setKeys().forEach(k => data[k] = localStorage.getItem(k)); return JSON.stringify({ app: \'doomsday-hero-guide\', version: 1, exported: new Date().toISOString(), from: location.href.split(\'#\')[0], data }, null, 1); }\n  const csvQ = v => /[",\\r\\n]/.test(v) ? \'"\' + String(v).replace(/"/g, \'""\') + \'"\' : String(v);\n  function setCsv() { return \'\\ufeff\' + [\'key,value\', \'#app,doomsday-hero-guide\', \'#exported,\' + new Date().toISOString()].concat(setKeys().map(k => csvQ(k) + \',\' + csvQ(localStorage.getItem(k) || \'\'))).join(\'\\r\\n\'); }\n  function csvParse(t) { const rows = []; let row = [], f = \'\', q = false; t = t.replace(/^\\ufeff/, \'\');\n    for (let i = 0; i < t.length; i++) { const c = t[i];\n      if (q) { if (c === \'"\') { if (t[i + 1] === \'"\') { f += \'"\'; i++; } else q = false; } else f += c; }\n      else if (c === \'"\') q = true; else if (c === \',\') { row.push(f); f = \'\'; } else if (c === \'\\n\' || c === \'\\r\') { if (c === \'\\r\' && t[i + 1] === \'\\n\') i++; row.push(f); rows.push(row); row = []; f = \'\'; } else f += c; }\n    if (f || row.length) { row.push(f); rows.push(row); } return rows; }\n  function setExport(fmt) { const csv = fmt === \'csv\'; const b = new Blob([csv ? setCsv() : setDump()], { type: csv ? \'text/csv\' : \'application/json\' }), a = document.createElement(\'a\'); a.href = URL.createObjectURL(b); a.download = \'doomsday-guide-settings-\' + new Date().toISOString().slice(0, 10) + (csv ? \'.csv\' : \'.json\'); document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 1000); setMsg(\'Exported \' + setKeys().length + \' items.\'); }\n  function setCopy() { navigator.clipboard.writeText(setDump()).then(() => setMsg(\'Copied to clipboard.\'), () => setMsg(\'Clipboard blocked here: use Export to file.\', true)); }\n  function setApply(text) {\n    let j; try { j = JSON.parse(text); } catch (e) {\n      const rows = csvParse(text); if (rows.length && rows[0][0] === \'key\' && rows.some(r => r[0] === \'#app\' && r[1] === \'doomsday-hero-guide\')) {\n        j = { app: \'doomsday-hero-guide\', exported: (rows.find(r => r[0] === \'#exported\') || [])[1], data: {} }; rows.forEach(r => { if (r[0] && r[0].startsWith(\'dls-\')) j.data[r[0]] = r[1] || \'\'; });\n      } else { setMsg(\'That is not a settings export from this guide (CSV or JSON).\', true); return; } }\n    if (!j || j.app !== \'doomsday-hero-guide\' || typeof j.data !== \'object\') { setMsg(\'That JSON is not an export from this guide.\', true); return; }\n    const keys = Object.keys(j.data).filter(k => k.startsWith(\'dls-\'));\n    if (!confirm((document.getElementById(\'set-merge\').checked ? \'Merge \' : \'Replace everything with \') + keys.length + \' saved items from \' + (j.exported || \'the file\').slice(0, 10) + \'? The page reloads after.\')) return;\n    if (!document.getElementById(\'set-merge\').checked) setKeys().forEach(k => localStorage.removeItem(k));\n    keys.forEach(k => localStorage.setItem(k, j.data[k]));\n    setMsg(\'Imported \' + keys.length + \' items. Reloading…\'); setTimeout(() => location.reload(), 600);\n  }\n  function setImportFile(inp) { const f = inp.files && inp.files[0]; if (!f) return; f.text().then(setApply); inp.value = \'\'; }\n  function setPaste() { navigator.clipboard.readText().then(setApply, () => setMsg(\'Clipboard blocked here: use Import file.\', true)); }\n  function setReset() { if (!confirm(\'Delete ALL saved guide data in this browser for this address? Export first if you want a backup.\')) return; setKeys().forEach(k => localStorage.removeItem(k)); setMsg(\'All saved data removed. Reloading…\'); setTimeout(() => location.reload(), 600); }\n  document.addEventListener(\'keydown\', e => { if (e.key === \'Escape\') setOpen(false); });\n  document.getElementById(\'settings\').addEventListener(\'click\', e => { if (e.target.id === \'settings\') setOpen(false); });\n</script>\n'
buttons, frames, colors = [], [], []
# [COMBINED CHANGE 12] Deep Dive: Squad Rules, Combat, Zombies, Farming grouped under one tab with a sub-bar
# [BUILD CHANGE 51] Menu: five groups (what you came to do). Each group opens a row of its pages; Memory Trip has its own
# entry (the Skills page on its Memory Trip view). Every page sits in exactly one group; old #tab links keep working.
GROUPS = [('heroes', '🦸 Heroes', [('roster', ''), ('compare', ''), ('cutoff', ''), ('tiers', ''), ('scorecard', ''), ('skills', 'list'), ('roles', ''), ('rank', ''), ('legends', '')]),
          ('lineups', '⚔ Lineups', [('marches', ''), ('f2p', ''), ('p2plin', ''), ('p2w', ''), ('leaders', ''), ('field', ''), ('rules', '')]),
          ('arena', '🏆 Arena', [('meta', ''), ('mbeasts', ''), ('combat', '')]),
          ('modes', '🧟 Modes & Events', [('skills', 'mt'), ('zombies', ''), ('farming', ''), ('pverally', ''), ('waterwar', ''), ('bounty', ''), ('raids', '')]),
          ('gear', '🔧 Gear & Costs', [('gear', ''), ('fgear', ''), ('chips', ''), ('costs', '')])]
_TL = {k: label for k, fn, label, title, col in TABS}
assert {k for _, _, it in GROUPS for k, _ in it} == set(_TL), 'every page must sit in a menu group'
SUBLABEL = {('skills', 'list'): 'Skills', ('skills', 'mt'): 'Memory Trip'}
BTN_GRP = {}; subbars = []
for g, glabel, items in GROUPS:
    bs = []
    for k, sub in items:
        bid = 'tab-' + k + ('-mt' if sub == 'mt' else ''); BTN_GRP[bid] = g
        bs.append(f'<button type="button" role="tab" id="{bid}" aria-selected="false" aria-controls="frame-{k}" onclick="go(\'{k}\', \'{sub}\')">{SUBLABEL.get((k, sub), _TL[k])}</button>')
    buttons.append(f'<button type="button" class="grp" data-g="{g}" aria-haspopup="true" onclick="openGroup(\'{g}\')">{html.escape(glabel)} ▾</button>')
    subbars.append(f'<div class="subbar" data-g="{g}" role="tablist" aria-label="{html.escape(glabel)}" hidden>' + ''.join(bs) + '</div>')
for i,(k,fn,label,title,col) in enumerate(TABS):
    first = i == 0
    doc = html.escape(with_linker(page_src(fn)), quote=True)
    frames.append(f'<iframe id="frame-{k}" title="{title}" srcdoc="{doc}"{"" if first else " hidden"}></iframe>')
    colors.append(f'  .subbar button#tab-{k}[aria-selected="true"]{", .subbar button#tab-skills-mt[aria-selected=true]" if k == "skills" else ""} {{ border-bottom-color: {col}; }}')
keys = [t[0] for t in TABS]
page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Doomsday: Last Survivors — Hero Guides</title>
<!-- [COMBINED] Wrapper: tab bar + isolated pages. Portraits load from icons/<slug>.png next to THIS file. -->
<style>
  html, body {{ margin: 0; height: 100%; background: #0a0a12; font-family: system-ui, sans-serif; }}
  .bar {{ display: flex; height: 48px; border-bottom: 1px solid #302840; background: #111118; }}
  .bar button {{
    flex: 1; border: 0; background: transparent; color: #a098b0; cursor: pointer;
    font: 600 0.74rem/1.15 system-ui, sans-serif; letter-spacing: 0.02em; padding: 0 3px; text-transform: uppercase;
    border-bottom: 3px solid transparent;
  }}
  .bar button:hover {{ color: #e8e0f0; }}
  .bar button[aria-selected="true"] {{ color: #fff; background: #1e1e30; }}
{chr(10).join(colors)}
  .bar button:focus-visible {{ outline: 2px solid #00ffcc; outline-offset: -2px; }}
  .bar .mainpill {{ flex: 0 0 auto; display: grid; place-items: center; padding: 0 14px; font: 800 0.72rem/1.15 ui-monospace, Consolas, monospace;
    letter-spacing: 0.06em; text-transform: uppercase; color: #0a0a12; background: #5a5068; text-align: center; border: 0; cursor: pointer; }}
  .bar .mainpill .mic img {{ width: 14px; height: 14px; object-fit: contain; vertical-align: -2px; }}
  .bar .mainpill[data-m="infantry"] {{ background: #00ffcc; }} .bar .mainpill[data-m="rider"] {{ background: #ff2d78; }} .bar .mainpill[data-m="ranged"] {{ background: #b388ff; }}
  iframe {{ display: block; width: 100%; height: calc(100vh - 49px); border: 0; }}
  body.deep iframe {{ height: calc(100vh - 49px - 37px); }}
  .subbar {{ display: flex; flex-wrap: wrap; min-height: 36px; border-bottom: 1px solid #302840; background: #0d0d16; padding-left: 4px; gap: 0; align-items: stretch; }}  /* [BUILD CHANGE 25] tighter Deep Dive bar, no label, wraps if still too narrow */
  .subbar[hidden] {{ display: none; }}
  .subbar button {{ flex: 0 0 auto; padding: 0 10px; min-height: 36px; border: 0; background: transparent; color: #a098b0; cursor: pointer; font: 600 .72rem/1 system-ui, sans-serif; text-transform: uppercase; letter-spacing: .03em; border-bottom: 3px solid transparent; }}
  .subbar button:hover {{ color: #e8e0f0; }} .subbar button[aria-selected="true"] {{ color: #fff; background: #1e1e30; }}
  .bar button.grp[aria-selected="true"] {{ border-bottom-color: #3ddc84; }}
  iframe[hidden] {{ display: none; }}
  .bar .sharebtn {{ flex: 0 0 auto; padding: 0 12px; font-size: 1rem; }}
  #dlsToast {{ position: fixed; left: 50%; bottom: 24px; transform: translateX(-50%); background: #1e1e30; color: #e8e0f0; border: 1px solid #00ffcc; border-radius: 8px; padding: 10px 14px; font: 600 .85rem/1.3 system-ui, sans-serif; z-index: 99; max-width: 92vw; word-break: break-all; opacity: 0; pointer-events: none; transition: opacity .2s; }}
  #dlsToast.on {{ opacity: 1; }}
</style>
</head>
<body>
  <div class="bar" role="tablist" aria-label="Guide">
    <button type="button" class="mainpill" id="mainpill" title="Your main troop type: set it in Roster or Gear Focus" onclick="show('roster')">Main<br>not set</button>
    {chr(10).join("    "+b for b in buttons).strip()}
    <button type="button" class="sharebtn" id="sharebtn" title="Copy a link to this page" aria-label="Copy a link to this page" onclick="shareLink()">🔗</button>
    <button type="button" class="prof" id="profbtn" onclick="profMenu()" aria-haspopup="menu">👤 Profile</button>
    <button type="button" class="gear" id="gearbtn" title="Settings: export / import your saved data" aria-label="Settings" onclick="setOpen(true)">⚙</button>
  </div>
  {chr(10).join("  "+s for s in subbars).strip()}{SETTINGS_HTML}{PROFILE_HTML}
  {chr(10).join("  "+f for f in frames).strip()}
<script>
  const TABS = {keys!r};
  let CUR = null, SUB = '';   // [BUILD CHANGE 26] current tab + sub-route, mirrored in the address (#tab/sub)
  function setHash(push) {{ const h = '#' + CUR + (SUB ? '/' + SUB : ''); if (location.hash === h) return; try {{ history[push ? 'pushState' : 'replaceState'](null, '', location.pathname + location.search + h); }} catch (e) {{}} }}
  function show(which, opt) {{
    opt = opt || {{}};
    if (opt.sub !== undefined) SUB = opt.sub; else if (which !== CUR) SUB = ''; CUR = which;
    if (!opt.route) setHash(true);
    TABS.forEach(k => {{ document.getElementById('frame-' + k).hidden = k !== which; }});
    const bid = which === 'skills' && SUB === 'mt' ? 'tab-skills-mt' : 'tab-' + which, g = BTN_GRP[bid];
    document.querySelectorAll('.subbar button[role=tab]').forEach(b => b.setAttribute('aria-selected', b.id === bid ? 'true' : 'false'));
    document.querySelectorAll('.bar .grp').forEach(b => b.setAttribute('aria-selected', b.dataset.g === g ? 'true' : 'false'));
    document.querySelectorAll('.subbar').forEach(s => s.hidden = s.dataset.g !== g); document.body.classList.toggle('deep', !!g);
    if (g) try {{ localStorage.setItem('dls-grp-' + g, bid); }} catch (e) {{}}
    try {{ localStorage.setItem('dls-guide-tab', which); }} catch (e) {{}}
  }}
  const BTN_GRP = {json.dumps(BTN_GRP)};
  function go(k, sub) {{ show(k, {{ route: true, sub: sub || '' }}); setHash(true); if (sub) sendRoute(k, sub); }}
  function openGroup(g) {{ let id = ''; try {{ id = localStorage.getItem('dls-grp-' + g) || ''; }} catch (e) {{}}
    const b = (id && BTN_GRP[id] === g && document.getElementById(id)) || document.querySelector('.subbar[data-g="' + g + '"] button'); if (b) b.click(); }}
  // the Skills page reports its own view switches (Skills list / Memory Trip / Adventure) so the menu highlight follows
  window.addEventListener('message', e => {{ const v = e.data && e.data.dlsSubView; if (v && CUR === 'skills' && v !== SUB) {{ show('skills', {{ route: true, sub: v }}); setHash(false); }} }});
  CUR = TABS[0]; show(TABS[0], {{ route: true }});
  try {{ const t = localStorage.getItem('dls-guide-tab'); if (TABS.includes(t)) show(t, {{ route: true }}); }} catch (e) {{}}
  if (/^#sheet=/.test(location.hash)) show('roster', {{ route: true }});  // [BUILD CHANGE 14] a sheet link (#sheet=<hero>) opens on the Roster tab
  // [BUILD CHANGE 26] #tab or #tab/sub opens that tab and hands the rest to the page (a section number or a sub-tab)
  function sendRoute(k, r) {{
    const f = document.getElementById('frame-' + k); if (!f) return;
    const post = () => f.contentWindow && f.contentWindow.postMessage({{ dlsRoute: r }}, '*');
    if (f.contentDocument && f.contentDocument.readyState === 'complete') post(); else f.addEventListener('load', post, {{ once: true }});
  }}
  function routeFromHash() {{
    const m = location.hash.match(/^#([a-z0-9-]+)(?:\\/(.+))?$/i); if (!m || !TABS.includes(m[1])) return false;
    const sub = m[2] ? decodeURIComponent(m[2]) : '';
    show(m[1], {{ route: true, sub }}); SUB = sub; sendRoute(m[1], sub); return true;
  }}
  routeFromHash() || (CUR && !/^#sheet=/.test(location.hash) ? setHash(false) : null);   // [BUILD CHANGE 52] keep #sheet=<hero> so the Roster can open that sheet
  window.addEventListener('popstate', routeFromHash); window.addEventListener('hashchange', routeFromHash);
  const frameKey = src => TABS.find(k => {{ const f = document.getElementById('frame-' + k); return f && f.contentWindow === src; }});
  function linkFor(k, sub) {{ return location.origin + location.pathname + '#' + k + (sub ? '/' + sub : ''); }}
  function toast(t) {{ let el = document.getElementById('dlsToast'); if (!el) {{ el = document.createElement('div'); el.id = 'dlsToast'; el.setAttribute('role', 'status'); document.body.appendChild(el); }} el.textContent = t; el.classList.add('on'); clearTimeout(el._t); el._t = setTimeout(() => el.classList.remove('on'), 2600); }}
  function copyLink(url) {{
    const done = () => toast('🔗 Link copied: ' + url);
    const fallback = () => {{ const ta = document.createElement('textarea'); ta.value = url; ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); let ok = false; try {{ ok = document.execCommand('copy'); }} catch (e) {{}} ta.remove(); ok ? done() : toast('Copy this link: ' + url); }};
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(url).then(done, fallback); else fallback();
  }}
  function shareLink() {{ copyLink(linkFor(CUR, SUB)); }}
  window.addEventListener('message', e => {{
    const d = e.data || {{}}, k = frameKey(e.source); if (!k) return;
    if ('dlsRouteSub' in d && k === CUR) {{ SUB = d.dlsRouteSub || ''; setHash(false); }}
    if (d.dlsShare) {{ if (k === CUR) {{ SUB = String(d.dlsShare); setHash(false); }} copyLink(linkFor(k, d.dlsShare)); }}
  }});
  // [BUILD CHANGE 41] a page asks to open another tab (e.g. Lineup Builder -> Memory Trip)
  window.addEventListener('message', e => {{ const g = e.data && e.data.dlsGoto; if (g && {json.dumps([t[0] for t in TABS])}.includes(g)) show(g); }});
  // Hero name clicked on any tab -> Roster tab, open that hero's sheet
  window.addEventListener('message', e => {{
    const f = e.data && e.data.dlsOpenSheet; if (!f) return;
    show('roster');
    const fr = document.getElementById('frame-roster');
    if (fr && fr.contentWindow) fr.contentWindow.postMessage({{ dlsOpenSheet: f, dlsPlan: e.data.dlsPlan }}, '*');  // [BUILD CHANGE 18] optional talent plan to show
  }});
  // Main troop type badge (shared with Gear Focus + Roster via localStorage)
  const ICON = {{ infantry: '🛡️', rider: '🐎', ranged: '🎯' }};
  const TAGP = {json.dumps({k: _tags().get(v, '') for k, v in {'infantry': 'Infantry Squad', 'rider': 'Rider Squad', 'ranged': 'Ranged Squad'}.items()})};
  function paintMain() {{
    let m = null; try {{ m = localStorage.getItem('dls-gear-focus'); }} catch (e) {{}}
    const el = document.getElementById('mainpill');
    el.dataset.m = m || '';
    const k = m || ''; if (el.dataset.k === k) return; el.dataset.k = k; // [BUILD CHANGE 4] game tag icon, emoji fallback
    el.innerHTML = m ? `<span><span class="mic">${{TAGP[m] ? `<img src="${{TAGP[m]}}" alt="" onerror="this.parentNode.textContent='${{ICON[m]}}'">` : ICON[m]}}</span> ${{m}}<br>main</span>` : 'Main<br>not set';
  }}
  paintMain();
  window.addEventListener('storage', e => {{ if (e.key === 'dls-gear-focus' || e.key === null) paintMain(); }});
  setInterval(paintMain, 1500);
</script>
</body>
</html>'''
open('index.html', 'w', encoding='utf-8').write(page)
print('built index.html', len(page) // 1024, 'KB')
