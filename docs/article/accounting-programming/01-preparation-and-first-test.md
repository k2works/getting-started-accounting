---
type: Article
title: "第 1 章: 準備とはじめてのテスト"
description: "貸借対照表の等式「資産 = 負債 + 純資産」を関数にして、pytest でテストを先に書きながら最初のプログラムを作る。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 1 章: 準備とはじめてのテスト

## 1.1 この章の地図

この章では、会計の最初の式である「資産 = 負債 + 純資産」を、Python の関数にします。そして、テストを先に書いてから関数を作る手順（テスト駆動開発、TDD）を体験します。

![貸借対照表の左右の列](images/ch01-balance-sheet.png)

図は、資産が 1,500,000 円、負債が 900,000 円の会社です。左の列が資産（Assets）、右の列が負債（Liabilities）と純資産（Net assets）で、2 つの列の高さは同じになります。図の中の文字は英語にしています（日本語のフォントがない環境でも、表示できるようにするためです）。`Debit side` は左側（借方）、`Credit side` は右側（貸方）です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 貸借対照表の等式 |
| 新しく使う Python | pytest（`def test_…` と `assert`）。関数、型ヒント、`if`、例外は、読み方の紹介だけです（1.5 の表。詳しくは第 2・4・5・6 章） |
| 完成形 | 純資産を求める関数など 3 つの関数と、そのテスト |
| ファイル | 実装: `lib/chapter01/balance_sheet.py`、`lib/chapter01/plot.py`（図）／テスト: `test/chapter01/test_balance_sheet.py`、`test/chapter01/test_plot.py`（自分で書くときは、`practice/chapter01/` に、同じ名前で作ります） |
| 前提 | なし。簿記とプログラミングの知識は要りません |

### 式とコードの対応

| 会計の言葉 | 意味 | コードの名前 |
| :--- | :--- | :--- |
| 資産 | 会社が持っているもの。現金、商品、建物など | `assets` |
| 負債 | 返したり支払ったりする義務。借入金など | `liabilities` |
| 純資産 | 資産から負債を引いた残り | `net_assets` 関数の戻り値、引数 `equity` |

経営分析で使う「自己資本」は、純資産と範囲が違うことがあります。この章では区別せず、第 12 章以降で扱います。コードの引数名 `equity` は、この章では「純資産」の意味です。

## 1.2 環境を準備する

### 必要なもの

