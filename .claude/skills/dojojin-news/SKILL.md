---
name: dojojin-news
description: Use for any news work on dojojin.tech (/news/) — the owner says "สรุปข่าว", "ข่าวรอบเช้า/บ่าย", picks numbers from the digest ("1,2,9"), or asks to write, fix, re-check or illustrate a news post. Applies to every agent (Claude Code, Codex, Antigravity/agy).
---

# dojojin.tech news: from the digest to a published post

**A post is finished only when `python3 scripts/content/check-post.py <slug>` prints PASS.** Paste that output in your report.
Do not say "เสร็จแล้ว" without it. Rules live in `docs/editorial-standard.md` (read sections 0, 2, 4, 4.1, 4.2, 5 once per session; 4.2 is how the owner wants fixes done and reported).
Start a NEW conversation for each news round; habits from an old conversation (Canva templates, direct image tools) are not the method.

## Step 0: can this session do the job?

Run `scripts/content/preflight.sh` before anything else and paste its output. **Any FAIL = stop and tell the owner which
steps this session cannot do.** Never write "verified" for a page you could not open, and never skip the browser check silently.

- **Codex / ChatGPT:** the default sandbox has no network and cannot start Chromium (tested 28 Nov 2026: curl exit 6,
  Chromium "Operation not permitted", `~/news-digest/` read-only). News work needs a session the owner started with
  network and full access for this repo. Use your built-in web/search tool only if it really opens the page.
  Images: inside Codex use your own image tool for the text-free background, ONE image at a time, and wait at least
  25 s between images (do not nest `codex exec` through `gen_image.sh`); everything else in step 6 is the same.
  Steps 5 and 7b need separate agents: spawn a sub-agent for each and give it only the brief and the slugs.
- **Antigravity (agy):** new conversation. Step 7b: spawn a separate agent (or ask the owner to run it in Codex/Claude) with `docs/briefs/fact-review.md`; it writes `review-7b.md` with `reviewer:` different from `writer: agy`. Images: run `scripts/content/gen_image.sh` from the terminal; it makes the image with agy and falls back to ChatGPT (owner, 29 Dec 2026). Do not call the image tool outside the script: the script holds the cooldown and the no-text rule.
- **Claude Code:** images through `scripts/content/gen_image.sh` as well.

## Steps (do them in order; do not skip or merge)

