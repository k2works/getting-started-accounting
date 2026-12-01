"""損益計算書の利益を、上から順に求める。金額は円の整数。"""


def gross_profit(sales: int, cost_of_sales: int) -> int:
    """売上総利益 = 売上高 − 売上原価。"""
    return sales - cost_of_sales


def operating_profit(gross: int, selling_expenses: int) -> int:
    """営業利益 = 売上総利益 − 販売費及び一般管理費。"""
    return gross - selling_expenses


def ordinary_profit(
    operating: int, non_operating_income: int, non_operating_expenses: int
) -> int:
    """経常利益 = 営業利益 + 営業外収益 − 営業外費用。"""
    return operating + non_operating_income - non_operating_expenses


def pretax_profit(
    ordinary: int, extraordinary_income: int, extraordinary_losses: int
) -> int:
    """税引前当期純利益 = 経常利益 + 特別利益 − 特別損失。"""
    return ordinary + extraordinary_income - extraordinary_losses


def income_tax(pretax: int, tax_rate_percent: int) -> int:
    """仮定した税率（パーセント）の法人税等を返す。1 円未満は切り捨てる。

    実際の法人税は、会計の利益ではなく課税所得から計算する（第 16 章）。
    小数の掛け算は誤差が出るので、整数のまま計算する。
    """
    if not 0 <= tax_rate_percent <= 100:
        raise ValueError("税率は 0 以上 100 以下のパーセントで指定する")
    return max(pretax, 0) * tax_rate_percent // 100


def net_income(pretax: int, taxes: int) -> int:
    """当期純利益 = 税引前当期純利益 − 法人税等。"""
    return pretax - taxes


def profit_to_sales_ratio(profit: int, sales: int) -> float:
    """売上高に対する利益の割合（0.16 は 16%）を返す。"""
    if sales <= 0:
        raise ValueError("売上高は 1 円以上でなければならない")
    return profit / sales
