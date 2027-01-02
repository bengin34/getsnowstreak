#!/usr/bin/env python3
"""Render the static site from templates/ + i18n/*.json + site.json.

Usage: python3 scripts/build.py
Writes index.html (en), <lang>/index.html, privacy/, support/, impressum/, 404.html,
sitemap.xml, robots.txt and CNAME into the repo root (GitHub Pages serves root).
Guides: every content/<topic>.json becomes /guides/<slug>/ (en) and /<lang>/<guides_path>/<slug>/.
Usage: python3 scripts/build.py --check content/<topic>.json   validates one guide, writes nothing.
Fails on any missing translation key, so a language can never ship half-done.
"""
import html
from html.parser import HTMLParser
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
SITE = json.loads((ROOT / "site.json").read_text())
URL = SITE["url"].rstrip("/")
LANGS = SITE["langs"]
# Smart App Banner affiliate-data takes only the campaign params (pt, ct), not the link's mt
BANNER_DATA = "&".join(p for p in urlsplit(SITE["ios_url"]).query.split("&") if not p.startswith("mt="))
NAMES = {"en": "English", "de": "Deutsch", "fr": "Français", "it": "Italiano", "es": "Español",
         "nl": "Nederlands", "pl": "Polski", "sv": "Svenska",
         "cs": "Čeština", "nb": "Norsk", "fi": "Suomi", "tr": "Türkçe"}
RAW = {"hero_h1"}  # keys whose value is trusted inline HTML

def em(text):
    """Approximate width in em of Barlow Condensed 700, a little generous."""
    return sum(.24 if c in " .,'ilıjI" else .31 if c in "frt" else .68 if c in "mwMW" else .43 for c in text)


def h1_fit(text):
    """Widths the CSS sizes the headline from: one line on desktop, the best two-line split on phones."""
    words = text.split(" ")
    half = min(max(em(" ".join(words[:i])), em(" ".join(words[i:]))) for i in range(1, len(words)))
    return f"--one:{em(text):.2f};--two:{half:.2f}"


def gates(t):
    """The program as a slalom course: 6 weeks x sessions A, B, C. Dates are filled in by site.js."""
    return "".join(
        f'<li class="gate"><i aria-hidden="true"></i><div><b>{html.escape(t["course_week"].replace("{n}", str(week)))}</b>'
        f'<span>{html.escape(t[key])}</span><time></time></div></li>'
        for week in range(1, 7) for key in ("session_a", "session_b", "session_c"))


def home_path(lang):
    return "/" if lang == "en" else f"/{lang}/"


GUIDE_KEYS = ["title", "description", "headline", "lede", "body_html", "faq", "sources"]
BODY_TAGS = {"h2", "h3", "p", "ul", "ol", "li", "strong", "em", "a", "br", "sup",
             "table", "thead", "tbody", "tr", "th", "td", "div"}


def guides_dir(lang, t):
    return f"/guides/" if lang == "en" else f"/{lang}/{t['guides_path']}/"


class BodyCheck(HTMLParser):
    def __init__(self, topics):
        super().__init__()
        self.topics, self.errors, self.text, self.links = topics, [], [], set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag not in BODY_TAGS:
            self.errors.append(f"tag <{tag}> not allowed")
        if "style" in a:
            self.errors.append(f"inline style on <{tag}>")
        if "class" in a and not (tag == "div" and a["class"] == "table-scroll"):
            self.errors.append(f"class on <{tag}> not allowed")
        if tag == "div" and a.get("class") != "table-scroll":
            self.errors.append("<div> only as table-scroll wrapper")
        if tag == "a":
            href = a.get("href") or ""
            if href.startswith("guide:"):
                if href[6:] not in self.topics:
                    self.errors.append(f"unknown guide link {href}")
                self.links.add(href[6:])
            elif href not in ("/", "app") and not href.startswith("https://"):
                self.errors.append(f"bad href {href!r} (use guide:<id>, /, app or https://)")

    def handle_data(self, data):
        self.text.append(data)


