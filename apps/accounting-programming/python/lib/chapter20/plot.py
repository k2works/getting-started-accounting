"""オプションの満期の損益図。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter20.derivatives import option_profit

_SPOTS = np.arange(50, 251)


def plot_option_profit(strike: int, premium: int) -> Figure:
    """コールの買い手と売り手、プットの買い手の、満期の損益を描く。"""
    fig, ax = plt.subplots()
    for label, kind, side, style in [
        ("Call buyer", "call", "buy", "-"),
        ("Put buyer", "put", "buy", "--"),
        ("Call seller", "call", "sell", ":"),
    ]:
        profit = option_profit(kind, side, _SPOTS, strike, premium)
        ax.plot(_SPOTS, profit, linestyle=style, label=label)
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(strike, color="gray", linewidth=0.8)
    ax.set_xlim(50, 250)
    ax.set_xlabel("Price at maturity")
    ax.set_ylabel("Profit or loss per unit")
    ax.set_title(f"Strike {strike}, premium {premium}")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
