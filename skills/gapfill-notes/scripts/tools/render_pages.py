# -*- coding: utf-8 -*-
"""Turn pages of the book's PDF into PNG images so they can be read (scanned books have no text layer,
and even with a text layer the formulas are only reliable in the image).

  python tools/render_pages.py 45 48             book pages 45-48 (PDF page = book page + pdf_page_offset)
  python tools/render_pages.py --pdf 55 58       PDF pages 55-58
  python tools/render_pages.py 45 --dpi 250 --region 0 0.55 1 0.8
                                                 zoom: only the part of the page between 55% and 80% of the
                                                 height (x0 y0 x1 y1 as fractions) at higher resolution, for
                                                 small subscripts
  python tools/render_pages.py 45 48 --split     the PDF has two book pages side by side on one sheet:
                                                 cut each image at the gutter into ...a.png (left) and ...b.png

Images go to .work/pages/ (ignored by git): p-0055.png for PDF page 55. Default 120 dpi, grayscale.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402


def split_spread(png):
    import numpy as np
    from PIL import Image
    im = Image.open(png).convert("L")
    w, h = im.size
    a = np.asarray(im).astype(float)
    c = w // 2
    band = max(w // 8, 10)
    col = a[:, c - band:c + band].mean(axis=0)
    g = c - band + int(col.argmin())  # the gutter: darkest column near the middle
    outs = []
    for tag, box in (("a", (0, 0, g, h)), ("b", (g, 0, w, h))):
        out = png.with_name(png.stem + tag + ".png")
        im.crop(box).save(out)
        outs.append(out)
    return outs


def main():
    gfconfig.utf8_stdout()
    argv = sys.argv[1:]
    if not argv:
        sys.exit(__doc__)
    pdf_pages = "--pdf" in argv
    split = "--split" in argv
    dpi, region, out_dir, nums = 120, None, None, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("--pdf", "--split"):
            i += 1
        elif a == "--dpi":
            dpi = int(argv[i + 1])
            i += 2
        elif a == "--region":
            region = [float(x) for x in argv[i + 1:i + 5]]
            i += 5
        elif a == "--out":
            out_dir = Path(argv[i + 1])
            i += 2
        else:
            nums.append(int(a))
            i += 1
    if not nums:
        sys.exit("give a page number (or two for a range)")
    root = gfconfig.project_root()
    cfg = gfconfig.load_config(root)
    pdf = gfconfig.book_pdf(cfg, root)
    off = 0 if pdf_pages else int(cfg.get("pdf_page_offset", 0))
    first, last = nums[0], nums[-1]
    out_dir = out_dir or (root / ".work" / "pages")
    total = gfconfig.pdf_page_count(pdf)
    for n in range(first, last + 1):
        p = n + off
        if total and not 1 <= p <= total:
            print(f"PDF page {p} does not exist (the PDF has {total} pages)")
            continue
        name = f"p-{p:04d}" + (f"_zoom{dpi}" if region else "") + ".png"
        png = gfconfig.render_page(pdf, p, dpi, out_dir / name)
        if region:
            from PIL import Image
            im = Image.open(png)
            w, h = im.size
            x0, y0, x1, y1 = region
            im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).save(png)
        label = f"PDF p.{p}" if pdf_pages else f"book p.{n} = PDF p.{p}"
        if split:
            for o in split_spread(png):
                print(f"{label} -> {o}")
        else:
            print(f"{label} -> {png}")


if __name__ == "__main__":
    main()
