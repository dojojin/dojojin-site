#!/usr/bin/env python3
"""The gate for a news post. A post is not finished until this prints PASS for it.

  python3 scripts/content/check-post.py <slug>...        (add --offline to skip opening links)

Runs check-splits.py and check-sources.py, then checks what those do not:
  cover.jpg exists and is exactly 1600x1200 with a cover.800.webp thumbnail · layout A background (cover-a/bg) not enlarged more than 1.7x · at least one <figure> in the body, every
  image file exists and has width/height · cover credit line is "ภาพปก: by dojojin.tech" · section fits the topic ·
  the body has more than one content section · the page says something about Thailand/Thai users (or says none found) ·
  owner's voice markers (ครับ) · years in พ.ศ. · no emoji · cover-brief.md exists (the cover text was planned from the article).
New posts (not yet in git HEAD) must also have (added 28 Nov 2026 after agy's 8-post round skipped the fact review):
  _sources/posts/news/<slug>/review-7b.md from an independent fact reviewer for this post_version, every finding answered
  (also for a published post that gets a new updated:/bumped:) · no process talk in title/description/lead/body ·
  figure.md `product: yes|no`, and for yes a real credited product picture (a generated device is not the product).
It cannot judge: whether the Thai reads like the owner, whether the cover text matches the article, whether a logo is real.
Those still need a second agent's voice pass and a human look at the images.
"""
import re, subprocess, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SEC = {"car": "auto"}  # topic -> required section


