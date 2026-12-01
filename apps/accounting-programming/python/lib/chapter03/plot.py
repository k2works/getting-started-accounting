"""残高試算表の図。左の列に借方の残高、右の列に貸方の残高を積む。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter03.journal import post_entries, trial_balance

_CAPITAL = 500_000
# 図の中の文字は英語にする（勘定科目 -> 図の名前）
_LABELS = {
    "現金": "Cash",
    "仕入": "Purchases",
    "売掛金": "Receivables",
    "資本金": "Capital",
    "買掛金": "Payables",
    "売上": "Sales",
}


def plot_trial_balance(purchase: int, sale: int) -> Figure:
    """出資を受け、掛けで仕入れて、掛けで売ったあとの残高試算表を描く。"""
    balances = post_entries(
        [
            ("現金", "資本金", _CAPITAL),
            ("仕入", "買掛金", purchase),
            ("売掛金", "売上", sale),
        ]
    )
    fig, ax = plt.subplots()
    bottoms = [0, 0]
    for color, (account, balance) in enumerate(balances.items()):
        side = 0 if balance > 0 else 1
        ax.bar(
            side,
            abs(balance),
            bottom=bottoms[side],
            label=_LABELS[account],
            color=f"C{color}",
        )
        bottoms[side] += abs(balance)
    ax.set_xticks([0, 1], ["Debit balances", "Credit balances"])
    ax.set_ylim(0, max(trial_balance(balances)) * 1.35)
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_ylabel("Yen")
    ax.set_title("Trial balance")
    ax.legend(loc="upper center", ncols=3, fontsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig
