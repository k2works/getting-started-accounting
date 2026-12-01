import pandas as pd
import pytest

from lib.chapter17.consolidation import (
    combine,
    consolidate,
    goodwill,
    goodwill_amortization,
    is_controlled,
    non_controlling_interest,
    totals,
)


def _table(**amounts: int) -> pd.DataFrame:
    return pd.DataFrame(list(amounts.items()), columns=["account", "amount"])


PARENT = _table(
    cash=500,
    other_assets=1_500,
    investment_in_subsidiary=700,
    liabilities=900,
    capital=1_000,
    retained_earnings=800,
)
# 子会社の資産と負債は、時価に直した後の金額
SUBSIDIARY = _table(
    cash=200, other_assets=800, liabilities=300, capital=400, retained_earnings=300
)


def test_のれんは取得原価から持分の時価純資産を引く() -> None:
    assert goodwill(acquisition_cost=700, fair_net_assets=700) == 0
    assert goodwill(700, 700, ownership_percent=80) == 140


def test_取得原価が持分より小さければ負ののれん() -> None:
    assert goodwill(500, 700, 80) == -60


def test_のれんの償却は20年以内で定額() -> None:
    assert goodwill_amortization(140, years=20) == 7
    assert goodwill_amortization(140, years=1) == 140
    assert goodwill_amortization(100, years=3) == 33


@pytest.mark.parametrize("years", [0, 21])
def test_償却の年数が範囲の外なら受け付けない(years: int) -> None:
    with pytest.raises(ValueError, match="20 年"):
        goodwill_amortization(140, years)


def test_負ののれんは償却しない() -> None:
    with pytest.raises(ValueError, match="負ののれん"):
        goodwill_amortization(-1, 5)
    assert goodwill_amortization(0, 5) == 0


@pytest.mark.parametrize(("percent", "expected"), [(80, 140), (100, 0), (51, 343)])
def test_非支配株主持分は時価純資産のうち親会社でない分(
    percent: int, expected: int
) -> None:
    assert non_controlling_interest(700, percent) == expected


@pytest.mark.parametrize("percent", [0, 101])
def test_持分の割合が範囲の外なら受け付けない(percent: int) -> None:
    with pytest.raises(ValueError, match="持分"):
        non_controlling_interest(700, percent)
    with pytest.raises(ValueError, match="持分"):
        goodwill(700, 700, percent)


def test_持分1パーセントは受け付ける() -> None:
    assert non_controlling_interest(700, 1) == 693
    # 親会社の持分の 1 円未満は切り捨てる（999 の 80% は 799）
    others = non_controlling_interest(999, 80)
    assert others == 200
    assert isinstance(others, int)


@pytest.mark.parametrize(
    ("voting", "condition", "expected"),
    [
        (51, False, True),
        (50, False, False),
        (50, True, True),
        (40, True, True),
        (40, False, False),
        (39, True, False),
    ],
)
def test_支配しているかは議決権の割合と追加の要件で決める(
    voting: int, condition: bool, expected: bool
) -> None:
    assert is_controlled(voting, condition) is expected


def test_同じ科目は足し片方だけの科目も残す() -> None:
    combined = combine(PARENT, SUBSIDIARY)
    assert combined["cash"] == 700
    assert combined["investment_in_subsidiary"] == 700
    assert combined["liabilities"] == 1_200
    assert combined.dtype == "int64"


def test_連結は投資と子会社の純資産を消してのれんと非支配株主持分を足す() -> None:
    result = consolidate(PARENT, SUBSIDIARY, ownership_percent=80)
    assert result.to_dict() == {
        "cash": 700,
        "other_assets": 2_300,
        "goodwill": 140,
        "liabilities": 1_200,
        "capital": 1_000,
        "retained_earnings": 800,
        "non_controlling_interest": 140,
    }


def test_負ののれんは利益として利益剰余金に加える() -> None:
    parent = _table(
        cash=500,
        other_assets=1_700,
        investment_in_subsidiary=500,
        liabilities=900,
        capital=1_000,
        retained_earnings=800,
    )
    result = consolidate(parent, SUBSIDIARY, ownership_percent=80)
    assert result["goodwill"] == 0
    assert result["retained_earnings"] == 860


@pytest.mark.parametrize("percent", [51, 80, 100])
def test_連結した後も資産は負債と純資産の合計に一致する(percent: int) -> None:
    assets, claims = totals(consolidate(PARENT, SUBSIDIARY, percent))
    assert assets == claims


def test_合計は資産の側と負債と純資産の側に分ける() -> None:
    assert totals(combine(SUBSIDIARY, SUBSIDIARY)) == (2_000, 2_000)
