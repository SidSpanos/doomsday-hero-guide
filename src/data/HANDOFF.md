# Hero Compare: handoff

Export folder: `C:\Users\Sid\Documents\Craft Anything\doomsday-quest\export\hero-compare\`

| File | What |
|---|---|
| `compare-data.json` | All 83 heroes: skills with per-level numbers parsed and typed, fragment/star tables, 91 pairs |
| `compare.js` | The compare logic as a framework-free ES module (checked against the app: 6,806 hero pairs, 0 mismatches) |
| `sample-roster.json` | Example of the owned-hero backup format |
| `HANDOFF.md` | This file |

## 1. FILES

All paths relative to `doomsday-quest\app\`.

| Path | Role | Copy to new site? |
|---|---|---|
| `src/pages/Compare.tsx` | UI: hero pickers, swap, "Known pair", switch card ("When to switch from X to Y", "Before you bench"), level-journey charts, per-slot Lv 1–5 columns with "◀ yours" / "▲ beats" | No: React. Use as the layout reference |
| `src/lib/compare.ts` | Logic: level parsing, effect typing, verdicts, switch plan, slot passes | No: ported into `export/hero-compare/compare.js` |
| `src/lib/advisor.ts` | `openSkills`, `STAR_LEVEL_GATE`, `SKILL_STEP_COSTS`, `stepCost`, `costBetween`, `costRarity` | No: ported into `compare.js` and `compare-data.json` → `rules` |
| `src/lib/pairings.ts` | Builds `ALL_PAIRS` from 4 sources | No: result exported in `compare-data.json` → `pairs` |
| `src/lib/skillSearch.ts` | `SKILL_SHEETS` (loads `skills.json`), `SLOTS` | No |
| `src/lib/heroes.ts` | `HEROES`, `findHero`, `cleanSkills`, `toHero` | No: `cleanSkills` ported |
| `src/lib/heroIcons.ts` + `src/data/heroIcons.json` | Portrait / skill icon paths | Icon paths are in `compare-data.json` → `heroes[].icons` |
| `src/components/MiniChart.tsx` | Hand-drawn SVG line chart (journey charts) | Port it: ~60 lines, no dependencies |
| `src/components/ui.tsx` | `Avatar`, `SkillIcon`, `TierBadge`, `SquadPill`, `Modal` | No: rebuild as plain HTML |
| `src/lib/store.ts` | Owned heroes in `localStorage`, backup/restore | No: `rosterFromBackup()` in `compare.js` reads the same format |
| `src/data/skills.json` | Source of per-level skill values | Already folded into `compare-data.json` |
| `src/data/heroes.json` | Catalogue (name, tier, squad, rarity, example levels, pairing names) | Already folded into `compare-data.json` |
| `public/heroes_icons/<iconId>/` | `portrait.png`, `round.png`, `skill_N_*.png` | Yes, if you want icons (20 MB, 573 files) |

What to copy: `export/hero-compare/compare-data.json`, `export/hero-compare/compare.js`, and optionally `app/public/heroes_icons/`.

## 2. DATA

Source: `app/src/data/skills.json`, keyed by hero id. Each skill has `levels`: 5 display strings, one per skill level. Sample (raw):

```json
{
 "verifiedAt": "2026-11-19",
 "source": "the in-game skill screens, Battle tab",
 "skills": {
  "1": {
   "name": "Guardian Deity",
   "type": "Active",
   "effect": "Rage Skill (1,000 Rage). Activates a Shield that absorbs DMG for 3 turns (Damage Factor: X). Raigoro recovers 20 Rage for every enemy that attacks him, up to 60 Rage per turn.",
   "levels": [
    "3000",
    "4000",
    "5000",
    "6800",
    "9600"
   ]
  },
  "2": {
   "name": "Yorikiri",
   "type": "Passive",
   "effect": "Increases Squad Counter DMG by X%. When attacked, slows the attacker by X% for 5s; once every 10s.",
   "levels": [
    "Counter +8% · −8%",
    "+10% · −10%",
    "+12% · −12%",
    "+16% · −17%",
    "+20% · −25%"
   ]
  }
 }
}
```

Parsing (`parseLevels` in `src/lib/compare.ts`):
- Pull every number out of each level string (regex `[−-]?\d[\d,]*(?:\.\d+)?`; `−` → `-`; commas removed).
- All 5 strings must yield the same count of numbers, otherwise the skill is skipped (2 skills fail: Jacob S4, Elena S4).
- Numbers that never change across the 5 levels are dropped.
- `pct` = the number is followed by `%` in the Lv 5 string.

Effect type per number (`componentKinds`):
- The label in the level string wins (e.g. `"HP 4%"`, `"Shield 3300"`).
- Otherwise it uses the clause just before that number's `X` in `effect`, cut at `. ; ,`.
- A word straight after the `X` (`"X Rage"`) counts too.

Rules, checked in this order:

```
DMG reduction  /dmg taken|damage taken|damage reduction|reduces? (the )?(dmg|damage)/
Shield         /shield/
Damage factor  /damage factor|dmg factor/
Heal           /heal/
Slow           /slow/
Counter DMG    /counter/
Rage           /\brage\b/
Speed          /speed/
ATK+DEF        /atk and def/        (counts toward both ATK and DEF)
ATK            /\batk\b|attack/
DEF            /\bdef\b|defen/
HP             /\bhp\b|health/
DMG bonus      /dmg|damage/
Other          (anything else; ignored by compare)
```

Key used everywhere = `kind + (pct ? " %" : "")`, e.g. `"Shield"`, `"ATK %"`, `"Counter DMG %"`. Display names: `skillLabel()` in `compare.js` (e.g. `"ATK %"` → `"ATK boost from skills"`).

Counts across all heroes (component kind + unit):

```
Damage factor: 98
ATK %: 84
Speed %: 61
HP %: 56
DMG bonus %: 53
DMG reduction %: 46
DEF %: 41
Other %: 33
Heal: 22
Rage: 16
Counter DMG %: 16
Shield: 11
ATK+DEF %: 7
Heal %: 7
Other: 6
Rage %: 6
Slow %: 5
DMG bonus: 3
Shield %: 2
ATK: 1
Speed: 1
Damage factor %: 1
```

Exported format, `compare-data.json` → `heroes[]`. Sample, Raigoro, slots 1/2/4 shown:

```json
{
 "id": "raigoro",
 "name": "Raigoro",
 "title": "Thunderstorm",
 "tier": "C",
 "rarity": "Legendary",
 "rosterCategory": "Legendary",
 "squadType": "Infantry",
 "role": "Garrison · Defense",
 "example": {
  "level": 60,
  "stars": 6,
  "skills": {
   "skill1": 5,
   "skill2": 5,
   "skill3": 3,
   "skill4": 1,
   "awakened": 0
  }
 },
 "skillSource": {
  "source": "the in-game skill screens, Battle tab",
  "verifiedAt": "2026-11-19"
 },
 "icons": {
  "iconId": 1031,
  "portrait": "/heroes_icons/1031/portrait.png",
  "round": "/heroes_icons/1031/round.png",
  "skills": {
   "1": "/heroes_icons/1031/skill_1_active.png",
   "2": "/heroes_icons/1031/skill_2_passive.png",
   "3": "/heroes_icons/1031/skill_3_passive.png",
   "4": "/heroes_icons/1031/skill_4_passive.png",
   "awakened": "/heroes_icons/1031/skill_5_awakening.png"
  }
 },
 "skills": {
  "1": {
   "name": "Guardian Deity",
   "type": "Active",
   "effect": "Rage Skill (1,000 Rage). Activates a Shield that absorbs DMG for 3 turns (Damage Factor: X). Raigoro recovers 20 Rage for every enemy that attacks him, up to 60 Rage per turn.",
   "levels": [
    "3000",
    "4000",
    "5000",
    "6800",
    "9600"
   ],
   "components": [
    {
     "label": "Value",
     "kind": "Shield",
     "pct": false,
     "values": [
      3000,
      4000,
      5000,
      6800,
      9600
     ]
    }
   ]
  },
  "2": {
   "name": "Yorikiri",
   "type": "Passive",
   "effect": "Increases Squad Counter DMG by X%. When attacked, slows the attacker by X% for 5s; once every 10s.",
   "levels": [
    "Counter +8% · −8%",
    "+10% · −10%",
    "+12% · −12%",
    "+16% · −17%",
    "+20% · −25%"
   ],
   "components": [
    {
     "label": "Counter",
     "kind": "Counter DMG",
     "pct": true,
     "values": [
      8,
      10,
      12,
      16,
      20
     ]
    },
    {
     "label": "Value 2",
     "kind": "Slow",
     "pct": true,
     "values": [
      -8,
      -10,
      -12,
      -17,
      -25
     ]
    }
   ]
  },
  "4": {
   "name": "Yokozuna",
   "type": "Passive",
   "effect": "Deals X% more DMG while a Shield is active. When garrisoning, Infantry Squad HP +X%. Unlocks at 4 stars.",
   "levels": [
    "+6% · HP 4%",
    "+7% · 4.5%",
    "+8% · 5.5%",
    "+12% · 8%",
    "+16% · 11%"
   ],
   "components": [
    {
     "label": "Value 1",
     "kind": "DMG bonus",
     "pct": true,
     "values": [
      6,
      7,
      8,
      12,
      16
     ]
    },
    {
     "label": "HP",
     "kind": "HP",
     "pct": true,
     "values": [
      4,
      4.5,
      5.5,
      8,
      11
     ]
    }
   ]
  }
 }
}
```

`components[].values` keep the game's sign: slows and Rage drains are negative. `compare.js` compares absolute values.

## 3. MY HERO STATE

`"Yours: Lv 50 · 5★ · skills 3/1/2/2"` comes from the browser:
- `localStorage` key `survivor-hero-guide:v1` (written by `src/lib/store.ts`).
- Active account: `accounts.find(a => a.id === activeAccount).heroes`.
- The page shows `level`, `stars`, `skills.skill1..skill4`. Skills are cleaned first: slots above the star count become 0.

The backup file (Roster → Back up) wraps the same object in `{ app, exportedAt, data }`. Sample: `export/hero-compare/sample-roster.json`:

```json
{
  "app": "survivor-hero-guide",
  "exportedAt": "2026-12-01T19:34:47.501Z",
  "data": {
    "version": 1,
    "accounts": [
      {
        "id": "main",
        "name": "Main Account",
        "heroes": [
          {
            "id": "raigoro",
            "level": 50,
            "stars": 5,
            "skills": {
              "skill1": 3,
              "skill2": 1,
              "skill3": 2,
              "skill4": 2,
              "awakened": 0
            },
            "isAwakened": false,
            "might": 266170,
            "mightHistory": [
              {
                "at": "2026-11-30T22:00:34.563Z",
                "might": 266170,
                "source": "scan"
              }
            ],
            "damage": 1177,
            "defense": 8409,
            "hp": 272460,
            "statHistory": [
              {
                "at": "2026-11-30T22:00:34.563Z",
                "level": 50,
                "stars": 5,
                "damage": 1177,
                "defense": 8409,
                "hp": 272460,
                "might": 266170
              }
            ],
            "updatedAt": "2026-11-30T22:00:34.563Z"
          }
        ]
      }
    ],
    "activeAccount": "main",
    "marches": [],
    "lastBackup": null,
    "fragmentGoals": []
  }
}
```

Compare uses only `id`, `level`, `stars`, `skills`. A hero not in the roster uses `heroes[].example` (catalogue example levels) and the page says "Not in your roster: example levels".

`rosterFromBackup(json)` in `compare.js` reads all three formats:
- this backup file
- the raw localStorage value
- old `doomsday-hero-guide` backups

## 4. RULES

Star gates:
- Skill 1 is always open. Skill 2 needs 2★, Skill 3 needs 3★, Skill 4 needs 4★.
- Hero level needed for each star: 2★ Lv 10, 3★ Lv 20, 4★ Lv 30, 5★ Lv 40, 6★ Lv 50 (`rules.starLevelGate`). The switch card doesn't use these.

Fragment cost of one skill step, `table[rarity][skill-1][from-1]`:

| Legendary | 1→2 | 2→3 | 3→4 | 4→5 |
|---|---|---|---|---|
| Skill 1 | 10 | 10 | 15 | 15 |
| Skill 2 | 25 | 30 | 35 | 40 |
| Skill 3 | 40 | 45 | 50 | 55 |
| Skill 4 | 70 | 75 | 80 | 85 |

| Epic (everything not Legendary) | 1→2 | 2→3 | 3→4 | 4→5 |
|---|---|---|---|---|
| Skill 1 | 10 | 10 | 10 | 20 |
| Skill 2 | 20 | 20 | 20 | 30 |
| Skill 3 | 30 | 30 | 30 | 40 |
| Skill 4 | 40 | 40 | 40 | 50 |

`marco-eri` pays double. Rarity = `rarity ?? rosterCategory`.

Decisions:
- **Value of an effect type at given skill levels:** for each slot carrying it, the value at that slot's level (0 if locked or unlearned). Two numbers of the same type in one skill: take the larger. Then sum over slots.
- **Level-for-level series:** that value with all four slots at L, for L = 1..5.
- **"[b] stronger" / "Stop training [a]" for an effect:** b's series ≥ a's at every level, and > at least once (`call: 'stop'`).
- **"[a] stronger" (keep):** the reverse (`call: 'keep'`). If they swap, `call: 'mixed'` with `flipLevel`.
- **Big red "Stop training [a]":** every shared effect is `stop` (`verdict.allStop`).
- **"passes at Lv N" (journey marker, verdict):** first L where b's series > a's value today (a at its real levels).
- **"▲ beats" in the slot columns (`slotPasses`):** same slot, same type. Leader = higher value at today's levels. Pass = first level ≥ the trailing hero's current level where its value > the leader's today. Cost = `costBetween(from, passLevel)`. `locked` = trailing slot not open yet.
- **Switch plan:** for every `stop` effect, each slot carrying it must reach `matchLevel`; take the max per slot. Stars needed = the highest such slot number (4 → 4★). Fragments = Σ `costBetween(current, target)`. `reached` = already there.
- **"Before you bench":** effect types only one hero has (`onlyA` / `onlyB`).

```js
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
```

## 5. KNOWN PAIRS

Source: `src/lib/pairings.ts` builds `ALL_PAIRS`. Compare shows the first pair with both ids, in either order. When two sources name the same lead + deputy, the later source in this list wins:
1. `fallback`: a hero no other source pairs gets its strongest same-troop partner. Label: "estimate".
2. `hero-list`: `heroes.json` → `pairings.primaryWith` / `secondaryWith`, kept only when the troop types fit (same type or one Universal). Label: "estimate".
3. `published`: the hard-coded `PUBLISHED_PAIRS` list. Source: "Published pairings guide, Apr 2026 (older picks; the rally meta may have moved on)". Label: "S+/S fit".
4. `reviewed`: checked against in-game skill text (currently Catherine Calamity + Cynthia). Label: "S fit".

Raigoro + Bodala is a **fallback**, i.e. a troop-type guess, not a guide pick:

```json
[
 {
  "primaryHero": "bodala",
  "deputyHero": "raigoro",
  "mode": "Open Field PvP",
  "rating": "A",
  "reason": "No guide names a partner for Bodala yet. This Infantry troop-type match is only a starting point; check the skills in game.",
  "source": "fallback",
  "confidence": "estimated"
 }
]
```

All 91 pairs are exported in `compare-data.json` → `pairs`. `pairSources` describes each source.

## 6. DEPENDENCIES

- Charts: hand-drawn SVG (`src/components/MiniChart.tsx`). No chart library.
- App framework: React 18 + react-router-dom (pickers use URL params `?a=<id>&b=<id>`), react-icons, Vite.
- Network calls: none. Everything is bundled JSON plus localStorage.
- `compare.js`: no dependencies, no DOM, no network. Runs in the browser or Node.

## 7. EXPORT

`compare-data.json` top level:

```
{ version, generated, notes,
  rules: { starGate, starLevelGate, fragmentStepCosts, fragmentCostsNote, doubleCost },
  heroes: [ { id, name, title, tier, rarity, rosterCategory, squadType, role,
              example: { level, stars, skills }, skillSource, icons,
              skills: { "1".."4", "awakened": { name, type, effect, levels?, components? } } } ],
  pairs: [ { primaryHero, deputyHero, mode, rating, reason, source, confidence, sourceLabel? } ],
  pairSources }
