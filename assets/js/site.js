// Pure math first (tested by scripts/selftest.mjs), DOM wiring below.
const DAY = 86400000;
export const PROGRAM_WEEKS = 6;

export function daysUntil(target, today) {
  return Math.round((Date.UTC(target.getFullYear(), target.getMonth(), target.getDate()) -
    Date.UTC(today.getFullYear(), today.getMonth(), today.getDate())) / DAY);
}

// Before the season: mid-December. From a week before that until April: a trip six weeks out, so the full program still fits.
export function defaultFirstDay(today) {
  const y = today.getFullYear(), d = new Date(y, 11, 13);
  if (today.getMonth() < 3 || daysUntil(d, today) < 7) return new Date(y, today.getMonth(), today.getDate() + PROGRAM_WEEKS * 7);
  return d;
}

// 18 suggested dates (every other day, three a week). Starts six weeks before the first ski day, or today
// if there is less time; sessions that no longer fit are null.
export function sessionDates(first, today) {
  const days = daysUntil(first, today), lead = Math.max(0, days - PROGRAM_WEEKS * 7);
  return Array.from({ length: PROGRAM_WEEKS * 3 }, (_, i) => {
    const offset = lead + Math.floor(i / 3) * 7 + (i % 3) * 2;
    return offset < days ? new Date(today.getFullYear(), today.getMonth(), today.getDate() + offset) : null;
  });
}

export function passMath(pass, ticket, days) {
  if (!(pass > 0 && ticket > 0 && days > 0)) return null;
  const even = Math.ceil(pass / ticket);
  return { even, cost: pass / days, diff: days * ticket - pass, more: Math.max(0, even - days) };
}

// Slalom line: x (0-100) at y, in units of one gate. Apexes sit at y = i + 0.5, first one left.
export const slalomX = (y) => 50 - 13 * Math.sin(Math.PI * y);

// Flat riders facing right; colours from the app palette.
const RIDERS = {
  ski: `<svg viewBox="0 0 64 64" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M3 51 Q30 55 58 54 q4 0 5-3" stroke="#7fb4ff" stroke-width="3"/>
    <path d="M7 47 Q32 51 57 50 q4 0 5-3" stroke="#7fb4ff" stroke-width="3"/>
    <path d="M45 30 L30 52" stroke="#c7daf4" stroke-width="1.6"/>
    <path d="M28 34 L35 42 L31 50 M30 34 L39 41 L37 49" stroke="#1b2a55" stroke-width="6"/>
    <path d="M29 34 L37 21" stroke="#ff8a3d" stroke-width="10"/>
    <path d="M37 23 L46 30" stroke="#ff8a3d" stroke-width="5"/>
    <circle cx="42" cy="14" r="6" fill="#f2f6fb"/><path d="M42 13 h6" stroke="#7fe0f5" stroke-width="3"/>
  </svg>`,
  board: `<svg viewBox="0 0 64 64" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path d="M6 52 Q32 57 58 52" stroke="#ff8a3d" stroke-width="5"/>
    <path d="M22 50 L20 41 L32 36 L42 41 L42 50" stroke="#1b2a55" stroke-width="6"/>
    <path d="M32 36 L32 22" stroke="#7fb4ff" stroke-width="10"/>
    <path d="M30 24 L18 30 M34 24 L46 21" stroke="#7fb4ff" stroke-width="5"/>
    <circle cx="33" cy="14" r="6" fill="#f2f6fb"/><path d="M34 13 h6" stroke="#7fe0f5" stroke-width="3"/>
  </svg>`,
};