def run(cmd):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def check(slug, offline):
    F, W = [], []
    p = ROOT / "src/content/posts/news" / f"{slug}.mdx"
    if not p.exists():
        return [f"ไม่พบ {p}"], []
    t = p.read_text(encoding="utf-8")
    fm, _, body = t.partition("\n---\n")
    get = lambda k: (re.search(rf'^{k}:\s*["\']?(.*?)["\']?\s*$', fm, re.M) or [None, ""])[1]
    rc, out = run(["python3", "scripts/content/check-splits.py", str(p)])
    if not out.rstrip().endswith("OK"):
        F.append("check-splits: " + out[-200:])
    rc, out = run(["python3", "scripts/content/check-sources.py"] + (["--offline"] if offline else []) + [slug])
    for ln in out.splitlines()[1:]:
        (F if "✗" in ln else W).append("check-sources: " + ln.strip(" ✗!"))
    media = ROOT / "public/media/posts/news" / slug
    cov = media / "cover.jpg"
    if not cov.exists():
        F.append("ไม่มี cover.jpg")
    else:
        if Image.open(cov).size != (1600, 1200):
            F.append(f"ปกขนาด {Image.open(cov).size} ต้องเป็น 1600x1200")
        spec = ROOT / "_sources/posts/news" / slug / "cover-a/spec.json"
        if spec.exists():  # layout A: the background must be a real large image, not a small one blown up
            import json as _j
            bgf = spec.parent / _j.loads(spec.read_text(encoding="utf-8")).get("bg", "bg.jpg")
            if bgf.exists():
                bw, bh = Image.open(bgf).size
                up = max(1600 / bw, 1200 / bh)  # how much the photo is enlarged to fill 1600x1200
                if up > 1.7:
                    F.append(f"ภาพพื้นหลังปก {bgf.name} เล็กเกินไป ({bw}x{bh}) ถูกขยาย {up:.1f} เท่าจนแตก (ไม่เกิน 1.7 เท่า) ให้หาไฟล์ใหญ่กว่าหรือสร้างฉากใหม่")
        if not (media / "cover.800.webp").exists():
            F.append("ยังไม่ได้รัน thumbs.py (ไม่มี cover.800.webp)")
    figs = re.findall(r"<figure[^>]*>.*?</figure>", body, re.S)
    if not figs:
        F.append("ไม่มีภาพในเนื้อข่าว (<figure>) กฎให้มีอย่างน้อย 1 ภาพ")
    for img in re.findall(r"<img [^>]*>", body):
        src = re.search(r'src="(/media/[^"]+)"', img)
        if src and not (ROOT / "public" / src.group(1).lstrip("/")).exists():
            F.append("ไฟล์ภาพไม่มีจริง: " + src.group(1))
        if "width=" not in img or "height=" not in img:
            F.append("<img> ไม่มี width/height: " + (src.group(1) if src else img[:60]))
    if "- ภาพปก: by dojojin.tech" not in body and not re.search(r"- ภาพปก: [^\n]*by dojojin\.tech", body):
        F.append('เครดิตปกต้องมี "by dojojin.tech" ในหัวข้อที่มาของภาพ')
    topic, section = get("topic"), get("section")
    if topic in SEC and section != SEC[topic]:
        F.append(f"topic: {topic} ต้องใช้ section: {SEC[topic]} (ตอนนี้ {section})")
    if re.search(r"CVE-\d{4}-\d+|ช่องโหว่|โจมตีไซเบอร์|มัลแวร์|ransomware", get("title")) and section != "security":
        F.append(f"ข่าวความปลอดภัยต้องใช้ section: security (ตอนนี้ {section})")
    content_h2 = [h for h in re.findall(r"^## (.+)$", body, re.M) if h.strip() not in ("แหล่งข้อมูล", "ที่มาของภาพ")]
    if len(content_h2) < 2:
        F.append(f"เนื้อข่าวมีหัวข้อเดียว ({len(content_h2)}) ต้องมีอย่างน้อย 2 หัวข้อ เช่น เกิดอะไรขึ้น + กระทบคนไทย/ต้องทำอะไร")
    main = re.split(r"## แหล่งข้อมูล", body)[0]
    if not re.search(r"ในไทย|คนไทย|ผู้ใช้ไทย|ประเทศไทย|ตลาดไทย|ราคาไทย|ภาษาไทย|เมืองไทย", main):
        F.append('ไม่พูดถึงผลกระทบหรือความเกี่ยวข้องกับไทยเลย (ถ้าไม่มีข้อมูล เขียนถึงข้อเท็จจริง เช่น "ยังไม่มีรายงานผลกระทบในไทย" ไม่ใช่ "ผมหาไม่เจอ")')
    if main.count("ครับ") < 3:
        F.append(f'มี "ครับ" {main.count("ครับ")} ครั้ง: ยังไม่ใช่สำนวนเจ้าของ (ต้องผ่านขั้นเกลาสำนวนโดย agent อีกตัว)')
    if re.search(r"[\U0001F300-\U0001FAFF☀-➿]", t):
        F.append("มี emoji บนหน้าเว็บ")
    ad = [y for y in re.findall(r"(?<![\d/.\-])20[2-4]\d(?![\d/\-])", re.sub(r"https?://\S+|\"[^\"]*[A-Za-z]{4}[^\"]*\"|<a [^>]*>.*?</a>|[A-Za-z][A-Za-z .-]{2,} 20[2-4]\d", " ", main))]
    if len(ad) > 2:
        W.append(f"มีปี ค.ศ. ในเนื้อข่าวราว {len(ad)} จุด (ใช้ พ.ศ. ยกเว้นชื่อเฉพาะ)")
    if not (ROOT / "_sources/posts/news" / slug / "cover-brief.md").exists() and not get("updated"):
        W.append("ไม่มี cover-brief.md (ข้อความบนปกควรวางแผนจากเนื้อข่าว)")
    new, upd = is_new(p), is_update(p, get)
    if new or upd:  # 28 Nov 2026 rules: new posts and new updates of published posts only
        F += review_7b(slug, get("updated") or get("bumped") or get("date"))
        F += process_talk(get("title") + "\n" + get("description") + "\n" + get("lead") + "\n" + main)
    if new:
        F += product_photo(slug, body)
    if new or upd:
        F += stiff_phrases(main) + confirmed_by(slug, main)
        if (get("date") or "") >= "2026-12-10":
            F += headline_numbers(slug, " ".join([get("title"), get("lead"), get("coverAlt")] + re.findall(r'class="news-stat"><b>(.*?)</b>', body)))
        F += backtick_prose(main) + relative_dates(get("title") + "\n" + get("lead") + "\n" + main) + claude_check(slug)
        f2, w2 = caveat_repeat(main)
        F += f2 + body_repeats_cover(slug, body) + body_credit(body); W += w2 + long_paragraphs(main)
    elif "ยืนยัน" in main:
        W.append('มีคำว่า "ยืนยัน": ใครยืนยัน? คำแถลงของบริษัทเองหรือสื่อที่เล่าต่อกัน ไม่นับเป็นการยืนยัน')
    return F, W