| 必要なもの | 説明 |
| :--- | :--- |
| ターミナル | コマンドを打ち込む画面。Windows は「PowerShell」、macOS は「ターミナル」を、検索して開きます |
| Git | サンプルコードを入手するための道具。無いときは、ZIP ファイルでも入手できます（後述） |
| uv | Python と、必要なライブラリを用意する道具。次の手順でインストールします |
| エディタ | コードを書くための道具。[VS Code](https://code.visualstudio.com/) などをお勧めします |

Python 本体を、先に入れておく必要はありません。uv が、必要な版（Python 3.12）を、自動で用意します。初回は、ダウンロードのために、インターネットへの接続が必要で、時間がかかります。

### コマンドの実行のしかた

この記事のコマンドは、コードブロックの内容を、そのままターミナルに貼り付けて、Enter キーを押して実行します。`$` や `>` のようなプロンプトの記号は、書いていません。

### uv をインストールする

Windows の PowerShell では、次のコマンドを実行します。

```bash
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS と Linux では、次のコマンドを実行します。

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

どちらも、インターネット上のスクリプトを実行するコマンドです。実行する前に、[公式の案内](https://docs.astral.sh/uv/getting-started/installation/) に同じコマンドが書かれていることを確かめてください。インストールしたら、ターミナルを開き直して、バージョンが表示されることを確かめます。

```bash
uv --version
```

### サンプルコードを入手する

```bash
git clone https://github.com/k2works/getting-started-accounting.git
```

Git が無いときは、[リポジトリのページ](https://github.com/k2works/getting-started-accounting) の「Code」ボタンから「Download ZIP」を選んで入手し、展開します。

### テストが動くことを確かめる

サンプルコードは、`apps/accounting-programming/python/` にあります。そこへ移動して、ライブラリを用意し、第 1 章の完成形のテストを実行します（ZIP で入手したときは、1 行目のフォルダの名前を、展開したフォルダの名前に置き換えます）。

```bash
cd getting-started-accounting/apps/accounting-programming/python
```

```bash
uv sync
```

```bash
uv run pytest test/chapter01
```

```text
13 passed
```

実際の画面には、ほかに、実行した場所やかかった時間も表示されます。この記事では、結果の行だけを載せます。この先のコマンドは、すべて `apps/accounting-programming/python/` で実行します。

### 完成形と、自分のコード

準備の確認で、テストが**最初から通った**のは、リポジトリに、完成した実装とテストが入っているからです。

| ディレクトリ | 中身 | 使い方 |
| :--- | :--- | :--- |
| `lib/chapterNN/` | 各章の完成した実装 | 答え合わせ用。自分のコードを書き終えてから開く |
| `test/chapterNN/` | 各章の完成したテスト | 答え合わせ用 |
| `practice/chapterNN/` | **自分のコードを書く場所** | 章ごとに、自分で作る |

完成形を写すだけでは、テストを先に書く体験になりません。先に自分で考えて、書いてから、`lib/` と `test/` を開いて、答え合わせをしてください。

## 1.3 予想する

コードを読む前に、次の問いに自分で答えてみてください。紙に書くのがお勧めです。

1. 資産が 1,000,000 円、負債が 600,000 円の会社の、純資産はいくらですか
2. 資産が 500,000 円、負債が 800,000 円の会社の、純資産はどうなりますか
3. 資産と負債がどちらも 1,000,000 円の会社は、「債務超過」でしょうか

## 1.4 貸借対照表の考え方

**貸借対照表**（B/S: Balance Sheet）は、**ある時点**の会社の財政状態を示す表です。左側に資産を、右側に負債と純資産を書きます。右側は「お金をどこから集めたか（調達の源泉）」、左側は「集めたお金が今どんな形になっているか（運用の形態）」を表します。そのため、次の式がいつも成り立ちます。

$$\text{資産} = \text{負債} + \text{純資産}$$

式を変形すると、純資産は「資産 − 負債」です。負債が資産を超えると、純資産はマイナスになります。この状態を**債務超過**と呼びます。

### 区分と並び順

株式会社の貸借対照表の区分は、会社計算規則（第 73〜76 条）で定められています。この章の関数は合計の金額だけを扱うので、区分は表で整理するだけにします。

| 部 | 区分 | 例 |
| :--- | :--- | :--- |
| 資産 | 流動資産 | 現金及び預金、受取手形、売掛金、売買目的有価証券、商品 |
| 資産 | 固定資産（有形固定資産・無形固定資産・投資その他の資産） | 建物、土地 |
| 資産 | 繰延資産 | — |
| 負債 | 流動負債 | 支払手形、買掛金、前受金、未払費用 |
| 負債 | 固定負債 | 社債、長期借入金、退職給付引当金 |
| 純資産 | 株主資本 | 資本金、資本剰余金、利益剰余金、自己株式（差し引く項目） |
| 純資産 | 評価・換算差額等 | その他有価証券評価差額金など |
| 純資産 | 株式引受権・新株予約権 | — |

純資産の部は、個別の貸借対照表の区分です。連結の貸借対照表では、非支配株主持分などが加わります（第 17 章）。

流動と固定は、2 つの考え方で分けます。会社の通常の営業の流れの中で発生する受取手形・売掛金・買掛金などは流動にします（**正常営業循環基準**と呼ばれる考え方です）。そのほかの項目は、多くの場合、1 年以内に現金になるか、支払うかで分けます（**一年基準**）。項目ごとの正確な扱いは、会社計算規則の第 74・75 条で確認してください。

並び順は、現金に近いもの（流動性の高いもの）から並べる**流動性配列法**が使われます。たとえば、財務諸表等規則の第 13 条は、資産と負債の配列を流動性配列法と定めています。

条文は 2026-12-01 に [e-Gov 法令検索](https://laws.e-gov.go.jp/) で確認しました。法令は改正されるので、実務では最新の条文を確認してください。

### 何のための会計か

| 種類 | 目的 | 読む人 |
| :--- | :--- | :--- |
| 財務会計 | 会社の状況を外部に報告する。経営者が、出資者などに対して、お金の使い方と結果を説明する責任（**説明責任**、アカウンタビリティ）を果たす | 株主、銀行など、会社の外の人 |
| 管理会計 | 会社の中の意思決定に役立てる | 経営者、管理者 |

## 1.5 プログラミング

### コードの読み方（最小限）

読むために、最低限の対応を表にします。**全部を覚える必要はありません。** 分からなくなったときに、この表に戻ってきてください。

| 書き方 | 意味 | 詳しくは |
| :--- | :--- | :--- |
| `def 名前(引数):` | 関数を作る。引数を受け取って結果を返す処理に、名前を付ける | 第 4 章 |
| `return 値` | 関数の結果を返す | 第 4 章 |
| `assets: int` | 引数 `assets` は整数（`int`）を渡す、という**型ヒント**。Python は実行するときにはチェックしない | 第 2 章 |
| `-> int` / `-> bool` / `-> None` | 関数が返す値の型ヒント。`bool` は「正しい（`True`）か、正しくない（`False`）か」。テストの関数には `-> None` を付ける | 第 2 章 |
| `1_000_000` | 100 万。`_` は読みやすくするための区切りで、値は変わらない | 第 2 章 |
| `if 条件:` | 条件が成り立つときだけ、字下げした中の処理を実行する | 第 5 章 |
| `raise ValueError(...)` | 「この入力は、おかしい」と、エラーを起こして知らせる | 第 6 章 |
| `from ... import ...` | 他のファイルで作った関数などを読み込む | 第 6 章 |

テストのコードには、次の書き方が出てきます。

| 書き方 | 意味 |
| :--- | :--- |
| `def test_名前() -> None:` | テストを 1 つ作る。pytest は、`test_` で始まる名前の関数を実行する。名前は日本語でよい。「何を確かめるか」を文章で書く |
| `assert 式` | 式が成り立つ（`True` になる）ことを確かめる。成り立たなければ、テストは失敗する |
| `==` | 左と右が等しいかを調べる（`=` は、値を名前に結び付ける別の意味） |
| `assert not 式` | 式が成り立たないことを確かめる |
| `with pytest.raises(ValueError):` | 中の処理で `ValueError` が起きることを確かめる |

### Red: 最初のテストを書く

最初に、実装がまだない関数のテストを書きます。

1. 章のディレクトリを作ります。

    ```bash
    mkdir practice/chapter01
    ```

2. `practice/chapter01/test_balance_sheet.py` を作って、次の内容を書きます。ファイル名は `test_` で始めます。期待する値は、紙で計算して書きます。

    ```python
    from practice.chapter01.balance_sheet import net_assets


    def test_純資産は資産から負債を引いた額() -> None:
        assert net_assets(assets=1_000_000, liabilities=600_000) == 400_000
    ```

3. テストを実行します。

    ```bash
    uv run pytest practice/chapter01
    ```

関数がないので、失敗します。**失敗を確かめることが大切です。**

```text
ModuleNotFoundError: No module named 'practice.chapter01.balance_sheet'
```

### Green: 最小の実装で通す

テストを通す最小の実装は、式をそのまま書くことです。`practice/chapter01/balance_sheet.py` を作って、次の内容を書きます。

```python
def net_assets(assets: int, liabilities: int) -> int:
    return assets - liabilities
```

もう一度、`uv run pytest practice/chapter01` を実行します。

```text
1 passed
```

### 次のテストを足す

2 つ目の問いを、テストにします。テストのファイルの末尾に、書き足します。

```python
def test_負債が資産を超えると純資産はマイナスになる() -> None:
    assert net_assets(assets=500_000, liabilities=800_000) == -300_000
```

```text
2 passed
```

このテストは、実装を変えなくても通ります。式がそのまま使えるからです。このようなテストも、「マイナスになってよい」という仕様の記録として残します。

次に、おかしな入力を考えます。この章では、資産と負債の合計は 0 円以上と決めます。ファイルの 1 行目に `import pytest` を足し、`from` の行との間は 1 行空けます（完成形と同じ形です）。末尾に次のテストを書き足します。

```python
def test_負の金額は受け付けない() -> None:
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=-1, liabilities=0)
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=0, liabilities=-1)
```

`match="0 円以上"` は、エラーの説明文に「0 円以上」が含まれることも確かめます。実行すると、今の実装はエラーを起こさないので、失敗します。

```text
1 failed, 2 passed
```

入力を確かめる 2 行を足します。

```python
def net_assets(assets: int, liabilities: int) -> int:
    if assets < 0 or liabilities < 0:
        raise ValueError("資産と負債は 0 円以上でなければならない")
    return assets - liabilities
