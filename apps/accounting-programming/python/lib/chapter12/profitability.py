"""収益性・効率性・成長性の指標。残高は期末の値を使う（平均は使わない）。"""

import pandas as pd

from lib.chapter11.cash_flow import with_totals

_DAYS = 365


def safe_ratio(numerator: pd.Series, denominator: pd.Series) -> pd.Series:
    """割合を返す。分母が 0 以下の期は、計算できない値（NaN）にする。"""
    return numerator / denominator.where(denominator > 0)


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


def turnover_days(balance: pd.Series, sales: pd.Series) -> pd.Series:
    """回転期間（日）= 残高 ÷ 売上高 × 365。"""
    return safe_ratio(balance, sales) * _DAYS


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
