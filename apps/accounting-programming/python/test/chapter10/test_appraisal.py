import pytest

from lib.chapter09.time_value import net_present_value
from lib.chapter10.appraisal import (
    accounting_rate_of_return,
    after_tax_sale_proceeds,
    fcf_from_operating_profit,
    internal_rate_of_return,
    internal_rates,
    payback_period,
    profitability_index,
    tax_amount,
    working_capital,
)

# 割引率を変えると、正味現在価値が 0 になる点が 2 つある
TWO_ROOTS = [-1_000, 2_300, -1_320]
# 正味現在価値が、どの割引率でも 0 にならない
NO_ROOT = [-1_000, 3_000, -2_500]


def test_内部収益率では正味現在価値が0になる() -> None:
    rate = internal_rate_of_return([-1_000, 600, 600])
    assert rate == pytest.approx(0.1306623863)
    assert net_present_value(rate, [-1_000, 600, 600]) == pytest.approx(0.0, abs=1e-6)


def test_内部収益率が2つあればすべて返す() -> None:
    assert internal_rates(TWO_ROOTS) == pytest.approx([0.10, 0.20])


def test_内部収益率がなければ空() -> None:
    assert internal_rates(NO_ROOT) == []


def test_隣り合う刻みに解が2つあっても両方を見つける() -> None:
    # 解は約 10.04% と 10.16%。0.1% の刻みの、隣り合う 2 つの区間に 1 つずつある
    flows = [824_946, -1_816_531, 1_000_000]
    assert internal_rates(flows) == pytest.approx([0.1004, 0.1016], abs=1e-4)


@pytest.mark.parametrize("flows", [[], [100, 200], [-100, -200], [0, 0]])
def test_符号が変わらない現金の流れには内部収益率がない(flows: list[int]) -> None:
    assert internal_rates(flows) == []


@pytest.mark.parametrize(
    ("flows", "expected"),
    [([-100, 10], -0.9), ([-100, 100], 0.0), ([-100, 1_100], 10.0)],
)
def test_探す範囲の両端と0の内部収益率も見つける(
    flows: list[int], expected: float
) -> None:
    assert internal_rates(flows) == pytest.approx([expected])


@pytest.mark.parametrize("flows", [[-100, 9], [-100, 1_101]])
def test_探す範囲の外の内部収益率は返さない(flows: list[int]) -> None:
    assert internal_rates(flows) == []


@pytest.mark.parametrize(("flows", "count"), [(TWO_ROOTS, 2), (NO_ROOT, 0)])
def test_内部収益率が1つに決まらなければエラーにする(
    flows: list[int], count: int
) -> None:
    with pytest.raises(ValueError, match=f"{count} 個"):
        internal_rate_of_return(flows)


def test_規模の違う投資では内部収益率と正味現在価値の順位が入れ替わる() -> None:
    small, large = [-100, 150], [-1_000, 1_300]
    assert internal_rate_of_return(small) > internal_rate_of_return(large)
    assert net_present_value(0.10, small) < net_present_value(0.10, large)


def test_回収期間は累計が0になるまでの年数() -> None:
    assert payback_period([-1_000, 500, 500, 500]) == pytest.approx(2.0)


def test_年の途中の回収は1年の受け取りを均等とみなして按分する() -> None:
    assert payback_period([-1_000, 400, 400, 400]) == pytest.approx(2.5)


def test_回収できなければNone() -> None:
    assert payback_period([-1_000, 400, 400]) is None


def test_回収したあとの受け取りは回収期間を変えない() -> None:
    assert payback_period([-100, 100, 0]) == payback_period([-100, 100, 9_999])


@pytest.mark.parametrize("flows", [[], [0, 100], [100, 100]])
def test_最初が支出でなければ回収期間は計算できない(flows: list[int]) -> None:
    with pytest.raises(ValueError, match="投資"):
        payback_period(flows)


