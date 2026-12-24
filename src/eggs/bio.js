// Hidden biography: a full-screen dialog over the home page. No route, so the address bar never changes.
import html from './bio.html?raw';
import css from './bio.css?inline';
const img = import.meta.glob('./bio-img/*.webp', { eager: true, query: '?url', import: 'default' });

export async function open() {
  // The site faces are font-display: optional and never swap in late, so load the same files under another name.
  const range = { thai: 'U+02D7,U+0303,U+0331,U+0E01-0E5B,U+200C-200D,U+25CC', latin: 'U+0000-00FF,U+2000-206F,U+2190-2193,U+FEFF' };
  await Promise.allSettled(['400', '700'].flatMap((weight) => Object.entries(range).map(async ([set, unicodeRange]) => {
    document.fonts.add(await new FontFace('Bio Plex', `url(/fonts/ibm-plex-sans-thai-${weight}-${set}.woff2)`, { weight, unicodeRange }).load());
  })));
  if (document.querySelector('[data-bio]')) return;
  const host = document.createElement('div');
  host.dataset.bio = '';
  const root = host.attachShadow({ mode: 'open' });
  const body = html.replace(/<img src="@img\/([\w-]+)"/g, (_, n) => `<img loading="lazy" src="${img[`./bio-img/${n}.webp`]}"`);
  root.innerHTML = `<style>${css}</style><dialog class="page" tabindex="-1" lang="th" aria-label="ประวัติ ประกาศิต โรจนวิภาต">${body}</dialog><dialog class="zoom" aria-label="ภาพขยาย"><img alt=""></dialog>`;
  document.body.append(host);
  const $ = (s) => root.querySelector(s), $$ = (s) => [...root.querySelectorAll(s)];
  const page = $('.page'), zoom = $('.zoom');

  // source index = every footer link once, ordered by its number
  const byNo = new Map();
  $$('footer a').forEach((a) => { const n = a.querySelector('small').textContent; if (!byNo.has(n)) byNo.set(n, a.cloneNode(true)); });
  const items = [...byNo.keys()].sort().map((n) => byNo.get(n));
  $('#sources').append(...items);
  const q = $('input');
  q.oninput = () => {
    const k = q.value.trim().toLowerCase();
    items.forEach((a) => (a.style.display = (a.textContent + ' ' + a.href).toLowerCase().includes(k) ? '' : 'none'));
    $('output').textContent = `พบ ${items.filter((a) => !a.style.display).length} จาก ${items.length} แหล่ง`;
  };
  q.oninput();

  const links = $$('nav a'), secs = links.map((a) => $(a.getAttribute('href')));
  const mark = () => { const i = Math.max(0, secs.findLastIndex((s) => s.getBoundingClientRect().top < 170)); links.forEach((a, j) => a.classList.toggle('on', i === j)); };
  page.addEventListener('scroll', mark, { passive: true });

  page.addEventListener('click', (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (a) { e.preventDefault(); a.hash === '#top' ? page.scrollTo(0, 0) : $(a.hash).scrollIntoView(); }
    else if (e.target.closest('[data-close]')) page.close();
    else if (e.target.matches('figure img')) { const z = zoom.firstChild; z.src = e.target.src; z.alt = e.target.alt; zoom.showModal(); }
  });
  zoom.onclick = () => zoom.close();

  // same URL in history, so Back closes the page instead of leaving the site
  const back = () => page.close();
  history.pushState({ bio: 1 }, '');
  addEventListener('popstate', back);
  page.addEventListener('close', () => {
    removeEventListener('popstate', back);
    document.documentElement.style.overflow = '';
    host.remove();
    if (history.state?.bio) history.back();
  });
  document.documentElement.style.overflow = 'hidden';
  page.showModal();
  page.focus({ preventScroll: true });
  page.scrollTop = 0;
  mark();
  window.countView?.('about-dojo').then((n) => { if (n) { $('.views b').textContent = Number(n).toLocaleString('th-TH'); $('.views').style.visibility = 'visible'; } });
}
