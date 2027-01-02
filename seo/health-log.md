# SEO health log

## 2026-11-25 (MEN-1147, first run)
- Crawl, 230 URLs: FATAL 0, REVENUE 0, FLUFF 0. Raw run had 12 `STATUS 0` timeouts (local network; all 200 via curl, rechecked with the crawler's own checks).
- Local build: internal asset/link targets resolve, 228 JSON-LD blocks parse.
- GSC: no data. Token OK, but the site list for the service account is empty (property not added / no access).
- Fixed: sitemap `lastmod` was the build date on every URL (now the guide's `updated`; home/index = newest guide; privacy/support omitted). Added OG + Twitter tags to privacy, support, 404.
- Left: (1) add the Search Console service account, submit sitemap (owner); (2) Bing Webmaster (owner); (3) 3 round-3 guides still en only (MEN-1047); (4) localized screenshots; (5) Impressum (owner). 2 to 5 are tracked in `MARKETING_TODO.md` or Linear.

## 2026-12-02 (MEN-1563)
- Crawl, 273 URLs: FATAL 0, REVENUE 0, FLUFF 0 (was 230 URLs / 0 / 0 on 2026-11-25). No regressions.
- GSC: no data. Site list for the service account still empty (property not added).
- Fixed: nothing; no issues found.
- Left: (1) add Search Console service account + submit sitemap (owner); (2) Bing Webmaster (owner); (3) Impressum (owner); (4) 7 round-4 guide topics in `content/PLAN.md`; (5) guides only en/de/fr/it/es (nl/pl/sv/cs/nb/fi home only).

## 2026-12-12 (MEN-1726)
- Crawl, 335 URLs: FATAL 0, REVENUE 1, FLUFF 0 (was 273 / 0 / 0 on 2026-12-02). Only hit: THIN `/impressum/` (85 words). Legal page, short by nature; left as is.
- GSC: no data. Impersonated token request failed (401 invalid credentials); property was also never added.
- Fixed: nothing; no regressions.
- Left: (1) add Search Console service account + submit sitemap (owner); (2) Bing Webmaster (owner); (3) 7 round-4 guide topics in `content/PLAN.md`; (4) guides only en/de/fr/it/es.

## 2026-12-16 (MEN-1798)
- GSC: access OK — sc-domain:getsnowstreak.app, siteRestrictedUser for agent-ops-ga SA (verified 2026-12-16 from main Mac, MEN-1729 plan).

## 2026-12-19 (MEN-4416)
- Crawl, 345 URLs: FATAL 0, REVENUE 1, FLUFF 0 (was 335 / 0 / 1 / 0 on 2026-12-12). Only hit: THIN `/impressum/` (89 words), legal page, left as is. No duplicate titles/descriptions, no regressions.
- GSC: access OK, 0 rows for 2026-11-19..2026-12-16 (worker copy `dispatcher/state/gsc/getsnowstreak.app.json`). No page-2 or low-CTR work possible.
- Fixed: nothing.
- Left: (1) confirm sitemap submitted in Search Console (not checked, no gcloud on worker); (2) Bing Webmaster (owner); (3) open guide topics in `content/PLAN.md`; (4) guides only en/de/fr/it/es.

## 2026-12-26 (MEN-4559)
- Crawl: 381 URLs. FATAL 0 · REVENUE 1 · FLUFF 0
- GSC: 3 clicks · 18 impr
- Fixed: nothing
- Left: 1) `/impressum/` 85-word legal notice; leave concise 2) confirm sitemap submitted in Search Console 3) Bing Webmaster setup
- GSC window: 2026-11-26..2026-12-23; 2 query/page rows, each 1 impression; no page-2 candidate.

## 2027-01-02 (MEN-4732)
- Crawl: 391 URLs. FATAL 0 · REVENUE 1 · FLUFF 0
- GSC: 4 clicks · 16 impr
- Fixed: queue refresh rows (en): title/H1/intro of ski-exercises-at-home, snowboard-workout, squats-for-skiing
- Left: 1) `/impressum/` 85-word legal notice 2) indexing cliff: 24 indexed, 335 not indexed; cause unknown 3) sitemap submission unconfirmed; Bing setup pending
- GSC window: 2026-12-02..2026-12-29; 3 query/page rows, 1 impression each; no eligible page-2 push or low-CTR rewrite.
- Index state: 5/5 sampled guides crawled, not indexed; GSC Manual actions check pending. No recovery claim.
- Pushed: ski-exercises-at-home ("exercises for skiing"), snowboard-workout ("snowboard exercises"), squats-for-skiing ("ski leg workout" + anchor link)