PROCESS = re.compile(
    r"ค้น(หา)?แล้ว(ก็)?(ยัง)?ไม่(พบ|เจอ)|สิ่งที่(ผม)?ค้น(หา)?|ผมค้น(หา)?(?!พบ)|ผม(หา|เช็ก|ตรวจ|ค้น)[^\n]{0,90}?ไม่(พบ|เจอ)"
    r"|ผมเปิด(ลิงก์|อ่าน)|เปิดหน้านี้(ตรง)?ไม่ได้|ตอนผมตรวจ|(ผม|ที่)ตรวจ(สอบ)?(ซ้ำ)?(เมื่อ)?\s?\d{1,2}\s?[ก-ฮ]\.[ก-ฮ]\.")


def process_talk(text):
    """Reader-facing text written about our search instead of about the facts (XPENG, 28 Nov 2026)."""
    return ["เล่าขั้นตอนทำงานในเนื้อข่าว: …" + text[max(0, m.start() - 30):m.end() + 20].replace("\n", " ")
            + '… เขียนถึงข้อเท็จจริงแทน เช่น "XPENG Thailand ยังไม่ได้ประกาศเรื่องนี้"' for m in PROCESS.finditer(text)]


# 4.1 หมวด ฉ (29 Nov 2026): document-style phrasing the owner never uses; more than 2 in one post fails
STIFF = re.compile(r"ต้องแยก|แยก\S{0,30}ออกจาก|ไม่ควรถือว่า|ไม่ควรนำไป|ไม่ควรมองว่า|ไม่ควรสรุป|ไม่ควรตีความ|ประเด็นที่(ยัง)?ต้อง")


def stiff_phrases(text):
    hits = [m.group(0) for m in STIFF.finditer(text)]
    if len(hits) <= 2:
        return []
    return [f"สำนวนเอกสาร {len(hits)} จุด (ไม่เกิน 2): " + ", ".join(dict.fromkeys(hits))
            + ' เขียนแบบพูด เช่น "A คือ… ส่วน B คือ…" แทน "ต้องแยก A ออกจาก B", "ยังไม่ใช่…ครับ" แทน "ไม่ควรถือว่า…" (editorial-standard 4.1 ข้อ 21)']


# 4.1 ข้อ 27 (6 Dec 2026): backticks render as code. Only file names, paths, commands and flags may use them;
# English quotes, menu names, product/build names and plain terms ("SoC", "API level 38") are written as normal text.
CODEISH = re.compile(r"^[\w.\-/:=@+~]+$")
# code identifiers: dataSync, MessageQueue, location (API names); "SoC" or "zRAM" are plain terms, not code
IDENT = re.compile(r"^(?:[a-z]+(?:[A-Z][a-z]+)*|(?:[A-Z][a-z]+){2,})$")


def backtick_prose(text):
    bad = [m.group(1) for m in re.finditer(r"`([^`\n]+)`", text)
           if not (CODEISH.match(m.group(1)) and (re.search(r"[./_=:]|^-", m.group(1)) or IDENT.match(m.group(1))))]
    if not bad:
        return []
    return [f"backtick {len(bad)} จุด: " + ", ".join(f"`{b[:40]}`" for b in bad[:6])
            + ' — คำพูดภาษาอังกฤษใช้ "…" ธรรมดา ชื่อเมนู ชื่อรุ่น ศัพท์ทั่วไปไม่ต้องคร่อม backtick ใช้ได้เฉพาะชื่อไฟล์ พาธ คำสั่ง (editorial-standard 4.1 ข้อ 27)']


