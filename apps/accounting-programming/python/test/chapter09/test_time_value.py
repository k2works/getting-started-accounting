import numpy as np
import pytest

from lib.chapter09.time_value import (
    annuity_factor,
    discount_factors,
    least_squares_cost,
    net_present_value,
    present_value,
)


def test_現在価値は将来の金額を1足す割引率の年数乗で割る() -> None:
    assert present_value(1_100, rate=0.10, years=1) == pytest.approx(1_000)
    assert present_value(1_210, rate=0.10, years=2) == pytest.approx(1_000)


def test_0年後の金額の現在価値はそのまま() -> None:
    assert present_value(500, rate=0.10, years=0) == pytest.approx(500)


def test_割引率が0なら現在価値は変わらない() -> None:
    assert present_value(500, rate=0.0, years=10) == pytest.approx(500)


@pytest.mark.parametrize(("rate", "years"), [(-1.0, 1), (-1.5, 1), (0.1, -1)])
def test_現在価値のおかしな入力は受け付けない(rate: float, years: int) -> None:
    with pytest.raises(ValueError):
        present_value(100, rate, years)


def test_マイナスでも1より大きい割引率は受け付ける() -> None:
    assert present_value(100, rate=-0.5, years=1) == pytest.approx(200)


def test_複利現価係数を1年後から順に並べる() -> None:
    factors = discount_factors(rate=0.25, periods=3)
    assert isinstance(factors, np.ndarray)
    assert factors == pytest.approx([0.8, 0.64, 0.512])


def test_期間が0なら係数は空() -> None:
    assert len(discount_factors(0.1, 0)) == 0


def test_年金現価係数は複利現価係数の合計() -> None:
    assert annuity_factor(rate=0.25, years=3) == pytest.approx(1.952)


def test_割引率が0の年金現価係数は年数() -> None:
    assert annuity_factor(0.0, 5) == pytest.approx(5.0)
    assert isinstance(annuity_factor(0.0, 5), float)


def test_正味現在価値は最初の金額を現在の金額として扱う() -> None:
    assert net_present_value(0.10, [-1_000, 1_100]) == pytest.approx(0.0)
    assert net_present_value(0.25, [-1_000, 500, 500, 500]) == pytest.approx(-24)


def test_割引率が0なら正味現在価値は単純な合計() -> None:
    assert net_present_value(0.0, [-100, 60, 60]) == pytest.approx(20)


def test_受け取りがなければ正味現在価値は最初の金額() -> None:
    assert net_present_value(0.1, [-100]) == pytest.approx(-100)
    assert net_present_value(0.1, []) == pytest.approx(0.0)


def test_正味現在価値も割引率がマイナス100パーセント以下なら受け付けない() -> None:
    with pytest.raises(ValueError, match="割引率"):
        net_present_value(-1.0, [-100, 200])


def test_最小自乗法は直線に乗るデータから傾きと切片を求める() -> None:
    sales = [100, 200, 300]
    costs = [90, 150, 210]
    ratio, fixed = least_squares_cost(sales, costs)
    assert (ratio, fixed) == pytest.approx((0.6, 30.0))
    assert isinstance(ratio, float)
    assert isinstance(fixed, float)
    # 違う売上高が 2 つあれば、直線は決まる
    assert least_squares_cost([100, 200], [80, 130]) == pytest.approx((0.5, 30.0))


def test_直線に乗らないデータは誤差の2乗の合計を最小にする() -> None:
    # 手計算: 傾き = 偏差の積の合計 100 ÷ 偏差の 2 乗の合計 200 = 0.5
    ratio, fixed = least_squares_cost([0, 10, 20], [10, 30, 20])
    assert (ratio, fixed) == pytest.approx((0.5, 15.0))


@pytest.mark.parametrize(
    ("sales", "costs"), [([], []), ([1], [1]), ([5, 5], [1, 2]), ([1, 2], [1])]
)
def test_最小自乗法は直線が決まらないデータを受け付けない(
    sales: list[int], costs: list[int]
) -> None:
    with pytest.raises(ValueError):
        least_squares_cost(sales, costs)
