"""お金の時間的な価値。割引率は小数（0.05 は 5%）、現在価値は float。"""

from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray


def check_rate(rate: float) -> None:
    """割引率が -100% より大きいことを確かめる。"""
    if rate <= -1:
        raise ValueError("割引率は -1（-100%）より大きくする")


def present_value(future_amount: float, rate: float, years: int) -> float:
    """現在価値 = 将来の金額 ÷（1 + 割引率）の年数乗。"""
    check_rate(rate)
    if years < 0:
        raise ValueError("年数は 0 以上にする")
    return float(future_amount / (1 + rate) ** years)


def discount_factors(rate: float, periods: int) -> NDArray[np.float64]:
    """1 年後から periods 年後までの、複利現価係数を並べる。"""
    check_rate(rate)
    years = np.arange(1, periods + 1)
    factors: NDArray[np.float64] = float(1 + rate) ** -years.astype(np.float64)
    return factors


def annuity_factor(rate: float, years: int) -> float:
    """年金現価係数。毎年の期末に 1 円を受け取るときの現在価値の合計。"""
    return float(discount_factors(rate, years).sum())


def net_present_value(rate: float, cash_flows: Sequence[float]) -> float:
    """正味現在価値。cash_flows の 0 番目は現在、t 番目は t 年後の金額。"""
    check_rate(rate)
    flows = np.asarray(cash_flows, dtype=np.float64)
    years = np.arange(len(flows), dtype=np.float64)
    return float(np.sum(flows * float(1 + rate) ** -years))


def least_squares_cost(
    sales: Sequence[float], costs: Sequence[float]
) -> tuple[float, float]:
    """最小自乗法で、総費用 = 変動費率 × 売上高 + 固定費 の直線を求める。

    戻り値は (変動費率, 固定費)。
    """
    if len(sales) != len(costs) or len(set(sales)) < 2:
        raise ValueError("売上高と費用は同じ数で、違う売上高が 2 つ以上必要")
    x = np.asarray(sales, dtype=np.float64)
    y = np.asarray(costs, dtype=np.float64)
    deviation = x - x.mean()
    ratio = np.sum(deviation * (y - y.mean())) / np.sum(deviation**2)
    return float(ratio), float(y.mean() - ratio * x.mean())
