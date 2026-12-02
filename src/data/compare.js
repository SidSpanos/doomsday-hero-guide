/**
 * Hero Compare logic, framework-free ES module.
 * Works on compare-data.json (catalogue) + the player's hero states. No network calls.
 *
 *   import { createCompare, rosterFromBackup } from './compare.js';
 *   const cmp = createCompare(DATA);                       // DATA = parsed compare-data.json
 *   const roster = rosterFromBackup(backupJson);           // Map id -> { level, stars, skills }
 *   const r = cmp.compare('raigoro', 'bodala', roster);    // everything the page shows
 *
 * A "state" is { level, stars, skills: { skill1, skill2, skill3, skill4, awakened } }.
 */

export const SKILL_KEYS = ['skill1', 'skill2', 'skill3', 'skill4'];
export const SLOTS = ['1', '2', '3', '4', 'awakened'];

/** Display names so skill bonuses never read like hero stats. */
const SKILL_LABELS = {
  'Shield': 'Shield (skill)', 'Damage factor': 'Damage factor (skill)', 'Heal': 'Heal factor (skill)',
  'ATK %': 'ATK boost from skills', 'DEF %': 'DEF boost from skills', 'HP %': 'HP boost from skills',
  'Speed %': 'Speed boost from skills', 'Slow %': 'Slow from skills', 'Counter DMG %': 'Counter DMG from skills',
  'DMG bonus %': 'Extra DMG from skills', 'DMG reduction %': 'DMG-taken cut from skills', 'Rage': 'Rage drain (skill)',
  // [GUIDE] kinds added by the hero guide build's corrections (enemy debuffs, zombie-only damage)
  'Zombie DMG %': 'DMG to zombies from skills', 'Enemy ATK cut %': 'Enemy ATK cut (debuff)', 'Enemy DEF cut %': 'Enemy DEF cut (debuff)',
  'Enemy ATK+DEF cut %': 'Enemy ATK and DEF cut (debuff)', 'Enemy HP cut %': 'Enemy HP cut (debuff)', 'Enemy DMG cut %': 'Enemy DMG cut (debuff)',
  'Counter DMG taken cut %': 'Counter DMG taken cut from skills', 'Rage %': 'Rage gain from skills',
  'Gathering speed %': 'Gathering speed from skills',
};
export const skillLabel = (key) => SKILL_LABELS[key] ?? `${key} (skill)`;

/* ---------- star gates ---------- */

/** Skills open at a star count: 1★ → Skill 1, 2★ → +Skill 2, 3★ → +Skill 3, 4★+ → all four. */
export const openSkills = (stars) => Math.min(4, Math.max(1, stars));

/** Same clean-up the app applies: slots above the star count are 0, open slots default to 1. */
export function cleanSkills(stars, skills = {}) {
  const s = Number.isFinite(stars) ? Math.max(1, Math.min(6, Math.floor(stars))) : 1;
  const ok = (v, fb) => (Number.isInteger(v) && v >= 0 && v <= 5 ? v : fb);
  return {
    skill1: ok(skills.skill1, 1),
    skill2: s >= 2 ? ok(skills.skill2, 1) : 0,
    skill3: s >= 3 ? ok(skills.skill3, 1) : 0,
    skill4: s >= 4 ? ok(skills.skill4, 1) : 0,
    awakened: ok(skills.awakened, 0),
  };
}

export const skillLevels = (state) => SKILL_KEYS.map((k) => state.skills[k] ?? 0);

