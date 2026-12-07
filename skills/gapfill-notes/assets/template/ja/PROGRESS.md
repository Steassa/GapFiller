# {{NOTE_TITLE}} — 進捗管理

> **新しいセッションで再開するときは，まず `NOTE_POLICY.md` を最後まで読み，次にこのファイルを最後まで読むこと．**
> 「5. 次にやること」から再開し，1節終えるごとにこのファイルを更新してコミットする．

---

## 1. 再開手順

1. `NOTE_POLICY.md` を読む（要点の書き方，式変形のコメント，問題の書き方，図，版番号など）．
2. 下の「5. 次にやること」を確かめる．
3. 対象の節の本のページを画像にして読む：`python tools/render_pages.py <最初のページ> <最後のページ>`（本のページで指定する．PDF のページ = 本のページ + {{PAGE_OFFSET}}）．
4. `sections/sNNN.tex` を書く．`main.tex` には全節の `\NoteSec` があるので，ファイルを作るだけで本文と目次に入る．
5. `python tools/build.py sNNN`（エラーと行あふれを 0），`python tools/check.py sNNN`（エラーを 0，review は1つずつ見る）．
6. `python tools/progress.py set <節> 済 "<問題>" "<備考>"`，「5. 次にやること」「6. 作業ログ」を書きかえてコミットする．
7. 章の終わりに全体ビルドし，版を上げて `python tools/build.py --release`．

## 2. この本について

- 本：{{BOOK_AUTHOR}}『{{BOOK_TITLE}}』{{BOOK_EDITION}}
- PDF：`{{BOOK_PDF}}`．**PDF のページ = 本のページ + {{PAGE_OFFSET}}**（確かめたら，どのページで確かめたかを書く）．
- 章立て：（目次を読んで，章ごとの本のページと PDF のページを書く）
- 図：（本の図の一覧．図番号と本のページ）
- この本で決めたこと：`NOTE_POLICY.md` の13章に書く．

## 3. 節ごとの状態

状態：未 = 未着手，作業中，済 = 完成．（`python tools/progress.py sync` で main.tex から行を足せる．欄に `|` を入れない．）

| 節 | 章 | 節題 | 原書p | PDFp | 状態 | 問題 | 備考 |
|---|---|---|---|---|---|---|---|

## 4. 版の履歴

| 版 | 日付 | 内容 |
|---|---|---|
| 0.0 | {{DATE}} | 下準備（プロジェクトの作成） |

## 5. 次にやること

- 本の目次を読み，`main.tex` に全章・全節の `\NoteChap`・`\NoteSec` を書く．`python tools/progress.py sync` で上の表に行を足し，本のページと PDF のページを埋める．
- `bookinfo.tex`・`titlepage.tex`（記号表）を本に合わせる．
- 最初の節を書く．

## 6. 作業ログ

- {{DATE}}  プロジェクトを作った．
