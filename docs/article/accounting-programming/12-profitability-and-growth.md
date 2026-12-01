---
type: Article
title: "第 12 章: pandas の図と、収益性・成長性の分析"
description: "pandas で売上高利益率、資本利益率、回転率、ROE の分解、成長率をまとめて計算し、表から図を描く。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 12 章: pandas の図と、収益性・成長性の分析

## 12.1 この章の地図

財務諸表の数字は、**割合にして比べる**と、会社の状態が見えてきます。第 11 章のデータで、収益性と成長性の指標を、すべての期についてまとめて計算します。

![ROE の分解](images/ch12-roe-decomposition.png)

図の読み方です。左の棒は当期純利益率（Net margin）、中央はそれに総資本回転率を掛けた値（Net ROA）、右はさらに財務レバレッジを掛けた ROE です。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 経営分析の目的、売上高利益率、資本利益率、回転率と回転期間、ROE の分解、成長性 |
| 新しく使う Python | pandas の表の図（`DataFrame.plot`） |
| ファイル | `lib/chapter12/profitability.py`、`lib/chapter12/plot.py`、`test/chapter12/` |
| 前提 | [第 11 章](11-pandas-and-cash-flow.md) の pandas と `with_totals` |

| 指標の種類 | コードの名前 |
| :--- | :--- |
| 売上高に対する利益と費用の割合 | `profit_margins` |
| 資本利益率（ROA・ROE など） | `capital_returns` |
| 回転率・回転期間 | `turnover_ratios`、`turnover_days` |
| ROE の分解、成長率 | `roe_decomposition`、`growth_rates` |

## 12.2 予想する

架空の会社の FY2 と FY3 は、次のとおりです（千円）。

| 項目 | FY2 | FY3 |
| :--- | ---: | ---: |
| 売上高 | 120,000 | 132,000 |
| 当期純利益 | 6,700 | 6,600 |
| 総資本（期末） | 99,000 | 104,700 |
| 自己資本（期末） | 45,200 | 51,800 |
| 売上債権（期末） | 22,000 | 25,000 |

1. FY3 の自己資本利益率（ROE = 当期純利益 ÷ 自己資本）は、FY2 より上がったでしょうか、下がったでしょうか
2. ROE を「当期純利益率 × 総資本回転率 × 財務レバレッジ（総資本 ÷ 自己資本）」に分けると、FY3 で**上がった**要素はどれですか
3. 売上債権の回収にかかる日数（回転期間）は、FY3 で長くなったでしょうか、短くなったでしょうか

## 12.3 経営分析の考え方

経営分析は、指標を**比べて**使います。過去の期との比較（時系列）や、ほかの会社との比較です。指標の種類には、収益性・安全性・生産性・成長性があります。安全性と生産性は、第 13 章で扱います。

!!! warning "指標の定義は、会社や資料で違います"
    分母に**期末の残高**を使うか、期首と期末の**平均**を使うか、利益にどれを使うかで、値が変わります。比べるときは、定義をそろえます。この章の定義は、次の表のとおりです。

| 指標 | この章の定義 |
| :--- | :--- |
| 総資本経常利益率（ROA の 1 つ） | 経常利益 ÷ 総資本 |
| 総資本事業利益率 | 事業利益（営業利益 + 受取利息・配当金）÷ 総資本 |
| 経営資本営業利益率 | 営業利益 ÷ 経営資本（総資本 − 投資有価証券） |
| 自己資本利益率（ROE） | 当期純利益 ÷ 自己資本（この章のデータでは、資本金 + 利益剰余金） |
| 回転率 | 売上高 ÷ 残高。棚卸資産の回転率も、この章では売上高で計算する |
| 回転期間（日） | 残高 ÷ 売上高 × 365 |
| 成長率 |（当期 − 前の期）÷ 前の期 |
| 残高 | すべて期末の値 |

資本利益率は、**売上高利益率 × 資本回転率**に分けられます。もうけの大きさと、資本を何回使ったかの 2 つです。ROE は、さらに財務レバレッジを加えた 3 つに分けられます。

$$ROE = \frac{\text{当期純利益}}{\text{売上高}} \times \frac{\text{売上高}}{\text{総資本}} \times \frac{\text{総資本}}{\text{自己資本}}$$

財務レバレッジは、負債を多く使うほど大きくなります。ROE を高くしますが、第 13 章で見るように、安全性は下がります。

## 12.4 プログラミング

### Red と Green: 安全な割合

