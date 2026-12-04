// Paged lists (owner 5 Dec 2026): /news/ held all 290 posts in one 500 KB page. Each list now shows PAGE cards
// and real "/page/N/" links that search engines can follow. pageParams() lists page 1 as `undefined`.
export const PAGE = 24;
export const pageCount = (n) => Math.max(1, Math.ceil(n / PAGE));
export const slice = (items, page) => items.slice((page - 1) * PAGE, page * PAGE);
export const pageParams = (n) => Array.from({ length: pageCount(n) }, (_, k) => (k ? `page/${k + 1}` : undefined));
export const pageOf = (rest) => Number(/(?:^|\/)page\/(\d+)$/.exec(rest ?? '')?.[1] ?? 1);