export function createCompare(DATA) {
  const BY_ID = new Map(DATA.heroes.map((h) => [h.id, h]));
  const R = DATA.rules;

  /* ---------- fragment costs ---------- */

  const costRarity = (hero) => ((hero.rarity ?? hero.rosterCategory) === 'Legendary' ? 'Legendary' : 'Epic');

  /** Fragments to raise skill `slot` (1–4) from `level` to level+1. */
  function stepCost(hero, slot, level) {
    if (level < 1 || level >= 5) return 0;
    const base = R.fragmentStepCosts[costRarity(hero)][slot - 1]?.[level - 1] ?? 0;
    return R.doubleCost.includes(hero.id) ? base * 2 : base;
  }
  function costBetween(hero, slot, from, to) {
    let sum = 0;
    for (let l = Math.max(1, from); l < to; l++) sum += stepCost(hero, slot, l);
    return sum;
  }

  /* ---------- effect types ---------- */

  /** One Lv1–5 series per effect type in a single skill slot; same type twice in one skill → take the larger. */
  function slotKinds(hero, slot) {
    const out = new Map();
    for (const c of hero.skills[String(slot)]?.components ?? []) {
      if (c.kind === 'Other') continue;
      for (const kind of c.kind === 'ATK+DEF' ? ['ATK', 'DEF'] : [c.kind]) {
        const key = `${kind}${c.pct ? ' %' : ''}`;
        const vals = c.values.map(Math.abs);
        const cur = out.get(key);
        out.set(key, { kind, pct: c.pct, values: cur ? cur.values.map((v, i) => Math.max(v, vals[i])) : vals });
      }
    }
    return out;
  }

  /** All of a hero's effect values grouped by type, across slots 1–4. */
  function kindGroups(hero) {
    const out = new Map();
    for (const slot of [1, 2, 3, 4]) {
      for (const c of hero.skills[String(slot)]?.components ?? []) {
        if (c.kind === 'Other') continue;
        for (const kind of c.kind === 'ATK+DEF' ? ['ATK', 'DEF'] : [c.kind]) {
          const key = `${kind}${c.pct ? ' %' : ''}`;
          const g = out.get(key) ?? { key, kind, pct: c.pct, contribs: [] };
          g.contribs.push({ slot, values: c.values.map(Math.abs), name: hero.skills[String(slot)].name });
          out.set(key, g);
        }
      }
    }
    return out;
  }

  /** Total of one effect type at the given skill levels. Locked/unlearned slots add 0; per slot take the larger. */
  function kindValue(g, levels, open) {
    const perSlot = new Map();
    for (const c of g.contribs) {
      const l = c.slot > open ? 0 : levels[c.slot - 1];
      const v = l > 0 ? c.values[Math.min(l, c.values.length) - 1] : 0;
      perSlot.set(c.slot, Math.max(perSlot.get(c.slot) ?? 0, v));
    }
    return [...perSlot.values()].reduce((a, b) => a + b, 0);
  }

  /** Every skill at the same level L (all four slots open): value per level 1–5. */
  const equalLevelSeries = (g) => [1, 2, 3, 4, 5].map((l) => kindValue(g, [l, l, l, l], 4));

  /** First level where the leader changes between two Lv1–5 series. */
  function levelFlip(a, b) {
    const sign = (i) => Math.sign(a[i] - b[i]);
    let first = -1;
    for (let i = 0; i < a.length; i++) {
      if (sign(i) === 0) continue;
      if (first === -1) { first = i; continue; }
      if (sign(i) !== sign(first)) return { level: i + 1, leader: sign(i) > 0 ? 'a' : 'b' };
    }
    return null;
  }

  /* ---------- verdict, switch point, per-slot passes ---------- */

  /**
   * For each effect type both heroes have:
   *  call 'stop'  = b ≥ a at every equal skill level (and > at least once)  → stop training a for it
   *  call 'keep'  = a ≥ b at every equal level                               → a still worth it
   *  call 'mixed' = they swap (flipLevel)
   *  matchLevel   = first skill level where b's value beats a's value today
   *  matchCost    = b's fragments to bring the carrying skills to matchLevel
   *  needsStars   = lowest locked slot b still needs to unlock (= stars needed)
   */
  function verdicts(A, B) {
    const ga = kindGroups(A.hero);
    const gb = kindGroups(B.hero);
    const list = [];
    for (const [key, x] of ga) {
      const y = gb.get(key);
      if (!y) continue;
      const sa = equalLevelSeries(x);
      const sb = equalLevelSeries(y);
      const bAhead = sb.every((v, i) => v >= sa[i]) && sb.some((v, i) => v > sa[i]);
      const aAhead = sa.every((v, i) => v >= sb[i]) && sa.some((v, i) => v > sb[i]);
      const flip = levelFlip(sa, sb);
      const aNow = kindValue(x, skillLevels(A.state), openSkills(A.state.stars));
      const bNow = kindValue(y, skillLevels(B.state), openSkills(B.state.stars));
      const i = sb.findIndex((v) => v > aNow);
      const slots = [...new Set(y.contribs.map((c) => c.slot))];
      const lv = skillLevels(B.state);
      const matchCost = i === -1 ? null : slots.reduce((sum, s) => sum + costBetween(B.hero, s, Math.max(lv[s - 1], 1), Math.max(i + 1, lv[s - 1], 1)), 0);
      const locked = slots.filter((s) => s > openSkills(B.state.stars));
      list.push({
        key, label: skillLabel(key), pct: x.pct, call: bAhead ? 'stop' : aAhead ? 'keep' : 'mixed',
        aNow, bNow, seriesA: sa, seriesB: sb,
        matchLevel: i === -1 ? null : i + 1, matchCost, flipLevel: flip?.level ?? null,
        needsStars: locked.length ? Math.min(...locked) : null, slots,
      });
    }
    return { list, onlyA: [...ga.keys()].filter((k) => !gb.has(k)), onlyB: [...gb.keys()].filter((k) => !ga.has(k)) };
  }

  /** What b needs (stars + skill levels) before it beats a as a is today on every 'stop' effect. */
  function switchPlan(A, B, list) {
    const stop = list.filter((v) => v.call === 'stop' && v.matchLevel !== null);
    if (!stop.length) return null;
    const need = new Map();
    for (const v of stop) for (const s of v.slots) need.set(s, Math.max(need.get(s) ?? 0, v.matchLevel));
    const lv = skillLevels(B.state);
    const open = openSkills(B.state.stars);
    const stars = Math.max(B.state.stars, ...need.keys());
    const targets = [...need.entries()].sort((x, y) => x[0] - y[0]).map(([slot, to]) => {
      const from = slot > open ? 0 : lv[slot - 1];
      const target = Math.max(to, from);
      return { slot, from, to: target, cost: costBetween(B.hero, slot, Math.max(from, 1), target) };
    });
    return {
      targets, stars, starUp: stars > B.state.stars,
      fragments: targets.reduce((s, t) => s + t.cost, 0),
      reached: stars <= B.state.stars && targets.every((t) => t.from >= t.to),
    };
  }

  /** Same slot, same effect type: who leads today, and the skill level where the trailing hero passes. */
  function slotPasses(A, B, slot) {
    const ka = slotKinds(A.hero, slot);
    const kb = slotKinds(B.hero, slot);
    const lvl = (u) => (slot > openSkills(u.state.stars) ? 0 : skillLevels(u.state)[slot - 1]);
    const la = lvl(A);
    const lb = lvl(B);
    const out = [];
    for (const [key, x] of ka) {
      const y = kb.get(key);
      if (!y) continue;
      const va = la > 0 ? x.values[la - 1] : 0;
      const vb = lb > 0 ? y.values[lb - 1] : 0;
      if (va === vb) continue;
      const leader = va > vb ? 'a' : 'b';
      const [behindU, lLv, bLv, lVal, bVal, bSeries] = leader === 'a' ? [B, la, lb, va, vb, y.values] : [A, lb, la, vb, va, x.values];
      const from = Math.max(bLv, 1);
      let passLevel = null;
      for (let L = from; L <= 5; L++) if (bSeries[L - 1] > lVal) { passLevel = L; break; }
      out.push({
        key, label: skillLabel(key), pct: x.pct, leader, leaderLevel: lLv, leaderValue: lVal, behindLevel: bLv, behindValue: bVal,
        passLevel, passValue: passLevel ? bSeries[passLevel - 1] : null,
        cost: passLevel ? costBetween(behindU.hero, slot, from, passLevel) : null, locked: bLv === 0,
      });
    }
    return out;
  }

  /* ---------- pairs ---------- */

  const knownPair = (aId, bId) =>
    DATA.pairs.find((p) => (p.primaryHero === aId && p.deputyHero === bId) || (p.primaryHero === bId && p.deputyHero === aId)) ?? null;

  /* ---------- one call for the whole page ---------- */

  /** roster: Map id -> state. Heroes not in the roster use the catalogue's example levels (owned: false). */
  function unit(id, roster) {
    const hero = BY_ID.get(id);
    if (!hero) throw new Error(`Unknown hero: ${id}`);
    const own = roster?.get(id);
    const src = own ?? hero.example;
    const stars = src.stars ?? 1;
    return { hero, owned: Boolean(own), state: { level: src.level ?? 1, stars, skills: cleanSkills(stars, src.skills) } };
  }

  function compare(aId, bId, roster) {
    const A = unit(aId, roster);
    const B = unit(bId, roster);
    const v = verdicts(A, B);
    const plan = switchPlan(A, B, v.list);
    const stop = v.list.filter((x) => x.call === 'stop');
    return {
      a: A, b: B,
      pair: knownPair(aId, bId),
      verdict: { ...v, allStop: v.list.length > 0 && stop.length === v.list.length },
      switchPlan: plan,
      // Level journey: one chart per shared effect = seriesA/seriesB (Lv1–5), dashed lines at aNow/bNow, marker at matchLevel.
      journey: v.list,
      slots: SLOTS.map((slot) => ({
        slot,
        a: A.hero.skills[slot] ?? null,
        b: B.hero.skills[slot] ?? null,
        aLevel: slot === 'awakened' ? A.state.skills.awakened : skillLevels(A.state)[Number(slot) - 1],
        bLevel: slot === 'awakened' ? B.state.skills.awakened : skillLevels(B.state)[Number(slot) - 1],
        passes: slot === 'awakened' ? [] : slotPasses(A, B, Number(slot)),
      })),
    };
  }

  return {
    heroes: DATA.heroes, byId: BY_ID, compare, unit, verdicts, switchPlan, slotPasses, knownPair,
    kindGroups, slotKinds, kindValue, equalLevelSeries, levelFlip, stepCost, costBetween, costRarity,
  };
}

/* ---------- reading the player's heroes ---------- */

/**
 * Accepts any of:
 *  - survivor-hero-guide backup  { app, exportedAt, data: { accounts:[{id,name,heroes:[...]}], activeAccount } }
 *  - the raw localStorage value  (key "survivor-hero-guide:v1") — same shape as data
 *  - old doomsday-hero-guide backup { app:'doomsday-hero-guide', activeProfileId, accounts:[{id, heroes:[full objects]}] }
 * Returns Map id -> { level, stars, skills }.
 */
export function rosterFromBackup(json) {
  const parsed = typeof json === 'string' ? JSON.parse(json) : json;
  const data = parsed?.data ?? parsed;
  const accounts = data?.accounts ?? [];
  const activeId = data?.activeAccount ?? parsed?.activeProfileId;
  const acc = accounts.find((a) => a.id === activeId) ?? accounts[0];
  const map = new Map();
  for (const h of acc?.heroes ?? []) {
    if (!h || typeof h.id !== 'string') continue;
    const stars = Number(h.stars) || 1;
    map.set(h.id, { level: Number(h.level) || 1, stars, skills: cleanSkills(stars, h.skills) });
  }
  return map;
}
