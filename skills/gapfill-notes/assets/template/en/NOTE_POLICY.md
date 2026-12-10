# Gap-filling notes — the policy for this project

> **Read this whole file before writing anything**, then read `PROGRESS.md` and continue from its "Next steps".
> This file is the rulebook of the project. When the user gives a new instruction or a correction, add it to
> §13 (with the date and the user's own words), follow it from then on, and bring the sections already written
> into line with it when that is feasible.

---

## 1. What we are making, and why

- A study companion for **one book**, written in LaTeX and built into a PDF, to be read **side by side with the book**.
- Its core is **filling the gaps in the derivations**. Concise textbooks say "obviously", "it is easy to see",
  "a simple calculation gives", "substituting (12.3) we find". Behind such words there is often half a page of algebra.
  The note writes that algebra out: which equation is substituted into which, how the terms are collected, which
  approximation drops which term — **one step per line, each line labelled with what was done**.
- Every end-of-section problem gets a complete solution, so that the note is also a problem book with answers.
- The reader is a student working through the book. Write so that such a student can follow every line without
  reaching for paper and pencil.

**The most important rule: do not skip calculations** — in the body, in examples, in solutions. Writing "one can
check that …" without showing the check counts as skipping. If the book says a result follows "easily", the note's
job is to show how.

## 2. Copyright: summarize and explain, never translate

- Do not reproduce the book's text: no translation, no paragraph-by-paragraph paraphrase. The note is used *beside*
  the book, so it does not need to contain it.
- The section summaries are written in your own words, as the logical structure of the argument (§4).
- Problems are restated briefly in your own words as instructions ("Find …", "Show that …") (§6).
- Optional: a preface in `preface.tex`, titled simply "Preface" (not "Author's preface") — the book's preface
  **retold** in the author's voice ("We …"), reorganized by topic, much shorter than the original. Never put into
  the author's mouth anything the author did not say. Put no disclaimer under the title ("a summary, not a
  translation") and no "Supplement" after it, so that the reader can read it as the preface itself.
- Figures are cropped from the book (§8). They are the publisher's material: keep the PDF and the repository
  **private** (personal study use). If the note is ever to be shared publicly, redraw the figures instead or get
  permission. Books in the public domain are free of these restrictions.

## 3. The whole note

- Cover: the note's title, the book (author, title, edition), "derivations in full, supplementary calculations, and
  complete solutions", version and date (from `version.tex`).
- "About this note" (`titlepage.tex`): purpose and structure, how the boxes differ, the equation-number conventions,
  the difficulty scale, and the notation table (the note's notation beside the book's).
- Optional "Preface" (`preface.tex`), then the table of contents.
- Body: the book's own chapters and sections, **with the book's numbers**. `main.tex` lists the whole book from the
  start; sections not written yet show up in the contents without a page number.

## 4. Each section, in this order

1. **Heading** `\notesection{12}{Title}{p.45--50}` — the book's section number, title, and **book** pages (not PDF
   pages). Every section starts on a new page (automatic), except directly after a chapter heading.
