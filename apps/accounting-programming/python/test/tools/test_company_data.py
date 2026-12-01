"""架空の会社のデータ（data/company.csv）が、会計として矛盾しないことのテスト。"""

from pathlib import Path

import pandas as pd
import pytest

DATA = pd.read_csv(
    Path(__file__).resolve().parents[2] / "data" / "company.csv", index_col="item"
)
YEARS = list(DATA.columns)
PAIRS = list(zip(YEARS[:-1], YEARS[1:], strict=True))


def _net_income(year: str) -> int:
    d = DATA[year]
    return int(
        d["sales"]
        - d["cost_of_sales"]
        - d["personnel_expenses"]
        - d["depreciation"]
        - d["other_selling_expenses"]
        + d["interest_dividend_income"]
        - d["interest_expense"]
        + d["gain_on_sale"]
        - d["income_taxes"]
    )


def test_期は3つで値はすべて整数() -> None:
    assert YEARS == ["FY1", "FY2", "FY3"]
    assert all(DATA[year].dtype == "int64" for year in YEARS)
    assert DATA.index.is_unique


@pytest.mark.parametrize("year", YEARS)
def test_資産は負債と純資産の合計に一致する(year: str) -> None:
    d = DATA[year]
    assets = d[
        [
            "cash",
            "receivables",
            "inventories",
            "tangible_assets",
            "investment_securities",
        ]
    ].sum()
    others = d[
        [
            "payables",
            "income_taxes_payable",
            "short_term_loans",
            "long_term_loans",
            "capital",
            "retained_earnings",
        ]
    ].sum()
    assert assets == others


@pytest.mark.parametrize(("before", "after"), PAIRS)
def test_残高は期中の動きでつながる(before: str, after: str) -> None:
    p, c = DATA[before], DATA[after]
    assert c["retained_earnings"] == (
        p["retained_earnings"] + _net_income(after) - c["dividends_paid"]
    )
    sold = c["proceeds_sale_tangible"] - c["gain_on_sale"]
    assert c["tangible_assets"] == (
        p["tangible_assets"] + c["acquisition_tangible"] - c["depreciation"] - sold
    )
    assert c["investment_securities"] == (
        p["investment_securities"] + c["acquisition_securities"]
    )
    assert c["long_term_loans"] == (
        p["long_term_loans"] + c["long_term_borrowing"] - c["long_term_repayment"]
    )
    assert c["capital"] == p["capital"] + c["share_issue"]