# 4.1 ข้อ 28 (6 Dec 2026): relative dates go stale the day after publishing; give the real date right after them.
RELDATE = re.compile(r"เดือนหน้า|สัปดาห์หน้า|อาทิตย์หน้า|ปีหน้า|เดือนที่แล้ว|สัปดาห์ที่แล้ว|ปีที่แล้ว|เมื่อวานนี้|เมื่อวาน|พรุ่งนี้|วันนี้")
MONTH = r"(ม\.ค\.|ก\.พ\.|มี\.ค\.|เม\.ย\.|พ\.ค\.|มิ\.ย\.|ก\.ค\.|ส\.ค\.|ก\.ย\.|ต\.ค\.|พ\.ย\.|ธ\.ค\.|มกราคม|กุมภาพันธ์|มีนาคม|เมษายน|พฤษภาคม|มิถุนายน|กรกฎาคม|สิงหาคม|กันยายน|ตุลาคม|พฤศจิกายน|ธันวาคม|25\d\d)"


def relative_dates(text):
    bad = [m.group(0) for m in RELDATE.finditer(text) if not re.search(MONTH, text[m.end():m.end() + 45])]
    if not bad:
        return []
    return [f"วันที่แบบนับจากวันนี้ {len(bad)} จุด: " + ", ".join(dict.fromkeys(bad))
            + ' — เขียนวันจริง เช่น "มกราคม 2570" หรือ "เดือนหน้า (มกราคม 2570)" (editorial-standard 4.1 ข้อ 28)']


def claude_check(slug):
    """4.1 ข้อ 30 (6 Dec 2026): every finding in review-claude-check.md needs an answer under "## การแก้"."""
    f = ROOT / "_sources/posts/news" / slug / "review-claude-check.md"
    if not f.exists():
        return []
    t = f.read_text(encoding="utf-8")
    head, _, ans = t.partition("\n## การแก้")
    n = len(re.findall(r"^\s*\d+\.\s", head, re.M))
    got = len(re.findall(r"^\s*\d+\.\s.*?(แก้แล้ว|ไม่แก้|แก้บางส่วน)", ans, re.M))
    if not _ and n:
        return [f"review-claude-check.md มี {n} ข้อ แต่ยังไม่มีหัวข้อ \"## การแก้\" ตอบทีละข้อ (แก้แล้ว / ไม่แก้ + เหตุผล)"]
    if got < n:
        return [f"review-claude-check.md ตอบไว้ {got} จาก {n} ข้อ ทุกข้อต้องขึ้นต้นด้วยเลขข้อ และมีคำว่า แก้แล้ว / แก้บางส่วน / ไม่แก้ + เหตุผล"]
    # checklist ข้อ 13 (owner 9 Dec 2026, review files dated 2026-12-10 on): a fix that changes a fact names the page it checked
    d = re.search(r"date:\s*(\d{4}-\d{2}-\d{2})", head)
    if d and d.group(1) >= "2026-12-10":
        bare = [ln.strip()[:50] for ln in ans.splitlines() if re.match(r"\s*\d+\.\s.*?(แก้แล้ว|แก้บางส่วน)", ln)
                and not re.search(r"https?://|แก้สำนวน", ln)]
        if bare:
            return [f"คำตอบ {len(bare)} ข้อไม่มีลิงก์ต้นทาง: {bare[0]}… — ข้อที่เปลี่ยนข้อเท็จจริงให้ใส่ URL + คำจากหน้านั้น ข้อที่แก้แค่ถ้อยคำให้เขียน \"แก้สำนวน\" (agy-checklist ข้อ 13)"]
    return []


# 4.1 ข้อ 20 (enforced 8 Dec 2026): the same caveat in 4+ places fails, 3 warns. "ข่าวลือ" alone is a label, not counted.
CAVEATS = {"ต้นทางเดียว": r"ต้นทางเดียว|แหล่งข่าวเดียว", "ยังไม่ประกาศ": r"ยังไม่(?:ได้)?ประกาศ", "ยังไม่ยืนยัน": r"ยังไม่(?:ได้)?ยืนยัน",
           "ยังไม่เปิดตัว": r"ยังไม่(?:ได้)?เปิดตัว", "อาจเปลี่ยนแปลง": r"อาจ(?:มีการ)?เปลี่ยนแปลง"}


