# GEMINI.md — DOJOJIN.TECH

Antigravity / Gemini agents: the rules for this repo are in [`AGENTS.md`](./AGENTS.md). Read it first, then the documents it links:

- [`CLAUDE.md`](./CLAUDE.md) — project rules (stack, deploy, responsive, Core Web Vitals)
- [`docs/editorial-standard.md`](./docs/editorial-standard.md) — news selection, sources, owner's writing voice, covers, pre-delivery checklist
- [`docs/news-writing-guide.md`](./docs/news-writing-guide.md) — page markup and cover tooling

**News work (digest, writing, covers): follow `.claude/skills/dojojin-news/SKILL.md` step by step, in a new conversation, and finish only when `python3 scripts/content/check-post.py <slug>` prints PASS. The gate needs the step 7b review file; if agy wrote the post and agy also did step 7b, step 7c (a second review by another tool, e.g. Claude) is required under `## 7c` in `review-7b.md` (owner, 1 Dec 2026). The gate enforces the owner's voice rules (`docs/editorial-standard.md` §4.1 ข้อ 20–26). Product stories: the cover is the real product from the official image (see `docs/briefs/images.md`). Do not use Canva templates or call image tools directly; use `scripts/content/gen_image.sh` (it calls ChatGPT through `codex exec`); never your own image tool (NanoBanana).**

**Before step 7b, go through `docs/briefs/agy-checklist.md` (12 items with real wrong → right examples) and fix every item; the same list is what the reviewer checks (owner, 8 Dec 2026).**

Do not keep a separate copy of the rules here. If the owner gives a new standing rule, add it to `docs/editorial-standard.md`.
