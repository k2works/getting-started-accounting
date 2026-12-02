---
type: Article
title: "第 9 章: NumPy と現在価値"
description: "NumPy の配列を使って、現在価値、年金現価係数、正味現在価値、最小自乗法による費用分解を計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 9 章: NumPy と現在価値

## 9.1 この章の地図

今の 100 円と 1 年後の 100 円は、同じ価値ではありません。将来のお金を今の価値に直して、投資をするかどうかを判断します。

![割引率と正味現在価値](images/ch09-npv-profile.png)

図の読み方です。横軸は**割引率**、縦軸は**正味現在価値**（NPV: Net Present Value）です。最初に投資して、5 年間、毎年同じ額を受け取る例です。割引率が高いほど、将来の受け取りの価値は小さくなり、曲線は右下がりになります。丸い点は、選んだ割引率です。

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 現在価値、複利現価係数、年金現価係数、正味現在価値法。第 7 章の続きの最小自乗法 |
| 新しく使う Python | NumPy の配列 |
| ファイル | `lib/chapter09/time_value.py`、`lib/chapter09/plot.py`、`test/chapter09/` |
| 前提 | [第 8 章](08-random-and-risk.md) まで |

| 式（r は割引率、n は年数、CF は現金の流れ） | コードの名前 |
| :--- | :--- |
| 現在価値 = 将来の金額 ÷ (1 + r)ⁿ | `present_value` |
| 複利現価係数 = 1 ÷ (1 + r)ⁿ | `discount_factors` |
| 年金現価係数 = 複利現価係数の 1 年目から n 年目までの合計 | `annuity_factor` |
| 正味現在価値 = Σ CFₜ ÷ (1 + r)ᵗ | `net_present_value` |

## 9.2 予想する

割引率は年 5% とします。

1. 3 年後に受け取る 1,000,000 円の現在価値は、1,000,000 円より大きいでしょうか、小さいでしょうか。およそいくらですか
2. 毎年の年末に 100,000 円ずつ、5 年間受け取ります。現在価値の合計は、500,000 円とくらべてどうですか
3. 今 400,000 円を投資して、毎年の年末に 100,000 円を 5 年間受け取る計画があります。割引率が 5% のときと 10% のときで、採用するかどうかの判断は変わるでしょうか

## 9.3 お金の時間的な価値の考え方

年 5% で増やせるなら、今の 100 円は 1 年後に 105 円になります。逆に、1 年後の 105 円の**現在価値**は 100 円です。この逆向きの計算を**割引**と呼び、使う率が**割引率**です。n 年後の金額は、(1 + r) で n 回割ります。

$$PV = \frac{FV}{(1+r)^n}$$

- **複利現価係数**は、n 年後の 1 円の現在価値です。1 回だけの受け取りに使います
- **年金現価係数**は、毎年同じ額を n 年間受け取るときに使う係数です。この章では、受け取りは**毎年の年末**と仮定します。年の初めに受け取る場合は、値が変わります
- **正味現在価値（NPV）法**は、受け取りと支払いのすべてを現在価値に直して合計します。**プラスなら採用**する、という判断の方法です。金額で結果が分かります

企業の財務の判断は、「資金を調達して投資し、回収する」ことの繰り返しです。投資の判断では、資金の調達にかかる率（第 19 章の資本コスト）を割引率に使うのが一般的な考え方です。この章では、割引率は与えられた値とします。

## 9.4 プログラミング

### Red と Green: 現在価値

`practice/chapter09/` を作り、`test_time_value.py` を書きます。

<!-- replay: imports practice/chapter09/test_time_value.py -->
```python
import pytest

from practice.chapter09.time_value import present_value
```

<!-- replay: add practice/chapter09/test_time_value.py -->
```python
def test_現在価値は将来の金額を1足す割引率の年数乗で割る() -> None:
    assert present_value(1_100, rate=0.10, years=1) == pytest.approx(1_000)
    assert present_value(1_210, rate=0.10, years=2) == pytest.approx(1_000)


def test_0年後の金額の現在価値はそのまま() -> None:
    assert present_value(500, rate=0.10, years=0) == pytest.approx(500)


def test_割引率が0なら現在価値は変わらない() -> None:
    assert present_value(500, rate=0.0, years=10) == pytest.approx(500)


@pytest.mark.parametrize(("rate", "years"), [(-1.0, 1), (-1.5, 1), (0.1, -1)])
def test_現在価値のおかしな入力は受け付けない(rate: float, years: int) -> None:
    with pytest.raises(ValueError):
        present_value(100, rate, years)


def test_マイナスでも1より大きい割引率は受け付ける() -> None:
    assert present_value(100, rate=-0.5, years=1) == pytest.approx(200)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter09.time_value'
```

