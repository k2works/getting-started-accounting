import numpy as np
import pytest

from lib.chapter20.derivatives import (
    call_payoff,
    exporter_receipt_with_put,
    forward_gain,
    forward_payment,
    importer_cost_with_call,
    option_profit,
    put_payoff,
    time_value,
)

SPOTS = np.array([130, 150, 170])


def test_為替予約をすると将来の円の支払額は今決まる() -> None:
    assert forward_payment(10_000, forward_rate=150) == 1_500_000


def test_予約の損益は満期の相場との差() -> None:
    # 輸入する側は、円安（相場が上がる）なら予約が得になる
    assert forward_gain(10_000, 150, spot_at_maturity=160) == 100_000
    assert forward_gain(10_000, 150, spot_at_maturity=140) == -100_000


def test_コールの価値は行使価格を超えた分() -> None:
    assert call_payoff(SPOTS, strike=150).tolist() == [0, 0, 20]


def test_プットの価値は行使価格を下回った分() -> None:
    assert put_payoff(SPOTS, strike=150).tolist() == [20, 0, 0]


def test_1つの相場でも計算できる() -> None:
    assert float(call_payoff(160, 150)) == 10
    assert float(put_payoff(160, 150)) == 0


@pytest.mark.parametrize(
    ("kind", "side", "expected"),
    [
        ("call", "buy", [-3, -3, 17]),
        ("call", "sell", [3, 3, -17]),
        ("put", "buy", [17, -3, -3]),
        ("put", "sell", [-17, 3, 3]),
    ],
)
def test_オプションの損益は受け取る価値とプレミアムで決まる(
    kind: str, side: str, expected: list[int]
) -> None:
    assert option_profit(kind, side, SPOTS, 150, 3).tolist() == expected


@pytest.mark.parametrize("kind", ["call", "put"])
def test_買い手と売り手の損益の合計は0(kind: str) -> None:
    spots = np.arange(0, 401, 10)
    total = option_profit(kind, "buy", spots, 150, 7) + option_profit(
        kind, "sell", spots, 150, 7
    )
    assert (total == 0).all()


@pytest.mark.parametrize("kind", ["call", "put"])
def test_買い手の損失はプレミアムまで(kind: str) -> None:
    spots = np.arange(0, 1_001)
    assert option_profit(kind, "buy", spots, 150, 7).min() == -7


def test_コールの売り手の損失は相場が上がるほど大きくなる() -> None:
    losses = option_profit("call", "sell", np.array([1_000, 10_000]), 150, 7)
    assert losses.tolist() == [-843, -9_843]


def test_プットの売り手の損失は行使価格からプレミアムを引いた額まで() -> None:
    assert option_profit("put", "sell", np.arange(0, 1_001), 150, 7).min() == -143


@pytest.mark.parametrize(("kind", "side"), [("swap", "buy"), ("call", "hold")])
def test_知らない種類と立場は受け付けない(kind: str, side: str) -> None:
    with pytest.raises(ValueError, match="種類"):
        option_profit(kind, side, SPOTS, 150, 3)


def test_時間的価値はオプション料から本質的価値を引く() -> None:
    assert time_value(premium=12, intrinsic_value=10) == 2


def test_輸入する側はコールで支払いの上限を決める() -> None:
    cost = importer_cost_with_call(10_000, SPOTS, strike=150, premium=3)
    assert cost.tolist() == [1_330_000, 1_530_000, 1_530_000]


def test_輸出する側はプットで受け取りの下限を決める() -> None:
    receipt = exporter_receipt_with_put(10_000, SPOTS, strike=150, premium=3)
    assert receipt.tolist() == [1_470_000, 1_470_000, 1_670_000]
