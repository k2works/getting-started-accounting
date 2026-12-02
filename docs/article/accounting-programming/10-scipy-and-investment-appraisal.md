---
type: Article
title: "第 10 章: SciPy と投資の評価"
description: "回収期間法、会計上の投資利益率法、収益性指数法、内部収益率法を実装して正味現在価値法と比べ、フリー・キャッシュ・フローと節税の効果を計算する。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 10 章: SciPy と投資の評価

## 10.1 この章の地図

投資を評価する方法は、正味現在価値法のほかにもあります。それぞれの方法を関数にして、**どこで答えが食い違うか**を確かめます。後半では、投資の評価に使う現金の流れの作り方を学びます。

![内部収益率](images/ch10-internal-rates.png)

図の読み方です。横軸は割引率、縦軸は正味現在価値です。曲線が 0 の線と交わる割引率（丸い点）が、**内部収益率**（IRR: Internal Rate of Return）です。タイトルに、図の範囲で見つかった数が出ます。

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 回収期間法、会計上の投資利益率法、収益性指数法、内部収益率法、フリー・キャッシュ・フロー、節税の効果 |
| 新しく使う Python | SciPy の `brentq`（方程式の解を求める） |
| ファイル | `lib/chapter10/appraisal.py`、`lib/chapter10/plot.py`、`test/chapter10/` |
| 前提 | [第 9 章](09-numpy-and-present-value.md) の正味現在価値 |

| 方法 | 判断の目安 | コードの名前 |
| :--- | :--- | :--- |
| 回収期間法 | 決めた基準の年数より短ければ採用 | `payback_period` |
| 会計上の投資利益率法 | 決めた基準の率より高ければ採用 | `accounting_rate_of_return` |
| 収益性指数法 | 1 より大きければ採用 | `profitability_index` |
| 内部収益率法 | 資本コストより高ければ採用（投資の形の場合） | `internal_rates`、`internal_rate_of_return` |

## 10.2 予想する

1. 今 1,000 を投資して、1 年後と 2 年後に 600 ずつ受け取ります。内部収益率は、20% より高いでしょうか、低いでしょうか
2. 次の 2 つの投資があります。割引率 10% のとき、内部収益率が高いのはどちらで、正味現在価値が大きいのはどちらでしょうか

    | 投資 | 現在 | 1 年後 |
    | :--- | ---: | ---: |
    | A | −100 | 150 |
    | B | −1,000 | 1,300 |

3. 今 1,000 を投資して、1 年後から毎年 400 を 3 回受け取るとき、回収期間は何年ですか（年の中の受け取りは、均等とします）

## 10.3 投資の評価の考え方

| 方法 | 長所 | 弱点 |
| :--- | :--- | :--- |
| 正味現在価値法 | 時間の価値を反映し、金額で分かる | 割引率を決める必要がある |
| 内部収益率法 | 率で分かる | 投資の規模を考えない。解が 2 つ以上になることや、ないことがある |
| 回収期間法 | 分かりやすい | 時間の価値と、回収した後の受け取りを無視する |
| 会計上の投資利益率法 | 会計の利益で計算できる | 時間の価値を無視し、現金ではなく利益を使う |
| 収益性指数法 | 投資 1 円あたりの価値が分かる | 規模を考えない |

- **内部収益率**は、正味現在価値が 0 になる割引率です。最初に支出して、あとは受け取りだけ、という形の投資なら、解は多くても 1 つで、資本コストより高いと正味現在価値がプラスになります。支出と受け取りが何度も入れ替わると、この関係が崩れます
- 会計上の投資利益率の分母は、「最初の投資額」とする場合と、「平均の投資額」とする場合があります。この章では、**最初の投資額**にします

### フリー・キャッシュ・フロー

投資の評価では、会計の利益ではなく、現金の流れを使います。会社が自由に使える現金の流れを、**フリー・キャッシュ・フロー**（FCF）と呼びます。この章では、営業利益から次の式で求めます。