分母が 0 やマイナスのとき、割合は意味を持ちません。エラーにして止めると、ほかの期まで計算できないので、その期だけ **NaN**（計算できないことを表す値）にします。

<!-- replay: imports practice/chapter12/test_profitability.py -->
```python
import pandas as pd
import pytest

from practice.chapter12.profitability import safe_ratio
```

<!-- replay: add practice/chapter12/test_profitability.py -->
```python
def test_分母が正のときだけ割合を計算する() -> None:
    result = safe_ratio(pd.Series([1, 1, 1]), pd.Series([4, 0, -2]))
    assert result.iloc[0] == pytest.approx(0.25)
    assert result.iloc[1:].isna().all()


def test_分母が1でも割合を計算する() -> None:
    assert safe_ratio(pd.Series([3]), pd.Series([1])).iloc[0] == pytest.approx(3.0)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter12.profitability'
```

`denominator.where(denominator > 0)` は、条件を満たす値はそのまま、満たさない値は NaN にします。NaN を含む割り算の結果も、NaN になります。

<!-- replay: add practice/chapter12/profitability.py -->
```python
import pandas as pd

def safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """割合を返す。分母が 0 以下の期は、計算できない値（NaN）にする。"""
    return numerator / denominator.where(denominator > 0)
```

<!-- replay: run -->
```text
2 passed
```

### 利益率と資本利益率

`with_totals(data).T` で、行が期、列が項目の表にすると、1 行の式で、すべての期を計算できます。最後に、指標を行、期を列にした表にそろえます。

<!-- replay: imports practice/chapter12/test_profitability.py -->
```python
import pandas as pd
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter12.profitability import (
    capital_returns,
    profit_margins,
    safe_ratio,
)
```

<!-- replay: add practice/chapter12/test_profitability.py -->
```python
DATA = load_company()


def test_売上高に対する利益と費用の割合() -> None:
    assert profit_margins(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "gross_margin": 36_000 / 120_000,
            "operating_margin": 9_500 / 120_000,
            "ordinary_margin": 8_900 / 120_000,
            "net_margin": 6_700 / 120_000,
            "cost_of_sales_ratio": 84_000 / 120_000,
            "sga_ratio": 26_500 / 120_000,
            "personnel_ratio": 13_500 / 120_000,
        }
    )


def test_資本利益率は期末の残高で割る() -> None:
    assert capital_returns(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "ordinary_return_on_assets": 8_900 / 99_000,
            "business_return_on_assets": 9_900 / 99_000,
            "operating_capital_return": 9_500 / 93_000,
            "return_on_equity": 6_700 / 45_200,
        }
    )
```

<!-- replay: imports practice/chapter12/profitability.py -->
```python
import pandas as pd

from lib.chapter11.cash_flow import with_totals
```

<!-- replay: add practice/chapter12/profitability.py -->
```python
def _table(rows: dict[str, pd.Series]) -> pd.DataFrame:
    """指標を行、期を列にした表を作る。"""
    return pd.DataFrame(rows).T


def profit_margins(data: pd.DataFrame) -> pd.DataFrame:
    """売上高に対する、利益と費用の割合。"""
    d = with_totals(data).T
    sales = d["sales"]
    sga = d["personnel_expenses"] + d["depreciation"] + d["other_selling_expenses"]
    amounts = {
        "gross_margin": sales - d["cost_of_sales"],
        "operating_margin": d["operating_profit"],
        "ordinary_margin": d["ordinary_profit"],
        "net_margin": d["net_income"],
        "cost_of_sales_ratio": d["cost_of_sales"],
        "sga_ratio": sga,
        "personnel_ratio": d["personnel_expenses"],
    }
    return _table({name: safe_ratio(a, sales) for name, a in amounts.items()})


def _operating_capital(d: pd.DataFrame) -> pd.Series:
    """経営資本。この連載では、総資本から投資有価証券を引いた額とする。"""
    return d["total_assets"] - d["investment_securities"]


def capital_returns(data: pd.DataFrame) -> pd.DataFrame:
    """資本利益率。事業利益は、営業利益と受取利息・配当金の合計とする。"""
    d = with_totals(data).T
    business_profit = d["operating_profit"] + d["interest_dividend_income"]
    return _table(
        {
            "ordinary_return_on_assets": safe_ratio(
                d["ordinary_profit"], d["total_assets"]
            ),
            "business_return_on_assets": safe_ratio(business_profit, d["total_assets"]),
            "operating_capital_return": safe_ratio(
                d["operating_profit"], _operating_capital(d)
            ),
            "return_on_equity": safe_ratio(d["net_income"], d["equity"]),
        }
    )
```