if (typeof document !== 'undefined') {
  const data = document.getElementById('i18n'); // home only; guide pages have none
  const t = data ? JSON.parse(data.textContent) : {};
  const fmt = (s, o) => s.replace(/\{(\w+)\}/g, (_, k) => o[k]);
  const today = new Date();

  // Countdown to the first ski day
  const input = document.getElementById('first-day');
  const gates = [...document.querySelectorAll('.gate')];
  if (input) {
    const iso = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
    input.value = iso(defaultFirstDay(today));
    const unit = document.querySelector('.count-num span'), units = unit.textContent;
    const render = () => {
      const [y, m, d] = input.value.split('-').map(Number);
      const days = y ? daysUntil(new Date(y, m - 1, d), today) : NaN;
      const msg = document.getElementById('count-msg');
      const dates = days >= 0 ? sessionDates(new Date(y, m - 1, d), today) : [];
      gates.forEach((g, i) => {
        g.querySelector('time').textContent = dates[i]?.toLocaleDateString(t.lang, { weekday: 'short', day: 'numeric', month: 'short' }) ?? '';
        g.classList.toggle('off', !dates[i]);
      });
      document.getElementById('count-days').textContent = Number.isFinite(days) && days >= 0 ? days : '–';
      unit.textContent = (days === 1 && t.unit_one) || (days >= 2 && days <= 4 && t.unit_few) || units; // unit_few: cs 2–4
      if (!Number.isFinite(days)) msg.textContent = '';
      else if (days < 0) msg.innerHTML = t.past;
      else if (days >= PROGRAM_WEEKS * 7) {
        const start = new Date(y, m - 1, d - PROGRAM_WEEKS * 7);
        msg.innerHTML = fmt(t.ok, { date: start.toLocaleDateString(t.lang, { day: 'numeric', month: 'long' }) });
      } else if (days >= 7) msg.innerHTML = fmt(t.late, { weeks: Math.floor(days / 7) });
      else msg.innerHTML = t.now;
    };
    input.addEventListener('input', render);
    document.getElementById('count')?.addEventListener('submit', (e) => e.preventDefault());
    render();
  }

  // Season pass break-even
  const calc = document.getElementById('calc');
  const bars = document.getElementById('c-bars');
  if (calc) {
    const money = new Intl.NumberFormat(t.lang, { style: 'currency', currency: t.currency, maximumFractionDigits: 0 });
    const num = (id) => parseFloat(document.getElementById(id).value);
    const render = () => {
      const days = Math.round(num('c-days'));
      const r = passMath(num('c-pass'), num('c-ticket'), days);
      const even = document.getElementById('c-even');
      const line = document.getElementById('c-line');
      if (!r) { even.innerHTML = t.bad; line.textContent = ''; if (bars) bars.innerHTML = ''; return; }
      even.innerHTML = fmt(t.even, { n: r.even });
      line.innerHTML = r.diff >= 0
        ? fmt(t.saved, { days, cost: money.format(r.cost), saved: money.format(r.diff) })
        : fmt(t.short, { days, cost: money.format(r.cost), extra: money.format(-r.diff), more: r.more });
      if (!bars) return;
      // One bar per ski day: what a day has cost you by then. Blue once the pass beats day tickets.
      const n = Math.min(40, Math.max(20, days, r.even + 3));
      bars.innerHTML = Array.from({ length: n }, (_, i) => {
        const day = i + 1;
        return `<button type="button" tabindex="-1" data-day="${day}" class="${day >= r.even ? 'paid' : ''}${day === days ? ' now' : ''}" style="--h:${100 / day}%">${day === days ? `<b>${money.format(r.cost)}</b>` : ''}</button>`;
      }).join('');
    };
    calc.addEventListener('input', render);
    calc.addEventListener('submit', (e) => e.preventDefault());
    bars?.addEventListener('click', (e) => {
      const day = e.target.closest('button')?.dataset.day;
      if (day) { document.getElementById('c-days').value = day; render(); }
    });
    render();
  }

  const still = typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;

  // Hero film: only fetched when motion and data allow; the poster photo is the CSS background
  const film = document.querySelector('.hero-film');
  if (film && !still && !navigator.connection?.saveData) {
    film.src = matchMedia('(max-width: 700px)').matches ? film.dataset.tall : film.dataset.wide;
    film.addEventListener('playing', () => film.classList.add('on'), { once: true });
    new IntersectionObserver(([e]) => { if (e.isIntersecting) film.play().catch(() => {}); else film.pause(); }).observe(film);
  }

  // The sticky store bar waits until the hero's own buttons are gone
  const sticky = document.getElementById('sticky'), hero = document.querySelector('.hero .stores');
  if (sticky && hero) new IntersectionObserver(([e]) => sticky.classList.toggle('away', e.isIntersecting)).observe(hero);

  // The slope: the rider carves down as you scroll and knocks each gate
  const slope = document.getElementById('slope');
  if (slope) {
    const KEY = 'snowstreak-ride';
    const line = Array.from({ length: gates.length * 12 + 1 }, (_, i) => `${slalomX(i / 12).toFixed(2)},${(i / 12).toFixed(3)}`).join(' ');
    const svg = (cls) => `<svg class="${cls}" viewBox="0 0 100 ${gates.length}" preserveAspectRatio="none" aria-hidden="true"><polyline points="${line}"/></svg>`;
    slope.insertAdjacentHTML('afterbegin', `${svg('track')}${svg('track carved')}<div class="rider" aria-hidden="true"></div>`);
    const carved = slope.querySelector('.carved'), rider = slope.querySelector('.rider');
    const ride = (kind) => { rider.innerHTML = RIDERS[kind] || RIDERS.ski; };
    let kind = 'ski', raf = 0;
    try { kind = localStorage.getItem(KEY) || kind; } catch {}
    ride(kind);
    for (const r of document.querySelectorAll('[name="ride"]')) {
      r.checked = r.value === kind;
      r.addEventListener('change', () => { ride(r.value); try { localStorage.setItem(KEY, r.value); } catch {} });
    }
    const place = () => {
      raf = 0;
      const box = slope.getBoundingClientRect(), n = gates.length;
      const y = still ? n : Math.min(n, Math.max(0.45, ((innerHeight * 0.62 - box.top) / box.height) * n));
      const dx = ((slalomX(y + 0.02) - slalomX(y - 0.02)) / 100) * box.width, dy = (0.04 / n) * box.height;
      const tilt = Math.max(-24, Math.min(24, (Math.atan2(dy, Math.abs(dx) || 1e-3) * 180) / Math.PI - 55));
      rider.style.transform = `translate(${(slalomX(y) / 100) * box.width}px, ${(y / n) * box.height}px) scaleX(${dx < 0 ? -1 : 1}) rotate(${tilt}deg)`;
      carved.style.clipPath = `inset(0 0 ${100 - (y / n) * 100}% 0)`;
      gates.forEach((g, i) => g.classList.toggle('done', y > i + 0.5));
    };
    const queue = () => { if (!raf) raf = requestAnimationFrame(place); };
    addEventListener('scroll', queue, { passive: true });
    addEventListener('resize', queue);
    place();
  }

  // Entrances: only what is still below the fold gets hidden, so nothing depends on the script to be readable
  if (!still && document.body?.classList.contains('home')) {
    const seen = new IntersectionObserver((es) => es.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.remove('wait'); seen.unobserve(e.target); }
    }), { rootMargin: '0px 0px 4% 0px' });
    for (const el of document.querySelectorAll('main h2, main .lede, .shot, .facts > div, .plan, .faq details, .guides-top li, .flip-photo, .final .stores, .wordmark')) {
      if (el.getBoundingClientRect().top < innerHeight) continue;
      el.style.setProperty('--i', [...el.parentElement.children].indexOf(el) % 5);
      el.classList.add('rise', 'wait');
      seen.observe(el);
    }
  }

  // Android visitors get the Play link in the header and sticky bar
  const play = document.querySelector('.store[href^="https://play.google.com/"]');
  if (play && /android/i.test(navigator.userAgent)) {
    for (const a of document.querySelectorAll('.top-cta, .sticky-cta a')) { a.href = play.href; a.textContent = play.textContent; }
  }

  // Close the language menu on outside click
  const langs = document.querySelector('.langs');
  if (langs) document.addEventListener('click', (e) => { if (!langs.contains(e.target)) langs.open = false; });
}