def check_guide(path, topics):
    errors, warns = [], []
    try:
        g = json.loads(Path(path).read_text())
    except (OSError, ValueError) as e:
        return [f"cannot read: {e}"], warns
    slugs = g.get("slugs", {})
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(g.get("updated", ""))):
        errors.append("updated must be YYYY-MM-DD")
    # without "published", datePublished follows "updated", so a later bump would rewrite it
    published = g.get("published")
    if published is None:
        if str(g.get("updated", "")) >= "2027-01-01":
            errors.append('published (first publish date) required when updated is 2027 or later')
    elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(published)):
        errors.append("published must be YYYY-MM-DD")
    for lang in LANGS:
        where = f"{lang}:"
        if lang not in g.get("langs", {}) and lang != "en":
            continue
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slugs.get(lang, "")):
            errors.append(f"{where} slug missing or not lowercase ascii-hyphen")
        t = g.get("langs", {}).get(lang)
        if t is None and lang != "en":  # en is required; other languages may be added later
            continue
        if not isinstance(t, dict):
            errors.append(f"{where} language block missing")
            continue
        miss = [k for k in GUIDE_KEYS if not t.get(k)]
        if miss:
            errors.append(f"{where} missing {miss}")
            continue
        if not 30 <= len(t["title"]) <= 65:
            warns.append(f"{where} title {len(t['title'])} chars (aim 50-60)")
        if not 110 <= len(t["description"]) <= 165:
            warns.append(f"{where} description {len(t['description'])} chars (aim 120-160)")
        b = BodyCheck(topics)
        b.feed(t["body_html"])
        errors += [f"{where} {e}" for e in b.errors]
        words = len(" ".join(b.text).split())
        if not 1000 <= words <= 1600:
            warns.append(f"{where} body {words} words (aim 1000-1600)")
        if "guide:ski-fitness-plan" not in t["body_html"] and Path(path).stem != "ski-fitness-plan":
            warns.append(f"{where} no link to hub guide:ski-fitness-plan")
        if 'href="app"' not in t["body_html"]:
            warns.append(f"{where} no app link (href=\"app\")")
        if not 4 <= len(t["faq"]) <= 6 or any(not (f.get("q") and f.get("a")) for f in t["faq"]):
            errors.append(f"{where} faq needs 4-6 items with q and a")
        if len(t["sources"]) < 3 or any(not str(s.get("url", "")).startswith("https://") for s in t["sources"]):
            errors.append(f"{where} needs 3+ sources with https urls")
        cites = {int(n) for n in re.findall(r"<sup>\[(\d+)\]</sup>", t["body_html"])}
        if cites and max(cites) > len(t["sources"]):
            errors.append(f"{where} cites [{max(cites)}] but has {len(t['sources'])} sources")
    return errors, warns


def load_guides():
    topics = {p.stem for p in (ROOT / "content").glob("*.json")}
    guides = []
    for p in sorted((ROOT / "content").glob("*.json")):
        errors, warns = check_guide(p, topics)
        if errors:
            sys.exit(f"ERROR {p.name}: " + "; ".join(errors))
        g = json.loads(p.read_text())
        g["id"] = p.stem
        guides.append(g)
    seen = {}
    for g in guides:
        for lang, slug in g["slugs"].items():
            if (lang, slug) in seen:
                sys.exit(f"ERROR duplicate {lang} slug {slug}: {seen[(lang, slug)]}, {g['id']}")
            seen[(lang, slug)] = g["id"]
    guides.sort(key=lambda g: g["id"] != "ski-fitness-plan")  # hub first
    return guides


def guide_url(g, lang, t):
    return guides_dir(lang, t) + g["slugs"][lang] + "/"


def fill(tpl, values, where):
    def sub(m):
        key = m.group(1)
        if key not in values:
            sys.exit(f"ERROR {where}: missing key '{key}'")
        return str(values[key])
    return re.sub(r"{{\s*([\w.]+)\s*}}", sub, tpl)