`{name: safe_ratio(a, sales) for name, a in amounts.items()}` は、辞書の各項目を、同じ式で変換して、新しい辞書を作ります。

<!-- replay: run -->
```text
4 passed
```

### 回転率と回転期間

<!-- replay: imports practice/chapter12/test_profitability.py -->
```python
import pandas as pd
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter12.profitability import (
    capital_returns,
    profit_margins,
    safe_ratio,
    turnover_days,
    turnover_ratios,
)
```

<!-- replay: add practice/chapter12/test_profitability.py -->
```python
def test_回転率は売上高を残高で割る() -> None:
    assert turnover_ratios(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "total_asset_turnover": 120_000 / 99_000,
            "operating_capital_turnover": 120_000 / 93_000,
            "receivables_turnover": 120_000 / 22_000,
            "inventory_turnover": 120_000 / 17_000,
            "tangible_asset_turnover": 120_000 / 45_000,
        }
    )


def test_回転期間は残高を売上高で割って365日を掛ける() -> None:
    days = turnover_days(DATA.T["receivables"], DATA.T["sales"])
    assert days["FY2"] == pytest.approx(22_000 / 120_000 * 365)
```

<!-- replay: add practice/chapter12/profitability.py -->
```python
def turnover_ratios(data: pd.DataFrame) -> pd.DataFrame:
    """回転率 = 売上高 ÷ 残高。"""
    d = with_totals(data).T
    balances = {
        "total_asset_turnover": d["total_assets"],
        "operating_capital_turnover": _operating_capital(d),
        "receivables_turnover": d["receivables"],
        "inventory_turnover": d["inventories"],
        "tangible_asset_turnover": d["tangible_assets"],
    }
    return _table({name: safe_ratio(d["sales"], b) for name, b in balances.items()})


_DAYS = 365


def turnover_days(balance: pd.Series, sales: pd.Series) -> pd.Series:
    """回転期間（日）= 残高 ÷ 売上高 × 365。"""
    return safe_ratio(balance, sales) * _DAYS
```

<!-- replay: run -->
```text
6 passed
```

### ROE の分解

分解した 3 つの積が、直接計算した ROE と一致することを、すべての期で確かめます。自己資本がマイナスの会社では、ROE を計算できないことも確かめます。

<!-- replay: imports practice/chapter12/test_profitability.py -->
```python
import pandas as pd
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter12.profitability import (
    capital_returns,
    profit_margins,
    roe_decomposition,
    safe_ratio,
    turnover_days,
    turnover_ratios,
)
```

<!-- replay: add practice/chapter12/test_profitability.py -->
```python
def test_ROEは3つの要素の積に分解できる() -> None:
    parts = roe_decomposition(DATA)
    assert list(parts.index) == [
        "net_margin",
        "total_asset_turnover",
        "financial_leverage",
        "return_on_equity",
    ]
    assert parts.loc["financial_leverage", "FY2"] == pytest.approx(99_000 / 45_200)
    product = parts.iloc[:3].prod()
    direct = capital_returns(DATA).loc["return_on_equity"]
    assert parts.loc["return_on_equity"].to_dict() == pytest.approx(direct.to_dict())
    assert product.to_dict() == pytest.approx(direct.to_dict())


def test_自己資本がマイナスならROEは計算できない() -> None:
    data = DATA.copy()
    # 債務超過: 自己資本（資本金 + 利益剰余金）がマイナス
    data.loc["retained_earnings", "FY2"] = -30_000
    parts = roe_decomposition(data)
    assert parts["FY2"][["financial_leverage", "return_on_equity"]].isna().all()
    assert parts["FY2"][["net_margin", "total_asset_turnover"]].notna().all()
    assert parts["FY3"].notna().all()
```

<!-- replay: add practice/chapter12/profitability.py -->
```python
def roe_decomposition(data: pd.DataFrame) -> pd.DataFrame:
    """ROE = 当期純利益率 × 総資本回転率 × 財務レバレッジ。"""
    d = with_totals(data).T
    parts = _table(
        {
            "net_margin": safe_ratio(d["net_income"], d["sales"]),
            "total_asset_turnover": safe_ratio(d["sales"], d["total_assets"]),
            "financial_leverage": safe_ratio(d["total_assets"], d["equity"]),
        }
    )
    parts.loc["return_on_equity"] = parts.prod(skipna=False)
    return parts
```

`prod(skipna=False)` は、縦に掛け合わせます。`skipna=False` にしないと、NaN を飛ばして掛けてしまい、計算できないはずの ROE に値が出ます。

<!-- replay: run -->
```text
8 passed
```

### 成長率

`shift()` は、値を 1 つ後ろにずらします。つまり、「前の期の値」の列ができます。

<!-- replay: imports practice/chapter12/test_profitability.py -->
```python
import pandas as pd
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter12.profitability import (
    capital_returns,
    growth_rates,
    profit_margins,
    roe_decomposition,
    safe_ratio,
    turnover_days,
    turnover_ratios,
)
```

<!-- replay: add practice/chapter12/test_profitability.py -->
```python
def test_成長率は前の期からの増加を前の期で割る() -> None:
    growth = growth_rates(DATA)
    assert growth["FY2"].to_dict() == pytest.approx(
        {
            "sales_growth": 0.2,
            "ordinary_profit_growth": (8_900 - 6_400) / 6_400,
            "total_assets_growth": 0.1,
        }
    )


def test_最初の期の成長率は計算できない() -> None:
    assert growth_rates(DATA)["FY1"].isna().all()


def test_前の期の値が0以下なら成長率は計算できない() -> None:
    data = DATA.copy()
    data.loc["sales", "FY1"] = 0
    growth = growth_rates(data)
    assert growth.isna().loc["sales_growth", "FY2"]
    assert growth.loc["sales_growth", "FY3"] == pytest.approx(0.1)
```

<!-- replay: add practice/chapter12/profitability.py -->
```python
def growth_rates(data: pd.DataFrame) -> pd.DataFrame:
    """成長率 =（当期 − 前の期）÷ 前の期。最初の期は NaN。"""
    d = with_totals(data).T
    columns = {
        "sales_growth": "sales",
        "ordinary_profit_growth": "ordinary_profit",
        "total_assets_growth": "total_assets",
    }
    return _table(
        {
            name: safe_ratio(d[item] - d[item].shift(), d[item].shift())
            for name, item in columns.items()
        }
    )
```

<!-- replay: run -->
```text
11 passed
```

### 表から図を描く

pandas の表には、`plot` があります。**列ごとに 1 本の線**になるので、指標を行にした表は、`.T` で入れ替えてから描きます。第 7 章と同じく、描いたデータをテストします。`practice/chapter12/test_plot.py` です。

<!-- replay: imports practice/chapter12/test_plot.py -->
```python
import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import capital_returns
from practice.chapter12.plot import plot_ratio_trend
```

<!-- replay: add practice/chapter12/test_plot.py -->
```python
def test_指定した比率を期ごとの線にする() -> None:
    plt.close("all")
    table = capital_returns(load_company())
    (ax,) = plot_ratio_trend(table).axes
    lines = {str(x.get_label()): np.asarray(x.get_ydata()).tolist() for x in ax.lines}
    assert list(lines) == list(table.index)
    assert lines["return_on_equity"] == pytest.approx(
        table.T["return_on_equity"].tolist()
    )
    assert [t.get_text() for t in ax.get_xticklabels()] == ["FY1", "FY2", "FY3"]
    assert ax.get_ylim()[0] == 0
    assert plt.get_fignums() == []
```

<!-- replay: add practice/chapter12/plot.py -->
```python
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

def plot_ratio_trend(table: pd.DataFrame) -> Figure:
    """指標を行、期を列にした表を、指標ごとの折れ線にする。"""
    fig, ax = plt.subplots(figsize=(8, 4.8))
    table.T.plot(ax=ax, marker="o")
    ax.set_xticks(range(len(table.columns)), [str(c) for c in table.columns])
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.set_ylabel("Ratio")
    ax.set_title("Ratios by year")
    ax.legend(fontsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig
```

- `table.T.plot(ax=ax, marker="o")` は、用意した `ax` に、列の数だけ線を描きます。凡例の名前は、列の名前になります
- 横軸の目盛りは、期の名前を、自分で指定します
- `FuncFormatter` は、目盛りの数字の書き方を、関数で決めます（`0.1` を `10%` にします）

<!-- replay: run -->
```text
12 passed
```

### Refactor

割合の計算は `safe_ratio`、表の組み立ては `_table` にまとめました。完成形の `plot.py` には、ノートブックで使う ROE の分解の図もあります。章全体のテストは次のとおりです。

```bash
uv run pytest test/chapter12
```

```text
14 passed
```

### 予想の答え合わせ

`practice/chapter12/answer.py` に保存して、`uv run python -m practice.chapter12.answer` で実行します。