$$FCF = \text{営業利益} \times (1 - \text{税率}) + \text{減価償却費} - \text{運転資本の増加} - \text{設備投資}$$

- **減価償却費を足し戻す**のは、費用だが現金が出ていかないからです
- **運転資本**（売上債権 + 棚卸資産 − 仕入債務）が増えると、現金がその分だけ手元に残りません
- 減価償却費などの費用は、利益を減らして税金を減らします。この効果を**タックス・シールド**（節税の効果）と呼びます。ほかに課税される利益があることが前提です
- 古い設備を新しいものに取り替える**取替投資**では、古い設備の売却の手取りと、その損益にかかる税金も考えます

!!! note "この章の税金は簡略化しています"
    税率は仮定の値で、利益に一定の率を掛けます。営業利益がマイナスのときは、ほかの利益と相殺して税金が減ると仮定します。

## 10.4 プログラミング

### Red と Green: 回収期間

`practice/chapter10/` を作り、`test_appraisal.py` を書きます。

<!-- replay: imports practice/chapter10/test_appraisal.py -->
```python
import pytest

from practice.chapter10.appraisal import payback_period
```

<!-- replay: add practice/chapter10/test_appraisal.py -->
```python
def test_回収期間は累計が0になるまでの年数() -> None:
    assert payback_period([-1_000, 500, 500, 500]) == pytest.approx(2.0)


def test_年の途中の回収は1年の受け取りを均等とみなして按分する() -> None:
    assert payback_period([-1_000, 400, 400, 400]) == pytest.approx(2.5)


def test_回収できなければNone() -> None:
    assert payback_period([-1_000, 400, 400]) is None


def test_回収したあとの受け取りは回収期間を変えない() -> None:
    assert payback_period([-100, 100, 0]) == payback_period([-100, 100, 9_999])


@pytest.mark.parametrize("flows", [[], [0, 100], [100, 100]])
def test_最初が支出でなければ回収期間は計算できない(flows: list[int]) -> None:
    with pytest.raises(ValueError, match="投資"):
        payback_period(flows)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter10.appraisal'
```

回収できないことは、エラーではなく結果の 1 つなので、`None`（値がないことを表す値）を返します。`float | None` は、「小数か、`None`」という型ヒントです。

<!-- replay: add practice/chapter10/appraisal.py -->
```python
from collections.abc import Sequence

def check_investment(cash_flows: Sequence[float]) -> None:
    """最初の金額が支出（マイナス）であることを確かめる。"""
    if not cash_flows or cash_flows[0] >= 0:
        raise ValueError("最初の金額は投資（マイナス）にする")


def payback_period(cash_flows: Sequence[float]) -> float | None:
    """投資額を回収するまでの年数。回収できなければ None。

    1 年の中の受け取りは、均等に入ると仮定して按分する。
    """
    check_investment(cash_flows)
    remaining = -cash_flows[0]
    for year, flow in enumerate(cash_flows[1:], start=1):
        if flow >= remaining:
            return year - 1 + remaining / flow
        remaining -= flow
    return None
```

`enumerate(列, start=1)` は、番号と値の組を順に取り出します。

<!-- replay: run -->
```text
7 passed
```

### 投資利益率と収益性指数

<!-- replay: imports practice/chapter10/test_appraisal.py -->
```python
import pytest

from practice.chapter10.appraisal import (
    accounting_rate_of_return,
    payback_period,
    profitability_index,
)
```