`**` は、べき乗（何乗）の記号です。割引率が −100% 以下だと、(1 + r) が 0 以下になり、意味のある値になりません。

<!-- replay: add practice/chapter09/time_value.py -->
```python
def check_rate(rate: float) -> None:
    """割引率が -100% より大きいことを確かめる。"""
    if rate <= -1:
        raise ValueError("割引率は -1（-100%）より大きくする")


def present_value(future_amount: float, rate: float, years: int) -> float:
    """現在価値 = 将来の金額 ÷（1 + 割引率）の年数乗。"""
    check_rate(rate)
    if years < 0:
        raise ValueError("年数は 0 以上にする")
    return float(future_amount / (1 + rate) ** years)
```

<!-- replay: run -->
```text
7 passed
```

### NumPy の配列

**NumPy** は、数値をまとめて計算するライブラリです。中心は、**配列**（`ndarray`）という型です。

```text
>>> import numpy as np
>>> a = np.array([100, 200, 300])
>>> a * 2
array([200, 400, 600])
>>> a.sum(), a.mean()
(np.int64(600), np.float64(200.0))
>>> np.arange(1, 4)
array([1, 2, 3])
>>> [100, 200] * 2
[100, 200, 100, 200]
>>> 1.05 ** np.arange(4)
array([1.      , 1.05    , 1.1025  , 1.157625])
```

- 配列に `* 2` をすると、**すべての要素**が 2 倍になります。リストの `* 2` は、同じ並びを 2 回つなげます。ここが大きな違いです
- `np.arange(1, 4)` は、1 から 3 まで（4 は含まない）の整数の配列です
- `1.05 ** np.arange(4)` のように、配列を指数にすると、まとめて何乗も計算できます。繰り返しの `for` を書かずに済みます
- 画面の `np.int64(600)` は、NumPy の整数です。`int(...)` や `float(...)` で、ふつうの数に直せます

### 複利現価係数と年金現価係数

NumPy の `import` を、実装のファイルの先頭に足します。

<!-- replay: imports practice/chapter09/test_time_value.py -->
```python
import numpy as np
import pytest

from practice.chapter09.time_value import (
    annuity_factor,
    discount_factors,
    present_value,
)
```

<!-- replay: add practice/chapter09/test_time_value.py -->
```python
def test_複利現価係数を1年後から順に並べる() -> None:
    factors = discount_factors(rate=0.25, periods=3)
    assert isinstance(factors, np.ndarray)
    assert factors == pytest.approx([0.8, 0.64, 0.512])


def test_期間が0なら係数は空() -> None:
    assert len(discount_factors(0.1, 0)) == 0


def test_年金現価係数は複利現価係数の合計() -> None:
    assert annuity_factor(rate=0.25, years=3) == pytest.approx(1.952)


def test_割引率が0の年金現価係数は年数() -> None:
    assert annuity_factor(0.0, 5) == pytest.approx(5.0)
    assert isinstance(annuity_factor(0.0, 5), float)
```

<!-- replay: imports practice/chapter09/time_value.py -->
```python
import numpy as np
from numpy.typing import NDArray
```

<!-- replay: add practice/chapter09/time_value.py -->
```python
def discount_factors(rate: float, periods: int) -> NDArray[np.float64]:
    """1 年後から periods 年後までの、複利現価係数を並べる。"""
    check_rate(rate)
    years = np.arange(1, periods + 1)
    factors: NDArray[np.float64] = float(1 + rate) ** -years.astype(np.float64)
    return factors


def annuity_factor(rate: float, years: int) -> float:
    """年金現価係数。毎年の期末に 1 円を受け取るときの現在価値の合計。"""
    return float(discount_factors(rate, years).sum())
```

- `NDArray[np.float64]` は、「小数の配列」という型ヒントです
- `float(1 + rate)` と `astype(np.float64)` は、整数のままの計算を避けます。NumPy は、整数の配列のマイナス乗を、エラーにします
- `approx` は、配列やリストにも使えます

<!-- replay: run -->
```text
11 passed
```

### 正味現在価値

現金の流れは、**0 番目が現在**、t 番目が t 年後の金額のリストにします。支出はマイナスです。

<!-- replay: imports practice/chapter09/test_time_value.py -->
```python
import numpy as np
import pytest

from practice.chapter09.time_value import (
    annuity_factor,
    discount_factors,
    net_present_value,
    present_value,
)
```

