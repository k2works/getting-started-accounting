"""仕訳から、損益計算書・貸借対照表・株主資本等変動計算書の金額を作る。"""

from dataclasses import dataclass

from lib.chapter02.income_statement import (
    gross_profit,
    operating_profit,
    ordinary_profit,
)
from lib.chapter03.journal import post_entries

# この章で使う勘定科目と、その種類。減価償却累計額と貸倒引当金は、資産を減らす科目
ACCOUNT_TYPES = {
    "現金": "資産",
    "売掛金": "資産",
    "繰越商品": "資産",
    "備品": "資産",
    "減価償却累計額": "資産",
    "貸倒引当金": "資産",
    "買掛金": "負債",
    "借入金": "負債",
    "資本金": "純資産",
    "繰越利益剰余金": "純資産",
    "売上": "収益",
    "仕入": "費用",
    "給料": "費用",
    "減価償却費": "費用",
    "貸倒引当金繰入": "費用",
    "支払利息": "費用",
}
# ふだん借方が増える種類
DEBIT_TYPES = ("資産", "費用")
PROFIT_AND_LOSS_TYPES = ("収益", "費用")


class UnknownAccountError(ValueError):
    """登録していない勘定科目。"""


@dataclass(frozen=True)
class JournalEntry:
    """仕訳 1 件。作るときに、勘定科目と金額を確かめる。"""

    debit: str
    credit: str
    amount: int

    def __post_init__(self) -> None:
        for account in (self.debit, self.credit):
            if account not in ACCOUNT_TYPES:
                raise UnknownAccountError(f"登録していない勘定科目: {account}")
        post_entries([(self.debit, self.credit, self.amount)])


@dataclass(frozen=True)
class FinancialStatements:
    """3 つの財務諸表の主な金額。"""

    sales: int
    cost_of_sales: int
    gross: int
    operating: int
    profit: int
    assets: int
    liabilities: int
    opening_net_assets: int
    share_issue: int
    dividends: int
    net_assets: int


def to_balances(entries: list[JournalEntry]) -> dict[str, int]:
    """仕訳を勘定ごとに集計する（借方がプラス）。"""
    return post_entries([(e.debit, e.credit, e.amount) for e in entries])


def total_by_type(balances: dict[str, int], account_type: str) -> int:
    """種類ごとの残高の合計を、ふだん増える側をプラスにして返す。"""
    total = sum(
        value
        for account, value in balances.items()
        if ACCOUNT_TYPES[account] == account_type
    )
    return total if account_type in DEBIT_TYPES else -total


def build_statements(
    opening: list[JournalEntry], period: list[JournalEntry]
) -> FinancialStatements:
    """期首の残高の仕訳と、期中・決算整理の仕訳から、財務諸表を作る。

    税金は扱わないので、profit は経常利益であり、当期純利益でもある。
    繰越利益剰余金への仕訳は、配当だけとする。
    """
    start = to_balances(opening)
    if any(ACCOUNT_TYPES[a] in PROFIT_AND_LOSS_TYPES for a in start):
        raise ValueError("期首の仕訳に、収益や費用の科目は使えない")
    moves = to_balances(period)
    closing = to_balances(opening + period)

    sales = total_by_type(moves, "収益")
    cost_of_sales = moves.get("仕入", 0)
    gross = gross_profit(sales, cost_of_sales)
    interest = moves.get("支払利息", 0)
    expenses = total_by_type(moves, "費用")
    operating = operating_profit(gross, expenses - cost_of_sales - interest)
    return FinancialStatements(
        sales=sales,
        cost_of_sales=cost_of_sales,
        gross=gross,
        operating=operating,
        profit=ordinary_profit(operating, 0, interest),
        assets=total_by_type(closing, "資産"),
        liabilities=total_by_type(closing, "負債"),
        opening_net_assets=total_by_type(start, "純資産"),
        share_issue=-moves.get("資本金", 0),
        dividends=moves.get("繰越利益剰余金", 0),
        net_assets=total_by_type(closing, "資産") - total_by_type(closing, "負債"),
    )
