---
type: Article
title: "第 7 章: 図の描き方と損益分岐点"
description: "matplotlib で損益分岐図を描きながら、損益分岐点の売上高、安全余裕率、高低点法、セグメント別の利益を学ぶ。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 7 章: 図の描き方と損益分岐点

## 7.1 この章の地図

売上がいくらあれば赤字にならないかを計算し、図にします。ここから、図を自分で描きます。

![損益分岐図](images/ch07-break-even.png)

図の読み方です。横軸は売上高、縦軸は金額です。右上がりの実線が売上高（Sales）と総費用（Total cost）、点線が固定費（Fixed cost）、破線が実際の売上高（Actual sales）です。2 本の実線が交わる黒い点が、**損益分岐点**（Break-even）です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 損益分岐点分析（CVP 分析）、安全余裕率、費用分解（高低点法）、セグメント別の利益 |
| 新しく使う Python | matplotlib（図と軸、線の描き方） |
| ファイル | `lib/chapter07/cvp.py`、`lib/chapter07/plot.py`、`test/chapter07/` |
| 前提 | [第 6 章](06-modules-and-statements.md) まで |

| 会計の式 | コードの名前 |
| :--- | :--- |
| 利益 = 売上高 − 変動費 − 固定費 | `cvp_profit` |
| 損益分岐点の売上高 = 固定費 ÷（1 − 変動費率） | `break_even_sales` |
| 目標の売上高 =（固定費 + 目標利益）÷（1 − 変動費率） | `target_sales` |
| 損益分岐点比率、安全余裕率 | `break_even_ratio`、`safety_margin_ratio` |

## 7.2 予想する

固定費が 2,000,000 円、**変動費率**（売上高に対する変動費の割合）が 60% の会社があります。

1. 損益分岐点の売上高は、いくらですか
2. 実際の売上高が 6,000,000 円のとき、利益はいくらで、安全余裕率は何 % ですか
3. 固定費が 400,000 円増えると、損益分岐点の売上高はいくら増えますか。400,000 円でしょうか

## 7.3 損益分岐点の考え方

費用を、売上に比例して増える**変動費**と、売上が変わっても変わらない**固定費**に分けます。このように、費用・操業度・利益の関係を調べる方法を **CVP 分析**（Cost-Volume-Profit）と呼びます。

- 売上高から変動費を引いた額が**限界利益**です。限界利益が固定費を回収して、残りが利益になります
- 限界利益を売上高で割った値（限界利益率）は、「1 − 変動費率」です
- 利益が 0 になる売上高が、損益分岐点の売上高です

$$\text{損益分岐点の売上高} = \frac{\text{固定費}}{1 - \text{変動費率}}$$

実際の売上高と比べた指標が 2 つあります。**損益分岐点比率**（損益分岐点の売上高 ÷ 実際の売上高）は低いほど、**安全余裕率**（1 − 損益分岐点比率）は高いほど、売上が減っても赤字になりにくいと考えます。

### 費用の分け方

| 方法 | 考え方 | この連載 |
| :--- | :--- | :--- |
| 勘定科目法 | 勘定科目ごとに、変動費か固定費かを決める | 考え方の紹介だけ |
| 高低点法 | 売上が最大の期と最小の期の 2 点を直線で結ぶ | この章で実装 |
| 最小自乗法 | すべての期のデータに、最も近い直線を引く | 第 9 章で実装予定 |

### セグメント別の利益

事業や商品などの区分（**セグメント**）ごとに採算を見るときは、固定費を 2 つに分けます。そのセグメントだけのために発生する**個別固定費**と、全体で発生する**共通固定費**です。この章では、限界利益から個別固定費を引いた額を**貢献利益**と呼びます（用語の使い方は、教科書や会社で違うことがあります）。

## 7.4 プログラミング

### Red と Green: 利益

変動費率は、第 2 章の税率と同じく、整数のパーセントで受け取ります。`practice/chapter07/` を作り、`test_cvp.py` を書きます。

