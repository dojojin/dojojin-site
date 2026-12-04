// Search index for /search/ (5 Dec 2026): fetched when the reader starts typing, so the search page itself stays small.
import { getFeed } from '../lib/feed.js';
import { TYPES, TOPICS, TAGS } from '../data/site.js';

export async function GET() {
  const feed = await getFeed();
  const rows = feed.map((i) => ({
    h: i.href, t: i.title, s: i.sub ?? '', v: i.cover,
    k: [TYPES[i.type]?.name, TOPICS[i.topic]?.name].filter(Boolean).join(' · '),
    g: (i.tags ?? []).map((t) => TAGS[t] ?? t).join(' '),
  }));
  return new Response(JSON.stringify(rows), { headers: { 'Content-Type': 'application/json' } });
}
