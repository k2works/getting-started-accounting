"""直接材料費の差異の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter15.variances import material_variances

# 図で使う標準（単価、実際の生産量に対する数量）
_STANDARD_PRICE, _STANDARD_QUANTITY = 100, 1_000


def plot_material_variance(actual_price: int, actual_quantity: int) -> Figure:
    """価格差異・数量差異・合計を描く。不利差異は赤、そのほかは青。"""
    result = material_variances(
        _STANDARD_PRICE, _STANDARD_QUANTITY, actual_price, actual_quantity
    )
    values = [result["price"], result["quantity"], result["total"]]
    fig, ax = plt.subplots()
    ax.bar(
        ["Price", "Quantity", "Total"],
        values,
        color=["tab:red" if value > 0 else "tab:blue" for value in values],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Variance (yen, positive = unfavorable)")
    ax.set_title("Direct material variances")
    fig.tight_layout()
    plt.close(fig)
    return fig
