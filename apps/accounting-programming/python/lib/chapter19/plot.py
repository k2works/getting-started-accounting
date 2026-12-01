"""配当割引モデルの図。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter19.valuation import perpetuity_value

_MAX_GROWTH = 0.10
# 曲線は、株主資本コストより少し下の成長率で打ち切る（近づくと値が非常に大きくなる）
_MARGIN = 0.005


def plot_dividend_discount(
    next_dividend: int, cost_of_equity: float, growth: float
) -> Figure:
    """成長率を変えた理論株価の曲線と、選んだ成長率の点を描く。"""
    right = min(_MAX_GROWTH, cost_of_equity - _MARGIN)
    growths = np.linspace(0.0, right, 50)
    fig, ax = plt.subplots()
    ax.plot(
        growths,
        [perpetuity_value(next_dividend, cost_of_equity, g) for g in growths],
        label="Price",
    )
    try:
        price = perpetuity_value(next_dividend, cost_of_equity, growth)
    except ValueError:
        # 割引率が成長率以下の組合せは、値が決まらない
        ax.set_title("Not defined: growth >= cost of equity")
    else:
        ax.plot([growth], [price], "o", color="black", label="Selected growth")
        ax.set_title(f"Price: {price:,.0f}")
    ax.set_xlim(0, _MAX_GROWTH)
    ax.set_xlabel("Dividend growth rate")
    ax.set_ylabel("Theoretical share price (yen)")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
