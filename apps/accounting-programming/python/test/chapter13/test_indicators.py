import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import capital_returns
from lib.chapter13.indicators import (
    productivity,
    safety_ratios,
    stock_indicators,
)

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
