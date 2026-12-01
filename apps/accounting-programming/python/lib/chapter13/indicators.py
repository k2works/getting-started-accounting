"""安全性・生産性・株価の指標。残高は期末の値を使う。"""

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