```

Usage:

```js
import { createCompare, rosterFromBackup, skillLabel } from './compare.js';
const cmp = createCompare(DATA);                           // DATA = compare-data.json
const roster = rosterFromBackup(localStorage.getItem('survivor-hero-guide:v1') ?? '{}');
const r = cmp.compare('raigoro', 'bodala', roster);
// r.pair                 → "Known pair" (or null)
// r.verdict.allStop      → big "Stop training X"
// r.verdict.list[]       → per effect: key, label, call, aNow, bNow, seriesA, seriesB, matchLevel, matchCost, needsStars
// r.verdict.onlyA/onlyB  → "Before you bench"
// r.switchPlan           → { targets:[{slot,from,to,cost}], stars, starUp, fragments, reached }
// r.journey              → one chart per entry: seriesA/seriesB (x = skill Lv 1–5), dashed aNow/bNow, marker at matchLevel
// r.slots[]              → per slot: a/b skill (name, effect, levels), aLevel/bLevel ("◀ yours"), passes[] ("▲ beats")
```

Embedding in `src/build.py`:

```python
import json, pathlib
data = json.loads(pathlib.Path("data/compare-data.json").read_text(encoding="utf-8"))
js = pathlib.Path("src/compare.js").read_text(encoding="utf-8")
html = template.replace(
    "/*__COMPARE__*/",
    "const DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    + js.replace("export function", "function").replace("export const", "const"),
)
# or keep it as a module: <script type="module"> import { createCompare } from './compare.js'; const DATA = /*embedded*/ ...
```

Raigoro (yours: 50 · 5★ · 3/1/2/2) vs Bodala (yours: 3★ · 2/1/1/0) gives:
- `allStop: true`
- `switchPlan = { targets: [S1 2→3 (10), S2 1→2 (25), S4 0→1 (0)], stars: 4, starUp: true, fragments: 35 }`
