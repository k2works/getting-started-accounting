---
type: Article
title: "第 13 章: 安全性・生産性・株価の指標"
description: "短期と長期の安全性、付加価値と労働生産性、PER や PBR などの株価の指標を pandas で計算し、指標どうしの関係をテストする。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 13 章: 安全性・生産性・株価の指標

## 13.1 この章の地図

支払う力は十分か、人と設備を生かしてもうけを生んでいるか、株式市場はその会社をどう評価しているかを調べます。新しい Python の道具はありません。これまで学んだことで、指標を組み立てます。

![流動比率と当座比率](images/ch13-liquidity.png)

図の読み方です。左の棒が流動比率（Current ratio）、右の棒が当座比率（Quick ratio）、点線が 100% です。図は、仮の値の例です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | 安全性の分析、生産性の分析、株価の指標 |
| 新しく使う Python | なし（第 12 章までの復習） |
| ファイル | `lib/chapter13/indicators.py`、`lib/chapter13/plot.py`、`test/chapter13/` |
| 前提 | [第 12 章](12-profitability-and-growth.md) の `safe_ratio` |

| 指標の種類 | コードの名前 |
| :--- | :--- |
| 安全性（短期・長期・資本の構成） | `safety_ratios` |
| 生産性 | `productivity` |
| 株価の指標 | `stock_indicators` |

## 13.2 予想する

架空の会社の FY2 と FY3 は、次のとおりです（金額は千円）。

| 項目 | FY2 | FY3 |
| :--- | ---: | ---: |
| 流動資産 | 48,000 | 53,200 |
| 流動負債 | 26,800 | 28,900 |
| 付加価値 | 48,000 | 52,000 |
| 従業員数（人） | 22 | 24 |

1. FY3 の流動比率（流動資産 ÷ 流動負債）は、FY2 より良くなったでしょうか
2. 付加価値は FY3 で増えました。労働生産性（付加価値 ÷ 従業員数）も上がったでしょうか
3. 株価の指標の PBR（株価 ÷ 1 株当たり純資産）は、PER（株価 ÷ 1 株当たり利益）と ROE から求められるでしょうか

## 13.3 安全性・生産性・株価の指標の考え方

指標の定義は、会社や資料で違います。この章では、次のように定義します。残高は期末の値です。

### 安全性

| 見る点 | 指標 | この章の定義 |
| :--- | :--- | :--- |
| 短期の支払能力 | 流動比率 | 流動資産 ÷ 流動負債 |
| 短期の支払能力 | 当座比率 | 当座資産（現金 + 売上債権）÷ 流動負債 |
| 長期の安全性 | 固定比率 | 固定資産 ÷ 自己資本 |
| 長期の安全性 | 固定長期適合率 | 固定資産 ÷（自己資本 + 長期借入金） |
| 資本の構成 | 自己資本比率 | 自己資本 ÷ 総資本 |
| 資本の構成 | 負債比率 | 負債 ÷ 自己資本 |
| 利息の支払能力 | インタレスト・カバレッジ・レシオ |（営業利益 + 受取利息・配当金）÷ 支払利息 |

流動比率と当座比率は高いほど、固定比率・固定長期適合率・負債比率は低いほど、一般に安全と考えます。

### 生産性

**付加価値**は、会社が新しく生み出した価値です。この章では、売上高から外部からの購入額を引いて求めます（**控除法**）。人件費や利益などを足して求める方法（加算法）もあり、金額は定義によって変わります。

労働生産性（付加価値 ÷ 従業員数）は、次の 3 通りに分けられます。

- 付加価値率 × 1 人当たり売上高
- 労働装備率（有形固定資産 ÷ 従業員数）× 設備生産性（付加価値 ÷ 有形固定資産）
- 1 人当たり人件費 ÷ 労働分配率（人件費 ÷ 付加価値）

### 株価の指標

1 株当たりの値は、金額（千円）を株数（千株）で割るので、単位は円です。株数は、この章では期末の発行済株式数とします。

| 指標 | この章の定義 |
| :--- | :--- |
| EPS（1 株当たり当期純利益） | 当期純利益 ÷ 株数 |
| BPS（1 株当たり純資産） | 自己資本 ÷ 株数 |
| PER・PBR | 株価 ÷ EPS・株価 ÷ BPS |
| PCFR |株価 ÷ 1 株当たりキャッシュ・フロー（当期純利益 + 減価償却費）÷ 株数 |
| 配当利回り | 1 株当たり配当 ÷ 株価 |
| 配当性向 | 配当の総額 ÷ 当期純利益 |
| DOE（株主資本配当率） | 配当の総額 ÷ 自己資本 |

