import pytest

from lib.chapter03.journal import (
    acquisition_cost,
    disposal_gain,
    post_entries,
    trial_balance,
)


def test_借方は残高を増やし貸方は残高を減らす() -> None:
    assert post_entries([("現金", "資本金", 500_000)]) == {
        "現金": 500_000,
        "資本金": -500_000,
    }


def test_同じ勘定科目は合計する() -> None:
    entries = [
        ("現金", "資本金", 500_000),
        ("仕入", "現金", 200_000),
    ]
    assert post_entries(entries) == {
        "現金": 300_000,
        "資本金": -500_000,
        "仕入": 200_000,
    }


def test_仕訳がなければ残高もない() -> None:
    assert post_entries([]) == {}


def test_返品は逆の仕訳で取り消す() -> None:
    entries = [
        ("仕入", "買掛金", 300_000),
        ("買掛金", "仕入", 50_000),
    ]
    assert post_entries(entries) == {"仕入": 250_000, "買掛金": -250_000}


@pytest.mark.parametrize("amount", [0, -1])
def test_金額が0以下の仕訳は受け付けない(amount: int) -> None:
    with pytest.raises(ValueError, match="1 円以上"):
        post_entries([("現金", "資本金", amount)])


def test_金額が1円の仕訳は受け付ける() -> None:
    assert post_entries([("現金", "資本金", 1)])["現金"] == 1


def test_借方と貸方が同じ勘定科目の仕訳は受け付けない() -> None:
    with pytest.raises(ValueError, match="同じ勘定科目"):
        post_entries([("現金", "現金", 100)])


def test_試算表は借方の残高の合計と貸方の残高の合計を返す() -> None:
    balances = {"現金": 300_000, "仕入": 200_000, "資本金": -500_000}
    assert trial_balance(balances) == (500_000, 500_000)


def test_1円の残高も試算表の合計に含める() -> None:
    assert trial_balance({"現金": 1, "資本金": -1}) == (1, 1)


def test_残高の入力が誤っていると試算表の左右は一致しない() -> None:
    balances = {"現金": 300_000, "資本金": -500_000}
    assert trial_balance(balances) == (300_000, 500_000)


def test_取得原価は購入代価に付随費用を足した額() -> None:
    assert acquisition_cost(purchase_price=1_000_000, incidental_costs=30_000) == (
        1_030_000
    )


def test_帳簿価額より高く売れば売却益になる() -> None:
    assert disposal_gain(proceeds=1_100_000, book_value=1_030_000) == 70_000


def test_帳簿価額より安く売れば売却損でマイナスになる() -> None:
    assert disposal_gain(proceeds=1_000_000, book_value=1_030_000) == -30_000
