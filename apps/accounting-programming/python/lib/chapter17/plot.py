"""のれんと非支配株主持分の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter17.consolidation import goodwill, non_controlling_interest

# 図で使う、子会社の時価の純資産
_FAIR_NET_ASSETS = 700


def plot_goodwill(acquisition_cost: int, ownership_percent: int) -> Figure:
    """親会社の持分の純資産、のれん、非支配株主持分を描く。"""
    others = non_controlling_interest(_FAIR_NET_ASSETS, ownership_percent)
    values = [
        _FAIR_NET_ASSETS - others,
        goodwill(acquisition_cost, _FAIR_NET_ASSETS, ownership_percent),
        others,
    ]
    fig, ax = plt.subplots()
    ax.bar(
        ["Parent share", "Goodwill", "Non-controlling\ninterest"],
        values,
        color=["tab:blue", "tab:orange", "tab:green"],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.set_ylabel("Yen")
    ax.set_title(f"Fair net assets of subsidiary: {_FAIR_NET_ASSETS}")
    fig.tight_layout()
    plt.close(fig)
    return fig
