// Home spotlight + "ยอดนิยม" titles, fetched after page load (kept out of the home HTML: ~60 KB less to parse before first paint).
import { getFeed, spaceApps } from '../lib/feed.js';
import { TYPES } from '../data/site.js';

// The spotlight shuffles 40 stories, not the whole site (was 380 KB, 5 Dec 2026): the 15 newest plus 25 spread evenly
// over everything older, so old reviews still turn up. `titles` stays complete: the "ยอดนิยม" list can name any post.
const pick = (feed) => {
  const old = feed.slice(15), step = Math.max(1, old.length / 25);
  return [...feed.slice(0, 15), ...Array.from({ length: Math.min(25, old.length) }, (_, k) => old[Math.floor(k * step)])];
};

export async function GET() {
  const feed = spaceApps(await getFeed());   // spotlight: app posts at most every 4th
  return new Response(JSON.stringify({
    spot: pick(feed).map((i) => ({ href: i.href, title: i.title, cover: i.cover, kind: TYPES[i.type]?.name ?? '', sub: i.sub ?? '' })),
    titles: Object.fromEntries(feed.map((i) => [i.href, i.title])),
  }), { headers: { 'Content-Type': 'application/json' } });
}