<!-- replay: imports practice/chapter07/test_cvp.py -->
```python
import pytest

from practice.chapter07.cvp import cvp_profit
```

<!-- replay: add practice/chapter07/test_cvp.py -->
```python
def test_利益は売上高から変動費と固定費を引いた額() -> None:
    assert (
        cvp_profit(sales=5_000_000, variable_ratio_percent=70, fixed_costs=900_000)
        == 600_000
    )


def test_変動費の1円未満は切り捨てる() -> None:
    assert cvp_profit(sales=99, variable_ratio_percent=50, fixed_costs=0) == 50
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter07.cvp'
```

変動費率が 100% 以上だと、売っても固定費を回収できません。範囲の確認は、後の関数でも使うので、別の関数にします。

<!-- replay: add practice/chapter07/cvp.py -->
```python
def check_variable_ratio(variable_ratio_percent: int) -> None:
    """変動費率が 0 以上 100 未満であることを確かめる。"""
    if not 0 <= variable_ratio_percent < 100:
        raise ValueError("変動費率は 0 以上 99 以下のパーセントにする")


def cvp_profit(sales: int, variable_ratio_percent: int, fixed_costs: int) -> int:
    """利益 = 売上高 − 変動費 − 固定費。変動費の 1 円未満は切り捨てる。"""
    check_variable_ratio(variable_ratio_percent)
    variable_costs = sales * variable_ratio_percent // 100
    return sales - variable_costs - fixed_costs
```

<!-- replay: run -->
```text
2 passed
```

### 損益分岐点と目標の売上高

割り切れないとき、売上高を切り下げると、利益がわずかに足りなくなります。そこで**切り上げます**。損益分岐点は、目標利益が 0 の場合の目標の売上高なので、式は 1 つで済みます。

<!-- replay: imports practice/chapter07/test_cvp.py -->
```python
import pytest

from practice.chapter07.cvp import break_even_sales, cvp_profit, target_sales
```

<!-- replay: add practice/chapter07/test_cvp.py -->
```python
def test_損益分岐点の売上高では利益が0になる() -> None:
    sales = break_even_sales(fixed_costs=900_000, variable_ratio_percent=70)
    assert sales == 3_000_000
    assert cvp_profit(sales, 70, 900_000) == 0


def test_損益分岐点の売上高の1円未満は切り上げる() -> None:
    sales = break_even_sales(fixed_costs=100, variable_ratio_percent=70)
    assert sales == 334
    assert isinstance(sales, int)
    assert cvp_profit(sales, 70, 100) >= 0


def test_目標の利益に必要な売上高は固定費に目標利益を足して求める() -> None:
    assert (
        target_sales(
            fixed_costs=900_000, target_profit=300_000, variable_ratio_percent=70
        )
        == 4_000_000
    )


@pytest.mark.parametrize(("ratio", "expected"), [(0, 100), (99, 10_000)])
def test_変動費率は0と99を受け付ける(ratio: int, expected: int) -> None:
    assert break_even_sales(100, ratio) == expected


@pytest.mark.parametrize("ratio", [-1, 100])
def test_変動費率が範囲の外なら受け付けない(ratio: int) -> None:
    with pytest.raises(ValueError, match="変動費率"):
        break_even_sales(100, ratio)
    with pytest.raises(ValueError, match="変動費率"):
        cvp_profit(100, ratio, 0)
```

<!-- replay: add practice/chapter07/cvp.py -->
```python
def target_sales(
    fixed_costs: int, target_profit: int, variable_ratio_percent: int
) -> int:
    """目標の利益に必要な売上高 =（固定費 + 目標利益）÷（1 − 変動費率）。

    1 円未満は切り上げる。
    """
    check_variable_ratio(variable_ratio_percent)
    needed = (fixed_costs + target_profit) * 100
    # // は切り下げなので、符号を 2 回反対にして切り上げる
    return -(-needed // (100 - variable_ratio_percent))


def break_even_sales(fixed_costs: int, variable_ratio_percent: int) -> int:
    """損益分岐点の売上高。目標の利益が 0 の場合にあたる。"""
    return target_sales(fixed_costs, 0, variable_ratio_percent)
```

