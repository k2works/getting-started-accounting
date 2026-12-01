import pandas as pd
import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter12.profitability import (
    capital_returns,
    growth_rates,
    profit_margins,
    roe_decomposition,
    safe_ratio,
    turnover_days,
    turnover_ratios,
)

DATA = load_company()


def test_分母が正のときだけ割合を計算する() -> None:
    result = safe_ratio(pd.Series([1, 1, 1]), pd.Series([4, 0, -2]))
    assert result.iloc[0] == pytest.approx(0.25)
    assert result.iloc[1:].isna().all()


def test_分母が1でも割合を計算する() -> None:
    assert safe_ratio(pd.Series([3]), pd.Series([1])).iloc[0] == pytest.approx(3.0)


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
