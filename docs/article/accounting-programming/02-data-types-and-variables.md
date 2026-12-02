---
type: Article
title: "第 2 章: 型と変数、損益計算書の利益"
description: "損益計算書の利益を上から順に求める関数を作りながら、整数と小数の型、変数、誤差を学ぶ。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 2 章: 型と変数、損益計算書の利益

## 2.1 この章の地図

損益計算書の利益を、上から順に計算する関数を作ります。同時に、Python の値の**型**と、小数の計算の落とし穴を学びます。

![損益計算書の利益](images/ch02-profits.png)

図は、ある架空の会社の、売上高（Sales）、売上総利益（Gross）、営業利益（Operating）、経常利益（Ordinary）です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 損益計算書の利益 |
| 新しく使う Python | 型（`int`・`float`・`str`・`bool`）、変数と f 文字列 |
| ファイル | `lib/chapter02/income_statement.py`、`test/chapter02/`（自分で書くときは `practice/chapter02/`） |
| 前提 | [第 1 章](01-preparation-and-first-test.md) の、関数とテストの書き方 |

| 会計の式 | コードの名前 |
| :--- | :--- |
| 売上総利益 = 売上高 − 売上原価 | `gross_profit` |
| 営業利益 = 売上総利益 − 販売費及び一般管理費 | `operating_profit` |
| 経常利益 = 営業利益 + 営業外収益 − 営業外費用 | `ordinary_profit` |
| 税引前当期純利益 = 経常利益 + 特別利益 − 特別損失 | `pretax_profit` |
| 当期純利益 = 税引前当期純利益 − 法人税等 | `net_income` |

## 2.2 予想する

紙で答えてから、先へ進みます。ある会社の 1 年間は、次のとおりです。法人税等は、**仮に**税引前の利益の 30% とします。

| 項目 | 金額（円） |
| :--- | ---: |
| 売上高 | 5,000,000 |
| 売上原価 | 3,000,000 |
| 販売費及び一般管理費 | 1,200,000 |
| 営業外収益 | 50,000 |
| 営業外費用 | 150,000 |
| 特別利益 | 100,000 |
| 特別損失 | 300,000 |

1. 営業利益はいくらですか
2. 当期純利益はいくらですか
3. Python で `int(100 * 0.29)`（100 円の 29% を整数にする）を計算すると、いくつになるでしょうか

## 2.3 損益計算書の考え方

**損益計算書**（P/L: Profit and Loss statement）は、**ある期間**の経営成績を示す表です。会社計算規則では、売上高から順に次の項目に区分し（第 88 条）、途中の利益を表示します（第 89〜92 条、第 94 条）。

| 順 | 利益 | 何が分かるか（目安） |
| :--- | :--- | :--- |
| 1 | 売上総利益 | 商品やサービスそのもののもうけ |
| 2 | 営業利益 | 本業のもうけ。販売や管理の費用も引いた後 |
| 3 | 経常利益 | 利息の受け取り・支払いなど、本業以外の毎期の損益も含めたもうけ |
| 4 | 税引前当期純利益 | 臨時の損益（特別利益・特別損失）も含めた税金の前の利益 |
| 5 | 当期純利益 | 法人税等を引いた後の利益 |

- 利益がマイナスのときは、「営業損失」のように、損失の名前で表示します
- 実際の損益計算書では、法人税等のほかに「法人税等調整額」を表示することがあります（第 93 条。第 16 章）。連結の損益計算書では、利益の区分が増えます（第 17 章）

