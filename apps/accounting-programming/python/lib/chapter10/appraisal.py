"""投資の評価。現金の流れは、0 番目が現在、t 番目が t 年後の金額。"""

from collections.abc import Sequence

import numpy as np
from scipy.optimize import brentq

from lib.chapter09.time_value import net_present_value

# 内部収益率を探す範囲（-90% から 1000%）を、0.1% の刻みで調べる
_GRID = np.linspace(-0.9, 10.0, 10_901)


def internal_rates(cash_flows: Sequence[float]) -> list[float]:
    """正味現在価値が 0 になる割引率を、-90% から 1000% の範囲ですべて返す。

    0.1% の刻みの間に 2 つの解がある場合や、0 に接するだけの解は、
    見落とすことがある。
    """
    if not (any(f > 0 for f in cash_flows) and any(f < 0 for f in cash_flows)):
        return []

    def npv(rate: float) -> float:
        return net_present_value(rate, cash_flows)

    # 全部の割引率の正味現在価値を、まとめて計算する（行が割引率、列が年）
    flows = np.asarray(cash_flows, dtype=np.float64)
    years = np.arange(len(flows), dtype=np.float64)
    terms = flows * (1 + _GRID[:, np.newaxis]) ** -years
    values = np.sum(terms, axis=1)
    # 刻みの点がちょうど解のとき、小数の誤差で 0 にならないことがある。
    # 誤差の大きさは割引率で変わるので、その割引率の各年の現在価値の大きさと比べる
    values[np.abs(values) <= 1e-12 * np.sum(np.abs(terms), axis=1)] = 0.0
    roots = [float(rate) for rate in _GRID[values == 0]]
    for index in np.flatnonzero(values[:-1] * values[1:] < 0):
        roots.append(float(brentq(npv, _GRID[index], _GRID[index + 1])))
    return sorted(roots)


def internal_rate_of_return(cash_flows: Sequence[float]) -> float:
    """内部収益率を返す。解が 1 つに決まらないときは ValueError。"""
    roots = internal_rates(cash_flows)
    if len(roots) != 1:
        raise ValueError(f"内部収益率が 1 つに決まらない（{len(roots)} 個）")
    return roots[0]


def check_investment(cash_flows: Sequence[float]) -> None:
    """最初の金額が支出（マイナス）であることを確かめる。"""
    if not cash_flows or cash_flows[0] >= 0:
        raise ValueError("最初の金額は投資（マイナス）にする")


def payback_period(cash_flows: Sequence[float]) -> float | None:
    """投資額を回収するまでの年数。回収できなければ None。

    1 年の中の受け取りは、均等に入ると仮定して按分する。
    """
    check_investment(cash_flows)
    remaining = -cash_flows[0]
    for year, flow in enumerate(cash_flows[1:], start=1):
        if flow >= remaining:
            return year - 1 + remaining / flow
        remaining -= flow
    return None


def accounting_rate_of_return(profits: Sequence[float], investment: float) -> float:
    """会計上の投資利益率 = 平均の利益 ÷ 最初の投資額。"""
    if not profits or investment <= 0:
        raise ValueError("利益が 1 つ以上と、1 円以上の投資額が必要")
    return sum(profits) / len(profits) / investment


def profitability_index(rate: float, cash_flows: Sequence[float]) -> float:
    """収益性指数 = 2 番目以降の現在価値の合計 ÷ 最初の投資額。"""
    check_investment(cash_flows)
    investment = -cash_flows[0]
    return (net_present_value(rate, cash_flows) + investment) / investment


def working_capital(receivables: int, inventory: int, payables: int) -> int:
    """運転資本 = 売上債権 + 棚卸資産 − 仕入債務。"""
    return receivables + inventory - payables


def tax_amount(amount: int, tax_rate_percent: int) -> int:
    """税額 = 金額 × 税率。1 円未満は 0 の方向に切り捨てる。

    金額がマイナスなら、税額もマイナス（税金が減る）。費用に使うと、節税額になる。
    ほかに課税される利益が十分にあることが前提。
    """
    if not 0 <= tax_rate_percent <= 100:
        raise ValueError("税率は 0 以上 100 以下のパーセントで指定する")
    tax = abs(amount) * tax_rate_percent // 100
    return tax if amount >= 0 else -tax


def fcf_from_operating_profit(
    operating_profit: int,
    tax_rate_percent: int,
    depreciation: int,
    working_capital_increase: int,
    capital_expenditure: int,
) -> int:
    """フリー・キャッシュ・フロー。

    営業利益 ×（1 − 税率）+ 減価償却費 − 運転資本の増加 − 設備投資。
    """
    after_tax = operating_profit - tax_amount(operating_profit, tax_rate_percent)
    return after_tax + depreciation - working_capital_increase - capital_expenditure


def after_tax_sale_proceeds(price: int, book_value: int, tax_rate_percent: int) -> int:
    """固定資産を売ったときの、税金を考えた手取り。

    売却益には税金がかかり、売却損は税金を減らすと仮定する。
    """
    return price - tax_amount(price - book_value, tax_rate_percent)
