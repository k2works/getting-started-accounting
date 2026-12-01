import itertools

import pytest

from lib.chapter15.variances import (
    labor_variances,
    material_variances,
    overhead_variances,
    variance_label,
)


def test_材料費の差異は価格と数量に分ける() -> None:
    assert material_variances(
        standard_price=100,
        standard_quantity=1_000,
        actual_price=110,
        actual_quantity=950,
    ) == {"price": 9_500, "quantity": -5_000, "total": 4_500}


@pytest.mark.parametrize(
    ("actual_price", "actual_quantity"),
    list(itertools.product([90, 110], [900, 1_200])),
)
def test_材料費の差異の合計は実際と標準の原価の差(
    actual_price: int, actual_quantity: int
) -> None:
    result = material_variances(100, 1_000, actual_price, actual_quantity)
    assert result["total"] == actual_price * actual_quantity - 100 * 1_000
    assert result["price"] + result["quantity"] == result["total"]


def test_労務費の差異は賃率と作業時間に分ける() -> None:
    assert labor_variances(
        standard_rate=1_500, standard_hours=200, actual_rate=1_450, actual_hours=230
    ) == {"rate": -11_500, "efficiency": 45_000, "total": 33_500}


# 変動費率 200 円、固定費予算 300,000 円、基準操業度 1,000 時間（固定費率 300 円）
OVERHEAD = {"variable_rate": 200, "fixed_budget": 300_000, "normal_hours": 1_000}


def test_製造間接費の差異は予算と能率と操業度に分ける() -> None:
    result = overhead_variances(
        actual_overhead=495_000, actual_hours=900, standard_hours=850, **OVERHEAD
    )
    assert result == {
        "budget": 15_000,
        "efficiency": 25_000,
        "capacity": 30_000,
        "total": 70_000,
    }
    assert all(type(value) is int for value in result.values())


@pytest.mark.parametrize(
    ("actual_hours", "standard_hours"), [(900, 950), (1_100, 1_000), (1_000, 1_000)]
)
def test_製造間接費の差異の合計は実際と標準配賦額の差(
    actual_hours: int, standard_hours: int
) -> None:
    result = overhead_variances(
        actual_overhead=500_000,
        actual_hours=actual_hours,
        standard_hours=standard_hours,
        **OVERHEAD,
    )
    assert result["total"] == 500_000 - standard_hours * 500
    parts = result["budget"] + result["efficiency"] + result["capacity"]
    assert parts == result["total"]


@pytest.mark.parametrize(("fixed", "hours"), [(300_000, 0), (300_001, 1_000)])
def test_固定費率が整数にならない設定は受け付けない(fixed: int, hours: int) -> None:
    with pytest.raises(ValueError, match="基準操業度"):
        overhead_variances(0, 200, fixed, hours, 0, 0)


def test_基準操業度が1時間でも計算できる() -> None:
    assert overhead_variances(15, 2, 3, 1, 1, 1)["total"] == 10


@pytest.mark.parametrize(
    ("amount", "label"), [(1, "不利差異"), (-1, "有利差異"), (0, "差異なし")]
)
def test_プラスは不利でマイナスは有利(amount: int, label: str) -> None:
    assert variance_label(amount) == label