<!-- replay: run -->
```text
9 passed
```

### 損益分岐点比率と安全余裕率

<!-- replay: imports practice/chapter07/test_cvp.py -->
```python
import pytest

from practice.chapter07.cvp import (
    break_even_ratio,
    break_even_sales,
    cvp_profit,
    safety_margin_ratio,
    target_sales,
)
```

<!-- replay: add practice/chapter07/test_cvp.py -->
```python
def test_損益分岐点比率は実際の売上高に対する割合() -> None:
    assert break_even_ratio(
        break_even=3_000_000, actual_sales=4_000_000
    ) == pytest.approx(0.75)


def test_安全余裕率は1から損益分岐点比率を引く() -> None:
    assert safety_margin_ratio(3_000_000, 4_000_000) == pytest.approx(0.25)


def test_売上高が損益分岐点より低いと安全余裕率はマイナス() -> None:
    assert safety_margin_ratio(3_000_000, 2_000_000) == pytest.approx(-0.5)


@pytest.mark.parametrize("actual", [0, -1])
def test_実際の売上高が0以下なら比率は計算できない(actual: int) -> None:
    with pytest.raises(ValueError, match="売上高"):
        break_even_ratio(100, actual)


def test_実際の売上高が1円でも比率を計算できる() -> None:
    assert break_even_ratio(1, 1) == pytest.approx(1.0)
```

<!-- replay: add practice/chapter07/cvp.py -->
```python
def break_even_ratio(break_even: int, actual_sales: int) -> float:
    """損益分岐点比率 = 損益分岐点の売上高 ÷ 実際の売上高。"""
    if actual_sales <= 0:
        raise ValueError("実際の売上高は 1 円以上でなければならない")
    return break_even / actual_sales


def safety_margin_ratio(break_even: int, actual_sales: int) -> float:
    """安全余裕率 = 1 − 損益分岐点比率。"""
    return 1 - break_even_ratio(break_even, actual_sales)
```

<!-- replay: run -->
```text
15 passed
```

### 高低点法

テストのデータは、最大の期と最小の期を、**並びの途中**に置きます。先頭と末尾を使うだけの間違った実装が、通らないようにするためです。

<!-- replay: imports practice/chapter07/test_cvp.py -->
```python
import pytest

from practice.chapter07.cvp import (
    break_even_ratio,
    break_even_sales,
    cvp_profit,
    high_low,
    safety_margin_ratio,
    target_sales,
)
```

<!-- replay: add practice/chapter07/test_cvp.py -->
```python
# (売上高, 総費用)。売上高が最大の期と最小の期は、並びの途中にある
RECORDS = [
    (4_000_000, 3_900_000),
    (3_000_000, 3_000_000),
    (6_000_000, 5_100_000),
    (5_000_000, 4_700_000),
]


def test_高低点法は売上高が最大と最小の期から費用を分ける() -> None:
    variable_ratio, fixed = high_low(RECORDS)
    assert variable_ratio == pytest.approx(0.7)
    assert fixed == pytest.approx(900_000)


def test_高低点法は2期あれば計算できる() -> None:
    assert high_low([(100, 80), (200, 130)]) == pytest.approx((0.5, 30))


@pytest.mark.parametrize("records", [[], [(100, 80)], [(100, 80), (100, 90)]])
def test_高低点法は売上高の違う2期がなければ計算できない(
    records: list[tuple[int, int]],
) -> None:
    with pytest.raises(ValueError, match="2 期"):
        high_low(records)
```

<!-- replay: add practice/chapter07/cvp.py -->
```python
def high_low(records: list[tuple[int, int]]) -> tuple[float, float]:
    """高低点法で、(変動費率, 固定費) を推定する。

    records は (売上高, 総費用) の並び。売上高が最大の期と最小の期の 2 点を使う。
    """
    if len({sales for sales, _ in records}) < 2:
        raise ValueError("売上高の違う期が 2 期以上必要")
    low_sales, low_cost = min(records)
    high_sales, high_cost = max(records)
    variable_ratio = (high_cost - low_cost) / (high_sales - low_sales)
    return variable_ratio, high_cost - variable_ratio * high_sales
```

