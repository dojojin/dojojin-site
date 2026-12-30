#!/usr/bin/env python3
"""Make web images for one post from _sources, with privacy edits, and a sheet to check the blurs.

usage: python3 scripts/content/prep_images.py <type>/<slug> <plan.json>

plan.json — one entry per photo to publish (photos not listed are skipped):
  [
    {"src": "IMG_20251203_180820", "name": "front"},
    {"src": "batch_76", "name": "cafe-counter", "blur": [[840, 330, 1180, 620]]},
    {"src": "005", "name": "receipt", "crop": [0, 140, 1512, 2016]}
  ]
- "src": any unique part of the source file name.
- "blur" / "crop": boxes [x0, y0, x1, y1] in pixels of the OUTPUT image (long side 1600), i.e. the
  coordinates you read off the 1600px image, so you never convert scales by hand. Crop runs before resize
  and is given in source pixels.
- Output: public/media/posts/<type>/<slug>/<name>.jpg — EXIF-rotated, long side ≤1600, JPEG q84, no EXIF/GPS.
- "soft": true blurs each box as a feathered oval (faces); without it the box is a hard rectangle.
- "plates": four-corner polygons [[x,y],[x,y],[x,y],[x,y]] around a number plate: characters melt away, the plate keeps
  its shape and colour. Prefer soft + plates over a hard box (owner, 30 Dec 2026: a blur must not look ugly or shift the colours).
- Every blurred image is also written to /tmp/dojojin-intake/<slug>/blur-<name>.jpg: LOOK at each one.
"""
import runpy
import json, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

REPO = Path(__file__).resolve().parents[2]


def melt(im, mask, r, edge=1):
    """Blur im inside mask using only the pixels inside it, so no outside colour bleeds in and the shape stays."""
    inside = im.convert('RGBA')
    inside.putalpha(mask)
    inside = inside.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA').convert('RGB')
    im.paste(inside, (0, 0), ImageChops.darker(mask, mask.filter(ImageFilter.GaussianBlur(edge))))


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    post = sys.argv[1]
    src_dir, out_dir = REPO / '_sources/posts' / post, REPO / 'public/media/posts' / post
    out_dir.mkdir(parents=True, exist_ok=True)
    check = Path('/tmp/dojojin-intake') / Path(post).name
    check.mkdir(parents=True, exist_ok=True)
    files = [p for p in src_dir.rglob('*') if p.is_file() and p.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')]
    for e in json.loads(Path(sys.argv[2]).read_text()):
        hits = [p for p in files if e['src'] in p.name]
        if len(hits) != 1:
            sys.exit(f'"{e["src"]}" matches {len(hits)} files: {[p.name for p in hits]}')
        im = ImageOps.exif_transpose(Image.open(hits[0])).convert('RGB')
        if 'crop' in e:
            im = im.crop(tuple(e['crop']))
        im.thumbnail((1600, 1600), Image.LANCZOS)
        for b in e.get('blur', []):
            b = tuple(int(v) for v in b)
            if e.get('soft'):  # small faces: feathered oval in the face's own colours
                mask = Image.new('L', im.size, 0)
                ImageDraw.Draw(mask).ellipse(b, fill=255)
                melt(im, mask, max(3.5, min(b[2] - b[0], b[3] - b[1]) / 7), 3)
            else:
                im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(30)), b[:2])
        for q in e.get('plates', []):
            mask = Image.new('L', im.size, 0)
            ImageDraw.Draw(mask).polygon([tuple(c) for c in q], fill=255)
            ys = [c[1] for c in q]
            melt(im, mask, max(4, (max(ys) - min(ys)) / 4))
        im.save(out_dir / f'{e["name"]}.jpg', quality=84, optimize=True, progressive=True)  # no exif= → stripped
        if e.get('blur') or e.get('plates'):
            im.save(check / f'blur-{e["name"]}.jpg', quality=80)
        print(f'{e["name"]}.jpg  {im.size[0]}x{im.size[1]}  ← {hits[0].name}' + ('  [blurred]' if e.get('blur') or e.get('plates') else ''))
    left = [p.name for p in out_dir.glob('*.jpg') if Image.open(p).getexif()]
    print('EXIF left:', left or 'none')
    runpy.run_path(str(Path(__file__).with_name('thumbs.py')))  # 800px WebP twins for cards/grids


if __name__ == '__main__':
    main()