<!-- replay: add practice/chapter10/test_appraisal.py -->
```python
def test_会計上の投資利益率は平均の利益を投資額で割る() -> None:
    assert accounting_rate_of_return([100, 200, 300], investment=1_000) == (
        pytest.approx(0.2)
    )


@pytest.mark.parametrize(("profits", "investment"), [([], 100), ([1], 0), ([1], -1)])
def test_利益がないか投資額が0以下なら投資利益率は計算できない(
    profits: list[int], investment: int
) -> None:
    with pytest.raises(ValueError):
        accounting_rate_of_return(profits, investment)


def test_投資額1円と利益1件でも投資利益率を計算できる() -> None:
    assert accounting_rate_of_return([1], 1) == pytest.approx(1.0)


def test_投資額も利益と同じく小数を受け付ける() -> None:
    assert accounting_rate_of_return([100.5, 200.5], investment=1_000.5) == (
        pytest.approx(150.5 / 1_000.5)
    )


def test_収益性指数は受け取りの現在価値を投資額で割る() -> None:
    assert profitability_index(0.25, [-1_000, 1_000, 1_000]) == pytest.approx(1.44)


def test_収益性指数が1なら正味現在価値は0() -> None:
    assert profitability_index(0.10, [-1_000, 1_100]) == pytest.approx(1.0)


@pytest.mark.parametrize("flows", [[], [0, 100]])
def test_最初が支出でなければ収益性指数は計算できない(flows: list[int]) -> None:
    with pytest.raises(ValueError, match="投資"):
        profitability_index(0.1, flows)
```

収益性指数の現在価値は、第 9 章の `net_present_value` を使います。投資額を足し戻すと、受け取りの現在価値の合計になります。

<!-- replay: imports practice/chapter10/appraisal.py -->
```python
from collections.abc import Sequence

from lib.chapter09.time_value import net_present_value
```

<!-- replay: add practice/chapter10/appraisal.py -->
```python
def accounting_rate_of_return(profits: Sequence[float], investment: float) -> float:
    """会計上の投資利益率 = 平均の利益 ÷ 最初の投資額。"""
    if not profits or investment <= 0:
        raise ValueError("利益が 1 つ以上と、1 円以上の投資額が必要")
    return sum(profits) / len(profits) / investment


def profitability_index(rate: float, cash_flows: Sequence[float]) -> float:
    """収益性指数 = 2 番目以降の現在価値の合計 ÷ 最初の投資額。"""
    check_investment(cash_flows)
    investment = -cash_flows[0]
    return (net_present_value(rate, cash_flows) + investment) / investment
```

<!-- replay: run -->
```text
17 passed
```

### SciPy で方程式の解を求める

内部収益率は、「正味現在価値 = 0」という方程式の解です。**SciPy** は、科学技術の計算のライブラリで、`brentq` は、**値の符号が逆の 2 点の間**にある解を求めます。

```text
>>> from scipy.optimize import brentq
>>> brentq(lambda x: x**2 - 2, 0, 2)
1.4142135623731364
```

- `lambda x: x**2 - 2` は、名前を付けずに作る小さな関数です
- 0 では −2、2 では +2 と符号が逆なので、その間に、値が 0 になる点（√2）があります

解が 2 つある場合、`brentq` を 1 回呼ぶだけでは、見つけられません。そこで、割引率を **0.1% の刻み**で調べて、符号が変わる区間をすべて探してから、区間ごとに `brentq` を使います。

<!-- replay: imports practice/chapter10/test_appraisal.py -->
```python
import pytest

from lib.chapter09.time_value import net_present_value
from practice.chapter10.appraisal import (
    accounting_rate_of_return,
    internal_rate_of_return,
    internal_rates,
    payback_period,
    profitability_index,
)
```