条文は 2026-12-01 に [e-Gov 法令検索](https://laws.e-gov.go.jp/) で確認しました。

!!! note "税率は仮定の値です"
    この章の法人税等は、利益に 30% などの仮の税率を掛けた値です。実際の法人税は、会計の利益ではなく、税法の**課税所得**から計算します（第 16 章）。

## 2.4 プログラミング

### 型と変数

Python の値には、**型**（値の種類）があります。

| 型 | 意味 | 例 |
| :--- | :--- | :--- |
| `int` | 整数 | `5_000_000` |
| `float` | 小数（浮動小数点数） | `0.16` |
| `str` | 文字の並び（文字列） | `"営業利益"` |
| `bool` | 真か偽か | `True`、`False` |

**変数**は、値に付ける名前です。アプリのディレクトリで `uv run python` を実行すると、1 行ずつ試せます（終わるときは `exit()`）。

```text
>>> sales = 5_000_000
>>> cost = 3_000_000
>>> sales - cost
2000000
>>> type(sales - cost)
<class 'int'>
>>> type(cost / sales)
<class 'float'>
>>> f"原価の割合は {cost / sales:.1%} です"
'原価の割合は 60.0% です'
```

- `=` は、右の値に左の名前を付けます
- `/` の結果は、割り切れても `float` になります。`//` は、割り算の結果を小数点以下で**切り下げた**値で、整数どうしなら `int` です
- `f"..."`（f 文字列）は、`{ }` の中の値を文章に埋め込みます。`:,` は 3 桁区切り、`:.1%` は小数第 1 位までの百分率です

この連載では、**金額は円の `int`、比率は `float`** にします。

### Red と Green: 売上総利益と営業利益

`practice/chapter02/` を作り（`mkdir practice/chapter02`）、テストを先に書きます。`practice/chapter02/test_income_statement.py` です。

<!-- replay: imports practice/chapter02/test_income_statement.py -->
```python
from practice.chapter02.income_statement import gross_profit, operating_profit
```

<!-- replay: add practice/chapter02/test_income_statement.py -->
```python
def test_売上総利益は売上高から売上原価を引いた額() -> None:
    assert gross_profit(sales=5_000_000, cost_of_sales=3_000_000) == 2_000_000


def test_営業利益は売上総利益から販管費を引いた額() -> None:
    assert operating_profit(gross=2_000_000, selling_expenses=1_200_000) == 800_000


def test_費用が大きければ利益はマイナスになる() -> None:
    assert operating_profit(gross=1_000_000, selling_expenses=1_000_001) == -1
```

`uv run pytest practice/chapter02` を実行すると、実装がないので失敗します。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter02.income_statement'
```

`practice/chapter02/income_statement.py` に、実装を書きます。

<!-- replay: add practice/chapter02/income_statement.py -->
```python
def gross_profit(sales: int, cost_of_sales: int) -> int:
    """売上総利益 = 売上高 − 売上原価。"""
    return sales - cost_of_sales


def operating_profit(gross: int, selling_expenses: int) -> int:
    """営業利益 = 売上総利益 − 販売費及び一般管理費。"""
    return gross - selling_expenses
```

<!-- replay: run -->
```text
3 passed
```

### 経常利益と税引前当期純利益

同じように、テストを足します。まず、1 行目からの `import` を次のように書き換えます。長い `import` は、`( )` で囲んで複数の行に分けられます。

<!-- replay: imports practice/chapter02/test_income_statement.py -->
```python
from practice.chapter02.income_statement import (
    gross_profit,
    operating_profit,
    ordinary_profit,
    pretax_profit,
)
```

引数が多いので、テストでは `名前=値` の形で書き、取り違えを防ぎます。

<!-- replay: add practice/chapter02/test_income_statement.py -->
```python
def test_経常利益は営業外の収益を足して費用を引く() -> None:
    assert (
        ordinary_profit(
            operating=800_000,
            non_operating_income=50_000,
            non_operating_expenses=150_000,
        )
        == 700_000
    )


def test_税引前当期純利益は特別利益を足して特別損失を引く() -> None:
    assert (
        pretax_profit(
            ordinary=700_000,
            extraordinary_income=100_000,
            extraordinary_losses=300_000,
        )
        == 500_000
    )
```

失敗を確かめたら、実装を足します。

<!-- replay: add practice/chapter02/income_statement.py -->
```python
def ordinary_profit(
    operating: int, non_operating_income: int, non_operating_expenses: int
) -> int:
    """経常利益 = 営業利益 + 営業外収益 − 営業外費用。"""
    return operating + non_operating_income - non_operating_expenses


def pretax_profit(
    ordinary: int, extraordinary_income: int, extraordinary_losses: int
) -> int:
    """税引前当期純利益 = 経常利益 + 特別利益 − 特別損失。"""
    return ordinary + extraordinary_income - extraordinary_losses
```

<!-- replay: run -->
```text
5 passed
```

### 法人税等と、小数の落とし穴

税率 29% を `0.29` という `float` にして掛けると、思わぬ値になります。

```text
>>> 100 * 0.29
28.999999999999996
>>> 0.1 + 0.2
0.30000000000000004
```

コンピューターは、小数を 2 進数で近似して持つので、わずかな誤差が出ます。この値を `int` にすると、小数点以下が切り捨てられて、29 円のはずが 1 円ずれます。そこで、税率は**整数のパーセント**で受け取り、整数のまま `* 29 // 100` と計算します。テストを先に書きます。

`pytest.mark.parametrize` は、値を変えて同じテストを繰り返す書き方です。下の例では、1 つの関数が、2 件のテストになります。

1 行目からの `import` を、次のように書き換えます。`import pytest` を足し、`from` の行との間は 1 行空けます。

<!-- replay: imports practice/chapter02/test_income_statement.py -->
```python
import pytest

from practice.chapter02.income_statement import (
    gross_profit,
    income_tax,
    operating_profit,
    ordinary_profit,
    pretax_profit,
)
```

<!-- replay: add practice/chapter02/test_income_statement.py -->
```python
def test_法人税等は税引前の利益に仮定した税率を掛ける() -> None:
    assert income_tax(pretax=500_000, tax_rate_percent=30) == 150_000


def test_法人税等の1円未満は切り捨てる() -> None:
    assert income_tax(pretax=100, tax_rate_percent=29) == 29
    assert income_tax(pretax=199, tax_rate_percent=30) == 59


def test_利益がないときの法人税等は0() -> None:
    assert income_tax(pretax=-500_000, tax_rate_percent=30) == 0
    assert income_tax(pretax=0, tax_rate_percent=100) == 0


@pytest.mark.parametrize("rate", [0, 100])
def test_税率は0と100を受け付ける(rate: int) -> None:
    assert income_tax(pretax=1_000, tax_rate_percent=rate) == 10 * rate


@pytest.mark.parametrize("rate", [-1, 101])
def test_範囲の外の税率は受け付けない(rate: int) -> None:
    with pytest.raises(ValueError, match="税率"):
        income_tax(pretax=1_000, tax_rate_percent=rate)
```

<!-- replay: add practice/chapter02/income_statement.py -->
```python
def income_tax(pretax: int, tax_rate_percent: int) -> int:
    """仮定した税率（パーセント）の法人税等を返す。1 円未満は切り捨てる。

    実際の法人税は、会計の利益ではなく課税所得から計算する（第 16 章）。
    小数の掛け算は誤差が出るので、整数のまま計算する。
    """
    if not 0 <= tax_rate_percent <= 100:
        raise ValueError("税率は 0 以上 100 以下のパーセントで指定する")
    return max(pretax, 0) * tax_rate_percent // 100
```

- `max(pretax, 0)` は、利益がマイナスのときに税金を 0 にします。実際の税務では、損失の繰り越しなど、ほかの扱いがあります。この章では扱いません
- 1 円未満を切り捨てるのは、この章で決めた仮定です。**端数をどう扱うかは、必ずコードに書いて、テストで固定します**
- お金の小数を正確に扱う `Decimal` という型もあります。この連載では、整数で計算できる形を使います

<!-- replay: run -->
```text
12 passed
```

### 当期純利益と、利益の割合

最後に、当期純利益と、売上高に対する利益の割合を作ります。割合は `float` なので、テストでは `==` ではなく `pytest.approx`（ほぼ等しい）で比べます。

<!-- replay: imports practice/chapter02/test_income_statement.py -->
```python
import pytest

from practice.chapter02.income_statement import (
    gross_profit,
    income_tax,
    net_income,
    operating_profit,
    ordinary_profit,
    pretax_profit,
    profit_to_sales_ratio,
)
```

<!-- replay: add practice/chapter02/test_income_statement.py -->
```python
def test_当期純利益は税引前の利益から法人税等を引いた額() -> None:
    assert net_income(pretax=500_000, taxes=150_000) == 350_000


def test_売上高に対する利益の割合は小数になる() -> None:
    ratio = profit_to_sales_ratio(profit=800_000, sales=5_000_000)
    assert ratio == pytest.approx(0.16)


def test_売上高が1円でも割合を計算できる() -> None:
    assert profit_to_sales_ratio(profit=1, sales=1) == pytest.approx(1.0)


@pytest.mark.parametrize("sales", [0, -1])
def test_売上高が0以下なら割合は計算できない(sales: int) -> None:
    with pytest.raises(ValueError, match="売上高"):
        profit_to_sales_ratio(profit=100, sales=sales)
```

<!-- replay: add practice/chapter02/income_statement.py -->
```python
def net_income(pretax: int, taxes: int) -> int:
    """当期純利益 = 税引前当期純利益 − 法人税等。"""
    return pretax - taxes


def profit_to_sales_ratio(profit: int, sales: int) -> float:
    """売上高に対する利益の割合（0.16 は 16%）を返す。"""
    if sales <= 0:
        raise ValueError("売上高は 1 円以上でなければならない")
    return profit / sales
```

<!-- replay: run -->
```text
17 passed
```

### Refactor

どの関数も、引数と戻り値の型を書き、1 行の説明を付けました。引数の名前を会計の言葉にそろえたので、式をそのまま読めます。完成形は `lib/chapter02/income_statement.py` です。章のテスト（図のテストを含む）は、次のとおりです。

```bash
uv run pytest test/chapter02
```

```text
19 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter02/answer.py` に保存して、`uv run python -m practice.chapter02.answer` で実行します。

```python
from lib.chapter02.income_statement import (
    gross_profit,
    income_tax,
    net_income,
    operating_profit,
    ordinary_profit,
    pretax_profit,
)

operating = operating_profit(gross_profit(5_000_000, 3_000_000), 1_200_000)
ordinary = ordinary_profit(operating, 50_000, 150_000)
pretax = pretax_profit(ordinary, 100_000, 300_000)
taxes = income_tax(pretax, 30)
print(f"営業利益 {operating:,}")
print(f"当期純利益 {net_income(pretax, taxes):,}")
print(int(100 * 0.29), income_tax(100, 29))
```

```text
営業利益 800,000
当期純利益 350,000
28 29
```

- 1 つ目の問い: 営業利益は 800,000 円です
- 2 つ目の問い: 経常利益 700,000 円、税引前当期純利益 500,000 円から、法人税等 150,000 円を引いて、350,000 円です
- 3 つ目の問い: `28` です。整数で計算する `income_tax` は、`29` を返します

### ノートブックで試す

`notebooks/ch02_data_types_and_variables.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。スライダーで売上高・売上原価・販管費・営業外費用を動かし、どの利益から下が変わるかを確かめます。

## 2.5 規則で言うと

1. **金額は整数で持つ。** 小数の掛け算を金額にそのまま使わない
2. **端数の扱いを決めて、テストで固定する**
3. **利益は上から順に作る。** 前の利益を、次の関数の入力にする

| 混同しやすい点 | 違い |
| :--- | :--- |
| 営業利益と経常利益 | 経常利益は、営業利益に営業外の収益と費用を加減した利益です |
| 営業外と特別 | この章では、毎期くり返し起こる本業以外の損益を営業外、臨時の損益を特別と考えます |
| `/` と `//` | `/` は小数の結果、`//` は切り下げた結果です。マイナスの数では `-7 // 2` が `-4` になります |

**このモデルが成り立たない場面**: 法人税等を利益の一定の割合にする計算は、会計の利益と課税所得が違うと成り立ちません（第 16 章）。また、利益が出ていても、現金が増えているとは限りません（第 11 章）。

## 2.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、利益の 5 つの式を紙に書いてください |
| 生成 | 利益と利益の差（たとえば、営業利益から経常利益への増減）を返す関数 `profit_change(before, after)` を、テストから書いてください |
| 多様 | 税引前の利益が 1,234,567 円、税率 30% のときの法人税等（切り捨て）と当期純利益を、手で計算してから確かめてください |
| 交互 | 第 1 章の復習です。資産 3,000,000 円、負債 1,800,000 円の会社が、350,000 円の当期純利益を出して、その分の現金が増えました。純資産はいくらになりますか（ほかの変化はないとします） |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 2.1 の表と見比べます。

    **生成**: テストと実装の例です。

    ```python
    def profit_change(before: int, after: int) -> int:
        return after - before


    def test_利益の差は後から前を引く() -> None:
        assert profit_change(800_000, 700_000) == -100_000
    ```

    **多様**: 法人税等は 370,370 円、当期純利益は 864,197 円です。

    ```python
    def test_多様の解答() -> None:
        taxes = income_tax(1_234_567, 30)
        assert (taxes, net_income(1_234_567, taxes)) == (370_370, 864_197)
    ```

    **交互**: 資産が 350,000 円増えて 3,350,000 円、負債は変わらないので、純資産は 1,550,000 円です。

    ```python
    def test_交互の解答() -> None:
        assert net_assets(3_000_000 + 350_000, 1_800_000) == 1_550_000
    ```

## 2.7 振り返り

- 予想は当たりましたか。3 つ目の結果を、誰かに説明するとしたら、どう言いますか
- `/` と `//` を使い分ける場面を 1 つ書いてください

## 2.8 まとめ

- 損益計算書の利益を、上から順に関数にした
- 金額は `int`、比率は `float` にして、端数の扱いはテストで固定した

[第 3 章](03-containers-and-journal.md) では、リストと辞書を使って、仕訳を集計します。
