"""剰余金の配当と準備金の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter05.inventory import legal_reserve_amount, reserve_shortfall


def plot_legal_reserve(dividend: int, capital: int, reserves: int) -> Figure:
    """配当の 10 分の 1、準備金の不足額、積立額を並べて描く。"""
    values = [
        dividend // 10,
        reserve_shortfall(capital, reserves),
        legal_reserve_amount(dividend, capital, reserves),
    ]
    fig, ax = plt.subplots()
    ax.bar(
        ["Dividend / 10", "Shortfall", "Transfer"],
        values,
        color=["tab:blue", "tab:orange", "tab:green"],
    )
    ax.set_ylim(0, max(values) * 1.15 or 1)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Yen")
    ax.set_title("Transfer to legal reserve")
    fig.tight_layout()
    plt.close(fig)
    return fig
