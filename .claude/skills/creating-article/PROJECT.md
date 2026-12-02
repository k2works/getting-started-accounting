# creating-article — このプロジェクトの実構成

`SKILL.md` の汎用手順を、このリポジトリに当てはめた具体値。食い違うときは、こちらを正とする。

## 連載の一覧

| 連載 | 記事 | 実装 | 計画 |
| :--- | :--- | :--- | :--- |
| 会計・ファイナンスのためのプログラミング入門 | `docs/article/accounting-programming/` | `apps/accounting-programming/python/` | `docs/article/accounting-programming/outline.md` |

## 配置

- 記事: `docs/article/{連載}/` — `outline.md`（計画。サイトに載せない）、`index.md`、`how-to-read.md`、`NN-*.md`、`images/`
- 実装: `apps/{連載}/python/` — `lib/chapterNN/`（実装と `plot.py`）、`test/chapterNN/`、`test/sliders/`、`test/notebooks/`、`test/tools/`、`tools/`、`notebooks/`、`practice/`
- 共通の検査ツール: `apps/article-tools/`
- 計画・報告の置き場: `docs/review/{連載}_review_{日付}.md`（索引 `docs/review/index.md`）、`docs/log.md`
- サイト: `mkdocs.yml` の nav、`docs/article/index.md` の行

## コマンド（連載の `apps/{連載}/python/` で実行）

| 目的 | コマンド |
| :--- | :--- |
| 環境 | `uv sync --locked` |
| 全部 | `uv run tox`（引数なし。`test`・`lint`・`type`・`articles` を順に実行する。以前の `tox -e all` は廃止） |
| テスト + カバレッジ | `uv run tox -e test` |
| lint・型 | `uv run tox -e lint`、`uv run tox -e type` |
| 記事の検査 | `uv run tox -e articles`（`check_articles`・`check_predictions`・`render_figures --check`） |
| 図の生成 | `uv run python -m article_tools.render_figures` |
| ノートブックの生成 | `uv run python -m tools.build_notebooks` |
| ノートブックの起動 | リポジトリ直下で `npm run notebook:accounting` |
| 変異確認 | `uv run python -m article_tools.mutate lib/chapterNN/xxx.py`（生き残りがあっても終了コードは 0。出力を読む） |
| 記事の手順の再現 | `uv run python -m tools.replay_article ../../../docs/article/{連載}/{0[2-9],1[0-9],20}-*.md`（章を足したら範囲を確かめる。CI には未登録。第 1 章は目印がない） |
| サイトのビルド | リポジトリ直下で `npm run docs:build`。Docker が停止していても成功で終わるので、`site/` の出力で確かめる |

## 章を足すときに触るファイル

1. `lib/chapterNN/`、`test/chapterNN/`（実装とテスト）
2. `tools/figures/chNN.py` と `tools/figure_registry.py`
3. `tools/notebooks/chNN.py` と `tools/build_notebooks.py`
4. 記事、`tools/article_code_excerpts.json`（途中段階のコード）、`tools/answer_preludes.json`
5. `index.md` の章の表と公開済みの章の範囲、`how-to-read.md`、`mkdocs.yml` の nav、`docs/article/index.md`

## 規約

- 記事は、テンプレート（作業用の場所）に `{{lib/...}}` の形で原文を差し込んで生成する。直接直してもよいが、検査は必ず通す
- 記事の手順は、記事のコードブロックだけを `practice/` に書いて、各段階の出力を再現して確かめる。第 2 章以降は、記事に `<!-- replay: ... -->` の目印を書く（`tools/replay_article.py`）
- 小数を「0 とみなす」許容誤差は、比べる値と同じ大きさの量を基準にする（固定の基準は、値が小さくなる条件で偽の一致を生む）
- 記事で「この指定がないと誤る」と説明するときは、その誤りで落ちるテストを置く
- 金額の割り算がある関数は、割り切れない値と 0・1 の境界のテストを最初から入れる（割り切れる例だけでは `//` と `/` の違いが見えない）
- 「予想する」に答えを書かない。**図とキャプションでも答えを見せない**（予想の問いと違う数値で図を作る）
- 図の中の文字は英語（ASCII）にする。日本語フォントのない環境で文字化けするため（`test/tools/test_figure_text.py`）
- スライダーは手で書かず、`tools/notebooks/chNN.py` に `Interaction` として登録する。ノートブックは手で編集しない
- ノートブックを JupyterLab や IDE で実行して保存すると、実行結果が残り、テストが落ちる。コミットの前と全検査の前に `uv run python -m tools.build_notebooks` で生成し直す。利用者が開いている可能性があるときは、上書きする前に確認する
- スライダーの中の例外は、ノートブックの実行を失敗させない。`tools/notebook_check.find_errors` と `test/sliders/` で検査する
- スライダーの型は、整数（`IntRange`）と小数（`FloatRange`）。2 つの値の制約（割引率 > 成長率など）がある図は、`test/sliders/` で 2 つのスライダーの全部の組み合わせを描き、計算できない組み合わせでは図に理由を出すことを確かめる
- 最適化のテストは、初期値と違う答えになる例を使う。初期値と答えが同じだと、目的関数の符号を反対にしても通る（第 18 章の接点ポートフォリオで起きた）。最適化が失敗した場合の例外にも、テストを置く
- 画面の確認は、ノートブックを `practice/` の下に複製して開く（原本に実行結果が保存されないようにする）
- 特定の資格試験を前提にした表現を、記事とノートブックに入れない
- 手元の参照資料（`docs/article/財務・会計*.md`）は、Git にもサイトにも載せず、記事からリンクしない
- 制度（会計基準・法令・税制）の記述は一次情報で確認し、確認日を記事に書き、出典を outline の「判断の記録」に残す。法令は e-Gov の API（`https://laws.e-gov.go.jp/api/1/articles;lawId=...;article=...`）で条文を取得できる。会計基準の公開 PDF が本文を表示できないときは、macOS の PDFKit（`swift`）で本文を取り出せる
- 作業ブランチとプルリクエストは作らず、`main` に直接コミットする（2026-12-01 の指示）。`main` への push はサイトのデプロイが動くので、指示がなければ確認する
- コミット: Conventional Commits（日本語）。`feat(accounting-programming)`・`docs(article)`・`ci(python)` を分ける
- CI: `.github/workflows/python-ci.yml`（連載の matrix と `article-tools`）、`article-docs.yml`。連載を足すときは `paths` と matrix に足す