!!! note "定義の注意"
    実際の 1 株当たり利益は、期中の平均の株数を使います。1 株当たりキャッシュ・フローには、ほかの定義もあります。配当は、この章のデータでは、その期に支払った額です。

## 13.4 プログラミング

### Red と Green: 安全性

`practice/chapter13/` を作り、`test_indicators.py` を書きます。

<!-- replay: imports practice/chapter13/test_indicators.py -->
```python
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter13.indicators import safety_ratios
```

<!-- replay: add practice/chapter13/test_indicators.py -->
```python
DATA = load_company()


def test_安全性の指標() -> None:
    assert safety_ratios(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "current_ratio": 48_000 / 26_800,
            "quick_ratio": 31_000 / 26_800,
            "fixed_ratio": 51_000 / 45_200,
            "fixed_long_term_ratio": 51_000 / 72_200,
            "equity_ratio": 45_200 / 99_000,
            "debt_equity_ratio": 53_800 / 45_200,
            "interest_coverage": 9_900 / 1_000,
        }
    )


def test_利息がなければインタレストカバレッジは計算できない() -> None:
    data = DATA.copy()
    data.loc["interest_expense", "FY2"] = 0
    assert safety_ratios(data).isna().loc["interest_coverage", "FY2"]
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter13.indicators'
```

<!-- replay: add practice/chapter13/indicators.py -->
```python
import pandas as pd

from lib.chapter11.cash_flow import with_totals
from lib.chapter12.profitability import safe_ratio

def safety_ratios(data: pd.DataFrame) -> pd.DataFrame:
    """安全性の指標。当座資産は、この連載では現金と売上債権の合計とする。"""
    d = with_totals(data).T
    quick_assets = d["cash"] + d["receivables"]
    long_term_capital = d["equity"] + d["long_term_loans"]
    interest_source = d["operating_profit"] + d["interest_dividend_income"]
    rows = {
        "current_ratio": safe_ratio(d["current_assets"], d["current_liabilities"]),
        "quick_ratio": safe_ratio(quick_assets, d["current_liabilities"]),
        "fixed_ratio": safe_ratio(d["fixed_assets"], d["equity"]),
        "fixed_long_term_ratio": safe_ratio(d["fixed_assets"], long_term_capital),
        "equity_ratio": safe_ratio(d["equity"], d["total_assets"]),
        "debt_equity_ratio": safe_ratio(d["total_liabilities"], d["equity"]),
        "interest_coverage": safe_ratio(interest_source, d["interest_expense"]),
    }
    return pd.DataFrame(rows).T
```

支払利息が 0 の会社では、インタレスト・カバレッジ・レシオは計算できません。`safe_ratio` が、NaN にします。

<!-- replay: run -->
```text
2 passed
```

### 生産性

3 通りの分解が、すべての期で労働生産性と一致することを、テストにします。**分解の式が合わないときは、どこかの定義がそろっていません。**

<!-- replay: imports practice/chapter13/test_indicators.py -->
```python
import pytest

from lib.chapter11.cash_flow import load_company
from practice.chapter13.indicators import productivity, safety_ratios
```

<!-- replay: add practice/chapter13/test_indicators.py -->
```python
def test_生産性の指標() -> None:
    assert productivity(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "value_added": 48_000,
            "labor_productivity": 48_000 / 22,
            "value_added_ratio": 0.4,
            "sales_per_employee": 120_000 / 22,
            "capital_equipment_ratio": 45_000 / 22,
            "equipment_productivity": 48_000 / 45_000,
            "labor_share": 13_500 / 48_000,
            "personnel_per_employee": 13_500 / 22,
        }
    )


@pytest.mark.parametrize("year", ["FY1", "FY2", "FY3"])
def test_労働生産性は3通りに分解できる(year: str) -> None:
    p = productivity(DATA)[year]
    labor = p["labor_productivity"]
    assert p["value_added_ratio"] * p["sales_per_employee"] == pytest.approx(labor)
    assert p["capital_equipment_ratio"] * p["equipment_productivity"] == (
        pytest.approx(labor)
    )
    assert p["personnel_per_employee"] / p["labor_share"] == pytest.approx(labor)
```

<!-- replay: add practice/chapter13/indicators.py -->
```python
def productivity(data: pd.DataFrame) -> pd.DataFrame:
    """生産性の指標。付加価値は、売上高から外部購入額を引いて求める（控除法）。"""
    d = with_totals(data).T
    value_added = d["sales"] - d["external_purchases"]
    employees = d["employees"]
    rows = {
        "value_added": value_added,
        "labor_productivity": safe_ratio(value_added, employees),
        "value_added_ratio": safe_ratio(value_added, d["sales"]),
        "sales_per_employee": safe_ratio(d["sales"], employees),
        "capital_equipment_ratio": safe_ratio(d["tangible_assets"], employees),
        "equipment_productivity": safe_ratio(value_added, d["tangible_assets"]),
        "labor_share": safe_ratio(d["personnel_expenses"], value_added),
        "personnel_per_employee": safe_ratio(d["personnel_expenses"], employees),
    }
    return pd.DataFrame(rows).T
```

