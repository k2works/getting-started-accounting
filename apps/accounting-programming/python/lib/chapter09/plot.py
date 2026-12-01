"""割引率と正味現在価値の図。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter09.time_value import net_present_value

_YEARS = 5
_MAX_RATE = 0.30


def plot_npv_profile(investment: int, annual_cash_flow: int, rate: float) -> Figure:
    """投資して 5 年間、毎年同じ額を受け取るときの、正味現在価値の曲線を描く。"""
    flows = [-investment] + [annual_cash_flow] * _YEARS
    rates = np.linspace(0.0, _MAX_RATE, 61)
    fig, ax = plt.subplots()
    ax.plot(rates, [net_present_value(r, flows) for r in rates], label="NPV")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.plot([rate], [net_present_value(rate, flows)], "o", label="Selected rate")
    ax.set_xlim(0, _MAX_RATE)
    ax.set_xlabel("Discount rate")
    ax.set_ylabel("Net present value (yen)")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title("NPV over 5 years")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
