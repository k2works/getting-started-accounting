"""損益計算書の利益の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter02.income_statement import (
    gross_profit,
    operating_profit,
    ordinary_profit,
)


def plot_profits(
    sales: int,
    cost_of_sales: int,
    selling_expenses: int,
    non_operating_expenses: int,
) -> Figure:
    """売上高から経常利益までを棒で描く（営業外収益は 0 とする）。"""
    gross = gross_profit(sales, cost_of_sales)
    operating = operating_profit(gross, selling_expenses)
    ordinary = ordinary_profit(operating, 0, non_operating_expenses)
    fig, ax = plt.subplots()
    ax.bar(
        ["Sales", "Gross", "Operating", "Ordinary"],
        [sales, gross, operating, ordinary],
        color=["tab:gray", "tab:blue", "tab:green", "tab:orange"],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Yen")
    ax.set_title("Profits on the income statement")
    fig.tight_layout()
    plt.close(fig)
    return fig
