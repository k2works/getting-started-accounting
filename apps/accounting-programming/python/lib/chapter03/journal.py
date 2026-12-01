"""仕訳を勘定に集計して、試算表を作る。金額は円の整数。"""

# 仕訳 1 件は、(借方の勘定科目, 貸方の勘定科目, 金額) の組
Entry = tuple[str, str, int]


def post_entries(entries: list[Entry]) -> dict[str, int]:
    """仕訳を勘定ごとに集計する。残高は、借方がプラス、貸方がマイナス。"""
    balances: dict[str, int] = {}
    for debit, credit, amount in entries:
        if amount <= 0:
            raise ValueError("仕訳の金額は 1 円以上でなければならない")
        if debit == credit:
            raise ValueError(f"借方と貸方が同じ勘定科目: {debit}")
        balances[debit] = balances.get(debit, 0) + amount
        balances[credit] = balances.get(credit, 0) - amount
    return balances


def trial_balance(balances: dict[str, int]) -> tuple[int, int]:
    """残高試算表の (借方の残高の合計, 貸方の残高の合計) を返す。"""
    debit = sum(value for value in balances.values() if value > 0)
    credit = -sum(value for value in balances.values() if value < 0)
    return debit, credit


def acquisition_cost(purchase_price: int, incidental_costs: int) -> int:
    """資産の取得原価 = 購入代価 + 付随費用。"""
    return purchase_price + incidental_costs


def disposal_gain(proceeds: int, book_value: int) -> int:
    """売却損益 = 売却価額 − 帳簿価額。プラスは売却益、マイナスは売却損。"""
    return proceeds - book_value