```

```text
3 passed
```

### 貸借の一致を確かめる

「資産 = 負債 + 純資産」が成り立つかを調べる関数 `is_balanced` を作ります。先に、テストを書きます。`import` の行を、次のように書き換えます。

```python
from practice.chapter01.balance_sheet import is_balanced, net_assets
```

末尾に、次のテストを足します。1 円だけ多い場合と、少ない場合の両方を確かめます。

```python
def test_資産が負債と純資産の合計に等しければ貸借は一致する() -> None:
    assert is_balanced(assets=1_000_000, liabilities=600_000, equity=400_000)


def test_1円でもずれると貸借は一致しない() -> None:
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=400_001)
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=399_999)
```

実行して `ImportError` で失敗することを確かめたら、実装の末尾に足します。`net_assets` を使うので、同じ計算と入力の確認を、2 回書かずに済みます。

```python
def is_balanced(assets: int, liabilities: int, equity: int) -> bool:
    return net_assets(assets, liabilities) == equity
```

```text
5 passed
```

### 債務超過を調べる

3 つ目の問いは、境界の問題です。「超える」と「以上」では、同じ額のときの答えが変わります。**境界の値は、必ずテストにします。** `import` の行を書き換えて、テストを足します。

```python
from practice.chapter01.balance_sheet import is_balanced, is_insolvent, net_assets
```

```python
def test_負債が資産を超えると債務超過() -> None:
    assert is_insolvent(assets=1_000_000, liabilities=1_000_001)


