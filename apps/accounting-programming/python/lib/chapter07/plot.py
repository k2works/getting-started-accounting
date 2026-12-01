"""損益分岐点の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter07.cvp import break_even_sales


def plot_break_even(
    fixed_costs: int, variable_ratio_percent: int, sales: int
) -> Figure:
    """売上高の線と総費用の線を描き、交わる点（損益分岐点）に印を付ける。"""
    break_even = break_even_sales(fixed_costs, variable_ratio_percent)
    right = max(sales, break_even) * 6 // 5 or 1
    cost_at_right = fixed_costs + right * variable_ratio_percent / 100
    fig, ax = plt.subplots()
    ax.plot([0, right], [0, right], label="Sales")
    ax.plot([0, right], [fixed_costs, cost_at_right], label="Total cost")
    ax.plot([0, right], [fixed_costs, fixed_costs], linestyle=":", label="Fixed cost")
    ax.plot([break_even], [break_even], "o", color="black", label="Break-even")
    ax.plot([sales, sales], [0, right], linestyle="--", label="Actual sales")
    ax.set_xlim(0, right)
    ax.set_ylim(0, right)
    ax.set_xlabel("Sales (yen)")
    ax.set_ylabel("Yen")
    ax.xaxis.set_major_formatter("{x:,.0f}")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.tick_params(axis="x", labelrotation=30)
    ax.set_title("Break-even chart")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
