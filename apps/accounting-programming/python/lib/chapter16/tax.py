"""課税所得と税効果会計の、学習用の簡略な計算。税率は仮定した値（パーセント）。"""

from lib.chapter10.appraisal import tax_shield


def taxable_income(
    accounting_profit: int,
    nondeductible_expenses: int = 0,
    taxable_only_revenue: int = 0,
    deductible_only_expenses: int = 0,
    nontaxable_revenue: int = 0,
) -> int:
    """会計の利益に、4 つの調整をして課税所得を求める。

    損金不算入と益金算入は足し、損金算入と益金不算入は引く。
    """
    additions = (nondeductible_expenses, taxable_only_revenue)
    deductions = (deductible_only_expenses, nontaxable_revenue)
    if min(*additions, *deductions) < 0:
        raise ValueError("調整の金額は 0 以上で指定する")
    return accounting_profit + sum(additions) - sum(deductions)


def deferred_tax(temporary_difference: int, tax_rate_percent: int) -> int:
    """一時差異に税率を掛ける。プラスは繰延税金資産、マイナスは繰延税金負債。

    1 円未満は、金額の小さい側に切り捨てる。
    """
    amount = tax_shield(abs(temporary_difference), tax_rate_percent)
    return amount if temporary_difference >= 0 else -amount


def tax_expense(
    current_tax: int, opening_deferred: int, closing_deferred: int
) -> tuple[int, int]:
    """(法人税等調整額, 税金費用の合計) を返す。

    deferred は、繰延税金資産から繰延税金負債を引いた残高。
    """
    adjustment = opening_deferred - closing_deferred
    return adjustment, current_tax + adjustment
