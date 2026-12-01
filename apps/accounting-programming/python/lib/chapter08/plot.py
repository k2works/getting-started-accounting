"""2 資産のポートフォリオの、リスクと期待収益率の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter08.risk import portfolio_expected_return, portfolio_std_dev

# 図で使う、仮の 2 つの資産（期待収益率、標準偏差）
_RETURN_A, _STD_A = 0.10, 0.20
_RETURN_B, _STD_B = 0.04, 0.10


def _point(weight_a: float, corr: float) -> tuple[float, float]:
    """組入比率 weight_a のときの (リスク, 期待収益率)。"""
    return (
        portfolio_std_dev(weight_a, _STD_A, _STD_B, corr),
        portfolio_expected_return(weight_a, _RETURN_A, _RETURN_B),
    )


def plot_portfolio(corr: float, weight_a: float) -> Figure:
    """資産 A の組入比率を 0 から 1 まで変えた曲線と、今の比率の点を描く。"""
    risks, returns = zip(*(_point(i / 100, corr) for i in range(101)), strict=True)
    fig, ax = plt.subplots()
    ax.plot(risks, returns, label="Combinations")
    ax.plot([_STD_A], [_RETURN_A], "s", label="Asset A")
    ax.plot([_STD_B], [_RETURN_B], "^", label="Asset B")
    risk, expected = _point(weight_a, corr)
    ax.plot([risk], [expected], "o", color="black", label="Portfolio")
    ax.set_xlim(0, 0.22)
    ax.set_ylim(0, 0.12)
    ax.set_xlabel("Risk (standard deviation)")
    ax.set_ylabel("Expected return")
    ax.set_title("Two-asset portfolio")
    ax.legend(loc="lower right")
    fig.tight_layout()
    plt.close(fig)
    return fig