ICONS = {  # simpleicons.org (CC0), 24x24
    "YouTube": "M23.498 6.186a3.016 3.016 0 0 0-2.122-2.136C19.505 3.545 12 3.545 12 3.545s-7.505 0-9.377.505A3.017 3.017 0 0 0 .502 6.186C0 8.07 0 12 0 12s0 3.93.502 5.814a3.016 3.016 0 0 0 2.122 2.136c1.871.505 9.376.505 9.376.505s7.505 0 9.377-.505a3.015 3.015 0 0 0 2.122-2.136C24 15.93 24 12 24 12s0-3.93-.502-5.814zM9.545 15.568V8.432L15.818 12l-6.273 3.568z",
    "Instagram": "M7.0301.084c-1.2768.0602-2.1487.264-2.911.5634-.7888.3075-1.4575.72-2.1228 1.3877-.6652.6677-1.075 1.3368-1.3802 2.127-.2954.7638-.4956 1.6365-.552 2.914-.0564 1.2775-.0689 1.6882-.0626 4.947.0062 3.2586.0206 3.6671.0825 4.9473.061 1.2765.264 2.1482.5635 2.9107.308.7889.72 1.4573 1.388 2.1228.6679.6655 1.3365 1.0743 2.1285 1.38.7632.295 1.6361.4961 2.9134.552 1.2773.056 1.6884.069 4.9462.0627 3.2578-.0062 3.668-.0207 4.9478-.0814 1.28-.0607 2.147-.2652 2.9098-.5633.7889-.3086 1.4578-.72 2.1228-1.3881.665-.6682 1.0745-1.3378 1.3795-2.1284.2957-.7632.4966-1.636.552-2.9124.056-1.2809.0692-1.6898.063-4.948-.0063-3.2583-.021-3.6668-.0817-4.9465-.0607-1.2797-.264-2.1487-.5633-2.9117-.3084-.7889-.72-1.4568-1.3876-2.1228C21.2982 1.33 20.628.9208 19.8378.6165 19.074.321 18.2017.1197 16.9244.0645 15.6471.0093 15.236-.005 11.977.0014 8.718.0076 8.31.0215 7.0301.0839m.1402 21.6932c-1.17-.0509-1.8053-.2453-2.2287-.408-.5606-.216-.96-.4771-1.3819-.895-.422-.4178-.6811-.8186-.9-1.378-.1644-.4234-.3624-1.058-.4171-2.228-.0595-1.2645-.072-1.6442-.079-4.848-.007-3.2037.0053-3.583.0607-4.848.05-1.169.2456-1.805.408-2.2282.216-.5613.4762-.96.895-1.3816.4188-.4217.8184-.6814 1.3783-.9003.423-.1651 1.0575-.3614 2.227-.4171 1.2655-.06 1.6447-.072 4.848-.079 3.2033-.007 3.5835.005 4.8495.0608 1.169.0508 1.8053.2445 2.228.408.5608.216.96.4754 1.3816.895.4217.4194.6816.8176.9005 1.3787.1653.4217.3617 1.056.4169 2.2263.0602 1.2655.0739 1.645.0796 4.848.0058 3.203-.0055 3.5834-.061 4.848-.051 1.17-.245 1.8055-.408 2.2294-.216.5604-.4763.96-.8954 1.3814-.419.4215-.8181.6811-1.3783.9-.4224.1649-1.0577.3617-2.2262.4174-1.2656.0595-1.6448.072-4.8493.079-3.2045.007-3.5825-.006-4.848-.0608M16.953 5.5864A1.44 1.44 0 1 0 18.39 4.144a1.44 1.44 0 0 0-1.437 1.4424M5.8385 12.012c.0067 3.4032 2.7706 6.1557 6.173 6.1493 3.4026-.0065 6.157-2.7701 6.1506-6.1733-.0065-3.4032-2.771-6.1565-6.174-6.1498-3.403.0067-6.156 2.771-6.1496 6.1738M8 12.0077a4 4 0 1 1 4.008 3.9921A3.9996 3.9996 0 0 1 8 12.0077",
    "Facebook": "M9.101 23.691v-7.98H6.627v-3.667h2.474v-1.58c0-4.085 1.848-5.978 5.858-5.978.401 0 .955.042 1.468.103a8.68 8.68 0 0 1 1.141.195v3.325a8.623 8.623 0 0 0-.653-.036 26.805 26.805 0 0 0-.733-.009c-.707 0-1.259.096-1.675.309a1.686 1.686 0 0 0-.679.622c-.258.42-.374.995-.374 1.752v1.297h3.919l-.386 2.103-.287 1.564h-3.246v8.245C19.396 23.238 24 18.179 24 12.044c0-6.627-5.373-12-12-12s-12 5.373-12 12c0 5.628 3.874 10.35 9.101 11.647Z",
    "TikTok": "M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z",
    "Google Play": "M22.018 13.298l-3.919 2.218-3.515-3.493 3.543-3.521 3.891 2.202a1.49 1.49 0 0 1 0 2.594zM1.337.924a1.486 1.486 0 0 0-.112.568v21.017c0 .217.045.419.124.6l11.155-11.087L1.337.924zm12.207 10.065l3.258-3.238L3.45.195a1.466 1.466 0 0 0-.946-.179l11.04 10.973zm0 2.067l-11 10.933c.298.036.612-.016.906-.183l13.324-7.54-3.23-3.21z",
}
APPLE = '<svg viewBox="0 0 384 512" aria-hidden="true"><path fill="currentColor" d="M318.7 268.7c-.2-36.7 16.4-64.4 50-84.8-18.8-26.9-47.2-41.7-84.7-44.6-35.5-2.8-74.3 20.7-88.5 20.7-15 0-49.4-19.7-76.4-19.7C63.3 141.2 4 184.8 4 273.5q0 39.3 14.4 81.2c12.8 36.7 59 126.7 107.2 125.2 25.2-.6 43-17.9 75.8-17.9 31.8 0 48.3 17.9 76.4 17.9 48.6-.7 90.4-82.5 102.6-119.3-65.2-30.7-61.7-90-61.7-91.9zm-56.6-164.2c27.3-32.4 24.8-61.9 24-72.5-24.1 1.4-52 16.4-67.9 34.9-17.5 19.8-27.8 44.3-25.6 71.9 26.1 2 49.9-11.4 69.5-34.3z"/></svg>'


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="{ICONS[name]}"/></svg>'


