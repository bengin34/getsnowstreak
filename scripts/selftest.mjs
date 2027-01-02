// node scripts/selftest.mjs
import assert from 'node:assert/strict';
import { readFileSync, readdirSync } from 'node:fs';
import { daysUntil, defaultFirstDay, passMath, sessionDates, slalomX } from '../assets/js/site.js';

assert.equal(daysUntil(new Date(2026, 11, 13), new Date(2026, 10, 2)), 41);
assert.equal(daysUntil(new Date(2027, 2, 29), new Date(2027, 2, 27)), 2); // across DST change
assert.deepEqual(defaultFirstDay(new Date(2026, 10, 2)), new Date(2026, 11, 13));
assert.deepEqual(defaultFirstDay(new Date(2026, 11, 10)), new Date(2027, 0, 21)); // in season: six weeks out
assert.deepEqual(defaultFirstDay(new Date(2027, 2, 31)), new Date(2027, 4, 12));
assert.deepEqual(defaultFirstDay(new Date(2027, 3, 1)), new Date(2027, 11, 13));
assert.deepEqual(passMath(690, 65, 14), { even: 11, cost: 690 / 14, diff: 220, more: 0 });
assert.deepEqual(passMath(650, 65, 10), { even: 10, cost: 65, diff: 0, more: 0 });
assert.equal(passMath(690, 65, 5).more, 6);
assert.equal(passMath(0, 65, 5), null);
assert.equal(passMath(690, NaN, 5), null);
{
  const today = new Date(2026, 11, 1);
  const far = sessionDates(new Date(2027, 0, 22), today); // 52 days: starts 42 days before
  assert.equal(far.length, 18);
  assert.deepEqual([far[0], far[1], far[3], far[17]], [new Date(2026, 11, 11), new Date(2026, 11, 13), new Date(2026, 11, 18), new Date(2027, 0, 19)]);
  const late = sessionDates(new Date(2026, 11, 11), today); // 10 days: starts today, 5 sessions fit
  assert.deepEqual(late[0], today);
  assert.equal(late.filter(Boolean).length, 5);
  assert.equal(sessionDates(today, today).filter(Boolean).length, 0);
}
assert.ok(slalomX(0.5) < 40 && slalomX(1.5) > 60 && Math.abs(slalomX(18) - 50) < 1e-9); // gates alternate, finish centred
// MEN-1527: every App Store link and Smart App Banner on the built pages carries the site campaign
// (go/ = social smart links with their own campaign, generated and tested in agent-ops bin/go-pages)
{
  const root = new URL('../', import.meta.url);
  let links = 0;
  for (const file of readdirSync(root, { recursive: true }).filter((f) => f.endsWith('.html') && !/^(templates|scripts|graphify-out|go)\//.test(f))) {
    const page = readFileSync(new URL(file, root), 'utf8');
    for (const [url] of page.matchAll(/https:\/\/apps\.apple\.com\/[^"<> ]*/g)) {
      assert.match(url, /[?&]ct=web-site(&|$)/, `${file}: ${url}`);
      links++;
    }
    // home + guide pages carry the banner; privacy/support/terms/impressum/404 never did
    if (!/^(privacy\/|support\/|terms\/|impressum\/|404\.html$)/.test(file)) assert.match(page, /name="apple-itunes-app"/, `${file}: no Smart App Banner`);
    for (const [, banner] of page.matchAll(/name="apple-itunes-app" content="([^"]*)"/g)) {
      assert.match(banner, /^app-id=6821138329, affiliate-data=(pt=\d+&)?ct=web-site$/, file);
    }
  }
  assert.ok(links > 0);
}
// MEN-1497: countdown + calculator on the built home pages, through a minimal DOM stub
{
  const open = async (lang) => {
    const page = readFileSync(new URL(`../${lang}/index.html`, import.meta.url), 'utf8');
    const el = (o = {}) => ({ textContent: '', innerHTML: '', value: '', style: {}, classList: { toggle() {} },
      addEventListener(type, fn) { this[type] = fn; }, ...o });
    const els = {
      i18n: el({ textContent: page.match(/id="i18n">(.*?)<\/script>/s)[1] }),
      'c-pass': el({ value: page.match(/id="c-pass" value="(\d+)"/)[1] }),
      'c-ticket': el({ value: page.match(/id="c-ticket" value="(\d+)"/)[1] }),
      'c-days': el({ value: '5' }),
    };
    for (const id of ['first-day', 'count-days', 'count-msg', 'calc', 'c-even', 'c-line']) els[id] = el();
    const unit = el({ textContent: page.match(/id="count-days">[^<]*<\/b> <span>([^<]*)</)[1] });
    const doc = { getElementById: (id) => els[id], querySelector: (s) => (s === '.count-num span' ? unit : null), querySelectorAll: () => [] };
    globalThis.document = doc;
    await import(`../assets/js/site.js?${lang}`);
    return {
      line: els['c-line'],
      in(days) {
        globalThis.document = doc; // render() reads the global; each page needs its own
        const d = new Date();
        d.setDate(d.getDate() + days);
        els['first-day'].value = [d.getFullYear(), d.getMonth() + 1, d.getDate()].map((n) => String(n).padStart(2, '0')).join('-');
        els['count-msg'].innerHTML = '';
        els['first-day'].input();
        return { unit: unit.textContent, msg: els['count-msg'].innerHTML };
      },
    };
  };
  const cs = await open('cs'), nb = await open('nb'), fi = await open('fi');
  for (const [days, word] of [[0, 'dní'], [1, 'den'], [2, 'dny'], [3, 'dny'], [4, 'dny'], [5, 'dní'], [38, 'dní'], [1, 'den'], [20, 'dní']]) {
    assert.equal(cs.in(days).unit, `${word} do první jízdy`, `cs ${days}`);
  }
  assert.equal(nb.in(1).unit, 'dag til første tur');
  assert.equal(nb.in(3).unit, 'dager til første tur');
  assert.equal(fi.in(1).unit, 'päivä ensimmäiseen laskuun');
  assert.equal(fi.in(3).unit, 'päivää ensimmäiseen laskuun');
  assert.ok(cs.in(20).msg.includes('<b>2 z 6 týdnů</b>'));
  assert.ok(nb.in(20).msg.includes('<b>2 av 6 uker</b>'));
  assert.ok(fi.in(20).msg.includes('<b>2 kuudesta viikosta</b>'));
  assert.match(cs.line.innerHTML, /Kč/);
  assert.match(nb.line.innerHTML, /\d\s?kr/);
  assert.match(fi.line.innerHTML, /€/);
  delete globalThis.document;
}
// MEN-4732: a pushed search query (agent-ops docs/seo/queue.md `refresh` rows) stays in title, H1 and intro of the built guide
for (const [slug, query] of [
  ['ski-exercises-at-home', 'exercises for skiing'],
  ['snowboard-workout', 'snowboard exercises'],
  ['snowboard-workout', 'snowboard workout'],
  ['squats-for-skiing', 'ski leg workout'],
]) {
  const page = readFileSync(new URL(`../guides/${slug}/index.html`, import.meta.url), 'utf8');
  for (const [part, re] of [['title', /<title>(.*?)<\/title>/s], ['h1', /<h1[^>]*>(.*?)<\/h1>/s], ['intro', /<h1[^>]*>.*?<\/h1>.*?<p class="lede[^"]*">(.*?)<\/p>/s]]) {
    assert.ok(page.match(re)?.[1].toLowerCase().includes(query), `${slug}: "${query}" missing from ${part}`);
  }
}
console.log('selftest ok');
