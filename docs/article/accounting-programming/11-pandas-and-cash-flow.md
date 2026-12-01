---
type: Article
title: "第 11 章: pandas とキャッシュ・フロー計算書"
description: "pandas で架空の会社の財務データを読み込み、間接法と直接法のキャッシュ・フロー計算書を作って、2 つのフリー・キャッシュ・フローの違いを調べる。"
tags: [article,accounting-programming,python]
status: draft
generated: { by: claude-code/claude-sonnet-5-5, at: 2026-12-01T00:00:00Z }
---

# 第 11 章: pandas とキャッシュ・フロー計算書

## 11.1 この章の地図

利益が出ていても、現金が減ることがあります。貸借対照表と損益計算書のデータから、現金の動きを示す**キャッシュ・フロー計算書**（CF 計算書）を作ります。ここからは、表のデータを **pandas** で扱います。

![間接法の営業キャッシュ・フロー](images/ch11-operating-cf.png)

図の読み方です。左の 3 本は、税引前当期純利益（Pretax profit）、減価償却費（Depreciation）、ほかの調整（Other）です。次の 3 本は、売上債権・棚卸資産・仕入債務の増減が現金に与える影響で、青はプラス、赤はマイナスです。右端が、ここまでの合計（Subtotal）です。

| 項目 | 内容 |
| :--- | :--- |
| 会計の題材 | CF 計算書の 3 区分、間接法と直接法、フリー・キャッシュ・フロー |
| 新しく使う Python | pandas（表と、行・列の選び方） |
| ファイル | `lib/chapter11/cash_flow.py`、`lib/chapter11/plot.py`、`data/company.csv`、`test/chapter11/` |
| 前提 | [第 10 章](10-scipy-and-investment-appraisal.md) まで |

| 会計の言葉 | コードの名前 |
| :--- | :--- |
| 営業活動の CF（間接法・直接法） | `operating_cf_indirect`、`operating_cf_direct` |
| 投資活動の CF、財務活動の CF | `investing_cf`、`financing_cf` |
| CF 計算書、フリー・キャッシュ・フロー | `cash_flow_statement`、`free_cash_flow` |

## 11.2 この章のデータ

この章からは、架空の会社の 3 期分のデータ `data/company.csv` を使います。金額の単位は**千円**です。第 6 章の小さな例とは別の、分析のためのデータです。行が項目、列が期（FY1 が最も古い期）です。

第 2 期（FY2）の主な金額は、次のとおりです。

| 貸借対照表（期末） | FY1 | FY2 | 増減 |
| :--- | ---: | ---: | ---: |
| 現金 | 12,000 | ？ | ？ |
| 売上債権 | 18,000 | 22,000 | +4,000 |
| 棚卸資産 | 15,000 | 17,000 | +2,000 |
| 仕入債務 | 14,000 | 15,500 | +1,500 |

| 損益計算書など（FY2） | 金額 |
| :--- | ---: |
| 税引前当期純利益 | 9,400 |
| 当期純利益 | 6,700 |
| 減価償却費 | 6,000 |

CSV には現金の残高もありますが、予想を終えるまで、ファイルは開かないでください。データの前提（利息は発生した期に払う、売上原価はすべて商品の仕入れ、など）は `data/README.md` にあります。貸借が一致し、期をまたぐ残高がつながることは、テスト（`test/tools/test_company_data.py`）で確かめています。

## 11.3 予想する

1. FY2 の当期純利益は 6,700 でした。現金の残高は、FY1 の 12,000 より増えたでしょうか、減ったでしょうか
2. 利益から現金の動きを計算するとき、売上債権が 4,000 増えたことは、足すでしょうか、引くでしょうか
3. 第 10 章の式で求めた FCF と、CF 計算書の「営業活動 + 投資活動」は、同じ金額になるでしょうか

## 11.4 キャッシュ・フロー計算書の考え方

CF 計算書の「キャッシュ」は、**現金及び現金同等物**です。現金同等物は、**容易に換金できて、価値の変動のリスクが低い短期的な投資**をいいます（財務諸表等規則 第 8 条）。実務では、取得日から 3 か月以内に満期が来る定期預金などが例に挙げられます（この期間の例は、この記事では原文を確認していません）。この章のデータには、現金同等物はありません。

