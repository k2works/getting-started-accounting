import pytest

from lib.chapter02.income_statement import (
    gross_profit,
    income_tax,
    net_income,
    operating_profit,
    ordinary_profit,
    pretax_profit,
    profit_to_sales_ratio,
)


def test_売上総利益は売上高から売上原価を引いた額() -> None:
    assert gross_profit(sales=5_000_000, cost_of_sales=3_000_000) == 2_000_000


def test_営業利益は売上総利益から販管費を引いた額() -> None:
    assert operating_profit(gross=2_000_000, selling_expenses=1_200_000) == 800_000


def test_経常利益は営業外の収益を足して費用を引く() -> None:
    assert (
        ordinary_profit(
            operating=800_000,
            non_operating_income=50_000,
            non_operating_expenses=150_000,
        )
        == 700_000
    )


def test_税引前当期純利益は特別利益を足して特別損失を引く() -> None:
    assert (
        pretax_profit(
            ordinary=700_000,
            extraordinary_income=100_000,
            extraordinary_losses=300_000,
        )
        == 500_000
    )


def test_費用が大きければ利益はマイナスになる() -> None:
    assert operating_profit(gross=1_000_000, selling_expenses=1_000_001) == -1


def test_法人税等は税引前の利益に仮定した税率を掛ける() -> None:
    assert income_tax(pretax=500_000, tax_rate_percent=30) == 150_000


def test_法人税等の1円未満は切り捨てる() -> None:
    assert income_tax(pretax=100, tax_rate_percent=29) == 29
    assert income_tax(pretax=199, tax_rate_percent=30) == 59


def test_利益がないときの法人税等は0() -> None:
    assert income_tax(pretax=-500_000, tax_rate_percent=30) == 0
    assert income_tax(pretax=0, tax_rate_percent=100) == 0


@pytest.mark.parametrize("rate", [0, 100])
def test_税率は0と100を受け付ける(rate: int) -> None:
    assert income_tax(pretax=1_000, tax_rate_percent=rate) == 10 * rate


@pytest.mark.parametrize("rate", [-1, 101])
def test_範囲の外の税率は受け付けない(rate: int) -> None:
    with pytest.raises(ValueError, match="税率"):
        income_tax(pretax=1_000, tax_rate_percent=rate)


def test_当期純利益は税引前の利益から法人税等を引いた額() -> None:
    assert net_income(pretax=500_000, taxes=150_000) == 350_000


def test_売上高に対する利益の割合は小数になる() -> None:
    ratio = profit_to_sales_ratio(profit=800_000, sales=5_000_000)
    assert ratio == pytest.approx(0.16)


def test_売上高が1円でも割合を計算できる() -> None:
    assert profit_to_sales_ratio(profit=1, sales=1) == pytest.approx(1.0)


@pytest.mark.parametrize("sales", [0, -1])
def test_売上高が0以下なら割合は計算できない(sales: int) -> None:
    with pytest.raises(ValueError, match="売上高"):
        profit_to_sales_ratio(profit=100, sales=sales)
