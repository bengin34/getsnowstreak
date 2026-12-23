# SnowStreak website

Static marketing site for the SnowStreak iOS app (`APPS/snowstreak`). Plain HTML/CSS/JS, no framework, no deps. GitHub Pages serves the repo root.

## Build

- Edit `site.json` (domain, store URLs, `play_live`, support email), `i18n/<lang>.json` (all copy) or `templates/`.
- `python3 scripts/build.py` regenerates `index.html`, `<lang>/index.html`, `privacy/`, `support/`, `terms/`, `404.html`, `sitemap.xml`, `robots.txt`, `CNAME`. Never hand-edit generated HTML.
- Guides: `content/<topic>.json` (schema `content/README.md`, plan `content/PLAN.md`) → `/guides/<slug>/` + `/<lang>/<guides_path>/<slug>/`. `python3 scripts/build.py --check content/<topic>.json` validates one. Guide dirs are wiped and regenerated on every build.
- Build fails if a language is missing a key that `en.json` has.
- `node scripts/selftest.mjs` checks countdown + pass break-even math in `assets/js/site.js`.
- OG image: serve root (`python3 -m http.server`), screenshot `scripts/og.html` at 1200x630 into `assets/img/og.png`.

## IndexNow

`.github/workflows/indexnow.yml` tells Bing / Yandex / Naver which pages changed after each push to main. By hand: `scripts/indexnow.sh --all`. The key file at the root is public by design.

## Domain

`site.json.url` is `https://getsnowstreak.app`. To change domain: edit it, rebuild, push. Every canonical, hreflang, sitemap and CNAME follows.

## Home design

- Idea: 18 sessions = 18 slalom gates, dated from the visitor's first ski day (`sessionDates` in `site.js`). Flat colour fields follow piste colours: blue, red, black. No gradients, shadows, kickers or card grids.
- Film and photos (`assets/video/`, `assets/img/{run,lift,hut}-*`) are cut from one CC BY 4.0 clip. The footer credit is a licence condition: keep it.
- Hero headline is one line on desktop, two on phones, sized by `h1_fit` in `build.py`. After changing `hero_h1`, check that language at 390 px.

- `/` sends visitors to their browser language (`LANG_REDIRECT` in `build.py`); a language picked in the menu wins. `/<lang>/`, guides and legal pages never redirect.

## Rules

- Languages: en (root), de, fr, it, es, nl, pl, sv, cs, nb, fi, tr. Every home string exists in all 12. Guides exist only for en/de/fr/it/es. Legal pages are EN only (Impressum DE).
- A language without `assets/img/screens/<lang>/` uses the en screens (tr today).
- Palette and fonts mirror the app (`APPS/snowstreak/src/theme/index.ts`, Barlow Condensed + Manrope). Fonts are self-hosted (no Google Fonts: GDPR).
- Screens in `assets/img/screens/` come from `APPS/snowstreak/assets/app-store/source/en-US` (raw simulator captures), converted with `cwebp -resize 390|780`.
- Claims must match the app: free tier = week 1 + 5 ski days (`src/engine/freeTier.ts`), yearly or lifetime, no free trial. No prices on the site.
- No cookies, analytics or third-party requests. Adding any means updating `privacy/`.
- Unrelated to qrodesk.com. Do not copy from it.
- Marketing skills per agent-ops AGENTS.md: `ecc:seo` always; copy changes `ecc:article-writing` + `ecc:brand-voice`.
