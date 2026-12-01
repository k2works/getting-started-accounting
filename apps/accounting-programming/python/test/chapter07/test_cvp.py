import pytest

from lib.chapter07.cvp import (
    break_even_ratio,
    break_even_sales,
    company_profit,
    cvp_profit,
    high_low,
    safety_margin_ratio,
    segment_contribution,
    target_sales,
)


def test_利益は売上高から変動費と固定費を引いた額() -> None:
    assert (
        cvp_profit(sales=5_000_000, variable_ratio_percent=70, fixed_costs=900_000)
        == 600_000
    )


def test_変動費の1円未満は切り捨てる() -> None:
    assert cvp_profit(sales=99, variable_ratio_percent=50, fixed_costs=0) == 50


def test_損益分岐点の売上高では利益が0になる() -> None:
    sales = break_even_sales(fixed_costs=900_000, variable_ratio_percent=70)
    assert sales == 3_000_000
    assert cvp_profit(sales, 70, 900_000) == 0


def test_損益分岐点の売上高の1円未満は切り上げる() -> None:
    sales = break_even_sales(fixed_costs=100, variable_ratio_percent=70)
    assert sales == 334
    assert isinstance(sales, int)
    assert cvp_profit(sales, 70, 100) >= 0


def test_目標の利益に必要な売上高は固定費に目標利益を足して求める() -> None:
    assert (
        target_sales(
            fixed_costs=900_000, target_profit=300_000, variable_ratio_percent=70
        )
        == 4_000_000
    )


@pytest.mark.parametrize(("ratio", "expected"), [(0, 100), (99, 10_000)])
def test_変動費率は0と99を受け付ける(ratio: int, expected: int) -> None:
    assert break_even_sales(100, ratio) == expected


@pytest.mark.parametrize("ratio", [-1, 100])
def test_変動費率が範囲の外なら受け付けない(ratio: int) -> None:
    with pytest.raises(ValueError, match="変動費率"):
        break_even_sales(100, ratio)
    with pytest.raises(ValueError, match="変動費率"):
        cvp_profit(100, ratio, 0)


def test_損益分岐点比率は実際の売上高に対する割合() -> None:
    assert break_even_ratio(
        break_even=3_000_000, actual_sales=4_000_000
    ) == pytest.approx(0.75)


def test_安全余裕率は1から損益分岐点比率を引く() -> None:
    assert safety_margin_ratio(3_000_000, 4_000_000) == pytest.approx(0.25)


def test_売上高が損益分岐点より低いと安全余裕率はマイナス() -> None:
    assert safety_margin_ratio(3_000_000, 2_000_000) == pytest.approx(-0.5)


@pytest.mark.parametrize("actual", [0, -1])
def test_実際の売上高が0以下なら比率は計算できない(actual: int) -> None:
    with pytest.raises(ValueError, match="売上高"):
        break_even_ratio(100, actual)


def test_実際の売上高が1円でも比率を計算できる() -> None:
    assert break_even_ratio(1, 1) == pytest.approx(1.0)


# (売上高, 総費用)。売上高が最大の期と最小の期は、並びの途中にある
RECORDS = [
    (4_000_000, 3_900_000),
    (3_000_000, 3_000_000),
    (6_000_000, 5_100_000),
    (5_000_000, 4_700_000),
]


def test_高低点法は売上高が最大と最小の期から費用を分ける() -> None:
    variable_ratio, fixed = high_low(RECORDS)
    assert variable_ratio == pytest.approx(0.7)
    assert fixed == pytest.approx(900_000)


def test_高低点法は2期あれば計算できる() -> None:
    assert high_low([(100, 80), (200, 130)]) == pytest.approx((0.5, 30))


@pytest.mark.parametrize("records", [[], [(100, 80)], [(100, 80), (100, 90)]])
def test_高低点法は売上高の違う2期がなければ計算できない(
    records: list[tuple[int, int]],
) -> None:
    with pytest.raises(ValueError, match="2 期"):
        high_low(records)


def test_セグメントの貢献利益は限界利益から個別固定費を引く() -> None:
    assert (
        segment_contribution(
            sales=2_000_000, variable_costs=1_200_000, traceable_fixed_costs=500_000
        )
        == 300_000
    )


def test_会社の利益は貢献利益の合計から共通固定費を引く() -> None:
    assert company_profit([300_000, -100_000], common_fixed_costs=150_000) == 50_000


def test_セグメントがなければ共通固定費だけが残る() -> None:
    assert company_profit([], common_fixed_costs=150_000) == -150_000