<!-- replay: add practice/chapter10/test_appraisal.py -->
```python
# 割引率を変えると、正味現在価値が 0 になる点が 2 つある
TWO_ROOTS = [-1_000, 2_300, -1_320]
# 正味現在価値が、どの割引率でも 0 にならない
NO_ROOT = [-1_000, 3_000, -2_500]


def test_内部収益率では正味現在価値が0になる() -> None:
    rate = internal_rate_of_return([-1_000, 600, 600])
    assert rate == pytest.approx(0.1306623863)
    assert net_present_value(rate, [-1_000, 600, 600]) == pytest.approx(0.0, abs=1e-6)


def test_内部収益率が2つあればすべて返す() -> None:
    assert internal_rates(TWO_ROOTS) == pytest.approx([0.10, 0.20])


def test_内部収益率がなければ空() -> None:
    assert internal_rates(NO_ROOT) == []


def test_隣り合う刻みに解が2つあっても両方を見つける() -> None:
    # 解は約 10.04% と 10.16%。0.1% の刻みの、隣り合う 2 つの区間に 1 つずつある
    flows = [824_946, -1_816_531, 1_000_000]
    assert internal_rates(flows) == pytest.approx([0.1004, 0.1016], abs=1e-4)


@pytest.mark.parametrize("flows", [[], [100, 200], [-100, -200], [0, 0]])
def test_符号が変わらない現金の流れには内部収益率がない(flows: list[int]) -> None:
    assert internal_rates(flows) == []


@pytest.mark.parametrize(
    ("flows", "expected"),
    [([-100, 10], -0.9), ([-100, 100], 0.0), ([-100, 1_100], 10.0)],
)
def test_探す範囲の両端と0の内部収益率も見つける(
    flows: list[int], expected: float
) -> None:
    assert internal_rates(flows) == pytest.approx([expected])


@pytest.mark.parametrize("flows", [[-100, 9], [-100, 1_101]])
def test_探す範囲の外の内部収益率は返さない(flows: list[int]) -> None:
    assert internal_rates(flows) == []


@pytest.mark.parametrize(("flows", "count"), [(TWO_ROOTS, 2), (NO_ROOT, 0)])
def test_内部収益率が1つに決まらなければエラーにする(
    flows: list[int], count: int
) -> None:
    with pytest.raises(ValueError, match=f"{count} 個"):
        internal_rate_of_return(flows)


def test_規模の違う投資では内部収益率と正味現在価値の順位が入れ替わる() -> None:
    small, large = [-100, 150], [-1_000, 1_300]
    assert internal_rate_of_return(small) > internal_rate_of_return(large)
    assert net_present_value(0.10, small) < net_present_value(0.10, large)


def test_支払いが何年も先に始まっても偽の内部収益率を返さない() -> None:
    # 高い割引率では現在価値の全体がとても小さくなるが、0 ではない
    flows = [0] * 12 + [-100, 150]
    assert internal_rates(flows) == pytest.approx([0.5])
```

<!-- replay: imports practice/chapter10/appraisal.py -->
```python
from collections.abc import Sequence

import numpy as np
from scipy.optimize import brentq

from lib.chapter09.time_value import net_present_value
```

<!-- replay: add practice/chapter10/appraisal.py -->
```python
# 内部収益率を探す範囲（-90% から 1000%）を、0.1% の刻みで調べる
_GRID = np.linspace(-0.9, 10.0, 10_901)


def internal_rates(cash_flows: Sequence[float]) -> list[float]:
    """正味現在価値が 0 になる割引率を、-90% から 1000% の範囲ですべて返す。

    0.1% の刻みの間に 2 つの解がある場合や、0 に接するだけの解は、
    見落とすことがある。
    """
    if not (any(f > 0 for f in cash_flows) and any(f < 0 for f in cash_flows)):
        return []

    def npv(rate: float) -> float:
        return net_present_value(rate, cash_flows)

    # 全部の割引率の正味現在価値を、まとめて計算する（行が割引率、列が年）
    flows = np.asarray(cash_flows, dtype=np.float64)
    years = np.arange(len(flows), dtype=np.float64)
    terms = flows * (1 + _GRID[:, np.newaxis]) ** -years
    values = np.sum(terms, axis=1)
    # 刻みの点がちょうど解のとき、小数の誤差で 0 にならないことがある。
    # 誤差の大きさは割引率で変わるので、その割引率の各年の現在価値の大きさと比べる
    values[np.abs(values) <= 1e-12 * np.sum(np.abs(terms), axis=1)] = 0.0
    roots = [float(rate) for rate in _GRID[values == 0]]
    for index in np.flatnonzero(values[:-1] * values[1:] < 0):
        roots.append(float(brentq(npv, _GRID[index], _GRID[index + 1])))
    return sorted(roots)


def internal_rate_of_return(cash_flows: Sequence[float]) -> float:
    """内部収益率を返す。解が 1 つに決まらないときは ValueError。"""
    roots = internal_rates(cash_flows)
    if len(roots) != 1:
        raise ValueError(f"内部収益率が 1 つに決まらない（{len(roots)} 個）")
    return roots[0]
```