<!-- replay: run -->
```text
6 passed
```

### 株価の指標

PBR = PER × ROE の関係も、テストにします。この関係が成り立つのは、EPS・BPS・ROE の定義がそろっている場合です。

<!-- replay: imports practice/chapter13/test_indicators.py -->
```python
import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import capital_returns
from practice.chapter13.indicators import (
    productivity,
    safety_ratios,
    stock_indicators,
)
```

<!-- replay: add practice/chapter13/test_indicators.py -->
```python
def test_株価の指標() -> None:
    assert stock_indicators(DATA)["FY2"].to_dict() == pytest.approx(
        {
            "earnings_per_share": 167.5,
            "book_value_per_share": 1_130,
            "price_earnings_ratio": 1_800 / 167.5,
            "price_book_ratio": 1_800 / 1_130,
            "price_cash_flow_ratio": 1_800 / 317.5,
            "dividend_per_share": 37.5,
            "dividend_yield": 37.5 / 1_800,
            "payout_ratio": 1_500 / 6_700,
            "dividend_on_equity": 1_500 / 45_200,
        }
    )


@pytest.mark.parametrize("year", ["FY1", "FY2", "FY3"])
def test_PBRはPERとROEの積(year: str) -> None:
    stocks = stock_indicators(DATA)[year]
    roe = capital_returns(DATA).loc["return_on_equity", year]
    assert stocks["price_earnings_ratio"] * roe == pytest.approx(
        stocks["price_book_ratio"]
    )


def test_赤字ならPERと配当性向は計算できない() -> None:
    data = DATA.copy()
    data.loc["income_taxes", "FY2"] = 20_000
    stocks = stock_indicators(data)["FY2"]
    assert stocks["earnings_per_share"] < 0
    assert stocks[["price_earnings_ratio", "payout_ratio"]].isna().all()
```

<!-- replay: add practice/chapter13/indicators.py -->
```python
def stock_indicators(data: pd.DataFrame) -> pd.DataFrame:
    """株価の指標。1 株当たりの値は円（千円 ÷ 千株）。株数は期末の発行済株式数。

    この連載の 1 株当たりキャッシュ・フローは、(当期純利益 + 減価償却費) ÷ 株数。
    """
    d = with_totals(data).T
    shares, price = d["shares_thousand"], d["share_price_yen"]
    eps = d["net_income"] / shares
    bps = safe_ratio(d["equity"], shares)
    cash_flow_per_share = safe_ratio(d["net_income"] + d["depreciation"], shares)
    dividend = safe_ratio(d["dividends_paid"], shares)
    rows = {
        "earnings_per_share": eps,
        "book_value_per_share": bps,
        "price_earnings_ratio": safe_ratio(price, eps),
        "price_book_ratio": safe_ratio(price, bps),
        "price_cash_flow_ratio": safe_ratio(price, cash_flow_per_share),
        "dividend_per_share": dividend,
        "dividend_yield": safe_ratio(dividend, price),
        "payout_ratio": safe_ratio(d["dividends_paid"], d["net_income"]),
        "dividend_on_equity": safe_ratio(d["dividends_paid"], d["equity"]),
    }
    return pd.DataFrame(rows).T
```

赤字の会社では、EPS はマイナスのまま表示します。PER と配当性向は、意味のある値にならないので、NaN にします。

<!-- replay: run -->
```text
11 passed
```

### Refactor

どの指標も、`with_totals` の表と `safe_ratio` で作れたので、新しい道具は要りませんでした。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter13
```

```text
15 passed
```

### 予想の答え合わせ

`practice/chapter13/answer.py` に保存して、`uv run python -m practice.chapter13.answer` で実行します。

```python
from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import capital_returns
from lib.chapter13.indicators import productivity, safety_ratios, stock_indicators

