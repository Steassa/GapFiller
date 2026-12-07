# -*- coding: utf-8 -*-
"""Source checks for the section files (run after writing or editing a section).

  python tools/check.py                    all sections, all checks
  python tools/check.py s012 s013          only these sections (cross-file checks still read all files)
  python tools/check.py --only longmath    only some checks (comma-separated)
  python tools/check.py --limit 20         another threshold for "long" inline math (default from gapfill.json, 16)

Checks ("error" = must fix, "review" = look at each hit and decide):
  tex       error   lone backslash at a line end (a collapsed \\\\), control characters (\\v turned into a
                    control code by a non-raw Python string), \\begin/\\end mismatch, unbalanced braces,
                    a \\mytag number used twice in one section, a book equation number tagged twice
  longmath  error   long formulas inside running text ($...$): longer than the limit in visible characters,
                    integrals/sums, fractions with long numerator or denominator, \\pd/\\od (tall fractions),
                    big delimiters. Put them on their own display line.
  refs      error   \\eqr{x} to a number that no section defines; a plain "(2.6)" in the text where \\eqr{2.6}
                    should be used
  summary   error   section without a summary box; book equations missing from the summary (or only there)
            review  summary without an enumerate of logic steps; align inside the summary (use gather*)
  problems  error   problem without a difficulty [1-5]; problem without \\solution after it
            review  statement that leans on another problem or on the body ("same as Problem 1", \\eqr in it)
  words     error   mentions of checking ("verified numerically", "Python", 検算 ...) - never write these
            review  "obviously", "it is easy to see", "similarly", 明らかに, 容易に, 同様に ... (is the calculation
                    really written out?), pointer words ("the latter", 前者 ...), grad/div/rot (use nabla)
  lists     review  itemize/enumerate in the body: only for genuinely parallel items, otherwise write prose
  eqnums    review  gaps in the book's equation numbers (an equation that may have been skipped)
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gfconfig  # noqa: E402

ALL = ["tex", "longmath", "refs", "summary", "problems", "words", "lists", "eqnums"]
DISPLAY_ENVS = r"(?:align|gather|equation|multline|eqnarray|flalign|alignat|displaymath)\*?"
NUM = r"[^{}]+"

SKIP_JA = ["明らかに", "明らかである", "明らかな", "容易に", "簡単な計算", "簡単に示せ", "同様にして", "同様に",
           "すぐにわかる", "すぐわかる", "直ちに", "自明", "計算は省略", "詳細は省略", "省略する", "確かめられる",
           "確かめた", "示すことができる"]
VERIFY_JA = ["数値的に確か", "数値計算で確か", "数値的に検証", "数値的に検算", "検算"]
POINTER_JA = ["前者", "後者", "第1の事実", "第一の事実", "第2の事実", "第二の事実", "上の結果から", "上の結果より"]
SKIP_EN = [r"\bobvious(ly)?\b", r"\bclearly\b", r"\bit is (easy|straightforward|simple|evident) to\b",
           r"\beasily (seen|shown|verified|checked|obtained)\b", r"\btrivial(ly)?\b", r"\bstraightforward\b",
           r"\bsimilarly\b", r"\bone (can|may) (easily )?(show|verify|check|see)\b",
           r"\bit can (easily )?be (shown|verified|checked|seen)\b", r"\bsimple (calculation|computation|algebra)\b",
           r"\bafter some algebra\b", r"\bwe omit\b", r"\bleft to the reader\b", r"\bwe (have )?checked\b"]
VERIFY_EN = [r"\bnumerical(ly)? (verif|check|confirm)", r"\b(verified|checked|confirmed) numerically\b",
             r"\bsanity[- ]check", r"\b(python|sympy|mpmath|mathematica|matlab|numpy)\b"]
POINTER_EN = [r"\bthe (former|latter)\b", r"\bthe (first|second|third) fact\b", r"\bthe above result\b"]
NOTATION = [r"\\(?:operatorname|mathrm|mathbf|textrm|text|rm)\s*\{\s*(?:grad|div|rot|curl)\s*\}",
            r"\\(?:grad|div|rot|curl)(?![A-Za-z])"]
LEAN_JA = [r"問題\s*\d+\s*(と同じ|の設定|と同様)", "前の問題", "上の問題", "同じ設定", "同じ条件", "本文の"]
LEAN_EN = [r"\b(same|as) (as )?(in )?problem \d+", r"\bprevious problem\b", r"\bsame (setup|setting|conditions?)\b",
           r"\bas above\b"]


class Report:
    def __init__(self):
        self.items = {c: [] for c in ALL}

    def add(self, check, level, where, msg):
        self.items[check].append((level, where, msg))

    def print(self, selected):
        nerr = nrev = 0
        for c in selected:
            its = self.items[c]
            e = sum(1 for x in its if x[0] == "error")
            r = len(its) - e
            nerr += e
            nrev += r
            print(f"== {c}: {e} error(s), {r} to review")
            for level, where, msg in its:
                print(f"  [{level}] {where}: {msg}")
        print(f"Total: {nerr} error(s), {nrev} to review")
        return nerr


def line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def blank(text, spans):
    """Replace the spans by spaces, keeping newlines (so line numbers stay right)."""
    chars = list(text)
    for a, b in spans:
        for i in range(a, b):
            if chars[i] != "\n":
                chars[i] = " "
    return "".join(chars)


def strip_comments(text):
    return re.sub(r"(?m)(?<!\\)%.*$", lambda m: " " * len(m.group(0)), text)


def display_spans(text):
    sp = [m.span() for m in re.finditer(r"\\begin\{(" + DISPLAY_ENVS + r")\}.*?\\end\{\1\}", text, re.S)]
    sp += [m.span() for m in re.finditer(r"\\\[.*?\\\]", text, re.S)]
    sp += [m.span() for m in re.finditer(r"\$\$.*?\$\$", text, re.S)]
    return sp


def inline_math(text):
    """(start, content) of $...$ and \\(...\\) in a text whose comments and displays are already blanked."""
    out = [(m.start(), m.group(1)) for m in re.finditer(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$", text, re.S)]
    out += [(m.start(), m.group(1)) for m in re.finditer(r"\\\((.+?)\\\)", text, re.S)]
    return out


def prose(text):
    """Text with comments, display math and inline math blanked."""
    t = strip_comments(text)
    t = blank(t, display_spans(t))
    spans = [m.span() for m in re.finditer(r"(?<![\\$])\$(?!\$)(.+?)(?<![\\$])\$", t, re.S)]
    spans += [m.span() for m in re.finditer(r"\\\((.+?)\\\)", t, re.S)]
    return blank(t, spans)


# ---------------------------------------------------------------- long inline math
def vislen(s):
    t = re.sub(r"\\(left|right|bigl|bigr|Bigl|Bigr|big|Big|,|;|!|:|quad|qquad)(?![A-Za-z])", "", s)
    t = re.sub(r"\\(mathrm|mathbf|bm|boldsymbol|text|operatorname|mathcal|mathscr)\s*\{([^{}]*)\}",
               lambda m: m.group(2) if m.group(1) == "text" else "X", t)
    t = re.sub(r"\\[A-Za-z]+", "X", t)
    t = re.sub(r"[{}\s]", "", t)
    return len(t)


def frac_args(s):
    res = []
    for m in re.finditer(r"\\[td]?frac(?![A-Za-z])", s):
        i, parts = m.end(), []
        for _ in range(2):
            while i < len(s) and s[i] == " ":
                i += 1
            if i >= len(s):
                break
            if s[i] == "{":
                d, j = 0, i
                while j < len(s):
                    d += (s[j] == "{") - (s[j] == "}")
                    if d == 0:
                        break
                    j += 1
                parts.append(s[i + 1:j])
                i = j + 1
            elif s[i] == "\\":
                mm = re.match(r"\\[A-Za-z]+", s[i:])
                parts.append(mm.group(0) if mm else s[i])
                i += mm.end() if mm else 1
            else:
                parts.append(s[i])
                i += 1
        res.append(parts)
    return res


def long_reason(m, limit):
    s = m.strip()
    if re.search(r"\\(int|iint|iiint|oint|sum|prod|lim)(?![A-Za-z])", s) and vislen(s) > 10:
        return "integral/sum/limit"
    if re.search(r"\\(pd|od|pdd|odd|pdm|dfrac)(?![A-Za-z])", s):
        return "tall fraction"
    if re.search(r"\\(Bigl|Bigr|biggl|biggr|Bigg|left)(?![A-Za-z])", s):
        return "big delimiters"
    for parts in frac_args(s):
        if any(vislen(p) > 2 for p in parts):
            return "long fraction"
    if vislen(s) > limit:
        return f"{vislen(s)} visible characters"
    return None


def check_longmath(rep, f, text, limit):
    t = strip_comments(text)
    t = blank(t, display_spans(t))
    for pos, m in inline_math(t):
        why = long_reason(m, limit)
        if why:
            rep.add("longmath", "error", f"{f.name}:{line_of(t, pos)}", f"${' '.join(m.split())}$  ({why})")


# ---------------------------------------------------------------- tex sanity
def check_tex(rep, f, text):
    for i, line in enumerate(text.splitlines(), 1):
        s = line.rstrip("\r\n ")
        m = re.search(r"(\\+)$", s)
        if m and len(m.group(1)) % 2 == 1:
            rep.add("tex", "error", f"{f.name}:{i}", "lone backslash at the end of the line (a collapsed \\\\?)")
        if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", line):
            rep.add("tex", "error", f"{f.name}:{i}", f"control character in {line.strip()[:60]!r}")
    t = strip_comments(text)
    begins = re.findall(r"\\begin\{([^}]*)\}", t)
    ends = re.findall(r"\\end\{([^}]*)\}", t)
    for env in sorted(set(begins) | set(ends)):
        if begins.count(env) != ends.count(env):
            rep.add("tex", "error", f.name, f"\\begin{{{env}}} x{begins.count(env)} but \\end{{{env}}} x{ends.count(env)}")
    u = re.sub(r"\\[{}\\]", "", t)
    depth = 0
    for i, line in enumerate(u.splitlines(), 1):
        for ch in line:
            depth += (ch == "{") - (ch == "}")
            if depth < 0:
                rep.add("tex", "error", f"{f.name}:{i}", "a } without a matching {")
                depth = 0
    if depth > 0:
        rep.add("tex", "error", f.name, f"{depth} unclosed {{")
    tags = re.findall(r"\\mytag\{(" + NUM + r")\}", t)
    for x in sorted({x for x in tags if tags.count(x) > 1}):
        rep.add("tex", "error", f.name, f"\\mytag{{{x}}} is used {tags.count(x)} times in this section")


# ---------------------------------------------------------------- summary
def split_summary(text):
    i, j = text.find("\\begin{summary}"), text.find("\\end{summary}")
    if i < 0 or j < 0:
        return None, text
    return text[i:j], text[:i] + text[j:]


def check_summary(rep, f, text):
    t = strip_comments(text)
    if "\\notesection" not in t:
        return
    summ, body = split_summary(t)
    if summ is None:
        rep.add("summary", "error", f.name, "no summary box (\\begin{summary} ... \\end{summary})")
        return
    in_body = set(re.findall(r"\\(?:eqtag|eqanchor)\{(" + NUM + r")\}", body))
    in_sum = set(re.findall(r"\\eqtags?\{(" + NUM + r")\}", summ))
    only_sum = set(re.findall(r"\\eqtag\{(" + NUM + r")\}", summ))
    for x in sorted(in_body - in_sum, key=numkey):
        rep.add("summary", "error", f.name, f"({x}) is in the body but not in the summary (add \\eqtags{{{x}}})")
    for x in sorted(in_sum - in_body - only_sum, key=numkey):
        rep.add("summary", "error", f.name, f"\\eqtags{{{x}}} in the summary has no \\eqtag{{{x}}} in the body")
    if "\\begin{enumerate}" not in summ:
        rep.add("summary", "review", f.name, "the logic of the section is usually an enumerate of steps")
    if re.search(r"\\begin\{align", summ):
        rep.add("summary", "review", f.name, "align in the summary: centre separate equations with gather*")


# ---------------------------------------------------------------- problems
def check_problems(rep, f, text):
    t = strip_comments(text)
    starts = list(re.finditer(r"\\begin\{problem\}\{([^}]*)\}(\[([^\]]*)\])?", t))
    for k, m in enumerate(starts):
        where = f"{f.name}:{line_of(t, m.start())}"
        stars = m.group(3)
        if not stars or not stars.strip().isdigit() or not 1 <= int(stars) <= 5:
            rep.add("problems", "error", where, f"Problem {m.group(1)} has no difficulty: \\begin{{problem}}{{{m.group(1)}}}[1-5]")
        end = t.find("\\end{problem}", m.end())
        if end < 0:
            continue
        nxt = starts[k + 1].start() if k + 1 < len(starts) else len(t)
        if "\\solution" not in t[end:nxt]:
            rep.add("problems", "error", where, f"Problem {m.group(1)} has no \\solution after it")
        stmt = t[m.end():end]
        if re.search(r"\\(eqr|myref|myrefsec|ref)\{", stmt):
            rep.add("problems", "review", where, "the statement refers to the body: is the equation itself written in it?")
        for p in LEAN_JA + LEAN_EN:
            mm = re.search(p, stmt, re.I)
            if mm:
                rep.add("problems", "review", where, f"'{mm.group(0)}': make the statement self-contained")


# ---------------------------------------------------------------- words
def check_words(rep, f, text, nabla):
    p = prose(text)
    raw = strip_comments(text)
    for i, line in enumerate(p.splitlines(), 1):
        where = f"{f.name}:{i}"
        for w in VERIFY_JA:
            if w in line:
                rep.add("words", "error", where, f"'{w}': do not mention checking/verification in the note")
        for pat in VERIFY_EN:
            m = re.search(pat, line, re.I)
            if m:
                rep.add("words", "error", where, f"'{m.group(0)}': do not mention checking/verification in the note")
        for w in SKIP_JA:
            if w in line:
                rep.add("words", "review", where, f"'{w}': is the calculation actually written out here?")
                break
        for pat in SKIP_EN:
            m = re.search(pat, line, re.I)
            if m:
                rep.add("words", "review", where, f"'{m.group(0)}': is the calculation actually written out here?")
                break
        for w in POINTER_JA:
            if w in line:
                rep.add("words", "review", where, f"'{w}': say what it refers to")
        for pat in POINTER_EN:
            m = re.search(pat, line, re.I)
            if m:
                rep.add("words", "review", where, f"'{m.group(0)}': say what it refers to")
    if nabla:
        for i, line in enumerate(raw.splitlines(), 1):
            for pat in NOTATION:
                m = re.search(pat, line)
                if m:
                    rep.add("words", "review", f"{f.name}:{i}", f"'{m.group(0)}': use nabla (\\nabla f, \\nabla\\cdot, \\nabla\\times)")


# ---------------------------------------------------------------- lists
def check_lists(rep, f, text):
    t = strip_comments(text)
    summ, _ = split_summary(t)
    a = t.find("\\begin{summary}")
    b = a + len(summ) if summ is not None else -1
    for m in re.finditer(r"\\begin\{(itemize|enumerate)\}", t):
        if a <= m.start() <= b:
            continue
        rep.add("lists", "review", f"{f.name}:{line_of(t, m.start())}",
                f"{m.group(1)} in the body: genuinely parallel items? Otherwise write it as prose")


# ---------------------------------------------------------------- cross-file: refs and numbers
def numkey(x):
    m = re.match(r"^(.*?)(\d+)([A-Za-z]*)$", x)
    return (m.group(1), int(m.group(2)), m.group(3)) if m else (x, 0, "")


def check_refs(rep, files, texts, selected_files):
    defined = {}
    for f in files:
        t = strip_comments(texts[f])
        for x in re.findall(r"\\(?:eqtag|eqanchor)\{(" + NUM + r")\}", t):
            defined.setdefault(x, []).append(f.name)
    for x, where in sorted(defined.items(), key=lambda kv: numkey(kv[0])):
        if len(where) > 1:
            rep.add("tex", "error", ", ".join(where), f"book equation ({x}) is tagged {len(where)} times (duplicate label)")
    for f in selected_files:
        t = strip_comments(texts[f])
        for m in re.finditer(r"\\eqr\{(" + NUM + r")\}", t):
            if m.group(1) not in defined:
                rep.add("refs", "error", f"{f.name}:{line_of(t, m.start())}",
                        f"\\eqr{{{m.group(1)}}}: no section has \\eqtag/\\eqanchor{{{m.group(1)}}} (yet)")
        p = prose(texts[f])
        for i, line in enumerate(p.splitlines(), 1):
            if re.match(r"\s*\\(notesection|notechapter|chapter|section|subsection|subsubsection|paragraph)", line):
                continue
            for m in re.finditer(r"(?<![\w{])\((\d+(?:\.\d+)*[a-z]?)\)", line):
                if m.group(1) in defined:
                    rep.add("refs", "error", f"{f.name}:{i}", f"plain ({m.group(1)}): write \\eqr{{{m.group(1)}}}")
    return defined


def check_eqnums(rep, defined):
    groups = {}
    for x in defined:
        prefix, n, _ = numkey(x)
        groups.setdefault(prefix, set()).add(n)
    for prefix, ns in sorted(groups.items()):
        if not ns or max(ns) > 400:
            continue
        miss = sorted(set(range(1, max(ns) + 1)) - ns)
        if miss:
            rep.add("eqnums", "review", f"({prefix}*)", "no equation " + ", ".join(f"({prefix}{n})" for n in miss)
                    + " - check against the book")


def main():
    gfconfig.utf8_stdout()
    argv = sys.argv[1:]
    only, limit, names = None, None, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--only":
            only = argv[i + 1].split(",")
            i += 2
            continue
        if a == "--limit":
            limit = int(argv[i + 1])
            i += 2
            continue
        names.append(a)
        i += 1
    root = gfconfig.project_root()
    cfg = gfconfig.load_config(root)
    limit = limit or int(cfg.get("inline_math_limit", 16))
    selected = only or ALL
    for c in selected:
        if c not in ALL:
            sys.exit(f"unknown check {c}; choose from {','.join(ALL)}")
    files = gfconfig.section_files(root)
    chosen = gfconfig.section_files(root, names) if names else files
    texts = {f: f.read_text(encoding="utf-8") for f in set(files) | set(chosen)}
    rep = Report()
    for f in chosen:
        text = texts[f]
        if "tex" in selected:
            check_tex(rep, f, text)
        if "longmath" in selected:
            check_longmath(rep, f, text, limit)
        if "summary" in selected:
            check_summary(rep, f, text)
        if "problems" in selected:
            check_problems(rep, f, text)
        if "words" in selected:
            check_words(rep, f, text, cfg.get("nabla_notation", True))
        if "lists" in selected:
            check_lists(rep, f, text)
    if {"refs", "tex", "eqnums"} & set(selected):
        sub = Report()
        defined = check_refs(sub, files, texts, chosen)
        if "refs" in selected:
            rep.items["refs"] += sub.items["refs"]
        if "tex" in selected:
            rep.items["tex"] += sub.items["tex"]
        if "eqnums" in selected:
            check_eqnums(rep, defined)
    print(f"checked {len(chosen)} file(s)")
    sys.exit(1 if rep.print(selected) else 0)


if __name__ == "__main__":
    main()