def test_資産と負債が同じ額なら債務超過ではない() -> None:
    assert not is_insolvent(assets=1_000_000, liabilities=1_000_000)
```

失敗を確かめてから、実装を足します。

```python
def is_insolvent(assets: int, liabilities: int) -> bool:
    return net_assets(assets, liabilities) < 0
```

```text
7 passed
```

### Refactor: 完成した実装

テストがすべて通ったら、読みやすく整えます。ここでは、それぞれの関数に、何を返すかを説明する文（docstring）を足します。完成した `balance_sheet.py` です。

```python
def net_assets(assets: int, liabilities: int) -> int:
    """純資産 = 資産 − 負債 を返す。負債が資産を超えると、マイナスになる。"""
    if assets < 0 or liabilities < 0:
        raise ValueError("資産と負債は 0 円以上でなければならない")
    return assets - liabilities


def is_balanced(assets: int, liabilities: int, equity: int) -> bool:
    """資産 = 負債 + 純資産（equity）が成り立つかを返す。"""
    return net_assets(assets, liabilities) == equity


def is_insolvent(assets: int, liabilities: int) -> bool:
    """債務超過（負債が資産を超え、純資産がマイナス）かを返す。"""
    return net_assets(assets, liabilities) < 0
```

テストを実行して、`7 passed` のままであることを確かめます。**テストが通っているから、安心して書き換えられます。**

完成形のテストです。`test/chapter01/test_balance_sheet.py` は `lib.` から読み込みます。自分のファイルでは、`lib.` を `practice.` にします。

```python
import pytest