- 現金の流れに、プラスとマイナスの両方がなければ、解はありません
- `_GRID[:, np.newaxis]` は、割引率の配列を**縦の列**に変えます。横に並んだ年の配列と組み合わせると、「割引率 × 年」の表ができます。`axis=1` で年の方向に合計すると、割引率ごとの正味現在価値がまとめて求まります。1 点ずつ計算するより、ずっと速くなります
- 刻みの点がちょうど解のとき、小数の誤差で 0 にならないことがあるので、ごく小さい値は 0 とみなします。**「ごく小さい」の基準は、割引率ごとに決めます。** 現金の流れの合計を基準にすると、支払いが何年も先に始まる場合に、高い割引率で現在価値の全体が小さくなり、解でない点まで 0 とみなしてしまいます。最後のテストは、この間違いを防ぎます
- `values[:-1] * values[1:] < 0` は、隣り合う 2 点で符号が逆の場所を探します
- 解が 1 つでないときは、`internal_rate_of_return` はエラーにします。**黙って 1 つを返さない**ことが大切です

<!-- replay: run -->
```text
34 passed
```

この探し方には限界があります。−90% から 1000% の外の解は探しません。また、0.1% の刻みの中に解が 2 つある場合や、0 に接するだけの解は、見落とすことがあります。

### フリー・キャッシュ・フローと節税の効果

<!-- replay: imports practice/chapter10/test_appraisal.py -->
```python
import pytest

from lib.chapter09.time_value import net_present_value
from practice.chapter10.appraisal import (
    accounting_rate_of_return,
    after_tax_sale_proceeds,
    fcf_from_operating_profit,
    internal_rate_of_return,
    internal_rates,
    payback_period,
    profitability_index,
    tax_amount,
    working_capital,
)
```

<!-- replay: add practice/chapter10/test_appraisal.py -->
```python
def test_運転資本は売上債権と棚卸資産の合計から仕入債務を引く() -> None:
    assert working_capital(receivables=500, inventory=300, payables=200) == 600


def test_営業利益から求めるフリーキャッシュフロー() -> None:
    assert (
        fcf_from_operating_profit(
            operating_profit=1_000,
            tax_rate_percent=30,
            depreciation=200,
            working_capital_increase=100,
            capital_expenditure=350,
        )
        == 450
    )


def test_運転資本が減ればフリーキャッシュフローは増える() -> None:
    assert fcf_from_operating_profit(1_000, 30, 0, -100, 0) == 800


def test_税額は金額に税率を掛けて1円未満を切り捨てる() -> None:
    assert tax_amount(amount=200, tax_rate_percent=30) == 60
    assert tax_amount(amount=99, tax_rate_percent=30) == 29


def test_金額がマイナスでも切り捨ては0の方向にする() -> None:
    assert tax_amount(amount=-99, tax_rate_percent=30) == -29
    assert tax_amount(amount=-1, tax_rate_percent=30) == 0


def test_売却損が1円でも手取りが売却価格を上回らない() -> None:
    assert (
        after_tax_sale_proceeds(price=999, book_value=1_000, tax_rate_percent=30) == 999
    )


def test_営業利益がマイナスで端数が出ても税金は0の方向に切り捨てる() -> None:
    assert fcf_from_operating_profit(-1, 30, 0, 0, 0) == -1


def test_帳簿価額より安く売ると損失の節税分だけ手取りが増える() -> None:
    assert (
        after_tax_sale_proceeds(price=600, book_value=1_000, tax_rate_percent=30) == 720
    )


def test_帳簿価額より高く売ると利益の税金だけ手取りが減る() -> None:
    assert after_tax_sale_proceeds(1_500, 1_000, 30) == 1_350


@pytest.mark.parametrize("rate", [0, 100])
def test_税率の両端は受け付ける(rate: int) -> None:
    assert tax_amount(1_000, rate) == 10 * rate


@pytest.mark.parametrize("rate", [-1, 101])
def test_範囲の外の税率の計算は受け付けない(rate: int) -> None:
    with pytest.raises(ValueError, match="税率"):
        tax_amount(1_000, rate)
```

