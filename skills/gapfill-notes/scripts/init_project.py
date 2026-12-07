# -*- coding: utf-8 -*-
"""Create a new gap-filling notes project for one book.

  python <skill>/scripts/init_project.py --dir <new folder> --lang ja|en|<code>
      --title "<title of the note>" --book-title "<book title>" --book-author "<author(s)>"
      [--book-edition "<edition, publisher, year>"] [--book-pdf <path>] [--copy-pdf] [--offset <N>]
      [--basename <file name for the PDFs>] [--chapter1 "<title>"] [--section1 "<title>"]
      [--into-existing]

What it does: copies the LaTeX template, the policy (NOTE_POLICY.md), the progress file (PROGRESS.md), a CLAUDE.md
for future sessions, and the tools (tools/*.py) into the new folder, fills in the book's data, and writes
gapfill.json (the project settings; its presence marks the folder as a notes project).

Safety: it never overwrites a file. It refuses to run
  - if the folder or any folder above it contains a file named ".no-gapfill-notes" (the owner has opted out:
    that place has its own way of making notes), and
  - if the folder already exists and is not empty, unless --into-existing is given (then only missing files are added).
"""
import argparse
import datetime
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
TEMPLATE = SKILL / "assets" / "template"
TOOLS = HERE / "tools"
OPT_OUT = ".no-gapfill-notes"
TEX_SPECIAL = {"&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_", "$": r"\$"}


def utf8():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def find_opt_out(path):
    p = path.resolve()
    for d in [p, *p.parents]:
        if (d / OPT_OUT).is_file():
            return d / OPT_OUT
    return None


def tex_escape(s):
    return "".join(TEX_SPECIAL.get(c, c) for c in s)


def fill(text, values, tex):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", tex_escape(v) if tex else v)
    return text


def main():
    utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dir", required=True)
    ap.add_argument("--lang", default="en", help="ja for Japanese notes; en (or any other code) uses the English template")
    ap.add_argument("--title", required=True, help="title of the note, e.g. 'Gap-filling notes for Goldstein, Classical Mechanics'")
    ap.add_argument("--book-title", required=True)
    ap.add_argument("--book-author", required=True)
    ap.add_argument("--book-edition", default="")
    ap.add_argument("--book-pdf", default="")
    ap.add_argument("--copy-pdf", action="store_true", help="copy the PDF into book/ (ignored by git)")
    ap.add_argument("--offset", type=int, default=0, help="PDF page minus book page (e.g. 10 if book p.1 is PDF p.11)")
    ap.add_argument("--basename", default="", help="name of the output PDFs (ASCII recommended)")
    ap.add_argument("--chapter1", default="")
    ap.add_argument("--section1", default="")
    ap.add_argument("--into-existing", action="store_true")
    a = ap.parse_args()

    target = Path(a.dir).expanduser()
    stop = find_opt_out(target if target.exists() else target.parent)
    if stop:
        msg = stop.read_text(encoding="utf-8", errors="replace").strip()
        sys.exit(f"Refused: {stop} exists - this place has opted out of the gapfill-notes skill.\n{msg}")
    if target.exists() and any(target.iterdir()) and not a.into_existing:
        sys.exit(f"Refused: {target} exists and is not empty. Choose a new folder, or pass --into-existing "
                 "to add only the files that are missing (nothing is overwritten).")
    for d in [target.resolve(), *target.resolve().parents]:
        for name in ("CLAUDE.md", "AGENTS.md"):
            if (d / name).is_file() and d != target.resolve():
                print(f"Note: {d / name} exists above the new folder. If it describes another way of making notes, "
                      "make sure the user wants this project here.")
                break

    lang = "ja" if a.lang.lower() == "ja" else "en"
    today = datetime.date.today()
    date_text = f"{today.year}年{today.month}月{today.day}日" if lang == "ja" else today.strftime("%d %B %Y").lstrip("0")
    basename = a.basename or re.sub(r"[^A-Za-z0-9]+", "_", a.book_title).strip("_")[:40] or "notes"

    target.mkdir(parents=True, exist_ok=True)
    pdf_cfg = ""
    if a.book_pdf:
        src = Path(a.book_pdf).expanduser().resolve()
        if not src.is_file():
            sys.exit(f"PDF not found: {src}")
        if a.copy_pdf:
            (target / "book").mkdir(exist_ok=True)
            dst = target / "book" / src.name
            if not dst.exists():
                shutil.copyfile(src, dst)
            pdf_cfg = f"book/{src.name}"
        else:
            try:
                pdf_cfg = src.relative_to(target.resolve()).as_posix()
            except ValueError:
                pdf_cfg = str(src)

    values = {
        "NOTE_TITLE": a.title, "BOOK_TITLE": a.book_title, "BOOK_AUTHOR": a.book_author,
        "BOOK_EDITION": a.book_edition, "BOOK_PDF": pdf_cfg or "(not set)", "PAGE_OFFSET": str(a.offset),
        "DATE": today.isoformat(), "DATE_TEXT": date_text,
        "CHAPTER1_TITLE": a.chapter1 or ("第1章の題" if lang == "ja" else "Title of chapter 1"),
        "SECTION1_TITLE": a.section1 or ("第1節の題" if lang == "ja" else "Title of section 1"),
    }

    made, kept = [], []

    def put(rel, text=None, src=None):
        dst = target / rel
        if dst.exists():
            kept.append(rel)
            return
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src is not None:
            shutil.copyfile(src, dst)
        else:
            dst.write_text(text, encoding="utf-8", newline="\n")
        made.append(rel)

    for base in (TEMPLATE / "common", TEMPLATE / lang):
        for f in sorted(base.rglob("*")):
            if f.is_dir():
                continue
            rel = f.relative_to(base).as_posix()
            if rel == "gitignore":
                rel = ".gitignore"
            if rel.endswith(".template"):
                rel = rel[: -len(".template")]
            text = f.read_text(encoding="utf-8")
            put(rel, fill(text, values, tex=rel.endswith(".tex")))
    for f in sorted(TOOLS.glob("*.py")):
        put(f"tools/{f.name}", src=f)
    (target / "figs").mkdir(exist_ok=True)

    cfg = {
        "note_language": a.lang.lower(),
        "book_pdf": pdf_cfg,
        "pdf_page_offset": a.offset,
        "output_basename": basename,
        "release_dir": "releases",
        "release_names": {"normal": "{basename}_v{ver}.pdf",
                          "dark": "{basename}_反転_v{ver}.pdf" if lang == "ja" else "{basename}_dark_v{ver}.pdf"},
        "make_dark_pdf": True,
        "deliver_to": "",
        "inline_math_limit": 16,
        "nabla_notation": True,
    }
    if (target / "gapfill.json").exists():
        kept.append("gapfill.json")
    else:
        (target / "gapfill.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        made.append("gapfill.json")

    print(f"Project: {target.resolve()}")
    print(f"  created {len(made)} file(s)" + (f", kept {len(kept)} existing: {', '.join(kept)}" if kept else ""))
    if lang == "en" and a.lang.lower() != "en":
        print(f"  Language '{a.lang}': the English template was used. Translate the words in language.tex and "
              "titlepage.tex, and set up fonts/hyphenation for the language there.")
    print("Next: read NOTE_POLICY.md and PROGRESS.md in the new folder; fill main.tex with the book's chapters and "
          "sections; python tools/progress.py sync; python tools/build.py example (to see the model section).")


if __name__ == "__main__":
    main()