- `{sales for sales, _ in records}` は、**集合**（同じ値を 1 つにまとめる型）を作ります。売上高の種類が 2 未満なら、直線が引けません
- タプルを並べた `min` と `max` は、まず 1 番目の値（売上高）を比べます。同じ売上高の期があるときは、総費用で決まります

<!-- replay: run -->
```text
20 passed
```

### セグメント別の利益

<!-- replay: imports practice/chapter07/test_cvp.py -->
```python
import pytest

from practice.chapter07.cvp import (
    break_even_ratio,
    break_even_sales,
    company_profit,
    cvp_profit,
    high_low,
    safety_margin_ratio,
    segment_contribution,
    target_sales,
)
```

<!-- replay: add practice/chapter07/test_cvp.py -->
```python
def test_セグメントの貢献利益は限界利益から個別固定費を引く() -> None:
    assert (
        segment_contribution(
            sales=2_000_000, variable_costs=1_200_000, traceable_fixed_costs=500_000
        )
        == 300_000
    )


def test_会社の利益は貢献利益の合計から共通固定費を引く() -> None:
    assert company_profit([300_000, -100_000], common_fixed_costs=150_000) == 50_000


def test_セグメントがなければ共通固定費だけが残る() -> None:
    assert company_profit([], common_fixed_costs=150_000) == -150_000
```

<!-- replay: add practice/chapter07/cvp.py -->
```python
def segment_contribution(
    sales: int, variable_costs: int, traceable_fixed_costs: int
) -> int:
    """セグメントの貢献利益 = 売上高 − 変動費 − 個別固定費。"""
    return sales - variable_costs - traceable_fixed_costs


def company_profit(contributions: list[int], common_fixed_costs: int) -> int:
    """会社全体の利益 = 貢献利益の合計 − 共通固定費。"""
    return sum(contributions) - common_fixed_costs
```

<!-- replay: run -->
```text
23 passed
```

### matplotlib の基本

**matplotlib** は、図を描くライブラリです。次の内容を `practice/chapter07/first_figure.py` に保存して、`uv run python -m practice.chapter07.first_figure` で実行すると、`practice/chapter07/first_figure.png` ができます。

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot([0, 10], [0, 10], label="Sales")
ax.plot([0, 10], [4, 10], linestyle="--", label="Total cost")
ax.set_xlabel("Sales")
ax.legend()
fig.savefig("practice/chapter07/first_figure.png")
plt.close(fig)
```

- `plt.subplots()` は、図の全体（`fig`）と、その中のグラフの領域（`ax`）を作ります
- `ax.plot(x の値の並び, y の値の並び)` は、点を結んで線を引きます。点が 2 つなら直線です
- `label` は線の名前で、`ax.legend()` で凡例に出ます
- `plt.close(fig)` は、使い終わった図を片づけます

図の中の文字は、英語にします。日本語のフォントがない環境では、日本語が四角の記号になるからです。

### 図もテストする

図は、見た目ではなく、**描いたデータ**をテストします。`practice/chapter07/test_plot.py` を作ります。`ax.lines` には、描いた線が入っています。`np.asarray(...).tolist()` は、線の座標を、ふつうのリストに変えます（NumPy は第 9 章で学びます）。

<!-- replay: imports practice/chapter07/test_plot.py -->
```python
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from practice.chapter07.plot import plot_break_even
```

<!-- replay: add practice/chapter07/test_plot.py -->
```python
def _lines(fig: Figure) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    (ax,) = fig.axes
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_売上高と総費用と固定費の線を描く() -> None:
    lines = _lines(plot_break_even(900_000, 70, 5_000_000))
    # 横軸の右端は、実際の売上高と損益分岐点の大きい方の 1.2 倍
    assert lines["Sales"] == ([0, 6_000_000], [0, 6_000_000])
    assert lines["Total cost"] == ([0, 6_000_000], [900_000, 5_100_000])
    assert lines["Fixed cost"] == ([0, 6_000_000], [900_000, 900_000])