2. **Summary box** (`summary`, double frame). Reading the box alone, one should understand what the author wants to
   establish in this section and how the argument runs.
   - **Where we are**: the connection to earlier sections and the aim of this one.
   - **The logic**: an `enumerate` with a few items, one per logical step. Each item is
     `\item \textbf{heading}:` followed by **prose**: what we start from, the idea, how we arrive at the equation,
     what the equation means. The formulas sit inside the prose. Why: a summary that turns into a chain of equations
     tells the reader nothing about the reasoning — and that happens easily in long sections; keep writing sentences
     to the end.
   - **Every numbered equation of the book's section** appears in the logic with its number, written
     `\eqtags{12.3}` (number only; the label belongs to the body's `\eqtag{12.3}`). An equation that occurs only in
     the summary uses `\eqtag`.
   - **Equations are centred one by one** with `gather*` (no `&`). Only the lines of one derivation, or a system that
     shares one number, are aligned, inside `\begin{aligned}…\end{aligned}\eqtags{…}`. Why: aligning unrelated
     equations at their equals signs makes the block jagged.
   - **Problems**: *one sentence* saying what the problems are about. No results, no methods — the solutions do that.
     Leave it out when the section has no problems.
   - **What comes next**: where the results are used later.
   - Length: about 300–700 words. When the section is done, read only the summary and check that the argument can be
     followed from it.
3. **Derivations**: `\subsection`s following the book's order, built around the book's numbered equations, with every
   intermediate step written out (§5).
4. **Supplements** (`supplement` environment, unframed headed paragraph): proofs, alternative derivations and —
   importantly — **concrete examples**. Where the book argues abstractly or with few formulas, add
   "Example: …" with a small case computed explicitly (two particles, a 2×2 matrix, a particle in a box, …) and with
   numerical orders of magnitude (sizes, energies in eV, temperatures, …). Examples follow the no-skipping rule too.
5. **Footnotes**: short remarks, the book's own footnotes (begin with "Book's footnote:"), misprints in the book. No
   display math in footnotes.
6. **Problems and solutions**: `\begin{problem}{3}[4] … \end{problem}`, then `\solution` and the full solution (§6).

`sections/example.tex` is a complete model section; look at it (and its PDF: `python tools/build.py example`)
before writing the first section.

## 5. Writing the derivations

- Use `align*` rows `lhs &= rhs && \cmt{what was done}`; the comment appears at the right after ◀. Explanations between
  rows: `\cmtline{…}` (▶). Comments name the operation: "substitute (2.3)", "divide both sides by m", "integrate by
  parts", "keep terms of first order in v/c", "used cos²+sin²=1".
- **One step per line.** Substitution, expansion, cancellation, change of variables, integration by parts, and every
  approximation (which terms are kept, to what order) get their own line.
- **The harder the calculation, the finer the steps.** A long calculation compressed into a few lines is unreadable;
  spread it out.
  - Case distinctions (m = 0, 1, 2, … or cases (a)(b)(c)) become small headed blocks, each going from the definitions
    to the result. Material shared by all cases (formulas used, changes of notation) comes first under "Preparation".
  - Algebra where readers stumble — completing the square, solving simultaneous equations, collecting coefficients,
    renaming indices, complex conjugation — is shown line by line, never "these give the relations …".
  - When an integral formula is used, state it (the antiderivative) and, where helpful, the derivative that confirms it.
- "Similarly" and "it is easy to see" do not replace a calculation in the note. If a step is "similar", write it anyway.
- Every derivation gets the same care — not only those the book marks as easy. **Problem solutions** in particular:
  one step per line, nothing omitted.
- Where the book draws a conclusion in one sentence ("since …, … follows"), add **why**: which equation or earlier
  result is used; compute it in a supplement if needed.
- Check the book's results yourself, by hand and, if useful, with Python/SymPy. **Do not mention the checking in the
  note** ("verified numerically", "a quick check with Python shows"). Why: the note shows derivations; remarks about
  how the writer checked them give the reader nothing to follow.
- **Misprints** in the book (signs, indices, factors): derive the correct form and point it out in a footnote:
  "The book has …; it should be …, because …".
- When the user asks for the derivation of a particular formula, go back to the underlying facts (e.g. properties of
  special functions) and derive it completely.

### Inline or displayed

- Inline is fine for symbols and **really short** relations: $g_{ik}$, $c=1$, $x=r\cos\phi$, $T-T_0$.
- **Display** anything longer than about 16 visible characters, several terms in a row, chains of three or more equals
  signs, integrals and sums, fractions with a long numerator or denominator, ∂/∂ fractions, big brackets — also in
  footnotes, list items and problem statements. Why: long inline formulas are set small and are hard to read.
- Don't overdo it: do not break a sentence just to display one tiny formula.
- `python tools/check.py --only longmath` lists long inline formulas; bring it to 0.

### Prose, not bullet points

- Write the body as **paragraphs**. Do not chop the book's paragraph into an `itemize`. Bullet lists are for genuinely
  parallel items only (a list of cases, independent conditions).
- Do not carry over pointer words such as "the first fact", "the latter", "the former case", "the above result",
  "this property". **Say what they refer to** (which equation, property or quantity). Why: making explicit what the
  book leaves implicit is exactly what this note is for.
- Write natural language that a student understands on first reading; avoid calques of the book's sentences.
- The numbered items of the summary's logic are fine.

## 6. Problems and solutions

- Statement: an instruction in your own words. **Self-contained**: reading only the problem boxes, the reader has a
  complete problem book. Put into the statement: the setup (masses, charges, axes, initial conditions), approximations
  (v ≪ c, …), units (Gaussian, c = 1, …), definitions of special quantities, **the equations it starts from, written
  out** (an equation number may be added, but the equation itself must be there), and what the answer should be
  expressed in. Never rely on "the same setup as Problem 1" or "under condition (77.2)" alone. Do not give away the
  result, except in "show that" problems. Long formulas displayed.
- **Difficulty — every problem gets 1–5 stars**: `\begin{problem}{3}[4]`. Decide after the solution is written.

  | stars | meaning |
  |---|---|
  | ★1 | apply a formula or definition; a few lines |
  | ★2 | the approach is immediate; one or two steps of integration, differentiation or solving |
  | ★3 | plan the approach yourself and assemble several steps (standard) |
  | ★4 | a long calculation, or a good idea, approximation or special functions |
  | ★5 | both an idea and a long calculation; hard to do alone |

- Solution after `\solution`: readable on its own — restate the premises, show every step, and name the equations used
  with links (`\eqr{12.3}`, `\myrefsec{12}{2}`).
- The book's figures belonging to a problem go right after the problem box.
- `python tools/extract_problems.py` builds a PDF of the statements alone; read it through. A "??" or a reference into
  the body inside a statement means the statement is not self-contained yet.

## 7. Notation and layout

- **No colour** (the note is printed in black and white). Boxes differ by frame: summary = double frame, problem =
  single frame with rounded corners, supplement = no frame.
- The book's equation numbers are kept exactly: `\eqtag{2.6}`. In the text **always** `\eqr{2.6}` (clickable), never a
  plain "(2.6)" (headings excepted). An equation the book refers to but prints without a number: `\eqanchor{…}`.
  The note's own equations: `\mytag{1}` → [1], numbered afresh in each section, never reused within a section;
  refer with `\myref{1}` or `\myrefsec{12}{1}`.
- At a release: zero undefined references, zero duplicate labels, zero overfull boxes, zero missing glyphs.
- Every section starts on a new page (automatic); the summary box may continue on the next page, but must start on the
  section's first page (`tools/build.py --release` checks this).
- Overfull lines: `align*` rows share the width of the comment column, so split long rows or narrow a comment with
  `\cmt[0.25\linewidth]{…}`.
- Follow the book's notation (bold vectors etc.) **unless it is unusual today**; then use the familiar form —
  e.g. ∇f, ∇·A, ∇×A instead of grad, div, rot/curl; [f, g] for commutators; ⟨n|f|m⟩ for matrix elements — and give
  the book's form in a footnote at the first use and in the notation table of `titlepage.tex`.
- A4, 11 pt, margins 20 mm left/right and 24 mm top/bottom.
- When the book cites other volumes of a series or other books, cite them as plain text ("Vol. 2, §12"); if the
  edition the book cites numbers sections differently from the edition you use, say so in a footnote.

## 8. Figures

- **The book has the figure**: crop it from the book rather than redrawing it (redrawings are rarely faithful).
  - 300 dpi grayscale, only the figure: leave out the "FIG. n" label and the surrounding text, but do not cut off
    labels at the edges.
  - Remove bleed-through and grey background (white paper).
  - About **1.4 times** the size in the book (at most the text width, ~145 mm).
  - File `figs/figNN.png`, NN = the book's figure number. Several figures combined: side by side, each with a small
    label such as "(Problem 2)" or "(b)".
  - `python tools/crop_figure.py rows …` helps to find the box, `add …` crops and records it, `montage` makes a contact
    sheet: look at it to catch anything cut off.
- **The book has no figure, but one would help**: draw it in TikZ from coordinates computed from the actual formulas
  (no hand-waving sketches); check that labels do not overlap.
- Every figure has the note's running number (Figure 1, 2, … through the whole note) and a short caption:
  `\begin{notefig} \includegraphics[width=..mm]{figs/fig07} \captionof{figure}{…}\label{fig:7} \end{notefig}`
  (`notefig` keeps the figure and its caption on one page). Symbols named in the text match the figure.

## 9. Files and tools

| file | purpose |
|---|---|
| `gapfill.json` | project settings (book PDF, page offset, output name, release names, `deliver_to`) |
| `NOTE_POLICY.md` | this file |
| `PROGRESS.md` | where the work stands: resume checklist, book facts, section table, versions, next steps, log |
| `CLAUDE.md` | short pointer for new sessions |
| `main.tex` | the whole book's chapters and sections (`\NoteChap`, `\NoteSec`) |
| `preamble.tex`, `language.tex` | layout, boxes, macros; words used in headings |
| `bookinfo.tex`, `version.tex` | title and book data; version and date |
| `titlepage.tex`, `preface.tex` | cover, "About this note", notation table; optional "Preface" |
| `sections/sNNN.tex` | one file per section (`example.tex` is the model) |
| `figs/` | figures (`crops.tsv` records how each was cropped) |

| command (from the project folder) | what it does |
|---|---|
| `python tools/render_pages.py 45 48` | book pages 45–48 → `.work/pages/*.png` (read these images) |
| `python tools/render_pages.py 45 --dpi 250 --region 0 0.5 1 0.8` | zoom into part of a page |
| `python tools/build.py s012` | compile one section: errors and overfull boxes |
| `python tools/check.py s012` | source checks (long inline math, references, summary, stars, wording, …) |
| `python tools/progress.py set 12 done "Problems 1-3" "notes"` | update the section table |
| `python tools/build.py` | full build → `<name>_Ver<version>.pdf`, with a log report |
| `python tools/build.py --release` | full build, checks, dark copy, `releases/` (and `deliver_to`) |
| `python tools/extract_problems.py` | the problems alone as a PDF |
| `python tools/crop_figure.py …` | figures (§8) |

## 10. Workflow

### One section
1. Render the book's pages for the section and read them (scanned PDFs have no text layer; even with one, read the
   formulas from the images). Zoom into small subscripts.