<!-- replay: add practice/chapter09/test_time_value.py -->
```python
def test_正味現在価値は最初の金額を現在の金額として扱う() -> None:
    assert net_present_value(0.10, [-1_000, 1_100]) == pytest.approx(0.0)
    assert net_present_value(0.25, [-1_000, 500, 500, 500]) == pytest.approx(-24)


def test_割引率が0なら正味現在価値は単純な合計() -> None:
    assert net_present_value(0.0, [-100, 60, 60]) == pytest.approx(20)


def test_受け取りがなければ正味現在価値は最初の金額() -> None:
    assert net_present_value(0.1, [-100]) == pytest.approx(-100)
    assert net_present_value(0.1, []) == pytest.approx(0.0)


def test_正味現在価値も割引率がマイナス100パーセント以下なら受け付けない() -> None:
    with pytest.raises(ValueError, match="割引率"):
        net_present_value(-1.0, [-100, 200])
```

`Sequence[float]` は、「リストやタプルなど、順に並んだ数」という型ヒントです。`import` を足してから、関数を書きます。

<!-- replay: imports practice/chapter09/time_value.py -->
```python
from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray
```

<!-- replay: add practice/chapter09/time_value.py -->
```python
def net_present_value(rate: float, cash_flows: Sequence[float]) -> float:
    """正味現在価値。cash_flows の 0 番目は現在、t 番目は t 年後の金額。"""
    check_rate(rate)
    flows = np.asarray(cash_flows, dtype=np.float64)
    years = np.arange(len(flows), dtype=np.float64)
    return float(np.sum(flows * float(1 + rate) ** -years))
```

<!-- replay: run -->
```text
15 passed
```

### 最小自乗法で費用を分ける

第 7 章の高低点法は、2 つの期だけを使いました。**最小自乗法**は、すべての期のデータを使い、データと直線の差の 2 乗の合計が最も小さくなる直線を引きます。直線の傾きが変動費率、切片が固定費です。

$$\text{傾き} = \frac{\sum (x - \bar{x})(y - \bar{y})}{\sum (x - \bar{x})^2}, \qquad \text{切片} = \bar{y} - \text{傾き} \times \bar{x}$$

<!-- replay: imports practice/chapter09/test_time_value.py -->
```python
import numpy as np
import pytest

from practice.chapter09.time_value import (
    annuity_factor,
    discount_factors,
    least_squares_cost,
    net_present_value,
    present_value,
)
```

<!-- replay: add practice/chapter09/test_time_value.py -->
```python
def test_最小自乗法は直線に乗るデータから傾きと切片を求める() -> None:
    sales = [100, 200, 300]
    costs = [90, 150, 210]
    ratio, fixed = least_squares_cost(sales, costs)
    assert (ratio, fixed) == pytest.approx((0.6, 30.0))
    assert isinstance(ratio, float)
    assert isinstance(fixed, float)
    # 違う売上高が 2 つあれば、直線は決まる
    assert least_squares_cost([100, 200], [80, 130]) == pytest.approx((0.5, 30.0))


def test_直線に乗らないデータは誤差の2乗の合計を最小にする() -> None:
    # 手計算: 傾き = 偏差の積の合計 100 ÷ 偏差の 2 乗の合計 200 = 0.5
    ratio, fixed = least_squares_cost([0, 10, 20], [10, 30, 20])
    assert (ratio, fixed) == pytest.approx((0.5, 15.0))


@pytest.mark.parametrize(
    ("sales", "costs"), [([], []), ([1], [1]), ([5, 5], [1, 2]), ([1, 2], [1])]
)
def test_最小自乗法は直線が決まらないデータを受け付けない(
    sales: list[int], costs: list[int]
) -> None:
    with pytest.raises(ValueError):
        least_squares_cost(sales, costs)
```

<!-- replay: add practice/chapter09/time_value.py -->
```python
def least_squares_cost(
    sales: Sequence[float], costs: Sequence[float]
) -> tuple[float, float]:
    """最小自乗法で、総費用 = 変動費率 × 売上高 + 固定費 の直線を求める。

    戻り値は (変動費率, 固定費)。
    """
    if len(sales) != len(costs) or len(set(sales)) < 2:
        raise ValueError("売上高と費用は同じ数で、違う売上高が 2 つ以上必要")
    x = np.asarray(sales, dtype=np.float64)
    y = np.asarray(costs, dtype=np.float64)
    deviation = x - x.mean()
    ratio = np.sum(deviation * (y - y.mean())) / np.sum(deviation**2)
    return float(ratio), float(y.mean() - ratio * x.mean())
```

配列の引き算と掛け算を使うので、式がそのままの形で書けます。

<!-- replay: run -->
```text
21 passed
```

### Refactor

割引率の確認は `check_rate` の 1 か所にまとめ、年金現価係数は複利現価係数の配列を合計して作りました。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter09
```

```text
23 passed
```

### 予想の答え合わせ

`practice/chapter09/answer.py` に保存して、`uv run python -m practice.chapter09.answer` で実行します。

```python
from lib.chapter09.time_value import annuity_factor, net_present_value, present_value

