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
