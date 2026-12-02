import pytest

from lib.chapter11.cash_flow import load_company
from lib.chapter19.valuation import (
    after_tax_cost_of_debt,
    company_wacc,
    dcf_value,
    mm_cost_of_equity,
    mm_value,
    perpetuity_value,
    price_per_share,
    sustainable_growth,
    wacc,
)


def test_負債コストは支払利息の節税の分だけ下がる() -> None:
    assert after_tax_cost_of_debt(0.03, tax_rate=0.30) == pytest.approx(0.021)
    assert after_tax_cost_of_debt(0.03, tax_rate=0.0) == pytest.approx(0.03)


@pytest.mark.parametrize("rate", [-0.01, 1.01])
def test_範囲の外の税率の資本コストは受け付けない(rate: float) -> None:
    with pytest.raises(ValueError, match="税率"):
        after_tax_cost_of_debt(0.03, rate)


def test_税率1も受け付ける() -> None:
    assert after_tax_cost_of_debt(0.03, 1.0) == pytest.approx(0.0)


def test_WACCは時価の割合で加重平均する() -> None:
    result = wacc(600, 400, cost_of_equity=0.10, cost_of_debt=0.03, tax_rate=0.30)
    assert result == pytest.approx(0.6 * 0.10 + 0.4 * 0.021)


@pytest.mark.parametrize(("equity", "debt"), [(100, 0), (0, 100), (1, 0)])
def test_負債だけでも株主資本だけでもWACCを計算できる(equity: int, debt: int) -> None:
    result = wacc(equity, debt, 0.10, 0.03, 0.30)
    assert result == pytest.approx(0.10 if equity else 0.021)


@pytest.mark.parametrize(("equity", "debt"), [(0, 0), (-1, 10), (10, -1)])
def test_資本がないか負ならWACCは計算できない(equity: int, debt: int) -> None:
    with pytest.raises(ValueError, match="資本"):
        wacc(equity, debt, 0.10, 0.03, 0.30)


def test_サステナブル成長率はROEに内部留保率を掛ける() -> None:
    assert sustainable_growth(roe=0.12, payout_ratio=0.25) == pytest.approx(0.09)
    assert sustainable_growth(0.12, 0.0) == pytest.approx(0.12)
    assert sustainable_growth(0.12, 1.0) == pytest.approx(0.0)


@pytest.mark.parametrize("payout", [-0.1, 1.1])
def test_配当性向が範囲の外なら受け付けない(payout: float) -> None:
    with pytest.raises(ValueError, match="配当性向"):
        sustainable_growth(0.1, payout)


def test_永久に続く一定の現金の価値は割引率で割る() -> None:
    assert perpetuity_value(100, rate=0.05) == pytest.approx(2_000)


def test_一定の率で成長するなら割引率と成長率の差で割る() -> None:
    assert perpetuity_value(50, rate=0.08, growth=0.03) == pytest.approx(1_000)


def test_マイナスの成長率も計算できる() -> None:
    assert perpetuity_value(50, rate=0.03, growth=-0.02) == pytest.approx(1_000)


@pytest.mark.parametrize(
    ("rate", "growth"), [(0.05, 0.05), (0.05, 0.06), (0.1 + 0.2, 0.3), (0.0, -0.02)]
)
def test_割引率が成長率以下なら価値は決まらない(rate: float, growth: float) -> None:
    with pytest.raises(ValueError, match="割引率"):
        perpetuity_value(100, rate, growth)


def test_DCFは予測の期間と継続価値を現在価値にして足す() -> None:
    # 2 年分の予測 100、110。3 年目以降は 110 × 1.02 が 2% で成長する
    value = dcf_value([100, 110], rate=0.10, terminal_growth=0.02)
    terminal = 110 * 1.02 / (0.10 - 0.02)
    assert value == pytest.approx(100 / 1.1 + (110 + terminal) / 1.1**2)