from lib.chapter01.balance_sheet import is_balanced, is_insolvent, net_assets


def test_純資産は資産から負債を引いた額() -> None:
    assert net_assets(assets=1_000_000, liabilities=600_000) == 400_000


def test_負債が資産を超えると純資産はマイナスになる() -> None:
    assert net_assets(assets=500_000, liabilities=800_000) == -300_000


def test_負の金額は受け付けない() -> None:
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=-1, liabilities=0)
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=0, liabilities=-1)


def test_資産が負債と純資産の合計に等しければ貸借は一致する() -> None:
    assert is_balanced(assets=1_000_000, liabilities=600_000, equity=400_000)


def test_1円でもずれると貸借は一致しない() -> None:
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=400_001)
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=399_999)


def test_負債が資産を超えると債務超過() -> None:
    assert is_insolvent(assets=1_000_000, liabilities=1_000_001)


def test_資産と負債が同じ額なら債務超過ではない() -> None:
    assert not is_insolvent(assets=1_000_000, liabilities=1_000_000)
```

完成形には、図を描く `plot.py` のテストもあります（図の作り方は第 7 章で学ぶので、ここでは書きません）。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter01
```

```text
13 passed
```

### 予想の答え合わせ

予想した答えを、プログラムで確かめます。次の内容を `practice/chapter01/answer.py` に保存して、`uv run python -m practice.chapter01.answer` で実行します（自分の実装を使うときは、`lib.` を `practice.` にします）。

```python
from lib.chapter01.balance_sheet import is_insolvent, net_assets

for assets, liabilities in [
    (1_000_000, 600_000),
    (500_000, 800_000),
    (1_000_000, 1_000_000),
]:
    equity = net_assets(assets, liabilities)
    print(f"{assets:,} {liabilities:,} {equity:,} {is_insolvent(assets, liabilities)}")
```

```text
1,000,000 600,000 400,000 False
500,000 800,000 -300,000 True
1,000,000 1,000,000 0 False
```

- 1 つ目の問い: 純資産は 400,000 円です
- 2 つ目の問い: 純資産は −300,000 円で、債務超過です
- 3 つ目の問い: 純資産は 0 円で、この章の定義（負債が資産を超える）では、債務超過ではありません

`for` は、組を 1 つずつ取り出して繰り返す書き方（第 5 章）、`f"..."` は、文章の中に値を埋め込む書き方（第 2 章）、`:,` は 3 桁ごとの区切りです。

### ノートブックで試す

Jupyter Notebook（ブラウザーで、コードを少しずつ実行できる道具）で、数字を動かして確かめます。`apps/accounting-programming/python/` で、次のコマンドを実行します。

```bash
uv run jupyter lab --notebook-dir notebooks
```

ターミナルに表示される `http://localhost:8888/lab?token=...` の URL をブラウザーで開き（自動で開くこともあります）、`ch01_preparation_and_first_test.ipynb` を開いて、メニューの Run → Run All Cells を実行します。

- 「スライダーで動かす」の資産と負債のつまみを動かすと、図が描き直されます。つまみを離したときに、再計算します
- 負債を資産より大きくすると、不足分（Deficit）が左の列に現れます
- スライダーの初期値は、「Parameters」のセルの数字です。範囲の外の値や、刻みに合わない値を書くと、エラーになります

終わるときは、ターミナルで Ctrl + C を押します。スライダーは、このサイトの上では動きません。

## 1.6 規則で言うと

1. **式は関数にする。** 会計の式 1 つを、名前の付いた関数 1 つにする
2. **先にテストを書く。** 手で計算できる値を期待値にする
3. **境界を確かめる。** 「超える」か「以上」かは、同じ値のテストで決める
4. **前提をコードにする。** 「金額は 0 円以上」のように、式に書かれていない前提もテストで決める