def test_損益分岐点に印を付けて実際の売上高に縦の線を引く() -> None:
    lines = _lines(plot_break_even(900_000, 70, 5_000_000))
    assert lines["Break-even"] == ([3_000_000], [3_000_000])
    assert lines["Actual sales"] == ([5_000_000, 5_000_000], [0, 6_000_000])


def test_損益分岐点が実際の売上高より右にあれば右端は損益分岐点で決まる() -> None:
    lines = _lines(plot_break_even(900_000, 70, 1_000_000))
    assert lines["Sales"][0] == [0, 3_600_000]


def test_右端の1円未満は切り捨てる() -> None:
    assert _lines(plot_break_even(900_000, 70, 5_000_001))["Sales"][0] == [0, 6_000_001]


def test_固定費も売上高も0でも描ける() -> None:
    (ax,) = plot_break_even(0, 70, 0).axes
    assert ax.get_xlim() == (0, 1)
    assert ax.get_ylim() == (0, 1)


def test_軸は0から始まり右端と上端がそろう() -> None:
    (ax,) = plot_break_even(900_000, 70, 5_000_000).axes
    assert ax.get_xlim() == (0, 6_000_000)
    assert ax.get_ylim() == (0, 6_000_000)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_break_even(900_000, 70, 5_000_000)
    assert plt.get_fignums() == []
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter07.plot'
```

`practice/chapter07/plot.py` を書きます。計算は、`cvp.py` の関数を使います。図の関数は、図を**返すだけ**にします。ファイルに保存するか、ノートブックに表示するかは、呼ぶ側が決めます。

<!-- replay: set practice/chapter07/plot.py -->
```python
"""損益分岐点の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter07.cvp import break_even_sales


def plot_break_even(
    fixed_costs: int, variable_ratio_percent: int, sales: int
) -> Figure:
    """売上高の線と総費用の線を描き、交わる点（損益分岐点）に印を付ける。"""
    break_even = break_even_sales(fixed_costs, variable_ratio_percent)
    right = max(sales, break_even) * 6 // 5 or 1
    cost_at_right = fixed_costs + right * variable_ratio_percent / 100
    fig, ax = plt.subplots()
    ax.plot([0, right], [0, right], label="Sales")
    ax.plot([0, right], [fixed_costs, cost_at_right], label="Total cost")
    ax.plot([0, right], [fixed_costs, fixed_costs], linestyle=":", label="Fixed cost")
    ax.plot([break_even], [break_even], "o", color="black", label="Break-even")
    ax.plot([sales, sales], [0, right], linestyle="--", label="Actual sales")
    ax.set_xlim(0, right)
    ax.set_ylim(0, right)
    ax.set_xlabel("Sales (yen)")
    ax.set_ylabel("Yen")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.tick_params(axis="x", labelrotation=30)
    ax.set_title("Break-even chart")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
```

- `"o"` は、線ではなく丸い印を描く指定です。`linestyle` の `":"` は点線、`"--"` は破線です
- `right = max(sales, break_even) * 6 // 5 or 1` は、大きい方の 1.2 倍を右端にします。結果が 0 のときは、`or 1` で 1 にします
- `set_xlim`・`set_ylim` は、軸の範囲を決めます。縦と横を同じ範囲にすると、売上高の線が対角線になります

<!-- replay: run -->
```text
30 passed
```

### Refactor

`break_even_sales` は `target_sales` を呼び、`safety_margin_ratio` は `break_even_ratio` を呼びます。同じ式と同じ確認は、1 か所にしかありません。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter07
```

```text
30 passed
```

### 予想の答え合わせ

`practice/chapter07/answer.py` に保存して、`uv run python -m practice.chapter07.answer` で実行します。

```python
from lib.chapter07.cvp import break_even_sales, cvp_profit, safety_margin_ratio

break_even = break_even_sales(2_000_000, 60)
print(f"損益分岐点 {break_even:,}")
print(f"利益 {cvp_profit(6_000_000, 60, 2_000_000):,}")
print(f"安全余裕率 {safety_margin_ratio(break_even, 6_000_000):.1%}")
print(f"固定費が増えた後の損益分岐点 {break_even_sales(2_400_000, 60):,}")
```

```text
損益分岐点 5,000,000
利益 400,000
安全余裕率 16.7%
固定費が増えた後の損益分岐点 6,000,000
```

- 1 つ目の問い: 2,000,000 ÷（1 − 0.6）= 5,000,000 円です
- 2 つ目の問い: 利益は 400,000 円、安全余裕率は 16.7% です
- 3 つ目の問い: 400,000 円ではなく、**1,000,000 円**増えます。売上 1 円から固定費の回収に回るのは、限界利益の 0.4 円だけだからです

### ノートブックで試す

`notebooks/ch07_plotting_and_break_even.ipynb` を開き、固定費・変動費率・実際の売上高をスライダーで動かします。固定費を増やすと総費用の線が上に平行に動き、変動費率を上げると傾きが大きくなることを確かめます。

## 7.5 規則で言うと

1. **固定費は、限界利益率で割って売上高に直す**
2. **必要な売上高は切り上げる**（足りない側に丸めない）
3. **図は、データをテストする。** 見た目は目で確かめる

| 混同しやすい点 | 違い |
| :--- | :--- |
| 限界利益と営業利益 | 限界利益は固定費を引く前の利益です |
| 損益分岐点比率と安全余裕率 | 2 つを足すと 1 になります。比率は低いほど、余裕率は高いほど安全と考えます |
| 個別固定費と共通固定費 | 個別固定費は、そのセグメントをやめればなくなると考える費用です |

**このモデルが成り立たない場面**: 変動費率と固定費が、どの売上高でも一定だと仮定しています。大量の仕入れによる値引きや、設備を増やすと固定費が段階的に増える場合は、成り立ちません。複数の商品では、販売の割合が変わると限界利益率も変わります。高低点法は 2 点しか使わないので、その期が例外的だと、結果が大きくずれます。

## 7.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 損益分岐点の売上高の式と、安全余裕率の式を紙に書いてください |
| 生成 | 売上高と変動費率から限界利益を返す関数 `contribution_margin` を、テストから書いてください（変動費の 1 円未満は切り捨て） |
| 多様 | 固定費 1,200,000 円、変動費率 40% で、利益 600,000 円を出すために必要な売上高を、手で計算してから確かめてください |
| 交互 | 第 2 章の復習です。多様の問題の売上高で、営業利益の売上高に対する割合は何 % ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 7.3 の式と見比べます。

    **生成**: `cvp_profit` で固定費を 0 にすると、限界利益です。

    ```python
    def contribution_margin(sales: int, variable_ratio_percent: int) -> int:
        return cvp_profit(sales, variable_ratio_percent, 0)


    def test_限界利益は売上高から変動費を引く() -> None:
        assert contribution_margin(5_000_000, 70) == 1_500_000
    ```

    **多様**:（1,200,000 + 600,000）÷ 0.6 = 3,000,000 円です。

    ```python
    def test_多様の解答() -> None:
        assert target_sales(1_200_000, 600_000, 40) == 3_000_000
        assert cvp_profit(3_000_000, 40, 1_200_000) == 600_000
    ```

    **交互**: 600,000 ÷ 3,000,000 = 20% です。

    ```python
    def test_交互の解答() -> None:
        assert profit_to_sales_ratio(600_000, 3_000_000) == pytest.approx(0.2)
    ```

## 7.7 振り返り

- 固定費が増えたときの損益分岐点の増え方を、限界利益率という言葉を使って説明してください
- 図の関数が「図を返すだけ」だと、何がうれしいですか

## 7.8 まとめ

- 損益分岐点と安全余裕率を関数にして、損益分岐図を matplotlib で描いた
- 図は、描いたデータをテストして守った

[第 8 章](08-random-and-risk.md) では、乱数を使って、投資のリターンとリスクを調べます。
