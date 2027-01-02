# Marketing TODO — SnowStreak web

## Launch blockers (owner)
- [x] Domain getsnowstreak.app set in `site.json` (2026-11-02).
- [x] Repo bengin34/getsnowstreak, Pages on main / root, custom domain set (2026-11-02).
- [x] Porkbun DNS → GitHub Pages, cert issued, HTTPS enforced (2026-11-02).
- [ ] Decide support email (currently support@qrodesk.com, the app's address in `APPS/snowstreak/src/content/links.ts`).
- [x] Impressum `/impressum/` (§5 DDG), linked in every footer (2026-12-03).
- [ ] After launch: point App Store Connect privacy/support URLs and the app's `PRIVACY_URL` to the new domain (currently qrodesk.com).
- [x] Google Play listing live → `play_live: true`, rebuild (2026-12-17).
- [x] Add YouTube, Instagram, Facebook, TikTok links to every page footer (2026-12-17).
- [ ] Replace store button with Apple's official "Download on the App Store" badge artwork if desired.

## Next
- [x] Localized screens: de/fr/it/es home use `assets/img/screens/<lang>/` sim captures (MEN-1170, retry of MEN-1164, 2026-11-26). FR home captured at text size small (app bug MEN-1168).
- [x] Search Console property access: `sc-domain:getsnowstreak.app` for agent-ops service account (2026-12-16).
- [ ] Confirm sitemap submitted in Search Console; submission unverified (2027-01-02).
- [ ] Bing Webmaster setup pending (2027-01-02).
- [x] Content: 8 guides x 5 langs (`content/PLAN.md`), hub + cluster, guides index per language, home guides block (2026-11-02).
- [x] Guides round 2: 30 new en guides (2026-11-04). Translated to de/fr/it/es (MEN-133, 2026-11-12). Open: refresh pass prices each autumn.
- [x] Guides round 3 (MEN-1040): 8 en trip-planning guides (when/where/where to stay), 2026-11-20. Translated to de/fr/it/es (MEN-1081 + MEN-1047, 2026-11-26).
- [x] nl, pl, sv home pages with localized screens (MEN-1487, 2026-11-28). No guides in these three yet.
- [x] Guides round 4 (MEN-1494): calories, slope colours, FIS rules, packing list, boot shin pain x en/de/fr/it/es, 2026-11-29. Round 4 finished 2026-12-03 (7 more topics x 5 langs). Check GSC clicks 2027-01-28.
- [x] Guides round 5 (MEN-1656): hydration, helmet fit, ski lessons, sun protection, cold hands/feet x en/de/fr/it/es, 2026-12-06. Check GSC clicks 2027-02-04.
- [x] Guides round 6 start (MEN-1745): avalanche danger scale, goggle lens guide x en/de/fr/it/es, 2026-12-13. 9 topics open in `content/PLAN.md`. Check GSC clicks 2027-02-11.
- [x] Guides round 6 (MEN-4438): ski boot fit, ski size chart x en/de/fr/it/es, 2026-12-20. 7 topics open. Check GSC clicks 2027-02-18.
- [x] Guides round 6 (MEN-4527): chairlift/drag lift, ski waxing, binding DIN, off-piste beginners, ski touring fitness x en/de/fr/it/es, 2026-12-24. 2 topics open. Check GSC clicks 2027-02-22.
- [x] cs, nb, fi home pages with localized screens (MEN-1497, 2026-11-29). No guides in these three yet.
- [x] tr home page (2026-12-03). No tr screen captures yet: build falls back to en screens. Owner: capture `assets/img/screens/tr/`.
- [x] App Store campaign link `ct=web-site` on every CTA + Smart App Banner (MEN-1527, 2026-11-30). Source: `mklink snowstreak web site`.
- [ ] Owner: add `providerToken` (pt) to `ops/marketing/links.json`, rerun mklink, copy URL to `site.json`, rebuild. Without pt App Analytics may not attribute `ct`. Check campaign views 2026-12-24.

## Run log
| Date | Work | Skills | Notes |
|---|---|---|---|
| 2026-12-28 | MEN-4575: rent-or-buy-skis, skiing-with-glasses x 5 locales | ecc:seo, ecc:article-writing, ecc:brand-voice, ecc:market-research, seo-articles | `--check` 0 warnings; build + selftest. Hypothesis: new URLs earn organic clicks. Metric: GSC clicks for new URLs. Check by: 2027-02-25. Remaining round-7 topics in plan backlog. |
| 2026-11-02 | Initial site: home x5 langs, privacy, support, 404, sitemap, OG | ecc:seo, ecc:frontend-design-direction, ecc:brand-voice | Lighthouse mobile: SEO 100, BP 100, a11y 96 → contrast + label fixed |
| 2026-11-02 | Guides: build pipeline + 8 topics x 5 langs (40 pages + 5 indexes) via 8 writer subagents | ecc:seo, ecc:market-research, ecc:article-writing, ecc:brand-voice | `--check` clean, 0 broken internal links, mobile 390 no overflow |
| 2026-11-02 | Home: first-visit ski/snowboard picker, 4.4 s stunt run over 3 peaks (backflip, 360, front flip, camera pan), then scroll-driven slalom rider (JS-only, reduced-motion off, choice in localStorage, privacy note updated) | ecc:seo, ecc:frontend-design-direction |
| 2026-11-04 | Guides round 2 (MEN-131): 30 new topics, English only (38 total en). build.py: de/fr/it/es optional per guide | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` clean on all 38. Follow-up: translate the 30 to de/fr/it/es |
| 2026-11-12 | Guides round 2 translated (MEN-133): 30 topics x de/fr/it/es (120 pages). build.py: duplicate-slug guard per lang | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` 0 warnings on all 38, build 202 pages, sitemap +120. 390px render not done |
| 2026-11-20 | Guides round 3 (MEN-1040): 8 en trip-planning guides | ecc:seo, ecc:article-writing, ecc:brand-voice, ecc:market-research | `--check` 0 warnings on all 8; translations MEN-1047 |
| 2026-11-22 | Guides round 3 translated (MEN-1081): 5 of 8 trip-planning topics x de/fr/it/es (20 pages). Remaining 3: MEN-1047 | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` 0 warnings on all 5, build 230 pages |
| 2026-11-25 | SEO health (MEN-1147): sitemap lastmod from guide `updated`, OG tags on privacy/support/404. `seo/health-log.md` added | ecc:seo | crawl 230 URLs, 0 issues; GSC no access |
| 2026-11-26 | Localized app screenshots (MEN-1170, retry of MEN-1164): 5 screens x de/fr/it/es, alt text aligned to app strings | ecc:seo, ecc:frontend-design-direction, ecc:brand-voice, impeccable | real sim captures, premium unlocked in throwaway build only |
| 2026-11-26 | Guides round 3 finished (MEN-1047): best-family, cheap-europe, ski-in-ski-out x de/fr/it/es (12 pages); beginners guide now links the family guide | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` 0 warnings, build 242 pages, selftest pass |
| 2026-11-28 | nl, pl, sv home pages + 5 localized screens each (MEN-1487); guides index hreflang limited to languages with guides | ecc:seo, ecc:article-writing, ecc:brand-voice | build 245 pages, selftest pass, 0 broken links from new pages, 390px no overflow |
| 2026-11-29 | Guides round 4 (MEN-1494): 5 on-snow basics x 5 langs (25 pages); 12 topics added to plan | ecc:seo, ecc:article-writing, ecc:brand-voice, ecc:market-research | `--check` 0 warnings, build 270 pages, selftest pass, 0 broken internal links; no volume data, no native review |
| 2026-11-29 | cs, nb, fi home pages + 5 localized screens each (MEN-1497); countdown `unit_few` for cs 2–4 | ecc:seo, ecc:article-writing, ecc:brand-voice, impeccable | build 273 pages, selftest pass, 0 broken links from new pages, 390px no overflow; no native review |
| 2026-11-30 | App Store campaign links (MEN-1527): `ct=web-site` on every App Store link and Smart App Banner | ecc:seo | build + selftest pass; `pt` still missing |
| 2026-12-03 | Round 4 finished: 7 guides x en/de/fr/it/es (35 pages); tr home (en screen fallback); `/impressum/` + footer link; qrodesk.com/snowstreak/ now redirects here (qrodesk repo) | no ecc:* skills in this session; 7 writer subagents | `--check` 0 warnings on all 7, selftest pass; tr copy not native-reviewed |
| 2026-12-06 | Guides round 5 (MEN-1656): 5 topics x 5 langs (25 pages) | ecc:seo, ecc:article-writing, ecc:brand-voice (applied via writer subagents) | `--check` 0 warnings, build 335 pages, selftest pass; no volume data, no native review |
| 2026-12-13 | Guides round 6 (MEN-1745): 2 topics x 5 langs | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` 0 warnings, build 345 pages, selftest ok |
| 2026-12-17 | Google Play CTA + four social profiles in every locale/footer; Android FAQ updated | ecc:seo, ecc:marketing-campaign, impeccable | 345 pages rebuilt |
| 2026-12-20 | Guides (MEN-4438): ski boot fit, ski size chart x 5 langs | ecc:seo, ecc:article-writing, ecc:brand-voice | `--check` 0 warnings, build + selftest pass; no volume data, no native review |
| 2026-12-22 | `/terms/` page moved here from qrodesk.com, Android lines in support (MEN-4482) | ecc:seo | build 356 pages, selftest ok |
| 2026-12-23 | Home redesign x12 langs: CC BY piste film hero, 18-gate dated course, cost-per-day bars; full-screen ski/board intro removed; 6 guides + collapsed list | design-taste-frontend | 356 pages, selftest ok, 12 langs x 3 widths no overflow; new strings not native-reviewed |
| 2026-12-23 | Google Play + App Store in header and sticky bar, browser-language redirect on `/`, social icons in footer | none | 356 pages, selftest ok, redirect cases tested |
| 2026-12-24 | Guides (MEN-4527): chairlift, waxing, binding DIN, off-piste, touring fitness x 5 langs; 4 sonnet localization subagents | ecc:seo, ecc:article-writing, ecc:brand-voice (rules applied, skills not loaded) | `--check` 0 warnings, build + selftest pass; no volume data, no native review |