def caveat_repeat(text):
    F, W = [], []
    for k, pat in CAVEATS.items():
        n = len(re.findall(pat, text))
        msg = f'ข้อสงวน "{k}" {n} ครั้ง — พูดในลีดกับการ์ด/ตารางสถานะพอ ที่อื่นตัด (editorial-standard 4.1 ข้อ 20)'
        (F if n >= 4 else W if n == 3 else []).append(msg) if n >= 3 else None
    return F, W


def body_repeats_cover(slug, body):
    """Checklist ข้อ 6 (8 Dec 2026): a body image that is the cover background again (same file, or a crop/mirror of it)."""
    media, src = ROOT / "public/media/posts/news" / slug, ROOT / "_sources/posts/news" / slug / "cover-a"
    bgs = [f for f in [media / "cover.jpg"] + sorted(src.glob("bg.*")) if f.exists()]
    out = []
    for m in re.finditer(r'src="(/media/posts/news/[^"]+\.(?:jpg|png|webp))"', body):
        f = ROOT / "public" / m.group(1).lstrip("/")
        if not f.exists() or f.name.startswith("cover"):
            continue
        im = Image.open(f).convert("RGB")
        from PIL import ImageChops, ImageOps, ImageStat
        small = lambda x: ImageOps.grayscale(x).resize((32, 32))
        g, ar = small(im), im.width / im.height
        for bg in bgs:
            b = Image.open(bg).convert("RGB")
            bw, bh = b.size
            best = 255.0  # mean grey-level difference on 32x32; real repeats measured 0–1.3, different pictures 30+
            for sc in (1.0, 0.9, 0.8, 0.7):  # crops of the cover at a few sizes and positions, plain and mirrored
                cw, ch = int(min(bw, bh * ar) * sc), int(min(bh, bw / ar) * sc)
                for fx in (0, 0.5, 1):
                    for fy in (0, 0.5, 1):
                        x, y = int((bw - cw) * fx), int((bh - ch) * fy)
                        c = small(b.crop((x, y, x + cw, y + ch)))
                        for cc in (c, ImageOps.mirror(c)):
                            best = min(best, ImageStat.Stat(ImageChops.difference(g, cc)).mean[0])
            if best <= 8:
                out.append(f"ภาพในเนื้อข่าว {f.name} คือภาพปก/พื้นหลังปก ({bg.name}) ซ้ำ — ใช้ภาพอื่น เช่น ภาพทางการของสินค้า ภาพหน้าจอจริง หรือฉากใหม่ (agy-checklist ข้อ 6)")
                break
    return out


def body_credit(body):
    """Checklist ข้อ 7: "by dojojin.tech" is the cover credit only; a generated body image is "ภาพประกอบจาก DOJOJIN.TECH"."""
    sec = body.split("## ที่มาของภาพ")[-1] if "## ที่มาของภาพ" in body else ""
    bad = [ln.strip() for ln in sec.splitlines() if ln.strip().startswith("-") and "by dojojin.tech" in ln and "ภาพปก" not in ln]
    return [f'เครดิตภาพในเนื้อข่าวเขียน "by dojojin.tech": {b[:60]} — ภาพที่สร้างขึ้นต้องเขียน "ภาพประกอบจาก DOJOJIN.TECH" ("by dojojin.tech" ใช้กับปกเท่านั้น)' for b in bad]


def long_paragraphs(text):
    """Checklist ข้อ 9 (warning only): very long paragraphs are usually several sentences glued with โดย/ซึ่ง."""
    long = [p for p in text.split("\n") if len(p) > 650 and not p.lstrip().startswith(("<", "|", "-"))]
    return [f"ย่อหน้ายาว {len(p)} ตัวอักษร: {p[:50]}… — แยกประโยค ประโยคละเรื่องเดียว (4.1 ข้อ 31)" for p in long]


