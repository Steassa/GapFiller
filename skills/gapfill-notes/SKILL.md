---
name: gapfill-notes
description: >-
  Write "gap-filling" study notes (行間補完ノート) for a physics or mathematics textbook: a LaTeX→PDF companion,
  read beside the book, that writes out one step per line every derivation the book skips ("obviously", "it is easy
  to see", "a simple calculation gives"), summarizes each section's argument in its own words (no translation), and
  turns the end-of-section problems into a self-contained, difficulty-rated problem book with complete solutions.
  Bundled tools render scanned pages, crop figures, and check the result (long inline formulas, overfull lines,
  missing equation numbers, unrated problems, undefined references). Use it whenever someone wants to fill in the
  steps of a textbook, write derivation notes or worked solutions for a book section by section, or start or continue
  such a notes project — including requests like 行間を埋めたい, 行間補完ノートを作って, 教科書の式変形を補って,
  演習問題の詳しい解答を作って — even if they never say "skill". Not for a single homework question or for translating
  a book.
license: MIT
compatibility: >-
  Needs a shell with Python 3.9+, LuaLaTeX (TeX Live or MiKTeX; latexmk recommended; luatexja and the Harano Aji fonts
  for Japanese notes), PyMuPDF or pdftoppm (poppler) to read PDF pages, and NumPy + Pillow for cropping figures.
---

# Gap-filling notes for textbooks

A gap-filling note is a companion to one book. Where the book says "obviously" or "a simple calculation gives", the
note shows the calculation: which equation goes into which, how terms are collected, which approximation drops which
term — one step per line, each line labelled with what was done. Each section opens with a summary of the argument in
the note-writer's own words, and the book's problems come back as a problem book with full solutions.

The value of the note lies entirely in **not skipping anything**. A note that says "it is easy to check" has failed at
its one job, however polished it looks. Keep that in mind at every step below.

## 0. First find out where you are (every time, before anything else)

Look at the current folder and every folder above it (and the folder the user named, if any):

1. **A file named `.no-gapfill-notes`** → the owner has opted out of this skill here, usually because the place already
   has its own established way of writing such notes (its own policy file, macros and tools). Do not use this skill's
   rules, templates or tools there, and do not run `init_project.py`. Follow that project's own CLAUDE.md / AGENTS.md /
   policy files instead. If the user explicitly asked for this skill there, tell them about the opt-out file in one line.
2. **A `gapfill.json`** → a project created with this skill. Read its `CLAUDE.md`, `NOTE_POLICY.md` and `PROGRESS.md`
   to the end, then continue from "Next steps" in `PROGRESS.md`. Where `NOTE_POLICY.md` differs from this file, the
   project file wins: it holds the instructions the user has given over time.
3. **Some other notes project** — a policy document of its own, a CLAUDE.md or AGENTS.md describing how notes are
   written there, existing LaTeX notes with their own macros → that project's rules win. Do not set up a new project
   on top of it, rename its macros, or copy tools over its tools. Offer this skill's checks only if the user asks,
   adapting them to the project rather than changing the project to fit them.
4. **None of these** → a new project (§1).

## 1. Setting up a new project

Find out (ask only what you cannot find out yourself):
- **The book**: where its PDF is (or the scans), author, title, edition, and which part the user wants first.
- **The language of the notes**: by default the language the user writes in. `--lang ja` gives the Japanese template
  (LuaLaTeX + luatexja + Harano Aji fonts); anything else uses the English template — for another language,
  translate the words in `language.tex` and `titlepage.tex` afterwards.
- **Where** the project folder goes (one folder per book), and optionally a folder that should receive every release
  (`deliver_to` in `gapfill.json`, e.g. a cloud-synced folder for reading on a tablet).

Check the tools (`python --version`, `lualatex --version`, `latexmk -v`, `python -c "import pymupdf, numpy, PIL"`).
If something is missing, tell the user what to install (a TeX distribution with LuaLaTeX and luatexja;
`pip install pymupdf numpy pillow`); don't install system software without asking.

Create the project:

```
python <this skill's folder>/scripts/init_project.py --dir <new folder> --lang ja \
  --title "<title of the note>" --book-title "<title>" --book-author "<author(s)>" \
  --book-edition "<edition, publisher, year>" --book-pdf <path to the PDF> --copy-pdf
```

It copies the template, the full policy (`NOTE_POLICY.md`), a progress file (`PROGRESS.md`), a `CLAUDE.md` for
future sessions and the tools (`tools/*.py`) into the folder, and never overwrites anything. Then:

1. **Page offset**: render the contents pages and one page whose number is printed (`python tools/render_pages.py
   --pdf <n>`), work out `PDF page = book page + offset`, put the offset in `gapfill.json` and note in `PROGRESS.md`
   which page confirmed it.
2. **The whole book in `main.tex`**: read the table of contents and enter every chapter (`\NoteChap`) and section
   (`\NoteSec`) in order. Sections without a file appear in the contents only, so the plan of the whole book is visible
   from the first build. Run `python tools/progress.py sync` and fill in the book and PDF pages in the table.
3. **Adapt** `bookinfo.tex`, the notation table in `titlepage.tex` (from the book's list of symbols, if it has one),
   and `\GFsectionlabel` in `language.tex` (`§#1` for books that number sections §1, §2, …; `#1` for 1.2-style).
4. **Look at the model section**: `sections/example.tex` and its PDF (`python tools/build.py example`). It shows every
   element of a section; imitate its density of steps and comments.
5. Suggest `git init` (a private repository if figures are cropped from the book).

## 2. Writing one section

1. **Read the book.** `python tools/render_pages.py <first> <last>` renders the section's pages into `.work/pages/`;
   read the images (scanned PDFs have no text layer, and formulas are only reliable in the image). Zoom into small
   subscripts with `--dpi 250 --region x0 y0 x1 y1`. Read the whole section, its footnotes and its problems first.
2. **Redo every derivation yourself** before writing. Locate each place where the book skips steps; that is where the
   note earns its keep. Check results (by hand; Python/SymPy are fine) — but the note never mentions the checking.
   When a result disagrees, find out whether the book has a misprint; if so, derive the correct form for a footnote.
3. **Write `sections/sNNN.tex`** in this order: heading → summary box → derivations (subsections following the book)
   → supplements and concrete examples → footnotes → problems with solutions. The rules are in `NOTE_POLICY.md`
   §4–§8; the most important ones are summarized in §3 below.
4. **Build and check**: `python tools/build.py sNNN` (0 errors, 0 overfull boxes) and `python tools/check.py sNNN`
   (0 errors; look at every "review" line and fix what deserves it — they flag words like "obviously" or "the latter",
   bullet lists in the body, statements that lean on the body).
5. **Re-read two things in isolation**: the summary box alone (can the argument be followed from it?) and each problem
   statement alone (can it be solved without the section?).
6. **Record**: `python tools/progress.py set <key> done "<problems>" "<notes>"`, update "Next steps" and the work log in
   `PROGRESS.md`, and commit. Do this after *every* section: work can be interrupted at any moment, and the next
   session starts from these records.
7. **Report** briefly to the user, in their language: what the section contains, misprints found, anything uncertain.

## 3. The rules that make the quality (full version: NOTE_POLICY.md)

- **No skipped steps, anywhere.** Substitution, expansion, cancellation, change of variables, integration by parts,
  each approximation (what is kept to what order): one line each, with `\cmt{…}` naming the operation. The harder the
  calculation, the finer the steps. Case distinctions become headed blocks; shared material goes into a "Preparation".
  Problem solutions get the same treatment as the body.
- **Say why.** Where the book concludes in one sentence, add which equation or earlier result makes it true.
- **Never mention verification** in the note ("checked numerically", "Python gives"). Misprints: footnote with the
  correct form and the reason.
- **No translation.** Summaries, explanations and problem statements are in your own words; the book's text is never
  reproduced. Figures are cropped from the book only for a private note.
- **Summary box**: where we are → the logic as an `enumerate` of steps written as prose, containing *every* numbered
  equation of the section (`\eqtags{…}`, centred with `gather*`) → problems in one sentence → what comes next.
- **Concrete examples** for abstract passages: a small case worked out in full, plus numerical orders of magnitude.
- **Prose, not bullets**; spell out what "the former", "this property", "the first fact" refer to.
- **Long formulas are displayed**, not inline (more than ~16 visible characters, integrals, sums, tall fractions).
- **Problems are self-contained** (setup, symbols, units, approximations and the starting equations written inside
  the box), stated as instructions, and **every problem has 1–5 stars**: `\begin{problem}{2}[3]`.
- **Equation numbers are the book's**: `\eqtag{12.3}` on the equation, `\eqr{12.3}` for every reference, the note's
  own equations `\mytag{1}` / `\myref{1}`. Familiar modern notation (∇, commutators, ⟨n|f|m⟩) replaces unusual
  notation, with the book's form in a footnote and the notation table. No colour; boxes differ by their frames.

## 4. Chapters, versions and releases

At the end of each chapter: `python tools/check.py` on everything, raise `\NoteVersion` in `version.tex` (0.1, 0.2, …;
1.0 when the whole book is done; 1.1, 1.2, … for corrections; three parts such as 0.8.1 for a release in the middle of a
chapter), then `python tools/build.py --release`. It refuses to release while the log shows errors, overfull boxes,
undefined references, duplicate labels or missing glyphs, or while a summary box starts later than its section heading.
Otherwise it writes `releases/<name>_v<ver>.pdf` plus a dark (inverted) copy for night reading, copies both to
`deliver_to` if set, and deletes older versions there. Add a line to the version history in `PROGRESS.md` and commit
with a message that starts with the book's short name and the version. If the user wants the PDFs, tell them where the
files are (or send them, if you have a way to send files).

## 5. When the user corrects you

A correction is never about one sentence only. Add it to §13 of `NOTE_POLICY.md` with the date and the user's own
words, state the general rule it implies, apply it to the section at hand, and bring the sections already written into
line with it when that is feasible (tell the user what you changed). If the correction is a pattern a script can catch,
say so — the checks in `tools/check.py` can be extended.

## 6. Tools (run inside the project folder)

| command | purpose |
|---|---|
| `python tools/render_pages.py 45 48` / `--pdf 55` / `--dpi 250 --region 0 .5 1 .8` / `--split` | book pages → PNG to read; zoom; two-page spreads |
| `python tools/build.py sNNN` / `example` | compile one section: errors, overfull boxes |
| `python tools/check.py [sNNN …] [--only longmath,…]` | source checks: tex, longmath, refs, summary, problems, words, lists, eqnums |
| `python tools/build.py` | full build → `<name>_Ver<ver>.pdf` + log report |
| `python tools/build.py --release` | release (see §4) |
| `python tools/progress.py sync` / `set` / `next` | the section table in `PROGRESS.md` |
| `python tools/extract_problems.py` | all problem statements in one PDF, to read as a problem book |
| `python tools/crop_figure.py rows` / `add` / `redo` / `montage` | crop and clean figures from the book |
| `python tools/invert_pdf.py in.pdf out.pdf` | dark copy of any PDF |

## 7. Troubleshooting

- The first LuaLaTeX run with Japanese fonts builds a font cache and can take several minutes; later runs are fast.
- A single-section build shows references to other sections as "??" — expected; the full build resolves them.
- Overfull lines in `align*`: the comment column takes the width of the longest comment; split the long row, give
  long left-hand sides a name (`I = …`), or narrow the comment with `\cmt[0.25\linewidth]{…}`.
- `check.py` reports a lone backslash at a line end or a control character: a `\\` collapsed in a shell here-document,
  or `\v`/`\b`/`\t` in a non-raw Python string. Edit `.tex` files with an editor tool or Python raw strings.
- Windows: close the PDF in the viewer before building (the file is locked); the tools print UTF-8 themselves.
- Where `python` is missing or is Python 2, run the tools with `python3`.
- The book's figure boxes for `crop_figure.py add` are measured on the 120-dpi page images of `render_pages.py`
  (use `--ref-dpi` if you measured on another resolution).
