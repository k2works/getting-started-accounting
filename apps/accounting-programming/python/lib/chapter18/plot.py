"""効率的フロンティアと、証券市場線の図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter18.portfolio import (
    capital_market_line,
    capm_return,
    covariance_matrix,
    efficient_frontier,
    portfolio_volatility,
    tangency_weights,
    weighted_return,
)

# 図で使う、相関のない 2 つの仮の資産
_RETURNS = [0.10, 0.04]
_MATRIX = covariance_matrix([0.20, 0.10], [[1, 0], [0, 1]])
_MAX_RISK = 0.22
_MAX_BETA = 2


def plot_efficient_frontier(risk_free: float) -> Figure:
    """効率的フロンティアと、無リスク利子率から接点を通る資本市場線を描く。"""
    frontier = efficient_frontier(_RETURNS, _MATRIX, points=30)
    weights = tangency_weights(_RETURNS, _MATRIX, risk_free)
    risk = portfolio_volatility(weights, _MATRIX)
    expected = weighted_return(list(weights), _RETURNS)
    fig, ax = plt.subplots()
    ax.plot(*zip(*frontier, strict=True), label="Efficient frontier")
    ax.plot(
        [0, _MAX_RISK],
        [capital_market_line(x, risk_free, expected, risk) for x in (0, _MAX_RISK)],
        linestyle="--",
        label="Capital market line",
    )
    ax.plot([risk], [expected], "o", color="black", label="Tangency portfolio")
    ax.set_xlim(0, _MAX_RISK)
    ax.set_xlabel("Risk (standard deviation)")
    ax.set_ylabel("Expected return")
    ax.set_title("Efficient frontier and capital market line")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig


def plot_security_market_line(
    risk_free: float, market_return: float, beta: float
) -> Figure:
    """CAPM の証券市場線と、選んだ β の資産の点を描く。"""
    betas = [0, _MAX_BETA]
    fig, ax = plt.subplots()
    ax.plot(
        betas,
        [capm_return(risk_free, b, market_return) for b in betas],
        label="Security market line",
    )
    ax.plot([1], [market_return], "s", label="Market (beta 1)")
    ax.plot(
        [beta],
        [capm_return(risk_free, beta, market_return)],
        "o",
        color="black",
        label="Selected asset",
    )
    ax.set_xlim(0, _MAX_BETA)
    ax.set_xlabel("Beta")
    ax.set_ylabel("Expected return")
    ax.set_title("Security market line (CAPM)")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
