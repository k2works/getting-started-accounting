"""直接原価計算と全部原価計算の利益の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter14.costing import absorption_costing_profit, direct_costing_profit

# 図で使う仮の値（販売単価、1 個の変動費、固定製造原価、固定販管費）
_PRICE, _VARIABLE, _FIXED_MAKING, _FIXED_SELLING = 1_000, 600, 200_000, 50_000


def plot_costing_profits(produced: int, sold_percent: int) -> Figure:
    """生産量と、そのうち売れた割合から、2 つの計算の利益を描く。"""
    sold = produced * sold_percent // 100
    common = (_PRICE, _VARIABLE, _FIXED_MAKING, _FIXED_SELLING)
    values = [
        direct_costing_profit(*common, sold),
        absorption_costing_profit(*common, produced, sold),
    ]
    fig, ax = plt.subplots()
    ax.bar(
        ["Direct costing", "Absorption costing"],
        values,
        color=["tab:blue", "tab:orange"],
    )
    ax.axhline(0, color="black", linewidth=0.8)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Operating profit (yen)")
    ax.set_title(f"Produced {produced:,}, sold {sold:,}")
    fig.tight_layout()
    plt.close(fig)
    return fig
