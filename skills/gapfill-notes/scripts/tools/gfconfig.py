# -*- coding: utf-8 -*-
"""Shared helpers for the gap-filling-notes tools.

Every tool in this folder lives in <project>/tools/ and uses this module to find the project
root (the folder that holds gapfill.json), read the configuration, read the version number,
and render pages of the book's PDF.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULTS = {
    "note_language": "en",
    "book_pdf": "",
    "pdf_page_offset": 0,
    "output_basename": "notes",
    "release_dir": "releases",
    "release_names": {"normal": "{basename}_v{ver}.pdf", "dark": "{basename}_dark_v{ver}.pdf"},
    "make_dark_pdf": True,
    "deliver_to": "",
    "inline_math_limit": 16,
    "nabla_notation": True,
}


def utf8_stdout():
    """Print UTF-8 even on a Windows console (Japanese messages, ★ etc.)."""
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def project_root():
    """The project root: the folder above tools/ if it has gapfill.json, else search upward from cwd."""
    here = Path(__file__).resolve().parent.parent
    if (here / "gapfill.json").is_file():
        return here
    p = Path.cwd().resolve()
    for d in [p, *p.parents]:
        if (d / "gapfill.json").is_file():
            return d
    sys.exit("gapfill.json not found. Run the tools inside a notes project created by init_project.py.")


def load_config(root=None):
    root = root or project_root()
    cfg = dict(DEFAULTS)
    with open(root / "gapfill.json", encoding="utf-8") as f:
        cfg.update(json.load(f))
    names = dict(DEFAULTS["release_names"])
    names.update(cfg.get("release_names") or {})
    cfg["release_names"] = names
    return cfg


def read_version(root=None):
    """Version from version.tex (\\newcommand{\\NoteVersion}{0.8.1}). Any number of parts is allowed."""
    root = root or project_root()
    s = (root / "version.tex").read_text(encoding="utf-8")
    m = re.search(r"\\newcommand\{\\NoteVersion\}\{([^}]*)\}", s)
    if not m:
        sys.exit("version.tex: \\NoteVersion not found")
    return m.group(1).strip()


def version_key(text):
    """'0.8.1' -> (0, 8, 1) for sorting versions (so that 0.10 > 0.9)."""
    try:
        return tuple(int(x) for x in text.split("."))
    except ValueError:
        return (-1,)


def book_pdf(cfg, root=None):
    root = root or project_root()
    p = cfg.get("book_pdf") or ""
    if not p:
        sys.exit('gapfill.json: "book_pdf" is empty. Put the path of the book\'s PDF there.')
    path = Path(p)
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        sys.exit(f"Book PDF not found: {path}")
    return path


def _pymupdf():
    try:
        import pymupdf  # noqa: F401
        return pymupdf
    except ImportError:
        try:
            import fitz as pymupdf  # older name
            return pymupdf
        except ImportError:
            return None


def pdf_page_count(pdf):
    mu = _pymupdf()
    if mu:
        with mu.open(str(pdf)) as d:
            return d.page_count
    if shutil.which("pdfinfo"):
        out = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, errors="replace").stdout
        m = re.search(r"^Pages:\s+(\d+)", out, re.M)
        if m:
            return int(m.group(1))
    return None


def render_page(pdf, page, dpi, out_png, gray=True):
    """Render one page (1-based PDF page number) to PNG. Uses PyMuPDF if installed, else pdftoppm."""
    out_png = Path(out_png)
    out_png.parent.mkdir(parents=True, exist_ok=True)
    mu = _pymupdf()
    if mu:
        with mu.open(str(pdf)) as d:
            pix = d[page - 1].get_pixmap(dpi=dpi, colorspace=mu.csGRAY if gray else mu.csRGB)
            pix.save(str(out_png))
        return out_png
    if shutil.which("pdftoppm"):
        cmd = ["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", "-singlefile"]
        if gray:
            cmd.insert(1, "-gray")
        cmd += [str(pdf), str(out_png.with_suffix(""))]
        subprocess.run(cmd, check=True)
        return out_png
    sys.exit("Rendering PDF pages needs PyMuPDF (pip install pymupdf) or pdftoppm (poppler-utils).")


def section_files(root, names=None):
    """sections/*.tex in order, or the ones named (s012, s012.tex, sections/s012.tex)."""
    sec = root / "sections"
    if not names:
        return sorted(sec.glob("*.tex"))
    out = []
    for n in names:
        p = Path(n)
        if p.suffix != ".tex":
            p = p.with_suffix(".tex")
        if not p.is_file():
            p = sec / p.name
        if not p.is_file():
            sys.exit(f"No such section file: {n}")
        out.append(p)
    return out