def headline_numbers(slug, text):
    """agy-checklist ข้อ 14 (owner 9 Dec 2026): every number in the title, lead, coverAlt and stat cards is in facts.md.
    Years and numbers up to 31 (days, counts) are skipped."""
    f = ROOT / "_sources/posts/news" / slug / "facts.md"
    facts = f.read_text(encoding="utf-8").replace(",", "") if f.exists() else ""
    miss = []
    for m in re.finditer(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)*)(?![\w.]\d)", text):
        n = m.group(1).replace(",", "")
        small = "." not in n and int(n) <= 31  # days and small counts; versions like 27.3 are always checked
        if re.fullmatch(r"(?:19|20|25)\d\d", n) or small or n in facts or n in miss:
            continue
        miss.append(n)
    return [f"ตัวเลขบนหัวข่าว/ลีด/ปก/การ์ดไม่มีใน facts.md: {', '.join(miss[:6])} — เพิ่มบรรทัดใน facts.md พร้อม URL และคำจากต้นทาง หรือแก้ตัวเลข (agy-checklist ข้อ 14)"] if miss else []


def confirmed_by(slug, text):
    """Every "ยืนยัน" in the body needs the 7b reviewer to say who confirmed it (Yangwang, 29 Nov 2026)."""
    n = len(re.findall(r"ยืนยัน", text))
    if not n:
        return []
    f = ROOT / "_sources/posts/news" / slug / "review-7b.md"
    t = f.read_text(encoding="utf-8") if f.exists() else ""
    ok = re.findall(r"^confirmed-by:\s*(\S.{4,})$", t, re.M)
    if ok:
        return []
    return [f'มีคำว่า "ยืนยัน" {n} จุด: ผู้ตรวจ 7b ต้องเขียน "confirmed-by: <ใครยืนยัน แต่ละจุด>" ใน review-7b.md '
            '(บริษัทพูดเองหรือสื่อเล่าต่อจากงานเดียวกัน ไม่นับเป็นการยืนยัน ให้เปลี่ยนเป็น "ระบุว่า/บอกว่า" แทน; "ยังไม่ยืนยัน" ก็เขียนได้ว่า confirmed-by: ไม่มี ข้อความบอกว่ายังไม่ยืนยัน)']


def is_update(p, get):
    """True when a published post gets a new updated:/bumped: value (a follow-up update also needs step 7b)."""
    rel = p.relative_to(ROOT).as_posix()
    r = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        return False
    old = lambda k: (re.search(rf'^{k}:\s*["\']?(.*?)["\']?\s*$', r.stdout.partition("\n---\n")[0], re.M) or [None, ""])[1]
    return any(get(k) and get(k) != old(k) for k in ("updated", "bumped"))


def is_new(p):
    """True when the post is not in HEAD yet (a new post). Old, published posts are not held to the 28 Nov rules."""
    rel = p.relative_to(ROOT).as_posix()
    return subprocess.run(["git", "cat-file", "-e", f"HEAD:{rel}"], cwd=ROOT, capture_output=True).returncode != 0