def test_会計上の投資利益率は平均の利益を投資額で割る() -> None:
    assert accounting_rate_of_return([100, 200, 300], investment=1_000) == (
        pytest.approx(0.2)
    )


@pytest.mark.parametrize(("profits", "investment"), [([], 100), ([1], 0), ([1], -1)])
def test_利益がないか投資額が0以下なら投資利益率は計算できない(
    profits: list[int], investment: int
) -> None:
    with pytest.raises(ValueError):
        accounting_rate_of_return(profits, investment)


def test_投資額1円と利益1件でも投資利益率を計算できる() -> None:
    assert accounting_rate_of_return([1], 1) == pytest.approx(1.0)


def test_投資額も利益と同じく小数を受け付ける() -> None:
    assert accounting_rate_of_return([100.5, 200.5], investment=1_000.5) == (
        pytest.approx(150.5 / 1_000.5)
    )


def test_収益性指数は受け取りの現在価値を投資額で割る() -> None:
    assert profitability_index(0.25, [-1_000, 1_000, 1_000]) == pytest.approx(1.44)


def test_収益性指数が1なら正味現在価値は0() -> None:
    assert profitability_index(0.10, [-1_000, 1_100]) == pytest.approx(1.0)


@pytest.mark.parametrize("flows", [[], [0, 100]])
def test_最初が支出でなければ収益性指数は計算できない(flows: list[int]) -> None:
    with pytest.raises(ValueError, match="投資"):
        profitability_index(0.1, flows)


def test_運転資本は売上債権と棚卸資産の合計から仕入債務を引く() -> None:
    assert working_capital(receivables=500, inventory=300, payables=200) == 600


def test_営業利益から求めるフリーキャッシュフロー() -> None:
    assert (
        fcf_from_operating_profit(
            operating_profit=1_000,
            tax_rate_percent=30,
            depreciation=200,
            working_capital_increase=100,
            capital_expenditure=350,
        )
        == 450
    )


def test_運転資本が減ればフリーキャッシュフローは増える() -> None:
    assert fcf_from_operating_profit(1_000, 30, 0, -100, 0) == 800


def test_税額は金額に税率を掛けて1円未満を切り捨てる() -> None:
    assert tax_amount(amount=200, tax_rate_percent=30) == 60
    assert tax_amount(amount=99, tax_rate_percent=30) == 29


def test_金額がマイナスでも切り捨ては0の方向にする() -> None:
    assert tax_amount(amount=-99, tax_rate_percent=30) == -29
    assert tax_amount(amount=-1, tax_rate_percent=30) == 0


def test_売却損が1円でも手取りが売却価格を上回らない() -> None:
    assert (
        after_tax_sale_proceeds(price=999, book_value=1_000, tax_rate_percent=30) == 999
    )


def test_営業利益がマイナスで端数が出ても税金は0の方向に切り捨てる() -> None:
    assert fcf_from_operating_profit(-1, 30, 0, 0, 0) == -1


def test_帳簿価額より安く売ると損失の節税分だけ手取りが増える() -> None:
    assert (
        after_tax_sale_proceeds(price=600, book_value=1_000, tax_rate_percent=30) == 720
    )


def test_帳簿価額より高く売ると利益の税金だけ手取りが減る() -> None:
    assert after_tax_sale_proceeds(1_500, 1_000, 30) == 1_350


@pytest.mark.parametrize("rate", [0, 100])
def test_税率の両端は受け付ける(rate: int) -> None:
    assert tax_amount(1_000, rate) == 10 * rate


@pytest.mark.parametrize("rate", [-1, 101])
def test_範囲の外の税率の計算は受け付けない(rate: int) -> None:
    with pytest.raises(ValueError, match="税率"):
        tax_amount(1_000, rate)


def test_支払いが何年も先に始まっても偽の内部収益率を返さない() -> None:
    # 高い割引率では現在価値の全体がとても小さくなるが、0 ではない
    flows = [0] * 12 + [-100, 150]
    assert internal_rates(flows) == pytest.approx([0.5])
