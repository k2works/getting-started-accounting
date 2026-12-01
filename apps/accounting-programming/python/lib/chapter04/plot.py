"""帳簿価額の推移の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter04.adjustments import (
    declining_book_values,
    straight_line_book_values,
)


def plot_book_values(cost: int, years: int) -> Figure:
    """定額法と定率法の帳簿価額の推移を描く。

    定率法の償却率は「2 ÷ 耐用年数」と仮定する。税法の保証率などは扱わないので、
    定率法の帳簿価額は、最後の年にも 0 にならないことがある。
    """
    x = list(range(years + 1))
    fig, ax = plt.subplots()
    ax.plot(
        x, straight_line_book_values(cost, years), marker="o", label="Straight-line"
    )
    ax.plot(
        x,
        declining_book_values(cost, 2000 // years, years),
        marker="s",
        linestyle="--",
        label="Declining-balance",
    )
    ax.set_xlabel("Years")
    ax.set_ylabel("Book value (yen)")
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title("Depreciation")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