def store_links():
    """Both stores by brand name, for the header and the sticky bar."""
    out = f'<a href="{SITE["ios_url"]}" rel="noopener">{APPLE}App Store</a>'
    if SITE["play_live"]:
        out += f'<a href="{SITE["play_url"]}" rel="noopener">{icon("Google Play")}Google Play</a>'
    return out


# English root only: send visitors to their browser language. A language picked in the menu wins
# (saved by site.js); arriving from another page of this site never redirects.
LANG_REDIRECT = """<script>(() => {
  const langs = %s, alias = { no: "nb", nn: "nb" };
  let want = null;
  try { want = localStorage.getItem("snowstreak-lang"); } catch {}
  if (!want) {
    if (document.referrer.startsWith(location.origin + "/")) return;
    want = navigator.languages.map((l) => l.toLowerCase().split("-")[0]).map((l) => alias[l] || l).find((l) => langs.includes(l));
  }
  if (want && want !== "en" && langs.includes(want)) location.replace("/" + want + "/" + location.search + location.hash);
})();</script>""" % json.dumps(LANGS)


def store_buttons(t):
    out = f'<a class="store" href="{SITE["ios_url"]}" rel="noopener">{APPLE}<span>{html.escape(t["cta_ios"])}</span></a>'
    if SITE["play_live"]:
        out += f'<a class="store" href="{SITE["play_url"]}" rel="noopener">{icon("Google Play")}<span>{html.escape(t["cta_play"])}</span></a>'
    else:
        out += f'<span class="soon">{html.escape(t["android_soon"])}</span>'
    return out


def social_links():
    links = SITE.get("social_links", {})
    if not links:
        return ""
    items = "".join(
        f'<a href="{html.escape(url, quote=True)}" rel="noopener noreferrer" target="_blank" aria-label="{html.escape(name)}">{icon(name)}</a>'
        for name, url in links.items() if url)
    return f'<span class="social-links">{items}</span>'


HOME_GUIDES = ["ski-fitness-plan", "ski-exercises-at-home", "ski-legs-burning", "ski-knee-injury-prevention", "ski-pass-worth-it", "snowboard-workout"]  # shown large on the home page


def guides_block(lang, t, guides, ts):
    if not guides:
        return ""
    link = lambda g: f'<li><a href="{guide_url(g, lang, t)}">{html.escape(g["langs"][lang]["headline"])}</a></li>'
    top = [g for i in HOME_GUIDES for g in guides if g["id"] == i]
    rest = [g for g in guides if g not in top]
    more = (f'<details class="guides-more"><summary>{html.escape(t["guide_more"])} ({len(rest)})</summary>'
            f'<ul>{"".join(map(link, rest))}</ul></details>') if rest else ""
    return (f'<section class="guides-home" id="guides"><div class="wrap">'
            f'<h2>{html.escape(t["home_guides_h2"])}</h2>'
            f'<ul class="guides-top">{"".join(map(link, top))}</ul>{more}'
            f'<p><a class="guides-all" href="{guides_dir(lang, t)}">{html.escape(t["guides_h1"])}</a></p></div></section>')


def guide_chrome(lang, t, ts, canonical, alternates, title, description, main, schema, og_type, tpl):
    """alternates: {lang: path}."""
    v = {k: html.escape(str(t[k])) for k in ("lang", "og_locale", "skip", "lang_label", "foot_tag",
                                             "foot_privacy", "foot_support", "foot_eula", "foot_health", "guides_nav")}
    v.update(
        url=URL, canonical=canonical, home=home_path(lang), ios_url=SITE["ios_url"], banner_data=BANNER_DATA, lang_code=lang.upper(),
        guides_url=guides_dir(lang, t), page_title=html.escape(title), page_description=html.escape(description),
        social_links=social_links(), store_links=store_links(),
        og_type=og_type, main=main, schema=json.dumps(schema, ensure_ascii=False).replace("</", "<\\/"),
        hreflang="\n".join([f'<link rel="alternate" hreflang="{l}" href="{URL}{p}" />' for l, p in alternates.items()]
                           + [f'<link rel="alternate" hreflang="x-default" href="{URL}{alternates["en"]}" />']),
        lang_menu="".join(f'<li><a href="{p}" hreflang="{l}" lang="{l}"' + (' aria-current="page"' if l == lang else "")
                          + f'>{NAMES[l]}</a></li>' for l, p in alternates.items()),
    )
    return fill(tpl, v, f"guide/{lang}")


def crumbs(items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": URL + p} for i, (n, p) in enumerate(items)]}


def build_guide(g, lang, ts, guides, tpl):
    t, c = ts[lang], g["langs"][lang]
    path = guide_url(g, lang, t)
    resolve = {"app": SITE["ios_url"], "/": home_path(lang)}
    body = re.sub(r'href="(guide:[\w-]+|app|/)"', lambda m: 'href="%s"' % (
        guide_url(next(x for x in guides if x["id"] == m.group(1)[6:]), lang, t)
        if m.group(1).startswith("guide:") else resolve[m.group(1)]), c["body_html"])
    body = body.replace('href="https://', 'rel="noopener" href="https://')
    faq = "".join(f'<details><summary>{html.escape(f["q"])}</summary><p>{html.escape(f["a"])}</p></details>' for f in c["faq"])
    sources = "".join(f'<li>{html.escape(s["label"])} <a href="{html.escape(s["url"])}" rel="noopener">{html.escape(s["url"].split("/")[2])}</a></li>'
                      for s in c["sources"])
    more = "".join(f'<li><a href="{guide_url(x, lang, t)}">{html.escape(x["langs"][lang]["headline"])}</a></li>'
                   for x in guides if x is not g)
    main = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{home_path(lang)}">{html.escape(t["crumb_home"])}</a> / '
            f'<a href="{guides_dir(lang, t)}">{html.escape(t["guides_nav"])}</a></nav>'
            f'<article><h1>{html.escape(c["headline"])}</h1><p class="lede">{html.escape(c["lede"])}</p>'
            f'<p class="updated">{html.escape(t["guide_updated"])}: <time datetime="{g["updated"]}">{g["updated"]}</time></p>'
            f'{body}'
            f'<aside class="guide-cta"><h2>{html.escape(t["guide_cta_h"])}</h2><p>{html.escape(t["guide_cta_p"])}</p>'
            f'<div class="stores">{store_buttons(t)}</div></aside>'
            f'<section class="faq"><h2>{html.escape(t["faq_h2"])}</h2>{faq}</section>'
            f'<section class="sources"><h2>{html.escape(t["guide_sources"])}</h2><ol>{sources}</ol></section></article>'
            + (f'<nav class="more" aria-label="{html.escape(t["guide_more"])}"><h2>{html.escape(t["guide_more"])}</h2><ul>{more}</ul></nav>' if more else ""))
    schema = [
        {"@context": "https://schema.org", "@type": "Article", "headline": c["headline"], "description": c["description"],
         "inLanguage": lang, "datePublished": g.get("published", g["updated"]), "dateModified": g["updated"],
         "mainEntityOfPage": URL + path, "image": f"{URL}/assets/img/og.png",
         "author": {"@type": "Organization", "name": "SnowStreak", "url": URL + "/"},
         "publisher": {"@type": "Organization", "name": "Mendi Tekstilwaren"}},
        crumbs([(t["crumb_home"], home_path(lang)), (t["guides_nav"], guides_dir(lang, t)), (c["headline"], path)]),
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}} for f in c["faq"]]},
    ]
    alternates = {l: guide_url(g, l, ts[l]) for l in LANGS if l in g["langs"]}
    return path, guide_chrome(lang, t, ts, URL + path, alternates, c["title"], c["description"], main, schema, "article", tpl)


def build_guides_index(lang, ts, guides, tpl):
    t = ts[lang]
    path = guides_dir(lang, t)
    items = "".join(f'<li><a href="{guide_url(g, lang, t)}"><b>{html.escape(g["langs"][lang]["headline"])}</b>'
                    f'<span>{html.escape(g["langs"][lang]["description"])}</span></a></li>' for g in guides)
    main = f'<h1>{html.escape(t["guides_h1"])}</h1><p class="lede">{html.escape(t["guides_lede"])}</p><ul class="cards">{items}</ul>'
    schema = [crumbs([(t["crumb_home"], home_path(lang)), (t["guides_nav"], path)])]
    alternates = {l: guides_dir(l, ts[l]) for l in LANGS if any(l in g["langs"] for g in guides)}
    return path, guide_chrome(lang, t, ts, URL + path, alternates, t["guides_title"], t["guides_description"], main, schema, "website", tpl)


def build_home(lang, t, tpl, block=""):
    v = {k: (val if k in RAW else html.escape(str(val))) for k, val in t.items() if not isinstance(val, (list, dict))}
    canonical = URL + home_path(lang)
    v.update(
        url=URL, canonical=canonical, home=home_path(lang), ios_url=SITE["ios_url"], banner_data=BANNER_DATA,
        social_links=social_links(), store_links=store_links(),
        # languages without their own captures yet fall back to the en screens
        screens=f"/assets/img/screens/{lang}" if lang != "en" and (ROOT / f"assets/img/screens/{lang}").is_dir() else "/assets/img/screens",
        lang_code=lang.upper(), guides_block=block, gates=gates(t), lang_redirect=LANG_REDIRECT if lang == "en" else "", h1_fit=h1_fit(re.sub(r"<[^>]+>", "", t["hero_h1"])), store_buttons=store_buttons(t),
        hreflang="\n".join([f'<link rel="alternate" hreflang="{l}" href="{URL}{home_path(l)}" />' for l in LANGS]
                           + [f'<link rel="alternate" hreflang="x-default" href="{URL}/" />']),
        lang_menu="".join(f'<li><a href="{home_path(l)}" hreflang="{l}" lang="{l}"'
                          + (' aria-current="page"' if l == lang else "") + f'>{NAMES[l]}</a></li>' for l in LANGS),
        free_list="".join(f"<li>{html.escape(i)}</li>" for i in t["free_items"]),
        premium_list="".join(f"<li>{html.escape(i)}</li>" for i in t["premium_items"]),
        faq_html="".join(f'<details name="faq"><summary>{html.escape(f["q"])}</summary><p>{html.escape(f["a"])}</p></details>'
                         for f in t["faq"]),
        js_json=json.dumps({**t["js"], "lang": lang, "currency": t["currency"]}, ensure_ascii=False).replace("</", "<\\/"),
    )
    schema = [
        {"@context": "https://schema.org", "@type": "MobileApplication", "name": "SnowStreak",
         "operatingSystem": "iOS, Android", "applicationCategory": "HealthApplication", "url": canonical,
         "description": t["description"], "image": f"{URL}/assets/img/icon-192.png",
         "installUrl": [SITE["ios_url"], SITE["play_url"]] if SITE["play_live"] else SITE["ios_url"], "inLanguage": lang,
         "sameAs": [u for u in SITE["social_links"].values() if "/share/" not in u],
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
         "publisher": {"@type": "Organization", "name": "Mendi Tekstilwaren"}},
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang, "mainEntity": [
            {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
            for f in t["faq"]]},
    ]
    v["schema"] = json.dumps(schema, ensure_ascii=False).replace("</", "<\\/")
    return fill(tpl, v, f"home/{lang}")


