# -*- coding: utf-8 -*-
"""Keep the section table in PROGRESS.md up to date.

  python tools/progress.py sync
        add a row for every \\NoteSec in main.tex that is not in the table yet (in main.tex order)
  python tools/progress.py set 12 done "Problems 1-3" "derived (12.4) by parts; typo in (12.7) noted"
        set the status (and optionally the problems and notes cells) of section 12
  python tools/progress.py next
        print the first section that is not done

The table is the first Markdown table in PROGRESS.md whose header has a status column
("Status" or 状態). Columns are found by their header names (English or Japanese). Do not put "|" in a cell.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402

HEAD = {
    "status": ("status", "状態"), "problems": ("problems", "問題"), "notes": ("notes", "備考"),
    "chapter": ("ch.", "chapter", "章"), "title": ("title", "節題", "題"),
    "book": ("book pp.", "book p", "原書p", "原書 p"), "pdf": ("pdf pp.", "pdf p", "pdfp"),
}
DONE = ("done", "済")


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def fmt(cs):
    return "| " + " | ".join(cs) + " |"


def find_table(lines):
    for i, l in enumerate(lines):
        if l.lstrip().startswith("|"):
            hs = [h.lower() for h in cells(l)]
            if any(h in HEAD["status"] for h in hs):
                j = i + 2
                while j < len(lines) and lines[j].lstrip().startswith("|"):
                    j += 1
                cols = {k: next((n for n, h in enumerate(hs) if h in names), None) for k, names in HEAD.items()}
                return i, j, hs, cols
    sys.exit("PROGRESS.md: no table with a Status / 状態 column")


def main_tex_sections(root):
    s = (root / "main.tex").read_text(encoding="utf-8")
    s = re.sub(r"(?m)(?<!\\)%.*$", "", s)
    out, chap = [], ""
    for m in re.finditer(r"\\NoteChap\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}|\\NoteSec\{([^}]*)\}\{([^}]*)\}\{([^}]*)\}", s):
        if m.group(1) is not None:
            chap = m.group(1)
        else:
            out.append((m.group(5), chap, m.group(6)))
    return out


def main():
    gfconfig.utf8_stdout()
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = gfconfig.project_root()
    cfg = gfconfig.load_config(root)
    ja = cfg.get("note_language") == "ja"
    p = root / "PROGRESS.md"
    lines = p.read_text(encoding="utf-8").splitlines()
    a, b, hs, cols = find_table(lines)
    rows = [cells(l) for l in lines[a + 2:b]]
    cmd = sys.argv[1]
    if cmd == "set":
        key, status = sys.argv[2], sys.argv[3]
        extra = sys.argv[4:6]
        if any("|" in x for x in [status, *extra]):
            sys.exit('a cell may not contain "|"')
        hit = False
        for r in rows:
            if r and r[0] == key:
                r[cols["status"]] = status
                if len(extra) > 0 and cols["problems"] is not None:
                    r[cols["problems"]] = extra[0]
                if len(extra) > 1 and cols["notes"] is not None:
                    r[cols["notes"]] = extra[1]
                hit = True
        if not hit:
            sys.exit(f"section {key} is not in the table (run: python tools/progress.py sync)")
    elif cmd == "sync":
        have = {r[0] for r in rows if r}
        new = []
        for key, chap, title in main_tex_sections(root):
            if key in have:
                continue
            r = [""] * len(hs)
            r[0] = key
            if cols["chapter"] is not None:
                r[cols["chapter"]] = chap
            if cols["title"] is not None:
                r[cols["title"]] = title
            r[cols["status"]] = "未" if ja else "todo"
            new.append(r)
        order = {k: n for n, (k, _, _) in enumerate(main_tex_sections(root))}
        rows = sorted(rows + new, key=lambda r: order.get(r[0], 10 ** 6))
        print(f"added {len(new)} row(s)")
    elif cmd == "next":
        for r in rows:
            if r and r[cols["status"]] not in DONE:
                print(fmt(r))
                return
        print("all sections are done")
        return
    else:
        sys.exit(__doc__)
    lines[a + 2:b] = [fmt(r) for r in rows]
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    if cmd == "set":
        print(f"updated: {sys.argv[2]}")


if __name__ == "__main__":
    main()