```python
from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import roe_decomposition, turnover_days

data = load_company()
print(roe_decomposition(data)[["FY2", "FY3"]].round(4))
days = turnover_days(data.T["receivables"], data.T["sales"])
print(days[["FY2", "FY3"]].round(1).to_dict())
```

```text
                         FY2     FY3
net_margin            0.0558  0.0500
total_asset_turnover  1.2121  1.2607
financial_leverage    2.1903  2.0212
return_on_equity      0.1482  0.1274
{'FY2': 66.9, 'FY3': 69.1}
```

- 1 つ目の問い: **下がりました**（14.82% → 12.74%）。売上は増えましたが、利益は少し減り、自己資本は増えたからです
- 2 つ目の問い: 上がったのは、**総資本回転率**だけです。当期純利益率と財務レバレッジは下がりました
- 3 つ目の問い: **長くなりました**（66.9 日 → 69.1 日）。売上高の伸びより、売上債権の伸びが大きかったからです

### ノートブックで試す

`notebooks/ch12_pandas_plot_and_profitability.ipynb` を開き、3 期分の資本利益率と ROE の分解を表で確かめます。スライダーで当期純利益率・総資本回転率・財務レバレッジを動かします。

## 12.5 規則で言うと

1. **比べるときは、定義をそろえる**
2. **指標が変わった理由は、分解して調べる**
3. **計算できない値は、0 にせず、計算できないと分かる値にする**

| 混同しやすい点 | 違い |
| :--- | :--- |
| ROA と ROE | 分母が総資本か、自己資本かが違います |
| 経常利益と事業利益 | 事業利益は、支払利息を引く前の利益です |
| 回転率と回転期間 | 回転率は大きいほど、回転期間は短いほど、資本を速く回しています |

**このモデルが成り立たない場面**: 期末の残高だけを使うので、期の途中の大きな変化は反映されません。業種が違う会社は、回転率や利益率の水準が大きく違い、単純には比べられません。成長率は、前の期の値が小さいと、非常に大きな値になります。

## 12.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | ROE を 3 つに分解した式を書いてください |
| 生成 | 指標の表から、前の期より改善した指標の名前を返す関数 `improved`（値が大きくなった指標）を、テストから書いてください |
| 多様 | FY1 の総資本経常利益率を、「経常利益率 × 総資本回転率」で手で確かめてください（経常利益 6,400、売上高 100,000、総資本 90,000） |
| 交互 | 第 8 章の復習です。3 期の ROE を同じ確率で起こる値とみなしたときの、期待値と標準偏差を求めてください |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 12.3 の式と見比べます。

    **生成**: 大きい方がよいとは限らない指標もあるので、使う表を選ぶ必要があります。

    ```python
    def improved(table: pd.DataFrame, before: str, after: str) -> list[str]:
        return [str(name) for name in table.index[table[after] > table[before]]]


    def test_大きくなった指標の名前を返す() -> None:
        table = pd.DataFrame({"a": [1, 2], "b": [2, 1]}, index=["x", "y"])
        assert improved(table, "a", "b") == ["x"]
    ```

    **多様**: 6,400 ÷ 100,000 = 6.4%、100,000 ÷ 90,000 ≒ 1.111 回で、掛けると 6,400 ÷ 90,000 ≒ 7.11% です。

    ```python
    def test_多様の解答() -> None:
        value = capital_returns(load_company()).loc["ordinary_return_on_assets", "FY1"]
        assert value == pytest.approx(0.064 * (100_000 / 90_000))
    ```

    **交互**: 3 期の ROE は約 11.25%、14.82%、12.74% です。過去の値に同じ確率を仮定するのは、将来の確率を意味するわけではありません。

    ```python
    def test_交互の解答() -> None:
        roe = capital_returns(load_company()).T["return_on_equity"].tolist()
        third = [1 / 3] * 3
        assert expected_value(roe, third) == pytest.approx(sum(roe) / 3)
        assert probability_std_dev(roe, third) == pytest.approx(0.0147, abs=0.0001)
    ```

## 12.7 振り返り

- ROE が上がっても、良い変化とは言えないのは、どんな場合ですか
- 定義の違いで値が変わる指標を、1 つ選んで説明してください

## 12.8 まとめ

- 収益性と成長性の指標を、すべての期についてまとめて計算した
- ROE を 3 つに分解して、変化の理由を調べた
- 表から図を描き、描いたデータをテストした

[第 13 章](13-safety-productivity-and-stock-indicators.md) では、安全性、生産性、株価の指標を調べます。
