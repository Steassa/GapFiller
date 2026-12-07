# {{NOTE_TITLE}} — progress

> **When resuming in a new session, first read `NOTE_POLICY.md` to the end, then this file to the end.**
> Continue from "5. Next steps"; after every section, update this file and commit.

---

## 1. Resuming

1. Read `NOTE_POLICY.md` (summaries, derivation comments, problems, figures, versions, …).
2. Look at "5. Next steps" below.
3. Render and read the book's pages for the section: `python tools/render_pages.py <first> <last>` (book page numbers;
   PDF page = book page + {{PAGE_OFFSET}}).
4. Write `sections/sNNN.tex`. `main.tex` already lists every section, so creating the file adds it to the note.
5. `python tools/build.py sNNN` (0 errors, 0 overfull boxes), `python tools/check.py sNNN` (0 errors; look at each review item).
6. `python tools/progress.py set <section> done "<problems>" "<notes>"`, update "5. Next steps" and "6. Work log", commit.
7. At the end of a chapter: full build, raise the version, `python tools/build.py --release`.

## 2. The book

- Book: {{BOOK_AUTHOR}}, *{{BOOK_TITLE}}*, {{BOOK_EDITION}}
- PDF: `{{BOOK_PDF}}`. **PDF page = book page + {{PAGE_OFFSET}}** (once confirmed, note on which page).
- Chapters: (from the table of contents: book pages and PDF pages of each chapter)
- Figures: (list of the book's figures: number and page)
- Decisions for this book: §13 of `NOTE_POLICY.md`.

## 3. Sections

Status: todo, wip, done. (`python tools/progress.py sync` adds rows from main.tex. No "|" inside a cell.)

| Key | Ch. | Title | Book pp. | PDF pp. | Status | Problems | Notes |
|---|---|---|---|---|---|---|---|

## 4. Version history

| Version | Date | Changes |
|---|---|---|
| 0.0 | {{DATE}} | project set up |

## 5. Next steps

- Read the book's table of contents and put every chapter and section into `main.tex` (`\NoteChap`, `\NoteSec`).
  Run `python tools/progress.py sync` to fill the table above, then add book and PDF pages.
- Adapt `bookinfo.tex` and `titlepage.tex` (notation table) to the book.
- Write the first section.

## 6. Work log

- {{DATE}}  Project created.
