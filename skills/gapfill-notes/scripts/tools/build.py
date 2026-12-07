# -*- coding: utf-8 -*-
"""Build the notes and report every problem a careful reader would notice.

  python tools/build.py s012            compile one section (sections/s012.tex) quickly:
                                        LaTeX errors and overfull boxes (lines running into the margin)
  python tools/build.py s012 --twice    the same, run twice (so that references inside the section resolve)
  python tools/build.py                 full build -> <output_basename>_Ver<version>.pdf in the project root
                                        (older versioned PDFs are deleted) and a log report:
                                        errors, overfull boxes (with the section file), undefined references
                                        (including hyperref's "Hyper reference ... undefined"), duplicate labels,
                                        missing characters (glyphs that did not print)
  python tools/build.py --release       full build, and if the report is clean: check that every section's
                                        summary box starts on the section's first page, then put the PDF and
                                        a dark (inverted) copy into releases/ (and "deliver_to", if set),
                                        deleting older versions there
  --allow-warnings                      release even if the report shows problems

Exit status is non-zero when something needs fixing.
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402

# Long log lines are not wrapped at 79 characters, so warnings can be parsed reliably.
TEX_ENV = {"max_print_line": "10000", "error_line": "254", "half_error_line": "238"}
HARMLESS_MISSING = ("U+007F",)  # luatex reports ^^? when measuring double accents; nothing is lost on paper


def run(cmd, root, log_to):
    env = os.environ.copy()
    env.update(TEX_ENV)
    with open(log_to, "w", encoding="utf-8", errors="replace") as out:
        return subprocess.run(cmd, cwd=root, env=env, stdout=out, stderr=subprocess.STDOUT).returncode


def read_log(path):
    return Path(path).read_text(encoding="utf-8", errors="replace") if Path(path).is_file() else ""


def parse_log(text):
    """Collect the things that need fixing from a LaTeX log."""
    rep = {"errors": [], "overfull": [], "undefined": [], "multiply": [], "missing": [], "harmless_missing": 0}
    current = "main"
    for line in text.splitlines():
        for m in re.finditer(r"\((?:\./)?sections/([^\s()]+?)\.tex", line):
            current = m.group(1)
        if re.match(r"^! ", line) or re.match(r"^[^\s:]+\.tex:\d+: ", line):
            rep["errors"].append(line.strip())
        elif line.startswith("Overfull \\hbox") or line.startswith("Overfull \\vbox"):
            rep["overfull"].append(f"[{current}] {line.strip()}")
        elif re.search(r"(Reference|Hyper reference|Citation) `[^']*' on page \S+ undefined", line):
            rep["undefined"].append(f"[{current}] {line.strip()}")
        elif re.search(r"Label `[^']*' multiply defined", line):
            rep["multiply"].append(line.strip())
        elif line.startswith("Missing character"):
            if any(h in line for h in HARMLESS_MISSING):
                rep["harmless_missing"] += 1
            else:
                rep["missing"].append(f"[{current}] {line.strip()}")
    return rep


def print_report(rep, limit=25):
    def show(title, items):
        print(f"{title}: {len(items)}")
        for x in items[:limit]:
            print("    " + x)
        if len(items) > limit:
            print(f"    ... ({len(items) - limit} more)")
    show("Errors", rep["errors"])
    show("Overfull boxes", rep["overfull"])
    show("Undefined references", sorted(set(rep["undefined"])))
    show("Multiply defined labels", sorted(set(rep["multiply"])))
    show("Missing characters (glyphs not printed)", sorted(set(rep["missing"])))
    if rep["harmless_missing"]:
        print(f"(Missing character U+007F x{rep['harmless_missing']}: harmless, ignored)")
    return bool(rep["errors"] or rep["overfull"] or rep["undefined"] or rep["multiply"] or rep["missing"])


def build_section(root, sec, twice):
    sec = Path(sec).stem
    if not (root / "sections" / f"{sec}.tex").is_file():
        sys.exit(f"sections/{sec}.tex not found")
    (root / "build").mkdir(exist_ok=True)
    cmd = ["lualatex", "-interaction=nonstopmode", "-halt-on-error", "-file-line-error",
           "-output-directory=build", f"-jobname=check_{sec}", f"\\def\\secfile{{{sec}}}\\input{{check}}"]
    for _ in range(2 if twice else 1):
        status = run(cmd, root, root / "build" / f"check_{sec}.stdout")
    rep = parse_log(read_log(root / "build" / f"check_{sec}.log"))
    if not twice:
        rep["undefined"] = []  # one pass: references are not resolved yet
    print(f"== {sec}: lualatex exit {status}")
    bad = print_report(rep)
    if status != 0 and not rep["errors"]:
        print(f"(see build/check_{sec}.log)")
    return 1 if (status != 0 or bad) else 0


def page_count(pdf):
    try:
        return gfconfig.pdf_page_count(pdf)
    except Exception:
        return None


def full_build(root, cfg):
    (root / "build").mkdir(exist_ok=True)
    if shutil.which("latexmk"):
        cmd = ["latexmk", "-g", "-lualatex", "-interaction=nonstopmode", "-file-line-error", "-outdir=build", "main.tex"]
        status = run(cmd, root, root / "build" / "main.stdout")
    else:  # no latexmk: three passes are enough for the table of contents and references
        cmd = ["lualatex", "-interaction=nonstopmode", "-file-line-error", "-output-directory=build", "main.tex"]
        for _ in range(3):
            status = run(cmd, root, root / "build" / "main.stdout")
    rep = parse_log(read_log(root / "build" / "main.log"))
    print(f"== main: exit {status}")
    bad = print_report(rep)
    pdf = root / "build" / "main.pdf"
    if not pdf.is_file():
        print("No PDF was produced (see build/main.log).")
        return 1, None
    ver = gfconfig.read_version(root)
    base = cfg["output_basename"]
    out = root / f"{base}_Ver{ver}.pdf"
    for old in root.glob(f"{base}_Ver*.pdf"):
        if old.name != out.name:
            try:
                old.unlink()
            except PermissionError:
                print(f"Could not delete {old.name} (open in a PDF viewer?)")
    try:
        shutil.copyfile(pdf, out)
    except PermissionError:
        print(f"Cannot write {out.name}: close it in your PDF viewer and build again.")
        return 1, None
    n = page_count(out)
    print(f"Output: {out.name}" + (f" ({n} pages)" if n else ""))
    return (1 if (status != 0 or bad) else 0), out


def brace_groups(s, i, n):
    """Read n balanced {...} groups starting at s[i]; return (list of contents, end index)."""
    out = []
    for _ in range(n):
        while i < len(s) and s[i] != "{":
            i += 1
        if i >= len(s):
            break
        depth, j = 0, i
        while j < len(s):
            if s[j] == "{":
                depth += 1
            elif s[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out.append(s[i + 1:j])
        i = j + 1
    return out, i


def summary_pages_ok(root):
    """Every section heading and the start of its summary box must be on the same page."""
    aux = read_log(root / "build" / "main.aux")
    page = {}
    for m in re.finditer(r"\\newlabel\{(sec|sumB):([^}]*)\}", aux):
        groups, _ = brace_groups(aux, m.end(), 1)
        if groups:
            inner, _ = brace_groups(groups[0], 0, 2)
            if len(inner) == 2:
                page[(m.group(1), m.group(2))] = inner[1]
    bad = [k for (kind, k) in page if kind == "sumB" and page.get(("sec", k)) != page[("sumB", k)]]
    missing = [k for (kind, k) in page if kind == "sec" and ("sumB", k) not in page]
    print("Summary box not starting on the section's first page: " + (", ".join(bad) if bad else "none"))
    if missing:
        print("Sections without a summary box: " + ", ".join(missing))
    return not bad and not missing


def sha1(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def release(root, cfg, pdf):
    ver = gfconfig.read_version(root)
    base = cfg["output_basename"]
    names = {k: v.format(basename=base, ver=ver) for k, v in cfg["release_names"].items()}
    patterns = {k: v.format(basename=base, ver="*") for k, v in cfg["release_names"].items()}
    want = ["normal"] + (["dark"] if cfg.get("make_dark_pdf", True) else [])

    rel = root / cfg["release_dir"]
    rel.mkdir(exist_ok=True)
    keep = {names[k] for k in want}

    def clean(folder):
        for k in want:
            for old in folder.glob(patterns[k]):
                if old.name not in keep:
                    old.unlink()
                    print(f"  removed old version: {old}")

    clean(rel)
    shutil.copyfile(pdf, rel / names["normal"])
    if "dark" in want:
        import invert_pdf
        invert_pdf.invert(pdf, rel / names["dark"])
    print("Release: " + ", ".join(str(Path(cfg["release_dir"]) / names[k]) for k in want))

    dest = cfg.get("deliver_to") or ""
    if dest:
        d = Path(os.path.expanduser(dest))
        if d.is_dir():
            clean(d)
            for k in want:
                shutil.copyfile(rel / names[k], d / names[k])
                if sha1(rel / names[k]) != sha1(d / names[k]):
                    print(f"  WARNING: copy differs: {d / names[k]}")
            print(f"  also copied to {d}")
        else:
            print(f"  deliver_to folder not found here, skipped: {d}")


def main():
    gfconfig.utf8_stdout()
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    flags = {a for a in sys.argv[1:] if a.startswith("--")}
    root = gfconfig.project_root()
    cfg = gfconfig.load_config(root)
    if args:
        sys.exit(build_section(root, args[0], "--twice" in flags))
    status, pdf = full_build(root, cfg)
    if "--release" not in flags:
        sys.exit(status)
    ok = summary_pages_ok(root)
    if (status != 0 or not ok) and "--allow-warnings" not in flags:
        print("Not released: fix the problems above (or pass --allow-warnings).")
        sys.exit(1)
    if pdf is None:
        sys.exit(1)
    release(root, cfg, pdf)


if __name__ == "__main__":
    main()
