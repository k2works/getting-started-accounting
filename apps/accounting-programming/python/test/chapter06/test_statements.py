from dataclasses import FrozenInstanceError

import pytest

from lib.chapter01.balance_sheet import is_balanced
from lib.chapter06.statements import (
    FinancialStatements,
    JournalEntry,
    UnknownAccountError,
    build_statements,
    to_balances,
    total_by_type,
)

OPENING = [
    JournalEntry("現金", "資本金", 1_000_000),
]
PERIOD = [
    JournalEntry("現金", "借入金", 500_000),
    JournalEntry("備品", "現金", 400_000),
    JournalEntry("仕入", "買掛金", 600_000),
    JournalEntry("売掛金", "売上", 900_000),
    JournalEntry("現金", "売掛金", 500_000),
    JournalEntry("給料", "現金", 150_000),
    JournalEntry("支払利息", "現金", 10_000),
    JournalEntry("現金", "資本金", 200_000),
    JournalEntry("繰越利益剰余金", "現金", 30_000),
    # 決算整理: 期末の商品、減価償却、貸倒引当金
    JournalEntry("繰越商品", "仕入", 100_000),
    JournalEntry("減価償却費", "減価償却累計額", 80_000),
    JournalEntry("貸倒引当金繰入", "貸倒引当金", 8_000),
]


def test_仕訳は科目と金額を持つ() -> None:
    entry = JournalEntry("現金", "資本金", 100)
    assert (entry.debit, entry.credit, entry.amount) == ("現金", "資本金", 100)


def test_仕訳と財務諸表は作った後で書き換えられない() -> None:
    entry = JournalEntry("現金", "資本金", 100)
    with pytest.raises(FrozenInstanceError):
        entry.amount = 200  # type: ignore[misc]
    statements = build_statements([entry], [])
    with pytest.raises(FrozenInstanceError):
        statements.profit = 1  # type: ignore[misc]


@pytest.mark.parametrize(("debit", "credit"), [("現金", "雑"), ("雑", "現金")])
def test_登録していない勘定科目は受け付けない(debit: str, credit: str) -> None:
    with pytest.raises(UnknownAccountError, match="雑"):
        JournalEntry(debit, credit, 100)


def test_登録していない勘定科目のエラーはValueErrorでもある() -> None:
    assert issubclass(UnknownAccountError, ValueError)


def test_おかしな金額の仕訳は作るときに断る() -> None:
    with pytest.raises(ValueError, match="1 円以上"):
        JournalEntry("現金", "資本金", 0)


def test_仕訳から残高を作る() -> None:
    assert to_balances(OPENING) == {"現金": 1_000_000, "資本金": -1_000_000}


def test_種類ごとの合計はふだん増える側をプラスにする() -> None:
    balances = to_balances(PERIOD)
    assert total_by_type(balances, "収益") == 900_000
    assert total_by_type(balances, "負債") == 1_100_000


def test_一巡の結果から財務諸表を作る() -> None:
    assert build_statements(OPENING, PERIOD) == FinancialStatements(
        sales=900_000,
        cost_of_sales=500_000,
        gross=400_000,
        operating=162_000,
        profit=152_000,
        assets=2_422_000,
        liabilities=1_100_000,
        opening_net_assets=1_000_000,
        share_issue=200_000,
        dividends=30_000,
        net_assets=1_322_000,
    )


def test_株主資本等変動計算書の期末残高は貸借対照表の純資産と一致する() -> None:
    s = build_statements(OPENING, PERIOD)
    closing = s.opening_net_assets + s.share_issue + s.profit - s.dividends
    assert closing == s.net_assets
    assert is_balanced(s.assets, s.liabilities, closing)


def test_期中の取引がなければ期首のままになる() -> None:
    assert build_statements(OPENING, []) == FinancialStatements(
        sales=0,
        cost_of_sales=0,
        gross=0,
        operating=0,
        profit=0,
        assets=1_000_000,
        liabilities=0,
        opening_net_assets=1_000_000,
        share_issue=0,
        dividends=0,
        net_assets=1_000_000,
    )


def test_期首の仕訳に損益の科目があれば受け付けない() -> None:
    with pytest.raises(ValueError, match="期首"):
        build_statements([JournalEntry("現金", "売上", 100)], [])
