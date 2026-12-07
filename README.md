<a id="japanese"></a>

# GapFiller — 教科書の「行間」を埋めるノートを作る Claude Code スキル

**日本語** | [English](#english)

> 「明らかに」「容易にわかるように」「簡単な計算により」——その一言の裏にある計算を，すべて書き起こします．

物理や数学の教科書を読んでいて，式から次の式へ飛ぶ所で何時間も止まってしまったことはありませんか．**GapFiller** は，[Claude Code](https://claude.com/claude-code) に教科書（PDF）を読ませ，省略された式変形を**1行に1段ずつ**補った**行間補完ノート**を LaTeX で書かせて PDF にするためのスキルです．できたノートは，本と並べて読むための「もう1冊の解説書」になります．

<p align="center">
  <img src="docs/sample-summary.png" width="32%" alt="この節の要点">
  <img src="docs/sample-derivation.png" width="32%" alt="式変形の補完">
  <img src="docs/sample-problem.png" width="32%" alt="問題と解答">
</p>
<p align="center"><sub>見本の節（単振り子の周期）．左から「この節の要点」「式変形の補完」「問題と解答」．全ページは <a href="docs/sample-ja.pdf">docs/sample-ja.pdf</a>（英語版は <a href="docs/sample-en.pdf">docs/sample-en.pdf</a>）．</sub></p>

## できるノート

- **式変形の補完**：本が結果だけを書いた式について，どの式をどの式に代入し，どう整理し，どの近似でどの項を落とすかを1行に1段で書きます．各行の右には「部分積分」「m で割る」「v/c の1次まで残す」のように，その行でしたことが添えられます．問題の解答も同じ細かさです．
- **この節の要点**：各節の冒頭に，著者がその節で何を言いたいのか，議論がどう進むのかを，式の羅列ではなく文章でまとめます．節の番号付きの式はすべてここに写ります．
- **具体例**：抽象的な説明には，小さな例を実際に計算して見せ，数値の目安も添えます．
- **一冊の問題集**：節末の問題を，問題の枠の中だけを読めば解けるように書き直し，**難易度の星**（★1〜★5）と省略のない解答を付けます．問題だけを集めた PDF も作れます．
- **本の式番号そのまま**：(12.3) のような本の式番号を保ち，式の参照はすべてクリックで飛べるリンクになります．本の誤植は，正しい形を導いて脚注で指摘します．
- **白黒で読みやすく**：色を使わず枠の形で区別するので，印刷してもそのまま使えます．夜に読むための白黒反転版も自動で作ります．

## 品質を保つしくみ

「計算を省略しない」は言うのは簡単でも，守らせるのは簡単ではありません．GapFiller は，規則を書いた方針のファイルと，それを機械的に確かめるツールの両方を持っています．

- **文中の長い式**（小さく組まれて読みにくい），**行あふれ**，**未定義の参照**，**出ない文字**を検出します．
- **式番号の抜け**，要点に写し忘れた式，**星の付け忘れ**，解答のない問題，本文に頼った問題文を見つけます．
- 「明らかに」「同様に」（本当に計算が書いてあるか），「数値的に確かめた」（検算の話はノートに書かない），「前者」「後者」（何を指すか書く）などの言い回しに印を付けます．
- 版を出すときは，問題が1つでも残っていれば止まります．

ほかにも，スキャンした PDF のページの画像化，本の図の切り抜きと白地化，どこで作業が止まっても新しいセッションで続きから再開できる進捗管理を備えています．

## 生まれた経緯

このスキルは，**ランダウ＝リフシッツ『理論物理学教程』**（英語版，全10巻）を読むための日本語の行間補完ノートを Claude Code と書き続ける中で生まれました．ランダウの教程は，「容易にわかる」「簡単な計算により」の一言で長い計算を省くことで知られています．2026年12月の時点で10巻のうち8巻のノートが完成し，残りの2巻も書き進めていて，ノートは合わせて約8400ページになります．

その中で，読み手として何度も「ここが読みにくい」「ここは計算を省いている」「この記法は見慣れない」と直してきた結果を，方針のファイルと検査のツールにまとめたのがこのスキルです．その積み重ねを，どの本にでも，誰でも使えるようにしました．

## 必要なもの

- Claude Code（または `SKILL.md` を読んでシェルを使えるエージェント）
- Python 3.9 以上と，PyMuPDF（または poppler の `pdftoppm`），NumPy，Pillow：`pip install pymupdf numpy pillow`
- TeX Live か MiKTeX の LuaLaTeX（latexmk があるとよい）．日本語のノートには luatexja と原ノ味フォント（どちらも TeX Live に入っています）

## 入れ方

Claude Code の中で，次の2つを順に入力します．

```
/plugin marketplace add Steassa/GapFiller
```
```
/plugin install gapfiller@gapfiller
```

プラグインを使わない場合は，このリポジトリの `skills/gapfill-notes` フォルダを `~/.claude/skills/gapfill-notes`（すべてのプロジェクトで使う）か，`<プロジェクト>/.claude/skills/gapfill-notes`（そのプロジェクトだけで使う）に写してください．

## 使い方

ふつうに頼むだけです．

- 「この教科書の行間を埋めるノートを第2章まで作って．PDF は Downloads にある．」
- 「〇〇の『量子力学』の第1章について，式変形を補ったノートと，演習問題の詳しい解答を作って．」
- 「続きの節を書いて．」（ノートのフォルダで．Claude が進捗管理のファイルを読んで続きから書きます）

Claude は最初に1冊ぶんのフォルダを作り，本の目次を読んで全体の構成を組み，1節ずつ「本を読む → 自分で計算しなおす → 書く → ビルドと検査 → 記録」を繰り返します．途中で「ここは箇条書きにしないで」「この記法に直して」のように直しを伝えると，その指示はプロジェクトの方針のファイルに日付つきで書き足され，以後のすべての節に適用されます．

1冊の本は，次のようなフォルダになります．

```
<本のフォルダ>/
├── NOTE_POLICY.md     このノートの決まり（ユーザーの指示が書き足されていく）
├── PROGRESS.md        進み具合・節ごとの状態・次にやること・作業ログ
├── CLAUDE.md          新しいセッションが最初に読む案内
├── main.tex           本の全体の章と節
├── sections/          1節に1ファイル（example.tex は見本）
├── figs/              本から切り抜いた図
├── releases/          版ごとの PDF と白黒反転版
└── tools/             ビルド・検査などのツール
```

## このスキルを使わせたくないフォルダ

すでに独自のやり方でノートを作っているフォルダには，`.no-gapfill-notes` という名前のファイルを置いてください（そのフォルダか，その上のどのフォルダでもかまいません）．スキルはそこではノートのフォルダを作らず，そのフォルダの CLAUDE.md などの指示に従います．

## 著作権について

ノートは本の文章を訳したり写したりしません．要点・説明・問題文はすべて新しく書きます．ただし図は本から切り抜くので，著作権のある本のノートは**個人の学習用として非公開**にしてください．公開する場合は図を描き直してください．

## リポジトリの中身

```
skills/gapfill-notes/
├── SKILL.md                     Claude が従う作業の流れ
├── scripts/init_project.py      1冊ぶんのノートのフォルダを作る
├── scripts/tools/               各フォルダに写されるツール
│   ├── build.py                 1節／全体のビルド，ログの検査，版の出力（白黒反転版も）
│   ├── check.py                 ソースの検査（長い式，参照，要点，星，言い回しなど）
│   ├── render_pages.py          本のページを画像にする
│   ├── crop_figure.py           本の図を切り抜いて白地にする
│   ├── progress.py              PROGRESS.md の節ごとの状態の表
│   ├── extract_problems.py      問題文だけの PDF
│   └── invert_pdf.py            白黒反転版
└── assets/template/             LaTeX の雛形・方針・見本の節（日本語版と英語版）
docs/                            README の画像と見本の PDF
```

## ライセンス

MIT ライセンスです（[LICENSE](LICENSE)）．

---

<a id="english"></a>

# GapFiller — a Claude Code skill for gap-filling textbook notes

[日本語](#japanese) | **English**

> "Obviously." "It is easy to see." "A simple calculation gives." — GapFiller writes out the calculation behind every one of them.

**GapFiller** lets [Claude Code](https://claude.com/claude-code) read a physics or mathematics textbook (PDF) and write a
**gap-filling note** for it in LaTeX: a companion PDF, read beside the book, in which every derivation the book skips is written
out **one step per line**. The sample pages above come from the model section (the period of a pendulum); see
[docs/sample-en.pdf](docs/sample-en.pdf).

## What the notes contain

- **Derivations in full**: which equation is substituted into which, how terms are collected, which approximation drops which
  term — one step per line, with a comment on each line saying what was done. Problem solutions get the same treatment.
- **Section summaries**: what the author wants to establish and how the argument runs, in prose rather than a chain of formulas,
  containing every numbered equation of the section.
- **Worked examples** with numbers for abstract passages.
- **A problem book**: every end-of-section problem restated so that it can be solved from its box alone, rated ★1–★5, with a
  complete solution. A PDF of the statements alone can be generated.
- **The book's equation numbers**, with clickable references; misprints in the book are pointed out in footnotes with the
  correct form derived.
- **Black-and-white friendly**: boxes differ by frame, not colour; a dark (inverted) copy is made for reading at night.

## How quality is kept

A policy file states the rules, and tools check them: long inline formulas, overfull lines, undefined references, missing
glyphs, gaps in the equation numbers, equations missing from a summary, problems without stars or solutions, statements that
lean on the body, and wording such as "obviously", "similarly", "verified numerically" or "the latter". A release is refused
while any problem remains. The tools also render scanned pages, crop and clean the book's figures, and keep a progress file so
that work can resume in a new session at any point.

GapFiller grew out of writing, with Claude Code, Japanese gap-filling notes for the English edition of **Landau and
Lifshitz's *Course of Theoretical Physics*** (ten volumes), a course famous for skipping long calculations with "it is
easy to see". As of December 2026, the notes for eight of the ten volumes are complete and the other two are in
progress, about 8,400 pages in all. Every rule and check in this skill comes from correcting those notes again and
again as a reader.

## Requirements

- Claude Code (or another agent that can read `SKILL.md` and run a shell)
- Python 3.9+ with PyMuPDF (or poppler's `pdftoppm`), NumPy and Pillow: `pip install pymupdf numpy pillow`
- LuaLaTeX from TeX Live or MiKTeX, latexmk recommended; for Japanese notes, luatexja and the Harano Aji fonts (in TeX Live)

## Installation

In Claude Code:

```
/plugin marketplace add Steassa/GapFiller
```
```
/plugin install gapfiller@gapfiller
```

Or copy `skills/gapfill-notes` to `~/.claude/skills/gapfill-notes` (all projects) or `<project>/.claude/skills/gapfill-notes`.

## Usage

Just ask, for example:

- "I'm reading Goldstein's Classical Mechanics (PDF in ~/books). Make gap-filling notes for chapter 1, with full solutions."
- "Continue with the next section." (in a notes folder; Claude reads the progress file and resumes)

Each book becomes one folder with `NOTE_POLICY.md` (the rules, to which your corrections are added with dates),
`PROGRESS.md`, `CLAUDE.md`, `main.tex`, `sections/`, `figs/`, `releases/` and `tools/`. Notes can be written in Japanese or
English; for other languages the English template is used and its headings are translated.

## Opting out in a folder

Put a file named `.no-gapfill-notes` in a folder (or any folder above it) that already has its own way of writing notes; the
skill will not set up a project there and follows that folder's own instructions.

## Copyright

The notes never translate or reproduce the book's text. Figures, however, are cropped from the book, so keep notes of
copyrighted books **private** (personal study), or redraw the figures before sharing.

## License

MIT ([LICENSE](LICENSE)).