print(f"{present_value(1_000_000, 0.05, 3):,.0f}")
print(f"{100_000 * annuity_factor(0.05, 5):,.0f}")
flows = [-400_000] + [100_000] * 5
for rate in (0.05, 0.10):
    print(f"割引率 {rate:.0%}: {net_present_value(rate, flows):,.0f}")
```

```text
863,838
432,948
割引率 5%: 32,948
割引率 10%: -20,921
```

- 1 つ目の問い: 約 863,838 円で、1,000,000 円より小さくなります
- 2 つ目の問い: 約 432,948 円で、500,000 円より小さくなります。遠い年の受け取りほど、割り引かれるからです
- 3 つ目の問い: 変わります。5% では正味現在価値がプラス（32,948 円）なので採用し、10% ではマイナス（−20,921 円）なので採用しません

ここでの `100_000 * annuity_factor(...)` の結果は、年金現価係数を表にした値（小数第 4 位まで）を使って手で計算した結果と、わずかに違うことがあります。係数を丸める前の値で計算しているからです。

### ノートブックで試す

`notebooks/ch09_numpy_and_present_value.ipynb` を開き、投資額・毎年の受け取り・割引率をスライダーで動かします。割引率を上げて、点が 0 の線より下に移る境目を探してみます。その割引率が、次の章の主役です。

## 9.5 規則で言うと

1. **時点の違うお金は、同じ時点の価値に直してから足す**
2. **現金の流れは、いつの金額かを決める**（この章では、0 番目が現在で、以後は年末）
3. **配列の計算で、式の形のままコードを書く**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 複利現価係数と年金現価係数 | 前者は 1 回の受け取り、後者は毎年同じ額の受け取りに使います |
| 現在価値と正味現在価値 | 正味現在価値は、投資などの支払いを引いた後の値です |
| リストと配列の `* 2` | リストは並びを 2 回つなげ、配列は各要素を 2 倍にします |

**このモデルが成り立たない場面**: 現金の流れが確実に分かると仮定しています。実際は予測で、外れる可能性があります（第 8 章のリスクの考え方）。割引率はすべての年で同じとし、年の途中の受け取りも扱っていません。最小自乗法の直線は、費用が売上に対して直線的に変わると仮定し、外れた期があると大きく影響を受けます。

## 9.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 現在価値の式と、正味現在価値法の採用の基準を書いてください |
| 生成 | 現在の金額が、n 年後にいくらになるかを返す関数 `future_value` を、テストから書いてください |
| 多様 | 割引率 10% で、2 年後の 1,210,000 円の現在価値を、手で計算してから確かめてください |
| 交互 | 第 7 章の復習です。7.4 のテストの `RECORDS` に、最小自乗法と高低点法を適用して、固定費の推定を比べてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 9.3 と見比べます。

    **生成**: 実装の例です。

    ```python
    def future_value(amount: float, rate: float, years: int) -> float:
        return amount * (1 + rate) ** years


    def test_将来の価値は割引の逆の計算() -> None:
        assert future_value(1_000, 0.10, 2) == pytest.approx(1_210)
        assert present_value(future_value(500, 0.07, 3), 0.07, 3) == pytest.approx(500)
    ```

    **多様**: 1,210,000 ÷ 1.1² = 1,000,000 円です。

    ```python
    def test_多様の解答() -> None:
        assert present_value(1_210_000, 0.10, 2) == pytest.approx(1_000_000)
    ```

    **交互**: 最小自乗法は、変動費率 0.71、固定費 980,000 円です。高低点法は、変動費率 0.70、固定費 900,000 円です。使うデータが違うので、結果も違います。

    ```python
    def test_交互の解答() -> None:
        records = [
            (4_000_000, 3_900_000),
            (3_000_000, 3_000_000),
            (6_000_000, 5_100_000),
            (5_000_000, 4_700_000),
        ]
        sales = [s for s, _ in records]
        costs = [c for _, c in records]
        assert least_squares_cost(sales, costs) == pytest.approx((0.71, 980_000))
        assert high_low(records) == pytest.approx((0.7, 900_000))
    ```

## 9.7 振り返り

- 割引率が高いほど現在価値が小さくなる理由を、自分の言葉で書いてください
- `for` で書いていた計算を、配列で書くと何が変わりましたか

## 9.8 まとめ

- 現在価値、年金現価係数、正味現在価値を関数にした
- NumPy の配列で、まとめて計算した
- 最小自乗法で、すべての期のデータから費用を分けた

[第 10 章](10-scipy-and-investment-appraisal.md) では、SciPy を使って内部収益率を求め、投資の評価の方法をくらべます。
