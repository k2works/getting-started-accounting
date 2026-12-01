"""内部収益率の図。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter09.time_value import net_present_value
from lib.chapter10.appraisal import internal_rates

_MAX_RATE = 0.5


def plot_internal_rates(investment: int, first: int, second: int) -> Figure:
    """投資と 2 年分の現金の流れの、正味現在価値の曲線と内部収益率を描く。"""
    flows = [-investment, first, second]
    rates = np.linspace(0.0, _MAX_RATE, 101)
    shown = [r for r in internal_rates(flows) if -1e-9 <= r <= _MAX_RATE + 1e-9]
    fig, ax = plt.subplots()
    ax.plot(rates, [net_present_value(r, flows) for r in rates], label="NPV")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.plot(shown, [0] * len(shown), "o", label="IRR")
    ax.set_xlim(0, _MAX_RATE)
    ax.set_xlabel("Discount rate")
    ax.set_ylabel("Net present value (yen)")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title(f"NPV and IRR ({len(shown)} found)")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