| 区分 | 内容 | 例 |
| :--- | :--- | :--- |
| 営業活動 | 本業と、投資・財務以外の取引 | 売上の回収、仕入や給料の支払、法人税等の支払 |
| 投資活動 | 固定資産や有価証券などの取得と売却 | 設備の取得と売却、有価証券の取得、貸付けと回収 |
| 財務活動 | 資金の調達と返済 | 借入れと返済、社債、株式の発行、配当の支払 |

営業活動の表示には、2 つの方法があります（財務諸表等規則 第 113 条）。

- **直接法**: 営業収入、仕入の支払、人件費の支払など、取引ごとの収入と支出を並べます
- **間接法**: 税引前当期純利益から始めて、次の調整をします
    - 現金が動かない費用を足し戻す（減価償却費など）
    - 営業の資産と負債の増減を調整する（資産の増加は引き、負債の増加は足す）
    - 投資活動や財務活動に含まれる損益を取り除く（固定資産の売却益を引く、など）

間接法も直接法も、途中の**小計**は同じ金額になります。小計の下に、利息や配当の受け払い、法人税等の支払を表示します。利息と配当の区分には、2 つの方法があります（第 117 条）。この章では、**利息と配当の受取と利息の支払を営業活動、配当の支払を財務活動**にします。

**フリー・キャッシュ・フロー**は、この章では、営業活動と投資活動の合計とします。