def test_成長が一定なら予測の年数を変えてもDCFの価値は同じ() -> None:
    one = dcf_value([100], 0.10, 0.03)
    three = dcf_value([100, 103, 106.09], 0.10, 0.03)
    assert one == pytest.approx(three)
    assert one == pytest.approx(perpetuity_value(100, 0.10, 0.03))


def test_予測がなければDCFは計算できない() -> None:
    with pytest.raises(ValueError, match="予測"):
        dcf_value([], 0.10, 0.02)


def test_理論株価は企業価値から負債を引いて株数で割る() -> None:
    assert price_per_share(1_000, debt_value=400, shares=3) == pytest.approx(200)
    assert price_per_share(1_000, debt_value=400, shares=1) == pytest.approx(600)


@pytest.mark.parametrize("shares", [0, -1])
def test_株数が0以下なら株価は計算できない(shares: int) -> None:
    with pytest.raises(ValueError, match="株数"):
        price_per_share(1_000, 0, shares)


def test_MM理論で税がなければ負債は企業価値を変えない() -> None:
    assert mm_value(unlevered_value=1_000, debt=400) == pytest.approx(1_000)


def test_MM理論で法人税があれば負債と税率の積だけ価値が増える() -> None:
    assert mm_value(1_000, 400, tax_rate=0.30) == pytest.approx(1_120)


def test_負債が増えると株主資本コストは上がる() -> None:
    assert mm_cost_of_equity(0.08, 0.03, 400, 600) == pytest.approx(
        0.08 + 0.05 * 400 / 600
    )
    assert mm_cost_of_equity(0.08, 0.03, 0, 600) == pytest.approx(0.08)
    assert mm_cost_of_equity(0.08, 0.03, 0, 1) == pytest.approx(0.08)


def test_株主資本が0以下なら株主資本コストは計算できない() -> None:
    with pytest.raises(ValueError, match="株主資本"):
        mm_cost_of_equity(0.08, 0.03, 400, 0)


@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_範囲の外の税率のMM理論は受け付けない(rate: float) -> None:
    with pytest.raises(ValueError, match="税率"):
        mm_value(1_000, 400, tax_rate=rate)
    with pytest.raises(ValueError, match="税率"):
        mm_cost_of_equity(0.08, 0.03, 400, 600, tax_rate=rate)


@pytest.mark.parametrize(("debt", "tax_rate"), [(0, 0.3), (400, 0.0), (400, 0.3)])
def test_MM理論とWACCは同じ企業価値になる(debt: int, tax_rate: float) -> None:
    # 負債も営業利益も、永久に一定と仮定する
    operating_profit, unlevered_cost, debt_cost = 100, 0.08, 0.03
    free_cash_flow_forever = operating_profit * (1 - tax_rate)
    unlevered = perpetuity_value(free_cash_flow_forever, unlevered_cost)
    levered = mm_value(unlevered, debt, tax_rate)
    equity = levered - debt
    equity_cost = mm_cost_of_equity(unlevered_cost, debt_cost, debt, equity, tax_rate)
    average = wacc(equity, debt, equity_cost, debt_cost, tax_rate)
    assert perpetuity_value(free_cash_flow_forever, average) == pytest.approx(levered)


def test_架空の会社のWACCは株式の時価と借入金から求める() -> None:
    result = company_wacc(load_company(), "FY3", cost_of_equity=0.08, tax_rate=0.30)
    market_equity = 1_650 * 44
    debt = 9_500 + 24_000
    debt_cost = 1_100 / debt
    assert result == pytest.approx(wacc(market_equity, debt, 0.08, debt_cost, 0.30))


def test_借入金がない会社の負債の利子率は求められない() -> None:
    data = load_company()
    data.loc[["short_term_loans", "long_term_loans"], "FY3"] = 0
    with pytest.raises(ValueError, match="借入金"):
        company_wacc(data, "FY3", cost_of_equity=0.08, tax_rate=0.30)
