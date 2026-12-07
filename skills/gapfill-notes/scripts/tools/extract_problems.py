# -*- coding: utf-8 -*-
"""Collect every problem statement (without solutions) into one PDF, to read the problems as a problem book.

  python tools/extract_problems.py            -> build/problems_only.pdf

A problem statement must be understandable on its own: setup, symbols, units, approximations and the
equations it starts from are written inside the box. While reading the PDF, look for "??" (a reference into
the body that is not in this PDF) and for statements that only make sense after reading the section.
The script also lists the statements that contain references (\\eqr, \\myref, \\ref ...).
"""
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402


def sections_in_order(root):
    s = (root / "main.tex").read_text(encoding="utf-8")
    s = re.sub(r"(?m)(?<!\\)%.*$", "", s)
    files = re.findall(r"\\NoteSec\{([^}]*)\}", s)
    return [root / "sections" / f"{f}.tex" for f in files if (root / "sections" / f"{f}.tex").is_file()]


def main():
    gfconfig.utf8_stdout()
    root = gfconfig.project_root()
    out = ["\\input{preamble}", "\\input{version}",
           "\\renewcommand{\\notesection}[3]{\\xdef\\GFcur{#1}\\par\\bigskip\\noindent"
           "{\\large\\GFheadfont\\GFsectionlabel{#1}\\quad #2}\\par\\medskip}",
           "\\begin{document}"]
    n, refs = 0, []
    for f in sections_in_order(root):
        t = re.sub(r"(?m)(?<!\\)%.*$", "", f.read_text(encoding="utf-8"))
        probs = re.findall(r"\\begin\{problem\}.*?\\end\{problem\}", t, re.S)
        if not probs:
            continue
        head = re.search(r"\\notesection\{[^}]*\}\{[^}]*\}\{[^}]*\}", t)
        if head:
            out.append(head.group(0))
        for pr in probs:
            out.append(pr)
            n += 1
            if re.search(r"\\(eqr|myref|myrefsec|ref)\{", pr):
                title = re.match(r"\\begin\{problem\}\{([^}]*)\}", pr)
                refs.append(f"{f.name}: Problem {title.group(1) if title else '?'}")
    out.append("\\end{document}")
    (root / "build").mkdir(exist_ok=True)
    (root / "build" / "problems_only.tex").write_text("\n".join(out) + "\n", encoding="utf-8")
    if n == 0:
        print("no problems yet")
        return
    env = os.environ.copy()
    env["max_print_line"] = "10000"
    cmd = ["lualatex", "-interaction=nonstopmode", "-output-directory=build", "build/problems_only.tex"]
    for _ in range(2):
        r = subprocess.run(cmd, cwd=root, env=env, capture_output=True, text=True, errors="replace")
    pdf = root / "build" / "problems_only.pdf"
    print(f"{n} problems -> {pdf}" if pdf.is_file() else "build failed: see build/problems_only.log")
    if refs:
        print("Statements with references (make sure the referenced equations are written in the statement):")
        for x in refs:
            print("  " + x)
    sys.exit(0 if r.returncode == 0 else 1)


if __name__ == "__main__":
    main()
