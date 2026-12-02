import pandas as pd
import pytest

from lib.chapter11 import cash_flow as cf

DATA = cf.load_company()


def test_データは項目を行に期を列にして読み込む() -> None:
    assert list(DATA.columns) == ["FY1", "FY2", "FY3"]
    assert DATA.loc["sales", "FY2"] == 120_000


def test_合計と利益の行を足す() -> None:
    totals = cf.with_totals(DATA)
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
    cf.with_totals(DATA)
    pd.testing.assert_frame_equal(DATA, before)


def test_前の期は左隣の列() -> None:
    assert cf.previous_year(DATA, "FY3") == "FY2"
    assert cf.previous_year(DATA, "FY2") == "FY1"


def test_最初の期には前の期がない() -> None:
    with pytest.raises(ValueError, match="前の期"):
        cf.previous_year(DATA, "FY1")


def test_増減は当期から前の期を引く() -> None:
    assert cf.amount_change(DATA, "receivables", "FY2") == 4_000
    assert cf.amount_change(DATA, "inventories", "FY3") == -1_000


def test_間接法は税引前当期純利益から調整する() -> None:
    assert cf.operating_cf_indirect(DATA, "FY2").to_dict() == {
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
    flow = cf.operating_cf_indirect(DATA, "FY3")
    assert flow["inventories"] == 1_000
    assert (flow["subtotal"], flow["total"]) == (16_000, 12_700)


def test_直接法は収入と支出を並べる() -> None:
    assert cf.operating_cf_direct(DATA, "FY2").to_dict() == {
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
    direct = cf.operating_cf_direct(DATA, year)
    indirect = cf.operating_cf_indirect(DATA, year)
    assert direct["subtotal"] == indirect["subtotal"]
    assert direct["total"] == indirect["total"]


def test_投資のキャッシュは取得がマイナスで売却がプラス() -> None:
    assert cf.investing_cf(DATA, "FY2").to_dict() == {
        "acquisition_tangible": -12_000,
        "proceeds_sale_tangible": 1_500,
        "acquisition_securities": -1_000,
        "total": -11_500,
    }


def test_財務のキャッシュは借入と出資がプラスで返済と配当がマイナス() -> None:
    assert cf.financing_cf(DATA, "FY3").to_dict() == {
        "short_term_loans": 500,
        "long_term_borrowing": 3_000,
        "long_term_repayment": -6_000,
        "share_issue": 2_000,
        "dividends_paid": -2_000,
        "total": -2_500,
    }


def test_キャッシュフロー計算書は2期分の区分と増減と残高を並べる() -> None:
    statement = cf.cash_flow_statement(DATA)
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
    statement = cf.cash_flow_statement(DATA)
    cash = DATA.T["cash"].to_dict()
    assert statement.T["cash_at_end"].to_dict() == {
        year: cash[year] for year in ["FY2", "FY3"]
    }


@pytest.mark.parametrize(("year", "expected"), [("FY2", -3_500), ("FY3", 5_700)])
def test_フリーキャッシュフローは営業と投資の合計(year: str, expected: int) -> None:
    assert cf.free_cash_flow(DATA, year) == expected


def test_2つのフリーキャッシュフローの差を内訳に分ける() -> None:
    assert cf.fcf_reconciliation(DATA, "FY2", tax_rate_percent=30).to_dict() == {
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
    parts = cf.fcf_reconciliation(DATA, year, rate)
    assert parts.iloc[:-1].sum() == parts["statement_fcf"]
    assert parts["statement_fcf"] == cf.free_cash_flow(DATA, year)