条文は 2026-12-01 に [e-Gov 法令検索](https://laws.e-gov.go.jp/) で確認しました。

## 11.5 プログラミング

### pandas の表

**pandas** の `DataFrame` は、行と列に名前が付いた表です。アプリのディレクトリで `uv run python` を実行して、試します。

```text
>>> from lib.chapter11.cash_flow import load_company
>>> data = load_company()
>>> data.shape
(31, 3)
>>> data.loc["sales"]
FY1    100000
FY2    120000
FY3    132000
Name: sales, dtype: int64
>>> data.loc["sales", "FY2"]
np.int64(120000)
>>> data.loc[["cash", "receivables"], ["FY1", "FY2"]]
               FY1    FY2
item                     
cash         12000   9000
receivables  18000  22000
>>> data.loc["sales"] - data.loc["cost_of_sales"]
FY1    30000
FY2    36000
FY3    39000
dtype: int64
>>> data.T[["cash", "sales"]]
item   cash   sales
FY1   12000  100000
FY2    9000  120000
FY3   12200  132000
```

（この例は現金の残高を表示します。11.3 の予想を終えてから、試してください。）

- `data.loc[行, 列]` は、名前で行と列を選びます
- 1 行や 1 列を選ぶと、**Series**（名前の付いた 1 列の値）になります。Series どうしの引き算は、同じ名前の値どうしで計算します
- `data.T` は、行と列を入れ替えます。列の名前で項目をまとめて計算するときに使います

### Red と Green: 読み込みと合計

`practice/chapter11/` を作り、`test_cash_flow.py` を書きます。

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd

from practice.chapter11.cash_flow import load_company, with_totals
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
DATA = load_company()


def test_データは項目を行に期を列にして読み込む() -> None:
    assert list(DATA.columns) == ["FY1", "FY2", "FY3"]
    assert DATA.loc["sales", "FY2"] == 120_000


def test_合計と利益の行を足す() -> None:
    totals = with_totals(DATA)
    expected = {
        "operating_profit": 9_500,
        "ordinary_profit": 8_900,
        "pretax_profit": 9_400,
        "net_income": 6_700,
        "current_assets": 48_000,
        "fixed_assets": 51_000,
        "total_assets": 99_000,
        "current_liabilities": 26_800,
        "total_liabilities": 53_800,
        "equity": 45_200,
    }
    assert totals.loc[list(expected), "FY2"].to_dict() == expected


def test_合計を足しても元の表は変わらない() -> None:
    before = DATA.copy()
    with_totals(DATA)
    pd.testing.assert_frame_equal(DATA, before)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter11.cash_flow'
```

データの場所は、このファイルの場所から求めます。`Path(__file__).resolve().parents[2]` は、2 つ上のディレクトリ（アプリのディレクトリ）です。

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parents[2] / "data" / "company.csv"


def load_company(path: Path = DATA_PATH) -> pd.DataFrame:
    """項目を行、期を列にした表を読み込む。"""
    return pd.read_csv(path, index_col="item")


def with_totals(data: pd.DataFrame) -> pd.DataFrame:
    """利益と、資産・負債・純資産の合計の行を足した、新しい表を返す。"""
    d = data.T
    operating = (
        d["sales"]
        - d["cost_of_sales"]
        - d["personnel_expenses"]
        - d["depreciation"]
        - d["other_selling_expenses"]
    )
    ordinary = operating + d["interest_dividend_income"] - d["interest_expense"]
    pretax = ordinary + d["gain_on_sale"]
    current_assets = d["cash"] + d["receivables"] + d["inventories"]
    fixed_assets = d["tangible_assets"] + d["investment_securities"]
    current_liabilities = (
        d["payables"] + d["income_taxes_payable"] + d["short_term_loans"]
    )
    rows = {
        "operating_profit": operating,
        "ordinary_profit": ordinary,
        "pretax_profit": pretax,
        "net_income": pretax - d["income_taxes"],
        "current_assets": current_assets,
        "fixed_assets": fixed_assets,
        "total_assets": current_assets + fixed_assets,
        "current_liabilities": current_liabilities,
        "total_liabilities": current_liabilities + d["long_term_loans"],
        "equity": d["capital"] + d["retained_earnings"],
    }
    return pd.concat([data, pd.DataFrame(rows).T])
```

- `pd.read_csv(path, index_col="item")` は、CSV を読み、`item` の列を行の名前にします
- `data.T` を `d` にすると、`d["sales"]` で、すべての期の売上高がまとめて取れます
- `pd.concat` は、表を縦につなげます。**元の表は変えずに、新しい表を返します**

<!-- replay: run -->
```text
3 passed
```

### 前の期と増減

CF の計算には、前の期との差が必要です。

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    load_company,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_前の期は左隣の列() -> None:
    assert previous_year(DATA, "FY3") == "FY2"
    assert previous_year(DATA, "FY2") == "FY1"


def test_最初の期には前の期がない() -> None:
    with pytest.raises(ValueError, match="前の期"):
        previous_year(DATA, "FY1")


def test_増減は当期から前の期を引く() -> None:
    assert amount_change(DATA, "receivables", "FY2") == 4_000
    assert amount_change(DATA, "inventories", "FY3") == -1_000
```

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def previous_year(data: pd.DataFrame, year: str) -> str:
    """表で左隣にある、前の期の名前を返す。"""
    years = [str(column) for column in data.columns]
    position = years.index(year)
    if position == 0:
        raise ValueError(f"{year} には前の期がない")
    return years[position - 1]


def amount_change(data: pd.DataFrame, item: str, year: str) -> int:
    """項目の、前の期からの増減を返す。"""
    now = data[year].to_dict()
    before = data[previous_year(data, year)].to_dict()
    return int(now[item] - before[item])
```

`data[year].to_dict()` は、列を「項目名 → 値」の辞書に変えます。

<!-- replay: run -->
```text
6 passed
```

### 間接法の営業キャッシュ・フロー

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    load_company,
    operating_cf_indirect,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_間接法は税引前当期純利益から調整する() -> None:
    assert operating_cf_indirect(DATA, "FY2").to_dict() == {
        "pretax_profit": 9_400,
        "depreciation": 6_000,
        "interest_dividend_income": -400,
        "interest_expense": 1_000,
        "gain_on_sale": -500,
        "receivables": -4_000,
        "inventories": -2_000,
        "payables": 1_500,
        "subtotal": 11_000,
        "interest_dividend_received": 400,
        "interest_paid": -1_000,
        "income_taxes_paid": -2_400,
        "total": 8_000,
    }


def test_棚卸資産が減れば営業のキャッシュは増える() -> None:
    cf = operating_cf_indirect(DATA, "FY3")
    assert cf["inventories"] == 1_000
    assert (cf["subtotal"], cf["total"]) == (16_000, 12_700)
```

小計より下の部分は、直接法でも同じなので、別の関数にします。法人税等の支払は、「当期の法人税等 − 未払の法人税等の増加」です。

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def _cash_after_subtotal(data: pd.DataFrame, year: str) -> dict[str, int]:
    """小計より下の、利息と配当の受け払いと、法人税等の支払。"""
    d = data[year]
    paid_taxes = d["income_taxes"] - amount_change(data, "income_taxes_payable", year)
    return {
        "interest_dividend_received": int(d["interest_dividend_income"]),
        "interest_paid": -int(d["interest_expense"]),
        "income_taxes_paid": -int(paid_taxes),
    }


def _statement(items: dict[str, int], tail: dict[str, int]) -> pd.Series:
    """小計と、小計より下の項目、合計を並べる。"""
    subtotal = sum(items.values())
    total = subtotal + sum(tail.values())
    return pd.Series({**items, "subtotal": subtotal, **tail, "total": total})


def operating_cf_indirect(data: pd.DataFrame, year: str) -> pd.Series:
    """間接法の営業活動によるキャッシュ・フロー。税引前当期純利益から調整する。"""
    d = with_totals(data)[year]
    items = {
        "pretax_profit": int(d["pretax_profit"]),
        "depreciation": int(d["depreciation"]),
        "interest_dividend_income": -int(d["interest_dividend_income"]),
        "interest_expense": int(d["interest_expense"]),
        "gain_on_sale": -int(d["gain_on_sale"]),
        # 資産の増加はキャッシュを減らし、負債の増加はキャッシュを増やす
        "receivables": -amount_change(data, "receivables", year),
        "inventories": -amount_change(data, "inventories", year),
        "payables": amount_change(data, "payables", year),
    }
    return _statement(items, _cash_after_subtotal(data, year))
```

- `**items` は、辞書の中身を、新しい辞書の中に展開します。順番も保たれます
- 名前が `_` で始まる関数は、このファイルの中だけで使うという目印です

<!-- replay: run -->
```text
8 passed
```

### 直接法の営業キャッシュ・フロー

営業収入は「売上高 − 売上債権の増加」です。この式は、貸倒れや前受金がない場合の簡単な形です。仕入の支払は、「売上原価 + 棚卸資産の増加 − 仕入債務の増加」です。**2 つの方法で、小計が一致すること**を、テストにします。

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    load_company,
    operating_cf_direct,
    operating_cf_indirect,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_直接法は収入と支出を並べる() -> None:
    assert operating_cf_direct(DATA, "FY2").to_dict() == {
        "receipts_from_customers": 116_000,
        "payments_for_purchases": -84_500,
        "payments_to_employees": -13_500,
        "other_operating_payments": -7_000,
        "subtotal": 11_000,
        "interest_dividend_received": 400,
        "interest_paid": -1_000,
        "income_taxes_paid": -2_400,
        "total": 8_000,
    }


@pytest.mark.parametrize("year", ["FY2", "FY3"])
def test_直接法と間接法の小計と合計は一致する(year: str) -> None:
    direct = operating_cf_direct(DATA, year)
    indirect = operating_cf_indirect(DATA, year)
    assert direct["subtotal"] == indirect["subtotal"]
    assert direct["total"] == indirect["total"]
```

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def operating_cf_direct(data: pd.DataFrame, year: str) -> pd.Series:
    """直接法の営業活動によるキャッシュ・フロー。収入と支出を並べる。

    貸倒れと前受金・前払金がないと仮定する。
    """
    d = data[year]
    purchases = d["cost_of_sales"] + amount_change(data, "inventories", year)
    items = {
        "receipts_from_customers": int(
            d["sales"] - amount_change(data, "receivables", year)
        ),
        "payments_for_purchases": -int(
            purchases - amount_change(data, "payables", year)
        ),
        "payments_to_employees": -int(d["personnel_expenses"]),
        "other_operating_payments": -int(d["other_selling_expenses"]),
    }
    return _statement(items, _cash_after_subtotal(data, year))
```

<!-- replay: run -->
```text
11 passed
```

### 投資と財務

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    financing_cf,
    investing_cf,
    load_company,
    operating_cf_direct,
    operating_cf_indirect,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_投資のキャッシュは取得がマイナスで売却がプラス() -> None:
    assert investing_cf(DATA, "FY2").to_dict() == {
        "acquisition_tangible": -12_000,
        "proceeds_sale_tangible": 1_500,
        "acquisition_securities": -1_000,
        "total": -11_500,
    }


def test_財務のキャッシュは借入と出資がプラスで返済と配当がマイナス() -> None:
    assert financing_cf(DATA, "FY3").to_dict() == {
        "short_term_loans": 500,
        "long_term_borrowing": 3_000,
        "long_term_repayment": -6_000,
        "share_issue": 2_000,
        "dividends_paid": -2_000,
        "total": -2_500,
    }
```

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def _with_total(items: dict[str, int]) -> pd.Series:
    return pd.Series({**items, "total": sum(items.values())})


def investing_cf(data: pd.DataFrame, year: str) -> pd.Series:
    """投資活動によるキャッシュ・フロー。"""
    d = data[year]
    return _with_total(
        {
            "acquisition_tangible": -int(d["acquisition_tangible"]),
            "proceeds_sale_tangible": int(d["proceeds_sale_tangible"]),
            "acquisition_securities": -int(d["acquisition_securities"]),
        }
    )


def financing_cf(data: pd.DataFrame, year: str) -> pd.Series:
    """財務活動によるキャッシュ・フロー。短期借入金は増減の純額とする。"""
    d = data[year]
    return _with_total(
        {
            "short_term_loans": amount_change(data, "short_term_loans", year),
            "long_term_borrowing": int(d["long_term_borrowing"]),
            "long_term_repayment": -int(d["long_term_repayment"]),
            "share_issue": int(d["share_issue"]),
            "dividends_paid": -int(d["dividends_paid"]),
        }
    )
```

<!-- replay: run -->
```text
13 passed
```

### CF 計算書と、現金の残高の確認

3 区分の合計は、現金の増減です。**「期首の現金 + 増減」が、貸借対照表の期末の現金と一致する**ことが、計算全体の確かめになります。

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    cash_flow_statement,
    financing_cf,
    free_cash_flow,
    investing_cf,
    load_company,
    operating_cf_direct,
    operating_cf_indirect,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_キャッシュフロー計算書は2期分の区分と増減と残高を並べる() -> None:
    statement = cash_flow_statement(DATA)
    assert list(statement.columns) == ["FY2", "FY3"]
    assert statement["FY2"].to_dict() == {
        "operating": 8_000,
        "investing": -11_500,
        "financing": 500,
        "net_change": -3_000,
        "cash_at_start": 12_000,
        "cash_at_end": 9_000,
    }


def test_期末の残高は貸借対照表の現金と一致する() -> None:
    statement = cash_flow_statement(DATA)
    cash = DATA.T["cash"].to_dict()
    assert statement.T["cash_at_end"].to_dict() == {
        year: cash[year] for year in ["FY2", "FY3"]
    }


@pytest.mark.parametrize(("year", "expected"), [("FY2", -3_500), ("FY3", 5_700)])
def test_フリーキャッシュフローは営業と投資の合計(year: str, expected: int) -> None:
    assert free_cash_flow(DATA, year) == expected
```

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def cash_flow_statement(data: pd.DataFrame) -> pd.DataFrame:
    """2 番目以降の期の、3 区分と現金の増減と残高を並べた表を返す。"""
    columns = {}
    for year in [str(column) for column in data.columns[1:]]:
        sections = {
            "operating": int(operating_cf_indirect(data, year)["total"]),
            "investing": int(investing_cf(data, year)["total"]),
            "financing": int(financing_cf(data, year)["total"]),
        }
        change = sum(sections.values())
        start = int(data[previous_year(data, year)]["cash"])
        columns[year] = {
            **sections,
            "net_change": change,
            "cash_at_start": start,
            "cash_at_end": start + change,
        }
    return pd.DataFrame(columns)


def free_cash_flow(data: pd.DataFrame, year: str) -> int:
    """キャッシュ・フロー計算書の営業活動と投資活動の合計。"""
    operating = operating_cf_indirect(data, year)["total"]
    return int(operating + investing_cf(data, year)["total"])
```

<!-- replay: run -->
```text
17 passed
```

### 2 つの FCF の違いを分解する

第 10 章の FCF は、営業利益に仮の税率を掛けて作りました。CF 計算書の FCF は、実際の受け払いです。差を内訳に分けて、**内訳を足すと計算書の金額になる**ことを、期と税率を変えて確かめます。

<!-- replay: imports practice/chapter11/test_cash_flow.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.cash_flow import (
    amount_change,
    cash_flow_statement,
    fcf_reconciliation,
    financing_cf,
    free_cash_flow,
    investing_cf,
    load_company,
    operating_cf_direct,
    operating_cf_indirect,
    previous_year,
    with_totals,
)
```

<!-- replay: add practice/chapter11/test_cash_flow.py -->
```python
def test_2つのフリーキャッシュフローの差を内訳に分ける() -> None:
    assert fcf_reconciliation(DATA, "FY2", tax_rate_percent=30).to_dict() == {
        "formula_fcf": -3_850,
        "tax_difference": 450,
        "interest_dividend": -600,
        "asset_sales": 1_500,
        "securities": -1_000,
        "statement_fcf": -3_500,
    }


@pytest.mark.parametrize("year", ["FY2", "FY3"])
@pytest.mark.parametrize("rate", [0, 30, 45])
def test_内訳を足すと計算書のフリーキャッシュフローになる(year: str, rate: int) -> None:
    parts = fcf_reconciliation(DATA, year, rate)
    assert parts.iloc[:-1].sum() == parts["statement_fcf"]
    assert parts["statement_fcf"] == free_cash_flow(DATA, year)
```

第 10 章の関数を使うので、`import` を足します。

<!-- replay: imports practice/chapter11/cash_flow.py -->
```python
from pathlib import Path

import pandas as pd

from lib.chapter10.appraisal import (
    fcf_from_operating_profit,
    tax_shield,
    working_capital,
)
```

<!-- replay: add practice/chapter11/cash_flow.py -->
```python
def fcf_reconciliation(
    data: pd.DataFrame, year: str, tax_rate_percent: int
) -> pd.Series:
    """営業利益から求めた FCF と、計算書から求めた FCF の差を内訳に分ける。"""
    d = with_totals(data)
    now, before = d[year], d[previous_year(data, year)]
    increase = working_capital(
        int(now["receivables"]), int(now["inventories"]), int(now["payables"])
    ) - working_capital(
        int(before["receivables"]),
        int(before["inventories"]),
        int(before["payables"]),
    )
    operating = int(now["operating_profit"])
    formula = fcf_from_operating_profit(
        operating,
        tax_rate_percent,
        int(now["depreciation"]),
        increase,
        int(now["acquisition_tangible"]),
    )
    paid_taxes = -_cash_after_subtotal(data, year)["income_taxes_paid"]
    return pd.Series(
        {
            "formula_fcf": formula,
            # 仮定した税金と、実際に払った税金の差
            "tax_difference": tax_shield(operating, tax_rate_percent) - paid_taxes,
            "interest_dividend": int(
                now["interest_dividend_income"] - now["interest_expense"]
            ),
            "asset_sales": int(now["proceeds_sale_tangible"]),
            "securities": -int(now["acquisition_securities"]),
            "statement_fcf": free_cash_flow(data, year),
        }
    )
```

<!-- replay: run -->
```text
24 passed
```

### Refactor

小計より下の項目と、合計の足し方は、それぞれ 1 つの関数にまとめました。完成形は `lib/chapter11/cash_flow.py` です。章全体のテスト（図のテストを含む）は次のとおりです。

```bash
uv run pytest test/chapter11
```

```text
27 passed
```

### 予想の答え合わせ

`practice/chapter11/answer.py` に保存して、`uv run python -m practice.chapter11.answer` で実行します。

```python
from lib.chapter11.cash_flow import (
    cash_flow_statement,
    fcf_reconciliation,
    load_company,
    operating_cf_indirect,
)

data = load_company()
statement = cash_flow_statement(data)["FY2"]
print(statement["cash_at_start"], statement["cash_at_end"])
print(operating_cf_indirect(data, "FY2")["receivables"])
for name, value in fcf_reconciliation(data, "FY2", tax_rate_percent=30).items():
    print(f"{name}: {value:,}")
```

```text
12000 9000
-4000
formula_fcf: -3,850
tax_difference: 450
interest_dividend: -600
asset_sales: 1,500
securities: -1,000
statement_fcf: -3,500
```

- 1 つ目の問い: 利益が出ていても、現金は 12,000 から 9,000 に**減りました**。設備の取得が大きく、売上債権と棚卸資産も増えたためです
- 2 つ目の問い: **引きます**。売った代金のうち、まだ回収していない分だけ、現金は増えていません
- 3 つ目の問い: 同じになりません。第 10 章の式は −3,850、CF 計算書は −3,500 で、差は 350 です。仮の税金と実際の支払の差、利息と配当、固定資産の売却、有価証券の取得が理由です

### ノートブックで試す

`notebooks/ch11_pandas_and_cash_flow.ipynb` を開き、CF 計算書の表を表示します。スライダーで売上債権・棚卸資産・仕入債務の増減を動かし、利益が同じでも小計が変わることを確かめます。

## 11.6 規則で言うと

1. **利益と現金は別に確かめる**
2. **資産の増加は現金を減らし、負債の増加は現金を増やす**
3. **独立した 2 つの道で求めて、一致させる**（直接法と間接法、CF 計算書と貸借対照表の現金）

| 混同しやすい点 | 違い |
| :--- | :--- |
| 減価償却費の足し戻し | 現金が増えるのではなく、利益の計算で引いた分を戻しています |
| 小計と営業活動の合計 | 小計の後に、利息や税金の受け払いがあります |
| 2 つの FCF | 式で見積もる FCF と、実績の CF 計算書の FCF は、含むものが違います |

**このモデルが成り立たない場面**: 連結の CF 計算書、外貨の換算、現金同等物、貸倒れ、リースなどは扱っていません。売上原価に減価償却費や人件費が含まれる製造業では、仕入の支払の式を変える必要があります。

## 11.7 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 3 区分の名前と、それぞれの例を 2 つ書いてください |
| 生成 | 営業 CF の合計を当期純利益で割った値を返す関数 `cash_conversion` を、テストから書いてください（`with_totals` を使います） |
| 多様 | FY3 の営業活動の CF の小計と合計を、貸借対照表の増減から手で計算してから確かめてください |
| 交互 | 第 10 章の復習です。FY2 の固定資産の売却は、手取り 1,500、売却益 500 でした。帳簿価額はいくらで、税率 30% のとき `after_tax_sale_proceeds` はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 11.4 の表と見比べます。

    **生成**: 実装の例です。

    ```python
    def cash_conversion(data: pd.DataFrame, year: str) -> float:
        net_income = with_totals(data)[year]["net_income"]
        return float(operating_cf_indirect(data, year)["total"] / net_income)


    def test_営業CFと当期純利益の比() -> None:
        assert cash_conversion(load_company(), "FY2") == pytest.approx(8_000 / 6_700)
    ```

    **多様**: 小計は 16,000、合計は 12,700 です。

    ```python
    def test_多様の解答() -> None:
        cf = operating_cf_indirect(load_company(), "FY3")
        assert (cf["subtotal"], cf["total"]) == (16_000, 12_700)
    ```

    **交互**: 帳簿価額は 1,500 − 500 = 1,000 です。売却益 500 に税金 150 がかかるので、手取りは 1,350 です。

    ```python
    def test_交互の解答() -> None:
        assert after_tax_sale_proceeds(1_500, 1_000, 30) == 1_350
    ```

## 11.8 振り返り

- 利益が増えているのに現金が減る原因を、3 つ挙げてください
- 直接法と間接法の小計が一致するのは、どの式の関係があるからですか

## 11.9 まとめ

- pandas で財務データを読み込み、CF 計算書の 3 区分を作った
- 間接法と直接法、CF 計算書と貸借対照表が一致することをテストにした
- 式で求めた FCF と、CF 計算書の FCF の差を内訳に分けた

[第 12 章](12-profitability-and-growth.md) では、同じデータで、収益性と成長性を分析します。