| 混同しやすい点 | 違い |
| :--- | :--- |
| 純資産と現金 | 純資産は、資産と負債の差を表す金額です。同じ額の現金があるという意味ではありません |
| 債務超過と資金不足 | 債務超過は、負債が資産を超える状態です。支払いに使う現金が足りるかどうかは、別の問題です |
| 貸借の一致と正しさ | 左右が一致しても、金額や科目が正しいとは限りません。同じ額の誤りが両側にあれば、一致します |

**このモデルが成り立たない場面**: この章の関数は、合計の金額しか扱いません。流動と固定の区分がないので、支払いの能力は分かりません（第 13 章）。また、金額は帳簿に記録した値であり、会社を売ったときの値段（企業価値）とは一般に異なります（第 19 章）。

## 1.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、`net_assets`、`is_balanced`、`is_insolvent` を自分で書いてください。その後、本文と見比べます |
| 生成 | 負債と純資産から資産の合計を求める関数 `total_assets` を、テストから書いてください。純資産はマイナスでもよいことにします。負債が負のときと、計算した資産が負になるときは、`ValueError` にします |
| 多様 | 資産が 800,000 円、負債が 950,000 円の会社の、純資産と、債務超過かどうかを、手で計算してから確かめてください |
| 交互 | 資産 1,000,000 円、負債 600,000 円の会社が、銀行から 200,000 円を借りて、現金で受け取りました。資産、負債、純資産は、それぞれいくらになりますか。手で計算してから、関数で確かめてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 本文の完成形と見比べます。次の 3 点を確かめてください。

    - 資産か負債が負のとき、`ValueError` を出しているか
    - `is_balanced` が、`net_assets` を使っているか
    - `is_insolvent` で、純資産が 0 のときに `False` になるか

    **生成**: テストを先に書きます。

    ```python
    def test_資産は負債と純資産の合計() -> None:
        assert total_assets(liabilities=600_000, equity=400_000) == 1_000_000
        assert total_assets(liabilities=800_000, equity=-300_000) == 500_000


    def test_負の負債と負になる資産は受け付けない() -> None:
        with pytest.raises(ValueError):
            total_assets(liabilities=-1, equity=10)
        with pytest.raises(ValueError):
            total_assets(liabilities=100, equity=-101)
    ```

    実装の例です。

    ```python
    def total_assets(liabilities: int, equity: int) -> int:
        assets = liabilities + equity
        if liabilities < 0 or assets < 0:
            raise ValueError("資産と負債は 0 円以上でなければならない")
        return assets
    ```

    **多様**: 純資産は −150,000 円で、債務超過です。

    ```python
    def test_多様の解答() -> None:
        assert net_assets(800_000, 950_000) == -150_000
        assert is_insolvent(800_000, 950_000)
    ```

    **交互**: 現金（資産）が 200,000 円増え、借入金（負債）も 200,000 円増えます。資産は 1,200,000 円、負債は 800,000 円で、純資産は 400,000 円のまま変わりません。お金を借りても、純資産は増えません。

    ```python
    def test_交互の解答() -> None:
        before = net_assets(1_000_000, 600_000)
        after = net_assets(1_000_000 + 200_000, 600_000 + 200_000)
        assert before == after == 400_000
    ```

## 1.8 振り返り

次の 3 つを、短くノートに書いてください。

- 予想した値と、結果は一致しましたか。違っていたら、何が原因でしたか
- 詰まった所はどこでしたか
- 身の回りの「資産と負債」で、試してみたい数字は何ですか

## 1.9 まとめ

- 「資産 = 負債 + 純資産」を、`net_assets`、`is_balanced`、`is_insolvent` の 3 つの関数にした
- テストを先に書いて失敗を確かめ、最小の実装で通し、整える手順（Red → Green → Refactor）を体験した
- 境界の値（1 円のずれ、同じ額）は、テストで決める

[第 2 章](02-data-types-and-variables.md) では、型と変数を学び、損益計算書の利益を計算します。
