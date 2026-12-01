import pytest

from lib.chapter04.adjustments import (
    allowance_adjustment,
    declining_balance_depreciation,
    declining_book_values,
    doubtful_allowance,
    impairment_loss,
    months_portion,
    recoverable_amount,
    straight_line_book_values,
    straight_line_depreciation,
)


def test_定額法は毎年同じ額を償却する() -> None:
    assert straight_line_depreciation(cost=1_000_000, useful_life=5) == 200_000


def test_定額法は残存価額を引いてから割る() -> None:
    assert (
        straight_line_depreciation(
            cost=1_000_000, useful_life=5, residual_value=100_000
        )
        == 180_000
    )


def test_定額法の1円未満は切り捨てる() -> None:
    assert straight_line_depreciation(cost=1_000_000, useful_life=3) == 333_333


def test_耐用年数1年と残存価額の両端は受け付ける() -> None:
    assert straight_line_depreciation(cost=100, useful_life=1) == 100
    assert straight_line_depreciation(cost=100, useful_life=1, residual_value=100) == 0


@pytest.mark.parametrize(
    ("useful_life", "residual"), [(0, 0), (-1, 0), (5, -1), (5, 101)]
)
def test_定額法のおかしな入力は受け付けない(useful_life: int, residual: int) -> None:
    with pytest.raises(ValueError):
        straight_line_depreciation(100, useful_life, residual_value=residual)


def test_定率法は未償却の残高に償却率を掛ける() -> None:
    assert declining_balance_depreciation(1_000_000, 0, rate_permille=400) == 400_000
    assert (
        declining_balance_depreciation(1_000_000, 400_000, rate_permille=400) == 240_000
    )


def test_定率法の1円未満は切り捨てる() -> None:
    assert declining_balance_depreciation(999, 0, rate_permille=400) == 399


def test_定額法の帳簿価額の推移() -> None:
    assert straight_line_book_values(1_000_000, 4) == [
        1_000_000,
        750_000,
        500_000,
        250_000,
        0,
    ]


def test_定率法の帳簿価額の推移() -> None:
    assert declining_book_values(1_000_000, rate_permille=400, years=3) == [
        1_000_000,
        600_000,
        360_000,
        216_000,
    ]


def test_貸倒引当金は債権の残高に設定率を掛ける() -> None:
    assert doubtful_allowance(receivables=3_000_000, rate_percent=2) == 60_000
    assert doubtful_allowance(receivables=149, rate_percent=1) == 1


def test_引当金は足りない分だけ繰り入れる() -> None:
    assert allowance_adjustment(required=60_000, current_balance=45_000) == 15_000


def test_引当金が多すぎるときは戻し入れでマイナスになる() -> None:
    assert allowance_adjustment(required=60_000, current_balance=70_000) == -10_000


def test_1年分の金額を月数で分ける() -> None:
    assert months_portion(annual_amount=120_000, months=3) == 30_000
    assert months_portion(annual_amount=100, months=1) == 8


@pytest.mark.parametrize(("months", "expected"), [(0, 0), (12, 120_000)])
def test_月数の両端は受け付ける(months: int, expected: int) -> None:
    assert months_portion(120_000, months) == expected


@pytest.mark.parametrize("months", [-1, 13])
def test_範囲の外の月数は受け付けない(months: int) -> None:
    with pytest.raises(ValueError, match="月数"):
        months_portion(120_000, months)


def test_回収可能価額は正味売却価額と使用価値の高い方() -> None:
    assert recoverable_amount(net_selling_price=500, value_in_use=700) == 700
    assert recoverable_amount(net_selling_price=800, value_in_use=700) == 800


def test_割引前キャッシュフローが帳簿価額を下回れば減損損失を計上する() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=999, recoverable=700) == 300


def test_割引前キャッシュフローが帳簿価額以上なら減損損失を認識しない() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=1_000, recoverable=700) == 0


def test_回収可能価額が帳簿価額以上なら損失はマイナスにならない() -> None:
    assert impairment_loss(1_000, undiscounted_cash_flows=900, recoverable=1_100) == 0
