# Brief: research + draft one news post (step 3–4 of the news workflow)

Use this brief as it is for any agent (Claude, Codex, Antigravity). Give the agent: the story, a slug, and the starting links from the digest.

Repo: /home/vigil-central/dojojin-site. Work in place. Do NOT enter a worktree, commit, push, or run `npm run build`.
The owner picked this story from the morning digest. You research it, verify it, and write the draft. A separate
copywriter will polish the Thai afterwards, and a separate step makes the cover image, so do neither of those.

## Read first (required)
1. docs/editorial-standard.md — all of it. Sections 0, 2, 3, 4 and 4.1 are rules that must not be broken.
2. docs/news-writing-guide.md — page markup, HTML blocks (news-stat, news-card, table-frame, timeline, split), frontmatter.
3. Two finished posts as models for structure and length:
   src/content/posts/news/nvidia-halts-ai-chip-exports-thailand-asean.mdx and
   src/content/posts/news/1password-github-employee-breach-2026.mdx

## Research
- Helper: `python3 -I scripts/content/fetch_grep.py <url> <regex> [<regex>...]` fetches a page and prints the text around each match.
  Use WebSearch / WebFetch too if you have them. A fact counts only if you opened the page yourself; search snippets do not count.
- Never put the owner's name or email in any request or User-Agent.
- Find the PRIMARY source first (the company's or agency's own statement, advisory, press release, release notes, court/DOJ page).
- Source rule: the story needs the official source, or 2+ independent outlets. Outlets repeating one outlet count as one.
  Outlets relaying one company's launch material or press release are ONE origin (the company): name it, do not write
  that the outlets "agree", and keep the release's own strength (do not soften "official price" to "reported price").
  The owner picked this story, so do NOT drop it for having one source (owner rule, 27 Nov 2026). Search for support in
  this order: the subject's own statement/advisory/release notes/filing → a second outlet with its own reporting → the
  primary evidence the outlet used (benchmark listing, patent, certification database, commit, video, transcript) →
  background facts that bear on it. If it is still one origin after a real search, write it honestly: title starts with
  "[ข่าวลือ]" or "มีรายงานว่า…", the lead names the single origin, one block says what is confirmed / not confirmed /
  what is not confirmed yet, written about the claim ("XPENG Thailand ยังไม่ได้ประกาศเรื่องนี้"), never about
  your search ("ค้นหาแล้วไม่พบ", "ตรวจ 28 พ.ย.": the gate fails on these), and the supporting background has its own section and sources. Report it as
  "SINGLE ORIGIN: <who>" so the lead agent can list it in `scripts/content/source-exceptions.txt` and in followups.
- Check Thai impact: is Thailand / Thai users mentioned anywhere? If nothing found, the post says so plainly.
- Write `_sources/posts/news/<slug>/facts.md` (mkdir -p): one line per fact: fact | URL | short quote copied from that page.
  Every number, date, name and quote in the post must have a line there.
  - **Keep the qualifier on the same line, in the fact and in the quote**: "up to", "with the optional battery", "in some
    models", "reportedly", "expected", "beta", "unofficial / fan project", "fixed on <date>". A number without the
    condition the page attaches to it is a wrong fact (Dell 14S: "21 h" was only for the optional battery).
  - Each URL's date = the page's own publish date (not the day you read it).
  - Thai-context lines (sold in Thailand, Thai price, Thai users affected) need a Thai or official Thai page, like any fact.
- **Write only what facts.md holds.** No bridge sentences that add a fact ("รุ่นเริ่มต้นคือแรม 8GB", "ขายในไทยแล้ว").
  If a sentence needs a fact you do not have, cut the sentence.
- **Before the Thai-impact section** grep facts.md and your sources for ไทย / Thailand / ASEAN / overseas / export: anything found
  goes in. A number built on a different baseline than the Thai spec of the same model gets one sentence explaining it.
- **Tense follows the source**: a plan is "มีแผน/เตรียม/จะ", never written as done (title, headings, cards, cover).
- Write in the owner's voice from the start: rules 4.1 ข้อ 20–26 (caveat at most twice, no "ต้องแยก…ออกจาก"/"ไม่ควรถือว่า",
  no rebuttal of claims nobody made, your own reading starts with "ผมว่า", "ยืนยัน" only for independent confirmation).
- **Say what kind of thing it is in the title and lead**, not only in the body: fan project / unofficial / needs your own
  copy / rumour / the company's own claim / beta. "ยืนยันแล้ว" only for what an independent party confirmed.

## Write `src/content/posts/news/<slug>.mdx`
- Frontmatter exactly like the model posts: title, topic, type: news, tags (ONLY tags already in TAGS in src/data/site.js;
  do not edit site.js; if a needed tag is missing, list it in your report), date (now, with +07:00), section
  (security / tech / app / auto as fits), sourceName, sourceUrl (a real article URL you opened), description, kicker, lead,
  meta, cover: "/media/posts/news/<slug>/cover.jpg", coverAlt.
- Body 350–700 Thai words. Sections with `<section class="section">` and `<div class="prose">` as in the models.
  Suggested flow: เกิดอะไรขึ้น → รายละเอียด/ตัวเลข (stat cards or a table, HTML not images) → กระทบคนไทยแค่ไหน /
  ต้องทำอะไร → `## แหล่งข้อมูล` (class "section sources") → `## ที่มาของภาพ` with the single line "- ภาพปก: by dojojin.tech".
- Incident stories (attack, breach): short summary → timeline in Thai time where the source gives times → what was affected →
  Thai impact → cause as the organisation states it → what readers should do.
- Voice: the owner's. Simple Thai, "ผม", "ครับ", short sentences, point first. No emoji. No press-release phrasing.
  Never invent the owner's experience ("ผมลองแล้ว", "ผมยังไม่ได้ลอง"). No process talk ("ผมเปิดหน้านี้ไม่ได้", "403").
  Attribute claims ("X รายงานว่า", "ตามประกาศของ Y"); keep rumours and unconfirmed points labelled.
  Years in พ.ศ. English quotes get a Thai translation right after. Full names of people on first mention.
  Gloss technical terms on first use.
- Do not mention AI tools as the maker of text or images anywhere.
- The Write/Edit tools may be refused in this checkout: if so, write files with Bash (python3 or a heredoc).
- After writing: `python3 scripts/content/check-splits.py src/content/posts/news/<slug>.mdx` must print OK.

## Cover brief (you do not make the image)
Write `_sources/posts/news/<slug>/cover-brief.md` for cover layout A (docs/briefs/images.md): the subject's real brand
(name, official logo page or file URL you found, brand colour as hex), a 2-line Thai headline, ONE fact of the story,
whether it is a product story (and where the maker's official product images are), and what scene fits if no real photo
exists (no faces or hands, no device or car that could be taken for the brand's model). No badges or chips.
All cover text must match the article exactly.

## Final message (plain text, no file)
VERDICT (drafted / drafted, SINGLE ORIGIN: <who>), the sources you opened (URL + what each confirmed), what you could not verify,
any tag you needed that is missing from TAGS, and anything in the digest line that turned out to be wrong.
