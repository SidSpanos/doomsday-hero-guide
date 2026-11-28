# Doomsday: Last Survivors · Hero Guide

A single-page hero guide for *Doomsday: Last Survivors*: lineups, character sheets with Spine animations,
an Arena meta tracker fed by screenshot captures, a lineup builder with value scores, and per-account profiles.

**Live site:** https://doomsday-hero-guide.sidspanos.me

## Folder layout

| Path | What it is |
|---|---|
| `index.html` | The built guide. Open this. Generated, don't edit by hand. |
| `src/` | Page sources (`*.html`, one per tab) and `build.py`, which combines them into `index.html`. |
| `heroes.json`, `sources.json`, `strategy.json`, `obtain_names.json`, `tags.json` | Game data. |
| `heroes/`, `icons/`, `tags/`, `talents/`, `anim/` | Hero art, tag icons, talent icons, Spine animations. |
| `meta/meta.json`, `meta/days/<date>/meta.json` | Arena captures (the guide reads these live). |

Screenshots (`meta/captures/`, `meta/days/*/captures/`) and other capture-tool output stay local: see `.gitignore`.

## Run locally

```bash
python src/build.py          # rebuild index.html after editing src/ or the data
python -m http.server 8080   # then open http://localhost:8080/
```

Open it through `http://`, not as a file: the Arena meta loads live from `meta/` only over http.

## Update the Arena meta

1. Run the capture tool, then copy `meta/meta.json` and the new `meta/days/<date>/` folder here.
2. Commit and push. Cloudflare Pages rebuilds `index.html` and redeploys; the site also reads `meta/` live.

## Your saved data

Owned heroes, lineups, focus lists, talents and profiles live in the browser (localStorage), per address.
The live site, `localhost` and a file opened from disk each keep their own copy: move it with **⚙ → Export / Import**.

## Deploy (Cloudflare Pages)

Cloudflare Pages is connected to this GitHub repo: every push to `main` rebuilds and redeploys
**https://doomsday-hero-guide.sidspanos.me**.

| Setting | Value |
|---|---|
| Framework preset | None |
| Build command | `bash src/cf-build.sh` |
| Build output directory | `dist` |
