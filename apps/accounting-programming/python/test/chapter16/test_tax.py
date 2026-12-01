import pytest

from lib.chapter02.income_statement import income_tax
from lib.chapter16.tax import (
    deferred_tax,
    tax_expense,
    taxable_income,
)


def test_課税所得は会計の利益に4つの調整をする() -> None:
    assert (
        taxable_income(
            accounting_profit=1_000,
            nondeductible_expenses=300,
            taxable_only_revenue=40,
            deductible_only_expenses=50,
            nontaxable_revenue=20,
        )
        == 1_270
    )


def test_調整がなければ会計の利益のまま() -> None:
    assert taxable_income(1_000) == 1_000


def test_調整の金額は0以上で指定する() -> None:
    with pytest.raises(ValueError, match="調整"):
        taxable_income(1_000, nontaxable_revenue=-1)


@pytest.mark.parametrize(("difference", "expected"), [(200, 60), (-200, -60), (0, 0)])
def test_繰延税金は一時差異に税率を掛ける(difference: int, expected: int) -> None:
    assert deferred_tax(difference, tax_rate_percent=30) == expected


@pytest.mark.parametrize("difference", [199, -199])
def test_繰延税金の端数は金額の小さい側に切り捨てる(difference: int) -> None:
    assert abs(deferred_tax(difference, 30)) == 59


def test_繰延税金資産が増えれば法人税等調整額はマイナス() -> None:
    assert tax_expense(current_tax=390, opening_deferred=0, closing_deferred=60) == (
        -60,
        330,
    )


def test_繰延税金資産が取り崩されれば法人税等調整額はプラス() -> None:
    assert tax_expense(current_tax=240, opening_deferred=60, closing_deferred=0) == (
        60,
        300,
    )


def test_税効果会計の後に残る税負担のずれは永久差異の分() -> None:
    # 会計の利益 1,000。引当金 200 は一時差異、交際費 100 は永久差異
    current = income_tax(taxable_income(1_000, nondeductible_expenses=300), 30)
    _, total = tax_expense(current, 0, deferred_tax(200, 30))
    assert current == 390
    assert total == (1_000 + 100) * 30 // 100