| # | Step | How |
|---|---|---|
| 1 | **Get the list** | Read the newest `~/news-digest/YYYY-MM-DD-HHMM.md`. A script already found, filtered, grouped and counted sources (cron 08:20 / 16:20). **Do not search for news yourself.** No file for this round or `last-error.log` not empty → say so; rerun with `~/news-digest/run.sh` only if the owner asks |
| 2 | **Show it** | Post the numbered list as it is (same numbers, source status per item). Then stop |
| 3 | **Owner picks** | Write only the numbers the owner picks. Never write an unpicked story |
| 4 | **Research + draft** | One agent per story, brief = `docs/briefs/news-draft.md`. Output: `_sources/posts/news/<slug>/facts.md`, the `.mdx`, `cover-brief.md`. Item marked "สื่อเจ้าเดียว" → see **Single-source picks** below (do not drop it) |
| 5 | **Voice pass** | A DIFFERENT agent, brief = `docs/briefs/voice-pass.md`. Save a copy of the draft first; `VOICE_BASE=<copy dir> python3 scripts/content/check-voice-pass.py <slug>` |
| 6 | **Cover + body image** | Brief = `docs/briefs/images.md`. **Product story (launch, price, on sale, spec, recall) → the real product from the maker's pages, never a generated device; `figure.md` starts with `product: yes|no` (the gate checks it).** **Cover = layout A**: full photo + real logo + 2-line headline + ONE fact, built by `python3 scripts/content/cover_a.py <slug>` from `cover-a/spec.json`. The image tool makes only a text-free background (subject in the upper half) through `scripts/content/gen_image.sh` (agy, with ChatGPT as the fallback; queued with a cooldown; the same command from Claude Code and from Antigravity/agy); it never draws text. No chips, labels or pills. No Canva templates. Real photo exists → use it as the background |
| 7 | **Assemble** | Put the figure in a `.split` beside its text; check each thing the copywriter flagged against `facts.md` |
| 7b | **Fact review** | A third agent that did not draft or polish, brief = `docs/briefs/fact-review.md`: post vs `facts.md`, `facts.md` vs the real pages (3+ links per post), who said each quote, cover text vs article, dropped qualifiers, product images. It writes `_sources/posts/news/<slug>/review-7b.md` (M1, M2, S1 … findings, `post_version:` = the post's updated/date). **Check each finding against the page or the facts.md quote before changing anything (reviewers are wrong too)**, then answer every number under `## การแก้` (`M1: แก้แล้ว — …` / `M1: ไม่แก้ — <proof>`). Regenerate covers whose text changed. **The gate fails a new post without this file or with an unanswered finding**: step 7b cannot be skipped |
| 7c | **Second review (required when the same tool wrote and 7b-reviewed; else optional)** | **Required** when the writer and the 7b reviewer are the same tool (Codex/ChatGPT reviewing Codex, agy/Gemini reviewing agy): the gate fails without it (owner, 1 Dec 2026). Otherwise only when the owner asks, or recommended for single-origin and product launch/price stories. A second fact reviewer from a different tool, same brief `docs/briefs/fact-review.md`, report only. Append to `review-7b.md` under `## 7c`: `reviewer-7c:`, `VERDICT-7c:`, `CHECKED-7c:` (3+ URLs), findings `7c-M1.`/`7c-S1.`; then answer each under `### คำตอบ 7c` as `7c-M1: แก้แล้ว — …` / `7c-M1: ไม่แก้ — …` |
| 8 | **Gate** | `python3 scripts/content/check-post.py <slug>...` → PASS, then `python3 scripts/content/thumbs.py`, `npm run build`, `npm run lint`, then `node scripts/content/check_pages.mjs http://100.89.1.29:4173 /news/<slug>/ ...` (opens each page at 390 / 768 / 1280, reports horizontal overflow and broken assets, saves screenshots of the first route to `/tmp/dojojin-intake/`) and look at the screenshots |
| 9 | **Report** | Thai, 🔵 Fact / 🟡 Opinion: preflight output, gate output, preview links, **the step 7b findings and answers, copied from each `review-7b.md` (who reviewed, must-fix, should-fix, the links it opened, what you changed or why not)**, what could not be verified, what the digest got wrong. A report without the 7b findings means step 7b was not done |
| 10 | **Commit / deploy** | Only when the owner says so in this session. `git push origin main` = production. Owner's name only, no trailer |
| 11 | **Follow up old stories** | An update to a published post (new `updated:`/`bumped:`) goes through step 7b too: the gate asks for a fresh `review-7b.md`. Last step of every round: go through digest section "I. ติดตามข่าวเดิม" and the lines marked "อาจเกี่ยวกับโพสต์ที่ลงแล้ว". See **Follow-ups** below |

Full table with lessons learned: `docs/briefs/README.md`.

## App recommendations (แอปแนะนำ)

- **Finding:** the digest's section G holds app picks. It is filled on Monday morning, or any time with
  `DIGEST_APPS=1 ~/news-digest/run.sh` (inside agy add `DIGEST_ENGINES="codex claude"`). This is the one place where the
  recheck AI searches the web (max 4 searches). Show the list; the owner picks; do not pick apps yourself.
- **Writing:** same steps 4–10 as news, plus: `section: app`, tag `app` (and the platform tag, e.g. `windows`, `android`).
  Before drafting, grep `src/content/posts/news/` for the app name: an app already covered gets an update or nothing.
- **Facts come from the app's own pages:** official site, store listing (App Store / Google Play / Microsoft Store),
  GitHub releases and licence. State: price (free / paid / in-app purchases / subscription), platforms and minimum OS,
  where to download (official links only), first-run steps, limits, what data it collects if the store page says so,
  and whether Thai is supported (say "not stated" if no page says it). Never write that the owner tried the app.
- **Images:** the real app icon as the cover logo; real screenshots from the store page or official site in the body,
  credited. Cover background: a real official image, or a text-free scene made with `gen_image.sh`.
- Models: `src/content/posts/news/sharex-windows-app-review.mdx`, `keka-macos-app-review.mdx`.

## Single-source picks (owner, 27 Nov 2026: "ถ้าที่ผมเลือกมี source ทางเดียว แต่เป็นข่าวที่น่าสนใจ เราจะไม่ตัดออก แต่จะให้หาข้อมูลสนับสนุนแทน")

The owner picking a number IS the decision to run it. Never drop a picked story for having one source. Instead:

1. **Look for support, in this order:** the subject's own statement / advisory / release notes / filing / court or regulator page →
   a second outlet with its OWN reporting (not a rewrite) → the primary evidence the outlet used (benchmark listing, patent,
   certification database, code commit, video, transcript) → background facts that make the claim more or less plausible
   (earlier official statements, previous model's specs, the same person's track record).
2. **Found support** → write normally and cite it.
3. **Still one origin after a real search** → write it anyway, honestly:
   - title starts with "[ข่าวลือ]" or "มีรายงานว่า…"; lead names the single origin ("ต้นทางเดียว: X")
   - a short block says what is confirmed and what is not yet, written about the claim ("XPENG Thailand ยังไม่ได้ประกาศเรื่องนี้"), never about your search ("ค้นหาแล้วไม่พบ", "ตรวจ 28 พ.ย.": the gate fails on these)
   - the supporting background goes in its own section with its own sources
   - add one line to `scripts/content/source-exceptions.txt`: `<slug> | เจ้าของเลือกจากสรุป <วันที่ รอบ ข้อ N>: ต้นทางเดียว <X>`
     (only for a story the owner picked; never to make an unpicked story pass)
   - add a follow-up line to `~/news-digest/followups.md` so the next digest watches for confirmation
4. **Report it** under 🟡: which picked stories are still single-origin and what would confirm them.

Outlets that repeat one outlet still count as one origin; say so, do not present them as agreement.

## Follow-ups (owner, 27 Nov 2026: "ข่าวเก่าไม่เกิน 1 อาทิตย์ หากมีอัปเดตให้อัปเดตของเดิม แต่ถ้าเกิน 1 อาทิตย์แล้วมีอัปเดต ให้สร้างเป็นข่าวใหม่แทน")

Age = today minus the original post's `date:`. The digest prints the age and the action for each follow-up item.

| Original post | Real new information arrives | Do |
|---|---|---|
| **7 days old or less** | yes | **Update the existing post**: add a block "อัปเดต <วันที่>" near the top with the new facts and sources, fix title/lead/table/cover text that the news makes wrong, set `updated:` and `bumped:` (same value) |
| **More than 7 days old** | yes | **Write a new post** (full steps 4–10), link back to the old one, and add one line at the top of the old post pointing to the new one (`updated:` only, no `bumped:`) |
| any age | no new information | nothing; the digest line stays "ไม่มีความคืบหน้า" |

- "Real new information" = confirmed by the subject or meeting the source rule. A rewrite of the same facts is not an update.
- Updates go through the same gate (`check-post.py`), and the cover is re-checked whenever a fact on it changed.
- Tell the owner which follow-ups you found and what you propose; update or write only after the owner says so (an update is still a pick).
- After acting: edit `~/news-digest/followups.md` (close the line, or set the next check date). Lines past their date with nothing new: propose closing them.

## Mistakes that already happened (do not repeat)

| Mistake | Rule |
|---|---|
| Wrote 11 posts in an old conversation with the old Canva template | New conversation; follow this file |
| Covers 1024×768, no logo, same navy template for every brand | 1600×1200 layout A with the real logo; tone follows the photo |
| Cover said RAM 8GB, article said 6GB | Cover text is checked against the article word by word |
| Invented a phone that looks like another brand | Product news uses the real official image, or no product on the cover |
| No `facts.md`, outlet names without links, dead links | `check-sources.py` (inside the gate) must pass |
| One-outlet rumours written as plain news, no label, no support | Follow "Single-source picks": search for support, label the origin, list in source-exceptions |
| One section, no Thai impact, "ครับ" once | 2+ sections, say what it means for Thai users (or that nothing was found), voice pass by another agent |
| Four images generated in 3 minutes | `gen_image.sh` only (cooldown) |
| Cover shipped with "ข้อมูลูถูกเข้าถึง" (extra ู) drawn by the image tool; three looks at the whole image missed it | Text on covers is placed by `cover_a.py`, never drawn by an image tool |
| Owner: covers "รกไป" (label + 3 lines + pill + chips + logo tile) | Layout A: logo, 2 lines, one fact, nothing else |
| Headline said "12 GB", lead, table and cover said "เกิน 12 GB" | Title, description, lead, stat cards, tables and cover carry the same number with the same qualifier |
| Cover background with a woman's face from an app screenshot; another outlet's photo with a fingertip and a device name on screen; an iPhone 17e shown for an iPhone 18 rumour | Cover background: no faces or hands even in real or official images, no other outlet's photo, no readable screen text, no older model standing in for a rumoured one |
| Cover fact line "ภาพรุ่นปกติ · ราคารายงาน …" | The fact line is a fact of the story; notes about the picture go in `coverAlt` and the credit |
| Two outlets relaying one dealer's launch material written as "รายงานตรงกัน", and "ราคาอย่างเป็นทางการ" softened to "ราคารายงาน" | One company's material = one origin (the company); match its strength, neither stronger nor weaker |
| Car news in `section: tech`, cyber news in `tech` | car → `auto`, vulnerabilities/attacks → `security` |
| 11 posts passed every script, yet 9 needed fixes: wording stronger than the source, a quote under the wrong person (title and cover), unsourced glue sentences, marketing claims as fact | Step 7b (independent fact review) is not optional |
| agy, 28 Nov: 8 posts passed every script with no 7b review on file; "21 h" without "optional battery", a price tied to an 8GB spec no page gave, a fan project headlined like a release, "ยืนยันแล้ว" over a company's own claim, a source dated the day it was read, generated laptop/EV in product stories, "ค้นหาแล้วไม่พบ" in the body | `review-7b.md` required by the gate · qualifier on the same facts.md line · headline says fan/unofficial/rumour · real product image (gate) · process talk fails the gate |
| Codex, 29 Nov: 5 posts passed 7b, a second review still found 17 should-fix items: caveat repeated 3–5 times, "ต้องแยก…ออกจาก"/"ไม่ควรถือว่า" 10+ times, rebuttal of a claim nobody made, a plan headed as done, the overseas-market line missing from the Thai section, "ยืนยัน" for a company's own word | Rules 4.1 ข้อ 20–26 (mandatory) · gate fails >2 document phrases and "ยืนยัน" without `confirmed-by:` |
| Codex, 29 Nov: official product images in the body but generated scenes on the covers (iPhone Duo, NX7, XPENG, Yangwang); owner had all changed. A spyshot the owner wanted on the cover belongs to an X user | Product story → cover = official product image (lift it above the headline, paint out screen text) · spyshot → recreate with `gen_image.sh -i` + small note "ภาพจำลอง… ทำใหม่จากภาพจริง (<photographer>)" (images brief) |
| The 7b reviewer called 6 correct claims wrong because it could not open YouTube and an X post | A blocked page is "could not open", never "not in source"; the writer checks every finding against facts.md before changing |

## What the gate cannot judge (step 7b and the owner still look)
Whether the Thai sounds like the owner · whether the cover text matches the article · whether a logo is the real one ·
whether two outlets are independent · whether the page really says what the post claims.