def write(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


def main():
    if sys.argv[1:2] == ["--check"]:
        topics = {p.stem for p in (ROOT / "content").glob("*.json")}
        bad = False
        for f in sys.argv[2:]:
            errors, warns = check_guide(f, topics | {Path(f).stem})
            for e in errors:
                print(f"ERROR {f}: {e}")
            for w in warns:
                print(f"WARN  {f}: {w}")
            bad |= bool(errors)
            if not errors:
                print(f"ok    {f} ({len(warns)} warnings)")
        sys.exit(1 if bad else 0)
    guides = load_guides()
    guide_tpl = (ROOT / "templates/guide.html").read_text()
    home_tpl = (ROOT / "templates/home.html").read_text()
    page_tpl = (ROOT / "templates/page.html").read_text()
    en = json.loads((ROOT / "i18n/en.json").read_text())
    urls = {}  # url -> lastmod (None = omit: no real change date)
    ts = {}
    for lang in LANGS:
        t = ts[lang] = json.loads((ROOT / f"i18n/{lang}.json").read_text())
        missing = set(en) - set(t)
        if missing:
            sys.exit(f"ERROR i18n/{lang}.json missing: {sorted(missing)}")
    for lang in LANGS:  # guide dirs are fully generated; wipe so renamed slugs leave no stale pages
        shutil.rmtree(ROOT / guides_dir(lang, ts[lang]).strip("/"), ignore_errors=True)
    for lang in LANGS:
        write(f"{home_path(lang).strip('/')}/index.html".lstrip("/"),
              build_home(lang, ts[lang], home_tpl, guides_block(lang, ts[lang], [g for g in guides if lang in g["langs"]], ts)))
        gl = [g for g in guides if lang in g["langs"]]
        newest = max((g["updated"] for g in gl), default=None)
        urls[URL + home_path(lang)] = newest
        if gl:
            pages = [build_guides_index(lang, ts, gl, guide_tpl)] + [build_guide(g, lang, ts, gl, guide_tpl) for g in gl]
            for (path, text), mod in zip(pages, [newest] + [g["updated"] for g in gl]):
                write(path.strip("/") + "/index.html", text)
                urls[URL + path] = mod

    pages = {
        "privacy": ("Privacy policy", "How SnowStreak handles your data: no account, no ads, no location tracking. Your training and ski days stay on your device."),
        "support": ("Support", "Get help with SnowStreak: contact, restoring purchases, cancelling the yearly plan, refunds and moving to a new phone."),
        "terms": ("Terms of use", "SnowStreak terms of use: what is free, the yearly Season Pass and Lifetime purchase, renewal and cancellation, and training safety."),
        "impressum": ("Impressum", "Impressum (legal notice) for SnowStreak: publisher, address and contact details under § 5 DDG."),
    }
    for slug, (title, desc) in pages.items():
        body = fill((ROOT / f"templates/pages/{slug}.html").read_text(), SITE, slug)
        write(f"{slug}/index.html", fill(page_tpl, {"title": title, "description": desc, "canonical": f"{URL}/{slug}/",
                                                     "social_links": social_links(), "store_links": store_links(),
                                                     "ios_url": SITE["ios_url"], "url": URL, "body": body}, slug))
        urls[f"{URL}/{slug}/"] = None

    write("404.html", fill(page_tpl, {"title": "Page not found", "description": "This page does not exist.",
                                      "canonical": URL + "/", "ios_url": SITE["ios_url"], "url": URL,
                                      "social_links": social_links(), "store_links": store_links(),
                                      "body": '<h1>Off piste.</h1><p>This page does not exist. <a href="/">Back to the start</a>.</p>'}, "404"))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc>" + (f"<lastmod>{m}</lastmod>" if m else "") + "</url>\n" for u, m in urls.items())
          + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {URL}/sitemap.xml\n")
    write("CNAME", URL.split("://", 1)[1] + "\n")
    print(f"built {len(urls)} pages for {URL}")


if __name__ == "__main__":
    main()