2. Write `sections/sNNN.tex` following §4–§8.
3. `python tools/build.py sNNN` → 0 errors, 0 overfull boxes.
4. `python tools/check.py sNNN` → 0 errors; look at every "review" item and fix what needs fixing.
5. `python tools/progress.py set …`; update "Next steps" and the work log in `PROGRESS.md`; commit.
6. Report briefly to the user (in the user's language).

### End of a chapter
Full build, `python tools/check.py` on everything, raise the version (0.1, 0.2, …), release (§11), commit (and push).

### Keeping records (so that work can resume after any interruption)
- After **every** section: section table, "Next steps", work log — and commit. Interruptions (usage limits, closed
  sessions) can happen at any moment.
- Record facts that are expensive to rediscover: the page offset, chapter page ranges, which edition of another book
  the book cites, technical pitfalls.

## 11. Versions and releases

- 0.0 = project set up; 0.x while chapters are added (raise after each chapter); **1.0 = the whole book done**; then
  1.1, 1.2, … for each round of corrections. A release in the middle of a chapter may use three parts (0.8.1).
- Release steps:
  1. `version.tex`: `\NoteVersion` and `\NoteDate`.
  2. `python tools/build.py --release` — refuses to release while the log shows errors, overfull boxes, undefined
     references, duplicate labels or missing glyphs, or while a summary box starts on a later page than its heading.
     It writes `releases/<name>_v<ver>.pdf` and a dark copy for night reading, and copies both to `deliver_to` (if
     set in `gapfill.json`), deleting older versions there.
  3. One line in the version history of `PROGRESS.md` (what changed, and why).
  4. Commit; the message starts with the book's short name and the version ("Mechanics Ver.0.3: chapter III").
     Push if there is a remote.
- Checklist before a release: every section compiles; `check.py` shows 0 errors; the log report is clean; every figure
  has a number and caption; problem statements are self-contained and every problem has stars; version, date and
  history updated.

## 12. Technical notes

- Do not open a scanned PDF with a file-reading tool directly; render pages to images (`tools/render_pages.py`).
- Edit `.tex` files with an editor tool, or with Python using **raw strings** (`r"..."`). Shell here-documents can
  collapse `\\` into `\`, and in a normal Python string `\v`, `\b`, `\f`, `\t` become control characters.
  `tools/check.py --only tex` finds both.
- Never leave a single `\` at the end of a line (use `\;` if a space is wanted).
- A PDF open in a viewer may be locked (Windows): close it before building.
- Line endings may be mixed (LF/CRLF); keep that in mind when editing line by line.

## 13. Project decisions and the user's instructions

Add every instruction or correction from the user here, with the date and their words, and follow it from then on.
Decisions specific to this book (notation changes, page offset quirks, edition differences) also go here.

- (none yet)