# REVIEW: format of _sources/posts/news/<slug>/review-7b.md (docs/briefs/fact-review.md shows the full template)
#   reviewer: <who reviewed>   writer: <who drafted>   VERDICT: publish as is | fix first | do not publish
#   ## MUST FIX (M1. M2. ... or "- ไม่มี")   ## SHOULD FIX (S1. ...)   ## CHECKED OK (3+ source URLs opened)
#   ## COULD NOT OPEN   ## การแก้ (ผู้เขียนตอบทุกข้อ: "M1: แก้แล้ว — ..." or "M1: ไม่แก้ — เหตุผล + หลักฐาน")
def review_7b(slug, version):
    f = ROOT / "_sources/posts/news" / slug / "review-7b.md"
    if not f.exists():
        return ["ไม่มี review-7b.md: ข่าวใหม่/อัปเดตต้องผ่านขั้น 7b (ตรวจข้อเท็จจริงโดย agent ที่ไม่ได้เขียน) ตาม docs/briefs/fact-review.md"]
    t = f.read_text(encoding="utf-8")
    out = []
    line = lambda k: (re.search(rf"^{k}:[ \t]*(.*)$", t, re.M | re.I) or [None, None])[1]
    rv, wr = line("reviewer"), line("writer")
    if not rv or not wr:
        out.append("review-7b.md ต้องมีบรรทัด reviewer: และ writer:")
    elif re.sub(r"\W", "", rv.lower()) == re.sub(r"\W", "", wr.lower()):
        out.append("review-7b.md: reviewer กับ writer เป็นตัวเดียวกัน ขั้น 7b ต้องเป็น agent ที่ไม่ได้เขียน")
    pv = (line("post_version") or "").strip().strip('"\'')
    if pv != version:
        out.append(f"review-7b.md: post_version ({pv or 'ไม่มี'}) ไม่ตรงกับ updated/date ของข่าว ({version}) ผลตรวจเป็นของข่าวฉบับอื่น ต้องตรวจฉบับนี้ใหม่")
    v = (line("VERDICT") or "").strip().lower()
    if v not in ("publish as is", "fix first", "do not publish"):
        out.append('review-7b.md: VERDICT ต้องเป็นค่าเดียว: publish as is / fix first / do not publish')
    elif v == "do not publish":
        out.append("ผู้ตรวจขั้น 7b ตัดสินว่าไม่ควรลง (VERDICT: do not publish) ต้องให้เจ้าของตัดสิน")
    part = lambda h: (re.search(rf"^##[ \t]*{h}[^\n]*\n(.*?)(?=^##[ \t]|\Z)", t, re.M | re.S | re.I) or [None, ""])[1]
    norm = lambda u: re.sub(r"[#?].*$", "", u).rstrip("/").lower()
    urls = {norm(u) for u in re.findall(r"https?://[^\s)>\]\"'`]+", part("CHECKED OK"))}
    if len(urls) < 3:
        out.append(f"review-7b.md: หัวข้อ CHECKED OK มีลิงก์ (ไม่นับซ้ำ) ที่ผู้ตรวจเปิดเอง {len(urls)} ลิงก์ ต้องอย่างน้อย 3")
    item = re.compile(r"^[-* \t]*\**[ \t]*([MS]\d+)[ \t]*\**[ \t]*[.):]", re.M | re.I)
    found = set()
    for h in ("MUST FIX", "SHOULD FIX"):
        body = part(h)
        ids = {x.upper() for x in item.findall(body)}
        if not ids and re.sub(r"[-\s]|ไม่มี|none", "", body, flags=re.I):
            out.append(f'review-7b.md: หัวข้อ {h} มีเนื้อหาแต่ไม่มีเลขข้อ (เขียนเป็น "M1. …" / "S1. …" หรือ "- ไม่มี")')
        found |= ids
    if "การแก้" not in t:
        out.append("review-7b.md ไม่มีหัวข้อ ## การแก้ (ผู้เขียนต้องตอบทุกข้อที่ผู้ตรวจพบ)")
    else:
        answered = {m.group(1).upper() for m in re.finditer(
            r"^[-* \t]*\**[ \t]*([MS]\d+)[ \t]*\**[ \t]*:[ \t]*(?:แก้แล้ว|ไม่แก้)[ \t]*[—–-][ \t]*(\S.{9,})$", part("การแก้"), re.M | re.I)}
        miss = sorted(found - answered, key=lambda x: (x[0], int(x[1:])))
        if miss:
            out.append("review-7b.md: ยังไม่ได้ตอบข้อ " + ", ".join(miss) + ' (เขียน "M1: แก้แล้ว — <แก้อะไร>" หรือ "M1: ไม่แก้ — <เหตุผล + หลักฐาน>")')
    return out + review_7c(t, rv or "", wr or "")


TOOLS = {"codex": r"codex|chatgpt|\bgpt", "agy": r"\bagy\b|antigravity|gemini"}


def tool_of(s):
    return next((k for k, rx in TOOLS.items() if re.search(rx, s, re.I)), None)


