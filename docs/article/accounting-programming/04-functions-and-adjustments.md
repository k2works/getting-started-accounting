---
type: Article
title: "第 4 章: 関数と決算整理"
description: "減価償却、貸倒引当金、経過勘定の月割り、減損を関数にしながら、引数・戻り値・デフォルト値を学ぶ。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 4 章: 関数と決算整理

## 4.1 この章の地図

決算の前には、帳簿の金額を期末の状態に合わせる**決算整理**をします。その計算を関数にしながら、関数の書き方をくわしく学びます。

![定額法と定率法の帳簿価額](images/ch04-depreciation.png)

図は、ある備品の帳簿価額が、年とともに減る様子です。実線が定額法（Straight-line）、破線が定率法（Declining-balance）です。この定率法は、学習用に簡略化したものです。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 減価償却、貸倒引当金、経過勘定、減損損失 |
| 新しく使う Python | 関数（キーワード引数、デフォルト値）、関数から関数を呼ぶ |
| ファイル | `lib/chapter04/adjustments.py`、`test/chapter04/` |
| 前提 | [第 3 章](03-containers-and-journal.md) |

| 会計の式 | コードの名前 |
| :--- | :--- |
| 定額法 =（取得原価 − 残存価額）÷ 耐用年数 | `straight_line_depreciation` |
| 定率法 =（取得原価 − 償却累計額）× 償却率 | `declining_balance_depreciation` |
| 貸倒引当金 = 債権の残高 × 設定率 | `doubtful_allowance` |
| 月割り = 1 年分 × 月数 ÷ 12 | `months_portion` |

## 4.2 予想する

1. 1,000,000 円の備品（残存価額 0、耐用年数 5 年）を定額法で償却すると、1 年分はいくらですか
2. 同じ備品を、償却率 0.400 の定率法で償却すると、**2 年目**の分はいくらですか
3. 売掛金 3,000,000 円に 2% の貸倒引当金を設定します。引当金の残高が 45,000 円あるとき、今回、繰り入れる金額はいくらですか

## 4.3 決算整理の考え方

### 減価償却

長く使う固定資産は、買ったときに全額を費用にせず、使う期間にわたって少しずつ費用にします。これが**減価償却**です。土地のように、使っても価値が減らないと考える資産は償却しません。

- **定額法**は、毎年同じ額を費用にします
- **定率法**は、まだ償却していない残高に、同じ率を掛けます。最初の年ほど費用が大きくなります
- 帳簿への書き方には、固定資産の金額を直接減らす**直接法**と、**減価償却累計額**に積み上げる**間接法**があります

!!! warning "税法の減価償却とは違います"
    税法の定率法には、保証率や改定償却率などの決まりがあります。この章の定率法は式の形を学ぶための簡略版で、1 円未満の切り捨ても学習用の仮定です。

### 引当金と経過勘定

将来の損失や支払いに備えて、今の期の費用を計上するのが**引当金**です。回収できないかもしれない債権に備える**貸倒引当金**のほか、賞与引当金や退職給付引当金などの**負債性引当金**があります（負債の部の区分は会社計算規則 第 75 条）。

お金の受け払いの時期と、費用や収益の期間がずれるときは、**経過勘定**で調整します。

| 経過勘定 | どんなとき | 部 |
| :--- | :--- | :--- |
| 前払費用 | 次の期の分を先に払った | 資産 |
| 未収収益 | 今の期の分をまだ受け取っていない | 資産 |
| 前受収益 | 次の期の分を先に受け取った | 負債 |
| 未払費用 | 今の期の分をまだ払っていない | 負債 |

### 減損損失

固定資産の収益性が下がったときは、次の順で調べます。

1. **兆候**: 減損の可能性を示す出来事があるか
2. **認識**: 割り引く前の将来キャッシュ・フローの合計が、帳簿価額を下回るか
3. **測定**: 帳簿価額を**回収可能価額**まで減らし、減った額を減損損失にする

