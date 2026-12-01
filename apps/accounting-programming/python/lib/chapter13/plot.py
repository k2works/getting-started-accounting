"""短期の支払能力の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure


def plot_liquidity(
    cash: int, receivables: int, inventories: int, current_liabilities: int
) -> Figure:
    """流動比率と当座比率を棒にして、1（100%）の線を引く。"""
    if current_liabilities > 0:
        current = (cash + receivables + inventories) / current_liabilities
        quick = (cash + receivables) / current_liabilities
        title = "Liquidity"
    else:
        current, quick = 0.0, 0.0
        title = "Not defined: no current liabilities"
    fig, ax = plt.subplots()
    ax.bar(
        ["Current ratio", "Quick ratio"],
        [current, quick],
        color=["tab:blue", "tab:green"],
    )
    ax.axhline(1, color="black", linestyle=":")
    ax.set_ylim(0, max(current, quick, 1) * 1.2)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.set_title(title)
    fig.tight_layout()
    plt.close(fig)
    return fig
