"""架空の会社のデータから、キャッシュ・フロー計算書を作る。金額は千円の整数。

利息と配当は発生した期に受け払いし、売上原価はすべて商品の仕入れと仮定する。
利息と配当の受取と利息の支払は営業活動に、配当の支払は財務活動に表示する。
"""

from pathlib import Path

import pandas as pd

from lib.chapter10.appraisal import (
    fcf_from_operating_profit,
    tax_amount,
    working_capital,
)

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
            "tax_difference": tax_amount(operating, tax_rate_percent) - paid_taxes,
            "interest_dividend": int(
                now["interest_dividend_income"] - now["interest_expense"]
            ),
            "asset_sales": int(now["proceeds_sale_tangible"]),
            "securities": -int(now["acquisition_securities"]),
            "statement_fcf": free_cash_flow(data, year),
        }
    )
