"""貸借対照表の図。左の列に資産、右の列に負債と純資産を積む。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter01.balance_sheet import net_assets

_LEFT, _RIGHT = 0, 1


def plot_balance_sheet(assets: int, liabilities: int) -> Figure:
    """資産と負債から、左右の高さがそろう積み上げ棒の図を返す。

    債務超過のときは、純資産の代わりに、不足分（Deficit）を左の列に積む。
    図の中の文字は、日本語フォントがない環境でも表示できるように、英語にする。
    """
    equity = net_assets(assets, liabilities)
    fig, ax = plt.subplots()
    ax.bar(_LEFT, assets, label="Assets", color="tab:blue")
    ax.bar(_RIGHT, liabilities, label="Liabilities", color="tab:orange")
    if equity >= 0:
        ax.bar(
            _RIGHT, equity, bottom=liabilities, label="Net assets", color="tab:green"
        )
    else:
        ax.bar(
            _LEFT,
            -equity,
            bottom=assets,
            label="Deficit",
            color="white",
            edgecolor="tab:red",
            hatch="//",
        )
    ax.set_xticks([_LEFT, _RIGHT], ["Debit side", "Credit side"])
    ax.set_ylim(0, max(assets, liabilities) * 1.25 or 1)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Yen")
    ax.set_title("Balance sheet")
    ax.legend(loc="upper center", ncols=3, fontsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig
