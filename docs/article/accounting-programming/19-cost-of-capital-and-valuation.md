---
type: Article
title: "第 19 章: 資本コストと企業価値"
description: "加重平均資本コスト（WACC）、サステナブル成長率、DCF 法と配当割引モデル、MM 理論を実装し、理論どうしが同じ答えになることをテストする。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 19 章: 資本コストと企業価値

## 19.1 この章の地図

第 9 章の割引率はどこから来るのでしょうか。お金を出した人が求める収益率（**資本コスト**）を求め、それで将来の現金を割り引いて、会社と株式の価値を計算します。新しい Python の道具はありません。これまでの章を組み合わせる、まとめの章の 1 つです。

![配当割引モデル](images/ch19-dividend-discount.png)

図の読み方です。横軸が配当の成長率、縦軸が理論株価です。成長率が株主資本コストに近づくと、株価は急に大きくなります。黒い丸は、選んだ成長率です。図は、仮の値の例です。

記号の意味は、[この記事の読み方](how-to-read.md#symbols) で確認できます。この章は、率を**小数**（0.08 は 8%、税率 0.3 は 30%）で受け取ります。第 2・10・16 章の税率（整数のパーセント。30 は 30%）とは違うので、注意してください。

| 項目 | 内容 |
| :--- | :--- |
| ファイナンスの題材 | 資金の調達、WACC、サステナブル成長率、DCF 法、配当割引モデル、MM 理論 |
| 新しく使う Python | なし（総合演習） |
| ファイル | `lib/chapter19/valuation.py`、`lib/chapter19/plot.py`、`test/chapter19/` |
| 前提 | [第 9 章](09-numpy-and-present-value.md)、[第 11 章](11-pandas-and-cash-flow.md) の共通データ、[第 18 章](18-portfolio-and-capm.md) の CAPM |

| 式 | コードの名前 |
| :--- | :--- |
| WACC =（E × 株主資本コスト + D × 利子率 ×（1 − 税率））÷（E + D） | `wacc` |
| サステナブル成長率 = ROE ×（1 − 配当性向） | `sustainable_growth` |
| 価値 = 次の期の現金 ÷（割引率 − 成長率） | `perpetuity_value` |
| DCF 法 | `dcf_value` |
| MM 理論の企業価値 = 負債がない場合の価値 + 税率 × 負債 | `mm_value` |

## 19.2 予想する

1. 株主資本の時価が 600、負債が 400、株主資本コストが 10%、負債の利子率が 3%、仮の税率が 30% のとき、WACC は何 % ですか
2. 1 年後の配当が 50 円で、毎年 3% ずつ成長し、株主資本コストが 8% です。理論株価はいくらですか
3. 負債のない会社の価値が 1,000 です。法人税（仮に 30%）がある世界で、負債を 400 使うと、MM 理論では企業価値はいくらになりますか

## 19.3 資本コストと価値の考え方

### 資金の調達

| 分け方 | 内容 |
| :--- | :--- |
| 内部金融と外部金融 | 利益の留保や減価償却で得る資金と、会社の外から調達する資金 |
| 直接金融 | 株式や社債を発行して、市場から調達する |
| 間接金融 | 銀行などの金融機関から借りる |
| 企業間信用 | 仕入の代金を後で払うなど、取引先から得る信用 |

### 資本コストと成長率

- **負債コスト**は利子率です。支払利息は税金の計算で費用になるので、税引後の負担は「利子率 ×（1 − 税率）」になります（課税される利益がある場合）
- **株主資本コスト**は、株主が求める収益率です。CAPM（第 18 章）などで推定します
- **WACC**（加重平均資本コスト）は、2 つを、**時価の割合**で平均します。投資の評価の割引率に使います
- **サステナブル成長率**は、増資をせず、ROE と配当性向と財務の構成が変わらないと仮定した場合に、持続できる成長率の目安です

### 企業価値と株価

**企業価値**は、負債の価値と株主の価値の合計です。**DCF 法**は、将来の FCF を WACC で割り引きます。FCF が永久に一定なら「FCF ÷ WACC」、一定の率 g で成長するなら「次の期の FCF ÷（WACC − g）」です。**割引率が成長率より大きいことが前提**で、分子は**次の期の**金額です。株主の価値は、企業価値から負債の価値を引き、株数で割ると理論株価になります。この章では、事業に使っていない資産（**非事業資産**。余った現金や、事業と関係のない有価証券など）はないと仮定します。ある場合は、その価値を企業価値に加えてから、負債の価値を引きます。**配当割引モデル**は、同じ式で、配当を株主資本コストで割り引きます。

ほかに、次の方法があります。

| 方法 | 考え方 |
| :--- | :--- |
| 収益還元法 | 将来の利益を、割引率で割り引く |
| 配当還元法 | 配当を割り引く（配当割引モデルと同じ考え方） |
| 簿価純資産法 | 帳簿の資産から負債を引いた額を、株主の価値とする（第 1 章の `net_assets`） |
| 時価純資産法 | 資産と負債を時価に直してから引く |

### MM 理論

モジリアーニとミラーの **MM 理論**は、税金などの摩擦がない世界では、**資本の構成（負債と株式の割合）は企業価値を変えない**とします。法人税があると、支払利息の節税の分だけ、負債を使う会社の価値が大きくなります。負債が一定で永久に続く場合、増える分は「**税率 × 負債**」です。毎年の現金の増加は「支払利息 × 税率」です。

実際には、負債を増やすと倒産の可能性などの費用も増えるので、節税の利点との釣り合いで、ちょうどよい構成（**最適資本構成**）がある、と考えます。

!!! warning "理論と仮定の値です"
    この章の式は、多くの仮定の上の理論です。税率は仮の値です。実際の企業の評価や投資の判断を示すものではありません。

この章の式と用語は、一般的な理論を学習用に簡単にしたものです。WACC の重み（時価か簿価か）、永久還元と配当割引モデルの前提、MM 理論の節税効果の前提、サステナブル成長率の前提は、外部の一次情報とは照合していません。

## 19.4 プログラミング

### Red と Green: 資本コスト

`practice/chapter19/` を作り、`test_valuation.py` を書きます。

<!-- replay: imports practice/chapter19/test_valuation.py -->
```python
import pytest

from practice.chapter19.valuation import after_tax_cost_of_debt, wacc
```

<!-- replay: add practice/chapter19/test_valuation.py -->
```python
def test_負債コストは支払利息の節税の分だけ下がる() -> None:
    assert after_tax_cost_of_debt(0.03, tax_rate=0.30) == pytest.approx(0.021)
    assert after_tax_cost_of_debt(0.03, tax_rate=0.0) == pytest.approx(0.03)


@pytest.mark.parametrize("rate", [-0.01, 1.01])
def test_範囲の外の税率の資本コストは受け付けない(rate: float) -> None:
    with pytest.raises(ValueError, match="税率"):
        after_tax_cost_of_debt(0.03, rate)


def test_税率1も受け付ける() -> None:
    assert after_tax_cost_of_debt(0.03, 1.0) == pytest.approx(0.0)


def test_WACCは時価の割合で加重平均する() -> None:
    result = wacc(600, 400, cost_of_equity=0.10, cost_of_debt=0.03, tax_rate=0.30)
    assert result == pytest.approx(0.6 * 0.10 + 0.4 * 0.021)


@pytest.mark.parametrize(("equity", "debt"), [(100, 0), (0, 100), (1, 0)])
def test_負債だけでも株主資本だけでもWACCを計算できる(equity: int, debt: int) -> None:
    result = wacc(equity, debt, 0.10, 0.03, 0.30)
    assert result == pytest.approx(0.10 if equity else 0.021)


@pytest.mark.parametrize(("equity", "debt"), [(0, 0), (-1, 10), (10, -1)])
def test_資本がないか負ならWACCは計算できない(equity: int, debt: int) -> None:
    with pytest.raises(ValueError, match="資本"):
        wacc(equity, debt, 0.10, 0.03, 0.30)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter19.valuation'
```

<!-- replay: add practice/chapter19/valuation.py -->
```python
def _check_tax_rate(tax_rate: float) -> None:
    """税率は小数（0.3 は 30%）。第 2・10・16 章の整数のパーセントとは違う。"""
    if not 0 <= tax_rate <= 1:
        raise ValueError("税率は 0 以上 1 以下にする")


def after_tax_cost_of_debt(interest_rate: float, tax_rate: float) -> float:
    """税引後の負債コスト = 利子率 ×（1 − 税率）。"""
    _check_tax_rate(tax_rate)
    return interest_rate * (1 - tax_rate)


def wacc(
    equity_value: float,
    debt_value: float,
    cost_of_equity: float,
    cost_of_debt: float,
    tax_rate: float,
) -> float:
    """加重平均資本コスト。重みは、株主資本と負債の時価の割合。"""
    total = equity_value + debt_value
    if equity_value < 0 or debt_value < 0 or total <= 0:
        raise ValueError("資本の金額は 0 以上で、合計を 0 より大きくする")
    debt_part = debt_value * after_tax_cost_of_debt(cost_of_debt, tax_rate)
    return (equity_value * cost_of_equity + debt_part) / total
```

<!-- replay: run -->
```text
11 passed
```

### 成長率と、永久に続く現金の価値

「割引率が成長率以下」は、エラーにします。ここで、小数の誤差に注意します。`0.1 + 0.2` は、`0.3` と同じはずなのに、わずかに大きい値になります。

```text
>>> 0.1 + 0.2 - 0.3
5.551115123125783e-17
```

`rate - growth > 0` だけで調べると、この差を「割引率の方が大きい」と判定して、**非常に大きな価値**を返してしまいます。そこで、差がごく小さい場合も、エラーにします。

<!-- replay: imports practice/chapter19/test_valuation.py -->
```python
import pytest

from practice.chapter19.valuation import (
    after_tax_cost_of_debt,
    perpetuity_value,
    sustainable_growth,
    wacc,
)
```

<!-- replay: add practice/chapter19/test_valuation.py -->
```python
def test_サステナブル成長率はROEに内部留保率を掛ける() -> None:
    assert sustainable_growth(roe=0.12, payout_ratio=0.25) == pytest.approx(0.09)
    assert sustainable_growth(0.12, 0.0) == pytest.approx(0.12)
    assert sustainable_growth(0.12, 1.0) == pytest.approx(0.0)


@pytest.mark.parametrize("payout", [-0.1, 1.1])
def test_配当性向が範囲の外なら受け付けない(payout: float) -> None:
    with pytest.raises(ValueError, match="配当性向"):
        sustainable_growth(0.1, payout)


def test_永久に続く一定の現金の価値は割引率で割る() -> None:
    assert perpetuity_value(100, rate=0.05) == pytest.approx(2_000)


def test_一定の率で成長するなら割引率と成長率の差で割る() -> None:
    assert perpetuity_value(50, rate=0.08, growth=0.03) == pytest.approx(1_000)


def test_マイナスの成長率も計算できる() -> None:
    assert perpetuity_value(50, rate=0.03, growth=-0.02) == pytest.approx(1_000)


@pytest.mark.parametrize(
    ("rate", "growth"), [(0.05, 0.05), (0.05, 0.06), (0.1 + 0.2, 0.3), (0.0, -0.02)]
)
def test_割引率が成長率以下なら価値は決まらない(rate: float, growth: float) -> None:
    with pytest.raises(ValueError, match="割引率"):
        perpetuity_value(100, rate, growth)
```

<!-- replay: add practice/chapter19/valuation.py -->
```python
_RATE_TOLERANCE = 1e-9


def sustainable_growth(roe: float, payout_ratio: float) -> float:
    """サステナブル成長率 = ROE × 内部留保率（1 − 配当性向）。"""
    if not 0 <= payout_ratio <= 1:
        raise ValueError("配当性向は 0 以上 1 以下にする")
    return roe * (1 - payout_ratio)


def perpetuity_value(next_cash_flow: float, rate: float, growth: float = 0.0) -> float:
    """永久に続く現金の流れの価値 = 1 年後の金額 ÷（割引率 − 成長率）。"""
    if rate - growth <= _RATE_TOLERANCE or rate <= 0:
        raise ValueError("割引率は、成長率より大きいプラスの値にする")
    return next_cash_flow / (rate - growth)
```

<!-- replay: run -->
```text
21 passed
```

### DCF 法と理論株価

予測の期間の後の価値を**継続価値**と呼びます。予測の最後の年の翌年の FCF を、永久に続くとして計算します。**成長が一定なら、予測の期間を何年にしても、同じ価値になる**ことが、よいテストです。

<!-- replay: imports practice/chapter19/test_valuation.py -->
```python
import pytest

from practice.chapter19.valuation import (
    after_tax_cost_of_debt,
    dcf_value,
    perpetuity_value,
    price_per_share,
    sustainable_growth,
    wacc,
)
```

<!-- replay: add practice/chapter19/test_valuation.py -->
```python
def test_DCFは予測の期間と継続価値を現在価値にして足す() -> None:
    # 2 年分の予測 100、110。3 年目以降は 110 × 1.02 が 2% で成長する
    value = dcf_value([100, 110], rate=0.10, terminal_growth=0.02)
    terminal = 110 * 1.02 / (0.10 - 0.02)
    assert value == pytest.approx(100 / 1.1 + (110 + terminal) / 1.1**2)


def test_成長が一定なら予測の年数を変えてもDCFの価値は同じ() -> None:
    one = dcf_value([100], 0.10, 0.03)
    three = dcf_value([100, 103, 106.09], 0.10, 0.03)
    assert one == pytest.approx(three)
    assert one == pytest.approx(perpetuity_value(100, 0.10, 0.03))


def test_予測がなければDCFは計算できない() -> None:
    with pytest.raises(ValueError, match="予測"):
        dcf_value([], 0.10, 0.02)


def test_理論株価は企業価値から負債を引いて株数で割る() -> None:
    assert price_per_share(1_000, debt_value=400, shares=3) == pytest.approx(200)
    assert price_per_share(1_000, debt_value=400, shares=1) == pytest.approx(600)


@pytest.mark.parametrize("shares", [0, -1])
def test_株数が0以下なら株価は計算できない(shares: int) -> None:
    with pytest.raises(ValueError, match="株数"):
        price_per_share(1_000, 0, shares)
```

第 9 章の `net_present_value` は、0 番目を現在とするので、先頭に 0 を置きます。

<!-- replay: imports practice/chapter19/valuation.py -->
```python
from collections.abc import Sequence

from lib.chapter09.time_value import net_present_value
```

<!-- replay: add practice/chapter19/valuation.py -->
```python
def dcf_value(forecasts: Sequence[float], rate: float, terminal_growth: float) -> float:
    """予測の期間の現金と、その後の継続価値を、現在価値にして足す。"""
    if not forecasts:
        raise ValueError("予測の現金の流れが 1 年分以上必要")
    terminal = perpetuity_value(
        forecasts[-1] * (1 + terminal_growth), rate, terminal_growth
    )
    flows = [0.0, *forecasts]
    flows[-1] += terminal
    return net_present_value(rate, flows)


def price_per_share(enterprise_value: float, debt_value: float, shares: int) -> float:
    """理論株価 =（企業価値 − 負債価値）÷ 発行済株式数。"""
    if shares <= 0:
        raise ValueError("株数は 1 以上にする")
    return (enterprise_value - debt_value) / shares
```

<!-- replay: run -->
```text
27 passed
```

### MM 理論と WACC を突き合わせる

最後のテストは、この章で一番大切なテストです。MM 理論の企業価値と、**MM 理論の株主資本コストを使った WACC で割り引いた価値**は、同じになるはずです。別々に作った式が一致すれば、どちらも正しく書けている根拠になります。

テストに出てくる式と仮定を、先に確かめます。

**MM 理論の株主資本コスト**です。負債のない会社の株主資本コストを `r_U`、負債コストを `r_D`、株主資本を `E`、負債を `D`、税率を `t` とします。

$$r_E = r_U + (r_U - r_D)(1 - t)\,\frac{D}{E}$$

- 負債が株主資本に比べて多い（`D/E` が大きい）ほど、株主が負うリスクが増えるので、株主の求める収益率 `r_E` は上がります
- `(r_U - r_D)` は、リスクのある事業の収益率と、低い負債コストの差です。税がない（`t = 0`）ときは、この差に `D/E` を掛けた分だけ上がります
- 法人税があると、負債の節税の分、上がり方が `(1 - t)` 倍に小さくなります

**テストの現金の流れ**は、「営業利益 ×（1 − 税率）」です。**支払利息の節税の分は含めません**。節税の分は、WACC の中の税引後の負債コスト（利子率 ×（1 − 税率））に、すでに入っているからです。現金の流れにも含めると、二重に数えてしまいます。また、営業利益も負債も、**永久に一定**と仮定します。この 2 つの仮定がそろうと、WACC で割り引いた価値は、MM 理論の企業価値と一致します。

<!-- replay: imports practice/chapter19/test_valuation.py -->
```python
import pytest

from practice.chapter19.valuation import (
    after_tax_cost_of_debt,
    dcf_value,
    mm_cost_of_equity,
    mm_value,
    perpetuity_value,
    price_per_share,
    sustainable_growth,
    wacc,
)
```

<!-- replay: add practice/chapter19/test_valuation.py -->
```python
def test_MM理論で税がなければ負債は企業価値を変えない() -> None:
    assert mm_value(unlevered_value=1_000, debt=400) == pytest.approx(1_000)


def test_MM理論で法人税があれば負債と税率の積だけ価値が増える() -> None:
    assert mm_value(1_000, 400, tax_rate=0.30) == pytest.approx(1_120)


def test_負債が増えると株主資本コストは上がる() -> None:
    assert mm_cost_of_equity(0.08, 0.03, 400, 600) == pytest.approx(
        0.08 + 0.05 * 400 / 600
    )
    assert mm_cost_of_equity(0.08, 0.03, 0, 600) == pytest.approx(0.08)
    assert mm_cost_of_equity(0.08, 0.03, 0, 1) == pytest.approx(0.08)


def test_株主資本が0以下なら株主資本コストは計算できない() -> None:
    with pytest.raises(ValueError, match="株主資本"):
        mm_cost_of_equity(0.08, 0.03, 400, 0)


@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_範囲の外の税率のMM理論は受け付けない(rate: float) -> None:
    with pytest.raises(ValueError, match="税率"):
        mm_value(1_000, 400, tax_rate=rate)
    with pytest.raises(ValueError, match="税率"):
        mm_cost_of_equity(0.08, 0.03, 400, 600, tax_rate=rate)


@pytest.mark.parametrize(("debt", "tax_rate"), [(0, 0.3), (400, 0.0), (400, 0.3)])
def test_MM理論とWACCは同じ企業価値になる(debt: int, tax_rate: float) -> None:
    # 負債も営業利益も、永久に一定と仮定する
    operating_profit, unlevered_cost, debt_cost = 100, 0.08, 0.03
    free_cash_flow_forever = operating_profit * (1 - tax_rate)
    unlevered = perpetuity_value(free_cash_flow_forever, unlevered_cost)
    levered = mm_value(unlevered, debt, tax_rate)
    equity = levered - debt
    equity_cost = mm_cost_of_equity(unlevered_cost, debt_cost, debt, equity, tax_rate)
    average = wacc(equity, debt, equity_cost, debt_cost, tax_rate)
    assert perpetuity_value(free_cash_flow_forever, average) == pytest.approx(levered)
```

<!-- replay: add practice/chapter19/valuation.py -->
```python
def mm_value(unlevered_value: float, debt: float, tax_rate: float = 0.0) -> float:
    """MM 理論の企業価値。法人税があると、負債 × 税率だけ大きくなる。

    負債が一定で永久に続き、節税を使える利益があり、倒産の費用がないと仮定する。
    """
    _check_tax_rate(tax_rate)
    return unlevered_value + tax_rate * debt


def mm_cost_of_equity(
    unlevered_cost: float,
    cost_of_debt: float,
    debt: float,
    equity: float,
    tax_rate: float = 0.0,
) -> float:
    """MM 理論の株主資本コスト。負債の割合が高いほど大きくなる。"""
    if equity <= 0:
        raise ValueError("株主資本は 0 より大きくする")
    _check_tax_rate(tax_rate)
    spread = unlevered_cost - cost_of_debt
    return unlevered_cost + spread * (1 - tax_rate) * debt / equity
```

負債を増やすと、負債コストは低いのに、**株主資本コストが上がります**。税がない場合は、この 2 つがちょうど打ち消し合って、WACC は変わりません。

<!-- replay: run -->
```text
36 passed
```

### 架空の会社の WACC

第 11 章の共通データに当てはめます。**どの値を時価とみなすか**は、仮定として関数の説明に書きます。

<!-- replay: imports practice/chapter19/test_valuation.py -->
```python
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter19.valuation import (
    after_tax_cost_of_debt,
    company_wacc,
    dcf_value,
    mm_cost_of_equity,
    mm_value,
    perpetuity_value,
    price_per_share,
    sustainable_growth,
    wacc,
)
```

<!-- replay: add practice/chapter19/test_valuation.py -->
```python
def test_架空の会社のWACCは株式の時価と借入金から求める() -> None:
    result = company_wacc(load_company(), "FY3", cost_of_equity=0.08, tax_rate=0.30)
    market_equity = 1_650 * 44
    debt = 9_500 + 24_000
    debt_cost = 1_100 / debt
    assert result == pytest.approx(wacc(market_equity, debt, 0.08, debt_cost, 0.30))


def test_借入金がない会社の負債の利子率は求められない() -> None:
    data = load_company()
    data.loc[["short_term_loans", "long_term_loans"], "FY3"] = 0
    with pytest.raises(ValueError, match="借入金"):
        company_wacc(data, "FY3", cost_of_equity=0.08, tax_rate=0.30)
```

<!-- replay: imports practice/chapter19/valuation.py -->
```python
from collections.abc import Sequence

import pandas as pd

from lib.chapter09.time_value import net_present_value
```

<!-- replay: add practice/chapter19/valuation.py -->
```python
def company_wacc(
    data: pd.DataFrame, year: str, cost_of_equity: float, tax_rate: float
) -> float:
    """架空の会社の WACC。

    株主資本は株式の時価、負債は借入金の帳簿の金額とし、
    負債の利子率は「支払利息 ÷ 期末の借入金」と仮定する。借入金が 0 なら求められない。
    """
    d = data[year].to_dict()
    # 株価（円）× 株数（千株）= 千円。借入金と同じ単位になる
    equity = d["share_price_yen"] * d["shares_thousand"]
    debt = d["short_term_loans"] + d["long_term_loans"]
    if debt == 0:
        raise ValueError("借入金が 0 の会社は、負債の利子率を求められない")
    return wacc(equity, debt, cost_of_equity, d["interest_expense"] / debt, tax_rate)
```

<!-- replay: run -->
```text
38 passed
```

### Refactor

永久に続く現金の価値の式は `perpetuity_value` の 1 か所にあり、DCF の継続価値と配当割引モデルで使います。章全体のテスト（図のテストを含む）は次のとおりです。図の関数は、割引率が成長率以下の組み合わせでは、「計算できない」と表示します。テストは、スライダーのすべての組み合わせで確かめます。

```bash
uv run pytest test/chapter19
```

```text
41 passed
```

### 予想の答え合わせ

`practice/chapter19/answer.py` に保存して、`uv run python -m practice.chapter19.answer` で実行します。

```python
from lib.chapter19.valuation import mm_value, perpetuity_value, wacc

print(f"{wacc(600, 400, 0.10, 0.03, 0.30):.2%}")
print(f"{perpetuity_value(50, 0.08, 0.03):,.0f}")
print(f"{mm_value(1_000, 400, 0.30):,.0f}")
```

```text
6.84%
1,000
1,120
```

- 1 つ目の問い: 0.6 × 10% + 0.4 × 3% × 0.7 = 6.84% です
- 2 つ目の問い: 50 ÷（0.08 − 0.03）= 1,000 円です
- 3 つ目の問い: 1,000 + 30% × 400 = 1,120 です

### ノートブックで試す

`notebooks/ch19_cost_of_capital_and_valuation.ipynb` を開き、1 年後の配当・株主資本コスト・成長率をスライダーで動かします。成長率を株主資本コストまで上げると、Not defined（計算できない）と表示されます。

## 19.5 規則で言うと

1. **割引率と、割り引く現金の種類をそろえる**（FCF は WACC、配当は株主資本コスト）
2. **別々の方法で求めた価値を、突き合わせる**
3. **値が決まらない条件は、エラーか「計算できない」にする**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 負債コストと税引後の負債コスト | WACC では、税引後を使います |
| 簿価の割合と時価の割合 | WACC の重みは、時価が原則です |
| 企業価値と株主価値 | 株主価値は、企業価値から負債の価値を引いた額です |

**このモデルが成り立たない場面**: 一定の成長率が永久に続くという仮定は、強い仮定です。成長率が割引率に近いと、値のわずかな違いで価値が大きく変わります。MM の「税率 × 負債」は、倒産の費用がなく、節税を使えるだけの利益があり、負債が一定で永久に続くことが前提です。

## 19.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | WACC の式を、文字の意味とともに書いてください |
| 生成 | 理論株価と現在の株価を比べて、割安かを返す関数 `is_undervalued` を、テストから書いてください |
| 多様 | 配当が成長しない場合に、株価 800 円、1 年後の配当 40 円の株式の、株主資本コストはいくつですか |
| 交互 | 第 18 章の復習です。無リスク利子率 1%、市場 6%、β 1.2 の CAPM の株主資本コストを使って、19.2 の 1 の WACC を計算し直してください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 19.1 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def is_undervalued(theoretical: float, market: float) -> bool:
        return theoretical > market


    def test_理論の株価が市場より高ければ割安() -> None:
        assert is_undervalued(1_000, 900)
        assert not is_undervalued(1_000, 1_000)
    ```

    **多様**: 40 ÷ 800 = 5% です。

    ```python
    def test_多様の解答() -> None:
        assert perpetuity_value(40, 40 / 800) == pytest.approx(800)
    ```

    **交互**: 株主資本コストは 7% で、WACC は 0.6 × 7% + 0.4 × 2.1% = 5.04% です。CAPM の式は、第 18 章の `capm_return`（`from lib.chapter18.portfolio import capm_return`）を使います。

    ```python
    def test_交互の解答() -> None:
        cost = capm_return(0.01, 1.2, 0.06)
        assert cost == pytest.approx(0.07)
        assert wacc(600, 400, cost, 0.03, 0.30) == pytest.approx(0.0504)
    ```

## 19.7 振り返り

- 負債を増やすと WACC が下がるのに、企業価値が下がることがあるのは、なぜでしょうか
- 2 つの方法が同じ答えになるテストを、ほかの章からも 1 つ挙げてください

## 19.8 まとめ

- 資本コスト、サステナブル成長率、企業価値、理論株価を計算した
- 小数の誤差と、値が決まらない条件を、コードと図で扱った
- MM 理論と WACC が一致することを、テストで確かめた

最後の [第 20 章](20-derivatives.md) では、将来の値段を約束する取引と、権利を売買する取引を学びます。
