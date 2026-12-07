# -*- coding: utf-8 -*-
"""Crop a figure out of the book's PDF at 300 dpi, clean it, and save it as figs/<name>.png.

  python tools/crop_figure.py rows 58 300 700 [x0 x1]
        Print the bands of ink between y=300 and y=700 on PDF page 58 (measured on the 120-dpi page image
        that render_pages.py makes). Short wide bands are text lines; a tall band is the figure. Use this
        to choose a box that holds the whole figure but no text line and no "FIG. n" label.
  python tools/crop_figure.py add fig07 58 210 330 560 640
        Crop the box x0=210 y0=330 x1=560 y1=640 (120-dpi coordinates) of PDF page 58 at 300 dpi,
        save figs/fig07.png, and record the box in figs/crops.tsv so that the crop can be redone.
  python tools/crop_figure.py redo [fig07 ...]
        Crop again from figs/crops.tsv (all figures, or the ones named).
  python tools/crop_figure.py montage [out.png]
        Put all figs/*.png side by side, scaled down, into one image (.work/figs_montage.png) and look at it:
        labels cut off at an edge, text lines caught in the box, grey background left over.
  --ref-dpi N   the resolution the coordinates were measured at (default 120)

Cleaning: trim to the ink with an 8-pixel margin, then stretch the grey levels so that the paper,
bleed-through from the other side of the sheet, and grey scan background become white.
Insert the figure at about 1.4 times its size in the book (the script prints the width to use).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402

HI_DPI = 300


def page_image(root, cfg, page, dpi):
    sub = "pages" if dpi == 120 else f"pages{dpi}"
    png = root / ".work" / sub / f"p-{page:04d}.png"
    if not png.is_file():
        gfconfig.render_page(gfconfig.book_pdf(cfg, root), page, dpi, png)
    return png


def rows(root, cfg, page, y0, y1, x0=None, x1=None, ref_dpi=120):
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(page_image(root, cfg, page, ref_dpi)).convert("L")).astype(int)
    h, w = a.shape
    x0 = int(w * 0.08) if x0 is None else x0  # skip the scan shadows at the sheet edges
    x1 = int(w * 0.92) if x1 is None else x1
    m = a[:, x0:x1] < 128
    ink = m.any(1)
    y = max(0, y0)
    while y < min(y1, h):
        if ink[y]:
            s = y
            while y < min(y1, h) and ink[y]:
                y += 1
            xs = np.where(m[s:y, :].any(0))[0] + x0
            print(f"y {s}-{y - 1} (h={y - s}), x {xs[0]}-{xs[-1]}")
        else:
            y += 1


def crop(root, cfg, name, page, box, ref_dpi):
    import numpy as np
    from PIL import Image
    hi = Image.open(page_image(root, cfg, page, HI_DPI)).convert("L")
    s = HI_DPI / ref_dpi
    x0, y0, x1, y1 = box
    c = hi.crop((int(x0 * s), int(y0 * s), int(x1 * s), int(y1 * s)))
    a = np.asarray(c).astype(float)
    ink = a < 110
    ys, xs = np.where(ink.any(1))[0], np.where(ink.any(0))[0]
    if len(ys):
        c = c.crop((max(xs[0] - 8, 0), max(ys[0] - 8, 0), min(xs[-1] + 9, c.width), min(ys[-1] + 9, c.height)))
    a = np.asarray(c).astype(float)
    a = np.clip((a - 60) / (165 - 60) * 255, 0, 255)
    out = root / "figs" / f"{name}.png"
    out.parent.mkdir(exist_ok=True)
    Image.fromarray(a.astype("uint8")).save(out)
    w_mm = c.width * 25.4 / HI_DPI
    use = min(w_mm * 1.4, 145)
    print(f"{name}: {c.size[0]}x{c.size[1]} px, {w_mm:.1f} mm in the book -> "
          f"\\includegraphics[width={use:.0f}mm]{{figs/{name}}}")


def table(root):
    p = root / "figs" / "crops.tsv"
    rows_ = {}
    if p.is_file():
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.strip() and not line.startswith("#"):
                c = line.split("\t")
                rows_[c[0]] = (int(c[1]), tuple(int(x) for x in c[2:6]), int(c[6]) if len(c) > 6 else 120)
    return rows_


def save_table(root, rows_):
    p = root / "figs" / "crops.tsv"
    p.parent.mkdir(exist_ok=True)
    lines = ["# name\tpdf_page\tx0\ty0\tx1\ty1\tref_dpi   (written by tools/crop_figure.py)"]
    for k in sorted(rows_):
        page, box, dpi = rows_[k]
        lines.append("\t".join([k, str(page), *map(str, box), str(dpi)]))
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")


def montage(root, out=None, files=None):
    from PIL import Image
    files = files or sorted((root / "figs").glob("*.png"))
    if not files:
        sys.exit("no figures in figs/")
    ims = []
    for f in files:
        im = Image.open(f).convert("L")
        sc = 300 / im.height
        ims.append(im.resize((max(1, int(im.width * sc)), 300)))
    per_row = 6
    rows_ = [ims[i:i + per_row] for i in range(0, len(ims), per_row)]
    W = max(sum(i.width for i in r) + 20 * len(r) for r in rows_)
    sheet = Image.new("L", (W, 320 * len(rows_)), 160)
    for k, r in enumerate(rows_):
        x = 0
        for im in r:
            sheet.paste(im, (x, k * 320))
            x += im.width + 20
    out = Path(out) if out else root / ".work" / "figs_montage.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f"{len(files)} figures -> {out} (grey = outside the figures)")


def main():
    gfconfig.utf8_stdout()
    argv = sys.argv[1:]
    ref_dpi = 120
    if "--ref-dpi" in argv:
        k = argv.index("--ref-dpi")
        ref_dpi = int(argv[k + 1])
        del argv[k:k + 2]
    if not argv:
        sys.exit(__doc__)
    root = gfconfig.project_root()
    cfg = gfconfig.load_config(root)
    cmd, rest = argv[0], argv[1:]
    if cmd == "rows":
        v = [int(x) for x in rest]
        rows(root, cfg, v[0], v[1], v[2], *(v[3:5] if len(v) >= 5 else (None, None)), ref_dpi=ref_dpi)
    elif cmd == "add":
        name, page, box = rest[0], int(rest[1]), tuple(int(x) for x in rest[2:6])
        t = table(root)
        t[name] = (page, box, ref_dpi)
        save_table(root, t)
        crop(root, cfg, name, page, box, ref_dpi)
    elif cmd == "redo":
        t = table(root)
        for name in (rest or sorted(t)):
            if name not in t:
                print(f"{name}: not in figs/crops.tsv")
                continue
            page, box, dpi = t[name]
            crop(root, cfg, name, page, box, dpi)
    elif cmd == "montage":
        montage(root, rest[0] if rest else None)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
