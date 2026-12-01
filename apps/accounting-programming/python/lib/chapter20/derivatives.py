"""為替予約とオプションの、満期の損益。手数料と時間の価値（金利）は考えない。"""

from typing import Any

import numpy as np
from numpy.typing import NDArray

Prices = int | float | NDArray[Any]


def forward_payment(foreign_amount: int, forward_rate: int) -> int:
    """為替予約をした外貨の、満期の円の支払額（または受取額）。"""
    return foreign_amount * forward_rate


def forward_gain(foreign_amount: int, forward_rate: int, spot_at_maturity: int) -> int:
    """外貨を予約の相場で買う側の、予約しない場合と比べた得（マイナスは損）。"""
    return foreign_amount * (spot_at_maturity - forward_rate)


def call_payoff(spot: Prices, strike: int) -> NDArray[Any]:
    """満期のコール（買う権利）の価値。行使価格を超えた分。"""
    spots = np.asarray(spot)
    value: NDArray[Any] = np.where(spots > strike, spots - strike, 0)
    return value


def put_payoff(spot: Prices, strike: int) -> NDArray[Any]:
    """満期のプット（売る権利）の価値。行使価格を下回った分。"""
    spots = np.asarray(spot)
    value: NDArray[Any] = np.where(spots < strike, strike - spots, 0)
    return value


def option_profit(
    kind: str, side: str, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """満期の損益。kind は "call" か "put"、side は "buy" か "sell"。"""
    if kind not in ("call", "put") or side not in ("buy", "sell"):
        raise ValueError(f"知らない種類か立場: {kind}, {side}")
    payoff = call_payoff if kind == "call" else put_payoff
    buyer = payoff(spot, strike) - premium
    return buyer if side == "buy" else -buyer


def time_value(premium: int, intrinsic_value: int) -> int:
    """時間的価値 = オプション料 − 本質的価値。"""
    return premium - intrinsic_value


def importer_cost_with_call(
    foreign_amount: int, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """外貨を支払う側が、コールを買った場合の、円の支払額（オプション料を含む）。"""
    profit = option_profit("call", "buy", spot, strike, premium)
    cost: NDArray[Any] = foreign_amount * (np.asarray(spot) - profit)
    return cost


def exporter_receipt_with_put(
    foreign_amount: int, spot: Prices, strike: int, premium: int
) -> NDArray[Any]:
    """外貨を受け取る側が、プットを買った場合の、円の受取額（オプション料を引く）。"""
    profit = option_profit("put", "buy", spot, strike, premium)
    receipt: NDArray[Any] = foreign_amount * (np.asarray(spot) + profit)
    return receipt