def review_7c(t, rv, wr):
    """Owner rule 1 Dec 2026: when Codex or agy reviewed its own post in 7b, a second review (7c) by another tool is required."""
    w = tool_of(wr)
    if not w or tool_of(rv) != w:
        return []
    sec = (re.search(r"^##[ \t]*7c\b[^\n]*\n(.*)", t, re.M | re.S) or [None, ""])[1]
    if not sec:
        return [f"review-7b.md: ผู้เขียนกับผู้ตรวจ 7b เป็นเครื่องมือเดียวกัน ({w}) ต้องมีขั้น 7c (ผู้ตรวจรอบสองจากเครื่องมืออื่น) ใต้หัวข้อ ## 7c ตาม docs/editorial-standard.md บันทึก 1 ธ.ค. 2569"]
    out = []
    r7 = (re.search(r"^reviewer-7c:[ \t]*(.*)$", sec, re.M) or [None, ""])[1]
    if not r7 or tool_of(r7) == w:
        out.append(f"review-7b.md ## 7c: ต้องมีบรรทัด reviewer-7c: ที่เป็นเครื่องมืออื่น ไม่ใช่ {w}")
    urls = set(re.findall(r"https?://[^\s)>\]\"'`·]+", (re.search(r"^CHECKED-7c:(.*)$", sec, re.M) or [None, ""])[1]))
    if len(urls) < 3:
        out.append(f"review-7b.md ## 7c: บรรทัด CHECKED-7c: มีลิงก์ที่ผู้ตรวจรอบสองเปิดเอง {len(urls)} ลิงก์ ต้องอย่างน้อย 3")
    found = {m.upper() for m in re.findall(r"^[-* \t]*7c-([MS]\d+)[.):]", sec, re.M | re.I)}
    ans = {m.group(1).upper() for m in re.finditer(r"^[-* \t]*7c-([MS]\d+)[ \t]*:[ \t]*(?:แก้แล้ว|ไม่แก้)[ \t]*[—–-][ \t]*\S.{9,}$", sec, re.M | re.I)}
    miss = sorted(found - ans, key=lambda x: (x[0], int(x[1:])))
    if miss:
        out.append("review-7b.md ## 7c: ยังไม่ได้ตอบข้อ " + ", ".join("7c-" + x for x in miss) + ' (เขียน "7c-M1: แก้แล้ว — …" หรือ "7c-M1: ไม่แก้ — …")')
    return out


def product_photo(slug, body):
    """figure.md says `product: yes|no`. A product story needs a real, credited picture of it (Dell 14S, 28 Nov 2026)."""
    fig = ROOT / "_sources/posts/news" / slug / "figure.md"
    ft = fig.read_text(encoding="utf-8") if fig.exists() else ""
    m = re.search(r"^product:\s*(yes|no)\b", ft, re.M | re.I)
    if not m:
        return ["figure.md ต้องมีบรรทัด product: yes หรือ product: no (ข่าวนี้เกี่ยวกับสินค้าที่มีตัวจริงไหม: เปิดตัว ราคา วางขาย สเปก เรียกคืน)"]
    if m.group(1).lower() == "no":
        return []
    caps = re.findall(r'news-fig__credit">(.*?)</span>', body, re.S)
    credits = (re.search(r"## ที่มาของภาพ(.*)", body, re.S) or [None, ""])[1].splitlines()
    real = [c for c in caps if re.search(r"ภาพ:\s*(?!ภาพประกอบ)\S", c) and "DOJOJIN" not in c.upper()]
    for ln in credits:
        seg = re.sub(r"ภาพปก:\s*by dojojin\.tech", "", ln, flags=re.I)
        if re.search(r"ภาพ(?!ประกอบ)", seg) and "http" in seg and "DOJOJIN" not in seg.upper():
            real.append(seg)
    if real:
        return []
    no = re.search(r"^no-official-image:\s*(.+)$", ft, re.M)
    if no and len(no.group(1)) >= 40 and "http" in no.group(1):
        return []
    return ["product: yes แต่ไม่มีภาพสินค้าจริงที่มีเครดิตผู้ผลิต: ใส่ภาพจริงจากผู้ผลิต (ภาพข่าวแจก หน้าสินค้า) พร้อมเครดิต \"ภาพ: <ผู้ผลิต>\" "
            "หรือถ้ายังไม่มีภาพทางการเลย เขียน no-official-image: <เหตุผล + ลิงก์หน้าที่ค้นแล้ว> ใน figure.md"]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(2)
    bad = 0
    for a in args:
        slug = Path(a).stem
        F, W = check(slug, "--offline" in sys.argv)
        print(("FAIL " if F else "PASS ") + slug)
        for x in F: print("  ✗ " + x)
        for x in W: print("  ! " + x)
        bad += bool(F)
    print(f"\n{len(args) - bad}/{len(args)} PASS")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
