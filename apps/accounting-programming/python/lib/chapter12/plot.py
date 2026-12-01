"""比率の推移と、ROE の分解の図。"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure


def plot_ratio_trend(table: pd.DataFrame) -> Figure:
    """指標を行、期を列にした表を、指標ごとの折れ線にする。"""
    fig, ax = plt.subplots(figsize=(8, 4.8))
    table.T.plot(ax=ax, marker="o")
    ax.set_xticks(range(len(table.columns)), [str(c) for c in table.columns])
    ax.set_ylim(bottom=0)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.set_ylabel("Ratio")
    ax.set_title("Ratios by year")
    ax.legend(fontsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig


def plot_roe_decomposition(
    net_margin: float, asset_turnover: float, leverage: float
) -> Figure:
    """利益率に回転率を掛けると ROA、財務レバレッジを掛けると ROE になる図。"""
    net_roa = net_margin * asset_turnover
    values = [net_margin, net_roa, net_roa * leverage]
    fig, ax = plt.subplots()
    ax.bar(
        ["Net margin", "Net ROA", "ROE"],
        values,
        color=["tab:blue", "tab:orange", "tab:green"],
    )
    ax.set_ylim(0, max(values) * 1.2 or 1)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda y, _: f"{y:.0%}"))
    ax.set_title("ROE = margin x turnover x leverage")
    fig.tight_layout()
    plt.close(fig)
    return fig
