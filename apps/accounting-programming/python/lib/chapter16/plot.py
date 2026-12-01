"""税効果会計の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter02.income_statement import income_tax
from lib.chapter16.tax import deferred_tax, tax_expense, taxable_income

_PROFIT = 1_000


def plot_tax_effect(
    temporary_difference: int, permanent_difference: int, tax_rate_percent: int
) -> Figure:
    """会計の利益 1,000 に、損金不算入の費用がある場合の税金を描く。"""
    taxable = taxable_income(
        _PROFIT,
        nondeductible_expenses=temporary_difference + permanent_difference,
    )
    current = income_tax(taxable, tax_rate_percent)
    closing = deferred_tax(temporary_difference, tax_rate_percent)
    adjustment, total = tax_expense(current, 0, closing)
    fig, ax = plt.subplots()
    ax.bar(
        ["Current tax", "Deferred\nadjustment", "Tax expense", "Profit x rate"],
        [current, adjustment, total, income_tax(_PROFIT, tax_rate_percent)],
        color=["tab:blue", "tab:orange", "tab:green", "tab:gray"],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("Yen")
    ax.set_title("Tax effect accounting")
    fig.tight_layout()
    plt.close(fig)
    return fig