税金は「金額 × 税率」の 1 つの計算なので、`tax_amount` を 1 つ作ります。FCF の税金と、売却の手取りの税金の両方で使い、費用に使うと節税額になります。

営業損失や売却損のようにマイナスの金額でも、1 円未満は 0 の方向に切り捨てます。`//` はマイナスの数を小さい方（絶対値の大きい方）に丸めるので、**絶対値で計算してから、符号を戻します**。たとえば売却損が 1 円のとき、`//` のままだと節税額が −1 円になり、手取りが売却価格を上回ってしまいます。

<!-- replay: add practice/chapter10/appraisal.py -->
```python
def working_capital(receivables: int, inventory: int, payables: int) -> int:
    """運転資本 = 売上債権 + 棚卸資産 − 仕入債務。"""
    return receivables + inventory - payables


def tax_amount(amount: int, tax_rate_percent: int) -> int:
    """税額 = 金額 × 税率。1 円未満は 0 の方向に切り捨てる。

    金額がマイナスなら、税額もマイナス（税金が減る）。費用に使うと、節税額になる。
    ほかに課税される利益が十分にあることが前提。
    """
    if not 0 <= tax_rate_percent <= 100:
        raise ValueError("税率は 0 以上 100 以下のパーセントで指定する")
    tax = abs(amount) * tax_rate_percent // 100
    return tax if amount >= 0 else -tax


def fcf_from_operating_profit(
    operating_profit: int,
    tax_rate_percent: int,
    depreciation: int,
    working_capital_increase: int,
    capital_expenditure: int,
) -> int:
    """フリー・キャッシュ・フロー。

    営業利益 ×（1 − 税率）+ 減価償却費 − 運転資本の増加 − 設備投資。
    """
    after_tax = operating_profit - tax_amount(operating_profit, tax_rate_percent)
    return after_tax + depreciation - working_capital_increase - capital_expenditure


def after_tax_sale_proceeds(price: int, book_value: int, tax_rate_percent: int) -> int:
    """固定資産を売ったときの、税金を考えた手取り。

    売却益には税金がかかり、売却損は税金を減らすと仮定する。
    """
    return price - tax_amount(price - book_value, tax_rate_percent)
```

<!-- replay: run -->
```text
47 passed
```

ここで作った FCF は、営業利益から組み立てたものです。第 11 章では、キャッシュ・フロー計算書から求める FCF を作り、2 つが一致しない理由を調べます。

### Refactor

投資であることの確認（`check_investment`）と、税金の計算（`tax_amount`）は、それぞれ 1 か所にまとまっています。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter10
```

```text
50 passed
```

### 予想の答え合わせ

`practice/chapter10/answer.py` に保存して、`uv run python -m practice.chapter10.answer` で実行します。

```python
from lib.chapter09.time_value import net_present_value
from lib.chapter10.appraisal import internal_rate_of_return, payback_period

print(f"{internal_rate_of_return([-1_000, 600, 600]):.2%}")
for name, flows in [("A", [-100, 150]), ("B", [-1_000, 1_300])]:
    rate = internal_rate_of_return(flows)
    print(f"{name}: 内部収益率 {rate:.0%}、正味現在価値 {net_present_value(0.10, flows):.1f}")
