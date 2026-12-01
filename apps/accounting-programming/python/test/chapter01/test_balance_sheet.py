import pytest

from lib.chapter01.balance_sheet import is_balanced, is_insolvent, net_assets


def test_純資産は資産から負債を引いた額() -> None:
    assert net_assets(assets=1_000_000, liabilities=600_000) == 400_000


def test_負債が資産を超えると純資産はマイナスになる() -> None:
    assert net_assets(assets=500_000, liabilities=800_000) == -300_000


def test_負の金額は受け付けない() -> None:
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=-1, liabilities=0)
    with pytest.raises(ValueError, match="0 円以上"):
        net_assets(assets=0, liabilities=-1)


def test_資産が負債と純資産の合計に等しければ貸借は一致する() -> None:
    assert is_balanced(assets=1_000_000, liabilities=600_000, equity=400_000)


def test_1円でもずれると貸借は一致しない() -> None:
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=400_001)
    assert not is_balanced(assets=1_000_000, liabilities=600_000, equity=399_999)


def test_負債が資産を超えると債務超過() -> None:
    assert is_insolvent(assets=1_000_000, liabilities=1_000_001)


def test_資産と負債が同じ額なら債務超過ではない() -> None:
    assert not is_insolvent(assets=1_000_000, liabilities=1_000_000)
