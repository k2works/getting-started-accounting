import pytest

from lib.chapter05.inventory import (
    cost_of_goods_sold,
    fifo_inventory,
    legal_reserve_amount,
    moving_average_inventory,
    periodic_average_inventory,
    reserve_shortfall,
    shrinkage_loss,
    valuation_loss,
)

# 10 個 @100 円で仕入れ、10 個 @130 円で仕入れ、15 個を払い出し、5 個 @160 円で仕入れる
MOVES = [
    ("in", 10, 100),
    ("in", 10, 130),
    ("out", 15, 0),
    ("in", 5, 160),
]


def test_先入先出法は先に仕入れた分から払い出す() -> None:
    # 残りは 130 円が 5 個と、160 円が 5 個
    assert fifo_inventory(MOVES) == 1_450


def test_移動平均法は仕入れのたびに平均の単価を求め直す() -> None:
    # 払い出しの前の平均は 115 円。残り 5 個で 575 円に、800 円を足す
    assert moving_average_inventory(MOVES) == 1_375


def test_総平均法は期間全体の平均の単価を使う() -> None:
    # 25 個で 3,100 円。残り 10 個は 1,240 円
    assert periodic_average_inventory(MOVES) == 1_240


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_ちょうど全部を払い出すと在庫は0(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 3, 100), ("out", 3, 0)]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_払い出しが続いても残りの在庫は正しく減る(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 10, 100), ("out", 5, 0), ("out", 5, 0)]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_在庫より多くは払い出せない(method) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValueError, match="在庫"):
        method([("in", 3, 100), ("out", 4, 0)])


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_取引がなければ在庫は0(method) -> None:  # type: ignore[no-untyped-def]
    assert method([]) == 0


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_知らない種類の取引は受け付けない(method) -> None:  # type: ignore[no-untyped-def]
    with pytest.raises(ValueError, match="種類"):
        method([("move", 1, 100)])


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_1個の払い出しも在庫に反映する(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("in", 3, 100), ("out", 1, 0)]) == 200


@pytest.mark.parametrize(
    "method",
    [fifo_inventory, moving_average_inventory, periodic_average_inventory],
)
def test_数量が0の払い出しは何も変えない(method) -> None:  # type: ignore[no-untyped-def]
    assert method([("out", 0, 0)]) == 0


def test_仕入れが1回だけなら総平均法はその金額のまま() -> None:
    assert periodic_average_inventory([("in", 1, 100)]) == 100


def test_平均法の1円未満の扱いは切り捨てで整数になる() -> None:
    moves = [("in", 1, 100), ("in", 2, 101), ("out", 1, 0)]
    # 3 個で 302 円。移動平均法は払い出す 100 円を引き、総平均法は 201 円
    assert moving_average_inventory(moves) == 202
    assert periodic_average_inventory(moves) == 201
    assert isinstance(moving_average_inventory(moves), int)
    assert isinstance(periodic_average_inventory(moves), int)


def test_仕入れより先の払い出しは総平均法でも受け付けない() -> None:
    with pytest.raises(ValueError, match="在庫"):
        periodic_average_inventory([("out", 1, 0), ("in", 3, 100)])


def test_売上原価は仕入れの合計から期末の在庫を引いた額() -> None:
    assert cost_of_goods_sold(MOVES, ending_inventory=1_450) == 1_650


def test_棚卸減耗費は足りない数量に原価を掛ける() -> None:
    assert shrinkage_loss(book_quantity=100, actual_quantity=97, unit_cost=500) == 1_500


def test_数量が帳簿どおりなら棚卸減耗費は0() -> None:
    assert shrinkage_loss(100, 100, 500) == 0


def test_実地の数量が帳簿より多い場合は扱わない() -> None:
    with pytest.raises(ValueError):
        shrinkage_loss(100, 101, 500)


def test_商品評価損は値下がりの額に実地の数量を掛ける() -> None:
    assert valuation_loss(unit_cost=500, net_selling_price=420, quantity=97) == 7_760


def test_値上がりしても評価の益は計上しない() -> None:
    assert valuation_loss(unit_cost=500, net_selling_price=600, quantity=97) == 0


def test_準備金は配当の10分の1を積み立てる() -> None:
    assert (
        legal_reserve_amount(dividend=1_000_000, capital=10_000_000, reserves=0)
        == 100_000
    )


def test_準備金の計算の1円未満は切り捨てる() -> None:
    assert legal_reserve_amount(dividend=19, capital=10_000_003, reserves=0) == 1
    shortfall = reserve_shortfall(capital=10_000_003, reserves=0)
    assert shortfall == 2_500_000
    assert isinstance(shortfall, int)
    assert isinstance(legal_reserve_amount(19, 10_000_003, 0), int)


def test_準備金は資本金の4分の1までの不足分を超えて積み立てない() -> None:
    assert legal_reserve_amount(1_000_000, 10_000_000, 2_450_000) == 50_000


@pytest.mark.parametrize("reserves", [2_500_000, 3_000_000])
def test_準備金が資本金の4分の1以上なら積み立てない(reserves: int) -> None:
    assert legal_reserve_amount(1_000_000, 10_000_000, reserves) == 0


@pytest.mark.parametrize(
    ("reserves", "expected"), [(0, 2_500_000), (2_500_000, 0), (2_600_000, 0)]
)
def test_準備金の不足額は資本金の4分の1までの残り(reserves: int, expected: int) -> None:
    assert reserve_shortfall(capital=10_000_000, reserves=reserves) == expected