print(payback_period([-1_000, 400, 400, 400]))
```

```text
13.07%
A: 内部収益率 50%、正味現在価値 36.4
B: 内部収益率 30%、正味現在価値 181.8
2.5
```

- 1 つ目の問い: 13.07% で、20% より低くなります。受け取りの合計は投資の 1.2 倍ですが、2 年かけて受け取るからです
- 2 つ目の問い: 内部収益率は A が高く、正味現在価値は B が大きくなります。**どちらか一方しか選べないとき、2 つの方法の答えが食い違います。** 内部収益率は、投資の規模を考えないからです
- 3 つ目の問い: 2 年で 800 を回収し、残りの 200 は 3 年目の半分で回収するので、2.5 年です

### ノートブックで試す

`notebooks/ch10_scipy_and_investment_appraisal.ipynb` を開き、投資額と 2 年分の現金をスライダーで動かします。2 年後の現金をマイナスにして、内部収益率が 2 つになる場合と、なくなる場合を探します。

## 10.5 規則で言うと

1. **答えが 1 つとは限らない計算は、すべての解を返す**
2. **方法を比べるときは、同じ現金の流れを使う**
3. **利益ではなく、現金の流れで評価する**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 内部収益率と割引率 | 内部収益率は現金の流れから決まる値で、割引率は判断の基準として与える値です |
| 回収期間が短いことと、価値が大きいこと | 回収期間法は、回収した後の受け取りを見ません |
| 営業利益と FCF | FCF は税金、減価償却費、運転資本、設備投資を調整した現金の流れです |

**このモデルが成り立たない場面**: 現金の流れは確実で、1 年の中では均等（回収期間）か年末（正味現在価値）という、方法ごとの仮定が混ざっています。資金に限りがあって複数の投資を組み合わせる場合は、この章の方法だけでは決められません。税金は、一定の率と、ほかの利益との相殺を仮定しています。

## 10.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 内部収益率法の弱点を 2 つ書いてください |
| 生成 | 割り引いた現金の流れで回収期間を求める関数 `discounted_payback` を、テストから書いてください（`present_value` と `payback_period` を使います） |
| 多様 | 今 500 を投資して、1 年後に 550 を受け取る投資の内部収益率を、手で計算してから確かめてください |
| 交互 | 第 4 章の復習です。900,000 円の設備を定額法 5 年で償却します。税率 30% のとき、1 年分の減価償却費による節税額はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 10.3 の表と見比べます。

    **生成**: 各年の金額を現在価値に直してから、回収期間を求めます。

    ```python
    def discounted_payback(rate: float, cash_flows: list[float]) -> float | None:
        discounted = [present_value(f, rate, t) for t, f in enumerate(cash_flows)]
        return payback_period(discounted)


    def test_割り引くと回収は遅くなる() -> None:
        flows = [-1_000.0, 600.0, 600.0]
        plain = payback_period(flows)
        discounted = discounted_payback(0.10, flows)
        assert plain is not None and discounted is not None
        assert discounted > plain
    ```

    **多様**: 500 ×（1 + r）= 550 なので、r = 10% です。

    ```python
    def test_多様の解答() -> None:
        assert internal_rate_of_return([-500, 550]) == pytest.approx(0.10)
    ```

    **交互**: 減価償却費は 180,000 円、節税額は 54,000 円です。

    ```python
    def test_交互の解答() -> None:
        expense = straight_line_depreciation(900_000, 5)
        assert (expense, tax_amount(expense, 30)) == (180_000, 54_000)
    ```

### 到達の確認

次の 3 つを、ノートを閉じて説明できるか確かめます。

- 正味現在価値の式と、文字の意味
- 内部収益率の定義と、解が 1 つに決まらない場合があること
- FCF の式の 4 つの項目

## 10.7 振り返り

- 内部収益率と正味現在価値の順位が食い違う例を、自分で 1 つ作ってください
- 「黙って 1 つを返さない」関数にすると、使う側は何がうれしいですか

## 10.8 まとめ

- 5 つの投資の評価の方法を実装し、答えが食い違う場面を確かめた
- SciPy の `brentq` と、刻みの探索を組み合わせて、内部収益率をすべて求めた
- 営業利益から FCF を組み立て、節税の効果を計算した

[第 11 章](11-pandas-and-cash-flow.md) では、pandas を使って、キャッシュ・フロー計算書を作ります。