data = load_company()
print(safety_ratios(data).loc["current_ratio", ["FY2", "FY3"]].round(3).to_dict())
print(productivity(data).loc["labor_productivity", ["FY2", "FY3"]].round(1).to_dict())
stocks = stock_indicators(data)["FY3"]
roe = capital_returns(data).loc["return_on_equity", "FY3"]
print(round(stocks["price_book_ratio"], 4))
print(round(stocks["price_earnings_ratio"] * roe, 4))
```

```text
{'FY2': 1.791, 'FY3': 1.841}
{'FY2': 2181.8, 'FY3': 2166.7}
1.4015
1.4015
```

- 1 つ目の問い: **良くなりました**（約 179% → 約 184%）
- 2 つ目の問い: **少し下がりました**（約 2,182 → 約 2,167 千円）。付加価値の伸びより、従業員の増え方が大きかったからです
- 3 つ目の問い: 求められます。PBR = PER × ROE です

### ノートブックで試す

`notebooks/ch13_safety_productivity_and_stocks.ipynb` を開き、3 つの指標の表を確かめます。スライダーで現金・売上債権・棚卸資産・流動負債を動かし、流動比率と当座比率の違いを確かめます。

## 13.5 規則で言うと

1. **1 つの指標だけで判断しない**
2. **指標どうしの関係をテストにする**（定義のずれが見つかる）
3. **意味のない値は、表示しない**

| 混同しやすい点 | 違い |
| :--- | :--- |
| 流動比率と当座比率 | 当座比率は、すぐに現金にしにくい棚卸資産を除きます |
| 固定比率と固定長期適合率 | 後者は、長期の借入金も、固定資産の資金とみなします |
| 配当利回りと配当性向 | 利回りは株価に対する配当、性向は利益に対する配当です |

**このモデルが成り立たない場面**: 流動資産がすべてすぐに現金になるとは限りません（回収できない売掛金や、売れない在庫）。指標が良いか悪いかの目安は、業種で大きく違います。株価は市場で日々変わり、利益は過去の実績なので、PER の分子と分母は時点が違います。

## 13.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 労働生産性の 3 通りの分解を書いてください |
| 生成 | 手元流動性（現金 ÷ 月の売上高）を返す関数 `cash_months` を、テストから書いてください |
| 多様 | 流動資産 600、棚卸資産 200、流動負債 300 のとき、流動比率と、棚卸資産だけを除いた当座比率を、手で計算してください |
| 交互 | 第 12 章の復習です。FY3 の ROE が 12.74%、PER が 11.0 倍のとき、PBR はおよそいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 13.3 と見比べます。

    **生成**: 実装の例です。

    ```python
    def cash_months(cash: int, annual_sales: int) -> float:
        if annual_sales <= 0:
            raise ValueError("売上高は 1 以上にする")
        return cash / (annual_sales / 12)


    def test_現金は売上の何か月分か() -> None:
        assert cash_months(10_000, 120_000) == pytest.approx(1.0)
        with pytest.raises(ValueError):
            cash_months(1, 0)
    ```

    **多様**: 流動比率は 600 ÷ 300 = 200%、当座比率は（600 − 200）÷ 300 ≒ 133% です。

    ```python
    def test_多様の解答() -> None:
        assert 600 / 300 == 2.0
        assert (600 - 200) / 300 == pytest.approx(1.3333, abs=0.0001)
    ```

    **交互**: 11.0 × 0.1274 ≒ 1.40 倍です。

    ```python
    def test_交互の解答() -> None:
        assert 11.0 * 0.1274 == pytest.approx(1.40, abs=0.01)
    ```

### 到達チェック

ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. CF 計算書の 3 区分と、間接法で足すもの・引くもの（[第 11 章](11-pandas-and-cash-flow.md)）
2. 収益性の指標を 2 つと、ROE の 3 分解（[第 12 章](12-profitability-and-growth.md)）
3. 安全性の指標を 2 つと、生産性の指標を 2 つ（この章）
4. 損益分岐点の売上高の式（[第 7 章](07-plotting-and-break-even.md)）
5. PER と PBR の式と、PBR と PER・ROE の関係（この章）

??? note "解答（到達チェック）"

    1. 営業活動・投資活動・財務活動。間接法では、減価償却費と、仕入債務の増加、支払利息などを足し、売上債権と棚卸資産の増加、固定資産の売却益などを引く
    2. 例: 売上高営業利益率、総資本経常利益率。ROE = 当期純利益率 × 総資本回転率 × 財務レバレッジ
    3. 例: 安全性は流動比率と自己資本比率、生産性は労働生産性と労働分配率
    4. 固定費 ÷（1 − 変動費率）
    5. PER = 株価 ÷ EPS、PBR = 株価 ÷ BPS、PBR = PER × ROE

## 13.7 振り返り

- 安全性が高く、収益性が低い会社は、どんな状態だと考えられますか
- 指標どうしの関係のテストで、定義のずれに気付ける例を 1 つ挙げてください

## 13.8 まとめ

- 安全性・生産性・株価の指標を、定義を明らかにして計算した
- 労働生産性の分解と、PBR = PER × ROE を、テストで確かめた

第 4 部の [第 14 章](14-groupby-and-cost-accounting.md) からは、原価・税務・結合の会計を学びます。