回収可能価額は、**使用価値**（使い続けて得られる将来キャッシュ・フローの現在価値。第 9 章）と、**正味売却価額**（時価から処分の費用の見込みを引いた額）の、高い方です。この手順は、企業会計審議会の[固定資産の減損に係る会計基準](https://www.fsa.go.jp/news/newsj/14/singi/f-20020809-1/f-20020809b.pdf)（2026-12-01 に確認）によります。

### ソフトウェア

ソフトウェアは、目的（研究開発、受注制作、市場販売、自社利用）によって会計処理が分かれます。この章では扱いません。

## 4.4 プログラミング

### 関数の書き方

```text
>>> def monthly(annual, months=1):
...     return annual * months // 12
...
>>> monthly(120_000)
10000
>>> monthly(120_000, months=3)
30000
>>> monthly(months=6, annual=120_000)
60000
```

- `months=1` は**デフォルト値**です。呼ぶときに省略すると、1 になります
- `名前=値` の形（**キーワード引数**）で渡すと、順番を気にせず、意味も読み取れます
- `return` を実行すると、関数はそこで終わり、値を呼び出し元に返します

### Red と Green: 定額法

`practice/chapter04/` を作り、`test_adjustments.py` を書きます。

<!-- replay: imports practice/chapter04/test_adjustments.py -->
```python
import pytest

from practice.chapter04.adjustments import straight_line_depreciation
```

<!-- replay: add practice/chapter04/test_adjustments.py -->
```python
def test_定額法は毎年同じ額を償却する() -> None:
    assert straight_line_depreciation(cost=1_000_000, useful_life=5) == 200_000


def test_定額法は残存価額を引いてから割る() -> None:
    assert (
        straight_line_depreciation(
            cost=1_000_000, useful_life=5, residual_value=100_000
        )
        == 180_000
    )


def test_定額法の1円未満は切り捨てる() -> None:
    assert straight_line_depreciation(cost=1_000_000, useful_life=3) == 333_333


def test_耐用年数1年と残存価額の両端は受け付ける() -> None:
    assert straight_line_depreciation(cost=100, useful_life=1) == 100
    assert straight_line_depreciation(cost=100, useful_life=1, residual_value=100) == 0


@pytest.mark.parametrize(
    ("useful_life", "residual"), [(0, 0), (-1, 0), (5, -1), (5, 101)]
)
def test_定額法のおかしな入力は受け付けない(useful_life: int, residual: int) -> None:
    with pytest.raises(ValueError):
        straight_line_depreciation(100, useful_life, residual_value=residual)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter04.adjustments'
```

残存価額は、指定しなければ 0 にします。

<!-- replay: add practice/chapter04/adjustments.py -->
```python
def straight_line_depreciation(
    cost: int, useful_life: int, residual_value: int = 0
) -> int:
    """定額法の 1 年分の減価償却費 = (取得原価 − 残存価額) ÷ 耐用年数。"""
    if useful_life <= 0:
        raise ValueError("耐用年数は 1 年以上でなければならない")
    if not 0 <= residual_value <= cost:
        raise ValueError("残存価額は 0 以上、取得原価以下でなければならない")
    return (cost - residual_value) // useful_life
```

`not 0 <= residual_value <= cost` は、「0 以上、取得原価以下」でないときに真になります。

<!-- replay: run -->
```text
8 passed
```

### 定率法と帳簿価額の推移

毎年の帳簿価額をリストにすると、2 つの方法を比べられます。

<!-- replay: imports practice/chapter04/test_adjustments.py -->
```python
import pytest

from practice.chapter04.adjustments import (
    declining_balance_depreciation,
    declining_book_values,
    straight_line_book_values,
    straight_line_depreciation,
)
```

<!-- replay: add practice/chapter04/test_adjustments.py -->
```python
def test_定率法は未償却の残高に償却率を掛ける() -> None:
    assert declining_balance_depreciation(1_000_000, 0, rate_permille=400) == 400_000
    assert (
        declining_balance_depreciation(1_000_000, 400_000, rate_permille=400) == 240_000
    )


def test_定率法の1円未満は切り捨てる() -> None:
    assert declining_balance_depreciation(999, 0, rate_permille=400) == 399


def test_定額法の帳簿価額の推移() -> None:
    assert straight_line_book_values(1_000_000, 4) == [
        1_000_000,
        750_000,
        500_000,
        250_000,
        0,
    ]


def test_定率法の帳簿価額の推移() -> None:
    assert declining_book_values(1_000_000, rate_permille=400, years=3) == [
        1_000_000,
        600_000,
        360_000,
        216_000,
    ]
```

償却率は、小数の誤差を避けて、千分率の整数（0.400 は 400）で渡します。

<!-- replay: add practice/chapter04/adjustments.py -->
```python
def declining_balance_depreciation(
    cost: int, accumulated: int, rate_permille: int
) -> int:
    """定率法の 1 年分の減価償却費 = (取得原価 − 償却累計額) × 償却率。

    償却率は千分率（400 は 0.400）で指定する。税法の保証率などは扱わない。
    """
    return (cost - accumulated) * rate_permille // 1000


def straight_line_book_values(cost: int, years: int) -> list[int]:
    """定額法（残存価額 0）の帳簿価額を、取得時から years 年後まで並べる。"""
    expense = straight_line_depreciation(cost, years)
    return [cost - expense * year for year in range(years + 1)]


def declining_book_values(cost: int, rate_permille: int, years: int) -> list[int]:
    """定率法の帳簿価額を、取得時から years 年後まで並べる。"""
    values = [cost]
    for _ in range(years):
        accumulated = cost - values[-1]
        expense = declining_balance_depreciation(cost, accumulated, rate_permille)
        values.append(values[-1] - expense)
    return values
```

- `[... for year in range(years + 1)]` は、`year` を 0 から `years` まで変えながら、リストを作ります
- `range(n)` は 0 から n − 1 までの整数です。使わない番号は `_` という名前にします
- `values[-1]` は、リストの最後の値です
- `declining_book_values` は、中で `declining_balance_depreciation` を呼びます。**式は 1 か所にだけ書きます**

<!-- replay: run -->
```text
12 passed
```

### 貸倒引当金と経過勘定

引当金は、必要な額と今の残高の差だけを調整します（差額を補う方法）。

<!-- replay: imports practice/chapter04/test_adjustments.py -->
```python
import pytest

from practice.chapter04.adjustments import (
    allowance_adjustment,
    declining_balance_depreciation,
    declining_book_values,
    doubtful_allowance,
    months_portion,
    straight_line_book_values,
    straight_line_depreciation,
)
```

<!-- replay: add practice/chapter04/test_adjustments.py -->
```python
def test_貸倒引当金は債権の残高に設定率を掛ける() -> None:
    assert doubtful_allowance(receivables=3_000_000, rate_percent=2) == 60_000
    assert doubtful_allowance(receivables=149, rate_percent=1) == 1


def test_引当金は足りない分だけ繰り入れる() -> None:
    assert allowance_adjustment(required=60_000, current_balance=45_000) == 15_000


def test_引当金が多すぎるときは戻し入れでマイナスになる() -> None:
    assert allowance_adjustment(required=60_000, current_balance=70_000) == -10_000


def test_1年分の金額を月数で分ける() -> None:
    assert months_portion(annual_amount=120_000, months=3) == 30_000
    assert months_portion(annual_amount=100, months=1) == 8


@pytest.mark.parametrize(("months", "expected"), [(0, 0), (12, 120_000)])
def test_月数の両端は受け付ける(months: int, expected: int) -> None:
    assert months_portion(120_000, months) == expected


@pytest.mark.parametrize("months", [-1, 13])
def test_範囲の外の月数は受け付けない(months: int) -> None:
    with pytest.raises(ValueError, match="月数"):
        months_portion(120_000, months)
```

<!-- replay: add practice/chapter04/adjustments.py -->
```python
def doubtful_allowance(receivables: int, rate_percent: int) -> int:
    """貸倒引当金の必要額 = 債権の残高 × 設定率（パーセント）。"""
    return receivables * rate_percent // 100


def allowance_adjustment(required: int, current_balance: int) -> int:
    """引当金の調整額。プラスは繰り入れ、マイナスは戻し入れ。"""
    return required - current_balance


def months_portion(annual_amount: int, months: int) -> int:
    """1 年分の金額のうち、months か月分を返す（経過勘定の月割り）。"""
    if not 0 <= months <= 12:
        raise ValueError("月数は 0 以上 12 以下にする")
    return annual_amount * months // 12
```

<!-- replay: run -->
```text
20 passed
```

### 減損損失

認識の判定には「割り引く前」の将来キャッシュ・フローを、測定には回収可能価額を使います。**2 つの数を取り違えないように**、テストを分けます。

<!-- replay: imports practice/chapter04/test_adjustments.py -->
```python
import pytest

from practice.chapter04.adjustments import (
    allowance_adjustment,
    declining_balance_depreciation,
    declining_book_values,
    doubtful_allowance,
    impairment_loss,
    months_portion,
    recoverable_amount,
    straight_line_book_values,
    straight_line_depreciation,
)
```

<!-- replay: add practice/chapter04/test_adjustments.py -->
```python
def test_回収可能価額は正味売却価額と使用価値の高い方() -> None:
    assert recoverable_amount(net_selling_price=500, value_in_use=700) == 700
    assert recoverable_amount(net_selling_price=800, value_in_use=700) == 800


def test_割引前キャッシュフローが帳簿価額を下回れば減損損失を計上する() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=999, recoverable=700) == 300


def test_割引前キャッシュフローが帳簿価額以上なら減損損失を認識しない() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=1_000, recoverable=700) == 0


def test_回収可能価額が帳簿価額以上なら損失はマイナスにならない() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=900, recoverable=1_100) == 0
```

<!-- replay: add practice/chapter04/adjustments.py -->
```python
def recoverable_amount(net_selling_price: int, value_in_use: int) -> int:
    """回収可能価額 = 正味売却価額と使用価値の、高い方。"""
    return max(net_selling_price, value_in_use)


def impairment_loss(
    book_value: int, undiscounted_cash_flows: int, recoverable: int
) -> int:
    """減損の兆候がある資産の減損損失を返す。

    割り引く前の将来キャッシュ・フローが帳簿価額を下回るときに認識し、
    帳簿価額を回収可能価額まで減らす。
    """
    if undiscounted_cash_flows >= book_value:
        return 0
    return max(book_value - recoverable, 0)
```

<!-- replay: run -->
```text
24 passed
```

### Refactor

完成形は `lib/chapter04/adjustments.py` です。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter04
```

```text
26 passed
```

### 予想の答え合わせ

`practice/chapter04/answer.py` に保存して、`uv run python -m practice.chapter04.answer` で実行します。

```python
from lib.chapter04.adjustments import (
    allowance_adjustment,
    declining_balance_depreciation,
    doubtful_allowance,
    straight_line_depreciation,
)

print(straight_line_depreciation(1_000_000, 5))
first = declining_balance_depreciation(1_000_000, 0, 400)
print(first, declining_balance_depreciation(1_000_000, first, 400))
required = doubtful_allowance(3_000_000, 2)
print(required, allowance_adjustment(required, 45_000))
```

```text
200000
400000 240000
60000 15000
```

- 1 つ目の問い: 200,000 円です
- 2 つ目の問い: 1 年目は 400,000 円、2 年目は残り 600,000 円の 40% で 240,000 円です
- 3 つ目の問い: 必要な額 60,000 円と残高 45,000 円の差の、15,000 円です

### ノートブックで試す

`notebooks/ch04_functions_and_adjustments.ipynb` を開き、取得原価と耐用年数をスライダーで動かします。このノートブックと図では、定率法の償却率を「2 ÷ 耐用年数」と仮定しています。

## 4.5 規則で言うと

1. **式 1 つを関数 1 つにする。** 別の関数は、式を書き直さずに呼ぶ
2. **よく使う値はデフォルト値にする。** ただし、結果を大きく変える値は省略させない
3. **判定の入力と、金額を決める入力を分ける**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 減価償却と減損 | 減価償却は計画的な費用の配分、減損は収益性が下がったときの切り下げです |
| 引当金の繰入額と残高 | 繰入額は今回の費用、残高は貸借対照表に残る額です |
| 前払費用と未払費用 | 前払費用は資産、未払費用は負債です |

**このモデルが成り立たない場面**: 定額法の帳簿価額の関数は、割り切れないときの端数を最後の年に調整しないので、帳簿価額が 0 になりません。期の途中で使い始めた資産の月割りも、扱っていません。

## 4.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 経過勘定の 4 つを、資産と負債に分けて紙に書いてください |
| 生成 | 取得原価と償却累計額から帳簿価額を返す関数 `carrying_amount` を、テストから書いてください。累計額が取得原価を超えるときは `ValueError` にします |
| 多様 | 900,000 円、残存価額 90,000 円、耐用年数 6 年の定額法の 1 年分を、手で計算してから確かめてください |
| 交互 | 第 3 章の復習です。年間の保険料 240,000 円を現金で払いました。このうち 3 か月分が次の期の分です。払ったときの仕訳（借方「支払保険料」）と、次の期の分を「前払費用」に移す仕訳をして、残高を求めてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 4.3 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def carrying_amount(cost: int, accumulated: int) -> int:
        if accumulated > cost:
            raise ValueError("償却累計額が取得原価を超えている")
        return cost - accumulated


    def test_帳簿価額は取得原価から累計額を引く() -> None:
        assert carrying_amount(1_000_000, 400_000) == 600_000
        assert carrying_amount(100, 100) == 0
        with pytest.raises(ValueError):
            carrying_amount(100, 101)
    ```

    **多様**: (900,000 − 90,000) ÷ 6 = 135,000 円です。

    ```python
    def test_多様の解答() -> None:
        assert straight_line_depreciation(900_000, 6, residual_value=90_000) == 135_000
    ```

    **交互**: 次の期の分は 60,000 円です。今の期の費用は 180,000 円、前払費用は 60,000 円になります。

    ```python
    def test_交互の解答() -> None:
        prepaid = months_portion(240_000, 3)
        balances = post_entries(
            [("支払保険料", "現金", 240_000), ("前払費用", "支払保険料", prepaid)]
        )
        assert (balances["支払保険料"], balances["前払費用"]) == (180_000, 60_000)
    ```

## 4.7 振り返り

- キーワード引数を使うと、どんな間違いを防げますか
- 減損の「認識」と「測定」で使う数の違いを、自分の言葉で書いてください

## 4.8 まとめ

- 決算整理の計算を関数にし、関数から関数を呼んで、式の重複を避けた
- 制度の手順（兆候・認識・測定）を、入力の分け方で表した

[第 5 章](05-control-flow-and-inventory.md) では、`if` と `while` を使って、在庫の金額を計算します。
