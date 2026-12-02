"""資本コストと企業価値。率は小数（0.08 は 8%）。税率は仮定した値。"""

from collections.abc import Sequence

import pandas as pd

from lib.chapter09.time_value import net_present_value

# 小数の誤差で、同じはずの割引率と成長率が違う値になる場合の許容差
_RATE_TOLERANCE = 1e-9


def _check_tax_rate(tax_rate: float) -> None:
    """税率は小数（0.3 は 30%）。第 2・10・16 章の整数のパーセントとは違う。"""
    if not 0 <= tax_rate <= 1:
        raise ValueError("税率は 0 以上 1 以下にする")


def after_tax_cost_of_debt(interest_rate: float, tax_rate: float) -> float:
    """税引後の負債コスト = 利子率 ×（1 − 税率）。"""
    _check_tax_rate(tax_rate)
    return interest_rate * (1 - tax_rate)


def wacc(
    equity_value: float,
    debt_value: float,
    cost_of_equity: float,
    cost_of_debt: float,
    tax_rate: float,
) -> float:
    """加重平均資本コスト。重みは、株主資本と負債の時価の割合。"""
    total = equity_value + debt_value
    if equity_value < 0 or debt_value < 0 or total <= 0:
        raise ValueError("資本の金額は 0 以上で、合計を 0 より大きくする")
    debt_part = debt_value * after_tax_cost_of_debt(cost_of_debt, tax_rate)
    return (equity_value * cost_of_equity + debt_part) / total


def company_wacc(
    data: pd.DataFrame, year: str, cost_of_equity: float, tax_rate: float
) -> float:
    """架空の会社の WACC。

    株主資本は株式の時価、負債は借入金の帳簿の金額とし、
    負債の利子率は「支払利息 ÷ 期末の借入金」と仮定する。借入金が 0 なら求められない。
    """
    d = data[year].to_dict()
    # 株価（円）× 株数（千株）= 千円。借入金と同じ単位になる
    equity = d["share_price_yen"] * d["shares_thousand"]
    debt = d["short_term_loans"] + d["long_term_loans"]
    if debt == 0:
        raise ValueError("借入金が 0 の会社は、負債の利子率を求められない")
    return wacc(equity, debt, cost_of_equity, d["interest_expense"] / debt, tax_rate)


def sustainable_growth(roe: float, payout_ratio: float) -> float:
    """サステナブル成長率 = ROE × 内部留保率（1 − 配当性向）。"""
    if not 0 <= payout_ratio <= 1:
        raise ValueError("配当性向は 0 以上 1 以下にする")
    return roe * (1 - payout_ratio)


def perpetuity_value(next_cash_flow: float, rate: float, growth: float = 0.0) -> float:
    """永久に続く現金の流れの価値 = 1 年後の金額 ÷（割引率 − 成長率）。"""
    if rate - growth <= _RATE_TOLERANCE or rate <= 0:
        raise ValueError("割引率は、成長率より大きいプラスの値にする")
    return next_cash_flow / (rate - growth)


def dcf_value(forecasts: Sequence[float], rate: float, terminal_growth: float) -> float:
    """予測の期間の現金と、その後の継続価値を、現在価値にして足す。"""
    if not forecasts:
        raise ValueError("予測の現金の流れが 1 年分以上必要")
    terminal = perpetuity_value(
        forecasts[-1] * (1 + terminal_growth), rate, terminal_growth
    )
    flows = [0.0, *forecasts]
    flows[-1] += terminal
    return net_present_value(rate, flows)


def price_per_share(enterprise_value: float, debt_value: float, shares: int) -> float:
    """理論株価 =（企業価値 − 負債価値）÷ 発行済株式数。"""
    if shares <= 0:
        raise ValueError("株数は 1 以上にする")
    return (enterprise_value - debt_value) / shares


def mm_value(unlevered_value: float, debt: float, tax_rate: float = 0.0) -> float:
    """MM 理論の企業価値。法人税があると、負債 × 税率だけ大きくなる。

    負債が一定で永久に続き、節税を使える利益があり、倒産の費用がないと仮定する。
    """
    _check_tax_rate(tax_rate)
    return unlevered_value + tax_rate * debt


def mm_cost_of_equity(
    unlevered_cost: float,
    cost_of_debt: float,
    debt: float,
    equity: float,
    tax_rate: float = 0.0,
) -> float:
    """MM 理論の株主資本コスト。負債の割合が高いほど大きくなる。"""
    if equity <= 0:
        raise ValueError("株主資本は 0 より大きくする")
    _check_tax_rate(tax_rate)
    spread = unlevered_cost - cost_of_debt
    return unlevered_cost + spread * (1 - tax_rate) * debt / equity
